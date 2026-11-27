"""2D cyclorotor mesh for Ansys Fluent (2ddp), CycloDrone-M2 / CAD v21.1 rev 6 aerodynamic section.

Geometry and O-grid recipe copied from the team's OpenFOAM generator
(Git_files/Cyclorotor-IITB-main/tools/cfd/make_cyclo2d.py + mesh_ogrid.py, production case og_prod):
  4 x NACA 0015 (open TE), c 70 mm, pivot radius R 110 mm, pivot 25 % c, four-bar e 14 mm,
  crank 25 mm, rod 115.08 mm, clockwise rotation; O-grid 22 layers, y1 2e-5 m, 150 pts/side, 4 across TE.
Zones: farfield (r 0.178..2.2 m) | rotor (r 0.0075..0.178 m with 4 holes) | blade1..4 (disc r 0.06 m about each pivot).
Writes a Fluent ASCII mesh (.msh, metres) directly, plus geometry metadata (JSON) for the UDF.

Usage: python make_mesh_fluent.py OUT.msh [--level coarse|medium|test] [--orient left|right]
"""
import argparse
import json
import math
from pathlib import Path

import gmsh

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--level", default="coarse", choices=["coarse", "medium", "test"])
ap.add_argument("--orient", default="left", choices=["left", "right"],
                help="side of c0 when walking a face from n0 to n1")
ap.add_argument("--ecc", type=float, default=0.014,
                help="four-bar eccentricity (m): sets the blades' STARTING angles, so it must equal the run's e")
ap.add_argument("--chord", type=float, default=0.070,
                help="blade chord (m), pivot stays at 25 %% chord; Stage B 23-11-2026 (default 0.070 = baseline)")
ap.add_argument("--blades", type=int, default=4, help="number of blades; Stage C 23-11-2026 (default 4 = baseline)")
ap.add_argument("--pivot", type=float, default=0.25,
                help="pivot position as a fraction of chord from the LE; Stage P 24-11-2026 (default 0.25 = baseline)")
ap.add_argument("--wind", action="store_true",
                help="crosswind case (27-11-2026): outer circle split into 'inlet' (x < 0 half, velocity inlet) and "
                     "'outlet' (x > 0 half, pressure outlet). Cells are identical to the hover mesh.")
ap.add_argument("--wind_dir", choices=["+x", "-x", "+y", "-y"], default="+x",
                help="direction the wind blows TOWARDS (27-11-2026); the inlet is the opposite half circle. "
                     "Thrust is close to +x, so +x = up through the rotor, -x = down from the top, +y/-y = sideways")
ap.add_argument("--wind_angle", type=float, default=None,
                help="any wind direction (28-11-2026 wind study): angle in degrees from +x, counter-clockwise, of the "
                     "direction the wind blows TOWARDS. The outer circle is split at +/-90 deg from it, so the inlet is "
                     "exactly the upwind half. Overrides --wind_dir. Only the 4 far-boundary points move.")
args = ap.parse_args()

# ---------------- geometry (identical to make_cyclo2d.py) ----------------
N, R, C, TK, PIV = args.blades, 0.110, args.chord, 0.15, args.pivot
D, E, L, SENSE = 0.025, args.ecc, 0.11508, -1.0
R_SHAFT = 0.0075
R_BD = 0.060
R_ROT = R + R_BD + 0.008          # 0.178
RD = 20 * R                       # 2.2

LEVELS = {  # og_prod = coarse; og_medium-like = medium (r ~1.41 in layers / sizes); test = quick check mesh
    "coarse": dict(y1=2e-5, n_bl=22, h_bl=2.5e-3, n_surf=150, n_te=4, lc_wall=6e-4, lc_bd=1.2e-3, lc_rot=2.0e-3, lc_far=0.12),
    "medium": dict(y1=1.414e-5, n_bl=31, h_bl=2.5e-3, n_surf=180, n_te=6, lc_wall=4.2e-4, lc_bd=0.85e-3, lc_rot=1.41e-3, lc_far=0.085),
    "test":   dict(y1=1e-4, n_bl=8, h_bl=2.5e-3, n_surf=40, n_te=3, lc_wall=2e-3, lc_bd=4e-3, lc_rot=8e-3, lc_far=0.3),
}
P = dict(LEVELS[args.level])
# blade O-grid geometrically similar to the 70 mm baseline (a fixed 2.5 mm band folded at the 60 mm TE, 23-11-2026);
# first-cell height y1 and point counts unchanged. Scale is exactly 1 at 70 mm, so baseline meshes are unchanged.
for k in ("h_bl", "lc_wall"):
    P[k] = P[k] * (C / 0.070)
