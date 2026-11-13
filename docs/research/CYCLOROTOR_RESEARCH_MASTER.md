# CYCLOROTOR RESEARCH MASTER

> **v0.2 update (2026-11-07, later the same day).** The team confirmed it is in **Stage 2** (due 02 Dec 2026) and chose **open-source tools only**.
> - **Preliminary baseline frozen**, see `design_recommendation.md`:
>   - A2 servo-vectored four-bar: 4 blades, R 110 mm, c 70 mm, b 250 mm, NACA 0015.
>   - Linkage a 25 / L 112.8 / e 14 mm with +7° bias, giving ≈ +45°/−26°.
>   - 12 N at ≈ 1850 rpm and 205–280 W; module ≈ 427 g incl. 10 % growth, T/W(12 N) ≈ 2.86 [CALC].
> - **LOM-1 low-order model** built and calibrated within ±5 % thrust on two measured Benedict rotors (`aerodynamic_findings.md`).
> - **MM-2 mass model** calibrated to the component budget in `mechanical_design_research.md` (nominal 378–388 g).
> - **CFD switched to OpenFOAM v2606** (overset `overPimpleDyMFoam`; precedent PAPER_0321). FEA uses CalculiX via FreeCAD FEM (`CFD_methodology.md` v0.2).
> - New documents: `experimental_testing_plan.md`, `mechanical_design_research.md`, `component_catalog.csv`, `CFD_methodology.md`, `CFD_validation_plan.md`, `design_architecture_matrix.csv`.
> - Sections 1, 8, 9, 11 below are v0.1 text. Where they conflict with this box, this box and `design_recommendation.md` take precedence.

Version 0.1, 2026-11-07. This is the first synthesis after Phase A plus the first literature pass. It is a living document: superseded statements move to the History section and are never deleted.
Tags: [FT] full text · [ABS] abstract only · [FIG~] approximate figure read · [CALC] our calculation · [CFD] numerical · [EXP] measured · [HYP] hypothesis.

---

## 1. Executive summary

1. **The competition objective is fixed by the official rules** (`challenge_requirements.md`, verified from the IITB PUSHPAK site):
   - ≥ 10 N thrust and T/W > 2.5 for the *complete* module (motor, actuator and mounts included), so **mass < 408 g at 10 N**.
   - Thrust vectoring must be demonstrated.
   - Scoring is 30 % thrust and T/W feasibility, 15 % mechanism kinematics, 15 % aero analysis quality, 15 % structures, 10 % manufacturability, 5 % CAD, 10 % viva.
   - **Stage 2 is due 02 Dec 2026**, 25 days from this version.
2. **The existing v14 design cannot meet the requirements as it stands**. The audit is in `project_audit/`:
   - (a) Pitch amplitude is ±8.5°. Measured optima in the literature are about 40–45° at MAV scale and about 30–40° at UAV scale [FT PAPER_0101; ABS PAPER_0108/0109; FT PAPER_0206]. We confirmed ±8.48° independently [CALC].
   - (b) There is no thrust-vectoring mechanism.
   - (c) Solid aluminium blades weigh about 0.75 kg, roughly twice the whole-module budget.
   - (d) The code's thrust is projected on the wrong axis.
   - (e) Centrifugal and pitch-inertia loads are missing from the structural checks.
   - (f) The code has never been run.
   - Worth keeping: the parametric FreeCAD framework, the four-bar linkage concept, the audit/clearance infrastructure, and the documentation discipline.
3. **The literature gives a consistent picture for small cyclorotors in hover.**
   - Pitch amplitude 40–45°, or asymmetric about 45° top / 25° bottom [FT 0101].
   - Pitch axis at 25–35 % chord.
   - c/R ≈ 0.5–0.8 [ABS 0102; 0.65 in FT 0206; 0.66 at UAV scale in ABS 0108].
   - Symmetric section about 12–15 % thick, NACA 0015 best in the 0101 tests.
   - 4 blades at fixed chord [FT 0101; consistent with FT 0405].
   - Stationary or closed end plates give large gains: FM 0.54 → 0.72 [FT 0206, experiment + URANS], and +50 % efficiency [CFD 0208].
   - Torsionally stiff blades [FT 0101; ABS 0107].
