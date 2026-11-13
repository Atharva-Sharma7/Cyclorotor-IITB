# Hand-over: Stage 2 report, first full draft

Date: 2026-11-12, ≈ 20:15. Session: report-draft. Nothing outside `docs/report/` and this file was written.

## Files
| File | Content |
|---|---|
| `docs/report/Stage2_report.md` | Draft v0.1: title page (placeholders), executive summary with headline table, compliance and deliverable map, Chapters 1–13 (ordered by the evaluation criteria), numbered references from `paper_library.bib`, Appendices A–F |
| `docs/report/consistency_issues.md` | 23 issues C-1…C-23 between source documents (5 resolved by the evening revisions, 18 open) |
| `docs/report/Stage2_report_draft.pdf` | 32 A4 pages, 15 figures, page-numbered footer |
| `docs/report/build_pdf.py` | No pandoc on this machine: markdown-it-py → HTML → headless Chrome → page numbers via matplotlib + pypdf. `python docs/report/build_pdf.py` (≈ 10 s, light CPU) |
| `docs/report/figures/make_report_figs.py` + `r1_thrust_band.png`, `r2_tw_vs_mass.png`, `r3_campbell.png` | New report figures from existing numbers only (thrust band vs rpm, T/W vs mass, Campbell from `campbell_v16_core6.csv`) |
| `docs/report/Stage2_report_draft.html` | Intermediate file of the PDF build (regenerated each build) |

## Headline numbers used
- 12 N rated at ≈ 2290 rpm (screening CFD, k_T 0.97); 3D band 11.8–12.3 N (k_T 0.95–0.99), 10.0–12.4 N (k_T 0.80–1.00); LOM-1 11.8–13.5 N. 10 N reached at 2050–2300 rpm across the whole band.
- Mass 476.7 g (BOM rev. 2 v19 projection) → **T/W 2.57 at 12 N**; as-built estimate 491.2 g → 2.49. Band 2.49–2.57.
- Shaft power 223 W (band 202–364 W). Vectoring 360°, φ_T = ε + φ₀, φ₀ ∈ [−5°, +22°].
- Cost: prototype Rs 61,229; 5-off Rs 32,602 per module; test phase ≈ Rs 2.2 lakh.

## Placeholders `[[PENDING: …]]` (listed in report Appendix D)
None of the three in-progress files existed at 20:15:
- `CFD_results_v18.md` → exec summary rows (thrust, power), §2.4, §2.5, §4.3, §7.3.
- `FEA_report_v19_netload.md` → §6.5.
- `cad_v19_report.md` → exec summary mass row, §1.3, §3.3, §4.3, §10.4.
Update the numbers, then run `python docs/report/figures/make_report_figs.py` (if the masses change, edit `pts` in it) and `python docs/report/build_pdf.py`.

## Findings that other owners should act on
1. **C-10 (watch, CFD):** `docs/research/figures/cfd_v18/f1–f4` already exist and were drawn from the spin-up revolution. f3 shows ≈ 6 N (3D) at 2284 rpm. They are not used. If the converged wall-resolved thrust is anywhere near that, the rated speed, power, drive and vibration margins all change. Check the first converged number against 12 N first.
2. **C-2 (mass, risk, test plan):** `risk_register.md` v1.1 (R1, §1) and `build_test_plan.md` v1.1 (scope, A2) say the as-built module is ≈ 478–482 g (T/W 2.54–2.56). `mass_ledger_v18.md` rev. 2 itemises ≈ 491.2 g (T/W 2.49), i.e. 1.7 g over the limit. The register/plan used the revision-1 ledger figure.
3. **C-9 (CFD):** the CFD results use k_T 0.95–0.99; the methodology says carry 0.80–1.00 at this scale. The report quotes both. The production CFD report should state its band.
4. **C-15 (structures):** in `campbell_v16_core6.csv`, 2P crosses the two lowest stationary cage images (≈ 66–72 Hz) between ≈ 2050 and 2290 rpm. Part 3 reports only 1P/4P margins.
5. **C-4, C-5, C-16 (drivetrain file only):** `component_selection.md` still has the 6/12 kg·cm servo demand, "≈ 90° ahead of the eccentric" for the thrust offset (would mis-point a controller by 90°), and belt SF 1.85/1.35 in §0 vs 1.95/1.43 in §2.6.
6. Minor: B0 thrust 8.36/8.38/8.40 N; E15 twice in the CFD table; spar stress 83/99/102 MPa; duplicate .bib entries (0211=0311, 0215=0411); `design_recommendation.md` §2/§7 superseded values unmarked.

