---
title: "CycloProp: Detailed Design of a Vectored Cyclorotor Module"
subtitle: "PUSHPAK Grand Challenge 2026, Grand Challenge 2: Stage 2 Detailed Design Report (DRAFT v0.1)"
---

<div class="titlepage">

# CycloProp: Detailed Design of a Vectored Cyclorotor Module

**PUSHPAK Grand Challenge 2026 · Grand Challenge 2: "CycloProp: Advanced UAV Propulsion Challenge"**
**Stage 2: Detailed Design Report**

DRAFT v0.1 · 12 November 2026 · not for submission

| | |
|---|---|
| Team name | [[TEAM NAME]] |
| Team ID / registration no. | [[TEAM ID]] |
| Institute | [[INSTITUTE]] |
| Team members | [[NAME 1 (role)]], [[NAME 2 (role)]], [[NAME 3 (role)]], [[NAME 4 (role)]] |
| Faculty mentor | [[MENTOR]] |
| Contact | [[E-MAIL]] |
| Submission | on or before 02 December 2026 to [[SUBMISSION ADDRESS, confirm against the registration e-mail]] |

</div>

<div class="pagebreak"></div>

## Reading guide

- **Status.** This is the first full draft, assembled on 12 Nov 2026 from the project's analysis reports. Three analyses were still running when it was assembled. Their numbers are shown as **`[[PENDING: …]]`** and are listed in Appendix D.
- **Origin tags.** Every number carries its origin: **[CALC]** our calculation, **[CFD]** our OpenFOAM simulation, **[FEA]** our CalculiX simulation, **[CAD]** measured on the AutoCAD model, **[M]** maker's datasheet, **[FT]** full-text literature, **[HYP]** an assumption still to be measured, **[PLAN]** a planning assumption.
- **Baseline.** The module described is CAD **v18** (51 solids, 460.9 g) with the drive and actuator parts selected on 12 Nov 2026. These parts are being put into the CAD as **v19** (projected 476.7 g in BOM revision 2).
- **Length.** This draft prints to 32 A4 pages (≈ 10,500 words, 15 figures): front matter pp. 1–4, Chapters 1–13 pp. 5–27, references pp. 28–29, appendices pp. 30–32. The rules state no page limit (Appendix E, question 4).
- **Inconsistencies.** Where two source reports disagree, the value used here is stated and the disagreement is logged in `consistency_issues.md` (issue numbers **C-n** in the text).

## Executive summary

CycloProp is a single four-blade cyclorotor module (R 110 mm, span 250 mm, chord 70 mm, NACA 0015). It is driven by one brushless motor through a 4.5 : 1 timing belt. Blade pitch comes from a four-bar linkage on an eccentric pin, giving +45.7° / −27.1°. The thrust is vectored by turning that eccentric pin about the rotor axis with a small bus servo. The structure is carbon-fibre tube and sandwich plate, designed against stiffness and resonance rather than strength.

**Headline numbers (rated point, e = 14 mm, static hover, sea level)**

| Quantity | Value | Uncertainty band / note | Origin |
|---|---|---|---|
| Rated thrust | **12.0 N** at ≈ 2290 rpm | 3D band at 2290 rpm: 11.8–12.3 N (k_T 0.95–0.99); 10.0–12.4 N (wide k_T 0.80–1.00); LOM-1: 11.8–13.5 N. [[PENDING: wall-resolved CFD value and band, CFD_results_v18.md]] | [CFD] screening + [CALC] |
| Official 10 N | reached at **2050–2300 rpm** | at or below the rated speed across the whole 3D band | [CALC] |
| Thrust capacity | ≈ 13.2 N at 2400 rpm; ≈ 13.7 N at 2290 rpm with the e = 15 mm slot | 2400 rpm is the top of the analysed vibration-safe band | [CALC], [CFD] |
| Module mass | **476.7 g** (v18 460.9 g + selected parts, projected) | 476.7–491.2 g (v19 projection → estimated as-built) [[PENDING: CAD v19 mass]] | [CAD] + [M] + [CALC] |
| **T/W at 12 N** | **2.57** | **2.49–2.57** over the mass band; 2.74–2.82 at 13.2 N | [CALC] |
| Mass allowed for T/W > 2.5 at 12 N | 489.5 g | margin 12.8 g at 476.7 g; −1.7 g at the as-built estimate | [CALC] |
| Rated rotor speed | ≈ 2290 rpm (CFD scaling gives 2284) | tip speed 26.4 m/s | [CFD] |
| Shaft power at 12 N | **≈ 223 W** (0.93 N·m) | 202–283 W (CFD, k_P 1.0–1.4, 10 % tare); LOM-1 282–364 W. [[PENDING: CFD_results_v18.md]] | [CFD], [CALC] |
| Electrical input at 12 N | ≈ 300 W (≈ 12–13 A at 6S) | motor maker's test point matches the rated torque | [M], [CALC] |
| Vectoring range | **full 360°** (multi-turn servo); thrust direction φ_T = ε + φ₀, \|T\| constant | slew 136 °/s at the turntable (±30° in 0.22 s); φ₀ ∈ [−5°, +22°], trimmed on the test stand | [CALC], [CFD] |

**Requirements compliance**

| Official requirement | Status in this design | Chapter |
|---|---|---|
| Thrust ≥ 10 N | Met at 2050–2300 rpm (all 3D bands); 12 N rated | 2 |
| T/W > 2.5 (complete module) | 2.57 at 12 N with the selected parts; the as-built estimate (2.49) is just below the limit. Mass actions in §4.4 or a 12.5 N rating restore the margin | 3, 4 |
| Cyclorotor with blade-pitch variation | Four-bar on eccentric: +45.70° / −27.13° | 5 |
| Thrust vectoring by kinematic and performance analysis | Exact 1 : 1 map (proved and unit-tested), CFD and LOM-1 agree on magnitude and side; 360° actuator | 5 |
| CAD and CAE-supported design | AutoCAD Mechanical (51 solids, 0 collisions), OpenFOAM URANS, CalculiX FEA, Python models (36 tests) | 2, 5, 6, 10 |
| Build-ready design | Process, fits, jigs, assembly and inspection plan; BOM with Indian suppliers | 8, 9 |

**Main open points before submission (2 Dec 2026)**
1. Wall-resolved CFD (running) must replace the screening thrust and power numbers.
2. The rod-force resultant overloads the main bearings at the v18 spacing. The fix (bearing centres ≥ 40 mm) is in v19; the net-load FEA check is running.
3. The as-built mass estimate (491 g) is 1.7 g over the T/W 2.5 limit at 12 N. The blades (+10 g over CAD) are the deciding item.

### Deliverable map

| Stage 2 item (official) | Evaluation criterion (weight) | Chapter |
|---|---|---|
| 3. Aerodynamic analysis / simulation for thrust | Feasibility of 10 N (15); Aerodynamic analysis quality (15) | 2 |
| 6. Material selection and mass estimate | Feasibility of T/W > 2.5 (15); Materials (10) | 3 |
| 7. Thrust-to-weight estimate | Feasibility of T/W > 2.5 (15) | 4 |
| 2. Kinematic model of blade-pitch mechanism | Kinematic design of pitch and vectoring (15) | 5 |
| 4. Structural analysis | Structural design and strength (15) | 6 |
| 5. Motor, actuator, bearing, controller selection | Feasibility (15 + 15); Structural (15) | 7 |
| 8. Manufacturability and assembly plan | Manufacturability, material, cost (10) | 8 |
| 9. Bill of materials and cost | Manufacturability, material, cost (10) | 9 |
| 1. CAD model of the complete module | CAD quality and packaging (5) | 10 |
| 10. Risk assessment and mitigation | Presentation and technical clarity (10) | 11 |
| 11. Build and test plan | Presentation and technical clarity (10) | 12 |

<div class="pagebreak"></div>

## Contents

1. Introduction, requirements and design overview
2. Aerodynamic analysis and thrust prediction (item 3)
3. Material selection and mass estimate (item 6)
4. Thrust-to-weight estimate (item 7)
5. Kinematic model of the pitch and vectoring mechanism (item 2)
6. Structural analysis (item 4)
7. Motor, actuator, bearing and controller selection (item 5)
8. Manufacturability and assembly plan (item 8)
9. Bill of materials and cost estimate (item 9)
10. CAD model of the complete module (item 1)
11. Risk assessment and mitigation plan (item 10)
12. Build and test plan for the next phase (item 11)
13. Conclusions and actions to submission
References · Appendices A–F

<div class="pagebreak"></div>

## 1. Introduction, requirements and design overview

### 1.1 Requirements and our interpretation
The official hard requirements are: thrust ≥ 10 N; T/W > 2.5 on the complete module ("rotor blades, frame, pitch mechanism, motor, actuator, and associated mounting hardware"); a cyclorotor with blade-pitch variation; thrust vectoring shown through kinematic and performance analysis; CAD and CAE support; and a build-ready design [1].

Assumptions where the rules are silent (all to be confirmed with the organisers, Appendix E):
- **Operating condition:** static hover thrust, sea-level ISA air (ρ = 1.225 kg/m³).
- **Module boundary:** the ESC and the module wiring are **counted**. The battery and the controller (Raspberry Pi Pico 2, 3 g) are **not counted**. Counting the controller lowers T/W at 12 N from 2.57 to 2.55.
- **Strict inequality:** T/W must exceed 2.5. At 12 N this caps the module at **489.5 g** [CALC].
- **Design point:** 12 N, i.e. 20 % above the official 10 N. The 2 N margin absorbs the aerodynamic uncertainty (Chapter 2) and lets T/W > 2.5 be met with a realistic mass.

### 1.2 Configuration
![CAD v18 module, isometric view (AutoCAD Mechanical 2027, rotor 0°, eccentric 0°, e = 14 mm)](../research/figures/cad/v18_iso.png)

