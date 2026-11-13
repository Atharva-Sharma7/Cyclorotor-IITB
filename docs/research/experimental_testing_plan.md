# Experimental Testing and Validation Plan (Stage 2 "Build and test plan for the next phase")

Version 0.1, 2026-11-07. Author role: experimental testing and validation. Status: design-only; rig and rotor not built. Price/URL access date for every vendor item: **2026-11-07**.
Tags: [FT] full-text paper note, [CALC] our calculation, [PLAN] planning assumption (not measured), [WEB] vendor page seen via search snippet on 2026-11-07, UNVERIFIED = not confirmed from a primary datasheet or current vendor page.

---

## 1. Test objectives traced to requirements

| ID | Requirement / question (source) | Test objective | Pass criterion | Primary measurement |
|---|---|---|---|---|
| R1 | >= 10 N static thrust, complete module (challenge_requirements.md) | Measure resultant thrust magnitude T = sqrt(Fy^2+Fz^2) in hover at design rpm | T >= 10 N with U(k=2) <= 2 %; design target >= 12 N (master doc sec. 1) | Fy, Fz means |
| R2 | Module T/W > 2.5 (complete module: motor, actuator, mounts) | Weigh the complete module as flown (rotor, motor, ESC if counted, servo, eccentric, mounts) and divide | T/(m g) > 2.5; m < 408 g at 10 N, < 490 g at 12 N | Thrust + scale (0.1 g) |
| R3 | Thrust vectoring demonstrated | Eccentric phase sweep 0-360 deg; step response of servo | Resultant direction follows phase 1:1 (after fixed offset phi0(rpm)); tilt authority and rise time reported; magnitude variation across phase <= 10 % (PLAN) | Fy, Fz vs phase |
| H1 | Power budget 150-250 W shaft (master sec. 1.4) | Electrical input, shaft, and aerodynamic power vs rpm | Measured P_sh within the 150-250 W envelope at T >= 10 N | V, I, Q, Omega |
| H2 | Pitch amplitude optimum 40-45 deg (literature, [FT 0101, 0206]); v14 has only +/-8.5 deg | Amplitude variants (eccentricity sweep) | Locate max PL (T/P) and max T | T, P |
| H3 | Rotor FM 0.35-0.55 assumed in sizing [CALC] | Compute FM with stated area | Report FM_shaft and FM_aero with uncertainty | T, P, rho |
| H4 | Thrust tilt with rpm (about 30 deg on UMD twin rotor, [FT 0101]) | Map phi_offset(rpm) | Offset trim table for controller | Fy/Fz vs rpm |
| H5 | Four-bar kinematics (Parsons solver reproduced pitch range to 0.4 deg, [FT 0401]) | Static pitch-vs-azimuth check of built linkage | Within +/-1 deg of solver | Angle gauge |
| H6 | Structure: vibration, first critical speed (Parsons: vibration ~10x thrust signal, natural frequency ~800 rpm, [FT 0401]) | Vibration sweep, balance quality | No resonance in 1500-3000 rpm; rotor balance <= G6.3 (target G2.5) | Accelerometers |
| H7 | CFD validation (PAPER_0306/0308/0309 methods) | Same-condition comparison, sec. 9 | CT, CP agree within stated validation uncertainty | CT, CP, phi |

## 2. Rig concept

### 2.1 What must be measured
The cyclorotor axis is horizontal. Thrust is a 2-D vector in the plane normal to the axis: **Fz (vertical) and Fy (lateral)**; Benedict resolved T_res = sqrt(Tz^2+Ty^2) and phi = atan(Ty/Tz) with both varying as rpm^2 and lateral force comparable to vertical [FT 0101]. A single-axis stand (axial thrust only) therefore cannot measure a cyclorotor properly. Also measure **reaction torque Q about the rotor axis** (shaft power) and a monitor-only axial (span-wise) force Fx that should be about 0 (misalignment indicator).

### 2.2 Layout
- Rigid base plate (aluminium, >= 10 mm) bolted to a heavy bench or concrete slab.
- **Guided two-axis stage**: the whole module (rotor, motor, servo, eccentric, mounts; moving mass m_s) sits on a stage supported by parallel-leaf flexures (spring-steel shim) that allow translation in Y and Z only and block X, rotation. This is the "series compliance" element.
- **Fz load cell** (10 kg beam, vertical) and **Fy load cell** (5 kg beam, horizontal) in series with the flexures: force path = module -> load cell -> base. Tension/compression links with rod-end bearings so cells see axial load only (no bending).
- **Torque**: motor/stator cradled on a bearing coaxial with the rotor axis; a torque arm of length L = 0.12-0.15 m pushes a third beam cell (5 kg). Q = F_t L. For direct drive, the cradle reacts the air-gap torque; for any belt/gear stage, define the measurement plane (see 5.3).
- Vibration: ADXL345 (or MPU6050) on the stage and one on the base; hall index sensor + magnet on the rotor shaft (1 pulse/rev, also azimuth reference).
- Electrical: INA226 (or calibrated shunt) at the ESC DC input, ESC telemetry as cross-check.
- Environment: BMP280-class pressure/temperature (UNVERIFIED part choice) plus humidity sensor for density.

