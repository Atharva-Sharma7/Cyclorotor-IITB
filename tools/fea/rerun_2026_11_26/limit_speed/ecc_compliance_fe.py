"""Eccentric-pin compliance from the v21.3 insert FE (clamped pin + insert), for the limit-speed analysis.

    python ecc_compliance_fe.py insert213_e110_L1 [more jobs]

limit_speed.py adds C_ECC_PIN, the mean deflection of the four MR84ZZ points of a bare dia-4 steel cantilever
fixed at the old boss top (z -43), loads at h = 18 / 13 / 8 / 3 mm, per newton of total rod load. The CAD v21.3
pin is clamped by a 7 x 1.5 collar on a 4 mm boss (collar top z -42.0), so its free length and the support differ.
The insert decks give the full value (pin bending + collar clamp + boss, web and disc of the insert, on the
idealised 6800 / disc supports): with RjX = 1 N along +x at band j, the mean x-displacement of band i is u_ij;
for equal loads of 1/4 N, c_ecc = (1/16) sum_i sum_j u_ij. Supports are rigid, so the 6800 bearing, the
turntable and the lower plate are still outside this term (they sit in c_frame).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CPI = HERE.parent / "crank_pin_insert"
sys.path.insert(0, str(CPI))
import common as C          # noqa: E402
import post_ccx as P        # noqa: E402


def hand_bare_cantilever(h):
    EI = 210000.0 * math.pi * 4.0 ** 4 / 64
    tot = 0.0
    for hi in h:
        for hj in h:
            lo, hi_ = min(hi, hj), max(hi, hj)
            tot += lo * lo * (3 * hi_ - lo) / (6 * EI)
    return tot / 16.0


def fe_compliance(job):
    m = np.load(CPI / "meshes" / (job + ".npz"))
    meta = json.loads((CPI / "decks" / (job + ".json")).read_text())
    steps = P.read_frd_disp(CPI / "decks" / (job + ".frd"))
    names = [u["name"] for u in meta["unit_cases"]]
    X = m["X"]; nid = m["nid"]
    e = meta["e_set"]
    rr = np.hypot(X[:, 0] - e, X[:, 1])
    u = np.zeros((4, 4))
    for j in range(4):
        st = steps[names.index("R%dX" % (j + 1))]
        for i, zc in enumerate(C.MR84_ZC):
            band = (np.abs(rr - C.EPIN_R) < 1e-4) & (np.abs(X[:, 2] - zc) <= C.MR84_W / 2 + 1e-9)
            u[i, j] = np.mean([st[int(n)][0] for n in nid[band]])
    return u, u.sum() / 16.0


if __name__ == "__main__":
    out = {}
    h_old = [18.0, 13.0, 8.0, 3.0]
    h_new = [17.0, 12.0, 7.0, 2.0]        # above the collar top, z -42.0
    out["hand_bare_cantilever_old_fixing_mm_per_N"] = hand_bare_cantilever(h_old)
    out["hand_bare_cantilever_at_collar_top_mm_per_N"] = hand_bare_cantilever(h_new)
    for job in sys.argv[1:]:
        u, c = fe_compliance(job)
        out[job] = dict(c_ecc_mm_per_N=c, u_ij=u.tolist())
        print("%s: c_ecc (FE, pin + clamp + insert) = %.3e mm/N" % (job, c))
    print("hand, bare cantilever fixed at z -43 (limit_speed.py C_ECC_PIN): %.3e mm/N" % out["hand_bare_cantilever_old_fixing_mm_per_N"])
    print("hand, bare cantilever fixed at the collar top z -42.0: %.3e mm/N" % out["hand_bare_cantilever_at_collar_top_mm_per_N"])
    (HERE / "ecc_compliance_fe.json").write_text(json.dumps(out, indent=1))
