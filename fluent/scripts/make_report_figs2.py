"""Stage 2 figures that depend on the corrected power chain (blade pitching power included).
Design numbers: Git_files\\...\\docs\\research\\design_point.json (thrust band, mass);
power: Fluent F2ext at 2480 rpm (aero 217.3 W + pitching 43.2 W, 2D) x k_P band / 0.9 tare, numerical allowance 8.1 %."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

OUT = Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results\report_figs")
FLU, OF, GREEN, VERM, GREY, INK, MUTED = "#0072B2", "#E69F00", "#009E73", "#D55E00", "#6B6B6B", "#222222", "#555555"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": "#888888", "axes.grid": True,
                     "grid.color": "#E6E6E6", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 200,
                     "xtick.color": MUTED, "ytick.color": MUTED})

dp = json.loads(Path(r"D:\CYCLOROTOR_CLAUDE\Git_files\Cyclorotor-IITB-main\docs\research\design_point.json").read_text())
P2D = 217.3386 + 43.2043                      # F2ext revolutions 11-12, W (2D, span-scaled)
kP, NUM = (1.15, 1.35, 1.55), 1.081
Pc = P2D * kP[1] / 0.9
Plo, Phi = P2D * kP[0] / 0.9 / NUM, P2D * kP[2] / 0.9 * NUM
Tc, Tlo, Thi = dp["T_rated_N"], dp["T_lit_band_N"][0], dp["T_lit_band_N"][1]
W = dp["mass_g"] / 1000 * 9.80665
n = np.linspace(1700, 2700, 200)
s2, s3 = (n / 2480) ** 2, (n / 2480) ** 3

fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
a = ax[0]
a.fill_between(n, Tlo * s2, Thi * s2, color=FLU, alpha=0.15, lw=0, label="3D thrust band (design_point.json)")
a.plot(n, Tc * s2, color=FLU, lw=2, label="central 3D thrust")
a.axhline(10, color=INK, lw=1, ls="--")
a.axhline(2.5 * W, color=VERM, lw=1.2, ls="--")
a.text(1710, 10.15, "10 N (official)", fontsize=8, color=INK)
a.text(1710, 2.5 * W + 0.15, "T/W 2.5 at 505.1 g (%.2f N)" % (2.5 * W), fontsize=8, color=VERM)
a.plot([2480], [15.2697 * 0.95], "D", color=FLU, ms=7, mec="white", label="Fluent F2ext x k_T 0.95 (14.51 N)")
a.plot([2284], [12.9247 * 0.95], "o", color=FLU, ms=7, mfc="white", mew=2, label="Fluent F1 x 0.95 (2284 rpm)")
a.plot([2284], [13.01 * 0.95], "s", color=OF, ms=7, label="OpenFOAM x 0.95 (2284 rpm)")
a.axvline(2480, color=GREY, lw=1, ls=":")
a.set(xlabel="rotor speed (rpm)", ylabel="thrust, 3D (N)", ylim=(5, 19))
a.set_title("Thrust: 14.55 N at 2480 rpm (band %.2f-%.2f N)" % (Tlo, Thi), loc="left", fontsize=10, color=INK)
a.legend(loc="upper left", fontsize=7.5)
a = ax[1]
a.fill_between(n, Plo * s3, Phi * s3, color=VERM, alpha=0.13, lw=0, label="shaft power band (k_P 1.15-1.55, +/-8.1 %)")
a.plot(n, Pc * s3, color=VERM, lw=2, label="central shaft power incl. blade pitching")
a.plot(n, 217.3386 * kP[1] / 0.9 * s3, color=GREY, lw=1.3, ls="--", label="central, aero torque only (old basis)")
a.axvline(2480, color=GREY, lw=1, ls=":")
a.set(xlabel="rotor speed (rpm)", ylabel="shaft power, 3D (W)")
a.set_title("Shaft power: %.0f W central at 2480 rpm (%.0f-%.0f W)" % (Pc, Plo, Phi), loc="left", fontsize=10, color=INK)
a.legend(loc="upper left", fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "A1_thrust_power_vs_rpm.png")
plt.close(fig)

# power and signal flow (updated duty)
wm = 2480 * 5.5 * 2 * np.pi / 60
Qc, Qh = Pc / (0.95 * wm), Phi / (0.95 * wm)
KT = 60 / (2 * np.pi * 925)
Iph_c, Iph_h = Qc / KT + 1, Qh / KT + 1                 # motor phase (winding) current
Pel_c, Pel_h = Pc / 0.95 / 0.8, Phi / 0.95 / 0.8        # battery-side electrical power
Ib_c, Ib_h = Pel_c / 21, Pel_h / 21                     # battery current at 21 V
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
box(5.6, 3.9, 2.4, 1.0, "T-Motor V2812 KV925\n13 640 rpm\n%.3f / %.3f N m" % (Qc, Qh), VERM)
box(8.6, 3.9, 2.2, 1.0, "Gates 2MGT 12 mm, 130T\n16T / 88T = 5.5 : 1\nrotor 2480 rpm (cap)", VERM)
box(0.2, 2.0, 2.0, 0.9, "5 V / 6 V supply\n(vehicle / bench)", "#B8860B")
box(5.6, 2.0, 2.4, 0.9, "DRV8838 driver\n+ Pololu #5200 380:1\nencoder, about 11 g", FLU)
box(8.6, 2.0, 2.2, 0.9, "68T / 15T gear 4.53 : 1\nturntable -> eccentric pin", FLU)
box(2.8, 0.3, 2.2, 1.1, "Raspberry Pi Pico 2\nmodule controller (3 g)\nrpm loop + vector trim", FLU)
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
        "rpm_cmd from the |T| map; governor cap 2480 +/- 25 rpm", ha="center", fontsize=8.3, color=INK)
fig.savefig(OUT / "A2_power_signal_flow.png", bbox_inches="tight")
plt.close(fig)
print("Pc %.1f Plo %.1f Phi %.1f  Qmotor %.4f/%.4f  Iphase %.2f/%.2f  Pel %.1f/%.1f  Ibatt@21V %.2f/%.2f" % (
    Pc, Plo, Phi, Qc, Qh, Iph_c, Iph_h, Pel_c, Pel_h, Ib_c, Ib_h))
