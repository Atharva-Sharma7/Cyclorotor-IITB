"""FEA model D: 7075-T6 pitch crank (blade 1) as a 3D solid from cad/cyclorotor_v16.stp.
BC: spar-bore surface fixed (clamped on the spar). Load: rod force 46 N (worst,
mechanical research, CG 5 mm aft) applied at the crank-pin location along the rod
direction (pin -> eccentric), plus crank self-centrifugal at 1880 rpm.
The rod force reverses once per revolution -> fully reversed fatigue check.
Usage: python tools/fea/crank_solid.py
"""
import math
from pathlib import Path

import gmsh

R, D, E, L = 110.0, 25.0, 14.0, 115.08
F_ROD, OMEGA = 46.0, 1880 * 2 * math.pi / 60


def wrap(a):
    while a > math.pi: a -= 2 * math.pi
    while a <= -math.pi: a += 2 * math.pi
    return a


# blade-1 kinematics at rotor angle 0 (same solver as cyclorotor_v16.lsp)
P = (R, 0.0); Ept = (E, 0.0); tg = -math.pi / 2
wx, wy = P[0] - Ept[0], P[1] - Ept[1]; wl = math.hypot(wx, wy)
r = (L * L - D * D - wl * wl) / (2 * D * wl); b = math.atan2(wy, wx); dl = math.acos(r)
al = min((b - dl, b + dl), key=lambda a: abs(wrap(a - tg)))
Qp = (P[0] + D * math.cos(al), P[1] + D * math.sin(al))
u = ((Ept[0] - Qp[0]), (Ept[1] - Qp[1])); un = math.hypot(*u); u = (u[0] / un, u[1] / un)

gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.importShapes("cad/cyclorotor_v16.stp"); gmsh.model.occ.synchronize()
crank = None
for dim, tag in gmsh.model.getEntities(3):
    x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(dim, tag)
    if abs((z1 - z0) - 4.0) < 0.2 and z1 < -5 and x0 - 1 < P[0] < x1 + 1 and y0 - 1 < P[1] < y1 + 1 \
            and x0 - 1 < Qp[0] < x1 + 1 and y0 - 1 < Qp[1] < y1 + 1:
        crank = tag
assert crank, "crank not found"
gmsh.model.occ.remove([(3, t) for d, t in gmsh.model.getEntities(3) if t != crank], recursive=True)
gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", 0.6); gmsh.option.setNumber("Mesh.ElementOrder", 2)
gmsh.model.mesh.generate(3)
nt, xyz, _ = gmsh.model.mesh.getNodes()
N = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]) for i, t in enumerate(nt)}
et, en = gmsh.model.mesh.getElementsByType(11)
gmsh.finalize()

bore = [i for i, (x, y, z) in N.items() if abs(math.hypot(x - P[0], y - P[1]) - 4.05) < 0.05]
pin = [i for i, (x, y, z) in N.items() if math.hypot(x - Qp[0], y - Qp[1]) < 1.5]
Lk = ["*HEADING\nv16 crank 7075", "*NODE"] + ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in N.items()]
Lk.append("*ELEMENT,TYPE=C3D10,ELSET=ECRANK")
for k, e in enumerate(et):
    n = [int(v) for v in en[10 * k:10 * k + 10]]; n[8], n[9] = n[9], n[8]
    Lk.append("%d," % e + ",".join(map(str, n)))
Lk.append("*NSET,NSET=NBORE\n" + "\n".join(",".join(map(str, bore[i:i + 12])) for i in range(0, len(bore), 12)))
Lk += ["*MATERIAL,NAME=AL7075\n*ELASTIC\n71700,0.33\n*DENSITY\n2.81e-9",
       "*SOLID SECTION,ELSET=ECRANK,MATERIAL=AL7075", "*BOUNDARY\nNBORE,1,3",
       "*STEP\n*STATIC\n*DLOAD\nECRANK,CENTRIF,%.2f,0.,0.,0.,0.,0.,1.\n*CLOAD" % OMEGA ** 2]
f = F_ROD / len(pin)
for i in pin:
    Lk.append("%d,1,%.6f\n%d,2,%.6f" % (i, f * u[0], i, f * u[1]))
Lk.append("*EL PRINT,ELSET=ECRANK\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
Path("tools/fea/runs/crank_solid.inp").write_text("\n".join(Lk) + "\n")
print("crank tag", crank, "nodes", len(N), "tets", len(et), "bore", len(bore), "pin", len(pin),
      "Q", [round(v, 2) for v in Qp], "rod dir", [round(v, 3) for v in u])
