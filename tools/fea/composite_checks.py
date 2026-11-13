"""Ply-level composite failure, sandwich, joint and blade-torsion checks for v16.

Classical Laminate Theory (CLT) + Tsai-Wu (and max-stress) per ply. Loads come from
the CalculiX models (FEA_report_v16.md) and the v16 CAD. All values SI-mm-MPa.
Material data: TYPICAL HANDBOOK VALUES for T300-class carbon/epoxy [HYP] - replace
with supplier datasheets before release. References for the methods: Jones,
"Mechanics of Composite Materials" (CLT, Tsai-Wu); Zenkert, "An Introduction to
Sandwich Construction" (core shear, face wrinkling); Bredt-Batho thin-wall torsion.
Run: python tools/fea/composite_checks.py  -> prints a table and writes
docs/research/figures/comparison_charts/composite_checks.csv
"""
import csv
import math
from pathlib import Path

import numpy as np

# ---------------- ply materials (typical) ----------------
UD = dict(E1=135e3, E2=10e3, G12=5e3, v12=0.30, Xt=1500, Xc=1200, Yt=50, Yc=200, S=70, t=0.125)
WOVEN = dict(E1=60e3, E2=60e3, G12=5e3, v12=0.05, Xt=600, Xc=570, Yt=600, Yc=570, S=90, t=0.20)
KD = 0.5   # knock-down for fatigue/environment/defects on ply strengths (screening)


def Q(m):
    v21 = m["v12"] * m["E2"] / m["E1"]
    d = 1 - m["v12"] * v21
    return np.array([[m["E1"] / d, m["v12"] * m["E2"] / d, 0],
                     [m["v12"] * m["E2"] / d, m["E2"] / d, 0],
                     [0, 0, m["G12"]]])


def T(th):
    c, s = math.cos(th), math.sin(th)
    return np.array([[c * c, s * s, 2 * c * s], [s * s, c * c, -2 * c * s], [-c * s, c * s, c * c - s * s]])


def Qbar(m, th):
    Ti = np.linalg.inv(T(th))
    R = np.diag([1, 1, 2])
    return Ti @ Q(m) @ R @ T(th) @ np.linalg.inv(R)


def laminate(plies):
    """plies: list of (material, angle_deg). Returns A, D, z, and list of ply data."""
    t = sum(m["t"] for m, _ in plies)
    z = -t / 2
    A = np.zeros((3, 3)); D = np.zeros((3, 3)); data = []
    for m, a in plies:
        z0, z1 = z, z + m["t"]
        Qb = Qbar(m, math.radians(a))
        A += Qb * (z1 - z0); D += Qb * (z1 ** 3 - z0 ** 3) / 3
        data.append((m, a, z0, z1)); z = z1
    return A, D, t, data


def tsai_wu(m, s1, s2, t12, kd=KD):
    Xt, Xc, Yt, Yc, S = (kd * m[k] for k in ("Xt", "Xc", "Yt", "Yc", "S"))
    F1, F2 = 1 / Xt - 1 / Xc, 1 / Yt - 1 / Yc
    F11, F22, F66 = 1 / (Xt * Xc), 1 / (Yt * Yc), 1 / S ** 2
    F12 = -0.5 * math.sqrt(F11 * F22)
    a = F11 * s1 ** 2 + F22 * s2 ** 2 + F66 * t12 ** 2 + 2 * F12 * s1 * s2
    b = F1 * s1 + F2 * s2
    # strength ratio R: failure at R*stress  ->  a R^2 + b R - 1 = 0
    return (-b + math.sqrt(b * b + 4 * a)) / (2 * a) if a > 0 else 1 / max(b, 1e-12)


def ply_check(plies, N=(0, 0, 0), M=(0, 0, 0)):
    """In-plane resultants N (N/mm) and moments M (N mm/mm) -> min Tsai-Wu strength ratio."""
    A, D, t, data = laminate(plies)
    eps0 = np.linalg.solve(A, np.array(N, float))
    kap = np.linalg.solve(D, np.array(M, float))     # symmetric laminate (B = 0)
    worst = (1e9, None)
    for m, a, z0, z1 in data:
        for z in (z0, z1):
            e = eps0 + z * kap
            sx = Qbar(m, math.radians(a)) @ e
            s12 = T(math.radians(a)) @ sx
            R = tsai_wu(m, *s12)
            if R < worst[0]:
                worst = (R, (a, round(z, 3), [round(v, 1) for v in s12]))
    return worst


rows = []


def add(item, value, unit, allow, note):
    rows.append(dict(item=item, value=round(value, 3), unit=unit, allowable_or_ratio=allow, note=note))


