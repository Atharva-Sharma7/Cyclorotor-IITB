"""Generate a 2D URANS OpenFOAM (Foundation v14) case of the v16 cyclorotor mid-span section.

Topology (rotor axis = z, clockwise rotation as in cyclorotor_v16.lsp):
  farfield (stationary disc, radius RD)  |NCC|  rotor zone (disc r = R_ROT, rotating)
  rotor zone contains 4 blade discs (r = R_BD about each pivot)  |NCC|  and the shaft wall.
  Each blade disc: rotor rotation (rotatingMotion) composed with the exact four-bar pitch
  history (sixDoFMotion, repeated table about the initial pivot) via multiMotion.
Mesh: Gmsh (OCC), boundary layer on the airfoil, extruded 1 cell in z, written as msh2.
Usage:  python tools/cfd/make_cyclo2d.py <case_dir> [--level coarse|medium|fine] [--rpm 1880]
                                           [--revs 3] [--dtheta 1.0] [--rd 20]
"""
import argparse
import math
import shutil
from pathlib import Path

import gmsh

ap = argparse.ArgumentParser()
ap.add_argument("case")
ap.add_argument("--level", default="coarse")
ap.add_argument("--rpm", type=float, default=1880.0)
ap.add_argument("--revs", type=float, default=3.0)
ap.add_argument("--dtheta", type=float, default=1.0, help="degrees of rotor rotation per time step")
ap.add_argument("--rd", type=float, default=20.0, help="far-field radius in rotor radii")
ap.add_argument("--nobl", action="store_true", help="no boundary-layer prisms (wall-function smoke mesh)")
ap.add_argument("--ramp_revs", type=float, default=0.0, help="smooth spin-up over this many revolutions (tables)")
ap.add_argument("--maxco", type=float, default=0.0, help="adaptive time step with this max Courant (dtheta = max step)")
ap.add_argument("--nte", type=int, default=6)
ap.add_argument("--ogrid", action="store_true", help="structured O-grid, wall-resolved (y+~1)")
ap.add_argument("--y1", type=float, default=1.0e-5)
ap.add_argument("--nbl_layers", type=int, default=26)
ap.add_argument("--nsurf", type=int, default=150)
ap.add_argument("--ecc_mm", type=float, default=14.0)
ap.add_argument("--rod_mm", type=float, default=115.08)
ap.add_argument("--ecc_deg", type=float, default=0.0, help="eccentric (thrust-vector) angle")
args = ap.parse_args()

# ---------------- v16 rotor (m) ----------------
N, R, C, TK, PIV = 4, 0.110, 0.070, 0.15, 0.25
D, E, L, SENSE = 0.025, args.ecc_mm / 1000.0, args.rod_mm / 1000.0, -1.0
R_SHAFT = 0.0075
R_BD = 0.060                     # blade-disc radius about the pivot (TE at 0.0525 m)
R_ROT = R + R_BD + 0.008         # rotor-zone radius
RD = args.rd * R
SPAN = 0.001                     # 2D thickness (forces are per this span)
OMEGA = args.rpm * 2 * math.pi / 60
LEV = {"coarse": dict(ds=8e-4, y1=4e-5, nbl=14, bd=2.0e-3, rot=3.0e-3, far=0.12),
       "medium": dict(ds=5e-4, y1=2e-5, nbl=20, bd=1.4e-3, rot=2.0e-3, far=0.10),
       "fine":   dict(ds=3.5e-4, y1=1e-5, nbl=26, bd=1.0e-3, rot=1.4e-3, far=0.08)}[args.level]


def wrap(a):
    while a > math.pi: a -= 2 * math.pi
    while a <= -math.pi: a += 2 * math.pi
    return a


def alpha(az):
    """absolute crank/chord angle for a blade at azimuth az (LISP v16 solver, CW rotation)."""
    e = (E * math.cos(math.radians(args.ecc_deg)), E * math.sin(math.radians(args.ecc_deg)))
    p = (R * math.cos(az), R * math.sin(az))
    tg = az + SENSE * math.pi / 2
    wx, wy = p[0] - e[0], p[1] - e[1]
    wl = math.hypot(wx, wy)
    r = (L * L - D * D - wl * wl) / (2 * D * wl)
    b, dl = math.atan2(wy, wx), math.acos(max(-1, min(1, r)))
    return min((b - dl, b + dl), key=lambda a: abs(wrap(a - tg)))


