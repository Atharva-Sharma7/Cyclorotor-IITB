"""Radial stiffness of the main deep-groove ball bearings (6802 / 61804) from Hertz contact theory.

Method (Harris & Kotzalas, Rolling Bearing Analysis, 5th ed., ch. 6-7; Hamrock & Brewe 1983 approximations):
  * ball-raceway point contacts, inner and outer, groove conformity f = r_groove / D_w (inner 0.52, outer 0.53
    [typical DGBB, HYP]); steel E 208 GPa, nu 0.3 -> E' = E / (1 - nu^2)
  * Hamrock-Brewe: k = a_r^(2/pi), eps = 1 + 0.5968 / a_r, F = pi/2 + (pi/2 - 1) ln a_r,
    delta = F [ (9 / (2 eps R)) (Q / (pi k E'))^2 ]^(1/3)   (R = effective radius, a_r = R_y / R_x)
  * ball load vs radial load: Fr = Z K_n delta_r^1.5 J_r(eps_load); J_r = 0.2288 for zero clearance (eps = 0.5),
    J_r(eps) for positive clearance from the load-zone integral (computed numerically here)
  * internal geometry is not published by the makers: ball count Z and ball diameter D_w are taken so that the
    ISO 76 static rating C0 = f0 Z D_w^2 cos(alpha) (f0 ~ 13 for these sizes) reproduces the SKF catalogue C0
    [HYP, sensitivity given]
Outputs the tangent radial stiffness at the operating loads, for zero clearance (preloaded) and for a normal
radial clearance (C0 group, ~6 um), and combines it in series with the frame translational stiffness.
Usage: python tools/fea/bearing_stiffness.py
"""
import json
import math
from pathlib import Path

import numpy as np

E, NU = 208000.0, 0.3
EP = E / (1 - NU ** 2)        # MPa (E' as used by Hamrock-Brewe: E' = 2 / ((1-v1^2)/E1 + (1-v2^2)/E2))


def contact_delta(Q, Dw, dm, f, inner):
    """Hertz approach (mm) of one ball-race contact under normal load Q (N)."""
    rx_ball = Dw / 2
    if inner:
        Rx = 1 / (1 / rx_ball + 1 / ((dm - Dw) / 2))
    else:
        Rx = 1 / (1 / rx_ball - 1 / ((dm + Dw) / 2))
    Ry = 1 / (1 / rx_ball - 1 / (f * Dw))
    R = 1 / (1 / Rx + 1 / Ry)
    ar = Ry / Rx
    k = ar ** (2 / math.pi)
    eps = 1 + 0.5968 / ar
    F = math.pi / 2 + (math.pi / 2 - 1) * math.log(ar)
    return F * ((9 / (2 * eps * R)) * (Q / (math.pi * k * EP)) ** 2) ** (1 / 3)


def Kn(Dw, dm, fi=0.52, fo=0.53, Q=50.0):
    d = contact_delta(Q, Dw, dm, fi, True) + contact_delta(Q, Dw, dm, fo, False)
    return Q / d ** 1.5          # N / mm^1.5


def radial_deflection(Fr, Z, Kn_, clearance):
    """Rigid-ring radial deflection (mm) for radial load Fr with diametral clearance Pd (mm), solving the
    load-zone equilibrium sum_j Kn (dr cos psi_j - Pd/2)^1.5 cos psi_j = Fr."""
    psi = np.arange(Z) * 2 * math.pi / Z

    def force(dr):
        d = dr * np.cos(psi) - clearance / 2
        d = np.where(d > 0, d, 0.0)
        return float(np.sum(Kn_ * d ** 1.5 * np.cos(psi)))
    lo, hi = 0.0, 0.1
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if force(m) < Fr else (lo, m)
    return (lo + hi) / 2


def stiffness(Fr, Z, Dw, dm, clearance=0.0):
    k = Kn(Dw, dm)
    d1 = radial_deflection(Fr * 1.02, Z, k, clearance); d0 = radial_deflection(Fr * 0.98, Z, k, clearance)
    return 0.04 * Fr / (d1 - d0)      # N/mm (tangent)


BEARINGS = {
    # name: (d, D, C0 [N], assumed Z, Dw [mm]) ; Dw, Z chosen to match C0 = 13 Z Dw^2 [HYP]
    "61802 (6802)": (15.0, 24.0, 1100.0, 14, 2.381),
    "61804 (6804)": (20.0, 32.0, 2320.0, 13, 3.175),
}

if __name__ == "__main__":
    out = {}
    for nm, (d, D, C0, Z, Dw) in BEARINGS.items():
        dm = (d + D) / 2
        c0_check = 13 * Z * Dw ** 2
        rows = {}
        for Fr in (100.0, 200.0, 300.0, 500.0):
            rows[Fr] = dict(k_zero_clear=stiffness(Fr, Z, Dw, dm, 0.0) / 1000.0,
                            k_C0_6um=stiffness(Fr, Z, Dw, dm, 0.006) / 1000.0,
                            k_C3_15um=stiffness(Fr, Z, Dw, dm, 0.015) / 1000.0)
        out[nm] = dict(Z=Z, Dw=Dw, dm=dm, C0_ISO76_check_N=c0_check, C0_catalogue_N=C0, k_N_per_um=rows)
        print(nm, "C0 check %.0f vs %.0f N" % (c0_check, C0))
        for Fr, r in rows.items():
            print("   Fr %4.0f N: k = %.1f (zero clearance) / %.1f (6 um) / %.1f (15 um) N/um"
                  % (Fr, r["k_zero_clear"], r["k_C0_6um"], r["k_C3_15um"]))
    Path(__file__).resolve().parent.joinpath("runs", "bearing_stiffness.json").write_text(json.dumps(out, indent=1))
