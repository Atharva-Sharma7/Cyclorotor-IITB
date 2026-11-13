# Hand-over: blade-pitch kinematics and thrust vectoring (Stage 2 deliverable 2)

Date: 2026-11-12. Full write-up: `docs/research/kinematics_vectoring_report.md`. Figures: `docs/research/figures/kinematics/fig01…fig10` (PNG + PDF) and `results.json`.

## Files added
- `tools/cyclo/vectoring.py`: CAD-exact kinematics, rates, transmission angle, closure limits, sensitivity, pitching-assembly mass model, link loads (LOAD-1), converged LOM-1 (`lom1_solve`), vectoring map and actuator sizing.
- `tools/cyclo/plot_kinematics.py`: all figures and `results.json` (`python tools/cyclo/plot_kinematics.py`, about 2 min).
- `tools/tests/test_vectoring.py`: 28 tests. The full suite `python -m pytest tools/tests` passes all 44.

## Files changed in the follow-up (2026-11-12, at the request of the coordinating session)
- `tools/cyclo/aero.py`: `hover()` now has a Newton fallback when the fixed point does not converge, raises `RuntimeError` if no root is found, and returns `converged` / `residual` / `method`. `newton=False` gives the legacy path with a `RuntimeWarning`. `fourbar()` now negates `FourBarPitch.pitch` (nose-in → nose-out).
- `tools/cyclo/kinematics.py`: docstrings only (pitch sign; `pitch_harmonics` phase is cos(kψ − phase)). No change in behaviour.
- `tools/cyclo/vectoring.py`: `lom1_solve` kept as an independent cross-check; it reports the legacy fixed point via `hover(newton=False)`.
- `docs/research/equation_catalog.md`: new v0.3 section with **EQ-VEC-001** (φ_T = ε + φ₀) and **EQ-DYN-001** (pitch-link moment balance), plus three recorded corrections.
- Tests added in `test_aero.py` (bit-identity of converged cases, Newton on the four-bar, legacy warning, `fourbar` sign), `test_kinematics.py` (harmonic phase, sign convention) and `test_vectoring.py` (independent Newton–Euler check of EQ-DYN-001, catalog rows).
- **`tools/sweep_sizing.py` re-run** into the scratchpad: all 504 rows are **byte-identical** to `figures/comparison_charts/sizing_sweep.csv`; no sinusoidal case needed Newton. The CSV in the repo was not rewritten.
- `cfd/results/cyclo2d_og_prod/analyse_v18.py` (not mine, not edited) calls `hover()` with `asym(45.7, 27.1)`. That case converges by fixed point, so its LOM-1 numbers are unaffected.

## Key results
| Item | Value |
|---|---|
| Pitch schedule | +45.70 / −27.13° (matches `c18:pitch-range` exactly); mean +6.13°, 1st harmonic 35.53°, 2nd 3.03° |
| Rates at 2290 rpm | 9 030 °/s, 62 200 rad/s², k_p 0.21 |
| Transmission angle | 74.8–144.0° (4° past the 140° guideline at ψ = 0); closure window at e = 14: L 99–121 mm |
| Sensitivity | rod length moves the bias by **2.7° per mm**: match rods to ±0.05 mm or use adjustable ends |
| Vectoring | **φ_T = ε + φ₀, \|T\| constant**: exact by symmetry. φ₀ = +0.5° (2D CFD B0) vs +21.8° (LOM-1). Trim on the test stand |
| Thrust at e = 14, 1880 rpm, 2D | LOM-1 9.18 / 8.40 N vs CFD 8.40 N (bracketed) |
| Loads at 2290 rpm | rod −46 N (CG 5 mm aft, as drawn) / +38 N (balanced); pin 35 N mean, 50 N peak |
| Turntable torque | **≈ 0 mean, ±0.14 N·m 4P ripple (153 Hz)** |

## Findings for other owners
1. **`aero.hover()` did not converge** for the four-bar schedule: it limit-cycled and returned 11.23 N instead of 9.18 N at e = 14. **Fixed** (Newton fallback; see above). Sinusoidal and `asym()` schedules were never affected.
2. **`aero.fourbar()` / the `kinematics.py` docstring had the pitch sign reversed** relative to `aero.py` (nose-in vs nose-out). No script used `fourbar()`. **Fixed**, together with the `pitch_harmonics` phase docstring.
3. **Servo torque demand is about 4–8 × lower than the §4.7 bound** of `mechanical_design_research.md`: 1.4 kg·cm at the turntable, 2.8 with SF 2. The inertial and CG loads are conservative and radial at the pin. The XL330 at 4.53 : 1 (`drivetrain-select.md`) has about 7 × margin. The R3 "8.9 / 18 kg·cm" in `risk-testplan.md` can be relaxed, but keep the spin-rig torque measurement (unsteady aero moments are not modelled).
4. **The pin load 35 / 50 N** (mean / peak, 2290 rpm) confirms the 33 N nominal of `drivetrain-select.md` and shows the FEA's 60 N is conservative by 20 %.
5. **Blade CG as drawn is 4.96 mm aft** of the pitch axis [CALC, uniform-density shell]. The FEA's "worst case" is the default unless the blade is balanced. Balancing halves the rod, crank and pivot loads.
6. See "Note for the CFD owner" below.