4. **Feasibility is plausible but tight** [CALC, momentum theory]:
   - 10 N needs about 150–275 W of shaft power for projected areas of 0.044–0.09 m² at FM 0.35–0.55.
   - The mass budget therefore needs a motor around 60–100 g, carbon or foam-core blades, and a minimal frame.
   - Recommended design point: **≥ 12 N at ≤ 400 g**, giving margin on both criteria.
5. **Preliminary architecture direction** (detail in §11 and `design_recommendation.md`):
   - Mechanical four-bar with a **servo-rotated eccentric**, which gives thrust-vector phase (proven at TAMU, 0405).
   - Optionally variable eccentricity for magnitude.
   - About 40° effective amplitude with the four-bar's natural asymmetry, tuned towards 45°/25°.
   - 4 blades, NACA 0015-class composite blades, c/R ≈ 0.6.
   - Stationary end plates are a key option to evaluate.

## 2. Research scope
See `research_scope_and_search_method.md`. Four parallel streams on 2026-11-07 produced 68 catalogue rows. 63 are unique (5 cross-stream duplicates, flagged in `paper_catalog.csv` column `duplicate_of`). About 19 were read in full text and the rest are abstract or metadata only. The main barrier was publisher PDFs (AIAA, Elsevier, SAGE, JAHS), which we did not bypass.

## 3. Cyclorotor fundamentals (condensed)
- Blades rotate about a horizontal axis parallel to their span. Each blade's pitch varies cyclically once per revolution, so a blade at the top and a blade at the bottom both produce lift with a component in the same direction. The net force direction is set by the **phase** of the pitch schedule, and its magnitude by the **amplitude** and rpm [FT 0202: amplitude sets thrust and power, phase sets direction]. This is the physical basis of thrust vectoring.
- In hover, inflow induced through the rotor is large: PIV gives 60–70 % of blade speed [FT 0101]. The effective angle of attack is therefore much lower than geometric pitch, which explains why 40–45° pitch does not stall.
- Flow curvature: with c/R ≈ 0.6 the blade sees a strongly curved flow, giving "virtual camber/incidence". Migliore tested only c/R ≤ 0.26 [FT 0314], so we are outside validated low-order corrections.
- Reduced frequency k = c/(2R) ≈ 0.3 for c/R = 0.6, a strongly unsteady regime. Quasi-steady blade-element models need dynamic-stall and inflow corrections. A single-streamtube model shows 5–7 % thrust error for 4 blades in 0309 [FT].
- The resultant force is tilted from the intended direction because of lateral (sideward) force and rpm-dependent phase lag [FT 0101: lateral force comparable to vertical; about 30° tilt on the twin cyclocopter, corrected by rotating the pitch phase]. **The vectoring mechanism must also trim this tilt.**

## 4. Literature findings (by design parameter)
| Parameter | Evidence | Grade | Notes / disagreements |
|---|---|---|---|
| Pitch amplitude | 40° best power loading, 45° most thrust (MAV, Re < 2.7e4) [FT 0101]. 40° best (D = 450 mm) [FT 0206]. 30–40° at Re 1–3e5 [ABS 0108/0109] | A | 25° optimum in an LB-BEM model at equal rpm [FT 0205] is model-specific and ignores mechanical losses, so low weight |
| Asymmetric pitch | 45°/25° best power loading [FT 0101]. Optimal multi-harmonic schedule about +25 % efficiency [ABS 0210, model + 2D CFD] | A/C | Only UMD tested asymmetry experimentally. A four-bar is naturally asymmetric |
| Pivot location | 25 % chord (asymmetric), 35–45 % (40° symmetric) [FT 0101]; up to 35 % [ABS 0209] | A | Interacts with pitch schedule; a pivot near the blade CG also reduces pitch-link inertial load |
| c/R | 0.5–0.8 [ABS 0102]; 0.65 [FT 0206]; 0.66 [ABS 0108]; about 0.5 [ABS 0209] | A/B | v14 has 0.62, which is within range |
| Blade count | Power loading improves up to 4 at fixed chord, 5 adds little; at fixed solidity 2 > 3 > 4 [FT 0101]. 6 best claimed without data [0214]. Scale-dependent [ABS 0209, 0215] | A/D | Test 3 vs 4 at our scale |
| Airfoil | NACA 0015 > 0010 > 0006 for power loading; thrust insensitive [FT 0101]. Optimised section +18 % FM [ABS 0212] | A/D | Symmetric sections are standard. The v14 cambered 2512-like section is unsupported by evidence |
| End plates | No plates FM 0.54; stationary thick rounded plates FM 0.72 (AR 3); rotating 0.64 [FT 0206]. Closed ends +50 % efficiency, −10–15 % thrust [CFD 0208] | A/B | Vortex-lattice study shows no winglet benefit [0204], low confidence |
| Flexibility | Torsional deflection cuts thrust [ABS 0107]. A thicker plate gave up to 40 % more thrust [FT 0101]. Simply supported blades deform more than clamped [ABS 0411] | A | Supports carbon spar plus support at both ends |
| Aspect ratio / taper | Second-order at fixed chord [ABS 0211]; FM falls at lower AR with end plates [FT 0206] | B/D | Unreconciled |
| Effective area | About half of projected [ABS 0213] | D | Matters for momentum-theory FM comparisons |

