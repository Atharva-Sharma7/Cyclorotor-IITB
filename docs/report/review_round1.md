# Independent Pre-Review, Round 1: Stage 2 Report vs the Official Rubric

Date: 2026-11-12. Reviewer: kinematics-vectoring session (independent of the report-draft session). **Read-only review: the report was not edited.**
Reviewed: `docs/report/Stage2_CycloProp_Report.docx` (text and 33 tables extracted) and `Stage2_CycloProp_Report.pdf` (45 pages, every page rendered and inspected). Rubric: template tables "Stage 2 Evaluation Rubric" and "Evaluation Philosophy" at the end of the report.
Out of scope as instructed (known pending): production CFD, FEA contours, template tables 7/8, render frames, date. For these, only the framing of the placeholder is commented on (§4).

## 0. Score estimate (as an evaluator would mark it today)
| # | Section | Weight | **Now** | After the fixes below | Main reason for the gap |
|---|---|---|---|---|---|
| 1 | Executive summary | 5 | **4.0** | 4.5–5 | Two stale numbers (cost, envelope); no one-line statement of the major changes from Stage 1 or of the confidence level |
| 2 | Stage 1 baseline and evolution | 8 | **5.0** | 7–7.5 | Several reasons are generic or not quantified; the Stage 1 design is never re-evaluated with the Stage 2 tools; stale placeholders; unreadable column widths |
| 3 | Requirements and architecture | 7 | **5.0** | 6 | Figure 1 is a dark, unlabelled render; Figure 2 pending; architecture text is one dense paragraph |
| 4 | Methodology and workflow | 8 | **6.5** | 7.5 | Logic-flow figure printed at half width, so its labels are unreadable; one contradictory count |
| 5 | Aerodynamics | 18 | **11** (pending items excluded) | 12–13 before CFD v18; 15–16 with it | Three different 3D thrust bands; no stated validation case for the CFD method; Figure 5 placeholder mixed with a real figure |
| 6 | Kinematics, vectoring, control | 12 | **9.5** | 11 | Turntable torque and margin quoted three different ways; control diagram printed too small |
| 7 | Structures | 14 | **9.5** (contours excluded) | 11 | Crank and pin safety factors disagree between tables; L1 mass cut claimed "FEA margin kept" without the re-run; Figure 10 uses crude 3D wireframes |
| 8 | Powertrain and electronics | 8 | **6.5** | 7.5 | Actuator margin quoted as 7× and 10.3×; ESC and wiring masses differ from the CAD; belt SF disagrees with `component_selection.md` §0 |
| 9 | DFMA | 8 | **6.5** | 7.5 | Cost 61,229 vs 63,529; assembly figure unreadable; L1 status |
| 10 | Build-ready package | 7 | **5.0** | 6.5 | Five placeholders point at files that now exist; the AI-tools table says drawings are "to do" |
| 11 | References and integrity | 5 | **3.0** | 4–4.5 | The AI statement lists six verification steps the team "must still" do; no software references; Stage 1 report not in the reference list |
| | **Total** | 100 | **≈ 71.5** | **≈ 83–88** (plus up to +4 from the pending CFD/FEA) | |

## 1. Fixes ranked by marks at stake
Each item gives the location in the docx (section / table / figure), the problem, and the concrete fix.

### Tier A: ≥ 2 marks each
**A1. Section 2: re-evaluate the Stage 1 design with the Stage 2 tools (≈ +2 marks).**
- **Problem:** The rubric asks for "changes from Stage 1 justified by analysis, not arbitrary redesign". Table 6 gives reasons, but several are weak:
  - **Rotor diameter:** "T/W optimum at R 100–110 below 2500 rpm" is not what `aerodynamic_findings.md` §2 says. The Pareto front runs from T/W 2.5 at R 120 / 1484 rpm to 3.0 at R 100 / 2562 rpm.
  - **Material:** "Ø4/10 × 8 shafts gave a critical speed" — the Ø4 Stage 1 shaft was never analysed. Only 10 × 8 (26 Hz cage mode) was.
  - **Speed and width:** the rpm and width rows give consequences, not causes.