## Open
- Measure φ₀(rpm) on the test stand (ε = 0, three rpm values) and put it into `ccx:ecc-for-thrust` (currently −0.7°).
- 3D effects and frame asymmetry on the 1 : 1 map are untested.

## Note for the CFD owner: "LOM-1 predicts 7.8–9.2 N" (`CFD_results_v16.md` §2)
`CFD_results_v16.md` was not edited; this note is for merging.
- **What the sentence says:** LOM-1 with "the same first-harmonic schedule" gives 7.8–9.2 N at 1880 rpm.
- **What reproduces it:** `aero.asym(45.7, 27.1)` with the two calibrated polars and e_span = 1 gives **9.18 N (optimistic) / 7.76 N (conservative)**. That is θ = 9.3° + 36.4° cos ψ: a mean plus a first harmonic chosen to hit the top and bottom pitch. Its first harmonic (36.4°) and mean (9.3°) are not those of the four-bar (35.5°, 6.1°), so "the same first-harmonic schedule" is imprecise. The number itself is reproducible, and the case converged by fixed point.
- **The four-bar's own Fourier fits** (all at 1880 rpm, e_span = 1, optimistic / conservative):
  - first harmonic alone (35.5°, no mean): 10.50 / 9.96 N;
  - mean + first harmonic (6.1° + 35.5°): 10.03 / 9.47 N.
  The 2nd and 3rd harmonics of the real linkage therefore cost a further ≈ 9–11 %.
- **The exact CAD schedule, converged, gives 9.18 / 8.40 N.** The 2D CFD's 8.40 N lies inside both bands, so **the cross-check conclusion stands**.
- **Suggested replacement sentence:** "LOM-1 with the exact four-bar schedule gives 8.4–9.2 N (two calibrations, e_span = 1; `kinematics_vectoring_report.md` §4.3); a mean + first-harmonic fit matched to the +45.7/−27.1° extremes gives 7.8–9.2 N. The CFD thrust of 8.40 N lies inside both bands."
- The earlier claim in the first version of this hand-over, that the figure "cannot be reproduced", is withdrawn.

## Follow-up 2 (2026-11-12): report-template figures and tables
**Files written:**
- `docs/research/kinematics_template_tables.md`:
  - Section 4: methodology loops A–E and the sub-domain table (tool | inputs | outputs | how verified) for kinematics, aerodynamics, structural, mass/T-W, powertrain and DFMA.
  - Section 6: tables 6.1–6.7 and the control → mechanism → thrust table (5 rows).
- `docs/research/figures/workflow/` (PNG at 200 dpi + PDF):
  - `w1_methodology_flow` (tool chain plus loops: 4P → spider core, rod resultant → bearing spacing and eccentric pre-set, mass → T/W, CFD rpm → motor/belt, CFD stall → e);
  - `w2_pitch_four_blades`;
  - `w3_pitch_vs_eccentricity` (e = 10.7 / 14 / 16);
  - `w4_vectoring_views` (rotor end view at ε = 0/90/180/270°; blades, rods and thrust arrows from the solver);
  - `w5_control_logic`;
  - `workflow_numbers.json`.
- `tools/cyclo/plot_workflow.py` regenerates all of them (`python tools/cyclo/plot_workflow.py`, about 15 s, one core).

**Key numbers:**
| Item | Value |
|---|---|
| Mean pitch over the 10–16 mm slot | 5.7–6.5° (rod trim ±1 mm → 3.4–8.8°) |
| Amplitude over the slot | θ₁ 24.7–41.5°; v19 static 10.7 mm: θ₁ 26.5°, +34.3/−19.4°; loaded 14.0 mm at 2290 rpm: θ₁ 35.5°, +45.7/−27.1° |
| Phase range | 360° continuous; φ_T = ε + φ₀ |
| Actuator travel | 4.53 servo turns per turntable turn. Pin arc 67–101 mm per turn; chord 28 mm for a 180° step at e = 14 |
| Design torque | **0.195 N·m at the turntable** (e_eff 14.7 mm at the 2400 rpm limit, worst CG/CP case), 0.051 N·m at the servo. XL330 margin 10.3 × (5.1 × with SF 2). Mean ≈ 0, 4P ripple 153–160 Hz |
| Response | 123 °/s at the turntable under load: 90° step 0.78 s, 180° step 1.51 s. Rate-limited bandwidth 3.9 Hz at ±5°, 9.8 Hz at ±2°. Servo loop bandwidth unpublished [HYP 5–10 Hz] |
| Magnitude loop | rotor I ≈ 1.6 × 10⁻³ kg·m², aero time constant 0.20 s; 10 % rpm step ≈ 0.05 s with motor peak-current headroom |