def naca(n=90):
    pts_u, pts_l = [], []
    for i in range(n + 1):
        x = 0.5 * (1 - math.cos(math.pi * i / n))
        yt = 5 * TK * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
        pts_u.append((x, yt)); pts_l.append((x, -yt))
    return pts_u, pts_l     # LE -> TE (open, blunt TE)


case = Path(args.case)
if case.exists():
    shutil.rmtree(case)
(case / "system").mkdir(parents=True); (case / "constant").mkdir(); (case / "0").mkdir()

# ---------------- mesh ----------------
if args.ogrid:
    import sys as _sys; _sys.path.insert(0, str(Path(__file__).parent))
    from mesh_ogrid import build as _build_ogrid
    piv = [(R * math.cos(2 * math.pi * j / N), R * math.sin(2 * math.pi * j / N)) for j in range(N)]
    a0 = [alpha(2 * math.pi * j / N) for j in range(N)]
    ncells, bl_ratio, patch_names = _build_ogrid(case / "cyclo2d.msh", N, R, C, TK, PIV, piv, a0, R_SHAFT, R_BD, R_ROT, RD, SPAN,
                                             y1=args.y1, n_bl=args.nbl_layers, n_surf=args.nsurf, n_te=args.nte)
    print("O-grid mesh: cells", ncells, "BL growth ratio %.3f" % bl_ratio, "patches", patch_names)