## Still to do on the report
- Fill the placeholders; team names and title page.
- References [10]–[12], [14]–[20] are listed but not all cited in the text; cite or drop.
- Decide on the mass action or a 12.5 N rating (T/W 2.59 at 491 g) and reflect it in Ch. 4 and 13.
- Proofread against the final sources; confirm page limit with the organisers.

---
# Update ≈ 21:00: official Word template filled (peer request)

## Files (all under docs/report/; the template in the project root was only read)
| File | Content |
|---|---|
| `Stage2_CycloProp_Report.docx` | Copy of the official template, styles/headings/31 tables/section order kept; every table and every "Insert … here" cell/text box filled |
| `Stage2_CycloProp_Report.pdf` | Word (COM) export: **38 pages, 90 embedded images incl. header/footer banners**; every page checked visually |
| `fill_template.py` | Re-runnable generator. Looks up sibling figures at run time and parses `template_tables_traceability.md` (tables 7, 8, 24, 25, 26, 27, team ID/name) and `research/kinematics_template_tables.md` §6.8 (table 16). Re-run after inputs change: `python docs/report/fill_template.py && python docs/report/export_pdf_word.py` (~1 min, Word must be installed; light CPU) |
| `export_pdf_word.py` | Headless Word export, prints page count |
| `figures/make_template_figs.py` → `r4_power_band`, `r5_power_signal`, `r6_linkage_layout` (pitch range +45.70/−27.13° reproduced), `r7_assembly_sequence` | New figures for template slots nobody else owns |
| `template_pending.md` | Auto-generated list of the `[[PENDING]]` markers left in the docx (43 markers, 24 distinct) |

## Inputs used
FEA_report_v19_netload.md (bearing span 50 mm, shaft 69/119 MPa, **eccentricity runaway → slot 10–16 mm, pre-set 10.7 mm, rpm limit 2400**), figures/fea_v19, figures/workflow/w1–w5, kinematics_template_tables.md, DFMA_template_tables.md + bom-manufacturing rev. 3 (mass plan L1–L8: 498.6 → 466.4 g, T/W 2.62), template_tables_traceability.md (team VAYU CRAFT / TM-68617291604 taken from there — confirm).

## Still pending (re-run the script when they land)
- CFD_results_v18.md: thrust/power/GCI numbers in exec table, aero tables 12–14, and the production thrust/power and field plots (figures/cfd_v18 current files are spin-up data and are deliberately not used).
- CAD v19: labelled architecture render (v18 iso used as fallback, no marker shown — replace), exploded view, dimensioned drawings (cad/drawings/), v19 mass.
- FEA contour images + per-component stress table (figures/fea_template/ was empty).
- Stage 1 report: Stage 1 column of tables 5/6 and a check of tables 7/8. Submission date, signature.

## Inconsistencies inside the docx to resolve (owners)
- Mass/T/W headline: exec/requirements tables use the bom-manufacturing rev. 3 plan (466.4 g target, T/W 2.62 with L1–L8; 498.6 g / 2.45 without). Table 25 (parsed from template_tables_traceability.md) still uses 476.7 g / 2.57 and 491.2 g / 2.49 as reference. Pick one story once CAD v19 decides on L1–L8.
- Eccentric-pin stress: table 19 uses ≈ 130 MPa (risk register, scaled design value); table 25 (traceability) says ≈ 73 MPa.
- Actuator margin: table 15/21 use 10.3× (5.1× with SF 2) from kinematics_template_tables; component_selection.md still says 3.4× / 1.7×.

---
# Update ≈ 21:30: team details, Stage 1 column, render frames, supplementary appendix
- Cover table: Team ID TM-68617291604, Team Name VAYU CRAFT, Date `[[date]]`, Design Name/Version "CycloProp module v19". Declaration table: Team ID, signature cell **blank** (hand signature), Date `[[date]]`. No e-mail or leader name anywhere in the report.
- **Stage 1 column of tables 5/6 filled from the Stage 1 report** (`Grand Challenge … TM-68617291604.docx`, CycloDrone-M1: Ø150 × 280, 3 × NACA 0012 c 50, ±20° sinusoidal, 4000 rpm, 11.4 N, 158.8/196.6 W, 239 g, T/W 4.87, ~270 KV 55 g motor, linear actuator), each cell tagged [S1 §x]. Tables 7/8 still come from `template_tables_traceability.md`, whose "Stage 1" rows describe the v14 model, not CycloDrone-M1 → marked `[[PENDING: realign with the Stage 1 report — stage1_vs_stage2.md]]`. `stage1_vs_stage2.md` and `figures/evolution/` did not exist yet; add them to `fill_template.py` when they land. Stage 1 visual style not copied (template styles kept).
- Empty labelled figure frames (grey, fixed size) for: "Rendered isometric view of module v19" (§3) and "Still from the thrust-vectoring animation" (§6). Viewport screenshots, plots and diagrams remain images; a v19 iso image (`docs/research/figures/v19_iso*.png`) is now picked up automatically for Figure 1.
- New "Supplementary Files (Appendix)" block before the Design Integrity Declaration, listing the `VAYU_CRAFT_TM-68617291604_Stage2/` layout (folders 00–11). The folder itself is not created.
- C-10 closed: not a result; awaiting the converged run.
- PDF now **41 pages**; docx has the 31 template tables + 2 frame tables.
- **Template file mtime (20:25:40):** not caused by this session. My first access was a read-only python-docx dump and an unzip to the scratchpad at ≈ 20:29. This session never wrote to the root template and has no pre-20:25 copy to restore from. A OneDrive sync or another session's process is the likely cause.

