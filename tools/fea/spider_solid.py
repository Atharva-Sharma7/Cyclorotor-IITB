"""FEA model C: v16 lower spider as a 3D solid (from cad/cyclorotor_v16.stp) -> CalculiX.
Mesh: Gmsh, 2nd-order tets (C3D10). Material: quasi-isotropic CFRP plate (E 50 GPa).
BC: hub bore surface fixed (bonded to the Al hub). Loads: per boss, blade + spar
centrifugal share 55 N radially outward on the bushing-hole surface (110 N per blade
split over two spiders), plus the spider's own centrifugal load at 1880 rpm.
Usage: python tools/fea/spider_solid.py
"""
import math
from pathlib import Path

import gmsh

STEP = "cad/cyclorotor_v16.stp"
OUT = Path("tools/fea/runs"); OUT.mkdir(parents=True, exist_ok=True)
R, F_BOSS, OMEGA = 110.0, 55.0, 1880 * 2 * math.pi / 60

gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.importShapes(STEP)
gmsh.model.occ.synchronize()
# pick the lower spider: thin volume near z = -1.5..0 spanning ~ +/-117 mm
spider = None
for dim, tag in gmsh.model.getEntities(3):
    x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(dim, tag)
    if abs(z1 - z0) < 2.0 and -3 < z0 < 1 and (x1 - x0) > 200 and (y1 - y0) > 200:
        spider = tag
assert spider is not None, "spider volume not found"
others = [(3, t) for d, t in gmsh.model.getEntities(3) if t != spider]
gmsh.model.occ.remove(others, recursive=True)
gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", 1.2)
gmsh.option.setNumber("Mesh.MeshSizeMin", 0.4)
gmsh.option.setNumber("Mesh.ElementOrder", 2)
gmsh.model.mesh.generate(3)
nt, xyz, _ = gmsh.model.mesh.getNodes()
P = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]) for i, t in enumerate(nt)}
et, en = gmsh.model.mesh.getElementsByType(11)          # 10-node tets
gmsh.finalize()

# gmsh tet10 node order -> CalculiX C3D10 order (swap nodes 9 and 10)
L = ["*HEADING\nv16 lower spider solid", "*NODE"]
L += ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in P.items()]
L.append("*ELEMENT,TYPE=C3D10,ELSET=ESPIDER")
for k, e in enumerate(et):
    n = [int(v) for v in en[10 * k:10 * k + 10]]
    n[8], n[9] = n[9], n[8]
    L.append("%d," % e + ",".join(map(str, n)))
hub = [i for i, (x, y, z) in P.items() if math.hypot(x, y) < 7.6 + 0.05]
bosses = {}
for j in range(4):
    a = math.radians(90 * j)
    cx, cy = R * math.cos(a), R * math.sin(a)
    bosses[j] = [i for i, (x, y, z) in P.items() if abs(math.hypot(x - cx, y - cy) - 5.55) < 0.06]
L.append("*NSET,NSET=NHUB\n" + "\n".join(",".join(map(str, hub[i:i + 12])) for i in range(0, len(hub), 12)))
L.append("*MATERIAL,NAME=CF_QI\n*ELASTIC\n50000,0.3\n*DENSITY\n1.55e-9")
L.append("*SOLID SECTION,ELSET=ESPIDER,MATERIAL=CF_QI")
L.append("*BOUNDARY\nNHUB,1,3")
L.append("*STEP\n*STATIC\n*DLOAD\nESPIDER,CENTRIF,%.2f,0.,0.,0.,0.,0.,1.\n*CLOAD" % OMEGA ** 2)
for j, ns in bosses.items():
    a = math.radians(90 * j)
    f = F_BOSS / len(ns)
    for i in ns:
        L.append("%d,1,%.6f\n%d,2,%.6f" % (i, f * math.cos(a), i, f * math.sin(a)))
L.append("*EL PRINT,ELSET=ESPIDER\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
(OUT / "spider_solid.inp").write_text("\n".join(L) + "\n")
print("nodes", len(P), "tets", len(et), "hub nodes", len(hub), "boss nodes", [len(v) for v in bosses.values()])
