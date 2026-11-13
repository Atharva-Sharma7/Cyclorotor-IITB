# Build and Test Plan for the Prototype Phase (Stage 2 deliverable 11)

Version 2.1 (final), 2026-11-13. Supersedes v2.0. **Refreshed for the final design point.**
- v2.1 (final, 12:30): rated **2480 ± 25 rpm** (`design_margin_study.md` §9.8), CAD v21.1 **rev 6 505.1 g, 83 solids** with the spar root plugs, T/W 2.937 / 2.642 (≈ 3.3 g headroom, `design_point.json` 12:00), FEA FINAL values. New in BT-3: the **spar root-plug bond coupon** and the **crank-pin press-fit coupon** (the crank gate). BT-2 / BT-5b: **weigh-in gate per part** (R44). R43 trim window e_eff 14.0–14.5 mm at 2480 rpm, pre-set 12.42 mm nominal. Loads quoted at 2490 rpm are conservative at 2480 rpm.
- v2.0 uses the final point and build:
  - `design_margin_study.md` §9 revision 4 (revision 6 in v2.1);
  - `design_point.json` (status final);
  - CAD v21.1 rev 6: 505.1 g, 83 solids (slot stop and spar root plugs), real V2812 mount (hubless 16T pulley, 4-standoff riser), drawings Rev v21.1 (`cad_v21_1_report.md`);
  - production CFD (`CFD_results_v18.md`);
  - `BOM_v21_1.csv`.
- New in v2.0:
  - BT-11 becomes the motor continuous / thermal gate at the final current, with BT-11b, the belt side-load check on the motor bearings (R42);
  - the hubless threaded 16T motor pulley (the V2812 shaft is only 14 mm, R41);
  - a firmware limit check (governor 2480 ± 25 rpm, ESC current limit 31.41 A);
  - the spider boss coupon.
- v1.3 used CAD v19 at 2290 rpm. v1.1–v1.2 reconciled drivetrain, kinematics, BOM and the R39 runaway.

Scope:
- Build and test one CycloProp module after the finale (16–18 Dec 2026). The build standard is **CAD v21.1** (`cad/cyclorotor_v21_1.*`; drawings `cad/drawings/CycloDrone-M2_RevV21.1/`, 9 sheets):
  - **rated 2480 rpm** (governor set-point ceiling, ± 25 rpm band), e_eff 14 mm, static slot pre-set 12.42 mm;
  - thrust **14.55 N central, 13.09 N at the low edge** of the production CFD band; shaft power **343 W** (268–426 W);
  - mass **505.1 g** (geometric 476.6 + purchased 28.5, rotating 216.4 g) → **T/W 2.937 central / 2.642 low edge** (`design_point.json`);
  - shaft and bearings: 20 × 17.5 CFRP shaft on SKF 61804-2RS1 at span 70;
  - drive: T-Motor V2812 KV925 + BLITZ E55 on 6S, Gates 2MGT **12 mm** 130T belt, 16T/88T = 5.5 : 1 (motor 13 695 rpm);
  - vectoring: **Pololu #5200** 380 : 1 gearmotor + encoder (2.1× on the max-efficiency torque) with a DRV8838 driver, through 68T/15T to the turntable, with a hall index on the turntable;
  - Ø4 eccentric pin in an Al insert; MR84ZZ eccentric-end rod bearings; 1.5 mm rods; 4.5 × 2.5 struts.
- Up to 5 winners receive prototype-development support (`challenge_requirements.md`).
- The plan is written in **weeks from T0**, the start of prototype support. For dates it assumes **T0 = Mon 4 Jan 2027** [PLAN]; if T0 moves, the schedule shifts with it.

This plan condenses and updates `experimental_testing_plan.md` (v0.1, 2026-11-07). That document keeps the full rig derivation, calibration steps, uncertainty budget (GUM), hardware survey and data-reduction formulas; they are cited here, not repeated. Risk IDs refer to `risk_register.md` (v2.0).

## 1. Objectives and acceptance criteria

All criteria use measured values on the module as built (the complete module per the official note: blades, frame, pitch mechanism, motor, actuator, mounts; ESC included as in our mass ledger). The predictions are those of the Stage 2 analyses.

