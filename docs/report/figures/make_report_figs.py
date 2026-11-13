"""Report figures for Stage2_report.md (screening data only; no new analysis).
Run: python docs/report/figures/make_report_figs.py   (from the repo root, < 5 s)
Inputs: docs/research/figures/comparison_charts/campbell_v16_core6.csv and numbers quoted
from CFD_results_v16.md section 7, kinematics_vectoring_report.md section 4.4,
component_selection.md section 7 and mass_ledger_v18.md section 5."""
import os, csv
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
g = 9.80665
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 150})

# R1 thrust vs rpm band ------------------------------------------------------
rpm = np.linspace(1700, 2500, 200)
T2D_1880 = 8.38                      # B0, CFD_results_v16 table (2D, b = 250 mm)
s = (rpm / 1880.0) ** 2
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.fill_between(rpm, T2D_1880 * 0.80 * s, T2D_1880 * 1.00 * s, color="#9ec5e8", alpha=.6,
                label="CFD 2D x k_T 0.80-1.00 (wide band, CFD_methodology s4)")
ax.fill_between(rpm, T2D_1880 * 0.95 * s, T2D_1880 * 0.99 * s, color="#2b6cb0", alpha=.6,
                label="CFD 2D x k_T 0.95-0.99 (CFD_results_v16)")
lom = np.array([12.5, 13.62]) * 0.95, np.array([12.5, 13.62]) * 0.99
ax.errorbar([2290], [(11.8 + 13.5) / 2], yerr=[[(13.5 - 11.8) / 2], [(13.5 - 11.8) / 2]], fmt="s",
            color="#c05621", capsize=4, label="LOM-1 converged, 3D 11.8-13.5 N")
for y, t in ((10, "10 N (official)"), (12, "12 N (rated)")):
    ax.axhline(y, ls="--", color="k", lw=.8); ax.text(1710, y + .15, t, fontsize=8)
ax.axvline(2290, color="grey", lw=.8, ls=":"); ax.text(2295, 6.3, "rated 2290", fontsize=8, color="grey")
ax.axvspan(2400, 2500, color="#f6ad55", alpha=.2); ax.text(2405, 6.3, "outside analysed\nvibration band", fontsize=7)
ax.set_xlabel("rotor speed (rpm)"); ax.set_ylabel("3D thrust (N)"); ax.set_ylim(6, 16)
ax.legend(fontsize=7, loc="upper left"); fig.tight_layout()
fig.savefig(os.path.join(HERE, "r1_thrust_band.png"), dpi=200); plt.close(fig)

# R2 T/W vs module mass -------------------------------------------------------
m = np.linspace(440, 500, 100)
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for T, c in ((10, "#999"), (12, "#2b6cb0"), (13.2, "#2f855a")):
    ax.plot(m, T / (m / 1000 * g), color=c, label=f"T = {T} N")
ax.axhline(2.5, color="r", lw=1); ax.text(441, 2.52, "T/W = 2.5 (official, strict >)", color="r", fontsize=8)
pts = [(460.9, "CAD v18 460.9 g"), (476.7, "v19 projected\n476.7 g (BOM rev. 2)"),
       (491.2, "as-built estimate\n491.2 g")]
for mm, t in pts:
    ax.plot(mm, 12 / (mm / 1000 * g), "ko", ms=4)
    ax.annotate(t, (mm, 12 / (mm / 1000 * g)), textcoords="offset points", xytext=(4, 6), fontsize=7)
ax.axvspan(476.7, 491.2, color="#bee3f8", alpha=.5)
ax.set_xlabel("complete module mass (g)"); ax.set_ylabel("T/W"); ax.set_ylim(2.0, 3.2)
ax.legend(fontsize=7, loc="upper right"); fig.tight_layout()
fig.savefig(os.path.join(HERE, "r2_tw_vs_mass.png"), dpi=200); plt.close(fig)

# R3 Campbell (stationary-frame images, 6 mm spider core) ----------------------
rows = list(csv.DictReader(open(os.path.join(ROOT, "docs/research/figures/comparison_charts/campbell_v16_core6.csv"))))
r = np.array([float(x["rpm"]) for x in rows])
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for k in range(1, 9):
    ax.plot(r, [float(x[f"f{k}_stat"]) for x in rows], "o", color="#4a5568", ms=3, label="cage modes (FEA)" if k == 1 else None)
rr = np.linspace(1400, 2500, 50)
for n, c in ((1, "#c05621"), (2, "#d69e2e"), (4, "#2b6cb0")):
    ax.plot(rr, n * rr / 60, color=c, lw=1.4, label=f"{n}P")
for f, t in ((57.9, "frame 57.9"), (114, "frame 114"), (172, "frame 172")):
    ax.axhline(f, color="#38a169", lw=.8, ls="--"); ax.text(2420, f + 2, t, fontsize=7, color="#38a169")
ax.axvspan(1700, 2400, color="#e2e8f0", alpha=.6); ax.axvline(2284, color="k", ls=":", lw=.8)
ax.set_xlabel("rotor speed (rpm)"); ax.set_ylabel("frequency, stationary frame (Hz)")
ax.set_ylim(0, 350); ax.set_xlim(1400, 2500); ax.legend(fontsize=7, loc="upper left")
ax.set_title("Cage modes (grey, campbell_v16_core6.csv) vs excitation; frame modes from FEA s4", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "r3_campbell.png"), dpi=200); plt.close(fig)
print("ok")
