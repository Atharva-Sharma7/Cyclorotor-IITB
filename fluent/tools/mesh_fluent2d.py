"""2D sliding-mesh grid of the v21.1 module mid-span section, written in ANSYS Fluent's own .msh format.

Zones (the "nested sliding mesh" topology):
  farfield  - stationary ring, R_ROT < r < R_FAR (= 20 rotor radii), outer edge = pressure outlet
  rotor     - ring that rotates with the shaft, R_SHAFT < r < R_ROT, with 4 holes of radius R_BD
  blade1..4 - one disc of radius R_BD around each pivot; rotates with the rotor AND pitches about the
              pivot (four-bar). Contains the blade: a structured O-grid (quads, first cell Y1 for
              y+ ~ 1) wrapped by triangles.
Every boundary between two zones is a pair of separate (non-conformal) "interface" edges; Fluent
joins each pair with a mesh interface and lets the zones slide along it.

Geometry is the mid-span cut of cad/cyclorotor_v21_1.stp (see extract_section.py): NACA 0015
open TE, chord 70 mm, pivot 25 % chord at R 110 mm, blade pitch at t = 0 from the four-bar,
shaft OD 20 mm.

Usage: python fluent/tools/mesh_fluent2d.py [--out fluent/mesh/cyclo2d_v21_1.msh] [--level prod|coarse]
Also writes fluent/udf/zone_ids.h (zone numbers used by the UDF) and <out>.json (mesh statistics).
"""
import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import gmsh

sys.path.insert(0, str(Path(__file__).parent))
import kin  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(ROOT / "fluent/mesh/cyclo2d_v21_1.msh"), help="also writes <out>.gz")
ap.add_argument("--level", default="prod", choices=["prod", "coarse"])
ap.add_argument("--e_mm", type=float, default=14.0, help="effective eccentricity for the t = 0 blade pitch")
args = ap.parse_args()

N, R, C, TK, PIV = kin.N, kin.R, kin.C, kin.TK, kin.PIV
R_SHAFT = 0.010            # CAD v21.1 shaft OD 20 mm
R_BD = 0.060               # blade-disc radius about the pivot (TE is 52.5 mm from the pivot)
R_ROT = R + R_BD + 0.008   # 0.178 m
R_FAR = 20 * R             # 2.2 m
# production O-grid (CFD_template_tables.md): y1 2e-5 m, 22 layers, growth ~1.14, 150 pts/surface
LEV = {"prod":   dict(y1=2.0e-5, n_bl=22, h_bl=2.5e-3, n_surf=150, n_te=4, lc_wall=6e-4, lc_bd=1.2e-3, lc_rot=2.0e-3, lc_far=0.12),
       "coarse": dict(y1=4.0e-5, n_bl=16, h_bl=2.5e-3, n_surf=90, n_te=3, lc_wall=9e-4, lc_bd=2.0e-3, lc_rot=3.0e-3, lc_far=0.15)}[args.level]

# ---------- zone numbering (Fluent zone IDs) ----------
CELL = {"farfield": 2, "rotor": 3, **{"blade%d" % (j + 1): 4 + j for j in range(N)}}
INTERIOR = {"farfield": 10, "rotor": 11, **{"blade%d" % (j + 1): 12 + j for j in range(N)}}
BND = {"outer": (20, "pressure-outlet", 0x5), "far-interface": (21, "interface", 0x18),
       "rotor-interface": (22, "interface", 0x18), "shaft": (23, "wall", 0x3)}
for j in range(N):
    BND["rotor-hole%d" % (j + 1)] = (24 + j, "interface", 0x18)
    BND["blade-disc%d" % (j + 1)] = (28 + j, "interface", 0x18)
    BND["blade%d-wall" % (j + 1)] = (32 + j, "wall", 0x3)

# ---------- geometry (Gmsh geo kernel, same construction as tools/cfd/mesh_ogrid.py, 2D) ----------
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
geo = gmsh.model.geo
curves = defaultdict(list)


def circle(cx, cy, r, lc, phase=0.0):
    c = geo.addPoint(cx, cy, 0, lc)
    p = [geo.addPoint(cx + r * math.cos(k * math.pi / 2 + phase), cy + r * math.sin(k * math.pi / 2 + phase), 0, lc) for k in range(4)]
    return [geo.addCircleArc(p[k], c, p[(k + 1) % 4]) for k in range(4)]


g = LEV
gr = 1.05                                  # growth ratio that gives n_bl layers from y1 to h_bl
for _ in range(400):
    s = g["y1"] * (gr ** g["n_bl"] - 1) / (gr - 1)
    gr += 0.0002 if s < g["h_bl"] else -0.0002
