# Hand-over: drivetrain and actuator selection (Stage 2 deliverable 5, R2)

Date: 2026-11-12. Full write-up: `docs/research/component_selection.md`. Catalogue rows appended to `component_catalog.csv` (dated 2026-11-12).

## Decided
| Item | Part | Key numbers |
|---|---|---|
| Motor | T-Motor Velox V2812 KV925, 6S, 78.6 g | Package C, 2445 rpm, production CFD (`cfd/results/cyclo2d_og_prod/summary_v18.json`): 329 W central / 408 W high edge → 13 450 motor rpm, 0.246 / 0.305 N·m, 24.8 / 30.6 A, 80 % throttle (`component_selection.md` §3c) |
| Belt | Gates 2MGT (GT3) **12 mm**, **88T shaft / 16T motor = 5.5 : 1**, 260 mm (130T) | SF 2.06 central / 1.66 high edge at 13 450 rpm (Gates LP&P manual p. 17); 9 mm fails (1.17) |
| ESC | iFlight BLITZ E55 Single, 4.7 g (+ 1.0 g capacitor) | 45 % central / 56 % high edge of 55 A; BLHeli_32 bidirectional DShot |
| Vectoring | Dynamixel XL330-M288-T (18 g), multi-turn mode, **m 0.8 spur 68T turntable / 15T brass pinion (4.53 : 1)** | 20 kg·cm stall at turntable vs 6 (12 with SF 2) needed; full 360°, 136 °/s |
| Main bearings | 2 × 6802-2RS (SKF 61802-2RS1 / NTN 6802LLU), **centres 50 mm apart (FEA v19)** | L10 1 306 h at the steady 35 N resultant, 623 h at the 50 N peak, 415 h at 60 N; s0 ≥ 2.2 |
| Turntable | NSK 6800DD / SKF 61800-2RS1 | static, s0 ≈ 3.5; add wave-washer preload |
| Rod eyes | 4 × MR85ZZ (eccentric end), 4 × 693ZZ (crank end) | plain eyes fail p·v |
| Blade pivots | iglidur J 8 mm, **greased** | dry p·v 0.49 > 0.34 at 2290 rpm |
| Controller | Raspberry Pi Pico 2 + hall index on turntable | off-module |

**Mass:** 460.9 → ≈ 478.2 g (+17.3 g; the motor alone is +10.6 g vs the 68 g envelope; the 55 mm cartridge adds +10.2 g). **T/W at 12 N = 2.56**; the minimum thrust for 2.5 is 11.73 N. (The first selection pass had 473.8 g / 2.58 with a 45 mm cartridge.)

## Findings for other owners
1. **The rod-force resultant (33 N nominal / 60 N design) acts on the cantilevered rotor ≈ 305–325 mm below the 6802 pair.**
   - With v18's 20 mm spacing, the bearing loads are ≈ 1.15 kN. That gives L10 33 h and s0 < 1, which fails.
   - It also gives 139 MPa rotating bending in the 15 × 13 shaft at the lower bearing.
   - The FEA rotor model does not include this net load: the 46 N spar-foot loads cancel each other. **Action for FEA:** add the net load case and check the hub shift relative to the eccentric.
2. The HS-5085MG makes only 3.6 / 4.3 kg·cm (maker). With the 4.5 : 1 pinion it would move the turntable only about ±13°, so v18 cannot actually vector ±60°.
3. MN4006 KV380 at 3.75 : 1 cannot reach 8 588 rpm on 6S: it needs 24.7 V.

## CAD changes needed (for the CAD owner, v19)
| Parameter / part | v18 | Change to |
|---|---|---|
| `C18_PUL_TEETH` / `C18_MPUL_TEETH` | 60 / 16 | **72 / 16** (pitch r 22.918 / 5.093) |
| `C18_PUL_H` | 7.0 | **11.0** (9 mm belt, flanged) |
| `C18_MOTOR_DIST` | 75.0 | 75.9 for a 244 mm / 122T belt (slotted mount ±2 mm) |
| `C18_MOTOR_G`, motor envelope | 68.0, R 23 × H 25 | **78.6**, envelope ≈ R 17.5 × H 32 incl. bell [HYP, check drawing]; part name `Motor_V2812_KV925` |
| `C18_CART_L`, bearing positions | 25.0, centres 20 mm apart | **55, centres 50 mm** (lower bearing stays at z 283.5); wall 2 mm (`C18_CART_RO` 14.0); extend upwards, pulleys move up 30 mm with it, so a motor standoff or raised pad is needed |
| `C18_ECC` slot range / setting | slot 12–16, e 14 | **slot 10–16 mm, static setting ≈ 10.7 mm** (gives e_eff 14.0 at 2290 rpm under load; trim on the rig). Model the build at e = 10.7 and also check clearance at e = 16 |
| Main bearing solids | solid steel rings, 21.64 g | catalogue mass 7.4 g each (density override or purchased mass) |
| Turntable bearing mass | 8.05 g | 5.0 g |
| `C18_SERVO_G`, envelope, name | 21.9, 29 × 13 × 30, `VectorServo_HS5085MG_class` | **18.0, 20 × 34 × 26** [M XL330 nominal size, check], `VectorServo_XL330_M288` |
| Gear: `C18_GEAR_H`/`C18_PINION_R` | rim r 27, pinion r 6 | m 0.8: turntable pitch r **27.2** (68T), pinion r **6.0** (15T, brass) |
| `C18_EYE_R` | 4.5 | **6.0** (MR85ZZ OD 8 at the eccentric end; 693ZZ OD 8 at the crank end with 4 mm boss) |
| `C18_PURCHASED` | ESC 10, belt 2 | ESC **7.8**, belt **3**, + "Hall_index" 1, + "RodEye_bearings" (4 × 0.34 + 4 × 0.83 = 4.7) |
| Note | — | blade pivot bushings greased (BOM note) |