| Parameter | Value | Source |
|---|---|---|
| Blades | 4 × NACA 0015, chord 70 mm, span 250 mm, pivot at 25 % chord | design recommendation [2, 3] |
| Rotor radius (pivot circle) | 110 mm (c/R = 0.64) | sizing sweep [CALC] |
| Pitch mechanism | four-bar: crank 25 mm, rod 115.08 mm, eccentricity 14 mm (slotted 12–16 mm) | CAD v18 |
| Pitch schedule | +45.70° / −27.13° (mean +6.13°, first harmonic 35.53°) | [CAD], [CALC] |
| Vectoring | eccentric pin on a turntable, Dynamixel XL330-M288-T, 68T/15T spur (4.53 : 1), 360° | Chapter 7 |
| Drive | T-Motor Velox V2812 KV925 on 6S, Gates 2MGT 9 mm belt 72T/16T (4.5 : 1) | Chapter 7 |
| Rotor structure | CFRP spars 8 × 6; CFRP shaft 15 × 13; sandwich spiders 0.5/6/0.5 mm | FEA (Chapter 6) |
| Frame | sandwich side plates 0.5/5/0.5 mm, three CFRP standoffs 6 × 4; module bolted at **both** plates | FEA |
| Overall envelope | 331.8 × 307.0 × 411.0 mm (v18) | [CAD] |

The architecture was chosen from eight candidates (design matrix in `docs/research/design_architecture_matrix.csv`). A fixed eccentric fails the vectoring requirement. Variable eccentricity needs a second actuator. Per-blade servos cannot reach ±40° at 38 Hz. Stationary end plates add about 45 g, which the mass budget cannot carry. The servo-rotated eccentric has been flown on a UAV-scale cyclorotor [7] and needs only one small actuator.

### 1.3 How the design evolved
| Version | Date | Change | Module mass | T/W at 12 N |
|---|---|---|---|---|
| v14 (inherited) | — | ±8.5° pitch, solid Al blades, no vectoring | ≈ 750 g blades alone | fails |
| v15 | 7 Nov | AutoCAD rebuild of the v14-derived layout | 707 g | 1.73 |
| v16 | 7 Nov | flight layout, CFRP structure; FEA fixes (15 × 13 shaft, sandwich plates and spiders, 8 mm bushings) | 436.7 → 457.3 g | 2.68 |
| v17 | 8 Nov | Ø5 eccentric pin, belt by tooth count, load-bug fix | 458.8 g | 2.67 |
| **v18** | 12 Nov | 4P resonance fix: spider core 4 → 6 mm | **460.9 g** | **2.65** |
| v19 (in progress) | — | selected motor/servo/ESC, 72T pulley, 45 mm cartridge with bearings ≥ 40 mm apart, rod-eye bearings, brass pinion | [[PENDING: CAD v19; projected 476.7 g]] | [[PENDING: projected 2.57]] |


## 2. Aerodynamic analysis and thrust prediction (item 3)

### 2.1 Approach
Two independent methods are used and cross-checked:
1. **LOM-1**, a single-streamtube, quasi-steady blade-element model with an elevated dynamic-stall angle (`tools/cyclo/aero.py`, `vectoring.lom1_solve`). It was calibrated on two measured UMD rotors within ±5 % on thrust [2]. Its power calibration is uncertain, so it is carried as two calibrations: optimistic (cd0 0.05) and conservative (cd0 0.12, k_d 1.5).
2. **2D URANS CFD** in OpenFOAM v14: k-ω SST, non-conformal sliding interfaces, with each blade driven by the **exact four-bar pitch table** of the CAD. A wall-resolved production run is in progress (§2.4).

Thrust in 2D is scaled to the 250 mm span. It is then corrected to 3D with a factor k_T taken from 3D/2D cyclorotor CFD with closed ends [4] (k_T 0.95–0.99, power k_P 1.03–1.20). Because that study is at a much larger scale, a wider band k_T 0.80–1.00 and k_P 1.0–1.4 is also carried (C-9).

### 2.2 Screening CFD results (coarse mesh, wall functions)
Setup: Gmsh mesh of 109 k cells, far field 20 R, 1° per time step, 10 revolutions, averages over the last 2 revolutions [CFD].

| Case | Linkage | Pitch range | 2D thrust (N) | Aero power (W) | FM (A = 2Rb) | Last-cycle change |
|---|---|---|---|---|---|---|
| **B0 (as built)** | e 14, L 115.08 | +45.7 / −27.1° | **8.38** | 101.5 | **0.66** | +0.2 % |
| E15 | e 15, L 114.65 | +47.9 / −30.6° | 9.59 | 140 | 0.58 | +0.6 % (still rising) |
| E16 | e 16, L 114.30 | +50.6 / −33.8° | 9.47 | 159 | 0.51 | +0.8 % |

(C-6: the B0 thrust is quoted as 8.36, 8.38 and 8.40 N in different places; the spread is 0.5 %.)

Findings:
- **E16 is dominated.** It gives no more thrust than E15 for 13 % more power. The 50° top pitch is past stall onset, which agrees with the measured 45°/25° optimum of [2].
- **The as-built linkage gives 8.1 N in 3D at 1880 rpm**, short of 12 N, because the four-bar has a 35.5° first harmonic and a +6.1° bias rather than a symmetric ±40°. The bias costs 12–15 % thrust in LOM-1 [CALC].
- **Decision:** keep e = 14 mm and raise the rated speed to ≈ 2290 rpm (thrust ∝ rpm², power ∝ rpm³). E15 would need 2141 rpm but 28 W more shaft power. The slotted eccentric keeps e = 15 mm as a "thrust-margin" setting (+14 % thrust, +37 % power).

| Option, scaled to 12 N | rpm | Aero / shaft power (W) | Centrifugal load vs 1880 rpm |
|---|---|---|---|
| **B0, e = 14 (selected)** | **2284** | **200 / 223** | × 1.48 |
| E15, e = 15 | 2141 | 226 / 251 | × 1.30 |
| E16, e = 16 | 2149 | 261 / 290 | × 1.31 |

### 2.3 Cross-check with LOM-1
At e = 14 mm and 1880 rpm (2D), the converged LOM-1 gives **9.18 N (optimistic) and 8.40 N (conservative)**. The CFD gives 8.38–8.40 N, so it lies inside the LOM-1 bracket. At e = 16 the two methods agree within 1–6 %. At the rated 2290 rpm LOM-1 gives 13.6 / 12.5 N in 2D, i.e. **11.8–13.5 N in 3D** [CALC]. This supports 12 N at ≈ 2290 rpm from an independent method.

Power is the less certain quantity. LOM-1 gives 282–364 W shaft at 2290 rpm, against 223 W from the CFD. The 2D CFD has no tip or end losses, and the screening mesh under-resolves skin friction, so both push the CFD power low.

(C-7: the CFD report quotes LOM-1 as 7.8–9.2 N for "the same first-harmonic schedule". That figure comes from a mean + first-harmonic fit to the pitch extremes, not from the four-bar schedule itself; the converged values for the exact schedule are used here.)

![Predicted 3D thrust against rotor speed: screening CFD with two k_T bands and the LOM-1 range at 2290 rpm. Script: docs/report/figures/make_report_figs.py](figures/r1_thrust_band.png)

### 2.4 Thrust prediction at the rated point and feasibility of 10 N

| k_T (3D/2D) | 3D thrust at 2290 rpm | rpm for 10 N | rpm for 12 N |
|---|---|---|---|
| 1.00 | 12.4 N | 2054 | 2250 |
| 0.97 (central) | 12.1 N | 2085 | **2284** |
| 0.95 | 11.8 N | 2107 | 2308 |
| 0.85 | 10.6 N | 2228 | 2440 |
| 0.80 (wide band, low edge) | 10.0 N | 2296 | 2515 |

[CALC from B0 2D thrust 8.38 N at 1880 rpm, T ∝ rpm².]

- **10 N is reached at or below the rated speed for every k_T in the band.** This is the basis of the feasibility claim for the 10 N criterion.
- **12 N** needs 2250–2310 rpm in the narrow band and up to ≈ 2515 rpm at the wide-band low edge. The fall-backs are: speed up to 2400 rpm (inside the analysed vibration-safe band, 13.2 N at k_T 0.97), then the e = 15 slot (+14 %). With both, 12 N is reachable down to k_T ≈ 0.80.
- **Production CFD:** [[PENDING: CFD_results_v18.md — wall-resolved O-grid (248 k cells, y+ ≈ 1), e = 14, 2284 rpm, 12 revolutions: 2D thrust ___ N, aero power ___ W, FM ___, 3D thrust band ___ N, GCI from the medium mesh (446 k cells) ___ %, time-step study ___]]. The four plots already in `docs/research/figures/cfd_v18/` were drawn from the spin-up revolution only and are **not** used here (C-10).

### 2.5 Thrust direction (input to vectoring)
In the 2D CFD the mean force for B0 points **+0.5° from the eccentric offset direction** (Fx 8.40 N, Fy 0.07 N) [CFD]. LOM-1 puts it at +21.8° / +21.4°. The difference comes from flow curvature and wake effects that LOM-1 does not model [13]. The design therefore carries **φ₀ ∈ [−5°, +22°]** and trims φ₀ on the test stand (Chapter 5). (C-5: several reports still quote the raw post-processor angle "89–95° from +y". It is the same result in a different frame, not a 90° offset.)

[[PENDING: φ₀ at 2284 rpm from the wall-resolved run]]

