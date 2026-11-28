"""TEAM_STEPS step 3 for the OpenFOAM wind cases (OF-1 xw4p, OF-2 xw4m), 28-29 Nov 2026.

  python cfd/farm/post_wind_of.py [--hover <og_2495 case dir>] <case_dir> [<case_dir> ...]

For each unpacked case folder (case_meta.txt + postProcessing/forces_*), runs tools/cfd/post_forces.py (full input
power: orbital + blade pitching) into <case_dir>/history.csv and prints per revolution, time-weighted (as
cfd/og_checks/compare_runs.py): the resultant |F|, its direction (deg from +x), the component along the hover thrust
axis at 11.47 deg from +x (the axis the Fluent wind cases use), and the power. Means over revs 11-12 and 7-12.

Hover reference: --hover gives cyclo2d_og_2495, the same rpm, mesh and settings in still air, so the wind is the only
difference (it ran on 8 MPI ranks, OF-1/OF-2 on 6). Without --hover, the production re-run at 2284 rpm scaled by
(2495/2284)^2 for thrust and ^3 for power stands in; it carries the rpm-scaling error as well. Both are printed when
--hover is given, so the two references can be compared.
"""
import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
POST = ROOT / "tools" / "cfd" / "post_forces.py"
AXIS = math.radians(11.47)
WINDOWS = ((10, 12), (6, 12))


def meta(case):
    return dict(l.split(" = ", 1) for l in (Path(case) / "case_meta.txt").read_text().splitlines() if " = " in l)


def nprocs(case):
    log = Path(case) / "log.mpirun"
    if not log.exists():
        return "?"
    with open(log, errors="replace") as fh:
        for line in fh:
            m = re.match(r"nProcs\s*:\s*(\d+)", line)
            if m:
                return m.group(1)
    return "?"


def history(case, csv):
    subprocess.run([sys.executable, str(POST), str(case), "--csv", str(csv)], check=True, capture_output=True)
    d = np.genfromtxt(csv, delimiter=",", names=True)
    return d["t"], d["Fx_N"], d["Fy_N"], d["P_W"]


def means(h, per, r0, r1):
    t, fx, fy, p = h
    m = (t > r0 * per) & (t <= r1 * per + 1e-12)
    dt = np.diff(t, prepend=t[0])
    w = lambda f: float(np.sum(f[m] * dt[m]) / np.sum(dt[m]))
    mx, my, mp = w(fx), w(fy), w(p)
    return dict(F=math.hypot(mx, my), dir=math.degrees(math.atan2(my, mx)), ax=mx * math.cos(AXIS) + my * math.sin(AXIS),
                P=mp, n=int(m.sum()))


def hover_interim():
    res = ROOT / "cfd" / "results" / "cyclo2d_og_prod_rerun"
    mt = meta(res)
    d = np.genfromtxt(res / "history_prod_rerun.csv", delimiter=",", names=True)
    h = (d["t"], d["Fx_N"], d["Fy_N"], d["P_W"])
    per, rpm = float(mt["period"]), float(mt["rpm"])
    s2, s3 = (2495.0 / rpm) ** 2, (2495.0 / rpm) ** 3
    out = {}
    for a, b in WINDOWS:
        q = means(h, per, a, b)
        out[(a, b)] = dict(ax=q["ax"] * s2, F=q["F"] * s2, P=q["P"] * s3, dir=q["dir"])
    return out


def table(name, case, h, per):
    mt = meta(case)
    nrev = int(round(h[0][-1] / per))
    wind = mt.get("wind_ms", mt.get("crosswind_ms", "0 (still air)")).split()[0]
    print("\n== %s (%s rpm, wind %s m/s, %d revs, %s MPI ranks)" % (name, mt.get("rpm"), wind, nrev, nprocs(case)))
    print("rev   |F| N   dir deg   axial N   P W   steps")
    for i in range(nrev):
        q = means(h, per, i, i + 1)
        print("%3d  %7.2f  %7.1f  %8.2f  %6.1f  %5d" % (i + 1, q["F"], q["dir"], q["ax"], q["P"], q["n"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--hover", default=None, help="unpacked cyclo2d_og_2495 (still air) case folder")
    a = ap.parse_args()
    interim = hover_interim()
    refs = {"interim (production re-run, 2284 rpm, scaled)": interim}
    for (r0, r1), q in interim.items():
        print("interim hover (production re-run, 2284 rpm, revs %d-%d, scaled to 2495 rpm): axial %.2f N, |F| %.2f N, "
              "P %.1f W, direction %.1f deg" % (r0 + 1, r1, q["ax"], q["F"], q["P"], q["dir"]))
    if a.hover:
        per = float(meta(a.hover)["period"])
        hh = history(a.hover, Path(a.hover) / "history.csv")
        table("og_2495 hover reference", a.hover, hh, per)
        og = {}
        for r0, r1 in WINDOWS:
            q = means(hh, per, r0, r1)
            og[(r0, r1)] = q
            print("revs %d-%d: axial %.2f N, |F| %.2f N, direction %.1f deg, P %.1f W  (vs the interim reference: axial "
                  "%+.1f %%, P %+.1f %%)" % (r0 + 1, r1, q["ax"], q["F"], q["dir"], q["P"],
                                           100 * (q["ax"] / interim[(r0, r1)]["ax"] - 1),
                                           100 * (q["P"] / interim[(r0, r1)]["P"] - 1)))
        r11, r12 = means(hh, per, 10, 11), means(hh, per, 11, 12)
        print("rev 11 -> 12: axial %+.2f %%, P %+.2f %%; direction %.1f -> %.1f deg (drifting towards the 11.47 deg axis)"
              % (100 * (r12["ax"] / r11["ax"] - 1), 100 * (r12["P"] / r11["P"] - 1), r11["dir"], r12["dir"]))
        refs = {"og_2495": og, "interim (production re-run, 2284 rpm, scaled)": interim}
    for case in a.cases:
        per = float(meta(case)["period"])
        h = history(case, Path(case) / "history.csv")
        table(Path(case).name, case, h, per)
        for r0, r1 in WINDOWS:
            q = means(h, per, r0, r1)
            cmp = "; ".join("vs %s: axial %+.1f %%, P %+.1f %%" % (k, 100 * (q["ax"] / v[(r0, r1)]["ax"] - 1),
                                                                     100 * (q["P"] / v[(r0, r1)]["P"] - 1))
                            for k, v in refs.items())
            print("revs %d-%d: axial %.2f N, |F| %.2f N, direction %.1f deg, P %.1f W | %s"
                  % (r0 + 1, r1, q["ax"], q["F"], q["dir"], q["P"], cmp))
