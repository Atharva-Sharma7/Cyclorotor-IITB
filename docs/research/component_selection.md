# Component Selection: Motor, ESC, Belt, Vectoring Actuator, Bearings, Controller (Stage 2 deliverable 5)

Date: 2026-11-12. Applies to CAD **v18** (`cad_v18_report.md`: 460.9 g, T/W 2.65 at 12 N). Closes risk **R2** (motor/belt/ESC) and the servo part of **R3**.
Tags: **[CFD]** from `CFD_results_v16.md`; **[CALC]** our calculation (scripts in §9); **[M]** maker datasheet/page; **[R]** reseller page read; **[S]** search snippet only, not verified; **[HYP]** assumption to be measured.

## 0. Decisions in one table

| Item | Selected part | Key number | Margin | Mass (g) vs v18 |
|---|---|---|---|---|
| Motor | **T-Motor Velox V2812 KV925 (6S)** | 0.218 N·m at 10 305 rpm, ≈ 22 A phase at rated | maker load point (12 A battery, 300 W, 9 962 rpm) matches our rated point; peak 41 A / 10 s ≈ 1.9 × rated current | 78.6 vs 68.0 → **+10.6** |
| Belt reduction | **GT2/GT3 2 mm, 72T shaft / 16T motor = 4.5 : 1, 9 mm wide (Gates 2MGT)** | 0.425 N·m rated at 16T, 10 000 rpm (×1.00 length factor) | **1.95 at rated, 1.43 at the e = 15 slot** (§2.6; C-16 corrected 2026-11-12) | pulleys + belt **+5.8** |
| ESC | **Holybro Tekko32 F4 45A (AM32), 2–6S** | 45 A continuous | 2.0 × rated, 1.5 × slot current | 5.8 (+ ≈ 2 g capacitor) vs 10 → **−2.2** |
| Vectoring actuator | **ROBOTIS Dynamixel XL330-M288-T** + **m 0.8 spur, 68T turntable / 15T pinion = 4.53 : 1** | 20 kg·cm stall at the turntable (5 V) | **7.3 × the 2.8 kg·cm demand (1.4 kg·cm ± ripple × SF 2, kinematics LOAD-1)**; still 1.7 × the superseded 12 kg·cm bound; full 360° (C-4 corrected) | 18.0 vs 21.9 → **−3.9** |
| Main bearings | **2 × 6802-2RS (SKF 61802-2RS1 / NTN 6802LLU), centres ≥ 40 mm apart (v18: 20 mm)** | design load 590 N | L10 ≈ 244 h worst case, ≈ 1 060 h nominal; s0 ≥ 1.7 | catalogue mass −6.8, longer cartridge +5.8 → **−1.0** |
| Turntable bearing | **NSK 6800DD / SKF 61800-2RS1** (static duty) | s0 ≈ 3.5 | — | **−3.0** |
| Blade pivots | iglidur J flange bushings 8 mm, **grease-lubricated** (dry fails at 2290 rpm) | p·v 0.49 vs 0.68 allowed greased | 1.4 | 0 |
| Rod eyes (new finding) | **4 × MR85ZZ at the eccentric pin, 4 × 693ZZ at the crank pins** | L10 ≥ 650 h at 68 N | — | **+5.7** |
| Controller | **Raspberry Pi Pico 2 (RP2350)**: bidirectional DShot600 + Dynamixel TTL + hall index | — | — | off-module (+3 g if counted) |
| **Module** | | | | **460.9 → ≈ 474 g (+12.9 g); T/W at 12 N = 2.58** (min thrust for 2.5: 11.62 N) |

**R2 status: closed by selection, with one residual risk** (motor thermal under continuous load without propeller airflow, §2.5). The finding that matters most for other work packages is in §5.1: **the 6802 pair is overloaded by the rod-force resultant on the cantilevered rotor**. It needs the wider bearing spacing above, and the FEA should add this load case.

---

## 1. Duty cycle (what the drive must deliver)

Inputs [CFD, §7]: nominal e = 14 mm, 12 N at **2290 rpm, 223 W shaft**. The e = 15 slot setting gives +14 % thrust for **+37 % power at the same rpm**, or 12 N at 2141 rpm and 251 W.

| Operating point | Rotor rpm | Rotor shaft power | Rotor torque [CALC] | Use |
|---|---|---|---|---|
| A. Rated, e = 14 | 2290 | 223 W [CFD] | **0.93 N·m** | continuous design point, 3–5 min runs |
| B. Slot e = 15, same rpm (≈ 13.7 N) | 2290 | 306 W [CALC: 223 × 1.37] | **1.27 N·m** | short test runs (≤ 60 s) |
| C. Slot e = 15, 12 N | 2141 | 251 W [CFD] | 1.12 N·m | alternative operating mode |
| Spin-up 0 → 2290 rpm in 2 s | — | — | +0.16 N·m (I_rot ≈ 1.4 × 10⁻³ kg·m² [CALC from CAD masses]) | transient, inside the margins |

Further assumptions: belt efficiency 0.95 [HYP, typical for timing belts]; battery 6S at 3.5 V/cell under load = 21.0 V (late pack, worst case); ESC maximum effective duty 0.95.
Margins required: rated phase current ≤ ~0.6 × the motor's 180 s / short-time rating and ≤ 0.5 × ESC continuous; required throttle at rated ≤ 85 % of the late-pack voltage, leaving speed-control headroom.

## 2. Motor and belt ratio

### 2.1 Why the v18 combination fails (R2 confirmed)
v18 assumes a T-Motor MN4006 KV380 on 60T/16T = 3.75. The motor must then turn 8 588 rpm, which needs 24.7 V (back-EMF 22.6 V plus I·R), but 6S gives only ≈ 20 V usable late in the pack. **This needs 124 % throttle, so it cannot reach the rated point** [CALC]. With the ratio lowered to 2.8 so that it can (6 412 rpm), the current is 14.2 A rated / 19.4 A slot, against a 16 A / 180 s rating. That leaves 98 % throttle with no headroom and 39–73 W of copper loss in a 68 g motor. **MN4006 KV380 is rejected.**

### 2.2 Candidates (all real and purchasable; data read on maker pages unless tagged)