### 2.6 Method quality and limits
- **Verified:** pitch tables are exact (closure < 10⁻¹² m); sliding-interface coverage 1.000 throughout; blade-mean forces equal within ±5 % (periodic solution); force histories and logs archived in `cfd/results/`.
- **Still to do before final numbers (quality gates of `CFD_methodology.md` §9):** y+ ≈ 1 production mesh (running), mesh study with GCI, time-step study (1° / 0.5° / 0.25°), domain-size check, validation against the Irwin et al. benchmark [5, 6], and a 3D correction from one coarse 3D run or the literature band.
- **Known limits:** 2D (no tip vortices, no spider or standoff blockage); URANS on dynamic stall; one operating point per case.


## 3. Material selection and mass estimate (item 6)

### 3.1 Selection criteria and choices
The design is driven by stiffness and resonance at 1P and 4P (Chapter 6), then by mass, then by what can be bought or made in India within the window to the finale, then by cost and by what a student team can make with outsourced CNC.

| Part family | Chosen material | Main reason (evidence) |
|---|---|---|
| Blade shells | XPS foam core (prototype) or Rohacell 31 (flight) + 2 plies 3K twill CFRP, epoxy | Closed torsion box: twist 0.036° [FEA]. A printed PA-CF shell would be 2.7 × heavier; an open balsa structure twists |
| Spars | Roll-wrapped CFRP tube 8 × 6, [±45/0₂]s | 83 MPa at 2284 rpm, Tsai–Wu ratio ≈ 4 [FEA]. Pultruded tube is weak in torsion and cracks under the crank clamp |
| Main shaft | Roll-wrapped CFRP tube 15 × 13 | First cage mode 26 → 51 Hz [FEA]; matches the 6802 bore |
| Spiders | Sandwich: 0.5 mm CFRP skins + 6 mm PMI (Rohacell-51 class) core | 4P margin 3 % → 30 % for +1.1 g [FEA] |
| Side plates | Sandwich 0.5/5/0.5 | Frame mode 12 → 57.9 Hz; face stress 59 MPa; wrinkling SF 3.8 [FEA] |
| Standoffs | Pultruded CFRP tube 6 × 4 | Mostly axial load; cheapest CFRP in India (Rs 417–999/m) |
| Rods | CFRP strip 6 × 3 from 3 mm quasi-isotropic plate | Low stresses; buckling SF ≈ 15 in compression [CALC] |
| Cranks | Al 7075-T6 | Fatigue SF ≥ 7 [FEA]; machinable pinch clamp |
| Hubs, cartridge, spigot, turntable insert | Al 6061-T6 | Holds H7 bearing seats; PA-CF creeps |
| Pins | Ø5 hardened dowel (eccentric); Ø3 ground silver steel shoulder pins (cranks) | Endurance ≥ 400 MPa; shoulder form avoids the "walking" pins reported by [9] |
| Pivot bushings | iglidur J flange bushing, 8 mm long, **greased** | Dry p·v fails at 2290 rpm (Chapter 7) (C-12) |
| Turntable, shaft pulley | PA-CF (Bambu PAHT-CF), FDM | Quick iteration; Al insert at the bearing and pin seat |

Material data are typical handbook values with a 0.5 knock-down on composite ply strengths [HYP]. Supplier datasheets and coupon tests replace them in the build phase (BT-3, Chapter 12).

### 3.2 Mass estimate
The v18 CAD gives the reference mass from solid volumes × a density table, plus four purchased allowances [CAD].

| Group | Mass (g) | Share |
|---|---|---|
| CFRP tube and strip (spars, shaft, standoffs, rods) | 99.2 | 21.5 % |
| Motor + servo (v18 placeholders) | 89.9 | 19.5 % |
| Sandwich plates (side plates 46.2, spiders 19.6) | 65.8 | 14.3 % |
| Blades (4) | 65.2 | 14.1 % |
| Steel (bearings 29.7, pins 9.6) | 39.3 | 8.5 % |
| Aluminium 6061 | 31.5 | 6.8 % |
| PA-CF prints | 15.5 | 3.4 % |
| Al 7075 cranks | 12.5 | 2.7 % |
| Polymer bushings | 5.0 | 1.1 % |
| Purchased allowances (ESC 10, wiring 10, belt 2, fasteners and adhesive 15) | 37.0 | 8.0 % |
| **CAD v18 module** | **460.9** | rotating 197.9 g |

The full ledger (30 rows, 51 solids) is in Appendix B.

### 3.3 From CAD v18 to the selected parts (v19)
The drive and actuator selection (Chapter 7) changes the mass by **+12.9 g** [M + CALC]:

| Change | Δ (g) |
|---|---|
| Motor V2812 (78.6 g with leads) instead of the 68 g envelope | +10.6 |
| 72T 11 mm shaft pulley, wider motor pulley, 9 mm belt | +5.8 |
| ESC Tekko32 (5.8 g + 2 g capacitor) instead of 10 g | −2.2 |
| Servo XL330 (18.0 g) instead of 21.9 g | −3.9 |
| 6802 pair at catalogue mass; cartridge lengthened to 45 mm | −1.0 |
| 6800 at catalogue mass | −3.0 |
| Rod-eye ball bearings (4 × MR85ZZ, 4 × 693ZZ) and larger eyes | +5.7 |
| Hall sensor, magnet, wiring | +1.0 |
| Subtotal (`component_selection.md` §7) | **473.8 g** |
| Servo pinion in brass (m 0.8 15T, 3.54 g) instead of PA-CF (0.54 g) | +3.0 |
| **Module, v19 projected (BOM revision 2)** | **476.7 g**; rotating 207.5 g |

[[PENDING: CAD v19 `(c19:mass)` total and rotating mass; projected 476.7 g]]

### 3.4 As-built estimate
Some items are known to differ from the v19 projection (`mass_ledger_v18.md` §5, revision 2) [CALC, C-2]:

| Item not yet in the projection | Δ (g) |
|---|---|
| Blades at the layup estimate (≈ 18.8 g each incl. LE ballast for the CG) vs CAD 16.3 g | +10.0 |
| Turntable Al insert | +2.0 |
| Bearing-cartridge mounting flange | +1.5 |
| Real hubbed 16T motor pulley | +2.6 |
| Main shaft lengthened for the taller cartridge | +1.4 |
| V2812 leads trimmed to length | −3.0 |
| **Estimated as-built module** | **≈ 491.2 g** |

The blades are the largest uncertainty. A blade at the CAD mass (16.3 g) keeps the module at ≈ 481 g (T/W 2.54). The first blade is therefore made and weighed early (week of 19 Nov; inspection I-2/I-3).

## 4. Thrust-to-weight estimate (item 7)

### 4.1 Definition
T/W = T / (m g), with g = 9.80665 m/s², m the complete module mass (§1.1 boundary) and T the static hover thrust.

### 4.2 Result

| Mass case | m (g) | T/W at 10 N | **T/W at 12 N** | T/W at 13.2 N (2400 rpm) | Thrust for T/W = 2.5 |
|---|---|---|---|---|---|
| CAD v18 (placeholder motor/servo) | 460.9 | 2.21 | 2.65 | 2.92 | 11.30 N |
| v18 + selected parts (`component_selection.md`) | 473.8 | 2.15 | 2.58 | 2.84 | 11.62 N |
| **v19 projected (+ brass pinion, BOM rev. 2)** | **476.7** | 2.14 | **2.57** | 2.82 | 11.69 N |
| Estimated as-built | 491.2 | 2.08 | 2.49 | 2.74 | 12.04 N |

[CALC]

![T/W against module mass at 10, 12 and 13.2 N. The shaded band is the mass uncertainty between the v19 projection and the as-built estimate.](figures/r2_tw_vs_mass.png)

- **At the official 10 N alone, T/W > 2.5 needs m < 408 g.** No credible module with a 360° vectoring actuator reaches that, so the design is rated at 12 N.
- With the selected parts, **T/W = 2.57 at 12 N**, which is 3 % above the limit with 12.8 g of mass margin.
- At the as-built estimate (491.2 g) the module is 1.7 g over the limit (T/W 2.49). The design answer is either to recover mass (§4.4) or to rate the module slightly higher: at 12.5 N (≈ 2335 rpm, inside the vibration-safe band) T/W = 2.59 at 491.2 g, and 2.5 needs only 12.04 N.

### 4.3 Combined uncertainty
- **Mass uncertainty** is handled by the ledger and weigh-as-you-go (I-2). The alarm level is 480 g.
- **Thrust uncertainty** does not reduce T/W at rated thrust, because the controller sets the speed for the thrust. It is absorbed by speed (up to 2400 rpm) and by the e = 15 slot, at the cost of power. The power band (202–364 W shaft) is checked against the drive in Chapter 7.
- **Combined statement:** T/W at the 12 N rated point is **2.49–2.57** [CALC]; at a 12.5 N rating it is 2.59–2.67. [[PENDING: update with the v19 CAD mass and the production CFD rpm for 12 N]]

### 4.4 Mass actions identified (not yet applied)
| Action | Saving (g) | Evidence |
|---|---|---|
| Trim motor leads to length | ≈ 3 (already in the as-built estimate) | [HYP] |
| Crank 10 × 4 → 8 × 3 mm | ≈ 5 | FEA fatigue SF > 5 at the smaller section |
| Titanium M3/M2.5 screws | ≈ 1.5 | [HYP] |
| Lighter hub-less 16T pulley | ≈ 2 | [HYP] |
| Blade skin: 1 ply at mid-span with a ±45 root strip | up to 8 per blade | torsion must be re-checked |
| 3-blade variant (gate G1) | ≈ 30 | [CALC], aerodynamic penalty, needs CFD |

Source: `mass_ledger_v18.md` §5 (revision 2).


## 5. Kinematic model of the pitch and vectoring mechanism (item 2)

