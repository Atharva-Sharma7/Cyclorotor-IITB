"""Drivetrain margins at the final production-CFD power (2026-11-13).

Inputs [CFD, cfd-production hand-over via coordinator]: 12 N at 257 W central (173-373 W band), 1.09 N.m at 2251 rpm.
Power scaled with (rpm / n_ref)^3. n_ref = 2284 (coordinator) or 2251 (the rpm at which 257 W = 1.09 N.m holds);
both are printed, the 2251 base is the conservative one (+4.5 %).
Motor model as component_selection.md section 9 (motor.py): Kt = 60/(2 pi KV); I = T_m/Kt + I0; V = n/KV + I Ri;
T_m = P / (omega_rotor * ratio * eta_belt). I0 = 1.0 A, Ri = 0.060 ohm [HYP, back-solved from the section 2 table],
eta_belt 0.95, late-pack 21.0 V x 0.95 duty.
Belt: Gates 2MGT 9 mm rating at the 16T pulley 0.425 N.m (component_selection 2.6, Gates LP&P manual p. 17).
Bearing: SKF 61804 C = 4.03 kN; v21.1 reaction 327 N at the 60 N design rod load with ~100 N belt shaft load
(handover v21.1 update); belt overhang 9 mm above the upper bearing, span 50 -> upper reaction 1.18 x belt load.
Belt shaft load scaled with the effective tension (preload raised in proportion) [CALC, conservative].
Usage: python tools/fea/drivetrain_cfd_final.py
"""
import json
import math
from pathlib import Path

KV, I0, RI, ETA_B = 925.0, 1.0, 0.060, 0.95
KT = 60 / (2 * math.pi * KV)
V_AVAIL = 21.0 * 0.95
R72 = 72 * 2.0 / (2 * math.pi) / 1000      # 72T pitch radius, m (22.9 mm)
BELT_RATING = 0.425
C_61804 = 4030.0
R_BRG0, F_BELT0, TE0 = 327.0, 100.0, 41.0


def point(P, n_rot, ratio=4.5, kv=KV, ri=RI, i0=I0):
    w = n_rot * 2 * math.pi / 60
    T = P / w
    Tm = T / (ratio * ETA_B)
    kt = 60 / (2 * math.pi * kv)
    I = Tm / kt + i0
    n_m = n_rot * ratio
    V = n_m / kv + I * ri
    te = T / R72
    f_belt = F_BELT0 * max(te / TE0, 1.0)
    R = R_BRG0 + 1.18 * (f_belt - F_BELT0)
    L10h = (C_61804 / R) ** 3 * 1e6 / (60 * n_rot)
    return dict(P_shaft_W=round(P, 1), T_rotor_Nm=round(T, 3), T_motor_Nm=round(Tm, 4), I_phase_A=round(I, 1),
                n_motor=round(n_m), throttle=round(V / V_AVAIL, 3), P_cu_W=round(I ** 2 * ri, 1),
                P_elec_W=round(Tm * n_m * 2 * math.pi / 60 + I ** 2 * ri + i0 * n_m / kv, 1),
                belt_SF=round(BELT_RATING / Tm, 2) if ratio == 4.5 else None,
                belt_Te_N=round(te, 1), brg_R_N=round(R), L10h=round(L10h))


if __name__ == "__main__":
    out = {}
    for base in (2284.0, 2251.0):
        for case, P0 in (("central", 257.0), ("high", 373.0), ("low", 173.0)):
            for n in (2350.0, 2400.0, 2450.0):
                P = P0 * (n / base) ** 3
                r = point(P, n)
                out["base%d_%s_%d" % (base, case, n)] = r
                print(base, case, n, r)
    Path(__file__).resolve().parent.joinpath("runs", "drivetrain_cfd_final.json").write_text(json.dumps(out, indent=1))
