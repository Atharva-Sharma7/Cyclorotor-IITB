"""Cut the frozen module CAD (v21.1 rev 6) at mid-span and check the 2D CFD geometry against it.

What it does (the scripted version of "Section mode" in SpaceClaim):
  1. imports cad/cyclorotor_v21_1.stp (83 solids, mm, rotor axis = z),
  2. intersects the 4 blade bodies and the shaft with the plane z = Z_CUT (blade span z 4..254,
     so mid-span is z = 129),
  3. moves the cut faces to z = 0 (Fluent 2D needs the geometry in the XY plane) and writes them
     as fluent/geometry/section_z129.stp (blade outlines incl. spar bore, shaft ring),
  4. measures chord, thickness, pivot position and pitch of every blade and compares the outline
     with the NACA 0015 (open TE) formula that the mesh script uses -> section_measurements.json.

Usage:  python fluent/tools/extract_section.py [--step cad/cyclorotor_v21_1.stp] [--z 129]
"""
import argparse
import json
import math
from pathlib import Path

import gmsh
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--step", default=str(ROOT / "cad/cyclorotor_v21_1.stp"))
ap.add_argument("--z", type=float, default=129.0, help="cut height in mm (blade span z 4..254)")
ap.add_argument("--out", default=str(ROOT / "fluent/geometry"))
args = ap.parse_args()
out = Path(args.out); out.mkdir(parents=True, exist_ok=True)

R_PIV, N = 110.0, 4                       # pivot radius (mm), blade count (CAD v21.1)
TK, PIV = 0.15, 0.25


def naca_half_thickness(x):               # open-TE NACA 4-digit, x in 0..1
    return 5 * TK * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)


gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
occ = gmsh.model.occ
occ.importShapes(args.step); occ.synchronize()
vols = gmsh.model.getEntities(3)


def bbox(t): return gmsh.model.getBoundingBox(3, t)


# blades: the four bodies spanning z 4..254 with a ~50 x 50 mm footprint; shaft: centred, through z
blades = [t for _, t in vols if abs(bbox(t)[2] - 4) < 0.5 and abs(bbox(t)[5] - 254) < 0.5
          and (bbox(t)[3] - bbox(t)[0]) > 20]
shaft = [t for _, t in vols if abs(bbox(t)[0] + bbox(t)[3]) < 0.1 and abs(bbox(t)[1] + bbox(t)[4]) < 0.1
         and bbox(t)[2] < args.z < bbox(t)[5] and (bbox(t)[3] - bbox(t)[0]) < 30]
assert len(blades) == N, blades
# order blades by azimuth of their spar (0, 90, 180, 270 deg)
def az_of(t):
    b = bbox(t); return math.atan2(0.5 * (b[1] + b[4]), 0.5 * (b[0] + b[3])) % (2 * math.pi)
blades.sort(key=lambda t: min(range(N), key=lambda k: abs(((az_of(t) - k * math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi)))

faces, res = [], {"source": Path(args.step).name, "z_cut_mm": args.z, "blades": {}}
for k, t in enumerate(blades + shaft):
    rect = occ.addRectangle(-400, -400, args.z, 800, 800)
    cut, _ = occ.intersect([(3, t)], [(2, rect)], removeObject=False, removeTool=True)
    occ.synchronize()
    faces += cut
    if k >= N:
        b = gmsh.model.getBoundingBox(2, cut[0][1])
        res["shaft_outer_diameter_mm"] = round(b[3] - b[0], 3)
        continue
    s = cut[0][1]
    P = []
    for _, c in gmsh.model.getBoundary([(2, s)], oriented=False):
        lo, hi = gmsh.model.getParametrizationBounds(1, abs(c))
        u = np.linspace(lo[0], hi[0], 200)
        P.append(np.array(gmsh.model.getValue(1, abs(c), u)).reshape(-1, 3)[:, :2])
    P = np.vstack(P)
    az = k * math.pi / 2
    piv = np.array([R_PIV * math.cos(az), R_PIV * math.sin(az)])
    bore = P[np.linalg.norm(P - piv, axis=1) < 4.5]
    P = P[np.linalg.norm(P - piv, axis=1) >= 4.5]
    te = P[np.linalg.norm(P - piv, axis=1).argmax()]      # TE: farthest point from the pivot
    le = P[np.linalg.norm(P - te, axis=1).argmax()]       # LE: farthest point from the TE
    chord = float(np.linalg.norm(te - le))
    u = (le - te) / chord                                  # unit vector TE -> LE
    n = np.array([-u[1], u[0]])
    xs = ((le - P) @ u) / chord                            # 0 at LE, 1 at TE
    ys = ((P - le) @ n) / chord
    dev = max(abs(abs(y) - naca_half_thickness(min(max(x, 0.0), 1.0))) for x, y in zip(xs, ys)) * chord
    tan = np.array([math.sin(az), -math.cos(az)])          # clockwise tangent at the pivot
    pitch = math.degrees(math.atan2(tan[0] * u[1] - tan[1] * u[0], tan @ u))
    res["blades"]["blade%d" % (k + 1)] = dict(
        azimuth_deg=90 * k, pivot_mm=[round(float(v), 3) for v in piv],
        chord_mm=round(chord, 3), max_thickness_mm=round(float(np.ptp(ys)) * chord, 3),
        pivot_fraction_of_chord=round(float(np.linalg.norm(piv - le)) / chord, 4),
        pitch_deg_vs_cw_tangent=round(pitch, 3),
        max_deviation_from_naca0015_mm=round(float(dev), 4),
        spar_bore_diameter_mm=round(float(2 * np.linalg.norm(bore - bore.mean(0), axis=1).mean()), 2) if len(bore) else None)

# keep only the cut faces, move them to z = 0, write STEP (mm)
keep = {f for f in faces}
occ.remove([e for e in gmsh.model.getEntities(3)], recursive=True)
occ.synchronize()
occ.remove([e for e in gmsh.model.getEntities(2) if e not in keep], recursive=True)
occ.translate(list(keep), 0, 0, -args.z)
occ.synchronize()
gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
gmsh.write(str(out / "section_z129.stp"))
gmsh.finalize()
(out / "section_measurements.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
