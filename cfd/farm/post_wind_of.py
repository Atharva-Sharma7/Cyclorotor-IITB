"""TEAM_STEPS step 3 for the OpenFOAM wind cases (OF-1 xw4p, OF-2 xw4m), 28 Nov 2026.

  python cfd/farm/post_wind_of.py <case_dir> [<case_dir> ...]

For each unpacked case folder (case_meta.txt + postProcessing/forces_*), runs tools/cfd/post_forces.py (full input
power: orbital + blade pitching) into <case_dir>/history.csv and prints per revolution, time-weighted (as
cfd/og_checks/compare_runs.py): the resultant |F|, its direction (deg from +x), the component along the hover thrust
axis at 11.47 deg from +x (the axis the Fluent wind cases use), and the power. Means over revs 11-12 and 7-12.

The hover reference should be cyclo2d_og_2495 (same rpm, mesh and settings, still air). Until it has run, the
production re-run at 2284 rpm scaled by (2495/2284)^2 for thrust and ^3 for power is printed as an interim
reference, which also carries the rpm scaling error.
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
POST = ROOT / "tools" / "cfd" / "post_forces.py"
AXIS = math.radians(11.47)


def meta(case):
    return dict(l.split(" = ", 1) for l in (Path(case) / "case_meta.txt").read_text().splitlines() if " = " in l)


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
    for a, b in ((10, 12), (6, 12)):
        q = means(h, per, a, b)
        out[(a, b)] = dict(ax=q["ax"] * s2, F=q["F"] * s2, P=q["P"] * s3, dir=q["dir"])
    return out


if __name__ == "__main__":
    hov = hover_interim()
    for (a, b), q in hov.items():
        print("interim hover (production re-run, 2284 rpm, revs %d-%d, scaled to 2495 rpm): axial %.2f N, |F| %.2f N, "
              "P %.1f W, direction %.1f deg" % (a + 1, b, q["ax"], q["F"], q["P"], q["dir"]))
    for case in sys.argv[1:]:
        mt = meta(case)
        per = float(mt["period"])
        h = history(case, Path(case) / "history.csv")
        nrev = int(round(h[0][-1] / per))
        print("\n== %s (%s rpm, wind %s m/s, %d revs)" % (Path(case).name, mt.get("rpm"), mt.get("wind_ms", mt.get("crosswind_ms", "?")).split()[0], nrev))
        print("rev   |F| N   dir deg   axial N   P W   steps")
        for i in range(nrev):
            q = means(h, per, i, i + 1)
            print("%3d  %7.2f  %7.1f  %8.2f  %6.1f  %5d" % (i + 1, q["F"], q["dir"], q["ax"], q["P"], q["n"]))
        for a, b in ((10, 12), (6, 12)):
            q = means(h, per, a, b)
            hv = hov[(a, b)]
            print("revs %d-%d: axial %.2f N (%+.1f %% vs interim hover), |F| %.2f N, direction %.1f deg, P %.1f W (%+.1f %%)"
                  % (a + 1, b, q["ax"], 100 * (q["ax"] / hv["ax"] - 1), q["F"], q["dir"], q["P"], 100 * (q["P"] / hv["P"] - 1)))