# the blade's O-grid must stay inside its sliding disc (TE + boundary layer, and LE + boundary layer, with 3 mm spare)
assert max(1 - PIV, PIV) * C + P["h_bl"] + 0.003 < R_BD, "chord %g m does not fit in the %g m disc" % (C, R_BD)
# neighbouring sliding discs need rotor-zone cells between them (at least 4 mm)
assert 2 * R * math.sin(math.pi / N) - 2 * R_BD > 0.004, "%d blades: discs of radius %g m overlap" % (N, R_BD)


def wrap(a):
    while a > math.pi: a -= 2 * math.pi
    while a <= -math.pi: a += 2 * math.pi
    return a


def alpha(az, ecc=E, ecc_deg=0.0):
    """absolute chord angle of the blade at azimuth az (four-bar, CW rotation) - make_cyclo2d.py"""
    e = (ecc * math.cos(math.radians(ecc_deg)), ecc * math.sin(math.radians(ecc_deg)))
    p = (R * math.cos(az), R * math.sin(az))
    tg = az + SENSE * math.pi / 2
    wx, wy = p[0] - e[0], p[1] - e[1]
    wl = math.hypot(wx, wy)
    r = (L * L - D * D - wl * wl) / (2 * D * wl)
    b, dl = math.atan2(wy, wx), math.acos(max(-1, min(1, r)))
    return min((b - dl, b + dl), key=lambda a: abs(wrap(a - tg)))


piv = [(R * math.cos(2 * math.pi * j / N), R * math.sin(2 * math.pi * j / N)) for j in range(N)]
a0 = [alpha(2 * math.pi * j / N) for j in range(N)]

# ---------------- gmsh geometry (geo kernel, as mesh_ogrid.py, 2D only) ----------------
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
geo = gmsh.model.geo


def circle(cx, cy, r, lc, phase=0.0):
    c = geo.addPoint(cx, cy, 0, lc)
    p = [geo.addPoint(cx + r * math.cos(k * math.pi / 2 + phase), cy + r * math.sin(k * math.pi / 2 + phase), 0, lc) for k in range(4)]
    return [geo.addCircleArc(p[k], c, p[(k + 1) % 4]) for k in range(4)]


y1, n_bl, h_bl, n_surf, n_te = P["y1"], P["n_bl"], P["h_bl"], P["n_surf"], P["n_te"]
gr = 1.05
for _ in range(400):
    s = y1 * (gr ** n_bl - 1) / (gr - 1)
    gr += (0.0005 if s < h_bl else -0.0005)

bcurves = {}            # boundary name -> curve tags
zones = {}              # cell zone name -> surface tags
WA = args.wind_angle is not None
outer = circle(0, 0, RD, P["lc_far"], phase=math.radians(args.wind_angle + 90.0) if WA else 0.0)
far_if = circle(0, 0, R_ROT, P["lc_rot"])
zones["farfield"] = [geo.addPlaneSurface([geo.addCurveLoop(outer), geo.addCurveLoop(far_if)])]
bcurves["if-far"] = far_if
if WA:
    args.wind = True
if args.wind:   # arcs 0..3 run 0-90, 90-180, 180-270, 270-360 deg (+ phase): the inlet is the upwind half circle
    ia = [0, 1] if WA else {"+x": [1, 2], "-x": [3, 0], "+y": [2, 3], "-y": [0, 1]}[args.wind_dir]
    bcurves["inlet"] = [outer[i] for i in ia]
    bcurves["outlet"] = [outer[i] for i in range(4) if i not in ia]