- **Missing:** the single strongest evidence the project has, now in `docs/research/stage1_vs_stage2.md`:
  - **Thrust:** the converged LOM-1 at the Stage 1 geometry gives **5.6–5.8 N**, not 11.4 N. The cause is the inflow angle (15°), which leaves ±5.5° effective incidence; LOM-1 is calibrated at R = 76.2 mm, practically the Stage 1 radius.
  - **Structure:** the Stage 1 spar is loaded in **bending**, not tension. It would see ≈ 1.4 GPa at 4000 rpm (Stage 1 checked 14.9 MPa axial), and no adequate spar fits a 6 mm-thick NACA 0012.
  - **Equal-thrust (10 N) comparison:** Stage 1 as drawn needs 5240–5360 rpm and 253–442 W; Stage 2 needs 1960–2050 rpm and 177–262 W.
  - **Re-evaluated T/W:** ≤ 2.37–2.49 even with the claimed 239 g.
- **Fix:**
  - Add one row "Stage 1 design re-evaluated with LOM-1" to Table 6, or a three-line paragraph above it.
  - Replace the reasons for diameter, chord/profile, rpm and material with the quantified ones in `stage1_vs_stage2.md` §4.1–4.6.
  - Insert figure `figures/evolution/e2_claim_vs_reeval_vs_stage2.png`, and `e3_design_evolution_timeline.png` if space allows.
  - **Be fair:** keep "3 → 4 blades is a trade" (the report already says LOM-1 favours 3 slightly; good).

**A2. Remove every stale placeholder that points at a file that now exists (≈ +1.5 marks, Sections 2, 10, 11).**
Evaluators read `[[PENDING]]` as "not done". These five are done:
| Location | Placeholder text | Replace with |
|---|---|---|
| Table 8, row 1 and row 2; Table 9, row 1 | `[[PENDING: realign with the Stage 1 report (CycloDrone-M1) — stage1_vs_stage2.md]]` / `[[PENDING: stage1_vs_stage2.md]]` | Cite `stage1_vs_stage2.md` §2 (C_L·k = 0.22–0.23 implied at ±20°; inflow angle 15°) |
| Table 28, "Predicted T/W > 2.5?" | `CAD v19 [[PENDING: cad_v19_report.md]]` | `cad_v19_report.md` §3 check 5 (465.5 g, 61 solids) — the file exists |
| Table 27/28, "Final performance summary: Partly … [[PENDING: CFD v18 / CAD v19 numbers]]" | | CAD v19 is in; keep only the CFD v18 part |
| Supplementary Files: `02_cad/ … [[PENDING: v19 files]]`, `03_drawings/ … [[PENDING: cad/drawings]]` | | `cad/cyclorotor_v19.*` and the 9 PDFs in `cad/drawings/` exist (checked) |

**A3. Section 11: reword the AI statement so it does not admit unfinished verification (≈ +1.5 marks).**
- **Problem:** Table 30, Claude row: "The team must still: 1. re-run the key scripts … 6. take responsibility for every claim". Read literally, the integrity declaration is not yet true, and the rubric item is "AI/CAE tool usage declared **and verified**".
- **Fix:** Before submission, actually do steps 1–5 and change the cell to the past tense with evidence. For example:
  - "re-ran `python -m pytest tools/tests` (44 passed, date)";
  - "re-ran `plot_kinematics.py` / `post_forces.py` and reproduced Table 15";
  - "checked refs [2], [3], [8] against the PDFs";
  - "reviewed the CAD in AutoCAD (name)".
- **Same table, AutoCAD row:** says "51 solids", "460.9 g", "To do: … dimensioned drawings". Update to v19: 61 solids, 465.5 g; the drawings are done.