### 5.1 Model
Each blade pivots at P = R(cos ψ, sin ψ). A crank of length a = 25 mm along the chord ends at C, and a rod of length L joins C to the eccentric pin E = e(cos ε, sin ε), where ε is the turntable angle. The closure |C − E| = L gives the crank angle φ, and the geometric pitch is θ = φ − (ψ − π/2), positive nose-out (`tools/cyclo/vectoring.py`, model KIN-V18).

**Verification:** the model reproduces `c18:pitch-range` of the CAD exactly (+45.70° / −27.13°). It matches a line-by-line port of the LISP solver to 2 × 10⁻¹⁵ rad, every row of the v17 eccentricity table to 0.006°, and the CFD pitch tables to 0.05°. The 26 kinematics tests and the full 36-test suite pass.

### 5.2 Pitch schedule, harmonics and rates
![Pitch schedule over one revolution for the four blades (CAD-exact)](../research/figures/kinematics/fig01_pitch_schedule.png)

| Quantity | Value |
|---|---|
| Max / min pitch | +45.70° at ψ = 7.8° / −27.13° at ψ = 192.7° |
| Harmonics θ₀ / θ₁ / θ₂ / θ₃ | +6.13° / 35.53° / 3.03° / 0.93° |
| Pitch rate, acceleration at 2290 rpm | 9 030 °/s; 62 200 rad/s² |
| Reduced pitch rate k_p | ≤ 0.21 (independent of rpm; dynamic-stall delay regime) |

### 5.3 Linkage health and sensitivity
- **Transmission angle** 74.8°–144.0°. This is 4° outside the usual 40°–140° guideline at the top of the circle. The rod lever arm is still 59 % of the crank and there is no toggle risk (|cos| ≤ 0.71). At e = 16 it worsens to 151°, a second reason to reject e = 16.
- **Closure window:** the linkage closes at every azimuth if R + e − a ≤ L ≤ R − e + a. At e = 14 this is 99–121 mm; the as-built 115.08 mm is inside. At L = 115.08 mm, e ≤ 19.9 mm.
- **Sensitivity:** rod length mostly shifts the bias (**+2.71° per mm**); eccentricity mostly scales the amplitude (+2.86° first harmonic per mm). Rods are therefore matched to ±0.05 mm in a jig. Using a different e needs threaded rod ends (about ±1 mm) to hold the bias.

![Design map in the (e, L) plane: top and mean pitch, transmission-angle limits and the closure window](../research/figures/kinematics/fig05_design_map_e_L.png)

### 5.4 Thrust vectoring
Turning the turntable by Δε rotates the eccentric about the rotor axis. Every blade's schedule shifts by the same Δε in azimuth, so for an axisymmetric rotor in hover:

**φ_T(ε) = ε + φ₀, |T(ε)| = constant** (proposed EQ-VEC-001)

This is exact by symmetry and holds for any aerodynamic model and any rpm. It was checked numerically to 10⁻¹². Only the offset φ₀ needs a model or a measurement: +0.5° in 2D CFD, +21.8° in LOM-1, so φ₀ ∈ [−5°, +22°]. Both methods put the thrust on the eccentric side of the rotor.

![Vectoring map: thrust direction against turntable angle (slope 1, constant magnitude) for CFD and LOM-1](../research/figures/kinematics/fig08_vectoring_map.png)

**Calibration (test stand):** set ε = 0, measure the force direction at three speeds (e.g. 1500 / 1880 / 2290 rpm) to get φ₀(rpm), then command ε = φ_desired − φ₀(rpm).

**Thrust magnitude** is controlled in flight by rotor speed (T ∝ Ω²). The slotted eccentric gives a second, ground-set magnitude channel. In LOM-1 the gain flattens above e ≈ 13 mm while power keeps rising; e = 14 sits at the knee.

![Thrust and power against eccentricity (LOM-1, two calibrations) with the CFD points](../research/figures/kinematics/fig09_thrust_vs_eccentricity.png)

### 5.5 Link loads and actuator demand
A moment balance about each pivot (rigid pitching assembly: m 30.3 g, I_p 9.02 × 10⁻⁶ kg·m², CG 4.96 mm aft as drawn) gives at 2290 rpm [CALC]:

| Case | Rod force max / min | Eccentric-pin force mean / peak | Turntable torque |
|---|---|---|---|
| Blade CG on the pivot axis | +38.1 / −11.0 N | 34.8 / 50.4 N | 0 mean, ±0.14 N·m (4P, 153 Hz) |
| CG 4.96 mm aft (as drawn) | −7.1 / −46.3 N | 34.8 / 50.1 N | same |

- The 46 N rod load reproduces the FEA crank load independently. Balancing the blade CG onto the pivot halves the rod and pivot loads, so CG ±0.3 mm is an inspection item (I-3).
- **The turntable torque has zero mean**, because the inertial and centrifugal loads do no net work per revolution. The servo sees mainly a ±0.14 N·m ripple. With SF 2 the demand is 2.8 kg·cm at the turntable. The selected XL330 with 4.53 : 1 gives about 20 kg·cm, a margin of ≈ 7. Unsteady aerodynamic pitching moments are not in the model, so the turntable torque is measured on the spin rig before the servo is frozen (C-4).

![Link loads over one revolution at 2290 rpm](../research/figures/kinematics/fig07_link_loads.png)

### 5.6 Actuator travel and rate
With the multi-turn XL330 there is no travel limit, so the full 360° is available. Slew is 136 °/s at the turntable: ±30° in 0.22 s, 90° in 0.66 s. This is ample for trim and yaw, which are slow (≪ 1 Hz). A standard 120° hobby servo through the v18 gear envelope (≈ 4.5 : 1) would give only ±13°; that option is rejected. A hall index on the turntable homes the multi-turn count at power-up.

![Actuator travel, torque and rate requirements against reduction ratio](../research/figures/kinematics/fig10_actuator.png)


## 6. Structural analysis (item 4)

### 6.1 Method
- **Tools:** Gmsh 4.15 and CalculiX 2.23 (open source). Models: rotor cage (beams), frame (beams + lumped masses), lower spider (3D solid from the CAD STEP, 71 k nodes), crank (3D solid, 41 k nodes), and a Campbell analysis with Coriolis and centrifugal prestress.
- **Method check:** a CFRP spar under centrifugal load matches the closed-form deflection within 0.3 %. Bearing reactions are taken from equilibrium, because CalculiX beam reaction output proved unreliable.
- **Loads (rated 2284–2290 rpm):** centrifugal; thrust 12 N; aero torque; rod loads 46 N per spar foot (CG 5 mm aft); belt pull 100 N; eccentric resultant 60 N on the frame; 3 g lateral manoeuvre.
- **Composite checks:** classical laminate theory with Tsai–Wu, ply data T300-class with a 0.5 knock-down [HYP].

### 6.2 Results at the rated speed

| Component | Result | Allowable / criterion | Status |
|---|---|---|---|
| Spar 8 × 6 | 83 MPa; Tsai–Wu ratio ≈ 4 (2.7 incl. crank torque, at 1880 rpm) | ratio > 1.5 | OK (C-8) |
| Spider sandwich skins | ≈ 66 MPa; ratio ≈ 1.9 at the hole peak | ratio > 1.5 | OK, lowest composite margin; ply data needed |
| Lower spider (3D solid, 1880 rpm, 1.5 mm solid version) | peak 85.3 MPa at holes, p99 24 MPa | 150 MPa open-hole/fatigue | SF 1.8 at peak |
| Side-plate faces | 59 MPa; wrinkling SF 3.8; core shear SF 2.2 | — | OK |
| Crank 7075-T6 (3D solid) | 7.5 MPa (≈ 20 MPa with Kt at the pin) | endurance 159 MPa | fatigue SF ≥ 7; oversized |
| Eccentric pin Ø5 | 88 MPa at 1880 rpm, ≈ 130 MPa scaled to 2290 rpm, fully reversed | hardened dowel, endurance ≥ 400 MPa | OK |
| Turntable bore (PA-CF) | ≈ 59 MPa embedment scaled | — | needs Al insert (in v19 list) |
| Hub lateral deflection | 0.33 mm | pitch error | OK |
| Frame misalignment, eccentric vs cartridge | 0.037 mm (both plates bolted) | — | OK |
| Blade twist (2-ply ±45 skin) | 0.036° | < 1° | OK |
| Potted M3 inserts | 37 N each, SF ≈ 10 | — | OK |
| Hub–spider bond | 0.40 MPa | 5 MPa | OK |
| Pivot bushing p·v | 0.49 MPa·m/s at 2290 rpm | 0.34 dry / ≈ 0.68 greased | OK only greased (C-12) |

### 6.3 Design changes the FEA forced
1. **Shaft 10 × 8 → 15 × 13 CFRP.** The first cage mode was 26 Hz, below 1P (critical speed at 1570 rpm). It is now 50.6 Hz.
2. **Sandwich side plates and two-plate mounting.** 2 mm solid plates with an upper-only mount swayed 35 mm with a 12–15 Hz first mode. Now 0.037 mm and 57.9 Hz. The vehicle must bolt the module at **both** side plates (interface requirement).
3. **Sandwich spiders (0.5/4/0.5).** These removed a backward-whirl image that coincided with 1P.
4. **Spider core 4 → 6 mm (v18).** Mode identification at 2284 rpm showed blades translating axially on spiders bending out of plane (185.6 Hz rotating frame). Spider bending stiffness rises with the skin separation squared, so the 4P margin went from 3 % to 30 % for +1.1 g.
5. **Pivot bushing 4 → 8 mm** to meet the p·v limit at 1880 rpm (and greased at 2290 rpm).

### 6.4 Rotor dynamics
![Cage modes in the stationary frame (Campbell with Coriolis, 6 mm spider core) against 1P, 2P and 4P; frame modes dashed; operating band shaded](figures/r3_campbell.png)

