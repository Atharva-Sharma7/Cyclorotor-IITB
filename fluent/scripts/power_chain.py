"""Consistent power and current chain, design point and high-power edge (2480 rpm).
Definitions:
  P_shaft   rotor shaft power, 3D, incl. 10 % mechanical losses (bearings, linkage friction)
  P_motor   motor output (shaft) power = P_shaft / 0.95 belt
  Q_motor   motor torque = P_motor / omega_motor
  I_phase   motor winding (phase) current, DC-equivalent: Q_motor / Kt + I0   (repo model, Kt = 60 / (2 pi KV), I0 1 A)
  P_el      battery-side electrical power = P_motor / 0.80 (motor 0.84 x ESC 0.95)
  I_batt    battery (DC bus) current = P_el / V_batt
The ESC works as a step-down converter: it draws less current from the battery than flows in the motor windings,
because the average voltage applied to the motor is lower than the battery voltage."""
import math

KV, I0, VB, VNOM = 925.0, 1.0, 21.0, 22.2
KT = 60 / (2 * math.pi * KV)
RPM_R, RATIO = 2480.0, 5.5
w_r = RPM_R * 2 * math.pi / 60
w_m = w_r * RATIO
P2D = 217.3386 + 43.2043
for name, P_shaft in (("central", P2D * 1.35 / 0.9), ("high", P2D * 1.55 / 0.9 * 1.081)):
    Q_r = P_shaft / w_r
    P_m = P_shaft / 0.95
    Q_m = P_m / w_m
    I_ph = Q_m / KT + I0
    P_el = P_m / 0.80
    P_esc_out = P_el * 0.95                      # power delivered into the motor windings
    V_eff = P_esc_out / I_ph                     # average voltage the ESC applies to the motor
    duty = V_eff / VB
    I_b, I_bn = P_el / VB, P_el / VNOM
    emf = w_m * KT
    loss_m = P_esc_out - P_m
    R_impl = (loss_m - emf * I0) / I_ph ** 2
    print(f"{name}: P_shaft {P_shaft:.1f} W  Q_rotor {Q_r:.3f} N m  P_motor {P_m:.1f} W  Q_motor {Q_m:.4f} N m  "
          f"I_phase {I_ph:.2f} A  P_el {P_el:.1f} W  I_batt@21V {I_b:.2f} A  @22.2V {I_bn:.2f} A  "
          f"P_into_motor {P_esc_out:.1f} W  V_eff {V_eff:.2f} V  duty {duty:.3f}  EMF {emf:.2f} V  "
          f"motor loss {loss_m:.1f} W  implied R {R_impl*1000:.0f} mOhm  I_ph*V_eff/VB/0.95 {I_ph*duty/0.95:.2f} A")
print(f"Kt {KT:.6f} N m/A  omega_motor {w_m:.1f} rad/s  ({w_m*60/2/math.pi:.0f} rpm)")
print("maker 10 s rating: 1013 W / 41.4 A =", round(1013 / 41.4, 2), "V (battery side, full throttle)")
