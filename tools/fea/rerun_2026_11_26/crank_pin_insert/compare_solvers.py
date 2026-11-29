"""Compare two CalculiX runs of the same deck step by step (direct SPOOLES against the iterative solver).

    python compare_solvers.py <job_spooles> <job_iterative>      e.g. crank_v213_L1 crank_v213_L1_it

Prints, per unit-case step, the largest displacement difference relative to the largest displacement of the step,
and writes compare_solvers_<job>.json. Used on 27 Nov 2026 to decide which unit cases may come from the iterative
solver on the meshes too large for SPOOLES in the laptop's memory.
"""
import json
import sys

import numpy as np

import common as C
import post_ccx as P

a_job, b_job = sys.argv[1], sys.argv[2]
meta = json.loads((C.DECKS / (a_job + ".json")).read_text())
names = [u["name"] for u in meta["unit_cases"]]
A = P.read_frd_disp(C.DECKS / (a_job + ".frd"))
B = P.read_frd_disp(C.DECKS / (b_job + ".frd"))
assert len(A) == len(B) == len(names), (len(A), len(B), len(names))
out = {}
for nm, sa, sb in zip(names, A, B):
    ids = [i for i in sa if i in sb]
    ua = np.array([sa[i] for i in ids]); ub = np.array([sb[i] for i in ids])
    ref = np.abs(ua).max()
    rel = float(np.abs(ua - ub).max() / ref) if ref > 0 else float("nan")
    out[nm] = dict(max_u=float(ref), max_rel_diff=rel)
    print("%-4s max|u| %.3e  max|du|/max|u| %.2e" % (nm, ref, rel))
(C.HERE / ("compare_solvers_%s.json" % a_job)).write_text(json.dumps(out, indent=1))
