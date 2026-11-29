"""Post-process one Fluent wind case (28-11-2026): python post_wind.py <case folder> [--hover <summary.json>]
Writes into the case folder: forces.csv, summary.md, summary.json, thrust_per_rev.png, residuals.png.
Conventions (AXES.md): t = thrust axis of the hover run, n = t turned +90 deg; forces x 0.25 m span (2D -> module
section); 3D thrust = axial force x 0.95 (band x 0.90 / x 1.00); shaft power = (P_aero + P_pitch) x k_P 1.35 / 0.9 (as the report; pitch added 28-11-2026).
Means are time-weighted over revolutions 11-12 after the 1-revolution spin-up (post_cyclo.py)."""
import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
T_DEG = 11.47
ap = argparse.ArgumentParser()
ap.add_argument("case")
ap.add_argument("--hover", default=str(RES / "WIND0_HOVER_summary.json"), help="hover summary for the comparison")
ap.add_argument("--rpm", type=float, default=None)
a = ap.parse_args()
C = Path(a.case).resolve()
info = json.loads((C / "case.json").read_text()) if (C / "case.json").exists() else {}
ri = json.loads((C / "run_info.json").read_text())
tag, rpm = ri["tag"], a.rpm or ri["rpm"]

# 1. merge the parts and run the standard post-processor (writes results/<tag>_summary.json and _cyclo_forces.csv)
subprocess.run([sys.executable, "-I", "-B", str(RES / "merge_parts.py"), str(C)], check=True, stdout=subprocess.DEVNULL)
merged = C / ("cyclo_forces_%s.out" % C.name)     # merge_parts.py names the file after the FOLDER (fix 28-11-2026)
subprocess.run([sys.executable, "-I", "-B", str(RES / "post_cyclo.py"), str(merged),
                "--rpm", str(rpm), "--ramp", str(ri["ramp"]), "--tag", tag], check=True, stdout=subprocess.DEVNULL)
S = json.loads((RES / ("%s_summary.json" % tag)).read_text())
D = np.genfromtxt(RES / ("%s_cyclo_forces.csv" % tag), delimiter=",", names=True)

t_ = np.array([math.cos(math.radians(T_DEG)), math.sin(math.radians(T_DEG))])
n_ = np.array([-t_[1], t_[0]])
nrev = S["complete_revs"]
m = (D["revs"] > nrev - 2) & (D["revs"] <= nrev)
dt = np.diff(np.concatenate([[0.0], D["time_s"]]))
w = dt[m] / dt[m].sum()
Fx, Fy = D["Fx_tot"], D["Fy_tot"]
ax_ = Fx * t_[0] + Fy * t_[1]              # instantaneous force along t
lat = Fx * n_[0] + Fy * n_[1]
mFx, mFy = float(np.sum(Fx[m] * w)), float(np.sum(Fy[m] * w))
A, L = mFx * t_[0] + mFy * t_[1], mFx * n_[0] + mFy * n_[1]
res = dict(case=info.get("case"), name=info.get("name"), wind=info.get("wind_vector_m_s"), rpm=rpm, tag=tag,
           axial_N=A, lateral_N=L, resultant_N=math.hypot(mFx, mFy),
           angle_from_x_deg=math.degrees(math.atan2(mFy, mFx)), angle_from_t_deg=math.degrees(math.atan2(L, A)),
           axial_inst_mean_N=float(np.sum(ax_[m] * w)), axial_min_N=float(ax_[m].min()), axial_max_N=float(ax_[m].max()),
           axial_rms_N=float(math.sqrt(np.sum((ax_[m] - np.sum(ax_[m] * w)) ** 2 * w))),
           torque_Nm=S["torque_Nm"], P_aero_W=S["P_aero_W"], P_pitch_W=S["P_pitch_W"],
           shaft_power_W=(S["P_aero_W"] + S["P_pitch_W"]) * 1.35 / 0.9, thrust3D_N=0.95 * A, thrust3D_band_N=[0.90 * A, 1.00 * A],
           last_rev_change_pct=S["last_rev_change_pct"], per_rev=S["per_rev"], revs_averaged=[nrev - 1, nrev])
