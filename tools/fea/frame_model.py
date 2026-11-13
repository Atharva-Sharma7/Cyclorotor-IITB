"""FEA model B: v16 stationary frame (2 CFRP 3-arm side plates + 3 CFRP standoffs)
as a CalculiX beam model with lumped masses. Units mm, N, t, s.

Mounting assumption: module bolted to the vehicle at the three UPPER-plate standoff
bosses (all DOF fixed) -> the lower plate (eccentric turntable) hangs. This is the
conservative case for eccentric-to-rotor misalignment.
Loads (static, worst combination):
  * rotor thrust 12 N lateral (+x) at the bearing cartridge + cantilever moment
    12 N x lever (cartridge centre to rotor mid-span)
  * belt pull 100 N on the shaft pulley towards the motor (and -100 N at the motor)
  * eccentric-pin resultant 60 N (+x, worst rod-sum estimate) at the lower plate hub
  * 3 g lateral manoeuvre on lumped masses (rotor 199 g, motor 68 g, servo 22 g,
    turntable+pin 13 g)
Outputs: deflections at cartridge, lower hub and motor; relative lateral offset
lower-hub vs cartridge (eccentric misalignment); max stresses; frame modes.
"""
import math
import os
from pathlib import Path
MOUNT = os.environ.get("MOUNT", "upper")        # upper | both
SO_RO = float(os.environ.get("SO_RO", 3.0)); SO_T = float(os.environ.get("SO_T", 1.0))
PL_T = float(os.environ.get("PL_T", 2.0)); PL_W = float(os.environ.get("PL_W", 10.0))
TAG = os.environ.get("TAG", "")
PL_RHO = float(os.environ.get("PL_RHO", 1.55e-9))   # upper sandwich plate: density over equivalent thickness

OUT = Path("tools/fea/runs")
R_SO, ANGS = 180.0, (90.0, 210.0, 330.0)
Z_LO, Z_HI = -53.5, 269.5           # plate mid-planes (from cyclorotor_v16.lsp layout)
CZ = Z_HI + 1.0
Z_CART = CZ + 12.5
Z_PUL = CZ + 25 + 3 + 3.5
MOTOR = (75 * math.cos(math.radians(30)), 75 * math.sin(math.radians(30)))
ROTOR_MID = 4 + 125.0
G = 9810.0                           # mm/s^2

nodes, elems, key = {}, [], {}


def node(x, y, z):
    k = (round(x, 5), round(y, 5), round(z, 5))
    if k not in key:
        key[k] = len(nodes) + 1
        nodes[key[k]] = (x, y, z)
    return key[k]


def line(p, q, nel, es):
    pts = [tuple(p[i] + (q[i] - p[i]) * k / (2 * nel) for i in range(3)) for k in range(2 * nel + 1)]
    ids = [node(*pt) for pt in pts]
    for e in range(nel):
        elems.append((len(elems) + 1, es, ids[2 * e], ids[2 * e + 1], ids[2 * e + 2]))
    return ids


# plates (arms from hub centre), standoffs, cartridge post, motor arm, pulley/motor posts
hub_lo, hub_hi = node(0, 0, Z_LO), node(0, 0, Z_HI)
so_top, so_bot = [], []
for a in ANGS:
    x, y = R_SO * math.cos(math.radians(a)), R_SO * math.sin(math.radians(a))
    line((0, 0, Z_LO), (x, y, Z_LO), 10, "EPLATEL")
    line((0, 0, Z_HI), (x, y, Z_HI), 10, "EPLATEU")
    line((x, y, Z_LO), (x, y, Z_HI), 24, "ESTANDOFF")
    so_top.append(node(x, y, Z_HI))
    so_bot.append(node(x, y, Z_LO))
line((0, 0, Z_HI), (MOTOR[0], MOTOR[1], Z_HI), 6, "EPLATEU")
line((0, 0, Z_HI), (0, 0, Z_CART), 2, "ECART")
mot_ids = line((MOTOR[0], MOTOR[1], Z_HI), (MOTOR[0], MOTOR[1], Z_PUL), 3, "EMOTOR")
n_cart = node(0, 0, Z_CART)
n_mot = node(MOTOR[0], MOTOR[1], Z_PUL)
n_motc = mot_ids[2]   # node on the motor post (mass attached here)

L = ["*HEADING\nv16 frame beam model", "*NODE"]
L += ["%d,%.5f,%.5f,%.5f" % (i, *p) for i, p in nodes.items()]
for es in sorted({e[1] for e in elems}):
    L.append("*ELEMENT,TYPE=B32R,ELSET=%s" % es)
    L += ["%d,%d,%d,%d" % (e[0], e[2], e[3], e[4]) for e in elems if e[1] == es]