else:
    bcurves["outer"] = outer
OUTER_ZONES = ["inlet", "outlet"] if args.wind else ["outer"]
rot_if = circle(0, 0, R_ROT, P["lc_rot"], phase=math.pi / 4)
shaft = circle(0, 0, R_SHAFT, 0.8e-3 if args.level != "test" else 2e-3)
bcurves["if-rotor"], bcurves["shaft"] = rot_if, shaft
loops = [geo.addCurveLoop(shaft)]
for j in range(N):
    hole = circle(piv[j][0], piv[j][1], R_BD, P["lc_bd"])
    bcurves["if-hole%d" % (j + 1)] = hole
    loops.append(geo.addCurveLoop(hole))
zones["rotor"] = [geo.addPlaneSurface([geo.addCurveLoop(rot_if)] + loops)]

k4 = -0.1015
xs = [0.5 * (1 - math.cos(math.pi * i / 120)) for i in range(121)]
yt = [5 * TK * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 + k4 * x ** 4) for x in xs]
for j in range(N):
    ca, sa = math.cos(a0[j]), math.sin(a0[j])

    def W(x, y):
        lx, ly = (PIV - x) * C, y * C
        return piv[j][0] + lx * ca - ly * sa, piv[j][1] + lx * sa + ly * ca

    def normal(side, i):
        i0, i1 = max(i - 1, 0), min(i + 1, len(xs) - 1)
        tx, ty = xs[i1] - xs[i0], side * (yt[i1] - yt[i0])
        nx, ny = -ty, tx
        if side < 0:
            nx, ny = -nx, -ny
        m = math.hypot(nx, ny)
        return nx / m, ny / m

    def to_world_vec(nx, ny):
        vx, vy = -nx, ny
        return vx * ca - vy * sa, vx * sa + vy * ca

    P_up, P_lo, O_up, O_lo = [], [], [], []
    for i in range(len(xs)):
        for side, PP, OO in ((1, P_up, O_up), (-1, P_lo, O_lo)):
            if i == 0 and side < 0:
                PP.append(P_up[0]); OO.append(O_up[0]); continue
            wx, wy = W(xs[i], side * yt[i])
            if i == 0:
                nx, ny = -1.0, 0.0
            elif i == len(xs) - 1:
                sx, sy = normal(side, i)
                nx, ny = sx + 1.0, sy; m = math.hypot(nx, ny); nx, ny = nx / m, ny / m
            else:
                nx, ny = normal(side, i)
            dx, dy = to_world_vec(nx, ny)
            PP.append(geo.addPoint(wx, wy, 0, P["lc_wall"]))
            OO.append(geo.addPoint(wx + h_bl * dx, wy + h_bl * dy, 0, P["lc_wall"]))
    up = geo.addSpline(P_up); lo = geo.addSpline(P_lo)
    oup = geo.addSpline(O_up); olo = geo.addSpline(O_lo)
    te = geo.addLine(P_up[-1], P_lo[-1]); ote = geo.addLine(O_up[-1], O_lo[-1])
    c_le = geo.addLine(P_up[0], O_up[0]); c_tu = geo.addLine(P_up[-1], O_up[-1]); c_tl = geo.addLine(P_lo[-1], O_lo[-1])
    s_up = geo.addPlaneSurface([geo.addCurveLoop([up, c_tu, -oup, -c_le])])
    s_te = geo.addPlaneSurface([geo.addCurveLoop([te, c_tl, -ote, -c_tu])])
    s_lo = geo.addPlaneSurface([geo.addCurveLoop([lo, c_tl, -olo, -c_le])])
    disc = circle(piv[j][0], piv[j][1], R_BD, P["lc_bd"], phase=math.pi / 4)
    s_out = geo.addPlaneSurface([geo.addCurveLoop(disc), geo.addCurveLoop([oup, ote, -olo])])
    for cv in (up, lo, oup, olo):
        geo.mesh.setTransfiniteCurve(cv, n_surf, "Bump", 0.25)
    for cv in (te, ote):
        geo.mesh.setTransfiniteCurve(cv, n_te)
    for cv in (c_le, c_tu, c_tl):
        geo.mesh.setTransfiniteCurve(cv, n_bl + 1, "Progression", gr)
    for s in (s_up, s_te, s_lo):
        geo.mesh.setTransfiniteSurface(s)
        geo.mesh.setRecombine(2, s)
    zones["blade%d" % (j + 1)] = [s_up, s_te, s_lo, s_out]
    bcurves["blade%d-wall" % (j + 1)] = [up, lo, te]
    bcurves["if-disc%d" % (j + 1)] = disc
