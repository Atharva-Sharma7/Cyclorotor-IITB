"""Post-processing of the v21.3 CalculiX runs (27 Nov 2026): crank decks (all variants) and the clamped insert.

  python post_v213.py crank  crank_v213_L1 crank_v213_L2 crank_v213_L3      (one variant per call, coarse first)
  python post_v213.py insert insert213_e110_L1 insert213_e110_L2 ...         (one pre-set per call)
  python post_v213.py plot   <job>                                          (stress plot of the design case)

Uses the readers, stress recovery and critical-plane Goodman of post_ccx.py (self-tested there). Differences:
  * geometry of the read-out comes from the deck metadata (bore exit of the boss variants, bond top, tie rims);
  * every load case is evaluated: "design" = SF16_e14_n2505_mu0.09_a1, "bound" = the lowest factor over the
    10 written cases (crank: blade 4 for the bound, all blades for the design case);
  * crank-spar bond: tractions on the crank side of the bonded bore (peel = radial, shear = |(t_z, t_theta)|);
  * insert: the preload unit case PL is scaled to 1.2 kN from the shank section force and added as a constant;
    bearing pressure and gapping under the collar and the nut; pin bending above the collar; thread tail.
No value is read on a singular line: read-outs are listed at 0.25 / 0.5 / 1.0 mm from the bonded corners, the bond
ends and the tie rims, and their L1-L3 convergence is tabulated. Writes post_v213_<kind>_<variant>.json.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

import common as C
import post_ccx as P

CASES = sorted(p.name[len("per_blade_L115p08_"):-4] for p in P.LOADS.glob("per_blade_L115p08_*.csv"))
DESIGN = P.DESIGN
DISTS = (0.25, 0.5, 1.0)
BOND_ALLOW = 5.0           # MPa, the project's epoxy shear allowable (crank README section 2.3)


def load(job):
    base = job[:-3] if job.endswith("_it") else job        # iterative-solver runs share the deck's mesh and metadata
    m = np.load(C.MESHES / (base + ".npz"))
    meta = json.loads((C.DECKS / (base + ".json")).read_text())
    meta = dict(meta, job=job)
    frd = C.DECKS / (job + ".frd")
    if not frd.exists():
        raise SystemExit("PENDING: %s not found" % frd)
    steps = P.read_frd_disp(frd)
    names = [u["name"] for u in meta["unit_cases"]]
    assert len(steps) == len(names), (job, len(steps), names)
    nid = m["nid"]
    pos = np.full(int(nid.max()) + 1, -1, dtype=np.int64); pos[nid] = np.arange(len(nid))
    U = {}
    for nm, st in zip(names, steps):
        ids = np.fromiter(st.keys(), dtype=np.int64, count=len(st))
        vals = np.array(list(st.values()))
        keep = ids <= nid.max()               # a pre-tension section adds nodes that are not in the mesh file
        ids, vals = ids[keep], vals[keep]
        keep = pos[ids] >= 0
        u = np.zeros((len(nid), 3)); u[pos[ids[keep]]] = vals[keep]
        U[nm] = u
    return m, meta, pos, U


def node_stresses(m, pos, U, eset, mat, eps0_case=None, eps0=None, nodes=None):
    """Corner-averaged stresses of one material for every unit case -> ({case: (n, 6)}, ok mask)."""
    X = m["X"]
    conn = pos[m["c_" + eset]]
    if nodes is not None:                       # keep only elements touching the selected nodes
        keep = np.isin(conn[:, :4], nodes).any(1)
        conn = conn[keep]
    E, nu = C.MAT[mat]["E"], C.MAT[mat]["nu"]
    out, ok = {}, None
    for k, u in U.items():
        S_gp = P.stress_from_eps(P.recover(X, conn, u, E, nu), E, nu, eps0 if k == eps0_case else None)
        out[k], ok = P.corner_average(conn, S_gp, len(X))
    return out, ok


def goodman_hist(Sn, sel, coeffs, const, Se, Su, chunk=500):
    """Critical-plane Goodman over a load history, chunked over nodes.
    coeffs: {case: (nt,)}; const: (len(sel), 6) or None -> (n, sa, sm) per selected node."""
    n_all, sa_all, sm_all = [], [], []
    for i0 in range(0, len(sel), chunk):
        s = sel[i0:i0 + chunk]
        St = sum(np.asarray(c)[:, None, None] * Sn[k][s][None] for k, c in coeffs.items())
        if const is not None:
            St = St + const[i0:i0 + chunk][None]
        n, sa, sm = P.critical_plane(St, Se, Su)
        n_all.append(n); sa_all.append(sa); sm_all.append(sm)
    return np.concatenate(n_all), np.concatenate(sa_all), np.concatenate(sm_all)


FACES = np.array([[0, 1, 2], [0, 3, 1], [1, 3, 2], [2, 3, 0]])     # tet corner faces (CalculiX S1-S4)


def concave_edge_points(X, conn, min_angle=30.0, step=0.05):
    """Points (every `step` mm) along the concave (re-entrant) edges of the boundary of one part.
    conn: (nel, 10) node positions. A boundary edge shared by two boundary faces is concave when the second face
    rises above the first one's plane on its outward side and the normals differ by more than min_angle."""
    tet = conn[:, :4]
    f = tet[:, FACES].reshape(-1, 3)
    opp = tet[:, [3, 2, 0, 1]].reshape(-1)                  # the node not on each face
    key = np.sort(f, axis=1)
    _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    bf, bo = f[idx[cnt == 1]], opp[idx[cnt == 1]]
    a, b, c = X[bf[:, 0]], X[bf[:, 1]], X[bf[:, 2]]
    nrm = np.cross(b - a, c - a)
    nrm *= np.where(((X[bo] - a) * nrm).sum(1) > 0, -1.0, 1.0)[:, None]       # outward
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    edges = {}
    for fi, tri in enumerate(bf):
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            edges.setdefault((min(tri[i], tri[j]), max(tri[i], tri[j])), []).append((fi, tri[k]))
    pts = []
    cosmin = math.cos(math.radians(min_angle))
    for (p, q), fl in edges.items():
        if len(fl) != 2:
            continue
        (f1, k1), (f2, k2) = fl
        if (nrm[f1] * nrm[f2]).sum() > cosmin:
            continue
        if ((X[k2] - X[p]) * nrm[f1]).sum() <= 0:          # convex
            continue
        L = np.linalg.norm(X[q] - X[p])
        t = np.linspace(0.0, 1.0, max(2, int(math.ceil(L / step)) + 1))
        pts.append(X[p][None] + t[:, None] * (X[q] - X[p])[None])
    return np.concatenate(pts) if pts else np.zeros((0, 3))