| # | Requirement / question | Prediction (source) | Acceptance criterion | Test |
|---|---|---|---|---|
| A1 | **Thrust ≥ 10 N** (official) | **14.55 N at 2480 rpm**, band 13.09–16.10 N (production CFD 3D band at 2284 rpm × (2480/2284)²) [CFD, CALC]. 10 N is predicted at 1953–2166 rpm. Thrust is measured, not scaled, because e_eff rises with load (R39) | **Hard:** resultant T = √(Fy² + Fz²) ≥ 10 N at ≤ 2480 rpm, U(k=2) ≤ 2 %. **Target:** ≥ 12.5 N at 2480 rpm | BT-7 |
| A2 | **T/W > 2.5** (official) | **2.937 central / 2.642 low edge at 505.1 g** (CAD v21.1; holds across ±25 % compliance only with the slot trim, R43) | **Hard:** T_meas / (m_meas · g) > 2.5 at the same operating point (≥ 12.38 N at 505.1 g). Mass goal ≤ 505.1 g; the low-edge floor (2.625) holds up to 508.4 g | BT-5, BT-7 |
| A3 | **Thrust vectoring demonstrated** (official) | φ_T = ε + φ₀ with \|T\| constant (exact by symmetry, `kinematics_vectoring_report.md`). φ₀ is +0.5° in the B0 CFD and +21.8° in LOM-1; the production CFD direction is 9° from the design axis. It is unknown until measured (R38). Turntable peak torque 0.164 N·m; actuator margin 7.7× | φ₀ measured with U ≤ 1° and stored as trim. Fit slope dφ/dφ_c = 1.00 ± 0.05 over 360°; fit residual ≤ 5°; \|T\| variation over phase ≤ 10 %; 90° step reaches 90 % in ≤ 1.0 s [PLAN]; phase hold ±2° under load; homing to the hall index repeatable within 0.5° | BT-8 |
| A4 | Aero model validation | C_T, C_P from the production CFD-3D band and LOM-1; shaft power **343 W** at 2480 rpm (band 268–426 W) | \|T_meas − T_CFD3D,central\| ≤ 15 % at 2480 rpm; shaft power inside 268–426 W; C_T constant within ±5 % over 2100–2480 rpm, or the e_eff rise explains the trend | BT-7, BT-10 |
| A5 | Pitch schedule | +45.70° / −27.13° at the loaded e_eff = 14; **+39.87° / −23.37° at the 12.4 mm static pre-set** (`cad_v21_1_report.md` §3); bias moves by 2.7° per mm of rod length | Static pitch vs azimuth within ±1° at every 30° step, blades within ±0.5° of each other (rods adjusted, R37); blade CG on the pitch axis ±0.5 mm (R36) | BT-5 |
| A6 | Structural dynamics | 20 × 17.5 / span 70 window: **worst margin 10.2 %** over 2455–2505 rpm (2P vs forward whirl 92.5 Hz at 7.5 N/µm); 4P vs frame 188.3 Hz 12.3 %; 1P > 100 % (`window_v21.json`). Campbell re-run on the as-built v21.1 pending | Tap-test modes within ±10 % of FEA; no resonance peak in 2300–2505 rpm; balance ≤ G6.3 (target G2.5); **governor holds 2480 ± 25 rpm** | BT-4, BT-5, BT-6 |
| A7 | Structural integrity | At 2490 rpm [CALC from FEA; conservative for the 2480 rpm rated point]: shaft FOS 3.06 / 4.90 at peak, 3.72 at the 60 N design load; 61804 L10 10 050 h, s0 5.01; spider bosses worst case FOS 3.3 (lower) and ≥ 2.6 (upper) vs 150 MPa; spar 2.28; crank arm ≥ 4.2, bonded pin-exit edge 1.63 (singular; the crank-pin coupon is the gate); spar with root plug 2.28 vs 150 / 4.55 vs 300, fatigue 5.05; fold 2980 rpm at +25 % compliance | **Overspeed proof at 1.1 × rated (2740 rpm, 60 s) at e = 0 (pitch locked)** with no damage: tap-test map unchanged, pitch slop ≤ 0.5°, no dimensional change > 0.1 mm at pin/insert; shaft run-out unchanged (±0.02 mm); main bearings ≤ 60 °C. The proof speed is confirmed against the as-built Campbell before the run | BT-6 |
| A8 | Endurance and motor thermal | **25.51 A central = 62 % of the only published rating (41.4 A for 10 s); 31.41 A at the high-power edge (75.9 %)**; copper loss ≈ 40 / 61 W [HYP Ri]; the still-air estimate is 85–135 °C steady (`component_selection.md`), which straddles the 100 °C limit | **BT-11 and BT-11b pass first.** Then 30 min cumulative at rated (6 × 5 min) + 20 start–stop cycles: thrust drift ≤ 3 %, motor case ≤ 80 °C (winding ≤ 100 °C from the Ri rise), ESC ≤ 80 °C, belt tension loss ≤ 10 %, no delamination | BT-11, BT-11b, BT-9 |

## 2. Test-rig design summary

![Rig schematic](figures/testplan/test_rig_schematic.png)

*Figure 1. Force path and instrumentation.*

The full derivation is in `experimental_testing_plan.md` §2. The main points:

