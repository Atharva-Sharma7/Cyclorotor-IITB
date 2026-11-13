# Mass Ledger: CAD v21.1 (Stage 2 Deliverable 6)

Date: 2026-11-13. **This ledger supersedes `mass_ledger_v21.md`**, which is kept for history; the material-selection reasoning in `mass_ledger_v18.md` §4 still applies. Every geometric mass comes from `cad/cyclorotor_v21_1_mass_breakdown.csv` and `cad_v21_1_report.md`. Costs and suppliers are in `BOM_v21_1.csv`; charts in `figures/bom/`.

| | CAD v21 | **CAD v21.1** |
|---|---|---|
| Module mass | 477.4 g | **505.1 g** (geometric 476.6 + purchased 28.5) |
| T/W at 13.09 N (low edge) | 2.795 | **2.642** |
| Thrust needed for T/W 2.625 | 12.29 N | **13.00 N** |
| Mass margin to T/W 2.625 at 13.09 N (508.4 g) | 31.0 g | **3.3 g** |
| Rotating mass | 209.7 g | **216.4 g** |
| Solids | 73 | **83** |

**Design point (v21.1, final).** The module is rated at **2480 rpm** (governor ± 25 rpm). Thrust is **14.55 N** central and **13.09 N** at the low edge of the band (`design_point.json`, final). T/W follows from that thrust (rounded down, as in `design_point.json`):

| Thrust | T/W (CAD v21.1, 505.1 g) | Against |
|---|---|---|
| **14.55 N** (central) | **2.937** | target 2.75: +6.8 % |
| **13.09 N** (low edge) | **2.642** | official 2.5: +5.7 %; agreed floor 2.625: +0.7 % |

At the low edge, the 2.625 floor allows 508.4 g, so the margin is **3.3 g**. The official 2.5 allows 533.9 g. The 12 N reference used up to v21 no longer applies, because the rotor now runs at 2480 rpm, not 2290–2400 rpm. At 12 N the module would read T/W 2.42.

## 1. What changed, v21 → v21.1

| Part | Δ g | Change and reason |
|---|---|---|
| Main bearings × 2 | **+21.20** | SKF 61802 (7.4 g) → **SKF 61804-2RS1** 20 × 32 × 7 (18 g), needed for the 20 mm shaft. Span 50 → 70 mm |
| Motor standoffs × 4 | **+5.57** | Four Al M3 male-female standoffs (Ø5.5 × 32.8 mm, FOS 4.9) lift the motor to the raised belt plane. They replace the 18.4 mm PA-CF riser of the first v21.1 build (6.66 g) |
| Bearing cartridge | +4.65 | L 55 → 77, OD 28 → 35, for the 61804 pair at span 70 |
| 88T shaft pulley | +4.55 | 72T / 11 mm → **88T / 14 mm** (5.5 : 1) |
| Main shaft | +3.26 | 15 × 11.5 → **20 × 17.5** CFRP, for stiffness at the higher rated speed |
| Spar root plugs × 4 | **+2.43** | New in CAD rev 6: pultruded CFRP tube Ø6.35 h9 / 4.0 × 20 bonded (DP490 / EA 9466) inside each spar, flush with the blade-root face, where the FEA root peak sits (74 MPa, spar FOS 2.02) |
| Belt | +1.30 | Gates 2MGT 9 mm 122T → **12 mm 130T** (4.3 g, to be weighed on receipt) |
| Hubs, spiders, collar, 16T pulley | −3.23 | Bores 20.1; lower hub −2.24, spiders −0.52, upper hub +0.30, collar +0.57; **16T hubless threaded 7075 pulley** 3.75 → 2.41 g (−1.34) |
| Vectoring actuator | **−6.70** | ROBOTIS XL330 (18 g) → **Pololu #5200 380:1 + DRV8838** (CAD 11.3 g; gearmotor 11.0 g estimate, family basis, weigh on receipt [HYP]: Pololu publishes no mass), change M4 |
| Upper plate and pad | −2.76 | 0.3/14/0.3 incl. pad (M2); dense pad-root core kept; standoffs +0.33 |
| Rods × 4 + crank pins | −1.93 | 1.5 mm wall (ROD15). Rev 6: crank pin bore Ø4 H7, m6/p6 dowel pressed with Loctite 648 (drawing note, 0 g) |
| Eccentric pin + eye bearings + insert | −0.07 | Ø5 → **Ø4** pin (PIN4) −1.66; MR85ZZ → **MR84ZZ** +0.84; insert +0.75 (narrower slot, plus the boss for the stop screw) |
| Eccentric stop | **+0.70** | Adjustable stop: M3 × 10 A2 cup-point set screw 0.41 g + M3 A2 jam nut 0.29 g, in the turntable insert |
| Turntable gear | −0.14 | Rim trimmed round the stop boss |
| Struts × 3 | −1.17 | 5 × 3 → **4.5 × 2.5** tube, 20 mm longer |
| **Net** | **+27.7** | 477.4 → **505.1 g** (CAD rev 6, CSV 12:14), 3.7 g over the 501.4 g specification. Rev 5 was 502.6 g; the spar root plugs added 2.43 g |

