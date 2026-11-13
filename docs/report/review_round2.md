# Stage 2 Report Review, Round 2 (judge's read)

Reviewed: `docs/report/Stage2_CycloProp_Report.pdf` (48 pages, built 13 Nov 08:48; every page rendered and inspected), the matching `.docx`, and the official template. Numbers were checked against `design_point.json`, `cad/cyclorotor_v21_1_mass_breakdown.csv`, `design_margin_study.md` §9, `CFD_results_v18.md`, `FEA_template_tables.md`, `component_selection.md` §3c/§5.5, `BOM_v21_1.csv` and `evidence_matrix.md` (refreshed 09:20).

Not flagged, as instructed: the labelled empty render and animation frames, and the GCI / 1880 rpm cells marked in progress.

**Main finding.** The body text is mostly on v21.1 and matches the sources. The report fails on what was carried over from older builds: **seven figures, the drawing-09 note, three references and the whole of Appendix C still show v19/v20 parts and numbers.** A judge who looks at the pictures sees an XL330 servo, a Tekko32 ESC, a 9 mm 4.5 : 1 belt, 6802 bearings, 2290 rpm and 477 g, next to text that says Pololu, E55, 12 mm 5.5 : 1, 61804, 2490 rpm and 501.6 g. The drawing also prints a T/W of 2.44. Because the team signs the integrity declaration, this has to be fixed before submission.

Counts: **Critical 7 · Major 22 · Minor 27**

---

## CRITICAL

### C1. Appendix C is the stale 08:45 build of the evidence matrix (pp. 41–46)
- **Current text:**
  - F3: "Mass 504.5 g (geometric 476.0 + purchased 28.5) … T/W 2.97 central / 2.670 low edge; 74 solids".
  - F4: "Prototype cost Rs 75,355, small batch Rs 41,231".
  - K8: "XL330 through 4.53 : 1 gives 2.0 N·m → 10.3×".
  - S8: "Main bearings 6802 at 50 mm … SKF 61802".
  - V&V: "504.43 vs 504.5 g (v21.1)".
  - F11, F13, F14 and F15 are missing.
- **Problem:** the appendix contradicts the body on the headline numbers (body: 501.6 g, 77 solids, T/W 2.99/2.69, Rs 78,270 / 45,854), and it names a removed part.
- **Fix:** rebuild Appendix C from `docs/report/evidence_matrix.md` (09:20 refresh):
  - F3: 501.6 g, 473.1 + 28.5, 77 solids, T/W 2.986 / 2.687;
  - F4: Rs 78,270 / 45,854;
  - K8 and F14: Pololu #5198, 0.0427 N·m, 7.7×;
  - V&V: 501.56 vs 501.6 g;
  - add F11 and F13–F15.

  Tag the remaining v19/v20 rows (S1–S10, M1–M4, A5–A6b) as "History, superseded by F-rows".

### C2. Internal to-do notes printed in Appendix C (pp. 42–44)
- **Current text:**
  - A5: "The report text quoting the v16 band should move to these values".
  - A6b: "The drive sizing (motor, belt, ESC) should be re-checked at 373 W / 1.50 N·m".
  - S7: "v20 thins the rods to 2 mm; the check must be repeated for v20".
  - V&V: "Passed (re-added)".
  - `evidence_matrix.md` also contains "new tonight" in several rows.
- **Problem:** to a judge these read as unfinished work, and A6b looks like an unchecked drive. `component_selection.md` §3c already shows that the 373 W figure was a mis-scaling, and the final rod check is 2.96 (1.5 mm wall).
- **Fix:**
  - A5: "Superseded by F1."
  - A6b: "Superseded: 373 W is the 12 N power at 2373 rpm; the drive is checked at 432 W / 1.653 N·m (F2, F5, F6; `component_selection.md` §3c)."
  - S7: "Final rods 1.5 mm wall: Euler 2.96 (F13)."
  - Delete "new tonight" and "(re-added)".