### 2.3 Dynamics: place the rig natural frequency, do not let it land in the forcing band
Forcing at the rotor: 1/rev = 25-50 Hz (1500-3000 rpm), N/rev (N=4) = 100-200 Hz, plus 2/rev etc. A stiff rig would need f_n >> 200 Hz (>600 Hz), which is not achievable with beam cells and a module of about 2.5 kg. Beam-cell stiffness alone gives f_n of roughly tens of Hz (e.g. k ~ 1e5 N/m is a [PLAN] assumption, since beam-cell deflection is UNVERIFIED; with m_s = 2.5 kg, f_n = (1/2 pi) sqrt(k/m_s) = 32 Hz, i.e. inside the 1/rev band, which is the failure mode Parsons met). Decision: **soft-mount, below the forcing band**.

- Target f_n,y = f_n,z = 8-10 Hz (below the lowest 1/rev of 25 Hz, ratio r >= 2.5).
- Required series stiffness [CALC]: k = m_s (2 pi f_n)^2 = 2.5 x (62.8)^2 = 9.9e3 N/m at 10 Hz (m_s = 2.5 kg [PLAN]). Deflection at 15 N is 1.5 mm, aerodynamically negligible.
- Transmissibility of the periodic force to the sensor (undamped, r = f/f_n): |T| = 1/|1 - r^2|. At 25 Hz, r = 2.5: 0.19; at 50 Hz, r = 5: 0.042; at 100 Hz (4/rev at 1500), r = 10: 0.010; at 200 Hz: 0.0025. Mean (DC) force passes at gain 1, because it is the static spring force. Add light damping (silicone/foam constrained layer) to limit the resonance peak; do not rely on damping for attenuation above resonance.
- Resonance crossing: f_n = 8-10 Hz corresponds to 480-600 rpm. Spin up quickly (> 2000 rpm/s ramp) through that band and do not dwell; measurement only at >= 1500 rpm.
- Verify by tap test and by sine sweep with the ADXL345 on the stage; record f_n, damping ratio zeta (log decrement). If measured f_n is not within 8-11 Hz, retune flexure thickness. Any torsional/rocking mode must also be outside 25-200 Hz.
- Rotating-unbalance forcing [CALC]: G6.3 at 3000 rpm gives e = G/omega = 6.3 mm/s / 314 rad/s = 20 um; for 0.4 kg rotating mass F = m e omega^2 = 0.4 x 20e-6 x 98 696 = 0.79 N at 50 Hz (before the 0.042 transmissibility). G2.5 gives 0.32 N. Balance on a two-plane balancer (or knife-edge + trial masses) before first spin. Parsons found pins slipping out of the disk caused large imbalance [FT 0401]: use shoulder screws and retaining compound.
- Honest limitation: a soft stage removes azimuth-resolved (intra-revolution) force content. This plan measures **mean forces** (and rig-level vibration), not instantaneous per-blade loads. Azimuth-resolved comparison with CFD would need a separate stiff small-mass test (see sec. 9, optional).

### 2.4 Filtering, sampling and averaging
- Hardware: RC anti-alias filter on each bridge amplifier output where the ADC allows (f_c ~ 100-200 Hz), or rely on the ADC's own sinc filter (ADS1256, UNVERIFIED configuration).
- Sample the force/torque channels at >= 1 kHz so that 1/rev and N/rev content is not aliased into the mean (Benedict: 1000 samples/s, 5 s averages, 3 repeats, thrust resolution 0.1 mN, torque 0.175 mN-m [FT 0101]). An HX711 at its nominal 10/80 SPS output rate (RATE pin; datasheet copies [WEB]) cannot do this: used alone, 25-50 Hz forcing would alias. Therefore use HX711 only as an independent low-rate cross-check of the means, with ADS1256 (or NAU7802, UNVERIFIED) as primary.
- Software: (1) 4th-order Butterworth low-pass, f_c = 5 Hz (below f_n, zero-phase filtfilt offline); (2) notch or comb at the measured 1/rev and N/rev; (3) final mean over an **integer number of revolutions** (>= 100 revolutions; at 1500 rpm = 4 s; use a 10 s window) using the hall index pulse; (4) report mean, standard deviation, and the rev-averaged peak-to-peak as diagnostics.
- Steady-state criterion: |d(rpm)/dt| < 5 rpm/s and rolling 5 s mean of T drifting < 0.5 % before a window is accepted.

## 3. Safety

### 3.1 Blade-off energy [CALC]
Blade mass 15 g at R = 0.12 m, 3000 rpm: Omega = 3000 x 2 pi/60 = 314.16 rad/s; v = Omega R = 37.70 m/s; **KE = 0.5 m v^2 = 0.5 x 0.015 x 37.70^2 = 10.7 J** (for R = 0.13 m, v = 40.8 m/s, KE = 12.5 J). All four blades together (rotation only) 42.6 J at R = 0.12 m, plus end plates and hub (not estimated; assume total stored rotor energy 50-80 J [PLAN]). 10.7 J equals lifting 1 kg by about 1.1 m; the fragment is a long, sharp carbon part, so assume it can penetrate skin and thin plastic. Fragment direction is tangential and radial from the failure azimuth; in a cyclorotor the blade can also swing into the other blades or the frame (secondary fragments).