**Correction made while doing this:** `kinematics_vectoring_report.md` §5.2, row "balanced CG, x_cp = 0.15c", had values from before the LOM-1 convergence fix. It now reads 0.46 N·m, rod +31.5/−9.9 N, pin 25.1/40.6 N, matching `figures/kinematics/results.json`. No other row was affected (all other rows have x_cp = 0, which does not use the aero force).

**Caveats for the report writer:**
- e = 16 mm is a geometric bound only: a 16 mm static setting runs away (FEA v19 §4.3).
- The XL330 speed and stall values are maker numbers quoted in `component_selection.md`. Bandwidth beyond the rate limit is [HYP].
- φ₀ is still a band (−5° … +22°) until the test stand measures it.

## Follow-up 3 (2026-11-12): Stage 1 baseline and design evolution (report Section 2)
**Files written:**
- `docs/research/stage1_vs_stage2.md`
- `docs/research/figures/evolution/` (PNG + PDF):
  - `e1_parameter_comparison`;
  - `e2_claim_vs_reeval_vs_stage2`;
  - `e3_design_evolution_timeline`;
  - `evolution_numbers.json`.
- `tools/cyclo/stage1_eval.py` regenerates all of them (about 1 min, one core).
- Source: the Stage 1 .docx in the project root (read only).

**Findings:**
- **Thrust:** the converged LOM-1 at the Stage 1 geometry (3 bl, D150, c50, ±20°, 4000 rpm) gives **5.6–5.8 N 2D**, against the claimed 11.4 N.
  - Cause: the induced inflow (8.5–8.7 m/s, 15° inflow angle) leaves only ±5.5° of effective incidence. Stage 1 used v_i for power only and took C_L,eff·k = 0.45; the implied value is 0.22–0.23.
  - The ratio is the same at every rpm.
  - LOM-1 is calibrated at R = 76.2 mm, practically the Stage 1 radius.
- **Power** 112–183 W (claimed 159 W). **T/W ≤ 2.37–2.49** even with the claimed 239 g.
- **Structure:** the 3 mm spar is loaded in bending by the centrifugal load (the blade spans between the discs). It sees ≈ 1.4 GPa, and the linear deflection estimate is ≈ 63 mm. Z ≥ 37 mm³ would be needed (8 × 6 tube), but the blade is only 6 mm thick.
- **Pitch dynamics:** d²θ/dt² 61 200 rad/s², essentially the same as Stage 2. Centripetal acceleration is 1 342 g vs 645 g.
- **Cam follower:** 40 000 rpm roller and 2.4 × 10⁸ load reversals per 1000 h.
- **Equal-thrust (10 N) comparison:**
  - Stage 1 as specified: 5 240–5 360 rpm, 253–442 W;
  - Stage 1 size with the v18 schedule and 4 blades: 3 240–3 380 rpm, 201–298 W;
  - Stage 2: 1 960–2 050 rpm, 177–262 W.
- **What holds up (stated in the doc):** the offset-point vectoring concept and its 1 : 1 direction law, the arithmetic, Re 1.06 × 10⁵, the A = D·L convention, power order, the symmetric section and the risk list.
- **3 → 4 blades is a trade, not a correction.** LOM-1 shows 3 blades marginally better in T/W. Four were chosen for −11 % rpm at equal thrust, the 4-blade validation datasets and the 4P Campbell placement. Gate G1 stays open.

**Correction to the brief:** "Re ≈ 3–4 × 10⁴ at c = 50 mm" does not hold at 4000 rpm (1.06 × 10⁵; Stage 1 was right). That range applies to the v14 model at ≈ 1000 rpm.

## Follow-up 4 (2026-11-12): independent pre-review of the Stage 2 report
**Output:** `docs/report/review_round1.md`. The report itself was **not** edited.

**Estimated score:** ≈ 71.5 / 100 now. ≈ 83–88 after the listed fixes, and up to +4 more with the pending production CFD and FEA contours.