else:
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    far = occ.cut([(2, occ.addDisk(0, 0, 0, RD, RD))], [(2, occ.addDisk(0, 0, 0, R_ROT, R_ROT))])[0][0][1]
    holes = [(2, occ.addDisk(0, 0, 0, R_SHAFT, R_SHAFT))]
    piv, a0 = [], []
    for j in range(N):
        az = 2 * math.pi * j / N
        piv.append((R * math.cos(az), R * math.sin(az)))
        a0.append(alpha(az))
        holes.append((2, occ.addDisk(piv[j][0], piv[j][1], 0, R_BD, R_BD)))
    rot = occ.cut([(2, occ.addDisk(0, 0, 0, R_ROT, R_ROT))], holes)[0][0][1]
    blade_surf, airfoil_curves, te_points = [], [], []
    up, lo = naca()
    for j in range(N):
        ca, sa = math.cos(a0[j]), math.sin(a0[j])
        def xf(x, y):  # chord x (0 LE..1 TE) -> world; LE along +u(alpha), pivot at origin of blade
            lx, ly = (PIV - x) * C, y * C
            return piv[j][0] + lx * ca - ly * sa, piv[j][1] + lx * sa + ly * ca
        # open-TE NACA 4-digit (coefficient -0.1015): blunt TE of 0.315 % c (0.22 mm),
        # standard practice for CFD meshes (avoids degenerate fan cells at a sharp TE)
        pu = [occ.addPoint(*xf(x, y), 0) for x, y in up]
        pl = [occ.addPoint(*xf(x, y), 0) for x, y in lo[1:]]
        s_up = occ.addSpline(pu)
        s_lo = occ.addSpline([pu[0]] + pl)
        te = occ.addLine(pu[-1], pl[-1])
        te_points += [pu[-1], pl[-1]]
        loop = occ.addCurveLoop([s_up, te, -s_lo])
        af = occ.addPlaneSurface([loop])
        bd = occ.addDisk(piv[j][0], piv[j][1], 0, R_BD, R_BD)
        bs = occ.cut([(2, bd)], [(2, af)])[0][0][1]
        blade_surf.append(bs)
    occ.synchronize()
    # boundary layer + sizes
    for j, bs in enumerate(blade_surf):
        pass
    af_curves = []
    for j, bs in enumerate(blade_surf):
        for dim, c in gmsh.model.getBoundary([(2, bs)], oriented=False):
            x0, y0, _, x1, y1, _ = gmsh.model.getBoundingBox(1, c)
            if max(x1 - x0, y1 - y0) < 1.5 * R_BD:      # airfoil curves (not the disc circle)
                af_curves.append(c)
    bl = gmsh.model.mesh.field.add("BoundaryLayer")
    gmsh.model.mesh.field.setNumbers(bl, "CurvesList", af_curves)
    gmsh.model.mesh.field.setNumber(bl, "Size", LEV["y1"])
    gmsh.model.mesh.field.setNumber(bl, "Ratio", 1.2)
    gmsh.model.mesh.field.setNumber(bl, "NbLayers", LEV["nbl"])
    gmsh.model.mesh.field.setNumber(bl, "Quads", 1)
    gmsh.model.mesh.field.setNumbers(bl, "FanPointsList", te_points)
    if not args.nobl:
        gmsh.model.mesh.field.setAsBoundaryLayer(bl)
    dist = gmsh.model.mesh.field.add("Distance")
    gmsh.model.mesh.field.setNumbers(dist, "CurvesList", af_curves)
    gmsh.model.mesh.field.setNumber(dist, "Sampling", 200)
    th = gmsh.model.mesh.field.add("Threshold")
    gmsh.model.mesh.field.setNumber(th, "InField", dist)
    gmsh.model.mesh.field.setNumber(th, "SizeMin", LEV["ds"])
    gmsh.model.mesh.field.setNumber(th, "SizeMax", LEV["bd"])
    gmsh.model.mesh.field.setNumber(th, "DistMin", 0.002)
    gmsh.model.mesh.field.setNumber(th, "DistMax", 0.03)
    dc = gmsh.model.mesh.field.add("Distance")
    gmsh.model.mesh.field.setNumbers(dc, "PointsList", [occ.addPoint(0, 0, 0)])
    occ.synchronize()
    gmsh.model.mesh.field.setNumbers(dc, "PointsList", [gmsh.model.getEntities(0)[-1][1]])
    tf = gmsh.model.mesh.field.add("Threshold")
    gmsh.model.mesh.field.setNumber(tf, "InField", dc)
    gmsh.model.mesh.field.setNumber(tf, "SizeMin", LEV["rot"])
    gmsh.model.mesh.field.setNumber(tf, "SizeMax", LEV["far"])
    gmsh.model.mesh.field.setNumber(tf, "DistMin", R_ROT)
    gmsh.model.mesh.field.setNumber(tf, "DistMax", RD)
    rs = gmsh.model.mesh.field.add("Restrict")        # airfoil refinement only inside rotor/blade discs
    gmsh.model.mesh.field.setNumber(rs, "InField", th)
    gmsh.model.mesh.field.setNumbers(rs, "SurfacesList", [rot] + blade_surf)
    mn = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(mn, "FieldsList", [rs, tf])
    gmsh.model.mesh.field.setAsBackgroundMesh(mn)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    # extrude all surfaces 1 layer
    surfs = [(2, far), (2, rot)] + [(2, b) for b in blade_surf]
    ext = occ.extrude(surfs, 0, 0, SPAN, numElements=[1], recombine=True)
    occ.synchronize()
    vols = [e for e in ext if e[0] == 3]
    vol_far, vol_rot, vol_bl = vols[0][1], vols[1][1], [v[1] for v in vols[2:]]
    gmsh.model.addPhysicalGroup(3, [vol_far], name="farfield")
    gmsh.model.addPhysicalGroup(3, [vol_rot], name="rotor")
    for j, v in enumerate(vol_bl):
        gmsh.model.addPhysicalGroup(3, [v], name="blade%d" % (j + 1))
    groups = {}
    for dim, s in gmsh.model.getEntities(2):
        up_v, _ = gmsh.model.getAdjacencies(2, s)
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
        if abs(z1 - z0) < 1e-5:          # OCC bboxes are padded by the geometric tolerance
            groups.setdefault("frontAndBack", []).append(s); continue
        cx, cy, r = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.25 * ((x1 - x0) + (y1 - y0))
        v = up_v[0]
        if abs(r - RD) < 1e-3 * RD:
            name = "outer"
        elif abs(math.hypot(cx, cy)) < 1e-6 and abs(r - R_ROT) < 1e-4:
            name = "farInterface" if v == vol_far else "rotorInterface"
        elif abs(math.hypot(cx, cy)) < 1e-6 and abs(r - R_SHAFT) < 1e-4:
            name = "shaft"
        else:
            j = min(range(N), key=lambda k: math.hypot(cx - piv[k][0], cy - piv[k][1]))
            if abs(r - R_BD) < 1e-4:
                name = ("bladeDisc%d" % (j + 1)) if v == vol_bl[j] else ("rotorHole%d" % (j + 1))
            else:
                name = "blade%dWall" % (j + 1)
        groups.setdefault(name, []).append(s)
    for name, ss in groups.items():
        gmsh.model.addPhysicalGroup(2, ss, name=name)
    gmsh.model.mesh.generate(3)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.write(str(case / "cyclo2d.msh"))
    ncells = sum(len(t) for t in gmsh.model.mesh.getElements(3)[1])
    gmsh.finalize()

