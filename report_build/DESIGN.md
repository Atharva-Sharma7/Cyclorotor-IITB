# Design: fresh Stage 2 report with thesis-style figures (CycloProp, team VAYU CRAFT)

Date: 25 Nov 2026. Submission deadline: 2 Dec 2026. Status: draft for approval.

## 1. Intent and why

Write the Stage 2 report again, from the official template
(`Cyclorotor-IITB-main/Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx`).
Its figures should follow the visual language of the IIT Bombay DDP thesis *Design & Development of a Cyclorotor*
(S. Kareer, June 2024, guided by Prof. D. Shukla and Prof. B. Puranik;
`C:\Users\ATHARV KSHATRIYA\Downloads\DesignandDevelomentofaCyclorotor.pdf`).
Every figure must show **our own** design (CycloDrone-M2, CAD v21.1/v21.2), our own analysis tools and our own OpenFOAM runs.
Nothing is copied from the thesis.
The evaluators may know that thesis, so familiar figure types make our evidence quick to read.

## 2. Decisions already made by the user

- **Fresh report from the template.** Do not build on the v21.2 report copy.
  The copy (`C:\CycloProp\report_v21_2\Stage2_CycloProp_Report_v21_2.docx`) and the audit are fact sources only.
- **Placement.** Key figures go inline in the sections. The full sets go in a new appendix, "Flow-field and design-study atlas".
- **Earlier project decisions (memory and CHANGES.md):**
  - mass cuts only (v21.2);
  - quote U_T 4.86 % (report-copy basis);
  - drive kept and disclosed (BT-11 is the gate);
  - actuator option A: keep #5200, equal crank pins, disclose (BT-8 is the gate);
  - no new design CFD.

## 3. Goals, non-goals, anti-goals

**Goals**
- New prose for all 11 template sections, written around the figures in the thesis's explanatory style: "Figure X shows ...; the wake ...".
- The template's tables are filled.
- About 14 new thesis-style figures inline, plus the figures the template asks for explicitly.
- The full sets (about 18 figures) in Appendix D.
- Every number traceable to an audited source (section 6).
- All CFD power uses the corrected pipeline, which includes the blade-pitching work.

**Non-goals**
- No new CFD runs and no design changes.
- No edits inside `Cyclorotor-IITB-main` (the repo stays hash-unchanged).
- No changes to the v21.2 copy or the audit files.

**Anti-goals (a failure even if the document looks good)**
- Copying any thesis image or text.
- Inventing measurements. There is no prototype, so: no load-cell calibration data, no measured thrust curves, no photos.
- Quoting a value the 22 Nov audit marked stale without its correction:
  - 343.4 W, 505.1 g, 2.937/2.642, 2480 ± 25 rpm;
  - throttle 81.6 %, actuator 2.1×, vibration 10.2 %, crank 1.63, rods 2.96;
  - "every part passes", the LOM-1 cross-check.
- Implying that thrust is validated by experiment.

## 4. Constraints

- **PDF export.** Hidden Word on this laptop hangs on PDF export and SaveAs2. The user exports the final PDF from Word on screen.
  For checking, an HTML twin of the same content is printed to PDF with Microsoft Edge in headless mode.
- **No Word library.** python-docx is not installed, so the .docx is written as raw OOXML (stdlib `zipfile`).
  The template's styles, page setup and headers are reused.
- **CAD.** AutoCAD is not on this laptop. Use the existing v21.1 renders and drawings.
  v21.2 differs only by an internal spacer and the adhesive, which cannot be seen.
  Captions say "CAD v21.1 geometry (v21.2 changes not visible)".
- **CFD fields.** Fields exist only in WSL (`~/OpenFOAM/atharv_kshatriya-14/run`).
  Read them read-only; reconstruct copies in a scratch folder.
  - Production re-run, 2284 rpm, coarse O-grid: quarter-turn snapshots over turns 10.25-12 and over turn 0-1.
  - Medium grid, 1880 rpm, dtcheck and outer6: other snapshots.
  - ParaView 6.0.1 (pvbatch) and VTK 9.5 are available in WSL.

## 5. Approaches considered

| Approach | Trade-off | Verdict |
|---|---|---|
| A. Script-built fresh .docx from the template (OOXML writer). One content model feeds the .docx and an HTML twin. Figures come from scripts. | Most code. But it is reproducible, keeps the template exactly, and its numbers come from one fact file. | **Chosen** |
| B. Markdown, then HTML, then PDF only (as `docs/report/build_pdf.py` did) | Fast, but loses the template's Word form and gives no .docx | Rejected |
| C. Fill the template through Word COM automation | Very slow and hangs on this laptop (see memory) | Rejected |

## 6. Where numbers come from (truth order)

