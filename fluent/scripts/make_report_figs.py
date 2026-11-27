"""Figures for the OpenFOAM-vs-Fluent report and the Stage 2 report (Fluent campaign, 20-26 Nov 2026).
Data: fluent\\results\\*_cyclo_forces.csv and *_summary.json; OpenFOAM values from
Git_files\\Cyclorotor-IITB-main\\docs\\research\\CFD_results_v18.md (sections 1, 3.1, 3.2)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results")
OUT = R / "report_figs"
OUT.mkdir(exist_ok=True)
FLU, OF, GREEN, VERM, GREY = "#0072B2", "#E69F00", "#009E73", "#D55E00", "#6B6B6B"   # Okabe-Ito
INK, MUTED = "#222222", "#555555"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": "#888888",
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True,
                     "grid.color": "#E6E6E6", "grid.linewidth": 0.8, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 200})
rho, A = 1.2, 0.055

# OpenFOAM production run, 2284 rpm (CFD_results_v18.md 3.1 per-revolution thrust, 3.2 forces)
OF_REV_T = [2.44, 12.16, 10.64, 11.22, 11.92, 12.75, 12.89, 12.87, 12.83, 12.93, 13.01, 13.01]
OF_T, OF_P, OF_Q, OF_FM, OF_CT, OF_DIR = 13.01, 178.8, 0.7475, 0.722, 0.285, 80.9


def load(t):
    return np.genfromtxt(R / ("%s_cyclo_forces.csv" % t), delimiter=",", names=True)


def win(d, a, b):
    dt = np.diff(np.concatenate([[0.0], d["time_s"]]))
    k = (d["revs"] > a) & (d["revs"] <= b)
    mu = {c: np.sum(d[c][k] * dt[k]) / np.sum(dt[k]) for c in ("Fx_tot", "Fy_tot", "P_aero_W", "P_pitch_W")}
    T = float(np.hypot(mu["Fx_tot"], mu["Fy_tot"]))
    return T, mu["P_aero_W"], mu["P_pitch_W"], mu["P_aero_W"] + mu["P_pitch_W"]


def per_rev(d, n=12):
    return [win(d, k - 1, k) for k in range(1, n + 1)]


def fm(T, P):
    return T / P * np.sqrt(T / (2 * rho * A))


data = {t: load(t) for t in ("F1", "A_e14", "F2ext", "A_e13", "A_e15", "B_c60", "C_n5", "P_p33")}
summ = {t: json.loads((R / ("%s_summary.json" % t)).read_text()) for t in data}

# ---------- Figure C1: Fluent F1 vs OpenFOAM at 2284 rpm ----------
f1 = per_rev(data["F1"])
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1.35, 1]})
revs = np.arange(1, 13)
ax[0].plot(revs, [r[0] for r in f1], "-o", color=FLU, lw=2, ms=5, label="Ansys Fluent (F1)")
ax[0].plot(revs, OF_REV_T, "-s", color=OF, lw=2, ms=5, label="OpenFOAM (production)")
ax[0].axvspan(10.5, 12.5, color="#F2F2F2", zorder=0)
ax[0].text(11.5, 3.2, "averaging\nwindow", ha="center", color=MUTED, fontsize=8.5)
ax[0].set(xlabel="rotor revolution", ylabel="2D thrust per revolution (N)", ylim=(0, 15), xticks=revs)
ax[0].set_title("Thrust settles to the same level in both codes", loc="left", fontsize=10, color=INK)
ax[0].legend(loc="lower right")
T1, Pa1, Pp1, _ = win(data["F1"], 10, 12)
labels = ["Thrust", "Aero power", "Torque", "CT", "FM (aero)"]
fl = [T1, Pa1, Pa1 / (2284 * 2 * np.pi / 60), summ["F1"]["CT"], summ["F1"]["FM2D"]]
of = [OF_T, OF_P, OF_Q, OF_CT, OF_FM]
diff = [100 * (a - b) / b for a, b in zip(fl, of)]
y = np.arange(len(labels))[::-1]
ax[1].barh(y, diff, height=0.5, color=[FLU] * len(diff))
ax[1].axvline(0, color="#888888", lw=1)
for yi, d in zip(y, diff):
    ax[1].text(d + (0.25 if d >= 0 else -0.25), yi, "%+.1f %%" % d, va="center",
               ha="left" if d >= 0 else "right", color=INK, fontsize=9)
ax[1].set(yticks=y, yticklabels=labels, xlim=(-6, 6), xlabel="Fluent minus OpenFOAM (% of OpenFOAM)")
ax[1].set_title("Difference, revolutions 11-12 (2284 rpm)", loc="left", fontsize=10, color=INK)
ax[1].grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig(OUT / "C1_fluent_vs_openfoam.png")
plt.close(fig)

# ---------- Figure C2: rpm scaling check ----------
Te, Pae, Ppe, Pte = win(data["A_e14"], 10, 12)
Tf, Paf, Ppf, Ptf = win(data["F2ext"], 10, 12)
n = np.linspace(1800, 2600, 100)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
for a, key, of_val, unit, ex in ((ax[0], 0, OF_T, "2D thrust (N)", 2), (ax[1], 1, OF_P, "2D aero power Mz x omega (W)", 3)):
    a.plot(n, of_val * (n / 2284) ** ex, color=OF, lw=1.5, ls="--", label="OpenFOAM scaled by rpm^%d" % ex)
    a.plot([2284], [of_val], "s", color=OF, ms=8, label="OpenFOAM, 2284 rpm")
    a.plot([2284], [[T1, Pa1][key]], "o", color=FLU, ms=8, mfc="white", mew=2, label="Fluent F1, 2284 rpm (1 deg step)")
    a.plot([2480], [[Te, Pae][key]], "o", color=FLU, ms=8, mfc="white", mew=2, label="Fluent A_e14, 2480 rpm (1 deg step)")
    a.plot([2480], [[Tf, Paf][key]], "D", color=FLU, ms=7, label="Fluent F2ext, 2480 rpm (0.5 deg step)")
    a.set(xlabel="rotor speed (rpm)", ylabel=unit)
ax[0].set_title("Thrust follows rpm^2", loc="left", fontsize=10, color=INK)
ax[1].set_title("Aero power follows rpm^3", loc="left", fontsize=10, color=INK)
ax[0].legend(loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "C2_rpm_scaling.png")
plt.close(fig)

# ---------- Figure C3: time-step check (fine vs fast) ----------
fe, fa = per_rev(data["F2ext"]), per_rev(data["A_e14"])
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
for a, k, lab in ((ax[0], 0, "2D thrust per revolution (N)"), (ax[1], 3, "total power per revolution (W)")):
    a.plot(revs[1:], [r[k] for r in fe][1:], "-D", color=FLU, lw=2, ms=5, label="0.5 deg per step, 12 iterations (F2ext)")
    a.plot(revs[1:], [r[k] for r in fa][1:], "-o", color=GREEN, lw=2, ms=5, label="1 deg per step, 8 iterations (A_e14)")
    a.set(xlabel="rotor revolution", ylabel=lab, xticks=revs[1:])
ax[0].set_title("Halving the time step changes thrust by 0.8 %", loc="left", fontsize=10, color=INK)
ax[1].set_title("and total power by 1.9 % (revolutions 11-12)", loc="left", fontsize=10, color=INK)
ax[0].legend(loc="lower right", fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "C3_time_step_check.png")
plt.close(fig)

# ---------- Figure D1: Fluent design studies at 2480 rpm ----------
cases = [("A_e13", "e\n13 mm"), ("A_e14", "FINAL\ne 14 mm"), ("A_e15", "e\n15 mm"),
         ("B_c60", "chord\n60 mm"), ("C_n5", "5\nblades"), ("P_p33", "pivot\n33 %")]
vals = []
for t, _ in cases:
    end = 9 if t == "P_p33" else 12
    T, Pa, Pp, Pt = win(data[t], end - 2, end)
    vals.append((T, Pt, fm(T, Pt)))
fig, ax = plt.subplots(1, 3, figsize=(11, 3.9))
x = np.arange(len(cases))
cols = [GREY, FLU, GREY, GREY, GREY, GREY]
for a, k, lab, fmt in ((ax[0], 0, "2D thrust (N)", "%.2f"), (ax[1], 1, "total power incl. pitching (W)", "%.0f"),
                       (ax[2], 2, "figure of merit incl. pitching", "%.3f")):
    b = a.bar(x, [v[k] for v in vals], width=0.62, color=cols)
    for xi, v in zip(x, vals):
        a.text(xi, v[k] * 1.01, fmt % v[k], ha="center", va="bottom", fontsize=8, color=INK)
    a.set(xticks=x, ylabel=lab)
    a.set_xticklabels([c[1] for c in cases], fontsize=8)
    a.grid(axis="x", visible=False)
    lo = min(v[k] for v in vals)
    a.set_ylim(0 if k < 2 else 0.55, max(v[k] for v in vals) * (1.25 if k == 0 else 1.12))
ax[0].axhline(13.76, color=VERM, lw=1.2, ls="--", label="2D thrust for T/W 2.5 (k_T 0.90, 505.1 g)")
ax[0].legend(loc="upper left", fontsize=7.5, bbox_to_anchor=(0.0, 1.02))
ax[0].set_title("Thrust", loc="left", fontsize=10, color=INK)
ax[1].set_title("Power", loc="left", fontsize=10, color=INK)
ax[2].set_title("Efficiency", loc="left", fontsize=10, color=INK)
fig.suptitle("Fluent design studies at 2480 rpm (revolutions 11-12; pivot 33 % run: revolutions 8-9)",
             x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout()
fig.savefig(OUT / "D1_design_studies.png")
plt.close(fig)

print(json.dumps({"F1_rev11_12": [T1, Pa1, Pp1], "A_e14": [Te, Pae, Ppe, Pte], "F2ext": [Tf, Paf, Ppf, Ptf],
                  "studies": {c[0]: v for c, v in zip(cases, vals)}}, indent=1))