surfs = {}
# far field ring. Interface circles of the two sides start 45 deg apart so Gmsh never merges them.
outer = circle(0, 0, R_FAR, g["lc_far"]); curves["outer"] += outer
fif = circle(0, 0, R_ROT, g["lc_rot"]); curves["far-interface"] += fif
surfs["farfield"] = [geo.addPlaneSurface([geo.addCurveLoop(outer), geo.addCurveLoop(fif)])]
# rotor ring with shaft and 4 blade-disc holes
rif = circle(0, 0, R_ROT, g["lc_rot"], phase=math.pi / 4); curves["rotor-interface"] += rif
sh = circle(0, 0, R_SHAFT, 0.8e-3); curves["shaft"] += sh
holes = [geo.addCurveLoop(sh)]
piv = [(R * math.cos(j * math.pi / 2), R * math.sin(j * math.pi / 2)) for j in range(N)]
a0 = [kin.alpha(j * math.pi / 2, e=args.e_mm / 1000) for j in range(N)]
for j in range(N):
    hc = circle(piv[j][0], piv[j][1], R_BD, g["lc_bd"]); curves["rotor-hole%d" % (j + 1)] += hc
    holes.append(geo.addCurveLoop(hc))
surfs["rotor"] = [geo.addPlaneSurface([geo.addCurveLoop(rif)] + holes)]
# blades
nx_ = 120
xs = [0.5 * (1 - math.cos(math.pi * i / nx_)) for i in range(nx_ + 1)]
yt = [5 * TK * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4) for x in xs]
for j in range(N):
    ca, sa = math.cos(a0[j]), math.sin(a0[j])

    def W(x, y):          # chord coords (x 0 LE .. 1 TE, y up) -> world; LE along +alpha, pivot at 25 %
        lx, ly = (PIV - x) * C, y * C
        return piv[j][0] + lx * ca - ly * sa, piv[j][1] + lx * sa + ly * ca

    def normal(side, i):
        i0, i1 = max(i - 1, 0), min(i + 1, len(xs) - 1)
        tx, ty = xs[i1] - xs[i0], side * (yt[i1] - yt[i0])
        nx, ny = -ty, tx
        if side < 0:
            nx, ny = -nx, -ny
        m = math.hypot(nx, ny); return nx / m, ny / m

    def to_world(nx, ny):
        vx, vy = -nx, ny
        return vx * ca - vy * sa, vx * sa + vy * ca

    P_up, P_lo, O_up, O_lo = [], [], [], []
    for i in range(len(xs)):
        for side, P, O in ((1, P_up, O_up), (-1, P_lo, O_lo)):
            if i == 0 and side < 0:
                P.append(P_up[0]); O.append(O_up[0]); continue
            wx, wy = W(xs[i], side * yt[i])
            if i == 0:
                nx, ny = -1.0, 0.0
            elif i == len(xs) - 1:
                sx, sy = normal(side, i)
                nx, ny = sx + 1.0, sy; m = math.hypot(nx, ny); nx, ny = nx / m, ny / m
            else:
                nx, ny = normal(side, i)
            dx, dy = to_world(nx, ny)
            P.append(geo.addPoint(wx, wy, 0, g["lc_wall"]))
            O.append(geo.addPoint(wx + g["h_bl"] * dx, wy + g["h_bl"] * dy, 0, g["lc_wall"]))
    up = geo.addSpline(P_up); lo = geo.addSpline(P_lo)
    oup = geo.addSpline(O_up); olo = geo.addSpline(O_lo)
    te = geo.addLine(P_up[-1], P_lo[-1]); ote = geo.addLine(O_up[-1], O_lo[-1])
    c_le = geo.addLine(P_up[0], O_up[0]); c_tu = geo.addLine(P_up[-1], O_up[-1]); c_tl = geo.addLine(P_lo[-1], O_lo[-1])
    s_up = geo.addPlaneSurface([geo.addCurveLoop([up, c_tu, -oup, -c_le])])
    s_te = geo.addPlaneSurface([geo.addCurveLoop([te, c_tl, -ote, -c_tu])])
    s_lo = geo.addPlaneSurface([geo.addCurveLoop([lo, c_tl, -olo, -c_le])])
    disc = circle(piv[j][0], piv[j][1], R_BD, g["lc_bd"], phase=math.pi / 4)
    curves["blade-disc%d" % (j + 1)] += disc
    curves["blade%d-wall" % (j + 1)] += [up, lo, te]
    s_out = geo.addPlaneSurface([geo.addCurveLoop(disc), geo.addCurveLoop([oup, ote, -olo])])
    for cv in (up, lo, oup, olo):
        geo.mesh.setTransfiniteCurve(cv, g["n_surf"], "Bump", 0.25)
    for cv in (te, ote):
        geo.mesh.setTransfiniteCurve(cv, g["n_te"])
    for cv in (c_le, c_tu, c_tl):
        geo.mesh.setTransfiniteCurve(cv, g["n_bl"] + 1, "Progression", gr)
    for s_ in (s_up, s_te, s_lo):
        geo.mesh.setTransfiniteSurface(s_)
        geo.mesh.setRecombine(2, s_)
    surfs["blade%d" % (j + 1)] = [s_up, s_te, s_lo, s_out]