geo.synchronize()
gmsh.option.setNumber("Mesh.Algorithm", 6)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
gmsh.model.mesh.generate(2)

# ---------------- collect nodes / cells / boundary edges ----------------
tags, coords, _ = gmsh.model.mesh.getNodes()
nid = {}
X = []
for t, k in zip(tags, range(len(tags))):
    nid[int(t)] = k + 1
    X.append((coords[3 * k], coords[3 * k + 1]))

ZONE_ORDER = ["farfield", "rotor"] + ["blade%d" % (j + 1) for j in range(N)]
cells = []          # (zone, [node ids])
for z in ZONE_ORDER:
    for s in zones[z]:
        etypes, _, enodes = gmsh.model.mesh.getElements(2, s)
        for et, en in zip(etypes, enodes):
            nn = {2: 3, 3: 4}[int(et)]
            for k in range(0, len(en), nn):
                cells.append((z, [nid[int(v)] for v in en[k:k + nn]]))

bedge = {}          # frozenset(n0,n1) -> boundary name
for name, cvs in bcurves.items():
    for cv in cvs:
        etypes, _, enodes = gmsh.model.mesh.getElements(1, cv)
        for et, en in zip(etypes, enodes):
            for k in range(0, len(en), 2):
                bedge[frozenset((nid[int(en[k])], nid[int(en[k + 1])]))] = name
gmsh.finalize()

# cell centroids and signed areas (make every cell counter-clockwise)
nflip = 0
cent = []
for i, (z, nn) in enumerate(cells):
    a = 0.0
    for k in range(len(nn)):
        x0, y0 = X[nn[k] - 1]; x1, y1_ = X[nn[(k + 1) % len(nn)] - 1]
        a += x0 * y1_ - x1 * y0
    if a < 0:
        nn.reverse(); nflip += 1
    cx = sum(X[v - 1][0] for v in nn) / len(nn); cy = sum(X[v - 1][1] for v in nn) / len(nn)
    cent.append((cx, cy))

# edges -> adjacent cells (cell ids are 1-based in file order)
emap = {}
for ci, (z, nn) in enumerate(cells, start=1):
    for k in range(len(nn)):
        a, b = nn[k], nn[(k + 1) % len(nn)]
        emap.setdefault(frozenset((a, b)), []).append((ci, a, b))

faces_by_zone = {}  # face zone name -> list of (n0, n1, c0, c1)
bad = 0
for key, lst in emap.items():
    if len(lst) == 2:
        (c0, a, b), (c1, _, _) = lst
        zname = "int-" + cells[c0 - 1][0]
        if cells[c0 - 1][0] != cells[c1 - 1][0]:
            bad += 1
        # in a CCW cell, walking a->b the cell lies on the LEFT
        n0, n1 = (a, b) if args.orient == "left" else (b, a)
        faces_by_zone.setdefault(zname, []).append((n0, n1, c0, c1))
    elif len(lst) == 1:
        c0, a, b = lst[0]
        name = bedge.get(key)
        if name is None:
            bad += 1; name = "unassigned"
        n0, n1 = (a, b) if args.orient == "left" else (b, a)
        faces_by_zone.setdefault(name, []).append((n0, n1, c0, 0))
    else:
        bad += 1

# ---------------- write Fluent ASCII mesh ----------------
BC = {"interior": 0x2, "wall": 0x3, "pressure-outlet": 0x5, "velocity-inlet": 0xa, "interface": 0x18}


