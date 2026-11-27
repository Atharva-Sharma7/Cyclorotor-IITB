"""post_cyclo_switch.py (27-11-2026): copy of post_cyclo.py for the A2 runs, which continue F2ext at a new speed
from flow time --tswitch (same angle law as cyclo_motion_switch.c). Usage:
  post_cyclo_switch.py cyclo_forces_A2_2485.out --rpm 2480 --rpm2 2485 --tswitch 0.314516124 --tag A2_2485

Post-process a Fluent cyclorotor run (report file written by setup_template.jou).

Usage: python post_cyclo.py <cyclo_forces_TAG.out> --rpm 2480 [--ramp 2] [--avg_revs 2] [--tag F2]
Writes <tag>_cyclo_forces.csv (per step, span-scaled) and <tag>_summary.json next to this script.

Conventions (same as the team's OpenFOAM post_forces.py / CFD_results_v18.md):
  forces per metre (Fluent 2D, depth 1 m) x span 0.25 m; thrust T = |mean F|; direction = atan2(Fx, Fy) in deg
  aero (shaft) power P = Mz * Omega  (rotor turns clockwise = -z; resistive aero torque Mz > 0)
  pitch power about the pivots reported separately: P_pitch = -sum Mp_j * dphi_j/dt
  CT = T / (rho A (Omega R)^2), FM = (T / P) sqrt(T / (2 rho A)), A = 2 R b = 0.055 m^2
  means are time-weighted over the last avg_revs complete rotor revolutions.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("outfile")
ap.add_argument("--rpm", type=float, required=True)
ap.add_argument("--ramp", type=float, default=2.0)
ap.add_argument("--avg_revs", type=float, default=2.0)
ap.add_argument("--tag", default=None)
ap.add_argument("--rpm2", type=float, required=True, help="speed after the switch")
ap.add_argument("--tswitch", type=float, required=True, help="flow time of the switch (s)")
ap.add_argument("--span", type=float, default=0.25)
ap.add_argument("--rho", type=float, default=1.2)
ap.add_argument("--ecc", type=float, default=0.014, help="four-bar eccentricity (m), must match the run")
# UNITS (found 22 Nov 2026): Fluent "force" reports are in N, but "moment" reports are COEFFICIENTS
# Cm = M / (0.5 rho_ref V_ref^2 A_ref L_ref), here with Fluent's default reference values 1.225, 1, 1, 1.
# Checked on F2, last step: report 8.2652485, Reports > Forces > Moments 5.0624647 N m (journal\audit_F2.jou).
ap.add_argument("--mref", type=float, default=0.5 * 1.225, help="N m per unit of the moment report")
a = ap.parse_args()

R, C, PIV, CRANK, ECC, ROD, NB = 0.110, 0.070, 0.25, 0.025, a.ecc, 0.11508, 4
OM = a.rpm * 2 * math.pi / 60
TR = a.ramp * 2 * math.pi / OM
A = 2 * R * a.span


def theta0(t):
    t = np.asarray(t, float)
    out = np.where(t < TR, 0.5 * OM * (t - TR / math.pi * np.sin(math.pi * t / TR)), 0.5 * OM * TR + OM * (t - TR))
    return np.where(t <= 0, 0.0, out) if TR > 0 else OM * t


OM2 = a.rpm2 * 2 * math.pi / 60


def theta(t):
    t = np.asarray(t, float)
    return np.where(t > a.tswitch, theta0(a.tswitch) + OM2 * (t - a.tswitch), theta0(t))


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


def alpha(az):
    az = np.asarray(az, float)
    px, py = R * np.cos(az), R * np.sin(az)
    tg = az - math.pi / 2
    wx, wy = px - ECC, py
    wl = np.hypot(wx, wy)
    r = np.clip((ROD ** 2 - CRANK ** 2 - wl ** 2) / (2 * CRANK * wl), -1, 1)
    b, dl = np.arctan2(wy, wx), np.arccos(r)
    a1, a2 = b - dl, b + dl
    return np.where(np.abs(wrap(a1 - tg)) <= np.abs(wrap(a2 - tg)), a1, a2)


# ---- read Fluent report file ----
lines = Path(a.outfile).read_text().splitlines()
hdr_i = next(i for i, l in enumerate(lines) if l.startswith('("'))
cols = [c.strip('"') for c in lines[hdr_i].strip("()").split('" "')]
cols = [c.strip('"') for c in cols]
data = np.array([[float(x) for x in l.split()] for l in lines[hdr_i + 1:] if l.strip() and not l.startswith("(")])
D = {c: data[:, i] for i, c in enumerate(cols)}
NB = sum(1 for c in cols if c.startswith("fx-b"))           # blade count from the report columns (Stage C, 23-11-2026)
t = D["flow-time"]
s = a.span
Fx = {j: D["fx-b%d" % j] * s for j in range(1, NB + 1)}
Fy = {j: D["fy-b%d" % j] * s for j in range(1, NB + 1)}
Mz = {j: D["mz-b%d" % j] * s * a.mref for j in range(1, NB + 1)}
FxT, FyT, MzT = D["fx-tot"] * s, D["fy-tot"] * s, D["mz-tot"] * s * a.mref

th = theta(t)
dt = np.diff(np.concatenate([[0.0], t]))                     # step length of each sample
if t[0] > 0.01:                                               # restarted run: first sample is one step, not t[0]
    dt[0] = dt[1]
pitch_P = np.zeros_like(t)
Mp = {}
for j in range(1, NB + 1):
    az0 = 2 * math.pi * (j - 1) / NB
    az = az0 - th
    pvx, pvy = R * np.cos(az), R * np.sin(az)
    Mp[j] = Mz[j] - (pvx * Fy[j] - pvy * Fx[j])               # moment about the moving pivot
    phi = np.unwrap(alpha(az)) + th                           # blade angle relative to the rotor
    dphi = np.gradient(phi, t)
    pitch_P += -Mp[j] * dphi
P = MzT * np.where(t > a.tswitch, OM2, OM * np.where(t < TR, 0.5 * (1 - np.cos(np.pi * t / TR)), 1.0))   # instantaneous Mz * omega(t)

revs = th / (2 * math.pi)
nrev = int(math.floor(revs[-1] + 1e-4))          # last step can land a hair short of a whole revolution


def wmean(x, m):
    return float(np.sum(x[m] * dt[m]) / np.sum(dt[m]))


per_rev = []
for k in range(nrev):
    m = (revs > k) & (revs <= k + 1)
    if m.sum() > 2:
        fx, fy = wmean(FxT, m), wmean(FyT, m)
        per_rev.append(dict(rev=k + 1, T=math.hypot(fx, fy), dir=math.degrees(math.atan2(fx, fy)), P=wmean(P, m)))
m = (revs > nrev - a.avg_revs) & (revs <= nrev)
fx, fy, Pm, Pp = wmean(FxT, m), wmean(FyT, m), wmean(P, m), wmean(pitch_P, m)
T = math.hypot(fx, fy)
Ut = OM2 * R
res = dict(
    rpm=a.rpm2, rpm_before_switch=a.rpm, t_switch=a.tswitch, revs_simulated=float(revs[-1]), complete_revs=nrev, avg_window_revs=[nrev - a.avg_revs, nrev],
    T2D_N=T, Fx_N=fx, Fy_N=fy, direction_deg=math.degrees(math.atan2(fx, fy)),
    torque_Nm=wmean(MzT, m), P_aero_W=Pm, P_pitch_W=Pp, power_loading_N_per_W=T / Pm if Pm else None,
    CT=T / (a.rho * A * Ut ** 2), FM2D=(T / Pm) * math.sqrt(T / (2 * a.rho * A)) if Pm > 0 else None,
    blade_mean_force_N={j: [wmean(Fx[j], m), wmean(Fy[j], m)] for j in range(1, NB + 1)},
    blade_pitch_moment_Nm={j: dict(mean=wmean(Mp[j], m), min=float(Mp[j][m].min()), max=float(Mp[j][m].max())) for j in range(1, NB + 1)},
    per_rev=per_rev,
    last_rev_change_pct=100 * (per_rev[-1]["T"] - per_rev[-2]["T"]) / per_rev[-2]["T"] if len(per_rev) > 1 else None,
    step_to_step_rms_N=float(np.std(np.diff(np.hypot(FxT[m], FyT[m]))) / math.sqrt(2)),
    band_3D={k: dict(kT=kT, kP=kP, T3D=T * kT, Pshaft=Pm * kP / 0.9) for k, kT, kP in
             (("low", 0.90, 1.55), ("central", 0.95, 1.35), ("high", 1.00, 1.15))},
    TW_3D_at_535_7g={k: T * kT / (0.5357 * 9.80665) for k, kT in (("low", 0.90), ("central", 0.95), ("high", 1.00))},
)
bm = [math.hypot(*res["blade_mean_force_N"][j]) for j in range(1, NB + 1)]
res["blade_spread_pct"] = 100 * (max(bm) - min(bm)) / np.mean(bm)

tag = a.tag or Path(a.outfile).stem.replace("cyclo_forces_", "")
outdir = Path(__file__).parent
hdr = "time_s,rotor_deg,revs," + ",".join("Fx_b%d,Fy_b%d,Mz0_b%d,Mpivot_b%d" % (j, j, j, j) for j in range(1, NB + 1)) + \
      ",Fx_tot,Fy_tot,Mz_tot,thrust_N,direction_deg,P_aero_W,P_pitch_W"
rows = np.column_stack([t, np.degrees(th), revs] + sum([[Fx[j], Fy[j], Mz[j], Mp[j]] for j in range(1, NB + 1)], []) +
                       [FxT, FyT, MzT, np.hypot(FxT, FyT), np.degrees(np.arctan2(FxT, FyT)), P, pitch_P])
np.savetxt(outdir / ("%s_cyclo_forces.csv" % tag), rows, delimiter=",", header=hdr, comments="", fmt="%.8g")
(outdir / ("%s_summary.json" % tag)).write_text(json.dumps(res, indent=1))
print(json.dumps({k: res[k] for k in ("rpm", "revs_simulated", "T2D_N", "direction_deg", "P_aero_W", "P_pitch_W", "FM2D", "CT",
                                     "last_rev_change_pct", "blade_spread_pct", "step_to_step_rms_N")}, indent=1))
print("per-rev T:", ", ".join("%.2f" % r["T"] for r in per_rev))