| rpm | 1P margin | 4P margin |
|---|---|---|
| 1500 (spin-up) | 182 % | 5 % |
| 1700 | 149 % | 13 % |
| 2000 | 112 % | 23 % |
| **2284 (rated)** | **75 %** | **30 %** |
| 2400 | 62 % | 30 % |

- 4P crosses a cage mode near 1500 rpm and the 114 Hz frame mode at 1710 rpm. Both are passed quickly during spin-up, with no dwell.
- The 172 Hz frame mode is crossed by 4P at 2580 rpm, inside the 1.2 × overspeed proof (2750 rpm). The proof run ramps quickly through 2500–2650 rpm.
- **2P** passes the lowest cage images (≈ 65–72 Hz) between about 2050 and 2290 rpm, and the 57.9 Hz frame mode at 1740 rpm. 2P forcing is weak for a balanced four-blade rotor. It is checked in the run-up waterfall (BT-6) (C-15).
- The Campbell model uses rigid bearings and frame, so real frequencies will be somewhat lower. A combined rotor + frame model and a tap test are planned.

### 6.5 Net rod-force load on the main bearings (new, being checked)
The four rods carry a steady resultant to the stationary eccentric pin: **33 N nominal, 60 N design** (CG 5 mm aft). The equal and opposite force acts on the rotor at the crank level, about 305–325 mm below the main bearings. The cage model did not include it, because the four spar-foot loads cancel within the rotor [CALC, C-3]:
- At the v18 bearing spacing (20 mm), the design load gives **≈ 1.15 kN per bearing**: L10 33 h and s0 0.96. **This fails.**
- It also gives ≈ 139 MPa rotating bending in the 15 × 13 shaft at the lower bearing (82 MPa nominal).
- **Fix adopted for v19:** bearing centres ≥ 40 mm apart (45 mm cartridge). Design-case L10 244 h, s0 1.87; nominal L10 ≈ 1 060 h.

[[PENDING: FEA_report_v19_netload.md — rotor model with the 33/60 N resultant at z ≈ −21 mm and 40 mm bearing spacing: bearing reactions ___ N, shaft max stress ___ MPa (allowable 300 MPa), hub shift relative to the eccentric ___ mm and resulting pitch error ___°, change in the first cage modes ___ Hz]]

### 6.6 Limits
Ply, foam and bushing data are typical values; joint stiffness is bracketed, not measured; the aerodynamic load distribution is uniform; the Campbell analysis uses rigid supports. Coupon tests (BT-3) and the run-up/tap tests (BT-5, BT-6) close these.


## 7. Motor, actuator, bearing and controller selection (item 5)

### 7.1 Duty cycle
| Point | Rotor rpm | Shaft power | Rotor torque |
|---|---|---|---|
| A. Rated, e = 14 (continuous, 3–5 min runs) | 2290 | 223 W [CFD] | 0.93 N·m |
| B. e = 15 slot at the same rpm (≤ 60 s) | 2290 | 306 W [CALC] | 1.27 N·m |
| C. e = 15, 12 N | 2141 | 251 W [CFD] | 1.12 N·m |

Battery assumption: 6S at 3.5 V/cell under load (21.0 V, worst case late in the pack); belt efficiency 0.95 [HYP].

### 7.2 Selected parts

| Item | Part | Key numbers | Mass |
|---|---|---|---|
| Motor | T-Motor Velox V2812 KV925, 6S | 10 305 rpm, 0.218 N·m, ≈ 22 A phase at A; 62 % throttle; maker test point 300 W / 9 962 rpm matches A | 78.6 g |
| Belt | Gates 2MGT (GT3) 9 mm, 72T / 16T (4.5 : 1), 244 mm (122T) | SF 1.95 at A, 1.43 at B; a 6 mm belt fails at B | ≈ 3 g |
| ESC | Holybro Tekko32 F4 45A (AM32) | 2.0 × the current at A; bidirectional DShot rpm telemetry | 5.8 g + 2 g capacitor |
| Vectoring actuator | Dynamixel XL330-M288-T, multi-turn, m 0.8 spur 68T/15T (4.53 : 1) | ≈ 20 kg·cm at the turntable; 360°; 136 °/s | 18.0 g |
| Main bearings | 2 × 6802-2RS (SKF 61802-2RS1 / NTN 6802LLU), centres ≥ 40 mm | design L10 244 h, s0 1.87 | 7.4 g each |
| Turntable bearing | NSK 6800DD / SKF 61800-2RS1, wave-washer preload | static duty, s0 ≈ 3.5 | 5 g |
| Rod eyes | 4 × MR85ZZ (eccentric end), 4 × 693ZZ (crank end) | L10 ≥ 650 h at 68 N | 4.7 g |
| Blade pivots | iglidur J 8 mm, greased | p·v 0.49 vs ≈ 0.68 greased | — |
| Controller | Raspberry Pi Pico 2 + hall index on the turntable | DShot600, Dynamixel TTL, homing | off-module (3 g) |

### 7.3 Why these parts
- **Motor.** The v18 placeholder (MN4006 KV380 at 3.75 : 1) needs 24.7 V to reach 8 588 motor rpm and cannot run the rated point on 6S. Of six candidates, the V2812 is the lightest feasible one, is stocked in India (≈ Rs 4,600) and its maker's test point coincides with our rated torque. The MN4010 is electrically better but +44 g drops T/W to 2.42. Back-up: iFlight XING2 3110 KV900. **Residual risk:** the motor has no propeller airflow; copper loss ≈ 29 W at A. A 5-minute thermal bench test is planned before the motor is frozen.
- **Power band check.** At the top of the LOM-1 power band (≈ 364 W shaft) the phase current rises to ≈ 36 A. That is within the ESC's 45 A but close to the motor's 10-second peak (41 A). Continuous running at the top of the band is not possible, so the production CFD power figure decides whether the motor holds (C-11). [[PENDING: production CFD shaft power at 12 N]]
- **Vectoring actuator.** The HS-5085MG placeholder makes only 3.6–4.3 kg·cm [M] and, through the 4.5 : 1 gear, covers only ±13°. The XL330 in multi-turn mode removes the travel limit and gives a large torque margin on any of the three demand estimates in the source reports (1.4–2.8 kg·cm from the link-load model, 6–12 from the earlier bound, 8.9–18 scaled) (C-4).
- **Bearings.** See §6.5: the rod resultant, not the thrust, sizes the main bearings. A 61902 pair would also work but costs 16 g and drops T/W to 2.50.
- **Rod eyes.** At the eccentric end each eye turns a full revolution per rotor revolution on the stationary pin. Plain-bearing p·v is 2–5 × the dry polymer limit, so miniature ball bearings are used (C-13).


## 8. Manufacturability and assembly plan (item 8)

### 8.1 Make/buy split
| Class | Unique parts | Pieces | Who |
|---|---|---|---|
| Composite made in house (blades, sandwich panels) | 4 | 8 | team; vacuum bag in the college lab; CNC routing outsourced |
| CFRP tube and strip, bought and cut | 4 | 12 | team; rods CNC-routed |
| Machined metal | 7 (incl. turntable insert) | 13 | outsourced CNC (Karkhana.io or local VMC/lathe shop); pins on the college lathe |
| PA-CF FDM prints | 3 | 3 | in-house printer or print service |
| Bought as supplied | bearings, bushings, dowel, motor, servo, ESC, pulley, belt, fasteners | — | catalogue |

Both spiders share one CNC programme; both side plates share one panel; all four blades, spars, cranks and rods are identical. This keeps the number of unique made parts low.

### 8.2 Key processes
- **Blades:** hot-wire-cut foam core; two plies of 3K twill per mould half (outer 0/90, inner ±45); closed two-part mould with spar-locating bushes at 25 % chord; vacuum bag at −0.8 bar; post-cure 60 °C × 4 h. Each blade is weighed to 0.01 g, matched within ±0.02 g, and ballasted at the leading edge until its CG is at 25 % chord ±0.3 mm.
- **Sandwich panels:** bought 0.5 mm CFRP skins bonded to PMI core under vacuum (−0.6 bar, to avoid crushing the core); CNC routed with the bores reamed to H7; edges sealed; inserts potted.
- **Machined parts:** both 6802 seats turned in one set-up (coaxiality ≤ 0.01 mm); crank centre distance 25.00 ± 0.02 mm; eccentric-pin bore at e = 14.00 ± 0.02 mm in the Al insert.
- **Prints:** PA-CF dried 8 h at 80 °C, printed flat at 100 % infill, annealed 2 h at 80 °C, bores re-measured.

### 8.3 Critical tolerances
| Feature | Tolerance | Why |
|---|---|---|
| Rod centre distance 115.08 mm | ±0.05 mm (jig) | 2.7° bias per mm (Chapter 5) |
| Pivot circle R 110 mm; upper and lower spiders coaxial | ±0.05 mm | pitch error and unbalance |
| 6802 seats Ø24 H7; shaft journals 15 −0.005/−0.025 | Loctite 638/641 | CFRP cannot be ground to k5 |
| Spar parallel to rotor axis | 0.05 mm over 250 mm | cage jig |
| Shaft run-out at the lower hub | ≤ 0.1 mm TIR | balance and pitch |
| Gear backlash | 0.05–0.10 mm | 153 Hz torque ripple |

### 8.4 Assembly sequence
Sub-assemblies **SA1** blades → **SA2** rotor cage (bonded in a jig: spiders 258.0 mm apart, dummy spars on R 110) → **SA3** pitch linkage (cranks set with an angle gauge) → **SA4** upper plate group (cartridge, bearings, motor) → **SA5** lower plate group (spigot, turntable, eccentric pin, servo) → **SA6** standoffs. Final assembly is top-down: the rotor hangs from the upper bearings as it does in flight. The rod eyes are dropped over the eccentric pin in order, the standoffs bolted, and the belt tensioned.

