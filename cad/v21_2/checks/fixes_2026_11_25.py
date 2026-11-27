"""Paper fixes of 25 Nov 2026 for three audit findings: pivot bushing p·v (C11), rod buckling (C09) and the
pitch actuator margin (C02). Hand calculation, no FEA. Prints every number used in cad/v21_2/CHANGES.md section 9.

Inputs and their sources:
  - Pivot bushing p·v at 2480 rpm, lower 0.96-1.14, upper 0.45-0.51 MPa·m/s: audit 22 Nov re-check
    (audit_2026-11-22/evidence/coordinator/outputs_revision2.txt, section F; projected area 8 x 8 mm, v at r = 4 mm).
    p·v = F·|theta_dot|/(2 L) with F ~ rpm^2 and theta_dot ~ rpm, so it scales with rpm^3 and with 1/L.
  - igus dry p·v limits (MPa·m/s): iglidur J 0.34, J350 0.45, L250 0.4, Z 0.84, X 1.32 (igus material-data pages).
    Grease about doubles the allowable (igus p·v and lubrication page), as already used in component_selection.md 5.3.
  - Rod: CFRP strip 6 x t, 115.08 mm between pin centres, ball bearings at both eyes (pinned, K = 1).
    Compression up to 46.7 N at 2480 rpm (audit, unbalanced blade, no aerodynamic relief) -> scaled to 2505 rpm.
    Moduli: quasi-isotropic plate 50 GPa, woven 60 GPa (audit values). Rod mass from BOM_v21_1.csv row 12
    (8.63 g for four at t = 1.5, 10.36 g at t = 2.0).
  - Mass budget: 531.1 g expected, low-edge T/W 2.533 at 2485 rpm, 538.3 g for T/W 2.5 (CHANGES.md section 1).
  - Turntable peak torque at 2480 rpm (audit_2026-11-22/evidence/auditors/03/notes.md, reconciliation table):
    equal pins, uniform blade 0.346 N·m; equal pins, skin + foam blade 0.410 (0.552 with pivot friction, mu 0.09);
    pins as drawn, skin + foam blade 0.571. Scaled with rpm^2 to 2505 rpm.
  - Gear stage 68T/15T, efficiency 0.85 (docs/research/kinematics_template_tables.md).
  - Pololu gearmotors: #5200 380:1, max-efficiency 1.0 kg·cm, stall 5.0 kg·cm (pololu.com/product/5200/specs);
    #5202 1000:1, max-efficiency 2.2 kg·cm, stall 11 kg·cm (pololu.com/product/5202); both gearboxes 2.5 kg·cm
    instantaneous limit.
  - #5200 slew: 85 rpm no-load at 6 V = 112.5 deg/s at the turntable, linear torque-speed line to the 5.0 kg·cm stall
    (kinematics_template_tables.md, same method that gave the 102.4 deg/s used in tools/flight/model.py).
    The 90-degree step times in CHANGES.md section 9 (helper calculation of 25 Nov) are not recomputed here.
Usage: python -P -E cad/v21_2/checks/fixes_2026_11_25.py
"""
import math

RPM_AUDIT, RPM_TOP = 2480.0, 2505.0
M0, TW0, M_LIMIT = 531.1, 2.533, 538.3


def tw_low(dm):
    return TW0 * M0 / (M0 + dm)


print("=== 1. Pivot bushings (audit C11)")
s3 = (RPM_TOP / RPM_AUDIT) ** 3
low = (0.96 * s3, 1.14 * s3)
up = (0.45 * s3, 0.51 * s3)
print(f"p.v at {RPM_TOP:.0f} rpm (x{s3:.3f}): lower {low[0]:.2f}-{low[1]:.2f}, upper {up[0]:.2f}-{up[1]:.2f} MPa.m/s")
for g, dry in (("J (as specified)", 0.34), ("J350", 0.45), ("L250", 0.40), ("Z", 0.84), ("X", 1.32)):
    print(f"  iglidur {g:17s} dry {dry:.2f} -> SF {dry / low[1]:.2f} dry, {2 * dry / low[1]:.2f} greased (lower bushing, worst)")
L_need = 8.0 * low[1] / (2 * 0.34)
print(f"  iglidur J greased would need L >= {L_need:.1f} mm (now 8 mm; spider core 6 mm + skins)")

print("\n=== 2. Rods (audit C09)")
P = 46.7 * (RPM_TOP / RPM_AUDIT) ** 2
L = 115.08
print(f"compression at {RPM_TOP:.0f} rpm: {P:.1f} N (46.7 N x rpm^2)")
for lab, E, t, w in (("QI 1.5 mm (as specified)", 50000, 1.5, 6), ("woven 1.5 mm", 60000, 1.5, 6),
                     ("QI 2.0 mm", 50000, 2.0, 6), ("woven 2.0 mm", 60000, 2.0, 6), ("QI 1.5 x 9 mm wide", 50000, 1.5, 9)):
    I = w * t ** 3 / 12
    Pcr = math.pi ** 2 * E * I / L ** 2
    print(f"  {lab:26s} I {I:5.2f} mm^4  Pcr {Pcr:6.1f} N  SF {Pcr / P:4.2f} (target 2, pinned K = 1)")