L.append("*ELSET,ELSET=EALL\nEPLATEU,EPLATEL,ESTANDOFF,ECART,EMOTOR")
L.append("*MATERIAL,NAME=CF_PLATE\n*ELASTIC\n50000,0.3\n*DENSITY\n1.55e-9")
L.append("*MATERIAL,NAME=CF_SANDWICH\n*ELASTIC\n50000,0.3\n*DENSITY\n%g" % PL_RHO)
L.append("*MATERIAL,NAME=CF_TUBE\n*ELASTIC\n110000,0.3\n*DENSITY\n1.55e-9")
L.append("*MATERIAL,NAME=AL\n*ELASTIC\n70000,0.33\n*DENSITY\n2.7e-9")
L.append("*BEAM SECTION,ELSET=EPLATEU,MATERIAL=CF_SANDWICH,SECTION=RECT\n%g,%g\n0.,0.,1." % (PL_T, PL_W))
if os.environ.get("PLL") == "sandwich":
    L.append("*BEAM SECTION,ELSET=EPLATEL,MATERIAL=CF_SANDWICH,SECTION=RECT\n%g,%g\n0.,0.,1." % (PL_T, PL_W))
else:
    L.append("*BEAM SECTION,ELSET=EPLATEL,MATERIAL=CF_PLATE,SECTION=RECT\n2.,10.\n0.,0.,1.")
L.append("*BEAM SECTION,ELSET=ESTANDOFF,MATERIAL=CF_TUBE,SECTION=PIPE\n%g,%g\n1.,0.,0." % (SO_RO, SO_T))
L.append("*BEAM SECTION,ELSET=ECART,MATERIAL=AL,SECTION=PIPE\n14.5,2.5\n1.,0.,0.")
L.append("*BEAM SECTION,ELSET=EMOTOR,MATERIAL=AL,SECTION=PIPE\n15.,3.\n1.,0.,0.")
# lumped masses (tonnes)
masses = {"MROTOR": (n_cart, 199e-6), "MMOTOR": (n_motc, 68e-6), "MLOWER": (hub_lo, 35e-6)}
eid = len(elems)
for nm, (n, m) in masses.items():
    eid += 1
    L.append("*ELEMENT,TYPE=MASS,ELSET=%s\n%d,%d\n*MASS,ELSET=%s\n%g" % (nm, eid, n, nm, m))
L.append("*NSET,NSET=NFIX\n" + ",".join(map(str, so_top)))
for nm, n in (("NCART", n_cart), ("NLO", hub_lo), ("NMOT", n_motc)):
    L.append("*NSET,NSET=%s\n%d" % (nm, n))
L.append("*NSET,NSET=NSOBOT\n" + ",".join(map(str, so_bot)))
L.append("*BOUNDARY\nNFIX,1,6" + ("\nNSOBOT,1,6" if MOUNT == "both" else ""))
bx, by = math.cos(math.radians(30)), math.sin(math.radians(30))
L.append("*STEP\n*STATIC\n*CLOAD")
L.append("%d,1,12." % n_cart)
L.append("%d,5,%.3f" % (n_cart, 12.0 * (Z_CART - ROTOR_MID)))   # cantilever moment about y
L.append("%d,1,%.3f\n%d,2,%.3f" % (n_cart, 100 * bx, n_cart, 100 * by))
L.append("%d,1,%.3f\n%d,2,%.3f" % (n_mot, -100 * bx, n_mot, -100 * by))
L.append("%d,1,60." % hub_lo)
L.append("*DLOAD\nMROTOR,GRAV,%g,1.,0.,0.\nMMOTOR,GRAV,%g,1.,0.,0.\nMLOWER,GRAV,%g,1.,0.,0.\nEALL,GRAV,%g,1.,0.,0." % ((3 * G,) * 4))
L.append("*NODE PRINT,NSET=NCART\nU\n*NODE PRINT,NSET=NLO\nU\n*NODE PRINT,NSET=NMOT\nU\n*NODE PRINT,NSET=NSOBOT\nU")
L.append("*EL PRINT,ELSET=EALL\nS\n*END STEP")
L.append("*STEP\n*FREQUENCY\n8\n*NODE FILE\nU\n*END STEP")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / ("frame%s.inp" % TAG)).write_text("\n".join(L) + "\n")
print("frame.inp nodes", len(nodes), "elements", len(elems))