def dist_to_points(Xq, P_):
    from scipy.spatial import cKDTree
    if not len(P_):
        return np.full(len(Xq), np.inf)
    return cKDTree(P_).query(Xq)[0]


def max_deflection(U, coeffs, const_u, nodes, chunk=24):
    """Largest |u| over a load history (coeffs: {case: (nt,)}) at the given node positions -> (mm, node position)."""
    keys = [k for k in coeffs if k in U]
    Ck = np.stack([np.asarray(coeffs[k], float) for k in keys], 1)
    Uk = np.stack([U[k][nodes] for k in keys], 0)
    best, where = 0.0, nodes[0]
    for t0 in range(0, len(Ck), chunk):
        Ut = np.einsum("tk,knd->tnd", Ck[t0:t0 + chunk], Uk)
        if const_u is not None:
            Ut = Ut + const_u[nodes][None]
        mag = np.linalg.norm(Ut, axis=2)
        i = np.unravel_index(int(mag.argmax()), mag.shape)
        if mag[i] > best:
            best, where = float(mag[i]), nodes[i[1]]
    return best, where


def readout(n, sa, sm, X, sel, dist, extra=None):
    rows = {}
    for d in (0.0,) + DISTS:
        msk = np.ones(len(sel), bool) if d == 0.0 else dist >= d - 1e-9
        if extra is not None:
            msk &= extra
        if not msk.any():
            continue
        i = int(np.argmin(np.where(msk, n, np.inf)))
        rows["%.2f" % d] = dict(n=float(n[i]), sa=float(sa[i]), sm=float(sm[i]), at=X[sel][i].round(3).tolist())
    return rows


