"""A05: rotor decks.  `project` = what window_v21.py / final_checks_v21_1.py solve; `fixed` = same model with input errors
removed (CAD v21.1 z levels, O4 pins, real hub masses, cranks / rods / bushings / doublers / plug as masses)."""
import math
import re

import numpy as np

from a05common import cage_module
from ccx_replica import Replica
import linkage as lk

Z = dict(b1=270.5, b2=340.5, pulley=354.0, rods=(-25.25, -30.25, -35.25, -40.25), crank=-17.25)


def deck(kind="project", rpm=2480.0, k=15000.0, shell=None, loads=False, pulley_g=None):
    cn = cage_module(shell if shell is not None else (14.5 if kind == "project" else 14.165))
    if kind == "project":
        if pulley_g:
            cn.M_PULLEY = pulley_g * 1e-6
    else:
        cn.CZ, cn.Z_BRG_LO, cn.PUL_H, cn.Z_CRANK = 269.0, Z["b1"], 14.0, Z["crank"]
        cn.Z_ROD = list(Z["rods"])
        cn.M_PULLEY = (pulley_g or 14.05) * 1e-6       # 12.45 g pulley + 1.6 g of belt on the pulley
    M = cn.Model(70.0, k)
    t = M.deck(M.campbell_steps(float(rpm)), "A05 %s" % kind)
    if kind != "project":
        rho = (4.13 + 0.56) / 4 / (6 * 20 * 14) * 1e-6  # hub ring + spider centre, on the four overlapping EHUB beams
        t = t.replace("*BEAM SECTION,ELSET=EHUB,MATERIAL=AL", "*BEAM SECTION,ELSET=EHUB,MATERIAL=ALHUB")
        t = t.replace("*BEAM SECTION,ELSET=EHUBV,MATERIAL=AL", "*BEAM SECTION,ELSET=EHUBV,MATERIAL=ALV")
        t = t.replace("*BEAM SECTION,ELSET=ESHAFT", "*MATERIAL,NAME=ALHUB\n*ELASTIC\n70000,0.33\n*DENSITY\n%g\n"
                      "*MATERIAL,NAME=ALV\n*ELASTIC\n70000,0.33\n*DENSITY\n%g\n*BEAM SECTION,ELSET=ESHAFT" % (rho, rho), 1)
    if loads:
        rows = []
        for foot, ids, a, pin in M.spars:
            rows += ["%d,%d,0." % (n, d) for n in [pin] + list(ids[1:-1]) for d in (1, 2)]
        rows += ["%d,%d,0." % (M.shaft[M.z_pul], d) for d in (1, 2)]
        t = t.replace("*END STEP", "*CLOAD\n" + "\n".join(rows) + "\n*END STEP", 1)
    return cn, M, t


def tips(M):
    out = []
    for foot, ids, a, pin in M.spars:
        out.append((ids[0], ids[-1]))
    return out


def point_masses(M):
    mr, Sr, Ir = lk.rod_body()
    m_rod_crank_end = Sr / lk.L                      # share of the rod that moves with the crank pin
    crank = lk.crank_body()[0]
    pts = []
    for foot, ids, a, pin in M.spars:
        z = np.array([M.nodes[n][2] for n in ids])
        pts += [(foot, (crank + m_rod_crank_end) * 1e-3), (ids[0], (0.63 + 0.305) * 1e-6), (ids[-1], 0.63e-6),
                (ids[int(np.argmin(abs(z - 14.0)))], 0.6075e-6)]
    return pts


def replica(kind="project", rpm=2480.0, k=15000.0, shell=None, loads=False, pinned=False, E_shaft=None, E_spar=None,
            E_plate=None, C_seat=None, rigid=False, pulley_g=None, circ=None, masses=True):
    """C_seat: 2 x 2 flexibility (mm/N) of lower / upper bearing seat incl. bearing (replaces springs k)."""
    k0 = None if rigid else (1e-3 if C_seat is not None else k)
    cn, M, t = deck(kind, rpm, k0, shell, loads, pulley_g)
    for mat, E in (("CF_TUBE", E_shaft), ("CF_SPAR", E_spar), ("CF_PLATE", E_plate)):
        if E:
            t = re.sub(r"(\*MATERIAL,NAME=%s\n\*ELASTIC\n)[^,]+" % mat, r"\g<1>%g" % E, t)
    seats = []
    if C_seat is not None:
        K = np.linalg.inv(np.asarray(C_seat))
        n = [M.shaft[z] for z in M.z_brg]
        seats = [(n[i], n[j], K[i, j]) for i in range(2) for j in range(2)]
    pins = [n for pair in tips(M) for n in pair] if pinned else ()
    pts = point_masses(M) if (kind != "project" and masses) else ()
    cs = circ if circ else (1.0 if kind == "project" else 2.0)
    return Replica(t, circ_scale=cs, pins=pins, points=pts, seats=seats), M


def mass_total(R):
    g = {}
    for b in R.blocks:
        m = b["rho"] * b["dv"].sum(1)
        for e, v in zip(b["els"], m):
            es = R.info[e]["es"]
            g[es] = g.get(es, 0.0) + v * 1e6
    g["lumped"] = (sum(R.d.mass[es] for es, _ in R.d.mass_el) + sum(m for _, m in R.points)) * 1e6
    return g
