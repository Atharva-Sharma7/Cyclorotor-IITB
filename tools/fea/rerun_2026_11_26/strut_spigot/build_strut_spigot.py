"""Strut-to-lug / strut-to-foot spigot joint (CAD v21.3, checklist items 6 / 16): axisymmetric CalculiX decks.

Usage:  python build_strut_spigot.py L1 [L2 L3]     -> decks/strut_spigot_<level>.inp + .json

Geometry (cad/v21_3/cyclorotor_v21_3.lsp parameter block; CHANGES.md items 6 and 16):
  - strut: CFRP tube C211_STRUT_RO 2.25 / C211_STRUT_RI 1.25 (dia 4.5 / 2.5)
  - spigot: 6061, dia 2.46 (bore 2.5 less a 0.02 mm bond line on radius), C211_STRUT_SPG_L 6.0 into the bore,
    bonded; modelled from 2 mm outside the tube end (fixed there: the lug / foot root) to its tip 6 mm inside
  - adhesive: the 0.02 mm bond line, epoxy E 2.5 GPa, nu 0.38 [ASSUMPTION: typical structural epoxy; the project
    gives only the 8 MPa shear allowable, C211_BOND_TAU]
  - CFRP isotropic 110 GPa, nu 0.30 (the project's value, common.py); 6061 69 GPa, nu 0.33
Load: C211_STRUT_LOAD 252 N axial (the design strut load), as a uniform traction on the tube end 20 mm from the
bond (tension; a linear model gives the same magnitudes in compression). Axisymmetric CAX8 elements: x = r,
y = z (axis), structured mesh graded towards both bond ends (h_min per level), 4 elements through the bond line.
Hand check (CHANGES.md item 6): 252 N / (pi 2.5 x 6) = 5.3 MPa against 8 MPa, factor 1.5.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RO, RI = 2.25, 1.25                  # tube
RS = RI - 0.02                       # spigot radius (dia 2.46)
LB = 6.0                             # bond length
L_OUT = 2.0                          # spigot length outside the tube (to the fixed root)
L_TUBE = 20.0                        # tube length modelled (St Venant)
F_N = 252.0
MAT = {"AL6061": (69000.0, 0.33), "EPOXY": (2500.0, 0.38), "CFRP": (110000.0, 0.30)}
LEVELS = {"L1": 0.010, "L2": 0.005, "L3": 0.0025}     # smallest element length at the bond ends (mm)


def graded(a, b, h0, h1, grow=1.15):
    """Points from a to b, first step h0 at a, growing by `grow` up to h1."""
    pts, x, h = [a], a, h0
    while x + h < b - 1e-12:
        x += h; pts.append(x); h = min(h * grow, h1)
    if b - pts[-1] < 0.3 * h and len(pts) > 1:
        pts[-1] = b
    else:
        pts.append(b)
    return np.array(pts)


def two_sided(a, b, h0, h1):
    """Graded towards both ends of [a, b]."""
    m = 0.5 * (a + b)
    left = graded(a, m, h0, h1)
    right = b - graded(0.0, b - m, h0, h1)[::-1]
    return np.unique(np.concatenate([left, right]).round(9))


def build(level):
    h0 = LEVELS[level]
    hmax = 0.25
    zs = np.unique(np.concatenate([
        (-graded(0.0, L_OUT, h0, hmax))[::-1],      # spigot outside the tube, fine at z = 0
        two_sided(0.0, LB, h0, hmax),                # bond
        LB + graded(0.0, L_TUBE - LB, h0, 1.0),      # tube beyond the spigot tip, fine at z = 6
    ]).round(9))
    rs = np.unique(np.concatenate([
        RS - graded(0.0, RS, h0, 0.2)[::-1],         # spigot, fine at its surface
        np.linspace(RS, RI, 5),                      # bond line, 4 elements
        RI + graded(0.0, RO - RI, h0, 0.2),          # tube, fine at its bore
    ]).round(9))

    def material(rc, zc):
        if rc < RS and -L_OUT < zc < LB:
            return "AL6061"
        if RS < rc < RI and 0.0 < zc < LB:
            return "EPOXY"
        if rc > RI and 0.0 < zc < L_TUBE:
            return "CFRP"
        return None
    nid = {}

    def node(r, z):
        k = (round(r, 9), round(z, 9))
        if k not in nid:
            nid[k] = len(nid) + 1
        return nid[k]
    els = {"AL6061": [], "EPOXY": [], "CFRP": []}
    for i in range(len(rs) - 1):
        for j in range(len(zs) - 1):
            r0, r1, z0, z1 = rs[i], rs[i + 1], zs[j], zs[j + 1]
            mat = material(0.5 * (r0 + r1), 0.5 * (z0 + z1))
            if mat is None:
                continue
            rm, zm = 0.5 * (r0 + r1), 0.5 * (z0 + z1)
            # CAX8: corners counter-clockwise in (x = r, y = z), then mid-sides 1-2, 2-3, 3-4, 4-1
            c = [node(r0, z0), node(r1, z0), node(r1, z1), node(r0, z1),
                 node(rm, z0), node(r1, zm), node(rm, z1), node(r0, zm)]
            els[mat].append(c)
    X = np.zeros((len(nid), 2))
    for (r, z), i in nid.items():
        X[i - 1] = (r, z)
    # sets
    fix = [i for (r, z), i in nid.items() if abs(z + L_OUT) < 1e-9]                 # spigot root
    axis = [i for (r, z), i in nid.items() if abs(r) < 1e-9]
    eid, L = 0, ["*HEADING", "strut_spigot_%s: axisymmetric strut-spigot bond, CAX8, 252 N axial. build_strut_spigot.py,"
                 " CAD v21.3. Units mm N MPa" % level, "*NODE"]
    L += ["%d,%.9f,%.9f" % (i + 1, *X[i]) for i in range(len(X))]
    load_faces, bond_els = [], []
    for mat, lst in els.items():
        L.append("*ELEMENT,TYPE=CAX8,ELSET=E%s" % mat)
        for c in lst:
            eid += 1
            L.append("%d,%s" % (eid, ",".join(map(str, c))))
            if mat == "CFRP" and abs(X[c[2] - 1, 1] - L_TUBE) < 1e-9 and abs(X[c[3] - 1, 1] - L_TUBE) < 1e-9:
                load_faces.append(eid)                    # face 3 (nodes 3-4) on the loaded end
            if mat == "EPOXY":
                bond_els.append(eid)
    L += ["*NSET,NSET=NFIX\n" + "\n".join(",".join(map(str, fix[k:k + 10])) for k in range(0, len(fix), 10)),
          "*NSET,NSET=NAXIS\n" + "\n".join(",".join(map(str, axis[k:k + 10])) for k in range(0, len(axis), 10)),
          "*ELSET,ELSET=ELOAD\n" + "\n".join(",".join(map(str, load_faces[k:k + 10])) for k in range(0, len(load_faces), 10))]
    for mat, (E, nu) in MAT.items():
        L += ["*MATERIAL,NAME=%s" % mat, "*ELASTIC", "%g,%g" % (E, nu), "*SOLID SECTION,ELSET=E%s,MATERIAL=%s" % (mat, mat)]
    area = math.pi * (RO ** 2 - RI ** 2)
    p = -F_N / area                                    # negative pressure = tension on the tube end
    L += ["*BOUNDARY", "NFIX,2,2", "NAXIS,1,1",
          "*STEP", "*STATIC", "*DLOAD", "ELOAD,P3,%.9g" % p,
          "*NODE FILE", "U", "*EL FILE", "S", "*NODE PRINT,NSET=NFIX,TOTALS=ONLY", "RF", "*END STEP"]
    (HERE / "decks").mkdir(exist_ok=True)
    job = "strut_spigot_%s" % level
    (HERE / "decks" / (job + ".inp")).write_text("\n".join(L) + "\n", newline="\n")
    meta = dict(job=job, level=level, h_min=h0, n_nodes=len(nid), n_elem={k: len(v) for k, v in els.items()},
                n_load_faces=len(load_faces), pressure=p, tube_area=area, RO=RO, RI=RI, RS=RS, LB=LB, L_OUT=L_OUT,
                L_TUBE=L_TUBE, F_N=F_N, materials=MAT, bond_elements=len(bond_els),
                hand_tau_avg_MPa=F_N / (2 * math.pi * 0.5 * (RS + RI) * LB))
    (HERE / "decks" / (job + ".json")).write_text(json.dumps(meta, indent=1))
    np.save(HERE / "decks" / (job + "_X.npy"), X)
    return meta


if __name__ == "__main__":
    for lev in sys.argv[1:]:
        mt = build(lev)
        print(mt["job"], "nodes", mt["n_nodes"], "elements", mt["n_elem"], "load faces", mt["n_load_faces"],
              "tau_avg %.2f MPa" % mt["hand_tau_avg_MPa"])