# =============================================================================================== crank
def post_crank(jobs):
    import hand_checks as H
    res = {}
    for job in jobs:
        m, meta, pos, U = load(job)
        X = m["X"]
        g = meta.get("geometry", dict(z_bore_exit=C.Z_CRANK_BOT, z_bond_top=C.Z_CRANK_TOP, z_crank_bot=C.Z_CRANK_BOT,
                                      z_crank_top=C.Z_CRANK_TOP, pin="v213"))
        zbe, zbt, zcb, zct = g["z_bore_exit"], g["z_bond_top"], g["z_crank_bot"], g["z_crank_top"]
        variant = meta["variant"]
        # press-fit superposition only where the press-fit case is reliable: SPOOLES runs (the iterative solver stops
        # the thermal press-fit step far too early, compare_solvers_crank_v213_L1.json)
        fits = (0.0, 1.2, 2.0) if variant in ("v213", "v212") and not job.endswith("_it") else (0.0,)
        blades = sorted(int(u["name"][1]) for u in meta["unit_cases"] if u["name"][0] == "B" and u["name"].endswith("X"))
        xp = C.CRANK_L
        rp = np.hypot(X[:, 0] - xp, X[:, 1])
        rs = np.hypot(X[:, 0], X[:, 1])
        # singular features: the two bonded-corner circles of the pin bore (bore exit at the chamfer top; top face),
        # the two ends of the crank-spar bond, and every concave (unfilleted) edge of the crank (boss and hub roots)
        d_corner = np.minimum.reduce([np.hypot(rp - C.PIN_R, X[:, 2] - (zbe + C.CHAMFER)),
                                      np.hypot(rp - C.PIN_R, X[:, 2] - zct),
                                      np.hypot(rs - C.SPAR_BORE_R, X[:, 2] - zcb),
                                      np.hypot(rs - C.SPAR_BORE_R, X[:, 2] - zbt)])
        cep = concave_edge_points(X, pos[m["c_ECRANK"]])
        d_corner = np.minimum(d_corner, dist_to_points(X, cep))
        near = np.nonzero(((rp < 6.0) & (X[:, 2] > zbe - 4.0)) | (rs < 7.5))[0]
        out = dict(job=job, variant=variant, geometry=g, rows=[])
        eps_pf = np.array([C.ALPHA_PF * C.DT_PF, C.ALPHA_PF * C.DT_PF, 0, 0, 0, 0])
        for eset, mat, se_key in (("ECRANK", "AL7075", "AL7075_bending"), ("EPIN", "STEEL", "STEEL_pin")):
            Sn, ok = node_stresses(m, pos, U, eset, mat, "PF", eps_pf if eset == "EPIN" else None, nodes=near)
            sel = near[ok[near]]
            S = H.SE[se_key]
            for case in CASES:
                for b in (blades if case == DESIGN else [max(blades)]):
                    az, co = P.crank_coeffs(case, b)
                    co = {k: v for k, v in co.items() if k in Sn}
                    for fs in fits:
                        const = fs * Sn["PF"][sel] if fs else None
                        n, sa, sm = goodman_hist(Sn, sel, co, const, S["Se"], S["Su"])
                        out["rows"].append(dict(part=eset, case=case, blade=b, fit_x10um=fs,
                                                readout=readout(n, sa, sm, X, sel, d_corner[sel])))
                        if case == DESIGN and b == max(blades) and fs == fits[0]:
                            np.savez_compressed(C.HERE / ("post_v213_%s_%s_design.npz" % (job, eset)), X=X[sel], n=n,
                                                sa=sa, sm=sm, d=d_corner[sel])
        # largest deflection of crank + pin over the design revolution (each blade, slip fit)
        cp_nodes = np.unique(np.concatenate([pos[m["c_ECRANK"]][:, :4].ravel(), pos[m["c_EPIN"]][:, :4].ravel()]))
        out["max_deflection_mm"] = {}
        for b in blades:
            az, co = P.crank_coeffs(DESIGN, b)
            dm, at = max_deflection(U, co, None, cp_nodes)
            out["max_deflection_mm"]["blade%d" % b] = dict(value=dm, at=X[at].round(3).tolist())
        # crank-spar bond: tractions on the crank side at the shared nodes of the bonded bore
        ci = np.unique(pos[m["c_ECRANK"]][:, :4]); si = np.unique(pos[m["c_ESPAR"]][:, :4])
        bond = np.intersect1d(ci, si)
        bond = bond[(np.abs(rs[bond] - C.SPAR_BORE_R) < 1e-3) & (X[bond, 2] > zcb - 1e-6) & (X[bond, 2] < zbt + 1e-6)]
        Sb, okb = node_stresses(m, pos, U, "ECRANK", "AL7075", nodes=bond)
        bond = bond[okb[bond]]
        nr = np.stack([X[bond, 0] / rs[bond], X[bond, 1] / rs[bond], 0 * rs[bond]], 1)
        nt = np.stack([-nr[:, 1], nr[:, 0], 0 * rs[bond]], 1)
        ez = np.tile([0.0, 0.0, 1.0], (len(bond), 1))

        def traction(S6):           # (n, 6) [xx yy zz xy xz yz] -> (n, 3) sigma . n_r
            sx, sy, sz, txy, txz, tyz = S6.T
            return np.stack([sx * nr[:, 0] + txy * nr[:, 1], txy * nr[:, 0] + sy * nr[:, 1],
                             txz * nr[:, 0] + tyz * nr[:, 1]], 1)
        Tb = {k: traction(v[bond]) for k, v in Sb.items()}
        d_end = np.minimum(np.abs(X[bond, 2] - zcb), np.abs(X[bond, 2] - zbt))
        # tributary area of each bond node, from the spar's element faces on the bonded surface (corner nodes)
        sp_conn = pos[m["c_ESPAR"]][:, :4]
        in_bond = np.zeros(len(X), bool); in_bond[bond] = True
        tri = sp_conn[:, FACES].reshape(-1, 3)
        tri = tri[in_bond[tri].all(1)]
        tri = np.unique(np.sort(tri, axis=1), axis=0)
        a_ = 0.5 * np.linalg.norm(np.cross(X[tri[:, 1]] - X[tri[:, 0]], X[tri[:, 2]] - X[tri[:, 0]]), axis=1)
        w_node = np.zeros(len(X)); np.add.at(w_node, tri.ravel(), np.repeat(a_ / 3.0, 3))
        w = w_node[bond]
        out_area = float(w.sum())                    # check against 2 pi r L
        bond_rows = []
        for case in CASES:
            for b in (blades if case == DESIGN else [max(blades)]):
                az, co = P.crank_coeffs(case, b)
                Th = sum(np.asarray(c)[:, None, None] * Tb[k][None] for k, c in co.items() if k in Tb)   # (nt, n, 3)
                peel = (Th * nr[None]).sum(-1)
                shear = np.hypot((Th * nt[None]).sum(-1), (Th * ez[None]).sum(-1))
                r = {}
                for d in (0.0,) + DISTS:
                    msk = d_end >= d - 1e-9
                    if msk.any():
                        r["%.2f" % d] = dict(shear_max=float(shear[:, msk].max()), peel_max=float(peel[:, msk].max()),
                                             factor_shear=float(BOND_ALLOW / shear[:, msk].max()))
                r["mean_shear_max_over_rev"] = float(shear.mean(1).max())          # plain node mean (end-biased)
                r["area_mean_shear_max_over_rev"] = float((shear * w[None]).sum(1).max() / w.sum())
                r["area_mean_peel_max_over_rev"] = float((np.maximum(peel, 0) * w[None]).sum(1).max() / w.sum())
                r["factor_area_mean_shear"] = BOND_ALLOW / r["area_mean_shear_max_over_rev"]
                bond_rows.append(dict(case=case, blade=b, readout=r))
        out["bond"] = dict(n_nodes=int(len(bond)), length=zbt - zcb, area_fe=out_area,
                           area_exact=2 * math.pi * C.SPAR_BORE_R * (zbt - zcb), rows=bond_rows)
        res[job] = out
    tag = res[jobs[0]]["variant"]
    path = C.HERE / ("post_v213_crank_%s.json" % tag)
    merged = json.loads(path.read_text()) if path.exists() else {}   # keep the other mesh levels' entries
    merged.update(res)
    C.write_json(path, merged)
    summarise_crank(res)
    return res