# ---------------- 1. spar tube 8x6 (FEA max 94 MPa equivalent at E 110 GPa) ----------------
# Laminate: [0_6 / +-45 / 0_?] approximated as 2 mm wall: 12 UD plies 0 deg + 4 plies +-45 deg -> use
# wall t = 1.0 mm: [+45/-45/0/0/0/0]s -> 12 x 0.125 = 1.5 mm (mismatch) -> use 8 plies: [+-45/0_2]s = 1.0 mm
spar = [(UD, 45), (UD, -45), (UD, 0), (UD, 0), (UD, 0), (UD, 0), (UD, -45), (UD, 45)]
A, D, t, _ = laminate(spar)
Ex_lam = (A[0, 0] - A[0, 1] ** 2 / A[1, 1]) / t
# bending stress from FEA scaled by modulus ratio -> axial strain is what transfers
eps_max = 94.0 / 110e3
Nx = eps_max * A[0, 0]             # N/mm of wall (strain-driven, conservative: ignores Poisson coupling)
R, info = ply_check(spar, N=(Nx, 0, 0))
add("Spar 8x6 [+-45/0_2]s, max axial strain from FEA", eps_max * 1e6, "microstrain", "Ex_lam %.0f GPa" % (Ex_lam / 1e3), "")
add("Spar Tsai-Wu strength ratio (KD 0.5)", R, "-", ">1.5 req.", str(info))
# torsion of spar from blade pitching moment carried to crank (worst rod 46 N x 25 mm crank)
Tq = 46 * 25.0
tau = Tq * 4.0 / (math.pi * (8 ** 4 - 6 ** 4) / 32)
Nxy = tau * 1.0
R2, info2 = ply_check(spar, N=(Nx, 0, Nxy))
add("Spar Tsai-Wu with crank torque 1.15 N m", R2, "-", ">1.5 req.", str(info2))

# ---------------- 2. spider plate 1.5 mm woven QI: [(0/90)/(+-45)]... ----------------
spider = [(WOVEN, 0), (WOVEN, 45), (WOVEN, 45), (WOVEN, 0)] + [(dict(WOVEN, t=0.25), 0)] * 2
spider = [(WOVEN, 0), (WOVEN, 45), (dict(WOVEN, t=0.35), 0), (dict(WOVEN, t=0.35), 0), (WOVEN, 45), (WOVEN, 0)]
A, D, t, _ = laminate(spider)
sig_peak = 85.3                     # solid FEA peak von Mises (E 50 GPa)
Nx = sig_peak * t                  # uniaxial resultant at the peak
R, info = ply_check(spider, N=(Nx, 0, 0))
add("Spider woven [0/45/0/0/45/0] t=%.2f mm, peak 85 MPa" % t, R, "-", ">1.5 req.", str(info))
# bushing bearing stress at boss: 55 N on 11 mm dia x 1.5 mm plate
sb = 55 / (11.0 * t)
add("Spider bushing bearing stress", sb, "MPa", "woven CFRP bearing ~300 (KD 0.5 -> 150)", "")

# ---------------- 3. sandwich side plates (0.5/5/0.5, Rohacell 51 IG-F class) ----------------
face = [(WOVEN, 0), (dict(WOVEN, t=0.1), 45)]
face = [(dict(WOVEN, t=0.25), 0), (dict(WOVEN, t=0.25), 45)]
tf, tc, d = 0.5, 5.0, 5.5
sig_eq = 47.94                      # FEA equivalent-solid stress (t_eq 4.5)
sig_face = sig_eq * 1.227
add("Sandwich face stress (from FEA)", sig_face, "MPa", "woven allowable 600*0.5 = 300", "")
# face wrinkling (Hoff-Mautner): sigma_wr = 0.5 (Ef Ec Gc)^(1/3)
Ec, Gc, tau_c_allow = 70.0, 24.0, 0.8     # Rohacell 51 IG-F typical [HYP]
s_wr = 0.5 * (55e3 * Ec * Gc) ** (1 / 3)
add("Face wrinkling stress (Hoff-Mautner)", s_wr, "MPa", "must exceed face stress %.0f" % sig_face, "SF %.1f" % (s_wr / sig_face))
# core shear: worst arm shear force ~ cantilever moment/arm + thrust share; V ~ 40 N over 20 mm width
V = 40.0
tau_c = V / (20.0 * d)
add("Core shear stress (V=40 N, b=20 mm)", tau_c, "MPa", "Rohacell 51 ~%.1f" % tau_c_allow, "SF %.1f" % (tau_c_allow / tau_c))
# insert pull-out (potted M3 insert, bolts at standoffs/cartridge): 100 N belt + 12 N thrust over 3 bolts
P = (100 + 12) / 3
add("Potted-insert load per bolt", P, "N", "typical M3 potted insert in 6 mm Rohacell ~400 N [HYP]", "SF %.1f" % (400 / P))

