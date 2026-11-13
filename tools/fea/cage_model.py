"""FEA model A: v16 rotor cage (shaft + spiders + spars) as a CalculiX beam model.

Units: mm, N, tonne, s  ->  stress MPa, density t/mm^3, omega rad/s.
Geometry follows cyclorotor_v16.lsp (rotor axis = z; drive bearings at top).

Modelling assumptions (state them in the report):
  * Spars (8x6 CFRP tube) carry the blade-shell mass (smeared density) but NOT the skin
    stiffness  -> conservative for spar bending and cage stiffness.
  * Spar-spider joints: JOINT = "pinned" (translations coupled, bushing free to rock)
    or "rigid" (shared node). Real joint lies between -> results are a bracket.
  * CFRP treated as isotropic with axial modulus (tubes 110 GPa) / quasi-isotropic
    plate modulus (spiders 50 GPa). Torsion stiffness of tubes is therefore optimistic.
  * Loads at the operating point: centrifugal (omega), thrust 12 N lateral split over
    the 4 spars, aero torque 1.41 N m as tangential spar loads, rod reaction 46 N
    radial at each spar foot (worst case from mechanical research).
Usage: python tools/fea/cage_model.py <pinned|rigid> <outdir>
"""
import math
import os
import sys
from pathlib import Path

SHAFT_RO = float(os.environ.get("SHAFT_RO", 5.0))   # mm
SHAFT_T = float(os.environ.get("SHAFT_T", 1.0))
CART_L = float(os.environ.get("CART_L", 25.0))
TAG = os.environ.get("TAG", "")

JOINT = sys.argv[1] if len(sys.argv) > 1 else "pinned"
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "tools/fea/runs")
OUT.mkdir(parents=True, exist_ok=True)

# ---- v16 geometry (mm) ----
N, R, SPAN, GAP, SPD_T = 4, 110.0, 250.0, 4.0, 1.5
Z_SPD_LO = -SPD_T / 2
Z_SPD_HI = SPAN + 2 * GAP + SPD_T / 2
Z_CRANK = -(SPD_T + 8.0 + 4.0) + 2.0          # crank mid-plane
Z_SPAR_TOP = SPAN + 2 * GAP + SPD_T + 3.0
PLATE_HI = SPAN + 2 * GAP + SPD_T + 10.0
CZ = PLATE_HI + 2.0
Z_BRG1, Z_BRG2 = CZ + 2.5, CZ + CART_L - 2.5
Z_PULLEY = CZ + CART_L + 3.0 + 3.5
Z_SHAFT_TOP = Z_PULLEY + 6.5
RPM = float(os.environ.get("RPM", 1880.0))
OMEGA = RPM * 2 * math.pi / 60
THRUST, TORQUE_NMM, ROD_F = 12.0, 1410.0, 46.0

# ---- materials ----
RHO_CF = 1.55e-9
BLADE_FACTOR = (9.44 + 16.3) / 9.44           # spar + blade shell mass per spar mass (CAD)
MATS = {
    "CF_TUBE": (110000.0, 0.30, RHO_CF),
    "CF_SPAR": (110000.0, 0.30, RHO_CF * BLADE_FACTOR),
    "CF_PLATE": (50000.0, 0.30, float(os.environ.get("SPD_RHO", RHO_CF))),
    "AL": (70000.0, 0.33, 2.70e-9),
}

nodes, elems = {}, []          # nodes: id -> (x,y,z); elems: (eid, set, n1, n2, n3)
nid = [0]
key2nid = {}


def node(x, y, z, share=True):
    k = (round(x, 6), round(y, 6), round(z, 6))
    if share and k in key2nid:
        return key2nid[k]
    nid[0] += 1
    nodes[nid[0]] = (x, y, z)
    if share:
        key2nid[k] = nid[0]
    return nid[0]


def line(p, q, nel, eset, share_ends=True, a=None, b=None):
    """Quadratic beam line p->q with nel B32R elements; returns end node ids."""
    pts = [tuple(p[i] + (q[i] - p[i]) * k / (2 * nel) for i in range(3)) for k in range(2 * nel + 1)]
    ids = []
    for k, pt in enumerate(pts):
        if k == 0 and a is not None:
            ids.append(a)
        elif k == len(pts) - 1 and b is not None:
            ids.append(b)
        else:
            ids.append(node(*pt, share=share_ends if k in (0, len(pts) - 1) else False))
    for e in range(nel):
        elems.append((len(elems) + 1, eset, ids[2 * e], ids[2 * e + 2], ids[2 * e + 1]))
    return ids[0], ids[-1], ids