**Pitch check (I-7):** turning the rotor by hand in 15° steps, blade 1 must read +45.70° / −27.13° ± 0.5°, repeated at eccentric 90/180/270°. Errors are corrected by re-setting the crank angle, never by bending rods.

### 8.5 Balancing and inspection
- **Balance target:** ISO 21940-11 G6.3 minimum, G2.5 desired, at 2290 rpm. For the 199 g rotor this is 0.024 g (G6.3) or 0.009 g (G2.5) at R 110 mm per spider [CALC]. Component matching, then static balance on knife-edges, then two-plane influence-coefficient balancing in the module.
- **Inspection I-1…I-9:** incoming checks, weighing of every part, blade mass/CG/twist, CNC bores, bonded lengths, run-out and axial play, pitch schedule, first spin with a 2750 rpm proof (60 s), and a per-session check. Details in `docs/research/manufacturing_assembly_plan.md` §7.
- **Labour:** ≈ 44 h for the first module, ≈ 25 h for later ones with the jigs in place (not in the cash cost).

### 8.6 Design-for-manufacture changes for v19
Turntable Al insert; three-lug flange on the bearing cartridge; m 0.8 printed turntable gear (C-14); rod-eye bearings in place of eyelets; catalogue-size igus bushing; motor pulley and bearings modelled at real mass.


## 9. Bill of materials and cost estimate (item 9)

The BOM (`docs/research/BOM_v18.csv`, revision 2, 43 item rows) covers every CAD part, the two rod-eye bearing sets, the purchased items, consumables and tooling. Each row gives quantity, material, process, CAD v18 mass, v19 projected mass, make/buy, an Indian supplier, and prototype and 5-off prices with a source URL or a stated basis. The drive and actuation rows follow the selection in Chapter 7.

| Block | Prototype (first module), Rs | Small batch, per module (5 modules), Rs |
|---|---|---|
| Parts (CAD solids + rod-eye bearings) | 40,829 | 23,262 |
| Purchased (ESC, wiring, belt, fasteners, hall index) | 4,500 | 3,840 |
| Consumables (resin, adhesives, retainers, bagging, putty, grease) | 7,900 | 1,700 |
| Tooling / NRE (mould, jigs, balance rig, hot-wire cutter) | 8,000 | 3,800 (NRE / 5) |
| **Total cash** | **61,229** | **32,602** (≈ 1,63,010 for 5) |
| Notional labour at Rs 300/h (not in the total) | 13,200 | 7,500 |

The drive and actuation parts cost ≈ Rs 14,200 per prototype module: V2812 4,604; XL330 ≈ 3,500 (landed, [HYP]); Tekko32 + capacitor 2,200; belt 900; brass pinion 400; bearings (2 × 61802, 61800, 4 × MR85, 4 × 693) ≈ 2,400; pulley and hall sensor 200. Spares (the rest of the ESC 4-pack, Rs 6,393; a second motor, Rs 4,604) are outside the module cost. Revision 1 of the BOM, with placeholder motor, servo and ESC, was Rs 63,800 / 34,730.

**Cost realism.** Most prices are [HYP] estimates within the ranges of the mechanical research (Rs 35,000–60,000 for a first module before the battery). Spend to date (Rs 44,151) is software and storage only; no module hardware has been bought, so no BOM price is backed by an invoice yet. The largest unquoted blocks are the CNC parts, the sandwich panels and the roll-wrapped tubes; quotes for these are requested first. Long-lead items to order now: XL330 (import, 2–3 weeks plus customs), V2812 (thin Indian stock), Gates 9 mm belt (import), 61802 bearings (NTN ≈ 3-week backorder, so the SKF pack).


## 10. CAD model of the complete module (item 1)

### 10.1 Model
- **Tool:** AutoCAD Mechanical 2027, fully parametric AutoLISP generator (`cyclorotor_v18.lsp`, commands `CY18`, `CY18ANGLE`, `CY18VECTOR`, `CY18MASS`, `CY18CSV`).
- **Content:** 51 solids: 4 blades, 4 spars, 8 bushings, 2 sandwich spiders, 2 hubs, shaft, pulley, 4 cranks, 4 crank pins, 4 rods, eccentric pin, turntable gear and bearing, spigot, servo, pinion and shaft, 2 side plates, 3 standoffs, cartridge, 2 main bearings, motor and pulley.
- **Exports:** DWG, STEP AP214 (961 kB), SAT, mass-breakdown CSV (`cad/cyclorotor_v18.*`). The STEP file feeds the FEA solids directly.

![CAD v18 front view](../research/figures/cad/v18_front.png)

![CAD v18 top view](../research/figures/cad/v18_top.png)

### 10.2 Verification (fresh AutoCAD session on the final file)
| Check | Result |
|---|---|
| Parameter audit: every one of the 72 parameters the source reads is assigned | none nil |
| Material table audit: every material used has a density and a colour | none missing |
| Build | 51 solids |
| Pitch range at e = 14 | +45.70° / −27.13° (matches the kinematic model exactly) |
| Collision sweep, 15° steps of rotor angle at eccentric 0°, 90°, 180°, 270° | **0 collisions** |
| Mass | 460.9 g (geometric 423.9 + purchased 37.0); rotating 197.9 g |
| Bounding box | 331.8 × 307.0 × 411.0 mm |

### 10.3 Integration and packaging
- **Mounting interface:** three bolts at each side plate; the module must be held at both plates.
- **Rotor sweep:** the blade sweep reaches r ≈ 152 mm at 45° pitch. No wiring crosses it; the ESC sits on a standoff.
- **Vehicle use:** a quad-cyclocopter layout built from four modules (`docs/research/cyclocopter_showcase_report.md`) shows the packaging and control concept. It is a presentation piece only and still uses v17 modules.

### 10.4 v19
[[PENDING: cad_v19_report.md — v19 changes applied (72T/16T pulleys, 11 mm pulley width, motor distance 75.9 mm, V2812 envelope, 45 mm cartridge with bearings ≥ 40 mm apart, catalogue bearing masses, XL330 envelope, m 0.8 gear 68T/15T, eye radius 6 mm, purchased-mass table), solid count ___, collision sweep ___, mass ___ g, T/W at 12 N ___, bounding box ___, updated figures]]


## 11. Risk assessment and mitigation plan (item 10)

The register (`docs/research/risk_register.md`, version 1.1) holds 38 risks. Each has a cause, an effect, a likelihood × severity score before and after mitigation, an owner role, and a link to the build-and-test item that verifies it. Version 1.1 is reconciled with the drive selection, the kinematics results and BOM revision 2.

![Risk matrix before mitigation and residual](../research/figures/risk/risk_matrix.png)

| Band | Before mitigation | Residual |
|---|---|---|
| Critical (16–25) | 9 | 0 |
| High (10–15) | 15 | 1 (R1) |
| Medium (5–9) | 13 | 13 |
| Low (1–4) | 1 | 24 |

**Top residual risks**

| ID | Risk | Mitigation | Before → residual | Verified by |
|---|---|---|---|---|
| R1 | Mass growth past 489.5 g (the as-built estimate is at the limit, §3.4) | Ledger, weigh-as-you-go, first blade weighed early, mass actions §4.4, or a 12.5 N rating | 20 → **12** | BT-2, BT-5 |
| R4 | Absolute aerodynamic prediction off by > 15 % | Two methods; bands, not single values; wall-resolved CFD running; speed and e = 15 margins | 16 → 9 | BT-7 |
| R35 | Main-bearing overload by the rod-force resultant (§6.5) | Bearing centres ≥ 40 mm in v19; balanced blade CG (R36); net-load FEA | 25 → 8 | FEA v19, BT-6, BT-9 |
| R11 | 12 N not reached at the rated speed | Rated speed 2290 rpm; 4P fix in v18; speed to 2400 rpm; e = 15 slot | 25 → 8 | BT-7 |
| R2 | Drive: motor heating without propeller airflow (the selection closed the speed problem) | V2812 + 4.5 : 1 + Tekko32; motor thermal bench BT-11 before any spin | 16 → 6 | BT-11, BT-9 |
| R12 | Rotor burst (9.1 J per blade at 2290 rpm, 13.1 J at 2750) | Polycarbonate + steel-mesh guard proven at ≥ 26 J; exclusion zone; mechanical retention | 10 → 5 | BT-4, BT-6 |
| R38 | Thrust-direction offset φ₀ unknown (+0.5° CFD vs +21.8° LOM-1) | Measure φ₀(rpm) at ε = 0 and store it as a trim | 12 → 2 | BT-7, BT-8 |
| R16 | Pivot-bushing wear (dry p·v 0.49 at 2290 rpm) | Greased iglidur J; wear rig 5 h | 12 → 4 | BT-3, BT-9 |

## 12. Build and test plan for the next phase (item 11)

### 12.1 Acceptance criteria
| # | Requirement | Prediction | Acceptance | Test |
|---|---|---|---|---|
| A1 | Thrust ≥ 10 N | 12 N at ≈ 2290 rpm | Hard: ≥ 10 N at ≤ 2400 rpm, U(k=2) ≤ 2 %. Target: 12 N | BT-7 |
| A2 | T/W > 2.5 | 2.57 at 12 N (476.7 g) | Hard: T_meas / (m_meas g) > 2.5 at the same point; mass goal ≤ 480 g | BT-5, BT-7 |
| A3 | Vectoring | φ_T = ε + φ₀ | slope 1.00 ± 0.05 over 360°; residual ≤ 5°; \|T\| variation ≤ 10 %; phase hold ±2° | BT-8 |
| A4 | Aero model validation | CFD-3D band; 223 W | \|T_meas − T_CFD3D\| ≤ 15 %; shaft power at 12 N ≤ 280 W | BT-7, BT-10 |
| A5 | Pitch schedule | +45.70 / −27.13° | within ±1° every 30° | BT-5 |
| A6 | Structural dynamics | FEA modes | tap-test modes ±10 % of FEA; no resonance peak in 2000–2400 rpm; balance ≤ G6.3 | BT-5, BT-6 |
| A7 | Structural integrity | spar 83 MPa etc. | 2750 rpm for 60 s with no damage | BT-6 |
| A8 | Endurance and motor thermal | V2812 ≈ 22 A, 0.218 N·m at rated; 30 A at the slot | BT-11 bench first; then 6 × 5 min at rated + 20 start–stop cycles; thrust drift ≤ 3 %; motor and ESC ≤ 80 °C | BT-11, BT-9 |