- **What is measured.** The thrust of a cyclorotor is a 2D vector normal to the rotor axis, so the rig measures **Fz (vertical) and Fy (lateral)** with two beam load cells (10 kg and 5 kg). They act through links with rod ends, so the cells see axial load only. A single-axis propeller stand is unsuitable.
- **Mounting.** The module is bolted **at both side plates** (interface requirement R8) to a two-axis parallel-leaf flexure stage. The stage leaves Y and Z free and blocks X and all rotations.
- **Soft mounting.** The stage is tuned to **f_n = 8–11 Hz**, below 1P = 41.3 Hz at 2480 rpm.
  - Moving mass m_s ≈ 1.5–2.5 kg [PLAN] gives k = m_s(2πf_n)² ≈ 5.9–9.9 kN/m.
  - Transmissibility at 1P is ≈ 0.04–0.08, and at 4P = 166 Hz it is ≈ 0.002–0.004 [CALC].
  - The mean force passes at gain 1.
  - The rig therefore gives **mean** forces only; azimuth-resolved forces are out of scope.
- **Torque.** The stage is a cradle on a bearing coaxial with the rotor axis, with a third cell on a 0.12–0.15 m arm (rotor torque 1.32–1.64 N·m at 2480 rpm). Because motor, belt and rotor all sit on the module, the cradle measures the **air-reaction torque**. Q·Ω is then the power delivered to the air, including windage of every rotating part.
  - Shaft power at the rotor comes from electrical power × the motor/ESC efficiency map measured on the BT-11 bench.
  - Belt and bearing losses are found by difference with the blades-off tares, as in the earlier plan (Step 1 / Step 2).
- **Speed, belt slip and phase.**
  - A hall 1/rev on the rotor gives speed and the azimuth index.
  - ESC eRPM telemetry gives the motor speed. Rotor rpm = eRPM / (7 × 5.5) [pole pairs HYP], which checks belt slip (R13).
  - The **hall index on the turntable** is the absolute reference: the Pololu encoder is relative, so the actuator homes to the index at power-up. The encoder gives the vectoring phase and backlash (R14). A current sensor on the actuator supply gives the turntable torque (R3: keep this measurement).
- **DAQ.** Teensy 4.1 + ADS1256 at ≥ 1 kHz, with means taken over an integer number of revolutions (≥ 100 rev) synchronised to the hall. HX711 boards serve only as a low-rate cross-check.
  - Also logged: INA226 bus V/I; ESC telemetry; 2 × ADXL345 (stage and base); T, p and RH for air density; thermocouples on the motor, ESC, both main bearings and the belt. A dial gauge measures shaft run-out before and after each block (R35).
- **Watchdog.** It trips the throttle on rpm > 2515 (or the current envelope step), hall loss, vibration RMS > threshold, |F| > 80 % of cell capacity, or a lost heartbeat. It works in addition to the hard-wired E-stop (§5) and to the firmware limits in the ESC and governor (R40).
- **Calibration and uncertainty.** In-situ dead-weight calibration, a 3 × 3 crosstalk matrix, torque-arm calibration and a tap test (`experimental_testing_plan.md` §4). The planned uncertainty is U(T) ≈ 1.2 %, U(φ) ≈ 0.3° and U(FM) ≈ 2.7 % (k = 2, §7 of that document).
- **Cost.** Rig hardware ≈ Rs 50,000 including 20 % contingency (`experimental_testing_plan.md` §11). The budget in §6 adds the new items.

## 3. Phased build and test sequence

![Gantt](figures/testplan/build_test_gantt.png)

*Figure 2. Schedule: 17 weeks from T0 with 7 gates. Script: `figures/risk/make_risk_testplan_figs.py`.*

