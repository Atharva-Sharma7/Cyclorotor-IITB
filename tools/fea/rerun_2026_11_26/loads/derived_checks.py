"""Screening checks that follow directly from the new load set (hand formulas; inputs and sources in README.md §7).

1. Rod buckling, 6 x 2.0 mm QI CFRP strip, pinned ends (K = 1), E 50 GPa (audit value used in
   cad/v21_2/checks/fixes_2026_11_25.py), length 115.08 mm between eye centres: P_cr = pi^2 E I / L^2.
2. Pitch actuator: turntable torque -> gearmotor torque through 68T/15T at efficiency 0.85
   (fixes_2026_11_25.py); Pololu #5200 380:1 max-efficiency 1.0 kg cm, stall 5.0 kg cm, gearbox limit 2.5 kg cm
   (pololu.com/product/5200/specs, as cited in fixes_2026_11_25.py); team rule 2x on max-efficiency torque.
3. Lower pivot bushing p.v (audit method in fixes_2026_11_25.py: projected area d x L = 8 x 8 mm, sliding speed
   r |theta_dot| with r = 4 mm), as the time history over a revolution; iglidur X 1.32 MPa m/s dry, about 2.6 greased
   (CHANGES.md v21.2 section 9).  Also L = 7 mm (BOM JFM-0810-07 reads as L 7).
Usage: python -P -E -B derived_checks.py   -> derived_checks.json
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
sys.path.insert(0, str(HERE))
import linkage_model as lm  # noqa: E402
import linkage_loads as ll  # noqa: E402

AERO = str(HERE / "aero_og_prod_r2_h36.npz")
env = json.loads((HERE / "envelope_L115p08.json").read_text())
out = {}
# 1. rods
E, b, t, L = 50000.0, 6.0, 2.0, 115.08
Pcr = math.pi ** 2 * E * (b * t ** 3 / 12) / L ** 2
cases = {"design (SF16, mu 0.09, aero 1.0)": -env["design"]["rod_N_crank_eye"]["min"],
         "bound (SF16, e 14.4, mu 0.09, no aero)": -env["bound"]["rod_N_crank_eye.min"]["min"]}
out["rod_buckling"] = dict(P_cr_N=Pcr, cases={k: dict(compression_N=v, SF=Pcr / v) for k, v in cases.items()}, target=2.0)
# 2. actuator
to_kgcm = 1.0 / (68.0 / 15.0 * 0.85) / 0.0980665
tq = {"design mu 0.09": -env["design"]["tau"]["min"], "design mu 0 (SF16)": 0.454, "bound": -env["bound"]["tau.min"]["min"]}
out["actuator"] = {k: dict(turntable_Nm=v, gearmotor_kgcm=v * to_kgcm, margin_max_eff=1.0 / (v * to_kgcm),
                           margin_gearbox=2.5 / (v * to_kgcm), margin_stall=5.0 / (v * to_kgcm)) for k, v in tq.items()}
# 3. bushing p.v (lower bushing of blade 4, design case and bound case)
pv = {}
for name, (bc, e, mu, af) in {"design": ("SF16", 14.0, 0.09, 1.0), "bound": ("SF16", 14.4, 0.09, 0.0),
                              "design mu 0": ("SF16", 14.0, 0.0, 1.0)}.items():
    k, body, rod, src, bl, rot = ll.run_case(lm.Geometry(e=e), bc, 2505.0, mu, AERO, af)
    F = np.hypot(*bl[3]["F_lo"])
    v = 4.0e-3 * np.abs(bl[3]["theta_dot"])
    for Lb in (8.0, 7.0):
        p = F / (8.0 * Lb)
        pv[f"{name}, L {Lb:g} mm"] = dict(pv_max=float(np.max(p * v)), pv_mean=float(np.mean(p * v)),
                                          p_max_MPa=float(p.max()), v_max=float(v.max()),
                                          margin_dry_on_max=1.32 / float(np.max(p * v)),
                                          margin_greased_on_max=2.6 / float(np.max(p * v)))
out["bushing_pv"] = pv
(HERE / "derived_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