---
# Update ≈ 22:00: CAD v19 numbers
CAD v19 headline is now in the Word report: 465.5 g (434.7 + 30.8), rotating 198.7 g, 61 solids, T/W 2.63 at 12 N (2.5 at 11.41 N; 24 g margin). Pitch +45.70/−27.13° (e 14, operating) and +34.25/−19.43° (e 10.7, static). Bearings 50 mm apart in a 55 mm cartridge; slotted Al insert e 10–16 mm. The old 481/476.7/2.54/2.57 figures are gone from the PDF, and table 25's T/W row is overridden after the traceability parse. Still pending from cad-v19: collision sweep, cad_v19_report.md, drawings, screenshots. PDF 41 pages.

---
# Update ≈ 22:15: v19 mass not yet on disk
The 465.5 g / T/W 2.63 figures in the Word report now carry a highlighted `[[v19 verify]]` marker (10 places in the PDF). The on-disk `cad/cyclorotor_v19_mass_breakdown.csv` is still the pre-cut version (484.4 g per cad-v19) and `cad_v19_report.md` does not exist yet. `fill_template.py` checks this at run time and drops the markers by itself once two things hold: the CSV sums to 465.5 ± 0.2 g, and `docs/research/cad_v19_report.md` exists. After cad-v19 re-exports, re-run `python docs/report/fill_template.py && python docs/report/export_pdf_word.py`.

---
# Update ≈ 22:45: v19 verified, CAD evidence inserted
- `[[v19 verify]]` markers are gone. The script now reads `MODULE_TOTAL_g` from `cad/cyclorotor_v19_mass_breakdown.csv` (465.5) and checks that `cad_v19_report.md` exists.
- CAD images inserted:
  - v19_iso (architecture, Figure 1);
  - v19_pitch_mechanism (beside the linkage layout, §6);
  - v19_vectoring_0/90/180/270 (vectoring cell, §6);
  - v19_exploded (assembly, §9).
- Drawings: the first page of each of the nine PDFs is rendered to `docs/report/figures/drawings/*.png` (220 dpi, pypdfium2).
  - Embedded after the §10 build-readiness statement: 01 GA (full width), 02 blade + 06 turntable insert, 05 crank/rod + 08 bearing cartridge, 09 parts list.
  - All nine are listed in the build-package table. The "Final CAD assembly" row now cites the v19 files and `cad_v19_report.md`.
- Exec reason (1) now cites v19: 61 solids, 0 collisions in every sweep.
- The PDF is now **45 pages** with 120 embedded images. 24 `[[PENDING]]` remain:
  - production CFD;
  - FEA contour images;
  - the Stage 1 realignment of tables 7/8;
  - `[[date]]`;
  - the two render/animation frames.

---
# Update ≈ 22:30: review round 1 applied (Tier A, Tier B and the number corrections)

## Files
- `docs/report/fill_template.py` has been **rewritten (version 2)**. The v1 script is kept in this session's scratchpad.
  - Mass, rotating mass, solid count, T/W, T/W-2.5 thrust, margin and electronics mass are read from the **newest** `cad/cyclorotor_v*_mass_breakdown.csv` (its `MODULE_TOTAL_g` row) and the matching `cad_v*_report.md`.
  - Prototype and 5-off cost are read from the TOTAL row of the newest `docs/research/BOM_v*.csv`.
  - **CAD v20 = one re-run:**
    ```
    python docs/report/fill_template.py && python docs/report/export_pdf_word.py
    ```
    The `[[PENDING: CAD v20 mass]]` notes drop out automatically once a v20 CSV exists.
- `docs/report/export_pdf_word.py` now takes optional `src dst` arguments.
- `Stage2_CycloProp_Report.docx` / `.pdf`: **46 pages**, 136 embedded images, 28 numbered figures. Every page was checked as an image.

