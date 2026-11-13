# Mass Ledger and Material Selection: CAD v18 Module → v19 Projected (Stage 2 Deliverable 6)

Date: 2026-11-12, revision 2. This revision applies the drivetrain/actuator selection in `component_selection.md`. Geometric masses come from `cad/cyclorotor_v18_mass_breakdown.csv`, written by `(c18:mass)` from the verified v18 build (`cad_v18_report.md` §3). The **v19 projected** column applies the chosen parts and the CAD changes listed in `handover/drivetrain-select.md`. A CAD v19 session is applying those changes to the LISP. **When it publishes a v19 mass CSV, that CSV replaces this column.** Costs and suppliers for the same rows are in `BOM_v18.csv`; how each part is made is in `manufacturing_assembly_plan.md`.

| | CAD v18 (verified) | **v19 projected** |
|---|---|---|
| Module mass | 460.9 g | **476.7 g**: 473.7 g per `component_selection.md` §7, plus 3.0 g for the brass pinion, which that table does not include |
| T/W at 12 N | 2.65 | **2.57** (2.58 without the pinion item) |
| Minimum thrust for T/W 2.5 | 11.30 N | **11.69 N** |
| Mass margin to T/W 2.5 (489.5 g) | 28.6 g | **12.7 g** |
| Rotating mass | 197.9 g | 207.5 g (rod-eye bearings, larger eyes, 72T pulley) |

Tags: [CAD] = AutoCAD solid volume × density table in `cyclorotor_v18.lsp`; [CAT] = catalogue/maker mass; [CALC] = scaled or computed; [ALLOW] = allowance in `C18_PURCHASED`; [HYP] = estimate, to be replaced by weighing.

## 1. Itemised ledger

One row per CAD part id (51 v18 solids) plus the parts v19 adds. Rows are sorted by v19 mass.