**A4. Section 5: one thrust band, defined once, used everywhere (≈ +1 mark, plus viva protection).**
Three different 3D bands at 2290 rpm appear:
| Band | Where it appears | Basis |
|---|---|---|
| 10.0–12.4 N | Table 4 (exec), Table 6, Table 16 | k_T 0.80–1.00 |
| 11.7–12.3 N | Table 28 | `build_test_plan.md`: 7.9–8.3 N × (2290/1880)² |
| 11.8–12.3 N | Table 16, executive summary text | k_T 0.95–0.99 |
- **Fix:** state once, in §5.3: "central 12.1 N (k_T 0.97); literature band 11.8–12.3 N (k_T 0.95–0.99); conservative band 10.0–12.4 N (k_T 0.80–1.00)". Use those two labels everywhere, and drop 11.7.

**A5. Section 5: name a validation case for the CFD method (≈ +1–2 marks; the rubric asks for "verification checks").**
- **Problem:** The CFD is checked only against LOM-1, which is itself a model. The AI table admits "Pending: … Irwin validation".
- **Fix:**
  - If the production run will not include a validation case, say explicitly in Table 14 "Verification checks" that the method is checked against an independent calibrated model (LOM-1, ±5 % vs two measured rotors [2]). State why a 2D URANS validation against Benedict's rotor was not run (time), and that BT-7 is the physical validation.
  - Even one 2D run of the Benedict quad rotor (R 76.2, ±40°, 1800 rpm; measured 1.91 N) would turn this into a real validation.

### Tier B: ≈ 1 mark each
**B1. Section 6/8: one actuator-torque story.**
| Value | Where it appears |
|---|---|
| **0.195 N·m** peak at 2400 rpm, 10.3× / 5.1× | Table 18 ("Maximum actuator force/torque"), Table 24 ("930 (410 with SF 2) %") |
| 1.4 kg·cm (2.8 with SF 2), ≈ 7× (the 2290 rpm value) | §6 text "Explain how actuator sizing…", Table 8 (§6.1/§7 row), Table 23 "Pitch actuator", Table 28 |
- **Fix:** use the 2400 rpm design value throughout: 0.195 N·m = 2.0 kg·cm (4.0 with SF 2) against ≈ 20 kg·cm, i.e. **10.3× (5.1× with SF 2)**. Mention 0.139 N·m only as "at rated".

**B2. Section 7: crank and pin safety factors disagree between tables.**
| Item | Value | Where |
|---|---|---|
| Crank | fatigue SF "≥ 7" | Table 22 and the §7 conclusion |
| Crank | "SF ≥ 4.7" | Table 28 |
| Pin | "≈ 130 MPa", FOS 3.1 | Table 22 |
| Pin | "≈ 73 MPa vs ≥ 400" | Table 28 |
- **Crank:** the source (`risk_register.md` R3) says ≥ 7 at 1880 rpm, i.e. **≈ 4.7 at 2290 rpm**. The rated-speed value is the one to quote.
- **Pin:** 73 MPa is the v17 CAD-arm value at 60 N; ≈ 130 MPa is the scaled value. Pick one load and arm, state it, and use it in both tables.

**B3. Section 9 / exec: prototype cost.**
- **Problem:** the executive summary says "Rs 61,229 prototype"; Table 28 says "Prototype Rs 63,529". `BOM_v19.csv`, `DFMA_template_tables.md` and `mass_ledger_v19.md` give **Rs 63,529**. The 61,229 comes from the superseded `manufacturing_assembly_plan.md` rev. 2 total (still stale in that file).
- **Fix:** use 63,529 everywhere, and tell the DFMA owner to update `manufacturing_assembly_plan.md` line 218.