## 5. Paper-by-paper conclusions
See `papers/PAPER_####.md` (68 notes) and `paper_catalog.csv`. The most decision-relevant papers:
- **PAPER_0101**: Benedict PhD thesis 2010, UMD [FT]. The primary experimental source for kinematics, airfoil, pivot, blade count and flexibility.
- **PAPER_0206**: Li et al., arXiv 2512.24258 [FT, medium confidence]. Experiment plus URANS at D = 450 mm, the closest in size to us; end plates and c/R.
- **PAPER_0401**: Parsons 2005 MS thesis, UMD [FT]. Four-bar equations, masses, vibration lessons. Our solver reproduces its pitch range within 0.4°.
- **PAPER_0405**: TAMU patent [FT]. Servo-rotated eccentric for thrust vectoring.
- **PAPER_0404**: CycloTech patent [FT, partial]. Load path through the conrod into the eccentric bearing.
- **PAPER_0306, 0308/0309, 0310, 0307**: CFD method references [FT].
- **PAPER_0202**: Wheatley & Windler NACA TN-528 [FT]. Historical experimental benchmark.

## 6. Formulas
See `equation_catalog.md` (v0.1: verified kinematics, geometry and sizing relations, plus a queue of equations awaiting extraction from full-text papers). Python: `tools/cyclo/`; tests: `tools/tests/` (6 pass, including the Parsons benchmark).

## 7. Design comparison
`paper_comparison_matrix.csv` is not yet built (Phase F). Published configuration data so far:
| | Benedict optimum [FT 0101] | Li et al. [FT 0206] | Parsons twin MAV [FT 0401] | v14 (ours) |
|---|---|---|---|---|
| Blades | 4 | 4 | — | 4 |
| R | 76.2 mm (3 in) | 225 mm | — | 100 mm |
| Chord | 33 mm (1.3 in) | c/R 0.65 | — | 62 mm |
| Span | 152–159 mm | AR 1.5–3 tested | — | 220 mm |
| Airfoil | NACA 0015 | — | — | cambered 12 % |
| Pitch | 45°/25° asym. | 40° | +24/−26° | ±8.5° |
| Pivot | 25 % c | — | — | 25 % c |
| End plates | not yet extracted | stationary best | — | plates + spiders (rotating, per audit) |
| Performance | 1.5–1.9 N per rotor in vehicles at 0.062–0.076 N/W [FT] | FM 0.54–0.72 | rotors 91 g of 247 g | not computed correctly |