| # | Part id (v19 name; v18 CAD name if different) | Qty | Material | v18 CAD g | **v19 proj. g** | Δ g | Rot. | Basis (v19) |
|---|---|---|---|---|---|---|---|---|
| 1 | Motor_V2812_KV925 (v18 `Motor_MN4006_class`) | 1 | T-Motor Velox V2812 KV925, 250 mm leads | 68.00 | **78.60** | +10.60 | N | [CAT] maker; trimming the leads saves 2–4 g |
| 2 | Blade_1..4 | 4 | Foam core + 2-ply CFRP skin | 65.20 | 65.20 | 0 | Y | [CAD] **highest-risk estimate** (§5) |
| 3 | Spar_1..4 | 4 | CFRP tube 8 × 6 × 287 | 39.13 | 39.13 | 0 | Y | [CAD] |
| 4 | UpperSidePlate | 1 | Sandwich 0.5/5/0.5 | 25.14 | 25.14 | 0 | N | [CAD] |
| 5 | Standoff_90/210/330 | 3 | CFRP tube 6 × 4 × 343 | 25.05 | 25.05 | 0 | N | [CAD] |
| 6 | MainShaft | 1 | CFRP tube 15 × 13 × 319 | 21.75 | 21.75 | 0 | Y | [CAD]; the cartridge growth may lengthen it by ≈ 20 mm (+1.4 g), check in CAD v19 |
| 7 | LowerSidePlate | 1 | Sandwich 0.5/5/0.5 | 21.03 | 21.03 | 0 | N | [CAD] |
| 8 | BearingCartridge | 1 | Al 6061-T6, 45 long, wall 2 | 14.05 | **19.85** | +5.80 | N | [CALC]: bearing centres ≥ 40 mm (rod-resultant fix) |
| 9 | VectorServo_XL330_M288 (v18 `VectorServo_HS5085MG_class`) | 1 | Dynamixel XL330-M288-T | 21.90 | **18.00** | −3.90 | N | [CAT] |
| 10 | Fasteners_adhesive | 1 | — | 15.00 | 15.00 | 0 | N | [ALLOW], itemised §3 |
| 11 | MainBearing_61802-2RS1 (v18 `MainBearing_6802`) | 2 | SKF 61802-2RS1 / NTN 6802LLU | 21.64 | **14.80** | −6.84 | N | [CAT] 7.4 g each (CAD: solid rings) |
| 12 | Rod_1..4 | 4 | CFRP strip 6 × 3, eyes R6, 8 mm bearing bores | 13.28 | **14.30** | +1.02 | Y | [CALC] larger eyes + crank-end bosses |
| 13 | Crank_1..4 | 4 | Al 7075-T6 | 12.45 | 12.45 | 0 | Y | [CAD]; 8 × 3 option −5 g |
| 14 | VectorTurntable_Gear | 1 | PA-CF, m 0.8 68T rim | 10.57 | 10.57 | 0 | N | [CAD] (pitch r 27.0 → 27.2, negligible) |
| 15 | Wiring | 1 | — | 10.00 | 10.00 | 0 | N | [ALLOW] |
| 16 | LowerSpider | 1 | Sandwich 0.5/6/0.5 | 9.79 | 9.79 | 0 | Y | [CAD] |
| 17 | UpperSpider | 1 | Sandwich 0.5/6/0.5 | 9.79 | 9.79 | 0 | Y | [CAD] |
| 18 | ShaftPulley_GT3_72T (v18 `ShaftPulley_GT2_60T`) | 1 | PA-CF, 72T, 11 mm flanged | 4.41 | **8.31** | +3.90 | Y | [CALC] scaled R × width |
| 19 | ESC_Tekko32_F4_45A (v18 purchased `ESC`) | 1 | Holybro Tekko32 F4 45A + capacitor | 10.00 | **7.80** | −2.20 | N | [CAT] 5.8 + ≈ 2 |
| 20 | UpperHub | 1 | Al 6061-T6 | 6.37 | 6.37 | 0 | Y | [CAD] |
| 21 | LowerHub | 1 | Al 6061-T6 | 6.37 | 6.37 | 0 | Y | [CAD] |
| 22 | PivotBushing (x2 per blade) | 8 | iglidur J, **greased** | 5.04 | 5.04 | 0 | Y | [CAD] |
| 23 | TurntableBearing_61800-2RS1 (v18 `TurntableBearing_6800`) | 1 | SKF 61800-2RS1 / NSK 6800DD | 8.05 | **5.00** | −3.05 | N | [CAT] |
| 24 | EccentricPin | 1 | Hardened dowel Ø5 × 30 | 4.62 | 4.62 | 0 | N | [CAD] |
| 25 | CrankPin_1..4 | 4 | Steel Ø3 | 4.33 | 4.33 | 0 | Y | [CAD] |
| 26 | ServoPinion_m0.8_15T_brass (v18 `ServoPinion`, PA-CF) | 1 | Brass m 0.8 15T, face 4 | 0.54 | **3.54** | +3.00 | N | [CALC] brass replaces PA-CF (Lewis 47 MPa). **Not in `component_selection.md` §7** |
| 27 | RodEyeBearing_693ZZ (new) | 4 | 693ZZ 3 × 8 × 4 | — | **3.32** | +3.32 | Y | [CAT] 0.83 g |
| 28 | TurntableSpigot | 1 | Al 6061-T6 | 3.18 | 3.18 | 0 | N | [CAD] |
| 29 | Belt_Gates_2MGT_9mm_122T (v18 purchased `GT2_belt`) | 1 | Gates 2MGT 9 mm, 244 mm | 2.00 | **3.00** | +1.00 | N | [HYP] |
| 30 | MotorPulley_GT3_16T (v18 `MotorPulley_GT2_16T`) | 1 | Al 16T, 11 mm face | 1.54 | **2.44** | +0.90 | N | [CALC]; a hubbed off-the-shelf part may weigh 4–6 g |
| 31 | RodEyeBearing_MR85ZZ (new) | 4 | MR85ZZ 5 × 8 × 2.5 | — | **1.36** | +1.36 | Y | [CAT] 0.34 g |
| 32 | Hall_index (new purchased) | 1 | A3144/DRV5032 + 3 mm magnet + lead | — | **1.00** | +1.00 | N | [HYP] |
| 33 | ServoOutputShaft | 1 | Steel Ø3 | 0.61 | 0.61 | 0 | N | [CAD] |
| | **Geometric / parts** | | | 423.83 | **439.94** | +16.11 | | |
| | **Purchased (ESC, wiring, belt, fasteners, hall)** | | | 37.00 | **36.80** | −0.20 | | |
| | **Module total** | | | **460.83** (CAD prints 460.9) | **476.74** | **+15.91** | | |
| | **Rotating** | | | 197.91 | **207.51** | +9.60 | | |