**B4. Exec Table 4 "Rotor width" row: the envelope is the v18 value.**
- **Problem:** it reads "331.8 × 307.0 × 411.0, cad_v18_report.md §3". CAD v19 is **331.8 × 307.0 × 435.0 mm** (`cad_v19_report.md` check 6), which Figure 13's caption already uses.
- **Fix:** use the v19 value and cite the v19 report.

**B5. L1 mass cut: the "FEA margin kept" claim is not yet true.**
- **Problem:** §9 text says "Eight low-risk changes, each with its FEA margin kept". `cad_v19_report.md` §3 says "**L1 needs the FEA owner to re-run `cage_model.py` / Campbell**, because the blade mass moves the axial blade-translation (4P-fix) mode". L1 is −17.2 g of the −32.2 g; without it the module is 483.6 g (T/W 2.53).
- **Fix:** either get the re-run done, or say "L2–L8 keep their FEA margins; L1 changes the 4P-fix mode and is pending the Campbell re-run". Quote 483.6 g / 2.53 as the floor. **This is the likeliest hard viva question on mass.**

**B6. Figures that cannot be read at print size (Sections 3, 4, 6, 9).**
| Figure | Page | Problem | Fix |
|---|---|---|---|
| Fig 1 (architecture) | 9 | Dark render on a black background, no labels, although the caption promises labels | Use `v19_iso` on a white background with 6–8 callouts (or the exploded view), full text width |
| Fig 3 (workflow) | 10 | Printed at ≈ half width inside a table cell; 7 pt labels become ≈ 4 pt | Place as a plain paragraph image at full width (the PNG is 1822 × 2005 px, made for a full page) |
| Fig 9 (control logic) | 22 | w5 printed ≈ 6 cm wide under w4; unreadable. Caption describes w4 and w5 together | Split into two figures: w4 (vectoring views) and w5 (control logic, landscape, full width) with separate captions |
| Fig 12 (assembly sequence) | 33 | Box text unreadable | Full width, or move to an appendix page |
| Fig 10 (FEA) | 27 | Four 3D beam wireframes without colour scale or units; read as raw debug plots | Keep only the e_eff-vs-rpm and Campbell panels until the contours exist; label the axes and units |

**B7. Section 2 tables: column widths make the "Reason / Evidence" cells unreadable.**
- **Problem:** Tables 6–9 render the reason column 2–3 words wide; cells run to 25+ lines (pages 5–8). The header "Reaso n" is split; "Uni t", "Componen t", "M / a s s", "FO S" and "Mater ial" are also broken.
- **Fix:** set the column widths (`fill_template.py`) so that "Reason" takes ≥ 40 % of the width; shorten the cells to one sentence plus a reference.

### Tier C: ≈ 0.5 mark each (clarity and consistency)
- **C1. Number of FEA-driven changes:**
  - **Problem:** the exec text and §7 say six; Table 9 row (§12.2-3) says "four design changes driven by FEA".
  - **Fix:** use six.
- **C2. Electronics mass, Table 24:**
  - **Problem:** "ESC 7.8 + servo 18 + hall 1 + wiring 10 g = 0.037 kg". The CAD v19 purchased list has ESC 6.8 g and wiring 8.0 g (`cad/cyclorotor_v19_mass_breakdown.csv`), i.e. 33.8 g.
  - **Fix:** use the CAD values, or state that the table includes the capacitor.
- **C3. Belt SF:**
  - **Problem:** the report says 1.95 / 1.43 (`component_selection.md` §2.6); the same file's §0 table says 1.85 / 1.35 (consistency issue C-16, still open).
  - **Fix:** correct the source and keep 1.95 / 1.43.
- **C4. Turntable speed:**
  - **Problem:** "136 °/s" (no-load, Tables 10 and 9) vs "123 °/s at design torque" (Tables 18 and 19); "≈ 0.7 s for a 90° change" (Table 9) vs "0.78 s" (Table 18).
  - **Fix:** quote 123 °/s / 0.78 s (loaded) once, and give no-load values only in brackets.