## What changed (per review item)
- **A1.** Section 2 now opens with the Stage 1 re-evaluation paragraph (5.6–5.8 N, 1.4 GPa spar, equal-thrust comparison, T/W ≤ 2.37–2.49) and figure e2. Figure e3 follows Table 6. Tables 5/6/7/8 are parsed from `template_tables_traceability.md` (§h, Table 7, Table 8).
  - The e2 caption notes that its Stage 2 bars show the earlier v19 projection (476.7 g / 2.57). **The figure owner should regenerate e2 with 465.5 g / 2.63.**
- **A2.** No stale placeholders are left. The supplementary-files list, build package, CAD v19 and drawings are all cited as done. The remaining markers are listed below.
- **A3.** The AI/CAE table is written by the script in the past tense:
  - `pytest` 44 passed, re-run 12 Nov 2026 21:33 IST;
  - CAD audits, FEA method checks;
  - the independent 52-number review and its 10 corrections;
  - the consistency log.
  It no longer claims that the team verified anything, and it has no "to do" list.
- **A4.** One thrust band, used everywhere: central 12.1 N (k_T 0.97); literature band 11.8–12.3 N; conservative band 10.0–12.4 N. The value 11.7 is gone. A text-substitution layer (`CORR`) normalises the parsed owner tables as well.
- **A5.** The "Verification checks" row states what was done, the validation route (LOM-1 calibrated ±5 % on measured rotors), why no 2D validation case was run, and that BT-7 is the physical validation.
- **B1.** Actuator: 0.195 N·m design value at 2400 rpm, 10.3× margin (5.1× with SF 2), everywhere; 0.139 N·m is quoted only "at rated".
- **B2.** Crank and pins now use the final-geometry FEA everywhere:
  - crank: Goodman 1.6;
  - Ø3 crank pin: 2.4;
  - eccentric pin with insert: 50 MPa, FOS 8.0.
  Table 19 is parsed from `FEA_template_tables.md` §2 (all 14 rows).
- **B3.** Cost is Rs 63,529 / 33,942 from `BOM_v19.csv` everywhere.
- **B4.** Envelope is 331.8 × 307.0 × 435.0 mm (v19).
- **B5.** L1 is stated as re-checked in the final FEA (blade FOS 8.9, twist 0.58°, Campbell). The floor without L1 is 483.6 g (T/W 2.53).
- **B6.** Figures:
  - Figure 1 is `v19_architecture_callouts` at full width; the render frame follows it.
  - The workflow figure is a full-width paragraph above table 10.
  - w4 (with the four CAD turntable views) and w5 (control logic, full width after table 16) are now separate figures.
  - The assembly sequence is full width.
  - The FEA wireframes are replaced by six fea_template contours plus the Campbell and e_eff figures, placed after table 19.
  - Added: v19_asm_01–07, v19_section_drive, and the BOM waterfall and cost charts.
  - Power/signal flow is `workflow/power_signal_flow.png`.
- **B7.** Column widths are set for tables 3–9, 13, 15, 16, 18–20, 22–27. Template header typos are fixed ("Reaso n", "Uni t", "FO S", "Mater ial", "M a s s", "Key Ratin g"), and the PDF-conversion right indents that squeezed header text are removed.
- **C1–C10.**
  - Six FEA changes, consistently.
  - Electronics mass is 33.8 g from the CSV.
  - Belt SF 1.95 / 1.43.
  - Turntable speed 123 °/s under load, 0.78 s for 90°.
  - The "2.89 at 13.2 N" figure is dropped.
  - B0 is 8.40 N and E16 is 9.49 N; "2290 (2284 in the CFD scaling)".
  - The executive paragraph covers the major changes and the confidence levels.
  - The v19 ledger check (465.43 vs 465.5 g) is added.
  - References added: Stage 1 report, OpenFOAM, CalculiX, Gmsh and Migliore.
- **New material:** the frame-stiffness finding (struts plus motor pad, pre-set 11.3 mm, fold 2630 rpm, adopted for v20), the 2P crossing, the lower-spider boss doubler, and the lower-plate core. These appear in the executive summary, §4, §6 and §7.

## Remaining `[[PENDING]]` (25 markers; full list in `docs/report/template_pending.md`)
- CFD v18 production values, GCI / time-step study, flow-field plots, and production thrust/power vs rpm (19 markers).
- CAD v20 mass (3; these drop out automatically).
- Organiser confirmation of the battery boundary (1).
- `[[date]]` (cover and declaration), the blank signature cell, and the two empty render/animation frames.

