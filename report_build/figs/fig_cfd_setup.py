"""N2: CFD domain, boundary conditions and mesh (production O-grid, 248,194 cells); A5: blade-motion definition.
Mesh edges from data/npz/prod/mesh.npz (cyclo2d_prod at t = 0.3152364273 s, all blades at their start azimuths)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.patches import Circle, Polygon  # noqa: E402

import facts as F  # noqa: E402
from frames import to_display  # noqa: E402
from style import PALETTE as P, save, setup  # noqa: E402

MESH = ROOT / "data" / "npz" / "prod" / "mesh.npz"


def naca0015(n=60):
    x = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    yt = 5 * 0.15 * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    return np.concatenate([x, x[::-1]]), np.concatenate([yt, -yt[::-1]])


def segs_display(seg):
    X0, Y0 = to_display(seg[:, 0, 0], seg[:, 0, 1])
    X1, Y1 = to_display(seg[:, 1, 0], seg[:, 1, 1])
    return np.stack([np.column_stack([X0, Y0]), np.column_stack([X1, Y1])], axis=1)


def mesh_axes(ax, segs, c, half, lw, title):
    m = ((np.abs(segs[:, :, 0] - c[0]) < half * 1.05).any(axis=1) & (np.abs(segs[:, :, 1] - c[1]) < half * 1.05).any(axis=1))
    ax.add_collection(LineCollection(segs[m], colors=P["ink"], linewidths=lw, rasterized=True))
    ax.set_xlim(c[0] - half, c[0] + half); ax.set_ylim(c[1] - half, c[1] + half); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#BBBBBB")
    ax.set_title(title, fontsize=8, loc="left")


def schematic(ax):
    ax.set_aspect("equal"); ax.set_xlim(-1.08, 2.25); ax.set_ylim(-1.08, 1.08); ax.axis("off")
    ax.add_patch(Circle((0, 0), 1.0, fc="#F4F8FB", ec=P["blue"], lw=1.4))
    ax.add_patch(Circle((0, 0), 0.46, fc="#E3EEF7", ec=P["vermillion"], lw=1.2, ls="--"))
    xs, ys = naca0015()
    for k in range(4):
        az = math.radians(90 * k)
        cx, cy = 0.29 * math.cos(az), 0.29 * math.sin(az)
        ax.add_patch(Circle((cx, cy), 0.13, fc="#D2E3F0", ec=P["green"], lw=1.0, ls=":"))
        th = az - math.pi / 2
        px = (xs - 0.25) * 0.18; py = ys * 0.18
        ax.add_patch(Polygon(np.column_stack([cx + px * math.cos(th) - py * math.sin(th),
                                              cy + px * math.sin(th) + py * math.cos(th)]), fc=P["ink"], ec="none"))
    ax.add_patch(Circle((0, 0), 0.025, fc=P["ink"]))
    notes = [
        ((0.70, 0.71), (1.12, 0.86), f"far field r = 2.2 m (20 R): total pressure p₀ = 0,\npressureInletOutletVelocity", P["blue"]),
        ((0.33, 0.32), (1.12, 0.47), "rotor zone r = 0.178 m: tabulated rotation,\nclockwise, 2-turn smooth spin-up", P["vermillion"]),
        ((0.29, -0.16), (1.12, 0.08), "blade zones r = 0.06 m: rotor angle +\nexact four-bar pitch about the pivot", P["green"]),
        ((0.46, 0.0), (1.12, -0.31), "zone boundaries: non-conformal\ncoupled interfaces (NCC)", P["ink"]),
        ((0.0, -0.33), (1.12, -0.64), f"blade walls: no-slip moving walls,\nk-ω SST, first cell y⁺ {F.t('yplus')}", P["ink"]),
    ]
    for xy, xyt, txt, col in notes:
        ax.annotate(txt, xy=xy, xytext=xyt, fontsize=7.0, color=P["ink"], va="center",
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.8))
    ax.text(1.12, -0.93, "2D: one cell thick, front/back empty\nnot to scale", fontsize=7.0, color=P["grey"])
    ax.set_title("(a) Domain and boundary conditions", fontsize=8, loc="left")


def n2():
    d = np.load(MESH)
    segs = segs_display(d["seg"])
    bseg = segs_display(d["bseg"])
    fig = plt.figure(figsize=(6.8, 5.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.75, 1.0], hspace=0.12, wspace=0.08)
    schematic(fig.add_subplot(gs[0, :]))
    mesh_axes(fig.add_subplot(gs[1, 0]), segs, (0, 0), 2.25, 0.06, f"(b) Whole mesh,\n{F.t('cells_prod')} cells")
    mesh_axes(fig.add_subplot(gs[1, 1]), segs, (0, 0), 0.2, 0.05, "(c) Rotor region")
    piv = np.array(to_display(np.array([0.110]), np.array([0.0]))).ravel()          # blade 1 pivot (display)
    mesh_axes(fig.add_subplot(gs[1, 2]), segs, piv + np.array([0.0, 0.0]), 0.05, 0.1, "(d) Blade 1 O-grid")
    pts = bseg.reshape(-1, 2)
    dist = np.hypot(pts[:, 0] - piv[0], pts[:, 1] - piv[1])
    blade = pts[dist < 0.056]
    te = blade[np.argmax(np.hypot(blade[:, 0] - piv[0], blade[:, 1] - piv[1]))]
    mesh_axes(fig.add_subplot(gs[1, 3]), segs, te, 0.0035, 0.25, "(e) Trailing edge,\nwall layers")
    return save(fig, "N2_cfd_setup")


CODE_A = """constant/dynamicMeshDict  (production case; numeric tables elided)