def summarise_crank(res):
    for job, out in res.items():
        print("==", job)
        for part in ("ECRANK", "EPIN"):
            rows = [r for r in out["rows"] if r["part"] == part]
            for fs in sorted(set(r["fit_x10um"] for r in rows)):
                dz = [r for r in rows if r["fit_x10um"] == fs and r["case"] == DESIGN]
                bd = [r for r in rows if r["fit_x10um"] == fs]
                line = []
                for d in ("0.25", "0.50", "1.00"):
                    nd = min(r["readout"][d]["n"] for r in dz if d in r["readout"])
                    nb = min(r["readout"][d]["n"] for r in bd if d in r["readout"])
                    line.append("d>=%s: %.2f / %.2f" % (d, nd, nb))
                print("  %-6s fit %.1f  design / bound  %s" % (part, fs, "   ".join(line)))
        for d in ("0.25", "0.50", "1.00"):
            dz = [r["readout"][d] for r in out["bond"]["rows"] if r["case"] == DESIGN and d in r["readout"]]
            bd = [r["readout"][d] for r in out["bond"]["rows"] if d in r["readout"]]
            if d == "0.25":
                am = [r["readout"]["area_mean_shear_max_over_rev"] for r in out["bond"]["rows"]]
                amd = [r["readout"]["area_mean_shear_max_over_rev"] for r in out["bond"]["rows"] if r["case"] == DESIGN]
                print("  bond area-weighted mean shear (max over the revolution) %.2f / %.2f MPa, factor %.2f / %.2f on %g MPa"
                      " (bond area FE %.1f, exact %.1f mm2)" % (max(amd), max(am), BOND_ALLOW / max(amd),
                                                                 BOND_ALLOW / max(am), BOND_ALLOW, out["bond"]["area_fe"],
                                                                 out["bond"]["area_exact"]))
            print("  bond d>=%s: shear max %.2f / %.2f MPa, factor %.2f / %.2f, peel max %.1f / %.1f MPa" % (
                d, max(x["shear_max"] for x in dz), max(x["shear_max"] for x in bd),
                min(x["factor_shear"] for x in dz), min(x["factor_shear"] for x in bd),
                max(x["peel_max"] for x in dz), max(x["peel_max"] for x in bd)))


# =============================================================================================== insert
def dat_section_forces(path, name):
    """Per step, from the .dat *SECTION PRINT block 'statistics for surface set NAME':
    [area, normal force (+ = tension), shear force, torque, bending moment] (CalculiX 2.21 layout)."""
    out, state = [], 0
    for line in Path(path).read_text(errors="replace").splitlines():
        low = line.lower().strip()
        if low.startswith("statistics for surface set"):
            state = 1 if low.split()[4] == name.lower() else 0
            continue
        if state == 1 and low.startswith("area, normal force"):
            state = 2
            continue
        if state == 2 and low:
            out.append([float(v) for v in low.split()[:5]])
            state = 0
    return np.array(out)