geo.synchronize()
for z, ss in surfs.items():
    gmsh.model.addPhysicalGroup(2, ss, name=z)
for n, cs in curves.items():
    gmsh.model.addPhysicalGroup(1, cs, name=n)
gmsh.option.setNumber("Mesh.Algorithm", 6)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
gmsh.model.mesh.generate(2)

# ---------- collect nodes, cells, boundary edges ----------
tags, xyz, _ = gmsh.model.mesh.getNodes()
coord = {int(t): (xyz[3 * i], xyz[3 * i + 1]) for i, t in enumerate(tags)}
cells = []          # (zone, [node tags])
for z in CELL:
    for s_ in surfs[z]:
        et, _, en = gmsh.model.mesh.getElements(2, s_)
        for typ, conn in zip(et, en):
            k = {2: 3, 3: 4}[int(typ)]
            for i in range(0, len(conn), k):
                cells.append((z, [int(v) for v in conn[i:i + k]]))
bedge = {}          # frozenset(n0, n1) -> boundary name
for n, cs in curves.items():
    for c in cs:
        et, _, en = gmsh.model.mesh.getElements(1, c)
        for typ, conn in zip(et, en):
            assert int(typ) == 1
            for i in range(0, len(conn), 2):
                key = frozenset((int(conn[i]), int(conn[i + 1])))
                assert key not in bedge, "edge in two boundary groups"
                bedge[key] = n
gmsh.finalize()

# renumber: cells grouped by zone (contiguous), nodes compact 1..N
order = {z: i for i, z in enumerate(CELL)}
cells.sort(key=lambda c: order[c[0]])
used = sorted({v for _, ns in cells for v in ns})
nid = {t: i + 1 for i, t in enumerate(used)}
cells = [(z, [nid[v] for v in ns]) for z, ns in cells]
bedge = {frozenset(nid[v] for v in k): n for k, n in bedge.items()}
X = [None] + [coord[t] for t in used]
cent = [None] + [(sum(X[v][0] for v in ns) / len(ns), sum(X[v][1] for v in ns) / len(ns)) for _, ns in cells]

# signed areas: every cell must be counter-clockwise (positive) -- else flip its node list
neg = 0
for ci, (z, ns) in enumerate(cells):
    a = sum(X[ns[k]][0] * X[ns[(k + 1) % len(ns)]][1] - X[ns[(k + 1) % len(ns)]][0] * X[ns[k]][1] for k in range(len(ns)))
    if a <= 0:
        neg += 1
        cells[ci] = (z, ns[::-1])

edges = defaultdict(list)       # key -> [(cell id, n0, n1) as traversed counter-clockwise by that cell]
for ci, (z, ns) in enumerate(cells, start=1):
    for k in range(len(ns)):
        a, b = ns[k], ns[(k + 1) % len(ns)]
        edges[frozenset((a, b))].append((ci, a, b))

# Fluent 2D convention: for face (n0, n1, c0, c1), c0 is the cell on the RIGHT when walking n0 -> n1.
# A cell traverses its own edges counter-clockwise, so the cell lies on the LEFT of (a -> b);
# writing the face as (b, a) puts that cell on the right -> c0.
interior = defaultdict(list)
boundary = defaultdict(list)
for key, lst in edges.items():
    if len(lst) == 2:
        (c0, a, b), (c1, _, _) = lst
        z0, z1 = cells[c0 - 1][0], cells[c1 - 1][0]
        assert z0 == z1, "interior edge between two zones"
        assert key not in bedge, "boundary group edge has two cells"
        interior[z0].append((b, a, c0, c1))
    elif len(lst) == 1:
        c0, a, b = lst[0]
        name = bedge.get(key)
        assert name is not None, "unlabelled boundary edge at %s" % (X[a],)
        boundary[name].append((b, a, c0, 0))
    else:
        raise SystemExit("non-manifold edge")
assert set(bedge) <= set(edges), "boundary edge with no cell"

