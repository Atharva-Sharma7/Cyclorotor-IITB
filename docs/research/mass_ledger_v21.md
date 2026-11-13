# Mass Ledger: CAD v21 (Stage 2 Deliverable 6)

Date: 2026-11-13. **This ledger supersedes `mass_ledger_v20.md`**, which is kept for history; the material-selection reasoning in `mass_ledger_v18.md` §4 still applies. Every geometric mass comes from `cad/cyclorotor_v21_mass_breakdown.csv` and `cad_v21_report.md`. Costs and suppliers are in `BOM_v21.csv`; charts in `figures/bom/`.

| | CAD v20 | **CAD v21** |
|---|---|---|
| Module mass | 468.4 g | **477.4 g** (geometric 450.2 + purchased 27.2) |
| T/W at 12 N | 2.61 | **2.56** |
| Thrust needed for T/W 2.5 | 11.48 N | **11.70 N** |
| Mass margin to T/W 2.5 (489.5 g) | 21.1 g | **12.1 g** |
| Rotating mass | 199.7 g | **209.7 g** |
| Solids | 73 | **73** |

**Design point S (v21).** The module is now rated at **2400 rpm**, which gives **13.27 N** best estimate and 13.00 N at the low end of the literature band (`cad_v21_report.md`, `design_margin_study.md`). T/W follows from that thrust:

| Thrust | T/W (CAD v21, 477.4 g) |
|---|---|
| **13.27 N** (design point, best estimate) | **2.83** (target ≥ 2.75) |
| 13.00 N (low end of the band) | 2.78 |
| 12 N (Stage 2 reference) | 2.56 |

The design point holds 4.8 g of headroom to the T/W ≥ 2.75 target at 13.00 N, whose limit is 482.2 g.

## 1. What changed, v20 → v21

| Part | Δ g | Change and reason |
|---|---|---|
| Main shaft | **+15.17** | 15 × 13 → **15 × 11.5** (1.75 mm wall). Shaft FOS 2.33 at peak load; fold speed at +25 % compliance 2669 rpm, above the 2640 rpm needed for 2400 rated. Bearing seats unchanged (OD 15) |
| Spar × 4 | **−6.87** | 8 × 6 → **8 × 6.4** custom roll-wrapped (cut M3). Spar FOS 2.24 at 2400 rpm. Lighter blades and spars cut the boss load, keeping both spider bosses at p99 FOS ≥ 2 |
| Crank × 4 | **+1.56** | 10 × 4 → **10 × 4.5**. Goodman 1.48 → 1.64. **Bonded and cross-pinned** to the thinner spar wall (drawing sheet 5) |
| Crank pins × 4 | +0.20 | 0.5 mm longer for the thicker crank |
| ESC | **−1.10** | Tekko32 45 A (6.8 g) → **iFlight BLITZ E55** 55 A, 4.7 g + 1.0 g capacitor = 5.7 g. 24.1 A at 2400 rpm is 44 % of its rating. Fallback if the production CFD raises the rated current above 27.5 A: BLITZ E80 |
| **Net** | **+9.0** | 468.4 → **477.4 g** |

Everything else is the v20 final design, unchanged:
- strut-stiffened upper plate with the pad-root fix;
- 6 × 5 standoffs;
- L9–L15;
- Ø4 crank pins with 684ZZ;
- boss doublers;
- 0.3/12/0.3 lower plate.

The static eccentric pre-set moves to **12.0 mm** for the new rated speed; the slot stays 10–16 mm.

## 2. Itemised ledger (sorted by v21 mass)