1. `C:\CycloProp\report_v21_2\values_v21_2.py` and its output `values_out_486.txt`: mass, thrust, T/W, power, current, belt, rpm limits (U_T 4.86 %).
2. `cad/v21_2/CHANGES.md` sections 4, 6 and 9: drive, actuator, rods and bushings, report wording.
3. `docs/research/CFD_results_v18.md` section 4 and `cfd/og_checks/compare_runs.py`: grid, time-step and outer-iteration results.
4. `audit_2026-11-22/CycloProp_Stage2_Audit.md` and the change list: corrected values for sections 7 and 8, including structural factors of safety.
5. The template tables in `docs/research/*_template_tables.md`, the BOM, `risk_register.md` and `build_test_plan.md`, only where the audit does not correct them.

A single fact file (`facts.py`) holds every quoted number with its source. The text generator reads only that file.
A checker scans the finished text for the banned stale values.

## 7. Figure plan

New thesis-style figures are marked **N**; existing project figures are marked **E**. Thesis analogues are given by figure number.

| # | Section | Where | Figure | Source / tool | Thesis analogue |
|---|---|---|---|---|---|
| N1 | 3 | inline | How our rotor makes thrust: the four blades drawn at 12 azimuths with our four-bar pitch, the CFD force vector on each, net force 9° off vertical, downwash | kinematics + `forces_blade*` phase average; matplotlib | 1.1, 1.2 |
| N2 | 5.1 | inline | CFD set-up: domain and boundary conditions, then the mesh (domain, rotor region, one blade O-grid, boundary-layer close-up) | case files and mesh; ParaView / matplotlib | 2.9, 4.2, 4.3 |
| N3 | 5.3 | inline | Flow over one turn: velocity magnitude (top row) and Cp (bottom row) at 4 rotor positions, turn 12 | WSL fields; ParaView or VTK, then matplotlib | 4.10-4.39, 4.15-4.18 |
| N4 | 5.3 | inline | Flow around the rotor: streamlines and vectors showing the wake skew | WSL fields | 2.3, 2.8, 2.10a |
| N5 | 5.3 | inline | Thrust history over 12 turns, turn averages, and the force on each blade over the last 2 turns (4 panels) | `forces_total`, `forces_blade1-4` | 4.9, 4.40-4.43 |
| N6 | 5.1 | inline | Numerical checks: turn-averaged thrust and power for production, finer grid, half time step, 6 outer iterations and wall functions | `history_*.csv`, `post_forces.py` (fixed) | 4.45 |
| N7 | 5.3 | inline | Thrust and shaft power against rpm: CFD points at 1880 and 2284 rpm, bands, governed band 2485-2505 rpm | facts + corrected power | 2.15, 2.11a |
| N8 | 5.3 | inline | Thrust and power against pitch amplitude: CFD at e = 14/15/16 mm (1880 rpm) with the LOM-1 curve | `post_forces.py` on e15/e16/B0; `tools/cyclo/aero.py` | 2.10b, 2.11b |
| N9 | 5.3 | inline / atlas / omit (**user decides**) | Level check: non-dimensional thrust Z = T / (½ρ(ΩR)²·2R·b) against published measured rotors | facts; paper notes | 6.23 |
| N10 | 6 | inline | Four-bar geometry with R, e, crank, rod, ψ, θ labelled at our dimensions | `tools/cyclo/vectoring.py` | 1.4, 1.5 |
| N11 | 6 | inline | Pitch against azimuth (4 blades, with a pure sinusoid of the same amplitude). Top and bottom pitch against eccentricity for several crank lengths, and against crank length for several eccentricities | `vectoring.py`, `kinematics.py` | 3.1-3.4, 5.1 |
| N12 | 6 | inline | Steering: vertical and side thrust against turntable angle at 3-4 rpm values, with the CFD tilt | facts + LOM-1 / CFD direction | 6.17, 6.18 |
| N13 | 2 | inline | Stage 1 to Stage 2: thrust, mass and T/W (v21.2 values; replaces the stale Figures 1 and 2) | facts | Tables 2.1, 2.2 |
| N14 | 10 | inline | T/W against module mass with the 2.5 line, the expected 531.1 g and the mass limit | facts | — |
| A1 | App. D | atlas | Velocity, Cp and vorticity at all 8 quarter-turn positions; start-up turn at 0, ¼, ½, ¾ and 1 turn | WSL fields | 4.5-4.39 |
| A2 | App. D | atlas | CAD front, side, top and iso views | existing renders | 3.5 |
| A3 | App. D | atlas | Blade section: NACA 0015, c 70, spar, PMI foam, CFRP skins, pivot at 25 % chord | drawing 02 + BOM; matplotlib | 3.6, 3.7, 2.14 |
| A4 | App. D | atlas | Mass by subsystem at 531.1 g | v21.2 ledger + facts | Table 2.1 |
| A5 | App. D | atlas | Blade-motion definition used in OpenFOAM (code listing) | case `system/` files | 4.4 |
| A6 | App. D | atlas | Thrust against rpm for e = 12-16 mm (LOM-1 with CFD points) | `aero.py` | 6.19-6.22 |
| A7 | App. D | atlas | Motor current against rpm at the low, central and high power edges, with the rating and rule lines | facts | 5.14 |
| A8 | App. D | atlas | Planned thrust stand with load cells (existing schematic) | existing | 5.15, 5.16 |
| A9 | App. D | atlas | Remaining drawings 02-05, 07, 09 | existing | 5.3, 5.5 |
| E | 1, 3, 4, 6, 7, 8, 9, 10 | inline | Template-required figures: hero CAD, labelled architecture, workflow, CAD vectoring views, control logic, FEA plots (captions corrected per the audit), power and signal flow, exploded view, assembly sequence, drawings 01/06/08 | existing files (check each for stale numbers; redraw if a number is wrong) | 3.5, 5.3-5.5 |