### C3. Figures 1 and 2 show the v19 design as "Stage 2" (pp. 7–8)
- **Current text:**
  - Figure 1 bars labelled "Stage 2 v19": 12 N, 223 W, 477 g, T/W 2.57; footnote "mass 476.7 g (v19 projection)".
  - Figure 2 timeline ends at "v19 projected": "V2812 KV925, 72T/16T, XL330, 6802 at 50 mm, … eccentric pre-set 10.7 mm"; the T/W plot ends near 2.57.
  - Captions say "the Stage 2 design" and "to the final CAD".
- **Problem:** §2 text says 501.6 g and T/W 2.99. The figures show a T/W of 2.57, barely above 2.5, and list four removed parts.
- **Fix:** regenerate `figures/evolution/e2` and `e3`. The Stage 2 bar should be v21.1 at 2490 rpm: 14.68 N (13.21–16.23), 347.6 W (272–432), 501.6 g, T/W 2.986 (2.687), from `design_point.json`. Extend the timeline v19 → v20 → v21 → v21.1 using `design_margin_study.md` §9.3 and `cad_v21_1_report.md`.

### C4. Figure 4 workflow diagram is stale (p. 12)
- **Current text in the figure:**
  - "51 solids";
  - "72T/16T 4.5:1, XL330 6BT/15T";
  - "6802 spacing 20 → 50 mm and eccentric pre-set 10.7 mm static (CAD v19)";
  - "T 8.40 N 2D @ 1880 rpm → 12 N @ ≈ 2290 rpm";
  - "460.9 g (v18) → 476.7 g (v19), T/W 2.65 → 2.57";
  - "prototype = Rs 61 k".
- **Problem:** the logic-flow diagram is the item the template asks for in §4, and it shows the superseded design.
- **Fix:** regenerate `figures/workflow/w1` with:
  - 77 solids;
  - V2812 + E55 + 12 mm 2MGT 16T/88T 5.5 : 1;
  - Pololu #5198 + 68T/15T;
  - 61804 at 70 mm on 20 × 17.5;
  - pre-set 12.4 mm;
  - 2490 rpm;
  - 501.6 g, T/W 2.986 / 2.687;
  - Rs 78,270.

  Sources: `design_point.json`, `BOM_v21_1.csv`.

### C5. Figures 10 and 14 show the old drive and actuator (pp. 21, 26)
- **Current text:**
  - Figure 10: "XL330 servo", "ESC Tekko32", "Belt 72T/16T 4.5 : 1", "limit ≤ 2400 rpm".
  - Figure 14: "ESC Holybro Tekko32 F4 45A", "Servo XL330-M288-T", "GT2/GT3 9 mm belt 72T/16T = 4.5 : 1, rotor 2290 rpm", "Motor … 10 305 rpm, 0.22 N·m".
- **Problem:** both diagrams contradict the §8 component table and the "Bearings/ESC/actuator" rows. These are the old parts the judge will spot first.
- **Fix:** regenerate `figures/workflow/w5` and `power_signal_flow.png` with:
  - Pololu #5198 + DRV8838, 68T/15T 4.53 : 1, encoder + hall index;
  - iFlight BLITZ E55;
  - Gates 2MGT 12 mm 130T, 16T/88T 5.5 : 1;
  - governor 2490 rpm ± 25;
  - motor 13 695 rpm, 0.255 / 0.317 N·m.

  Sources: `design_point.json` drive_package; `component_selection.md` §3c; `design_margin_study.md` §9.4.

### C6. Drawing 09 prints a T/W below the official limit (Figure 26, p. 38)
- **Current text** (parts-list note): "T/W at 12 N = 12 / (0.5016 x 9.80665) = 2.44".
- **Problem:** the official drawing in the report shows T/W 2.44 < 2.5. A judge reading the drawing will mark the requirement as failed.
- **Fix:** in the v21.1 drawing set, change the note to "T/W at 2490 rpm = 14.68 / (0.5016 × 9.80665) = 2.986 (low edge 13.21 N: 2.687)" (`design_point.json`). Re-export `CycloDrone-M2_RevV21.1_09_parts_list.pdf` and re-render Figure 26.

