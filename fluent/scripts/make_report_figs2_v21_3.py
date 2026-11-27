"""Stage 2 figures for the v21.3 report (27-11-2026). NEW files only (suffix _v21_3); the v21.1 figures are kept.
Design basis: cad/v21_3/design_point_v21_3.json in the cad-v21_3 clone (thrust 14.58 N, band 13.14-16.11 N at 2485 rpm,
expected build 535.7 g). Power basis at 2495 rpm: 411 W central, band 265-586 W, motor phase current 30.3 / 42.8 A
(OpenFOAM report section 8; cad/v21_2/CHANGES.md section 4; docs/report/v21_3_report_updates.md section 8).
Fluent points are the actual runs at their own speeds (F2ext 2480 rpm, F1 2284 rpm)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

OUT = Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results\report_figs")
F_A1 = OUT / "A1_thrust_power_vs_rpm_v21_3.png"
F_A2 = OUT / "A2_power_signal_flow_v21_3.png"
for p in (F_A1, F_A2):
    assert not p.exists(), "refusing to overwrite %s" % p
FLU, OF, GREEN, VERM, GREY, INK, MUTED = "#0072B2", "#E69F00", "#009E73", "#D55E00", "#6B6B6B", "#222222", "#555555"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": "#888888", "axes.grid": True,
                     "grid.color": "#E6E6E6", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 200,
                     "xtick.color": MUTED, "ytick.color": MUTED})

dp = json.loads(Path(r"D:\CYCLOROTOR_CLAUDE\Cyclorotor-IITB\cad\v21_3\design_point_v21_3.json").read_text())
Tc, Tlo, Thi = dp["T_rated_N"], dp["T_lit_band_N"][0], dp["T_lit_band_N"][1]
W = dp["mass_g"] / 1000 * 9.80665
NT, NP = 2485, 2495                     # thrust quoted at the lowest governed speed, power at the set-point
Pc, Plo, Phi = 411.0, 265.0, 586.0      # shaft W at 2495 rpm
P2D_F = 217.3386 + 43.2043              # Fluent F2ext, 2480 rpm, 2D (aero + pitching)
n = np.linspace(1700, 2700, 200)
s2, s3 = (n / NT) ** 2, (n / NP) ** 3

fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
a = ax[0]
a.fill_between(n, Tlo * s2, Thi * s2, color=FLU, alpha=0.15, lw=0, label="3D thrust band (design_point_v21_3.json)")
a.plot(n, Tc * s2, color=FLU, lw=2, label="central 3D thrust")
a.axhline(10, color=INK, lw=1, ls="--")
a.axhline(2.5 * W, color=VERM, lw=1.2, ls="--")
a.text(1710, 10.15, "10 N (official)", fontsize=8, color=INK)
a.text(1710, 2.5 * W + 0.15, "T/W 2.5 at %.1f g (%.2f N)" % (dp["mass_g"], 2.5 * W), fontsize=8, color=VERM)
a.plot([2480], [15.2697 * 0.95], "D", color=FLU, ms=7, mec="white", label="Fluent F2ext x k_T 0.95 (2480 rpm, 14.51 N)")
a.plot([2284], [12.9247 * 0.95], "o", color=FLU, ms=7, mfc="white", mew=2, label="Fluent F1 x 0.95 (2284 rpm)")
a.plot([2284], [13.01 * 0.95], "s", color=OF, ms=7, label="OpenFOAM x 0.95 (2284 rpm)")
a.axvspan(2485, 2505, color=GREY, alpha=0.18, lw=0)
a.set(xlabel="rotor speed (rpm)", ylabel="thrust, 3D (N)", ylim=(5, 19))
a.set_title("Thrust: %.2f N at %d rpm (band %.2f-%.2f N)" % (Tc, NT, Tlo, Thi), loc="left", fontsize=10, color=INK)
a.legend(loc="upper left", fontsize=7.3)
a = ax[1]
a.fill_between(n, Plo * s3, Phi * s3, color=VERM, alpha=0.13, lw=0, label="shaft power band (265-586 W at 2495 rpm)")
a.plot(n, Pc * s3, color=VERM, lw=2, label="central shaft power (v21.3 basis)")
a.plot([2480], [P2D_F * 1.35 / 0.9], "D", color=FLU, ms=7, mec="white",
       label="Fluent F2ext x k_P 1.35 / 0.9 (2480 rpm, %.0f W)" % (P2D_F * 1.35 / 0.9))
a.axvspan(2485, 2505, color=GREY, alpha=0.18, lw=0)
a.set(xlabel="rotor speed (rpm)", ylabel="shaft power, 3D (W)")
a.set_title("Shaft power: %.0f W central at %d rpm (%.0f-%.0f W)" % (Pc, NP, Plo, Phi), loc="left", fontsize=10, color=INK)
a.legend(loc="upper left", fontsize=7.3)
fig.tight_layout()
fig.savefig(F_A1)
plt.close(fig)

# power and signal flow at the v21.3 duty (values as quoted in the v21.3 basis)
Iph_c, Iph_h = 30.3, 42.8
Qc, Qh = 0.30, 0.43
Pel_c, Pel_h = 541, 771
Ib_c, Ib_h = Pel_c / 21, Pel_h / 21
fig, ax = plt.subplots(figsize=(11, 5.2))
ax.set_xlim(0, 11)
ax.set_ylim(0, 5.2)
ax.axis("off")


def box(x, y, w, h, txt, ec):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=8.6, color=INK)


def arrow(x0, y0, x1, y1, c, lab=None, dx=0, dy=0.12):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", color=c, lw=1.6))
    if lab:
        ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, lab, fontsize=7.8, color=c, ha="center")


box(0.2, 3.9, 2.0, 1.0, "6S LiPo / bench PSU\n21-25 V (off-module)\n%.0f W = 21 V x %.1f A\n(%.0f W, %.1f A edge)" %
    (Pel_c, Ib_c, Pel_h, Ib_h), VERM)
box(2.8, 3.9, 2.2, 1.0, "iFlight BLITZ E55\n55 A, BLHeli_32, 5.7 g\nin: battery %.1f / %.1f A\nout: phase %.1f / %.1f A" %
    (Ib_c, Ib_h, Iph_c, Iph_h), VERM)
box(5.6, 3.9, 2.4, 1.0, "T-Motor V2812 KV925\n13 720 rpm\n%.2f / %.2f N m" % (Qc, Qh), VERM)
box(8.6, 3.9, 2.2, 1.0, "Gates 2MGT 12 mm, 130T\n16T / 88T = 5.5 : 1\nrotor 2495 rpm (governed)", VERM)
box(0.2, 2.0, 2.0, 0.9, "6.0 V regulated\nactuator supply", "#B8860B")
box(5.6, 2.0, 2.4, 0.9, "DRV8838 driver\n+ Pololu #5200 380:1\nencoder, about 11 g", FLU)
box(8.6, 2.0, 2.2, 0.9, "68T / 15T gear 4.53 : 1\nturntable -> eccentric pin", FLU)
box(2.8, 0.3, 2.2, 1.1, "Raspberry Pi Pico 2\nmodule controller (3 g)\nrpm governor + vector trim", FLU)
box(0.2, 0.3, 2.0, 1.1, "Thrust command\n|T|, phi_T\n(vehicle FC)", "#7B3FA0")
box(5.6, 0.3, 2.4, 1.1, "Hall index on turntable\n(homing)", GREEN)
arrow(2.2, 4.4, 2.8, 4.4, VERM, "DC")
arrow(5.0, 4.4, 5.6, 4.4, VERM, "3-phase")
arrow(8.0, 4.4, 8.6, 4.4, VERM)
arrow(2.2, 2.45, 5.6, 2.45, "#B8860B", "gearmotor supply")
arrow(8.0, 2.45, 8.6, 2.45, INK)
arrow(3.9, 1.4, 3.9, 3.9, FLU, "throttle +\neRPM telemetry", dx=-0.75, dy=0.55)
arrow(5.0, 1.1, 5.6, 2.0, FLU, "PWM / dir,\nencoder", dx=-0.45, dy=0.25)
arrow(5.6, 0.85, 5.0, 0.85, GREEN, "index", dy=0.1)
arrow(2.2, 0.85, 2.8, 0.85, "#7B3FA0")
ax.text(5.5, 5.05, "Power (red), actuator supply (amber), signals (blue, green). eps_cmd = phi_desired - phi0(rpm); "
        "governor 2495 +/- 10 rpm (watchdog 2515)", ha="center", fontsize=8.3, color=INK)
fig.savefig(F_A2, bbox_inches="tight")
plt.close(fig)
print("wrote", F_A1, F_A2, "W %.4f N, T/W2.5 line %.2f N, Ib %.1f/%.1f A" % (W, 2.5 * W, Ib_c, Ib_h))