def post_insert(jobs, rods_only=False):
    """rods_only: no preload (the rod-load and set-screw cases only), for the L1-L2 convergence of decks whose
    preload step cannot be used (iterative solver / leaky pre-tension section)."""
    import hand_checks as H
    res = {}
    for job in jobs:
        m, meta, pos, U = load(job)
        X = m["X"]
        z = meta["z"]; e = meta["e_set"]
        names = [u["name"] for u in meta["unit_cases"]]
        # preload scale from the shank section (step PL), checked against the integrated shank stress below
        ipl = names.index("PL")
        mode = meta.get("preload_mode", "thermal")
        if rods_only:
            s_pl, F_pl_unit = 0.0, float("nan")
        elif mode == "thermal":
            secs = dat_section_forces(C.DECKS / (job + ".dat"), "SSHANK")
            assert len(secs) == len(names), (len(secs), len(names))
            F_pl_unit = secs[ipl][1]                 # normal force in the shank, + = tension
            assert F_pl_unit > 0, F_pl_unit
            s_pl = meta["preload_N"] / F_pl_unit
        else:                                        # pre-tension: the preload is applied as it is
            secs = dat_section_forces(C.DECKS / (job + ".dat"), "SBOSSPIN")
            F_pl_unit = secs[ipl][1] if len(secs) == len(names) else float("nan")
            s_pl = 1.0
        sec_all = {nm: dat_section_forces(C.DECKS / (job + ".dat"), nm).tolist() for nm in meta["sections"]}
        re_ = np.hypot(X[:, 0] - e, X[:, 1])
        d_col = np.hypot(re_ - meta["collar_r"], X[:, 2] - z["boss_top"])
        h = meta["nut_s"] / 2
        dx, dy = np.abs(X[:, 0] - e), np.abs(X[:, 1])
        inside = (dx <= h) & (dy <= h)
        d_in = np.minimum(h - dx, h - dy)
        d_out = np.hypot(np.maximum(dx - h, 0), np.maximum(dy - h, 0))
        d_nut = np.hypot(np.where(inside, d_in, d_out), X[:, 2] - z["ceiling"])
        out = dict(job=job, e=e, preload_scale=s_pl, F_shank_unit=F_pl_unit, sections=sec_all,
                   section_columns=["area", "normal force (+ tension)", "shear force", "torque", "bending moment"],
                   unit_case_names=names, rows=[])
        # ---- 6061 insert
        ins_nodes = np.unique(pos[m["c_EINS"]][:, :4])
        Sn, ok = node_stresses(m, pos, U, "EINS", "AL6061", nodes=ins_nodes)
        sel = ins_nodes[ok[ins_nodes]]
        S = H.SE["AL6061"]
        # singular features: tie rims (collar, nut), every concave (unfilleted) edge of the insert, the supports
        rr = np.hypot(X[:, 0], X[:, 1]); tz = z["ttz"]
        bc = ((np.abs(rr - C.TTB_RO) < 1e-4) & (X[:, 2] < tz + 1e-6) & (X[:, 2] > tz - C.TTB_W)) \
            | ((np.abs(X[:, 2] - tz) < 1e-6) & (rr > 8.2 - 1e-6) & (rr < 9.5 + 1e-6)) \
            | ((np.abs(rr - C.INS_RO) < 1e-4) & (X[:, 2] > tz - 1e-6) & (X[:, 2] < tz + C.TT_T + 1e-6)
               & (np.abs(X[:, 1]) > C.INS_WEB / 2 + 1e-3))
        bc[np.setdiff1d(np.arange(len(X)), ins_nodes)] = False
        cep = concave_edge_points(X, pos[m["c_EINS"]])
        # the inner boundaries of the tied areas: the slot outline (stadium x 10..16, half-width 2) where it runs
        # under the collar (boss top) and under the nut (channel ceiling)
        th = np.linspace(-math.pi / 2, math.pi / 2, 64)
        xs = np.linspace(C.ECC_SLOT[0], C.ECC_SLOT[1], 121)
        outline = np.concatenate([np.stack([xs, np.full_like(xs, C.EPIN_R)], 1), np.stack([xs, np.full_like(xs, -C.EPIN_R)], 1),
                                  np.stack([C.ECC_SLOT[1] + C.EPIN_R * np.cos(th), C.EPIN_R * np.sin(th)], 1),
                                  np.stack([C.ECC_SLOT[0] - C.EPIN_R * np.cos(th), C.EPIN_R * np.sin(th)], 1)])
        tie_in = []
        for zz, inside_fp in ((z["boss_top"], lambda p: np.hypot(p[:, 0] - e, p[:, 1]) <= meta["collar_r"]),
                              (z["ceiling"], lambda p: (np.abs(p[:, 0] - e) <= h) & (np.abs(p[:, 1]) <= h))):
            o = outline[inside_fp(outline)]
            tie_in.append(np.column_stack([o, np.full(len(o), zz)]))
        cep = np.concatenate([cep] + tie_in)
        d_cc = dist_to_points(X[sel], cep)
        d_bc = dist_to_points(X[sel], X[bc])
        dist = np.minimum.reduce([d_col[sel], d_nut[sel], d_cc, d_bc])
        out["n_concave_edge_points"] = int(len(cep))
        const = s_pl * Sn["PL"][sel]
        for case in CASES:
            for via_stop in (False, True):
                ang, co = P.insert_coeffs(case, via_stop)
                n, sa, sm = goodman_hist(Sn, sel, co, const, S["Se"], S["Su"])
                out["rows"].append(dict(part="EINS", case=case, via_stop=via_stop, readout=readout(n, sa, sm, X, sel, dist)))
                if case == DESIGN and not via_stop:
                    np.savez_compressed(C.HERE / ("post_v213_%s_EINS_design.npz" % job), X=X[sel], n=n, sa=sa, sm=sm,
                                        d=dist)
        # largest deflection of the pin and insert over the design revolution, preload included
        all_nodes = np.unique(np.concatenate([pos[m["c_" + k]][:, :4].ravel() for k in ("EINS", "EPIN", "EPINPL", "ENUT")]))
        ang, co = P.insert_coeffs(DESIGN, True)
        dm, at = max_deflection(U, co, s_pl * U["PL"], all_nodes)
        out["max_deflection_mm"] = dict(value=dm, at=X[at].round(3).tolist(), note="preload + design history, along-slot force through the stop")
        # static: von Mises under preload + the peak design load, at the read-out distances
        # bearing pressure and gapping (insert side, sigma_zz) under the collar and the nut
        top = sel[(np.abs(X[sel, 2] - z["boss_top"]) < 1e-6) & (re_[sel] <= meta["collar_r"]) & (np.abs(X[sel, 1]) >= C.EPIN_R)]
        ceil = sel[(np.abs(X[sel, 2] - z["ceiling"]) < 1e-6) & (dx[sel] <= h) & (dy[sel] <= h) & (dy[sel] >= C.EPIN_R)]
        idx = {n_: i for i, n_ in enumerate(sel)}
        press = {}
        for nm_, nodes_, dd in (("collar", top, d_col), ("nut", ceil, d_nut)):
            ii = np.array([idx[n_] for n_ in nodes_])
            szz_pl = s_pl * Sn["PL"][sel][ii, 2]
            r_ = dict(n_nodes=int(len(ii)), preload_only=dict(min=float(szz_pl.min()), mean=float(szz_pl.mean())))
            worst = -np.inf
            for case in CASES:
                ang, co = P.insert_coeffs(case, True)
                szz = szz_pl[None] + sum(np.asarray(c)[:, None] * Sn[k][sel][ii, 2][None] for k, c in co.items())
                for d in DISTS:
                    msk = dd[nodes_] >= d
                    if msk.any():
                        r_.setdefault("max_szz_over_rev_d%.2f" % d, {})[case] = float(szz[:, msk].max())
                        r_.setdefault("min_szz_over_rev_d%.2f" % d, {})[case] = float(szz[:, msk].min())
                worst = max(worst, float(szz.max()))
            r_["max_szz_anywhere_any_case"] = worst
            press[nm_] = r_
        out["pressure"] = press
        if rods_only:
            res[job] = out
            continue
        # ---- pin: bending above the collar and the thread tail
        pin_nodes = np.unique(np.concatenate([pos[m["c_EPIN"]][:, :4].ravel(), pos[m["c_EPINPL"]][:, :4].ravel()]))
        eps_pl = np.array([0, 0, meta["alpha_PL"] * meta["dT_PL"], 0, 0, 0]) if mode == "thermal" else None
        Sp, okp = node_stresses(m, pos, U, "EPIN", "STEEL", nodes=pin_nodes)
        Spl, okpl = node_stresses(m, pos, U, "EPINPL", "STEEL", "PL", eps_pl, nodes=pin_nodes)
        Ssteel = H.SE["STEEL_pin"]
        for label, nodes_, dfun, src in (
                ("pin above collar", pin_nodes[okp[pin_nodes] & (X[pin_nodes, 2] >= z["collar_top"] - 1e-6)
                                               & (X[pin_nodes, 2] < z["collar_top"] + 2.0)],
                 lambda s: np.hypot(re_[s] - C.EPIN_R, X[s, 2] - z["collar_top"]), Sp),
                ("thread tail", pin_nodes[okp[pin_nodes] & (X[pin_nodes, 2] < z["ceiling"] - 1e-6)],
                 lambda s: np.minimum(np.abs(X[s, 2] - z["ceiling"]), np.abs(X[s, 2] - z["nut_bottom"])), Sp),
                ("shank", pin_nodes[okpl[pin_nodes]],
                 lambda s: np.minimum.reduce([np.abs(X[s, 2] - z["ceiling"]), np.abs(X[s, 2] - z["boss_top"]),
                                              # the pre-tension cut (duplicated nodes) is not read either
                                              np.abs(X[s, 2] - z["shank_mid"]) if mode == "pretension"
                                              else np.full(len(s), np.inf)]), Spl)):
            if not len(nodes_):
                continue
            const = s_pl * src["PL"][nodes_]
            for case in CASES:
                ang, co = P.insert_coeffs(case, True)
                n, sa, sm = goodman_hist(src, nodes_, co, const, Ssteel["Se"], Ssteel["Su"])
                out["rows"].append(dict(part=label, case=case, via_stop=True,
                                        readout=readout(n, sa, sm, X, nodes_, dfun(nodes_))))
        res[job] = out
    C.write_json(C.HERE / ("post_v213_insert_%s%s.json" % (jobs[0], "_rodsonly" if rods_only else "")), res)
    summarise_insert(res)
    return res