**Top fixes by marks:**
- **A1.** Section 2: add the Stage 1 re-evaluation (5.6–5.8 N; spar bending ≈ 1.4 GPa; the equal-thrust comparison) from `stage1_vs_stage2.md`, plus figures e2/e3. Correct two unsupported reasons: the "R 100–110 optimum" and the "Ø4 shaft critical speed".
- **A2.** Five `[[PENDING]]` markers point at files that now exist: `stage1_vs_stage2.md`, `cad_v19_report.md`, the v19 CAD files and the drawings.
- **A3.** The AI statement says the team "must still" verify six things. Do the checks and rewrite it in the past tense; update the v18 numbers in the AutoCAD row.
- **A4.** Three different 3D thrust bands appear (10.0–12.4 / 11.7–12.3 / 11.8–12.3 N); define one.
- **A5.** Name a validation case for the CFD method.
- **B1–B7:**
  - B1: turntable torque quoted as 1.4/2.8 kg·cm and 7× vs 0.195 N·m and 10.3×.
  - B2: crank SF 7 vs 4.7, and pin 130 vs 73 MPa.
  - B3: cost 61,229 vs 63,529.
  - B4: the v18 envelope (411 mm tall) used for v19.
  - B5: L1 mass cut claimed "FEA margin kept" without the re-run.
  - B6: five figures unreadable at print size.
  - B7: column widths in the Section 2 tables.

**Spot-check:** 52 numbers against the source files: 38 ✓, 4 ~, 10 ✗.

**Own error found and fixed during the review:**
- `stage1_vs_stage2.md` quoted the Stage 2 spar at "≈ 136–139 MPa (FEA ×1.48)". The current FEA value is **83 MPa at 2284 rpm** (`FEA_report_v16.md` Part 3).
- Corrected in the doc (§0 and §3.1, plus the limitation note: the pinned-beam formula is ≈ 1.8 × conservative, so Stage 1 would still see ≈ 770 MPa) and in the note string of `stage1_eval.py`.

## Follow-up 5 (2026-11-12, overnight): summary visuals for evaluators
**Files written:**
- `tools/cyclo/plot_summary.py` (new). Run `python tools/cyclo/plot_summary.py`, about 1 min, one core.
- Output in `docs/research/figures/summary/`, PNG at 300 dpi plus PDF, 13.33 × 7.5 in (16:9):
  - `s1_design_at_a_glance`: CAD render plus 8 number tiles (thrust, rpm, power, cost, mass, T/W, vectoring, pitch);
  - `s2_requirement_compliance`: thrust and T/W range bars against the targets, plus the three qualitative requirements;
  - `s3_evidence_map`: CAD, kinematics, aero and FEA with their cross-checks and the measured or textbook anchors;
  - `s4_vectoring_polar`: 360° thrust polar with constant size;
  - `summary_numbers.json`.
- One reference palette (light) is used throughout; plain-word labels; every figure has a source footer.

**Where each number comes from (re-read on every run):**
| Item | Source |
|---|---|
| Mass | newest `cad/cyclorotor_v<N>_mass_breakdown.csv` (now **v20: 474.7 g**) |
| Cost | newest `docs/research/BOM_v<N>.csv`, TOTAL row, `total_inr_proto` (now **v20: Rs 66,709**) |
| CAD view | newest `figures/v<N>_architecture_base.png` (now v20) |
| Pitch and vectoring | `vectoring.py` |
| Thrust and power | see the CFD rule below |

**CFD switch rule (deliberate):** the production CFD is used only when **both** hold:
- `docs/research/CFD_results_v18.md` exists;
- `cfd/results/cyclo2d_og_prod/summary_v18.json` reports a converged run: ≥ 6 rev, and the last cycle-to-cycle change below 2 %.

Until then the screening CFD band is used: 8.40 N 2D at 1880 rpm, k_T 0.97 [0.80–1.00], 223 W [202–364 W].
- The current `summary_v18.json` is spin-up data: 2.67 rev, +398 % drift. It is correctly ignored.
- **CFD owner:** if the final numbers live somewhere other than the `band` block of `summary_v18.json`, tell me or edit `read_aero()`.
- **Watch armed:** a background job waits for `CFD_results_v18.md`, then re-runs the script after 60 s.

**Current renders:** v20 mass and cost, screening thrust.
- T/W 2.60 (range 2.14–2.68).
- Thrust 12.1 N at 2290 rpm (range 10.0–12.5 N).
- **s2 shows thrust and T/W as "PASS (best estimate)" in amber**, because the low end of the 0.80–1.00 3D band falls just below the targets (9.98 N, T/W 2.14). This is honest; it turns green only if the production band's low end clears the targets.

**For other owners:** CAD v20 moved the static eccentric pre-set to **11.3 mm**: +36.18/−20.82°, verified by our solver to 0.01°. `kinematics_template_tables.md` (§6.2), the w3 figure and the report still say 10.7 mm. The e_eff(rpm) table needs the v20 net-load FEA values.

## Follow-up 6 (2026-11-13): design-margin study
**Files written:**
- `docs/research/design_margin_study.md`
- `tools/cyclo/margin_study.py`
- `docs/research/figures/summary/s5_design_margins.(png|pdf)` and `margin_study.json`