mover
{
    type      multiSolidBody;
    rotor                                  // rotor zone, r = 0.178 m
    {
        solidBodyMotionFunction
        {
            type      sixDoFMotion;        // rotor angle from a table
            CofG      (0 0 0);
            rotation  { type table; values ( (0 (0 0 -0.000000)) ... ); }
        }
    }
    blade1                                 // blade zone, r = 0.06 m
    {
        solidBodyMotionFunction
        {
            type      multiMotion;
            spin      { type sixDoFMotion; CofG (0 0 0);
                        rotation { type table; values ( ... ); } }   // rotor angle
            pitch     { type sixDoFMotion; CofG (0.11 0 0);
                        rotation { type table; values ( ... ); } }   // four-bar pitch
        }
    }
    blade2 ... blade4                      // pivots (0 0.11), (-0.11 0), (0 -0.11)
}"""

CODE_B = """tools/cfd/make_cyclo2d.py  (excerpt: how the tables are generated)

def alpha(az):
    \"\"\"absolute crank/chord angle for a blade at azimuth az (CW rotation)\"\"\"
    e = (E * cos(ecc), E * sin(ecc))          # eccentric pin, E = 14 mm
    p = (R * cos(az), R * sin(az))            # blade pivot, R = 110 mm
    tg = az + SENSE * pi / 2                  # direction of motion (SENSE = -1)
    wx, wy = p[0] - e[0], p[1] - e[1]
    wl = hypot(wx, wy)
    r = (L * L - D * D - wl * wl) / (2 * D * wl)   # four-bar closure (D 25, L 115.08 mm)
    b, dl = atan2(wy, wx), acos(max(-1, min(1, r)))
    return min((b - dl, b + dl), key=lambda a: abs(wrap(a - tg)))

def theta(t):                                 # rotor angle, smooth spin-up
    if t < Tr:
        return 0.5 * OMEGA * (t - Tr / pi * sin(pi * t / Tr))
    return 0.5 * OMEGA * Tr + OMEGA * (t - Tr)"""


def a5():
    fig, axs = plt.subplots(2, 1, figsize=(7.4, 9.0), gridspec_kw=dict(hspace=0.04, height_ratios=[1.5, 1.0]))
    for ax, code in zip(axs, (CODE_A, CODE_B)):
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="#F6F6F6", ec="#CCCCCC"))
        ax.text(0.015, 0.975, code, transform=ax.transAxes, family="DejaVu Sans Mono", fontsize=7.0, va="top",
                color=P["ink"], linespacing=1.3)
    return save(fig, "A5_motion_code", subscripts=False)


if __name__ == "__main__":
    setup()
    print("wrote", n2())
    print("wrote", a5())
