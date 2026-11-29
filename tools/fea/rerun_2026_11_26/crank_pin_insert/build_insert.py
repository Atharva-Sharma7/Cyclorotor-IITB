"""Turntable insert (6061-T6) + eccentric pin (hardened steel, dia 4): corrected solid model and CalculiX decks.

Usage:  python build_insert.py e124 L1 [L2 L3 ...]     (pin position: e124 = 12.4 mm nominal pre-set, e120, e129)

Geometry: lsp v21.3 c211:tt-insert (body R11 z -54.5..-46, web 9 wide to e 16, boss e 10..16 9 wide z -50..-43,
stop lug r 16..23 x 9 x 8, M3 bore on the slot axis at z -44.5 (smooth, R1.35), jam-nut window r 20.4..22.4 x 6.6
from z -47.4 up, 6800 seat R9.5 z -55..-50, spigot clearance R5.3, slot 4 wide e 10..16 through z -51..-42) and
sheet 06.  The CAD places the eccentric pin at e = 14 (the LOADED eccentricity); in the slot it sits at the static
pre-set, 12.4 mm nominal (12.0-12.9), which is modelled here.  Pin dia 4, z -50.0..-21.5.
Load path (stated assumption, coordinator 26 Nov): the pin BEARS on the slotted dia-4 x 7 seat. A dia-4 pin in a
4 mm slot touches each flat wall along one line, so the pin is TIED to the two slot walls over a strip of +/-15 deg
around each contact line (position tolerance 0.08 mm, no adjustment), which also stands for the clamp as a POSITIONAL
restraint (no slip, no tilt). The clamp itself is not modelled (audit A07-011: the drawn nut does not fit).
The tie is bonded, so it shares an across-slot load between the two walls; the hand check covers one wall in bearing
(Hertz line contact).  Supports: 6800 seat bore radial, outer-ring face (r 8.2-9.5, ASSUMED land) axial, disc OD
(R11, z -50..-46, inside the PA-CF turntable pocket) tangential = gear-torque reaction. PA-CF not modelled.
Unit load cases: RjX / RjY = 1 N along +x (slot axis, outward) / +y on the MR84ZZ seat of rod j (z -25/-30/-35/-40,
3 mm bands); SP = set-screw pair: +1 N +x on the M3 bore of the bridge (x 18..20.4) and -1 N -x on the pin at the
cup point (z -44.5).  Variant "along-slot force through the stop" = rod cases + sum(Fx) * SP.
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np

import common as C

LEVELS = {
    "L1": dict(h_glob=1.00, h_loc=0.26, h_wall=0.50, box_t=1.0),
    "L2": dict(h_glob=0.85, h_loc=0.18, h_wall=0.34, box_t=0.6),
    "L3": dict(h_glob=0.75, h_loc=0.12, h_wall=0.24, box_t=0.5),
}
SHOULDER_R = (8.2, 9.5)     # 6800 outer-ring face land on the disc underside [ASSUMPTION, no catalogue drawing read]
TIE_DEG = 15.0              # strip half-angle around each contact line
TIE_TOL = 0.08              # 2 (1 - cos 15 deg) = 0.068 mm gap at the strip edge


def stadium(occ, x0, x1, w, z0, h):
    b = occ.addBox(x0, -w / 2, z0, x1 - x0, w, h)
    c0 = occ.addCylinder(x0, 0, z0, 0, 0, h, w / 2)
    c1 = occ.addCylinder(x1, 0, z0, 0, 0, h, w / 2)
    s, _ = occ.fuse([(3, b)], [(3, c0), (3, c1)])
    return s


def build(pos_key, level):
    import gmsh
    lv = LEVELS[level]
    e = C.E_SET[pos_key]
    t0 = time.time()
    tz = C.TTZ
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    occ = gmsh.model.occ
    body = [(3, occ.addCylinder(0, 0, tz - (C.TTB_W - 0.5), 0, 0, (C.TTB_W - 0.5) + C.TT_T, C.INS_RO))]
    web = stadium(occ, 0.0, C.ECC_SLOT[1], C.INS_WEB, tz, C.TT_T)
    boss = stadium(occ, C.ECC_SLOT[0], C.ECC_SLOT[1], 2 * C.INS_BOSS_R, tz, C.TT_T + C.INS_BOSS_H)
    lug = [(3, occ.addBox(C.ECC_SLOT[1], -C.INS_WEB / 2, tz, C.STOP_LUG_RO - C.ECC_SLOT[1], C.INS_WEB, C.STOP_LUG_H))]
    ins, _ = occ.fuse(body, web + boss + lug)
    seat = occ.addCylinder(0, 0, tz - C.TTB_W, 0, 0, C.TTB_W, C.TTB_RO)
    spig = occ.addCylinder(0, 0, tz - C.TTB_W, 0, 0, C.TTB_W + C.TT_T + 1.0, C.SPIGOT_CLR_R)
    m3 = occ.addCylinder(C.ECC_SLOT[1] - 1.0, 0, tz + C.STOP_Z, (C.STOP_LUG_RO + 1.0) - (C.ECC_SLOT[1] - 1.0), 0, 0,
                         C.SS_HOLE_R)
    win = occ.addBox(C.STOP_WIN_R0, -C.STOP_WIN_Y / 2, tz + C.STOP_WIN_Z0, C.STOP_WIN_W, C.STOP_WIN_Y, C.STOP_LUG_H + 1.0)
    slot = stadium(occ, C.ECC_SLOT[0], C.ECC_SLOT[1], 2 * C.EPIN_R, tz - 1.0, C.TT_T + C.INS_BOSS_H + 2.0)
    ins, _ = occ.cut(ins, [(3, seat), (3, spig), (3, m3), (3, win)] + slot)
    zl = sorted(set([tz, tz + C.TT_T, C.Z_BOSS_TOP, C.Z_EPIN_TOP]
                    + [z + s * C.MR84_W / 2 for z in C.MR84_ZC for s in (-1, 1)]))
    pins = [(3, occ.addCylinder(e, 0, a, 0, 0, b - a, C.EPIN_R)) for a, b in zip(zl[:-1], zl[1:])]
    occ.fragment(pins, [])            # pin segments conformal with each other only (the pin touches the walls
    occ.synchronize()                 # along lines: separate meshes, joined by *TIE)
    groups = {"EINS": [], "EPIN": []}
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        (groups["EPIN"] if (x1 - x0) < 2 * C.EPIN_R + 0.1 and abs((x0 + x1) / 2 - e) < 0.05 else groups["EINS"]).append(t)
    assert len(groups["EINS"]) == 1, groups

    # ------------------------------------------------------------------ size fields
    f = gmsh.model.mesh.field
    # two tight boxes around the pin / wall contact lines (x = e, y = +/-2, over the 7 mm seat)
    for k_, sy in ((1, 1.0), (5, -1.0)):
        f.add("Box", k_)
        for k, v in (("VIn", lv["h_loc"]), ("VOut", lv["h_glob"]), ("XMin", e - 0.8), ("XMax", e + 0.8),
                     ("YMin", min(sy * 1.2, sy * 2.8)), ("YMax", max(sy * 1.2, sy * 2.8)), ("ZMin", tz - 0.3),
                     ("ZMax", C.Z_BOSS_TOP + 0.3), ("Thickness", lv["box_t"])):
            f.setNumber(k_, k, v)
    slot_s = [t for d, t in gmsh.model.getEntitiesInBoundingBox(C.ECC_SLOT[0] - 2.1, -2.1, tz - 0.1, C.ECC_SLOT[1] + 2.1,
                                                                 2.1, C.Z_BOSS_TOP + 1.1, 2)
              if t not in [s for vv in groups["EPIN"] for _, s in gmsh.model.getBoundary([(3, vv)], oriented=False)]]
    hole_s = [t for d, t in gmsh.model.getEntitiesInBoundingBox(C.ECC_SLOT[1] - 0.1, -C.STOP_WIN_Y / 2 - .1, tz - .1,
                                                                 C.STOP_LUG_RO + .1, C.STOP_WIN_Y / 2 + .1, tz + 9.1, 2)]
    f.add("Distance", 2); f.setNumbers(2, "SurfacesList", slot_s + hole_s); f.setNumber(2, "Sampling", 40)
    f.add("Threshold", 3); f.setNumber(3, "InField", 2); f.setNumber(3, "SizeMin", lv["h_wall"])
    f.setNumber(3, "SizeMax", lv["h_glob"]); f.setNumber(3, "DistMin", 0.2); f.setNumber(3, "DistMax", 1.0)
    f.add("Min", 4); f.setNumbers(4, "FieldsList", [1, 5, 3])
    f.setAsBackgroundMesh(4)
    for k, v in (("Mesh.MeshSizeFromPoints", 0), ("Mesh.MeshSizeExtendFromBoundary", 0),
                 ("Mesh.MeshSizeFromCurvature", 16), ("Mesh.MeshSizeMax", lv["h_glob"]),
                 ("Mesh.MeshSizeMin", 0.5 * lv["h_loc"]), ("Mesh.ElementOrder", 2), ("Mesh.SecondOrderIncomplete", 0),
                 ("Mesh.Algorithm", 6), ("Mesh.Algorithm3D", 1), ("Mesh.Optimize", 1), ("Mesh.HighOrderOptimize", 2)):
        gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(3)

    ntag, xyz, _ = gmsh.model.mesh.getNodes()
    ntag = np.asarray(ntag, dtype=np.int64)
    pos = np.full(ntag.max() + 1, -1, dtype=np.int64); pos[ntag] = np.arange(ntag.size)
    X = np.asarray(xyz).reshape(-1, 3)
    els = {k: C.gmsh_tet10(gmsh, v) for k, v in groups.items()}
    band_tris = {}
    for j, zc in enumerate(C.MR84_ZC):
        za, zb_ = zc - C.MR84_W / 2, zc + C.MR84_W / 2
        lat = []
        for d, t in gmsh.model.getEntitiesInBoundingBox(e - 2.01, -2.01, za - .01, e + 2.01, 2.01, zb_ + .01, 2):
            x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, t)
            if abs(z0 - za) < .02 and abs(z1 - zb_) < .02 and z1 - z0 > 1.0:
                lat.append(t)
        assert lat, zc
        band_tris["R%d" % (j + 1)] = pos[C.gmsh_tri6(gmsh, lat)]
    bridge = []
    # the bore meets the slot's R2 end at x = 16 + sqrt(4 - 1.35^2) = 17.48 at its edge -> box from x 17.3
    for d, t in gmsh.model.getEntitiesInBoundingBox(C.ECC_SLOT[1] + 1.3, -C.SS_HOLE_R - .01, tz + C.STOP_Z - C.SS_HOLE_R - .01,
                                                     C.STOP_WIN_R0 + .01, C.SS_HOLE_R + .01, tz + C.STOP_Z + C.SS_HOLE_R + .01, 2):
        bridge.append(t)
    bridge_tris = pos[C.gmsh_tri6(gmsh, bridge)]
    pin_surf = [s for vv in groups["EPIN"] for _, s in gmsh.model.getBoundary([(3, vv)], oriented=False)]
    pin_tris = pos[C.gmsh_tri6(gmsh, pin_surf)]
    gmsh.finalize()
    t_mesh = time.time() - t0

    conn = {k: pos[c] for k, (eid, c) in els.items()}
    chk = {k: C.check_tet10(X, conn[k]) for k in els}
    for k in chk:
        chk[k].pop("vol_per_el")
        assert chk[k]["n_negative"] == 0, (k, chk[k])
    chk["EPIN"]["volume_exact"] = math.pi * C.EPIN_R ** 2 * (C.Z_EPIN_TOP - tz)
    chk["EPIN"]["volume_err_rel"] = chk["EPIN"]["volume"] / chk["EPIN"]["volume_exact"] - 1
    chk["EINS"]["mass_g"] = chk["EINS"]["volume"] * C.MAT["AL6061"]["rho"] * 1e6
    chk["EINS"]["mass_cad_g"] = 5.93          # cyclorotor_v21_3_mass_breakdown.csv TurntableInsert_6061 (2700 kg/m3)

    # ------------------------------------------------------------------ surfaces and sets
    nid = ntag
    eI, eP = els["EINS"][0], els["EPIN"][0]
    on = lambda p, cond: cond(p)
    wall_pairs = C.faces_on(conn["EINS"], X, eI, lambda p: np.all(
        (np.abs(np.abs(p[:, :, 1]) - C.EPIN_R) < 1e-6) & (p[:, :, 0] > C.ECC_SLOT[0] - 1e-6)
        & (p[:, :, 0] < C.ECC_SLOT[1] + 1e-6) & (p[:, :, 2] > tz - 1e-6) & (p[:, :, 2] < C.Z_BOSS_TOP + 1e-6), axis=1))
    cs = math.cos(math.radians(90 - TIE_DEG))

    def strip(p):
        r = np.hypot(p[:, :, 0] - e, p[:, :, 1])
        return np.all((np.abs(r - C.EPIN_R) < 1e-3) & (np.abs(p[:, :, 1]) / C.EPIN_R > math.cos(math.radians(TIE_DEG)))
                      & (p[:, :, 2] > tz - 1e-6) & (p[:, :, 2] < C.Z_BOSS_TOP + 1e-6), axis=1)
    strip_pairs = C.faces_on(conn["EPIN"], X, eP, strip)
    assert wall_pairs and strip_pairs
    rr = np.hypot(X[:, 0], X[:, 1])
    ins_nodes = np.zeros(len(X), bool); ins_nodes[np.unique(conn["EINS"])] = True
    n_seat = nid[ins_nodes & (np.abs(rr - C.TTB_RO) < 1e-4) & (X[:, 2] < tz + 1e-6) & (X[:, 2] > tz - C.TTB_W)]
    n_sh = nid[ins_nodes & (np.abs(X[:, 2] - tz) < 1e-6) & (rr > SHOULDER_R[0] - 1e-6) & (rr < SHOULDER_R[1] + 1e-6)]
    n_od = nid[ins_nodes & (np.abs(rr - C.INS_RO) < 1e-4) & (X[:, 2] > tz - 1e-6) & (X[:, 2] < tz + C.TT_T + 1e-6)
               & (np.abs(X[:, 1]) > C.INS_WEB / 2 + 1e-3)]
    nbc = np.unique(np.concatenate([n_seat, n_sh, n_od]))

    # ------------------------------------------------------------------ unit loads
    unit_cases = []
    for name, tris in band_tris.items():
        for d, lab in ((0, "X"), (1, "Y")):
            vec = np.zeros(3); vec[d] = 1.0
            F, area = C.traction_nodal(X, tris, lambda x: np.ones((len(x), 1)) * vec[None, :])
            F /= F[:, d].sum()
            used = np.nonzero(np.abs(F).sum(1) > 0)[0]
            zres = float((F[used, d] * X[used, 2]).sum())
            unit_cases.append((name + lab, "1 N along %s on the MR84ZZ seat of rod %s, resultant at z %.3f"
                               % ("+x (slot axis, outward)" if d == 0 else "+y (across the slot)", name[1], zres),
                               (used, F[used]), dict(z_resultant=zres, area=area)))
    pc = np.array([e + C.EPIN_R, 0.0, tz + C.STOP_Z])
    cen = X[pin_tris[:, :3]].mean(1)
    cup = pin_tris[np.linalg.norm(cen - pc, axis=1) < C.CUP_R]
    assert len(bridge_tris) and len(cup), (len(bridge_tris), len(cup))
    Fb, ab = C.traction_nodal(X, bridge_tris, lambda x: np.tile([1.0, 0, 0], (len(x), 1)))
    Fb /= Fb[:, 0].sum()
    Fc, ac = C.traction_nodal(X, cup, lambda x: np.tile([-1.0, 0, 0], (len(x), 1)))
    Fc /= -Fc[:, 0].sum()
    Fsp = Fb + Fc
    assert np.all(np.isfinite(Fsp)) and abs(Fsp.sum(0)).max() < 1e-9, Fsp.sum(0)
    used = np.nonzero(np.abs(Fsp).sum(1) > 0)[0]
    unit_cases.append(("SP", "set-screw pair: +1 N +x on the M3 bore of the bridge (x 18-20.4, %.2f mm2) and -1 N -x on"
                       " the pin at the cup point (z %.1f, %.2f mm2)" % (ab, pc[2], ac), (used, Fsp[used]),
                       dict(sum_F=Fsp.sum(0).tolist(), area_bridge=ab, area_cup=ac)))
    secs = {}
    cenP = X[conn["EPIN"][:, :4]].mean(1)
    above = cenP[:, 2] > C.Z_BOSS_TOP
    secs["SEP430"] = C.faces_on(conn["EPIN"][above], X, eP[above],
                                lambda p: np.all(np.abs(p[:, :, 2] - C.Z_BOSS_TOP) < 1e-6, axis=1))
    rng = np.random.default_rng(2)
    cenI = X[conn["EINS"][:, :4]].mean(1)
    near = np.nonzero((np.abs(cenI[:, 0] - e) < 3) & (np.abs(cenI[:, 1]) < 4.5))[0]
    chk_e = list(eI[rng.choice(near, 20, replace=False)]) + list(eP[rng.choice(np.nonzero(cenP[:, 2] < -42)[0], 10,
                                                                               replace=False)])

    job = "insert_%s_%s" % (pos_key, level)
    L = ["*HEADING", "%s: 6061 turntable insert + dia-4 eccentric pin at e = %.1f, unit load cases. build_insert.py,"
         " CAD v21.3 / sheet 06. Units mm N MPa t/mm3 s" % (job, e), "*NODE"]
    L += ["%d,%.7f,%.7f,%.7f" % (i, *p) for i, p in zip(nid, X)]
    for k, (eid, c) in els.items():
        L.append("*ELEMENT,TYPE=C3D10,ELSET=%s" % k)
        L += ["%d,%s" % (ei, ",".join(map(str, ci))) for ei, ci in zip(eid, c)]
    L += [C.nset("NSEAT", n_seat), C.nset("NSHOULDER", n_sh), C.nset("NDISC", n_od), C.nset("NBC", nbc),
          C.elset("ECHK", chk_e), C.face_surface("SWALL", wall_pairs), C.face_surface("SPINSTRIP", strip_pairs),
          C.face_surface("SEP430", secs["SEP430"])]
    m = C.MAT
    L += ["*MATERIAL,NAME=AL6061", "*ELASTIC", "%g,%g" % (m["AL6061"]["E"], m["AL6061"]["nu"]),
          "*DENSITY", "%g" % m["AL6061"]["rho"],
          "*MATERIAL,NAME=STEEL", "*ELASTIC", "%g,%g" % (m["STEEL"]["E"], m["STEEL"]["nu"]),
          "*DENSITY", "%g" % m["STEEL"]["rho"],
          "*SOLID SECTION,ELSET=EINS,MATERIAL=AL6061", "*SOLID SECTION,ELSET=EPIN,MATERIAL=STEEL",
          "*TIE,NAME=TPIN,POSITION TOLERANCE=%g,ADJUST=NO" % TIE_TOL, "SPINSTRIP,SWALL",
          "*TRANSFORM,NSET=NBC,TYPE=C", "0.,0.,0.,0.,0.,1.",
          "*BOUNDARY", "NSEAT,1,1", "NSHOULDER,3,3", "NDISC,2,2"]
    for name, desc, (used, F), info in unit_cases:
        L += ["** ---- unit case %s: %s" % (name, desc), "*STEP", "*STATIC", "*CLOAD,OP=NEW"]
        L += C.cload_lines(nid[used], F)
        L += ["*NODE FILE", "U"]
        if level != "L3":
            L += ["*EL FILE", "S"]
        L += ["*NODE PRINT,NSET=NBC,TOTALS=ONLY,GLOBAL=YES", "RF", "*EL PRINT,ELSET=ECHK", "S",
              "*SECTION PRINT,SURFACE=SEP430,NAME=SEP430", "SOF,SOM", "*END STEP"]
    C.DECKS.mkdir(parents=True, exist_ok=True)
    (C.DECKS / (job + ".inp")).write_text("\n".join(L) + "\n")
    meta = dict(job=job, e_set=e, level=level, sizes=lv, n_nodes=int(len(nid)),
                n_elem={k: int(len(v[0])) for k, v in els.items()}, mesh_s=round(t_mesh, 1), checks=chk,
                n_tie_slave_faces=len(strip_pairs), n_wall_faces=len(wall_pairs),
                n_bc=dict(seat=int(len(n_seat)), shoulder=int(len(n_sh)), disc_od=int(len(n_od))),
                unit_cases=[dict(name=n, desc=d, info=i) for n, d, p, i in unit_cases],
                echk=[int(x) for x in chk_e], frame="module: turntable axis x=y=0, slot along +x, z = CAD z",
                assumptions=["pin tied to both slot walls over +/-%g deg strips (bearing + clamp as positional "
                             "restraint)" % TIE_DEG, "6800 outer-ring land r %.1f-%.1f" % SHOULDER_R,
                             "gear torque reacted tangentially on the disc OD R11 (PA-CF pocket)",
                             "threads not modelled (M3 bore smooth R1.35)"])
    C.write_json(C.DECKS / (job + ".json"), meta)
    C.MESHES.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(C.MESHES / (job + ".npz"), nid=nid, X=X, **{"e_" + k: v[0] for k, v in els.items()},
                        **{"c_" + k: v[1] for k, v in els.items()})
    return meta


if __name__ == "__main__":
    key = sys.argv[1]
    for lev in sys.argv[2:]:
        mt = build(key, lev)
        print(mt["job"], "nodes", mt["n_nodes"], "elements", mt["n_elem"], "mesh %.1f s" % mt["mesh_s"],
              "tie faces", mt["n_tie_slave_faces"], "wall faces", mt["n_wall_faces"], "bc", mt["n_bc"])
        for k, v in mt["checks"].items():
            print("   %-5s V %.3f  min detJ %.3e  mid-node offset %.3f %s" % (
                k, v["volume"], v["min_detJ"], v["max_midnode_offset_rel"],
                ("mass %.3f g (CAD %.2f g)" % (v["mass_g"], v["mass_cad_g"])) if "mass_g" in v else
                ("exact %.3f" % v["volume_exact"])))
        for u in mt["unit_cases"]:
            print("   %-4s %s" % (u["name"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in u["info"].items()}))