### C7. Unfilled submission fields and stale references (pp. 1, 39, 46)
- **Current text:**
  - Cover and declaration: "Date of Submission [[date]]"; "Date [[date]]"; Team Leader Signature empty.
  - Ref 15: "9 mm 2MGT belt rating: SF 1.95 rated, 1.43 at the e = 15 point".
  - Ref 16: "SKF 61802 catalogue values (C 1.9 kN, C0 1.1 kN)".
  - Ref 12: "… vs our 0.218 N·m at 10 305 rpm".
- **Problem:** the declaration is unsigned and undated. The references behind the belt SF, the bearing life and the motor duty describe the old 9 mm belt, the 61802 bearing and the 4.5 : 1 operating point.
- **Fix:**
  - Fill in the date and signature.
  - Ref 15: "12 mm 2MGT, 16T: 0.2157 N·m at 13 695 rpm × 2.32 width × 1.00 length = 0.500 N·m; SF 1.96 / 1.57" (`component_selection.md` §3c; `design_margin_study.md` §9.2).
  - Ref 16: "SKF 61804-2RS1, C 4.03 kN, C0 2.32 kN (SKF catalogue 17000 pp. 268–269)" (`component_selection.md` §5.5).
  - Ref 12: "our 0.255 N·m (0.317 N·m high-power edge) at 13 695 rpm" (evidence F6).

---

## MAJOR

### M1. Figure 16 assembly sequence lists removed parts (p. 29)
- **Current text:** "SA4 Upper plate cartridge (2×6802, centres >= 40–50 mm), motor, 16T pulley"; "SA5 Lower plate … XL330 + brass pinion".
- **Fix:** regenerate `docs/report/figures/r7`: "cartridge 77 mm, 2 × SKF 61804 at 70 mm, 20 × 17.5 shaft; motor on 4 Al standoffs, hubless 16T"; "Pololu #5198 + 7075 15T pinion" (`cad_v21_1_report.md` §2; `design_margin_study.md` §9.4). Enlarge the text: it is about 4 pt in print.

### M2. Figure 8 uses the v19 pre-set and the old rated speed (p. 19)
- **Current text:**
  - "Pitch of all four blades … (v18/v19 linkage …)";
  - "Pitch vs azimuth for the v19 slot settings";
  - legend "e = 10.7 mm v19 static setting", "14.0 mm loaded at 2290 rpm (rated)";
  - caption "10.7 / 14 / 16 mm".
- **Fix:** redraw `w3` for e = 12.4 mm static pre-set (+39.87° / −23.37°), 14 mm loaded at 2490 rpm (+45.70° / −27.13°), and 16 mm. Change the caption to "12.4 / 14 / 16 mm" (evidence K2, F10; `design_point.json` static_preset_mm).

### M3. Figure 13 (right) is the v19 offset plot (p. 24)
- **Current text:** "CAD v19 final: eccentricity under load, slot pre-set for 14 mm at 2290 rpm"; the curves are labelled v18 and v19, with folds at 2345–2630 rpm.
- **Problem:** the caption says "with the frame struts" for the final design, but the final values are pre-set 12.4 mm and limit speed 2980 / 3346 rpm.
- **Fix:** plot the 20 × 17.5 / span-70 case from `tools/fea/runs/netload/window_v21.json` (`design_margin_study.md` §9.3–9.4).

### M4. Figure 11 shows the v19/v20 structure without saying so (p. 23)
- **Current text:**
  - panel titles "Blade skin … v19 L1", "v20 rotor cage + shaft (60 N net, belt 130 N)", "Eccentric pin with Al insert (v19)";
  - caption "rotor cage and shaft at the design force".
- **Problem:** the cage panel is the 15 × 13 shaft (129 MPa), not the final 20 × 17.5.
- **Fix:** caption: "FEA method runs at 2290 rpm on v19/v20 geometry; final factors at 2490 rpm are scaled by (rpm/2290)² (`design_margin_study.md` §9.3)". Better still, replace the cage panel with the 20 × 17.5 / span-70 result from `window_v21.json`.