## For the team to confirm before signing (not in the report)
1. Visual review of the CAD in AutoCAD by a team member (model, v19 changes, drawings).
2. Check the cited papers against their PDFs. Some entries rest on abstracts or snippets ([S]/[ABS]).
3. Confirm the datasheet values marked [S]/[HYP] (motor Ri, XL330 stall current, Gates rating, igus p·v, prices).
4. Read the AI-use row (Table 27). If the team did its own reviews, add them there; the report currently claims only the automated and AI-review checks.
5. Ask the organisers whether the ESC, controller and battery count in the module mass.
6. Fill `[[date]]` and sign at freeze.

## Note for other owners
`template_tables_traceability.md` still has older numbers in its own text: "≈ 7×" margin, 1306 h bearings, 136 °/s, the four-change count, "[[CFD v18]]". The report corrects these on the fly through `CORR`, but the source file is unchanged.

---
# Update ≈ 00:30 (13 Nov): final-text and formatting pass (version 3)

## Files
- `docs/report/fill_template.py` (content) and `docs/report/report_lib.py` (helpers, data loaders, finishing pass).
- `docs/report/export_pdf_word.py` now opens the docx in hidden Word, updates the contents list and the page fields, saves, and exports the PDF.
- Re-run with:
  ```
  python docs/report/fill_template.py && python docs/report/export_pdf_word.py
  ```
- The report and PDF are **42 pages**. All 42 were rendered to PNG and inspected.

## Applied
1. **No placeholders or version chatter in the text.** The only `[[date]]` left is in the cover and declaration cells. The design is called "CycloProp module" with design name "CycloProp-M2". The CAD revision appears in the cover table and the drawing list; file paths in the evidence columns still contain v19/v20.
2. **Tone.** Strengths first, and each change is phrased as "analysis showed … so …". I wrote my own tables 5–8, 19, 24, 25 and 27 so that parsed owner text could not reintroduce negative wording. **Every number is unchanged from its source file.**
3. **Simple words.** Short sentences, and terms are explained on first use. Appendix B is the glossary.
4. **Evidence.** Figures are referenced in the text (⟦fig:…⟧ tokens are resolved after numbering). Appendix C is the evidence matrix, built as real tables from `evidence_matrix.md`; rows that are superseded or not yet available are dropped automatically.
5. **Formatting.**
   - Contents list (TOC field, updated at export) and "Page X of Y" in the footer.
   - Body text justified.
   - Fixed column widths; header rows repeat across pages; rows do not split.
   - Headings keep with the next paragraph.
   - The template's 18 next-page section breaks are turned into continuous breaks, which removed the half-empty pages (46 → 42).
6. Stage 1 → Stage 2 is framed constructively, with the quantified evidence kept.

## Live data (picked up automatically)
- CAD **v20**: 474.7 g, T/W 2.58, 72 solids, read from `cad/cyclorotor_v20_mass_breakdown.csv`.
- Cost Rs 66,709 / 35,372 from `BOM_v20.csv`.
- Envelope 331.8 × 312.5 × 440.6 mm, taken from the v20 drawing.
- Drawings: the newest set (`CycloDrone-M2_RevV20_*`).

## Still to come (also listed in `docs/report/template_pending.md`; never shown in the report)
- **Production CFD** (`CFD_results_v18.md`): the script does **not** parse it. §5 (tables 12–14 and the figures) needs a short manual edit in `fill_template.py` once the numbers are final. Until then §5 presents the completed screening analysis.
- Submission date (`[[date]]`, two cells) and the hand signature.
- Photo-realistic render: place it at `docs/research/figures/renders/iso.png` and it is inserted automatically. There are no empty frames any more.
- Optional animation still: `docs/research/figures/renders/vectoring_still.png`.

## Open question sent to the coordinator
The drawings' title block says **"CycloDrone-M2"**, but the direction says "CycloProp-M2". The name is one constant, `DESIGN`, in `fill_template.py`.

---
# Update ≈ 01:00: design name and margins
- The design name is **CycloDrone-M2** everywhere (`DESIGN` constant). "CycloProp" now appears only as the challenge name and in file names.
- The **design point lives in one place**: the `DP` block at the top of `fill_template.py`.
  - It is overridden automatically by **`docs/research/design_point.json`** when that file exists. Requested keys: T_rated_N, rpm_rated, P_shaft_W, P_elec_W, T_lit_band_N, T_cons_band_N, T_central_N, rpm_for_10N, rpm_limit, motor_phase_A, motor_peak_A, motor_throttle_pct, servo_torque_Nm, servo_avail_Nm, source.
  - T/W = T_rated ÷ (CAD mass × g).
  - Design-point text uses «T»/«RPM»/«PS»/«PE»/… tokens. FEA load cases keep their analysed 2290 rpm.
- **Margins:**
  - New "Requirement and design margins" table in the executive summary covering thrust, T/W, mass limit, shaft and crank FOS, blade, motor current and throttle, servo torque, bearing life, 4P separation and the offset-growth limit speed.
  - New "Margin" column in requirements table 9.
  - Margin percentages also appear in the executive text, executive table and table 25.