After the change, re-run the collision sweep, including e = 10 mm (new slot end). The bigger pulley and the 30 mm taller cartridge put the motor-pulley height on the V2812 shaft in question. The Campbell analysis was re-run for the new span (§ FEA v19 below). The expected module is ≈ 478 g.

## FEA v19 follow-up (net rod resultant), 2026-11-12
Full report: `docs/research/FEA_report_v19_netload.md`. Scripts: `tools/fea/cage_netload.py`, `tools/fea/post_netload.py`. Runs: `tools/fea/runs/netload/`. Data and figures: `docs/research/figures/fea_v19/`. CalculiX ran with 2 threads; the CFD job was not touched.
- **Load verified:** the mean pin resultant is 34.8 N at 2290 rpm (peak 50 N). It comes from pitch inertia (F = ∂⟨T_pitch⟩/∂e, which matches LOAD-1 exactly), not from the CG offset.
- **Bearings:** spacing 20 / 40 / 45 / 50 mm gives L10 149 / 802 / 1 041 / 1 306 h at 35 N and 62 / 368 / 489 / 623 h at the 50 N peak. The equilibrium reactions match the spring-model reactions within 2 %. **Recommendation: 50 mm, cartridge 55 mm.**
- **Shaft 15 × 13:** 69 / 119 MPa rotating bending at 35 / 60 N, independent of spacing. SF 2.2 / 1.3 against the 150 MPa screening allowable. Use an Al sleeve or bonded bearing seat.
- **Critical:** the shaft overhang gives 0.08–0.12 mm/N at the crank pins, so 35 N shifts the rotor ~3–4 mm away from the eccentric, which adds to e. The resultant grows with e (40 N at 15 mm, 70 N at 18 mm).
  - **With the slot at 14 mm, no equilibrium exists above ≈ 1 590–1 905 rpm: an eccentricity runaway before the rated speed.** Spacing does not fix this.
  - **Fix for v19:** pre-set the slot to ≈ 10.7 mm, which loads to 14.0 mm at 2290 rpm, with the fold at ≈ 2 515 rpm. Extend the slot to 10–16 mm. Limit speed to ≤ 2 400 rpm, and trim the setting on the spin rig with a pitch measurement.
  - Thrust then no longer scales with rpm², because e_eff rises with speed.
- **Campbell, sprung bearings, 1700–2400 rpm:** 50 mm spacing gives 1P ≥ 50 %, 4P ≥ 19 % (2290 rpm: 56 % / 33 %). v18 20 mm gives 35 % / 12 %.
- A 20 × 18 shaft halves the shift but puts a mode on 4P at ≈ 1 880 rpm (3–4 %) and needs 20 mm bearings. Not for v19; it is a Stage 3 stiffness study.
- Also noticed (not analysed): the Ø3 crank pins carry the 46 N rod force at up to ≈ 20 mm lever, i.e. ≈ 350 MPa bending [CALC, rough]. The structural owner should check this.


## Structural template evidence + CAD v19 final re-check (2026-11-12, latest)
- **Outputs:**
  - `docs/research/FEA_template_tables.md`: setup table, results table, stiffness/Campbell tables, limitations;
  - figures in `docs/research/figures/fea_template/` (40 files: von Mises / displacement for each component, mode shapes, Campbell with 1P/2P/4P, `eeff_final.png`, `stats.json`, `final_summary.json`, `campbell_2P.csv`);
  - `docs/research/figures/workflow/power_signal_flow.png`.
- **Scripts:**
  - `tools/fea/template_fea.py`: blade (new, C3D15), spiders, crank + pin, eccentric pin / turntable, frame variants;
  - `tools/fea/render_frd.py` (matplotlib .frd renderer; VTK is blocked by Windows application control);
  - `tools/fea/render_template.py`, `tools/fea/post_final.py`;
  - `cage_netload.py final` (env `CART_Z0=267 BLADE_SHELL_G=14.5`);
  - `tools/fea/power_signal_flow.py`.
