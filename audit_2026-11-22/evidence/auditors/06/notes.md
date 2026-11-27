# A06 notes: powertrain, actuator, electronics

`findings.json` and `checked.csv` are generated: `python -B make_deliverables.py <pages_full dir>` (sources: `findings_part1..3.py`, `checked_rows.py`). Nothing under `C:/CycloProp` was written.

## 1. How to read the numbers (precedence for the merge)

1. **A06-001** (pitch power) changes every drive number. Its corrected values already include the maker's I0 (A06-013), so where both findings touch a cell, use A06-001's value.
2. **A06-002** (turntable torque) changes every actuator number. Its values already include A06-007 (1.0 kg cm) and A06-016 (v21.1 inertia). Where 007, 014, 016 or 017 touch the same cell, use 002's value.
3. **A06-003** (throttle) and **A06-006** (efficiency, heat) are motor-model corrections. They apply to any shaft power. With 001 they give 96.9 % and 579 W; without it 93.4 % and 478 W.
4. Where 001 says "530.6 W" it keeps the report's 0.80 on purpose, so that the aero correction can be adopted without the motor-model correction. Recommended final value if both are adopted: **about 579 W, 27.6 A from the battery**.
5. Thrust, mass and T/W are not changed by any A06 finding. The fallback statements about T/W are.
6. If another auditor changes shaft power, turntable torque, rpm, mass or thrust, run the calculator below and replace all of these.

## 2. Propagation tool

```
python -I -B powertrain_calc.py --power P --power-high Ph --tt-peak TAU --tt-mean TAUm --rpm N [--mass g --t-low N --t-central N --i0 A --reff ohm --vbus V --json out.json]
python -I -B powertrain_calc.py --standard-cases --json powertrain_cases.json
```
It prints the drive numbers, the actuator numbers, every margin in one convention, the thresholds at that rpm and the fallback ladder. `--i0 1.0` with the default inputs reproduces the report (25.51 / 31.41 A, 81.6 %, 47 / 57 %).

### Failure thresholds at 2480 rpm (independent of the inputs)

| Limit | Shaft power at which it fails |
|---|---|
| motor 0.6 x 41.4 A (central) | 331.7 W (already failed at 343.4) |
| ESC 50 % (central) | 369.0 W |
| motor 0.8 x 41.4 A (high edge) | 447.7 W |
| belt SF 1.5 (central) | 453.9 W |
| belt SF 1.4 (high edge) | 486.3 W |
| ESC 70 % (high edge) | 523.1 W |
| motor 41.4 A (10 s rating) | 563.7 W |
| throttle 85 %, project voltage model | 500.1 W |
| throttle 85 %, maker bench data | about 203 W (fails at every credible power) |
| 95 % duty reachable on 21 V, maker data | 453.8 W |
| 100 % duty reachable on 21 V, maker data | 537.1 W |

| Limit (gear 68/15, eta 0.85) | Turntable torque at which it fails |
|---|---|
| 2x on 25 % of stall current | 0.158 N m (0.170 through the published points) |
| 2x on max-efficiency at 5 V | 0.163 N m |
| 2x on the report's 0.944 kg cm | 0.178 N m |
| 2x on the published 1.0 kg cm | 0.189 N m |
| 1x on 1.0 kg cm | 0.378 N m |
| 2x on the 2.5 kg cm gearbox limit | 0.472 N m |
| 1x on the 2.5 kg cm gearbox limit | 0.945 N m |

Sensitivities: +1 W shaft = +0.0714 A motor current and +0.13 percentage point of ESC load. The gearmotor load is 2.65 kg cm per N m at the turntable. At fixed offset: power ~ n^3, current torque part ~ n^2, turntable torque ~ n^2.

## 3. Derivations

### 3.1 Motor (derived before reading the code)
* Kt = 60/(2 pi KV) = 0.010324 N m/A (DC-equivalent current). T = P/(w N eta_b). I = T/Kt + I0.
* A lossless half bridge at duty D gives V_motor = D V_bus and I_bat = D I_motor, so P_in = V_motor I_motor.
* T-Motor's two bench tables with measured torque confirm I_bat/throttle = T/Kt + I0 within 3 % at 40-100 % throttle.
* The same tables and the V2812's own rows show that V_motor - n/KV is 2 to 3.5 times I Ri. The project's V = n/KV + I Ri predicts 78-91 % throttle at measured full throttle.
* At our point R_eff is taken from the two nearest maker rows (T7546-3 and GF8040-3, the same current at 15 000 rpm), moved by dn/KV. The HQ8045 rows (0.21 ohm) are the pessimistic end.
* `prop_fm_check.py` tests the torque-from-current estimate independently.
* Phase current against 41.4 A is a valid like-for-like comparison: at 100 % throttle the battery current equals the motor current. I first suspected a category error here and dropped it.

### 3.2 Aerodynamic power of a pitching blade
Power into the fluid = -sum (F.v_p + M_p w_blade), w_blade = -Om + theta_dot, v_p = -Om z x p.
So P = Om sum Mz(centre) - sum M_p theta_dot. The second term is absent from `post_forces.py`.
Two independent implementations agree: 209.949 and 209.953 W against 178.79 W.