- **Current values:** 12 N / 2290 rpm → T/W 2.58 (+3 %). These are the honest current numbers; the T/W margin rises automatically when `design_point.json` lands.
- Not yet driven by DP: motor/servo values inside the powertrain tables (tables 20/21) and §8 text, and the CFD-derived power band (202–364 W). Update these by hand if the study changes them.
- PDF: 44 pages.
- **≈ 01:15:** `design_point.json` is read **only when `"status": "final"`**; a provisional file is ignored. Until the final file arrives, the executive text no longer headlines T/W ("rated at 12 N; the requirement margins are listed in the table below"). The margins table and all design-point text update from the final file in one re-run:
  ```
  python docs/report/fill_template.py && python docs/report/export_pdf_word.py
  ```

---
# Update ≈ 02:00: ready for CAD v21
- **Mass, T/W and solid count** come from the newest `cad/cyclorotor_v*_mass_breakdown.csv` that has a `MODULE_TOTAL_g` row. The cover reads "CycloDrone-M2, CAD revision v<newest>", so it shows v21 automatically.
- **Drawings** come from the newest official set `CycloDrone-M2_RevV<n>_0x_*.pdf`, found in `cad/drawings/` or in its `CycloDrone-M2_RevV<n>/` subfolder. Revision v21 is preferred; otherwise the newest earlier revision is used, with a note in `template_pending.md`. The PNGs are re-rendered whenever a PDF is newer.
- **Envelope** is parsed from `cad_v<n>_report.md` ("envelope **a × b × c mm**"), with the newest known value as fallback.
- `design_point.json` is still ignored while it is provisional. **At ≈ 08:15, run:**
  ```
  python docs/report/fill_template.py && python docs/report/export_pdf_word.py
  ```
- **≈ 04:30:** nothing had been cut off. As a precaution, CAD, BOM and drawing revisions are now parsed as decimals (v21.1 > v21; printed as written), so CAD v21.1 is picked up by the same re-run. The current build already reads CAD v21 (477.4 g), `BOM_v21.csv` (Rs 69,909) and the RevV21 drawings. The envelope falls back to the v20 value until `cad_v21_report.md` states one. The PDF was not re-exported; the export waits for the final design point and the CFD.
- **≈ 04:40, for the 08:15 final pass:** CAD v21 (`cad_v21_report.md` §2) changes values that are **hard-written** in the report text. They need a manual edit in `fill_template.py` together with the final `design_point.json` and CFD:
  - rated speed / limit 2290 / 2400 → **2400 / 2420**;
  - shaft 15 × 13 → **15 × 11.5** (FOS 2.33 at peak);
  - crank 10 × 4 → **10 × 4.5** (Goodman 1.64);
  - spar 8 × 6 → **8 × 6.4**, crank-spar joint bonded **and pinned**;
  - ESC Tekko32 → **iFlight BLITZ E55** (55 A, 5.7 g);
  - static pre-set 11.3 → **12.0 mm** (pitch +38.51 / −22.44° static);
  - crank pin Ø4 and 684ZZ rod bearings;
  - 73 solids; envelope 331.8 × 312.5 × 441.1.

  Already automatic: mass, solid count, envelope, drawings, BOM, and the ESC mass from the CSV. FEA figures and tables 17/19 still describe the v19/v20-final FEA (FEA_template_tables.md) until the FEA owner publishes v21 numbers.