## 8. CFD methodologies (summary; full plan in Phase H)
- The consensus for ranking designs is **2D URANS, k-ω SST** (plus transition-SST and SA as sensitivity cases), wall-resolved y+ ≤ 1, sliding or overset mesh.
- Time step 0.5°/step for scoping, checked at 0.25° and 0.18°. Run about 30 revolutions and average the last 5–10 [FT 0306, 0308, 0310; ABS 0301, 0303].
- 2D cases need 200–300k cells and fit the ANSYS Student limit. 3D at 4–18M cells [FT 0206, 0307] does not fit Student and is impractical on this laptop.
- 2D overpredicts efficiency and misses end-plate and tip effects [CFD 0208, FT 0306/0308]. Use 2D for ranking and correct thrust with a finite-span factor taken from 3D literature data.
- Pitch function closure over 360° must be checked or blade angle drifts [FT 0310].
- OpenFOAM is not installed. WSL is present without a distribution, so installing Ubuntu + OpenFOAM would remove the Student cell limit.

## 9. Mechanical architecture comparison (summary)
| Mechanism | Fidelity | Vectoring | Manufacturability | Evidence |
|---|---|---|---|---|
| Fixed-eccentric four-bar | Near-sinusoid with inherent asymmetry | None | Best | FT 0401, 0402 |
| **Servo-rotated eccentric four-bar** | Same | **Phase (direction)** | Good: adds a small servo | FT 0405 (TAMU, flown) |
| Variable eccentricity (+ rotation) | Same | Phase + magnitude | Moderate: 2 actuators, higher bearing load | FT 0404, 0407 |
| Cam / ring cam | Arbitrary schedule | Phase (+ collective) | Hard: follower tracking | ABS 0408, FT 0403 |
| Per-blade servos | Arbitrary | Full | Poor: mass, slip rings, servo bandwidth at about 40 Hz | none found at this scale |

Lessons:
- Vibration was ten times the thrust signal, with resonance at about 800 rpm. Balance parts to 0.01 g, use a tube between the end plates, use shoulder screws instead of dowels [FT 0401].
- Keep the conrod in tension through blade CG placement [FT 0404].
- Rotors were 37 % of vehicle mass in the twin MAV [FT 0401].

## 10. Experimental validation results
None exist for our design. Planned in Phase H. The official Stage 2 deliverables require a *build and test plan*, not test data.

## 11. Recommended design architectures (preliminary; Phase G pending)
Candidate set (to be scored in `design_architecture_matrix.csv`):
- **A0**: v14 as-is (baseline, fails the requirements).
- **A1**: corrected four-bar, ±40°, fixed eccentric, no vectoring (fails the vectoring requirement; reference only).
- **A2**: servo-rotated eccentric four-bar, 4 blades, about 45°/25° asymmetric, rotating end discs.
- **A3**: A2 plus stationary end plates (higher FM, but packaging and support must be solved).
- **A4**: A2 plus variable eccentricity (thrust magnitude control at constant rpm).
- **A5**: 3-blade larger-chord variant at equal solidity (lower mass and fewer joints).
- **A6**: cam-track mechanism with an optimised non-sinusoidal schedule (+25 % claim, [ABS 0210]).

Current lean [HYP]: **A2 as the baseline with A3's stationary end plates as the main upgrade**, to be decided after sizing and 2D CFD.

## 12. Optimisation strategy (outline)
1. A low-order model (single streamtube with dynamic-stall correction, calibrated against Benedict data [0101]) sweeps R, b, c/R, amplitude and rpm against the module mass model.
2. A small DOE of 8–15 points in 2D URANS around the low-order optimum.
3. Pareto front of thrust/mass vs power loading. Pick the design with margin on both, not the single best CFD run.

## 13. Unresolved questions
See `unresolved_research_questions.md`.

## 14. References
`paper_library.bib` (68 entries), `paper_catalog.csv`.

## 15. Next research actions
See `unresolved_research_questions.md` §Next actions.

---
## History
- v0.1 (2026-11-07): first version.
- v0.3 (2026-11-07): CAD moved to AutoCAD (team decision). v15 (v14-derived) measured 707 g; **v16 flight-module layout with CFRP structure: 436.7 g, T/W 2.80 at 12 N, 0 collisions, vectoring verified** (`cad_v16_report.md`). New risk R6 (shaft cantilever).
- v0.2 (2026-11-07): Stage 2 confirmed; open-source toolchain; preliminary baseline A2 (see the update box at the top); LOM-1/MM-2 models. The v0.1 statement "CFD consensus … ANSYS Student" in §8 is superseded by `CFD_methodology.md` v0.2 (OpenFOAM).