# ---------------- OpenFOAM dictionaries ----------------
HDR = "FoamFile\n{\n    format      ascii;\n    class       %s;\n    location    \"%s\";\n    object      %s;\n}\n"


def w(rel, cls, body):
    p = case / rel
    p.write_text(HDR % (cls, p.parent.name, p.name) + body)


period = 2 * math.pi / OMEGA
dt = math.radians(args.dtheta) / OMEGA
end = args.revs * period
ADJ = "\n".join(["adjustTimeStep  yes;", "maxCo           %g;" % args.maxco,
                 "maxDeltaT       %.8g;" % dt]) if args.maxco > 0 else "adjustTimeStep  no;"
w("system/controlDict", "dictionary", f"""
solver          incompressibleFluid;
startFrom       latestTime;
startTime       0;
stopAt          endTime;
endTime         {end:.8g};
deltaT          {dt:.8g};
{"writeControl    adjustableRunTime;" if args.maxco > 0 else "writeControl    timeStep;"}
writeInterval   {(period / 4) if args.maxco > 0 else int(round(90 / args.dtheta))};
purgeWrite      8;
writeFormat     binary;
writePrecision  8;
timeFormat      general;
timePrecision   10;
runTimeModifiable true;
{ADJ}
functions
{{
    #include "forcesFunctions"
}}
""")
fblk = ""
for j in range(N):
    fblk += f"""forces_blade{j+1}
{{
    type            forces;
    libs            ("libforces.so");
    patches         (blade{j+1}Wall);
    rho             rhoInf;
    rhoInf          1.2;
    CofR            ({piv[j][0]:.6f} {piv[j][1]:.6f} 0);
    writeControl    timeStep;
    writeInterval   1;
}}
"""
fblk += """forces_total
{
    type            forces;
    libs            ("libforces.so");
    patches         ("blade.*Wall" shaft);
    rho             rhoInf;
    rhoInf          1.2;
    CofR            (0 0 0);
    writeControl    timeStep;
    writeInterval   1;
}
"""
(case / "system" / "forcesFunctions").write_text(fblk)
w("system/fvSchemes", "dictionary", """
ddtSchemes { default backward; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(k) cellLimited Gauss linear 1; grad(omega) cellLimited Gauss linear 1; }
divSchemes
{
    default         none;
    div(phi,U)      Gauss linearUpwind grad(U);
    div(phi,k)      bounded Gauss upwind;
    div(phi,omega)  bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
""")
w("system/fvSolution", "dictionary", """
solvers
{
    "pcorr.*" { solver GAMG; smoother DICGaussSeidel; tolerance 1e-2; relTol 0; }
    p { solver GAMG; smoother DICGaussSeidel; tolerance 1e-7; relTol 0.01; }
    pFinal { $p; relTol 0; }
    "(U|k|omega)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-8; relTol 0.01; }
    "(U|k|omega)Final" { $U; relTol 0; }
}
PIMPLE
{
    correctPhi          no;
    correctMeshPhi      no;
    nOuterCorrectors    3;
    nCorrectors         2;
    nNonOrthogonalCorrectors 1;
}
relaxationFactors { equations { ".*" 1; } }
""")
w("system/decomposeParDict", "dictionary", "\nnumberOfSubdomains 8;\nmethod scotch;\n")
w("system/createNonConformalCouplesDict", "dictionary",
  "\nnonConformalCouples\n{\n    rotorFar { patches (rotorInterface farInterface); transform none; }\n" +
  "".join("    blade%d { patches (bladeDisc%d rotorHole%d); transform none; }\n" % (j + 1, j + 1, j + 1) for j in range(N)) + "}\n")
