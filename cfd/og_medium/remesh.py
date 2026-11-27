"""Medium-mesh (GCI) O-grid for cfd/og_medium: the production O-grid refined by r = 1.414.

Reconstructed 2026-11-20 from the description in docs/research/CFD_results_v18.md §4 (the original
script was not in the hand-over copy): refinement 1.414 applied to the number of boundary-layer
layers, the first-cell height and every cell size; surface points 180 instead of 150*1.414 = 212
(212 inverted cells at the blunt TE corners). Acceptance check: the cell count must equal the
recorded value in case_meta.txt (cells_gmsh = 446196).
Result of this reconstruction: 446224 cells (n_bl 31, n_te 5, int() truncation), +28 cells
(0.006 %) vs the record; effective r = 1.341 vs 1.34 recorded. Variants tried: n_bl/n_te 31/6 447690,
30/6 446238, 30/5 444776, 30/4 445128.

Geometry, pivots and initial pitch angles are identical to make_cyclo2d.py (e = 14 mm, rod 115.08 mm).
Only cyclo2d.msh is written; the dictionaries in cfd/og_medium/{0,constant,system} are used as committed.

Usage:  python cfd/og_medium/remesh.py <out_dir> [--r 1.414] [--nsurf 180] [--nte N]
"""
import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "cfd"))
from mesh_ogrid import build  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--r", type=float, default=1.414)
ap.add_argument("--nsurf", type=int, default=180)
ap.add_argument("--nte", type=int, default=0, help="TE points (default int(4 * r) = 5)")
ap.add_argument("--nbl", type=int, default=0, help="BL layers (default int(22 * r) = 31)")
args = ap.parse_args()
r = args.r

# ---- rotor geometry: identical to make_cyclo2d.py ----
N, R, C, TK, PIV = 4, 0.110, 0.070, 0.15, 0.25
D, E, L, SENSE = 0.025, 0.014, 0.11508, -1.0
R_SHAFT, R_BD = 0.0075, 0.060
R_ROT = R + R_BD + 0.008
RD = 20 * R
SPAN = 0.001


def wrap(a):
    while a > math.pi: a -= 2 * math.pi
    while a <= -math.pi: a += 2 * math.pi
    return a


def alpha(az):
    p = (R * math.cos(az), R * math.sin(az))
    tg = az + SENSE * math.pi / 2
    wx, wy = p[0] - E, p[1]
    wl = math.hypot(wx, wy)
    rr = (L * L - D * D - wl * wl) / (2 * D * wl)
    b, dl = math.atan2(wy, wx), math.acos(max(-1, min(1, rr)))
    return min((b - dl, b + dl), key=lambda a: abs(wrap(a - tg)))


piv = [(R * math.cos(2 * math.pi * j / N), R * math.sin(2 * math.pi * j / N)) for j in range(N)]
a0 = [alpha(2 * math.pi * j / N) for j in range(N)]

# ---- production (coarse) O-grid parameters, divided by r ----
coarse = dict(y1=2e-5, n_bl=22, n_te=4, lc_wall=6e-4, lc_bd=1.2e-3, lc_rot=2.0e-3, lc_far=0.12)
kw = dict(y1=coarse["y1"] / r,
          n_bl=args.nbl or int(coarse["n_bl"] * r),
          n_surf=args.nsurf,
          n_te=args.nte or int(coarse["n_te"] * r),
          lc_wall=coarse["lc_wall"] / r, lc_bd=coarse["lc_bd"] / r,
          lc_rot=coarse["lc_rot"] / r, lc_far=coarse["lc_far"] / r)
out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
ncells, ratio, names = build(out / "cyclo2d.msh", N, R, C, TK, PIV, piv, a0, R_SHAFT, R_BD, R_ROT, RD, SPAN, **kw)
print("medium O-grid:", kw)
print("cells", ncells, "(target 446196)", "BL growth ratio %.3f" % ratio,
      "effective r %.3f" % math.sqrt(ncells / 248194))