**Recommendation (R2):**
| Parameter | Value |
|---|---|
| Rated speed | **2350 rpm** (limit 2380) |
| Rods | **114.10 mm** (was 115.08) |
| Eccentricity | e_eff 14 at rated; static pre-set ≈ 12.0 mm |
| Shaft | **15 × 12** (+10.3 g) |
| Mass cuts | **M1** standoffs 6 × 5 (−11.3 g), **M3** spar 8 × 6.4 (−6.9 g) |
| Module mass | **466.8 g** |
| Thrust | **13.7 N** best (12.8 N at the low end of the band) |
| T/W | **3.00** best (2.80 at the low end) |

Every margin target is met except:
- **Drive:**
  - The 45 A ESC would run at 57 %: needs a ≥ 55 A ESC.
  - Motor at 25.5 A phase: the V2812 continuous rating is unpublished, so BT-11 must show ≥ 32 A continuous, otherwise change the motor.
- **Lower-spider boss single-node peak:** FOS 1.10, unchanged from today; the p99 value of 2.23 passes. Boss coupon test.

**Key findings:**
1. **Shortening the rods by ≈ 1 mm** (bias 6.1 → 3.5°) gives +7.9 to +11.4 % thrust in LOM-1 at the same rpm and **lowers** the pin force by 5.5 %. It is the best thrust lever, but it is a LOM-1 prediction: confirm with one screening CFD case or on the bench.
2. **The e = 15 slot with fixed rods gives only +0.6 to +1 % thrust** (LOM-1) for +15 % pin force. The CFD's E15 +14 % used a shorter rod. Do not use the slot as the thrust lever.
3. **LOM-1 under-predicts the CFD power cost of schedule changes about 2.9×** (E15: +13 % vs +38 %); the study applies that factor.
4. **Already true of today's v20, before any change:**
   - shaft FOS at peak load vs the 150 MPa screen is 1.70;
   - the fold speed with +25 % compliance (2367 rpm) is below 1.1 × rated.
   Both are fixed by the 15 × 12 shaft.

**Re-run when the production CFD lands:** `python tools/cyclo/margin_study.py`; only the 8.40 N anchor changes. The production run read 11.9 N 2D at rev 5 vs 12.40 N screening-scaled, i.e. consistent.

**Still pending:** Campbell re-run with the 15 × 12 shaft and the M3 spar (FEA owner).

## Follow-up 7 (2026-11-13): design_point.json and mass from the CAD CSV
**`docs/research/design_point.json` is written, status "provisional".** It is written by every run of `tools/cyclo/margin_study.py`.
- Keys: T_rated_N, rpm_rated, P_shaft_W, P_elec_W, T_lit_band_N, T_cons_band_N, rpm_for_10N, rpm_limit, motor_phase_A, motor_throttle_pct, servo_torque_Nm, servo_margin_x, plus mass_g, TW_rated, TW_lit_low, margins_not_met, and a `source` entry per value.
- Rounding never favours us: thrust, T/W and margins are rounded down; mass, power, current and torque are rounded up.

**Provisional values (R2):**
| Key | Value |
|---|---|
| Thrust | 13.73 N at 2350 rpm |
| Shaft power / electrical power | 266.3 W / 350.4 W |
| Literature thrust band | 12.82–14.46 N |
| Conservative thrust band | 10.79–14.61 N |
| rpm for 10 N | 1953–2262 |
| rpm limit | 2380 |
| Motor | 25.6 A at 65.0 % throttle |
| Servo shaft torque | 0.0333 N·m (margin 15.6×) |
| Mass | 466.7 g |
| T/W | 3.000 (2.802 at the low end of the band) |

**Mass is now read from the newest `cad/cyclorotor_v<N>_mass_breakdown.csv`.**
- The script detects from the standoff, spar and shaft rows whether M1, M3 and the 15 × 12 shaft are already in the CSV, and applies each missing change once (CSV mass × area ratio).
- Today's v20 CSV (23:38) still has the 6 × 4 standoffs, so M1 is applied by the script: −11.46 g.
- When CAD re-exports with M1, the result is the same, and there is no double count.

**Final status:**
- `margin_study.py --final` refuses unless the production CFD band in `cfd/results/cyclo2d_og_prod/summary_v18.json` is converged (≥ 6 rev, < 2 % change) **and** `handover/cfd-production.md` or `CFD_results_v18.md` exists.
- A background watch waits for `handover/cfd-production.md`, then re-runs the margin study and the summary figures. I review the margins, then run `--final`.
- Note: the production band's k_P (central 1.35) is higher than the screening 1.10, so power and motor current may rise when it lands.

## Follow-up 8 (2026-11-13): design point moved to the simulated geometry (S)
The coordinator noted that every CFD run uses rods 115.08 mm at e = 14. **R2's rod change (114.1 mm) is not adopted.**