### M5. Figure 5 marks the wrong rated speed (p. 16)
- **Current text** (top-left panel): "rated 2284 rpm"; power panel "12 N operating points".
- **Fix:** mark 2490 rpm with 14.68 N (13.21–16.23) and 347.6 W (272–432), and keep the 10 N line (`design_point.json`). The caption says "Left/Right" but the figure is a 2 × 2 grid: change it to "Top/Bottom".

### M6. §6.1 control table carries old rpm values (p. 18)
- **Current text:** "(10.7 → 14.0 mm at 2290 rpm)"; "Magnitude |T| ≈ 12 N at 2290 rpm"; "limit ≤ 2400 rpm".
- **Fix:** "(12.4 → 14.0 mm at 2490 rpm)"; "|T| 14.7 N at 2490 rpm (13.2–16.2 N)"; "governor cap 2490 rpm, ± 25 rpm" (`design_point.json`; `design_margin_study.md` §9.4).

### M7. Shaft stress in Table 7.2 belongs to the rejected option (p. 22)
- **Current text:** "47 MPa at the 60 N design load … 3.06 (peak load); 3.72 (60 N design load)".
- **Problem:** 47 MPa is the 20 × 17 / span-50 option (`FEA_template_tables.md` line 28). For the final shaft, 3.72 against 240 MPa means ≈ 64.5 MPa, and 3.06 against 150 MPa means ≈ 49 MPa. The stress and FOS columns do not agree.
- **Fix:** "≈ 49 MPa at peak load (FOS 3.06 vs 150); ≈ 65 MPa at the 60 N design load (FOS 3.72 vs 240)" (`design_margin_study.md` §9.3; `window_v21.json`).

### M8. Blade spar stress does not match its FOS, and the spar size varies (pp. 6, 7, 22, 27)
- **Current text:**
  - p. 22: "spar 53 MPa (FEA at 2290 rpm) … 3.75 / 2.08 (at 2490 rpm)".
  - p. 6: "8 × 6 mm carbon tube".
  - p. 7: "8 × 6 CFRP spar".
  - p. 27: "over an 8 × 6 mm tube spar".
- **Problem:** 53 MPa is the old 8 × 6 spar (FOS 2.8, `FEA_template_tables.md` row "Blade: spar 8 × 6"). The 2.08 is the 8 × 6.4 spar, which implies ≈ 72 MPa at 2490 rpm. The BOM and §3 say 8 × 6.4.
- **Fix:**
  - p. 22: "spar ≈ 72 MPa at 2490 rpm (8 × 6.4, scaled; FOS 2.08 vs 150)".
  - Use "8 × 6.4" on pp. 6, 7 and 27 (`BOM_v21_1.csv` item 2).

### M9. Offset-growth margin is inflated (p. 5)
- **Current text:** "Offset-growth limit speed (+25 % compliance) | ≥ 1.1 × 2490 rpm | 2980 rpm | +20 %".
- **Problem:** the limit is 2739 rpm, so the margin is +8.8 %. The +20 % is measured against the rated speed, not against the limit.
- **Fix:** "+8.8 %" (`design_margin_study.md` §9.3, row "Fold at +25 % compliance").

### M10. The motor-current limit is looser than the one used in the study (pp. 5, 26)
- **Current text:** "Motor current: design / high-power edge | ≤ 41.4 A (10 s rating) | 25.8 / 31.7 A | 38 % / 23 % below the rating"; §8 "Motor margin 38 / 23 %".
- **Problem:** the study uses 0.6 × 41.4 = 24.8 A (central) and 0.8 × 41.4 = 33.1 A (high edge). The central value misses its proxy by 3.5 % and is listed in `design_point.json` "margins_not_met". The table substitutes a looser limit. That is defensible only if it is stated.
- **Fix:** row "Motor current, high-power edge | ≤ 0.8 × 41.4 = 33.1 A | 31.7 A | +4.4 %". Add the note "central 25.7 A = 62 % of the only published (10 s) rating; BT-11 sets the continuous limit" (`design_margin_study.md` §9.3, §9.5).

