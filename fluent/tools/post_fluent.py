"""Post-process cyclo_forces.csv written by the Fluent UDF (fluent/udf/cyclo_udf.c).

Same definitions as tools/cfd/post_forces.py (OpenFOAM), so the two codes compare 1:1:
  - Fluent 2D forces are per metre of depth (reference depth 1 m); scaled x 0.250 to the blade span
    -> "2D-equivalent" thrust (infinite span; the 2D->3D band of CFD_results_v18.md s5 still applies)
  - T = |mean(F_total)| over the last REVS_AVG revolutions, time-weighted
  - direction = atan2(Fx, Fy) in degrees
  - P = |mean(Mz_total) * Omega|, FM = T^1.5 / sqrt(2 rho A) / P with A = 2 R b
Usage: python fluent/tools/post_fluent.py cyclo_forces.csv [--revs_avg 2] [--rpm 2480] [--plot out.png]
"""
import argparse
import csv
import json
import math

ap = argparse.ArgumentParser()
ap.add_argument("csv")
ap.add_argument("--revs_avg", type=float, default=2.0)
ap.add_argument("--rpm", type=float, default=2480.0)
ap.add_argument("--span3d", type=float, default=0.250)
ap.add_argument("--depth", type=float, default=1.0, help="Fluent reference depth (m)")
ap.add_argument("--plot", default=None)
a = ap.parse_args()
omega = a.rpm * 2 * math.pi / 60
period = 2 * math.pi / omega
scale = a.span3d / a.depth

rows = {}
with open(a.csv) as fh:
    for r in csv.DictReader(fh):
        rows[round(float(r["time"]), 12)] = {k: float(v) for k, v in r.items()}   # restarts: keep last
rows = [rows[k] for k in sorted(rows)]
t = [r["time"] for r in rows]


def total(r, c):
    return sum(r["%s%d" % (c, j)] for j in range(1, 5)) + r[c + "_shaft"]


def tmean(get, t0, t1):
    num = den = 0.0
    for i in range(1, len(rows)):
        if t0 < t[i] <= t1 + 1e-12:
            w = t[i] - t[i - 1]
            num += w * get(rows[i]); den += w
    return num / den if den > 0 else float("nan")


tend = t[-1]
t0 = tend - a.revs_avg * period
Fx = tmean(lambda r: total(r, "fx"), t0, tend) * scale
Fy = tmean(lambda r: total(r, "fy"), t0, tend) * scale
Mz = tmean(lambda r: total(r, "mz"), t0, tend) * scale
T, P = math.hypot(Fx, Fy), abs(Mz * omega)
A = 2 * 0.110 * a.span3d
FM = T ** 1.5 / math.sqrt(2 * 1.2 * A) / P if P > 0 else float("nan")
per_rev_T, per_rev_P = [], []
k = 0
while (k + 1) * period <= tend + 1e-12:
    fx = tmean(lambda r: total(r, "fx"), k * period, (k + 1) * period) * scale
    fy = tmean(lambda r: total(r, "fy"), k * period, (k + 1) * period) * scale
    mz = tmean(lambda r: total(r, "mz"), k * period, (k + 1) * period) * scale
    per_rev_T.append(round(math.hypot(fx, fy), 3)); per_rev_P.append(round(abs(mz * omega), 2))
    k += 1
blades = []
for j in range(1, 5):
    blades.append((round(tmean(lambda r: r["fx%d" % j], t0, tend) * scale, 3),
                   round(tmean(lambda r: r["fy%d" % j], t0, tend) * scale, 3)))
res = dict(rpm=a.rpm, simulated_revs=round(tend / period, 2), avg_revs=a.revs_avg, T2D_N=round(T, 2),
           Fx_N=round(Fx, 2), Fy_N=round(Fy, 2), direction_deg=round(math.degrees(math.atan2(Fx, Fy)), 1),
           Mz_Nm=round(Mz, 4), P_aero_W=round(P, 1), power_loading_N_per_W=round(T / P, 4) if P else None,
           FM2D=round(FM, 3), per_rev_T=per_rev_T, per_rev_P=per_rev_P, blade_mean_force_N=blades,
           openfoam_reference=dict(note="OpenFOAM og_prod at 2284 rpm scaled to this rpm (T ~ n^2, P ~ n^3)",
                                   T2D_N=round(13.01 * (a.rpm / 2284) ** 2, 2), P_aero_W=round(178.8 * (a.rpm / 2284) ** 3, 1),
                                   direction_deg=80.9, FM2D=0.723))
if len(per_rev_T) >= 2 and per_rev_T[-2]:
    res["last_cycle_change_pct"] = round(100 * (per_rev_T[-1] - per_rev_T[-2]) / per_rev_T[-2], 2)
print(json.dumps(res, indent=1))

if a.plot:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rev = [x / period for x in t]
    fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    ax[0].plot(rev, [total(r, "fx") * scale for r in rows], lw=0.6, label="Fx total")
    ax[0].plot(rev, [total(r, "fy") * scale for r in rows], lw=0.6, label="Fy total")
    ax[0].set_ylabel("force (N, 250 mm span)"); ax[0].legend()
    ax[1].plot(rev, [total(r, "mz") * scale * omega for r in rows], lw=0.6, color="C3")
    ax[1].set_ylabel("aero power (W)")
    for j in range(1, 5):
        ax[2].plot(rev, [r["pitch%d_deg" % j] for r in rows], lw=0.8, label="blade %d" % j)
    ax[2].set_ylabel("pitch (deg)"); ax[2].set_xlabel("revolutions"); ax[2].legend(ncol=4)
    fig.tight_layout(); fig.savefig(a.plot, dpi=130)
    print("wrote", a.plot)
