"""Rotor cage + shaft stress render for CAD v21.1 (20 x 17.5 CFRP shaft, 61804, span 70, 2490 rpm,
design load 60 N net + belt 130 N, bearings 15 N/um), beam model from cage_netload.py with the v21 geometry
settings of window_v21.py. Writes figures/fea_template/v20_cage_vm.png and v20_cage_disp.png (file names kept
for the report; content is v21.1).
Usage: python tools/fea/render_cage_v21_1.py
"""
import json
import os
import sys
from pathlib import Path

os.environ.update(CART_Z0="267", BLADE_SHELL_G="14.5", EPIN_R="2.0", EPIN_RHO_X="1.9", SPAR_T="0.8",
                  TAG="_v211")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import cage_netload as cn  # noqa: E402
import render_template as rt  # noqa: E402

if __name__ == "__main__":
    cn.SHAFT_RO, cn.SHAFT_T = 10.0, 1.25
    r = cn.static_case(70.0, 60, rpm=2490.0, belt=130.0, k=15000.0)
    print(json.dumps({k: r[k] for k in ("job", "smax", "pins")}, default=float))
    rt.do(r["job"], cn.RUNS, "Rotor cage + shaft, CAD v21.1 (20 × 17.5, span 70, 2490 rpm, 60 N net, belt 130 N)",
          view=(15, -60), scale=10, name="v20_cage", sets={"ESHAFT", "EHUB", "EHUBV", "EARM", "ERIM", "ESPAR"},
          note="beam model (B32R expanded); crank-pin stubs omitted (Ø4 pin solid FEA: 120 MPa)")
    (HERE / "runs" / "netload" / "cage_v21_1_stats.json").write_text(json.dumps(rt.STATS, indent=1, default=float))