| Phase (weeks from T0) | Test ID | Content | Instrumentation | Exit criterion / gate | Risks retired |
|---|---|---|---|---|---|
| **P0** (−2 → 0) | BT-1 | Release the **Rev v21.1 drawings** (9 sheets): <br>• 20 × 17.5 shaft, SKF 61804-2RS1 at span 70, cartridge OD 35 / L 77 (R35) <br>• eccentric slot 10–16 mm, pre-set 12.42 mm nominal, stop range 12.0–12.9 (R39), **adjustable M3 set-screw stop with jam nut** (R43) <br>• 16T/88T 12 mm belt drive, motor riser on 4 Al M3 standoffs (32.8 mm), hubless threaded 16T pulley (R41), V2812 + E55 <br>• Pololu #5200 (380 : 1) + DRV8838 + 68T/15T gear, hall index (R14) <br>• Ø4 pin in the Al turntable insert, MR84ZZ (R10) <br>• greased iglidur J pivots (R16); adjustable rod ends (R37); blade balance mass (R36) <br>**Write the firmware limit specification** (R40): governor ceiling 2480 rpm with a ± 25 rpm band, ESC current limit 31.41 A, encoder PID and homing. <br>Place long-lead orders: Pololu #5200 + DRV8838, V2812, BLITZ E55, Gates 12 mm 130T belt and 16T / 88T pulleys, 61804 / 6800 bearings, MR84ZZ, CFRP tube 20 × 17.5, spar 8 × 6.4, core, fabric | — | Orders placed; Rev v21.1 drawings released; firmware limit spec issued | R24, R27, R28, R40 |
| **P1** (0 → 4) | BT-2 | Goods-in inspection: weigh every purchased and made part (0.1 g) against its row in the rev 6 CAD CSV (**weigh-in gate per part, R44:** a part over its row stops the build until the running total is shown to stay under 508.4 g; fallback order: the M2 lever, then rpm within the vibration window); check bearings and dowels dimensionally; obtain supplier datasheets; **measure the V2812 shaft** (drawing: 14 mm out of the bell, M5 × 9 + Ø5 × 5) and check the hubless 16T pulley fit (14.1 mm, M5 thread, seats on the shoulder) (R41); weigh the 12 mm belt (4.3 g [HYP]) | Scale, callipers | Mass ledger updated; module projected ≤ 505.1 g (hard 513 g, otherwise apply the R1 reserve) | R1, R21, R29, R41 |
| **P2** (0 → 5) | BT-4 | Build the rig and safety cell with a **dummy mass** and a bare motor. Calibrate (dead-weight, crosstalk, torque). Tap test of the stage. **Guard witness-panel proof:** a 26 g CFRP spar fragment at ≥ 26 J (2 × 12.9 J at 2740 rpm) by drop or air-gun fixture. Trip-test every watchdog and E-stop channel. **Firmware limit check (R40):** governor holds 2480 ± 25 rpm on the bench (step response and band logged); ESC current limit trips at 31.41 A (on the BT-11 bench load); DAQ overspeed trip at 2515 rpm. Proof-load links at 2 × 17 N (above the 16.2 N high-edge thrust) | Full DAQ | **Gate TR:** f_n 8–11 Hz; calibration residual ≤ 0.5 % FS; angle error ≤ 1°; guard not perforated; all trips pass; governor band ≤ ± 25 rpm; current limit verified | R12, R26, R31, R32, R34, R40 |
| **P3** (2 → 6) | BT-3 | **Coupons and components:** <br>• lap shear (bonds) <br>• M3 insert pull-out <br>• sandwich 4-point bend <br>• **spider boss coupon:** 0.5/6/0.5 sandwich with the bonded iglidur bushing, pin load on the hole: lower boss with its 0.5 mm doubler, upper boss without; bonded and unbonded (worst-case) variants. Load ≥ 2 × the 2490 rpm boss load (≥ 266 N lower, ≥ 168 N upper) [CALC] <br>• spar–bushing pull ≥ 3 × 236 N = 708 N <br>• **spar root-plug bond coupon (rev 6):** Ø6.35 h9 / 4.0 × 20 mm pultruded CFRP plug bonded with DP490 / EA 9466 in an 8 × 6.4 spar offcut, flush with the blade-root face (z 4–24 as in CAD); 10⁶ cycles of root bending to 1.5 × the FEA FINAL root stress with the plug (44.7 → 67 MPa [CALC]), then tap test and section <br>• **crank-pin press-fit coupon (rev 6, the crank gate):** 7075 crank 10 × 4.5 with the Ø4 H7 bore, hardened Ø4 m6/p6 dowel pressed with Loctite 648, 0.5 × 45° bore-exit chamfer; **10⁶ cycles at ±35 N** at the pin tip (`FEA_template_tables.md`: the bonded pin-exit edge 1.63 is a singular FE value, so the coupon decides) <br>• eccentric pin Ø4 / Al insert fatigue (10⁶ cycles at 1.5 × the 2490 rpm peak pin load ≈ 89 N [CALC, scaled]) <br>• pivot-bushing wear rig, **greased iglidur J** (±36° at 41.5 Hz, ≈ 98 N per bushing [CALC, scaled], 5 h) <br>• **actuator bench:** Pololu #5200 through 68T/15T holds 2 × 0.164 N·m at the turntable; backlash at the turntable; hall-index homing repeatability | Load frame (lab), encoder | Bonds, inserts and pull meet FEA allowables with SF ≥ 1.5; boss coupons carry ≥ 2 × load without failure and with stiffness within ±15 % of the sub-model; bushing wear ≤ 0.05 mm; backlash ≤ 1°; homing repeatability ≤ 0.5°; **spar-plug bond:** no disbond or slip after 10⁶ cycles; **crank pin:** no crack at the pin-exit edge (dye penetrant) and no pin movement after 10⁶ cycles at ±35 N | R3, R10, R14, R15, R16, R21 |
| **P3** (2 → 4) | **BT-11** | **Motor continuous / thermal bench (R2)**, the gate before any flight-length run. Motor in still air on a side-plate replica with the riser, driving a brake or calibrated load through the 16T/88T 12 mm belt: <br>• **25.5 A (0.255 N·m at the motor, 13 695 rpm) held to thermal steady state** (dT/dt < 1 K/min, ≥ 15 min) <br>• **31.7 A (0.316 N·m) for 60 s** from hot <br>• Ri measured cold and hot (winding temperature from resistance rise) <br>• ESC current limit trip at 31.41 A (shared with BT-4) <br>• gives the motor/ESC efficiency map used to derive shaft power | Dyno load, INA226, ESC telemetry, thermocouples, milliohm meter | Case ≤ 80 °C and winding ≤ 100 °C at steady state; no ESC thermal throttling; the measured continuous current replaces the 60 % proxy. If it fails: cooling shroud fed from the rotor wake (count the mass), the back-up XING2 3110 KV900, or a lower rated speed (≈ −0.8 % T/W per 10 rpm) | R2, R23 |
| **P3** (3 → 5) | **BT-11b** | **Motor bearing side-load check (R42)**, on the BT-11 bench with the hubless pulley and the real 12 mm belt: <br>• belt tension set by the Gates method and measured (span deflection); side load on the motor bearings ≈ 77 N at the high-power edge (Te 60 N + Te/8 slack side) plus preload, ≈ 7.5 mm from the bell <br>• motor at 13 695 rpm, central torque, **2 h cumulative** (4 × the 30 min BT-9 endurance), with 60 s blocks at the high-edge torque <br>• bell / bearing temperature, vibration and noise trend; radial play at the pulley measured before, at 1 h and after <br>• pulley witness mark checked (thread stays tight, R41) | Dyno load, belt tension gauge, dial gauge 0.01 mm, accelerometer, thermocouple on the bearing housing | Radial play change ≤ 0.02 mm; no temperature or vibration trend after the first 10 min; pulley not moved. If it fails: outboard support bearing above the pulley, or the extender layout with a stiffer motor (re-check mass) | R13, R41, R42 |
| **P4** (3 → 7) | BT-5a | Fabricate blades (foam core, 2-ply CFRP skin, spar 8 × 6.4), sandwich spiders (0.5/6/0.5, lower bosses with the 0.5 mm doubler) and side plates (upper 0.3/14/0.3). Make 6 blades (4 + 2 spares). **Balance each blade to CG on the pitch axis ±0.5 mm** (R36), then match the set ±0.2 g | Scale, knife-edge CG jig | Blade set balanced and matched; balance mass recorded in the ledger | R15, R20, R36 |
| **P5** (5 → 8) | BT-5b | Assemble frame, cage (61804 centres 70 mm), linkage and belt drive; load the firmware limits and record them in the build log. **Static checks:** <br>• set each rod length by its rod end until the blade's pitch matches the schedule (2.7°/mm, R37) <br>• pitch vs azimuth every 30° at e = 14 and at the 12.4 mm pre-set (angle gauge) <br>• shaft run-out baseline <br>• module mass against the ledger (weigh-in gate, R44) <br>• two-plane balance <br>• coin-tap NDI baseline map <br>• frame and cage tap test <br>• belt tension recorded <br>• **slot trim, static part (R43):** pull the eccentric pin carrier along the eccentric with **37.1 N** (pin resultant at 2480 rpm) (spring balance or hanging weight over a pulley), read the hub shift with a dial gauge (0.01 mm) → c_meas = shift / 37.1 N; set **e_set = 14.0 − c_meas × 37.1 N** against the adjustable stop with a gauge block (±0.05 mm; 12.81 / 12.41 / 12.01 mm at −25 % / nominal / +25 % compliance) | Angle gauge, scale, accelerometer, dial gauge 0.01 mm, 37.1 N spring balance or weight, gauge blocks | **Gate B:** pitch within ±1° of +45.70 / −27.13° (e 14) and +39.87 / −23.37° (pre-set), blades within ±0.5°; mass ≤ 505.1 g goal, ≤ 508.4 g hard; balance ≤ G6.3; modes within ±10 % of FEA; firmware limits loaded; c_meas and e_set recorded (e_set 12.0–12.9 mm, 12.42 nominal) | R1, R7, R8, R20, R22, R37, R40, R43, R44 |
| **P6** (8 → 10) | BT-6 | **Spin test inside the guard,** remote. Order: <br>1. blades off <br>2. dummy masses equal to blade + spar <br>3. blades at e = 0 (no pitch) <br>4. blades with pitch <br>Steps of 250 rpm up to 2000 rpm, then 100 rpm steps to 2400, then 2450 and 2480, with a 30 s hold and a vibration check at each step. **With pitch (step 4), start with the slot at the e_set from BT-5b (12.42 mm nominal). At every step, measure the effective eccentricity / pitch (strobe or crank-pin encoder) and the turntable reaction. At 2480 rpm strobe the top pitch (+45.7° ↔ 14.0 mm, ≈ 3.9° per mm) and trim the stop by Δe = (45.7° − θ_top) / 3.9° per mm (1/8 turn = 0.06 mm) (R43), and extrapolate e_eff(rpm) to locate the runaway fold (predicted 3346 rpm, 2980 at +25 % compliance) without approaching it (R39).** The governor ceiling stays at 2480 rpm. **Ramp quickly through the crossings below 2300 rpm** (outside the ≥ 10 % window). Run-up waterfall (order tracking). **Overspeed proof at 1.1 × rated (2740 rpm) for 60 s with the eccentric at e = 0** (pitch locked: no pin resultant, so no runaway), only after the as-built Campbell confirms the crossings above 2505 rpm; ramp through them without dwell. Tap-test map, shaft run-out and main-bearing temperature after each block | Full DAQ, dial gauge, strobe or crank-pin encoder, high-speed camera (optional) | **Gate S:** e_eff(rpm) measured and the slot trimmed to **e_eff 14.0–14.5 mm** at 2480 rpm (top pitch +45.7…+47.7°, target 14.0–14.1 mm); fold ≥ 1.1 × rated by extrapolation; no resonance peak in 2300–2505 rpm; governor band ≤ ± 25 rpm in the log; vibration RMS below the threshold set in BT-4; tap map and run-out unchanged; main bearings ≤ 60 °C; pitch slop ≤ 0.5° | R6, R7, R9, R12, R19, R35, R39, R40, R43 |
| **P7** (10 → 12) | BT-7 | **Static thrust stand:** <br>• Tares: mechanism only, then zero-pitch blades <br>• rpm sweep 1800 → 2400 in 100 rpm steps, then 2450 and 2480, up and down <br>• e_eff 14 only (e_eff 15 is not used: +0.6–1.0 % thrust for +29 % power) <br>• Every point: 5 s settle, 10 s record, ≥ 3 repeats on different days <br>• Measured: belt slip ratio (eRPM vs rotor hall), **φ₀ at ε = 0 for 1800 / 2100 / 2480 rpm** (decides between the CFD and LOM values) | Full DAQ | **Gate A:** A1, A2 and A4 met; φ₀ measured; k_T and k_P calibrated against the CFD 2D values | R4, R11, R13, R17, R18, R38 |
| **P8** (12 → 13.5) | BT-8 | **Vectoring:** <br>• phase sweep 0–360° in 15° steps (24 points), forward and reverse, at 2100 and 2480 rpm <br>• 90° and 180° steps at 2480 rpm with 1 kHz logging (the stage response limits bandwidth; report the step time as a lower bound) <br>• phase hold for 60 s at each quadrant <br>• backlash under load (Pololu encoder vs hall index) <br>• **turntable torque from the actuator current**, compared with the 0.164 N·m peak prediction (unsteady aero moments are not modelled, R3) | Full DAQ + actuator encoder and current + hall index | A3 met; trim table φ₀(rpm) stored (replaces `ccx:ecc-for-thrust` −0.7°) | R3, R14, R18, R38 |
| **P9** (13.5 → 15) | BT-9 | **Endurance and thermal:** <br>• 6 × 5 min at rated thrust (30 min cumulative) <br>• 20 start–stop cycles <br>• temperatures logged throughout <br>• post-run: tap map, pitch slop, belt tension, pin/insert play, bushing wear, main-bearing play and shaft run-out | Full DAQ, thermocouples, dial gauge | **Gate E:** A8 met | R2, R10, R13, R15, R16, R23, R35 |
| **P10** (14 → 17) | BT-10 | Repeat days (subset of BT-7 and BT-8); wall-effect check (guard panel at 1.5 D vs 3 D); data reduction; CFD/LOM comparison at the measured conditions (`experimental_testing_plan.md` §9); update the design from the v21.1 build standard and close the risk register | — | **Gate F:** validation report; risk register re-scored with test evidence | R4, R17 |

