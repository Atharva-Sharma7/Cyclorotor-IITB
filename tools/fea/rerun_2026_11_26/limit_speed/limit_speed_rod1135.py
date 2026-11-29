"""Limit speed for the 113.5 mm rod under study, INERTIA AND FRICTION ONLY (no aero: the rod1135 CFD is still
running), compared with the 115.08 mm rod on the same basis.  Same compliance cases and solver as limit_speed.py.
When the rod1135 CFD exists: run ../loads/cfd_blade_loads.py on it and pass its npz here with --aero.
Usage: python -P -E -B limit_speed_rod1135.py [--aero <npz>]   -> limit_speed_rod1135.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import limit_speed as ls  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aero", default=None)
    a = ap.parse_args()
    if a.aero:
        ls.AERO = a.aero
    af = 1.0 if a.aero else 0.0
    out = {}
    for rod, emax in ((115.08, 19.9), (113.5, 21.45)):
        e_grid = np.round(np.arange(8.0, emax + 1e-6, 0.05), 3)
        e, Fa, Fc = ls.fcurve("SF16", 0.0, af, rod=rod, e_grid=e_grid)
        cur = ls.Curve(e, Fa, Fc)
        rows = []
        for k in (7.5, 15.0, 30.0):
            c = ls.c_total(k)
            for et in (14.0, 14.4):
                es = cur.e_set_for(et, c, ls.N_OP)
                rows.append(dict(k=k, c=c, e_target=et, e_set=es, fold_nominal=cur.fold(es, c),
                                 fold_c125_retrimmed=cur.fold(cur.e_set_for(et, 1.25 * c, ls.N_OP), 1.25 * c),
                                 fold_c125_untrimmed=cur.fold(es, 1.25 * c)))
        out[str(rod)] = dict(F14=[float(np.interp(14.0, e, Fa)), float(np.interp(14.0, e, Fc))], e_max=float(e[-1]),
                             aero_factor=af, rows=rows)
        for r in rows:
            print("rod %.2f k %4.1f e_t %.1f e_set %.3f fold %s  +25%% retrim %s  untrim %s" % (
                rod, r["k"], r["e_target"], r["e_set"], ls.fmt(r["fold_nominal"]), ls.fmt(r["fold_c125_retrimmed"]),
                ls.fmt(r["fold_c125_untrimmed"])))
        print("   F(14) along/across", ["%.2f" % x for x in out[str(rod)]["F14"]])
    (HERE / ("limit_speed_rod1135%s.json" % ("" if not a.aero else "_aero"))).write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
