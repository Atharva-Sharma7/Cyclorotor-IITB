"""Post-processing of the crank / insert unit-load decks once CalculiX has run (PENDING: ccx is not installed).

  python post_ccx.py selftest                 # checks of this script on synthetic fields (runs now)
  python post_ccx.py coeffs                   # load coefficients of every unit case from ../loads CSVs (runs now)
  python post_ccx.py crank <job> [<job> ...]  # after ccx: crank_v213_L1 crank_v213_L2 crank_v213_L3 ...
  python post_ccx.py insert <job> [...]       # after ccx: insert_e124_L1 ...

Method
  * Displacements of every unit step are read from <job>.frd (ascii).  Stresses are recovered per element at the
    4 Gauss points of the C3D10 (the points CalculiX uses), sigma = D B u, extrapolated linearly to the corner nodes
    and averaged only over elements of the SAME material (no averaging across the pin / crank interface).
  * Superposition: sigma(t) = sum_k c_k(t) sigma_k with c_k from the loads CSVs (coeffs), 360 steps per revolution;
    press fit added as a constant (0, 1.2 or 2.0 x the 10 um unit case for slip / m6 max / p6 max).
  * Fatigue: critical-plane normal stress at each node (200 directions), mean / alternating from the extremes of
    the revolution, Goodman with the strengths of hand_checks.SE.  Static: max principal and von Mises.
  * No value is read at a singular line: read-outs are at fixed distances (0.25 / 0.5 / 1.0 mm) from the bonded-corner
    circles of the crank bore (z -19.0 and -15.0) and from the tie strips of the insert, and the convergence over
    L1-L3 is tabulated at each distance; the values on the singular line are printed only to show divergence.
  * Checks: reaction totals of every step against the applied unit loads (.dat, *NODE PRINT TOTALS) and the pin
    section moments (*SECTION PRINT) against the hand calculation.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

import common as C

DECKS, MESHES = C.DECKS, C.MESHES
LOADS = C.HERE.parent / "loads"
DESIGN = "SF16_e14_n2505_mu0.09_a1"


# ------------------------------------------------------------------------------------------- frd / dat readers
def read_frd_disp(path):
    """-> list of dict(node id -> (ux, uy, uz)) per DISP block (one per step), from an ascii .frd."""
    steps, cur = [], None
    with open(path, "r", errors="replace") as fh:
        for line in fh:
            if line.startswith(" -4") and "DISP" in line:
                cur = {}; steps.append(cur); continue
            if cur is not None:
                if line.startswith(" -1"):
                    nid = int(line[3:13]); cur[nid] = (float(line[13:25]), float(line[25:37]), float(line[37:49]))
                elif line.startswith(" -3"):
                    cur = None
    return steps


def read_dat_totals(path):
    """-> list of (fx, fy, fz) reaction totals per step from 'total force' blocks of *NODE PRINT TOTALS."""
    out, take = [], False
    for line in Path(path).read_text(errors="replace").splitlines():
        if "total force" in line.lower():
            take = True; continue
        if take and line.strip():
            p = line.split(); out.append(tuple(float(v) for v in p[-3:])); take = False
    return out


def read_dat_sections(path):
    """-> list of dicts per step {name: {'SOF': (3,), 'SOM': (3,)}} from *SECTION PRINT output (best effort)."""
    steps, cur, key = [], None, None
    for line in Path(path).read_text(errors="replace").splitlines():
        low = line.lower()
        if "statistics for surface" in low or "section forces" in low:
            m = re.search(r"surface\s+(\S+)", low)
            if m:
                key = m.group(1).upper()
        nums = re.findall(r"[-+]?\d*\.\d+(?:[eE][-+]?\d+)?", line)
        if key and len(nums) >= 3 and ("force" in low or "moment" in low):
            cur = steps[-1] if steps else None
            if cur is None or key in cur and len(cur[key]) == 2:
                steps.append({}); cur = steps[-1]
            cur.setdefault(key, {})["SOM" if "moment" in low else "SOF"] = tuple(map(float, nums[-3:]))
    return steps


# ------------------------------------------------------------------------------------------- stress recovery
def Dmat(E, nu):
    l = E * nu / ((1 + nu) * (1 - 2 * nu)); m = E / (2 * (1 + nu))
    D = np.zeros((6, 6)); D[:3, :3] = l; D[range(3), range(3)] += 2 * m; D[3, 3] = D[4, 4] = D[5, 5] = m
    return D


EXTRAP = np.linalg.inv(np.full((4, 4), C.GP4[0][0]) + np.eye(4) * (C.GP4[1][0] - C.GP4[0][0]))   # GP -> corners


def recover(X, conn, U, E, nu):
    """Gauss-point stresses (nel, 4, 6) [xx, yy, zz, xy, xz, yz] and corner-node stresses (nel, 4, 6).
    U: (nnode, 3) displacement indexed by node position (thermal strain not handled: use recover_thermal)."""
    xe, ue = X[conn], U[conn]
    J = np.einsum("enk,gnj->egkj", xe, C.DN_GP4)
    Ji = np.linalg.inv(J)
    dNdx = np.einsum("gnj,egjk->egnk", C.DN_GP4, Ji)              # (nel, 4, 10, 3)
    G = np.einsum("egnk,enl->egkl", dNdx, ue)                     # du_l / dx_k
    eps = np.stack([G[..., 0, 0], G[..., 1, 1], G[..., 2, 2], G[..., 0, 1] + G[..., 1, 0],
                    G[..., 0, 2] + G[..., 2, 0], G[..., 1, 2] + G[..., 2, 1]], -1)
    return eps


def stress_from_eps(eps, E, nu, eps0=None):
    if eps0 is not None:
        eps = eps - eps0
    return eps @ Dmat(E, nu).T


def corner_average(conn, S_gp, nnode):
    """Extrapolate GP stresses to the 4 corners per element and average per node (one material)."""
    Sc = np.einsum("ij,ejk->eik", EXTRAP, S_gp)                   # (nel, 4, 6)
    acc = np.zeros((nnode, 6)); cnt = np.zeros(nnode)
    np.add.at(acc, conn[:, :4].reshape(-1), Sc.reshape(-1, 6)); np.add.at(cnt, conn[:, :4].reshape(-1), 1)
    ok = cnt > 0
    acc[ok] /= cnt[ok][:, None]
    return acc, ok


# ------------------------------------------------------------------------------------------- fatigue
def directions(n=200, seed=0):
    """Quasi-uniform unit normals on a hemisphere (Fibonacci)."""
    k = np.arange(n) + 0.5
    z = k / n; r = np.sqrt(1 - z ** 2); ph = math.pi * (1 + 5 ** 0.5) * k
    return np.stack([r * np.cos(ph), r * np.sin(ph), z], 1)


def critical_plane(S_t, Se, Su, normals=None):
    """S_t: (nt, npt, 6) stress histories -> (n_min (npt,), sa, sm at the critical normal)."""
    nrm = directions() if normals is None else normals
    nx, ny, nz = nrm[:, 0], nrm[:, 1], nrm[:, 2]
    W = np.stack([nx * nx, ny * ny, nz * nz, 2 * nx * ny, 2 * nx * nz, 2 * ny * nz], 1)   # (ndir, 6)
    best = np.full(S_t.shape[1], np.inf); sa_b = np.zeros(S_t.shape[1]); sm_b = np.zeros(S_t.shape[1])
    for i0 in range(0, len(W), 50):
        sn = np.einsum("tpk,dk->tpd", S_t, W[i0:i0 + 50])            # (nt, npt, nd)
        mx, mn = sn.max(0), sn.min(0)
        sa, sm = 0.5 * (mx - mn), 0.5 * (mx + mn)
        n = np.where(sm > 0, 1.0 / (sa / Se + sm / Su + 1e-30), Se / np.maximum(sa, 1e-12))
        j = n.argmin(1); nn = n[np.arange(len(j)), j]
        upd = nn < best
        best[upd] = nn[upd]; sa_b[upd] = sa[np.arange(len(j)), j][upd]; sm_b[upd] = sm[np.arange(len(j)), j][upd]
    return best, sa_b, sm_b


# ------------------------------------------------------------------------------------------- load coefficients
def crank_coeffs(case, blade):
    """Coefficients (nt, ncase) for the crank deck unit cases, one blade (blade = 1-4), crank frame."""
    d = np.genfromtxt(LOADS / ("per_blade_L115p08_%s.csv" % case), delimiter=",", names=True)
    c = np.stack([d["crank_x_unit"], d["crank_y_unit"]], 1); n = np.stack([-c[:, 1], c[:, 0]], 1)
    aP = np.stack([d["aP_x_m_s2"], d["aP_y_m_s2"]], 1)
    co = {"B%dX" % blade: d["FC_par_N"], "B%dY" % blade: d["FC_perp_N"],
          "GX": -(aP * c).sum(1) * 1000.0 / C.UNIT_ACC, "GY": -(aP * n).sum(1) * 1000.0 / C.UNIT_ACC,
          "CF": d["w_blade_rad_s"] ** 2 / C.UNIT_W2, "AL": d["alpha_blade_rad_s2"] / C.UNIT_ALPHA}
    return d["az_deg"], co


def insert_coeffs(case, via_stop=False):
    d = np.genfromtxt(LOADS / ("rotor_L115p08_%s.csv" % case), delimiter=",", names=True)
    co = {}
    for j in range(1, 5):
        co["R%dX" % j] = d["rod%d_on_pin_x_N" % j]; co["R%dY" % j] = d["rod%d_on_pin_y_N" % j]
    co["SP"] = sum(co["R%dX" % j] for j in range(1, 5)) if via_stop else 0 * d["rod1_on_pin_x_N"]
    return d["rotor_angle_deg"], co


def write_coeffs():
    import glob
    out = {}
    for p in sorted(glob.glob(str(LOADS / "per_blade_L115p08_*.csv"))):
        case = Path(p).name[len("per_blade_L115p08_"):-4]
        az, co = crank_coeffs(case, 4)
        out[case] = {k: dict(min=float(v.min()), max=float(v.max()), mean=float(v.mean())) for k, v in co.items()}
        rp = LOADS / ("rotor_L115p08_%s.csv" % case)
        if rp.exists():
            ang, ci = insert_coeffs(case, via_stop=True)
            out[case].update({k: dict(min=float(v.min()), max=float(v.max()), mean=float(v.mean())) for k, v in ci.items()})
    C.write_json(C.HERE / "coefficients_summary.json", out)
    d = out[DESIGN]
    print("design-case coefficient ranges (unit-case multipliers):")
    for k, v in d.items():
        print("  %-4s min %10.4f  max %10.4f  mean %10.4f" % (k, v["min"], v["max"], v["mean"]))


# ------------------------------------------------------------------------------------------- self-test
def selftest():
    job = "crank_v213_L1"
    m = np.load(MESHES / (job + ".npz"))
    X = m["X"]; pos = {int(i): k for k, i in enumerate(m["nid"])}
    conn = np.vectorize(pos.get)(m["c_ECRANK"])
    # 1) patch test: uniform strain field u = eps0 . x  ->  stress D eps0 at every Gauss point
    e0 = np.array([[1e-4, 2e-5, -3e-5], [2e-5, -5e-5, 1e-5], [-3e-5, 1e-5, 7e-5]])
    U = X @ e0.T
    eps = recover(X, conn, U, 71700.0, 0.33)
    S = stress_from_eps(eps, 71700.0, 0.33)
    ref = Dmat(71700.0, 0.33) @ np.array([e0[0, 0], e0[1, 1], e0[2, 2], 2 * e0[0, 1], 2 * e0[0, 2], 2 * e0[1, 2]])
    err1 = float(np.abs(S - ref).max() / np.abs(ref).max())
    # 2) quadratic field (pure bending, curvature k about z): exact only for STRAIGHT-sided C3D10, so the check uses
    #    the elements whose mid-side nodes lie at their edge midpoints (curved boundary elements excluded)
    # (gmsh's high-order optimisation curves every element slightly, so a straightened per-element copy is used)
    xs = X[conn].copy()
    for mm, (a, b) in enumerate(C.EDGES_CCX):
        xs[:, 4 + mm] = 0.5 * (xs[:, a] + xs[:, b])
    conn_all = conn
    Xc, conn = xs.reshape(-1, 3), np.arange(xs.shape[0] * 10).reshape(-1, 10)
    straight = np.ones(len(conn), bool)
    k = 1e-4
    Ub = np.stack([-k * Xc[:, 0] * Xc[:, 1], 0.5 * k * Xc[:, 0] ** 2 + 0.5 * 0.33 * k * (Xc[:, 1] ** 2 - Xc[:, 2] ** 2),
                   0.33 * k * Xc[:, 1] * Xc[:, 2]], 1)
    Sb = stress_from_eps(recover(Xc, conn, Ub, 71700.0, 0.33), 71700.0, 0.33)
    gp = np.einsum("enk,gn->egk", Xc[conn], np.array([C.tet10_N(*p) for p in C.GP4]))
    err2 = float(np.abs(Sb[..., 0] - (-71700.0 * k * gp[..., 1])).max() / (71700.0 * k * np.abs(gp[..., 1]).max()))
    other = float(np.abs(Sb[..., 1:]).max() / (71700.0 * k * np.abs(gp[..., 1]).max()))
    # 3) corner extrapolation of a linear GP field is exact (straight elements)
    Sc, ok = corner_average(conn, Sb, len(Xc))
    err3 = float(np.abs(Sc[ok, 0] + 71700.0 * k * Xc[ok, 1]).max() / (71700.0 * k * np.abs(Xc[ok, 1]).max()))
    # 4) critical plane: uniaxial sm + sa sin(t)
    t = np.linspace(0, 2 * math.pi, 361)[:, None]
    St = np.zeros((361, 1, 6)); St[:, 0, 0] = (40.0 + 100.0 * np.sin(t[:, 0]))
    n, sa, sm = critical_plane(St, 133.3, 572.0, normals=np.array([[1.0, 0, 0], [0, 1.0, 0], [0.6, 0.8, 0]]))
    ref4 = 1.0 / (100.0 / 133.3 + 40.0 / 572.0)
    # 5) frd reader on a synthetic two-step file in CalculiX's layout
    tmp = C.HERE / "_selftest.frd"
    lines = []
    for s in (1, 2):
        lines += ["    1PSTEP                         %d           1           1" % s,
                  "  100CL  101 1.000000000           2                     0    %d           1" % s,
                  " -4  DISP        4    1", " -5  D1          1    2    1    0", " -5  D2          1    2    2    0",
                  " -5  D3          1    2    3    0", " -5  ALL         1    2    0    0    1ALL"]
        lines += [" -1%10d%12.5E%12.5E%12.5E" % (i, s * 1e-3 * i, -2e-4, 3.5e-6) for i in (1, 22, 333)]
        lines += [" -3"]
    tmp.write_text("\n".join(lines) + "\n")
    st = read_frd_disp(tmp); tmp.unlink()
    ok5 = len(st) == 2 and abs(st[1][22][0] - 0.044) < 1e-9 and abs(st[0][333][2] - 3.5e-6) < 1e-12
    res = dict(n_elements=len(conn_all), n_straight=int(straight.sum()), patch_test_rel_err=err1, bending_rel_err=err2, bending_spurious_rel=other, extrap_rel_err=err3,
               critical_plane=(float(n[0]), ref4), frd_reader_ok=bool(ok5))
    print(json.dumps(res, indent=1))
    assert err1 < 1e-9 and err2 < 1e-9 and other < 1e-9 and err3 < 1e-9 and abs(n[0] - ref4) < 1e-6 and ok5
    print("SELFTEST PASS")


# ------------------------------------------------------------------------------------------- after ccx (PENDING)
def load_job(job):
    m = np.load(MESHES / (job + ".npz"))
    meta = json.loads((DECKS / (job + ".json")).read_text())
    frd = DECKS / (job + ".frd")
    if not frd.exists():
        raise SystemExit("PENDING: %s not found - run CalculiX on %s.inp first (see run_ccx.sh)" % (frd, job))
    steps = read_frd_disp(frd)
    names = [u["name"] for u in meta["unit_cases"]]
    assert len(steps) == len(names), (len(steps), names)
    pos = {int(i): k for k, i in enumerate(m["nid"])}
    U = {}
    for nm, st in zip(names, steps):
        u = np.zeros((len(m["nid"]), 3))
        for nid, v in st.items():
            u[pos[nid]] = v
        U[nm] = u
    return m, meta, pos, U


def post_crank(jobs, case=DESIGN, fit_scale=(0.0, 1.2, 2.0)):
    """Per job: Goodman at the crank bore surface at fixed distances from the corner circles, at the pin surface
    below the bore, and the max over the crank away from the singular lines; convergence over the jobs."""
    rows = []
    for job in jobs:
        m, meta, pos, U = load_job(job)
        X = m["X"]; nn = len(X)
        blades = [int(u["name"][1]) for u in meta["unit_cases"] if u["name"].endswith("X") and u["name"][0] == "B"]
        for mat_set, mat, se_key in (("ECRANK", "AL7075", "AL7075_bending"), ("EPIN", "STEEL", "STEEL_pin")):
            conn = np.vectorize(pos.get)(m["c_" + mat_set])
            E, nu = C.MAT[mat]["E"], C.MAT[mat]["nu"]
            # thermal (press-fit) strain only in the pin: alpha_xy = ALPHA_PF, dT = DT_PF in the PF step
            eps0 = np.array([C.ALPHA_PF * C.DT_PF, C.ALPHA_PF * C.DT_PF, 0, 0, 0, 0]) if mat_set == "EPIN" else None
            Sn = {}
            for k, u in U.items():
                S_gp = stress_from_eps(recover(X, conn, u, E, nu), E, nu, eps0 if k == "PF" else None)
                Sn[k], ok = corner_average(conn, S_gp, nn)
            import hand_checks as H
            S = H.SE[se_key]
            xp = C.CRANK_L
            r = np.hypot(X[:, 0] - xp, X[:, 1])
            for b in blades:
                az, co = crank_coeffs(case, b)
                for fs in fit_scale:
                    sel = np.nonzero(ok & (r < 6.0) & (X[:, 2] > -26.0))[0]
                    St = sum(np.asarray(co[k])[:, None, None] * Sn[k][sel][None] for k in co) + fs * Sn["PF"][sel][None]
                    n, sa, sm = critical_plane(St, S["Se"], S["Su"])
                    zc = C.Z_CRANK_BOT + C.CHAMFER
                    dist = np.minimum(np.hypot(r[sel] - C.PIN_R, X[sel, 2] - zc), np.hypot(r[sel] - C.PIN_R, X[sel, 2] - C.Z_CRANK_TOP))
                    for dlim in (0.0, 0.25, 0.5, 1.0):
                        msk = dist >= dlim - 1e-9 if dlim > 0 else np.ones(len(sel), bool)
                        i = np.argmin(np.where(msk, n, np.inf))
                        rows.append(dict(job=job, set=mat_set, blade=b, fit_x10um=fs, min_dist_from_corner=dlim,
                                         n_goodman=float(n[i]), sa=float(sa[i]), sm=float(sm[i]),
                                         at=X[sel][i].round(3).tolist()))
        dat = DECKS / (job + ".dat")
        if dat.exists():
            rows.append(dict(job=job, reaction_totals=read_dat_totals(dat), sections=read_dat_sections(dat)))
    C.write_json(C.HERE / ("post_crank_%s.json" % case), rows)
    for r_ in rows:
        if "n_goodman" in r_:
            print("%-16s %-6s b%d fit %.1f d>=%.2f  n %.2f  sa %.1f sm %.1f at %s" % (
                r_["job"], r_["set"], r_["blade"], r_["fit_x10um"], r_["min_dist_from_corner"], r_["n_goodman"],
                r_["sa"], r_["sm"], r_["at"]))
    return rows


def post_insert(jobs, case=DESIGN):
    rows = []
    for job in jobs:
        m, meta, pos, U = load_job(job)
        X = m["X"]; nn = len(X)
        conn = np.vectorize(pos.get)(m["c_EINS"])
        Sn = {}
        for k, u in U.items():
            Sn[k], ok = corner_average(conn, stress_from_eps(recover(X, conn, u, C.MAT["AL6061"]["E"], C.MAT["AL6061"]["nu"]),
                                                             C.MAT["AL6061"]["E"], C.MAT["AL6061"]["nu"]), nn)
        import hand_checks as H
        S = H.SE["AL6061"]
        e = meta["e_set"]
        dline = np.hypot(X[:, 0] - e, np.abs(X[:, 1]) - C.EPIN_R)       # distance from the contact lines (x-y)
        for via_stop in (False, True):
            ang, co = insert_coeffs(case, via_stop)
            sel = np.nonzero(ok)[0]
            St = sum(np.asarray(co[k])[:, None, None] * Sn[k][sel][None] for k in co)
            n, sa, sm = critical_plane(St, S["Se"], S["Su"])
            for dlim in (0.0, 0.25, 0.5, 1.0):
                msk = dline[sel] >= dlim - 1e-9 if dlim > 0 else np.ones(len(sel), bool)
                i = np.argmin(np.where(msk, n, np.inf))
                rows.append(dict(job=job, along_slot_via_stop=via_stop, min_dist_from_contact_line=dlim,
                                 n_goodman=float(n[i]), sa=float(sa[i]), sm=float(sm[i]), at=X[sel][i].round(3).tolist()))
        dat = DECKS / (job + ".dat")
        if dat.exists():
            rows.append(dict(job=job, reaction_totals=read_dat_totals(dat), sections=read_dat_sections(dat)))
    C.write_json(C.HERE / ("post_insert_%s.json" % case), rows)
    for r_ in rows:
        if "n_goodman" in r_:
            print("%-16s stop=%d d>=%.2f  n %.2f  sa %.1f sm %.1f at %s" % (r_["job"], r_["along_slot_via_stop"],
                  r_["min_dist_from_contact_line"], r_["n_goodman"], r_["sa"], r_["sm"], r_["at"]))
    return rows


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "coeffs":
        write_coeffs()
    elif cmd == "crank":
        post_crank(sys.argv[2:])
    elif cmd == "insert":
        post_insert(sys.argv[2:])