### 3.2 Controls
- **Enclosure**: polycarbonate guard, >= 6 mm solid (UNVERIFIED that 6 mm is adequate for a 10.7 J carbon fragment; ask IITB EHS or run a witness-panel proof test; 2 layers or a steel-mesh inner liner as a fallback). Guard plus a 1.5-2 D clearance to walls (PLAN: wall recirculation affects thrust, so use perforated/large-aperture panels or a standoff ring rather than a closed box; quantify wall effect in sec. 7).
- Operator behind a barrier or in a separate room; run via USB extension / remote laptop; nobody within +/-45 deg of the rotor plane.
- **E-stop**: red mushroom button wired to a contactor that opens the battery/PSU line to the ESC (hardwired, not software); second E-stop at the laptop side. Throttle low and arming interlock (guard-closed switch).
- **Current limit**: PSU constant-current limit at 1.2 x expected maximum (e.g. 15 A for 250 W at 24 V) plus an inline fast fuse; ESC current limit enabled.
- **Software watchdog**: Teensy trips throttle to zero if (a) accelerometer RMS exceeds threshold, (b) rpm exceeds limit or hall pulse is lost, (c) |F| exceeds 80 % of load-cell capacity, (d) USB heartbeat is lost.
- **Staged envelope**: first spin with blades removed (mechanism and balance only); then at zero-pitch eccentricity; then 500 rpm steps with a 30 s hold and vibration check; overspeed proof at 1.2 x maximum rpm (3600 rpm) remotely, with spare blades, before the first test at 3000 rpm.
- Blade retention: bonded plus mechanical retention; inspect blade roots, pitch links and end-plate fasteners after each run block. Hearing protection (cyclorotors are loud at 3000 rpm), eye protection when handling.
- PPE and a spill plan for LiPo (if used): charge only in a LiPo bag; use PSU for rig work.

## 4. Calibration procedure

All calibrations performed in the assembled rig (installed flexures, links, cables), before each test campaign and after any disturbance; zero check before every run.

1. **Dead-weight, Fz**: cord and pulley (low-friction) or direct hanging masses; loads 0, 2, 5, 10, 15 N up, then down, to cover both thrust senses (cyclorotor thrust can be downward at some phases). 5 points x up/down x 3 repeats. Fit F_meas = a Fz + b (least squares); record residuals (nonlinearity + hysteresis).
2. **Dead-weight, Fy**: same with the load line horizontal over a pulley; 0, 2, 5, 8 N both signs.
3. **Crosstalk matrix**: apply load along one axis, record all channels. Build C (3x3: Fy, Fz, Q) with C_ij = dV_i/dF_j; the calibrated force vector is F = C^-1 V. Apply combined loads (e.g. 10 N at 0, 30, 60, 90 deg by two-cord pulley) to validate vector accuracy: |F_meas| and angle error. Target angle error <= 1 deg. Cross-axis sensitivity target <= 1 % [PLAN].
4. **Torque arm**: hang masses from a fixed-length arm (measured L to +/-0.2 mm) on the cradle: 0, 0.5, 1, 1.5, 2.0, 2.5 N-m both directions. Calibrate Q = F_t L; check also with the arm reversed. Measure bearing friction (breakout torque) of the cradle and subtract/record it as part of the Q uncertainty.
5. **Offset moment check**: apply Fz through points 20 mm offset in X and Y to show the cells do not read the moment (links, not rigid cells).
6. **RPM**: verify hall pulse count against a stroboscope or tachometer at 3 speeds, and against the ESC telemetry.
7. **Electrical**: compare INA226 voltage/current against a calibrated multimeter (DC, three loads), derive gain/offset; zero-current offset logged each run.
8. **Dynamic**: tap test and sine sweep -> f_n, zeta; record the stage transfer function magnitude at 25-200 Hz (checks the transmissibility estimates).
9. **Temperature**: zero-drift test: power only (no spin) for 20 min, log zero drift; repeat after a hot motor run.
10. Calibration dead weights: use class-M1 weights (UNVERIFIED availability/price; request IITB metrology lab loan) or verify improvised masses on a 0.01 g balance. Mass scale for the module: 0.1 g kitchen/jewellery scale.
11. Record calibration in version-controlled YAML (date, coefficients, residuals); re-calibrate if |zero| drifts > 0.05 N or the rig is dismounted.

## 5. Test sequence

Order randomised within blocks where possible. Each test point: 5 s settle + 10 s record (integer revolutions), zero before and after (zero drift is logged). Every condition: **>= 3 runs** on different days/restarts for repeatability (report mean, run-to-run standard deviation, and range).