The selection's §7 total of +12.9 g corresponds to 473.7 g. The extra 3.0 g here is the brass pinion. The remaining difference to 15.91 g is rounding of the bearing deltas (−6.84 vs −6.8, −3.05 vs −3.0). The off-module controller (Pi Pico 2, 3 g) is not counted (`component_selection.md` §6).

## 2. Mass by material group (v19 projected)

| Group | v18 g | v19 g | Notes |
|---|---|---|---|
| CFRP tube and strip | 99.21 | 100.23 | rods +1.02 |
| Bought electromechanical (motor, servo, ESC, hall) | 99.90 | 105.40 | motor +10.6, servo −3.9, ESC −2.2, hall +1.0 |
| Blades | 65.20 | 65.20 | |
| Sandwich plates (side plates + spiders) | 65.75 | 65.75 | |
| Steel/brass (bearings, pins, pinion) | 39.25 | 37.58 | catalogue bearings −9.9, rod-eye bearings +4.7, brass pinion +3.0 |
| Aluminium 6061 | 31.51 | 38.21 | cartridge +5.8, motor pulley +0.9 |
| PA-CF | 15.52 | 18.88 | 72T pulley +3.9, pinion moved to brass −0.54 |
| Al 7075 | 12.45 | 12.45 | |
| Polymer bushings | 5.04 | 5.04 | |
| Wiring, belt, fasteners/adhesive | 27.00 | 28.00 | belt +1.0 (the ESC is in the electromechanical row) |
| **Total** | **460.83** | **476.74** | |

## 3. Purchased allowances itemised

**Fasteners_adhesive, 15.0 g [HYP, weigh on receipt]** (unchanged; the motor screws now match the V2812 base pattern):
| Item | Qty | g each | g | Where |
|---|---|---|---|---|
| M3 × 8 A2 socket cap screw | 6 | 0.55 | 3.30 | standoffs to plates |
| Al standoff end plug Ø4 × 8, M3 tapped, bonded | 6 | 0.22 | 1.32 | standoff ends |
| M3 × 6 screw (V2812 base: check the pattern) | 4 | 0.45 | 1.80 | motor to the slotted upper-plate mount |
| Al compression sleeve Ø5 × 6, potted | 4 | 0.25 | 1.00 | motor pad |
| M2.5 × 8 screw + potted Al insert | 3 + 3 | 0.35 + 0.20 | 1.65 | bearing cartridge to upper plate |
| M3 × 10 screw | 1 | 0.65 | 0.65 | spigot to lower plate |
| M2 × 8 screw + nut | 2 | 0.25 | 0.50 | XL330 to lower plate |
| M2 × 6 pinch screw (rotating) | 4 | 0.18 | 0.72 | crank clamp on spar |
| M2 nut (rotating) | 4 | 0.10 | 0.40 | crank-pin thread |
| E-clip Ø3 (rotating) | 4 | 0.03 | 0.12 | crank-pin rod end |
| E-clip Ø5 + thrust washers | 1 set | — | 0.28 | eccentric-pin rod stack |
| Wave washers 15 mm + 10 mm | 2 | — | 0.30 | 6802 preload, 61800 preload |
| Shims 0.1 mm, plain washers | — | — | 0.50 | axial play |
| Adhesive, potting, grease | — | — | 2.46 | throughout |
| **Total** | | | **15.00** | |