### 12.2 Test rig
![Test rig schematic: two-axis flexure stage, load cells, torque cradle and instrumentation](../research/figures/testplan/test_rig_schematic.png)

A cyclorotor's thrust is a 2D vector normal to the rotor axis, so the rig measures two force components (10 kg and 5 kg beam cells via rod-end links) on a two-axis flexure stage tuned to 8–11 Hz, well below 1P (38 Hz). A cradle with a third cell measures the air-reaction torque. A rotor hall sensor and the ESC's rpm telemetry check belt slip against 4.5 : 1; an encoder on the turntable measures the vectoring phase and backlash. A watchdog trips on over-speed, hall loss, vibration or load limits, in addition to a hard-wired E-stop. The planned uncertainty is U(T) ≈ 1.2 %, U(φ) ≈ 0.3° (k = 2).

### 12.3 Phases and schedule
![Build-and-test schedule: 17 weeks from the start of prototype support (T0), 7 gates](../research/figures/testplan/build_test_gantt.png)

| Phase (weeks from T0) | Test | Content | Gate |
|---|---|---|---|
| P0 (−2 → 0) | BT-1 | Freeze v19 drawings; order long-lead parts | orders placed |
| P1 (0 → 4) | BT-2 | Goods-in: weigh every part, datasheets | mass ≤ 480 g projected |
| P2 (0 → 5) | BT-4 | Rig and safety cell; calibration; guard proof ≥ 26 J; trip tests | TR |
| P3 (2 → 4) | BT-11 | Motor thermal bench in still air: 5 min at rated, 60 s at 30 A, Ri measured | motor ≤ 80 °C |
| P3 (2 → 6) | BT-3 | Coupons (bonds, inserts, sandwich, spar pull ≥ 714 N, pin fatigue), greased-bushing wear rig, servo bench and turntable torque | — |
| P4 (3 → 7) | BT-5a | Blades (6) and panels | blade set matched |
| P5 (5 → 8) | BT-5b | Assembly (bearing centres ≥ 40 mm); pitch, mass, balance, tap test | B |
| P6 (8 → 10) | BT-6 | Spin tests in steps to 2400 rpm; overspeed 2750 rpm for 60 s | S |
| P7 (10 → 12) | BT-7 | Thrust stand: rpm sweep 1800–2400, e = 14 and 15, φ₀(rpm) | A |
| P8 (12 → 13.5) | BT-8 | Vectoring: 360° in 15° steps, 90°/180° steps, phase hold | — |
| P9 (13.5 → 15) | BT-9 | Endurance and thermal | E |
| P10 (14 → 17) | BT-10 | Repeats, wall-effect check, CFD/LOM comparison, v20 update | F |

T0 is assumed as 4 Jan 2027 [PLAN]; the schedule moves with it. Each gate is a go/no-go review by the test lead, structures lead and safety officer.

### 12.4 Safety
Blade + spar ≈ 26 g at R 110 mm stores 9.1 J at 2290 rpm and 13.1 J at 2750 rpm; centrifugal load per blade is 165 N and 238 N [CALC]. Controls: polycarbonate guard with a steel-mesh liner proven by a witness-panel test; nobody within ±45° of the rotor plane while armed; remote operation; hard-wired E-stop on a contactor; staged speed envelope with no dwell in the crossing bands; signed pre-run checklist; LiPo handling rules; review with the IITB lab safety officer before the first powered run.

### 12.5 Budget
≈ **Rs 2.2 lakh** (Rs 2,22,500): rig Rs 50,000; guard upgrade, instrumentation, coupons, motor thermal bench and a ≥ 35 A power supply Rs 37,500; **first module Rs 61,229 (BOM total)**; spares (second rotor set, servo, pins, bearings, belt) Rs 20,000; batteries Rs 15,000; consumables, shipping and duty Rs 10,000; contingency 20 % on the non-rig lines. Prices are mostly [HYP]; labour is not included.


## 13. Conclusions and actions to submission

1. **10 N is feasible with margin.** Two independent methods put 12 N at ≈ 2290 rpm. 10 N is reached at or below the rated speed for every 3D correction in the band.
2. **T/W > 2.5 is met at 12 N with the selected parts (2.57), but the margin is small.** The as-built estimate (491 g) is 1.7 g over the limit (2.49). Mass actions worth ≈ 10 g are identified, and a 12.5 N rating gives 2.59 at the as-built mass. The first blade's weight decides which is needed.
3. **Vectoring is shown exactly**, not only by simulation: the thrust direction follows the turntable 1 : 1 with constant magnitude. A multi-turn servo gives 360° with a torque margin of about seven.
4. **The structure is stiffness-driven.** FEA forced five design changes, all now in the CAD. The remaining structural item is the rod-resultant load on the main bearings, fixed by spacing in v19 and under FEA check.

**Actions before 2 Dec 2026**

| # | Action | Owner (role) | Feeds |
|---|---|---|---|
| 1 | Insert the wall-resolved CFD results (thrust, power, φ₀, GCI) | AE | Ch. 2, 4, 7 |
| 2 | Insert the net-load FEA (bearing loads, shaft stress, hub shift) | ST | Ch. 6 |
| 3 | Insert CAD v19 (mass, checks, figures) | ME | Ch. 3, 4, 10 |
| 4 | Replace the BOM v19-projected column with the CAD v19 mass CSV; get CNC, panel and tube quotes | MF | Ch. 3, 9 |
| 5 | Resolve the open items in `consistency_issues.md` | all | all |
| 6 | Make and weigh the first blade; decide the mass actions (§4.4) or the 12.5 N rating | PM / MF | Ch. 3, 4 |
| 7 | Ask the organisers the boundary questions (Appendix E) | PM | Ch. 1, 4 |
| 8 | Fill in team details; final proofreading; page limit check | PM | all |

<div class="pagebreak"></div>

## References

Literature (numbered; keys refer to `docs/research/paper_library.bib`):

1. IIT Bombay / PUSHPAK. *CycloProp: Advanced UAV Propulsion Challenge (PUSHPAK Grand Challenge 2026)*. Official page https://www.aero.iitb.ac.in/pushpak (Grand Challenge route), read 2026-11-07; third-party listing https://www.startupgrantsindia.com/competitions/cycloprop-advanced-uav-propulsion-challenge-techfest-iit-bombay. [PAPER_0416]
2. Benedict, M. *Fundamental Understanding of the Cycloidal-Rotor Concept for Micro Air Vehicle Applications*. PhD thesis, University of Maryland, 2010. https://drum.lib.umd.edu/handle/1903/11257 [PAPER_0101]
3. Li, H. Z., Hu, Y., Zhang, L., Sun, H. B. et al. *Hovering efficiency optimization of the cycloidal propeller with end plates*. arXiv:2512.24258, 2025. doi:10.48550/arXiv.2512.24258 [PAPER_0206]
4. Dekterev, Ar. A., Dekterev, A. A., Dekterev, D. A., Goryunov, Y. N. *Investigation of the effects of end faces design on parameters of cycloidal rotor*. Journal of Physics: Conference Series 1105, 012029, 2018. doi:10.1088/1742-6596/1105/1/012029 [PAPER_0208]
5. Irwin, B., Toal, D., Krishna, S. *A Low-Fidelity Method for Aerofoil Shape Optimisation for Curvilinear Blade Kinematics*. arXiv:2608.20951, 2026. doi:10.48550/arXiv.2608.20951 [PAPER_0309]
6. Irwin, B., Toal, D. J. J., Krishna, S. *The Role of Dynamic Stall in Aerofoil Shape Optimisation for Curvilinear Blade Kinematics*. arXiv:2603.08277, 2026. doi:10.48550/arXiv.2603.08277 [PAPER_0308]
7. Benedict, M., Runco, C. C., Coleman, D. A. *Cycloidal rotor micro-air vehicle*. US Patent 11,591,084 B2, 2023. https://patents.google.com/patent/US11591084 [PAPER_0405]
8. Wheatley, J. B., Windler, R. *Wind-Tunnel Tests of a Cyclogiro Rotor*. NACA Technical Note 528, 1935. https://ntrs.nasa.gov/citations/19930081270 [PAPER_0202]
9. Parsons, E. S. *Investigation and Characterization of a Cycloidal Rotor for Application to a Micro-Air Vehicle*. Master's thesis, University of Maryland, College Park, 2005. http://hdl.handle.net/1903/3068 [PAPER_0401]
10. Benedict, M., Jarugumilli, T., Chopra, I. *Effect of Rotor Geometry and Blade Kinematics on Cycloidal Rotor Hover Performance*. Journal of Aircraft, 2013. doi:10.2514/1.C031461 [PAPER_0102]
11. Kellen, A., Benedict, M. *Effect of Rotor Geometry on UAV-Scale Cycloidal Rotor Hover Performance*. Proc. VFS 74th Annual Forum, 2018. doi:10.4050/F-0074-2018-12682 [PAPER_0108]
12. Halder, A., Benedict, M. *Role of Blade Flexibility on Cycloidal Rotor Hover Performance*. Journal of Aircraft, 2018. doi:10.2514/1.C034712 [PAPER_0107]
13. Migliore, P. G., Wolfe, W. P. *The Effects of Flow Curvature on the Aerodynamics of Darrieus Wind Turbines*. West Virginia University / US DOE report ORO-5135-7717, 1980. doi:10.2172/5049529 [PAPER_0314]
14. Kasper, K. *Using URANS CFD to optimize the pitching motion and path of the cycloidal rotor blades*. Master's thesis, University of Stuttgart, 2022. http://hdl.handle.net/11682/12825 [PAPER_0321]
15. Benedict, M., Mullins, J., Hrishikeshavan, V., Chopra, I. *Development of a Quad Cycloidal-Rotor Unmanned Aerial Vehicle*. Journal of the American Helicopter Society, 2016. doi:10.4050/JAHS.61.022005 [PAPER_0114]
16. Hu, Y., Tang, J., Song, B. *Aerodynamics Analysis of Cycloidal Rotor*. 28th ICAS Congress, paper 015, 2012. https://icas.org/ICAS_ARCHIVE/ICAS2012/PAPERS/015.PDF [PAPER_0205]
17. Hu, Y., Fu, X., Zhang, H. et al. *Effects of blade aspect ratio and taper ratio on hovering performance of cycloidal rotor with large blade pitching amplitude*. Chinese Journal of Aeronautics, 32, pp. 1121–1135, 2019. doi:10.1016/j.cja.2019.01.015 [PAPER_0311]
18. Xisto, C. M., Leger, J. A., Pascoa, J. C., Gagnon, L. et al. *Parametric Analysis of a Large-Scale Cycloidal Rotor in Hovering Conditions*. Journal of Aerospace Engineering 30(1), 2017. doi:10.1061/(ASCE)AS.1943-5525.0000658 [PAPER_0209]
19. Gagnon, L., Quaranta, G., Schwaiger, M. *Open-Source 3D CFD of a Quadrotor Cyclogyro Aircraft*. In: OpenFOAM, Springer, pp. 373–388, 2019. doi:10.1007/978-3-319-60846-4_27 [PAPER_0313]
20. Hwang, I. S., Hwang, C. S., Kim, S. J. *Structural Design of Cyclocopter Blade System*. 46th AIAA SDM Conference, 2005. doi:10.2514/6.2005-2020 [PAPER_0412]

