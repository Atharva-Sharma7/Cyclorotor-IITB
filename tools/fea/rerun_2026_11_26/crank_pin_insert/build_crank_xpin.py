"""Crank + crank pin + spar stub WITH the dia-1.5 crank-spar cross-pin (CAD v21.3 checklist item 17, 28 Nov 2026).

  python build_crank_xpin.py bonded L1 [L2]   model (a): every interface bonded (shared nodes) and the unit load cases
                                              of build_crank.py, so the load history is superposed as before: shows
                                              how much of the joint load the pin takes while the bond is intact
  python build_crank_xpin.py key L1 [L2]      model (b), the pass/fail model: the crank-spar bond is NOT credited. The
                                              bore is frictionless contact (crank and spar get separate nodes there),
                                              the cross-pin is tied in its holes, and each governing instant of the
                                              design and bound cases (blade 4, xpin_statics.py) is one direct load step
                                              (contact is nonlinear, so the unit cases cannot be superposed)
  python build_crank_xpin.py keyc L1          model (b) with the cross-pin in CONTACT in its holes too (29 Nov 2026):
                                              the bond is not credited and the pin is no longer tied, so it bears on
                                              one side of each hole as a real pin does. For the fatigue read-out of
                                              the key mode (xpin_fatigue.py): each case is swept over the revolution
                                              (every 30 deg, plus its largest and smallest pin load), one load step
                                              per instant. Contact is frictionless; weak springs (K_SPRING, together
                                              under 1 N against ~300 N) hold the pin to the crank wall and the crank
                                              to the spar in x, y, z, so neither drifts when contacts open.

Geometry: build_crank.py variant v213 (crank as drawn, crank pin bonded in its bore), plus
  - the cross-pin, hardened steel dowel ISO 8734 dia 1.5 x 10 (m6), along y (square to the crank arm, which is +x),
    axis at x = 0, z = -17.25, the crank mid-thickness (lsp C211_XPIN_R 0.75, C211_XPIN_L 10.0, c211:hcyl at
    zc + CRANK_T / 2). Its ends are trimmed to the crank outline: flush with the flat side faces; on the R5 end the
    outline lies up to 0.06 mm lower, where the CAD pin stands proud by that much;
  - holes line-on-line in the crank ring (wall 0.95 mm) and both spar walls (0.85 mm in the model, because the
    0.05 mm bond line is modelled as spar as in build_crank.py; 0.8 mm real).
The spar runs 3 mm past the crank's lower face (CAD v21.3 item 17b, 29 Nov 2026: lsp C211_SPAR_EXT 3.0, ring from
zc - 3), so it starts at z -22.5 and the pin centre is 5.25 mm from the spar end (2.25 mm before item 17b).
Section surfaces (post_xpin.py): SXPP / SXPM are the pin cross-sections on the bore surface r = 4.05 (its two shear
planes, y > 0 / y < 0), taken on the ring-side pin elements; SXQP / SXQM are the cross-sections on the spar inner
surface r = 3.2, where the pin enters the spar's hollow. The spar wall's bearing load is the difference.
The mesh is refined to h_x around the cross-pin; the crank-pin notch keeps a moderate size (not read here).
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np

import build_crank as BC
import common as C
import post_ccx as P
import xpin_statics as XS

XPIN_R = 0.75
XPIN_L = 10.0
Z0 = 0.5 * (C.Z_CRANK_BOT + C.Z_CRANK_TOP)          # -17.25
SPAR_EXT = 3.0                                      # CAD v21.3 item 17b: spar past the crank's lower face
Z_SPAR_BOT = C.Z_CRANK_BOT - SPAR_EXT               # -22.5
LEVELS = {
    "L1": dict(h_glob=1.00, h_loc=0.40, h_bore=0.40, h_ring=0.36, d_notch=2.0, h_x=0.20),
    "L2": dict(h_glob=0.80, h_loc=0.30, h_bore=0.30, h_ring=0.26, d_notch=1.6, h_x=0.12),
}
BLADE = 4                                      # longest lever: the largest pin load in every case (xpin_statics.json)
CASES_KEY = (P.DESIGN, "SF16_e14.4_n2505_mu0.09_a0")   # design case; the case with the largest pin load (bound)
K_CONTACT = 1.0e6                              # N/mm^3 penalty slope: 5e-5 mm overclosure at 50 MPa
K_SPRING = 10.0                                # N/mm, keyc: pin-to-wall springs against axial slide and spin
SWEEP_DEG = 30                                 # keyc: azimuth spacing of the revolution sweep


def instants():
    """Governing instants for model (b): per case, the largest pin load of bound A and of bound B (with Fx / 2), the
    largest |Mx| and |Tz|; instants within 3 deg of one already taken are dropped."""
    mp = XS.mass_props()
    out = []
    for case in CASES_KEY:
        az, J = XS.joint_loads(case, BLADE, mp)
        vt, va = np.abs(J["Tz"]) / (2 * XS.R_SHEAR), np.abs(J["Mx"]) / (2 * XS.R_SHEAR)
        picks = (("Vmax", int(np.hypot(vt, va).argmax())), ("VBmax", int(np.hypot(vt + 0.5 * np.abs(J["Fx"]), va).argmax())),
                 ("Mxmax", int(np.abs(J["Mx"]).argmax())), ("Tzmax", int(np.abs(J["Tz"]).argmax())))
        seen = []
        for tag, i in picks:
            if any(abs((az[i] - az[j] + 180.0) % 360.0 - 180.0) < 3.0 for j in seen):
                continue
            seen.append(i)
            out.append(dict(case=case, tag=tag, i=i, az=float(az[i]),
                            **{k: float(v[i]) for k, v in J.items()},
                            VA=float(math.hypot(vt[i], va[i]))))
    return out


def instants_sweep(step_deg=SWEEP_DEG, mp=None):
    """keyc: per case, every step_deg of the revolution plus the largest and smallest bound-A pin load (instants
    within 3 deg of one already taken are dropped), in azimuth order so that each step starts near the last.
    mp: crank and pin mass properties for the joint statics (default xpin_statics.mass_props(), the 10 mm crank)."""
    mp = XS.mass_props() if mp is None else mp
    out = []
    for case in CASES_KEY:
        az, J = XS.joint_loads(case, BLADE, mp)
        az = np.asarray(az)
        V = np.hypot(np.abs(J["Tz"]), np.abs(J["Mx"])) / (2 * XS.R_SHEAR)
        picks = [(int(np.abs((az - a + 180.0) % 360.0 - 180.0).argmin()), "az%03d" % a) for a in range(0, 360, step_deg)]
        for tag, i in (("Vmax", int(V.argmax())), ("Vmin", int(V.argmin()))):
            near = [k for k, (j, t) in enumerate(picks) if abs((az[i] - az[j] + 180.0) % 360.0 - 180.0) < 3.0]
            if near:
                picks[near[0]] = (i, tag)                        # the exact extreme replaces the grid point
            else:
                picks.append((i, tag))
        for i, tag in sorted(picks, key=lambda p: az[p[0]]):
            out.append(dict(case=case, tag=tag, i=i, az=float(az[i]),
                            **{k: float(v[i]) for k, v in J.items()}, VA=float(V[i])))
    return out


def build(model, level):
    import gmsh
    assert model in ("bonded", "key", "keyc")
    lv = LEVELS[level]
    t0 = time.time()
    zb, zt = C.Z_CRANK_BOT, C.Z_CRANK_TOP
    tc = zt - zb
    xp = C.CRANK_L
    zpb = C.Z_PIN_BOT["v213"]
    B = BC.bands("v213")
    zbb, zbond = zb, zt
    zsec = [zbb, zbb + C.CHAMFER] + ([zbb - 1.5] if zbb - 1.5 > max(b[1] for b in B.values()) + 1e-6 else [])
    zl = sorted(set([zpb, zt] + zsec + [v for b in B.values() for v in b[:2]]))
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    occ = gmsh.model.occ
    box = occ.addBox(0, -C.CRANK_W / 2, zb, xp, C.CRANK_W, tc)
    c1 = occ.addCylinder(0, 0, zb, 0, 0, tc, C.CRANK_W / 2)
    c2 = occ.addCylinder(xp, 0, zb, 0, 0, tc, C.CRANK_W / 2)
    crank, _ = occ.fuse([(3, box)], [(3, c1), (3, c2)])
    env = occ.copy(crank)                                   # crank outline (bore not yet cut)
    xc = occ.addCylinder(0, -XPIN_L / 2 - 1.0, Z0, 0, XPIN_L + 2.0, 0, XPIN_R)
    xpin, _ = occ.intersect([(3, xc)], env)                 # cross-pin trimmed to the outline
    sb = occ.addCylinder(0, 0, zb - 1, 0, 0, (zbond - zb) + 2, C.SPAR_BORE_R)
    pb = occ.addCylinder(xp, 0, zbb - 1, 0, 0, (zt - zbb) + 2, C.PIN_R)
    ch = occ.addCone(xp, 0, zbb - 0.2, 0, 0, C.CHAMFER + 0.2, C.PIN_R + C.CHAMFER + 0.2, C.PIN_R)
    crank, _ = occ.cut(crank, [(3, sb), (3, pb), (3, ch)])
    pins = [(3, occ.addCylinder(xp, 0, a, 0, 0, b - a, C.PIN_R)) for a, b in zip(zl[:-1], zl[1:]) if a >= zpb - 1e-9]
    so = occ.addCylinder(0, 0, Z_SPAR_BOT, 0, 0, C.Z_SPAR_END - Z_SPAR_BOT, C.SPAR_BORE_R)
    si = occ.addCylinder(0, 0, Z_SPAR_BOT - 1, 0, 0, C.Z_SPAR_END - Z_SPAR_BOT + 2, C.SPAR_RI)
    spar, _ = occ.cut([(3, so)], [(3, si)])
    # the fragment splits the cross-pin where it overlaps the crank ring and the spar walls: the overlaps become
    # the pin's ring and wall pieces (the holes, line-on-line), the rest is the piece across the spar's hollow
    occ.fragment(crank + pins + spar + xpin, [])
    occ.synchronize()

    groups = {"ECRANK": [], "EPIN": [], "ESPAR": [], "EXPIN": []}
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        if x1 - x0 < 2 * C.PIN_R + 0.1 and x0 > xp - C.PIN_R - 0.1:
            groups["EPIN"].append(t)
        elif x1 - x0 < 2 * XPIN_R + 0.1 and z1 - z0 < 2 * XPIN_R + 0.1 and abs(0.5 * (z0 + z1) - Z0) < 0.05:
            groups["EXPIN"].append(t)
        elif x1 < C.SPAR_BORE_R + 0.1 and z1 > zt + 1:
            groups["ESPAR"].append(t)
        else:
            groups["ECRANK"].append(t)
    assert len(groups["ECRANK"]) == 1 and len(groups["ESPAR"]) == 1 and len(groups["EXPIN"]) == 5, groups
    vol_occ = {k: float(sum(occ.getMass(3, t) for t in v)) for k, v in groups.items()}
    for k, v in groups.items():
        gmsh.model.addPhysicalGroup(3, v, name=k)

    # ------------------------------------------------------------------ mesh size fields
    def curves_circle(xc_, r, z, tol=0.02):
        out = []
        for d, t in gmsh.model.getEntitiesInBoundingBox(xc_ - r - tol, -r - tol, z - tol, xc_ + r + tol, r + tol, z + tol, 1):
            x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(1, t)
            if abs(z0 - z) < tol and abs(z1 - z) < tol and abs((x1 - x0) / 2 - r) < 0.05 and abs((x1 + x0) / 2 - xc_) < 0.05:
                out.append(t)
        return out
    notch = (curves_circle(xp, C.PIN_R, zbb + C.CHAMFER) + curves_circle(xp, C.PIN_R + C.CHAMFER, zbb)
             + curves_circle(xp, C.PIN_R, zt))
    assert len(notch) >= 3, notch
    ring = curves_circle(0.0, C.SPAR_BORE_R, zb) + curves_circle(0.0, C.SPAR_BORE_R, zbond)
    assert len(ring) >= 2, ring
    bore_s = [t for d, t in gmsh.model.getEntitiesInBoundingBox(xp - C.PIN_R - .01, -C.PIN_R - .01, zbb + C.CHAMFER - .01,
                                                                 xp + C.PIN_R + .01, C.PIN_R + .01, zt + .01, 2)]
    xsurf = sorted({s for t in groups["EXPIN"] for d, s in gmsh.model.getBoundary([(3, t)], oriented=False)})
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
    f.add("Distance", 8); f.setNumbers(8, "SurfacesList", xsurf); f.setNumber(8, "Sampling", 60)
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
            if z1 - z0 > 0.5 and abs(z0 - za) < .02 and abs(z1 - zb_) < .02:
                lat.append(t)
        assert lat, name
        band_tris[name] = pos[C.gmsh_tri6(gmsh, lat)]
    gmsh.finalize()
    t_mesh = time.time() - t0
    nid = ntag.copy()
    allconn = {k: pos[c] for k, (e, c) in els.items()}

    # ------------------------------------------------------------------ checks
    chk = {k: C.check_tet10(X, allconn[k]) for k in els}
    for k in chk:
        chk[k]["volume_occ"] = vol_occ[k]
        chk[k]["volume_err_rel"] = chk[k]["volume"] / vol_occ[k] - 1
        chk[k].pop("vol_per_el")
        assert chk[k]["n_negative"] == 0, (k, chk[k])

    def on_r(r0, tol=1e-4):
        return lambda p: np.all(np.abs(np.hypot(p[:, :, 0], p[:, :, 1]) - r0) < tol, axis=1)

    # ------------------------------------------------------------------ model (b): un-bond the bore
    dup_info = None
    springs = []
    if model in ("key", "keyc"):
        nc, ns, nx = (np.unique(allconn[k]) for k in ("ECRANK", "ESPAR", "EXPIN"))
        dup = np.setdiff1d(np.intersect1d(nc, ns), nx)      # crank-spar shared nodes not on the cross-pin
        r_d = np.hypot(X[dup, 0], X[dup, 1])
        assert np.all(np.abs(r_d - C.SPAR_BORE_R) < 1e-4), "crank and spar share nodes off the bore"
        new = np.arange(len(X), len(X) + len(dup))
        X = np.vstack([X, X[dup]])
        nid = np.concatenate([nid, nid.max() + 1 + np.arange(len(dup))])
        remap = np.arange(len(X)); remap[dup] = new
        allconn["ECRANK"] = remap[allconn["ECRANK"]]
        els["ECRANK"] = (els["ECRANK"][0], nid[allconn["ECRANK"]])
        dup_info = dict(n_duplicated=int(len(dup)), z_range=[float(X[dup, 2].min()), float(X[dup, 2].max())])
        if model == "keyc":
            # 29 Nov, try 3: with the pin in contact too, the crank is held by frictionless contact alone and drifts
            # off when contacts open inside an iteration (try 2 diverged at its second step). Weak springs crank ->
            # spar at six bore points (away from the pin holes) hold it, in x, y and z.
            for th in (0.0, 120.0, 240.0):
                for zz in (zb + 0.75, zt - 0.75):
                    tgt = np.array([C.SPAR_BORE_R * math.cos(math.radians(th)), C.SPAR_BORE_R * math.sin(math.radians(th)), zz])
                    j = int(np.linalg.norm(X[dup] - tgt, axis=1).argmin())
                    springs.append(dict(kind="bore", a=int(nid[dup[j]]), b=int(nid[new[j]]), at=X[dup[j]].tolist()))
            # the cross-pin leaves its holes too: crank and spar get their own copies of the hole-surface nodes (the
            # hole rims on the bore, shared by all three, get one copy each); the pin keeps the original nodes
            nx = np.unique(allconn["EXPIN"])
            for k in ("ECRANK", "ESPAR"):
                d_ = np.intersect1d(np.unique(allconn[k]), nx)
                rr = np.hypot(X[d_, 0], X[d_, 2] - Z0)
                assert np.all(np.abs(rr - XPIN_R) < 2e-3), (k, "shares nodes with the pin off the hole", np.abs(rr - XPIN_R).max())
                new_ = np.arange(len(X), len(X) + len(d_))
                X = np.vstack([X, X[d_]])
                nid = np.concatenate([nid, nid.max() + 1 + np.arange(len(d_))])
                rm = np.arange(len(X)); rm[d_] = new_
                allconn[k] = rm[allconn[k]]
                els[k] = (els[k][0], nid[allconn[k]])
                dup_info["n_hole_" + k] = int(len(d_))
                if k == "ECRANK":
                    # weak springs pin -> crank wall at the top of each hole, near the outer face: along y (axial
                    # slide) and along x (spin about the pin axis; x is tangential at the top of the hole)
                    for sgn in (1.0, -1.0):
                        tgt = np.array([0.0, sgn * 4.6, Z0 + XPIN_R])
                        j = int(np.linalg.norm(X[d_] - tgt, axis=1).argmin())
                        springs.append(dict(kind="pin", a=int(nid[d_[j]]), b=int(nid[new_[j]]), at=X[d_[j]].tolist()))
    else:
        els = {k: (e, nid[allconn[k]]) for k, (e, c) in els.items()}

    # ------------------------------------------------------------------ section and contact surfaces
    sec = {}
    e_p, c_p = els["EPIN"][0], allconn["EPIN"]
    cen_p = X[c_p[:, :4]].mean(1)
    for zs in zsec:
        below = cen_p[:, 2] < zs
        sec["SPIN%03d" % round(-zs * 10)] = C.faces_on(c_p[below], X, e_p[below],
                                                       lambda p, zs=zs: np.all(np.abs(p[:, :, 2] - zs) < 1e-6, axis=1))
    e_x, c_x = els["EXPIN"][0], allconn["EXPIN"]
    cen_x = X[c_x[:, :4]].mean(1)
    r_x = np.hypot(cen_x[:, 0], cen_x[:, 1])
    for side, sgn in (("P", 1.0), ("M", -1.0)):
        ring_side = (r_x > C.SPAR_BORE_R) & (np.sign(cen_x[:, 1]) == sgn)
        wall_side = (r_x > C.SPAR_RI) & (r_x < C.SPAR_BORE_R) & (np.sign(cen_x[:, 1]) == sgn)
        sec["SXP" + side] = C.faces_on(c_x[ring_side], X, e_x[ring_side], on_r(C.SPAR_BORE_R))
        sec["SXQ" + side] = C.faces_on(c_x[wall_side], X, e_x[wall_side], on_r(C.SPAR_RI))
    for k in ("SXPP", "SXPM", "SXQP", "SXQM"):
        assert len(sec[k]) > 10, (k, len(sec[k]))
    contact = {}
    if model in ("key", "keyc"):
        zin = lambda p: np.all((p[:, :, 2] > zb - 1e-6) & (p[:, :, 2] < zt + 1e-6), axis=1)
        bore = lambda p: on_r(C.SPAR_BORE_R)(p) & zin(p)
        contact["SBOREC"] = C.faces_on(allconn["ECRANK"], X, els["ECRANK"][0], bore)
        contact["SBORES"] = C.faces_on(allconn["ESPAR"], X, els["ESPAR"][0], bore)
        assert contact["SBOREC"] and contact["SBORES"]
    if model == "keyc":
        onpin = lambda p: np.all(np.abs(np.hypot(p[:, :, 0], p[:, :, 2] - Z0) - XPIN_R) < 2e-3, axis=1)
        ring_el, wall_el = r_x > C.SPAR_BORE_R, (r_x > C.SPAR_RI) & (r_x < C.SPAR_BORE_R)
        contact["SXPINC"] = C.faces_on(c_x[ring_el], X, e_x[ring_el], onpin)      # pin, in the crank wall holes
        contact["SXPINS"] = C.faces_on(c_x[wall_el], X, e_x[wall_el], onpin)      # pin, in the spar wall holes
        contact["SXHOLEC"] = C.faces_on(allconn["ECRANK"], X, els["ECRANK"][0], onpin)
        contact["SXHOLES"] = C.faces_on(allconn["ESPAR"], X, els["ESPAR"][0], onpin)
        for k in ("SXPINC", "SXPINS", "SXHOLEC", "SXHOLES"):
            assert len(contact[k]) > 20, (k, len(contact[k]))

    # ------------------------------------------------------------------ loads (unit cases, as build_crank.py)
    unit = []
    for name, (za, zb_, zc) in B.items():
        tris = band_tris[name]
        for d, lab in ((0, "X"), (1, "Y")):
            vec = np.zeros(3); vec[d] = 1.0
            F, area = C.traction_nodal(X, tris, lambda x: np.ones(len(x))[:, None] * vec[None, :])
            F /= F[:, d].sum()
            used = np.nonzero(np.abs(F).sum(1) > 0)[0]
            zres = float((F[used, d] * X[used, 2]).sum())
            unit.append((name + lab, "1 N along %s on the 684ZZ seat %s (z %.1f..%.1f), resultant at z %.3f"
                         % ("+x (crank axis, outward)" if d == 0 else "+y (z x crank)", name, za, zb_, zres),
                         "cload", (used, F[used]), dict(z_resultant=zres, band=(za, zb_), area=area)))
    unit.append(("GX", "body acceleration 1 m/s^2 along +x on crank + pin", "dload",
                 "ECP,GRAV,%g,1.,0.,0." % C.UNIT_ACC, {}))
    unit.append(("GY", "body acceleration 1 m/s^2 along +y on crank + pin", "dload",
                 "ECP,GRAV,%g,0.,1.,0." % C.UNIT_ACC, {}))
    unit.append(("CF", "centrifugal about the pivot axis, omega^2 = %g rad^2/s^2, crank + pin" % C.UNIT_W2,
                 "dload", "ECP,CENTRIF,%g,0.,0.,0.,0.,0.,1." % C.UNIT_W2, {}))
    Fal = np.zeros((X.shape[0], 3))
    for k, mat in (("ECRANK", "AL7075"), ("EPIN", "STEEL")):
        rho = C.MAT[mat]["rho"]
        Fal += C.body_force_nodal(X, allconn[k],
                                  lambda x, rho=rho: rho * C.UNIT_ALPHA * np.stack([x[:, 1], -x[:, 0], 0 * x[:, 0]], 1))
    used = np.nonzero(np.abs(Fal).sum(1) > 0)[0]
    unit.append(("AL", "angular acceleration %g rad/s^2 about the pivot axis, crank + pin" % C.UNIT_ALPHA, "cload",
                 (used, Fal[used]), dict(sum_F=Fal.sum(0).tolist(),
                                          sum_Mz=float((X[:, 0] * Fal[:, 1] - X[:, 1] * Fal[:, 0]).sum()))))
    if model == "bonded":
        unit.append(("PF", "press fit: %g um diametral interference, thermal analogue (pin alpha_xy %g, dT %g)"
                     % (C.DELTA_REF * 1000, C.ALPHA_PF, C.DT_PF), "temp", C.DT_PF, {}))

    # ------------------------------------------------------------------ deck
    nfix = nid[np.abs(X[:, 2] - C.Z_SPAR_END) < 1e-6]
    job = "crank_v213x_%s_%s" % (model, level)
    L = ["*HEADING", "%s: 7075 crank 10x4.5 + dia-4 steel crank pin + CFRP spar stub + dia-1.5 steel cross-pin "
         "(CAD v21.3 item 17); model %s. build_crank_xpin.py. Units mm N MPa t/mm3 s" % (job, model), "*NODE"]
    L += ["%d,%.7f,%.7f,%.7f" % (i, *p) for i, p in zip(nid, X)]
    for k, (e, c) in els.items():
        L.append("*ELEMENT,TYPE=C3D10,ELSET=%s" % k)
        L += ["%d,%s" % (ei, ",".join(map(str, ci))) for ei, ci in zip(e, c)]
    L.append("*ELSET,ELSET=ECP\nECRANK,EPIN")
    L.append(C.nset("NALLN", nid))
    L.append(C.nset("NFIX", nfix))
    for name, pairs in sec.items():
        L.append(C.face_surface(name, pairs))
    for name, pairs in contact.items():
        L.append(C.face_surface(name, pairs))
    m = C.MAT
    L += ["*MATERIAL,NAME=AL7075", "*ELASTIC", "%g,%g" % (m["AL7075"]["E"], m["AL7075"]["nu"]),
          "*DENSITY", "%g" % m["AL7075"]["rho"],
          "*MATERIAL,NAME=STEEL", "*ELASTIC", "%g,%g" % (m["STEEL"]["E"], m["STEEL"]["nu"]),
          "*DENSITY", "%g" % m["STEEL"]["rho"],
          "*MATERIAL,NAME=CFRP", "*ELASTIC", "%g,%g" % (m["CFRP"]["E"], m["CFRP"]["nu"]),
          "*DENSITY", "%g" % m["CFRP"]["rho"]]
    if model == "bonded":
        L += ["*MATERIAL,NAME=STEELPF", "*ELASTIC", "%g,%g" % (m["STEEL"]["E"], m["STEEL"]["nu"]),
              "*DENSITY", "%g" % m["STEEL"]["rho"], "*EXPANSION,TYPE=ORTHO", "%g,%g,0." % (C.ALPHA_PF, C.ALPHA_PF)]
    L += ["*SOLID SECTION,ELSET=ECRANK,MATERIAL=AL7075",
          "*SOLID SECTION,ELSET=EPIN,MATERIAL=%s" % ("STEELPF" if model == "bonded" else "STEEL"),
          "*SOLID SECTION,ELSET=ESPAR,MATERIAL=CFRP",
          "*SOLID SECTION,ELSET=EXPIN,MATERIAL=STEEL",
          "*BOUNDARY", "NFIX,1,3"]
    outputs = ["*NODE PRINT,NSET=NFIX,TOTALS=ONLY", "RF"]
    for s in sec:
        outputs += ["*SECTION PRINT,SURFACE=%s,NAME=%s" % (s, s), "SOF,SOM"]
    steps = []
    if model == "bonded":
        L += ["*INITIAL CONDITIONS,TYPE=TEMPERATURE", "NALLN,0."]
        dummy = int(nfix[0])
        for name, desc, kind, payload, info in unit:
            L += ["** ---- unit case %s: %s" % (name, desc), "*STEP", "*STATIC"]
            if kind == "cload":
                u_, F = payload
                L += ["*CLOAD,OP=NEW"] + C.cload_lines(nid[u_], F)
            else:
                L += ["*CLOAD,OP=NEW", "%d,1,0." % dummy]
            L += ["*DLOAD,OP=NEW", payload if kind == "dload" else "ECP,GRAV,0.,1.,0.,0."]
            L += ["*TEMPERATURE", "NALLN,%g" % (payload if kind == "temp" else 0.0)]
            L += ["*NODE FILE", "U", "*EL FILE", "S"] + outputs + ["*END STEP"]
            steps.append(name)
    else:
        L += ["*SURFACE INTERACTION,NAME=SIBORE", "*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR",
              "%g,1.e-3" % K_CONTACT,
              "*CONTACT PAIR,INTERACTION=SIBORE,TYPE=SURFACE TO SURFACE", "SBORES,SBOREC"]
        if model == "keyc":
            L += ["*SURFACE INTERACTION,NAME=SIXPIN", "*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR",
                  "%g,1.e-3" % K_CONTACT,
                  "*CONTACT PAIR,INTERACTION=SIXPIN,TYPE=SURFACE TO SURFACE", "SXHOLEC,SXPINC",
                  "*CONTACT PAIR,INTERACTION=SIXPIN,TYPE=SURFACE TO SURFACE", "SXHOLES,SXPINS"]
            # weak springs (K_SPRING each, coincident node pairs): pin -> crank wall in x, y, z at the top of each hole
            # (axial slide, spin, drift), crank -> spar in x, y, z at six bore points; together well under 1 N
            # against a joint load of about 300 N
            e0 = 1 + max(int(e.max()) for e, c in els.values())
            k = 0
            for kind in ("pin", "bore"):
                prs = [s for s in springs if s["kind"] == kind]
                for dof in (1, 2, 3):
                    ss = "E%sSPR%d" % ("X" if kind == "pin" else "B", dof)
                    L.append("*ELEMENT,TYPE=SPRING2,ELSET=%s" % ss)
                    L += ["%d,%d,%d" % (e0 + 100 * k + j, s["a"], s["b"]) for j, s in enumerate(prs)]
                    # the constant needs a decimal point: CalculiX 2.21 stops on "10" ("*SPRING card without data")
                    L += ["*SPRING,ELSET=%s" % ss, "%d,%d" % (dof, dof), "%.1f" % K_SPRING]
                    k += 1
        ud = {n: (k, p) for n, d_, k, p, i in unit}
        for ins in (instants_sweep() if model == "keyc" else instants()):
            az, co = P.crank_coeffs(ins["case"], BLADE)
            i = ins["i"]
            F = np.zeros((X.shape[0], 3))
            for n in ("B%dX" % BLADE, "B%dY" % BLADE, "AL"):
                u_, Fu = ud[n][1]
                F[u_] += co[n][i] * Fu
            used_s = np.nonzero(np.abs(F).sum(1) > 0)[0]
            gx, gy = co["GX"][i] * C.UNIT_ACC, co["GY"][i] * C.UNIT_ACC
            ga = math.hypot(gx, gy)
            w2 = co["CF"][i] * C.UNIT_W2
            label = "%s %s az %.1f" % (ins["case"], ins["tag"], ins["az"])
            L += ["** ---- %s: Tz %.0f Nmm, Mx %.0f Nmm, My %.0f Nmm, Fx %.1f N, Fy %.1f N (statics)"
                  % (label, ins["Tz"], ins["Mx"], ins["My"], ins["Fx"], ins["Fy"]),
                  "*STEP,INC=200", "*STATIC", "0.25,1.0,1.e-5,0.5",
                  "*CLOAD,OP=NEW"] + C.cload_lines(nid[used_s], F[used_s])
            L += ["*DLOAD,OP=NEW", "ECP,GRAV,%.9e,%.9f,%.9f,0." % (ga, gx / ga, gy / ga),
                  "ECP,CENTRIF,%.9e,0.,0.,0.,0.,0.,1." % w2]
            # keyc: displacements only (stresses are recovered from U by xpin_fatigue.py), to keep the .frd small
            L += (["*NODE FILE", "U"] + ([] if model == "keyc" else ["*EL FILE", "S"])
                  + ["*CONTACT FILE", "CSTR"] + outputs + ["*END STEP"])
            steps.append(dict(ins, label=label, coeffs={k: float(v[i]) for k, v in co.items()}))
    C.DECKS.mkdir(parents=True, exist_ok=True)
    (C.DECKS / (job + ".inp")).write_text("\n".join(L) + "\n")
    meta = dict(job=job, model=model, variant="v213x", level=level, sizes=lv, n_nodes=int(len(nid)),
                n_elem={k: int(len(e)) for k, (e, c) in els.items()}, mesh_s=round(t_mesh, 1), checks=chk,
                geometry=dict(pin="v213", boss_h=0.0, boss_r=0.0, hub_top=None, z_bore_exit=zbb, z_bond_top=zbond,
                              z_crank_bot=zb, z_crank_top=zt, hub_r=BC.HUB_R, xpin_r=XPIN_R, xpin_l=XPIN_L,
                              xpin_z=Z0, xpin_axis="y", spar_bot=Z_SPAR_BOT, spar_end_distance=Z0 - Z_SPAR_BOT,
                              spar_wall_model=C.SPAR_BORE_R - C.SPAR_RI,
                              spar_wall_real=C.SPAR_RO - C.SPAR_RI, ring_wall=C.CRANK_W / 2 - C.SPAR_BORE_R),
                bands={k: v for k, v in B.items()}, z_levels_pin=zl,
                unit_cases=[dict(name=n, desc=d, kind=k, info=i) for n, d, k, p, i in unit],
                unit_scale=dict(acc_mm_s2=C.UNIT_ACC, omega2=C.UNIT_W2, alpha=C.UNIT_ALPHA, delta_mm=C.DELTA_REF),
                sections={k: len(v) for k, v in sec.items()}, contact={k: len(v) for k, v in contact.items()},
                k_contact=K_CONTACT if model in ("key", "keyc") else None, duplicated=dup_info, steps=steps,
                springs=dict(k=K_SPRING, pairs=springs) if springs else None,
                n_fix=int(len(nfix)), frame="crank local: spar axis at x=y=0, crank along +x, z = CAD z")
    C.write_json(C.DECKS / (job + ".json"), meta)
    C.MESHES.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(C.MESHES / (job + ".npz"), nid=nid, X=X, **{"e_" + k: e for k, (e, c) in els.items()},
                        **{"c_" + k: c for k, (e, c) in els.items()})
    return meta


if __name__ == "__main__":
    mdl = sys.argv[1]
    for lev in sys.argv[2:]:
        mt = build(mdl, lev)
        print(mt["job"], "nodes", mt["n_nodes"], "elements", mt["n_elem"], "mesh %.1f s" % mt["mesh_s"])
        for k, v in mt["checks"].items():
            print("   %-6s V %.4f (OCC %.4f, %+.2e)  min detJ %.3e  mid-node offset %.3f"
                  % (k, v["volume"], v["volume_occ"], v["volume_err_rel"], v["min_detJ"], v["max_midnode_offset_rel"]))
        print("   sections", mt["sections"], "contact", mt["contact"], "duplicated", mt["duplicated"])
        if mdl in ("key", "keyc"):
            for s in mt["steps"]:
                print("   step %-40s Tz %6.0f Mx %6.0f My %6.0f Fx %6.1f  VA %5.1f N" % (
                    s["label"], s["Tz"], s["Mx"], s["My"], s["Fx"], s["VA"]))