def summarise_insert(res):
    for job, out in res.items():
        print("== %s  preload scale %.4g (unit shank force %.4g N)" % (job, out["preload_scale"], out["F_shank_unit"]))
        for part in ("EINS", "pin above collar", "shank", "thread tail"):
            rows = [r for r in out["rows"] if r["part"] == part]
            if not rows:
                continue
            for vs in sorted(set(r["via_stop"] for r in rows)):
                dz = [r for r in rows if r["via_stop"] == vs and r["case"] == DESIGN]
                bd = [r for r in rows if r["via_stop"] == vs]
                line = []
                for d in ("0.00", "0.25", "0.50", "1.00"):
                    if all(d in r["readout"] for r in bd):
                        line.append("d>=%s: %.2f / %.2f" % (d, min(r["readout"][d]["n"] for r in dz),
                                                            min(r["readout"][d]["n"] for r in bd)))
                print("  %-17s stop=%d design / bound  %s" % (part, vs, "   ".join(line)))
        for k, v in out["pressure"].items():
            print("  %s: preload-only sigma_zz min %.0f mean %.0f MPa; max sigma_zz over all cases %.1f MPa" % (
                k, v["preload_only"]["min"], v["preload_only"]["mean"], v["max_szz_anywhere_any_case"]))


def contact_check(jobs):
    """Clamp contact (insert side) under the collar and the nut: area-weighted share of the contact in tension at the
    worst instant (preload + every case, along-slot force through the stop or not), and the least compressive normal
    stress at >= 0.25 / 0.5 / 1.0 mm from BOTH edges of the contact (the outer rim and the slot edge it runs over)."""
    out = {}
    for job in jobs:
        m, meta, pos, U = load(job)
        X = m["X"]; z = meta["z"]; e = meta["e_set"]; h = meta["nut_s"] / 2
        names = [u["name"] for u in meta["unit_cases"]]
        secs = dat_section_forces(C.DECKS / (job + ".dat"), "SSHANK")
        s_pl = meta["preload_N"] / secs[names.index("PL")][1]
        connI = pos[m["c_EINS"]][:, :4]
        re_ = np.hypot(X[:, 0] - e, X[:, 1])
        # distance to the slot outline (stadium x 10..16, half-width 2) in plan
        xc = np.clip(X[:, 0], C.ECC_SLOT[0], C.ECC_SLOT[1])
        d_slot = np.abs(np.hypot(X[:, 0] - xc, X[:, 1]) - C.EPIN_R)
        res = {}
        for nm_, zz, inside, d_rim in (
                ("collar", z["boss_top"], lambda P: np.hypot(P[:, 0] - e, P[:, 1]) <= meta["collar_r"] + 1e-6,
                 np.abs(re_ - meta["collar_r"])),
                ("nut", z["ceiling"], lambda P: (np.abs(P[:, 0] - e) <= h + 1e-6) & (np.abs(P[:, 1]) <= h + 1e-6),
                 np.minimum(np.abs(np.abs(X[:, 0] - e) - h), np.abs(np.abs(X[:, 1]) - h)))):
            tri = connI[:, FACES].reshape(-1, 3)
            on = (np.abs(X[tri, 2] - zz) < 1e-6).all(1)
            tri = tri[on]
            cen = X[tri].mean(1)
            tri = tri[inside(cen) & (np.hypot(np.clip(cen[:, 0], C.ECC_SLOT[0], C.ECC_SLOT[1]) - cen[:, 0], cen[:, 1]) >= C.EPIN_R)]
            tri = np.unique(np.sort(tri, axis=1), axis=0)
            area = 0.5 * np.linalg.norm(np.cross(X[tri[:, 1]] - X[tri[:, 0]], X[tri[:, 2]] - X[tri[:, 0]]), axis=1)
            nodes = np.unique(tri)
            w = np.zeros(len(X)); np.add.at(w, tri.ravel(), np.repeat(area / 3, 3)); w = w[nodes]
            Sn, ok = node_stresses(m, pos, U, "EINS", "AL6061", nodes=nodes)
            szz = {k: v[nodes, 2] for k, v in Sn.items()}
            worst_frac, worst_min = 0.0, {}
            dd = np.minimum(d_rim[nodes], d_slot[nodes])
            for case in CASES:
                for via in (False, True):
                    ang, co = P.insert_coeffs(case, via)
                    h_ = s_pl * szz["PL"][None] + sum(np.asarray(c)[:, None] * szz[k][None] for k, c in co.items())
                    frac = ((h_ > 0) * w[None]).sum(1) / w.sum()
                    worst_frac = max(worst_frac, float(frac.max()))
                    for d in (0.25, 0.5, 1.0):
                        msk = dd >= d
                        if msk.any():
                            worst_min[d] = max(worst_min.get(d, -1e9), float(h_[:, msk].max()))
            res[nm_] = dict(contact_area_mm2=float(w.sum()), preload_mean_MPa=float((s_pl * szz["PL"] * w).sum() / w.sum()),
                            worst_tension_area_share=worst_frac,
                            least_compressive_MPa={"%.2f" % d: v for d, v in worst_min.items()})
            print("%s %s: contact %.1f mm2, preload mean %.0f MPa, largest share in tension %.1f %%, least compressive"
                  " at >= 0.25/0.5/1.0 mm from both edges %s MPa" % (job, nm_, w.sum(), res[nm_]["preload_mean_MPa"],
                                                                    100 * worst_frac, [round(v, 1) for v in worst_min.values()]))
        out[job] = res
    C.write_json(C.HERE / "post_v213_contact.json", out)
    return out