## Update 13 Nov, final-design text (report-draft)
- `fill_template.py` rewritten for the final design: production CFD (wall-resolved, 248 k cells; GCI worded as "medium-mesh grid study in progress"), Pololu #5198 actuator, iFlight E55, 16T/88T 5.5 : 1, 61804, Ø4 pins, new margins table, FEA rows from design_margin_study §9.3, cfd_v18 figures.
- Hardware numbers are now tokens read from `design_point.json` (shaft, span, belt width, rpm, pre-set, fold speed, torque, currents, ESC %, belt SF, actuator margin, upper-boss p99). The JSON went final at 2490 rpm / 501.4 g, so the report says T/W 2.99 (design) and 2.69 (conservative bound).
- Until the CAD v21.1 mass CSV exists, the module mass is the JSON `mass_g`.
- Still the 2445 rpm / span-50 values (from §9.3, no 2490 rerun found yet): shaft 3.68, L10 5699 h / s0 4.12, spar 2.16, crank 1.58, pins 3.59 / 5.09, insert 1.93, rods 3.07, struts 2.25. Asked the coordinator.
- Evidence matrix row K8 still describes the XL330 check (evidence_matrix.md); needs a Pololu row from whoever owns it.
- Scratch preview builds: `CYCLO_OUT=<path> python docs/report/fill_template.py`. Final run when CAD v21.1 lands: `python docs/report/fill_template.py && python docs/report/export_pdf_word.py`.
- 13 Nov, later: per-part rows now use design_margin_study §9.3 revision 4 at 2490 rpm, kept in one dict `S93` at the top of fill_template.py: shaft 3.06 / 3.72, L10 10 050 h / s0 5.01, spar 2.08, skin 3.75, lower boss 3.32, crank 1.52, pins 3.46 / 4.91, insert 1.86, rods 2.96, struts 2.25, belt SF 1.96 / 1.57, vibration 10.3 %. The upper spider boss reads "refined sub-model in progress" until FEA reports. Scratch preview checked: no old 2445-set numbers left, no unfilled tokens. Final export still waits for the CAD v21.1 CSV, drawings and figures.
- 13 Nov, CAD v21.1: report reads cad/cyclorotor_v21_1_mass_breakdown.csv (504.5 g, 74 solids), cad_v21_1_report.md (envelope 331.8 × 312.5 × 465.6), drawings RevV21.1 (9 sheets) and figures v21_1_* (architecture, pitch mechanism, vectoring, exploded, asm 1–7, section drive). report_lib.Ver now accepts "21_1" file names (`.tag` gives the file form). Upper spider boss closed: 2.6 worst case / 4.9 bonded (FEA_template_tables.md). Tall figures are capped at 6.6 in (MAX_PIC_H). Draft build + Word PDF in the scratchpad: 50 pages, layout checked. Final run waits for design_point.json at 504.5 g and BOM v21.1.
- 13 Nov, final build: Stage2_CycloProp_Report.docx + .pdf, 48 pages (Word export). CAD v21.1 501.6 g, T/W 2.986 / 2.687 (design_point.json), BOM_v21_1.csv Rs 78,270. report_lib: BOM_v21_1 file names read; v19-era SUBS retired; tall figures capped. fill_template: table headers flagged by text (not position); empty spacer paragraphs glued so headings and header stubs stay with their tables. Every page rendered and checked.
- Open, in evidence_matrix.md (not changed by this session): F3 and the mass-bookkeeping row still say 504.5 g; K8 still describes the XL330 check; section titles say "v19/v20 trail". Cover date and signature are left for the team.
- 13 Nov, review round 2 applied (docs/report/review_round2.md): Appendix C rebuilt from the 09:20 evidence matrix (C.1–C.8 numbering, to-do wording rewritten, history rows kept as history); T/W printed 2.986 / 2.687 everywhere; margins truncated one decimal (pctt); motor current against the 0.6/0.8 × 41.4 A rules; fold +8.8 % vs 2739 rpm; §3 T/W row states the 2.75 miss at the low edge; shaft/spar stress matches the FOS; spar 8 × 6.4; cartridge 77 mm; refs 5/12/15/16 current; PAPER tags → numbers; [[FILL: …]] yellow fields for date and signature; appendices moved after the rubric; Bearings/Controller in the component table; header stubs merged into their body tables; r5 (power/signal) and r7 (assembly) regenerated, r9 = 7 CAD assembly steps on one grid; drawings 06 and 08 one per half page. PDF 47 pages, every page rendered and checked.
- Stale figures owned elsewhere: kinematics — evolution/e2, e3; workflow/w1, w3, w5. CFD — cfd_v18/f3, f5 (rated marker at 2284). FEA — fea_template/eeff_final.png (v19 offset plot), v20_cage_vm.png (15 × 13 shaft; caption now says method run). CAD — drawing 09 note "T/W at 12 N 2.44"; small callout text in v21_1_architecture_callouts.png and v21_1_section_drive.png.
- 13 Nov, final rebuild with every owner figure (CAD 3/21/drawing 09, CFD f3/f5, FEA eeff/cage, kinematics e2/e3/w1/w3/w5): 49 pages. Cage plot has its own figure with the FEA-supplied caption. §6.1 control row now 14.7 N at 2490 rpm. Appendix sub-headings keep with their tables; verification table widths widened. Text scan clean (2.99, 2.69, 504.5, Tekko, MR85, 4.5 : 1, placeholders: 0; XL330 and 6802 only in history rows and the FEA design-change sentence).
- 13 Nov, judge-review precision pass (scratch build only, 47 pages; final export held): "Met/high/conservative bound/exact" → "predicted to meet (CFD/FEA)", "verified by …", "lower edge of the modelled uncertainty band", "linkage geometry verified (numerical symmetry)" + BT-8 for physical steering, "≈ 4 Hz (small-amplitude, ±5°)"; motor "selected; continuous rating by BT-11" + fallback (shroud / XING2 3110 / 2470 rpm) in §8; motor currents and margins from design_point.json (motor_phase_A_exact); LOM-1 vs CFD table (CFD_results_v18.md §3.5, parsed) in §5; cage caption gives both criteria; explicit table widths; r6 labels enlarged; gaps reduced. LibreOffice is not installed on Windows or in WSL, so no LO render was possible.
- 13 Nov, reviewer rules applied (scratch build, 49 pages; final export held): one "Open items and how each is closed" table (OPEN list in fill_template.py, 10 items) at the end of §1 and again in §10, same wording; motor = "Selected; thermal capability pending test BT-11 (risk open)", fallback described as a plan, not closure; §5 verification (numerics) separated from validation (FM level check only; absolute values by BT-7). design_point.json at 09:58 now gives T/W 2.984 / 2.685, which the text follows; figure e2 (kinematics) and drawing 09 (CAD) still print 2.986 / 2.687. risk_register.md is not mine: its wording should match the OPEN table.
- 13 Nov, kinematics inputs (scratch build, 52 pages; final export held for FEA): T/W 2.984 / 2.685 and rpm-for-10N 1976–2191 read from design_point.json; actuator Pololu #5200 380:1 everywhere (2.1× on max-efficiency torque, 5.7× instantaneous; stall not used; 0.93 / 1.81 s steps; 3.2 Hz ±5°; 20 670 counts/turn; drop-in for the #5198 in CAD); 10⁻¹² symmetry = ideal rigid model only; direction budget ±0.54° mechanism / ±1.14° RSS (±2.11° worst) with φ₀ calibrated; §5 adds the model-roles table (CFD_template_tables §3a), verification/validation-labelled comparison and confidence text, and figure s6 (coupled thrust). r5/r7 show #5200. Stale in Appendix C (evidence_matrix.md, not mine): F1 "10 N at 1953–2166", F3 "T/W 2.986 / 2.687", F14 "#5198 … 7.7×". Half-empty pages remain at 7, 19, 22, 33, 39 (to tidy in the final build).
- 13 Nov, final-geometry FEA pre-staged (scratch build, 53 pages): spar 2.02 root / 2.29 span (4.05 vs 300), fatigue 5.1; crank arm ≥ 4.2, 2.47 at 0.25 mm, 1.63 at the singular pin-exit edge (1.52 retired); crank pin 2.95; Campbell 10.3 % verified on v21.1; motor fallback ladder (shroud → V3115 534 g T/W 2.52/2.80 → speed cap, < 2.5 below ≈ 24.1 A) as a plan; spar plug and crank chamfer listed as recommended improvements, not counted; cage caption carries the 150 / 300 MPa criteria line. Waiting for the loop result and ping for the final rebuild. FEA stress figures are still the v19/v20 runs (no final-geometry images in figures/fea_template).
- 13 Nov 12:xx, compliance audit fixes pre-staged (scratch build, 54 pages): design point 2480 rpm / 505.1 g / T/W 2.937 / 2.642 / 83 solids all from design_point.json and the rev-6 CSV; ESC, throttle, belt, vibration (10.2 % over 2455–2505), fold (+9.2 % vs 2728) and actuator (0.0424 N·m, 2.1× max-efficiency, 11.5× stall ref) margins computed from the JSON; new margins row "mass for the 2.625 floor ≤ 508.5 g, margin 3.4 g"; Campbell stated as done on CAD v21.1 rev 6; spar root plug counted (2.28, fatigue 5.05), crank chamfer no credit; §10 now has "Top 8 risks by residual score" (parsed from risk_register.md) and "Build and test plan" (parsed from build_test_plan.md §3) tables. Those two tables and Appendix C re-read their source files at build time, so they refresh when the owners update them.
- 13 Nov, evidence link: fill_template.py reads docs/report/evidence_link.txt (one URL; empty → nothing inserted). A URL puts "Full evidence package (CAD, CFD, FEA, scripts, drawings): click here" (real w:hyperlink, blue, underlined) after the §1 summary paragraphs, at the top of Appendix C and after the §11 reference table. Tested with a dummy URL: 3 links in the docx and 3 clickable URI links in the Word PDF (pages 4, 45, 48); file reset to empty. Nothing committed.
- 13 Nov, FINAL build: Stage2_CycloProp_Report.docx + .pdf, 54 pages (Word export), 2480 rpm / 505.1 g / T/W 2.937 / 2.642 / Rs 85,239. All pages rendered and checked. Text scan: only history/labelled mentions of 2490 (FEA run speed, conservative), 501.6 / 502.6 (V&V history), #5198 (drop-in comparison), XL330 / 6802 (history). evidence_repro: 19/19 PASS. evidence_link.txt empty. Not committed.
