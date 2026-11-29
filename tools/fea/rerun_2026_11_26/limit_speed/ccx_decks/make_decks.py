"""PREPARED, NOT RUN (CalculiX is not installed; installing needs the user's approval).

Writes CalculiX decks of the rotor-cage compliance model (tools/fea/cage_netload.py, imported read-only; its
static_case() is NOT called because it writes into tools/fea/runs) for CAD v21.3:
  shaft 20 x 17.5 CFRP, 61804 span 70 (lower bearing z 269.5, CART_Z0 267), spar wall 0.8,
  crank pins Ø4: SECTION=CIRC gets 4.0 (CalculiX reads the diameter; audit A04/A05: the project passed 1.5 / 2.0),
  rod load points at the CAD 684ZZ centres z -25.5 / -30.5 / -35.5 / -40.5, crank mid-plane z -17.25,
  bearing springs 7.5 / 15 / 30 N/um per bearing per axis and rigid; net rod load 0 and 35 N; 2505 rpm; belt 100 N.
What the runs will compute: the shift of the crank pins per newton of net rod load, c_cage = -(u(35) - u(0)) / 35,
for each support case.  post_decks.py then adds the frame (0.008 + 0.001 mm/N) and eccentric-pin (0.00017 mm/N)
terms and compares with the superposition values used in limit_speed.py (limit_speed.json "compliance").
Check of this generator: with the v19f settings it must reproduce tools/fea/runs/netload/
st_S50_F35_B100_k15000_2290_v19f.inp line for line (printed below).
Usage: python -P -E -B make_decks.py      (writes *.inp and run_decks.sh in this folder)
"""
from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FEA = HERE.parents[2]
sys.path.insert(0, str(FEA))


def load_cn(env):
    for k, v in env.items():
        os.environ[k] = v
    if "cage_netload" in sys.modules:
        del sys.modules["cage_netload"]
    return importlib.import_module("cage_netload")


def check_v19f():
    cn = load_cn(dict(CART_Z0="267", BLADE_SHELL_G="14.5", EPIN_R="1.5", EPIN_RHO_X="1.0", SPAR_T="1.0", HUB_MASS_G="0",
                      SPAR_ROOT_MASS_G="0"))
    m = cn.Model(50.0, 15000.0)
    job = "st_S50_F35_B100_k15000_2290_v19f"
    txt = m.deck(m.static_steps(2290.0, 35, 100.0), job)
    ref = (FEA / "runs" / "netload" / (job + ".inp")).read_text()
    a, b = txt.splitlines(), ref.splitlines()

    def same(x, y):                     # numerically equal lines ("1" and "1." are the same number)
        if x == y:
            return True
        px, py = x.split(","), y.split(",")
        try:
            return len(px) == len(py) and all(abs(float(p) - float(q)) < 1e-12 for p, q in zip(px, py))
        except ValueError:
            return False
    diff = [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if not same(x, y)]
    print("v19f reproduction: %d / %d lines, %d differ, length %d vs %d" % (len(a), len(b), len(diff), len(a), len(b)))
    for d in diff[:5]:
        print("   ", d)
    return len(diff) == 0 and len(a) == len(b)


def main():
    ok = check_v19f()
    cn = load_cn(dict(CART_Z0="267", BLADE_SHELL_G="16.13", EPIN_R="4.0", EPIN_RHO_X="1.0", SPAR_T="0.8",
                      HUB_MASS_G="0", SPAR_ROOT_MASS_G="0"))
    cn.SHAFT_RO, cn.SHAFT_T = 10.0, 1.25                     # 20 x 17.5
    cn.Z_CRANK = -17.25                                      # crank mid-plane (CAD -19.5 .. -15.0)
    cn.Z_ROD = [-25.5, -30.5, -35.5, -40.5]                  # CAD 684ZZ centres
    jobs = []
    for k in (7500.0, 15000.0, 30000.0, None):
        for f in (0, 35):
            m = cn.Model(70.0, k)
            job = "v213_S70_F%d_%s" % (f, "k%d" % k if k else "rigid")
            (HERE / (job + ".inp")).write_text(m.deck(m.static_steps(2505.0, f, 100.0), job))
            jobs.append(job)
    sh = ["#!/bin/bash", "# Run in WSL from this folder, one job at a time, 2 threads (task rule 4). Not run on 26 Nov:",
          "# CalculiX is not installed.", "set -e", 'CCX=${CCX:-~/mamba/envs/fea/bin/ccx}']
    sh += ["OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i %s > %s.log 2>&1" % (j, j) for j in jobs]
    sh += ["python3 post_decks.py || echo 'run post_decks.py with Windows python: python -P -E -B post_decks.py'"]
    (HERE / "run_decks.sh").write_text("\n".join(sh) + "\n")
    print("generator check", "PASS" if ok else "FAIL", "; wrote", len(jobs), "decks:", ", ".join(jobs))


if __name__ == "__main__":
    main()
