"""Render vorticity / pressure / velocity snapshots from slice_npz.py output (matplotlib, no GL).
   python render_fields.py <out_prefix> <label> <npz> [<npz> ...]
Each npz is one time; the rotor azimuth is taken from the time in its file name (t<time>.npz) and
case_meta.txt in the same folder. Writes <out_prefix>_vorticity.png, _cp.png (one row of panels per
quantity, one panel per time) and <out_prefix>_wake.png (velocity magnitude, wider view).
"""
import math
import re
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

out, label, files = sys.argv[1], sys.argv[2], [Path(f) for f in sys.argv[3:]]
meta = dict(l.split(" = ", 1) for l in (files[0].parent / "case_meta.txt").read_text().splitlines() if " = " in l)
omega, R = float(meta["omega"]), 0.110
utip = omega * R
INK2, SURF = "#52514e", "#fcfcfb"
plt.rcParams.update({"font.size": 9, "figure.facecolor": SURF, "savefig.facecolor": SURF})


def load(f):
    d = np.load(f)
    t = float(re.search(r"t([\d.eE+-]+)\.npz", f.name).group(1))
    psi = (-math.degrees(omega * t)) % 360          # clockwise rotation (make_cyclo2d SENSE = -1)
    return d, t, psi


def blades(ax):
    # outline: rotor circle; blade surfaces are visible as the zero-velocity boundary in the fields
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(R * np.cos(th), R * np.sin(th), color=INK2, lw=0.5, ls=":")


def panels(key, cmap, vmin, vmax, unit, fname, lim, fn):
    n = len(files)
    fig, axs = plt.subplots(1, n, figsize=(3.1 * n + 0.8, 3.4), squeeze=False)
    for ax, f in zip(axs[0], files):
        d, t, psi = load(f)
        tri = mtri.Triangulation(d["x"], d["y"], d["tri"])
        v = fn(d)
        pc = ax.tripcolor(tri, v, shading="gouraud", cmap=cmap, vmin=vmin, vmax=vmax, rasterized=True)
        blades(ax)
        ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1]); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"t = {t:.4f} s  (rotor angle {psi:.0f}°)", fontsize=8, color=INK2)
    cb = fig.colorbar(pc, ax=axs[0].tolist(), shrink=0.85, pad=0.01)
    cb.set_label(unit)
    fig.suptitle(f"{label}: {key}", x=0.01, ha="left", fontsize=10)
    fig.savefig(fname, dpi=170, bbox_inches="tight"); plt.close(fig)
    print("wrote", fname)


near = ((-0.2, 0.2), (-0.2, 0.2))
wz_c = 4 * utip / 0.070                              # vorticity scale ~ U_tip / (c/4)
panels("vorticity ω_z", "RdBu_r", -wz_c, wz_c, "ω_z (1/s)", out + "_vorticity.png", near, lambda d: d["wz"])
panels("pressure coefficient", "RdBu_r", -3, 3, "C_p = p / (½ U_tip²)", out + "_cp.png", near,
       lambda d: d["p"] / (0.5 * utip ** 2))
panels("velocity magnitude (wake)", "viridis", 0, 1.0, "|U| / U_tip", out + "_wake.png",
       ((-0.9, 0.3), (-0.45, 0.45)), lambda d: np.hypot(d["ux"], d["uy"]) / utip)
