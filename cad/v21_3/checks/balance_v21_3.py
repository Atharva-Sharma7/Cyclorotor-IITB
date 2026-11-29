"""Two-plane rotor balance check of CAD v21.3 (27 Nov 2026).

Input: mass moments of the moving solids at 24 rotor angles (15 deg steps), from AutoCAD
(volume x density, centroid) with the model built at e 14, turntable 0 deg:
  m      rotor-fixed mass (everything moving except rods and rod bearings), g
  ux,uy  sum m x, sum m y of the rotor-fixed solids, g mm
  cx,cy  sum m x z, sum m y z, g mm^2
  rx..   the same for the rods and rod-eye bearings (they turn partly with the rotor)
Only the once-per-revolution (1P) harmonic of the rotating-frame unbalance excites the rotor at 1P;
the mean (0th) part is a CG offset fixed in the frame (pitch pattern, eccentric) and is not balanced out.
Allowance: ISO 21940-11 G6.3 at the 2505 rpm governor top, rotor mass from the CAD, split equally
between the two correction planes (spider mid-planes).
Run: python -P -E cad/v21_3/checks/balance_v21_3.py
"""
import cmath
import json
import math

DATA = [
    (0.0, 210.417, -82.3433, -31.9815, -30996.6, -12016.8, 168.934, 26.3508, -2010.0, 1311.76),
    (15.0, 210.417, -79.0307, -31.4723, -29764.4, -11801.3, 166.205, 25.9313, -2612.09, 2193.8),
    (30.0, 210.417, -77.7046, -28.172, -29288.5, -10538.5, 165.112, 23.212, -3499.37, 2908.44),
    (45.0, 210.417, -79.6076, -25.3791, -30035.5, -9475.26, 166.68, 20.9108, -4617.59, 3310.3),
    (60.0, 210.417, -82.8773, -25.8034, -31299.7, -9635.32, 169.374, 21.2604, -5815.08, 3303.79),
    (75.0, 210.417, -84.287, -29.1025, -31860.1, -10889.0, 170.536, 23.9787, -6902.61, 2914.6),
    (90.0, 210.417, -82.3433, -31.9815, -31150.5, -11990.8, 168.934, 26.3508, -7757.44, 2283.9),
    (105.0, 210.417, -79.0307, -31.4723, -29918.9, -11818.3, 166.205, 25.9313, -8384.29, 1558.12),
    (120.0, 210.417, -77.7046, -28.172, -29431.7, -10595.5, 165.112, 23.212, -8849.82, 778.788),
    (135.0, 210.417, -79.6076, -25.3791, -30157.4, -9566.39, 166.68, 20.9108, -9171.33, -94.4243),
    (150.0, 210.417, -82.8773, -25.8034, -31392.6, -9752.75, 169.374, 21.2604, -9285.23, -1083.23),
    (165.0, 210.417, -84.287, -29.1025, -31918.9, -11023.7, 170.536, 23.9787, -9100.2, -2118.33),
    (180.0, 210.417, -82.3433, -31.9815, -31172.8, -12133.4, 168.934, 26.3508, -8589.33, -3045.4),
    (195.0, 210.417, -79.0307, -31.4723, -29904.4, -11959.7, 166.205, 25.9313, -7841.11, -3724.64),
    (210.0, 210.417, -77.7046, -28.172, -29382.1, -10726.8, 165.112, 23.212, -6997.29, -4128.98),
    (225.0, 210.417, -79.6076, -25.3791, -30076.5, -9679.6, 166.68, 20.9108, -6149.67, -4323.64),
    (240.0, 210.417, -82.8773, -25.8034, -31286.1, -9840.87, 169.374, 21.2604, -5306.7, -4375.49),
    (255.0, 210.417, -84.287, -29.1025, -31794.0, -11081.7, 170.536, 23.9787, -4435.04, -4284.44),
    (270.0, 210.417, -82.3433, -31.9815, -31037.5, -12158.5, 168.934, 26.3508, -3537.84, -3980.72),
    (285.0, 210.417, -79.0307, -31.4723, -29766.8, -11951.1, 166.205, 25.9313, -2701.81, -3403.13),
    (300.0, 210.417, -77.7046, -28.172, -29249.7, -10685.4, 165.112, 23.212, -2050.58, -2580.08),
    (315.0, 210.417, -79.6076, -25.3791, -29956.4, -9607.08, 166.68, 20.9108, -1662.58, -1614.5),
    (330.0, 210.417, -82.8773, -25.8034, -31185.4, -9740.15, 169.374, 21.2604, -1544.89, -612.837),
    (345.0, 210.417, -84.287, -29.1025, -31719.9, -10957.2, 170.536, 23.9787, -1665.25, 366.518),
]
Z_LO, Z_HI = -3.5, 261.5      # spider mid-planes (lower -7..0, upper 258..265), correction planes
M_ROT = 227.2                 # g, CAD ROTATING_g
RPM = 2505.0
G = 6.3                       # mm/s


def harmonic(vals, angs, k):
    # inertial-frame complex quantity sampled at rotor angle th; component that turns with the rotor at k x
    n = len(vals)
    return sum(v * cmath.exp(-1j * k * a) for v, a in zip(vals, angs)) / n


def main():
    angs = [math.radians(d[0]) for d in DATA]
    out = {}
    for label, cols in (("rotor_fixed", (2, 3, 4, 5)), ("rods", (6, 7, 8, 9)), ("total", None)):
        if cols:
            U = [complex(d[cols[0]], d[cols[1]]) for d in DATA]
            C = [complex(d[cols[2]], d[cols[3]]) for d in DATA]
        else:
            U = [complex(d[2] + d[6], d[3] + d[7]) for d in DATA]
            C = [complex(d[4] + d[8], d[5] + d[9]) for d in DATA]
        U1, C1 = harmonic(U, angs, 1), harmonic(C, angs, 1)
        U0, C0 = harmonic(U, angs, 0), harmonic(C, angs, 0)
        # two planes: U_lo + U_hi = U1, U_lo z_lo + U_hi z_hi = C1
        U_hi = (C1 - U1 * Z_LO) / (Z_HI - Z_LO)
        U_lo = U1 - U_hi
        out[label] = {"static_1P_gmm": abs(U1), "plane_lo_1P_gmm": abs(U_lo), "plane_hi_1P_gmm": abs(U_hi),
                      "mean_offset_gmm": abs(U0), "mean_couple_gmm2": abs(C0)}
    w = RPM * 2 * math.pi / 60
    e_per = G / w  # mm
    U_per = M_ROT * e_per
    out["allowance"] = {"G": G, "rpm": RPM, "e_per_um": e_per * 1000, "U_per_total_gmm": U_per,
                        "U_per_plane_gmm": U_per / 2}
    out["old_balance_masses"] = {"mass_g": 2.02, "note": "booked for the unequal v21.2 pins (audit A07-015)"}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