- **Final-geometry results (L1, L4, L8):**
  - mean pin resultant 31.6 N (peak 45.5 N);
  - 6802 L10 1 737 / 844 / 370 h;
  - shaft 116 MPa at 60 N (FOS 1.29 against the 150 MPa screen);
  - blade skin 33.8 MPa, spar 53 MPa, tip twist 0.58°;
  - upper spider with the L4 hub is OK (bond-edge stress ≤ 4 MPa).
- **Margins that drop (for the CAD v19 / risk owners):**
  1. **The frame upper plate is too flexible** (cartridge tilt 2.9°, 0.27 mm/N). The eccentricity pre-set would have to be ≈ 3 mm. **Add 3 CFRP struts (5 × 3 tube) from a cartridge-top collar to the standoff tops, plus a 46 mm motor pad with a 10 mm core.** Result: 0.005 mm/N, **pre-set 11.3 mm**, fold 2 630 rpm. Cost ≈ +20 g, so **T/W ≈ 2.52**.
  2. Lower-plate frame mode at **162.5 Hz is 6.4 % from 4P at rated**. Lower-plate core 5 → 8 mm (+1.5 g, ≈ 250 Hz est.).
  3. 2P crosses the rotor forward whirl at 1 880–2 000 rpm (C-15). Pass through on spin-up; match the blades.
  4. Lower spider bosses: p99 102 MPa, peak 207 MPa. Add a 2-ply doubler.
  5. Ø3 crank pin: 273 MPa (FOS 2.4 [HYP]) and ≈ 0.6° pitch error. Specify a hardened dowel; Ø4 is the option.
- **`component_selection.md` fixes:**
  - C-4: servo demand 1.4 / 2.8 kg·cm;
  - C-5: thrust along the eccentric, φ₀ ≈ +0.5°;
  - C-16: belt SF 1.95 / 1.43 in §0.
- C-15 is resolved in `FEA_template_tables.md` §3.
- **Known issue:** an orphaned Windows Python process (`template_fea.py blade`, PID 19976) from a killed slow run may still be using one CPU core. I was not permitted to stop it. It does not touch WSL; it can be ended from Task Manager.
- **WSL memory:** a 225 k-node blade deck was OOM-killed (7 GB). Only the ccx process died; the CFD run was unaffected. `template_fea.py` now refuses models above 70 k nodes.

## Not done / open
- Motor thermal (no propeller airflow) is the residual R2 risk. Bench test 5 min at rated, 60 s at slot, measure Ri. Back-up motor: iFlight XING2 3110 KV900.
- No Indian seller was found for the XL330 (import, ≈ ₹3,500). The India-stock fallback is the Feetech STS3032, but it is weaker.
- `design_recommendation.md` R2/R3 rows and `README.md` were not edited (outside this brief). Suggested R2 text: "Closed 2026-11-12: V2812 KV925 + 4.5 : 1 9 mm GT3 + Tekko32 45A 6S; residual = motor thermal (bench test). New: main-bearing spacing 50 mm and eccentric pre-set ≈ 10.7 mm (rod resultant; `FEA_report_v19_netload.md`)."

## CAD v20 changes (frame minimum-mass study + as-built v20 check, 2026-11-13)
Requirement (from the coordinating session): fold ≥ 2 520 rpm with the slot pre-set; pre-set within the 10–16 mm slot; frame modes ≥ 10 % from 1P/2P/4P over 1 700–2 400 rpm.

**Result: the v20 as built (`cyclorotor_v20.lsp`, 474.7 g, T/W 2.58) meets it.** Nothing in the frame needs to change. Numbers are in `FEA_template_tables.md` "v20 update": total compliance 0.084 mm/N, pre-set **11.3 mm**, fold 2 640 rpm (2 360 rpm at +25 % compliance), frame modes 188 / 190 Hz (≥ 17.7 %), strut SF 3.3.

Final frame spec (= v20 parameters, confirmed):
| Parameter | Value | Why |
|---|---|---|
| `C20_STRUT_N` / `_RO` / `_RI` | **3 / 2.5 / 1.5** (CFRP 5 × 3) | 4 × 2 and 4 × 3 buckle (SF 0.9–1.5); 2 struts are anisotropic and buckle |
| Collar / feet | as v20 (`C20_COLLAR_*`, Al feet on the standoff tops) | |
| `C20_PAD_W` / `_CORE` / `_SKIN` | **46 / 10 / 0.5** | belt-pull lean 0.64 mm; a 20–30 mm web gives 1.9–2.7 mm |
| Lower plate | **0.3/12/0.3 (12.6 mm, L10)** | **required:** 0.5/8/0.5 gives only 164 Hz (2 % from 4P) once core shear is modelled |
| `C20_ECC_SLOT` / static setting | 10–16 / **11.3 mm** (trim on the rig) | |
| Rpm limit until the fold is measured | 2 400 | |

**Mass options that save ≥ 5 g** (sent to cad-v20):
- **M1 standoffs 6 × 4 → 6 × 5 (`C20_STANDOFF_RI` 2.0 → 2.5): −11.3 g.** No change in compliance or modes in the calibrated model, because the struts and plates are anchored at the standoff ends / vehicle bolts.
  - Condition: the vehicle mounts at both plates' standoff bosses (unchanged interface rule).
  - Strut force 252 N goes into the standoff-top foot, so check the foot bond on the 0.5 mm wall.
