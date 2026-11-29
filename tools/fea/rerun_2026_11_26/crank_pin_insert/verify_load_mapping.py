"""Pre-ccx check of the load mapping: the resultants of the crank deck's unit cases, weighted by the coefficients of
post_ccx.crank_coeffs, must reproduce the load set's crank moment into the spar (M_crank_spar) and crank root force
(F_crank_root) at every azimuth.  The insert deck's unit cases must reproduce the pin resultant and sum h F.
This is the reaction balance the FE must show (the FE reaction at the spar clamp = these resultants).

python verify_load_mapping.py [job]     (default crank_v213_L2 / insert_e124_L2 meshes)
"""
from __future__ import annotations

import json
import sys

import numpy as np

import common as C
import post_ccx as P


def mass_props(job):
    m = np.load(C.MESHES / (job + ".npz"))
    pos = {int(i): k for k, i in enumerate(m["nid"])}
    out = {}
    for key, mat in (("ECRANK", "AL7075"), ("EPIN", "STEEL")):
        conn = np.vectorize(pos.get)(m["c_" + key])
        rho = C.MAT[mat]["rho"]
        F1 = C.body_force_nodal(m["X"], conn, lambda x: np.tile([rho, 0.0, 0.0], (len(x), 1)))   # mass in x slot
        mass = F1[:, 0].sum()
        S = (F1[:, 0][:, None] * m["X"][:, :2]).sum(0)                        # first moments (t mm)
        Ip = (F1[:, 0] * (m["X"][:, 0] ** 2 + m["X"][:, 1] ** 2)).sum()        # lumped polar inertia (t mm^2)
        out[key] = dict(mass=mass, S=S, Ip=Ip)
    return out


def check_crank(job="crank_v213_L2", case=P.DESIGN, blade=4):
    mp = mass_props(job)
    m = sum(v["mass"] for v in mp.values()); S = sum(v["S"] for v in mp.values()); Ip = sum(v["Ip"] for v in mp.values())
    az, co = P.crank_coeffs(case, blade)
    d = np.genfromtxt(C.HERE.parent / "loads" / ("per_blade_L115p08_%s.csv" % case), delimiter=",", names=True)
    xp = C.CRANK_L
    # unit-case resultants in the crank frame (force N, moment about the spar axis N mm)
    Fx = co["B%dX" % blade] + co["GX"] * m * C.UNIT_ACC + co["CF"] * C.UNIT_W2 * S[0] + co["AL"] * C.UNIT_ALPHA * S[1]
    Fy = co["B%dY" % blade] + co["GY"] * m * C.UNIT_ACC + co["CF"] * C.UNIT_W2 * S[1] - co["AL"] * C.UNIT_ALPHA * S[0]
    Mz = (xp * co["B%dY" % blade] + co["GY"] * C.UNIT_ACC * S[0] - co["GX"] * C.UNIT_ACC * S[1]
          - co["AL"] * C.UNIT_ALPHA * Ip)
    c = np.stack([d["crank_x_unit"], d["crank_y_unit"]], 1); n = np.stack([-c[:, 1], c[:, 0]], 1)
    Fr = np.stack([d["F_crank_root_x_N"], d["F_crank_root_y_N"]], 1)
    Fr_c = np.stack([(Fr * c).sum(1), (Fr * n).sum(1)], 1)                     # if the CSV is in the module frame
    res = dict(job=job, case=case, mass_g=m * 1e6, S_gmm=(S * 1e6).tolist(), Ip_gmm2=Ip * 1e6,
               Mz_max_Nm=float(Mz.max() / 1000), Mz_csv_max_Nm=float(d["M_crank_spar_Nm"].max()),
               Mz_max_abs_diff_Nm=float(np.abs(Mz / 1000 - d["M_crank_spar_Nm"]).max()),
               F_max=float(np.hypot(Fx, Fy).max()), F_csv_max=float(np.hypot(*Fr.T).max()),
               F_max_abs_diff_module_frame=float(np.abs(np.stack([Fx, Fy], 1) - Fr_c).max()))
    return res


def check_insert(case=P.DESIGN):
    ang, co = P.insert_coeffs(case, via_stop=False)
    d = np.genfromtxt(C.HERE.parent / "loads" / ("rotor_L115p08_%s.csv" % case), delimiter=",", names=True)
    Fx = sum(co["R%dX" % j] for j in range(1, 5)); Fy = sum(co["R%dY" % j] for j in range(1, 5))
    h = [C.MR84_ZC[j] - C.Z_BOSS_TOP for j in range(4)]
    Hx = sum(h[j] * co["R%dX" % (j + 1)] for j in range(4)); Hy = sum(h[j] * co["R%dY" % (j + 1)] for j in range(4))
    return dict(case=case, F_x_diff=float(np.abs(Fx - d["F_pin_x_along_slot_N"]).max()),
                F_y_diff=float(np.abs(Fy - d["F_pin_y_across_slot_N"]).max()),
                sumhF_mag_max_Nm=float(np.hypot(Hx, Hy).max() / 1000),
                sumhF_mag_diff_Nm=float(np.abs(np.hypot(Hx, Hy) / 1000 - d["insert_moment_mag_Nm"]).max()))


if __name__ == "__main__":
    job = sys.argv[1] if len(sys.argv) > 1 else "crank_v213_L2"
    out = dict(crank=[check_crank(job, c) for c in (P.DESIGN, "SF16_e14.4_n2505_mu0.09_a1.25")],
               insert=[check_insert(c) for c in (P.DESIGN, "SF16_e14.4_n2505_mu0.09_a1.25")])
    C.write_json(C.HERE / "verify_load_mapping.json", out)
    print(json.dumps(out, indent=1))
