"""Crank with empty cross-pin holes, the pin load applied as a one-sided cosine bearing pressure (29 Nov 2026).
Fatigue of the 7075 crank wall at the Ø1.5 cross-pin hole once the crank-spar bond has let go (CAD v21.3 items 17 / 17b).

  python build_crank_bear.py L1 [--crank-w 12] [--step 15]

Why this model: in the key model (build_crank_xpin.py key) the pin is bonded in its holes, so part of its load enters
the wall through the far side of the hole and the local hole stresses are not usable; the pin-in-contact model (keyc)
did not engage the pin. Here the load path at the hole is prescribed, as in a classical lug analysis:
- the crank (as drawn, CRANK_W wide, R = CRANK_W / 2 ends) and its bonded Ø4 crank pin, with the two Ø1.5 holes empty;
- at each instant the pin carries the whole joint couple (bound A of xpin_statics.py): the two wall forces are sized
  so that, with their actual lever arms, they carry Tz and Mx exactly; the bore carries the net forces;
- each wall force acts on its hole as a one-sided cosine pressure p0 cos(phi - phiF), |phi - phiF| <= 90 deg, normal to
  the hole surface (the close-fitting-pin distribution); its resultant equals the force;
- the bore is a frictionless radial support (cylindrical *TRANSFORM, radial dof fixed; the hole rims excluded); one bore
  node at the far end of the ring holds the tangential and axial directions (statically determinate: its reactions
  are printed and should be close to zero);
- both cases of build_crank_xpin.CASES_KEY, blade 4, swept over the revolution (every --step degrees plus the largest
  and smallest pin load), one linear load step per instant.
Read-out: xpin_fatigue.py (critical-plane Goodman of the crank wall around the hole).
"""
from __future__ import annotations

import argparse
import math
import time

import numpy as np

import build_crank as BC
import build_crank_xpin as BX
import common as C
import post_ccx as P
import xpin_statics as XS

XPIN_R = BX.XPIN_R
Z0 = BX.Z0
BLADE = BX.BLADE


def bearing_unit(X, tris, phiF):
    """Nodal forces of a one-sided cosine pressure on a hole surface (tri6 positions), scaled to a 1 N resultant
    along (cos phiF, 0, sin phiF). Returns (F (nnode, 3), resultant, moment about (0, 0, Z0))."""
    def t_of_x(x):
        phi = np.arctan2(x[:, 2] - Z0, x[:, 0])
        c = np.cos(phi - phiF)
        c = np.where(c > 0.0, c, 0.0)
        return c[:, None] * np.stack([np.cos(phi), np.zeros_like(phi), np.sin(phi)], 1)
    F, _ = C.traction_nodal(X, tris, t_of_x)
    e = np.array([math.cos(phiF), 0.0, math.sin(phiF)])
    F /= F.sum(0) @ e
    r = X - np.array([0.0, 0.0, Z0])
    return F, F.sum(0), np.cross(r, F).sum(0)