### M11. T/W and other margins are rounded up (pp. 4–6, 9, 10, 13, 34–36)
- **Current text:** "2.99 design value; 2.69 conservative bound"; "Motor throttle … +4 %".
- **Problem:** `design_point.json` stores 2.986 / 2.687 and rounds against the design. The report rounds up in the team's favour.
- **Fix:** use "2.986 / 2.687" (or 2.98 / 2.68) throughout, and change the throttle margin to "+3.6 %" (`design_point.json`; `design_margin_study.md` §9.3 and §9.6).

### M12. "Met" against the team's T/W target hides a miss at the low edge (p. 10)
- **Current text:** "T/W 2.75 design target | Met: 2.99 design value; 2.69 conservative bound".
- **Problem:** at the low edge, 2.687 < 2.75 (−2.3 %). `design_point.json` lists this under open_items.
- **Fix:** "Met at the central value (2.986, +8.5 %). The low edge, 2.687, is 2.3 % under the 2.75 team target and +7.5 % over the official 2.5" (`design_margin_study.md` §9.5–9.6). This is a confident, honest bound.

### M13. "Every load-carrying part checked at the rated speed" overstates the evidence (pp. 4, 6, 24, 36)
- **Current text:** "every load-carrying part checked at the rated speed"; "every factor of safety meets its target at the rated speed".
- **Problem:**
  - Most structural factors come from FEA at 2290–2400 rpm on v19/v20 geometry, scaled by rpm² (evidence F13: "Scaled values, not new FEA runs").
  - The as-built v21.1 Campbell, frame-mode and pad-root re-checks are still open (`cad_v21_1_report.md` §6; evidence F8).
- **Fix:** "every load-carrying part meets its target at 2490 rpm (FEA at 2290–2400 rpm, scaled with rpm²); the as-built Campbell and frame-mode re-run is the first check of the next phase".

### M14. Thrust margin quoted inconsistently (p. 15)
- **Current text:** "at its low edge the module still makes 27 % more than 10 N".
- **Problem:** 13.21 N is +32 % over 10 N, and the rest of the report says +32 %.
- **Fix:** "+32 %" (`design_point.json` T_cons_band_N).

### M15. §2 quotes superseded LOM-1 speed and power figures (pp. 6–7)
- **Current text:**
  - p. 6: "reach 10 N at 1960–2050 rpm with less power (177–262 W against 253–442 W)".
  - p. 7: "Larger rotor reaches 10 N at 1960–2050 rpm instead of 3240–3380 rpm … power −12 %".
- **Problem:**
  - The design value is 10 N at 1953–2166 rpm (production CFD).
  - Per `stage1_vs_stage2.md` line 160, the −12 % pair is 177–262 W vs 201–298 W. The 253–442 W figure is the ±20° Stage 1 schedule, so the sentence mixes two comparisons.
- **Fix:** "In the like-for-like rotor model, 10 N needs 1960–2050 rpm against 3240–3380 rpm for the Stage 1 rotor, at 12 % less power (177–262 W vs 201–298 W); the production CFD puts 10 N at 1953–2166 rpm" (`stage1_vs_stage2.md` §3; `design_point.json`).

### M16. Table cross-references cannot be followed (pp. 4, 5, 24, 35, 36)
- **Current text:** "§2 (Table 6)", "§5 (Table 14)", "(Table 19, Figures 11–13)", "Section 1 table; Table 25", "all nine are listed in Table 24".
- **Problem:** no table in the report has a numbered caption. The numbers match neither the docx order nor the template order: docx table 24 is the DFMA header, not the drawing list.
- **Fix:** add "Table N." captions to every table, or replace each citation with a section reference ("§5.3 outputs table", "§7.2 results table", "§10 package table").

### M17. Section 11 order and the Section 1 layout differ from the template (pp. 5–6, 40–46)
- **Problem:**
  - Appendices A–C sit between 11.1 and 11.2, so the Design Integrity Declaration appears after six pages of appendix. The table of contents shows the same order.
  - In §1, "Top three reasons why the design is considered build-ready:" is orphaned at the bottom of p. 5. Page 6 then opens with the "risks" heading, followed by the "reasons" text in a narrow double-spaced column.
