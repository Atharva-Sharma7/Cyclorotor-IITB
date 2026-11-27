"""Turntable insert (6061-T6) + CLAMPED eccentric pin (CAD v21.3 as built in AutoCAD, 27 Nov 2026): CalculiX decks.

Usage:  python build_insert_v213.py [--pretension] e110 L1 [L2 L3 ...]   (pin pre-set: e110 = 11.0 mm, e116, e103, e113)

What changed against build_insert.py (26 Nov, script-made v21.3): checklist item 3 of cad/v21_3/CHANGES.md.
Geometry from cad/v21_3/cyclorotor_v21_3.lsp (c211:tt-insert, c211:epin-channel, c211:epin-parts):
  - C211_TT_GAP 7.0, so the turntable underside ttz is -51.5 (was -50.0); C211_INS_BOSS_H 4.0 (was 3.0):
    boss top z -43.5. The rods do not move: MR84ZZ centres stay at z -25 / -30 / -35 / -40.
  - Pin (hardened steel): M3 thread tail R1.5 from ttz+0.2 to ttz+2.0 (in the nut), body R2 from ttz+2.0 to
    z -21.5, collar R3.5 x 1.5 on the boss top (z -43.5..-42.0).
  - Nut: DIN 562 M3 square 5.5 x 5.5 x 1.8 (z ttz+0.2..ttz+2.0), bore R1.5 line-on-line with the tail.
  - Channel 5.7 wide x 2.0 high cut into the underside of the web, x 7.15..18.85 (slot ends +/- nut/2 + 0.1).
  - Clamped stack 6 mm of 6061 (2 mm channel ceiling + 4 mm boss); preload about 1.2 kN (0.6 N m, mu 0.14).
Joint model (linear; stated assumptions):
  - Collar underside TIED to the boss top, nut top TIED to the channel ceiling (position tolerance 0.05 mm: only
    the faces in contact are tied; nothing over the slot opening). This is the preloaded joint neither
    separating nor slipping: hand margins 2.0x on separation (3.6 vs 1.76 N m) and 3.4x on slip (360 vs 107 N),
    CHANGES.md item 3. The tie stresses near the edge of the collar and of the nut are the bearing peaks.
  - Pin body to slot walls: NOT connected (sliding fit). Tail and nut share nodes (thread bonded).
  - Preload: unit case PL, thermal analogue on the shank between nut and collar (z ttz+2.0..-43.5) with
    axial expansion only; scaled to 1.2 kN from the shank section force in post-processing.
Supports (as build_insert.py): 6800 seat bore radial, outer-ring land r 8.2-9.5 axial [ASSUMED land], disc OD
tangential (gear-torque reaction in the PA-CF pocket; PA-CF not modelled).
Unit load cases: RjX / RjY = 1 N along +x (slot axis, outward) / +y on the MR84ZZ seat of rod j (3 mm bands);
SP = set-screw pair (+1 N +x on the bridge's M3 bore, -1 N -x on the pin at the cup point z ttz+5.5);
PL = preload (shank dT = DT_PL, axial alpha only).
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np

import common as C

# ------------------------------------------------------------------ v21.3 (AutoCAD) inputs, lsp parameter block
TTZ = -51.5                     # turntable underside: C211_TT_GAP 7.0 (CHANGES.md item 3, "ttz -50.0 -> -51.5")
INS_BOSS_H = 4.0                # C211_INS_BOSS_H
Z_BOSS_TOP = TTZ + C.TT_T + INS_BOSS_H          # -43.5
COLLAR_R, COLLAR_H = 3.5, 1.5   # C211_EPIN_COLLAR (3.5 1.5)
THREAD_R = 1.5                  # C211_EPIN_THREAD_R (M3 major radius)
NUT_S, NUT_T = 5.5, 1.8         # C211_EPIN_NUT (5.5 1.8): DIN 562 M3
CH_W, CH_H = 5.7, 2.0           # C211_EPIN_CH (5.7 2.0)
Z_CEIL = TTZ + CH_H             # channel ceiling = nut top, -49.5
Z_NUT_BOT = TTZ + (CH_H - NUT_T)  # -51.3
Z_COLLAR_TOP = Z_BOSS_TOP + COLLAR_H            # -42.0
Z_SHANK_MID = 0.5 * (Z_CEIL + Z_BOSS_TOP)       # -46.5
E_SET = {"e110": 11.0, "e116": 11.6, "e103": 10.3, "e113": 11.3}   # CHANGES.md items 8-9; task file
MASS_CAD_G = {"EINS": 5.91, "EPIN": 3.17, "ENUT": 0.33}             # cyclorotor_v21_3_mass_breakdown.csv
PRELOAD_N = 1200.0              # CHANGES.md item 3
ALPHA_PL = 1.0e-5               # axial expansion coefficient of the shank in the preload analogue
DT_PL = -100.0                  # shank temperature in the PL step (scaled to PRELOAD_N afterwards)
# Preload model. "thermal": axial thermal analogue on the shank (first decks, 27 Nov; fine with SPOOLES).
# "pretension": *PRE-TENSION SECTION on the shank section SSHANK with 1200 N on its reference node in step PL
# (first step); every later step locks the section (relative displacement 0), the usual bolt sequence. Used for
# the decks that need the iterative solver: CalculiX's iterative solver stops a thermal step far too early
# (crank_v213_L1 press-fit step: 31 % off SPOOLES; its limit scales with the load).
PRELOAD_MODE = "thermal"
TIE_TOL = 0.05

LEVELS = {
    "L1": dict(h_glob=1.00, h_loc=0.26, h_wall=0.50),
    "L2": dict(h_glob=0.85, h_loc=0.18, h_wall=0.34),
    "L3": dict(h_glob=0.75, h_loc=0.12, h_wall=0.24),
    # L2 plus a fine band along the boss-base arc (the boss wall standing on the disc top at z -47.5, unfilleted).
    # The insert's governing point sits 0.6 mm from that edge, where L1-L3 all have elements of about 1 mm
    # (27 Nov check), so these two levels are the convergence study for that read-out.
    "L2e": dict(h_glob=0.85, h_loc=0.18, h_wall=0.34, h_edge=0.24),
    "L3e": dict(h_glob=0.85, h_loc=0.18, h_wall=0.34, h_edge=0.12),
}
SHOULDER_R = (8.2, 9.5)         # 6800 outer-ring land on the disc underside [ASSUMPTION, as build_insert.py]


def stadium(occ, x0, x1, w, z0, h):
    b = occ.addBox(x0, -w / 2, z0, x1 - x0, w, h)
    c0 = occ.addCylinder(x0, 0, z0, 0, 0, h, w / 2)
    c1 = occ.addCylinder(x1, 0, z0, 0, 0, h, w / 2)
    s, _ = occ.fuse([(3, b)], [(3, c0), (3, c1)])
    return s


def build(pos_key, level, mode=None):
    import gmsh
    lv = LEVELS[level]
    mode = mode or PRELOAD_MODE
    e = E_SET[pos_key]
    t0 = time.time()
    tz = TTZ
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    occ = gmsh.model.occ
    # ---- insert (c211:tt-insert, v21.3)
    body = [(3, occ.addCylinder(0, 0, tz - (C.TTB_W - 0.5), 0, 0, (C.TTB_W - 0.5) + C.TT_T, C.INS_RO))]
    web = stadium(occ, 0.0, C.ECC_SLOT[1], C.INS_WEB, tz, C.TT_T)
    boss = stadium(occ, C.ECC_SLOT[0], C.ECC_SLOT[1], 2 * C.INS_BOSS_R, tz, C.TT_T + INS_BOSS_H)
    lug = [(3, occ.addBox(C.ECC_SLOT[1], -C.INS_WEB / 2, tz, C.STOP_LUG_RO - C.ECC_SLOT[1], C.INS_WEB, C.STOP_LUG_H))]
    ins, _ = occ.fuse(body, web + boss + lug)
    seat = occ.addCylinder(0, 0, tz - C.TTB_W, 0, 0, C.TTB_W, C.TTB_RO)
    spig = occ.addCylinder(0, 0, tz - C.TTB_W, 0, 0, C.TTB_W + C.TT_T + 1.0, C.SPIGOT_CLR_R)
    m3 = occ.addCylinder(C.ECC_SLOT[1] - 1.0, 0, tz + C.STOP_Z, (C.STOP_LUG_RO + 1.0) - (C.ECC_SLOT[1] - 1.0), 0, 0,
                         C.SS_HOLE_R)
    win = occ.addBox(C.STOP_WIN_R0, -C.STOP_WIN_Y / 2, tz + C.STOP_WIN_Z0, C.STOP_WIN_W, C.STOP_WIN_Y, C.STOP_LUG_H + 1.0)
    slot = stadium(occ, C.ECC_SLOT[0], C.ECC_SLOT[1], 2 * C.EPIN_R, tz - 1.0, C.TT_T + INS_BOSS_H + 2.0)
    x_ch0 = C.ECC_SLOT[0] - NUT_S / 2 - 0.1
    chan = occ.addBox(x_ch0, -CH_W / 2, tz - 1.0, (C.ECC_SLOT[1] - C.ECC_SLOT[0]) + NUT_S + 0.2, CH_W, CH_H + 1.0)
    ins, _ = occ.cut(ins, [(3, seat), (3, spig), (3, m3), (3, win), (3, chan)] + slot)
    # ---- pin (tail + body split at the z levels used for loads, sections and the shank) and nut
    zl = sorted(set([Z_CEIL, Z_SHANK_MID, Z_BOSS_TOP, Z_COLLAR_TOP, C.Z_EPIN_TOP]
                    + [z + s * C.MR84_W / 2 for z in C.MR84_ZC for s in (-1, 1)]))
    parts = [(3, occ.addCylinder(e, 0, Z_NUT_BOT, 0, 0, Z_CEIL - Z_NUT_BOT, THREAD_R))]
    parts += [(3, occ.addCylinder(e, 0, a, 0, 0, b - a, C.EPIN_R)) for a, b in zip(zl[:-1], zl[1:])]
    parts += [(3, occ.addCylinder(e, 0, Z_BOSS_TOP, 0, 0, COLLAR_H, COLLAR_R))]
    nut = occ.addBox(e - NUT_S / 2, -NUT_S / 2, Z_NUT_BOT, NUT_S, NUT_S, NUT_T)
    nut_h = occ.addCylinder(e, 0, Z_NUT_BOT - 1.0, 0, 0, NUT_T + 2.0, THREAD_R)
    nut, _ = occ.cut([(3, nut)], [(3, nut_h)])
    occ.fragment(parts + nut, [])     # pin pieces and nut conformal with each other; the insert stays separate
    occ.synchronize()

    groups = {"EINS": [], "EPIN": [], "EPINPL": [], "ENUT": []}
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        xc = 0.5 * (x0 + x1)
        if abs(xc - e) > 0.05 or (x1 - x0) > 2 * COLLAR_R + 0.1:
            groups["EINS"].append(t)
        elif abs((x1 - x0) - NUT_S) < 0.05 and z1 <= Z_CEIL + 1e-6:
            groups["ENUT"].append(t)                        # 5.5 x 5.5 box
        elif z0 >= Z_CEIL - 1e-6 and z1 <= Z_BOSS_TOP + 1e-6 and (x1 - x0) < 2 * C.EPIN_R + 0.1:
            groups["EPINPL"].append(t)                      # shank in the clamped stack
        else:
            groups["EPIN"].append(t)
    assert len(groups["EINS"]) == 1 and len(groups["ENUT"]) == 1 and len(groups["EPINPL"]) == 2, groups

    # ---- size fields: tie edges (collar rim on the boss top, nut rim on the ceiling), slot/channel/holes
    f = gmsh.model.mesh.field

    def curves_at(z, xlo, xhi, ylo, yhi, tol=0.02):
        return [t for d, t in gmsh.model.getEntitiesInBoundingBox(xlo - tol, ylo - tol, z - tol, xhi + tol, yhi + tol,
                                                                   z + tol, 1)]
    edges = (curves_at(Z_BOSS_TOP, e - COLLAR_R, e + COLLAR_R, -COLLAR_R, COLLAR_R)
             + curves_at(Z_CEIL, e - NUT_S / 2, e + NUT_S / 2, -NUT_S / 2, NUT_S / 2)
             + curves_at(Z_CEIL, x_ch0, x_ch0 + (C.ECC_SLOT[1] - C.ECC_SLOT[0]) + NUT_S + 0.2, -CH_W / 2, CH_W / 2)
             + curves_at(Z_BOSS_TOP, C.ECC_SLOT[0] - 2.1, C.ECC_SLOT[1] + 2.1, -2.1, 2.1))
    assert edges
    f.add("Distance", 1); f.setNumbers(1, "CurvesList", edges); f.setNumber(1, "Sampling", 120)
    f.add("Threshold", 2); f.setNumber(2, "InField", 1); f.setNumber(2, "SizeMin", lv["h_loc"])
    f.setNumber(2, "SizeMax", lv["h_glob"]); f.setNumber(2, "DistMin", 0.3); f.setNumber(2, "DistMax", 1.5)
    walls = [t for d, t in gmsh.model.getEntitiesInBoundingBox(C.ECC_SLOT[0] - 2.1, -C.INS_WEB / 2 - .1, tz - 1.1,
                                                                C.STOP_LUG_RO + .1, C.INS_WEB / 2 + .1, Z_BOSS_TOP + .1, 2)
             if t not in [s for vv in groups["EPIN"] + groups["EPINPL"] + groups["ENUT"]
                          for _, s in gmsh.model.getBoundary([(3, vv)], oriented=False)]]
    f.add("Distance", 3); f.setNumbers(3, "SurfacesList", walls); f.setNumber(3, "Sampling", 40)
    f.add("Threshold", 4); f.setNumber(4, "InField", 3); f.setNumber(4, "SizeMin", lv["h_wall"])
    f.setNumber(4, "SizeMax", lv["h_glob"]); f.setNumber(4, "DistMin", 0.2); f.setNumber(4, "DistMax", 1.0)
    flist = [2, 4]
    if "h_edge" in lv:          # boss-base arc on the disc top (x 5.5-10), see LEVELS
        arc = curves_at(tz + C.TT_T, C.ECC_SLOT[0] - C.INS_BOSS_R, C.ECC_SLOT[0], -C.INS_BOSS_R, C.INS_BOSS_R)
        assert arc, "boss-base arc not found"
        f.add("Distance", 6); f.setNumbers(6, "CurvesList", arc); f.setNumber(6, "Sampling", 200)
        f.add("Threshold", 7); f.setNumber(7, "InField", 6); f.setNumber(7, "SizeMin", lv["h_edge"])
        f.setNumber(7, "SizeMax", lv["h_glob"]); f.setNumber(7, "DistMin", 0.7); f.setNumber(7, "DistMax", 1.8)
        flist.append(7)
        print("edge band on curves", arc, flush=True)
    f.add("Min", 5); f.setNumbers(5, "FieldsList", flist)
    f.setAsBackgroundMesh(5)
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
    for d, t in gmsh.model.getEntitiesInBoundingBox(C.ECC_SLOT[1] + 1.3, -C.SS_HOLE_R - .01, tz + C.STOP_Z - C.SS_HOLE_R - .01,
                                                     C.STOP_WIN_R0 + .01, C.SS_HOLE_R + .01, tz + C.STOP_Z + C.SS_HOLE_R + .01, 2):
        bridge.append(t)
    bridge_tris = pos[C.gmsh_tri6(gmsh, bridge)]
    shank_surf = [s for vv in groups["EPINPL"] for _, s in gmsh.model.getBoundary([(3, vv)], oriented=False)]
    shank_tris = pos[C.gmsh_tri6(gmsh, shank_surf)]
    gmsh.finalize()
    t_mesh = time.time() - t0

    conn = {k: pos[c] for k, (eid, c) in els.items()}
    chk = {k: C.check_tet10(X, conn[k]) for k in els}
    for k in chk:
        chk[k].pop("vol_per_el")
        assert chk[k]["n_negative"] == 0, (k, chk[k])
    vp = chk["EPIN"]["volume"] + chk["EPINPL"]["volume"]
    vp_exact = (math.pi * THREAD_R ** 2 * (Z_CEIL - Z_NUT_BOT) + math.pi * C.EPIN_R ** 2 * (C.Z_EPIN_TOP - Z_CEIL)
                + math.pi * (COLLAR_R ** 2 - C.EPIN_R ** 2) * COLLAR_H)
    chk["EPIN"]["volume_pin_total"] = vp
    chk["EPIN"]["volume_pin_exact"] = vp_exact
    chk["EPIN"]["volume_err_rel"] = vp / vp_exact - 1
    rho = {"EINS": C.MAT["AL6061"]["rho"], "EPIN": C.MAT["STEEL"]["rho"], "ENUT": C.MAT["STEEL"]["rho"]}
    chk["EINS"]["mass_g"] = chk["EINS"]["volume"] * rho["EINS"] * 1e6
    chk["EPIN"]["mass_g"] = vp * rho["EPIN"] * 1e6
    chk["ENUT"]["mass_g"] = chk["ENUT"]["volume"] * rho["ENUT"] * 1e6
    for k in ("EINS", "EPIN", "ENUT"):
        chk[k]["mass_cad_g"] = MASS_CAD_G[k]

    # ------------------------------------------------------------------ surfaces and sets
    nid = ntag
    eI, eN = els["EINS"][0], els["ENUT"][0]
    connP = np.concatenate([conn["EPIN"], conn["EPINPL"]]); eP = np.concatenate([els["EPIN"][0], els["EPINPL"][0]])

    def on_plane(z, extra):
        return lambda p: np.all((np.abs(p[:, :, 2] - z) < 1e-6) & extra(p), axis=1)
    rr_e = lambda p: np.hypot(p[:, :, 0] - e, p[:, :, 1])
    s_boss_top = C.faces_on(conn["EINS"], X, eI, on_plane(Z_BOSS_TOP, lambda p: rr_e(p) < COLLAR_R + 1.0))
    s_collar_bot = C.faces_on(connP, X, eP, on_plane(Z_BOSS_TOP, lambda p: rr_e(p) > C.EPIN_R - 1e-6))
    s_ceiling = C.faces_on(conn["EINS"], X, eI, on_plane(Z_CEIL, lambda p: (np.abs(p[:, :, 1]) <= CH_W / 2 + 1e-6)
                                                          & (np.abs(p[:, :, 0] - e) < NUT_S / 2 + 1.0)))
    s_nut_top = C.faces_on(conn["ENUT"], X, eN, on_plane(Z_CEIL, lambda p: rr_e(p) > THREAD_R - 1e-6))
    assert s_boss_top and s_collar_bot and s_ceiling and s_nut_top
    rr = np.hypot(X[:, 0], X[:, 1])
    ins_nodes = np.zeros(len(X), bool); ins_nodes[np.unique(conn["EINS"])] = True
    n_seat = nid[ins_nodes & (np.abs(rr - C.TTB_RO) < 1e-4) & (X[:, 2] < tz + 1e-6) & (X[:, 2] > tz - C.TTB_W)]
    n_sh = nid[ins_nodes & (np.abs(X[:, 2] - tz) < 1e-6) & (rr > SHOULDER_R[0] - 1e-6) & (rr < SHOULDER_R[1] + 1e-6)]
    n_od = nid[ins_nodes & (np.abs(rr - C.INS_RO) < 1e-4) & (X[:, 2] > tz - 1e-6) & (X[:, 2] < tz + C.TT_T + 1e-6)
               & (np.abs(X[:, 1]) > C.INS_WEB / 2 + 1e-3)]
    nbc = np.unique(np.concatenate([n_seat, n_sh, n_od]))
    pl_nodes = nid[np.unique(conn["EPINPL"])]
    all_nodes = nid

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
                               "cload", (used, F[used]), dict(z_resultant=zres, area=area)))
    pc = np.array([e + C.EPIN_R, 0.0, tz + C.STOP_Z])
    cen = X[shank_tris[:, :3]].mean(1)
    cup = shank_tris[np.linalg.norm(cen - pc, axis=1) < C.CUP_R]
    assert len(bridge_tris) and len(cup), (len(bridge_tris), len(cup))
    Fb, ab = C.traction_nodal(X, bridge_tris, lambda x: np.tile([1.0, 0, 0], (len(x), 1)))
    Fb /= Fb[:, 0].sum()
    Fc, ac = C.traction_nodal(X, cup, lambda x: np.tile([-1.0, 0, 0], (len(x), 1)))
    Fc /= -Fc[:, 0].sum()
    Fsp = Fb + Fc
    assert np.all(np.isfinite(Fsp)) and abs(Fsp.sum(0)).max() < 1e-9, Fsp.sum(0)
    used = np.nonzero(np.abs(Fsp).sum(1) > 0)[0]
    unit_cases.append(("SP", "set-screw pair: +1 N +x on the M3 bore of the bridge (%.2f mm2) and -1 N -x on the pin at"
                       " the cup point (z %.1f, %.2f mm2)" % (ab, pc[2], ac), "cload", (used, Fsp[used]),
                       dict(sum_F=Fsp.sum(0).tolist(), area_bridge=ab, area_cup=ac)))
    if mode == "thermal":
        unit_cases.append(("PL", "preload analogue: shank z %.1f..%.1f at dT %g with axial alpha %g only (scale to %g N"
                           " from the SHANK section force)" % (Z_CEIL, Z_BOSS_TOP, DT_PL, ALPHA_PL, PRELOAD_N),
                           "temp", DT_PL, {}))
    else:                                   # pre-tension section, first step; the others lock it
        unit_cases.insert(0, ("PL", "preload: *PRE-TENSION SECTION on SSHANK (z %.1f), %g N on its reference node"
                              % (Z_SHANK_MID, PRELOAD_N), "pret", PRELOAD_N, {}))

    # pin sections: faces on the plane with the element below it
    secs = {}
    cenP = X[connP[:, :4]].mean(1)
    for name, zs in (("SCOLTOP", Z_COLLAR_TOP), ("SSHANK", Z_SHANK_MID), ("SBOSSPIN", Z_BOSS_TOP + 1e-9)):
        below = cenP[:, 2] < zs
        secs[name] = C.faces_on(connP[below], X, eP[below],
                                lambda p, zs=zs: np.all((np.abs(p[:, :, 2] - zs) < 1e-6) & (rr_e(p) <= C.EPIN_R + 1e-6), axis=1))
        assert secs[name], name
    rng = np.random.default_rng(2)
    cenI = X[conn["EINS"][:, :4]].mean(1)
    near = np.nonzero((np.abs(cenI[:, 0] - e) < 4) & (np.abs(cenI[:, 1]) < 4.5))[0]
    chk_e = list(eI[rng.choice(near, 20, replace=False)]) + list(eP[rng.choice(np.arange(len(eP)), 10, replace=False)])

    job = ("insert213_%s_%s" if mode == "thermal" else "insert213p_%s_%s") % (pos_key, level)
    ref = int(nid.max()) + 1                # pre-tension reference node (pretension mode only)
    L = ["*HEADING", "%s: 6061 turntable insert + clamped dia-4 eccentric pin (collar, M3 tail, DIN 562 nut) at e = %.1f,"
         " unit load cases, preload by %s. build_insert_v213.py, CAD v21.3 (AutoCAD 27 Nov) / sheet 06. Units mm N MPa"
         " t/mm3 s" % (job, e, mode), "*NODE"]
    L += ["%d,%.7f,%.7f,%.7f" % (i, *p) for i, p in zip(nid, X)]
    if mode == "pretension":
        L.append("%d,%.7f,0.0000000,%.7f" % (ref, e, Z_SHANK_MID))
    for k, (eid, c) in els.items():
        L.append("*ELEMENT,TYPE=C3D10,ELSET=%s" % k)
        L += ["%d,%s" % (ei, ",".join(map(str, ci))) for ei, ci in zip(eid, c)]
    L += [C.nset("NSEAT", n_seat), C.nset("NSHOULDER", n_sh), C.nset("NDISC", n_od), C.nset("NBC", nbc),
          C.nset("NALLN", all_nodes), C.elset("ECHK", chk_e),
          C.face_surface("SBOSSTOP", s_boss_top), C.face_surface("SCOLBOT", s_collar_bot),
          C.face_surface("SCEIL", s_ceiling), C.face_surface("SNUTTOP", s_nut_top)]
    L += [C.face_surface(k, v) for k, v in secs.items()]
    m = C.MAT
    L += ["*MATERIAL,NAME=AL6061", "*ELASTIC", "%g,%g" % (m["AL6061"]["E"], m["AL6061"]["nu"]),
          "*DENSITY", "%g" % m["AL6061"]["rho"],
          "*MATERIAL,NAME=STEEL", "*ELASTIC", "%g,%g" % (m["STEEL"]["E"], m["STEEL"]["nu"]),
          "*DENSITY", "%g" % m["STEEL"]["rho"]]
    if mode == "thermal":
        L += ["*MATERIAL,NAME=STEELPL", "*ELASTIC", "%g,%g" % (m["STEEL"]["E"], m["STEEL"]["nu"]),
              "*DENSITY", "%g" % m["STEEL"]["rho"], "*EXPANSION,TYPE=ORTHO", "0.,0.,%g" % ALPHA_PL]
    L += ["*SOLID SECTION,ELSET=EINS,MATERIAL=AL6061", "*SOLID SECTION,ELSET=EPIN,MATERIAL=STEEL",
          "*SOLID SECTION,ELSET=EPINPL,MATERIAL=%s" % ("STEELPL" if mode == "thermal" else "STEEL"),
          "*SOLID SECTION,ELSET=ENUT,MATERIAL=STEEL",
          "*TIE,NAME=TCOLLAR,POSITION TOLERANCE=%g,ADJUST=NO" % TIE_TOL, "SCOLBOT,SBOSSTOP",
          "*TIE,NAME=TNUT,POSITION TOLERANCE=%g,ADJUST=NO" % TIE_TOL, "SNUTTOP,SCEIL",
          "*TRANSFORM,NSET=NBC,TYPE=C", "0.,0.,0.,0.,0.,1.",
          "*BOUNDARY", "NSEAT,1,1", "NSHOULDER,3,3", "NDISC,2,2"]
    if mode == "thermal":
        L += ["*INITIAL CONDITIONS,TYPE=TEMPERATURE", "NALLN,0."]
    else:
        L += ["*PRE-TENSION SECTION,SURFACE=SSHANK,NODE=%d" % ref, "0.,0.,1."]
    dummy = int(n_seat[0])
    for name, desc, kind, payload, info in unit_cases:
        L += ["** ---- unit case %s: %s" % (name, desc), "*STEP", "*STATIC"]
        if kind == "cload":
            used, F = payload
            L += ["*CLOAD,OP=NEW"] + C.cload_lines(nid[used], F)
        elif kind == "pret":
            L += ["*CLOAD,OP=NEW", "%d,1,%g" % (ref, payload)]
        else:
            L += ["*CLOAD,OP=NEW", "%d,1,0." % dummy]
        if mode == "thermal":
            L += ["*TEMPERATURE", "NALLN,%g" % (payload if kind == "temp" else 0.0)]
        elif kind != "pret":
            L += ["*BOUNDARY", "%d,1,1,0." % ref]           # section locked: the shank is continuous
        L += ["*NODE FILE", "U"]
        if not level.startswith("L3"):      # stresses are recomputed from U in post; skip them on the big meshes
            L += ["*EL FILE", "S"]
        L += ["*NODE PRINT,NSET=NBC,TOTALS=ONLY,GLOBAL=YES", "RF", "*EL PRINT,ELSET=ECHK", "S"]
        for s in secs:
            L += ["*SECTION PRINT,SURFACE=%s,NAME=%s" % (s, s), "SOF,SOM"]
        L.append("*END STEP")
    C.DECKS.mkdir(parents=True, exist_ok=True)
    (C.DECKS / (job + ".inp")).write_text("\n".join(L) + "\n", newline="\n")
    meta = dict(job=job, model="v213_clamped", preload_mode=mode, pretension_ref_node=(ref if mode == "pretension" else None),
                e_set=e, level=level, sizes=lv, n_nodes=int(len(nid)),
                n_elem={k: int(len(v[0])) for k, v in els.items()}, mesh_s=round(t_mesh, 1), checks=chk,
                z=dict(ttz=TTZ, boss_top=Z_BOSS_TOP, collar_top=Z_COLLAR_TOP, ceiling=Z_CEIL, nut_bottom=Z_NUT_BOT,
                       shank_mid=Z_SHANK_MID),
                collar_r=COLLAR_R, nut_s=NUT_S, channel_w=CH_W, preload_N=PRELOAD_N, dT_PL=DT_PL, alpha_PL=ALPHA_PL,
                n_tie=dict(collar_slave=len(s_collar_bot), boss_master=len(s_boss_top), nut_slave=len(s_nut_top),
                           ceiling_master=len(s_ceiling)),
                n_bc=dict(seat=int(len(n_seat)), shoulder=int(len(n_sh)), disc_od=int(len(n_od))),
                unit_cases=[dict(name=n, desc=d, kind=k, info=i) for n, d, k, p, i in unit_cases],
                sections=list(secs), echk=[int(x) for x in chk_e],
                frame="module: turntable axis x=y=0, slot along +x, z = CAD z",
                assumptions=["collar and nut tied to the insert (preloaded joint, no gapping, no slip; hand margins "
                             "2.0x / 3.4x, CHANGES.md item 3)", "pin body not in contact with the slot walls",
                             "preload by an axial thermal analogue on the shank, scaled to %g N" % PRELOAD_N,
                             "6800 outer-ring land r %.1f-%.1f" % SHOULDER_R,
                             "gear torque reacted tangentially on the disc OD R11 (PA-CF pocket)",
                             "threads not modelled (M3 bore smooth R1.35; tail/nut bonded)"])
    C.write_json(C.DECKS / (job + ".json"), meta)
    C.MESHES.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(C.MESHES / (job + ".npz"), nid=nid, X=X, **{"e_" + k: v[0] for k, v in els.items()},
                        **{"c_" + k: v[1] for k, v in els.items()})
    return meta


if __name__ == "__main__":
    args = sys.argv[1:]
    mode = None
    if args and args[0] in ("--pretension", "--thermal"):
        mode = args.pop(0)[2:]
    key = args[0]
    for lev in args[1:]:
        mt = build(key, lev, mode)
        print(mt["job"], "nodes", mt["n_nodes"], "elements", mt["n_elem"], "mesh %.1f s" % mt["mesh_s"],
              "ties", mt["n_tie"], "bc", mt["n_bc"])
        for k, v in mt["checks"].items():
            print("   %-6s V %.3f  min detJ %.3e  mid-node offset %.3f %s" % (
                k, v["volume"], v["min_detJ"], v["max_midnode_offset_rel"],
                ("mass %.3f g (CAD %.2f g)" % (v["mass_g"], v["mass_cad_g"])) if "mass_g" in v else ""))
        for u in mt["unit_cases"]:
            print("   %-4s %s" % (u["name"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in u["info"].items()}))