w("constant/physicalProperties", "dictionary", "\nviscosityModel  constant;\nnu              1.5e-05;\n")
w("constant/momentumTransport", "dictionary", "\nsimulationType RAS;\nRAS { model kOmegaSST; turbulence on; printCoeffs on; }\n")
# motion: rotor zone rotates (CW: axis -z); blades = rotation + exact four-bar pitch table
mot = f"""
mover
{{
    type            multiSolidBody;
    libs            ("libpointMeshMovers.so");

    rotor
    {{
        solidBodyMotionFunction
        {{
            type            rotatingMotion;
            origin          (0 0 0);
            axis            (0 0 -1);
            omega           {OMEGA:.8g};
        }}
    }}
"""
NT = 360
for j in range(N):
    rows, prev, unwrap = [], None, 0.0
    for k in range(NT + 1):
        t = period * k / NT
        az = 2 * math.pi * j / N - OMEGA * t
        a = alpha(az)
        phi = a - a0[j] + OMEGA * t
        if prev is not None:
            while phi + unwrap - prev > math.pi: unwrap -= 2 * math.pi
            while phi + unwrap - prev < -math.pi: unwrap += 2 * math.pi
        phi += unwrap; prev = phi
        rows.append("                    (%.10g (0 0 %.6f))" % (t, math.degrees(phi)))
    mot += f"""
    blade{j+1}
    {{
      solidBodyMotionFunction
      {{
        type            multiMotion;
        rotation
        {{
            type            rotatingMotion;
            origin          (0 0 0);
            axis            (0 0 -1);
            omega           {OMEGA:.8g};
        }}
        pitch
        {{
            type            sixDoFMotion;
            CofG            ({piv[j][0]:.8f} {piv[j][1]:.8f} 0);
            translation     (0 0 0);
            rotation
            {{
                type            repeat;
                period          {period:.10g};
                value
                {{
                    type            table;
                    values
                    (
{chr(10).join(rows)}
                    );
                }}
            }}
        }}
      }}
    }}
"""
mot += "}\n"
if args.ramp_revs > 0:
    # Smooth spin-up (needed for wall-resolved meshes): omega(t) = OMEGA (1 - cos(pi t / Tr)) / 2 for
    # t < Tr, then OMEGA. All zones are driven by explicit (non-repeating) angle tables over the whole
    # run, so the four-bar pitch stays exactly consistent with the ramped rotor angle.
    Tr = args.ramp_revs * period

    def theta(t):
        if t < Tr:
            return 0.5 * OMEGA * (t - Tr / math.pi * math.sin(math.pi * t / Tr))
        return 0.5 * OMEGA * Tr + OMEGA * (t - Tr)
    nrows = int(math.ceil((end + period) / period * 720))
    ts = [k * (end + period) / nrows for k in range(nrows + 1)]

    def table(vals):
        return "\n".join("                (%.10g (0 0 %.6f))" % (t, v) for t, v in zip(ts, vals))
    rot_tab = table([-math.degrees(theta(t)) for t in ts])     # clockwise = negative about +z
    mot = """
mover
{
    type            multiSolidBody;
    libs            ("libpointMeshMovers.so");

    rotor
    {
        solidBodyMotionFunction
        {
            type            sixDoFMotion;
            CofG            (0 0 0);
            translation     (0 0 0);
            rotation        { type table; values
            (
%s
            ); }
        }
    }
""" % rot_tab
    for j in range(N):
        vals, prev, unwrap = [], None, 0.0
        for t in ts:
            th = theta(t)
            phi = alpha(2 * math.pi * j / N - th) - a0[j] + th
            if prev is not None:
                while phi + unwrap - prev > math.pi: unwrap -= 2 * math.pi
                while phi + unwrap - prev < -math.pi: unwrap += 2 * math.pi
            phi += unwrap; prev = phi
            vals.append(math.degrees(phi))
        mot += """
    blade%d
    {
      solidBodyMotionFunction
      {
        type            multiMotion;
        spin            // rotor rotation (named 'spin': 'rotation' is a sixDoFMotion keyword)
        {
            type            sixDoFMotion;
            CofG            (0 0 0);
            translation     (0 0 0);
            rotation        { type table; values
            (
%s
            ); }
        }
        pitch
        {
            type            sixDoFMotion;
            CofG            (%.8f %.8f 0);
            translation     (0 0 0);
            rotation        { type table; values
            (
%s
            ); }
        }
      }
    }
""" % (j + 1, rot_tab, piv[j][0], piv[j][1], table(vals))
    mot += "}\n"
