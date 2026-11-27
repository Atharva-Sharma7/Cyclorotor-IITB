"""Verification of linkage_model.py / linkage_loads.py (task 1).  Prints every check; writes checks_loads.json.

1. Newton-Euler residuals of both bodies at every azimuth, with the accelerations recomputed independently by
   spectral differentiation of the CG positions and body angles (not the analytic formulas used in the model).
2. Energy: d(KE_blade + KE_rod)/dt = power of the external loads on the two bodies (pivot force, aero, friction).
3. Mean turntable torque = -(pitching work + friction dissipation) / Omega (identity, auditor 03 notes section 2).
4. LOAD-1 limit case: massless rod, no aero, no friction -> tools/cyclo/vectoring.link_loads with the same
   m, x_cg, I_p (point-body inertia) must give the same rod force, pin resultant and turntable torque.
5. Hand check of the centrifugal load of the pitching assembly (m Omega^2 R).
6. Reconciliation with the audit (auditor 03 table, 2480 rpm) and with cad/v21_2/checks/fixes_2026_11_25.py,
   then an attribution from that basis to the current one.
Usage: python -P -E -B check_loads.py
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(REPO))
import linkage_model as lm  # noqa: E402
import linkage_loads as ll  # noqa: E402

AERO = str(HERE / "aero_og_prod_r2_h36.npz")
OUT = {}


def d2t(x, n, Om):
    """second time derivative of a periodic array sampled on the az grid (clockwise: d/dt = -Om d/daz)."""
    _, dd = lm.spectral_d(x, n)
    return Om ** 2 * dd


def dt(x, n, Om):
    d, _ = lm.spectral_d(x, n)
    return -Om * d


def newton_euler(case=("SF16", 2505.0, 0.09, 1.0), e=14.0):
    bc, rpm, mu, af = case
    g = lm.Geometry(e=e)
    k, body, rod, _, bl, rot = ll.run_case(g, bc, rpm, mu, AERO, af)
    Om = rpm * 2 * math.pi / 60; n = k.n
    res = {}
    for j, b in enumerate(bl):
        P = k.P * 1e-3; C = k.C * 1e-3; E = k.E[:, None] * 1e-3
        m = body.m; S = body.S
        rG = P + (S[0] * k.chat + S[1] * k.nhat) / m
        aG = np.stack([d2t(rG[0], n, Om), d2t(rG[1], n, Om)])
        Fext = b["FC"] + b["F_P"] + b["F_aero"]
        r_force = np.max(np.abs(m * aG - Fext)) / np.max(np.abs(Fext))
        al = np.unwrap(k.alpha) - (k.az - k.az[0])          # alpha winds once with az
        alpha_dd = d2t(al, n, Om)
        IG = body.IP - (S[0] ** 2 + S[1] ** 2) / m
        cross = lambda r, f: r[0] * f[1] - r[1] * f[0]
        MG = cross(C - rG, b["FC"]) + cross(P - rG, b["F_P"] + b["F_aero"]) + b["M_aero"] + b["M_f"]
        r_mom = np.max(np.abs(IG * alpha_dd - MG)) / np.max(np.abs(MG))
        # rod body about E and its force balance
        be = np.unwrap(k.beta) - (k.az - k.az[0])
        beta_dd = d2t(be, n, Om)
        r_rod_m = np.max(np.abs(rod.IE * beta_dd - cross(C - E, -b["FC"]))) / np.max(np.abs(rod.IE * beta_dd))
        rGR = E + rod.S / rod.m * (C - E) / (k.Lc * 1e-3)
        aGR = np.stack([d2t(rGR[0], n, Om), d2t(rGR[1], n, Om)])
        r_rod_f = np.max(np.abs(rod.m * aGR - (b["G"] - b["FC"]))) / np.max(np.abs(b["G"] - b["FC"]))
        # energy
        vG = np.stack([dt(rG[0], n, Om), dt(rG[1], n, Om)])
        wb = dt(al, n, Om) - Om                             # d alpha/dt = -Om (1 + theta')
        wr = dt(be, n, Om) - Om
        KE = 0.5 * m * (vG ** 2).sum(0) + 0.5 * IG * wb ** 2 + 0.5 * rod.IE * wr ** 2
        dKE = dt(KE, n, Om)
        vP = np.stack([dt(P[0], n, Om), dt(P[1], n, Om)])
        Pext = ((b["F_P"] + b["F_aero"]) * vP).sum(0) + (b["M_aero"] + b["M_f"]) * wb
        r_en = np.max(np.abs(dKE - Pext)) / np.max(np.abs(Pext))
        res[f"blade{j+1}"] = dict(force=r_force, moment_about_CG=r_mom, rod_moment_about_E=r_rod_m, rod_force=r_rod_f,
                                  energy=r_en)
    # mean turntable torque identity: <tau> = -(P_pitch + D_fric) / Om
    b = bl[0]
    P_pitch = -4 * np.mean(b["M_aero"] * b["theta_dot"])
    D_fric = -4 * np.mean(b["M_f"] * b["theta_dot"])
    res["tau_mean_model"] = float(rot["tau"].mean())
    res["tau_mean_identity"] = float(-(P_pitch + D_fric) / Om)
    res["pitching_power_W"] = float(P_pitch); res["friction_power_W"] = float(D_fric)
    return res


def load1_limit():
    from tools.cyclo import vectoring as v
    g = lm.Geometry()
    out = {}
    for bc in ("U16", "SF16"):
        rpm = 2505.0
        k = lm.Kinematics(g)
        body = ll.pitch_body(bc)
        rod = lm.RodBody(0.0, 0.06, 0.0, 0.0, g.L * 1e-3)
        bl = [lm.solve_blade(k, lm.Setup(rpm=rpm, body=body, rod=rod, z_C=ll.Z_C[j])) for j in range(4)]
        rot = lm.rotor_sum(bl, k, ll.Z_E, ll.Z_BOSS)
        pi_ = v.PitchInertia(body.m, -body.S[0] / body.m, body.IP)
        L1 = v.link_loads(g=v.GEOM, rpm=rpm, inertia=pi_, aero=False, n=k.n)
        out[bc] = dict(T_rod_maxdiff_N=float(np.max(np.abs(L1["T_rod"] - bl[0]["T"]))),
                       F_pin_maxdiff_N=float(np.max(np.abs(L1["F_pin"] - rot["Fpin"]))),
                       tau_maxdiff_Nm=float(np.max(np.abs(L1["tau_tt"] - rot["tau"]))),
                       T_rod_range_N=[float(L1["T_rod"].min()), float(L1["T_rod"].max())],
                       F_pin_mean_N=float(np.linalg.norm(L1["F_pin"].mean(axis=1))))
    return out


def hand_centrifugal():
    rpm = 2505.0; Om = rpm * 2 * math.pi / 60
    body = ll.pitch_body("SF16")
    hand = body.m * Om ** 2 * 0.110
    k, body, rod, _, bl, rot = ll.run_case(lm.Geometry(), "SF16", rpm, 0.0, None, 0.0)
    b = bl[0]
    rhat = k.P / np.linalg.norm(k.P, axis=0)
    radial = -(b["F_in"] * rhat).sum(0)                     # outward inertial (centrifugal) load
    xiG = body.S[0] / body.m
    hand_mean = body.m * Om ** 2 * (0.110 + xiG * np.mean(np.sin(k.theta)))
    return dict(m_g=body.m * 1e3, Om=Om, m_Om2_R_N=hand, model_mean_radial_N=float(radial.mean()),
                hand_with_mean_CG_offset_N=float(hand_mean),
                model_radial_range_N=[float(radial.min()), float(radial.max())])


def audit_basis():
    """Reconstruct the auditor 03 reconciliation rows (2480 rpm) and step to the current basis.
    Assumptions for the audit basis (not stated in the audit): 'equal pins' = four pins of the as-drawn mean mass
    7.30/4 = 1.825 g; the v21.1 1.5 mm rod = the CAD 2.0 mm rod minus a 0.5 x 6 mm strip over the 104 mm
    between the eyes (2.159 g, CG 54.12 mm from C, J_G 3655 g mm2 by hand)."""
    g = lm.Geometry()
    rod15 = (2.159, 54.12, 3655.0, "hand: CAD rod minus 0.5 mm strip")
    rows = []

    def run(label, bc, rpm, mu, af, pin, rod_override, massless):
        k, body, rod, _, bl, rot = ll.run_case(g, bc, rpm, mu, AERO, af, pin_g=pin, rod_override=rod_override,
                                               massless_rod=massless)
        s = ll.summary(k, body, rod, bl, rot)
        rows.append(dict(step=label, blade=bc, rpm=rpm, mu=mu, aero=af, pin_g=pin, rod="massless" if massless else
                         (rod_override[3] if rod_override else "CAD 2.0 mm"), tau_absmax=s["tau_absmax"],
                         tau_mean=s["tau_mean"], pin_mean_along=s["pin_mean_along"], pin_max=s["pin_max"],
                         rod_min=min(s["rod_NC_min"], s["rod_NE_min"]), FC_max=s["FC_max"]))
        return s

    run("A03 row 1: uniform, equal pins, massless rod, 2D moment (audit 0.346)", "U14", 2480.0, 0.0, 1.0, 1.825, None, True)
    run("A03 row 2: + rod and bearing mass (audit 0.368)", "U14", 2480.0, 0.0, 1.0, 1.825, rod15, False)
    run("A03 row 3: + friction mu 0.09 (audit 0.504)", "U14", 2480.0, 0.09, 1.0, 1.825, rod15, False)
    run("A03 row 6: skin+foam, aero x0.95, equal pins (audit 0.410)", "SF14", 2480.0, 0.0, 0.95, 1.825, rod15, False)
    run("A03 row 6: same + friction (audit 0.552)", "SF14", 2480.0, 0.09, 0.95, 1.825, rod15, False)
    # steps from the 25 Nov skin-and-foam basis to the current primary case (frictionless and with friction)
    for mu in (0.0, 0.09):
        run(f"step 0: 25 Nov SF basis at 2505 rpm, mu {mu}", "SF14", 2505.0, mu, 0.95, 1.825, rod15, False)
        run(f"step 1: + equal pins 2.7128 g, mu {mu}", "SF14", 2505.0, mu, 0.95, None, rod15, False)
        run(f"step 2: + 2.0 mm rod (CAD), mu {mu}", "SF14", 2505.0, mu, 0.95, None, None, False)
        run(f"step 3: + aero x1.0, mu {mu}", "SF14", 2505.0, mu, 1.0, None, None, False)
        run(f"step 4: + 16.13 g blade (SF16) = primary, mu {mu}", "SF16", 2505.0, mu, 1.0, None, None, False)
    run("uniform 25 Nov basis at 2505 (0.353 in fixes_2026_11_25)", "U14", 2505.0, 0.0, 1.0, 1.825, None, True)
    run("uniform primary U16 at 2505", "U16", 2505.0, 0.0, 1.0, None, None, False)
    # rod compression basis of fixes_2026_11_25 section 2 (46.7 N at 2480, no aerodynamic relief, 1.5 mm rod)
    run("rod basis: SF14, no aero, 1.5 mm rod, pins 1.825 g, 2480", "SF14", 2480.0, 0.0, 0.0, 1.825, rod15, False)
    run("rod: SF16, no aero, 2.0 mm rod, pins 2.7128 g, 2505", "SF16", 2505.0, 0.0, 0.0, None, None, False)
    return rows


def main():
    OUT["newton_euler_SF16_2505_mu0.09_aero1"] = newton_euler()
    OUT["newton_euler_U16_2505_mu0_aero1_e14.4"] = newton_euler(("U16", 2505.0, 0.0, 1.0), e=14.4)
    OUT["load1_limit_case"] = load1_limit()
    OUT["centrifugal_hand_check"] = hand_centrifugal()
    OUT["audit_reconciliation"] = audit_basis()
    (HERE / "checks_loads.json").write_text(json.dumps(OUT, indent=1, default=float))
    print(json.dumps({k: v for k, v in OUT.items() if k != "audit_reconciliation"}, indent=1, default=float))
    for r in OUT["audit_reconciliation"]:
        print("%-72s tau %.3f (mean %.3f)  pin mean %.1f peak %.1f  rod min %.1f  FC %.1f" % (
            r["step"], r["tau_absmax"], r["tau_mean"], r["pin_mean_along"], r["pin_max"], r["rod_min"], r["FC_max"]))


if __name__ == "__main__":
    main()
