"""Headless contour renderer for CalculiX .frd results (matplotlib only; VTK is blocked on
this machine by the Windows application-control policy).

read_frd(path)  -> Frd(nodes, elems, results)
   nodes: {id: (x, y, z)}; elems: [(id, type, [node ids])]; results: list of
   dict(name, step, value, comps, data={node: [values]})  (value = time / frequency)
render(frd, field, out_png, ...) draws the outer surface, coloured by a nodal scalar
   ('vm' von Mises from STRESS, 'umag' |U| from DISP, or a callable), optionally on the
   deformed shape, with a labelled colour bar.
Element types handled (frd codes): 1 C3D8, 2 C3D6, 3 C3D4, 4 C3D20, 5 C3D15, 6 C3D10.
Only corner nodes are used for drawing (results are nodal, so midside values are dropped).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# corner faces per element type (0-based corner indices, outward order not required)
FACES = {
    3: [(0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)],
    6: [(0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)],
    1: [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
    4: [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
    2: [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)],
    5: [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)],
}
NNODE = {1: 8, 2: 6, 3: 4, 4: 20, 5: 15, 6: 10}


@dataclass
class Frd:
    nodes: dict
    elems: list
    results: list = field(default_factory=list)

    def field(self, name, index=0):
        """index-th result block with this name (e.g. 'DISP', 'STRESS')."""
        blocks = [r for r in self.results if r["name"] == name]
        return blocks[index] if index < len(blocks) else None


def _floats(s, w=12):
    return [float(s[i:i + w]) for i in range(0, len(s.rstrip()), w) if s[i:i + w].strip()]


def read_frd(path) -> Frd:
    nodes, elems, results = {}, [], []
    lines = Path(path).read_text(errors="replace").splitlines()
    i, n = 0, len(lines)
    step_val, step_no = None, 0
    while i < n:
        L = lines[i]
        key = L[:6].strip()
        if L.startswith("    2C"):
            i += 1
            while not lines[i].startswith(" -3"):
                s = lines[i]
                nodes[int(s[3:13])] = tuple(_floats(s[13:]))
                i += 1
        elif L.startswith("    3C"):
            i += 1
            while not lines[i].startswith(" -3"):
                s = lines[i]
                if s.startswith(" -1"):
                    eid, et = int(s[3:13]), int(s[13:18])
                    conn = []
                    i += 1
                    while len(conn) < NNODE.get(et, 0) and lines[i].startswith(" -2"):
                        t = lines[i][3:]
                        conn += [int(t[k:k + 10]) for k in range(0, len(t.rstrip()), 10) if t[k:k + 10].strip()]
                        i += 1
                    elems.append((eid, et, conn))
                    continue
                i += 1
        elif key.startswith("100C"):
            step_val = float(L[12:24])
            step_no += 1
            i += 1
            head = lines[i]
            name = head[5:13].strip()
            ncomp = int(head[13:18])
            i += 1
            comps = []
            while lines[i].startswith(" -5"):
                comps.append(lines[i][5:13].strip())
                i += 1
            data = {}
            while not lines[i].startswith(" -3"):
                s = lines[i]
                if s.startswith(" -1"):
                    data[int(s[3:13])] = _floats(s[13:])
                i += 1
            results.append(dict(name=name, step=step_no, value=step_val, comps=comps, data=data))
        i += 1
    return Frd(nodes, elems, results)


def von_mises(blk):
    out = {}
    for nd, v in blk["data"].items():
        sx, sy, sz, txy, tyz, tzx = v[:6]
        out[nd] = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + tyz ** 2 + tzx ** 2))
    return out


def umag(blk):
    return {nd: math.sqrt(sum(x * x for x in v[:3])) for nd, v in blk["data"].items()}


def outer_faces(frd: Frd, elem_filter=None):
    """Faces that belong to exactly one element (corner-node tuples)."""
    count = {}
    for eid, et, conn in frd.elems:
        if et not in FACES or (elem_filter and not elem_filter(eid, et, conn)):
            continue
        for f in FACES[et]:
            face = tuple(conn[k] for k in f)
            key = tuple(sorted(face))
            if key in count:
                count[key] = None
            else:
                count[key] = face
    return [f for f in count.values() if f is not None]


def render(frd: Frd, scalar: dict, out_png, title, unit, disp=None, scale=0.0, view=(25, -60),
           cmap="viridis", vmax=None, vmin=None, elem_filter=None, figsize=(7.2, 5.4), note=None,
           axis_equal=True, zoom=1.0, edge=False):
    """scalar: {node: value}.  disp: DISP block for the deformed shape (scale factor)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    faces = outer_faces(frd, elem_filter)
    pos = {}
    for f in faces:
        for nd in f:
            if nd not in pos:
                x = np.array(frd.nodes[nd], float)
                if disp is not None and scale:
                    x = x + scale * np.array(disp["data"].get(nd, [0, 0, 0])[:3])
                pos[nd] = x
    polys = [np.array([pos[nd] for nd in f]) for f in faces]
    vals = np.array([np.mean([scalar.get(nd, np.nan) for nd in f]) for f in faces])
    finite = vals[np.isfinite(vals)]
    lo = vmin if vmin is not None else float(finite.min())
    hi = vmax if vmax is not None else float(finite.max())
    norm = matplotlib.colors.Normalize(lo, hi)
    cm = matplotlib.colormaps[cmap]
    colors = cm(norm(np.nan_to_num(vals, nan=lo)))
    fig = plt.figure(figsize=figsize, facecolor="#fcfcfb")
    ax = fig.add_subplot(111, projection="3d", facecolor="#fcfcfb")
    pc = Poly3DCollection(polys, facecolors=colors, edgecolors=(0, 0, 0, 0.15) if edge else "none",
                          linewidths=0.1)
    ax.add_collection3d(pc)
    allp = np.vstack(polys)
    mn, mx = allp.min(0), allp.max(0)
    c, r = (mn + mx) / 2, (mx - mn).max() / 2 / zoom
    if axis_equal:
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1))
    else:
        ax.set_xlim(mn[0], mx[0]); ax.set_ylim(mn[1], mx[1]); ax.set_zlim(mn[2], mx[2])
        ax.set_box_aspect(tuple(np.maximum(mx - mn, 1e-6)))
    ax.view_init(*view)
    ax.set_xlabel("x (mm)", fontsize=8, color="#52514e"); ax.set_ylabel("y (mm)", fontsize=8, color="#52514e")
    ax.set_zlabel("z (mm)", fontsize=8, color="#52514e")
    ax.tick_params(labelsize=7, colors="#52514e")
    sm = matplotlib.cm.ScalarMappable(norm=norm, cmap=cm)
    cb = fig.colorbar(sm, ax=ax, shrink=0.7, pad=0.08)
    cb.set_label(unit, fontsize=9, color="#0b0b0b")
    cb.ax.tick_params(labelsize=8)
    ax.set_title(title, fontsize=10, color="#0b0b0b", loc="left")
    txt = "max %.3g %s" % (float(finite.max()), unit.split("(")[-1].rstrip(")") if "(" in unit else unit)
    if disp is not None and scale:
        txt += "   deformation ×%g" % scale
    if note:
        txt += "\n" + note
    fig.text(0.02, 0.02, txt, fontsize=8, color="#52514e")
    fig.tight_layout()
    fig.savefig(out_png, dpi=160)
    plt.close(fig)
    return float(finite.max())
