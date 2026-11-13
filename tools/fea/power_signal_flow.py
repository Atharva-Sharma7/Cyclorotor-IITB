"""Power and signal flow of the CycloProp module (component_selection.md) -> PNG.
Usage: python tools/fea/power_signal_flow.py  ->  docs/research/figures/workflow/power_signal_flow.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

OUT = Path(__file__).resolve().parents[2] / "docs" / "research" / "figures" / "workflow"
OUT.mkdir(parents=True, exist_ok=True)
INK, INK2, SURF, BOX = "#0b0b0b", "#52514e", "#fcfcfb", "#f0efec"
POWER, SIGNAL, MECH = "#eb6834", "#2a78d6", "#1baf7a"

fig, ax = plt.subplots(figsize=(12, 6.8), facecolor=SURF)
ax.set_facecolor(SURF); ax.set_xlim(0, 120); ax.set_ylim(0, 68); ax.axis("off")


def box(x, y, w, h, title, sub, off=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                fc=SURF if off else BOX, ec=INK2, lw=1.0, ls="--" if off else "-"))
    ax.text(x + w / 2, y + h - 2.2, title, ha="center", va="top", fontsize=9.5, color=INK, weight="bold")
    ax.text(x + w / 2, y + h - 5.4, sub, ha="center", va="top", fontsize=7.6, color=INK2, linespacing=1.35)


def arrow(p, q, kind, label=None, lpos=0.5, dy=1.2, both=False, rad=0.0):
    col, ls = {"power": (POWER, "-"), "signal": (SIGNAL, "--"), "mech": (MECH, ":")}[kind]
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>" if both else "-|>", mutation_scale=11, color=col,
                                 lw=2.0, ls=ls, connectionstyle="arc3,rad=%g" % rad))
    if label:
        x, y = p[0] + (q[0] - p[0]) * lpos, p[1] + (q[1] - p[1]) * lpos
        ax.text(x, y + dy, label, ha="center", va="bottom", fontsize=7.4, color=INK,
                bbox=dict(fc=SURF, ec="none", pad=0.6))


NL = "\n"
# off-module (vehicle / bench)
box(2, 50, 20, 13, "6S LiPo (off-module)", "22.2 V nom., ≈ 12.5 A at rated" + NL + "(17 A at the e = 15 slot)", off=True)
box(2, 30, 20, 13, "Vehicle FC / bench PC", "thrust magnitude + direction" + NL + "command; arming; logging", off=True)
box(2, 4, 20, 14, "Vehicle 5 V BEC", "5 V, ≥ 3 A" + NL + "servo + controller", off=True)
# module
box(32, 50, 20, 13, "Kill switch + fuse", "arming interlock," + NL + "XT60, 30 A fuse")
box(60, 50, 21, 13, "ESC Holybro Tekko32", "F4 45A, AM32, 5.8 g" + NL + "+ ≥ 35 V low-ESR cap")
box(92, 50, 24, 13, "Motor T-Motor V2812", "KV925, 78.6 g" + NL + "10 305 rpm, 0.22 N·m, ≈ 22 A")
box(92, 30, 24, 13, "GT2/GT3 9 mm belt", "72T / 16T = 4.5 : 1" + NL + "rotor 2290 rpm, 0.93 N·m")
box(60, 30, 21, 13, "Controller: Pico 2", "RP2350: PIO DShot600 (bidir.)," + NL + "UART half-duplex, GPIO")
box(60, 4, 21, 14, "Servo XL330-M288-T", "5 V, multi-turn, 12-bit encoder" + NL + "m 0.8 68T/15T = 4.53 : 1")
box(92, 4, 24, 14, "Turntable + eccentric", "thrust direction = turntable" + NL + "angle + φ₀ (≈ +0.5°, trim)")
box(33, 21, 18, 9, "Hall index sensor", "A3144 / DRV5032" + NL + "(+ rotor 1/rev, optional)")

# power
arrow((22, 56.5), (32, 56.5), "power", "22.2 V DC")
arrow((52, 56.5), (60, 56.5), "power", "22.2 V DC")
arrow((81, 56.5), (92, 56.5), "power", "3-phase, ≈ 22 A")
arrow((22, 8), (60, 8), "power", "5 V servo supply", lpos=0.5, dy=0.5)
ax.add_patch(FancyArrowPatch((27, 8), (60, 32), arrowstyle="-|>", mutation_scale=11, color=POWER, lw=2.0,
                             connectionstyle="angle,angleA=90,angleB=0,rad=3"))
ax.text(26, 16, "5 V", fontsize=7.4, color=INK, ha="right")
# mechanical
arrow((104, 50), (104, 43), "mech", "shaft", lpos=0.5, dy=-0.6)
arrow((104, 30), (104, 18), "mech", "rotor", lpos=0.5, dy=-0.6)
arrow((81, 9), (92, 9), "mech", "pinion", dy=0.8)
# signals
arrow((70.5, 43), (70.5, 50), "signal", "DShot600 throttle →" + NL + "← eRPM, current, temp", lpos=0.5, dy=-2.6, both=True)
arrow((70.5, 30), (70.5, 18), "signal", "Protocol 2.0 TTL: goal pos. →" + NL + "← position, load, temp", lpos=0.5, dy=-2.4, both=True)
arrow((22, 38), (60, 38), "signal", "UART / USB: T, φ command → ← telemetry", lpos=0.5, dy=0.6, both=True)
arrow((51, 27), (60, 31.5), "signal", "home", lpos=0.35, dy=0.4)
arrow((96, 18.4), (51, 24.5), "signal", None)
ax.text(88, 22.0, "magnet in turntable", fontsize=7.2, color=INK2, ha="center")

ax.legend(handles=[Line2D([], [], color=POWER, lw=2, ls="-", label="power"),
                   Line2D([], [], color=SIGNAL, lw=2, ls="--", label="signal / data"),
                   Line2D([], [], color=MECH, lw=2, ls=":", label="mechanical drive"),
                   Line2D([], [], color=INK2, lw=1, ls="--", label="off-module (not in module mass)")],
          loc="lower right", bbox_to_anchor=(1.0, -0.06), frameon=False, fontsize=8, labelcolor=INK, ncol=4)
ax.text(1, 66.5, "CycloProp module: power and signal flow (selection 2026-11-12, component_selection.md)",
        fontsize=11, color=INK, weight="bold")
fig.tight_layout()
fig.savefig(OUT / "power_signal_flow.png", dpi=170)
print(OUT / "power_signal_flow.png")