- **Fix:**
  - Move Appendices A–C after 11.2, or after the rubric pages.
  - Keep each §1 heading directly above its own paragraph, using the same body style as the rest of the report.

### M18. Motor mass basis is unexplained (pp. 25, 39)
- **Current text:** "76–79 g"; ref 12 "78.6 g".
- **Problem:** the CAD and the mass CSV book 76.00 g, but the maker listing used for selection says 78.6 g (`component_selection.md` §3c). At 78.6 g the module is 504.2 g and T/W is 2.971 / 2.673, still above 2.5. The difference is not explained anywhere.
- **Fix:** state the source of 76.0 g, or book 78.6 g and update T/W. Either way, one sentence closes the question.

### M19. Several figures are illegible, and the assembly figures waste four pages (pp. 11, 16, 29–34, 37)
- **Problem:**
  - The callouts in Figure 3, Figure 21 and Figure 16 print at about 4–5 pt.
  - The Figure 5 axes and the Figure 6 blade-force panels are unreadable.
  - Drawings 02/05/06/08 (Figures 24–25) are four sheets per half page and cannot be read.
  - Figures 17–20 use pp. 30–33 with about 60 % white space. Figure 20 is captioned "Assembly steps 7–7".
- **Fix:**
  - Show one drawing per half page in landscape, and point to the PDFs for the rest.
  - Enlarge the callout fonts.
  - Put the seven assembly steps in one 2 × 4 grid on a single page, captioned "Steps 1–7".

### M20. References are mis-described and not linked to the in-text tags (pp. 13–14, 39)
- **Current text:** ref 5 "2D → 3D power factor 1.03–1.20 applied to the CFD"; the body cites "[PAPER_0208]", "[PAPER_0206]", "[FT PAPER_0101]", "[FT PAPER_0401]", "[2, 4]".
- **Problem:**
  - The band actually applied is k_P 1.15–1.55, k_T 0.90–1.00, which spans the closed and open ends of ref 5 (`CFD_results_v18.md` §5).
  - The PAPER_xxxx tags are not mapped to reference numbers.
- **Fix:**
  - Ref 5: "closed/open-end 2D→3D ratios (k_T 0.95–1.07, k_P 1.03–1.67) → design band k_T 0.90–1.00, k_P 1.15–1.55".
  - Replace each tag with its reference number: 0101 = [2], 0206 = [4], 0208 = [5], 0401 = [8] (`paper_catalog.csv`).

### M21. Cartridge length is from the old 50 mm bearing span (p. 27)
- **Current text:** "57 mm aluminium cartridge with both bearing seats turned in one set-up".
- **Fix:** "77 mm" (span 70 + 7). Sources: `design_margin_study.md` §9.4 (Cartridge, length 77); `cad_v21_1_report.md` check 7 ("span 70, L 77").

### M22. The §8 Bearings and Controller rows are crushed (p. 25)
- **Problem:** the template merges these two rows into the six-column quantity table, so "Reason for Selection" sits in a 27 mm column, wrapping one or two words per line over 14 lines.
- **Fix:** move Bearings and Controller into the five-column component table above, or reset that table's grid to the component table's widths (28/42/19/13/63 mm).

---

## MINOR