| Step | Test | Conditions | Purpose / outputs |
|---|---|---|---|
| 0 | Pre-checks | Balance, linkage static pitch-vs-azimuth (angle gauge at every 30 deg), bearings free, rig tap test | H5, H6 |
| 1 | Tare A, mechanism only | Blades removed (or masses simulating blades), eccentricity set to the actual operating value; 500 to 3000 rpm in 500 rpm steps | P_tare,mech(Omega): bearings, linkage, windage of end plates/arms |
| 2 | Tare B, zero-pitch blades | Blades on, eccentricity = 0 (pitch amplitude 0); same rpm steps | P_tare,blade(Omega): bearing + profile drag of non-lifting blades (zero thrust expected; nonzero indicates misalignment). Compare to tare A to isolate blade windage. Earlier UMD rotors had tare of 10 % (new) up to 75 % (old) of total power [FT 0101], so this step is essential |
| 3 | RPM sweep | At design amplitude and phase 0: 1500, 1800, 2100, 2400, 2700, 3000 rpm, then back down (hysteresis) | T(Omega) should follow Omega^2 (CT constant), P(Omega) near Omega^3 [FT 0101]; CT, CP, FM, phi_offset(rpm) |
| 4 | Pitch amplitude variants | At 2000, 2500 rpm: eccentricity settings giving about 25, 30, 35, 40, 45 deg effective amplitude (one machined eccentric per setting, or servo-driven variable eccentric if built); for each, verify real pitch by step 0 | H2: best PL and max T; compare with 40 deg PL optimum and 45 deg max thrust [FT 0101] |
| 5 | Eccentric phase sweep | At 2000 and 2500 rpm: servo to 0-360 deg in 15 deg steps (24 points), forward and reverse direction; hold 15 s each | R3, H4: Fy(phi_c), Fz(phi_c); fit T_res, direction phi, offset phi0; amplitude variation across phase |
| 6 | Vectoring dynamics | Servo step 0 to 90 deg, 90 to 180 deg, at 2500 rpm; 1 kHz logging of unfiltered channels (stage low-pass limits to about 8-10 Hz, so report 10-90 % rise time with the stage response deconvolved or note it as a lower bound) | Rise time, overshoot, servo power |
| 7 | Endurance / thermal | 10 min at design thrust; log motor, ESC, bearing temperatures (thermocouple/IR), bus voltage, thrust drift | Thermal limits; thrust change with battery sag/temperature |
| 8 | Repeatability block | Repeat steps 3 and 5 (subset) on days 2 and 3, fresh calibration each day | Type A uncertainty |
| 9 | Wall-effect check | Repeat one point with guard panels moved to 1.5 D vs 3 D (or panel open/closed) | Quantify enclosure interference, type B |
| 10 | Mass and T/W | Weigh module (scale 0.1 g), with and without battery as the rules define "module" (check `challenge_requirements.md`) | R2 |

Temperature: record ambient T (+/-0.5 K), pressure (+/-1 hPa), RH (+/-3 %) for each run; motor winding/ESC temperatures; wait for motor < 40 degC between high-power runs (PLAN).

## 6. Data reduction

Notation: rho air density, Omega = 2 pi rpm/60, R rotor radius, b span, A reference area, g = 9.81 m/s^2.

1. **Air density**: rho = p_d/(R_d T) + p_v/(R_v T), with p_v = RH x p_sat(T) (Magnus/Tetens approximation), R_d = 287.05, R_v = 461.5 J/(kg K). Mumbai-level conditions give rho of about 1.15-1.18 kg/m^3 [PLAN], not 1.225; always report measured rho.
2. **Forces**: F = C^-1 (V - V0) (calibration, sec. 4). Means over integer revolutions: Fy-bar, Fz-bar.
3. **Mean thrust magnitude** (vector of means, not mean of magnitude): T = sqrt(Fy-bar^2 + Fz-bar^2). Direction from vertical: phi = atan2(Fy-bar, Fz-bar). Vectoring offset: phi0(Omega) = phi - phi_c (phi_c commanded eccentric phase, sign convention fixed in rig CAD). Fit over the phase sweep: Fz = T cos(phi_c + phi0), Fy = T sin(phi_c + phi0); the residual measures anisotropy (ellipticity) of the thrust circle.
4. **Torque and shaft power**: Q = F_t L (minus cradle bearing friction); P_sh = Q Omega.
5. **Electrical input power**: P_e = V_dc I_dc (time-synchronised mean of the instantaneous product, not the product of means, if ripple is significant). Optional ESC-output power not measured.
6. **Aerodynamic (rotor) power**: P_aero = P_sh - P_tare, where P_tare from step 1 (mechanical, bearing/linkage) is subtracted; the blade windage from step 2 stays in P_aero (profile power). State explicitly which tare was subtracted. P_tare at the same Omega, interpolated; the pitch linkage load under thrust is larger than at zero thrust, so tare subtraction is approximate (document this).
7. **Three power levels (do not mix)**:
   - Electrical input P_e (battery side).
   - Mechanical shaft P_sh = Q Omega (after motor/ESC losses, before rotor mechanism losses).
   - Aerodynamic P_aero (after bearing and mechanism losses) and the ideal induced power P_i = T^(3/2)/sqrt(2 rho A).
8. **Efficiencies**: motor + ESC efficiency eta_me = P_sh/P_e. Power loading PL_e = T/P_e, PL_sh = T/P_sh (N/W; also g/W = 101.97 x N/W). Rotor mechanical efficiency eta_mech = P_aero/P_sh.
9. **Figure of merit** with stated area: FM = P_i/P_aero (report also FM_sh = P_i/P_sh, conservative). Reference area **A = 2 R b** (projected rectangle, as in Benedict [FT 0101]); alternative A_eff (about half of projected, [ABS 0213]) reported as a secondary column only. Example [CALC]: R = 0.115 m, b = 0.25 m, A = 0.0575 m^2, rho = 1.2: P_i(10 N) = 31.62/sqrt(2 x 1.2 x 0.0575) = 31.62/0.3715 = **85.1 W**; at P_sh = 200 W, FM_sh = 0.43.
10. **Non-dimensional**: CT = T/(rho A Omega^2 R^2), CP = P/(rho A Omega^3 R^3) (Benedict; NACA TN-528 uses a different normalisation, C = F/(rho Omega^2 R^3 s), so convert before comparing). Disk loading T/A. Density correction at fixed rpm: T_std = T x (1.225/rho).
11. **T/W**: T/(m g) with m the weighed module mass.