def build(level, crank_w=C.CRANK_W, step_deg=15):
    import gmsh
    lv = BX.LEVELS[level]
    W = float(crank_w)
    t0 = time.time()
    zb, zt = C.Z_CRANK_BOT, C.Z_CRANK_TOP
    tc = zt - zb
    xp = C.CRANK_L
    zpb = C.Z_PIN_BOT["v213"]
    B = BC.bands("v213")
    zbb = zb
    zsec = [zbb, zbb + C.CHAMFER] + ([zbb - 1.5] if zbb - 1.5 > max(b[1] for b in B.values()) + 1e-6 else [])
    zl = sorted(set([zpb, zt] + zsec + [v for b in B.values() for v in b[:2]]))
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    occ = gmsh.model.occ
    box = occ.addBox(0, -W / 2, zb, xp, W, tc)
    c1 = occ.addCylinder(0, 0, zb, 0, 0, tc, W / 2)
    c2 = occ.addCylinder(xp, 0, zb, 0, 0, tc, W / 2)
    crank, _ = occ.fuse([(3, box)], [(3, c1), (3, c2)])
    sb = occ.addCylinder(0, 0, zb - 1, 0, 0, tc + 2, C.SPAR_BORE_R)
    pb = occ.addCylinder(xp, 0, zbb - 1, 0, 0, (zt - zbb) + 2, C.PIN_R)
    ch = occ.addCone(xp, 0, zbb - 0.2, 0, 0, C.CHAMFER + 0.2, C.PIN_R + C.CHAMFER + 0.2, C.PIN_R)
    xh = occ.addCylinder(0, -W / 2 - 1.0, Z0, 0, W + 2.0, 0, XPIN_R)      # the two cross-pin holes, empty
    crank, _ = occ.cut(crank, [(3, sb), (3, pb), (3, ch), (3, xh)])
    pins = [(3, occ.addCylinder(xp, 0, a, 0, 0, b - a, C.PIN_R)) for a, b in zip(zl[:-1], zl[1:]) if a >= zpb - 1e-9]
    occ.fragment(crank + pins, [])
    occ.synchronize()

    groups = {"ECRANK": [], "EPIN": []}
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        if x1 - x0 < 2 * C.PIN_R + 0.1 and x0 > xp - C.PIN_R - 0.1:
            groups["EPIN"].append(t)
        else:
            groups["ECRANK"].append(t)
    assert len(groups["ECRANK"]) == 1, groups
    vol_occ = {k: float(sum(occ.getMass(3, t) for t in v)) for k, v in groups.items()}
    for k, v in groups.items():
        gmsh.model.addPhysicalGroup(3, v, name=k)

    def curves_circle(xc_, r, z, tol=0.02):
        out = []
        for d, t in gmsh.model.getEntitiesInBoundingBox(xc_ - r - tol, -r - tol, z - tol, xc_ + r + tol, r + tol, z + tol, 1):
            x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(1, t)
            if abs(z0 - z) < tol and abs(z1 - z) < tol and abs((x1 - x0) / 2 - r) < 0.05 and abs((x1 + x0) / 2 - xc_) < 0.05:
                out.append(t)
        return out
    notch = (curves_circle(xp, C.PIN_R, zbb + C.CHAMFER) + curves_circle(xp, C.PIN_R + C.CHAMFER, zbb)
             + curves_circle(xp, C.PIN_R, zt))
    ring = curves_circle(0.0, C.SPAR_BORE_R, zb) + curves_circle(0.0, C.SPAR_BORE_R, zt)
    bore_s = [t for d, t in gmsh.model.getEntitiesInBoundingBox(xp - C.PIN_R - .01, -C.PIN_R - .01, zbb + C.CHAMFER - .01,
                                                                 xp + C.PIN_R + .01, C.PIN_R + .01, zt + .01, 2)]
    hole_s = []
    for d, s in gmsh.model.getBoundary([(3, groups["ECRANK"][0])], oriented=False):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, abs(s))
        if (x1 - x0 < 2 * XPIN_R + 0.05 and z1 - z0 < 2 * XPIN_R + 0.05 and abs(0.5 * (z0 + z1) - Z0) < 0.05
                and abs(0.5 * (x0 + x1)) < 0.05 and y1 - y0 > 0.3):
            hole_s.append(abs(s))
    assert len(hole_s) >= 2, hole_s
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
    f.add("Distance", 8); f.setNumbers(8, "SurfacesList", hole_s); f.setNumber(8, "Sampling", 60)
    f.add("Threshold", 9); f.setNumber(9, "InField", 8); f.setNumber(9, "SizeMin", lv["h_x"])
    f.setNumber(9, "SizeMax", lv["h_glob"]); f.setNumber(9, "DistMin", 0.15); f.setNumber(9, "DistMax", 1.5)
    f.add("Min", 10); f.setNumbers(10, "FieldsList", [2, 4, 6, 9])
    f.setAsBackgroundMesh(10)
    for k, v in (("Mesh.MeshSizeFromPoints", 0), ("Mesh.MeshSizeExtendFromBoundary", 0),
                 ("Mesh.MeshSizeFromCurvature", 16), ("Mesh.MeshSizeMax", lv["h_glob"]),
                 ("Mesh.MeshSizeMin", 0.5 * min(lv["h_loc"], lv["h_x"])), ("Mesh.ElementOrder", 2),
                 ("Mesh.SecondOrderIncomplete", 0), ("Mesh.Algorithm", 6), ("Mesh.Algorithm3D", 1),
                 ("Mesh.Optimize", 1), ("Mesh.HighOrderOptimize", 2)):
        gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(3)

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
            if z1 - z0 > 0.5 and abs(z0 - za) < .02 and abs(z1 - zb_) < .02:
                lat.append(t)
        assert lat, name
        band_tris[name] = pos[C.gmsh_tri6(gmsh, lat)]
    hole_tris = pos[C.gmsh_tri6(gmsh, hole_s)]
    gmsh.finalize()
    t_mesh = time.time() - t0
    nid = ntag.copy()
    allconn = {k: pos[c] for k, (e, c) in els.items()}
    els = {k: (e, nid[allconn[k]]) for k, (e, c) in els.items()}
    chk = {k: C.check_tet10(X, allconn[k]) for k in els}
    for k in chk:
        chk[k]["volume_occ"] = vol_occ[k]
        chk[k]["volume_err_rel"] = chk[k]["volume"] / vol_occ[k] - 1
        chk[k].pop("vol_per_el")
        assert chk[k]["n_negative"] == 0, (k, chk[k])

    # hole surfaces per wall; bore support nodes (hole rims excluded); the determinate hold
    hc = X[hole_tris[:, :3]].mean(1)
    tris_w = {"P": hole_tris[hc[:, 1] > 0], "M": hole_tris[hc[:, 1] < 0]}
    nc = np.unique(allconn["ECRANK"])
    rb = np.hypot(X[nc, 0], X[nc, 1])
    rh = np.hypot(X[nc, 0], X[nc, 2] - Z0)
    nbore = nc[(np.abs(rb - C.SPAR_BORE_R) < 1e-4) & (X[nc, 2] > zb - 1e-6) & (X[nc, 2] < zt + 1e-6) & (rh > XPIN_R + 0.05)]
    hold = int(nbore[np.linalg.norm(X[nbore] - np.array([-C.SPAR_BORE_R, 0.0, Z0]), axis=1).argmin()])

    # unit load cases of the crank (as build_crank_xpin.py)
    unit = {}
    for name, (za, zb_, zc) in B.items():
        for d, lab in ((0, "X"), (1, "Y")):
            vec = np.zeros(3); vec[d] = 1.0
            F, area = C.traction_nodal(X, band_tris[name], lambda x: np.ones(len(x))[:, None] * vec[None, :])
            F /= F[:, d].sum()
            unit[name + lab] = F
    Fal = np.zeros((X.shape[0], 3))
    for k, mat in (("ECRANK", "AL7075"), ("EPIN", "STEEL")):
        rho = C.MAT[mat]["rho"]
        Fal += C.body_force_nodal(X, allconn[k], lambda x, rho=rho: rho * C.UNIT_ALPHA * np.stack([x[:, 1], -x[:, 0], 0 * x[:, 0]], 1))
    unit["AL"] = Fal

    # joint statics: the 10 mm crank of xpin_statics.mass_props(), or, for another width, the crank's own mass, centroid
    # and inertia about the spar axis from this mesh (the crank pin is unchanged)
    mp = XS.mass_props()
    own = abs(W - C.CRANK_W) > 1e-9
    if own:
        xe = X[allconn["ECRANK"]]
        N_GP = np.array([C.tet10_N(*p) for p in C.GP4])
        xg = np.einsum("gn,enk->egk", N_GP, xe)
        dv = np.linalg.det(np.einsum("enk,gnj->egkj", xe, C.DN_GP4)) / 24.0
        mp = dict(mp, m_c=float(dv.sum() * C.MAT["AL7075"]["rho"]), xc=float((xg[..., 0] * dv).sum() / dv.sum()),
                  Iz=float(-(X[:, 0] * Fal[:, 1] - X[:, 1] * Fal[:, 0]).sum() / C.UNIT_ALPHA), source="this mesh (crank)")

    job = "crank_v213%s_bear_%s" % ("" if not own else "w%gm" % W, level)
    L = ["*HEADING", "%s: 7075 crank %g x 4.5 + dia-4 steel crank pin, empty dia-1.5 cross-pin holes, pin load as a "
         "one-sided cosine bearing pressure (bound A), frictionless radial bore support. build_crank_bear.py. "
         "Units mm N MPa t/mm3 s" % (job, W), "*NODE"]
    L += ["%d,%.7f,%.7f,%.7f" % (i, *p) for i, p in zip(nid, X)]
    for k, (e, c) in els.items():
        L.append("*ELEMENT,TYPE=C3D10,ELSET=%s" % k)
        L += ["%d,%s" % (ei, ",".join(map(str, ci))) for ei, ci in zip(e, c)]
    L.append("*ELSET,ELSET=ECP\nECRANK,EPIN")
    L.append(C.nset("NBORE", nid[nbore]))
    L.append(C.nset("NHOLD", [nid[hold]]))
    m = C.MAT
    L += ["*MATERIAL,NAME=AL7075", "*ELASTIC", "%g,%g" % (m["AL7075"]["E"], m["AL7075"]["nu"]),
          "*DENSITY", "%g" % m["AL7075"]["rho"],
          "*MATERIAL,NAME=STEEL", "*ELASTIC", "%g,%g" % (m["STEEL"]["E"], m["STEEL"]["nu"]),
          "*DENSITY", "%g" % m["STEEL"]["rho"],
          "*SOLID SECTION,ELSET=ECRANK,MATERIAL=AL7075",
          "*SOLID SECTION,ELSET=EPIN,MATERIAL=STEEL",
          "*TRANSFORM,NSET=NBORE,TYPE=C", "0.,0.,0.,0.,0.,1.",
          "*BOUNDARY", "NBORE,1,1", "NHOLD,2,3"]
    steps = []
    for ins in BX.instants_sweep(step_deg, mp):
        az, co = P.crank_coeffs(ins["case"], BLADE)
        i = ins["i"]
        F = np.zeros((X.shape[0], 3))
        for n in ("B%dX" % BLADE, "B%dY" % BLADE, "AL"):
            F += co[n][i] * unit[n]
        # pin wall forces: P along phiP, M opposite; magnitudes so that their moment = -(Mx, -, Tz) of the joint
        phiP = math.atan2(-ins["Mx"], ins["Tz"])
        DP, RP, mP = bearing_unit(X, tris_w["P"], phiP)
        DM, RM, mM = bearing_unit(X, tris_w["M"], phiP + math.pi)
        # the two wall forces form a couple, so the moments fix only their sum: equal and opposite forces (no net
        # force through the pin; the bore carries the net forces), sized by least squares on (Mx, Tz)
        msum = np.array([mP[0] + mM[0], mP[2] + mM[2]])
        s = float(msum @ np.array([-ins["Mx"], -ins["Tz"]]) / (msum @ msum))
        assert s >= 0.0, (ins["label"] if "label" in ins else ins["az"], s)
        sP = sM = s
        F += sP * DP + sM * DM
        used = np.nonzero(np.abs(F).sum(1) > 0)[0]
        gx, gy = co["GX"][i] * C.UNIT_ACC, co["GY"][i] * C.UNIT_ACC
        ga = math.hypot(gx, gy)
        w2 = co["CF"][i] * C.UNIT_W2
        label = "%s %s az %.1f" % (ins["case"], ins["tag"], ins["az"])
        L += ["** ---- %s: Tz %.0f Nmm, Mx %.0f Nmm (statics); pin wall forces %.1f N (P) / %.1f N (M), direction %.1f deg"
              % (label, ins["Tz"], ins["Mx"], sP, sM, math.degrees(phiP)),
              "*STEP", "*STATIC", "*CLOAD,OP=NEW"] + C.cload_lines(nid[used], F[used])
        L += ["*DLOAD,OP=NEW", "ECP,GRAV,%.9e,%.9f,%.9f,0." % (ga, gx / ga, gy / ga),
              "ECP,CENTRIF,%.9e,0.,0.,0.,0.,0.,1." % w2]
        L += ["*NODE FILE", "U", "*EL FILE", "S",
              "*NODE PRINT,NSET=NHOLD", "RF", "*NODE PRINT,NSET=NBORE,TOTALS=ONLY", "RF", "*END STEP"]
        steps.append(dict(ins, label=label, pin_force_P=float(sP), pin_force_M=float(sM), pin_dir_deg=math.degrees(phiP),
                          resultant_P=(sP * RP).tolist(), resultant_M=(sM * RM).tolist(),
                          coeffs={k: float(v[i]) for k, v in co.items()}))
    C.DECKS.mkdir(parents=True, exist_ok=True)
    (C.DECKS / (job + ".inp")).write_text("\n".join(L) + "\n")
    meta = dict(job=job, model="bear", variant="v213", level=level, crank_w=W, sizes=lv, n_nodes=int(len(nid)),
                n_elem={k: int(len(e)) for k, (e, c) in els.items()}, mesh_s=round(t_mesh, 1), checks=chk,
                n_bore=int(len(nbore)), hold_node=int(nid[hold]), hole_faces={k: int(len(v)) for k, v in tris_w.items()},
                mass_props={k: v for k, v in mp.items() if not isinstance(v, (list, dict))},
                steps=steps, frame="crank local: spar axis at x=y=0, crank along +x, z = CAD z")
    C.write_json(C.DECKS / (job + ".json"), meta)
    C.MESHES.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(C.MESHES / (job + ".npz"), nid=nid, X=X, **{"e_" + k: e for k, (e, c) in els.items()},
                        **{"c_" + k: c for k, (e, c) in els.items()})
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("level", nargs="+")
    ap.add_argument("--crank-w", type=float, default=C.CRANK_W)
    ap.add_argument("--step", type=int, default=15)
    a = ap.parse_args()
    for lev in a.level:
        mt = build(lev, a.crank_w, a.step)
        print(mt["job"], "nodes", mt["n_nodes"], "elements", mt["n_elem"], "mesh %.1f s" % mt["mesh_s"],
              "bore nodes", mt["n_bore"], "hole faces", mt["hole_faces"], "steps", len(mt["steps"]))
        for k, v in mt["checks"].items():
            print("   %-6s V %.4f (OCC %.4f, %+.2e)  min detJ %.3e" % (k, v["volume"], v["volume_occ"], v["volume_err_rel"], v["min_detJ"]))
        for s in mt["steps"][:3] + mt["steps"][-2:]:
            print("   step %-44s Tz %6.0f Mx %6.0f  wall forces P %6.1f M %6.1f N  dir %6.1f  res P %s" % (
                s["label"], s["Tz"], s["Mx"], s["pin_force_P"], s["pin_force_M"], s["pin_dir_deg"],
                ["%.1f" % v for v in s["resultant_P"]]))