Standards and datasheets (not in the .bib): ISO 281 (bearing life); ISO 286-1 (fits); ISO 21940-11 (balance grades); Gates *Light Power & Precision Drive Manual* (2MGT ratings); igus iglidur J material data; SKF/NSK bearing catalogues; T-Motor V2812, Holybro Tekko32 and ROBOTIS XL330 product pages (URLs in `docs/research/component_selection.md`).

[[PENDING: cite [10]–[12], [14]–[20] in the chapters where their evidence is used, or drop them, before submission]]

<div class="pagebreak"></div>

## Appendix A. Design parameters

| Group | Parameter | Value |
|---|---|---|
| Rotor | blades / radius / chord / span | 4 / 110 mm / 70 mm / 250 mm |
| | aerofoil, pivot | NACA 0015, 25 % chord |
| | rotation | clockwise seen from the drive end |
| Linkage | crank / rod / eccentricity | 25 / 115.08 / 14 mm (slot 12–16) |
| | pitch range, mean, 1st harmonic | +45.70 / −27.13°, +6.13°, 35.53° |
| Operating | rated speed, thrust, tip speed | ≈ 2290 rpm, 12 N, 26.4 m/s |
| | 1P / 4P at rated | 38.2 Hz / 152.7 Hz |
| | shaft power, torque | ≈ 223 W, 0.93 N·m |
| Drive | motor, ratio, belt | V2812 KV925 6S, 4.5 : 1, Gates 2MGT 9 mm 122T |
| Vectoring | actuator, gear | XL330-M288-T multi-turn, m 0.8 68T/15T |
| Structure | spar / shaft / standoff | CFRP 8 × 6 / 15 × 13 / 6 × 4 |
| | spiders / side plates | sandwich 0.5/6/0.5 / 0.5/5/0.5 |
| Mass | v18 CAD / v19 projected / as-built estimate | 460.9 / 476.7 / 491.2 g |

## Appendix B. Mass ledger, CAD v18 (g)

| Part | Qty | Material | Total | Rot. |
|---|---|---|---|---|
| Motor (MN4006 placeholder; V2812 78.6 g in v19) | 1 | — | 68.00 | N |
| Blades | 4 | foam + 2-ply CFRP | 65.20 | Y |
| Spars | 4 | CFRP 8 × 6 | 39.13 | Y |
| Upper side plate | 1 | sandwich 0.5/5/0.5 | 25.14 | N |
| Standoffs | 3 | CFRP 6 × 4 | 25.05 | N |
| Servo (HS-5085MG placeholder; XL330 18 g in v19) | 1 | — | 21.90 | N |
| Main shaft | 1 | CFRP 15 × 13 | 21.75 | Y |
| Main bearings 6802 (solid model; 7.4 g each catalogue) | 2 | steel | 21.64 | N |
| Lower side plate | 1 | sandwich | 21.03 | N |
| Fasteners and adhesive (itemised in the ledger) | — | — | 15.00 | N |
| Bearing cartridge | 1 | Al 6061 | 14.05 | N |
| Rods | 4 | CFRP 6 × 3 | 13.28 | Y |
| Cranks | 4 | Al 7075 | 12.45 | Y |
| Turntable gear | 1 | PA-CF | 10.57 | N |
| ESC (placeholder; Tekko32 + capacitor 7.8 g in v19) | 1 | — | 10.00 | N |
| Wiring | 1 | — | 10.00 | N |
| Lower + upper spider | 2 | sandwich 0.5/6/0.5 | 19.58 | Y |
| Turntable bearing 6800 | 1 | steel | 8.05 | N |
| Lower + upper hub | 2 | Al 6061 | 12.74 | Y |
| Pivot bushings | 8 | iglidur J | 5.04 | Y |
| Eccentric pin Ø5 | 1 | hardened steel | 4.62 | N |
| Shaft pulley 60T | 1 | PA-CF | 4.41 | Y |
| Crank pins | 4 | steel | 4.33 | Y |
| Turntable spigot | 1 | Al 6061 | 3.18 | N |
| Belt | 1 | — | 2.00 | N |
| Motor pulley 16T | 1 | Al | 1.54 | N |
| Servo output shaft, pinion | 2 | steel, PA-CF | 1.15 | N |
| **Total** | | | **460.83** (CAD 460.9) | **197.9** |

## Appendix C. Reproducibility

| Evidence | Command or file |
|---|---|
| Kinematics, LOM-1, vectoring, link loads (36 tests) | `python -m pytest tools/tests`; `python tools/cyclo/plot_kinematics.py` |
| CFD case generation and post-processing | `python tools/cfd/make_cyclo2d.py <case> --rpm 2284 [--ogrid]`; `python tools/cfd/post_forces.py --revs_avg 2` |
| FEA models | `python tools/fea/<model>.py`; `wsl -e bash tools/fea/ccx.sh <runs> <job>`; `python tools/fea/parse_dat.py` |
| CAD build and checks | AutoCAD Mechanical 2027: `APPLOAD cyclorotor_v18.lsp`, `CY18`; `(c18:param-check)`, `(c18:table-check)`, `(c18:check 5.0)`, `(c18:mass)` |
| Report figures r1–r3 | `python docs/report/figures/make_report_figs.py` |
| Raw data | `cfd/results/`, `tools/fea/runs/`, `cad/cyclorotor_v18_mass_breakdown.csv`, `docs/research/figures/kinematics/results.json` |

## Appendix D. Pending inputs (to be filled before submission)

| Placeholder | Source file expected | Chapter |
|---|---|---|
| Wall-resolved CFD thrust, power, FM, φ₀, 3D band, GCI, time-step study | `docs/research/CFD_results_v18.md`, `handover/cfd-production.md` | Exec. summary, 2, 4, 7 |
| Net-load FEA: bearing reactions, shaft stress, hub shift, cage modes with 40 mm spacing | `docs/research/FEA_report_v19_netload.md` | 6 |
| CAD v19: mass, collisions, bounding box, figures | `docs/research/cad_v19_report.md` | Exec. summary, 1, 3, 4, 10 |
| BOM v19 mass column from the CAD v19 mass CSV | `docs/research/BOM_v18.csv` | 3, 9 |
| Team details, title page | team | title page |

## Appendix E. Assumptions and questions for the organisers
1. Does the module mass include the ESC (we include it), the controller (we exclude it) and the battery (we exclude it)?
2. Is "10 N" static hover thrust at sea level? (assumed)
3. Is there a rotor envelope, voltage or power limit? (none assumed; we use 6S)
4. Is a specific CAE software, report format or page limit required?
5. Is T/W "greater than 2.5" a strict inequality? (assumed strict)

## Appendix F. Evidence index
| Chapter | Primary source report (all in `docs/research/`) |
|---|---|
| 2 | `CFD_results_v16.md`, `CFD_methodology.md`, `aerodynamic_findings.md`, `kinematics_vectoring_report.md` §4 |
| 3, 4 | `mass_ledger_v18.md`, `component_selection.md` §7, `cad_v18_report.md` |
| 5 | `kinematics_vectoring_report.md` |
| 6 | `FEA_report_v16.md` Parts 1–3, `component_selection.md` §5.1 |
| 7 | `component_selection.md` |
| 8, 9 | `manufacturing_assembly_plan.md`, `BOM_v18.csv` |
| 10 | `cad_v18_report.md` (history in `cad_v15/16/17_report.md`) |
| 11, 12 | `risk_register.md`, `build_test_plan.md`, `experimental_testing_plan.md` |