## 7. Measurement uncertainty budget (GUM style)

Method: standard uncertainties u_i from type A (repeat runs: s/sqrt(n)) and type B (rectangular a/sqrt(3), normal as given); combined u_c^2 = sum (df/dx_i)^2 u_i^2 (+ covariance terms if correlated); expanded U = k u_c with k = 2 (about 95 %). Numbers below are **[PLAN] planning values** from assumed sensor classes; replace with measured calibration residuals.

### 7.1 Force components
Inputs for each of Fz (10 kg cell, FS 98 N) and Fy (5 kg cell, FS 49 N): u_cal (weights + pulley friction), u_nl (nonlinearity + hysteresis, half-width 0.05 % FS, rectangular), u_T (temperature drift), u_zero (zero drift between zeroings), u_xt (crosstalk x other-axis force), u_noise (type A, averaged), u_flex (flexure/preload effects).
Planning result: **u(Fz) = 0.040 N, u(Fy) = 0.030 N**.

### 7.2 Thrust magnitude
T = sqrt(Fy^2 + Fz^2): u_c^2(T) = (Fz/T)^2 u^2(Fz) + (Fy/T)^2 u^2(Fy) + u^2(rep) + u^2(env)
Example: Fz = 10 N, Fy = 3 N, T = 10.44 N; weights 0.917 and 0.083: 0.917 x 0.0016 + 0.083 x 0.0009 = 0.001541 N^2, i.e. 0.039 N. Add run-to-run repeatability u(rep) = 0.05 N [PLAN], enclosure interference u(env) assumed 0 here (quantified separately in step 9). u_c(T) = sqrt(0.039^2 + 0.05^2) = 0.064 N = **0.61 % of T**; U(k=2) = 0.127 N (1.2 %), within the 2 % target. Direction: u(phi) = sqrt[(Fz u(Fy))^2 + (Fy u(Fz))^2]/T^2 = sqrt[(10 x 0.03)^2 + (3 x 0.04)^2]/109 = 0.32/109 = 2.9e-3 rad = **0.17 deg**; the crosstalk calibration dominates the achievable angle accuracy (target <= 1 deg).

### 7.3 Power
- Electrical: P_e = V I; (u/P)^2 = (u_V/V)^2 + (u_I/I)^2 + (u_sync)^2. With u_V = 0.2 %, u_I = 0.5 % (INA226 plus shunt, **accuracy UNVERIFIED**; calibrate vs multimeter), u_sync = 0.2 %: u(P_e)/P_e = 0.57 %.
- Shaft: P_sh = Q Omega = F_t L Omega: (u/P)^2 = (u_Ft/F_t)^2 + (u_L/L)^2 + (u_fric/Q)^2 + (u_Omega/Omega)^2. With F_t about 10 N, u(F_t) = 0.03 N (0.3 %), L = 0.12 m +/-0.2 mm (0.17 %), cradle friction/hysteresis 0.5 %, Omega 0.1 %: u(P_sh)/P_sh = 0.62 %.
- Aerodynamic: P_aero = P_sh - P_tare with P_tare about 10-15 % of P_sh and 5 % relative uncertainty: the tare term is about (0.12/0.88) x 5 % = 0.7 %, so u(P_aero)/P_aero = sqrt(0.62^2 + 0.7^2) = 0.93 %, taken as 0.9 % [PLAN].

### 7.4 Power loading and FM
- PL = T/P: (u_PL/PL)^2 = (u_T/T)^2 + (u_P/P)^2 - 2 r (u_T/T)(u_P/P) (r is the T-P correlation; set r = 0 for a conservative bound). With u_T/T = 0.61 % and u(P_aero)/P_aero = 0.9 %: **u_PL/PL = 1.09 %** (U about 2.2 %).
- FM = T^(3/2)/(sqrt(2 rho A) P): (u_FM/FM)^2 = (1.5 u_T/T)^2 + (0.5 u_rho/rho)^2 + (0.5 u_A/A)^2 + (u_P/P)^2. u_A/A: u(R) 0.5 mm of 115 mm (0.43 %), u(b) 1 mm of 250 mm (0.4 %) -> 0.59 %; u_rho/rho = 0.5 %. Result: sqrt(0.837 + 0.0625 + 0.087 + 0.81) = **1.34 %** (U about 2.7 %). Note that the 1.5 exponent on thrust uncertainty dominates and that the area definition is a definition choice, not an uncertainty.
- Not in the budget (must be stated as systematic caveats): recirculation and wall effects of the enclosure, ground effect, stage motion, unsteady sampling bias from aliasing, and any bias from the tare model.

## 8. Table of all measurements required

