# Mass Ledger: CAD v20 (Stage 2 Deliverable 6)

Date: 2026-11-13. **This ledger supersedes `mass_ledger_v19.md`**, which is kept for history; the material-selection reasoning in `mass_ledger_v18.md` §4 still applies. Every geometric mass comes from `cad/cyclorotor_v20_mass_breakdown.csv` and `cad_v20_report.md`. Costs and suppliers are in `BOM_v20.csv`; charts in `figures/bom/`.

| | CAD v19 | **CAD v20** |
|---|---|---|
| Module mass | 465.5 g | **468.4 g** (geometric 440.1 + purchased 28.3) |
| T/W at 12 N | 2.63 | **2.61** |
| Thrust needed for T/W 2.5 | 11.41 N | **11.48 N** |
| Mass margin to T/W 2.5 (489.5 g) | 24.0 g | **21.1 g** |
| Rotating mass | 198.7 g | **199.7 g** |
| Solids | 61 | **73** |

v20 carries all the structure the FEA asked for:
- three struts, a collar, three feet and a motor pad to stiffen the upper plate, including the pad-root fix;
- Ø4 crank pins;
- doublers on the lower-spider bosses;
- a stiffer lower plate.

Two rounds of mass cuts pay for almost all of it. The module ends 2.9 g heavier than v19, at T/W 2.61.

## 1. What changed, v19 → v20

| Group | Δ g | Parts |
|---|---|---|
| Upper-plate stiffening, including the pad-root fix | **+24.4** | struts 9.42, collar 4.54, feet 5.04, motor pad 4.95, dense-core pad root 5.74, cartridge motor-side lug pair +1.17; upper plate −4.67 (pad and root area cut out); motor riser −1.81 (no longer needed) |
| Other FEA fixes | **+5.1** | crank pins Ø3 → Ø4 +2.97; crank-end bearings 693ZZ → 684ZZ +0.68; boss doublers +1.22; longer servo shaft (thicker lower plate) +0.37; shorter eccentric pin −0.15 |
| Mass round 2 (L9–L15) | **−15.4** | turntable windows −3.74; rods 2 mm −3.93; lower plate 0.3/12/0.3 −2.92; motor leads −2.60; wiring −2.00; Ti M2 hardware −0.50; spigot +0.26 |
| M1: standoffs 6 × 4 → 6 × 5 | **−11.0** | −11.46 for the wall, +0.42 for the longer standoffs that the thicker lower plate needs |
| **Net** | **+2.9** (row sums +3.0) | 465.5 → **468.4 g** |

**Pad-root fix** (`cad_v20_report.md` §2d). The first pad butted against the plate hub, so the belt-pull root moment went through soft core: 20° pad tilt. Three changes fix it:
- the pad is bonded round the cartridge over its full 11 mm;
- an integral cartridge lug pair at the motor angle is bonded to both pad skins;
- a dense-core root insert (Rohacell 200 WF class) runs out to 42 mm.

Result: tilt 0.28° at 130 N, skin 35–45 MPa p99, root-core shear 0.3 MPa. Frame modes, fold speed and slot pre-set are unchanged. The lug bond is a condition of the FEA pass and is noted on drawing sheets 7 and 8.

**M1** was checked by drivetrain-select with a frame model that includes core shear. Compliance and modes do not change. Two conditions apply:
- the module stays bolted at both side plates;
- the strut-foot bond on the 0.5 mm wall carries 252 N. The feet grew 0.41 g each for bond area.

## 2. Itemised ledger (sorted by v20 mass)

