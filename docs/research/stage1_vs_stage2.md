# Stage 1 Baseline and Design Evolution (Stage 2 report, Section 2)

Date: 2026-11-12.
- **Stage 1 source:** `Grand Challenge CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.docx` (CycloDrone-M1, submitted 27 Sep 2026).
- **Re-evaluation code:** `tools/cyclo/stage1_eval.py`, using the converged LOM-1 of `tools/cyclo/aero.py` and the kinematics and loads of `tools/cyclo/vectoring.py`. Run `python tools/cyclo/stage1_eval.py` (about 1 min, one core).
- **Numbers:** `figures/evolution/evolution_numbers.json`.
- **Figures** (`docs/research/figures/evolution/`):
  - e1: parameter comparison;
  - e2: Stage 1 claim vs re-evaluation vs Stage 2;
  - e3: design-evolution timeline.

Tags: [S1] value from the Stage 1 report; [CALC] our computation; [LOM-1] converged low-order model, 2D-equivalent (e_span 1), two calibrations (optimistic / conservative); [CFD] 2D URANS; [FEA]; [FT xxxx] full-text paper; [HYP] assumption.

## 0. Summary
| | Stage 1 claim [S1] | Stage 1 design re-evaluated [LOM-1, CALC] | Stage 2 (v19) |
|---|---|---|---|
| Thrust | 11.4 N at 4000 rpm | **5.6–5.8 N** at 4000 rpm (2D). 3D with k_T 0.80–0.99: 4.4–5.8 N. **Fails the 10 N requirement** | 12 N at ≈ 2290 rpm (CFD-scaled band 11.8–12.3 N; LOM-1 12.5–13.6 N 2D) |
| Shaft power | 158.8 W | 112–183 W | 223 W (band 202–364 W) |
| Module mass | 239 g (estimate) | not re-verified; several items demonstrably light (§3.4) | 476.7 g (CAD-volume based, v19 projection; as-built estimate 491 g) |
| T/W | 4.87 | **≤ 2.4–2.5** even with the claimed 239 g | **2.57** (band 2.49–2.57) |
| Blade spar at 4000 rpm | 14.9 MPa, axial tension only | **≈ 1.4 GPa in bending**; deflection of order 60 mm (linear estimate). Not buildable as drawn | 8 × 6 CFRP tube, **83 MPa at 2284 rpm** (FEA Part 3, sandwich spiders, 6 mm core; Tsai–Wu ≈ 4) |

**What holds up from Stage 1:**
- The **concept**: passive cyclic pitch from one eccentric offset, with one slow actuator rotating it for **360° vectoring at constant rpm**. This is exactly what Stage 2 builds.
- Its prediction that **thrust direction follows the offset azimuth 1 : 1**. Stage 2 proves this exactly (EQ-VEC-001), with an offset φ₀ that Stage 1 did not mention.
- The arithmetic, which is self-consistent (its own formula gives 11.43 N; reproduced).
- The momentum-area convention A = D·L, which is the same as ours.
- The Reynolds number, 1.06 × 10⁵, which is correct.
- The shaft-power order of magnitude.
- The choice of a symmetric section.
- Its risk list, which named the right problems: dynamic stall, linkage wear at 66.7 Hz, mass growth.

**What does not hold up:**
- **Thrust** is about 2 × too high, because blade incidence ignored the induced inflow.
- **The blade structure:** centrifugal loading puts the spar in bending, not tension.
- **The mass basis.**

## 1. The Stage 1 design as specified [S1]
- **Rotor:** 3 blades, D 150 mm, span 280 mm, c 50 mm, NACA 0012 (6 mm thick), 8 g blades on a Ø3 mm CFRP rod spar.
- **Pitch:** θ = 20° sin(ψ − φ); "cam/linkage". The mechanism text describes an eccentric ring with pushrods and pitch horns.
- **Operating point:** 4000 rpm, direct-drive ~270 KV motor (55 g), linear actuator for the offset.
- **Model:** T = N · ½ρV_tip² · c · L · C_L,eff · k, with C_L,eff = 0.9 and k = 0.5, so the effective C_L·k = 0.45.
  - P_ideal = T · v_i, with v_i = √(T/2ρA) and A = D·L = 0.042 m²;
  - P_profile from C_D = 0.03 at the tip speed;
  - +10 % mechanical loss.