| # | Page | Current text | Problem | Fix (source) |
|---|---|---|---|---|
| m1 | 35 | "risk_register.md (38 risks, none critical after mitigation)" | The register counts 42 risks (10 + 18 + 13 + 1) | "42 risks; 10 critical before mitigation, 0 after" (`risk_register.md` §2) |
| m2 | 10, 34, 36 | "≈ 44 h of team work" | The labour table sums to 45 h | "≈ 45 h" (`manufacturing_assembly_plan.md`, labour table) |
| m3 | 5 | "ESC … +3 % / +12 %"; "+1910 % / +234 %" | The margin column mixes percentage points and ratios. The study gives +6.5 / +17.8 % | One convention throughout: "+6.5 % / +17.8 %"; bearings "20× / 3.3×" (`design_margin_study.md` §9.3) |
| m4 | 5, 26 | "+285 %" vs "670 %" | The same actuator margin is quoted two ways | Use "7.7× (target 2×)" in both places (`design_point.json` servo_margin_x) |
| m5 | 5, 22, 41 | Upper boss bonded "4.4" (body) vs "4.9 bonded" (Appendix F7) | Two values for one result | "4.4 (worst mesh level; 4.9 converged)" (`design_margin_study.md` §9.3) |
| m6 | 9 | "Stage 2 figure of merit 0.51 at 12 N" | The production value is 0.50 | "0.50 (rotor, 3D)" (`CFD_results_v18.md` §1) |
| m7 | 7 | "carry load both ways at 38 Hz" | 38 Hz is 2290 rpm | "41.5 Hz" (2490/60) |
| m8 | 13 | "CFD showed 8.1 N at 1880 rpm, so the rated speed became 2290 rpm … moved it 30 % away" | 8.1 N cannot be traced (B0 is 8.40 N 2D), and the story stops at 2290 rpm | "8.40 N 2D (≈ 8.15 N 3D) … 2290 rpm, later 2490 rpm (§9 margin study); 4P margin 30 % at 2284 rpm, 12.3 % at 2490 rpm" (`CFD_results_v16.md`; `cad_v18_report.md`; `design_margin_study.md` §9.3) |
| m9 | 21 | "steady linkage force (31.6 N mean, 60 N design)" | 31.6 N is the 2290 rpm value | "31.6 N at 2290 rpm, ≈ 37 N at 2490 rpm; 60 N design" (evidence K7) |
| m10 | 33 | "Figure 20. Assembly steps 7–7" | Typo | "Step 7: final assembly" |
| m11 | 34 | Figure 22 title "T/W 2.625 limit"; caption "T/W 2.5 limit" | Title and caption disagree | Caption: "the 2.625 floor (official 2.5 + 5 %)" |
| m12 | 20 | Figure 9 legend "CFD-calibrated (φ₀ = +0.5°)" vs text "production CFD puts the thrust 9° from the design axis" | Two values of φ₀ | Add to the caption: "φ₀ from the B0 screening run; production CFD gives 9°" (`CFD_results_v18.md` §1) |
| m13 | 6, 36 | "itemised bill of materials of parts available in India" | The ESC, gearmotor and belt are imported | "parts orderable from India; three imported items in 2–3 weeks" (`BOM_v21_1.csv`) |
| m14 | 40 | Gmsh row: "non-orthogonality 34°, skewness 0.52" | Gives screening-mesh quality only | Add "production O-grid 59.2° / 2.02, checkMesh OK" (`CFD_results_v18.md` §2; V&V row) |
| m15 | 40 | "an independent review compared 52 report numbers … the differences were corrected" | Not true of this build (see C1) | Re-run the comparison after the rebuild, then keep the sentence |
| m16 | 26 | "ESC 5.7 + actuator + index sensor 1 + wiring 6 g … off-module controller not included" while the Controller row lists 3 g | Actuator mass missing; controller status unclear | "ESC 5.7 + actuator 11.3 + index 1 + wiring 6 = 24.0 g; Pico 2 (3 g) is off-module" (mass CSV; `component_selection.md` §6) |
| m17 | 41–44 | "fold 2980 rpm" | "Fold" is undefined; the body says "limit speed" | Use "limit speed" or add a glossary entry |
| m18 | 27, 38–40, 7, 10 | "Compone nt", "Pitch mechanis m", "No .", "manufacturin g", "Manufacturabili ty" | First columns too narrow | Widen the first column by about 5 mm |
| m19 | 4–5 | Value cells in about 8 pt, top-aligned; label cells in 11 pt | Inconsistent table typography | One table style: same size, vertically centred |
| m20 | 34 | "cad/drawings/ (CAD revision v21.1)" | That folder also holds the v19, v20 and v21 sets; the `.lsp` is at the project root | "cad/drawings/CycloDrone-M2_RevV21.1/"; "cyclorotor_v21_1.lsp (project root)" |
| m21 | 14 vs 9 | CFD "Air ρ 1.2 kg/m³" vs Stage 1 "ρ = 1.225 … Retained" | Two densities | Add "CFD at 1.2 kg/m³ (2 % conservative)" |
| m22 | 27 | Hub row supplier "igus India (1–2 weeks)" | igus supplies the bushings, not the hubs | Move it to the pivot-bushing note |
| m23 | 27 vs 23 | "rods routed from 3 mm CFRP plate" vs "rods 1.5 mm wall" | Unclear section | State the rod section once (`design_margin_study.md` §9.4: wall 1.5 mm, eye bosses kept) |
| m24 | 41–45 | Appendix headings "1.0 … 1.6, 2." | Clash with report section numbers | Renumber as C.1–C.7 |
| m25 | 36 | "spin-rig run-up … and a 2750 rpm proof run" | Above the ≥ 10 % vibration window (8.8 % at 2550 rpm) | Add "passing the 2P crossing briefly, governor held off" (`design_margin_study.md` §9.3) |
| m26 | 11 | Figure 3 caption runs past the right margin | Layout | Shorten it to "(figures/v21_1_architecture_callouts.png)" |
| m27 | 18–20 | Repeated "Control / Kinematic Input …" header rows over figure-only pages | Wasted rows | Move Figures 8–9 out of the table, under it |