| # | Quantity | Sensor | Range | Resolution | Sample rate | Accuracy target (k=2) |
|---|---|---|---|---|---|---|
| 1 | Vertical force Fz | 10 kg beam load cell + ADS1256 (primary), HX711 (check) | +/-98 N | 0.005 N | >= 1 kHz (ADC), averaged | 0.1 N or 1 % of reading |
| 2 | Lateral force Fy | 5 kg beam load cell + ADS1256 | +/-49 N | 0.005 N | >= 1 kHz | 0.07 N |
| 3 | Reaction torque Q | 5 kg beam load cell on 0.12-0.15 m arm | 0-3 N-m (design 0.5-1.6 N-m [CALC]) | 0.001 N-m | >= 1 kHz | 1 % of reading |
| 4 | Axial force Fx (monitor) | Optional 3rd cell, or single-axis strain link | +/-20 N | 0.02 N | 100 Hz | 0.3 N (monitor) |
| 5 | Rotor speed / azimuth index | A3144 hall + magnet (1/rev), cross-check ESC telemetry | 0-4000 rpm | 1 rpm (timer capture) | event-driven | 0.2 % |
| 6 | DC bus voltage | INA226 | 0-30 V | 10 mV | 1 kHz (internal averaging UNVERIFIED) | 0.3 % |
| 7 | DC current | INA226 + shunt (or hall ACS-type, UNVERIFIED) | 0-25 A | 10 mA | 1 kHz | 1 % |
| 8 | Servo (eccentric) phase angle | Servo feedback or encoder (to be selected) | 0-360 deg | 0.2 deg | 100 Hz | +/-1 deg |
| 9 | Pitch angle vs azimuth (static) | Digital angle gauge / protractor | +/-60 deg | 0.1 deg | static, every 30 deg | +/-0.5 deg |
| 10 | Stage vibration | ADXL345 on stage | +/-16 g (UNVERIFIED part limits) | 4 mg | >= 1 kHz | trend only |
| 11 | Base vibration | ADXL345 or MPU6050 on base | as above | as above | >= 1 kHz | trend only |
| 12 | Ambient pressure | BMP280-class | 900-1100 hPa | 0.1 hPa | 1 Hz | 1 hPa |
| 13 | Ambient temperature, humidity | Digital T/RH sensor | 10-45 degC, 0-100 % | 0.1 K, 1 % | 1 Hz | 0.5 K, 3 % |
| 14 | Motor / ESC temperature | Thermocouple or IR | 20-120 degC | 0.5 K | 1 Hz | 2 K |
| 15 | Module mass | 0.1 g scale | 0-1 kg | 0.1 g | static | 0.3 g |
| 16 | Geometry (R, b, c) | Vernier/calliper | mm | 0.05 mm | static | 0.5 mm |
| 17 | Calibration masses | Class M1 set or verified | 0.1-2 kg | - | static | 0.1 g |
| 18 | Time sync | Common Teensy clock timestamps | - | 1 us | - | - |
| 19 | Optional: flow visualisation / wake survey | Smoke + camera; hot-wire/PIV only via IITB | - | - | - | qualitative |

## 9. CFD-versus-experiment comparison protocol

1. **Same-condition inputs**: use measured rho, rpm (Omega), real pitch-vs-azimuth law (from step 0, not the ideal sine), end-plate configuration, span and radius, tip gap, and eccentric phase. Run CFD at the measured values, not the nominal ones.
2. **Quantities compared** (always with the same area definition, A = 2Rb): CT, CP, FM, thrust direction phi (CFD gives tilt from lateral blade loads), and for the phase sweep, T(phi_c) and phi0(rpm).
3. **Tare consistency**: CFD blade-only aerodynamic power is compared to P_aero (shaft minus mechanical tare; keep the blade-windage portion consistent: step 2 versus a CFD zero-pitch run).
4. **Uncertainty in the comparison**: E = S - D (simulation minus data); validation uncertainty (ASME V&V 20 style, from memory, UNVERIFIED reference) u_val^2 = u_num^2 + u_input^2 + u_D^2, with u_num from grid convergence (GCI, three grids) and timestep study, u_input from propagating measured rho, rpm, pitch-law uncertainty, u_D from sec. 7. A model is "validated at the level of u_val" if |E| <= k u_val.
5. **Expectation management**: BEMT within 10-15 % of measurements in UMD tests [FT 0101]; the single-streamtube model 5-7 % in throughflow versus PIV [FT 0309]; 2-D URANS is useful for ranking sections, not absolute loads [FT 0308/0309] (3-D with end plates needed for absolute thrust). Therefore planning acceptance: ranking of amplitude and phase trends correct; |CT error| <= 15 % for 3-D URANS, to be tightened after first data [PLAN].
6. **Limits of the rig**: the soft stage gives mean forces only; per-revolution force histories (which the Southampton force-sensor work sampled at 1000 Hz with inertial loads subtracted [FT 0308]) are not compared. Optional later add-on: a stiff, low-mass force-sensor (e.g. ATI-class, sec. 10) for a short-duration low-rpm test, or strain-gauged pitch links.
7. **Data package** for each case (CSV/HDF5): raw channels, calibration file, conditions, derived quantities, uncertainties, run log, photos; naming convention `YYYYMMDD_rpm_ampl_phase_runN`. Plots: CT vs Omega, PL vs T, FM vs T, vector (Fy,Fz) polar plot vs phase.

## 10. Hardware survey and pricing (access date 2026-11-07)

Prices are Indian retail list prices seen in search snippets (incl. GST where stated); dates of the underlying pages are often unknown, so confirm before buying. UNVERIFIED = no primary datasheet or current page confirmed.