**New recommended point S:**
| Parameter | Value |
|---|---|
| Geometry | rods 115.08, e_eff 14 (the CFD geometry) |
| Rated speed / rpm limit | **2400 rpm** / 2420 |
| Shaft | **15 × 11.5** (+15.2 g) |
| Crank | **10 × 4.5** (+1.6 g) |
| Mass cuts | M1 + M3 |
| Static pre-set | ≈ 12.0 mm |
| Mass | **473.0 g** |
| Thrust | 13.28 N best (13.00 N low; 10.95 N with k_T 0.80) |
| T/W | 2.86 best (2.80 low) |

All margin targets are met except the same two residuals as before:
- **ESC:** 24.1 A on a 45 A part: needs a ≥ 55 A ESC. The motor needs a continuous rating ≥ 30.2 A, which BT-11 must show.
- **Lower-spider boss single-node peak:** FOS 1.04; the p99 value of 2.11 passes.

**Why the shaft and crank changes are needed:** rpm alone (2380) overloads the crank (Goodman 1.48), the shaft (1.57 vs 150) and the fold robustness. 15 × 12 is not enough at 2400 rpm (fold +25 % 2591 < 2640).

**The e = 15 slot is not simulated either:** the E15 CFD used rods 114.65. LOM-1 gives +1 % thrust for e = 15 on the 115.08 rods.

**Files updated:**
- `design_margin_study.md` (revision 2);
- `margin_study.py` (crank option, design point S, rpm limit derived from the fold speed);
- `design_point.json` (provisional, S): 13.27 N at 2400 rpm, 256.8 / 337.8 W, literature band 13.00–13.55 N, conservative band 10.95–13.68 N, rpm for 10 N 2061–2294, limit 2420, 24.2 A at 65.8 % throttle, servo shaft 0.0397 N·m at 13.1×, 473.1 g, T/W 2.862 / 2.803;
- figure `s5_design_margins`.

**Mass headroom:** the low-end T/W stays ≥ 2.75 up to 482.2 g, so the motor-pad-root fix has +9.2 g of room.

**Production CFD:** the background watch re-runs the study when `handover/cfd-production.md` appears. If the production thrust is lower, rated rpm may need to rise, but there is little room above 2420 without more shaft stiffness.

## Follow-up 9 (2026-11-13): final design point and CAD v21.1 spec (production CFD)
`design_point.json` is now **final**.
- Written by `python tools/cyclo/optimise_v21_1.py --final`.
- Anchor: `CFD_results_v18.md` / `cfd-production.md` band. Thrust is scaled with rpm² and power with rpm³ from the 2284 rpm point.
- Full spec: `design_margin_study.md` §9.