**Wiring, 10.0 g [HYP]:** V2812 leads are counted with the motor (78.6 g). This allowance covers ESC power leads and an XT60 (≈ 4 g; XT30 is under-rated for ≈ 22 A), the XL330 TTL cable to the controller (≈ 3 g), the hall-sensor lead routing and ties (≈ 1 g), and heat-shrink (≈ 2 g). The battery and controller are outside the module boundary.

**ESC 7.8 g:** Tekko32 F4 45A 5.8 g [CAT] plus a ≥ 35 V low-ESR capacitor ≈ 2 g. **Belt 3.0 g:** Gates 2MGT 9 mm × 244 mm [HYP]. **Hall index 1.0 g:** sensor, magnet and short lead [HYP].

## 4. Material and component selection justification

Selection criteria, in order: (1) stiffness and fatigue at 1P/4P (the design is stiffness- and resonance-driven: `FEA_report_v16.md` Parts 1–3); (2) mass; (3) can it be bought or made in India within the Stage 2 to finale window (2 Dec to 16 Dec 2026); (4) cost; (5) manufacturability by a student team plus outsourced CNC.

| Part family | Need | Options considered | **Chosen** | Why (evidence) |
|---|---|---|---|---|
| Blade shells | Torsion box GJ ≥ 4 × 10⁷ N·mm², low mass at R = 110 mm (centrifugal 110 N/blade) | O1 foam + 2-ply CFRP; O2 printed PA-CF shell 45 g; O3 balsa ribs + film (GJ 20× lower) | **O1: foam core + 2 plies 3K twill CFRP, epoxy** | Closed section gives twist 0.036° (FEA §8) at the lowest mass; O2 is 2.7× heavier; O3 is open-section and twists. Core: **XPS (28–38 kg/m³)** for prototypes, which is cheap, local and epoxy-compatible; **Rohacell 31 IG-F** for flight blades if available in India. |
| Spars | Bending 83 MPa at 2284 rpm, torsion from the crank | 6 × 4 pultruded; 8 × 6 roll-wrapped; Al tube | **CFRP 8 × 6 roll-wrapped** ([±45/0₂]s in FEA) | Tsai–Wu ratio ≈ 4. Pultruded tube is weak in torsion and cracks under the crank clamp (mechanical research §6.1). Al 8 × 6 would weigh 1.7× as much. |
| Main shaft | Cantilever stiffness (first cage mode > 50 Hz) | 10 × 8 CFRP (26 Hz, rejected); 12 × 10; 15 × 13 | **CFRP 15 × 13 roll-wrapped** | FEA: mode 26 → 51 Hz, hub deflection 1.38 → 0.39 mm. Same OD as the 6802 bore, so no sleeve is needed. **Open (component_selection §5.1):** the rod resultant gives 82/139 MPa rotating bending at the lower bearing; the FEA owner must check it. |
| Spiders | Out-of-plane stiffness for the 4P mode, 55 N boss load | 1.5 mm solid CFRP; 0.5/4/0.5 sandwich; **0.5/6/0.5** | **Sandwich, 0.5 mm CFRP skins + 6 mm Rohacell-51-class core** | 4P margin goes from 3 % to 30 % for +1.1 g (FEA Part 3). Bending stiffness scales with skin separation squared, which a solid plate cannot match at this mass. |
| Side plates | Frame first mode, bearing/belt loads, potted inserts | 2 mm solid CFRP (57.9 Hz); 0.5/5/0.5 sandwich | **Sandwich 0.5/5/0.5** | Face stress 59 MPa (SF 3.8 wrinkling), core shear SF 2.2, inserts SF ≈ 10 (FEA §8). |
| Standoffs | Axial/bending only, outside the blade sweep | 6 × 4 pultruded; Al | **Pultruded CFRP 6 × 4** | Cheapest CFRP in India (Rs 417–999/m) and loaded mainly axially, where pultruded tube is strongest. |
| Rods | 46 N fully reversed, light | Al strip; CFRP strip; printed | **CFRP 6 × 3 from 3 mm QI plate, R6 eyes with bonded ball bearings** | Bearing 2.9 MPa, net tension 4.0 MPa vs 150 MPa allowable. The R6 eye also fixes e/d. |
| Rod-eye joints | Eccentric end turns 1 rev per rotor rev (0.6 m/s); crank end ±36° at 38 Hz | plain CFRP eye; polymer bushing; ball bearing | **MR85ZZ (eccentric end), 693ZZ (crank end)** | Plain p·v 0.72–1.84 is 2–5× the polymer limit. MR85 L10 2100 h at 46 N; 693 L10 ≈ 13 000 h at 68 N (`component_selection.md` §5.4). +4.7 g. |
| Cranks | Fatigue at 1P under 46 N rod load, clamp on the spar | 6061-T6; **7075-T6**; CFRP | **Al 7075-T6** | Endurance 159 MPa vs 6061's ≈ 95 MPa. Fatigue SF ≥ 7 (FEA §9). Can be machined with a pinch clamp. |
| Hubs, cartridge, spigot, insert | H7 seats, bond area, threads | 6061-T6; 7075; PA-CF | **Al 6061-T6** | Lightly loaded. Holds an H7 seat (PA-CF creeps). Cheapest Al in Indian job shops. The cartridge grows to 45 mm for the bearing spacing. |
| Pins | Fully reversed bending (eccentric 88 MPa), bearing inner-ring seats | 304 SS; silver steel; hardened ISO 8734 dowel | **Ø5 hardened dowel (eccentric, m6 suits the MR85 bore); Ø3 h6 ground silver steel/17-4 crank pin, M2 thread + e-clip** | Endurance ≥ 400 MPa (R10). The ground diameter suits the bearing bores. |
| Pivot bushings | p·v 0.49 MPa·m/s at 2290 rpm, oscillating | dry iglidur J (0.34 limit, fails); 688 ball bearings (+23 g); **greased iglidur J** | **iglidur J 8 mm, greased** | Greased allowable ≈ 0.68 → SF 1.4 (`component_selection.md` §5.3). Wear test planned. |
| Main bearings | Rod resultant on the cantilevered rotor: design load 590 N | 6802 at 20 mm spacing (L10 33 h, fails); 61902 pair (T/W 2.50, fails); **6802 at ≥ 40 mm** | **2 × SKF 61802-2RS1 / NTN 6802LLU, centres ≥ 40 mm** | L10 244 h worst case, s0 1.87, net −1.0 g vs v18 CAD (§5.1 of the selection). |
| Turntable bearing | Static rod resultant, slow rotation | 6800 generic; **61800-2RS1 / 6800DD** | **SKF 61800-2RS1 or NSK 6800DD** | s0 ≈ 3.5. Preloaded and greased against false brinelling. |
| Turntable, shaft pulley | Low stress, complex shape | Al; POM; **PA-CF FDM** | **PA-CF (Bambu PAHT-CF)** | Lewis 32 MPa on the 68T rim vs 92 MPa XY. Prints in house. |
| Servo pinion | 47 MPa Lewis at SF-2 load | PA-CF (fails); **brass**; steel | **Brass m 0.8 15T** | Standard RC part, machinable bore. +3.0 g vs the v18 printed pinion. |
| Motor | 0.218 N·m at 10 305 rpm (4.5:1), 6S | MN4006 (cannot reach rpm on 6S), MN3508, MN4010 (T/W 2.42), XING2 3110, **V2812 KV925** | **T-Motor Velox V2812 KV925** | Lightest feasible option, in stock in India at ≈ ₹4,600, and its maker test point matches the duty. Residual risk: thermal without prop airflow. |
| Belt | 0.218/0.298 N·m at 10 000 rpm (16T) | 6 mm GT2 (SF 1.19 / fails at slot); **9 mm Gates 2MGT** | **Gates 2MGT 9 mm, 72T/16T, 122T** | SF 1.95 rated / 1.43 slot. |
| ESC | ≈ 22 A rated, 30 A slot, 6S, rpm telemetry | 4S BLHeli_S units (fail cells); heavy PWM 40 A (26 g); **Tekko32 45A** | **Holybro Tekko32 F4 45A AM32** | 5.8 g, 2× rated current, bidirectional DShot eRPM for closed-loop rotor speed. |
| Vectoring actuator | ≥ ±60° (preferably 360°) at the turntable, 6–12 kg·cm | HS-5085MG (3.6–4.3 kg·cm, ±13° through the 4.5:1 gear: fails); STS3032 (weaker); **XL330-M288-T** | **Dynamixel XL330-M288-T, multi-turn, 4.53:1** | 20 kg·cm stall at the turntable (3.4× need), full 360°, absolute encoder; −3.9 g. Needs the hall index for homing. |

