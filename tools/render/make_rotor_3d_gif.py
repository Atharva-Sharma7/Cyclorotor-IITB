"""3D perspective animation of the CycloDrone-M2 cyclorotor for the repository homepage.

Blade pitch, crank and rod positions come from tools/flight/kin211.py (the Python port of the
CAD four-bar c211:blade-state), so the blades pitch exactly as in the CAD model while the rotor turns.
Geometry: 4 blades NACA 0015, chord 70, span 250, pivot radius 110 (CAD v21.3); spiders, shaft,
cranks, rods and the eccentric drawn schematically.
Run: python3 tools/render/make_rotor_3d_gif.py  ->  docs/media/cyclorotor_3d.gif
"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "flight"))
import kin211 as k  # noqa: E402

OUT = ROOT / "docs" / "media" / "cyclorotor_3d.gif"
C, PIV, SPAN = 70.0, 0.25, 250.0
Z0, Z1 = 4.0, 4.0 + SPAN               # blade root and tip planes
Z_CRANK, Z_ROD, Z_ECC = -17.0, -31.0, -46.0

n = 26
xc = (1 - np.cos(np.linspace(0, math.pi, n))) / 2
yt = 5 * 0.15 * (0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4)
FOIL = np.concatenate([np.c_[xc, yt], np.c_[xc[::-1][1:-1], -yt[::-1][1:-1]]])
FOIL = (FOIL - [PIV, 0]) * C           # pivot at the origin, LE at -17.5, TE at +52.5

LIGHT = np.array([0.4, -0.6, 0.7]); LIGHT /= np.linalg.norm(LIGHT)
BG = "#0d1117"
BLADE_RGB = np.array([0.35, 0.65, 0.98])


def shade(normal, base):
    nn = normal / (np.linalg.norm(normal) + 1e-12)
    lam = 0.35 + 0.65 * abs(float(nn @ LIGHT))
    return tuple(np.clip(base * lam, 0, 1)) + (1.0,)


def W(x, y, z):
    """module frame (x, y in the rotor plane, z along the shaft) -> plot frame (shaft horizontal)."""
    return (z, x, y)


def blade_faces(p, ang):
    c, s = math.cos(ang), math.sin(ang)
    # LE toward the direction of travel: flip the section so +x of the foil points backwards
    xy = np.c_[-FOIL[:, 0] * c + FOIL[:, 1] * s, -FOIL[:, 0] * s - FOIL[:, 1] * c] + p
    faces, cols = [], []
    m = len(xy)
    for i in range(m):
        a, b = xy[i], xy[(i + 1) % m]
        q = [W(a[0], a[1], Z0), W(b[0], b[1], Z0), W(b[0], b[1], Z1), W(a[0], a[1], Z1)]
        nrm = np.cross(np.array(q[1]) - q[0], np.array(q[3]) - q[0])
        faces.append(q); cols.append(shade(nrm, BLADE_RGB))
    for z in (Z0, Z1):
        faces.append([W(x, y, z) for x, y in xy]); cols.append(shade(np.array([1.0, 0, 0]), BLADE_RGB * 0.8))
    return faces, cols


def prism(a, b, w, rgb):
    """square bar of width w from a to b (module frame) as 4 shaded faces."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a; L = np.linalg.norm(d)
    if L < 1e-9:
        return [], []
    d /= L
    u = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0]); u /= np.linalg.norm(u)
    v = np.cross(d, u)
    h = w / 2
    corners = [h * (u + v), h * (-u + v), h * (-u - v), h * (u - v)]
    faces, cols = [], []
    for i in range(4):
        c0, c1 = corners[i], corners[(i + 1) % 4]
        q = [a + c0, a + c1, b + c1, b + c0]
        qw = [W(*pt) for pt in q]
        nrm = np.cross(np.array(qw[1]) - qw[0], np.array(qw[3]) - qw[0])
        faces.append(qw); cols.append(shade(nrm, np.array(rgb)))
    return faces, cols