These parts are unchanged:
- blades, 8 × 6.4 spars, and 10 × 4.5 cranks (bonded and pinned);
- 684ZZ crank-end bearings;
- BLITZ E55 ESC;
- 0.3/12/0.3 lower plate;
- boss doublers.

The static eccentric pre-set is **12.4 mm**.

## 2. Itemised ledger (sorted by v21.1 mass)

| # | Part (BOM) | CAD v21_1 name | Qty | v21 CAD g | **v21.1 CAD g** | Δ g | Rot. |
|---|---|---|---|---|---|---|---|
| 1 | Motor_V2812_KV925 | Motor_V2812_KV925 | 1 | 76.00 | **76.00** | +0.00 | N |
| 2 | Blade | Blade | 4 | 58.01 | **58.01** | +0.00 | Y |
| 3 | MainShaft | MainShaft | 1 | 38.28 | **41.54** | +3.26 | Y |
| 4 | MainBearing_61804-2RS1 | MainBearing_61804 | 2 | 0.00 | **36.00** | +36.00 | N |
| 5 | Spar | Spar | 4 | 32.26 | **32.26** | +0.00 | Y |
| 6 | BearingCartridge | BearingCartridge | 1 | 21.94 | **26.59** | +4.65 | N |
| 7 | LowerSidePlate | LowerSidePlate | 1 | 18.11 | **18.11** | +0.00 | N |
| 8 | UpperSidePlate | UpperSidePlate | 1 | 18.62 | **16.86** | -1.76 | N |
| 9 | Standoff | Standoff_90, Standoff_210, Standoff_330 | 3 | 14.01 | **14.34** | +0.33 | N |
| 10 | Crank | Crank | 4 | 14.01 | **14.01** | +0.00 | Y |
| 11 | ShaftPulley_2MGT_88T | ShaftPulley_2MGT_88T | 1 | 7.90 | **12.45** | +4.55 | Y |
| 12 | Fasteners_adhesive | purchased:Fasteners_adhesive | 1 | 11.50 | **11.50** | +0.00 | N |
| 13 | VectorServo_Pololu5200 | VectorServo_Pololu5200 | 1 | 0.00 | **11.30** | +11.30 | N |
| 14 | UpperSpider | UpperSpider | 1 | 9.79 | **9.53** | -0.26 | Y |
| 15 | LowerSpider | LowerSpider | 1 | 9.79 | **9.53** | -0.26 | Y |
| 16 | Rod | Rod | 4 | 10.36 | **8.63** | -1.73 | Y |
| 17 | Strut | Strut_90, Strut_330, Strut_210 | 3 | 9.42 | **8.25** | -1.17 | N |
| 18 | CrankPin | CrankPin | 4 | 7.50 | **7.30** | -0.20 | Y |
| 19 | Wiring | purchased:Wiring | 1 | 6.00 | **6.00** | +0.00 | N |
| 20 | TurntableInsert_6061 | TurntableInsert_6061 | 1 | 5.18 | **5.93** | +0.75 | N |
| 21 | ESC_iFlight_BLITZ_E55 | purchased:ESC_BLITZ_E55 | 1 | 5.70 | **5.70** | +0.00 | N |
| 22 | MotorStandoff | MotorStandoff | 4 | 0.00 | **5.57** | +5.57 | N |
| 23 | MotorPadRoot | MotorPadRoot | 1 | 5.74 | **5.50** | -0.24 | N |
| 24 | StrutCollar | StrutCollar | 1 | 4.54 | **5.11** | +0.57 | N |
| 25 | VectorTurntable_Gear | VectorTurntable_Gear_m08_68T | 1 | 5.21 | **5.07** | -0.14 | N |
| 26 | PivotBushing | PivotBushing | 8 | 5.04 | **5.04** | +0.00 | Y |
| 27 | StrutFoot | StrutFoot_90, StrutFoot_210, StrutFoot_330 | 3 | 5.04 | **5.04** | +0.00 | N |
| 28 | TurntableBearing_61800-2RS1 | TurntableBearing_6800 | 1 | 5.00 | **5.00** | +0.00 | N |
| 29 | Belt_Gates_2MGT_12mm_130T | purchased:Gates_2MGT_12mm_130T | 1 | 0.00 | **4.30** | +4.30 | N |
| 30 | UpperHub | UpperHub | 1 | 3.83 | **4.13** | +0.30 | Y |
| 31 | LowerHub | LowerHub | 1 | 6.37 | **4.13** | -2.24 | Y |
| 32 | RodEyeBearing_684ZZ | RodBrg684 | 4 | 4.00 | **4.00** | +0.00 | Y |
| 33 | MotorPad | MotorPad | 1 | 4.95 | **3.86** | -1.09 | N |
| 34 | TurntableSpigot | TurntableSpigot | 1 | 3.44 | **3.44** | +0.00 | N |
| 35 | EccentricPin | EccentricPin | 1 | 4.47 | **2.81** | -1.66 | N |
| 36 | SparRootPlug | SparRootPlug | 4 | 0.00 | **2.43** | +2.43 | Y |
| 37 | MotorPulley_2MGT_16T_hubless | MotorPulley_2MGT_16T_hubless | 1 | 3.75 | **2.41** | -1.34 | N |
| 38 | RodEyeBearing_MR84ZZ | RodBrgMR84 | 4 | 0.00 | **2.20** | +2.20 | Y |
| 39 | ServoPinion_m0.8_15T_7075 | ServoPinion_m08_15T | 1 | 1.27 | **1.27** | +0.00 | N |
| 40 | BossDoubler | BossDoubler | 4 | 1.22 | **1.22** | +0.00 | Y |
| 41 | Hall_index | purchased:Hall_index | 1 | 1.00 | **1.00** | +0.00 | N |
| 42 | ServoOutputShaft | ServoOutputShaft | 1 | 0.98 | **0.98** | +0.00 | N |
| 43 | EccStop_SetScrew_M3x10 | EccStop_SetScrew_M3x10 | 1 | 0.00 | **0.41** | +0.41 | N |
| 44 | EccStop_JamNut_M3 | EccStop_JamNut_M3 | 1 | 0.00 | **0.29** | +0.29 | N |
| 45 | RodEyeBearing_MR85ZZ | (removed in v21_1) | 4 | 1.36 | **0.00** | -1.36 | Y |
| 46 | RodEyeBearing_693ZZ | (removed in v21_1) | 4 | 0.00 | **0.00** | +0.00 | Y |
| 47 | MainBearing_61802-2RS1 | (removed in v21_1) | 2 | 14.80 | **0.00** | -14.80 | N |
| 48 | MotorRiser | (removed in v21_1) | 1 | 0.00 | **0.00** | +0.00 | N |
| 49 | VectorServo_XL330_M288 | (removed in v21_1) | 1 | 18.00 | **0.00** | -18.00 | N |
| 50 | ESC_Tekko32_F4_45A | (removed in v21_1) | 1 | 0.00 | **0.00** | +0.00 | N |
| 51 | Belt_Gates_2MGT_9mm_122T | (removed in v21_1) | 1 | 3.00 | **0.00** | -3.00 | N |
| | **Module total** | | | **477.39** | **505.05** | **+27.66** | |