- Not ≥ 5 g, optional: M2 upper plate 0.3/14/0.3 everywhere (pad included): −3.6 g, same compliance and modes; the plate becomes 14.6 mm thick.

**Other fixes, confirmed:**
- spider-boss doubler (one face, 0.5 mm): peak ≈ 138 MPa, FOS 1.09; check by boss coupon;
- Ø4 hardened crank pin + 684ZZ: FOS ≈ 5.8, ≈ 0.2° pitch error;
- rods 2 mm: Euler SF 8.3.

**Bom-manufacturing questions:**
- **M1:** see above.
- **M2:** usable. With struts the cartridge moment goes into the struts. The plate joint carries mainly in-plane bearing (≈ 10 MPa on 2 × 0.3 mm skins at the bore) if the cartridge is bonded through the full plate with its flange. Strut anchors are on the standoff feet, not in the skins.
- **Spar 8 × 6.4:** no objection. 61 MPa (FOS 2.45); torsion 16 MPa. Use a bonded and cross-pinned crank joint, not a clamp, on the 0.8 mm wall. Custom tube availability is the risk.
- **Lighter actuator:** feasible in principle. Demand at the servo shaft is 0.033 N·m. A 298:1 micro metal gearmotor with a magnetic encoder plus a 1 g driver is ≈ 11–12 g [HYP, verify the datasheet], which saves ≈ 6 g. But position control, holding current and homing move into the Pico firmware. Keep the XL330 for v20; it's a Stage 3 option.

New scripts:
- `tools/fea/frame_opt.py`: parametric frame (struts, plates, pad, standoffs, calibrated plate stiffness, 4-direction compliance, modes, buckling, mass);
- `tools/fea/plate_solid.py`: layered sandwich plates;
- `cage_netload.py final` with `FINAL_TAG=_v20 EPIN_R=2.0 EPIN_RHO_X=1.9`.

Results:
- `docs/research/figures/fea_template/frame_opt.csv`, `v20_summary.json`;
- `tools/fea/runs/frameopt/frame_opt*.json`, `tools/fea/runs/plates/*.json`.

### CAD v20 changes, addendum: motor-pad root fix (CRITICAL, sent to cad-v20)
Checked with a layered skin/core/skin solid of the upper plate + pad (`tools/fea/pad_v20.py`); the struts hold the cartridge; belt pull 130 N at the pulley, ≈ 50 mm above the pad mid-plane.

**As built (PAD_R0 26):** pad tilt 20° (15° at 100 N), pulley lean 19 mm, plate skins ≈ 970 MPa. The 11 mm pad butts against the 6 mm hub; its top skin ends free, so the root moment goes through soft core.

| Parameter | v20 | v20.1 |
|---|---|---|
| `C20_PAD_R0` | 26 | **14.5**: pad starts at the cartridge bore, bonded to the cartridge OD over its full 11 mm |
| Cartridge flange | 3 lugs at 90/210/330° | **full-round flange to r 23, or a 4th lug at the motor angle 30°**, bonded to the pad top and bottom skins |
| New `C20_PAD_ROOT_S` | — | **42**: dense core insert (Rohacell 200 WF class: ≥ 200 kg/m³, shear strength ≥ 3 MPa) from the bore to s = 42 mm along the motor arm, ≈ +2.0 g |
| Mass | | ≈ +2.5 g in total → module ≈ 477 g, T/W ≈ 2.56 |

**Result:**
- tilt 0.26° at 130 N (0.20° at 100 N), pulley lean 0.23 mm;
- pad skin 44 MPa;
- core transverse shear p99 0.2 MPa.

Also confirmed by FEA: Ø4 crank pin 120 MPa (FOS ≈ 5.5), crank 82 MPa (FOS ≈ 3.2), tip 0.13 mm. Figures: `docs/research/figures/fea_template/v20_*`.

### v20.1 as-built verification (re-export 00:30, 468.4 g, T/W 2.61): PASS
`tools/fea/pad_v20.py`, as-built mode: pad bonded round the cartridge OD over 11 mm; 4th lug pair 10 × 23 mm at 30°; dense root core to s = 42; lugs integral with the strut-braced cartridge.
- **Motor pad:** tilt 0.21° at 100 N / 0.28° at 130 N; lean 0.19 / 0.25 mm. Pad skin p99 35–45 MPa (max 90). Root-insert shear p99 0.3 MPa (max 2.9, strength ≈ 3.5).
- **Condition:** the lugs must be rigid with the cartridge and bonded to the pad skins. As free plates the tilt would be about 1.25°.
- **Frame modes and fold:** unchanged from v20; the pad mass change is below 5 g. Frame 188 / 190 Hz; fold 2 640 rpm; pre-set 11.3 mm.
- Figure: `figures/fea_template/v20_1_pad_asbuilt_vm.png`. Tables updated (`FEA_template_tables.md`, v20 update).