- **C5. Exec "2.89 at 13.2 N (2400 rpm)":**
  - **Problem:** this assumes T ∝ rpm², but §5 and §6 state that thrust no longer scales with rpm² because e_eff rises (14.7 mm at 2400). A sharp evaluator will notice.
  - **Fix:** say "≥ 13.2 N at 2400 rpm (rpm² scaling; e_eff growth adds to this)", or drop it.
- **C6. CFD case values:**
  - **Problem:** B0 is 8.38 N in Table 15 but 8.40 N elsewhere; E16 is 9.47 N in Table 15 but the 2-rev re-post gives 9.49 N (`kinematics_vectoring_report.md` §4.2 / `post_forces.py`). The design speed is 2284 rpm in Tables 14–15 and 2290 elsewhere.
  - **Fix:** pick one per quantity and note "2284 ≈ 2290 rpm".
- **C7. Exec Table 4:** add one sentence each on "major changes from Stage 1" and "level of confidence"; the template asks for both explicitly. Suggested wording:
  > Stage 1 re-evaluated with our tools gives 5.6–5.8 N, not 11.4 N. Stage 2 changes geometry, pitch schedule, speed and structure accordingly. Confidence: kinematics and vectoring high (exact, tested); structure medium-high (FEA, screening allowables); thrust/power medium until the wall-resolved CFD.
- **C8. Template typo:** "Expecttions" in the rubric table is the organisers' text; leave it.
- **C9. Mass basis:** "ledger sum = CAD (460.83 vs 460.9 g)" in Table 12 is the v18 check. Add the v19 one (465.43 vs 465.5 g, `mass_ledger_v19.md`).
- **C10. Reference list (Table 29):**
  - add the Stage 1 report itself (the [S1 §x] citations need a list entry);
  - add OpenFOAM, CalculiX and Gmsh citations (software versions are already in Table 30);
  - add Migliore [FT PAPER_0314] if virtual camber is mentioned;
  - check that refs [9]–[11] are cited in the text.