# per-revolution AXIAL (along t) and lateral means (29-11-2026): 'settled' is judged on the axial force (the thrust);
# last_rev_change_pct above comes from post_cyclo.py and is the resultant |F|.
res["axial_per_rev_N"], res["lateral_per_rev_N"] = {}, {}
for k in range(1, nrev + 1):
    mk = (D["revs"] > k - 1) & (D["revs"] <= k)
    wk = dt[mk] / dt[mk].sum()
    res["axial_per_rev_N"][k] = float(np.sum(ax_[mk] * wk))
    res["lateral_per_rev_N"][k] = float(np.sum(lat[mk] * wk))
res["axial_last_rev_change_pct"] = 100 * (res["axial_per_rev_N"][nrev] / res["axial_per_rev_N"][nrev - 1] - 1)
# per-blade mean force over the LAST revolution (crosswind cases: how the load moves between blades)
m1 = (D["revs"] > nrev - 1) & (D["revs"] <= nrev)
w1 = dt[m1] / dt[m1].sum()
res["blades_last_rev"] = {}
for j in range(1, 5):
    bx, by = float(np.sum(D["Fx_b%d" % j][m1] * w1)), float(np.sum(D["Fy_b%d" % j][m1] * w1))
    res["blades_last_rev"][j] = dict(Fx_N=bx, Fy_N=by, along_t_N=bx * t_[0] + by * t_[1], along_n_N=bx * n_[0] + by * n_[1],
                                     magnitude_N=math.hypot(bx, by))
hov = Path(a.hover)
if hov.exists() and hov.resolve() != (RES / ("%s_summary.json" % tag)).resolve():
    H = json.loads(hov.read_text())
    hA = H["Fx_N"] * t_[0] + H["Fy_N"] * t_[1]
    res["hover"] = dict(file=hov.name, rpm=H["rpm"], axial_N=hA, P_aero_W=H["P_aero_W"],
                        d_axial_pct=100 * (A / hA - 1), d_power_pct=100 * (S["P_aero_W"] / H["P_aero_W"] - 1))
(C / "summary.json").write_text(json.dumps(res, indent=1))

# 2. forces.csv: blades only (the 'tot' columns are blades + shaft, as the report definitions)
cols = ["time_s", "rotor_deg"] + ["Fx_b%d" % j for j in range(1, 5)] + ["Fy_b%d" % j for j in range(1, 5)] + \
       ["Fx_tot", "Fy_tot", "Mz_tot", "P_aero_W", "P_pitch_W"]
np.savetxt(C / "forces.csv", np.column_stack([D[c] for c in cols] + [ax_, lat]), delimiter=",", fmt="%.8g",
           header=",".join(cols + ["F_along_t", "F_along_n"]), comments="")

# 3. plots
pr = S["per_rev"]
fig, axp = plt.subplots(figsize=(6.4, 3.4))
axp.plot(list(res["axial_per_rev_N"]), list(res["axial_per_rev_N"].values()), "o-", color="#0072B2",
         label="thrust = force along t, per revolution (2D x 0.25 m)")
axp.plot([r["rev"] for r in pr], [r["T"] for r in pr], ".:", color="#888888", lw=1, label="resultant abs(F), for reference")
axp.axvspan(nrev - 1.5, nrev + 0.5, color="#888888", alpha=0.15, lw=0, label="averaged")
if "hover" in res:
    axp.axhline(res["hover"]["axial_N"], color="#D55E00", ls="--", lw=1.2, label="hover, along t")
axp.set(xlabel="revolution", ylabel="thrust (N)", title="%s: thrust per revolution" % (info.get("name") or tag))
axp.legend(fontsize=7.5, frameon=False)
fig.tight_layout()
fig.savefig(C / "thrust_per_rev.png", dpi=160)
plt.close(fig)

rows = []
for p in sorted(C.glob("part[0-9][0-9].trn")):
    for line in p.read_text(errors="ignore").splitlines():
        tok = line.split()
        if len(tok) >= 7 and tok[0].isdigit() and re.match(r"^\d\.\d+e[+-]\d+$", tok[1]):
            rows.append([int(tok[0])] + [float(x) for x in tok[1:6]])
