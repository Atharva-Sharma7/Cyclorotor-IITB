"""Post-process OpenFOAM v14 forces for the 2D cyclorotor case.

2D -> 3D: forces are per SPAN_2D (case thickness) and are scaled linearly to the blade
span (250 mm). This is the 2D (infinite-span) result; apply the 2D->3D correction band
of CFD_methodology.md section 4 before quoting a 3D thrust.
Thrust direction: degrees from +y towards -x... reported as atan2(Fx, Fy) like LOM-1.
Power: P = |Mz * Omega| (aerodynamic shaft power on the blades + shaft wall).
Usage: python tools/cfd/post_forces.py <case_dir (Windows or \\\\wsl.localhost path)> [--revs_avg 2]
       [--t_end T] [--csv out.csv]
Averaging (fixed 2026-11-12, see CFD_results_v18.md): every mean is TIME-weighted, each sample
weighted by its own step length t_i - t_(i-1). With a constant time step this equals the old
sample mean (B0/E15/E16 unchanged); with an adaptive (Courant-limited) step the old sample mean
over-weighted the azimuths where the step was small.
"""
import argparse
import math
import re
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("case")
ap.add_argument("--revs_avg", type=float, default=2.0)
ap.add_argument("--span3d", type=float, default=0.250)
ap.add_argument("--t_end", type=float, default=None, help="end of the averaging window [s] (default: last sample)")
ap.add_argument("--csv", default=None, help="write the total-force history (t, psi_deg, Fx, Fy, Mz; 3D-span scaled)")
a = ap.parse_args()
case = Path(a.case)
meta = dict(l.split(" = ", 1) for l in (case / "case_meta.txt").read_text().splitlines() if " = " in l)
omega, period, span2d = float(meta["omega"]), float(meta["period"]), float(meta["span"])
scale = a.span3d / span2d
NUM = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


def read(name):
    rows = []
    for f in sorted((case / "postProcessing" / name).glob("*/forces.dat"), key=lambda p: float(p.parent.name)):
        for line in f.read_text().splitlines():
            if line.startswith("#") or not line.strip():
                continue
            v = [float(x) for x in re.findall(NUM, line)]
            if len(v) >= 13:
                t = v[0]
                F = [v[1] + v[4], v[2] + v[5], v[3] + v[6]]
                M = [v[7] + v[10], v[8] + v[11], v[9] + v[12]]
                rows.append((t, F, M))
    rows.sort(key=lambda r: r[0])
    dedup = []                       # restarts can repeat a time: keep the last occurrence
    for r in rows:
        if dedup and abs(r[0] - dedup[-1][0]) < 1e-12:
            dedup[-1] = r
        else:
            dedup.append(r)
    return dedup


def tmean(rows, t0, t1, get):
    """time-weighted mean of get(row) over samples with t0 < t <= t1 (weight = own step)."""
    num = den = 0.0
    prev = None
    for r in rows:
        if prev is not None and t0 < r[0] <= t1 + 1e-12:
            w = r[0] - prev
            num += w * get(r); den += w
        prev = r[0]
    return num / den if den > 0 else float("nan"), den


tot = read("forces_total")
tend = a.t_end if a.t_end is not None else tot[-1][0]
tot = [r for r in tot if r[0] <= tend + 1e-12]
nrev = tend / period
t0 = tend - a.revs_avg * period
win = [r for r in tot if r[0] > t0]
Fx = tmean(tot, t0, tend, lambda r: r[1][0])[0] * scale
Fy = tmean(tot, t0, tend, lambda r: r[1][1])[0] * scale
Mz = tmean(tot, t0, tend, lambda r: r[2][2])[0] * scale
T = math.hypot(Fx, Fy)
P = abs(Mz * omega)
A = 2 * 0.110 * a.span3d
FM = T ** 1.5 / math.sqrt(2 * 1.2 * A) / P if P > 0 else float("nan")
# cycle-to-cycle convergence: mean |F| per revolution
per_rev = []
k = 0
while (k + 1) * period <= tend + 1e-12:
    fx = tmean(tot, k * period, (k + 1) * period, lambda r: r[1][0])[0] * scale
    fy = tmean(tot, k * period, (k + 1) * period, lambda r: r[1][1])[0] * scale
    if not math.isnan(fx):
        per_rev.append(math.hypot(fx, fy))
    k += 1
print(f"simulated {nrev:.2f} rev, averaging last {a.revs_avg} rev ({len(win)} samples, time-weighted), span scale x{scale:.0f}")
print(f"2D-equivalent thrust T = {T:.2f} N  (Fx {Fx:.2f}, Fy {Fy:.2f}), direction atan2(Fx,Fy) = {math.degrees(math.atan2(Fx, Fy)):.1f} deg")
print(f"torque Mz = {Mz:.4f} N m  -> aero power {P:.1f} W ; power loading {T / P:.4f} N/W ; FM(A=2Rb) {FM:.3f}")
print("mean |F| per revolution:", ", ".join(f"{x:.2f}" for x in per_rev))
if len(per_rev) >= 2:
    print(f"last cycle-to-cycle change {100 * (per_rev[-1] - per_rev[-2]) / per_rev[-2]:+.1f} %")
for j in range(1, 5):
    b = read("forces_blade%d" % j)
    if b:
        fx = tmean(b, t0, tend, lambda r: r[1][0])[0] * scale; fy = tmean(b, t0, tend, lambda r: r[1][1])[0] * scale
        print(f"  blade{j} mean force ({fx:.2f}, {fy:.2f}) N")
if a.csv:
    with open(a.csv, "w") as fh:
        fh.write("t,psi_deg,Fx_N,Fy_N,Mz_Nm" + chr(10))
        for r in tot:
            fh.write(f"{r[0]:.8g},{math.degrees(omega * r[0]):.4f},{r[1][0] * scale:.6g},{r[1][1] * scale:.6g},{r[2][2] * scale:.6g}" + chr(10))
    print("wrote", a.csv)