## 2. Number spot-check (52 values against the source files)
Legend: ✓ agrees; ✗ disagrees (fix in §1); ~ agrees with a caveat.
| # | Report value (location) | Source | Status |
|---|---|---|---|
| 1 | 465.5 g, 434.7 + 30.8 g, rotating 198.7 g, 61 solids (Table 4) | `cad_v19_report.md` check 5; `cad/cyclorotor_v19_mass_breakdown.csv` | ✓ |
| 2 | T/W 2.63; 11.41 N for T/W 2.5; margin 24.0 g (Table 4) | 12/(0.4655 × 9.80665) = 2.63; 2.5 × 4.565 = 11.41; 489.5 − 465.5 | ✓ |
| 3 | Envelope 331.8 × 307.0 × 411.0 (Table 4) | CAD v19: × 435.0 | ✗ B4 |
| 4 | Blade sweep Ø ≈ 304 at 45° | `cad_v16_report.md` §2 (≈ 152 mm radius) | ✓ |
| 5 | Pitch +45.70/−27.13 (e 14), +34.25/−19.43 (e 10.7) | `cad_v19_report.md` status; `kinematics_template_tables.md` §6.2 | ✓ |
| 6 | Prototype Rs 61,229 (exec) / 63,529 (Table 28) | `BOM_v19.csv` TOTAL, `DFMA_template_tables.md` total row, `mass_ledger_v19.md` = 63,529 | ✗ B3 |
| 7 | 2D URANS 8.40 N vs LOM-1 8.40–9.18 N at 1880 rpm | `post_forces.py` 8.40; converged LOM-1 9.18 / 8.40 | ✓ |
| 8 | B0 8.38 N, 101.5 W, FM 0.66 (Table 15) | `CFD_results_v16.md` §2 (8.38 / 101.5 / 0.66); re-post 8.40 / 101.9 | ~ C6 |
| 9 | E15 9.59 N, 140 W, FM 0.58 | `CFD_results_v16.md` §4a | ✓ |
| 10 | E16 9.47 N, 159 W, FM 0.51 | §2: 9.47; re-post 9.49 | ~ C6 |
| 11 | 8.1 N 3D at 1880 rpm → 2290 rpm | `CFD_results_v16.md` §7: 8.13 N, 2284 rpm | ✓ |
| 12 | 223 W shaft, 0.93 N·m | `CFD_results_v16.md` §7 (200 / 223 W), §7 decision | ✓ |
| 13 | e 14 → 15: +14 % thrust, +37 % power | 9.59/8.40 = 1.14; 140/101.9 = 1.37 | ✓ |
| 14 | 3D bands 10.0–12.4 / 11.7–12.3 / 11.8–12.3 N | three different bases | ✗ A4 |
| 15 | LOM-1 3D 11.8–13.5 N | 2D 12.46–13.62 N × 0.95–0.99 | ✓ |
| 16 | φ₀ +0.5° (CFD), +21.8° (LOM-1); 18.8–25.0° over e 8–16 | `kinematics_vectoring_report.md` §4.2–4.3 | ✓ |
| 17 | C ≈ 0.40 (Stage 2), ≈ 0.23 at ±20° | 8.40 / (4 × ½ρ(ΩR)²cb) = 0.42; `stage1_vs_stage2.md` 0.22–0.23 | ✓ |
| 18 | Mean pitch 5.7–6.5°, rod ±1 mm → 3.4–8.8° | `kinematics_template_tables.md` §6.1 | ✓ |
| 19 | Amplitude 24.7–41.5°; 26.5 → 35.5° from 0 to 2290 rpm | §6.2 | ✓ |
| 20 | Turntable 0.195 N·m at 2400 rpm, 10.3× / 5.1×, pin ≤ 64 N | §6.5 | ✓ |
| 21 | 1.4 kg·cm (2.8 SF 2), ≈ 7× (§6 text, Tables 8, 23, 28) | that is the 2290 rpm value | ✗ B1 |
| 22 | Transmission angle 74.8–144° | `kinematics_vectoring_report.md` §3.1 | ✓ |
| 23 | Solver matches LISP to 2 × 10⁻¹⁵; 28 tests (kinematics); 44 tests (suite) | `pytest`: 44 passed today; `test_vectoring.py` 28 | ✓ |
| 24 | 90° step 0.78 s (Table 18) / ≈ 0.7 s (Table 9); 136 vs 123 °/s | §6.7 | ~ C4 |
| 25 | m 30.3 g, I_p 9.02 × 10⁻⁶ kg·m² | `kinematics_vectoring_report.md` §5.1 | ✓ |
| 26 | Centrifugal 165 N per blade | LOAD-1 / `evolution_numbers.json` (165.0 N) | ✓ |
| 27 | Spar 83 MPa, Tsai–Wu ≈ 4, hub lateral 0.33 mm (Table 22) | `FEA_report_v16.md` Part 3 (2284 rpm) | ✓ |
| 28 | Blade FOS 3.6 | 300 / 83 | ✓ |
| 29 | Twist 0.036° | `FEA_report_v16.md` §8 | ✓ |
| 30 | Spider skin ≈ 66 MPa, ratio ≈ 1.9; 4P margin 3 → 30 % | Part 3 | ✓ |
| 31 | Bond 0.40 MPa, SF 12.5 | §8 (0.40 vs 5 MPa) | ✓ |
| 32 | Frame skin 59 MPa, wrinkling SF 3.8, FOS 5.1, misalignment 0.037 mm, first mode 57.9 Hz | §4/§8 | ✓ |
| 33 | 172 Hz mode crossing at 2580 rpm | 4P = 172 Hz at 2580 rpm; frame modes 57.9/114/172 Hz | ✓ |
| 34 | Solid plates swayed 35 mm; upper-only mounting 4.5 mm | `FEA_report_v16.md` summary item 2, §4 | ✓ |
| 35 | Crank fatigue SF ≥ 7 (Table 22) / ≥ 4.7 (Table 28) | `risk_register.md` R3: ≥ 7 at 1880, ≈ 4.7 at 2290 | ✗ B2 |
| 36 | Pin ≈ 130 MPa (Table 22) / ≈ 73 MPa (Table 28) | v17 c17:epin 73 (CAD arm, 60 N); scaled ≈ 130 (`risk-testplan`) | ✗ B2 |
| 37 | Rod Euler ≈ 700 N, SF 15 | `kinematics_vectoring_report.md` §5.2 | ✓ |
| 38 | Shaft 69 / 119 MPa, SF 2.2 / 1.3 | `FEA_report_v19_netload.md` §3 | ✓ |
| 39 | Hub shift 2.9–3.3 mm per 35 N; fold 1600–1900 rpm (as built), 2515 rpm (pre-set) | §4.1, §4.3 | ✓ |
| 40 | L10 1306 h / 623 h / 415 h; s0 2.55 at peak, ≥ 2.2 at 60 N | §3 table (S 50) | ✓ |
| 41 | 1P ≥ 50 %, 4P ≥ 19 % (1700–2400 rpm) | §5 (S 50 sprung) | ✓ |
| 42 | Six FEA-driven changes (exec, §7) / four (Table 9) | list in §7 has six | ✗ C1 |
| 43 | V2812 78.6 g, 62 % throttle, 22.1 A rated, 41.4 A 10 s, Rs 4,604 | `component_selection.md` §0, §2 | ✓ |
| 44 | Belt SF 1.95 / 1.43 | `component_selection.md` §2.6 = 1.95/1.43; §0 = 1.85/1.35 | ~ C3 |
| 45 | XL330 stall 0.52 N·m @ 5 V × 4.53 × 0.85 = 2.0 N·m | `component_selection.md` §4 | ✓ |
| 46 | ESC 7.8 g; electronics 0.037 kg | CAD v19 CSV: ESC 6.8 g, wiring 8.0 g | ✗ C2 |
| 47 | Drivetrain +12.9 g | `handover/drivetrain-select.md` | ✓ |
| 48 | As-built baseline 498.6 g → T/W 2.45; L1–L8 −32.2 g; 483.6 g without L1 | `DFMA_template_tables.md`, `cad_v19_report.md` | ✓ (but see B5) |
| 49 | Ledger 460.83 vs CAD 460.9 | `mass_ledger_v18.md` | ✓ (v18; add v19, C9) |
| 50 | "T/W optimum at R 100–110 below 2500 rpm" (Table 6) | `aerodynamic_findings.md` §2: Pareto 2.5 @ R 120 / 1484 rpm … 3.0 @ R 100 / 2562 rpm | ✗ A1 |
| 51 | "Ø4 … shafts gave a critical speed" (Table 7) | only 10 × 8 analysed (26 Hz) | ✗ A1 |
| 52 | Stage 1 values 150 / 280 / 3 / 50 / 0012 / 4000 / ±20 / 11.4 / 158.8 / 196.6 / 239 / 4.87 | Stage 1 .docx §1.2, §5.3, §8 | ✓ |
**Result: 38 ✓, 4 ~, 10 ✗.** Most of the ✗ are values superseded by v19 or by a later run (cost, envelope, crank, pin, actuator torque) that were not propagated to every table.

