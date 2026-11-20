"""Medium mesh for the grid-convergence (GCI) run: the production O-grid refined by r = 1.414.

RECONSTRUCTED on 20 Nov 2026. The original remesh.py was not committed at the 13 Nov hand-over; this
file rebuilds it from its description in docs/research/CFD_results_v18.md section 4:
  "refinement 1.414 in layers, first-cell height and cell sizes; surface count 180 instead of 212,
   because 212 produced inverted cells at the blunt trailing-edge corners; 446,196 cells".
The production generator command is kept unchanged (make_cyclo2d.py, same motion tables at 2284 rpm,
8 revolutions); only the mesher arguments are refined:
  first cell y1 / r, wall-normal layers x r (31), trailing-edge points x r (5), all triangle sizes / r,
  surface points 180 (not 150 x r = 212), boundary-layer thickness unchanged.
Run from the repo root:
  python cfd/og_medium/remesh.py <case_dir>
then copy cfd/og_medium/system/controlDict into the case (as-run end time and write interval).
"""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "cfd"))
import mesh_ogrid  # noqa: E402

R_REF = 1.414
COARSE = dict(y1=2e-5, n_bl=22, n_te=4, lc_wall=6e-4, lc_bd=1.2e-3, lc_rot=2.0e-3, lc_far=0.12)
# integer counts are truncated (int), which reproduces the documented cell count: 446,106 here vs 446,196 as
# run, the same platform offset as the coarse mesh (248,110 here vs 248,194; unstructured fill, Linux vs Windows).
# round() would give 6 trailing-edge points and 447,582 cells.
MEDIUM = dict(y1=COARSE["y1"] / R_REF, n_bl=int(COARSE["n_bl"] * R_REF), n_surf=180,
              n_te=int(COARSE["n_te"] * R_REF), lc_wall=COARSE["lc_wall"] / R_REF,
              lc_bd=COARSE["lc_bd"] / R_REF, lc_rot=COARSE["lc_rot"] / R_REF, lc_far=COARSE["lc_far"] / R_REF)

_build = mesh_ogrid.build


def build_medium(*a, **k):
    k.update(MEDIUM)
    print("medium mesher arguments:", {key: (round(v, 9) if isinstance(v, float) else v) for key, v in MEDIUM.items()})
    return _build(*a, **k)


mesh_ogrid.build = build_medium
case = sys.argv[1]
sys.argv = [str(ROOT / "tools" / "cfd" / "make_cyclo2d.py"), case, "--ogrid", "--rpm", "2284", "--revs", "8",
            "--dtheta", "0.5", "--maxco", "12", "--ramp_revs", "2", "--y1", "2e-5", "--nbl_layers", "22",
            "--nsurf", "150", "--nte", "4"]
runpy.run_path(sys.argv[0], run_name="__main__")
