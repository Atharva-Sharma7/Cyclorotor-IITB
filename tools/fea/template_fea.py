"""Component FEA for the Stage-2 report template (v19 geometry/loads, 2290 rpm).

Models (all CalculiX, run in WSL with OMP_NUM_THREADS=2; decks/results in runs/template/):
  blade   : NEW. NACA 0015 blade, 2-ply CFRP skin (0.30 mm) + Rohacell-31 core + 8x6 CFRP spar,
            extruded C3D15 prisms.  Loads: centrifugal at the pitched position (gives the
            CG-offset 'tennis-racket' moment), pitch acceleration and pitch-rate body forces,
            aero normal force (LOM-1) - all at the azimuth of the largest pivot moment (LOAD-1).
            BCs: spar end at the crank (z = 0) fixed in x, y (pitch held by the crank); far end
            centre held in x, y by *EQUATION (pitch free); one node fixed in z.
  spider  : v18 lower spider from cad/cyclorotor_v18.stp, 7 mm sandwich as an equivalent membrane
            solid (E_eq = 2 x 0.5 x 50 GPa / 7 mm = 7.14 GPa, skin stress = 7 x reported).
            Loads: own centrifugal, boss load 131.5 N radial out (82.5 N blade+spar centrifugal at
            2290 rpm + 49 N rod reaction, superposed worst-case).  BC: hub bore fixed.
  crank   : 7075 crank 10 x 4 x 25 c-c + Ø3 steel crank pin down to the lowest rod (20.5 mm below
            the crank).  Load: rod force 46.3 N (LOAD-1 max at 2290 rpm) along the rod at the pin
            tip, centrifugal.  BC: spar bore fixed.
  ecc     : PA-CF gear turntable (r 27.2, 4 mm) + Ø5 steel eccentric pin, 60 N design resultant
            split over the four rod levels; variants 'asbuilt' (pin in 4 mm of PA-CF) and 'insert'
            (Al 6061 Ø12 sleeve, 8 mm long).  BC: bearing seat annulus fixed, pinion mesh point
            held tangentially.
  frame   : v19 frame beam model (sandwich plates both, mounted at both plates), loads = 6802
            reactions of the rotor (cage_netload S50, F_net 60 N, belt 130 N), motor belt reaction,
            eccentric-pin load + moment on the lower plate, 3 g lateral on lumped masses.
Usage: python tools/fea/template_fea.py [blade|spider|crank|ecc|frame|all]
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNS = HERE / "runs" / "template"
RUNS.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
from parse_dat import parse  # noqa: E402

RPM = 2290.0
OM = RPM * 2 * math.pi / 60
CCX = "~/mamba/envs/fea/bin/ccx"


def wsl_path(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    return "/mnt/" + s[0].lower() + s[2:]


def run_ccx(job):
    cmd = "cd '%s' && OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 %s -i %s > %s.log 2>&1; echo exit $?" % (
        wsl_path(RUNS), CCX, job, job)
    out = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True)
    if "exit 0" not in out.stdout:
        raise RuntimeError("ccx failed %s: %s" % (job, (RUNS / (job + ".log")).read_text()[-1500:]))


def nset(name, ids):
    ids = list(ids)
    return "*NSET,NSET=%s\n" % name + "\n".join(",".join(map(str, ids[i:i + 12])) for i in range(0, len(ids), 12))


def gmsh_solid_elements(gmsh, groups):
    """groups: {elset: [volume tags]} -> (*ELEMENT lines, {elem: ccx node list}, {elem: elset}).
    C3D10 from gmsh tet10 (swap 9/10); C3D15 from gmsh 15-node prism (type 18)."""
    out, elem_nodes, elem_set = [], {}, {}
    names = {11: "C3D10", 18: "C3D15"}
    for es, vols in groups.items():
        for etype, ccxname in names.items():
            rows = []
            for v in vols:
                ets, eids, enodes = gmsh.model.mesh.getElements(3, v)
                for t, ids, nodes in zip(ets, eids, enodes):
                    if t != etype:
                        continue
                    k = len(nodes) // len(ids)
                    for j, e in enumerate(ids):
                        g = [int(x) for x in nodes[k * j:k * j + k]]
                        if etype == 11:
                            n = g[:8] + [g[9], g[8]]
                        else:   # gmsh edges 6:(0,1) 7:(0,2) 8:(0,3) 9:(1,2) 10:(1,4) 11:(2,5) 12:(3,4) 13:(3,5) 14:(4,5)
                            n = g[:6] + [g[6], g[9], g[7], g[12], g[14], g[13], g[8], g[10], g[11]]
                        rows.append((int(e), n))
                        elem_nodes[int(e)] = n
                        elem_set[int(e)] = es
            if rows:
                out.append("*ELEMENT,TYPE=%s,ELSET=%s" % (ccxname, es))
                for e, n in rows:
                    out.append("%d," % e + ",".join(map(str, n[:10])) + ("," if len(n) > 10 else ""))
                    if len(n) > 10:
                        out.append(",".join(map(str, n[10:])))
    return out, elem_nodes, elem_set


def results(job, inp=None):
    r = parse(RUNS / (job + ".dat"), RUNS / ((inp or job) + ".inp"))
    return r


# ------------------------------------------------------------------------------- blade
def naca(t=0.15, c=70.0, n=100):
    b = np.linspace(0, math.pi, n)
    x = 0.5 * (1 - np.cos(b))
    yt = 5 * t * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    return x * c, yt * c


def geom19():
    """CAD v19 frozen: blade shell 14.5 g (cut L1, BLADE density 145 -> 129 kg/m^3)."""
    from tools.cyclo import vectoring as v
    return v.GEOM.with_(m_blade=0.0145)


def blade_state():
    """LOAD-1 state at the azimuth of the largest pivot moment (2290 rpm, CAD CG, v19 blade)."""
    from tools.cyclo import vectoring as v
    L = v.link_loads(g=geom19(), rpm=RPM)
    i = int(np.argmax(np.abs(L["M_rod"])))
    d1, d2 = v.spectral_derivatives(L["theta"])
    return dict(az=float(L["az"][i]), theta=float(L["theta"][i]), theta_dot=float(OM * d1[i]),
                theta_ddot=float(L["theta_ddot"][i]), F_aero=[float(L["F_aero"][0][i]), float(L["F_aero"][1][i])],
                M_rod=float(L["M_rod"][i]), M_cf=float(L["M_cf"][i]), M_inert=float(L["M_inert"][i]),
                T_rod=float(L["T_rod"][i]), x_cg_mm=L["inertia"].x_cg * 1e3)


def build_blade():
    import gmsh
    st = blade_state()
    c, piv, t_skin, span, R = 70.0, 0.25, 0.19, 250.0, 110.0   # L1: 2 x 93 gsm cured ~0.19 mm
    xs, ys = naca()
    # outer polygon (LE at x=0), upper then lower
    up = np.stack([xs, ys], 1)
    lo = np.stack([xs[::-1], -ys[::-1]], 1)[1:-1]
    outer = np.vstack([up, lo])
    # inner offset by t_skin (normal offset of the upper surface, mirrored); stop where thin
    dx, dy = np.gradient(xs), np.gradient(ys)
    nrm = np.stack([-dy, dx], 1) / np.hypot(dx, dy)[:, None]      # outward normal of upper surface (y>0)
    nrm[0] = [-1.0, 0.0]
    inn = np.stack([xs, ys], 1) - t_skin * nrm
    keep = (ys > 1.6 * t_skin) | (xs < 5)
    inn = inn[keep & (inn[:, 0] >= t_skin)]
    inn = inn[inn[:, 0] < 0.93 * c]
    inner = np.vstack([inn, np.stack([inn[::-1, 0], -inn[::-1, 1]], 1)[1:-1]])
    th = st["theta"]
    tg = -math.pi / 2                                    # blade at az = 0, clockwise rotor
    ang = tg + th                                        # chord (LE) direction
    ca, sa = math.cos(ang), math.sin(ang)

    def place(p):                                        # section coords -> module (x, y)
        xc = piv * c - p[:, 0]                           # +: towards the LE from the pivot
        yc = p[:, 1]
        X = R + xc * ca - yc * sa
        Y = xc * sa + yc * ca
        return np.stack([X, Y], 1)

    O, I = place(outer), place(inner)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ

    def poly(P):
        pts = [occ.addPoint(x, y, 0) for x, y in P]
        lines = [occ.addLine(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
        return occ.addPlaneSurface([occ.addCurveLoop(lines)])

    so, si = poly(O), poly(I)
    d4 = occ.addDisk(R, 0, 0, 4.0, 4.0)
    d3 = occ.addDisk(R, 0, 0, 3.0, 3.0)
    occ.synchronize()
    skin, _ = occ.cut([(2, so)], [(2, si)], removeTool=False)
    core, _ = occ.cut([(2, si)], [(2, d4)], removeTool=False)
    spar, _ = occ.cut([(2, d4)], [(2, d3)])
    occ.synchronize()
    occ.fragment(gmsh.model.getEntities(2), [])
    occ.synchronize()
    # classify surfaces by area / centroid
    surf = gmsh.model.getEntities(2)
    groups2 = {"ESKIN": [], "ECORE": [], "ESPAR": []}
    for d, tg_ in surf:
        m = occ.getMass(d, tg_)
        cx, cy, _ = occ.getCenterOfMass(d, tg_)
        if abs(math.hypot(cx - R, cy) ) < 0.5 and m < 25:
            groups2["ESPAR"].append(tg_)
        elif m < 60:
            groups2["ESKIN"].append(tg_)
        else:
            groups2["ECORE"].append(tg_)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 3.0)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.5)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.setSize(gmsh.model.getEntities(0), 1.6)
    ext = {}
    for k, tags in groups2.items():
        vols = []
        for tg_ in tags:
            out = occ.extrude([(2, tg_)], 0, 0, span, numElements=[12], recombine=True)
            vols += [o[1] for o in out if o[0] == 3]
        ext[k] = vols
    occ.synchronize()
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.removeDuplicateNodes()
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]) for i, t in enumerate(nt)}
    blocks, en, eset = gmsh_solid_elements(gmsh, ext)
    gmsh.finalize()
    return st, N, blocks, en, eset, ext


def blade():
    st, N, blocks, en, eset, ext = build_blade()
    # true element volumes (corner-node prism volume)
    def prism_vol(n):
        p = [np.array(N[i]) for i in n[:6]]
        a = 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
        return a * abs(p[3][2] - p[0][2])
    vols = {e: prism_vol(n) for e, n in en.items()}
    V = {k: sum(vols[e] for e in en if eset[e] == k) for k in ("ESKIN", "ECORE", "ESPAR")}
    rho_core, rho_spar = 32e-12, 1.55e-9 * 1.0                # t/mm^3
    m_shell = 0.0145 * 1e-3                                   # t, CAD v19 blade shell (L1: 14.5 g)
    rho_skin = (m_shell - rho_core * V["ECORE"]) / V["ESKIN"]
    rho = {"ESKIN": rho_skin, "ECORE": rho_core, "ESPAR": rho_spar}
    mats = {"ESKIN": ("CF_WOVEN", 60000.0, 0.10), "ECORE": ("ROHACELL31", 36.0, 0.30),
            "ESPAR": ("CF_SPAR", 110000.0, 0.30)}
    L = ["*HEADING\nv19 blade solid (template_fea.py)", "*NODE"]
    L += ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in N.items()]
    L += blocks
    L.append("*ELSET,ELSET=EALL\nESKIN,ECORE,ESPAR")
    for es, (m, E, nu) in mats.items():
        L.append("*MATERIAL,NAME=%s\n*ELASTIC\n%g,%g\n*DENSITY\n%g" % (m, E, nu, rho[es]))
        L.append("*SOLID SECTION,ELSET=%s,MATERIAL=%s" % (es, m))
    R = 110.0
    lo_end = [i for i, (x, y, z) in N.items() if abs(z) < 1e-6 and 2.95 < math.hypot(x - R, y) < 4.05]
    hi_end = [i for i, (x, y, z) in N.items() if abs(z - 250) < 1e-6 and 2.95 < math.hypot(x - R, y) < 4.05]
    L.append(nset("NLO", lo_end))
    L.append(nset("NHI", hi_end))
    L.append("*BOUNDARY\nNLO,1,2\n%d,3,3" % lo_end[0])
    for d in (1, 2):
        L.append("*EQUATION\n%d" % len(hi_end))
        L += ["%d,%d,1." % (n, d) for n in hi_end]
    # body loads: pitch acceleration + pitch-rate centripetal about the pivot axis (x=R, y=0)
    al, wd = st["theta_ddot"], st["theta_dot"]
    F = {}
    for e, n in en.items():
        p = np.mean([N[i] for i in n[:6]], 0)
        r = np.array([p[0] - R, p[1], 0.0])
        a = np.cross([0, 0, al], r) - wd ** 2 * r
        f = -rho[eset[e]] * vols[e] * a
        for i in n[:6]:
            F.setdefault(i, np.zeros(3))
            F[i] += f / 6
    # aero force (LOM-1, module frame at azimuth az) rotated into the az = 0 placement
    az = st["az"]
    Fx, Fy = st["F_aero"]
    fa = np.array([Fx * math.cos(-az) - Fy * math.sin(-az), Fx * math.sin(-az) + Fy * math.cos(-az), 0])
    skin_nodes = {k for e, n in en.items() if eset[e] == "ESKIN" for k in n[:6]}
    surf = [i for i, (x, y, z) in N.items() if 0 < z < 250 and 4.5 < math.hypot(x - R, y) < 10
            and i in skin_nodes]
    for i in surf:
        F.setdefault(i, np.zeros(3))
        F[i] += fa / len(surf)
    L.append("*STEP\n*STATIC\n*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*CLOAD" % OM ** 2)
    for i, f in F.items():
        for d in range(3):
            if abs(f[d]) > 1e-12:
                L.append("%d,%d,%.6e" % (i, d + 1, f[d]))
    L.append("*NODE PRINT,NSET=NHI\nU\n*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    (RUNS / "blade.inp").write_text("\n".join(L) + "\n")
    # guard: a 225 k-node version was OOM-killed in WSL (7 GB) - keep well below that
    assert len(N) < 70000, "blade model too large for WSL memory (%d nodes)" % len(N)
    run_ccx("blade")
    r = results("blade")
    m_tot = sum(rho[eset[e]] * vols[e] for e in en) * 1e6
    hu = r["disp"].get("NHI", [])
    twist = 0.0
    if hu:
        tw = [((N[n][0] - R) * uy - N[n][1] * ux) / max((N[n][0] - R) ** 2 + N[n][1] ** 2, 1e-9)
              for n, ux, uy, uz in hu]
        twist = math.degrees(float(np.mean(tw)))
    return dict(model="blade", state=st, mass_g=m_tot, rho_skin_kgm3=rho_skin * 1e12,
                vol_mm3=V, smax={k: v[0] for k, v in r["smax"].items()}, tip_twist_deg=twist,
                n_nodes=len(N), n_elem=len(en), aero_nodes=len(surf))


# ------------------------------------------------------------------------------- spider
def spider(hub_r=13.5, f_boss=118.9, job="spider_lower"):
    """hub_r: Al hub bond radius (lower 13.5; upper 11.5 after cut L4). f_boss per bushing hole,
    v19 blade: (14.5 + 9.78 g) x 0.11 m x w^2 / 2 = 76.8 N, + rod reaction 42.1 N on the lower spider."""
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(ROOT / "cad" / "cyclorotor_v18.stp")); gmsh.model.occ.synchronize()
    sp = None
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        if abs((z1 - z0) - 7.0) < 0.3 and -8 < z0 < -6 and (x1 - x0) > 200 and (y1 - y0) > 200:
            sp = t
    assert sp, "lower spider not found"
    gmsh.model.occ.remove([(3, t) for d, t in gmsh.model.getEntities(3) if t != sp], recursive=True)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.6)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    P = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]) for i, t in enumerate(nt)}
    blocks, en, _ = gmsh_solid_elements(gmsh, {"ESPIDER": [sp]})
    gmsh.finalize()
    rmin = min(math.hypot(x, y) for x, y, z in P.values())
    hub = [i for i, (x, y, z) in P.items() if math.hypot(x, y) < hub_r + 0.05]   # bonded hub footprint
    bosses = {}
    for j in range(4):
        a = math.radians(90 * j)
        cx, cy = 110 * math.cos(a), 110 * math.sin(a)
        rr = [math.hypot(x - cx, y - cy) for x, y, z in P.values()]
        rb = min(r_ for r_ in rr)
        bosses[j] = [i for i, (x, y, z) in P.items() if abs(math.hypot(x - cx, y - cy) - rb) < 0.06
                     and ((x - cx) * math.cos(a) + (y - cy) * math.sin(a)) > 0]   # outer half of the hole
    F_BOSS = f_boss
    E_eq = 2 * 0.5 * 50000 / 7.0
    L = ["*HEADING\nv18 lower spider (equivalent membrane solid)", "*NODE"]
    L += ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in P.items()] + blocks
    L.append(nset("NHUB", hub))
    L.append("*MATERIAL,NAME=SANDWICH_EQ\n*ELASTIC\n%g,0.3\n*DENSITY\n2.64e-10" % E_eq)
    L.append("*SOLID SECTION,ELSET=ESPIDER,MATERIAL=SANDWICH_EQ\n*BOUNDARY\nNHUB,1,3")
    L.append("*STEP\n*STATIC\n*DLOAD\nESPIDER,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*CLOAD" % OM ** 2)
    for j, ns in bosses.items():
        a = math.radians(90 * j)
        f = F_BOSS / len(ns)
        for i in ns:
            L.append("%d,1,%.6f\n%d,2,%.6f" % (i, f * math.cos(a), i, f * math.sin(a)))
    L.append("*EL PRINT,ELSET=ESPIDER\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    (RUNS / (job + ".inp")).write_text("\n".join(L) + "\n")
    run_ccx(job)
    r = results(job)
    return dict(model=job, hub_bond_r=hub_r, bore_r=rmin, boss_nodes=[len(v) for v in bosses.values()], E_eq=E_eq,
                F_boss=F_BOSS, smax_eq={k: v[0] for k, v in r["smax"].items()},
                skin_factor=7.0, n_nodes=len(P), n_elem=len(en))


# ------------------------------------------------------------------------------- crank + pin
def crank(PIN_R=1.5, CJOB="crank"):
    import gmsh
    from tools.cyclo import vectoring as v
    Lk = v.link_loads(g=geom19(), rpm=RPM)
    i = int(np.argmin(Lk["T_rod"]))
    th, phi, P, chat, C, E, u = v._points(Lk["az"][i:i + 1], geom19())
    P = P[:, 0] * 1e3; C = C[:, 0] * 1e3; u = u[:, 0]
    Trod = float(Lk["T_rod"][i])
    F = -Trod * u          # force ON the crank pin from the rod (rod in compression pushes the pin away from E)
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    z0, tc = -19.0, 4.0
    d = C - P; Lc = np.linalg.norm(d); ang = math.atan2(d[1], d[0])
    box = occ.addBox(0, -5, z0, Lc, 10, tc)
    occ.rotate([(3, box)], 0, 0, 0, 0, 0, 1, ang); occ.translate([(3, box)], P[0], P[1], 0)
    c1 = occ.addCylinder(P[0], P[1], z0, 0, 0, tc, 5.0)
    c2 = occ.addCylinder(C[0], C[1], z0, 0, 0, tc, 5.0)
    body, _ = occ.fuse([(3, box)], [(3, c1), (3, c2)])
    bore = occ.addCylinder(P[0], P[1], z0 - 1, 0, 0, tc + 2, 4.0)
    body, _ = occ.cut(body, [(3, bore)])
    zpin_bot = -41.0
    pin = occ.addCylinder(C[0], C[1], zpin_bot, 0, 0, (z0 + tc) - zpin_bot, PIN_R)
    frag, fmap = occ.fragment(body, [(3, pin)])
    occ.synchronize()
    vols = gmsh.model.getEntities(3)
    pins, cranks = [], []
    for d_, t in vols:
        x0, y0, zz0, x1, y1, zz1 = gmsh.model.getBoundingBox(d_, t)
        (pins if (x1 - x0) < 2 * PIN_R + 0.2 else cranks).append(t)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.7); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.25)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * k], xyz[3 * k + 1], xyz[3 * k + 2]) for k, t in enumerate(nt)}
    blocks, en, _ = gmsh_solid_elements(gmsh, {"ECRANK": cranks, "EPIN": pins})
    gmsh.finalize()
    boreN = [k for k, (x, y, z) in N.items() if abs(math.hypot(x - P[0], y - P[1]) - 4.0) < 0.03]
    tip = [k for k, (x, y, z) in N.items() if math.hypot(x - C[0], y - C[1]) < PIN_R + 0.05 and z < zpin_bot + 3.0]
    L = ["*HEADING\nv19 crank 7075 + crank pin", "*NODE"] + ["%d,%.6f,%.6f,%.6f" % (k, *p) for k, p in N.items()]
    L += blocks
    L.append("*ELSET,ELSET=EALL\nECRANK,EPIN")
    L += [nset("NBORE", boreN), nset("NTIP", tip),
          "*MATERIAL,NAME=AL7075\n*ELASTIC\n71700,0.33\n*DENSITY\n2.81e-9", "*SOLID SECTION,ELSET=ECRANK,MATERIAL=AL7075",
          "*MATERIAL,NAME=STEEL\n*ELASTIC\n210000,0.3\n*DENSITY\n7.85e-9", "*SOLID SECTION,ELSET=EPIN,MATERIAL=STEEL",
          "*BOUNDARY\nNBORE,1,3",
          "*STEP\n*STATIC\n*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*CLOAD" % OM ** 2]
    for k in tip:
        L.append("%d,1,%.6f\n%d,2,%.6f" % (k, F[0] / len(tip), k, F[1] / len(tip)))
    L.append("*NODE PRINT,NSET=NTIP\nU\n*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    (RUNS / (CJOB + ".inp")).write_text("\n".join(L) + "\n")
    run_ccx(CJOB)
    r = results(CJOB)
    lever = (z0) - (zpin_bot + 1.5)
    tipd = max(math.hypot(a, b) for _, a, b, c in r["disp"]["NTIP"])
    return dict(model="crank", T_rod=Trod, F=[float(F[0]), float(F[1])], lever_mm=abs(lever),
                hand_pin_MPa=32 * abs(Trod) * abs(lever) / (math.pi * (2 * PIN_R) ** 3), tip_disp_mm=tipd,
                smax={k: v[0] for k, v in r["smax"].items()}, n_nodes=len(N), n_elem=len(en))


# ------------------------------------------------------------------------------- eccentric pin + turntable
def ecc(variant="asbuilt"):
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    zb, tt = -51.0, 4.0
    disc = occ.addCylinder(0, 0, zb, 0, 0, tt, 27.2)
    hole = occ.addCylinder(0, 0, zb - 1, 0, 0, tt + 2, 5.3)
    disc, _ = occ.cut([(3, disc)], [(3, hole)])
    tools = []
    if variant == "insert":
        ins = occ.addCylinder(14, 0, zb, 0, 0, 8.0, 6.0)
        tools.append((3, ins))
    pin = occ.addCylinder(14, 0, zb, 0, 0, -21.0 - zb, 2.5)
    frag, _ = occ.fragment(disc, tools + [(3, pin)])
    occ.synchronize()
    groups = {"ETT": [], "EPIN": [], "EINS": []}
    for d_, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d_, t)
        if (x1 - x0) < 5.2:
            groups["EPIN"].append(t)
        elif (x1 - x0) < 12.5:
            groups["EINS"].append(t)
        else:
            groups["ETT"].append(t)
    groups = {k: v_ for k, v_ in groups.items() if v_}
    gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.3)
    gmsh.model.mesh.setSize(gmsh.model.getBoundary([(3, t) for t in groups["EPIN"]], recursive=True), 0.5)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * k], xyz[3 * k + 1], xyz[3 * k + 2]) for k, t in enumerate(nt)}
    blocks, en, _ = gmsh_solid_elements(gmsh, groups)
    gmsh.finalize()
    seat = [k for k, (x, y, z) in N.items() if abs(z - zb) < 1e-6 and math.hypot(x, y) <= 9.5 + 1e-6]
    mesh_pt = [k for k, (x, y, z) in N.items() if abs(math.hypot(x, y) - 27.2) < 0.05 and abs(math.atan2(y, x)) < math.radians(4)]
    loads = []
    for zr in (-24.5, -29.5, -34.5, -39.5):
        ring = [k for k, (x, y, z) in N.items() if abs(math.hypot(x - 14, y) - 2.5) < 0.03 and abs(z - zr) < 1.5]
        loads.append(ring)
    L = ["*HEADING\nv19 eccentric pin + PA-CF turntable (%s)" % variant, "*NODE"]
    L += ["%d,%.6f,%.6f,%.6f" % (k, *p) for k, p in N.items()] + blocks
    L.append("*ELSET,ELSET=EALL\n" + ",".join(groups))
    L += [nset("NSEAT", seat), nset("NMESH", mesh_pt),
          "*MATERIAL,NAME=PACF\n*ELASTIC\n3860,0.35\n*DENSITY\n1.06e-9", "*SOLID SECTION,ELSET=ETT,MATERIAL=PACF",
          "*MATERIAL,NAME=STEEL\n*ELASTIC\n210000,0.3\n*DENSITY\n7.85e-9", "*SOLID SECTION,ELSET=EPIN,MATERIAL=STEEL"]
    if "EINS" in groups:
        L += ["*MATERIAL,NAME=AL6061\n*ELASTIC\n69000,0.33\n*DENSITY\n2.7e-9", "*SOLID SECTION,ELSET=EINS,MATERIAL=AL6061"]
    L += ["*BOUNDARY\nNSEAT,1,3\nNMESH,2,2", "*STEP\n*STATIC\n*CLOAD"]
    for ring in loads:
        for k in ring:
            L.append("%d,1,%.6f" % (k, 15.0 / len(ring)))
    L.append("*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    job = "ecc_" + variant
    (RUNS / (job + ".inp")).write_text("\n".join(L) + "\n")
    run_ccx(job)
    r = results(job)
    return dict(model=job, smax={k: v[0] for k, v in r["smax"].items()}, n_nodes=len(N), n_elem=len(en),
                ring_nodes=[len(x) for x in loads])


# ------------------------------------------------------------------------------- frame (v19)
def frame(variant="v18", case="design"):
    from cage_netload import Model
    import post_netload as pn
    inp = HERE / "runs" / "netload" / "st_S50_F60_B130_2290_v19f.inp"     # CAD v19 final (L8, L1)
    xyz, loads = pn.deck_loads(inp)
    if case == "unit":      # only the net rod resultant (35 N on the rotor at the rod centroid)
        loads = {"rod": [-35.0, 0.0]}
        xyz = dict(xyz); xyz["rod"] = (0.0, 0.0, -32.0)
    n1, n2 = pn.bearing_names(inp)
    z1, z2 = xyz[n1][2], xyz[n2][2]
    R1, R2 = np.zeros(2), np.zeros(2)
    for n, f in loads.items():
        f = np.array(f); r2 = -f * (xyz[n][2] - z1) / (z2 - z1); R2 += r2; R1 += -f - r2
    # frame geometry, CAD v19 final (plate mid-planes; 55 mm cartridge hung 8 mm below the plate, 6802 at 269.5 / 319.5)
    R_SO, ANGS = 180.0, (90.0, 210.0, 330.0)
    Z_LO, Z_HI = -59.0, 278.0
    Z_B1, Z_B2, Z_PUL = 269.5, 319.5, 267.0 + 55.0 + 3.0 + 5.5
    MOT = (75.9 * math.cos(math.radians(30)), 75.9 * math.sin(math.radians(30)))
    nodes, elems, key = {}, [], {}

    def node(x, y, z):
        k = (round(x, 5), round(y, 5), round(z, 5))
        if k not in key:
            key[k] = len(nodes) + 1; nodes[key[k]] = (x, y, z)
        return key[k]

    def line(p, q, nel, es):
        pts = [tuple(p[i] + (q[i] - p[i]) * k / (2 * nel) for i in range(3)) for k in range(2 * nel + 1)]
        ids = [node(*pt) for pt in pts]
        for e in range(nel):
            elems.append((len(elems) + 1, es, ids[2 * e], ids[2 * e + 1], ids[2 * e + 2]))
        return ids

    so_top, so_bot = [], []
    for a in ANGS:
        x, y = R_SO * math.cos(math.radians(a)), R_SO * math.sin(math.radians(a))
        line((0, 0, Z_LO), (x, y, Z_LO), 10, "EPLATEL"); line((0, 0, Z_HI), (x, y, Z_HI), 10, "EPLATEU")
        line((x, y, Z_LO), (x, y, Z_HI), 24, "ESTANDOFF")
        so_top.append(node(x, y, Z_HI)); so_bot.append(node(x, y, Z_LO))
    line((0, 0, Z_HI), (MOT[0], MOT[1], Z_HI), 6, "EMARM" if variant == "struts_pad" else "EPLATEU")
    line((0, 0, Z_B1), (0, 0, Z_HI), 1, "ECART"); line((0, 0, Z_HI), (0, 0, Z_B2), 4, "ECART")
    mot = line((MOT[0], MOT[1], Z_HI), (MOT[0], MOT[1], Z_PUL), 4, "EMOTOR")
    nb1, nb2, nlo, npul_m = node(0, 0, Z_B1), node(0, 0, Z_B2), node(0, 0, Z_LO), node(MOT[0], MOT[1], Z_PUL)
    if variant in ("struts", "struts_pad"):   # 3 CFRP struts 8 x 6 from 3 mm above the cartridge top to the standoff tops
        node(0, 0, Z_B2 + 3.0)
        line((0, 0, Z_B2), (0, 0, Z_B2 + 3.0), 1, "ECART")
        for a in ANGS:
            line((0, 0, Z_B2 + 3.0), (R_SO * math.cos(math.radians(a)), R_SO * math.sin(math.radians(a)), Z_HI), 8, "ESTRUT")
    sets = ["EPLATEU", "EPLATEL", "ESTANDOFF", "ECART", "EMOTOR"] + (["ESTRUT"] if variant in ("struts", "struts_pad") else []) + (["EMARM"] if variant == "struts_pad" else [])
    L = ["*HEADING\nv19 frame beam model (template_fea.py) %s %s" % (variant, case), "*NODE"]
    L += ["%d,%.5f,%.5f,%.5f" % (i, *p) for i, p in nodes.items()]
    for es in sorted({e[1] for e in elems}):
        L.append("*ELEMENT,TYPE=B32R,ELSET=%s" % es)
        L += ["%d,%d,%d,%d" % (e[0], e[2], e[3], e[4]) for e in elems if e[1] == es]
    L.append("*ELSET,ELSET=EALL\n" + ",".join(sets))
    tU = {"core10": 6.9, "core15": 9.0}.get(variant, 4.5)   # t_eq ~ I^(1/3); core 5->10: x(10.5/5.5)^2, ->15: x(15.5/5.5)^2
    if variant == "struts_pad":   # motor pad: 46 mm wide, 10 mm core (t_eq 6.9) from the hub to the motor
        L.append("*BEAM SECTION,ELSET=EMARM,MATERIAL=CF_SANDWICH,SECTION=RECT\n6.9,46\n0.,0.,1.")
    if variant in ("struts", "struts_pad"):
        L.append("*BEAM SECTION,ELSET=ESTRUT,MATERIAL=CF_TUBE,SECTION=PIPE\n4.,1.\n1.,0.,0.")
    L += ["*MATERIAL,NAME=CF_SANDWICH\n*ELASTIC\n50000,0.3\n*DENSITY\n4.0e-10",
          "*MATERIAL,NAME=CF_TUBE\n*ELASTIC\n110000,0.3\n*DENSITY\n1.55e-9",
          "*MATERIAL,NAME=AL\n*ELASTIC\n70000,0.33\n*DENSITY\n2.7e-9",
          "*BEAM SECTION,ELSET=EPLATEU,MATERIAL=CF_SANDWICH,SECTION=RECT\n%g,20\n0.,0.,1." % tU,
          "*BEAM SECTION,ELSET=EPLATEL,MATERIAL=CF_SANDWICH,SECTION=RECT\n4.5,20\n0.,0.,1.",
          "*BEAM SECTION,ELSET=ESTANDOFF,MATERIAL=CF_TUBE,SECTION=PIPE\n3,1\n1.,0.,0.",
          "*BEAM SECTION,ELSET=ECART,MATERIAL=AL,SECTION=PIPE\n14.,2.\n1.,0.,0.",
          "*BEAM SECTION,ELSET=EMOTOR,MATERIAL=AL,SECTION=PIPE\n15.,3.\n1.,0.,0."]
    eid = len(elems)
    for nm, (n, m) in {"MROTOR": (nb1, 200e-6), "MMOTOR": (mot[2], 78.6e-6), "MLOWER": (nlo, 40e-6)}.items():
        eid += 1
        L.append("*ELEMENT,TYPE=MASS,ELSET=%s\n%d,%d\n*MASS,ELSET=%s\n%g" % (nm, eid, n, nm, m))
    L += [nset("NFIX", so_top + so_bot), "*BOUNDARY\nNFIX,1,6",
          "*NSET,NSET=NB1\n%d\n*NSET,NSET=NB2\n%d\n*NSET,NSET=NLO\n%d" % (nb1, nb2, nlo),
          "*STEP\n*STATIC\n*CLOAD"]
    # rotor -> frame: minus the bearing reactions on the shaft
    for n, Rv in ((nb1, R1), (nb2, R2)):
        L.append("%d,1,%.4f\n%d,2,%.4f" % (n, -Rv[0], n, -Rv[1]))
    fp = 35.0 if case == "unit" else 60.0
    if case != "unit":
        L.append("%d,1,%.4f" % (npul_m, -130.0))        # belt reaction at the motor (belt +x on the shaft)
    L.append("%d,1,%g\n%d,5,%.3f" % (nlo, fp, nlo, fp * (-32.0 - Z_LO)))   # pin load + moment, lower hub
    if case != "unit":
        L.append("*DLOAD\nMROTOR,GRAV,%g,1.,0.,0.\nMMOTOR,GRAV,%g,1.,0.,0.\nMLOWER,GRAV,%g,1.,0.,0.\nEALL,GRAV,%g,1.,0.,0." % ((3 * 9810.0,) * 4))
    L.append("*NODE PRINT,NSET=NB1\nU\n*NODE PRINT,NSET=NB2\nU\n*NODE PRINT,NSET=NLO\nU")
    L.append("*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    L.append("*STEP\n*FREQUENCY\n8\n*NODE FILE\nU\n*END STEP")
    job = "frame_%s_%s" % (variant, case)
    (RUNS / (job + ".inp")).write_text("\n".join(L) + "\n")
    run_ccx(job)
    r = results(job)
    d = {k: v for k, v in r["disp"].items()}
    lat = lambda s: math.hypot(*d[s][0][1:3])
    ub1, ub2 = d["NB1"][0][1], d["NB2"][0][1]
    tilt = (ub2 - ub1) / (Z_B2 - Z_B1)
    shift = ub1 - tilt * (Z_B1 - (-32.0)) - d["NLO"][0][1]      # rotor (rigid) at the rod level minus the pin
    return dict(model=job, R_brg=[R1.tolist(), R2.tolist()], smax={k: v[0] for k, v in r["smax"].items()},
                u_b1=lat("NB1"), u_b2=lat("NB2"), u_lo=lat("NLO"), tilt_rad=tilt,
                rotor_shift_at_rods_mm=shift, c_frame_mm_per_N=abs(shift) / fp,
                misalign_mm=math.hypot(d["NLO"][0][1] - d["NB1"][0][1], d["NLO"][0][2] - d["NB1"][0][2]),
                freq=r["freq"][:6])


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    out_path = RUNS / "template_results.json"
    res = json.loads(out_path.read_text()) if out_path.exists() else {}
    jobs = {"blade": blade, "spider": lambda: [spider(13.5, 118.9, "spider_lower"), spider(11.5, 76.8, "spider_upper_L4"),
                                spider(13.5, 76.8, "spider_upper_v18hub")], "crank": crank, "ecc": lambda: [ecc("asbuilt"), ecc("insert")],
            "frame": lambda: [frame(v_, c_) for v_ in ("v18", "core10", "core15", "struts", "struts_pad") for c_ in ("design", "unit")]}
    for k, fn in jobs.items():
        if which in (k, "all"):
            res[k] = fn()
            print(json.dumps(res[k], indent=1, default=float)[:2500], flush=True)
    out_path.write_text(json.dumps(res, indent=1, default=float))