| Motor | Mass (g) | Cells | KV | Ri (mΩ) | Rated current / power (maker) | INR (India) | Source |
|---|---|---|---|---|---|---|---|
| T-Motor MN4006 KV380 "Antigravity" | 68 with cable (page text also says 57) | 4–6S | 380 | 194 | 16 A / 380 W for 180 s; no continuous rating | ₹17,511 per **pair** incl. GST, in stock [R Robocraze]; ₹14,029 per pair [S Zbotic] | https://store.tmotor.com/product/mn4006-kv380-motor-antigravity-type.html ; https://robocraze.com/products/robocraze-t-motor-antigravity-4006-380kv-brushless-motor-pack-of-2 |
| T-Motor MN3508 KV700 | 82 bare / 104 with cable | 3–4S | 700 | 72 | 23 A / 510 W for 180 s; 238 W test: 48 °C after 10 min | no Indian listing found (US$69.90) | https://store.tmotor.com/goods-354-MN3508.html |
| T-Motor MN4010 KV475 | 112 / 137 | 4–8S | 475 | 98 | 30 A / 540 W for 180 s; 313 W at 8 100 rpm, 52 °C | not searched (US$86.90) | https://store.tmotor.com/product/mn4010-kv475-motor-navigator-type.html |
| iFlight XING2 3110 KV900 | 77 with wire | 6S (page says 8S max) | 900 | 78 | 65.5 A peak (duration not given) | not confirmed in India (US$49.99) [S InsideFPV] | https://shop.iflight.com/XING2-3110-FPV-Cinelifter-Motor-Unibell-Pro1683 |
| **T-Motor Velox V2812 KV925** | **78.6 with 250 mm leads** | 6S | 925 | **not published** (60 [HYP]) | 41.4 A / 1 013 W for 10 s; test 8045 prop at 60 %: **12 A, 300 W, 9 962 rpm** | **₹3,902 + GST ≈ ₹4,604, 4 in stock** [R Electropi]; robu listing [S] | https://www.ligpower.com/product/v2812-fpv-motor.html ; https://www.electropi.in/t-motor-velox-v2812-7-8longrange-fpv-racing-drone-motor-6s-925-kv |

### 2.3 Duty-cycle results at each motor's best ratio [CALC, `motor.py`]

| Motor @ ratio | Motor rpm (A) | Phase current A / B / C | Throttle at A (late 6S) | Copper loss A / B | Verdict |
|---|---|---|---|---|---|
| MN4006 KV380 @ 3.75 | 8 588 | 10.7 / 14.5 / 12.8 A | **124 %** | 22 / 41 W | cannot reach speed |
| MN4006 KV380 @ 2.8 | 6 412 | 14.2 / 19.4 / 17.0 A | 98 % | 39 / 73 W | B over rating; no headroom |
| MN3508 KV700 @ 3.0 (4S) | 6 870 | 24.4 / 33.3 / 29.3 A | 87 % | 43 / 80 W | over the 23 A / 180 s rating |
| MN4010 KV475 @ 3.0 | 6 870 | 17.0 / 23.0 / 20.3 A | 81 % | 28 / 52 W | electrically best, but **+44 g → T/W 2.42**, fails |
| XING2 3110 KV900 @ 4.5 | 10 305 | 21.5 / 29.1 / 25.7 A | 66 % | 36 / 66 W | feasible; Ri higher; no Indian stock |
| **V2812 KV925 @ 4.5** | **10 305** | **22.1 / 29.9 / 26.4 A** | **62 %** | **29 / 54 W** [HYP Ri] | **selected** |

Cross-check against maker data [M]: T-Motor's V2812 test point (8045 propeller, 60 % throttle) gives 9 962 rpm and 300 W electrical at 12 A battery current. That is ≈ 0.23 N·m shaft torque at ≈ 0.8 efficiency, essentially **our rated point A** (0.218 N·m at 10 305 rpm). The battery current at A is ≈ 12–13 A, and at B ≈ 17 A.

### 2.4 Selection
**Motor: T-Motor Velox V2812 KV925 (6S), belt 4.5 : 1 (72T shaft pulley, 16T motor pulley).** Rotor 2290 rpm → motor 10 305 rpm; e = 15 at 2141 rpm → 9 635 rpm.
- It has the lowest mass of the feasible options, is in stock in India at ≈ ₹4,600, and its maker test point coincides with our duty.
- 62 % throttle at rated leaves room for the slot setting (65 %) and for closed-loop rpm control.
- Back-ups: **iFlight XING2 3110 KV900** (77 g, Ri 78 mΩ published, import). Rejected on mass: **MN4010 KV475** (T/W fails).

### 2.5 Residual risk (replaces R2): motor thermal under continuous load
FPV motors are rated with propeller airflow. Here the motor sits on the upper side plate with no slipstream. Copper loss is ≈ 29 W at A, plus iron loss at 10 krpm.
Actions:
- Measure Ri (4-wire) on receipt.
- Run the bench duty test with a thermocouple on the stator: 5 min at A, 60 s at B. Abort above 100 °C winding; FPV magnets are typically N52H, ≈ 120 °C [HYP].
- If too hot, choose one of:
  - (i) a 3D-printed cooling shroud fed from the rotor wake;
  - (ii) the XING2 3110;
  - (iii) run e = 15 at 2141 rpm only briefly.

### 2.6 Belt check [M Gates Light Power & Precision manual p. 17, PowerGrip GT3 2MGT]
https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf

| | Torque at the 16T pulley | Gates 6 mm rating at 10 000 rpm (16T) | 9 mm (× 1.64) | Length factor (≤ 115T: 0.95; 116T+: 1.00) |
|---|---|---|---|---|
| A (rated) | 0.218 N·m | 0.259 N·m → **SF 1.19, too low** | 0.425 N·m → **SF 1.95** | 120–125T belt → 1.00 |
| B (slot) | 0.298 N·m | **fails (0.87)** | **SF 1.43** | |

**Selected: 9 mm Gates 2MGT (GT3) belt.** At C = 75 mm the 72T/16T belt pitch length is 242.2 mm [CALC]:
- 244 mm (122T) → C = 75.9 mm;
- 240 mm (120T) → C = 73.8 mm;
- 250 mm (125T) → C = 79.0 mm.

Use the motor-mount slot for tension. Generic unbranded "GT2" belts have no published rating; budget 30–50 % below Gates [HYP].
Pulleys:
- 16T aluminium GT2 for a 10 mm belt, 4 or 5 mm bore to suit the V2812 shaft (≈ ₹65 [S iFutureTech]).
- 72T shaft pulley printed PA-CF (spoked, as in v18) or machined.
- Shaft-side effective tension 0.93 N·m / 22.9 mm = 41 N rated, 56 N slot [CALC]. Take shaft load with preload as ≈ 100 N rated / 130 N slot (FEA value retained).

## 3. ESC (voltage class settled: 6S)

The earlier search found only 2–4S micro ESCs. Single 6S ESCs under 12 g do exist (all [M] unless tagged):

| ESC | Mass | Current | Cells | Firmware / telemetry | INR | Source |
|---|---|---|---|---|---|---|
| **Holybro Tekko32 F4 45A** | **5.8 g** | 45 A | 2–6S | AM32 (bidirectional DShot eRPM), current sensor | robu 4-pack ≈ ₹8,523 incl. GST (≈ ₹2,130 each), in/low stock [S] | https://holybro.com/products/tekko32-f4-45a-esc ; https://robu.in/?p=1777634 |
| iFlight BLITZ E55 single | 4.7 g | 55 A / 60 A 10 s | 2–6S | BLHeli_32, telemetry, current sensor | import only (US$33.99) | https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779 |
| Hobbywing XRotor Micro 40A BLHeli_32 | 11.5 g | 40 / 60 A | 3–6S | BLHeli_32, DShot1200 | ₹1,310, sold out [R rcmumbai] | https://www.hobbywing.com/en/products/xrotor-micro-30a--40a-blheli_32-dshot1200179 |
| Hobbywing XRotor 40A | 26 g [S] | 40 / 60 A | 2–6S | PWM only | ₹1,805–2,669 in stock [S] | https://st.robu.in/product/hobbywing-xrotor-40a-2-6s-esc |
| T-Motor AIR 40A | 26 g [S] | 40 / 60 A | 2–6S | PWM only | ₹3,018 in stock [S Zbotic] | https://store.tmotor.com/goods.php?id=368 |