w("constant/dynamicMeshDict", "dictionary", mot)
# initial / boundary conditions
walls_moving = "\"(blade.*Wall|shaft|rotorInterface|rotorHole.*|bladeDisc.*)\""
w("0/U", "volVectorField", f"""
dimensions      [velocity];
internalField   uniform (0 0 0);
boundaryField
{{
    #includeEtc "caseDicts/setConstraintTypes"
    outer {{ type pressureInletOutletVelocity; value uniform (0 0 0); }}
    farInterface {{ type noSlip; }}
    {walls_moving} {{ type movingWallVelocity; value uniform (0 0 0); }}
    frontAndBack {{ type empty; }}
}}
""")
w("0/p", "volScalarField", """
dimensions      [kinematicPressure];
internalField   uniform 0;
boundaryField
{
    #includeEtc "caseDicts/setConstraintTypes"
    outer { type totalPressure; p0 uniform 0; value uniform 0; }
    ".*" { type zeroGradient; }
    frontAndBack { type empty; }
}
""")
U_ref = OMEGA * R
k0 = 1.5 * (0.01 * U_ref) ** 2
om0 = math.sqrt(k0) / (0.09 ** 0.25 * 0.01 * C)
for fld, val, wall, dim in (("k", k0, "kqRWallFunction", "[0 2 -2 0 0 0 0]"), ("omega", om0, "omegaWallFunction", "[0 0 -1 0 0 0 0]")):
    w("0/%s" % fld, "volScalarField", f"""
dimensions      {dim};
internalField   uniform {val:.6g};
boundaryField
{{
    #includeEtc "caseDicts/setConstraintTypes"
    outer {{ type inletOutlet; inletValue uniform {val:.6g}; value uniform {val:.6g}; }}
    ".*" {{ type {wall}; value uniform {val:.6g}; }}
    frontAndBack {{ type empty; }}
}}
""")
w("0/nut", "volScalarField", """
dimensions      [kinematicViscosity];
internalField   uniform 0;
boundaryField
{
    #includeEtc "caseDicts/setConstraintTypes"
    outer { type calculated; value uniform 0; }
    ".*" { type nutLowReWallFunction; value uniform 0; }
    frontAndBack { type empty; }
}
""")
(case / "Allrun").write_text("""#!/bin/sh
cd ${0%/*} || exit 1
. $WM_PROJECT_DIR/bin/tools/RunFunctions
runApplication gmshToFoam cyclo2d.msh
sed -i "/frontAndBack/,/}/ s/type *patch;/type empty;/" constant/polyMesh/boundary
runApplication createNonConformalCouples -overwrite
runApplication checkMesh
""")
meta = dict(ramp_revs=args.ramp_revs, ecc_mm=args.ecc_mm, rod_mm=args.rod_mm, level=args.level, rpm=args.rpm, omega=OMEGA, period=period, dt=dt, dtheta=args.dtheta, revs=args.revs,
            RD=RD, R_ROT=R_ROT, R_BD=R_BD, span=SPAN, cells_gmsh=ncells, pitch0_deg=[math.degrees(wrap(a0[j] - (2 * math.pi * j / N - math.pi / 2))) for j in range(N)])
(case / "case_meta.txt").write_text("\n".join("%s = %s" % kv for kv in meta.items()) + "\n")
print(meta)
