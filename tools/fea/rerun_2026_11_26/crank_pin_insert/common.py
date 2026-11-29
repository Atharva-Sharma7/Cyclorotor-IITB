"""Shared inputs and helpers for the crank / crank-pin / turntable-insert re-run (26 Nov 2026).

Geometry: CAD v21.3 (cad/v21_3/cyclorotor_v21_3.lsp + .stp, tools/fea/rerun_2026_11_26/V21_3_INPUTS.md) and the
drawing notes of sheets 05 and 06 (docs/report/figures/drawings/CycloDrone-M2_RevV21.1_05/06*.png).
Units everywhere: mm, N, MPa, t/mm^3 (density), s.  1 m/s^2 = 1000 mm/s^2.

Nothing in this file is a result.  Every number is an input with its source in the comment next to it.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                       # Cyclorotor-IITB-main
DECKS = HERE / "decks"
MESHES = HERE / "meshes"

# ------------------------------------------------------------------------------------------- crank + crank pin
# Crank local frame: spar (pitch) axis P at x = y = 0, crank along +x (pivot -> pin), y = z x crank, z = CAD z.
CRANK_L = 25.0          # C211_CRANK (lsp v21.3 parameter block); sheet 05 "25"
CRANK_W = 10.0          # C211_CRANK_W; link with R5 ends (c211:link, width 10)
CRANK_T = 4.5           # C211_CRANK_T
Z_CRANK_BOT = -19.5     # c211:z "crank" = -(SPD_T 7 + CRANK_GAP 8 + CRANK_T 4.5)
Z_CRANK_TOP = -15.0
SPAR_BORE_R = 4.05      # lsp c211:build-moving: crank minus cylinder (SPAR_RO 4.0 + 0.05); sheet 05 "dia 8.1"
SPAR_RO = 4.0           # C211_SPAR_RO (spar 8 x 6.4 CFRP)
SPAR_RI = 3.2           # C211_SPAR_RI
Z_SPAR_END = -4.0       # lower pivot bushing centre: bushing bore z -8..0 (zl - 1 = -8, BUSH_H 8) -> stub clamped here
PIN_R = 2.0             # C211_PIN_R; sheet 05 "dia 4 H7 ... hardened dia 4 m6/p6 dowel"
CHAMFER = 0.5           # sheet 05: "0.5 x 45 deg chamfer at the bore exit on the PIN SIDE only (lower face)"
Z_PIN_TOP = -15.0       # pin flush with the crank top face (v21.3 STEP: z -42.5..-15.0)
Z_PIN_BOT = {"v213": -42.5,     # v21.3: all four pins 27.5 mm (V21_3_INPUTS.md; verify_v21_3.py)
             "v212": -41.0}     # v21.2 as drawn, blade 4: from (rod layer -40) - 1 mm (lsp v21.2 line 469)
BRG684_W = 4.0          # 684ZZ 4 x 9 x 4 (C211_RBC '(2.0 4.5 4.0))
BRG684_ZC = (-25.5, -30.5, -35.5, -40.5)   # crank-end bearing centres, blades 1-4 (zb = rodz - 2, width 4;
                                           # unchanged in v21.3: CHANGES.md "every bearing stays at its v21.2 height")

# ------------------------------------------------------------------------------------------- insert + eccentric pin
# Module frame: turntable axis at x = y = 0, eccentric (slot) direction +x (C211_ECC_ANG 0), z = CAD z.
TTZ = -50.0             # turntable underside (V21_3_INPUTS.md; HANDOFF_CAD 3.1, TT_GAP 5.5)
TT_T = 4.0              # C211_TT_T
TTB_W = 5.0             # C211_TTB_W (6800 10 x 19 x 5)
TTB_RO = 9.5            # C211_TTB_RO; sheet 06 "6800 seat 19 M7"
TTB_RI = 5.0            # C211_TTB_RI
SPIGOT_CLR_R = 5.3      # c211:tt-insert: TTB_RI + 0.3; sheet 06 "spigot clearance 10.6"
INS_RO = 11.0           # C211_INS_RO
INS_BOSS_R = 4.5        # C211_INS_BOSS_R
INS_BOSS_H = 3.0        # C211_INS_BOSS_H
INS_WEB = 9.0           # C211_INS_WEB
ECC_SLOT = (10.0, 16.0) # C211_ECC_SLOT; sheet 06 "slot 4 F7 from e = 10 to 16"
EPIN_R = 2.0            # C211_EPIN_R
STOP_LUG_RO = 23.0      # C211_STOP_LUG_RO
STOP_LUG_H = 8.0        # C211_STOP_LUG_H
STOP_Z = 5.5            # C211_STOP_Z (set-screw axis above ttz)
SS_HOLE_R = 1.35        # C211_SS_HOLE_R (M3 tapped bore, modelled smooth)
STOP_WIN_R0, STOP_WIN_W, STOP_WIN_Y, STOP_WIN_Z0 = 20.4, 2.0, 6.6, 2.6   # C211_STOP_WIN_*
E_SET = {"e124": 12.4, "e120": 12.0, "e129": 12.9}   # static pre-set nominal 12.4, range 12.0-12.9 (sheet 06 notes)
Z_EPIN_TOP = -21.5      # rod0 + ROD_T + 2 (HANDOFF_CAD 3.1 table; lsp c211:build-fixed "EccentricPin")
Z_BOSS_TOP = TTZ + TT_T + INS_BOSS_H     # -43.0
MR84_W = 3.0            # MR84ZZ 4 x 8 x 3 (C211_RBE '(2.0 4.0 3.0))
MR84_ZC = (-25.0, -30.0, -35.0, -40.0)   # eccentric-end bearing centres, rods 1-4 (unchanged in v21.3)
CUP_R = 0.7             # set-screw cup-point contact patch radius on the pin [ASSUMPTION: ISO 4029 M3 cup dia
                        # about 1.4 mm; only sets the size of the load patch of the screw-pair unit case]

# ------------------------------------------------------------------------------------------- materials
# ASM / Aluminum Association typical values as used by the project (final_checks_v21_1.py:254, FEA_template_tables.md
# line 185 "quickparts, catalogue" = ASM data sheet).  6061-T6 confirmed on 26 Nov from the ASM-based Quickparts
# data sheet (search summary: 96.5 MPa at 5e8 cycles, completely reversed, R.R. Moore; Sy 276; shear 207, "AA;
# Typical").  The ASM/MatWeb pages themselves could not be fetched (connection reset): confirm against MMPDS.
MAT = {
    "AL7075": dict(E=71700.0, nu=0.33, rho=2.81e-9, Su=572.0, Sy=503.0, Sf=159.0, Sf_cycles=5e8,
                   src="7075-T6 typical (ASM data sheet via the project's cited Quickparts sheet)"),
    "AL6061": dict(E=69000.0, nu=0.33, rho=2.70e-9, Su=310.0, Sy=276.0, Sf=96.5, Sf_cycles=5e8, Ssu=207.0,
                   src="6061-T6 typical (ASM / AA, Quickparts data sheet)"),
    # Hardened dowel, >= 50 HRC (sheet 05).  E, nu, rho as in the project's decks (template_fea.py:449).
    "STEEL": dict(E=210000.0, nu=0.30, rho=7.85e-9, src="hardened steel dowel >= 50 HRC (sheet 05)"),
    # Spar: CFRP, isotropic 110 GPa as in the project's blade FEA (final_checks_v21_1.py:184) [simplification]
    "CFRP": dict(E=110000.0, nu=0.30, rho=1.55e-9, src="project blade FEA value (isotropic)"),
}

# ------------------------------------------------------------------------------------------- unit-case scaling
UNIT_ACC = 1000.0       # GRAV unit cases: 1000 mm/s^2 = 1 m/s^2
UNIT_W2 = 1000.0        # CENTRIF unit case about the pivot axis: omega^2 = 1000 rad^2/s^2
UNIT_ALPHA = 1000.0     # angular-acceleration unit case about the pivot axis: 1000 rad/s^2
DELTA_REF = 0.010       # press-fit unit case: 10 um diametral interference (thermal analogue)
ALPHA_PF = 1.0e-5       # pin in-plane expansion coefficient used for the analogue (alpha_z = 0)
DT_PF = DELTA_REF / (2 * PIN_R) / ALPHA_PF      # = 250 (temperature units)


# =========================================================================================== C3D10 utilities
# CalculiX C3D10 node order: corners 1-4, then mid-side 5:(1-2) 6:(2-3) 7:(3-1) 8:(1-4) 9:(2-4) 10:(3-4).
# gmsh tet10 order: corners 0-3, then 4:(0-1) 5:(1-2) 6:(2-0) 7:(3-0) 8:(3-2) 9:(3-1)  -> swap the last two.
EDGES_CCX = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))
GP4 = np.array([[0.1381966011250105, 0.1381966011250105, 0.1381966011250105],
                [0.5854101966249685, 0.1381966011250105, 0.1381966011250105],
                [0.1381966011250105, 0.5854101966249685, 0.1381966011250105],
                [0.1381966011250105, 0.1381966011250105, 0.5854101966249685]])   # 4-point rule, w = 1/24 each
# 5-point (degree 3) rule: centroid w = -4/5, (1/2,1/6,1/6,1/6) perms w = 9/20 (times the reference volume 1/6)
KEAST5 = (np.array([[0.25, 0.25, 0.25], [0.5, 1 / 6, 1 / 6], [1 / 6, 0.5, 1 / 6], [1 / 6, 1 / 6, 0.5],
                    [1 / 6, 1 / 6, 1 / 6]]), np.array([-0.8, 0.45, 0.45, 0.45, 0.45]) / 6.0)


def gmsh_to_ccx_tet10(g):
    return [g[0], g[1], g[2], g[3], g[4], g[5], g[6], g[7], g[9], g[8]]


def tet10_N(xi, eta, zeta):
    l = 1.0 - xi - eta - zeta
    return np.array([l * (2 * l - 1), xi * (2 * xi - 1), eta * (2 * eta - 1), zeta * (2 * zeta - 1),
                     4 * xi * l, 4 * xi * eta, 4 * eta * l, 4 * zeta * l, 4 * xi * zeta, 4 * eta * zeta])


def tet10_dN(xi, eta, zeta):
    """(10, 3) derivatives with respect to (xi, eta, zeta)."""
    l = 1.0 - xi - eta - zeta
    d = np.zeros((10, 3))
    dl = np.array([-1.0, -1.0, -1.0])
    d[0] = (4 * l - 1) * dl
    d[1] = [4 * xi - 1, 0, 0]
    d[2] = [0, 4 * eta - 1, 0]
    d[3] = [0, 0, 4 * zeta - 1]
    d[4] = 4 * (np.array([l, 0, 0]) + xi * dl)
    d[5] = [4 * eta, 4 * xi, 0]
    d[6] = 4 * (np.array([0, l, 0]) + eta * dl)
    d[7] = 4 * (np.array([0, 0, l]) + zeta * dl)
    d[8] = [4 * zeta, 0, 4 * xi]
    d[9] = [0, 4 * zeta, 4 * eta]
    return d


DN_GP4 = np.array([tet10_dN(*p) for p in GP4])          # (4, 10, 3)
N_K5 = np.array([tet10_N(*p) for p in KEAST5[0]])       # (5, 10)
DN_K5 = np.array([tet10_dN(*p) for p in KEAST5[0]])     # (5, 10, 3)


def check_tet10(X, conn):
    """X: (nnode, 3) coordinates indexed by position; conn: (nel, 10) positions in X (CalculiX order).
    Returns dict with total volume, min det J over the 4 Gauss points, worst mid-node offset / edge length."""
    xe = X[conn]                                              # (nel, 10, 3)
    J = np.einsum("enk,gnj->egkj", xe, DN_GP4)                # (nel, 4, 3, 3): dx_k/dxi_j
    det = np.linalg.det(J)
    vol = det.sum(axis=1) / 24.0
    off = 0.0
    for m, (a, b) in enumerate(EDGES_CCX):
        mid = 0.5 * (xe[:, a] + xe[:, b])
        L = np.linalg.norm(xe[:, a] - xe[:, b], axis=1)
        off = max(off, float((np.linalg.norm(xe[:, 4 + m] - mid, axis=1) / L).max()))
    return dict(volume=float(vol.sum()), min_detJ=float(det.min()), n_negative=int((det <= 0).sum()),
                max_midnode_offset_rel=off, vol_per_el=vol)


def body_force_nodal(X, conn, f_of_x):
    """Consistent nodal forces for a body-force density f(x) [N/mm^3] (any smooth field; exact for linear f on
    straight tets).  f_of_x: (npts, 3) -> (npts, 3).  Returns (nnode, 3) array."""
    xe = X[conn]                                              # (nel, 10, 3)
    F = np.zeros((X.shape[0], 3))
    for q in range(len(KEAST5[1])):
        xq = np.einsum("enk,n->ek", xe, N_K5[q])
        J = np.einsum("enk,nj->ekj", xe, DN_K5[q])
        dV = np.linalg.det(J) * KEAST5[1][q]
        fq = f_of_x(xq) * dV[:, None]                         # (nel, 3)
        contrib = N_K5[q][None, :, None] * fq[:, None, :]     # (nel, 10, 3)
        np.add.at(F, conn.reshape(-1), contrib.reshape(-1, 3))
    return F


# 6-point degree-4 triangle rule (Dunavant), weights sum to 1 (multiply by the reference area 1/2)
_a, _b = 0.445948490915965, 0.091576213509771
TRI6_PTS = np.array([[_a, _a], [1 - 2 * _a, _a], [_a, 1 - 2 * _a], [_b, _b], [1 - 2 * _b, _b], [_b, 1 - 2 * _b]])
TRI6_W = np.array([0.223381589678011] * 3 + [0.109951743655322] * 3)


def tri6_N(s, t):
    u = 1 - s - t
    return np.array([u * (2 * u - 1), s * (2 * s - 1), t * (2 * t - 1), 4 * u * s, 4 * s * t, 4 * t * u])


def tri6_dN(s, t):
    u = 1 - s - t
    return np.array([[-(4 * u - 1), -(4 * u - 1)], [4 * s - 1, 0], [0, 4 * t - 1],
                     [4 * (u - s), -4 * s], [4 * t, 4 * s], [-4 * t, 4 * (u - t)]])


def traction_nodal(X, tris, t_of_x):
    """Consistent nodal forces of a traction field t(x) [N/mm^2] on 6-node triangles (gmsh order: corners 0-2,
    mid-sides 3:(0-1) 4:(1-2) 5:(2-0)).  tris: (nf, 6) positions in X.  Returns (nnode, 3), and the total area."""
    xe = X[tris]
    F = np.zeros((X.shape[0], 3))
    area = 0.0
    for (s, t), w in zip(TRI6_PTS, TRI6_W):
        N = tri6_N(s, t); dN = tri6_dN(s, t)
        xq = np.einsum("fnk,n->fk", xe, N)
        a1 = np.einsum("fnk,n->fk", xe, dN[:, 0]); a2 = np.einsum("fnk,n->fk", xe, dN[:, 1])
        dA = np.linalg.norm(np.cross(a1, a2), axis=1) * 0.5 * w
        area += float(dA.sum())
        tq = t_of_x(xq) * dA[:, None]
        np.add.at(F, tris.reshape(-1), (N[None, :, None] * tq[:, None, :]).reshape(-1, 3))
    return F, area


def tri6_area(X, tris):
    return traction_nodal(X, tris, lambda x: np.zeros_like(x))[1]


# =========================================================================================== deck writing
def fmt_ids(ids, per=10):
    ids = list(ids)
    return "\n".join(",".join(str(i) for i in ids[k:k + per]) for k in range(0, len(ids), per))


def nset(name, ids):
    ids = sorted(set(int(i) for i in ids))
    if not ids:
        raise ValueError("empty node set " + name)
    return "*NSET,NSET=%s\n%s" % (name, fmt_ids(ids))


def elset(name, ids):
    ids = sorted(set(int(i) for i in ids))
    if not ids:
        raise ValueError("empty element set " + name)
    return "*ELSET,ELSET=%s\n%s" % (name, fmt_ids(ids))


# C3D10 faces (CalculiX / Abaqus tet faces, corner nodes 1-based): S1 1-2-3, S2 1-4-2, S3 2-4-3, S4 3-4-1
TET_FACES = {1: (0, 1, 2), 2: (0, 3, 1), 3: (1, 3, 2), 4: (2, 3, 0)}


def face_surface(name, pairs):
    """pairs: list of (element id, face number 1-4) -> *SURFACE,TYPE=ELEMENT block."""
    if not pairs:
        raise ValueError("empty surface " + name)
    return "*SURFACE,NAME=%s,TYPE=ELEMENT\n" % name + "\n".join("%d,S%d" % (e, f) for e, f in pairs)


def cload_lines(node_ids, F, tol=1e-14):
    out = []
    for nid, f in zip(node_ids, F):
        for d in range(3):
            if abs(f[d]) > tol:
                out.append("%d,%d,%.9e" % (nid, d + 1, f[d]))
    return out


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))


# =========================================================================================== mesh extraction
def gmsh_tet10(gmsh, vol_tags):
    """Return (elem ids, (nel, 10) gmsh node tags in CalculiX order) for the given volumes."""
    eids, conn = [], []
    for v in vol_tags:
        ets, ids, nodes = gmsh.model.mesh.getElements(3, v)
        for t, i, n in zip(ets, ids, nodes):
            if t != 11:
                if len(i):
                    raise RuntimeError("non-tet10 element type %d in volume %d" % (t, v))
                continue
            n = np.asarray(n, dtype=np.int64).reshape(-1, 10)
            conn.append(n[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]])
            eids.append(np.asarray(i, dtype=np.int64))
    return np.concatenate(eids), np.concatenate(conn)


def gmsh_tri6(gmsh, surf_tags):
    """(nf, 6) node tags of the 6-node triangles on the given surfaces (gmsh order)."""
    out = []
    for s in surf_tags:
        ets, ids, nodes = gmsh.model.mesh.getElements(2, s)
        for t, i, n in zip(ets, ids, nodes):
            if t == 9:
                out.append(np.asarray(n, dtype=np.int64).reshape(-1, 6))
    return np.concatenate(out) if out else np.zeros((0, 6), dtype=np.int64)


def faces_on(conn_pos, X, eids, pred):
    """Element faces whose three corner nodes all satisfy pred(points (3,3)) -> list of (elem id, face no)."""
    out = []
    corners = X[conn_pos[:, :4]]                              # (nel, 4, 3)
    for f, (a, b, c) in TET_FACES.items():
        pts = corners[:, [a, b, c], :]
        ok = pred(pts)
        out += [(int(e), f) for e in eids[ok]]
    return out
