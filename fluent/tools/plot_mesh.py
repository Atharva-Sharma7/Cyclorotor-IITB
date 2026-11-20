"""Draws the Fluent mesh (fluent/mesh/cyclo2d_v21_1.msh) for the guide: whole domain, rotor zones,
one blade, and the boundary layer at the leading edge. Usage: python fluent/tools/plot_mesh.py"""
import gzip
import re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
txt = gzip.open(ROOT / "fluent/mesh/cyclo2d_v21_1.msh.gz", "rt").read()
X = [None] + [tuple(map(float, l.split())) for l in re.search(r"\(10 \(1 1 \S+ 1 2\)\(\n(.*?)\)\)", txt, re.S).group(1).split("\n") if l]
names = dict(re.findall(r"\(45 \((\d+) \S+ (\S+)\)\(\)\)", txt))
segs = {}
for zid, body in re.findall(r"\(13 \(([0-9a-f]+) \S+ \S+ \S+ 2\)\(\n(.*?)\)\)", txt, re.S):
    nm = names[str(int(zid, 16))]
    segs[nm] = [(X[int(a, 16)], X[int(b, 16)]) for a, b, *_ in (l.split() for l in body.split("\n") if l)]
col = {"wall": "k", "interface": "C3", "pressure-outlet": "C0"}
def draw(ax, lim, lw=0.25):
    for nm, s in segs.items():
        c = "0.55" if nm.startswith("interior") else ("C3" if "interface" in nm or "hole" in nm or "disc" in nm else "k")
        ax.add_collection(LineCollection(s, colors=c, linewidths=lw if nm.startswith("interior") else 1.2))
    ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3]); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
fig, ax = plt.subplots(2, 2, figsize=(11, 11))
draw(ax[0, 0], (-2.3, 2.3, -2.3, 2.3), 0.2); ax[0, 0].set_title("whole domain: far field to R = 2.2 m")
draw(ax[0, 1], (-0.19, 0.19, -0.19, 0.19), 0.15); ax[0, 1].set_title("rotor zone + 4 blade discs (red = sliding interfaces)")
draw(ax[1, 0], (0.05, 0.17, -0.06, 0.06), 0.2); ax[1, 0].set_title("blade 1 disc: O-grid (quads) + triangles")
draw(ax[1, 1], (0.1205, 0.1255, -0.0150, -0.0100), 0.3); ax[1, 1].set_title("leading edge: 22 boundary-layer cells, first 0.02 mm")
fig.tight_layout(); fig.savefig(ROOT / "fluent/figures/mesh_overview.png", dpi=110)
print("ok")