## CAD v21.1 changes: 2P/whirl fix for design point S (2026-11-13)
**Problem (Campbell on the v21 rotor, `tools/fea/window_v21.py`, mode tracks re-built by continuity):**
- The 15 × 11.5 shaft puts the cage forward-whirl image at 70.6 / 74.2 / 76.3 / 78.6 Hz at 2400 rpm, for bearing supports of 7.5 / 15 / 30 N/µm / rigid. 2P at 2400 rpm is 80 Hz.
- **No rpm between 1950 and 2600 is ≥ 10 % from 1P/2P/4P/frame** over the realistic support bracket of 7.5–30 N/µm. The support stiffness is uncertain: 6802 contact stiffness plus the frame in series.
- Figure: `figures/fea_template/safe_rpm_window_v21.png`.
- **Also found:** with the 0.008 mm/N frame, v21's fold at +25 % compliance is **2 595 rpm**, below the study's 2 640 rpm (1.1 × 2400). The study estimated 2 669.

**Options (window = rpm range ≥ 10 % from every line for supports 7.5–30 N/µm; ≥ 13 N needs ≥ 2 375 rpm; Δm vs v21):**

| Option | Window (rpm) | Fold nominal / +25 % (rpm) | Δm (g) | Verdict |
|---|---|---|---|---|
| v21 as built (15 × 11.5, 6802, span 50) | 1 900 only | 2 900 / 2 595 | 0 | ✗ |
| 15 × 13 (v20 shaft) | 2 200–2 550 | 2 705 / 2 420 ✗ | −15.1 | ✗ fold +25 %; shaft FOS ≈ 1.6 |
| 15 × 12.5 | 2 350–2 550 | 2 780 / 2 490 ✗ | −9.8 | ✗ fold +25 %; shaft FOS ≈ 1.84 |
| 15 × 11.5, span 70 | 1 900, 2 550 | 2 895 / 2 585 | +11.1 | ✗ |
| 17 × 14 (61803), span 50 / 70 | 2 100 / 2 100–2 150 | > 3 000 / 2 745–2 750 | +0.1 / +11.2 | ✗ (below 2 375 rpm) |
| 20 × 18 (61804), span 50 / 70 / 90 | 2 250 / 2 250–2 350 / 2 200–2 350 | > 3 000 / ≈ 2 850 | +14.4 / +24.7 / +35.1 | ✗ (below 2 375 rpm) |
| 20 × 17 (61804), span 50 / 70 | 2 450 / 2 450–2 550 | > 3 000 / > 3 000 | +28.7 / +40.0 | span 70 OK but heavier |
| **20 × 17.5 (61804), span 70** | **2 350–2 500** (2 450–2 500 even with rigid bearings) | **> 3 000 / 2 980** | **+32.5 (+2.5 upper hub) ≈ +35** | **✓ recommended** |
| 20 × 17.5, span 90 | 2 350–2 550 (also with rigid bearings) | > 3 000 / 2 970 | +43.3 | ✓ most robust, +11 g more |
| Detuning mass 20–30 g on the lower hub | none | unchanged | +20 to +30 | ✗ moves the whirl by only about 1 Hz |

Mass basis: shaft CFRP 1.55 g/cc. Bearing masses: SKF 61804-2RS1 0.018 kg vs 61802-2RS1 0.0074 kg (`component_selection.md` §5.5, SKF catalogue 17000). Cartridge 6061, wall 1.5 mm, length = span + 7.

**Recommended (v21.1): 20 × 17.5 CFRP shaft on SKF 61804-2RS1, bearing span 70 mm; rated speed stays 2400 rpm.**
- Margins at 2400 rpm: 11.5–15.6 % over 7.5–30 N/µm; 1.5 % only in the rigid-bearing limit.
- The 2P crossing moves to ≈ 2 900 rpm (forward whirl 92–100 Hz).
- 4P is 13 % from the backward whirl (≈ 141 Hz) at 30 N/µm.
- Frame 188 Hz is 17.7 % above 4P.
- Fold: no fold up to 3 000 rpm nominal; 2 980 rpm at +25 % compliance (fixes the v21 fold shortfall too).
- Bearings: reaction ≈ 262 N at the 35 N net load (span 70) against C = 4.03 kN gives L10 ≈ 2.5 × 10⁴ h; s0 > 8.
- Shaft stress 32 MPa at 35 N (≈ 55 MPa at the 60 N design load): FOS ≈ 2.7 vs the 150 MPa screen [FEA, `window_v21.json`].
- Thrust 13.27 N at 2400 rpm.
- **Mass:** 477.4 → ≈ 512 g, **T/W ≈ 2.64 at 13.27 N (2.59 at 13.00 N)**. That is above the official 2.5, but below the margin study's 2.75 target. If mass must be recovered, the M2 upper plate (−3.6 g) and M4 actuator (≈ −6 g) are the listed levers.