**Selected: Holybro Tekko32 F4 45A.**
- Current: 22 A rated / 30 A slot against 45 A, a factor of 2.0 / 1.5.
- AM32 bidirectional DShot gives motor eRPM. Rotor rpm = eRPM / (pole pairs × 4.5); the V2812 has 14 poles, so 7 pole pairs [HYP, verify].
- The 4-pack supplies flight spares.
- Add a ≥ 35 V low-ESR capacitor (≈ 2 g) at the ESC power leads (6S on a light board).
- No BEC, so the servo needs 5 V from the vehicle/bench supply (§4.4).
- Back-up: iFlight BLITZ E55 (import).

### 3a. ESC for design point S (2400 rpm), update 2026-11-13
**Inputs:**
- Design point S (`design_margin_study.md` §5): motor phase current **24.1 A** at the rated 2400 rpm (P = 256.7 W).
- Planning current **≥ 30.2 A**, i.e. about +25 % in case the production CFD power (k_P 1.35 vs 1.10) comes in higher.
- Rule: ESC current ≤ 50 % of its continuous rating. The Tekko32 F4 45A fails it (24.1 A = 54 %).

| ESC (single, 6S) | Continuous / burst | Mass | 24.1 A (today) | 30.2 A (planning) | Source |
|---|---|---|---|---|---|
| Holybro Tekko32 F4 45A (v20) | 45 A / – | 5.8 g | 54 % ✗ | 67 % ✗ | https://holybro.com/products/tekko32-f4-45a-esc [M] |
| **iFlight BLITZ E55 Single (selected)** | **55 A / 60 A (10 s)**, 2–6S, BLHeli_32, telemetry + current sensor | **4.7 g** | **44 % ✓** (margin 2.28 ×) | 55 % (1.82 ×; just over the 50 % rule) | https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779 [M] |
| iFlight BLITZ E80 Single (fallback) | 80 A / 100 A, 2–8S, BLHeli_32 | 9.5 g (retailer, G2) to 14.5 g (iFlight shop, current version) | 30 % | 38 % ✓ | https://shop.iflight.com/BLITZ-E80-Single-ESC-Pro-1797 [M]; https://www.getfpv.com/iflight-blitz-e80-80a-2-8s-blheli-32-single-esc.html [R] |

**Selected: iFlight BLITZ E55 Single.**
- It is the only single 6S ESC found at ≥ 55 A continuous in the Tekko32 mass class. It meets the rule at today's estimate with 12 % margin.
- Purchased mass: **4.7 g + 1.0 g capacitor (L7) = 5.7 g** (v20: Tekko32 6.8 g) → **−1.1 g**.
- Firmware: BLHeli_32 (≥ 32.7) supports **bidirectional DShot (eRPM)**, so the Pico interface is unchanged. Current and temperature come over the BLHeli_32 serial-telemetry wire to a Pico UART.

**Decision rule:**
- If the production-CFD power raises the rated phase current above **27.5 A** (50 % of 55 A), switch to the **BLITZ E80 Single**: +3.8 g (9.5 g version) to +8.8 g (14.5 g version); weigh it on receipt.
- The E80 is import only. The E55 is also import only (no Indian seller found, §3).

### 3c. Final drive for CAD v21.1 (supersedes the high-edge part of §3b), 2026-11-13
**Correction to §3b:**
- The CFD file `cfd/results/cyclo2d_og_prod/summary_v18.json` ("band", rpm_ref 2284) gives shaft power at 2284 rpm of **268.2 W central and 332.8 W at the low-thrust / high-power edge**.
- The 373 W in §3b is the high-edge power **for 12 N at 2372 rpm** (`Pshaft_12`), not a 2251 rpm value. §3b therefore overstated the high-edge case by ≈ 10–20 %.
- §3b's central rows remain a valid cross-check.

**Design point** (kinematics `tools/cyclo/optimise_v21_1.py --production`): 2440 rpm; 20 × 17 shaft, 61804, span 50; 492.9 g.
- Power with rpm³ from 2284: **327.0 W central, 405.7 W high edge**.
- Rotor torque 1.28 / 1.59 N·m.

**Limits held** (the V2812 publishes only a 10 s rating of 41.4 A, so these are proxies until the bench test, §2.5):

| Item | Central | High edge |
|---|---|---|
| Motor phase current | ≤ 0.6 × 41.4 = **24.8 A** (§1 rule) | ≤ 0.8 × 41.4 = **33.1 A** |
| ESC current | ≤ 50 % of continuous | ≤ 70 % of continuous |
| Throttle, late 6S (19.95 V) | ≤ 85 % | ≤ 85 % |
| Belt SF on the Gates rating | ≥ 1.5 | ≥ 1.4 (the §2.6 slot-case level) |

**Ratio sweep at 2440 rpm** (V2812 KV925, 16T motor pulley, `tools/fea/drivetrain_cfd_final.py` model):

| Pulleys | Ratio | Phase A (central / high) | Throttle | Cu loss W | Belt SF (9 mm) |
|---|---|---|---|---|---|
| 16 / 72 (now) | 4.50 | 30.0 / 37.0 ✗ | 69 / 71 % | 54 / 82 | 1.42 / 1.14 ✗ |
| 16 / 82 | 5.13 | 26.5 / 32.6 | 76 / 78 % | 42 / 64 | 1.62 / 1.30 |
| 16 / 86 | 5.38 | 25.3 / 31.1 | 79 / 80 % | 38 / 58 | 1.70 / 1.37 |
| **16 / 88** | **5.50** | **24.7 / 30.4 ✓** | **80 / 82 % ✓** | **37 / 56** | **1.74 / 1.40 ✓** |
| 16 / 90 | 5.63 | 24.2 / 29.8 | 82 / 83 % | 35 / 53 | 1.77 / 1.43 |