# shaft (with nodes at spider levels, bearings, pulley)
zs = [0.0, Z_SPD_HI, Z_BRG1, Z_BRG2, Z_PULLEY, Z_SHAFT_TOP]
shaft_nodes = {}
prev = node(0, 0, 0.0)
shaft_nodes[0.0] = prev
for z0, z1 in zip(zs[:-1], zs[1:]):
    nel = max(2, int((z1 - z0) / 12))
    _, b, _ = line((0, 0, z0), (0, 0, z1), nel, "ESHAFT", a=prev)
    shaft_nodes[z1] = b
    prev = b
# lower spider sits 0.75 below shaft bottom: tie shaft bottom node to spider hub node via hub beam
hub_lo = node(0, 0, Z_SPD_LO)
line((0, 0, Z_SPD_LO), (0, 0, 0.0), 1, "EHUBV", a=hub_lo, b=shaft_nodes[0.0])
hub_hi = shaft_nodes[Z_SPD_HI]

# spiders: hub stub (r 0..14, Al hub + plate) + arms (r 14..R) + rim ties
tips = {"lo": [], "hi": []}
for lvl, z, hub in (("lo", Z_SPD_LO, hub_lo), ("hi", Z_SPD_HI, hub_hi)):
    ring = []
    for j in range(N):
        a = 2 * math.pi * j / N
        p14 = (14 * math.cos(a), 14 * math.sin(a), z)
        pr = (R * math.cos(a), R * math.sin(a), z)
        _, n14, _ = line((0, 0, z), p14, 1, "EHUB", a=hub)
        _, nt, _ = line(p14, pr, 6, "EARM", a=n14)
        tips[lvl].append(nt)
        ring.append(nt)
    for j in range(N):
        line(nodes[ring[j]], nodes[ring[(j + 1) % N]], 6, "ERIM", a=ring[j], b=ring[(j + 1) % N])

# spars: foot (crank plane) -> lower spider -> upper spider -> top
eq = []
spar_nodes = []
for j in range(N):
    a = 2 * math.pi * j / N
    x, y = R * math.cos(a), R * math.sin(a)
    if JOINT == "rigid":
        s_lo, s_hi = tips["lo"][j], tips["hi"][j]
    else:
        s_lo, s_hi = node(x, y, Z_SPD_LO, share=False), node(x, y, Z_SPD_HI, share=False)
        for d in (1, 2, 3):
            eq.append((s_lo, tips["lo"][j], d))
            eq.append((s_hi, tips["hi"][j], d))
        # pitch rotation (about z) held by the crank/rod: couple UR3 too
        eq.append((s_lo, tips["lo"][j], 6))
    foot, _, _ = line((x, y, Z_CRANK), (x, y, Z_SPD_LO), 2, "ESPAR", b=s_lo)
    _, _, mid_ids = line((x, y, Z_SPD_LO), (x, y, Z_SPD_HI), 24, "ESPAR", a=s_lo, b=s_hi)
    line((x, y, Z_SPD_HI), (x, y, Z_SPAR_TOP), 1, "ESPAR", a=s_hi)
    spar_nodes.append((foot, mid_ids, a))

# ---- write input deck ----
L = []
w = L.append
w("*HEADING\nv16 rotor cage beam model, joint=%s" % JOINT)
w("*NODE")
for i, (x, y, z) in nodes.items():
    w("%d,%.6f,%.6f,%.6f" % (i, x, y, z))
for es in sorted({e[1] for e in elems}):
    w("*ELEMENT,TYPE=B32R,ELSET=%s" % es)
    for e in elems:
        if e[1] == es:
            w("%d,%d,%d,%d" % (e[0], e[2], e[4], e[3]))   # CalculiX B32: end, mid, end
w("*ELSET,ELSET=EALL\nESHAFT,EHUB,EHUBV,EARM,ERIM,ESPAR")
for m, (E, nu, rho) in MATS.items():
    w("*MATERIAL,NAME=%s\n*ELASTIC\n%g,%g\n*DENSITY\n%g" % (m, E, nu, rho))
