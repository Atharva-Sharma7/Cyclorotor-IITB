# Mass Ledger: CAD v19 Final (Stage 2 Deliverable 6)

Date: 2026-11-12, 21:15. **This ledger supersedes `mass_ledger_v18.md`**, which is kept for history; its §4 material-selection justification still applies. Every geometric mass comes from `cad/cyclorotor_v19_mass_breakdown.csv`, exported at 21:11 from `cyclorotor_v19.lsp`. Costs and suppliers are in `BOM_v19.csv`. Charts are in `figures/bom/`.

| | CAD v18 | v19 projected (BOM rev. 2) | v19 CAD before cuts (export 20:44) | **v19 CAD final** |
|---|---|---|---|---|
| Module mass | 460.9 g | 476.7 g | 484.4 g | **465.5 g** (geometric 434.7 + purchased 30.8) |
| T/W at 12 N | 2.65 | 2.57 | 2.53 | **2.63** |
| Minimum thrust for T/W 2.5 | 11.30 N | 11.69 N | 11.88 N | **11.41 N** |
| Mass margin to T/W 2.5 (489.5 g) | 28.6 g | 12.7 g | 5.1 g | **24.0 g** |
| Rotating mass | 197.9 g | 207.5 g | 208.5 g | **198.7 g** |
| Solids | 51 | — | 61 | **61** |

The ledger sums the rounded CSV values to 465.43 g; the CAD prints 465.5 g from unrounded volumes. Purchased items are taken at their exact LISP values (`C19_PURCHASED`), because the CSV writer can round them to whole grams.

## 1. Itemised ledger (sorted by v19 CAD mass)

| # | Part id (BOM) | CAD v19 name | Qty | v18 CAD g | v19 proj. g | **v19 CAD g** | Δ vs v18 | Rot. |
|---|---|---|---|---|---|---|---|---|
| 1 | Motor_V2812_KV925 | Motor_V2812_KV925 | 1 | 68.00 | 78.60 | **78.60** | +10.60 | N |
| 2 | Blade | Blade | 4 | 65.20 | 65.20 | **58.01** | -7.19 | Y |
| 3 | Spar | Spar | 4 | 39.13 | 39.13 | **39.13** | +0.00 | Y |
| 4 | Standoff | Standoff_90/210/330 | 3 | 25.05 | 25.05 | **25.05** | -0.00 | N |
| 5 | UpperSidePlate | UpperSidePlate | 1 | 25.14 | 25.14 | **23.29** | -1.85 | N |
| 6 | MainShaft | MainShaft | 1 | 21.75 | 21.75 | **23.11** | +1.36 | Y |
| 7 | LowerSidePlate | LowerSidePlate | 1 | 21.03 | 21.03 | **21.03** | +0.00 | N |
| 8 | BearingCartridge | BearingCartridge | 1 | 14.05 | 19.85 | **20.77** | +6.72 | N |
| 9 | VectorServo_XL330_M288 | VectorServo_XL330_M288 | 1 | 21.90 | 18.00 | **18.00** | -3.90 | N |
| 10 | MainBearing_61802-2RS1 | MainBearing_6802 | 2 | 21.64 | 14.80 | **14.80** | -6.84 | N |
| 11 | Rod | Rod | 4 | 13.28 | 14.30 | **14.29** | +1.01 | Y |
| 12 | Crank | Crank | 4 | 12.45 | 12.45 | **12.45** | +0.00 | Y |
| 13 | Fasteners_adhesive | purchased:Fasteners_adhesive | 1 | 15.00 | 15.00 | **12.00** | -3.00 | N |
| 14 | UpperSpider | UpperSpider | 1 | 9.79 | 9.79 | **9.79** | +0.00 | Y |
| 15 | LowerSpider | LowerSpider | 1 | 9.79 | 9.79 | **9.79** | +0.00 | Y |
| 16 | VectorTurntable_Gear | VectorTurntable_Gear_m08_68T | 1 | 10.57 | 10.57 | **8.95** | -1.62 | N |
| 17 | Wiring | purchased:Wiring | 1 | 10.00 | 10.00 | **8.00** | -2.00 | N |
| 18 | ShaftPulley_GT3_72T | ShaftPulley_2MGT_72T | 1 | 4.41 | 8.31 | **7.90** | +3.49 | Y |
| 19 | ESC_Tekko32_F4_45A | purchased:ESC_Tekko32 | 1 | 10.00 | 7.80 | **6.80** | -3.20 | N |
| 20 | LowerHub | LowerHub | 1 | 6.37 | 6.37 | **6.37** | +0.00 | Y |
| 21 | TurntableInsert_6061 | TurntableInsert_6061 | 1 | 0.00 | 0.00 | **5.18** | +5.18 | N |
| 22 | PivotBushing | PivotBushing | 8 | 5.04 | 5.04 | **5.04** | +0.00 | Y |
| 23 | TurntableBearing_61800-2RS1 | TurntableBearing_6800 | 1 | 8.05 | 5.00 | **5.00** | -3.05 | N |
| 24 | EccentricPin | EccentricPin | 1 | 4.62 | 4.62 | **4.62** | +0.00 | N |
| 25 | CrankPin | CrankPin | 4 | 4.33 | 4.33 | **4.33** | +0.00 | Y |
| 26 | UpperHub | UpperHub | 1 | 6.37 | 6.37 | **3.83** | -2.54 | Y |
| 27 | MotorPulley_GT3_16T | MotorPulley_2MGT_16T | 1 | 1.54 | 2.44 | **3.75** | +2.21 | N |
| 28 | RodEyeBearing_693ZZ | RodBrg693 | 4 | 0.00 | 3.32 | **3.32** | +3.32 | Y |
| 29 | TurntableSpigot | TurntableSpigot | 1 | 3.18 | 3.18 | **3.18** | +0.00 | N |
| 30 | Belt_Gates_2MGT_9mm_122T | purchased:GT3_belt_9mm_122T | 1 | 2.00 | 3.00 | **3.00** | +1.00 | N |
| 31 | MotorRiser | MotorRiser | 1 | 0.00 | 0.00 | **1.81** | +1.81 | N |
| 32 | RodEyeBearing_MR85ZZ | RodBrgMR85 | 4 | 0.00 | 1.36 | **1.36** | +1.36 | Y |
| 33 | ServoPinion_m0.8_15T_7075 | ServoPinion_m08_15T | 1 | 0.54 | 3.54 | **1.27** | +0.73 | N |
| 34 | Hall_index | purchased:Hall_index | 1 | 0.00 | 1.00 | **1.00** | +1.00 | N |
| 35 | ServoOutputShaft | ServoOutputShaft | 1 | 0.61 | 0.61 | **0.61** | +0.00 | N |
| | **Module total** | | | **460.83** | **476.74** | **465.43** | **+4.60** | |
| | **Rotating** | | | 197.91 | 207.51 | **198.72** | +0.81 | |

