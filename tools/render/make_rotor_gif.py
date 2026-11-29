"""Animated top view of the CycloDrone-M2 cyclorotor for the repository homepage.

Kinematics come from render/v21_1_flight/kin211.py, the Python port of the CAD four-bar
(c211:blade-state), so blade pitch, cranks and rods move exactly as in the CAD model.
Part 1: the rotor turns with the eccentric fixed (pitch schedule +45.7 / -27.1 deg at e 14 mm).
Part 2: the turntable carries the eccentric round a full turn (thrust vectoring).
Run: python tools/render/make_rotor_gif.py  ->  docs/media/cyclorotor_kinematics.gif
"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "render" / "v21_1_flight"))
import kin211 as k  # noqa: E402

OUT = ROOT / "docs" / "media" / "cyclorotor_kinematics.gif"
C = 70.0                        # chord, mm (NACA 0015)
PIV = 0.25                      # pivot at 25 % chord

xc = np.linspace(0, 1, 60)
yt = 5 * 0.15 * (0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4)
foil = np.concatenate([np.c_[xc, yt], np.c_[xc[::-1], -yt[::-1]]]) - [PIV, 0]
foil *= C

BG, FG, BLADE, ROD, CRANK, ACC = "#0d1117", "#c9d1d9", "#58a6ff", "#f0883e", "#a5d6ff", "#3fb950"


def frame(theta, ecc_deg, title2):
    fig, ax = plt.subplots(figsize=(5.2, 5.2), dpi=110)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(-175, 175)
    ax.set_ylim(-175, 175)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((0, 0), k.G.R, fill=False, ls=(0, (4, 4)), lw=0.8, ec="#30363d"))
    e = k.eccentric(ecc_deg)
    for j in range(k.G.N):
        az, p, al, pitch, q = k.blade_state(theta, j, ecc_deg)
        # chord along the crank angle: LE ahead of the pivot in the direction of travel
        tg = az + k.G.SENSE * math.pi / 2
        ang = tg + pitch
        rot = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
        pts = (-foil) @ rot.T + p
        ax.add_patch(Polygon(pts, closed=True, fc=BLADE, ec="white", lw=0.6, alpha=0.95))
        ax.plot([p[0], q[0]], [p[1], q[1]], color=CRANK, lw=2.2, solid_capstyle="round")
        ax.plot([q[0], e[0]], [q[1], e[1]], color=ROD, lw=1.6)
        ax.plot(*p, "o", ms=3, color="white")
        if j == 0:
            ax.text(p[0] * 0.62, p[1] * 0.62, f"pitch {math.degrees(pitch):+.0f}°", color=FG,
                    ha="center", va="center", fontsize=9, family="monospace")
    ax.add_patch(Circle(e, 3.2, fc=ACC, ec="none"))
    ax.add_patch(Circle((0, 0), 3.0, fc="#8b949e", ec="none"))
    ax.annotate("", xy=e, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=ACC, lw=1.2))
    ax.text(0, 165, "CycloDrone-M2 cyclorotor", color=FG, ha="center", fontsize=12, weight="bold")
    ax.text(0, 148, title2, color="#8b949e", ha="center", fontsize=8.5)
    ax.text(0, -168, "4 blades · NACA 0015 c70 · R 110 mm · 2495 rpm · CAD four-bar kinematics",
            color="#8b949e", ha="center", fontsize=7.2)
    fig.canvas.draw()
    img = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
    plt.close(fig)
    return img


frames = []
n1 = 72
for i in range(n1):                      # one rotor turn, eccentric fixed
    frames.append(frame(k.G.SENSE * 2 * math.pi * i / n1, 0.0,
                        "blade pitch set by a 14 mm eccentric (+45.7° / −27.1°)"))
n2 = 96
for i in range(n2):                      # rotor keeps turning while the turntable sweeps 360°
    th = k.G.SENSE * 2 * math.pi * (i / 24.0)
    frames.append(frame(th, 360.0 * i / n2, "turntable turns the eccentric: thrust vectoring through 360°"))

OUT.parent.mkdir(parents=True, exist_ok=True)
pal = [f.quantize(colors=64, method=Image.Quantize.MEDIANCUT) for f in frames]
pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=45, loop=0, optimize=True)
print(OUT, len(frames), "frames", round(OUT.stat().st_size / 1e6, 2), "MB")