if rows:
    R = np.array(rows)
    fig, axr = plt.subplots(figsize=(6.4, 3.4))
    for k, lab in enumerate(["continuity", "x-velocity", "y-velocity", "k", "omega"]):
        axr.semilogy(R[:, 0], R[:, k + 1], lw=0.6, label=lab)
    axr.set(xlabel="iteration", ylabel="scaled residual", title="%s: residuals (8 iterations per time step)" % (info.get("name") or tag))
    axr.legend(fontsize=7, frameon=False, ncol=5)
    fig.tight_layout()
    fig.savefig(C / "residuals.png", dpi=160)
    plt.close(fig)

# 4. summary.md
L_ = ["# Wind case %s: %s" % (info.get("case", "?"), info.get("name", tag)), "",
      "%s. Wind vector %s m/s (%.2f° from +x); %g rpm, 1°/step × 8 iterations, revolutions %d–%d averaged. "
      "Files: `forces.csv` (per step), `summary.json`, `../../results/%s_summary.json`." % (
          info.get("meaning", ""), info.get("wind_vector_m_s"), info.get("wind_angle_deg_from_x", float("nan")), rpm,
          nrev - 1, nrev, tag), "",
      "| Quantity | Value |", "|---|---|",
      "| Force along t (axial, thrust) | %.3f N (2D × 0.25 m) |" % A,
      "| Force along n (lateral) | %+.3f N |" % L,
      "| Resultant, angle from t | %.3f N, %+.2f° |" % (res["resultant_N"], res["angle_from_t_deg"]),
      "| Axial force per step: mean / min / max / RMS | %.2f / %.2f / %.2f / %.2f N |" % (
          res["axial_inst_mean_N"], res["axial_min_N"], res["axial_max_N"], res["axial_rms_N"]),
      "| 3D thrust (× 0.95; band × 0.90–1.00) | **%.2f N** (%.2f–%.2f N); %s 10 N |" % (
          0.95 * A, 0.90 * A, A, "above" if 0.90 * A > 10 else ("central above" if 0.95 * A > 10 else "BELOW")),
      "| Torque about the rotor axis | %.4f N·m |" % S["torque_Nm"],
      "| Aero power / blade pitching power | %.1f W / %.1f W (2D) |" % (S["P_aero_W"], S["P_pitch_W"]),
      "| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | %.0f W |" % res["shaft_power_W"],
      "| Last-revolution change: axial (thrust) / resultant abs(F) | **%+.2f %%** / %+.2f %% |" % (
          res["axial_last_rev_change_pct"], S["last_rev_change_pct"])]
L_ += ["", "Per-revolution means, last 5 revolutions (2D × 0.25 m):", "",
       "| Revolution | " + " | ".join(str(k) for k in range(max(1, nrev - 4), nrev + 1)) + " |",
       "|---" * (min(5, nrev) + 1) + "|",
       "| Axial (thrust), N | " + " | ".join("%.2f" % res["axial_per_rev_N"][k] for k in range(max(1, nrev - 4), nrev + 1)) + " |",
       "| Lateral, N | " + " | ".join("%+.2f" % res["lateral_per_rev_N"][k] for k in range(max(1, nrev - 4), nrev + 1)) + " |"]
if "hover" in res:
    L_ += ["| Against hover (%s, %g rpm): axial / aero power | %+.1f %% / %+.1f %% |" % (
        res["hover"]["file"], res["hover"]["rpm"], res["hover"]["d_axial_pct"], res["hover"]["d_power_pct"])]
L_ += ["", "Mean force per blade over the last revolution (revolution %d; 2D × 0.25 m):" % nrev, "",
       "| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |", "|---|---|---|---|---|---|"]
L_ += ["| %d | %.3f | %.3f | %.3f | %+.3f | %.3f |" % (j, b["Fx_N"], b["Fy_N"], b["along_t_N"], b["along_n_N"], b["magnitude_N"])
       for j, b in res["blades_last_rev"].items()]
L_ += ["", "![thrust per revolution](thrust_per_rev.png)", "", "![residuals](residuals.png)", "",
       "Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last "
       "revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: link _to be added_.", ""]
(C / "summary.md").write_text("\n".join(L_), encoding="utf-8")
print("%s: axial %.3f N (3D %.2f), lateral %+.3f N, P_aero %.1f W%s" % (
    tag, A, 0.95 * A, L, S["P_aero_W"],
    ", vs hover %+.1f %% / %+.1f %%" % (res["hover"]["d_axial_pct"], res["hover"]["d_power_pct"]) if "hover" in res else ""))