---

## Verdict

The engineering is strong and well evidenced:
- wall-resolved CFD with an honest band;
- exact kinematics with 44 tests;
- structural margins at the rated speed, each with a stated basis;
- a reproducible evidence trail.

The body text is close to final. As submitted, though, the report would lose marks and credibility mainly to **stale visuals and the stale appendix** (C1–C6). A judge who meets an XL330, a Tekko32, a 9 mm belt and "T/W 2.44" will doubt the rest. Then fix the integrity-sensitive framing (M9–M13, M18): rounding up, a looser motor limit, "Met" against a missed team target, and "checked" where the values are scaled. All of these fixes are regenerations or one-line edits; no new analysis is needed.

## Score estimate per section

| § | Weight | As submitted | After the Critical and Major fixes | Main deductions now |
|---|---|---|---|---|
| 1 Executive summary | 5 | 3.5 | 4.5 | Rounded-up T/W, motor-limit framing, broken layout |
| 2 Stage 1 → Stage 2 | 8 | 5.0 | 7.0 | Figures 1–2 show v19 (T/W 2.57); mixed LOM-1 figures |
| 3 Requirements and architecture | 7 | 5.5 | 6.5 | "Met" vs the 2.75 target; good architecture figure |
| 4 Methodology and workflow | 8 | 5.0 | 7.0 | Logic-flow diagram (Figure 4) is the v19 design |
| 5 Aerodynamics | 18 | 14.0 | 15.5 | Figure 5 rated line at 2284 rpm; 27 % vs 32 %; GCI pending (allowed) |
| 6 Kinematics and control | 12 | 8.0 | 10.5 | Figures 8 and 10 stale (XL330, Tekko32, 2400 rpm); §6.1 rpm values |
| 7 Structures | 14 | 9.5 | 11.5 | Stress columns disagree with FOS; v19/v20 plots; scaled values called "checked" |
| 8 Powertrain | 8 | 5.0 | 7.0 | Figure 14 stale; motor-mass basis; crushed table |
| 9 DFMA | 8 | 5.5 | 7.0 | Figure 16 stale (6802, XL330); 57 mm cartridge; 4 near-empty pages |
| 10 Build-ready package | 7 | 4.0 | 6.0 | Drawing 09 "T/W 2.44"; illegible drawings; broken table references |
| 11 References and integrity | 5 | 2.0 | 4.0 | Stale Appendix C, refs 12/15/16, no date or signature, section order |
| **Total** | **100** | **≈ 67** | **≈ 86.5** | |
