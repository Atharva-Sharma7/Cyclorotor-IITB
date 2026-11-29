"""Verification numbers for CFD_results_v18.md sections 3.3a and 4 (added 2026-11-25), from the runs archived in
cfd/results/. Read-only: it writes nothing into the repo (the committed production history is re-made in a
temporary folder with tools/cfd/post_forces.py).

  grid       cyclo2d_og_medium (maxCo 17) vs production cyclo2d_og_prod (maxCo 12), same window revs 7-8;
             two-grid index (Celik et al. 2008, Fs = 3, p = 2 assumed), r from the cell counts in log.checkMesh
  time step  cyclo2d_og_dtcheck (maxCo 6, maxDeltaT halved, nOuter 3)    } 2-rev restarts from the production
  outer      cyclo2d_og_outer6  (nOuter 6, maxCo 12)                     } re-run (cyclo2d_og_prod_rerun) at rev 12;
             2nd restart rev (14) vs re-run revs 11-12, as planned in section 3.3a
Power is full input power (orbital + blade pitching work), as post_forces.py computes it since 22 Nov 2026.
Noise (definitions used here): force along the mean thrust direction; residual = raw - 9-sample running median;
rms and lag-1 autocorrelation of the residual; burst = run of samples with |residual| > 15 N.

Usage: python cfd/og_checks/compare_runs.py
"""
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.signal import medfilt

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "cfd" / "results"
POST = ROOT / "tools" / "cfd" / "post_forces.py"
FS, P_ORDER = 3.0, 2.0


def meta(case):
    return dict(l.split(" = ", 1) for l in (RES / case / "case_meta.txt").read_text().splitlines() if " = " in l)


PER = float(meta("cyclo2d_og_prod")["period"])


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
    return math.hypot(tw(t, fx, m), tw(t, fy, m)), tw(t, p, m), int(m.sum()) / (r1 - r0)


def noise(h, r0, r1):
    t, fx, fy, p = h
    m = mask(t, r0, r1)
    th = math.atan2(tw(t, fx, m), tw(t, fy, m))
    fa = fx * math.sin(th) + fy * math.cos(th)
    r = (fa - medfilt(fa, 9))[m]
    big = np.abs(r) > 15.0
    bursts = int(np.sum(big[1:] & ~big[:-1]) + (1 if big[0] else 0))
    return float(np.sqrt(np.mean(r ** 2))), float(np.corrcoef(r[:-1], r[1:])[0, 1]), bursts / (r1 - r0), float(np.max(np.abs(r)))


def pct(a, b):
    return 100.0 * (a / b - 1.0)


with tempfile.TemporaryDirectory() as tmp:
    csv = Path(tmp) / "history_prod.csv"
    subprocess.run([sys.executable, str(POST), str(RES / "cyclo2d_og_prod"), "--csv", str(csv)], check=True,
                   capture_output=True)
    H = {"prod": load(csv)}
H["rerun"] = load(RES / "cyclo2d_og_prod_rerun" / "history_prod_rerun.csv")
H["medium"] = load(RES / "cyclo2d_og_medium" / "history_medium.csv")
H["dtcheck"] = load(RES / "cyclo2d_og_dtcheck" / "history_dtcheck.csv")
H["outer6"] = load(RES / "cyclo2d_og_outer6" / "history_outer6.csv")

print("== per-revolution thrust T (N) / power P (W), time-weighted")
for k, revs in (("prod", range(12)), ("rerun", range(12)), ("medium", range(8)), ("dtcheck", (12, 13)), ("outer6", (12, 13))):
    v = [tp(H[k], i, i + 1) for i in revs]
    print(f"{k:8s} revs {revs[0] + 1}-{revs[-1] + 1}  T " + " ".join(f"{x[0]:.3f}" for x in v))
    print(f"{'':8s} {'':{len(str(revs[0] + 1)) + len(str(revs[-1] + 1)) + 6}s}P " + " ".join(f"{x[1]:.2f}" for x in v))

print("\n== grid: medium vs coarse, revs 7-8")
n_c, n_m = cells("cyclo2d_og_prod"), cells("cyclo2d_og_medium")
r = math.sqrt(n_m / n_c)
print(f"cells {n_c} / {n_m} (log.checkMesh; medium case_meta.txt says {meta('cyclo2d_og_medium')['cells_gmsh']}), r = {r:.4f}")
Tm, Pm, sm = tp(H["medium"], 6, 8)
Tp_, Pp_, sp = tp(H["prod"], 6, 8)
# statistical part, as analyse_v18.py: std of the last 4 revolution means / sqrt(2), over the last-2-rev mean
lastT = [tp(H["prod"], i, i + 1)[0] for i in range(8, 12)]
lastP = [tp(H["prod"], i, i + 1)[1] for i in range(8, 12)]
T12, P12, _ = tp(H["prod"], 10, 12)
ustat_T = float(np.std(lastT, ddof=1)) / math.sqrt(2) / T12
ustat_P = float(np.std(lastP, ddof=1)) / math.sqrt(2) / P12
gci = {}
for base in ("prod", "rerun"):
    Tc, Pc, _ = tp(H[base], 6, 8)
    for q, f1, f2 in (("T", Tm, Tc), ("P", Pm, Pc)):
        ea = abs((f1 - f2) / f1)
        g = FS * ea / (r ** P_ORDER - 1)
        gci[(base, q)] = g * r ** P_ORDER
        print(f"vs {base:5s} {q}: medium {f1:8.3f}  coarse {f2:8.3f}  diff {pct(f1, f2):+.2f} %  GCI(fine) {100 * g:5.2f} %  "
              f"on coarse (x r^2) {100 * g * r ** P_ORDER:5.2f} %  extrapolated {(r ** P_ORDER * f1 - f2) / (r ** P_ORDER - 1):.3f}")