**Selected: 16T / 88T, 5.5 : 1.** The V2812, the BLITZ E55 and the 9 mm Gates 2MGT belt are all kept.
- ESC: 24.7 A = 45 % / 30.4 A = 55 % of 55 A ✓. The E80 from §3b is **not needed**.
- Motor speed: 13 420 rpm at 2440 rpm rotor. That is 58 % of the 6S no-load speed (25.2 V × 925).
- Iron loss rises with speed: ≈ +35 % [HYP, ∝ n^1.5]. Copper loss falls by 17 W, so the net heat at central is ≈ 13 W lower than at 4.5 : 1.
- Belt geometry:
  - effective tension at the 88T shaft pulley (r 28.0 mm) is 46 N central / 57 N high edge, lower than with the 72T, so the belt load on the 61804 falls (L10 ≥ 6 500 h);
  - pitch length at C = 75 mm is 261.0 mm → **130T (260 mm) 2MGT belt, C ≈ 74.5 mm** on the motor slot (length factor 1.00).
- **Mass: +1.9 g** [CALC]:
  - 88T PA-CF spoked pulley ≈ 10.1 g vs 8.3 g for the 72T (rim ∝ R × width, from the CAD 60T at 4.41 g, see the mass table "Shaft pulley 60T → 72T" row);
  - belt +18 mm ≈ +0.1 g [HYP].
- **Belt rating at the real motor speed: the 9 mm belt fails; the 12 mm belt is selected** (Package C, 2445 rpm → 13 450 motor rpm).
  - **Source** [M]: Gates *Light Power & Precision Manual*, p. 17, "Belt Width Selection Tables – 2mm PowerGrip GT3 Belts". The table gives the 2MGT rated torque for the small sprocket at 6 mm base width, in lb-in. The width multipliers are 4 / 6 / 9 / 12 mm = 0.60 / 1.00 / 1.64 / 2.32. The length correction factor is 1.00 for 116–135 teeth, which covers the 130T belt. https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf
  - **16T, 6 mm**: 2.29 lb-in at 10 000 rpm (the 0.259 N·m used in §2.6), 2.07 lb-in at 12 000 rpm and 1.88 lb-in at 14 000 rpm. Interpolating to 13 450 rpm gives **1.93 lb-in = 0.218 N·m**. (The rpm labels in the PDF text layer are shifted one row; they were aligned using the N·m companion table on the same page.)
  - Motor-pulley torque at 2445 rpm (power from `summary_v18.json` band × (2445/2284)³, 5.5 : 1, belt efficiency 0.95): 329 W → **0.246 N·m** central; 408 W → **0.305 N·m** at the high edge.

  | Belt | Rating at 13 450 rpm | SF central | SF high edge | Verdict |
  |---|---|---|---|---|
  | 9 mm (× 1.64) | 0.358 N·m | 1.46 ✗ (≥ 1.5) | **1.17 ✗** (≥ 1.4) | fails |
  | **12 mm (× 2.32)** | **0.507 N·m** | **2.06 ✓** | **1.66 ✓** | **selected** |

  - The optimiser's high-edge 1.39 for 9 mm used the 10 000 rpm rating, so it overstated the margin.
  - **Mass of the 12 mm option: +2.8 g** [CALC]:
    - Belt +0.8 g. Gates belt-mass constant M (manual, "Centrifugal Belt Tension": 2MGT 6 / 9 / 12 mm = 0.039 / 0.059 / 0.078) converts with Tc = M·PD²·rpm²/16.2 × 10⁶ to w = M/9.59 lb/ft. That gives 9.1 g/m (9 mm) and 12.1 g/m (12 mm), so the 260 mm belt is 2.4 g → 3.1 g.
    - 16T Al motor pulley, 12 mm face instead of 9 mm: +0.4 g (Al annulus Ø9.7/Ø5 × 3 mm).
    - 88T PA-CF shaft pulley, face 11 → 14 mm: +1.6 g (rim Ø55.5/Ø49, 85 % solid after the tooth gaps, × 3 mm, 1.2 g/cm³ [HYP density]).
  - CAD: 88T face 14 mm, 16T for a 12 mm belt (2MGT 12 mm pulleys are stock items), and the belt plane rises 1.5 mm.
  - Rejected alternative that keeps the 9 mm belt: 20T / 110T (5.5 : 1). It gives SF 1.53 at the high edge, but needs a Ø70 shaft pulley and ≈ +3.1 g.
- **Motor-pulley mounting: the V2812 output shaft is too short for a hub pulley.**
  - **Source** [M]: official T-Motor 2812 drawing on https://uav-en.tmotor.com/2026/Motor_0126/1335.html (image `2812-draw.jpg`, https://en.tmotor.com/uploadfile/2026/0126/1769414074127282.jpg).
    - Shaft protrudes **14 mm** from the bell face: 9 mm of M5 thread at the tip and ≈ 5 mm of plain Ø5 shaft.
    - Overall length 38.55 mm, can 18.15 mm, base flange 3 mm, Ø32.9, mount 4 × M3 on Ø19.
  - Caveat: that page lists the current 2812 (73.4 g, KV900/950). The KV925 / 78.6 g listing used here has no separate official drawing. The same M5 prop-shaft standard is assumed; **measure on receipt**.
  - **Required ≥ 21 mm** (14 mm face + flanges + set-screw hub) **vs 14 mm available → 7 mm short.**
  - **Fix: a hubless, threaded 16T pulley; no extender needed.**
    - Machined 7075 aluminium, 2MGT 16T, 12.5 mm tooth face + 2 × 0.8 mm flanges = **14.1 mm long**.
    - Bore: Ø5 H7 for 5 mm, then M5 internal thread for 9 mm.
    - It screws onto the prop-shaft thread and seats on the shaft shoulder / bell hub face, the same way a prop nut clamps a propeller.
    - Thread hand: the drive torque must tighten it (the motor-side reaction torque turns the pulley against the thread), plus Loctite 243. Torque 0.305 N·m at the high edge against an M5 clamp of > 2 N·m [CALC: M5 at 3 N·m preload with μ 0.15].
    - Mass ≈ 2.6 g [CALC: Al annulus Ø10.9 / Ø5 × 14.1 mm, 2.8 g/cm³, tooth gaps −15 %]. A stock 16T hub pulley is ≈ 3–4 g [HYP], so **Δm ≈ 0 to −1 g**.
    - CAD: the motor-pulley face plane sits 0.5–14.6 mm from the bell face; the belt centreline is ≈ 7.5 mm from the bell.
  - **Alternative**, if the purchased shaft differs: an M5 → Ø5 × 12 mm threaded shaft extender (prop-adapter style, 7075) with a 21 mm set-screw pulley. ≈ +2 g and 7 mm more overhang. Not preferred.
  - **New check this creates (open):** the belt pull lands on the motor's own bearings. At the high edge it is ≈ 77 N (Te 60 N at r 5.09 mm, slack side Te/8 per the Gates 8 : 1 rule; installation preload adds to it), about 7.5 mm from the bell. FPV motors are rated for propeller loads, not belt side loads. Check bearing play and temperature in the bench test.
- Rejected:
  - V3115 900KV: +32.6 g;
  - BLITZ E80: +3.8 to +8.8 g (not needed at 5.5 : 1);
  - smaller motor pulley at 72T (e.g. 13T): the belt rating falls with tooth count (SF ≈ 1.15 at the high edge).

