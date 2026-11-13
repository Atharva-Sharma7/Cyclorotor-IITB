"""Final-geometry structural checks for CAD v21.1 at 2490 rpm, no rpm^2 scaling (review item, 2026-11-13).

  blade    : 3D blade (NACA 0015, c 70, span 250, skin 0.19, Rohacell, spar 8 x 6.4) at 24 azimuths + the worst one,
             each a CalculiX step on ONE mesh (built at the worst azimuth; other azimuths by rotating the rotor-axis
             point and the loads about the pivot). Loads per azimuth from LOAD-1 (tools/cyclo/vectoring.py) at
             2490 rpm with the final pitching masses: centrifugal (CENTRIF about the rotor axis), pitch acceleration
             and pitch-rate body forces, LOM-1 aero force.  Static = worst step; fatigue = per-point mean /
             alternating spar axial stress over the revolution, Goodman.
  crank    : 7075 crank 10 x 4.5 (25 c-c) + Ø4 steel crank pin, same per-azimuth scheme with the rod force
             -T_rod u and centrifugal. Goodman per integration point (signed principal stress).
  campbell : rotor cage (cage_netload.py, v21 geometry) with the 20 x 17.5 shaft, span 70, 88T 14 mm pulley
             (11.7 g), bearings 7.5 / 15 / 30 N/um and rigid, 2400-2600 rpm; margins to 1P/2P/4P and the frame
             mode (186 Hz, M2 plate) over 2465-2515 rpm.
  motor    : V2812 fallback ladder if the bench-measured continuous current is below the 25.8 A design value.
Usage: python tools/fea/final_checks_v21_1.py blade|crank|campbell|motor  -> runs/final_v21_1/*.json
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT))
import template_fea as tf  # noqa: E402
from tools.cyclo import vectoring as v  # noqa: E402

OUT = HERE / "runs" / "final_v21_1"
OUT.mkdir(parents=True, exist_ok=True)
RPM = 2490.0
OM = RPM * 2 * math.pi / 60
# final pitching assembly per blade [CALC]: shell 14.5 g (CAD v19+), spar 8 x 6.4 = 9.78 g x (16-10.24)/(16-9),
# crank 10 x 4.5 = 3.11 g x 1.125, crank pin Ø4 (Ø3 1.08 g x 16/9) + 684ZZ inner ring share ~1 g
G = v.GEOM.with_(m_blade=0.0145, m_spar=0.00978 * (16 - 10.24) / 7.0, spar_ri=0.0032,
                 m_crank=0.0031125 * 1.125, m_crankpin=0.00108 * 16 / 9 + 0.001)
N_AZ = 24


def rot(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s], [s, c]])


def loads():
    L = v.link_loads(g=G, rpm=RPM)
    d1, _ = v.spectral_derivatives(L["theta"])
    n = len(L["az"])
    i0 = int(np.argmax(np.abs(L["M_rod"])))
    idx = sorted(set([int(round(k * n / N_AZ)) % n for k in range(N_AZ)] + [i0]))
    return L, d1, i0, idx


def stress_blocks(dat):
    """List (per step) of {(elem, ip): (sxx, syy, szz, sxy, sxz, syz)} from *EL PRINT output."""
    steps, cur = [], None
    for line in Path(dat).read_text(errors="replace").splitlines():
        if line.strip().lower().startswith("stresses"):
            cur = {}; steps.append(cur); continue
        p = line.split()
        if cur is not None and len(p) == 8 and p[0].isdigit():
            cur[(int(p[0]), int(p[1]))] = tuple(map(float, p[2:]))
    return steps


def vm(s):
    sx, sy, sz, txy, txz, tyz = s
    return math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + txz ** 2 + tyz ** 2))


def signed_principal(s):
    sx, sy, sz, txy, txz, tyz = s
    w = np.linalg.eigvalsh(np.array([[sx, txy, txz], [txy, sy, tyz], [txz, tyz, sz]]))
    return float(w[-1] if abs(w[-1]) >= abs(w[0]) else w[0])


# ------------------------------------------------------------------------------------------------ blade
def blade(plug=0.0):
    """plug: length (mm) of a bonded CFRP root plug, OD 6.4 / ID 4.0, inside the spar from z = 0 (0 = none)."""
    import gmsh
    L, d1, i0, idx = loads()
    th0 = float(L["theta"][i0])
    # mesh: template_fea.build_blade geometry with the spar bore r 3.2 (8 x 6.4) at theta0
    c, piv, t_skin, span, R = 70.0, 0.25, 0.19, 250.0, 110.0
    xs, ys = tf.naca()
    up = np.stack([xs, ys], 1); lo = np.stack([xs[::-1], -ys[::-1]], 1)[1:-1]
    outer = np.vstack([up, lo])
    dx, dy = np.gradient(xs), np.gradient(ys)
    nrm = np.stack([-dy, dx], 1) / np.hypot(dx, dy)[:, None]; nrm[0] = [-1.0, 0.0]
    inn = np.stack([xs, ys], 1) - t_skin * nrm
    keep = (ys > 1.6 * t_skin) | (xs < 5)
    inn = inn[keep & (inn[:, 0] >= t_skin)]; inn = inn[inn[:, 0] < 0.93 * c]
    inner = np.vstack([inn, np.stack([inn[::-1, 0], -inn[::-1, 1]], 1)[1:-1]])
    ang = -math.pi / 2 + th0
    ca, sa = math.cos(ang), math.sin(ang)

    def place(p):
        xc = piv * c - p[:, 0]; yc = p[:, 1]
        return np.stack([R + xc * ca - yc * sa, xc * sa + yc * ca], 1)

    O, I = place(outer), place(inner)
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ

    def poly(P):
        pts = [occ.addPoint(x, y, 0) for x, y in P]
        lines = [occ.addLine(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
        return occ.addPlaneSurface([occ.addCurveLoop(lines)])

    so, si = poly(O), poly(I)
    d4 = occ.addDisk(R, 0, 0, 4.0, 4.0); d3 = occ.addDisk(R, 0, 0, 3.2, 3.2)
    occ.synchronize()
    occ.cut([(2, so)], [(2, si)], removeTool=False)
    occ.cut([(2, si)], [(2, d4)], removeTool=False)
    occ.cut([(2, d4)], [(2, d3)], removeTool=not plug)
    if plug:
        d2 = occ.addDisk(R, 0, 0, 2.0, 2.0)
        occ.cut([(2, d3)], [(2, d2)])
    occ.synchronize(); occ.fragment(gmsh.model.getEntities(2), []); occ.synchronize()
    groups2 = {"ESKIN": [], "ECORE": [], "ESPAR": [], "EPLUG": []}
    for d, t in gmsh.model.getEntities(2):
        m = occ.getMass(d, t); cx, cy, _ = occ.getCenterOfMass(d, t)
        bx = gmsh.model.getBoundingBox(d, t)
        if math.hypot(cx - R, cy) < 0.5 and m < 25 and (bx[3] - bx[0]) < 7.0:
            groups2["EPLUG"].append(t)
        elif math.hypot(cx - R, cy) < 0.5 and m < 25:
            groups2["ESPAR"].append(t)
        elif m < 60:
            groups2["ESKIN"].append(t)
        else:
            groups2["ECORE"].append(t)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 3.0); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.5)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.setSize(gmsh.model.getEntities(0), 1.6)
    ext = {}
    for k, tags in groups2.items():
        vols = []
        for t in tags:
            out = (occ.extrude([(2, t)], 0, 0, span, numElements=[2, 12], heights=[plug / span, 1.0], recombine=True)
                   if plug else occ.extrude([(2, t)], 0, 0, span, numElements=[12], recombine=True))
            vols += [o[1] for o in out if o[0] == 3]
        if vols:
            ext[k] = vols
    occ.synchronize()
    gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.removeDuplicateNodes()
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]) for i, t in enumerate(nt)}
    blocks, en, eset = tf.gmsh_solid_elements(gmsh, ext)
    gmsh.finalize()
    assert len(N) < 80000, "blade model too large for WSL memory (%d nodes)" % len(N)

    def prism_vol(n):
        p = [np.array(N[i]) for i in n[:6]]
        return 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) * abs(p[3][2] - p[0][2])
    vols = {e: prism_vol(n) for e, n in en.items()}
    # plug: active below z = plug, a void (soft, massless) material above it
    for e, n in en.items():
        if eset[e] == "EPLUG":
            eset[e] = "EPLUGA" if np.mean([N[i][2] for i in n[:6]]) < plug else "EPLUGV"
    V = {k: sum(vols[e] for e in en if eset[e] == k) for k in ("ESKIN", "ECORE", "ESPAR")}
    rho_core, rho_spar = 32e-12, 1.55e-9
    rho_skin = (0.0145e-3 - rho_core * V["ECORE"]) / V["ESKIN"]
    rho = {"ESKIN": rho_skin, "ECORE": rho_core, "ESPAR": rho_spar, "EPLUGA": rho_spar, "EPLUGV": 1e-15}
    # per-node lumped body-force bases about the pivot: A = sum m (z x r), B = sum m r
    A, B, MP = {}, {}, {}
    for e, n in en.items():
        p = np.mean([N[i] for i in n[:6]], 0); r = np.array([p[0] - R, p[1], 0.0])
        m = rho[eset[e]] * vols[e] / 6
        for i in n[:6]:
            A.setdefault(i, np.zeros(3)); B.setdefault(i, np.zeros(3)); MP.setdefault(i, np.zeros(3))
            A[i] += m * np.cross([0, 0, 1.0], r); B[i] += m * r
            MP[i] += m * np.array([p[0], p[1], 1.0])     # (sum m x, sum m y, sum m)
    skin_nodes = {k for e, n in en.items() if eset[e] == "ESKIN" for k in n[:6]}
    surf = [i for i, (x, y, z) in N.items() if 0 < z < 250 and 4.5 < math.hypot(x - R, y) < 10 and i in skin_nodes]
    Lk = ["*HEADING\nv21.1 blade, 2490 rpm, per-azimuth steps (final_checks_v21_1.py)", "*NODE"]
    Lk += ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in N.items()] + blocks
    Lk.append("*ELSET,ELSET=EALL\nESKIN,ECORE,ESPAR")
    mats = {"ESKIN": ("CF_WOVEN", 60000.0, 0.10), "ECORE": ("ROHACELL31", 36.0, 0.30),
            "ESPAR": ("CF_SPAR", 110000.0, 0.30)}
    if plug:
        mats.update(EPLUGA=("CF_PLUG", 110000.0, 0.30), EPLUGV=("VOID", 1.0, 0.30))
        for nm in ("EPLUGA", "EPLUGV"):
            ids = [e for e in en if eset[e] == nm]
            Lk.append("*ELSET,ELSET=%s\n" % nm + "\n".join(",".join(str(e) for e in ids[k:k + 12])
                                                         for k in range(0, len(ids), 12)))
    for es, (m_, E, nu) in mats.items():
        Lk.append("*MATERIAL,NAME=%s\n*ELASTIC\n%g,%g\n*DENSITY\n%g" % (m_, E, nu, rho[es]))
        Lk.append("*SOLID SECTION,ELSET=%s,MATERIAL=%s" % (es, m_))
    lo_end = [i for i, (x, y, z) in N.items() if abs(z) < 1e-6 and 2.95 < math.hypot(x - R, y) < 4.05]
    hi_end = [i for i, (x, y, z) in N.items() if abs(z - 250) < 1e-6 and 2.95 < math.hypot(x - R, y) < 4.05]
    Lk += [tf.nset("NLO", lo_end), tf.nset("NHI", hi_end), "*BOUNDARY\nNLO,1,2\n%d,3,3" % lo_end[0]]
    for d in (1, 2):
        Lk.append("*EQUATION\n%d" % len(hi_end)); Lk += ["%d,%d,1." % (n, d) for n in hi_end]
    meta = []
    for i in idx:
        dth = float(L["theta"][i]) - th0
        az = float(L["az"][i])
        axis = np.array([R, 0.0]) + rot(-dth) @ np.array([-R, 0.0])     # rotor axis in the mesh frame
        al = float(L["theta_ddot"][i]); wd = float(OM * d1[i])
        Fx, Fy = float(L["F_aero"][0][i]), float(L["F_aero"][1][i])
        fa = rot(-dth) @ rot(-az) @ np.array([Fx, Fy])
        # centrifugal as lumped nodal forces (CalculiX dropped CENTRIF after the first step with *DLOAD,OP=NEW)
        Lk.append("*STEP\n*STATIC\n*CLOAD,OP=NEW")
        for k in A:
            f = -al * A[k] + wd ** 2 * B[k]
            f = f + OM ** 2 * np.array([MP[k][0] - MP[k][2] * axis[0], MP[k][1] - MP[k][2] * axis[1], 0.0])
            if k in surf:
                f = f + np.array([fa[0], fa[1], 0.0]) / len(surf)
            for dd in range(2):
                if abs(f[dd]) > 1e-12:
                    Lk.append("%d,%d,%.6e" % (k, dd + 1, f[dd]))
        Lk.append("*EL PRINT,ELSET=ESPAR\nS\n*END STEP")
        meta.append(dict(i=i, az_deg=math.degrees(az), theta_deg=math.degrees(float(L["theta"][i])),
                         theta_ddot=al, theta_dot=wd, F_aero=[Fx, Fy], M_rod=float(L["M_rod"][i])))
    job = "blade_v211" + ("_plug%g" % plug if plug else "")
    (OUT / (job + ".inp")).write_text("\n".join(Lk) + "\n")
    tf.RUNS = OUT
    tf.run_ccx(job)
    steps = stress_blocks(OUT / (job + ".dat"))
    assert len(steps) == len(idx), (len(steps), len(idx))
    keys = list(steps[0])
    szz = np.array([[st[k][2] for k in keys] for st in steps])            # spar axial (fibre) stress
    vms = np.array([[vm(st[k]) for k in keys] for st in steps])
    smax_step = vms.max(1)
    res = dict(rpm=RPM, n_nodes=len(N), n_elem=len(en), mass_g=sum(rho[eset[e]] * vols[e] for e in en) * 1e6,
               steps=[dict(m, spar_vm_max=float(a), spar_vm_p99=float(np.percentile(vms[j], 99)),
                           spar_szz_max=float(szz[j].max()), spar_szz_min=float(szz[j].min()))
                      for j, (m, a) in enumerate(zip(meta, smax_step))])
    j = int(np.argmax(smax_step))
    res["static"] = dict(step=j, az_deg=meta[j]["az_deg"], vm_max=float(smax_step[j]),
                         vm_p99=float(np.percentile(vms[j], 99)), FOS_150=150 / float(smax_step[j]),
                         FOS_300=300 / float(smax_step[j]))
    mean = 0.5 * (szz.max(0) + szz.min(0)); amp = 0.5 * (szz.max(0) - szz.min(0))
    res["fatigue_points"] = dict(amp_max=float(amp.max()), mean_at_ampmax=float(mean[int(np.argmax(amp))]),
                                 mean_max=float(np.abs(mean).max()), szz_absmax=float(np.abs(szz).max()))
    # Goodman with an S-N slope k = 10 (glass-epoxy certification value at R = -1, conservative for CFRP),
    # reference strength 600 MPa (woven/roll-wrapped CFRP, project basis: 300 = 600 x 0.5), N = 1e7 cycles
    S_ult, kslope, Ncyc = 600.0, 10.0, 1e7
    S_N = S_ult * Ncyc ** (-1 / kslope)
    n_pt = 1.0 / (amp / S_N + np.abs(mean) / S_ult)
    res["fatigue"] = dict(S_ult=S_ult, k=kslope, N=Ncyc, S_N_Rm1=S_N, FOS_min=float(n_pt.min()),
                          amp_at=float(amp[int(np.argmin(n_pt))]), mean_at=float(mean[int(np.argmin(n_pt))]))
    (OUT / (job + ".json")).write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: res[k] for k in ("static", "fatigue_points", "fatigue", "mass_g", "n_nodes")}, indent=1))
    return res


# ------------------------------------------------------------------------------------------------ crank
def crank(tc=4.5, w=10.0, PIN_R=2.0, tag="", chamfer=0.0, Se=159.0, Su=572.0, Sy=503.0):
    """chamfer: 45 deg chamfer size (mm) at the crank-pin bore exit on the pin side (z = z0 face)."""
    import gmsh
    L, d1, _, _ = loads()
    n = len(L["az"])
    i0 = int(np.argmin(L["T_rod"]))
    idx = sorted(set([int(round(k * n / N_AZ)) % n for k in range(N_AZ)] + [i0]))
    th, phi, P, chat, C, E, u = v._points(L["az"], G)
    P = P.T * 1e3; C = C.T * 1e3; u = u.T
    P0, C0 = P[i0], C[i0]
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    z0 = -19.0
    d = C0 - P0; Lc = float(np.linalg.norm(d)); ang = math.atan2(d[1], d[0])
    box = occ.addBox(0, -w / 2, z0, Lc, w, tc)
    occ.rotate([(3, box)], 0, 0, 0, 0, 0, 1, ang); occ.translate([(3, box)], P0[0], P0[1], 0)
    c1 = occ.addCylinder(P0[0], P0[1], z0, 0, 0, tc, w / 2)
    c2 = occ.addCylinder(C0[0], C0[1], z0, 0, 0, tc, w / 2)
    body, _ = occ.fuse([(3, box)], [(3, c1), (3, c2)])
    bore = occ.addCylinder(P0[0], P0[1], z0 - 1, 0, 0, tc + 2, 4.0)
    body, _ = occ.cut(body, [(3, bore)])
    if chamfer:
        cone = occ.addCone(C0[0], C0[1], z0, 0, 0, chamfer, PIN_R + chamfer, PIN_R)
        body, _ = occ.cut(body, [(3, cone)])
    zpin_bot = -41.0
    pin = occ.addCylinder(C0[0], C0[1], zpin_bot, 0, 0, (z0 + tc) - zpin_bot, PIN_R)
    occ.fragment(body, [(3, pin)]); occ.synchronize()
    pins, cranks = [], []
    for d_, t in gmsh.model.getEntities(3):
        x0, y0, zz0, x1, y1, zz1 = gmsh.model.getBoundingBox(d_, t)
        (pins if (x1 - x0) < 2 * PIN_R + 0.2 else cranks).append(t)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.7); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.25)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * k], xyz[3 * k + 1], xyz[3 * k + 2]) for k, t in enumerate(nt)}
    blocks, en, eset = tf.gmsh_solid_elements(gmsh, {"ECRANK": cranks, "EPIN": pins})
    gmsh.finalize()
    boreN = [k for k, (x, y, z) in N.items() if abs(math.hypot(x - P0[0], y - P0[1]) - 4.0) < 0.03]
    tip = [k for k, (x, y, z) in N.items() if math.hypot(x - C0[0], y - C0[1]) < PIN_R + 0.05 and z < zpin_bot + 3.0]
    Lk = ["*HEADING\nv21.1 crank 7075 %g x %g + Ø%g pin, 2490 rpm per-azimuth" % (w, tc, 2 * PIN_R), "*NODE"]
    Lk += ["%d,%.6f,%.6f,%.6f" % (k, *p) for k, p in N.items()] + blocks
    Lk += ["*ELSET,ELSET=EALL\nECRANK,EPIN", tf.nset("NBORE", boreN), tf.nset("NTIP", tip),
           "*MATERIAL,NAME=AL7075\n*ELASTIC\n71700,0.33\n*DENSITY\n2.81e-9", "*SOLID SECTION,ELSET=ECRANK,MATERIAL=AL7075",
           "*MATERIAL,NAME=STEEL\n*ELASTIC\n210000,0.3\n*DENSITY\n7.85e-9", "*SOLID SECTION,ELSET=EPIN,MATERIAL=STEEL",
           "*BOUNDARY\nNBORE,1,3"]
    ang0 = math.atan2(*(C0 - P0)[::-1])
    MP = {}
    rho_s = {"ECRANK": 2.81e-9, "EPIN": 7.85e-9}
    for e, nn in en.items():
        q = [np.array(N[k]) for k in nn[:4]]
        vol = abs(np.linalg.det(np.array([q[1] - q[0], q[2] - q[0], q[3] - q[0]]))) / 6
        m = rho_s[eset[e]] * vol / 4
        for k in nn[:4]:
            MP.setdefault(k, np.zeros(3)); MP[k] += m * np.array([N[k][0], N[k][1], 1.0])
    for i in idx:
        dpsi = float(L["az"][i] - L["az"][i0])
        Ci = rot(-dpsi) @ (C[i] - P[i]); dl = math.atan2(Ci[1], Ci[0]) - ang0     # crank turn vs the mesh
        axis = P0 + rot(-dl) @ (-P0)       # rotor axis after turning the world by -dpsi (origin) and -dl (about P0)
        F = rot(-dl) @ rot(-dpsi) @ (-float(L["T_rod"][i]) * u[i])
        Lk.append("*STEP\n*STATIC\n*CLOAD,OP=NEW")
        FN = {k: OM ** 2 * np.array([MP[k][0] - MP[k][2] * axis[0], MP[k][1] - MP[k][2] * axis[1]]) for k in MP}
        for k in tip:
            FN[k] = FN.get(k, np.zeros(2)) + F / len(tip)
        for k, f in FN.items():
            Lk.append("%d,1,%.6e\n%d,2,%.6e" % (k, f[0], k, f[1]))
        Lk.append("*EL PRINT,ELSET=EALL\nS\n*END STEP")
    job = "crank_v211%s" % tag
    (OUT / (job + ".inp")).write_text("\n".join(Lk) + "\n")
    tf.RUNS = OUT
    tf.run_ccx(job)
    steps = stress_blocks(OUT / (job + ".dat"))
    from parse_dat import element_sets
    e2s = element_sets(OUT / (job + ".inp"))
    keys = [k for k in steps[0]]
    sp = np.array([[signed_principal(st[k]) for k in keys] for st in steps])
    vmm = np.array([[vm(st[k]) for k in keys] for st in steps])
    out = dict(job=job, tc=tc, w=w, pin_d=2 * PIN_R, n_nodes=len(N), T_rod_min=float(L["T_rod"].min()),
               T_rod_max=float(L["T_rod"].max()))
    for s, (se, su, sy) in (("ECRANK", (Se, Su, Sy)), ("EPIN", (400.0, 1500.0, 1200.0))):
        msk = np.array([e2s.get(k[0]) == s for k in keys])
        a = 0.5 * (sp[:, msk].max(0) - sp[:, msk].min(0)); m = 0.5 * (sp[:, msk].max(0) + sp[:, msk].min(0))
        nG = 1.0 / (a / se + np.maximum(m, 0) / su)
        vmax = vmm[:, msk].max(0)
        p = np.percentile(nG, 0.1)       # 99.9 % of integration points have a higher FOS
        out[s] = dict(vm_max=float(vmax.max()), vm_p999=float(np.percentile(vmax, 99.9)), static_FOS=sy / float(vmax.max()),
                      goodman_min=float(nG.min()), goodman_p001=float(p),
                      sa_at_min=float(a[int(np.argmin(nG))]), sm_at_min=float(m[int(np.argmin(nG))]),
                      Se=se, Su=su, Sy=sy)
    (OUT / (job + ".json")).write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float), flush=True)
    return out


# ------------------------------------------------------------------------------------------------ campbell
def campbell():
    os.environ.update(CART_Z0="267", BLADE_SHELL_G=os.environ.get("BLADE_SHELL_G", "14.5"), EPIN_R="2.0", EPIN_RHO_X="1.9", SPAR_T="0.8")
    import cage_netload as cn
    import post_netload as pn
    cn.SHAFT_RO, cn.SHAFT_T = 10.0, 1.25
    cn.M_PULLEY = float(os.environ.get("PULLEY_G", 11.7)) * 1e-6   # 88T x 14 PA-CF (10.1 + 1.6 g)
    hub = os.environ.get("HUB_MASS_G", "0")
    os.environ["HUB_MASS_G"] = hub
    os.environ["TAG"] = "_F211" + os.environ.get("CTAG", "")
    rpms = [2400, 2440, 2465, 2490, 2515, 2540, 2600]
    F_FRAME = 186.0
    out = {}
    for k in (7500.0, 15000.0, 30000.0, None):
        rows = [cn.campbell_case(70.0, r, k=k) for r in rpms]
        cb = pn.campbell(pn.drop_spurious(rows))
        res = []
        for o in cb:
            P1 = o["rpm"] / 60.0
            best = (9.9, None)
            for _, kind, fs in o["modes"]:
                for h in (1, 2, 4):
                    mm = abs(fs - h * P1) / (h * P1)
                    if mm < best[0]:
                        best = (mm, "%gP vs %s %.1f Hz" % (h, kind, fs))
            for h in (2, 4):
                mm = abs(F_FRAME - h * P1) / (h * P1)
                if mm < best[0]:
                    best = (mm, "%gP vs frame %.0f Hz" % (h, F_FRAME))
            res.append(dict(rpm=o["rpm"], margin=best[0], limiter=best[1],
                            modes=[(round(fs, 2), kind) for _, kind, fs in o["modes"]][:12]))
        out[str(k)] = res
        print(k, [(r["rpm"], round(r["margin"], 3), r["limiter"]) for r in res], flush=True)
    band = [r for r in (2465, 2490, 2515)]
    out["min_margin_band"] = min(r["margin"] for k in ("7500.0", "15000.0", "30000.0", "None")
                                 for r in out[k] if r["rpm"] in band)
    out["pulley_g"] = cn.M_PULLEY * 1e6; out["hub_g"] = float(hub)
    (OUT / ("campbell_v211%s.json" % os.environ.get("CTAG", ""))).write_text(json.dumps(out, indent=1, default=float))
    print("min margin 2465-2515:", out["min_margin_band"])
    return out


# ------------------------------------------------------------------------------------------------ motor ladder
def motor():
    import drivetrain_cfd_final as d
    dp = json.loads((ROOT / "docs" / "research" / "design_point.json").read_text())
    TWl, TWr, m0 = dp["TW_lit_low"], dp["TW_rated"], dp["mass_g"]
    Pc_ref = 268.2                                         # W at 2284 rpm, central (summary_v18.json band)
    rows = []
    for Ic in (25.8, 24.0, 22.0, 20.0):
        # rpm at which the central phase current equals Ic (V2812, 5.5 : 1)
        lo, hi = 1800.0, 2490.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            I = d.point(Pc_ref * (mid / 2284) ** 3, mid, ratio=5.5)["I_phase_A"]
            lo, hi = (mid, hi) if I < Ic else (lo, mid)
        n = round(lo / 5) * 5
        s = (n / 2490.0) ** 2
        rows.append(dict(I_cont=Ic, rpm_cap=n, TW_low=TWl * s, TW_rated=TWr * s, thrust_scale=s))
    # next motor: T-Motor V3115 900KV (111.2 g official page; 42.71 mOhm, idle 1.4 A, peak 64.37 A)
    dm = 111.2 - 78.6
    Pc = Pc_ref * (2490 / 2284) ** 3; Ph = 332.75 * (2490 / 2284) ** 3
    v3115 = dict(dm_g=dm, mass_g=m0 + dm, TW_low=TWl * m0 / (m0 + dm), TW_rated=TWr * m0 / (m0 + dm),
                 central=d.point(Pc, 2490.0, ratio=5.5, kv=900, ri=0.0427, i0=1.4),
                 high=d.point(Ph, 2490.0, ratio=5.5, kv=900, ri=0.0427, i0=1.4),
                 v2812_central=d.point(Pc, 2490.0, ratio=5.5))
    out = dict(ladder=rows, v3115=v3115)
    (OUT / "motor_ladder.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
    return out


if __name__ == "__main__":
    {"blade": blade, "crank": crank, "campbell": campbell, "motor": motor}[sys.argv[1]]()