dm_rod = 10.36 - 8.63
print(f"  t 1.5 -> 2.0 mm: +{dm_rod:.2f} g for four rods (BOM v21 -> v21.1 cut reversed)")
for E in (110000, 130000):
    Pcr = math.pi ** 2 * E * (6 * 1.5 ** 3 / 12) / L ** 2
    print(f"  UD strip 6 x 1.5 at E {E / 1000:.0f} GPa: Pcr {Pcr:.0f} N, SF {Pcr / P:.2f} (only with a supplier datasheet)")
print(f"  low-edge T/W with +{dm_rod:.2f} g: {tw_low(dm_rod):.3f}")

print("\n=== 3. Pitch actuator (audit C02); option A chosen 25 Nov")
s2 = (RPM_TOP / RPM_AUDIT) ** 2
to_kgcm = 1.0 / (68.0 / 15.0 * 0.85) / 0.0980665       # turntable N·m -> gearmotor kg·cm
GEARBOX = 2.5
motors = {"#5200 380:1 (A, kept)": (1.0, 5.0), "#5202 1000:1 (B)": (2.2, 11.0)}
cases = (("equal pins, uniform blade", 0.346), ("equal pins, skin + foam blade", 0.410),
         ("equal pins, skin + foam, friction mu 0.09", 0.552), ("pins as drawn, skin + foam", 0.571))
for lab, t2480 in cases:
    t = t2480 * s2
    g = t * to_kgcm
    print(f"  {lab:42s} turntable {t:.3f} N.m -> gearmotor {g:.2f} kg.cm; gearbox limit {GEARBOX / g:.2f}x")
    for m, (eff, stall) in motors.items():
        print(f"      {m:22s} max-efficiency {eff / g:.2f}x (team rule 2x), stall {stall / g:.2f}x")
    print(f"      #5200 slew at this torque, 6 V: {112.5 * (1 - g / 5.0):.0f} deg/s (flight model uses 102)")
for pin in (0.0, 3.0):
    print(f"  low-edge T/W with rods +{dm_rod:.2f} g and pins +{pin:.1f} g: {tw_low(dm_rod + pin):.3f}")

print("\n=== 4. Mass update for HANDOFF_CAD.md (25 Nov evening), on the report-copy basis")
# Report copy (values_v21_2.py, U_T 4.86 %): low-edge thrust at 2485 rpm, trim edge; expected build 531.104 g.
G = 9.80665
dn = lambda x, d=3: math.floor(x * 10 ** d) / 10 ** d
T_LOW = 13.09 * (1 - 0.0486) / (1 - 0.0502178) * (2485 / 2480) ** 2 * 0.9984
M_BUILD = 531.104
# Rods from the LISP geometry: c211:link is a 6 mm strip with round ends; the eye bosses (R 6.5 crank end, R 6.0
# eccentric end) are built down from the strip top face, so only the strip outside the two eye circles thickens.
seg = lambda R, h=3.0: 2 * (h / 2 * math.sqrt(R * R - h * h) + R * R / 2 * math.asin(h / R))
A_out = 115.08 * 6.0 - seg(6.5) - seg(6.0)
dm_rod_cad = 4 * A_out * 0.5 * 1.55e-3
print(f"  rods: strip outside the eyes {A_out:.0f} mm^2 x 0.5 mm x 1550 kg/m3 x 4 = +{dm_rod_cad:.2f} g "
      f"(BOM-based +{dm_rod:.2f} g came from v21, which had a smaller eccentric boss)")
# Crank pins: dia 4 steel 7850 kg/m3. As drawn 11/16/21/26 mm; equal 27.5 mm (crank top -15.0 to the bottom of the
# lowest 684ZZ, -42.5). The 531.1 g already books +0.60 g of pin extension (A07-012) and 2.02 g of balance masses
# for the unequal pins (A07-015), audit_2026-11-22/evidence/auditors/07/mass_ledger_corrected.csv step C.
gpm = math.pi * 2.0 ** 2 * 7.85e-3
pins_drawn, pins_equal = gpm * (11 + 16 + 21 + 26), gpm * 4 * 27.5
dm_pin = pins_equal - pins_drawn - 0.60
print(f"  pins: as drawn {pins_drawn:.2f} g, equal {pins_equal:.2f} g ({pins_equal / 4:.2f} each), "
      f"+{pins_equal - pins_drawn:.2f} g in CAD, +{dm_pin:.2f} g over the booked mass")
print(f"  low-edge thrust {T_LOW:.3f} N; mass limit for T/W 2.5 {dn(T_LOW / 2.5 / G * 1000, 1)} g")
for lab, dm in (("v21.2 today", 0.0), ("rods only", dm_rod_cad),
                ("rods + equal pins, 2.02 g balance masses dropped", dm_rod_cad + dm_pin - 2.02),
                ("rods + equal pins, balance masses kept", dm_rod_cad + dm_pin)):
    m = M_BUILD + dm
    print(f"  {lab:50s} {m:6.1f} g  T/W {dn(T_LOW / (m / 1000 * G)):.3f}  spare {dn(T_LOW / 2.5 / G * 1000 - m, 1)} g")