# check the right-hand convention on a sample: c0 centroid must be right of n0->n1
for name, fl in list(boundary.items()) + list(interior.items()):
    for (n0, n1, c0, _) in fl[:: max(1, len(fl) // 50)]:
        dx, dy = X[n1][0] - X[n0][0], X[n1][1] - X[n0][1]
        mx, my = 0.5 * (X[n0][0] + X[n1][0]), 0.5 * (X[n0][1] + X[n1][1])
        assert (cent[c0][0] - mx) * dy - (cent[c0][1] - my) * dx > 0, name

# ---------- write Fluent ASCII .msh ----------
out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
nf = sum(len(v) for v in interior.values()) + sum(len(v) for v in boundary.values())
lines = ['(0 "CycloDrone-M2 v21.1 rev 6 mid-span section (z 129 mm), 2D, metres. fluent/tools/mesh_fluent2d.py")',
         "(2 2)",
         "(10 (0 1 %x 0 2))" % len(used),
         "(12 (0 1 %x 0))" % len(cells),
         "(13 (0 1 %x 0))" % nf,
         "(10 (1 1 %x 1 2)(" % len(used)]
lines += ["%.10e %.10e" % X[i] for i in range(1, len(X))]
lines.append("))")
first = 1
stats = {"cells": {}, "faces": {}}
for z, zid in CELL.items():
    zc = [c for c in cells if c[0] == z]
    types = {len(ns) for _, ns in zc}
    last = first + len(zc) - 1
    if len(types) == 1:
        lines.append("(12 (%x %x %x 1 %x))" % (zid, first, last, 1 if types == {3} else 3))
    else:
        lines.append("(12 (%x %x %x 1 0)(" % (zid, first, last))
        tl = ["1" if len(ns) == 3 else "3" for _, ns in zc]
        lines += [" ".join(tl[i:i + 40]) for i in range(0, len(tl), 40)]
        lines.append("))")
    stats["cells"][z] = {"n": len(zc), "quads": sum(len(ns) == 4 for _, ns in zc)}
    first = last + 1
f0 = 1


def face_section(zid, bctype, fl):
    global f0
    lines.append("(13 (%x %x %x %x 2)(" % (zid, f0, f0 + len(fl) - 1, bctype))
    lines.extend("%x %x %x %x" % f for f in fl)
    lines.append("))")
    f0 += len(fl)


for z, zid in INTERIOR.items():
    face_section(zid, 0x2, interior[z]); stats["faces"]["interior-" + z] = len(interior[z])
for name, (zid, typ, code) in BND.items():
    face_section(zid, code, boundary[name]); stats["faces"][name] = len(boundary[name])
for z, zid in CELL.items():
    lines.append("(45 (%d fluid %s)())" % (zid, z))
for z, zid in INTERIOR.items():
    lines.append("(45 (%d interior interior-%s)())" % (zid, z))
for name, (zid, typ, code) in BND.items():
    lines.append("(45 (%d %s %s)())" % (zid, typ, name))
out.write_text("\n".join(lines) + "\n")
import gzip, shutil
with open(out, "rb") as fi, gzip.open(str(out) + ".gz", "wb", 9) as fo:
    shutil.copyfileobj(fi, fo)

# zone IDs + geometry for the UDF
hdr = ["/* generated by fluent/tools/mesh_fluent2d.py -- do not edit */",
       "#define ZID_ROTOR %d" % CELL["rotor"], "#define ZID_SHAFT %d" % BND["shaft"][0]]
hdr += ["#define ZID_BLADE%d %d\n#define ZID_WALL%d %d" % (j + 1, CELL["blade%d" % (j + 1)], j + 1, BND["blade%d-wall" % (j + 1)][0]) for j in range(N)]
(ROOT / "fluent/udf").mkdir(parents=True, exist_ok=True)
(ROOT / "fluent/udf/zone_ids.h").write_text("\n".join(hdr) + "\n")

# quality: min/max angle and aspect of the quads, min area
mina = min(abs(sum(X[ns[k]][0] * X[ns[(k + 1) % len(ns)]][1] - X[ns[(k + 1) % len(ns)]][0] * X[ns[k]][1] for k in range(len(ns)))) / 2 for _, ns in cells)
stats.update(level=args.level, nodes=len(used), total_cells=len(cells), total_faces=nf, flipped_cells=neg,
             bl_growth_ratio=round(gr, 4), first_cell_m=g["y1"], min_cell_area_m2=mina,
             radii_m=dict(shaft=R_SHAFT, blade_disc=R_BD, rotor=R_ROT, far=R_FAR),
             pitch0_deg=[round(kin.pitch_deg(j * math.pi / 2, args.e_mm / 1000), 3) for j in range(N)],
             zone_ids=dict(cells=CELL, interiors=INTERIOR, boundaries={k: v[0] for k, v in BND.items()}))
Path(str(out) + ".json").write_text(json.dumps(stats, indent=1))
print(json.dumps({k: stats[k] for k in ("nodes", "total_cells", "total_faces", "flipped_cells", "bl_growth_ratio", "pitch0_deg")}))
print("wrote", out)