The ledger sums the rounded CSV values to 505.05 g; the CAD prints 505.1 g. Purchased items use their exact LISP values (`C211_PURCHASED`). Rotating 216.41 g vs CAD 216.4 g.

## 3. Mass by subsystem

| Subsystem | v21 g | **v21.1 g** | Share |
|---|---|---|---|
| Rotor and blades | 164.6 | **167.8** | 33 % |
| Frame | 102.4 | **109.2** | 22 % |
| Drivetrain | 90.7 | **95.2** | 19 % |
| Pitch mechanism | 50.2 | **47.9** | 9 % |
| Bearings | 25.2 | **47.2** | 9 % |
| Actuator | 20.2 | **13.6** | 3 % |
| Electronics and wiring | 12.7 | **12.7** | 3 % |
| Fasteners and adhesive | 11.5 | **11.5** | 2 % |
| **Total** | **477.4** | **505.1** | |

## 4. As-built range

| Item | Δ vs CAD (g) | Basis |
|---|---|---|
| Blade build (resin content, CG ballast) | 0 to +6 | ±1.5 g per blade; the first blade is weighed before the set is made |
| Adhesive and potting above the fastener/adhesive allowance | 0 to +2 | estimate |
| Catalogue masses of small bearings | ±0.5 | confirm on receipt |
| **As-built range** | **≈ 505–514 g → T/W 2.60–2.64 at 13.09 N** | the 2.625 floor holds up to 508.4 g (CAD + 3.3 g); the build is held to that budget, see below |

**Weight control.** The CAD mass leaves 3.3 g to the 508.4 g floor limit at 13.09 N; the full as-built allowance (+8.5 g) would use it up. The build therefore has a hard budget: **the finished module must weigh 508.4 g or less** (CAD + 3.3 g). At the 13.09 N central thrust the module stays above T/W 2.75 up to 485.3 g. Each part is weighed against this ledger as it arrives or is made, in this order:
- blades before the set is made;
- the 12 mm belt, the 61804 pair and the MR84ZZ on receipt;
- the frame before the rotor goes in.

Any overrun is taken back from blade ballast and the 11.5 g fastener and adhesive allowance before the frame is closed. Against the official T/W 2.5 the margin is 29 g.

## 5. Cost (from `BOM_v21_1.csv`)
**Prototype ₹85,239. Batch of 5: ₹47,538 per module (₹2,37,690 for 5).** Labour is not included. Cost changes are listed in the BOM rows' notes.