**Existing figures already found stale (25 Nov check), to be redrawn rather than reused:**
- `workflow/w1_methodology_flow.png` shows 505.1 g, T/W 2.937/2.642, "Campbell ≥ 10.2 % at 2480 ± 25", turntable τ ≤ 0.17 N·m and rod ≤ 56 N.
- `workflow/power_signal_flow.png` shows an old selection: Tekko32 45 A, XL330 servo, 9 mm belt 4.5:1, 2290 rpm.
  The current selection is V2812 KV925, BLITZ E55, 2MGT 12 mm 130T belt at 16T/88T (5.5:1), Pololu #5200 + DRV8838, and a hall index.
- `workflow/w5_control_logic.png` shows the governor at 2480 ± 25 rpm, "14.0 mm loaded at 2480 rpm" and "14.55 N at 2480 rpm".
  Now it should be 2495 ± 10 rpm with the watchdog at 2515, the trim gate e_eff 14.0-14.4 mm at 2495 rpm, and 14.58 N at 2485 rpm.

- `v21_1_architecture_callouts.png` has the title "CAD mass 505.1 g".
  Regenerate it from `v21_1_architecture_base.png` with its anchors and labels files, under a corrected title.
  The rod label depends on the open question in section 12.2.

Every other reused image (CAD views, FEA plots, drawings, assembly figures) is opened and checked the same way before use.

**Style.** Consistent fonts. Colour-blind-safe series colours. A perceptual rainbow ("turbo") for speed, diverging maps for Cp and vorticity.
Every caption states the case, rpm and source file. Model predictions are labelled "LOM-1 model" or "2D CFD", never "measured".

## 8. Document structure

1. Title block, team table, section weightage (as in the template), and a contents list (Word field).
2. Sections 1-11 with the template's prompts kept as short lead-ins and our answers below them.
3. Template end pages: Evaluation Rubric and Evaluation Philosophy.
4. Appendices:
   - A: supplementary files list;
   - B: glossary;
   - C: compact evidence matrix;
   - D: figure atlas.

Target: about 40-45 pages of main body and about 20 of appendices.

## 9. Deliverables (all under `C:\CycloProp\report_stage2_fresh\`)

- `Stage2_CycloProp_Report_fresh.docx`: the master. The user opens it in Word, updates the fields and saves the PDF.
- `Stage2_CycloProp_Report_fresh_preview.pdf`: Edge-printed HTML twin, for checking only.
- `figures/`: every figure as PNG at 200 dpi or more, plus the scripts that made it (`scripts/`).
- `facts.py`, `build_report.py`, `check_report.py`, and `SOURCES.md` mapping each number and figure to its source.

## 10. Verification

- `check_report.py` checks three things:
  - no banned stale values;
  - every number in the text matches `facts.py`;
  - every figure is referenced and exists.
- Render the preview PDF pages to PNG and inspect every page.
- Spot-check 10 numbers by hand against the source files.
- State plainly what was not verified, for example Word's own pagination.

## 11. Left to the builder

Exact panel layouts, colour choices within the style rules, the wording of the prose (it must stay within the facts), the appendix ordering, and script structure.

## 12a. Builder check (25 Nov): answers and my calls

**From the audit (follow it):**
- **N6** drops the B0 wall-function run. Audit H07: B0 has no layer cells and no momentum wall function, so it is not a near-wall check.
  N6 shows only statistics, grid (with time step mixed), time step and outer iterations, as in CFD_results_v18 §4.