## 2. Mass by subsystem

| Subsystem | v19 projected g | **v19 CAD g** | Share | Parts |
|---|---|---|---|---|
| Rotor and blades | 163.4 | **155.1** | 33 % | blades, spars, spiders, hubs, shaft, pivot bushings |
| Drivetrain | 92.4 | **95.1** | 20 % | V2812, 72T/16T pulleys, motor riser, belt |
| Frame | 91.1 | **90.1** | 19 % | side plates, standoffs, bearing cartridge |
| Pitch mechanism | 49.5 | **53.0** | 11 % | cranks, crank pins, rods, turntable + insert, eccentric pin, spigot |
| Bearings | 24.5 | **24.5** | 5 % | 2 × 61802, 61800, 4 × MR85ZZ, 4 × 693ZZ |
| Actuator | 22.2 | **19.9** | 4 % | XL330-M288-T, 7075 pinion, servo shaft |
| Electronics and wiring | 18.8 | **15.8** | 3 % | Tekko32 + capacitor, wiring, hall index |
| Fasteners and adhesive | 15.0 | **12.0** | 3 % | Ti/A2 screws, inserts, plugs, clips, adhesive |
| **Total** | **476.7** | **465.5** | | |

## 3. What changed between the two v19 exports (the applied mass cuts)

| Cut (`handover/bom-manufacturing.md` rev. 3) | Part | Before cuts g | Final g | Δ g |
|---|---|---|---|---|
| L1 lighter blade skin (2 × ≈ 93 gsm), `BLADE` 145 → 129 kg/m³ | Blade ×4 | 65.20 | 58.01 | −7.19 |
| L2 Ti Gr5 M3/M2.5 screws | Fasteners_adhesive | 15.0 | 12.0 | −3.0 |
| L3 7075-T6 pinion instead of brass | ServoPinion_m08_15T | 3.85 | 1.27 | −2.58 |
| L4 upper hub OD 27 → 23 (`C19_HUB_RO_UP` 11.5) | UpperHub | 6.37 | 3.83 | −2.54 |
| L6 wiring 10 → 8 g | Wiring | 10.0 | 8.0 | −2.0 |
| L7 smaller ESC capacitor | ESC_Tekko32 | 7.8 | 6.8 | −1.0 |
| (geometry tidy-up in the same pass) | VectorTurntable_Gear_m08_68T | 9.61 | 8.95 | −0.66 |
| L8 cartridge dropped through the upper plate | cartridge / riser / upper plate | already in the 20:44 export | — | 0 |
| L5 hub-less motor pulley | — | not applied (no saving in this stack, per cad-v19) | — | — |
| **Total** | | **484.4** | **465.5** | **−18.9** |

Items that were "as-built allowances" in `mass_ledger_v18.md` §5 are now **modelled** in CAD v19:
- turntable Al insert, 5.18 g;
- cartridge 3-lug flange, inside the 20.77 g cartridge;
- real hubbed 16T pulley, 3.75 g;
- motor riser, 1.81 g;
- the longer shaft, 23.11 g.

The blade at 14.5 g is the CAD value of the lighter layup.

## 4. Remaining uncertainty (as-built vs CAD)

| Item | Δ vs CAD (g) | Basis |
|---|---|---|
| Blade realisation (resin content, ballast for CG on the pivot) | 0 to +6 (±1.5 g per blade) | [HYP], layup estimate. **Weigh the first blade** |
| Motor leads trimmed to length | −2 to −4 | `component_selection.md` §7 |
| Adhesive/potting above the 12 g lump | 0 to +2 | [HYP] |
| **Range** | **≈ 461–474 g → T/W 2.58–2.65 at 12 N** | margin to 489.5 g stays ≥ 15 g |

Mass levers still available (medium risk, need FEA re-checks): lower side plate 0.3 mm skins (−7.2 g), crank arm 3 mm with a boss (−2.3 g), 683ZZ rod-eye bearings (−1.3 g).

## 5. Cost (from `BOM_v19.csv`)
**Prototype ₹63,529; batch of 5 ₹33,942 per module (₹1,69,710 for 5).** That is ₹2,300 / ₹1,340 more than rev. 2, from four sources:
- 1K/spread-tow blade fabric: +₹600 / +₹320;
- Ti screws: +₹800 / +₹700;
- 55 mm cartridge: +₹200 / +₹50;
- new turntable insert and motor riser rows: +₹700 / +₹270.

Labour is excluded.