w("*BEAM SECTION,ELSET=ESHAFT,MATERIAL=CF_TUBE,SECTION=PIPE\n%g,%g\n1.,0.,0." % (SHAFT_RO, SHAFT_T))
w("*BEAM SECTION,ELSET=ESPAR,MATERIAL=CF_SPAR,SECTION=PIPE\n4.,1.\n1.,0.,0.")
SPD_TH = float(os.environ.get("SPD_TH", 1.5))   # spider plate thickness (out-of-plane stiffness)
w("*BEAM SECTION,ELSET=EARM,MATERIAL=CF_PLATE,SECTION=RECT\n%g,6.\n0.,0.,1." % SPD_TH)
w("*BEAM SECTION,ELSET=ERIM,MATERIAL=CF_PLATE,SECTION=RECT\n%g,4.\n0.,0.,1." % SPD_TH)
w("*BEAM SECTION,ELSET=EHUB,MATERIAL=AL,SECTION=RECT\n6.,20.\n0.,0.,1.")
w("*BEAM SECTION,ELSET=EHUBV,MATERIAL=AL,SECTION=PIPE\n11.,6.\n1.,0.,0.")
if eq:
    for (a, b, d) in eq:
        w("*EQUATION\n2\n%d,%d,1.,%d,%d,-1." % (a, d, b, d))
nb1, nb2, npul = shaft_nodes[Z_BRG1], shaft_nodes[Z_BRG2], shaft_nodes[Z_PULLEY]
w("*NSET,NSET=NBRG1\n%d\n*NSET,NSET=NBRG2\n%d\n*NSET,NSET=NPUL\n%d" % (nb1, nb2, npul))
w("*NSET,NSET=NHUBLO\n%d\n*NSET,NSET=NHUBHI\n%d" % (hub_lo, hub_hi))
w("*NSET,NSET=NTIPS\n" + ",".join(str(n) for n in tips["lo"] + tips["hi"]))
w("*NSET,NSET=NFEET\n" + ",".join(str(f) for f, _, _ in spar_nodes))
midspan = [ids[len(ids) // 2] for _, ids, _ in spar_nodes]
w("*NSET,NSET=NSPARMID\n" + ",".join(str(n) for n in midspan))
w("*BOUNDARY\nNBRG1,1,3\nNBRG2,1,2\nNPUL,6,6")

# step 1: operating loads
w("*STEP\n*STATIC")
w("*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1." % (OMEGA ** 2))
w("*CLOAD")
for foot, ids, a in spar_nodes:
    span_nodes = ids[1:-1]
    fx = THRUST / N / len(span_nodes)                       # thrust along +x
    ft = TORQUE_NMM / (N * R) / len(span_nodes)            # tangential (aero drag)
    for n in span_nodes:
        w("%d,1,%.6f" % (n, fx - ft * (-math.sin(a))))
        w("%d,2,%.6f" % (n, -ft * math.cos(a)))
    w("%d,1,%.6f" % (foot, -ROD_F * math.cos(a)))           # rod pull, radially inward
    w("%d,2,%.6f" % (foot, -ROD_F * math.sin(a)))
w("*NODE PRINT,NSET=NHUBLO\nU\n*NODE PRINT,NSET=NHUBHI\nU\n*NODE PRINT,NSET=NSPARMID\nU")
w("*NODE PRINT,NSET=NTIPS\nU\n*NODE PRINT,NSET=NFEET\nU")
w("*NODE PRINT,NSET=NBRG1,TOTALS=YES\nRF\n*NODE PRINT,NSET=NBRG2,TOTALS=YES\nRF")
w("*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
# step 2: modes about the spinning, prestressed state
w("*STEP,PERTURBATION\n*FREQUENCY\n10\n*NODE FILE\nU\n*END STEP")
deck = OUT / ("cage_%s%s.inp" % (JOINT, TAG))
deck.write_text("\n".join(L) + "\n")
# step-less unprestressed modal deck (non-rotating)
L2 = [l for l in L]
i = L2.index("*STEP\n*STATIC")
L2 = L2[:i] + ["*STEP\n*FREQUENCY\n10\n*NODE FILE\nU\n*END STEP"]
(OUT / ("cage_%s%s_modal0.inp" % (JOINT, TAG))).write_text("\n".join(L2) + "\n")
print("wrote", deck, "nodes", len(nodes), "elements", len(elems), "omega", round(OMEGA, 2))
