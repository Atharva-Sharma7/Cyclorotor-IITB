"""Crank (7075-T6) + crank pin (hardened steel) + spar stub: corrected solid model and CalculiX decks.

Usage (repository root or anywhere):  python build_crank.py v213 L1 [L2 L3 ...]   (variant v213, v212, v213b20h10, v213b35h10)

Model (crank local frame: spar axis at x = y = 0, crank along +x, z = CAD z)
  - crank 10 x 4.5, 25 mm pivot-to-pin, R5 ends, z -19.5..-15.0; spar bore dia 8.1; pin bore dia 4 THROUGH
    (the CAD solid has no hole, audit A07-006: the hole is modelled as sheet 05 and HANDOFF_CAD intend);
    0.5 x 45 deg chamfer at the bore exit on the pin side (lower face) only (sheet 05). No edge radius is drawn.
  - pin dia 4: v213 z -42.5..-15.0 (all four pins, v21.3); v212 z -41.0..-15.0 (blade 4 as drawn in v21.2,
    684ZZ engaged on 2.5 of its 4 mm).
  - spar stub CFRP 8.1 x 6.4 (outer face = bore, i.e. the 0.05 mm bond line is modelled as spar), z -19.5..-4.0,
    clamped at z -4.0 (lower pivot-bushing centre). The dia-1.5 cross-pin is not in the CAD and not modelled.
  - pin-to-crank joint: press fit + Loctite 648 modelled as BONDED (shared nodes); press-fit stress as its own
    unit case (thermal analogue, pin expands radially only).
Unit load cases (one *STEP each; superpose with the load history, see README):
  BjX / BjY  1 N on the 684ZZ seat of blade j (j = 1-4 for v213; 4 only for v212), along / across the crank,
             consistent traction over the seat (v213: uniform over 4 mm, resultant at the bearing centre;
             v212: triangular over the engaged 2.5 mm, resultant 1/3 from the pin end, because a non-negative
             contact over 2.5 mm cannot put it at the bearing centre)
  GX / GY    uniform body acceleration 1 m/s^2 along +x / +y on crank + pin (represents -a_P)
  CF         centrifugal about the pivot axis, omega^2 = 1000 rad^2/s^2, crank + pin
  AL         angular acceleration about the pivot axis 1000 rad/s^2: body force -rho alpha (z x r), crank + pin
  PF         press fit, 10 um diametral interference (thermal analogue)
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np

import common as C

LEVELS = {  # global size, notch size, bonded-bore size, spar-ring size (mm)
    "L1": dict(h_glob=1.00, h_loc=0.24, h_bore=0.40, h_ring=0.36, d_notch=2.0),
    "L2": dict(h_glob=0.80, h_loc=0.12, h_bore=0.24, h_ring=0.26, d_notch=1.6),
    "L3": dict(h_glob=0.75, h_loc=0.06, h_bore=0.16, h_ring=0.24, d_notch=1.2),
}

# Variants. v213 / v212 are the decks of 26 Nov (unchanged). The b..h.. variants (27 Nov 2026) are checklist
# items 13-14 of the v21.3 CAD checklist (cad/v21_3/CHANGES.md items 8-9, crank README section 5.2-5.3):
#   boss: a dia-8 boss under the crank around the pin (height 2.0 or 3.5 mm), so the bonded bore is longer and
#         the bore exit (with the same 0.5 x 45 deg chamfer) moves down to the boss underside; slip fit + Loctite
#         648 instead of the press fit (post-processing uses the press-fit case with scale 0);
#   hub:  a bonded OD 10 hub of the crank up the spar to z -9.5 (5.5 mm of the 6 mm up to the lower pivot-bushing
#         flange at z -9.0), so the crank-spar bond is 10 mm long instead of 4.5 mm.
VARIANTS = {
    "v213": dict(pin="v213", boss_h=0.0, boss_r=0.0, hub_top=None),
    "v212": dict(pin="v212", boss_h=0.0, boss_r=0.0, hub_top=None),
    "v213b20h10": dict(pin="v213", boss_h=2.0, boss_r=4.0, hub_top=-9.5),
    "v213b35h10": dict(pin="v213", boss_h=3.5, boss_r=4.0, hub_top=-9.5),
}
HUB_R = C.CRANK_W / 2   # OD 10


def bands(variant):
    if variant == "v213":
        return {"B%d" % (j + 1): (zc - C.BRG684_W / 2, zc + C.BRG684_W / 2, zc) for j, zc in enumerate(C.BRG684_ZC)}
    zc = C.BRG684_ZC[3]
    return {"B4": (C.Z_PIN_BOT["v212"], zc + C.BRG684_W / 2, zc)}       # engaged part -41.0..-38.5


def build(variant, level):
    import gmsh
    lv = LEVELS[level]
    V = VARIANTS[variant]
    t0 = time.time()
    zb, zt = C.Z_CRANK_BOT, C.Z_CRANK_TOP
    tc = zt - zb
    xp = C.CRANK_L
    zpb = C.Z_PIN_BOT[V["pin"]]
    B = bands(V["pin"])
    zbb = zb - V["boss_h"]                    # bore exit (underside of the crank, or of the boss)
    zbond = V["hub_top"] if V["hub_top"] is not None else zt     # top of the crank-spar bond
    zsec = [zbb, zbb + C.CHAMFER] + ([zbb - 1.5] if zbb - 1.5 > max(b[1] for b in B.values()) + 1e-6 else [])
    zl = sorted(set([zpb, zt] + zsec + [v for b in B.values() for v in b[:2]]))
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    occ = gmsh.model.occ
    box = occ.addBox(0, -C.CRANK_W / 2, zb, xp, C.CRANK_W, tc)
    c1 = occ.addCylinder(0, 0, zb, 0, 0, tc, C.CRANK_W / 2)
    c2 = occ.addCylinder(xp, 0, zb, 0, 0, tc, C.CRANK_W / 2)
    extra = []
    if V["boss_h"] > 0:
        extra.append((3, occ.addCylinder(xp, 0, zbb, 0, 0, V["boss_h"], V["boss_r"])))
    if V["hub_top"] is not None:
        extra.append((3, occ.addCylinder(0, 0, zt, 0, 0, V["hub_top"] - zt, HUB_R)))
    crank, _ = occ.fuse([(3, box)], [(3, c1), (3, c2)] + extra)
    sb = occ.addCylinder(0, 0, zb - 1, 0, 0, (zbond - zb) + 2, C.SPAR_BORE_R)
    pb = occ.addCylinder(xp, 0, zbb - 1, 0, 0, (zt - zbb) + 2, C.PIN_R)
    # 45 deg chamfer: cone from r = 2.7 at zbb - 0.2 to r = 2.0 at zbb + 0.5 (same cone as 2.5 at zbb)
    ch = occ.addCone(xp, 0, zbb - 0.2, 0, 0, C.CHAMFER + 0.2, C.PIN_R + C.CHAMFER + 0.2, C.PIN_R)
    crank, _ = occ.cut(crank, [(3, sb), (3, pb), (3, ch)])
    pins = [(3, occ.addCylinder(xp, 0, a, 0, 0, b - a, C.PIN_R)) for a, b in zip(zl[:-1], zl[1:]) if a >= zpb - 1e-9]
    so = occ.addCylinder(0, 0, zb, 0, 0, C.Z_SPAR_END - zb, C.SPAR_BORE_R)
    si = occ.addCylinder(0, 0, zb - 1, 0, 0, C.Z_SPAR_END - zb + 2, C.SPAR_RI)
    spar, _ = occ.cut([(3, so)], [(3, si)])
    occ.fragment(crank + pins + spar, [])
    occ.synchronize()

    groups = {"ECRANK": [], "EPIN": [], "ESPAR": []}
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        if x1 - x0 < 2 * C.PIN_R + 0.1 and x0 > xp - C.PIN_R - 0.1:
            groups["EPIN"].append(t)
        elif x1 < C.SPAR_BORE_R + 0.1 and z1 > zt + 1:
            groups["ESPAR"].append(t)
        else:
            groups["ECRANK"].append(t)
    assert len(groups["ECRANK"]) == 1 and len(groups["ESPAR"]) == 1, groups
    for k, v in groups.items():
        gmsh.model.addPhysicalGroup(3, v, name=k)

    # ------------------------------------------------------------------ mesh size fields
    def curves_circle(xc, r, z, tol=0.02):
        out = []
        for d, t in gmsh.model.getEntitiesInBoundingBox(xc - r - tol, -r - tol, z - tol, xc + r + tol, r + tol, z + tol, 1):
            x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(1, t)
            if abs(z0 - z) < tol and abs(z1 - z) < tol and abs((x1 - x0) / 2 - r) < 0.05 and abs((x1 + x0) / 2 - xc) < 0.05:
                out.append(t)
        return out
    # bonded-corner circles (pin leaves the bore at the chamfer top z -19.0 and at the top face z -15.0) and the
    # chamfer's outer edge on the lower face; the pin split circle at z -19.5 lies in the chamfer void (no notch)
    notch = (curves_circle(xp, C.PIN_R, zbb + C.CHAMFER) + curves_circle(xp, C.PIN_R + C.CHAMFER, zbb)
             + curves_circle(xp, C.PIN_R, zt))
    assert len(notch) >= 3, notch
    ring = curves_circle(0.0, C.SPAR_BORE_R, zb) + curves_circle(0.0, C.SPAR_BORE_R, zbond)
    bore_s = [t for d, t in gmsh.model.getEntitiesInBoundingBox(xp - C.PIN_R - .01, -C.PIN_R - .01, zbb + C.CHAMFER - .01,
                                                                 xp + C.PIN_R + .01, C.PIN_R + .01, zt + .01, 2)]
    f = gmsh.model.mesh.field
    f.add("Distance", 1); f.setNumbers(1, "CurvesList", notch); f.setNumber(1, "Sampling", 400)
    f.add("Threshold", 2); f.setNumber(2, "InField", 1); f.setNumber(2, "SizeMin", lv["h_loc"])
    f.setNumber(2, "SizeMax", lv["h_glob"]); f.setNumber(2, "DistMin", 0.5 * lv["h_loc"]); f.setNumber(2, "DistMax", lv["d_notch"])
    f.add("Distance", 3); f.setNumbers(3, "SurfacesList", bore_s); f.setNumber(3, "Sampling", 60)
    f.add("Threshold", 4); f.setNumber(4, "InField", 3); f.setNumber(4, "SizeMin", lv["h_bore"])
    f.setNumber(4, "SizeMax", lv["h_glob"]); f.setNumber(4, "DistMin", 0.25); f.setNumber(4, "DistMax", 1.5)
    f.add("Distance", 5); f.setNumbers(5, "CurvesList", ring); f.setNumber(5, "Sampling", 400)
    f.add("Threshold", 6); f.setNumber(6, "InField", 5); f.setNumber(6, "SizeMin", lv["h_ring"])
    f.setNumber(6, "SizeMax", lv["h_glob"]); f.setNumber(6, "DistMin", 0.5); f.setNumber(6, "DistMax", 1.5)
    f.add("Min", 7); f.setNumbers(7, "FieldsList", [2, 4, 6])
    f.setAsBackgroundMesh(7)
    for k, v in (("Mesh.MeshSizeFromPoints", 0), ("Mesh.MeshSizeExtendFromBoundary", 0),
                 ("Mesh.MeshSizeFromCurvature", 16), ("Mesh.MeshSizeMax", lv["h_glob"]),
                 ("Mesh.MeshSizeMin", 0.5 * lv["h_loc"]), ("Mesh.ElementOrder", 2),
                 ("Mesh.SecondOrderIncomplete", 0), ("Mesh.Algorithm", 6), ("Mesh.Algorithm3D", 1),
                 ("Mesh.Optimize", 1), ("Mesh.HighOrderOptimize", 2)):
        gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(3)

    # ------------------------------------------------------------------ extract
    ntag, xyz, _ = gmsh.model.mesh.getNodes()
    ntag = np.asarray(ntag, dtype=np.int64)
    pos = np.full(ntag.max() + 1, -1, dtype=np.int64); pos[ntag] = np.arange(ntag.size)
    X = np.asarray(xyz).reshape(-1, 3)
    els = {k: C.gmsh_tet10(gmsh, v) for k, v in groups.items()}
    band_tris = {}
    for name, (za, zb_, zc) in B.items():
        ss = [t for d, t in gmsh.model.getEntitiesInBoundingBox(xp - C.PIN_R - .01, -C.PIN_R - .01, za - .01,
                                                                 xp + C.PIN_R + .01, C.PIN_R + .01, zb_ + .01, 2)]
        lat = []
        for t in ss:
            x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, t)
            if z1 - z0 > 0.5 and abs(z0 - za) < .02 and abs(z1 - zb_) < .02:     # lateral (cylindrical) face
                lat.append(t)
        assert lat, name
        band_tris[name] = pos[C.gmsh_tri6(gmsh, lat)]
    gmsh.finalize()
    t_mesh = time.time() - t0

    # ------------------------------------------------------------------ checks
    allconn = {k: pos[c] for k, (e, c) in els.items()}
    chk = {k: C.check_tet10(X, allconn[k]) for k in els}
    vol_exact = {
        "ECRANK": ((xp * C.CRANK_W + math.pi * (C.CRANK_W / 2) ** 2 - math.pi * C.SPAR_BORE_R ** 2
                    - math.pi * C.PIN_R ** 2) * tc
                   - (math.pi * C.CHAMFER / 3 * ((C.PIN_R + C.CHAMFER) ** 2 + (C.PIN_R + C.CHAMFER) * C.PIN_R
                                                 + C.PIN_R ** 2) - math.pi * C.PIN_R ** 2 * C.CHAMFER)
                   + math.pi * (V["boss_r"] ** 2 - C.PIN_R ** 2) * V["boss_h"]
                   + math.pi * (HUB_R ** 2 - C.SPAR_BORE_R ** 2) * (zbond - zt)),
        "EPIN": math.pi * C.PIN_R ** 2 * (zt - zpb),
        "ESPAR": math.pi * (C.SPAR_BORE_R ** 2 - C.SPAR_RI ** 2) * (C.Z_SPAR_END - zb),
    }
    for k in chk:
        chk[k]["volume_exact"] = vol_exact[k]
        chk[k]["volume_err_rel"] = chk[k]["volume"] / vol_exact[k] - 1
        chk[k].pop("vol_per_el")
        assert chk[k]["n_negative"] == 0, (k, chk[k])

    # ------------------------------------------------------------------ loads
    nid = ntag                                          # node id at position i
    unit_cases = []                                     # (name, description, kind, payload)
    for name, (za, zb_, zc) in B.items():
        tris = band_tris[name]
        if V["pin"] == "v213":
            w = lambda x: np.ones(len(x))
        else:                                           # triangular: max at the pin end, zero at the band top
            w = lambda x, za=za, zb_=zb_: (zb_ - x[:, 2]) / (zb_ - za)
        for d, lab in ((0, "X"), (1, "Y")):
            vec = np.zeros(3); vec[d] = 1.0
            F, area = C.traction_nodal(X, tris, lambda x: w(x)[:, None] * vec[None, :])
            F /= F[:, d].sum()                           # resultant exactly 1 N
            used = np.nonzero(np.abs(F).sum(1) > 0)[0]
            zres = float((F[used, d] * X[used, 2]).sum())    # z of the resultant
            unit_cases.append((name + lab, "1 N along %s on the 684ZZ seat %s (z %.1f..%.1f), resultant at z %.3f"
                               % ("+x (crank axis, outward)" if d == 0 else "+y (z x crank)", name, za, zb_, zres),
                               "cload", (used, F[used]), dict(z_resultant=zres, band=(za, zb_), area=area)))
    unit_cases.append(("GX", "body acceleration 1 m/s^2 along +x on crank + pin (GRAV, body force rho*1000 +x)",
                       "dload", "ECP,GRAV,%g,1.,0.,0." % C.UNIT_ACC, {}))
    unit_cases.append(("GY", "body acceleration 1 m/s^2 along +y on crank + pin", "dload",
                       "ECP,GRAV,%g,0.,1.,0." % C.UNIT_ACC, {}))
    unit_cases.append(("CF", "centrifugal about the pivot axis, omega^2 = %g rad^2/s^2, crank + pin" % C.UNIT_W2,
                       "dload", "ECP,CENTRIF,%g,0.,0.,0.,0.,0.,1." % C.UNIT_W2, {}))
    Fal = np.zeros((X.shape[0], 3))
    for k, mat in (("ECRANK", "AL7075"), ("EPIN", "STEEL")):
        rho = C.MAT[mat]["rho"]
        Fal += C.body_force_nodal(X, allconn[k],
                                  lambda x, rho=rho: rho * C.UNIT_ALPHA * np.stack([x[:, 1], -x[:, 0], 0 * x[:, 0]], 1))
    used = np.nonzero(np.abs(Fal).sum(1) > 0)[0]
    m_c = vol_exact["ECRANK"] * C.MAT["AL7075"]["rho"]; m_p = vol_exact["EPIN"] * C.MAT["STEEL"]["rho"]
    unit_cases.append(("AL", "angular acceleration %g rad/s^2 about the pivot axis (body force -rho*alpha*(z x r)),"
                       " crank + pin, consistent nodal forces" % C.UNIT_ALPHA, "cload", (used, Fal[used]),
                       dict(sum_F=Fal.sum(0).tolist(),
                            sum_Mz=float((X[:, 0] * Fal[:, 1] - X[:, 1] * Fal[:, 0]).sum()))))
    unit_cases.append(("PF", "press fit: %g um diametral interference, thermal analogue (pin alpha_xy %g, dT %g)"
                       % (C.DELTA_REF * 1000, C.ALPHA_PF, C.DT_PF), "temp", C.DT_PF, {}))

    # ------------------------------------------------------------------ sets
    nset = {}
    nset["NFIX"] = nid[np.abs(X[:, 2] - C.Z_SPAR_END) < 1e-6]
    pin_nodes = np.unique(allconn["EPIN"])
    sec = {}
    for zs in zsec:
        e, cpos = els["EPIN"][0], allconn["EPIN"]
        cen = X[cpos[:, :4]].mean(1)
        below = cen[:, 2] < zs                              # pin elements just below the plane, face on the plane
        pairs = C.faces_on(cpos[below], X, e[below], lambda p, zs=zs: np.all(np.abs(p[:, :, 2] - zs) < 1e-6, axis=1))
        sec["SPIN%03d" % round(-zs * 10)] = pairs
    # small element set for cross-checking the post-processor's stress recovery against ccx
    rng = np.random.default_rng(1)
    chk_e = []
    for k, cpos in allconn.items():
        cen = X[cpos[:, :4]].mean(1)
        near = np.nonzero(np.hypot(cen[:, 0] - xp, cen[:, 1]) < 4.0)[0] if k != "ESPAR" else np.arange(len(cpos))
        chk_e += list(els[k][0][rng.choice(near, size=min(15, len(near)), replace=False)])

    # ------------------------------------------------------------------ deck
    job = "crank_%s_%s" % (variant, level)
    L = ["*HEADING", "%s: 7075 crank 10x4.5 + dia-4 steel pin (%s) + CFRP spar stub, unit load cases. "
         "build_crank.py, CAD v21.3 / sheet 05. Units mm N MPa t/mm3 s" % (job, variant), "*NODE"]
    L += ["%d,%.7f,%.7f,%.7f" % (i, *p) for i, p in zip(nid, X)]
    for k, (e, c) in els.items():
        L.append("*ELEMENT,TYPE=C3D10,ELSET=%s" % k)
        L += ["%d,%s" % (ei, ",".join(map(str, ci))) for ei, ci in zip(e, c)]
    L.append("*ELSET,ELSET=ECP\nECRANK,EPIN")
    L.append(C.nset("NALLN", nid))
    L.append(C.nset("NFIX", nset["NFIX"]))
    L.append(C.elset("ECHK", chk_e))
    for name, pairs in sec.items():
        L.append(C.face_surface(name, pairs))
    m = C.MAT
    L += ["*MATERIAL,NAME=AL7075", "*ELASTIC", "%g,%g" % (m["AL7075"]["E"], m["AL7075"]["nu"]),
          "*DENSITY", "%g" % m["AL7075"]["rho"],
          "*MATERIAL,NAME=STEELPF", "*ELASTIC", "%g,%g" % (m["STEEL"]["E"], m["STEEL"]["nu"]),
          "*DENSITY", "%g" % m["STEEL"]["rho"], "*EXPANSION,TYPE=ORTHO", "%g,%g,0." % (C.ALPHA_PF, C.ALPHA_PF),
          "*MATERIAL,NAME=CFRP", "*ELASTIC", "%g,%g" % (m["CFRP"]["E"], m["CFRP"]["nu"]),
          "*DENSITY", "%g" % m["CFRP"]["rho"],
          "*SOLID SECTION,ELSET=ECRANK,MATERIAL=AL7075",
          "*SOLID SECTION,ELSET=EPIN,MATERIAL=STEELPF",
          "*SOLID SECTION,ELSET=ESPAR,MATERIAL=CFRP",
          "*BOUNDARY", "NFIX,1,3",
          "*INITIAL CONDITIONS,TYPE=TEMPERATURE", "NALLN,0."]
    dummy = int(nset["NFIX"][0])
    for name, desc, kind, payload, info in unit_cases:
        L += ["** ---- unit case %s: %s" % (name, desc), "*STEP", "*STATIC"]
        if kind == "cload":
            used, F = payload
            L += ["*CLOAD,OP=NEW"] + C.cload_lines(nid[used], F)
        else:
            L += ["*CLOAD,OP=NEW", "%d,1,0." % dummy]
        L += ["*DLOAD,OP=NEW", payload if kind == "dload" else "ECP,GRAV,0.,1.,0.,0."]
        # every step needs a final temperature once initial temperatures are defined (CalculiX checktemp,
        # found on the first run 27 Nov 2026): 0 in the mechanical unit cases, DT_PF in the press-fit case
        L += ["*TEMPERATURE", "NALLN,%g" % (payload if kind == "temp" else 0.0)]
        L += ["*NODE FILE", "U"]
        if level != "L3":
            L += ["*EL FILE", "S"]
        L += ["*NODE PRINT,NSET=NFIX,TOTALS=ONLY", "RF", "*EL PRINT,ELSET=ECHK", "S"]
        for s in sec:
            L += ["*SECTION PRINT,SURFACE=%s,NAME=%s" % (s, s), "SOF,SOM"]
        L.append("*END STEP")
    C.DECKS.mkdir(parents=True, exist_ok=True)
    (C.DECKS / (job + ".inp")).write_text("\n".join(L) + "\n")
    meta = dict(job=job, variant=variant, geometry=dict(V, z_bore_exit=zbb, z_bond_top=zbond, z_crank_bot=zb,
                                                         z_crank_top=zt, hub_r=HUB_R),
                level=level, sizes=lv, n_nodes=int(len(nid)),
                n_elem={k: int(len(e)) for k, (e, c) in els.items()}, mesh_s=round(t_mesh, 1), checks=chk,
                bands={k: v for k, v in B.items()}, z_levels_pin=zl,
                unit_cases=[dict(name=n, desc=d, kind=k, info=i) for n, d, k, p, i in unit_cases],
                unit_scale=dict(acc_mm_s2=C.UNIT_ACC, omega2=C.UNIT_W2, alpha=C.UNIT_ALPHA, delta_mm=C.DELTA_REF),
                masses_g=dict(crank=m_c * 1e6, pin=m_p * 1e6), sections=list(sec), n_fix=int(len(nset["NFIX"])),
                echk=[int(e) for e in chk_e], frame="crank local: spar axis at x=y=0, crank along +x, z = CAD z")
    C.write_json(C.DECKS / (job + ".json"), meta)
    C.MESHES.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(C.MESHES / (job + ".npz"), nid=nid, X=X, **{"e_" + k: e for k, (e, c) in els.items()},
                        **{"c_" + k: c for k, (e, c) in els.items()})
    return meta


if __name__ == "__main__":
    var = sys.argv[1]
    for lev in sys.argv[2:]:
        mt = build(var, lev)
        print(mt["job"], "nodes", mt["n_nodes"], "elements", mt["n_elem"], "mesh %.1f s" % mt["mesh_s"])
        for k, v in mt["checks"].items():
            print("   %-6s V %.3f (exact %.3f, %+.2e)  min detJ %.3e  mid-node offset %.3f"
                  % (k, v["volume"], v["volume_exact"], v["volume_err_rel"], v["min_detJ"], v["max_midnode_offset_rel"]))
        for u in mt["unit_cases"]:
            if "z_resultant" in u["info"]:
                print("   %-4s resultant z %.3f, seat area %.2f mm2" % (u["name"], u["info"]["z_resultant"], u["info"]["area"]))