## 5. As-built mass estimate beyond the v19 projection

These items are not yet in the v19 projection. They are listed so the team can plan the weigh-in.

| Item | Δ vs v19 projected (g) | Basis |
|---|---|---|
| Blades: CAD 16.3 g each vs layup estimate ≈ 18.8 g (O1 25.4 g minus 6.6 g spar), including LE ballast | +10.0 | `mechanical_design_research.md` §3. The largest uncertainty |
| Turntable Al insert (bearing seat + pin bore) | +2.0 | `cad_v17_report.md` §2 open item |
| Bearing-cartridge 3-lug flange | +1.5 | needed to bolt to the plate |
| Motor pulley as a hubbed off-the-shelf part (vs 2.44 g) | +2.6 | [HYP] |
| Main shaft lengthened for the taller cartridge (if CAD v19 does it) | +1.4 | [CALC] 20 mm of 15 × 13 |
| Trim V2812 leads to length | −3.0 | `component_selection.md` §7 (2–4 g) |
| **Net** | **+14.5** | |
| **Estimated as-built module** | **≈ 491.2 g → T/W at 12 N ≈ 2.49** | |

**This is the most important finding for the build.** With the v19 parts, the realistic as-built mass lands **at the T/W 2.5 limit** (489.5 g at 12 N). The blades decide the outcome. Actions:
1. Make and weigh the first blade early (week of 19 Nov). A blade at the CAD 16.3 g keeps the module at ≈ 481 g (T/W 2.54).
2. Keep the mass levers ready, in order of cost to apply:
   - trim the motor leads (already counted above);
   - crank 10 × 4 → 8 × 3: −5 g (FEA §9 SF > 5);
   - Ti M3/M2.5 screws: −1.5 g;
   - 1-ply blade skin at mid-span with a ±45 root strip: up to −8 g per blade, torsion must be rechecked;
   - lighter hub-less 16T pulley: −2 g;
   - 3-blade variant: ≈ −30 g (gate G1, aero penalty).
3. Alternatively, show 12.3 N or more of thrust. At 491 g, T/W 2.5 needs 12.04 N, and the e = 15 slot point gives ≈ 13.7 N (`component_selection.md` §7).

Sensitivities: each +10 g costs 0.054 in T/W at 12 N. Counting the controller (+3 g) gives v19 2.55. **Weigh every part on receipt** (0.01 g scale for blades, pins and bearings; 0.1 g for the rest) and replace the projected column with measured values (`manufacturing_assembly_plan.md` §7, inspection I-2).

## 6. Status
- Motor, ESC, servo, belt, bearings, rod-eye bearings, hall index and greased pivots follow `component_selection.md` (2026-11-12). The placeholders of revision 1 are gone.
- The v19 projected masses are **projections**. CAD v18 (460.9 g) is still the only verified geometric total until the CAD v19 session publishes its `(c19:mass)` CSV.
- New item for the CAD v19 session: the 15T pinion is brass (3.54 g), not PA-CF (0.54 g). Set its material to a brass density (≈ 8 500 kg/m³) in the density table.