def frame(theta, ecc_deg, view_az):
    fig = plt.figure(figsize=(6.8, 5.2), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0.02, 1, 0.9], projection="3d")
    ax.set_facecolor(BG)
    ax.set_proj_type("persp", focal_length=0.8)
    ax.view_init(elev=18, azim=view_az)
    ax.set_xlim(-65, 265); ax.set_ylim(-150, 150); ax.set_zlim(-150, 150)
    ax.set_box_aspect((330, 300, 300), zoom=1.08)
    ax.axis("off")

    faces, cols = [], []
    def add(fc):
        faces.extend(fc[0]); cols.extend(fc[1])
    e = k.eccentric(ecc_deg)
    GREY, ORANGE, LIGHTB, GREEN, DARK = (0.55, 0.58, 0.62), (0.94, 0.53, 0.24), (0.65, 0.84, 1.0), (0.25, 0.73, 0.31), (0.35, 0.37, 0.40)
    for j in range(k.G.N):
        az, p, al, pitch, q = k.blade_state(theta, j, ecc_deg)
        tg = az + k.G.SENSE * math.pi / 2
        add(blade_faces(np.array(p), tg + pitch))
        add(prism((p[0], p[1], Z_CRANK), (p[0], p[1], Z0), 7, GREY))                     # spar stub to the crank
        add(prism((p[0], p[1], Z_CRANK), (q[0], q[1], Z_CRANK), 8, LIGHTB))              # crank
        zr = Z_ROD - 5 * j
        add(prism((q[0], q[1], Z_CRANK), (q[0], q[1], zr), 4, LIGHTB))                   # crank pin
        add(prism((q[0], q[1], zr), (e[0], e[1], zr), 5, ORANGE))                        # rod
    for z in (-2.0, Z1 + 4):                                                              # spiders: 4 arms + hub
        for j in range(k.G.N):
            a = theta + 2 * math.pi * j / k.G.N
            add(prism((0, 0, z), (k.G.R * math.cos(a), k.G.R * math.sin(a), z), 9, DARK))
    add(prism((0, 0, Z_ECC - 15), (0, 0, Z1 + 45), 16, GREY))                            # shaft
    add(prism((e[0], e[1], Z_ECC), (e[0], e[1], Z_CRANK - 2), 5, GREEN))                 # eccentric pin

    ax.add_collection3d(Poly3DCollection(faces, facecolors=cols, edgecolors="none"))

    fig.text(0.5, 0.95, "CycloDrone-M2 cyclorotor", color="#c9d1d9", ha="center", fontsize=14, weight="bold")
    pdeg = math.degrees(k.blade_state(theta, 0, ecc_deg)[3])
    fig.text(0.5, 0.905, f"4 blades rotating about the shaft, each pitching through the four-bar  (blade 1: {pdeg:+.0f}°)",
             color="#8b949e", ha="center", fontsize=8.5)
    fig.text(0.5, 0.03, "NACA 0015 · chord 70 mm · span 250 mm · R 110 mm · pitch +45.7° / −27.1° · CAD kinematics",
             color="#8b949e", ha="center", fontsize=7.5)
    fig.canvas.draw()
    img = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
    plt.close(fig)
    return img


frames = []
N = 90
for i in range(N):                       # one full rotor revolution, camera drifting slowly
    th = k.G.SENSE * 2 * math.pi * i / N
    frames.append(frame(th, 0.0, -62 + 10 * math.sin(2 * math.pi * i / N)))

OUT.parent.mkdir(parents=True, exist_ok=True)
pal = [f.resize((612, 468), Image.LANCZOS).quantize(colors=96, method=Image.Quantize.MEDIANCUT) for f in frames]
pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=50, loop=0, optimize=True)
print(OUT, len(frames), "frames", round(OUT.stat().st_size / 1e6, 2), "MB")