### 3.3 Turntable torque
Virtual work at fixed rotor angle: d theta_j = -theta'(az_j) d eps, so tau_on_turntable = sum M_rod,j theta'(az_j).
With M_rod = I theta_dd + m x R Om^2 cos theta - M_aero + M_f sgn(theta_dot), the first two terms have zero mean and the last two do not.
Mean = dissipated pitch power / Om. It is the same missing 31 W as in 3.2, seen at the actuator.
Friction assumption: mu 0.09 (igus, greased), r 4 mm, radial load = centrifugal only (227 N from the mass CSV, 194 N in the report). The rod and air loads would add to it.

### 3.4 Belt
Te = T/r; Tt = 8/7 Te, Ts = Te/7 (8:1). Vector sum over the 144 deg wrap. 6.4 teeth in mesh, so no mesh penalty. Exact centre distance for 130T is 74.44 mm (CAD 74.501 mm, slotted).
The SF is rated torque / transmitted torque. Gates would call the 1.5 target the service factor.

### 3.5 Gear efficiency direction
tau/(N eta) is right for slewing against the load and is conservative. Holding against back-drive needs tau eta/N (0.29 / 0.55 kg cm mean). The gear at 0.85 is itself conservative for one spur mesh. At 0.95 the corrected margins are still only 1.14 / 0.82x.

## 4. What I refuted and did not report
* Motor current compared with a battery-current rating: valid, see 3.1.
* Throttle computed against 19.95 V: a disclosed and consistent 0.95 duty allowance. Both conventions are given.
* ESC loaded by motor current: correct and conservative against a battery-current reading.
* Belt pull 77 N: the method (Te/8) is not the 8:1 rule, but the number is right at the report's power (77.8 N).
* Gearmotor envelope and existence of #5200: correct.
* Electronics mass 24.0 g: arithmetic correct.
* Motor at listed mass 507.7 g, 2.922 / 2.629: correct.
* Accuracy budget RSS and worst-case arithmetic: correct (its completeness is affected by A06-002).
* Gear tooth bending still passes at the corrected torque (14 / 20 MPa).
* DRV8838 loading: fine.

## 5. Could not be verified, and what would settle it

| Item | Why | What gives it |
|---|---|---|
| Gates 2MGT 16T rated torques 2.29 / 2.07 / 1.88 lb in | the manual is a PDF; search extracts did not show the cells and downloads were not allowed | open Gates LP&P manual p. 17. The project says the PDF text layer is shifted one row. If the true row is one lower, both SF fall about 10 % |
| Length factor pitch | extract shows 1.00 for 116-135 T without naming the pitch | same manual |
| V2812 KV925 drawing (shaft length, thread, body) | maker gives it only as an image; not downloaded | the image on the ligpower page, or measure the motor |
| V2812 bearings, side-load rating | not published | T-Motor, or strip a motor |
| V2812 Ri, true KV under load | not published | BT-11 |
| Steady motor temperature | no thermal resistance published | BT-11 (screening says it is likely to fail) |
| iFlight product page | fetch blocked; values from search extracts of that page and from RobotShop | open the page |
| BLHeli_32 current-limit measuring point | manual does not say | bench test with a clamp meter |
| ESC 55 A rating in still air | no test condition published | bench test |
| Pololu backlash, continuous rating, life | not published | bench test |
| Capacitor, pinion coupler and harness masses | not found or not designed | weigh or design |
| 3D value of the pitch-damping moment | only 2D CFD exists | BT-8 turntable reaction, or 3D CFD. At half the 2D value the actuator still fails 2x |
| Pivot friction on a CFRP spar | igus gives no such pairing | BT-3 / BT-7 tare with dummy blade masses |
| k_P on the pitch-power part | the literature ratio does not separate it | alternative reading given in A06-001 (387.7 / 473.9 W) |

## 6. Design consequences for the coordinator (judgement, not findings)
* At the corrected power no speed meets both T/W 2.5 (needs at least 2417 rpm) and the motor and ESC rules (at most 2249-2372 rpm).
* A change of ratio alone cannot fix it: a lower ratio raises the current and a higher one raises the throttle. A different motor or a lower power demand is needed, and the V3115 costs the T/W requirement.
* The actuator needs either about 2-3 times the torque capacity or gear ratio, or a brake or balance for the steady torque. A higher spur ratio costs slew rate in proportion.
* For a report-only Stage 2 the honest route is to print the corrected values, mark drive and actuator sizing as open, and stop calling the margins met. The vectoring geometry itself is unaffected.

## 7. Scope
Owned pages were checked for powertrain, actuator and electronics quantities. Thrust band, mass roll-up, FEA margins, bearings life, kinematic symmetry and cost were left to their owners, except the simple arithmetic recorded in `checked.csv`. Affected cells outside the owned pages (4, 8, 10, 14, 16-19, 22, 26, 34, 53) are listed where a root cause of this area reaches them.

## 8. Files
* `verify_pitch_power.py` + `.json`: CFD power proof.
* `turntable_torque.py`, `inertia_lagrange.py`, `turntable_combined.py` + outputs: actuator load.
* `motor_model_validate.py`, `prop_fm_check.py`: motor model against maker tables.
* `powertrain_calc.py`, `powertrain_cases.json/.txt`: propagation tool and the three standard cases.
* `misc_checks.py` + `.json`: hand calculations.
* `step_drive.py`, `step_blade_sense.py`, `step_actuator.py`: STEP measurements.
* `check_fix_lines.py`: prints every cited project line.
* `make_deliverables.py`: rebuilds and validates the deliverables.
* `work/`: patch and test scraps, not needed to reproduce.