- **N8** is redrawn: LOM-1 ("tuned low-order model", H05) thrust and power against top pitch amplitude at a **fixed rod length**, with e varied.
  The three screening CFD runs (B0/E15/E16, 109 k-cell mesh, 1880 rpm) appear as separate points labelled with their schedule **and rod length**.
  They are never called an "offset effect" (H08).
  The inline speed sensitivity uses the two production O-grid points (1880 and 2284 rpm).

**My calls (the user can override):**
- **Submission files.** The BOM with cost (including the v21.2 spacer and adhesive rows), the top-8 risks and the test-plan gates go into the report as compact, corrected tables.
  The risks use the corrected list from H15: R2, R39, R1, R4, R27, R15, R17, R21. The gates are corrected to v21.2, with BT-4, BT-8, BT-11 and H22 noted.
  The §10 table points to report sections. Repository files are listed only when they are current (v21.2 STEP, scripts); everything else is "available on request".
  No separate package folder is built, because audit H14 found the promised one missing. Building it is offered as a follow-up.
- **Old values printed inside images.**
  - Drawings: reused, with a **visible** "superseded, see Table 10.x" patch over any stale title-block field (505.1 g, 2480/2490 rpm). The caption says so.
  - FEA plots: reused only with captions that give their run geometry and rpm, stating that the colour-bar maxima belong to those runs and are not the current factors.
  - The text checker cannot read images, so every reused image is listed in `SOURCES.md` with a manual "checked" note.
  - The teammate's v21.3 sheets (`HANDOFF_CAD.md`) can be swapped in if they arrive before the build.
- **Audit-driven content rules.**
  - No "build-ready" or "assemblable" claim while H20 is open: blades into the bonded cage, cartridge, gearmotor mount and axial location. These are stated as open items with planned fixes.
  - Describe the hardware as it is (H19): fixed rods, plain pins.
  - Air density is 1.20 kg/m³ (H11). The 3D factors are an assumption (H12).
  - Maker data as in H16: Pololu 1.0 kg·cm and 11 g; T-Motor 1.16 A no-load and 78.6 g.
  - Availability is stated as quoted or unquoted (H17). Pulley locking is an open item (H18).
  - §11.1 declares every AI tool used (Claude and ChatGPT, H13). The six team checks are left for the team to record before signing.

## 12b. User answers (25 Nov 2026), design APPROVED ("Approve and start")

- **Structures.** "Honest status, no new FEA".
  §7 reports what stands (spar fatigue 2.52, bearings), marks the rest "not established, re-run before build", and labels the audit's numbers as estimates.
- **Mass basis.** "All three fixes: 534.0 g". Equal crank pins, 2.0 mm QI rods and iglidur X bushings are adopted and booked:
  - about 534.0 g, low-edge T/W 2.510, 2.1 g spare;
  - assumes the 2.02 g balance masses go, to be confirmed by a balance check;
  - the drawings and CAD still show 1.5 mm rods and unequal pins until the CAD is updated, and this is disclosed.
  Exact values are recomputed in `facts.py` with the method of `cad/v21_2/checks/fixes_2026_11_25.py` §4 and `values_v21_2.py`.
- **Level check N9.** "Inline, all values".
  Our points, the UMD quad and twin measurements (paper notes), and the thesis's quoted values (about 1.0 for the ±45° all-terrain rotor, 0.8-0.9 for its prototype).
  The gaps are explained as a level check, not validation.

## 12. Open questions for the user (answered, see 12b)

0. **Structural scope** (builder check, most important).
   The audit lists re-runs the report cannot do without: crank, crank pin, root foam, insert, frame, rotor modes, limit speed, shaft.
   - Either §7 reports the honest status: established results, "not established, re-run before build", and the audit's screening estimates labelled as estimates.
   - Or structural re-runs start now, in parallel sessions, which adds days.


1. **N9, the level check.** Our design gives Z ≈ 0.54 in 3D (0.57 in 2D) at 2284 rpm.
   Published measured MAV rotors give about 0.64 (UMD quad rotor, 4 blades, ±40°, 1800 rpm, from our paper notes) and about 0.41 (UMD twin rotor).
   The thesis quotes about 1.0 for the ±45° all-terrain rotor and about 0.8-0.9 for its own prototype.
   Include it inline, in the atlas only, or not at all?
2. **Mass basis.** Actuator option A makes the crank pins equal, but their mass is not yet booked.
   Which design state should the report describe?
   - 531.1 g, with T/W 2.800 / 2.523 and the pins, rods and bushings disclosed as follow-ups.
   - The fixes as adopted: 2.0 mm rods, iglidur X, equal pins. CHANGES.md section 9 gives 534.0 g, low edge 2.510, 2.1 g spare.