Each gate is a go/no-go review by the test lead, structures lead and safety officer. A failed gate loops back to the phase it names and does not move the next phase earlier.

**Contingency paths:**

| If at Gate A … | Then | Effect |
|---|---|---|
| m_meas · g · 2.5 ≤ T < m_meas · g · 2.625 at 2480 rpm | The official limit is met. Record it, and apply the mass reserve (pad-root core back to Rohacell 51, −3.1 g, after the pad check) | +0.6 % T/W |
| T < m_meas · g · 2.5 (12.38 N at 505.1 g) at 2480 rpm | **The speed cannot be raised:** the ≥ 10 % vibration window ends at 2500 rpm (R40). Check the pitch schedule and e_eff against BT-5 / BT-6 first. The e_eff 15 setting gives only +0.6–1.0 % (LOM-1) | If the schedule is correct: fall back to the end-plate or 3-blade studies (redesign) |
| BT-11 fails, or shaft power above 426 W at rated | Cooling shroud from the rotor wake, the back-up XING2 3110 KV900, or a lower rated speed | ≈ −0.8 % T/W per 10 rpm (2470 rpm: low-edge T/W ≈ 2.620 at 505.1 g [CALC]) |

## 4. Instrumentation (summary)

| Quantity | Sensor | Range | Accuracy target (k=2) |
|---|---|---|---|
| Fz, Fy | 10 kg / 5 kg beam cells + ADS1256 | ±98 N / ±49 N | 0.1 N or 1 % |
| Air-reaction torque | 5 kg cell on 0.12–0.15 m arm | 0–3 N·m | 1 % |
| Rotor rpm and azimuth | A3144 hall 1/rev | 0–3000 rpm | 0.2 % |
| Motor rpm (belt slip) | ESC eRPM telemetry | 0–17 000 rpm | slip resolution 0.1 % |
| Eccentric phase, turntable torque | Hall index on the turntable + Pololu encoder; current sensor on the actuator supply | 0–360°; 0–0.4 N·m | ±0.5°; torque ±10 % (current-based) |
| Bus V, I | INA226 + 40 A shunt; ESC current telemetry | 30 V / 40 A (ESC limit 31.41 A) | 0.3 % / 1 % |
| Motor winding temperature | Ri rise, milliohm meter (BT-11) | — | ±5 K |
| Shaft run-out; motor bearing radial play (BT-11b) | Dial gauge 0.01 mm | ±1 mm | 0.01 mm |
| Belt tension | Span-deflection gauge (Gates method) | 0–100 N | 5 % |
| Vibration | ADXL345 (stage, base) | ±16 g | trend |
| Temperatures | Thermocouples × 4 (motor, ESC, bearings), IR gun | 20–120 °C | 2 K |
| Air density | T/p/RH sensors | — | 0.5 % in ρ |
| Pitch vs azimuth (static) | Digital angle gauge | ±60° | ±0.5° |
| Mass | 0.1 g scale | 0–1 kg | 0.3 g |

