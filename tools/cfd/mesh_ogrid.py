"""Wall-resolved 2D cyclorotor mesh with a structured O-grid around each blade (Gmsh geo kernel).

Per blade: three transfinite quad strips (upper surface, blunt TE, lower surface) between the
airfoil and a normal-offset curve, geometric growth from the wall (first cell y1), then an
unstructured triangle region out to the blade-disc NCC circle. Rotor and far-field zones as
in make_cyclo2d.py, every NCC interface built from separate (duplicated) circles.
Extruded one cell in z (structured). Used by make_cyclo2d.py --ogrid.
"""
import math

import gmsh


def _circle(geo, cx, cy, r, lc, phase=0.0):
    c = geo.addPoint(cx, cy, 0, lc)
    p = [geo.addPoint(cx + r * math.cos(k * math.pi / 2 + phase), cy + r * math.sin(k * math.pi / 2 + phase), 0, lc) for k in range(4)]
    return [geo.addCircleArc(p[k], c, p[(k + 1) % 4]) for k in range(4)]


def _airfoil_local(tk, n, open_te=True):
    k4 = -0.1015 if open_te else -0.1036
    xs = [0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]
    yt = [5 * tk * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 + k4 * x ** 4) for x in xs]
    return xs, yt


def build(path, N, R, C, TK, PIV, piv, a0, R_SHAFT, R_BD, R_ROT, RD, SPAN,
          y1=1.0e-5, n_bl=26, h_bl=2.5e-3, n_surf=150, n_te=6, lc_wall=6e-4, lc_bd=1.2e-3,
          lc_rot=2.0e-3, lc_far=0.12):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    # Duplicated NCC interface circles must stay separate. Auto-coherence stays ON (needed for a
    # consistent extruded mesh); the two copies of each interface start their arcs 45 deg apart,
    # so their end points never coincide and they are not merged.
    geo = gmsh.model.geo
    # growth ratio from y1, n_bl, total thickness h_bl
    r = 1.05
    for _ in range(200):
        s = y1 * (r ** n_bl - 1) / (r - 1)
        r += (0.0005 if s < h_bl else -0.0005)
    surfs = {}
    # far field
    outer = _circle(geo, 0, 0, RD, lc_far)
    far_if = _circle(geo, 0, 0, R_ROT, lc_rot)
    surfs["farfield"] = [geo.addPlaneSurface([geo.addCurveLoop(outer), geo.addCurveLoop(far_if)])]
    # rotor zone
    rot_if = _circle(geo, 0, 0, R_ROT, lc_rot, phase=math.pi / 4)
    shaft = _circle(geo, 0, 0, R_SHAFT, 0.8e-3)
    holes = [geo.addCurveLoop(shaft)]
    for j in range(N):
        holes.append(geo.addCurveLoop(_circle(geo, piv[j][0], piv[j][1], R_BD, lc_bd)))
    surfs["rotor"] = [geo.addPlaneSurface([geo.addCurveLoop(rot_if)] + holes)]
    # blades
    xs, yt = _airfoil_local(TK, 120)
    for j in range(N):
        ca, sa = math.cos(a0[j]), math.sin(a0[j])

        def W(x, y):   # local chord (x 0..1 from LE, y up) -> world, LE along +u(alpha)
            lx, ly = (PIV - x) * C, y * C
            return piv[j][0] + lx * ca - ly * sa, piv[j][1] + lx * sa + ly * ca

        def normal(side, i):
            # outward normal in local chord coords for surface point i (side +1 upper, -1 lower)
            i0, i1 = max(i - 1, 0), min(i + 1, len(xs) - 1)
            tx, ty = xs[i1] - xs[i0], side * (yt[i1] - yt[i0])
            nx, ny = -ty, tx
            if side < 0:
                nx, ny = -nx, -ny
            m = math.hypot(nx, ny); return nx / m, ny / m

        def to_world_vec(nx, ny):   # local (x towards TE, y up) -> world direction
            vx, vy = -nx, ny        # local x axis maps to -u(alpha)
            return vx * ca - vy * sa, vx * sa + vy * ca
        # wall points and offset points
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
                dx, dy = to_world_vec(nx, ny)
                P.append(geo.addPoint(wx, wy, 0, lc_wall))
                O.append(geo.addPoint(wx + h_bl * dx, wy + h_bl * dy, 0, lc_wall))
        up = geo.addSpline(P_up); lo = geo.addSpline(P_lo)
        oup = geo.addSpline(O_up); olo = geo.addSpline(O_lo)
        te = geo.addLine(P_up[-1], P_lo[-1]); ote = geo.addLine(O_up[-1], O_lo[-1])
        c_le = geo.addLine(P_up[0], O_up[0]); c_tu = geo.addLine(P_up[-1], O_up[-1]); c_tl = geo.addLine(P_lo[-1], O_lo[-1])
        s_up = geo.addPlaneSurface([geo.addCurveLoop([up, c_tu, -oup, -c_le])])
        s_te = geo.addPlaneSurface([geo.addCurveLoop([te, c_tl, -ote, -c_tu])])
        s_lo = geo.addPlaneSurface([geo.addCurveLoop([lo, c_tl, -olo, -c_le])])
        disc = _circle(geo, piv[j][0], piv[j][1], R_BD, lc_bd, phase=math.pi / 4)
        s_out = geo.addPlaneSurface([geo.addCurveLoop(disc), geo.addCurveLoop([oup, ote, -olo])])
        # geo-kernel mesh constraints (gmsh.model.mesh.* would be reset by later geo.synchronize())
        for cv in (up, lo, oup, olo):
            geo.mesh.setTransfiniteCurve(cv, n_surf, "Bump", 0.25)
        for cv in (te, ote):
            geo.mesh.setTransfiniteCurve(cv, n_te)
        for cv in (c_le, c_tu, c_tl):
            geo.mesh.setTransfiniteCurve(cv, n_bl + 1, "Progression", r)
        for s in (s_up, s_te, s_lo):
            geo.mesh.setTransfiniteSurface(s)
            geo.mesh.setRecombine(2, s)
        surfs["blade%d" % (j + 1)] = [s_up, s_te, s_lo, s_out]
    geo.synchronize()
    # extrude every surface one layer (structured); geo kernel keeps shared lateral faces shared
    zone_vols = {}
    for zone, ss in surfs.items():
        ext = geo.extrude([(2, s) for s in ss], 0, 0, SPAN, numElements=[1], recombine=True)
        zone_vols[zone] = [e[1] for e in ext if e[0] == 3]
    geo.synchronize()
    for zone, vs in zone_vols.items():
        gmsh.model.addPhysicalGroup(3, vs, name=zone)
    vol2zone = {v: z for z, vs in zone_vols.items() for v in vs}
    groups = {}
    for _, s in gmsh.model.getEntities(2):
        up_v, _ = gmsh.model.getAdjacencies(2, s)
        x0, y0, z0, x1, y1_, z1 = gmsh.model.getBoundingBox(2, s)
        if abs(z1 - z0) < 1e-6:
            groups.setdefault("frontAndBack", []).append(s); continue
        if len(up_v) != 1:
            continue                         # internal face inside one zone (O-grid / triangles)
        zone = vol2zone[up_v[0]]
        b = gmsh.model.getParametrizationBounds(2, s)
        pt = gmsh.model.getValue(2, s, [0.5 * (b[0][0] + b[1][0]), 0.5 * (b[0][1] + b[1][1])])
        rc = math.hypot(pt[0], pt[1])
        if zone == "farfield":
            name = "outer" if abs(rc - RD) < 1e-6 * RD + 1e-7 else "farInterface"
        elif zone == "rotor":
            if abs(rc - R_ROT) < 1e-7:
                name = "rotorInterface"
            elif abs(rc - R_SHAFT) < 1e-7:
                name = "shaft"
            else:
                k = min(range(N), key=lambda q: abs(math.hypot(pt[0] - piv[q][0], pt[1] - piv[q][1]) - R_BD))
                name = "rotorHole%d" % (k + 1)
        else:
            k = int(zone[5:]) - 1
            dp = math.hypot(pt[0] - piv[k][0], pt[1] - piv[k][1])
            name = ("bladeDisc%d" % (k + 1)) if abs(dp - R_BD) < 1e-7 else ("blade%dWall" % (k + 1))
        groups.setdefault(name, []).append(s)
    for name, ss in groups.items():
        gmsh.model.addPhysicalGroup(2, ss, name=name)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
    gmsh.model.mesh.generate(3)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.SaveWithoutOrphans", 1)   # drop arc-centre nodes (unused points)
    gmsh.write(str(path))
    ncells = sum(len(t) for t in gmsh.model.mesh.getElements(3)[1])
    names = sorted(groups)
    gmsh.finalize()
    return ncells, r, names