| # | Part (BOM) | CAD v21 name | Qty | v20 CAD g | **v21 CAD g** | Δ g | Rot. |
|---|---|---|---|---|---|---|---|
| 1 | Motor_V2812_KV925 | Motor_V2812_KV925 | 1 | 76.00 | **76.00** | +0.00 | N |
| 2 | Blade | Blade | 4 | 58.01 | **58.01** | +0.00 | Y |
| 3 | MainShaft | MainShaft | 1 | 23.11 | **38.28** | +15.17 | Y |
| 4 | Spar | Spar | 4 | 39.13 | **32.26** | -6.87 | Y |
| 5 | BearingCartridge | BearingCartridge | 1 | 21.94 | **21.94** | +0.00 | N |
| 6 | UpperSidePlate | UpperSidePlate | 1 | 18.62 | **18.62** | +0.00 | N |
| 7 | LowerSidePlate | LowerSidePlate | 1 | 18.11 | **18.11** | +0.00 | N |
| 8 | VectorServo_XL330_M288 | VectorServo_XL330_M288 | 1 | 18.00 | **18.00** | +0.00 | N |
| 9 | MainBearing_61802-2RS1 | MainBearing_6802 | 2 | 14.80 | **14.80** | +0.00 | N |
| 10 | Crank | Crank | 4 | 12.45 | **14.01** | +1.56 | Y |
| 11 | Standoff | Standoff_90, Standoff_210, Standoff_330 | 3 | 14.01 | **14.01** | +0.00 | N |
| 12 | Fasteners_adhesive | purchased:Fasteners_adhesive | 1 | 11.50 | **11.50** | +0.00 | N |
| 13 | Rod | Rod | 4 | 10.36 | **10.36** | +0.00 | Y |
| 14 | UpperSpider | UpperSpider | 1 | 9.79 | **9.79** | +0.00 | Y |
| 15 | LowerSpider | LowerSpider | 1 | 9.79 | **9.79** | +0.00 | Y |
| 16 | Strut | Strut_210, Strut_330, Strut_90 | 3 | 9.42 | **9.42** | +0.00 | N |
| 17 | ShaftPulley_GT3_72T | ShaftPulley_2MGT_72T | 1 | 7.90 | **7.90** | +0.00 | Y |
| 18 | CrankPin | CrankPin | 4 | 7.30 | **7.50** | +0.20 | Y |
| 19 | LowerHub | LowerHub | 1 | 6.37 | **6.37** | +0.00 | Y |
| 20 | Wiring | purchased:Wiring | 1 | 6.00 | **6.00** | +0.00 | N |
| 21 | MotorPadRoot | MotorPadRoot | 1 | 5.74 | **5.74** | +0.00 | N |
| 22 | ESC_iFlight_BLITZ_E55 | purchased:ESC_BLITZ_E55 | 1 | 0.00 | **5.70** | +5.70 | N |
| 23 | VectorTurntable_Gear | VectorTurntable_Gear_m08_68T | 1 | 5.21 | **5.21** | +0.00 | N |
| 24 | TurntableInsert_6061 | TurntableInsert_6061 | 1 | 5.18 | **5.18** | +0.00 | N |
| 25 | PivotBushing | PivotBushing | 8 | 5.04 | **5.04** | +0.00 | Y |
| 26 | StrutFoot | StrutFoot_90, StrutFoot_210, StrutFoot_330 | 3 | 5.04 | **5.04** | +0.00 | N |
| 27 | TurntableBearing_61800-2RS1 | TurntableBearing_6800 | 1 | 5.00 | **5.00** | +0.00 | N |
| 28 | MotorPad | MotorPad | 1 | 4.95 | **4.95** | +0.00 | N |
| 29 | StrutCollar | StrutCollar | 1 | 4.54 | **4.54** | +0.00 | N |
| 30 | EccentricPin | EccentricPin | 1 | 4.47 | **4.47** | +0.00 | N |
| 31 | RodEyeBearing_684ZZ | RodBrg684 | 4 | 4.00 | **4.00** | +0.00 | Y |
| 32 | UpperHub | UpperHub | 1 | 3.83 | **3.83** | +0.00 | Y |
| 33 | MotorPulley_GT3_16T | MotorPulley_2MGT_16T | 1 | 3.75 | **3.75** | +0.00 | N |
| 34 | TurntableSpigot | TurntableSpigot | 1 | 3.44 | **3.44** | +0.00 | N |
| 35 | Belt_Gates_2MGT_9mm_122T | purchased:GT3_belt_9mm_122T | 1 | 3.00 | **3.00** | +0.00 | N |
| 36 | RodEyeBearing_MR85ZZ | RodBrgMR85 | 4 | 1.36 | **1.36** | +0.00 | Y |
| 37 | ServoPinion_m0.8_15T_7075 | ServoPinion_m08_15T | 1 | 1.27 | **1.27** | +0.00 | N |
| 38 | BossDoubler | BossDoubler | 4 | 1.22 | **1.22** | +0.00 | Y |
| 39 | Hall_index | purchased:Hall_index | 1 | 1.00 | **1.00** | +0.00 | N |
| 40 | ServoOutputShaft | ServoOutputShaft | 1 | 0.98 | **0.98** | +0.00 | N |
| 41 | RodEyeBearing_693ZZ | (removed in v21) | 4 | 0.00 | **0.00** | +0.00 | Y |
| 42 | MotorRiser | (removed in v21) | 1 | 0.00 | **0.00** | +0.00 | N |
| 43 | ESC_Tekko32_F4_45A | (removed in v21) | 1 | 6.80 | **0.00** | -6.80 | N |
| | **Module total** | | | **468.43** | **477.39** | **+8.96** | |

The ledger sums the rounded CSV values to 477.39 g; the CAD prints 477.4 g. Purchased items use their exact LISP values (`C21_PURCHASED`). Rotating 209.72 g vs CAD 209.7 g.

## 3. Mass by subsystem

| Subsystem | v20 g | **v21 g** | Share |
|---|---|---|---|
| Rotor and blades | 156.3 | **164.6** | 34 % |
| Frame | 102.4 | **102.4** | 21 % |
| Drivetrain | 90.7 | **90.7** | 19 % |
| Pitch mechanism | 48.4 | **50.2** | 11 % |
| Bearings | 25.2 | **25.2** | 5 % |
| Actuator | 20.2 | **20.2** | 4 % |
| Electronics and wiring | 13.8 | **12.7** | 3 % |
| Fasteners and adhesive | 11.5 | **11.5** | 2 % |
| **Total** | **468.4** | **477.4** | |

## 4. As-built range

| Item | Δ vs CAD (g) | Basis |
|---|---|---|
| Blade build (resin content, CG ballast) | 0 to +6 | ±1.5 g per blade; the first blade is weighed before the set is made |
| Adhesive and potting above the fastener/adhesive allowance | 0 to +2 | estimate |
| Catalogue masses of small bearings | ±0.5 | confirm on receipt |
| **As-built range** | **≈ 477–486 g → T/W 2.52–2.56 at 12 N** | above 2.5 across the whole range |
| At the 13.27 N design point | **T/W 2.78–2.83** | above the 2.75 target across the whole range |

## 5. Cost (from `BOM_v21.csv`)
**Prototype ₹69,909. Batch of 5: ₹37,492 per module (₹1,87,460 for 5).** Labour is not included. That is ₹2,300 / ₹1,720 more than v20, from the thicker shaft tube, the custom 8 × 6.4 spars and the imported BLITZ E55 ESC.