## 5. Safety procedures

**Hazards [CALC]:**

| Hazard | Value |
|---|---|
| Blade + spar ≈ 26 g at R 110 mm, kinetic energy | 10.7 J at 2490 rpm; 12.9 J at 2740 rpm (overspeed proof) |
| Tip speed | 28.7–31.6 m/s |
| Centrifugal load per blade | ≈ 195 N at 2490 rpm; ≈ 236 N at 2740 rpm |
| Electrical | 6S (≈ 25 V), 25.5 A central, 31.7 A at the high-power edge; ESC limit 31.41 A |

**Roles:** test lead (runs the test), safety officer (holds the E-stop and veto), and a second person present for every powered run.

1. **Containment.**
   - 6 mm polycarbonate guard with a steel-mesh inner liner, proven by the BT-4 witness test.
   - Perforated or large-aperture panels at ≥ 1.5 D to limit recirculation.
   - Guard-closed interlock in series with arming.
2. **Exclusion zone.** Nobody within ±45° of the rotor plane at any distance while armed. Operator behind the barrier, using a remote laptop.
3. **Energy isolation.**
   - Red mushroom E-stop wired to a contactor on the DC supply line (hard-wired, not software). A second E-stop at the operator.
   - PSU constant-current limit at 1.2 × the expected maximum (≈ 38 A); inline 40 A fast fuse.
   - Lock-out (supply unplugged, ESC disarmed) before any hand enters the guard.