print(f"steps per rev, revs 7-8: medium {sm:.0f}, production {sp:.0f} (time-step ratio {sp / sm:.3f})")
print(f"U_stat (production, last 4 revs): T {100 * ustat_T:.2f} %  P {100 * ustat_P:.2f} %")
U_T = math.hypot(gci[("prod", "T")], ustat_T)
U_P = math.hypot(gci[("prod", "P")], ustat_P)
print(f"U_num from grid + statistics (committed production baseline): T {100 * U_T:.2f} %  P {100 * U_P:.2f} %")

print("\n== restarts from the production re-run (rev 12): 2nd restart rev vs re-run revs 11-12")
rows = [("re-run revs 11-12", "rerun", 10, 12), ("re-run rev 12", "rerun", 11, 12),
        ("dtcheck rev 13", "dtcheck", 12, 13), ("dtcheck rev 14", "dtcheck", 13, 14), ("dtcheck revs 13-14", "dtcheck", 12, 14),
        ("outer6 rev 13", "outer6", 12, 13), ("outer6 rev 14", "outer6", 13, 14), ("outer6 revs 13-14", "outer6", 12, 14)]
out = {}
for lab, k, a, b in rows:
    T, P, spr = tp(H[k], a, b)
    rms, ac1, bpr, peak = noise(H[k], a, b)
    out[lab] = (T, P, spr)
    print(f"{lab:19s} T {T:6.3f} N  P {P:7.2f} W  steps/rev {spr:5.0f}  noise rms {rms:4.2f} N  lag-1 {ac1:+.2f}  "
          f"bursts/rev {bpr:5.1f}  peak {peak:5.1f} N")
ref = out["re-run revs 11-12"]
for lab in ("dtcheck rev 14", "dtcheck revs 13-14", "outer6 rev 14", "outer6 revs 13-14"):
    T, P, _ = out[lab]
    print(f"{lab:19s} vs re-run revs 11-12: T {pct(T, ref[0]):+.2f} %  P {pct(P, ref[1]):+.2f} %")
Tc12, Pc12, _ = tp(H["prod"], 10, 12)
print(f"re-run vs committed production, revs 11-12: T {pct(ref[0], Tc12):+.2f} %  P {pct(ref[1], Pc12):+.2f} %")
r11, r12 = tp(H["rerun"], 10, 11), tp(H["rerun"], 11, 12)
print(f"re-run drift rev 11 -> 12: T {pct(r12[0], r11[0]):+.2f} %  P {pct(r12[1], r11[1]):+.2f} %")

dT_dt = pct(out["dtcheck rev 14"][0], ref[0]) / 100
dP_dt = pct(out["dtcheck rev 14"][1], ref[1]) / 100
dT_o = pct(out["outer6 rev 14"][0], ref[0]) / 100
dP_o = pct(out["outer6 rev 14"][1], ref[1]) / 100
print(f"RSS with the time-step and outer-iteration lines: T {100 * math.sqrt(U_T ** 2 + dT_dt ** 2 + dT_o ** 2):.2f} %  "
      f"P {100 * math.sqrt(U_P ** 2 + dP_dt ** 2 + dP_o ** 2):.2f} %")

print("\n== inference (assumption: the time-step effect seen on the coarse grid carries over to the medium grid)")
q_chk = ref[2] / out["dtcheck rev 14"][2]     # dt ratio dtcheck / production
q_med = sp / sm                              # dt ratio medium / production, revs 7-8
for order in (1.0, 2.0):
    for base in ("prod", "rerun"):
        Tc, _, _ = tp(H[base], 6, 8)
        e_prod = dT_dt / (1 - q_chk ** order)
        gain_med = e_prod * (1 - q_med ** order)
        e_grid = (Tm / Tc - 1) - gain_med
        print(f"time-step order {order:.0f}, vs {base:5s}: medium thrust gain from its smaller step {100 * gain_med:+.2f} %  "
              f"-> grid-only thrust difference {100 * e_grid:+.2f} %  -> two-grid index on coarse "
              f"{100 * FS * abs(e_grid) / (r ** P_ORDER - 1) * r ** P_ORDER:.1f} %")
