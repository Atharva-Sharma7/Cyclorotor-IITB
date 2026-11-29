"""Write the motion tables (constant/dynamicMeshDict) of a cyclo2d case for a longer run, without meshing.

It runs the unchanged generator tools/cfd/make_cyclo2d.py with its mesher stubbed out (no gmsh, no mesh),
so the tables come from exactly the code that made the production case. The generator writes a whole case
folder; only constant/dynamicMeshDict is used. Used on 27 Nov 2026 to extend the production tables (which
end at 13.0 revolutions) for the v21.3 restarts:

    python make_tables.py OUTDIR --ogrid --rpm 2284 --revs 21 --dtheta 0.5 --maxco 12 --ramp_revs 2

OUTDIR is deleted and re-created by the generator. Check the result with compare_tables.py.
"""
import runpy
import sys
import types
from pathlib import Path

GEN = Path(__file__).resolve().parents[2] / "tools" / "cfd" / "make_cyclo2d.py"

sys.modules["gmsh"] = types.ModuleType("gmsh")                     # never called on the O-grid path
_og = types.ModuleType("mesh_ogrid")
_og.build = lambda *a, **k: (0, 1.0, [])                            # (cells, BL ratio, patch names)
sys.modules["mesh_ogrid"] = _og

if len(sys.argv) < 3 or "--ogrid" not in sys.argv:
    sys.exit("usage: python make_tables.py OUTDIR --ogrid [make_cyclo2d.py options]")
sys.argv = [str(GEN)] + sys.argv[1:]
runpy.run_path(str(GEN), run_name="__main__")