4. **Speed and current limits (R40, R34).** The governor set-point is 2480 rpm with a ± 25 rpm band (top 2505), and the ESC current limit is 31.41 A; both are checked in BT-4 before any run at rated. The watchdog trips at 2515 rpm or the current envelope step, whichever is lower. **With pitch (e ≠ 0) the speed never exceeds the 2480 rpm set-point (+ 25 rpm band).** The limit is raised to 2740 rpm only for the proof run at e = 0.
5. **Staged envelope.** Follow BT-6 strictly. Never exceed the highest rpm already proven. Dwell is not allowed in the crossing bands below 2300 rpm or between 2515 and 2740 rpm.
6. **Pre-run checklist** (signed per run block):
   - torque marks on all fasteners;
   - retaining compound cured;
   - pins and shoulder screws present;
   - belt tension;
   - tap map;
   - firmware limits read back (governor ceiling, current limit);
   - guard closed;
   - zero check of the load cells;
   - E-stop test.
7. **Abort criteria.** Stop immediately on any of these:
   - vibration RMS step > 50 % from the previous run;
   - measured e_eff more than 0.5 mm above the value predicted for that rpm, or rising faster between steps than predicted (runaway onset, R39);
   - unexpected noise;
   - rpm hunting > 1 % (outside the ± 25 rpm governor band);
   - motor case or ESC > 80 °C, main bearing > 60 °C;
   - belt slip > 1 %;
   - any visible part movement on the camera.

   Then inspect before restarting.
