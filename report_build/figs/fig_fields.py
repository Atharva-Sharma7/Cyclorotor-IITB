"""Flow-field figures from the WSL slices (data/npz): N3, N4 and the atlas set A1a-A1e.
Display frame: thrust axis up (frames.to_display); the rotor turns clockwise."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.tri as mtri  # noqa: E402
from scipy.interpolate import griddata  # noqa: E402

import facts as F  # noqa: E402
from frames import to_display  # noqa: E402
from style import CMAP_DIV, CMAP_SPEED, PALETTE as P, save, setup  # noqa: E402

NPZ = ROOT / "data" / "npz"
R, C = 0.110, 0.070
OMEGA = 2284 * 2 * math.pi / 60
UTIP = OMEGA * R
PERIOD = 60 / 2284
PROD_LATE = ["0.2692644483", "0.2758318739", "0.2823992995", "0.288966725", "0.2955341506", "0.3021015762",
             "0.3086690018", "0.3152364273"]
PROD_START = ["0.006567425569", "0.01313485114", "0.01970227671", "0.02626970228"]
MEDIUM = ["0.1986646234", "0.2003064798", "0.2019483362", "0.2035901926", "0.205232049", "0.2068739054",
          "0.2085157618", "0.2101576182"]

_cache = {}


def load(case, t):
    key = (case, t)
    if key not in _cache:
        d = np.load(NPZ / case / f"t{t}.npz")
        X, Y = to_display(d["x"], d["y"])
        UX, UY = to_display(d["ux"], d["uy"])
        _cache[key] = dict(tri=mtri.Triangulation(X, Y, d["tri"]), X=X, Y=Y, UX=UX, UY=UY,
                           speed=np.hypot(UX, UY) / UTIP, cp=d["p"] / (0.5 * UTIP ** 2), wz=d["wz"] * C / UTIP)
    return _cache[key]


QTY = {"speed": (CMAP_SPEED, 0.0, 1.2, "|U| / U_tip"), "cp": (CMAP_DIV, -3.0, 3.0, "C_p = p / (½ ρ U_tip²)"),
       "wz": (CMAP_DIV, -20.0, 20.0, "ω_z c / U_tip")}


def orbit(ax, lw=0.6):
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(R * np.cos(th), R * np.sin(th), color=P["ink"], lw=lw, ls=":", alpha=0.7)


def panel(ax, f, q, lim=0.19, center=(0.0, 0.0)):
    cmap, lo, hi, _ = QTY[q]
    pc = ax.tripcolor(f["tri"], f[q], shading="gouraud", cmap=cmap, vmin=lo, vmax=hi, rasterized=True)
    orbit(ax)
    ax.set_xlim(center[0] - lim, center[0] + lim); ax.set_ylim(center[1] - lim, center[1] + lim)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#BBBBBB")
    return pc


def rotation_marks(ax, lim=0.19):
    ax.annotate("", xy=(0.12 * lim / 0.19, 0.155 * lim / 0.19), xytext=(-0.02, 0.17 * lim / 0.19),
                arrowprops=dict(arrowstyle="->", color=P["ink"], lw=0.9, connectionstyle="arc3,rad=-0.25"))
    ax.text(-0.17 * lim / 0.19, 0.165 * lim / 0.19, "clockwise", fontsize=6.5, color=P["ink"])


def grid_figure(rows, cols_titles, name, suptitle=None, lim=0.19):
    """rows: list of (row_label, quantity, [(case, t), ...]). One shared colour bar per row."""
    nr, nc = len(rows), len(rows[0][2])
    fig, axs = plt.subplots(nr, nc, figsize=(1.62 * nc + 0.9, 1.72 * nr + 0.35), squeeze=False,
                            gridspec_kw=dict(wspace=0.05, hspace=0.12))
    for i, (rlab, q, items) in enumerate(rows):
        for j, (case, t) in enumerate(items):
            pc = panel(axs[i, j], load(case, t), q, lim)
            if i == 0:
                axs[i, j].set_title(cols_titles[j], fontsize=7.6, color=P["ink"])
            if j == 0:
                axs[i, j].set_ylabel(rlab, fontsize=8)
        cb = fig.colorbar(pc, ax=axs[i, :].tolist(), shrink=0.88, pad=0.015, aspect=14)
        cb.set_label(QTY[q][3], fontsize=7.5); cb.ax.tick_params(labelsize=7)
    rotation_marks(axs[0, 0], lim)
    if suptitle:
        fig.suptitle(suptitle, x=0.02, ha="left", fontsize=9, y=1.0)
    return save(fig, name)


def psi_label(t):
    a = (math.degrees(OMEGA * float(t))) % 360
    return f"turn {float(t) / PERIOD:.4g}\nblade 1 at ψ = {a:.1f}°"


def n3():
    items = [("medium", t) for t in MEDIUM[:4]]
    titles = [f"+{22.5 * k:.1f}° rotor angle\n(turn {float(t) / PERIOD:.4f})" for k, t in enumerate(MEDIUM[:4])]
    return grid_figure([("speed", "speed", items), ("pressure", "cp", items)], titles, "N3_flow_one_passage")


def a1():
    out = []
    late = [("prod", t) for t in PROD_LATE]
    titles = [f"turn {float(t) / PERIOD:.2f}" for t in PROD_LATE]
    out.append(grid_figure([("turns 10.25-11.00", "speed", late[:4]), ("turns 11.25-12.00", "speed", late[4:])], ["+0 turn", "+1/4 turn", "+1/2 turn", "+3/4 turn"],
                           "A1a_prod_periodicity"))
    st = [("prod", t) for t in PROD_START]
    out.append(grid_figure([("speed", "speed", st)], [f"t = {float(t):.4f} s" for t in PROD_START],
                           "A1b_startup"))
    med = [("medium", t) for t in MEDIUM]
    mt = [f"+{22.5 * k:.1f}°" for k in range(8)]
    for lab, q, name in (("vorticity", "wz", "A1c_vorticity"), ("pressure", "cp", "A1d_cp"),
                         ("speed", "speed", "A1e_speed_medium")):
        out.append(grid_figure([(lab + "\n+0° to +67.5°", q, med[:4]), (lab + "\n+90° to +157.5°", q, med[4:])],
                               mt[:4], name))
    return out


def n4():
    xs = np.linspace(-0.40, 0.40, 321)
    ys = np.linspace(-0.85, 0.35, 481)
    GX, GY = np.meshgrid(xs, ys)
    acc_u, acc_v = [], []
    for t in MEDIUM:
        f = load("medium", t)
        # the non-conformal mesh has overlapping triangles at its interfaces, so interpolate from the points
        m = (f["X"] > xs[0] - 0.05) & (f["X"] < xs[-1] + 0.05) & (f["Y"] > ys[0] - 0.05) & (f["Y"] < ys[-1] + 0.05)
        pts = np.column_stack([f["X"][m], f["Y"][m]])
        acc_u.append(griddata(pts, f["UX"][m], (GX, GY), method="linear"))
        acc_v.append(griddata(pts, f["UY"][m], (GX, GY), method="linear"))
    U = np.nanmean(acc_u, axis=0); V = np.nanmean(acc_v, axis=0)
    U = np.nan_to_num(U); V = np.nan_to_num(V)
    S = np.hypot(U, V) / UTIP
    fig, ax = plt.subplots(figsize=(5.2, 6.4))
    im = ax.pcolormesh(GX, GY, S, cmap=CMAP_SPEED, vmin=0, vmax=0.8, shading="auto", rasterized=True)
    ax.streamplot(xs, ys, U, V, color="white", density=1.6, linewidth=0.55, arrowsize=0.6)
    orbit(ax, lw=0.9)
    ang = math.radians(F.v("tilt_2284"))
    L = 0.30
    ax.annotate("", xy=(-L * math.sin(ang), L * math.cos(ang)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=P["vermillion"], lw=2.4, mutation_scale=16))
    ax.plot([0, 0], [0, 0.30], color=P["vermillion"], lw=0.9, ls="--")
    ax.text(0.04, 0.27, "net rotor force (2D CFD):\n" + F.t("tilt_2284") + " off the design axis (dashed)",
            fontsize=7.5, color=P["ink"], bbox=dict(fc="white", ec="none", pad=1.5))
    ax.text(0.0, -0.58, "wake\n(downwash)", fontsize=8, color="white", ha="center", fontweight="bold")
    ax.set_xlim(xs[0], xs[-1]); ax.set_ylim(ys[0], ys[-1]); ax.set_aspect("equal")
    ax.set_xlabel("m"); ax.set_ylabel("m"); ax.grid(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02); cb.set_label("|U| / U_tip (phase average)")
    ax.set_title("Mean flow through the rotor, 2284 rpm\n(phase average of 8 snapshots over two blade passages, 446k-cell grid)",
                 loc="left", fontsize=8.5)
    return save(fig, "N4_mean_flow")


if __name__ == "__main__":
    setup()
    for f in (n3, n4):
        print("wrote", f())
    for p in a1():
        print("wrote", p)