**Chosen point:**
- 20 × 17 CFRP shaft on SKF 61804-2RS1, span 50.
- Rated 2440 rpm, governor limit 2450.
- e_eff 14, static pre-set 12.5–12.6 mm.
- Mass levers M2 + M4 (Pololu #5198) + eccentric pin Ø4 + rods 1.5 mm wall + struts 4.5 × 2.5.
- Mass 492.9 g.

**Margins at the chosen point:**
- Thrust: 14.11 N central, 12.69 N at the low edge.
- T/W: 2.918 central, 2.625 at the low edge. The low-edge value is exactly 5 % over the official 2.5; the 2.75 target is met on central only.
- Vibration: 10.5 % (7.5–15 N/µm, rated ± 25 rpm).
- Fold at +25 % compliance: 3025 rpm.
- Upper-spider boss p99: 2.01.

**Open:** the drive must be re-sized for 327 W / 1.28 N·m central and 406 W / 1.59 N·m at the high-power edge. On the current drive it draws 30.0 A central and 37.0 A at the high edge, with belt SF 1.42 / 1.14. drivetrain-select has been asked. [CALC] About 5.5 : 1 fixes the current; the belt still needs width. The mass budget for this is 0 g.

### Follow-up 9a (2026-11-13): drive package C, rated 2445 rpm (supersedes the 2440 / v21-drive numbers above)
Drive packages were compared per the coordinator's rule (`design_margin_study.md` §9.2).

**Package B (V3115) is out.** Its +45 g brings the low-edge T/W to 2.497, below the official 2.5.

**Package A (E80) is out.** Motor current is 75 % of 41.4 A at central and 93 % at the high edge.

**Package C is chosen:** 16T/88T at 5.5 : 1, V2812, E55, 9 mm belt, +1.9 g.

**Chosen point:**
- Rated **2445 rpm**, mass **494.8 g**.
- **Thrust:** 14.16 N central / 12.74 N at the low edge. **T/W:** 2.918 / 2.626.
- **Motor current:** 24.82 A (60 %) central / 30.56 A (74 %) at the high edge.
- **Belt SF:** 1.72 / 1.39.

**Open:**
- High-edge belt SF 1.39 is 0.5 % below its limit. It needs the Gates table check, or a 12 mm belt.
- Upper-spider boss p99 is 1.997 (−0.1 %).

`design_point.json` is final.

### Follow-up 9b (13 Nov): 12 mm belt moves the final point to 20 × 17.5 / span 70 / 2490 rpm
- Input: drivetrain-select. The 9 mm belt fails at the motor speed (SF 1.46 / 1.17), so drive C now uses a 12 mm Gates 2MGT belt, +2.8 g.
- The belt rating comes from the Gates LP&P manual p. 17, interpolated at the actual motor speed of 13 695 rpm: 0.500 N·m at the motor pulley. drivetrain-select's 0.507 N·m was at 13 450 rpm; this note uses the lower value.
- With the extra mass, the revision-3 point (20 × 17 span 50, 2445 rpm) reaches a low-edge T/W of 2.611, below the 2.625 floor. The speed cannot rise because vibration drops to 9.9 % at 2455 rpm.
- New final point (`optimise_v21_1.py --final`):

  | Quantity | Value |
  |---|---|
  | Shaft and bearings | 20 × 17.5 shaft, 61804, span 70 |
  | Rated speed | 2490 rpm (window top) |
  | Mass | 501.4 g |
  | T/W central / low edge | 2.987 / 2.688 (+2.4 % over the floor) |
  | Motor current central / high edge | 62.1 / 76.5 % |
  | ESC central / high edge | 47 / 58 % |
  | Belt SF central / high edge | 1.96 / 1.57 |
  | Vibration margin | 10.3 % |
  | Fold at +25 % compliance | 2993 rpm |
  | Static pre-set | 12.4 mm |

- Open items:
  - upper-spider p99 1.926 (−3.7 %);
  - central motor current 62.1 % against the 60 % proxy (−3.5 %).
- Spec: design_margin_study.md §9, revision 4. Backups of revision 3 are in the session scratchpad.
- Addendum (coordinator check):
  - Campbell at 2490 ± 25 rpm, from window_v21.json for 20 × 17.5 / span 70: the worst crossing is 2P vs forward whirl (92.5 Hz, 7.5 N/µm) at 10.3 %, reached at 2515 rpm. Then 4P vs frame 12.3 %, and 4P vs backward whirl 14.8 % (17.4 % at 7.5 N/µm).
  - Fold at +25 % compliance: 2980 rpm (the FEA value, which is lower than the 2993 from this model), +8.8 % over 1.1 × 2490.
  - §9.3 now lists the source for every row and a per-crossing table. §9.4 now covers the z-shift and governor rows.
- Addendum 2 (upper-spider boss closed): the refined sub-model replaces the coarse p99 of 1.926 (FEA_template_tables.md; boss_convergence.json).
  - Worst case, no bond, highest mesh level: 55.31 MPa at 2445 rpm × 1.037 = 57.4 MPa, FOS 2.61 vs 150 MPa. As designed (bonded): 4.4.
  - The optimiser now uses this row (`BOSS_UP_SUB` in optimise_v21_1.py, scaled by rpm²). design_point.json was re-written as final with the point unchanged.
  - Open items are now: central motor current 62.1 % against the 60 % proxy, and the T/W 2.75 study target at the low edge (2.688; the official floor is met).
- Addendum 3 (as-built CAD v21.1, 504.5 g): ran `optimise_v21_1.py --final --production --as-built`.
  - Result: 2490 rpm kept; T/W 2.969 / 2.671 (+1.7 % over the floor). The CAD report's 2.97 / 2.670 is corrected. Vibration 10.3 %, fold 2980 rpm (FEA), pre-set 12.4 mm; design_point.json is final on the as-built mass.
  - Figures: s1–s4 regenerated (plot_summary.py reads v21.1 and design_point.json). The optimiser draws s5_design_margins; the screening plot is now s5_screening_margins.
  - The strut length needs confirming: the CSV masses give 161 mm, but the report says +20 mm. At 181 mm the Euler SF would be 1.78.
- Addendum 4 (CAD v21.1 final, 501.6 g):
  - Ran `--final --production --as-built`: 2490 rpm kept. Unrounded T/W 2.98627 / 2.68703; stored as 2.986 / 2.687 (+2.3 % over the floor, about 11.8 g of headroom).
  - Strut length confirmed at 161.1 mm, so the Euler SF stays 2.25.
  - design_point.json, §9 status, §9.6 and s1–s5 are refreshed. 44 tests pass.
- Addendum 5 (external review, 13 Nov; design_margin_study.md §9.7, kinematics_template_tables.md §6.5, §6.7, §6.9):
  - Coupled offset–speed thrust: `tools/cyclo/coupled_thrust.py`, which caches a LOM-1 k(e, rpm) table and draws figures/summary/s6_thrust_vs_rpm_coupled.png. At 2490 rpm e_eff is 13.989 mm and k is 0.99955, so thrust stays 14.68 / 13.21 N. rpm for 10 N moves 1953/2166 → 1976/2191, and the optimiser now applies the coupling.
  - One generated T/W: 2.984 / 2.685, from reported thrust ÷ reported weight. It replaces 2.986 / 2.687, and every figure reads it from design_point.json.
  - Actuator: the #5198 298:1 has 1.6× margin on Pololu's max-efficiency torque (0.74 kg·cm), below 2×. Recommended drop-in: #5200 380:1 at ≈ 11 g, 2.1×, 0→90° 0.93 s, ±5° bandwidth 3.2 Hz.
  - Vectoring accuracy: the 1e-12 result is a symmetry identity of the ideal model. Physical budget ±0.54° RSS for the mechanism, ±1.14° RSS with φ₀ calibrated.
- Addendum 6 (compliance uncertainty, 13 Nov; design_margin_study.md §9.7; the bottom panel of s6_thrust_vs_rpm_coupled.png):
  - With the 12.4 mm pre-set fixed, c_total −25 % gives e_eff 13.52 mm at 2490 rpm and low-edge T/W 2.504 (CFD −14 %/mm) or 2.618 (LOM-1), both below 2.625.
  - Pre-setting for low compliance (12.81 mm) is rejected: it gives 15.14 mm at +25 %, a top pitch of +50.3°, which is stall.
  - Fix: static compliance test with 37.4 N and a dial gauge, then set the pre-set, then a strobe pitch check at 2490 rpm. Acceptance window e_eff 13.9–14.5 mm. Needs an M3 set-screw adjustable stop (≈ +0.3 g), which is a CAD addition.
  - The 7.5–30 N/µm bracket was not re-run for c_total (CPU rule); ±25 % stands in for it.
- Addendum 7: the vectoring actuator is switched to #5200 380:1 in optimise_v21_1.py (POLOLU_MAXEFF basis), design_point.json (servo_margin_x 2.1, servo_margin_basis, servo_margin_stall_x 11.4, vectoring_actuator), plot_workflow (w1, w5, numbers), plot_summary (s4 text) and kinematics tables §6.3–§6.9 (102 °/s, 0→90° 0.93 s, ±5° 3.2 Hz, encoder 0.017°). Waiting for the CAD CSV with the M3 stop (session cad-v21-1) for the next --final run.
- Addendum 8 (CAD CSV with the eccentric-pin stop, 10:50, 502.6 g, 79 solids): ran `optimise_v21_1.py --final --production --as-built`. Results: T/W 2.978 / 2.680 (14.68 and 13.21 N ÷ 4.92882 N), +2.0 % over the floor, 10.5 g of headroom; 2490 rpm, vibration 10.3 %, fold 2980 rpm and #5200 margin 2.1× are unchanged. Updated §9 status/§9.6/§9.7, the kinematics tables and every figure (e1–e3, w1–w5, s1–s6).
- Addendum 9 (final-geometry FEA from drivetrain-select): optimise_v21_1.py `FINAL_FEA` now uses spar 2.02, crank 1.63 (singular edge) and crank pin 2.95 at 2490 rpm in place of the scaled values. The design point is unchanged (502.6 g, T/W 2.978 / 2.680). §9.3 and §9.5 are updated and s5 is regenerated.
- Addendum 10 (CAD rev 6, 505.1 g, four spar root plugs +2.43 g, CSV 11:36): the --final re-run gives T/W 2.963 / 2.666 (+1.5 % over the floor, 8.0 g of headroom), with 2490 rpm, vibration 10.3 %, fold 2980 rpm and #5200 2.1× unchanged. The trim acceptance lower bound rises to 13.95 mm (T/W 2.648); at 13.9 mm it would be 2.630. No FOS credit is taken for the plug. LOAD-1 has not been re-run with the heavier blades (+0.6 g each). All figures are regenerated.
- Addendum 11 (as-built Campbell with the spar plugs, from drivetrain-select): 2490 ± 25 rpm gives 9.8 %, which fails. Option (b) is chosen: 2490 rpm with the governor held to ± 15 rpm, 10.2 %, T/W 2.963 / 2.666. Option (a), 2480 ± 25, would give 2.937 / 2.642. Spar with the plug 2.28. design_point.json now carries governor_band_rpm 15. §9.8 records the choice and the ± 15 rpm firmware requirement, which is unverified and goes into the rig test plan. All figures are regenerated.
- Addendum 12 (coordinator decision, overrides addendum 11): rated 2480 ± 25 rpm (option a); the ± 15 rpm governor is rejected because it can't be verified without hardware. --final at 505.1 g gives T/W 2.937 / 2.642 (+0.6 % over 2.625, about 3.3 g of headroom; 2.646 with the slot trimmed to ≥ 14.0 mm), vibration 10.2 % / 11.4 %, motor current 61.6 / 75.9 %. The trim acceptance window is now 14.0–14.5 mm, with a pre-set of 12.42 mm at nominal compliance. design_point.json, §9 status/§9.6/§9.8, the kinematics tables (revision-7 banner) and all figures are updated.