### 3b. Re-check at the final production-CFD power (2026-11-13)
**Inputs** [CFD, cfd-production hand-over via the coordinator]:
- 12 N at **257 W shaft, central** (band 173–373 W), 1.09 N·m at 2251 rpm. v16 gave 223 W.
- Power scaled with (rpm / n_ref)³. 257 W × (2π × 2251/60)⁻¹ = 1.09 N·m, so the CFD values hold at 2251 rpm. I scale from **2251 rpm (conservative, +4.5 %)** over the coordinator's 2284 rpm base; both bases are in `runs/drivetrain_cfd_final.json`.
- Rated rpm under study: 2350–2450, the 61804 shaft window (handover v21.1).
- Model, I0 and Ri as in §9: `tools/fea/drivetrain_cfd_final.py`.
- Belt: 9 mm 2MGT rating 0.425 N·m at the 16T pulley (§2.6).
- Bearing load: v21.1 61804 reaction 327 N, plus 1.18 × the belt-load increase (belt overhang 9 mm over span 50; preload raised in proportion to the effective tension).

**V2812 KV925 / 4.5 : 1 / BLITZ E55 / 6S:**

| rpm | Case | Shaft W | Phase A | Throttle | Cu loss W | Belt SF (9 mm) | 61804 L10 (h) |
|---|---|---|---|---|---|---|---|
| 2350 | central | 292 | 27.9 | 66 % | 47 | 1.53 | 10 100 |
| 2400 | central | 312 | 29.1 | 67 % | 51 | 1.47 | 9 400 |
| 2450 | central | 331 | 30.3 | 69 % | 55 | 1.41 | 8 700 |
| 2350 | **high edge** | 424 | **40.1** | 69 % | 96 | **1.05** | 6 000 |
| 2400 | **high edge** | 452 | **41.8** | 71 % | 105 | **1.01** | 5 500 |
| 2450 | **high edge** | 481 | **43.5** | 73 % | 113 | **0.97** | 5 100 |

**Verdicts:**
- **Throttle:** ≤ 73 % in every case (≤ 85 % rule) ✓.
- **Bearing L10:** ≥ 5 000 h in every case ✓.
- **Motor current:**
  - The V2812's only published current rating is **41.4 A for 10 s** (§2), so 80 % = 33.1 A.
  - Central: 28–30 A = 67–73 % of a 10 s rating. That is not a continuous margin.
  - High edge: **40–43.5 A, at or above the 10 s peak ✗**.
- **Thermal estimate** [HYP: lumped, self-ventilated outrunner without propeller wash, R_th 0.8–1.5 K/W]:
  - Central: 47–55 W copper + ≈ 11 W iron (I0 × V) ≈ 60–66 W → steady 85–135 °C at 35 °C ambient. This straddles the 100 °C abort limit (§2.5).
  - High edge: ≈ 115–125 W → over 130 °C ✗.
- **ESC (≤ 50 % of continuous):**
  - E55 central 29 A = 53 % ✗. The §3a decision rule (> 27.5 A) triggers: **switch to the BLITZ E80** (36–38 % central ✓; 50–54 % at the high edge, a 1.8 × margin).
- **Belt at the high-edge torque:** SF 0.97–1.05 ✗. Target ≥ 1.4 → needs ≥ 0.61 N·m at the motor pulley.

**Can the gear ratio fix it?** No.
- 5.5 : 1 → 35.8 A (still over 33.1 A) at 84 % throttle.
- 6.0 : 1 → 32.9 A at **90 % throttle ✗**.
- The motor's shaft power is unchanged, so its iron and thermal load hardly move.