## 3. Hard viva questions the report currently invites (prepare an answer, or pre-empt in the text)
1. **"Stage 1 said 11.4 N and T/W 4.87. You now say 2.63. Was Stage 1 wrong?"** Answer with `stage1_vs_stage2.md` §0: the same tools give 5.6–5.8 N for the Stage 1 design (inflow), and its spar would not survive. Put this in Section 2 (A1) so the question becomes a strength.
2. **"Your 12 N rests on a coarse 2D CFD scaled by a literature factor, and your own spin-up revolution showed ≈ 6 N (Table 28). What if the production run gives 9 N?"** Table 28 raises C-10 itself. Add the fallback: e-slot/pre-set trim and up to 2400 rpm, with the margin quantified, plus the honest statement that T(rpm) is measured in BT-7.
3. **"The fold speed is 2515 rpm, only 10 % above rated, and if the rotor is 25 % more compliant than modelled, it drops to 2250 rpm. How do you know you will reach 2290?"** (`FEA_report_v19_netload.md` §4.4.) §7 states the fix but not the sensitivity. Add one sentence: "trimmed on the spin rig in 100 rpm steps from an 11 mm setting; rpm limit 2400 until the fold is measured".
4. **"Shaft SF 1.3 in fully reversed rotating bending at 1.4 × 10⁵ cycles/h, on a screening allowable. Fatigue life?"** Have the 240 MPa UD endurance estimate (SF 2.0) and the Al seat sleeve ready.
5. **"465.5 g depends on L1, which changes the 4P-fix mode and has not been re-analysed."** (B5.)
6. **"φ₀ is between −5° and +22°. What does your controller use on day one?"** Answer: CFD +0.5° as the initial value, the stand calibration at three rpm, and the hall homing.
7. **"Who verified the AI-generated work?"** (A3.) The table currently says "the team must still…".
8. **"Is the ESC/battery in the module mass?"** Table 24 shows the battery excluded "[[PENDING: organiser confirmation]]" — keep, it is honest.