8. **Post-run inspection.**
   - Blade roots, spar–bushing bonds, pins, eccentric insert, spider boss holes (coin tap).
   - Main-bearing play and shaft run-out (R35); gear mesh and hall-index position (R14).
   - Record the findings in the run log.
9. **Batteries.** Use the bench PSU for rig work. LiPo only for the endurance check if required, charged in a LiPo bag on a fireproof tray and never left unattended; sand bucket and CO₂ extinguisher at hand.
10. **PPE.** Ear defenders (cyclorotors are loud), safety glasses inside the lab; gloves for CFRP cutting; dust extraction for sanding.
11. **Approval.** The plan is reviewed with the IITB lab safety officer before the first powered run. Incidents and near-misses are logged and trigger a gate review.

## 6. Budget

| Item | Rs | Basis |
|---|---|---|
| Test rig (sensors, DAQ, stage, guard, E-stop, PSU, weights), incl. 20 % contingency | 50,000 | `experimental_testing_plan.md` §11 |
| Guard upgrade (steel mesh liner) + witness-panel tests | 8,000 | [PLAN] |
| Added instrumentation (40 A shunt, 4 thermocouples + amplifiers, dial gauge, milliohm meter, strobe tachometer, actuator current sensor) | 5,500 | [PLAN] |
| Coupons (CFRP plates, adhesive, inserts, spider boss coupons, test-frame time) + greased-bushing wear rig | 10,000 | [PLAN] |
| BT-11 / BT-11b motor thermal and side-load bench (brake / load motor, side-plate replica, 12 mm belt set, belt tension gauge) | 6,000 | [PLAN] |
| PSU upgrade to ≥ 40 A constant-current (ESC limit 31.41 A) | 8,000 | [PLAN] |
| **Prototype module (first module incl. consumables and tooling)** | **85,239** | **`BOM_v21_1.csv` TOTAL, proto column (CAD v21.1, 505.1 g; 08:42)** |
| Spares: second rotor set (6 blades, 2 spiders), spare actuator, pins, bearings, belt | 20,000 | [PLAN] |
| 6S LiPo × 2 + balance charger + LiPo bag | 15,000 | [PLAN] |
| Consumables, shipping, import duty margin | 10,000 | [PLAN] |
| Contingency 20 % on the non-rig lines | 32,154 | [PLAN] |
| **Total** | **≈ 2,42,900 (≈ Rs 2.43 lakh)** | Prices mostly [HYP] (risk R30); labour not included |

## 7. Schedule and resources
- **Duration.** 17 weeks from T0 (Figure 2); with T0 = 4 Jan 2027 the final review falls on ≈ 3 May 2027. The critical path is long-lead parts → blade and spider fabrication → sub-assembly → spin → thrust → vectoring → endurance. BT-11 sits on a parallel path but gates P9.
- **Float.** The rig (P2) and the coupons (P3) run in parallel and carry about 2–3 weeks of float.
- **Team.** Roughly 4 people part-time, one per role group:
  - AE: data reduction and CFD comparison;
  - ST/MF: fabrication and coupons;
  - ME/PE: linkage, drive, electronics and firmware limits;
  - TL/SO: rig and safety.
- **Facilities needed (open question A3).** CNC or laser cutting for the plates; a vacuum bag and oven or a warm room for the CFRP cure; a load frame for coupons (IITB lab); a workspace where the guard and exclusion zone can be set up.

## 8. Deliverables of the prototype phase
1. The built module, weighed, with its mass ledger.
2. A test report giving T(rpm), P(rpm), C_T, C_P, FM and vectoring polar plots, each with its uncertainty.
3. The CFD/LOM-versus-test comparison, with k_T and k_P calibrated.
4. The measured motor continuous rating (BT-11) and the verified firmware limits.
5. The re-scored risk register.
6. Design update after the v21.1 build standard.
7. The calibration and run-log data package (naming per `experimental_testing_plan.md` §9).