**Smallest fix if the high edge must be carried continuously: motor variant T-Motor Velox V3115 900KV** (official page https://uav-en.tmotor.com/2026/Motor_0126/1338.html [M]):
- **111.2 g with cable**, 42.71 mΩ, idle 1.4 A at 10 V, peak 64.37 A (duration not stated), max power 787 W, 6S, 12N14P, Ø5 mm shaft, M3 on Ø19 mm.
- A reseller lists 116.3 g, 45 mΩ, 51.1 A / 1 219 W for 60 s (https://rotorvillage.ca/t-motor-velox-v3115-900kv-cinematic-motor-1pc/ [R]).
- At 4.5 : 1, high edge 2450 rpm: **42.7 A = 66 % of 64.4 A** (84 % of the reseller's 60 s figure), 71 % throttle, 78 W copper; 601 W electrical = 76 % of 787 W. Central 2400 rpm: 28.7 A, 35 W copper.
- The ratio stays at 4.5 : 1 (KV 900 vs 925).
- **Mass: +32.6 g** (111.2 − 78.6) or +37.7 g at the reseller weight. Plus **E80 +3.8 to +8.8 g** and a wider belt.
- Belt: the high-edge torque needs ≈ 1.45 × the 9 mm rating, so 12 mm 2MGT or a 3 mm pitch 3MGT. The Gates width-multiplier table could not be read from the online PDF this session (image tables), so the belt is **not yet confirmed**. Budget **+2–4 g [HYP]**. Note the 72T pulley face and the motor-pulley bore (Ø5) change.
- **Total ≈ +39 to +45 g** → ≈ 548–554 g on the v21.1 base of 509 g; T/W falls by the factor 509/551 ≈ 0.92.

**Recommendation:**
- **Now:** buy the BLITZ E80 regardless (ESC rule fails at central).
- Keep the V2812 for the first build only if the team accepts the central power as the design case and the high edge as a measured risk. Its continuous thermal capability is unpublished, and the central case already straddles 100 °C.
- If the coordinator holds the high edge as the design case, the **V3115 900KV + E80 + 12 mm belt (≈ +40 g)** is the smallest compliant change. A gear-ratio change alone cannot pass.
- **Bench test first either way** (§2.5): measure stator temperature for 5 min at the central torque (≈ 0.29 N·m at the motor, ≈ 10 800 rpm).

## 4. Thrust-vectoring actuator (R3 servo part)

### 4.1 Load [CALC]
- **Demand used (C-4, corrected 2026-11-12):** the link-load model (`kinematics_vectoring_report.md` §5–6, LOAD-1 in `tools/cyclo/vectoring.py`) gives a turntable torque of **±0.14 N·m ripple with zero mean** at 2290 rpm. That is **1.4 kg·cm, or 2.8 kg·cm with SF 2**.
- The pin resultant (34.8 N mean) acts **along** the eccentric direction, through the rotor axis, so it produces no steady turntable torque. The earlier bound 2 F_rod · e = 6 / 12 kg·cm (`mechanical_design_research.md` §4.7) treated it as tangential; it is 4–8 × too high and is superseded. It is kept below only as a conservative upper bound.
- The turntable torque is measured on the spin rig before freezing (`build_test_plan.md`).

### 4.2 Reduction and travel: the v18 servo cannot do the job
- v18 has a 6 mm pinion on a 27 mm turntable rim, ≈ 4.5 : 1. A standard servo (HS-5085MG, ≈ ±60° travel, PWM only) would then give only **≈ ±13° at the turntable**, but vectoring needs ≥ ±60° (preferably 360°).
- Removing the reduction instead needs ≥ 2.8 kg·cm from the servo (C-4 demand; ≥ 12 by the superseded bound). **HS-5085MG gives 3.6 / 4.3 kg·cm at 4.8 / 6.0 V [M]** (https://hitecrcd.com/hs-5085mg-premium-metal-gear-micro-servo/).
  - With the corrected demand, a direct-drive standard servo would hold the turntable.
  - It still offers no 360° travel, no position feedback and no multi-turn mode, so the XL330 selection stands.
- The earlier catalogue value of "up to 8.5 kg·cm" is wrong and has been superseded.

### 4.3 Candidates

| Servo | Mass | Torque | Multi-turn | Feedback | INR | Source |
|---|---|---|---|---|---|---|
| **Dynamixel XL330-M288-T** | 18 g | stall 0.52 N·m (5.3 kg·cm) @ 5 V; 0.60 @ 6 V | **extended position mode ±256 turns** | 12-bit absolute encoder, TTL 3.3 V (5 V tolerant), Protocol 2.0 | no Indian seller found; ≈ US$27.49 [S] / €34.17 [R generationrobots] → ≈ ₹3,500 landed [HYP] | https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/ |
| Feetech STS3032 | 20 g | 4.5 kg·cm peak, 1.5 kg·cm rated @ 6 V | 360°, motor mode; multi-turn step mode unconfirmed for this model | magnetic encoder, serial bus | **₹3,328 incl. GST, 28 in stock** [R Evelta] | https://evelta.com/sts3032-6v-4-5kg-360deg-serial-bus-servo-motor |
| Hitec HS-5085MG (v18) | 21.9 g | 3.6 / 4.3 kg·cm | no | none | US$48.99 | maker page above |
| KST X12-508 | 20 g | 4.2 kg·cm @ 6 V | no | none | ≈ ₹4,382 [S] | — |
| Dynamixel XL330-M077-T | 18 g | 2.2 kg·cm | ±256 turns | encoder | — | rejected, too weak |

**Selected: XL330-M288-T at 5 V with an m 0.8 spur pair, 68T turntable rim (PA-CF) / 15T pinion (brass or steel), ratio 4.53.** [CALC], gear efficiency 0.85 [HYP]:
- **Torque:** stall at the turntable is 0.52 × 4.53 × 0.85 = 2.0 N·m (20.4 kg·cm). That is **14.6 × the 1.4 kg·cm demand and 7.3 × the 2.8 kg·cm SF-2 value**; even the superseded 12 kg·cm bound is covered 1.7 ×. At the servo shaft the demand is 0.14 / (4.53 × 0.85) = 0.036 N·m, 7 % of stall.
- **Travel and speed:** full 360° turntable = 4.53 servo turns. At 103 rpm no-load: 136 °/s at the turntable, so ±60° from neutral takes 0.44 s and 90° takes 0.66 s. This is adequate to demonstrate vectoring but slow for flight control. A faster stage would need a stronger servo.
- **Gear strength (Lewis):** at the SF-2 load the tangential force is 43 N. Stress is 32 MPa on the PA-CF rim (Y = 0.43, face 4 mm), against 92 MPa XY tensile (Bambu PAHT-CF TDS) → SF ≈ 2.9 on top of the SF 2. The pinion sees 47 MPa, so it is brass/steel, not printed.
- **Geometry:** m 0.8 teeth (1.26 mm thick at the pitch line) print cleanly with a 0.4 mm nozzle. The pitch radii 27.2 / 6.0 mm move the servo axis out by 0.2 mm from v18.
- **Homing:** the gear ratio is not an integer and the turn count is lost at power-off, so add a **hall index** (DRV5032 / A3144 + 3 mm magnet in the turntable) and home at power-up.
- **Fallbacks:**
  - Feetech STS3032 (India stock): only 1.5 kg·cm rated, so it would need ≈ 8 : 1 and its multi-turn mode must be confirmed first.
  - A self-locking worm drive (R3 option): no holding power is needed, but it changes the CAD layout.

### 4.3a Lighter option M4 (2026-11-13, not adopted yet)
- **Part:** Pololu #5198, 298:1 HPCB 6 V micro metal gearmotor with magnetic encoder (11 g; 0.33 N·m stall; 110 rpm; 1.5 A stall; ≈ 3 575 counts per output revolution), driven by a Pololu DRV8838 carrier (0.3 g, 1.7 A). Sources: https://www.pololu.com/product/5198/specs and https://www.pololu.com/product/2990/specs [M].
- **Saving:** −6.7 g against the XL330.
- **Margin:** 5.0 × the SF-2 turntable demand (2.8 kg·cm).
- **Cost:** position control moves into the Pico firmware (encoder PID + hall homing).
- Details: `handover/drivetrain-select.md`, "M4 actuator option".

### 4.4 Power
The XL330 draws ≈ 1.8 A at stall [HYP; check the e-manual], from a 5 V rail. Use the vehicle/bench 5 V BEC; the Tekko32 has no BEC.

## 5. Bearings

Lives use ISO 281 basic rating L10 = (C/P)³ × 10⁶ rev [CALC]. Static safety s0 = C0/P0, target ≥ 1.5 (≥ 2 with vibration).

### 5.1 Main bearings (6802 pair): new load case, the critical finding
> **Superseded in part by `FEA_report_v19_netload.md` (same day):**
> - The FEA confirms the load case. The final recommendation is a **50 mm spacing / 55 mm cartridge** (L10 1 306 h steady, 623 h at the 50 N peak). Mass becomes ≈ 478 g, T/W 2.56.
> - The FEA also found that the shaft compliance lets the eccentricity run away above ≈ 1 600–1 900 rpm unless the slot is pre-set to ≈ 10.7 mm.
> - The hand estimate below (40 mm, 590 N) is kept for the record.

- The rotor is **cantilevered from the drive end**. The two 6802s sit 20 mm apart in the cartridge (z = 283.5 and 303.5 mm). The rotor loads act far below them:
  - thrust 12 N at blade mid-span, z = 129 mm;
  - **the rod-force resultant at the crank-pin level, z ≈ −21 mm, 305–325 mm from the bearings**.
- The four rods carry a steady (0P) resultant ≈ 2 F_rod to the stationary eccentric pin (`mechanical_design_research.md` §4.7). The equal and opposite force acts on the rotor and has to be reacted by the main bearings:
  - 33 N nominal (CG on the pitch axis, 2290 rpm);
  - **60 N design** (the FEA's eccentric resultant; CG 5 mm aft).
- **This load is not in the FEA rotor model:** each spar foot carries 46 N, but these sum to zero. The bearing reactions were never calculated.

Reactions with v18 spacing (20 mm), belt 100 N at the pulley (z = 312.5), worst-case alignment [CALC, `brg.py`, `life.py`]:

| Case | Max bearing load | 6802 (SKF 61802: C 1.9 kN, C0 1.1 kN [M]) | 6902 (61902: C 4.36, C0 2.24 [M]) |
|---|---|---|---|
| Nominal (rod 33 N, thrust ⟂ rod) | 656 N | L10 177 h, s0 1.68 | 2 140 h, s0 3.4 |
| Design (rod 60 N, aligned) | 1 151 N | **L10 33 h, s0 0.96: fails** | 395 h, s0 1.95 |
| Slot (rod 60 N, belt 130, thrust 13.7) | 1 208 N | **28 h, s0 0.91: fails** | 342 h, s0 1.85 |

**60 N of rod force contributes ≈ 950 N at each bearing**, roughly 10 × the effect of the thrust.

Fix options, both [CALC]:

| Option | Design L10 / s0 | Mass vs v18 | T/W at 12 N |
|---|---|---|---|
| **A (selected): keep 6802-2RS, move bearing centres to ≥ 40 mm (cartridge 45 mm, 2 mm wall)** | **244 h / 1.87** (slot 198 h; nominal 1 064 h, s0 3.05) | −6.8 (catalogue 7.4 g each vs modelled 10.8) + 5.8 (cartridge) = **−1.0 g** | 2.58 |
| B: 61902-2RS pair at 30 mm spacing | 1 287 h / 2.88 | ≈ +16 g more than A | **2.50, fails the > 2.5 requirement** |

Option A gives ≥ 200 h at the worst case and ≈ 1 000 h at nominal, ample for a competition test campaign of tens of hours. The prerequisite is **blade CG on the pitch axis within ±1 mm** (already a design rule).
Other consequences:
- **Shaft bending at the lower bearing:** M ≈ 20 N·m at design gives **139 MPa rotating bending** in the 15 × 13 CFRP tube (82 MPa nominal) [CALC]. This is for the structural owner: add the rod resultant to the FEA rotor model and check hub deflection. The resultant shifts the rotor relative to the 14 mm eccentric, which changes pitch.
- Part numbers: SKF 61802-2RS1 or NTN 6802LLU. 2RS limiting speed is 17 000 rpm ≫ 2290 [M].
  - NTN 6802 LLU ₹422, ≈ 3 weeks backorder [R] (https://www.thebikeaffair.com/collections/ntn/products/ntn-6802-llu-2rs-chrome-steel-deep-groove-ball-bearing-15x24x5-mm).
  - SKF 61802-2Z 10-pack ₹5,834 [S Moglix].

### 5.2 Turntable bearing 6800
- It rotates only during vectoring moves, so the duty is **static**.
- The eccentric-pin load is 60 N at ≈ 21.5 mm above the bearing centre, giving M ≈ 1.3 N·m. Equivalent load ≈ Fr + 2M/d_m = 60 + 178 ≈ 240 N.
- **NSK 6800DD: C0 0.84 kN → s0 ≈ 3.5 ✓** [M] (https://www.nsk.com/engineering/6800dd-dgbb-sr.html).
- Risk: rotating and 4P loads on stationary rings cause false brinelling. Add a light axial preload (wave washer) and grease.
- SKF 61800-2RS1: ₹581 each in a 5-pack [R Moglix] (https://www.moglix.com/skf-10x19x5mm-deep-groove-ball-bearing-61800-2rs1-pack-of-5/mp/msnpkepmprmd9g); NTN 6800 ≈ ₹247 [S]. Catalogue mass 5 g vs 8.05 g modelled.

### 5.3 Blade pivot bushings (iglidur J, 8 mm long)
- The FEA gave p·v = 0.27 MPa·m/s at 1880 rpm. At 2290 rpm the load scales with rpm² (×1.48) and the speed with rpm (×1.22), giving **p·v ≈ 0.49 [CALC]**.
- The igus dry limit for iglidur J is **0.34 [M]** (https://www.igus.eu/info/plain-bearings-iglidur-j-material-data), so **dry running fails** at the new rated speed. Greasing roughly doubles the allowable to ≈ 0.68 (https://www.igus.eu/plain-bearing/wiki/px-v-value-and-lubrication) → SF 1.4.
- Decision:
  - keep the bushings, grease them, and wear-test (`experimental_testing_plan.md`);
  - lengthening to 12 mm would reach 0.33, still marginal dry;
  - 688 ball bearings work (L10 ≈ 70 000 h) but cost ≈ +23 g, so they were rejected.

### 5.4 Rod eyes (found during this check, not in v18)
- **Eccentric-pin end:** the rods orbit the stationary pin, so each Ø5.2 CFRP eye **turns a full revolution per rotor revolution** on the steel pin (0.60 m/s). Plain p·v is 0.72–1.84 MPa·m/s for 18–46 N [CALC], 2–5 × the dry polymer limit. **Use MR85ZZ (5 × 8 × 2.5, NSK C 305 N [M], 0.34 g)** in each eye:
  - L10 at 2290 rpm: 4 400 h at 36 N, 2 100 h at 46 N, 660 h at 68 N (46 N scaled to 2290 rpm).
  - The eye needs R6 (Ø12), which `cad_v17_report.md` already recommended for e/d.
- **Crank-pin end:** the joint oscillates about ±36° at 38 Hz. Mean p·v is 0.29–0.74 → marginal or failing. **Use 693ZZ (3 × 8 × 4, C 615 N [M], 0.83 g)** with a 4 mm eye boss:
  - n_eq = 38.2 Hz × 4 × 36°/360° × 60 ≈ 916 rpm → L10 ≈ 13 000 h at 68 N.
- The ISO 281 oscillation life is an upper bound (`mechanical_design_research.md` §4.6).
- Rod-eye bearings: MR85ZZ and 693ZZ, NSK or EZO, with Indian pricing to be quoted (₹50–250 each [HYP]).

### 5.5 Larger-bore main-bearing data (for the v21 shaft options; 2026-11-13)
Source: SKF catalogue 17000 (Rolling bearings), section 1.1 deep groove ball bearings, d 15–22 mm, pp. 268–269. Copy: https://baa.vn/document/6-and-16-series-skf-vong-bi-cau-ranh-sau-d17mm-7271-catalog1.pdf [M]. The SKF product pages (skf.com … productid-61803/61804) need JavaScript and could not be read.

| Bearing | d × D × B (mm) | C (kN) | C0 (kN) | Reference / limiting speed (rpm) | Mass (kg) |
|---|---|---|---|---|---|
| SKF 61802-2RS1 (v21 baseline, §5.1) | 15 × 24 × 5 | 1.9 | 1.1 | – / 17 000 | 0.0074 |
| SKF 61803 | 17 × 26 × 5 | 2.03 | 1.27 | 56 000 / 34 000 | 0.0075 |
| SKF 61803-2RS1 | 17 × 26 × 5 | 2.03 | 1.27 | – / 16 000 | 0.0082 |
| SKF 61804 | 20 × 32 × 7 | 4.03 | 2.32 | 45 000 / 28 000 | 0.018 |
| SKF 61804-2RS1 | 20 × 32 × 7 | 4.03 | 2.32 | – / 13 000 | 0.018 |

- Cross-check only, not used for sizing: NSK 6803DD (Cr 2.89, C0r 1.57 kN, 7 g) and NSK 6804DD (Cr 4.40, C0r 2.47 kN, 17 g), from https://www.nsk.com/engineering/6803dd-dgbb-sr.html and https://www.nsk.com/engineering/6804dd-dgbb-sr.html. These were read through a page summariser; verify before citing. NSK quotes higher dynamic ratings than SKF for the same size.
- All of these exceed the 2400 rpm rotor speed by a wide margin (2RS1 limiting speed 13 000–17 000 rpm).

## 6. Controller

**Raspberry Pi Pico 2 (RP2350), ₹517 incl. GST [S robu]** (https://st.robu.in/product/raspberry-pi-pico-2), 3 g. It is used as the module controller for the bench, demo and viva. In flight, the vehicle flight controller takes these roles with the same signals.
- **ESC:** bidirectional DShot600 through PIO, giving eRPM telemetry for closed-loop rotor speed. Library: https://github.com/bastian2001/pico-bidir-dshot (RP2040 tested; RP235x support listed, not yet confirmed by its author, so the RP2040 Pico at ₹275–390 is the fallback).
- **Servo:** Dynamixel Protocol 2.0 on half-duplex UART at 3.3 V, native to the XL330. Thrust direction = turntable angle + the calibrated offset φ₀. **The thrust points ALONG the eccentric direction: φ₀ = +0.5° (CFD B0), +1.0° (E15), −4.5° (E16); LOM-1 +21.8°** (`kinematics_vectoring_report.md` §4.2). The "≈ 90° ahead" in `CFD_results_v16.md` §4 is the raw atan2(Fx, Fy) measured from +y, not an offset. The controller uses φ₀ ∈ [−5°, +22°], trimmed on the stand (C-5 corrected 2026-11-12).
- **Inputs:**
  - hall index on the turntable (A3144 module ₹28 [S] https://st.robu.in/product/hall-magnetic-sensor-module, or DRV5032);
  - optional once-per-rev hall on the rotor;
  - ESC current telemetry for power logging.
- **Safety:** arming interlock and hard kill (`mechanical_design_research.md` §9).
- **Mass:** not counted in module mass (vehicle electronics, like the battery). If the organisers count it, add +3 g and T/W becomes 2.57.

## 7. Mass and T/W update (CAD v18 → v18 + this selection)

| Change | Δ mass (g) | Basis |
|---|---|---|
| Motor V2812 (78.6 incl. 250 mm leads) vs 68.0 envelope | +10.6 | [M]; trimming leads saves ≈ 2–4 g [HYP] |
| Shaft pulley 60T → 72T and 7 → 11 mm wide (spoked rim scales ≈ R × width) | +3.9 | [CALC from CAD 4.41 g] |
| Motor pulley 7 → 11 mm wide | +0.9 | [CALC] |
| Belt 9 mm vs 6 mm | +1.0 | [HYP] |
| ESC Tekko32 5.8 + capacitor 2 vs 10 | −2.2 | [M] |
| Servo XL330-M288-T 18.0 vs 21.9 | −3.9 | [M] |
| 6802 pair at catalogue 7.4 g each vs 21.64 modelled | −6.8 | [M] |
| Cartridge 25 → 45 mm, wall 2.5 → 2 mm | +5.8 | [CALC] |
| 6800 at catalogue 5 g vs 8.05 | −3.0 | [M] |
| 4 × MR85ZZ + larger eyes (R6) | +1.9 | [M] + [CALC] |
| 4 × 693ZZ + eye bosses | +3.8 | [M] + [CALC] |
| Hall sensor + magnet (+ wiring) | +1.0 | [HYP] |
| **Total** | **+12.9** | |

- **Module: 460.9 → ≈ 473.8 g. T/W at 12 N = 12 / (0.4738 × 9.80665) = 2.58** [CALC] (v18: 2.65). The minimum thrust for T/W 2.5 is now **11.62 N**.
- At the e = 15 slot setting (≈ 13.7 N at 2290 rpm), T/W ≈ 2.95.
- The motor-mass delta against the 68 g assumed in v18 is **+10.6 g**. All other changes net to +2.3 g.
- Sensitivities:
  - choosing bearing option B (61902 pair) instead of A drops T/W to 2.50;
  - counting the controller (+3 g) gives 2.57;
  - the MN4010 motor would give 2.42.

## 8. Cost (prototype, one module, INR, incl. GST where known)

| Item | INR | Basis |
|---|---|---|
| V2812 KV925 motor | 4,604 | [R Electropi] |
| Tekko32 F4 45A (4-pack incl. 3 spares) | 8,523 (≈ 2,130 each) | [S robu] |
| XL330-M288-T (import) | ≈ 3,500 | [HYP: US$27.49 + shipping/duty] |
| Gates 2MGT 9 mm belt (import), 16T Al pulley, brass m 0.8 15T pinion | ≈ 1,500 | [S] / [HYP] |
| 2 × 6802LLU, 1 × 61800-2RS1, 4 × MR85ZZ, 4 × 693ZZ | ≈ 2,500 | [R] / [HYP] |
| Pico 2 + hall sensors + capacitor | ≈ 700 | [S] |
| **Total drive and actuation** | **≈ 21,300** (≈ 15,000 without the ESC spares) | |

## 9. Reproducibility
The calculation scripts were run from the session scratchpad and are reproduced here in words so they can be re-created:
- `motor.py`:
  - Kt = 60/(2π·KV); I = T_m/Kt + I0; V = n/KV + I·Ri; throttle = V/(21.0 × 0.95); copper loss = I²Ri.
  - T_m = P/(ω_rotor · ratio · 0.95).
- `brg.py` / `life.py`:
  - Rigid shaft, two bearing supports at z = 283.5 and z = 283.5 + spacing (upper fixed at 303.5); moments about the upper bearing.
  - Loads: belt at z 312.5, thrust at z 129, rod resultant at z −21.
  - L10h = (C/P)³ × 10⁶ / (60 × 2290).
- z-coordinates are from `cyclorotor_v18.lsp` (`c18:z`, `c18:build-fixed`).

## 10. Open items
1. Bench duty test of the motor (thermal), measured Ri and KV, and belt temperature/tooth wear after 30 min at A.
2. Measure the actual rod resultant: load cell on the turntable reaction or servo current. Until then, 60 N stays the design value.
3. FEA owner: add the rod resultant (33 / 60 N at z ≈ −21) to the rotor model. Check the shaft rotating-bending stress (82 / 139 MPa) and the hub shift relative to the eccentric.
4. Confirm the V2812 pole count and shaft diameter, and the XL330 stall current, on receipt.
5. Ask the organisers whether the controller counts in module mass (with the battery and ESC questions in `challenge_requirements.md`).