# ---------------- 4. joints ----------------
# hub-spider bond: torque 1.41 N m through upper hub bond, annulus r 7.5..13.5 mm
Ti = 1410.0
J_ann = math.pi / 2 * (13.5 ** 4 - 7.55 ** 4)
tau_bond = Ti * 13.5 / J_ann
add("Hub-spider adhesive shear (torque, annular face)", tau_bond, "MPa", "epoxy film ~20 (KD 0.25 -> 5)", "")
# centrifugal spar-bushing bearing: 55 N on 8 mm spar x 4 mm bushing
add("Spar-bushing bearing pressure", 55 / (8 * 4.0), "MPa", "iglidur J pv/p limit ~35 MPa static [HYP]", "")
# pv for bushing: sliding velocity = oscillation +-36 deg at 31 Hz on r=4 mm
v_slide = 2 * math.radians(36) * 4e-3 * 31.3 * 2 / 2      # mean |v| ~ 4*amp*f*r (m/s)
v_slide = 4 * math.radians(36) * 31.3 * 4e-3
add("Bushing p*v", (55 / (8 * 4.0)) * v_slide, "MPa m/s", "iglidur J ~0.34 (oscillating) [HYP]", "p %.2f MPa, v %.2f m/s" % (55 / 32, v_slide))
# rod eye (CFRP strip 6x3, eye r 4.5, pin 3.2): bearing + net tension at 46 N
add("Rod-eye pin bearing", 46 / (3.2 * 3.0), "MPa", "woven bearing 300*0.5", "")
add("Rod-eye net tension", 46 / ((9.0 - 3.2) * 3.0), "MPa", "woven 600*0.5", "")
# crank pin shear (steel 3 mm, single shear) and eccentric pin (4 mm, 4 rods worst sum 60 N)
add("Crank pin shear (3 mm)", 46 / (math.pi * 1.5 ** 2), "MPa", "steel 0.58*300 = 174", "")
add("Eccentric pin bending (4 mm, 60 N at 18 mm)", 60 * 18 * 2.0 / (math.pi * 4 ** 4 / 64), "MPa", "steel ~300 (KD)", "")

# ---------------- 5. blade torsion box (Bredt-Batho) ----------------
c = 70.0
A_enc = 0.685 * 0.15 * c * c                 # NACA 4-digit enclosed area ~0.685 t c^2
perim = 2.03 * c                            # perimeter of NACA0015 ~2.03 c
t_skin = 0.25                               # 2 plies woven 0.125? -> 2 x 0.125 = 0.25 mm (+-45 for torsion)
G_skin = 18e3                               # +-45 woven effective G ~ 15-20 GPa [HYP]
GJ_skin = 4 * A_enc ** 2 * G_skin * t_skin / perim
GJ_spar = 5e3 * math.pi * (8 ** 4 - 6 ** 4) / 32 * 0 + 30e3 * math.pi * (8 ** 4 - 6 ** 4) / 32   # [+-45] spar G~30 GPa
GJ = GJ_skin + GJ_spar
# pitching moments: (a) centrifugal "propeller/tennis-racket" moment ~ Omega^2 (Iyy-Ixx) sin(2 theta)/2 per unit span,
# (b) CG offset 1 mm aft -> m Omega^2 R e ; (c) aero Cm about 25% ~ 0 for symmetric section (quasi-steady)
om = 1880 * 2 * math.pi / 60
m_bl = 0.0257
L = 250.0
I_chord = m_bl * (c * 1e-3) ** 2 / 12        # kg m^2 (uniform chord distribution approx)
M_tr = om ** 2 * I_chord * 0.5 * math.sin(math.radians(2 * 45)) * 1e3    # N mm (whole blade), theta = 45 deg
M_cg = m_bl * om ** 2 * 0.110 * 1.0          # N (x 1 mm = N mm) per mm of CG offset
for name, Mt in (("tennis-racket @45 deg", M_tr), ("CG 1 mm aft of pivot", M_cg)):
    # blade restrained at the crank end (lower spider); distributed moment -> tip twist = m L^2/(2 GJ)
    twist = Mt * L / (2 * GJ)
    add("Blade twist from %s" % name, math.degrees(twist), "deg", "target < 1 deg", "M = %.0f N mm, GJ = %.2e N mm^2" % (Mt, GJ))

for r in rows:
    print(f"{r['item'][:60]:60s} {r['value']:>10} {r['unit']:12s} {r['allowable_or_ratio']}  {r['note']}")
out = Path("docs/research/figures/comparison_charts/composite_checks.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("->", out)