| CAD parameter (v21 → v21.1) | Value |
|---|---|
| `C21_SHAFT_RO` / `C21_SHAFT_RI` | 7.5 / 5.75 → **10.0 / 8.75** (CFRP 20 × 17.5, roll-wrapped) |
| Main bearings | 6802-2RS → **SKF 61804-2RS1** (20 × 32 × 7): `C21_BRG_RO` 12.0 → **16.0**, `C21_BRG_RI` 7.5 → **10.0**, `C21_BRG_W` 5.0 → **7.0**, catalogue mass 18 g each |
| `C21_BRG_SPAN` | 50 → **70** (cartridge length = span + W = 77); lower bearing stays at z ≈ 269.5; the cartridge and pulleys move up 20 mm |
| `C21_CART_RO` / `C21_CART_RO_MID` / `C21_CART_LAND` | 14.0 / 13.5 / 6 → **17.5 / 17.0 / 8** (wall 1.5 mm, 6061) |
| Upper-plate bore, `C21_PAD_R0`, strut collar inner radius | follow the cartridge OD 35: pad bore 14.5 → **18.0**; collar and lugs re-sized to the new OD (lug end r 23 → 26.5) |
| `C21_HUB_RI` (both hubs; shaft bore) | 7.55 → **10.05**. `C21_HUB_RO_UP` 11.5 → **13.5** (L4 reverted to keep a 3.5 mm wall), ≈ +2.5 g |
| Spider hub bore, shaft pulley bore | 15 → **20** mm |
| Motor riser / pulley height | the shaft pulley rises 20 mm → raise the motor seat 20 mm (riser), or re-check the belt plane |
| Rated rpm / limit / pre-set | 2400 / 2420 unchanged; static eccentric pre-set **12.6 mm** (12.56 [CALC], total compliance 0.0416 mm/N incl. frame) |

Re-check after the CAD build:
- collision sweep;
- pad-root model at the new bore;
- frame modes (cartridge mass +14 g);
- Campbell on the as-built v21.1 (`window_v21.py`).

### v21.1 update: justified support-stiffness bracket → lighter fix (2026-11-13)
**Bearing radial stiffness** (`tools/fea/bearing_stiffness.py`: Hertz point contact per Harris & Kotzalas / Hamrock–Brewe; conformity 0.52 / 0.53; ball set fitted to the SKF C0 via ISO 76 [HYP]):

| Bearing | 100 N | 200 N | 300 N | 500 N |
|---|---|---|---|---|
| 6802 | 43 | 54 | 62 | 73 |
| 61804 | 45 | 57 | 65 | 77 |

Values in N/µm. Radial clearance (6–15 µm) changes them by < 10 % at ≥ 200 N.

**Frame in series** (calibrated v21 frame beam model, unit lateral load at each bearing seat): **12.5 N/µm at the lower 6802, 11.8 N/µm at the upper** (`runs/frame_kbrg_v21.json`).
- Series: 1/(1/60 + 1/12) ≈ **10 N/µm nominal**.
- **Justified bracket ≈ 7–14 N/µm**: frame ±30 %, bearings 40–100 N/µm, seat compliance not modelled.
- The earlier 30 N/µm and rigid cases are not physical for this frame and are dropped.

**Windows over 7.5–15 N/µm** (re-tracked; figures `safe_rpm_window_*_bracket7-15.png`):

| Option | Window (rpm) | Margin at 2400 (7.5 / 15 N/µm) | Fold nominal / +25 % | Δm (g) |
|---|---|---|---|---|
| v21 as built | 1 900, 2 500–2 550 | 11.8 % / 7.2 % ✗ | 2 900 / 2 595 ✗ | 0 |
| 15 × 12.5 | 2 300–2 550 | 17.3 / 13.9 % | 2 780 / 2 490 ✗ (shaft FOS ≈ 1.84) | −9.8 |
| **20 × 17, 61804-2RS1, span 50** | **2 350–2 450** | **13.5 / 12.0 %** | **no fold < 3 000 / no fold** | **+28.7 (+2.5 upper hub)** |
| 20 × 17.5, 61804-2RS1, span 70 | 2 300–2 500 | 15.6 / 13.0 % | no fold / 2 980 | +32.5 (+2.5) |

**Revised recommendation: 20 × 17 CFRP shaft on SKF 61804-2RS1, span unchanged at 50 mm** (cartridge 57 mm, +2 mm for the 7 mm bearings).
- This is the lightest option meeting all of: window containing 2400 rpm, ≥ 13 N, fold +25 %, shaft FOS ≥ 2.
- Shaft 27.5 MPa at 35 N (≈ 47 MPa at the 60 N design) → FOS ≈ 3.2.
- 61804 reaction 327 N → L10 ≈ 1.3 × 10⁴ h, s0 7.1. Pre-set 12.6 mm.
- **Mass ≈ +31 g → ≈ 509 g, T/W ≈ 2.66 / 2.60.**
- The CAD change is smaller than the span-70 version: no pulley or motor shift.