def ftype(name):
    if name.startswith("int-"): return "interior"
    if name in ("outer", "outlet"): return "pressure-outlet"
    if name == "inlet": return "velocity-inlet"
    if name.startswith("if-"): return "interface"
    return "wall"


out = Path(args.out)
nn_total, nc_total = len(X), len(cells)
fzones = ["int-" + z for z in ZONE_ORDER] + OUTER_ZONES + ["if-far", "if-rotor", "shaft"] + \
         ["if-hole%d" % (j + 1) for j in range(N)] + ["if-disc%d" % (j + 1) for j in range(N)] + \
         ["blade%d-wall" % (j + 1) for j in range(N)]
if "unassigned" in faces_by_zone:
    fzones.append("unassigned")
nf_total = sum(len(faces_by_zone[z]) for z in fzones)
with out.open("w", newline="\n") as f:
    f.write('(0 "CycloDrone-M2 2D cyclorotor, CAD v21.1 rev 6 section; from make_mesh_fluent.py (%s)")\n' % args.level)
    f.write("(2 2)\n")
    f.write("(10 (0 1 %x 0 2))\n" % nn_total)
    f.write("(10 (1 1 %x 1 2)(\n" % nn_total)
    for x, y in X:
        f.write("%.12e %.12e\n" % (x, y))
    f.write("))\n")
    f.write("(12 (0 1 %x 0))\n" % nc_total)
    zid = 2
    first = 1
    cell_zone_ids = {}
    for z in ZONE_ORDER:
        zc = [c for c in cells if c[0] == z]
        last = first + len(zc) - 1
        f.write("(12 (%x %x %x 1 0)(\n" % (zid, first, last))
        f.write("\n".join(" ".join("1" if len(c[1]) == 3 else "3" for c in zc[i:i + 40]) for i in range(0, len(zc), 40)))
        f.write("\n))\n")
        cell_zone_ids[z] = zid
        zid += 1; first = last + 1
    f.write("(13 (0 1 %x 0))\n" % nf_total)
    first = 1
    face_zone_ids = {}
    for z in fzones:
        lst = faces_by_zone[z]
        last = first + len(lst) - 1
        f.write("(13 (%x %x %x %x 2)(\n" % (zid, first, last, BC[ftype(z)]))
        for n0, n1, c0, c1 in lst:
            f.write("%x %x %x %x\n" % (n0, n1, c0, c1))
        f.write("))\n")
        face_zone_ids[z] = zid
        zid += 1; first = last + 1
    for z, i in cell_zone_ids.items():
        f.write("(45 (%d fluid %s)())\n" % (i, z))
    for z, i in face_zone_ids.items():
        f.write("(45 (%d %s %s)())\n" % (i, ftype(z), z))

meta = dict(level=args.level, orient=args.orient, wind_split=bool(args.wind), wind_dir=args.wind_dir if args.wind else None,
            wind_angle=(args.wind_angle if WA else {"+x": 0.0, "-x": 180.0, "+y": 90.0, "-y": 270.0}[args.wind_dir]) if args.wind else None, nodes=nn_total, cells=nc_total, faces=nf_total,
            cells_per_zone={z: sum(1 for c in cells if c[0] == z) for z in ZONE_ORDER},
            faces_per_zone={z: len(faces_by_zone[z]) for z in fzones},
            bl_growth=gr, flipped_cells=nflip, topology_errors=bad,
            N=N, R=R, C=C, TK=TK, PIV=PIV, crank=D, ecc=E, rod=L, sense=SENSE,
            R_SHAFT=R_SHAFT, R_BD=R_BD, R_ROT=R_ROT, RD=RD,
            pivots=piv, alpha0_rad=a0,
            pitch0_deg=[math.degrees(wrap(a0[j] - (2 * math.pi * j / N - math.pi / 2))) for j in range(N)])
out.with_suffix(".json").write_text(json.dumps(meta, indent=1))
print(json.dumps({k: meta[k] for k in ("level", "nodes", "cells", "faces", "cells_per_zone", "bl_growth", "flipped_cells", "topology_errors", "pitch0_deg")}, indent=1))