### 10.1 Force / torque options
| Option | What it measures | Verified facts | Price | Verdict |
|---|---|---|---|---|
| **Two orthogonal beam load cells + 3rd for torque arm (recommended baseline)** | Fz, Fy, Q | 10 kg beam cell with HX711 board: Robocraze Rs 140 (sale, Rs 199 list) https://robocraze.com/products/10kg-load-cell-hx711 ; The Engineer Store Rs 276 https://www.theengineerstore.in/products/10kg-load-cell-with-hx711-weight-sensor . Accuracy class/creep/temperature coefficient of these cells UNVERIFIED (hobby-grade) | Rs 140-300 each | Cheap, calibratable in-situ; buy 4-5 for spares and to pick the best by calibration |
| Tyto Robotics (RCbenchmark) Series 1580/1585 | Single-axis thrust + torque (no lateral channel apparent) | 1580 listing: +/-5 kgf thrust, +/-2 N-m torque, 0.5 % tolerance, 50 V, 55 A, readings up to 80 Hz https://www.tytorobotics.com/pages/series-1580-thrust-stand-dynamometer ; datasheet https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf ; 1585 bundle includes optical RPM probe, temperature probes, 200 g cal weight https://tytorobotics.com/products/thrust-stand-series-1580 | **No price found** (quote only); UNVERIFIED | Convenient for torque/power cross-check, but axial force only and 80 Hz limit: cannot give the 2-D vector. Series 1780 discontinued (Flight Stand 50/150 successors) https://www.tytorobotics.com/pages/series-1780 |
| ATI Mini40 (80 N / 4 N-m listed), Nano17 (about +/-50 N X/Y, +/-70 N Z listed) | Full 6-axis F/T | Mini40 resolution X/Y 0.02 N, Z 0.04 N, torque 0.0005 N-m; Nano17 resolution 0.0125 N https://ati.novanta.com/product/mini40-force-torque-sensor/ and https://ati.novanta.com/product/nano17-force-torque-sensor/ (read from search snippet; exact calibration ranges to confirm with ATI) | **No price found**; quote only; very likely beyond student budget, UNVERIFIED | Ideal measurement (all components + per-revolution content on a stiff mount) but needs a high-f_n rig and a Rs-lakh-class budget; request IITB lab loan |
| NI USB DAQ (USB-6210 etc.) | Multichannel analog DAQ | US$385-450 on resellers, EUR 579 in a forum post; no Indian price found | UNVERIFIED | Only if IITB lends one |