- **Claims:** 11.4 N, 158.8 W shaft, 239 g, T/W 4.87; blade centrifugal load 105 N, checked as axial tension (14.9 MPa, FOS 13.4).

## 2. Aerodynamic re-evaluation (converged LOM-1)
LOM-1 is a single-streamtube momentum model coupled to quasi-steady blade elements.
- **Calibration:** Benedict 2010 rotors, R = 76.2 mm (within 2 % of Stage 1's 75 mm): quad +4 %, twin −5 % [FT 0101].
- **The Stage 1 point is therefore inside the model's calibration range.** That is the strongest available check without hardware.

### 2.1 Design point and speed sweep (Stage 1 geometry, ±20°, 3 blades, 2D)
| rpm | 2000 | 3000 | **4000** | 5000 | 6000 | Stage 1 claim at 4000 |
|---|---|---|---|---|---|---|
| T optimistic / conservative (N) | 1.46 / 1.39 | 3.28 / 3.13 | **5.83 / 5.56** | 9.10 / 8.69 | 13.1 / 12.5 | 11.4 |
| P_shaft (W) | 14 / 23 | 47 / 77 | **112 / 183** | 220 / 358 | 379 / 619 | 158.8 |
- **10 N needs ≈ 5 240–5 360 rpm** at ±20°, for 253–442 W.
- Thrust scales with rpm² in both models, so the **ratio of claim to re-evaluation, 1.96–2.05, is the same at every speed**: the difference is in the coefficient, not the scaling.

### 2.2 Where the Stage 1 assumptions differ from ours
| Item | Stage 1 [S1] | Stage 2 (LOM-1 / CFD) | Effect at the Stage 1 point |
|---|---|---|---|
| **Induced inflow in the blade incidence** | v_i (10.5 m/s) used for power only; blade lift taken at the geometric pitch | Inflow vector included in the blade's relative wind (EQ-AERO-002); v_i = 8.5–8.7 m/s, iterated with the thrust | Inflow angle atan(v_i/ΩR) = **15.1–15.4°**, so the **effective incidence peaks at only ±5.5–5.8°** out of the 20° geometric. **This is the main cause of the 2 × thrust overestimate** |
| **Effective lift × thrust recovery** | C_L,eff · k = 0.9 × 0.5 = **0.45** | Implied by LOM-1: T / (N·½ρV²cL) = **0.22–0.23** | ×0.5 on thrust |
| **Lift curve** | Constant C_L,eff = 0.9 | Cl = 2π sinα cosα up to a 20° effective (dynamic-stall-delayed) stall, blended to flat plate; calibrated (±5 %) [FT 0101] | At α ≤ 5.8° the section works on the linear part, Cl ≤ 0.6 at the peak and less on average |
| **Thrust factor** (2D → 3D, end effects) | None (k is a vector-averaging factor, not a 3D factor); full 280 mm span with no end plates | 2D LOM-1 and CFD carry k_T 0.95–0.99 (CFD report) or 0.80–1.00 (`CFD_methodology.md` §4) | 3D thrust 4.4–5.8 N |
| **Profile drag** | C_D = 0.03 at the tip speed | cd0 0.05 / 0.12 + k_d sin²α (two calibrations, power bracket) | Power 112–183 W vs 159 W: similar order, but for half the thrust. FM 0.22–0.39 vs the claimed 0.83 |
| **Induced power** | T·v_i, κ = 1 | κ = 1.15; power from the aerodynamic torque | — |
| **Reynolds number** | 1.05 × 10⁵ | 1.06 × 10⁵ at 4000 rpm [CALC]; Stage 2 1.25 × 10⁵ at 2290 rpm | **Stage 1 is right.** (Re ≈ 3–4 × 10⁴ would correspond to ≈ 1100–1500 rpm at c = 50 mm; it applies to the v14 model at 1000 rpm, Re 4.4 × 10⁴, not to Stage 1 at 4000 rpm) |
| **Virtual camber / flow curvature** | Not mentioned | Not in LOM-1 either. Included implicitly in the rotating 2D CFD | c/R = 0.67 (Stage 1) vs 0.64 (Stage 2): **the same curvature regime**, so this is not a differentiator. It remains an open uncertainty of LOM-1 for both, outside Migliore's tested range [FT 0314] |
| **Pitch waveform** | Pure ±20° sinusoid about 0° | Exact four-bar: mean +6.1°, first harmonic 35.5°, second 3.0° | §4.1 |

### 2.3 What Stage 1 would have needed (LOM-1, Stage 1 geometry, 2D)
| Schedule on the Stage 1 rotor | rpm for 10 N (opt. / cons.) | P_shaft at 10 N (W) |
|---|---|---|
| ±20° (as Stage 1) | 5 240 / 5 364 | 253 / 442 |
| ±30° | 3 738 / 3 828 | 190 / 275 |
| ±40° | 2 996 / 3 085 | 177 / 237 |
| v18 four-bar schedule, 3 blades | 3 626 / 3 778 | 215 / 311 |
| v18 four-bar schedule, 4 blades | 3 239 / 3 384 | 201 / 298 |
| **Stage 2 rotor (D 220, 4 blades, v18 schedule)** | **1 962 / 2 051** | **177 / 262** |

**Fair reading:** with a 40–45° class schedule, the Stage 1 *size* could reach 10 N aerodynamically at ≈ 3 000–3 400 rpm. What rules it out is the structure at those speeds (§3), not the aerodynamics alone.

## 3. Structural and inertial consequences at 4000 rpm [CALC]
### 3.1 Blade spar: bending, not tension
- **The load path:** the blade spans 280 mm between the two end discs. Its centrifugal load (Stage 1's own 105 N for an 8 g blade) is spread along the span and acts **transverse to the spar**.
- **Bending moment:** treating the spar as simply supported, M = qL²/8 = 3.68 N·m.

| | Stage 1, Ø3 rod, 8 g blade, 4000 rpm | Stage 2, 8 × 6 tube, blade + spar 26 g, 2290 rpm |
|---|---|---|
| Centripetal acceleration Ω²R | **1 342 g** | 645 g |
| Distributed load q | 376 N/m | 650 N/m |
| Bending moment | 3.68 N·m | 5.24 N·m |
| Section modulus Z | 2.65 mm³ | 34.4 mm³ |
| Bending stress | **≈ 1 390 MPa** | 152 MPa by this formula (pinned ends, all blade mass on the spar); **FEA 83 MPa at 2284 rpm** (`FEA_report_v16.md` Part 3: the spider/hub end restraint and the blade skin share the load) |
| Linear deflection estimate | **≈ 63 mm** (E 120 GPa) — beyond the validity of linear theory, i.e. the blade would not hold its shape | 3.7 mm by this formula; FEA 1.42 mm at 1880 rpm |

- Carrying Stage 1's 3.68 N·m at ≤ 100 MPa needs Z ≥ 37 mm³: an 8 × 6 tube or larger. **The NACA 0012 at c = 50 mm is only 6 mm thick**, so no adequate spar fits. A real 8 g blade would also need a heavier spar, which raises the load.
- **This is the decisive reason the chord, thickness and diameter grew and the speed fell.**

### 3.2 Pitch dynamics
| | Stage 1 (±20°, 4000 rpm) | Stage 2 (four-bar, 2290 rpm) |
|---|---|---|
| Pitch-cycle frequency / blade passing | 66.7 Hz / 200 Hz (3P) | 38.2 Hz / 153 Hz (4P) |
| max dθ/dt | 146 rad/s | 158 rad/s |
| max d²θ/dt² | **61 200 rad/s²** | **62 200 rad/s²** (the same) |
| Pitch inertia I_p | 1.7 × 10⁻⁶ kg·m² (8 g NACA 0012 shell, pivot at 25 % c) | 9.0 × 10⁻⁶ kg·m² (blade + spar + crank) |
| Inertial pitch moment | 0.10 N·m | 0.56 N·m |
| Centrifugal moment if the CG is unbalanced (uniform shell, CG 8.5 / 5.0 mm aft) | **0.90 N·m** | 0.95 N·m |

- Stage 1's link-load estimate of ≈ 5 N corresponds to 0.05 N·m on a 10 mm horn [HYP: the horn length is not given]. The **actual demand is 10 N balanced and ≈ 90 N unbalanced**, i.e. 2–18 × higher.
- **Stage 1's pitch accelerations are not worse than ours.** The difference is in the centrifugal environment (2.1 × higher) and in the waveform.

### 3.3 Cam follower (if built as a true cam) [CALC, HYP geometry: Ø4 × 3 mm roller on a Ø40 track, 10 mm arm]
| Quantity | Value |
|---|---|
| Follower force | 10 N (CG balanced) to ≈ 90 N (CG unbalanced) |
| Hertz line-contact pressure at 10 N | 264 MPa: acceptable statically for hardened steel |
| Rolling speed on the track / roller speed | 8.4 m/s / **≈ 40 000 rpm** for a Ø4 roller |
| Load reversals | the inertial pitch moment reverses every cycle: 2.4 × 10⁵ per hour, **2.4 × 10⁸ in 1000 h** |
| Consequence | A single-sided cam follower lifts off at every reversal. A grooved or conjugate cam needs running clearance, which **impacts 66.7 times per second**. That is the "wear and backlash at 66.7 Hz" Stage 1 itself flagged |

## 4. Why each change was made (quantified)
### 4.1 "Cam" → exact four-bar (eccentric pin, rods, cranks)
- **Same topology.** Stage 1's mechanism text (eccentric ring, pushrods, pitch horns) is kinematically a four-bar. The change is to **analyse it exactly and build it with rolling-element pin joints**.
- **The real waveform is not a ±20° sinusoid.** It is biased (+6.1° mean) and asymmetric (+45.70/−27.13° at v18), with a 3° second harmonic. KIN-V18 reproduces the CAD to 10⁻¹⁵ and Parsons' Table 3.1 within 0.4°.
- **No sliding contact.** Every joint is a pin (rod eyes on MR85ZZ/693ZZ bearings), positively constrained in both directions. This removes the follower lift-off and impact problem of §3.3.
- **Vectoring stays 1 : 1 and exact** (EQ-VEC-001). A single rotary turntable replaces the linear actuator, giving 360° continuous travel.

### 4.2 ±20° → +45.7 / −27.1°
- At 4000 rpm the inflow takes ≈ 15° of the geometric pitch (§2.2), so ±20° leaves only ±5.5° effective.
- On the Stage 1 rotor at 4000 rpm, LOM-1 gives:
  - **5.8 → 12.2 N** (optimistic) and **5.6 → 11.2 N** (conservative) with the v18 schedule;
  - at equal thrust (10 N), **rpm falls from ≈ 5 300 to ≈ 3 000–3 600** and power from 253–442 W to 177–311 W (§2.3).
- Literature: thrust rises with amplitude up to ≈ 45° without stall. The power-loading optimum at equal thrust is near 40° amplitude, and a 45°/25° schedule beats 50°/20° [FT 0101].
- The top is capped at ≈ 45°: CFD E16 (+50.6°) was past stall (`CFD_results_v16.md` §3–4a).

### 4.3 3 → 4 blades (a trade, not a correction)
| LOM-1, 2D | 3 blades | 4 blades |
|---|---|---|
| Stage 2 rotor at 2290 rpm (opt. / cons.) | 10.8 / 10.0 N, 214 / 273 W | 13.6 / 12.5 N, 282 / 364 W |
| Stage 1 rotor, v18 schedule, rpm for 10 N | 3 626 / 3 778 rpm, 215 / 311 W | **3 239 / 3 384 rpm (−11 %), 201 / 298 W (−4 to −6 %)** |

- **Our own sizing sweep shows 3 blades marginally better in T/W** (0.05–0.1, from blade and mechanism mass; `aerodynamic_findings.md` §2). Stage 1's choice of 3 was therefore not wrong.
- **Four blades were chosen for four reasons:**
  - **Lower speed for a given thrust:** −11 % rpm, i.e. −21 % centrifugal load.
  - **Validation data:** the main datasets used for the models are all 4-bladed [FT 0101, 0206, 0309].
  - **Linkage loads:** the four-bar's rod forces cancel symmetrically at the pin.
  - **Vibration:** a 4P blade-passing frequency of 153 Hz was placed and checked on the Campbell diagram (v18 margin ≥ 13 %).
- The 3-blade variant is kept as open gate G1 (`design_recommendation.md`).

### 4.4 NACA 0012 → 0015
- **Structure:** the main reason. At c = 70 mm, a 15 % section is 10.5 mm thick and houses the 8 × 6 tube (Z 34.4 mm³, 13 × the Ø3 rod). The 0012 at c = 50 mm is 6 mm thick (§3.1).
- **Aerodynamics:** Benedict reports the best power loading for NACA 0015 among 0006/0010/0015 [FT 0101]. LOM-1 has no thickness effect, so this part rests on the experiment, not on our model.

### 4.5 Ø150 → Ø220 mm (span 280 → 250 mm, chord 50 → 70 mm)
- **Lower speed and loads at equal thrust.** At 10 N, the Stage 2 rotor runs at 1 960–2 050 rpm, against 3 240–3 380 rpm for the Stage 1 rotor with the same schedule and blade count (−40 %). Centripetal acceleration falls from ≈ 880 g to ≈ 470 g.
- **Lower power:** 177–262 W vs 201–298 W (−12 %).
- **Larger momentum area:** 0.042 → 0.055 m², which lowers ideal power by ≈ 13 % at equal thrust.
- **Room for the mechanism:** chord, thickness and radius give space for a spar that carries the load (§3.1), and for a crank/rod geometry with a usable transmission angle (75–144°) and closure margin (|cos| ≤ 0.71).
- **The cost is mass.** The bigger rotor is the main reason the module is ≈ 2 × the Stage 1 estimate (§5).

### 4.6 4000 → 2290 rpm
- **Centripetal acceleration:** 1 342 g → 645 g (−52 %). The spar, bushings (p·v) and crank loads scale with it.
- **Pitch and blade-passing frequencies:** 66.7 → 38.2 Hz and 200 → 153 Hz. The 4P line is placed in a Campbell gap: ≥ 13 % in v18, 19 % in v19.
- **How 2290 rpm was set:** it is the speed at which the as-built schedule gives 12 N (2D CFD 8.40 N at 1880 rpm, scaled with rpm² and k_T 0.97; `CFD_results_v16.md` §4).
- **Drive:** a 4.5 : 1 belt instead of direct drive, so a light high-KV motor runs at its efficient speed (V2812 KV925, 10 305 rpm).

## 5. Mass: why Stage 2 is heavier, and why that is the honest number
- **Basis:** Stage 2's 476.7 g comes from CAD solid volumes × a density table (51 verified solids), catalogue masses for bought parts, and itemised allowances (`mass_ledger_v18.md`).
- **Stage 1's 239 g was a component-level estimate.** Three of its items are demonstrably light [CALC; HYP where marked]:
  - **Blades, 8 g each:** cannot carry the 4000 rpm load (§3.1). A spar that works does not fit, and the real blade is heavier.
  - **Frame, 30 g for two end discs plus a support ring:** one solid Al 6061 disc Ø150 × 1.5 mm is 72 g. 30 g is only possible with deep lightening, or with CFRP spiders as in Stage 2 (9.8 g each at R 110).
  - **Motor, 55 g direct drive:** LOM-1 requires 0.27–0.44 N·m at 4000 rpm. The 78.6 g V2812 delivers 0.218 N·m only through a 4.5 : 1 belt [M]. A 55 g direct-drive motor at that torque is unlikely [HYP].
- **Result:** even with Stage 1's own mass, the re-evaluated T/W is **2.37–2.49** (2D thrust), at or below the 2.5 requirement.
- **Stage 2's T/W of 2.57** is lower than the Stage 1 claim but rests on verified mass and a thrust that two independent methods agree on (CFD 8.40 N inside the LOM-1 band at 1880 rpm).

## 6. Evolution timeline (figure e3)
| Step | Date | Change | Reason / evidence | Mass, T/W at 12 N |
|---|---|---|---|---|
| **Stage 1** | 27 Sep | Baseline: 3 bl, D150, c50, 0012, ±20° "cam", 4000 rpm | — | 239 g (claimed), 4.87 claimed / ≤ 2.5 re-evaluated |
| v13 / v14 | Oct | FreeCAD macro: R100, b220, c62, NACA 2512-like, four-bar a 44, e 5.95 → ±8.48° | First parametric model, never executed. Our audit reproduced ±8.48° and found it far below the 40–45° literature class. Bench-stand frame with unconnected columns | — |
| v15 | 7 Nov | AutoCAD rebuild: R110, b250, c70, NACA 0015, crank 25, e 14, rod 115.08 → +45.70/−27.13°; turntable vectoring | Schedule moved to the Benedict 45/25 class [FT 0101]; symmetric 15 % section; vectoring hardware added | 707 g, T/W 1.73: **fails** |
| v16 | 7 Nov | Flight layout: rotor cantilevered from the drive end, CFRP side plates and spiders, belt 3.75 : 1. After FEA: shaft 15 × 13, 8 mm bushings | An on-axis support at the mechanism end is impossible (rods sweep the axis). FEA: cage mode 26 → 51 Hz, bushing p·v | 436.7 → 457.3 g, 2.68 |
| v17 | 8 Nov | Parameter bug fixed, eccentric pin Ø4 → Ø5, belt by tooth count, eccentricity study 12–16 | Fresh-session build failed; pin stress 172 → 88 MPa fully reversed (R10) | 458.8 g, 2.67 |
| v18 | 12 Nov | Spider core 4 → 6 mm | 4P was ≈ 3 % from a rotor mode → ≥ 13 % margin [FEA] | 460.9 g, 2.65 |
| v19 (projected) | 12 Nov | V2812 KV925, 72T/16T 4.5 : 1, Tekko32, XL330 + 68T/15T; 6802 pair 50 mm apart; slot 10–16 mm, pre-set 10.7 mm | Drive sized for 2290 rpm; the rod resultant (35 N) on the cantilevered rotor → bearing life and the eccentricity-runaway fix [FEA v19] | 476.7 g, 2.57 |

## 7. Limitations of this comparison
- **The re-evaluation uses LOM-1, not CFD,** for the Stage 1 geometry. LOM-1 is calibrated at the same radius (76.2 mm) and agrees with our 2D CFD at the Stage 2 point (CFD 8.40 N inside the 8.40–9.18 N band). A CFD run of the Stage 1 section was not made.
- **Spar bending uses a simply supported beam** with the whole blade mass on the spar. For the Stage 2 spar it gives 152 MPa against the FEA's 83 MPa at 2284 rpm, so it is conservative by a factor of ≈ 1.8 (the end restraint and the skin share the load in the FEA). Applied to Stage 1, the same factor would still leave ≈ 770 MPa, 5 × the 150 MPa screening allowable. At 1.4 GPa against the 150 MPa CFRP screening allowable used in our FEA, the conclusion does not depend on that margin.
- **Assumed geometry:** the Stage 1 horn length, roller and track sizes are assumptions [HYP]. The Stage 1 mass was not rebuilt item by item; only demonstrably light items are flagged.