| # | Part (BOM) | CAD v20 name | Qty | v19 CAD g | **v20 CAD g** | Δ g | Rot. |
|---|---|---|---|---|---|---|---|
| 1 | Motor_V2812_KV925 | Motor_V2812_KV925 | 1 | 78.60 | **76.00** | -2.60 | N |
| 2 | Blade | Blade | 4 | 58.01 | **58.01** | +0.00 | Y |
| 3 | Spar | Spar | 4 | 39.13 | **39.13** | +0.00 | Y |
| 4 | MainShaft | MainShaft | 1 | 23.11 | **23.11** | +0.00 | Y |
| 5 | BearingCartridge | BearingCartridge | 1 | 20.77 | **21.94** | +1.17 | N |
| 6 | UpperSidePlate | UpperSidePlate | 1 | 23.29 | **18.62** | -4.67 | N |
| 7 | LowerSidePlate | LowerSidePlate | 1 | 21.03 | **18.11** | -2.92 | N |
| 8 | VectorServo_XL330_M288 | VectorServo_XL330_M288 | 1 | 18.00 | **18.00** | +0.00 | N |
| 9 | MainBearing_61802-2RS1 | MainBearing_6802 | 2 | 14.80 | **14.80** | +0.00 | N |
| 10 | Standoff | Standoff_90, Standoff_210, Standoff_330 | 3 | 25.05 | **14.01** | -11.04 | N |
| 11 | Crank | Crank | 4 | 12.45 | **12.45** | +0.00 | Y |
| 12 | Fasteners_adhesive | purchased:Fasteners_adhesive | 1 | 12.00 | **11.50** | -0.50 | N |
| 13 | Rod | Rod | 4 | 14.29 | **10.36** | -3.93 | Y |
| 14 | UpperSpider | UpperSpider | 1 | 9.79 | **9.79** | +0.00 | Y |
| 15 | LowerSpider | LowerSpider | 1 | 9.79 | **9.79** | +0.00 | Y |
| 16 | Strut | Strut_210, Strut_330, Strut_90 | 3 | 0.00 | **9.42** | +9.42 | N |
| 17 | ShaftPulley_GT3_72T | ShaftPulley_2MGT_72T | 1 | 7.90 | **7.90** | +0.00 | Y |
| 18 | CrankPin | CrankPin | 4 | 4.33 | **7.30** | +2.97 | Y |
| 19 | ESC_Tekko32_F4_45A | purchased:ESC_Tekko32 | 1 | 6.80 | **6.80** | +0.00 | N |
| 20 | LowerHub | LowerHub | 1 | 6.37 | **6.37** | +0.00 | Y |
| 21 | Wiring | purchased:Wiring | 1 | 8.00 | **6.00** | -2.00 | N |
| 22 | MotorPadRoot | MotorPadRoot | 1 | 0.00 | **5.74** | +5.74 | N |
| 23 | VectorTurntable_Gear | VectorTurntable_Gear_m08_68T | 1 | 8.95 | **5.21** | -3.74 | N |
| 24 | TurntableInsert_6061 | TurntableInsert_6061 | 1 | 5.18 | **5.18** | +0.00 | N |
| 25 | PivotBushing | PivotBushing | 8 | 5.04 | **5.04** | +0.00 | Y |
| 26 | StrutFoot | StrutFoot_90, StrutFoot_210, StrutFoot_330 | 3 | 0.00 | **5.04** | +5.04 | N |
| 27 | TurntableBearing_61800-2RS1 | TurntableBearing_6800 | 1 | 5.00 | **5.00** | +0.00 | N |
| 28 | MotorPad | MotorPad | 1 | 0.00 | **4.95** | +4.95 | N |
| 29 | StrutCollar | StrutCollar | 1 | 0.00 | **4.54** | +4.54 | N |
| 30 | EccentricPin | EccentricPin | 1 | 4.62 | **4.47** | -0.15 | N |
| 31 | RodEyeBearing_684ZZ | RodBrg684 | 4 | 0.00 | **4.00** | +4.00 | Y |
| 32 | UpperHub | UpperHub | 1 | 3.83 | **3.83** | +0.00 | Y |
| 33 | MotorPulley_GT3_16T | MotorPulley_2MGT_16T | 1 | 3.75 | **3.75** | +0.00 | N |
| 34 | TurntableSpigot | TurntableSpigot | 1 | 3.18 | **3.44** | +0.26 | N |
| 35 | Belt_Gates_2MGT_9mm_122T | purchased:GT3_belt_9mm_122T | 1 | 3.00 | **3.00** | +0.00 | N |
| 36 | RodEyeBearing_MR85ZZ | RodBrgMR85 | 4 | 1.36 | **1.36** | +0.00 | Y |
| 37 | ServoPinion_m0.8_15T_7075 | ServoPinion_m08_15T | 1 | 1.27 | **1.27** | +0.00 | N |
| 38 | BossDoubler | BossDoubler | 4 | 0.00 | **1.22** | +1.22 | Y |
| 39 | Hall_index | purchased:Hall_index | 1 | 1.00 | **1.00** | +0.00 | N |
| 40 | ServoOutputShaft | ServoOutputShaft | 1 | 0.61 | **0.98** | +0.37 | N |
| 41 | RodEyeBearing_693ZZ | (removed in v20) | 4 | 3.32 | **0.00** | -3.32 | Y |
| 42 | MotorRiser | (removed in v20) | 1 | 1.81 | **0.00** | -1.81 | N |
| | **Module total** | | | **465.43** | **468.43** | **+3.00** | |

The ledger sums the rounded CSV values to 468.43 g; the CAD prints 468.4 g. Purchased items use their exact LISP values (`C20_PURCHASED`). Rotating 199.66 g vs CAD 199.7 g.

## 3. Mass by subsystem

| Subsystem | v19 g | **v20 g** | Share |
|---|---|---|---|
| Rotor and blades | 155.1 | **156.3** | 33 % |
| Frame | 92.0 | **102.4** | 22 % |
| Drivetrain | 93.2 | **90.7** | 19 % |
| Pitch mechanism | 53.0 | **48.4** | 10 % |
| Bearings | 24.5 | **25.2** | 5 % |
| Actuator | 19.9 | **20.2** | 4 % |
| Electronics and wiring | 15.8 | **13.8** | 3 % |
| Fasteners and adhesive | 12.0 | **11.5** | 2 % |
| **Total** | **465.5** | **468.4** | |

## 4. As-built range

| Item | Δ vs CAD (g) | Basis |
|---|---|---|
| Blade build (resin content, CG ballast) | 0 to +6 | ±1.5 g per blade; the first blade is weighed before the set is made |
| Adhesive and potting above the fastener/adhesive allowance | 0 to +2 | estimate |
| Catalogue masses of small bearings | ±0.5 | confirm on receipt |
| **As-built range** | **≈ 468–477 g → T/W 2.57–2.61 at 12 N** | above 2.5 across the whole range |

## 5. Cost (from `BOM_v20.csv`)
**Prototype ₹67,609. Batch of 5: ₹35,772 per module (₹1,78,860 for 5).** Labour is not included. Cost changes are listed in the BOM rows' notes.