### 10.2 ADC and DAQ
| Part | Facts | Price (India) |
|---|---|---|
| HX711 | 24-bit, selectable nominal 10 or 80 SPS via RATE pin (datasheet copy: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/HX711.pdf ); most cheap breakouts tie RATE to GND so run at 10 SPS (community report) | about Rs 100 (Robocraze HX711 page https://robocraze.com/hx711, price possibly stale) |
| ADS1256 module | 24-bit, 8-ch, SPI; a vendor listing says up to 30 kSPS (Cart2India listing "high-speed 30ksps", https://cart2india.com/sensor-blocks/24-bit-8-channel-data-acquisition-module-with-ads1256-chip-wide-usage-in-rd-factory-lab-low-noise-high-speed-30ksps-output-spi-interface/00000000004392572659); TI datasheet not read in this session: UNVERIFIED | about Rs 1,699 incl. GST (DNA Tech https://www.dnatechindia.com/ads-1256-24-bit-adc-module-buy-india.html, validity date April 2026); Rs 1,400-4,500 range across sellers |
| NAU7802 | A hobby-library source suggests 10/20/40/80/320 SPS options; UNVERIFIED | no Indian price found |
| Teensy 4.1 (DAQ host: 600 MHz, enough for 1 kHz multi-channel logging) | Controller choice, performance UNVERIFIED against datasheet in this session | Rs 3,963 incl. GST (DNA Tech https://www.dnatechindia.com/teensy-4-1-development-board-india.html); Rs 3,079-3,300 elsewhere (sold out at times) |
| ESP32/Arduino | Possible, but ADC choice drives the sample rate; ESP32 or Uno not recommended for >= 1 kHz 24-bit SPI plus logging | not priced |

### 10.3 Other sensors
| Part | Price | URL |
|---|---|---|
| INA226 module (power monitor, I2C, up to 36 V, shunt-based; accuracy UNVERIFIED) | Rs 250 (Vishaworld); Rs 899 listed (Probots, out of stock) | https://vishaworld.com/products/cjmcu-226-ina226-current-sensor-module ; https://probots.co.in/ina226-voltage-and-current-monitoring-sensor-module.html |
| ADXL345 accelerometer (ODR and range from memory, UNVERIFIED) | Rs 199 (robu.in) | https://st.robu.in/?p=699522 |
| MPU6050 | Rs 119-162 on other Indian sellers | https://www.robocraze.com/motion-processing-unit-mpu-6050 (price not confirmed on page) |
| A3144 hall sensor module (RPM / index) | Rs 27 (robu.in) | https://st.robu.in/product/hall-magnetic-sensor-module |
| TCRT5000 optical | no Indian price found | - |
| Polycarbonate sheet, 6 mm | about Rs 35-45 per sq ft (seller asking prices; many listings are multiwall roofing, not solid) | https://m.indiamart.com/impcat/polycarbonate-sheet.html |
| ESC telemetry (if the ESC reports rpm/current) | depends on the ESC chosen | - |

## 11. Bill of materials: test rig (excludes rotor, motor, ESC, servo)

Costs in Rs; items marked PLAN are allowances, not quotes (UNVERIFIED).

| Item | Qty | Unit (Rs) | Total (Rs) | Basis |
|---|---|---|---|---|
| Beam load cells 5-10 kg (+HX711 board) | 4 | 276 | 1,104 | Engineer Store listing |
| HX711 spare amplifiers | 3 | 100 | 300 | Robocraze |
| ADS1256 24-bit ADC module | 1 | 1,699 | 1,699 | DNA Tech |
| Teensy 4.1 | 1 | 3,963 | 3,963 | DNA Tech |
| INA226 module + shunt | 1 | 250 | 250 | Vishaworld |
| ADXL345 | 2 | 199 | 398 | robu.in |
| MPU6050 | 1 | 162 | 162 | other seller |
| A3144 hall + neodymium magnets | 2 + | 27 / 50 | 154 | robu.in, PLAN |
| Polycarbonate 6 mm guard panels (about 25 sq ft) | 1 lot | 45/sq ft | 1,125 | indiamart ranges |
| Aluminium extrusion frame, fasteners | 1 lot | - | 3,000 | PLAN |
| Spring-steel shim flexures, machined stage plates, links, rod ends | 1 lot | - | 7,500 | PLAN (IITB workshop may reduce) |
| Calibration weights (M1 set) or lab loan | 1 | - | 4,500 | PLAN |
| E-stop, contactor, fuse, guard interlock switch | 1 lot | - | 2,500 | PLAN |
| DC bench supply 24-30 V, >= 20 A with CC limit | 1 | - | 10,000 | PLAN (or borrow) |
| 0.1 g mass scale | 1 | - | 600 | PLAN |
| Pressure/temperature/humidity sensors | 1 lot | - | 600 | PLAN |
| Thermocouple/IR thermometer | 1 | - | 800 | PLAN |
| Shielded cable, connectors, perfboard/enclosure | 1 lot | - | 1,500 | PLAN |
| Miscellaneous (balancing masses, loctite, tools) | 1 lot | - | 1,500 | PLAN |
| **Subtotal** | | | **about 41,655** | |
| Contingency 20 % | | | 8,331 | |
| **Total (rounded)** | | | **about Rs 50,000** | |

Options outside baseline: Tyto 1585 (quote), ATI Mini40/Nano17 (quote), NI DAQ (loan).

## 12. Schedule

Absolute anchors: Stage 2 submission 02 Dec 2026 (25 days from 2026-11-07). Prototype dates depend on IITB support, so later phases are given as weeks from go-ahead (T0).

| When | Activity | Output / gate |
|---|---|---|
| 2026-11-07 to 11-20 | Finalise rig design (CAD of flexure stage, load paths, guard), compute f_n and attenuation with real masses, order low-cost long-lead items | Rig CAD + calculation sheet for Stage 2 |
| to 2026-11-28 | Risk assessment, safety case (blade-off KE 10.7 J, containment), test matrix and uncertainty sheet | Stage 2 test-plan section |
| 2026-12-02 | Stage 2 submission | Gate G0 |
| T0 + 0-2 wk | Procure parts, fabricate stage and frame | Parts on hand |
| T0 + 2-4 wk | Assemble rig with a dummy mass and a bare motor; calibrate (sec. 4); tap test; verify f_n 8-11 Hz; shakedown with blades off | Gate G1: calibration residuals within sec. 7 assumptions |
| T0 + 4-5 wk | Balance rotor; step 0-2 (tares, staged spin-up with overspeed proof) | Gate G2: safe to test aerodynamics |
| T0 + 5-7 wk | Steps 3 and 4: rpm and amplitude sweeps | First T, P, FM; check R1 |
| T0 + 7-8 wk | Steps 5 and 6: phase sweep, vectoring step response; steps 7, 9 | R3 evidence |
| T0 + 8-9 wk | Repeat days, mass/T-W weighing, data reduction | Gate G3: R1-R3 status |
| T0 + 9-12 wk | CFD vs experiment comparison, report, design iteration | Validation report |

## 13. Risks (test-specific)

| Risk | L | C | Mitigation |
|---|---|---|---|
| Rig resonance in forcing band corrupts mean (Parsons: vibration 10x thrust, f_n about 800 rpm [FT 0401]) | M | H | Soft-mount f_n 8-10 Hz, tap test, balance to G2.5-G6.3, filters |
| Blade or link failure at speed | M | H | Guard, staged speeds, overspeed proof, inspection, E-stop |
| Cheap load cells drift or creep | H | M | Zero before/after each run, temperature log, calibrate daily, spare cells |
| Aliasing/low rate HX711 | M | M | ADS1256 primary at >= 1 kHz |
| Enclosure recirculation biases thrust and FM | M | M | Large apertures, wall-distance test (step 9), report as systematic |
| Tare subtraction ambiguity | M | M | Two tares (mechanism only, zero-pitch blades), report both |
| Thermal rise of motor/ESC alters data | M | M | Duty-cycled runs, temperature limits |
| Lack of calibration weights | L | M | Borrow from IITB metrology |
| Prototype not available in time | M | H | Plan is design-only for Stage 2; rig and dummy-rotor shakedown can run independently |

## 14. Open items
1. Decide the "module" mass boundary (battery, ESC) from the official rules before the T/W weighing.
2. Confirm blade mass (15 g assumed) and rotor inertia after the structures design.
3. Select the shaft-torque measurement plane once the drive (direct vs gear/belt) is chosen.
4. Obtain quotes: Tyto Series 1585 / Flight Stand, ATI Mini40, NI USB-6210; or IITB loan.
5. Read the TI ADS1256 and HX711 datasheets and the INA226 datasheet, and replace UNVERIFIED entries.
6. Confirm polycarbonate thickness adequacy with IITB EHS.