v21.1 CAD parameters for this choice:
- `C21_SHAFT_RO/RI` 10.0 / 8.5;
- bearings SKF 61804-2RS1: `BRG_RO` 16, `BRG_RI` 10, `BRG_W` 7;
- `C21_BRG_SPAN` 50 (unchanged);
- cartridge RO 17.5, wall 1.5, length 57;
- hub bores 10.05, `HUB_RO_UP` 13.5;
- spider hub bore and pulley bore 20;
- pad bore 18.0; collar/lugs follow the cartridge OD 35;
- rated 2400 / limit 2420 / pre-set 12.6 mm.

**Other mass levers with FOS ≥ 2** (for the margin study; [CALC] scaled from the FEA cited):

| Lever | Δm (g) | Governing check after the change | Notes |
|---|---|---|---|
| M2 upper plate 0.3/14/0.3, pad included | −3.6 | struts carry the tilt: compliance 0.007 mm/N, modes 186/188 Hz (calibrated frame), lean 0.69 mm | plate 14.6 mm thick (+8.6 mm): z-stack change |
| Eccentric pin Ø5 → Ø4 (in the Al insert) | −1.6 | pin 50 × (5/4)³ ≈ 98 MPa vs hardened-dowel 400 MPa → FOS 4.1 (from FEA `ecc_insert`) | insert bore Ø4 |
| Rods 2 → 1.5 mm (eye bosses kept) | −2.6 (rotating) | Euler 7.56 × (1.5/2)³ = 3.2 | slightly softer pitch link (axial) |
| Struts 5 × 3 → 4.5 × 2.5 | −1.2 | Euler SF 3.3 × 0.68 = 2.25 (252 N) | compliance +≈ 0.001 mm/N |
| M4 lighter actuator (Pololu #5198 + DRV8838) | −6.7 | 5.0 × the SF-2 turntable demand | see "M4 actuator option" |

### M4 actuator option (sourced, 2026-11-13)
**Pololu #5198** (298:1 Micro Metal Gearmotor HPCB 6 V with magnetic encoder fitted) + **Pololu DRV8838 carrier #2990** replaces the XL330-M288-T.

**Data [M]** (https://www.pololu.com/product/5198/specs, https://www.pololu.com/product/2990/specs):
- 11 g + 0.3 g = **11.3 g** vs 18.0 g → **−6.7 g**;
- stall 0.33 N·m (3.4 kg·cm), 110 rpm, 1.5 A at 6 V;
- encoder ≈ 3 575 counts per output revolution;
- driver 1.7 A continuous.

**Checks [CALC]:**
- turntable stall torque 0.33 × 4.53 × 0.85 = 1.27 N·m, i.e. **5.0 ×** the SF-2 demand of 0.25 N·m;
- holding at 0.033 N·m on the motor shaft is 10 % of stall (≈ 0.15 A);
- turntable 24 rpm at 6 V (≈ 20 rpm at 5 V, Pololu gives 6 V data only), so 90° in ≈ 0.7 s;
- resolution ≈ 0.02° at the turntable.

**Trade-offs:**
- Position control, multi-turn counting and holding move into the Pico firmware: encoder PID, homing on the existing hall index.
- No built-in thermal or overload protection; add a current limit in firmware.
- The 298:1 spur gearbox is not self-locking.
- Import from Pololu/TME, ≈ US$32 + 6; no Indian price found.

**Envelope change:** gearmotor ≈ 10 × 12 × 34 mm (with encoder) instead of the XL330 20 × 34 × 26 mm. The pinion goes on the 3 mm D-shaft.

Alternatives (smart servos with multi-turn mode) are all heavier: Feetech STS3032 20 g; XL330 18 g. The SCS0009 (13.2 g) has no multi-turn position mode. Sources: https://evelta.com/sts3032-6v-4-5kg-360deg-serial-bus-servo-motor, https://evelta.com/scs0009-6v-2-3kg-300deg-serial-bus-servo-motor

### Lower-spider boss: refined sub-model closed (2026-11-13)
`tools/fea/boss_submodel.py`, `runs/boss/boss_convergence.json`; 123.6 N at 2400 rpm; three mesh levels (h 0.4 / 0.2 / 0.14 mm) per case.

The hole-edge peak is a bimaterial-corner singularity (it keeps rising with refinement up to 215 MPa), so it is not a design value. The Whitney–Nuismer point stress at d0 = 1 mm converges within ±6 %:

| Case | Point stress (MPa) | FOS vs 300 / 150 MPa |
|---|---|---|
| Bonded bushing (as designed) | 32–34 | 8.8 / 4.4 |
| Potted core insert | 13.5–14.3 | 21 / 10 |
| No bond, pin bears on skins (worst) | 38–42 | **7.2 / 3.6** |

The worst-case 2 mm average stress is 62.8 MPa, giving FOS 4.8 / 2.4.

**No change to the v20 one-face 0.5 mm doubler.** Potting is optional. Details are in `FEA_template_tables.md` (top section).

### Final production-CFD power re-check (2026-11-13)
Full table: `component_selection.md` §3b. Script: `tools/fea/drivetrain_cfd_final.py`. Data: `runs/drivetrain_cfd_final.json`.

Inputs: 257 W central (173–373 W), cubic scaling from 2251 rpm (the conservative base).

**Central, 2350–2450 rpm:**
- V2812 at 28–30 A, throttle 66–69 %.
- Belt SF 1.41–1.53.
- 61804 L10 8 700–10 100 h.
- ESC: E55 at 53 % fails the 50 % rule → **BLITZ E80 (+3.8 to +8.8 g)**.

**High edge, 373 W:**
- V2812 at 40–43.5 A, against its only published rating of 41.4 A for 10 s ✗.
- Belt SF 0.97–1.05 ✗.
- L10 ≥ 5 000 h ✓.
- A gear ratio cannot fix it: 6 : 1 needs 90 % throttle.

**Fix if the high edge is the design case:** T-Motor Velox V3115 900KV (111.2 g official; 42.7 A = 66 % of its 64.4 A peak) + E80 + 12 mm belt (Gates multiplier still to confirm). **≈ +40 g.**

**Thermal:** unpublished for both motors. Hypothetical estimate for the V2812 at central: 85–135 °C steady. The bench test decides.

### CAD v21.1 final drive: 16T / 88T, 5.5 : 1 (2026-11-13; supersedes the high-edge part above)
Correction: the 373 W used above is the low-band power for 12 N at 2372 rpm. The right high edge at 2284 rpm is **332.8 W** (`cfd/results/cyclo2d_og_prod/summary_v18.json`).

At the optimiser point (2440 rpm; 327 / 406 W), `component_selection.md` §3c:
- **Shaft pulley 72T → 88T**, motor pulley stays 16T → 5.5 : 1.
- Keeps V2812 + BLITZ E55 + 9 mm 2MGT.
- 24.7 / 30.4 A (limits 24.8 / 33.1); ESC 45 / 55 %; throttle 80 / 82 %; belt SF 1.74 / 1.40.
- Belt 130T (260 mm), C ≈ 74.5 mm. **+1.9 g.**

CAD parameters: shaft pulley 88T 2 mm pitch (PD 56.02, OD ≈ 55.5), 11 mm face, bore 20; motor-pulley centre ≈ 74.5 mm from the shaft axis.

Open: confirm the Gates 2MGT rating at 13 400 rpm. If it is short, use a 12 mm belt.

### Package C final (2490 rpm, 20 × 17.5 / span 70): belt and upper-spider boss closed (2026-11-13)
- **Belt: 12 mm Gates 2MGT on 16T / 88T**, from Gates LP&P manual p. 17.
  - The 9 mm belt fails at the real motor speed: SF 1.17 at the high edge at 13 450 rpm.
  - 12 mm: SF 1.96 central / 1.57 high edge at 2490 rpm, per kinematics' interpolation to 13 695 rpm.
  - +2.8 g. Details in `component_selection.md` §3c.
- **Upper-spider boss** (`runs/boss_upper/boss_convergence.json`): converged point stress at 2490 rpm is 30 MPa as designed (FOS 4.9 vs 150) and 52–57 MPa with no bond (FOS 2.6–2.9). The coarse p99 of 1.926 was conservative. **No fix, 0 g.** Details in `FEA_template_tables.md`.
- **Drive current at 2490 rpm:** 25.7 A central = 62 % of the 10 s rating. That is above the 60 % proxy, so the 5 min bench thermal test (§2.5) is the gate before flight-length runs. Copper loss is ≈ 40 W.

### Motor shaft length (2026-11-13)
- The official T-Motor 2812 drawing (uav-en.tmotor.com/2026/Motor_0126/1335.html, `2812-draw.jpg`) shows **14 mm of shaft out of the bell (M5 × 9 mm thread + 5 mm plain Ø5)**. That is 7 mm short of the 21 mm needed for a hub pulley.
- **Fix: a hubless 7075 16T pulley, 14.1 mm long (12.5 mm face + 0.8 mm flanges), threaded M5 onto the prop shaft**, which tightens with the drive torque, plus Loctite 243. Δm ≈ 0 to −1 g.
- Fallback: an M5 shaft extender, ≈ +2 g.
- Measure the KV925 shaft on receipt; the drawing is for the current 2812.
- Open: the belt pull (≈ 77 N at the high edge) lands on the motor's bearings. Check in the bench test.
- **Motor riser for the hubless pulley (v21.1):** 4 × Al M3 standoffs, Ø5.5 / 3.2 × 32.8 mm, male–female, on the motor's 4 × M3 / Ø19 pattern. **5.6 g, −1.1 g** vs the 6.66 g PA-CF riser.
  - Check [CALC]: 130 N belt pull with a 64 mm lever (conservative) → 20 MPa axial + 37 MPa portal bending = 57 MPa. FOS 4.9 vs 6061-T6 yield. Lean 0.06 mm.
  - Motor-side thread engagement ≤ 3.5 mm until the allowable depth is confirmed. The pad end uses through-bolts or potted inserts (±311 N per post).
  - The open base also helps motor cooling.