## 4. Known pending items: is the placeholder well framed?
| Placeholder | Framing | Comment |
|---|---|---|
| Table 4 "Predicted thrust / shaft power" `[[PENDING: wall-resolved CFD …]]` | Good | A screening value is given beside it, with its band |
| Table 15 P1/P2, Table 16 outputs | Good | Case set-up is fully specified, so only the number is missing |
| Fig 4 caption cell: `[[PENDING: production thrust/power vs rpm … (figures/cfd_v18/f3 — current file is spin-up data, not used)]]` above "Figure 4 …" | **Weak** | The caption cell mixes the placeholder with the real caption; the "spin-up data, not used" note invites C-10 questions. Put the placeholder in its own cell |
| Fig 5 cell: `[[PENDING: CFD vorticity/pressure field plots]]` / "Figure 5. Thrust … vs eccentricity (fig09)" | **Confusing** | The placeholder and the real Figure 5 share one caption, so a reader cannot tell which image is pending. Split into "Figure 5 (fig09)" and "Figure 6 (pending: flow fields)" |
| Fig 10 "stress/deflection contours (fea_template)" | Weak | The current images are wireframes without scale (B6); label them "deformed shape, scale ×N" or remove them until the contours arrive |
| Figure 2 render, Figure 7 animation still (grey boxes "to be inserted") | OK | Clear, but a grey box on pages 9 and 20 looks unfinished. If the render is late, use the existing `v19_iso` / `vectoring_0–270` CAD images as interim |
| Date `[[date]]`, signature | OK | Fill at freeze |

## 5. What is already strong (keep it)
- **Traceability:** almost every number carries a file and section reference and an evidence tag [CAD]/[CFD]/[FEA]/[CALC]/[M]/[HYP]. That is exactly what the rubric's "traceable" asks for.
- **Section 2:** Tables 8 and 9 (Stage 1 assumptions and open questions, item by item) go beyond what the template requires.
- **Section 4:** the interaction text (four cause → effect chains with numbers) is the best answer to "how results from one sub-domain affected the others".
- **Section 6:** the kinematic table and the control-input table are complete and tested (exact φ_T = ε + φ₀).
- **Section 7:** the safe / marginal / changed conclusion is clear, and the eccentricity-runaway finding is an excellent example of CAE changing the design.
- **Section 10:** nine real dimensioned drawings exist.