def plot(job, title, out_png, dmin=0.5):
    """Stress plot of the design case: critical-plane Goodman factor at the nodes (design load history, blade 4 /
    slip fit for the crank; preload + rod loads for the insert), on section views; the star marks the lowest factor
    at least dmin from every singular line (the read-out point)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    parts = sorted(C.HERE.glob("post_v213_%s_*_design.npz" % job))
    assert parts, job
    data = {p.stem.split("_")[-2]: np.load(p) for p in parts}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    vmax = 6.0
    if "EINS" in data:
        # both views pass through the read-out point (lowest factor at least dmin from every singular line)
        d = data["EINS"]; X = d["X"]
        k0 = int(np.argmin(np.where(d["d"] >= dmin, d["n"], np.inf)))
        x0, y0, z0 = X[k0]
        views = [("plan at z %.1f (0.5 mm slab through the star)" % z0, np.abs(X[:, 2] - z0) < 0.25, 0, 1,
                  "x (mm, slot axis)", "y (mm)"),
                 ("section at y %.1f (0.5 mm slab through the star)" % y0, np.abs(X[:, 1] - y0) < 0.25, 0, 2,
                  "x (mm)", "z (mm)")]
        sets = [("EINS", d)]
    else:
        views = [("section y = 0 through crank and pin", None, 0, 2, "x (mm, along the crank)", "z (mm)"),
                 ("bore exit, view from below", None, 0, 1, "x (mm)", "y (mm)")]
        sets = [(k, data[k]) for k in ("ECRANK", "EPIN") if k in data]
    sc = None
    for ax, (ttl, msk_fn, i, j, xl, yl) in zip(axes, views):
        for k, d in sets:
            X = d["X"]
            if msk_fn is None:
                msk = (np.abs(X[:, 1]) < 0.3) if ax is axes[0] else (X[:, 2] < X[:, 2].min() + 1.0 + 6.0) & (np.abs(X[:, 0] - C.CRANK_L) < 6)
            else:
                msk = msk_fn
            ok = d["d"] >= dmin
            near, far = msk & ~ok, msk & ok      # grey: nearer than dmin to a singular line, not read
            ax.scatter(X[near, i], X[near, j], c="0.82", s=4)
            sc = ax.scatter(X[far, i], X[far, j], c=np.minimum(d["n"][far], vmax), s=6, cmap="viridis", vmin=0, vmax=vmax)
            if ok.any():
                kmin = np.argmin(np.where(ok, d["n"], np.inf))
                ax.plot(X[kmin, i], X[kmin, j], "r*", ms=12)
                ax.annotate("%s n = %.2f" % (k, d["n"][kmin]), (X[kmin, i], X[kmin, j]), xytext=(6, 6),
                            textcoords="offset points", color="red", fontsize=8)
        ax.set_title(ttl, fontsize=10); ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_aspect("equal", "datalim")
        if "EINS" not in data and ax is axes[0]:            # crank: zoom on the pin bore and the free pin span
            ax.set_xlim(19.0, 31.0); ax.set_ylim(-26.0, -13.0)
    cb = fig.colorbar(sc, ax=axes, shrink=0.85)
    cb.set_label("Goodman factor, critical plane (clipped at %g)" % vmax)
    fig.suptitle(title, fontsize=11)
    fig.text(0.01, -0.03, "Grey: nodes within %g mm of a singular line (bonded or tied edges, unfilleted concave "
             "edges, supports), not read. Star: lowest factor at least %g mm from them." % (dmin, dmin), fontsize=8)
    fig.savefig(out_png, dpi=150, bbox_inches="tight")
    print("wrote", out_png)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "crank":
        post_crank(sys.argv[2:])
    elif cmd == "insert":
        post_insert(sys.argv[2:])
    elif cmd == "contact":
        contact_check(sys.argv[2:])
    elif cmd == "insert-rods":
        post_insert(sys.argv[2:], rods_only=True)
    elif cmd == "plot":
        plot(sys.argv[2], sys.argv[3], sys.argv[4])
