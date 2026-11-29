"""Grid-only check for the v21.3 task list (A2), 28 Nov 2026: cyclo2d_og_gridcheck (production mesh run at the medium
run's time step, maxCo 7.526) against cyclo2d_og_medium (the finer mesh), revolutions 7-8, from the histories archived
in cfd/results. Same definitions as compare_runs.py: time-weighted means, thrust T = |mean (Fx, Fy)|, power P = full
input power (orbital + blade pitching work, post_forces.py), two-grid index (Celik et al. 2008, Fs = 3, p = 2
assumed), r from the log.checkMesh cell counts. Read-only.

The 25 Nov comparison (medium vs production, revs 7-8) mixed the grid with the time step, because the medium run's
step was 0.627 x the production step. Here
  grid only       = medium vs gridcheck   (same time step, different mesh)
  time step only  = gridcheck vs production re-run (same mesh, different time step)
and the two add up (to first order) to the 25 Nov difference.

Usage: python cfd/og_checks/compare_gridcheck.py
"""
import math
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "cfd" / "results"
FS, P_ORDER = 3.0, 2.0


def meta(case):
    return dict(l.split(" = ", 1) for l in (RES / case / "case_meta.txt").read_text().splitlines() if " = " in l)


PER = float(meta("cyclo2d_og_medium")["period"])


def cells(case):
    return int(re.search(r"cells:\s+(\d+)", (RES / case / "log.checkMesh").read_text()).group(1))


def load(csv):
    d = np.genfromtxt(csv, delimiter=",", names=True)
    return d["t"], d["Fx_N"], d["Fy_N"], d["P_W"]


def mask(t, r0, r1):
    return (t > r0 * PER) & (t <= r1 * PER + 1e-12)


def tw(t, f, m):
    dt = np.diff(t, prepend=t[0])
    return float(np.sum(f[m] * dt[m]) / np.sum(dt[m]))


def tp(h, r0, r1):
    t, fx, fy, p = h
    m = mask(t, r0, r1)
    fxm, fym = tw(t, fx, m), tw(t, fy, m)
    return math.hypot(fxm, fym), tw(t, p, m), int(m.sum()) / (r1 - r0), math.degrees(math.atan2(fym, fxm))


def pct(a, b):
    return 100.0 * (a / b - 1.0)


H = {"medium": load(RES / "cyclo2d_og_medium" / "history_medium.csv"),
     "gridcheck": load(RES / "cyclo2d_og_gridcheck" / "history_gridcheck.csv"),
     "rerun": load(RES / "cyclo2d_og_prod_rerun" / "history_prod_rerun.csv")}

print("== per-revolution thrust T (N) / power P (W), time-weighted")
for k in ("gridcheck", "medium", "rerun"):
    v = [tp(H[k], i, i + 1) for i in range(8)]
    print(f"{k:9s} revs 1-8  T " + " ".join(f"{x[0]:.3f}" for x in v))
    print(f"{'':9s}           P " + " ".join(f"{x[1]:.2f}" for x in v))
    print(f"{'':9s}   steps/rev " + " ".join(f"{x[2]:.0f}" for x in v))

n_c, n_m = cells("cyclo2d_og_gridcheck"), cells("cyclo2d_og_medium")
r = math.sqrt(n_m / n_c)
Tg, Pg, sg, dg = tp(H["gridcheck"], 6, 8)
Tm, Pm, sm, dm = tp(H["medium"], 6, 8)
Tr, Pr, sr, dr = tp(H["rerun"], 6, 8)
print(f"\n== revs 7-8   cells: gridcheck {n_c}, medium {n_m}; r = {r:.4f}")
print(f"gridcheck  T {Tg:.3f} N  P {Pg:.2f} W  steps/rev {sg:.0f}  thrust direction {dg:.2f} deg from +x")
print(f"medium     T {Tm:.3f} N  P {Pm:.2f} W  steps/rev {sm:.0f}  thrust direction {dm:.2f} deg from +x")
print(f"re-run     T {Tr:.3f} N  P {Pr:.2f} W  steps/rev {sr:.0f}  thrust direction {dr:.2f} deg from +x")
print(f"time step: gridcheck / medium steps per rev = {sg / sm:.3f} (1 = same mean step)")
res = {}
for q, f1, f2 in (("T", Tm, Tg), ("P", Pm, Pg)):
    ea = abs((f1 - f2) / f1)
    g = FS * ea / (r ** P_ORDER - 1)
    res[q] = dict(diff=pct(f1, f2), gci_fine=100 * g, gci_coarse=100 * g * r ** P_ORDER,
                  extrap=(r ** P_ORDER * f1 - f2) / (r ** P_ORDER - 1))
    print(f"grid only {q}: medium {f1:8.3f}  gridcheck {f2:8.3f}  medium vs gridcheck {pct(f1, f2):+.2f} %  "
          f"GCI(fine) {100 * g:5.2f} %  on the production mesh (x r^2) {100 * g * r ** P_ORDER:5.2f} %  "
          f"extrapolated {res[q]['extrap']:.3f}")
print(f"time step only (production mesh): gridcheck vs re-run  T {pct(Tg, Tr):+.2f} %  P {pct(Pg, Pr):+.2f} %")
print(f"both (the 25 Nov comparison, medium vs re-run): T {pct(Tm, Tr):+.2f} %  P {pct(Pm, Pr):+.2f} %")
print(f"drift of the gridcheck rev 7 -> 8: T {pct(tp(H['gridcheck'], 7, 8)[0], tp(H['gridcheck'], 6, 7)[0]):+.2f} %  "
      f"P {pct(tp(H['gridcheck'], 7, 8)[1], tp(H['gridcheck'], 6, 7)[1]):+.2f} %")
