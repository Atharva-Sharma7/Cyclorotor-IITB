# Stage 2 compliance audit: report vs official deliverables (CAD v21.1)

Date: 2026-11-13. Read-only audit, requested by the Stage 2 coordinator session. No source file was edited and AutoCAD was not used.

**Audited:**
- `docs/report/Stage2_CycloProp_Report.docx`, and `.pdf` (50 pages). Both are the 09:20 build.
- The official template `Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx`.
- The 11 required items in `docs/research/challenge_requirements.md`.
- `docs/research/design_point.json`: status "final", 2480 rpm, 505.1 g.
- The supporting files named in the report.

Page numbers refer to the 09:20 PDF and its table of contents.

## 1. Verdict

- **Every official deliverable is present.** Each of the 11 required items appears in the report, or in a supplementary file the report names. All 11 template sections and tables are filled.
- **The numbers are out of date.** The 09:20 report describes the revision 5 design point: 2490 rpm, 501.6 g, 77 solids, Pololu #5198 298:1. `design_point.json` is now at 2480 rpm and 505.1 g, with the #5200 380:1 actuator. About 25 report values disagree with it (§3). The final rebuild must carry all of them.
- **Items marked "partly"** have content, but it is thin or relies only on supplementary files: 4 (structural, as-built analysis status), 10 (risk register) and 11 (build and test plan).
- **Template fields still open:**
  - date of submission (cover and declaration);
  - team leader signature;
  - photo-realistic render (`template_pending.md`);
  - medium-mesh GCI, due 14 Nov.

## 2. The 11 required Stage 2 items

| # | Required item (official) | Status | Where in the report | Gap / action |
|---|---|---|---|---|
| 1 | CAD model of the complete module | **Covered** | §3 p11 (Figure 3, labelled architecture); §10 p34 package table; Figures 21–24; `cad/cyclorotor_v21_1.dwg/.stp/.SAT`; 9 sheets in `cad/drawings/CycloDrone-M2_RevV21.1/` (all 9 PDFs present, 11:37) | The report says **77 solids** (§11 p41 tools table, §1 mass row). The rev 6 CAD has **83** (`cad_v21_1_report.md`). Check whether drawings 01 and 09 (11:37) were made before or after rev 6 at about 11:40. The parts list should show 505.1 g |
| 2 | Kinematic model of the blade-pitch mechanism | **Covered** | §6 p17–22: four-bar description, parameter table, control workflow table, Figures 7–10, actuator feasibility; `tools/cyclo/vectoring.py`, 44 tests | Actuator part and margin are stale (#5198, 7.7×). Use #5200 380:1, **2.1× against the max-efficiency torque** (11.5× against stall, reference only), demand 0.0424 N·m |
| 3 | Aerodynamic analysis / simulation for thrust prediction | **Covered** | §5 p14–16: methodology, case matrix (B0/E15/E16/P1/P2/L1), outputs table, sensitivity, confidence statement, Figures 5–6 | P2 (GCI) is listed as "in progress, results 14 Nov", and the ±5 % / ±8.1 % numerical allowance is temporary. Close both after 14 Nov. Design-point thrust and power are stale (§3) |
| 4 | Structural analysis: blades, supports, frame, shaft, critical linkages | **Partly** | §7 p23–26: model setup, results table (blade, shaft and bearings, spider and hub, frame, crank, crank pin, eccentric pin and insert, rods), Figures 11–14, conclusion and design actions | (a) The FEA ran on v19/v20 parts at 2290–2400 rpm and was scaled by speed squared. The report says so, but no run is on the v21.1 geometry. (b) §1 p4 (confidence and risk 2) and §10 p38 say the **as-built Campbell is "the first check of the next phase"**. It has now been run (`FEA_template_tables.md` "Campbell at the as-built rotating mass", 10.2 % / 11.4 % at 2480 ± 25). Replace that wording with the result. (c) Rods and struts are checked for buckling only, with no stress value in the table; acceptable, but state it. (d) The vibration row needs the 2480 window (§3) |
| 5 | Motor, actuator, bearing and controller selection | **Covered** | §8 p27–28: component table (motor, ESC, battery assumption, actuator, bearings, controller), quantity table, Figure 15; `component_selection.md` | Actuator row, refs [14], §2 table and §3 bullets still say **#5198 298:1, 7.7×**. Current, throttle and power values are stale (§3) |
| 6 | Material selection and mass estimate | **Covered** | §1 mass row; §2 evolution; §7 material properties; §9 p29 DFMA table (material per part), mass paragraph and Figure 20; `cad/cyclorotor_v21_1_mass_breakdown.csv` | Mass is **501.6 g** everywhere (§1, §2, §3, §4, §9, §10, §11). It should be **505.1 g** (rev 6, spar-root plugs). The geometric/purchased split (473.1 + 28.5) and rotating mass (214.0 → 216.4 g) also need updating |
| 7 | Thrust-to-weight ratio estimate | **Covered** | §1 table and margins table; §3 requirements table; §10 readiness table | T/W **2.986 / 2.687 → 2.937 / 2.642**. The §3 sentence "conservative bound is 2.3 % under the 2.75 team target" becomes **−3.9 %** (`design_point.json` open item says −4.0 %, which is rounded outward) |
| 8 | Manufacturability and assembly plan | **Covered** | §9 p29–33: DFMA table (material, process, tolerance, supplier), SA1–SA6 sequence, difficult steps, acceptance, Figures 16–19, DFMA paragraph; `manufacturing_assembly_plan.md`, `DFMA_template_tables.md` | None of substance. Mention the rev 6 spar-root plug in the blade/spar process step if it is a new operation |
| 9 | Bill of materials and cost estimate | **Covered** | §9 cost paragraph p33; §10 package table; `docs/research/BOM_v21_1.csv` | The report says **Rs 78,270 prototype / Rs 45,854 batch**. The BOM CSV TOTAL row says **Rs 78,278 / Rs 46,204**. Its TOTAL row is also still at **502.62 g, 2490 rpm, T/W 2.98 / 2.680**. Re-total the BOM at rev 6 (add the plugs) and quote one cost figure |
| 10 | Risk assessment and mitigation plan | **Partly** | §1 "top three remaining uncertainties" p5; §10 package table points to `risk_register.md` (42 risks; 10 critical before mitigation, 0 after) | The template has no risk section, so the main body carries only three risks. That is acceptable if the supplementary file is submitted, but a 5–8 row "top risks" table in §10 would show it to the assessor. `risk_register.md` is stale: 2490 rpm, 502.6 g, 79 solids, a **10.5 g** margin to the 2.625 floor, and R1/R2/R40 values. At 505.1 g and 13.09 N, the 2.625 floor allows **508.5 g**, so the margin is now only **≈ 3.4 g** [CALC]. R1 (mass growth) should be re-scored |
| 11 | Build and test plan for the next phase | **Partly** | §10 "Next phase" paragraph p38; BT test IDs cited across §1/§2/§8/§10; `build_test_plan.md` (BT-1 … BT-11b, gates, acceptance A1–A8) | As with item 10, the main body has one paragraph and the detail lives in the supplementary file. Consider a short phase/gate table in §10. `build_test_plan.md` is stale: 2490 rpm governor, 502.6 g, 12.32 N hard limit, the ≤ 513 g mass gate, BT-3 "Pololu #5198", and 10.3 % in A6. The 1.1 × rated proof speed changes from 2740 to 2728 rpm |

### Template sections (official structure)

| Template section | Weight | Status |
|---|---|---|
| Team and submission information | — | Team ID, name and design version filled. **Date of submission is a placeholder** |
| 1. Executive summary | 5 | Filled. Stale numbers; the "as-built Campbell is next phase" wording is outdated |
| 2. Stage 1 baseline and evolution (with assumptions and open questions) | 8 | Filled. Stale numbers (rpm, mass, T/W, power, actuator) |
| 3. Requirements and architecture | 7 | Filled. Stale numbers; §3 bullets say "Pololu 298:1" |
| 4. Methodology and workflow | 8 | Filled. Loop 1 says 2490 rpm; loop 4 says 501.6 g / 2.986 / 2.687 |
| 5. Aerodynamics | 18 | Filled. GCI pending |
| 6. Kinematics and vectoring | 12 | Filled. Actuator stale |
| 7. Structures | 14 | Filled. As-built status outdated (item 4) |
| 8. Powertrain | 8 | Filled. Stale numbers |
| 9. DFMA | 8 | Filled. Mass and cost to update |
| 10. Build-ready package | 7 | Filled. Readiness table values stale |
| 11. References, tools and declaration | 5 | Filled. Ref [14] is #5198 (should be #5200, `pololu.com/product/5200`); tools row says 77 solids / 501.6 g. **Signature and date placeholders open** |
| Render image | — | **Missing** (`template_pending.md`: `docs/research/figures/renders/iso.png`) |

## 3. Report numbers that disagree with `design_point.json`

`design_point.json` (status "final", rated 2480 rpm, mass 505.1 g, `optimise_v21_1.py --as-built`) against the 09:20 report.

| Quantity | Report (09:20) | `design_point.json` | Where in the report |
|---|---|---|---|
| Rated speed / governor cap | 2490 rpm (± 25) | **2480** (± 25; top 2505) | throughout: §1 table and margins, §2, §3, §4, §5, §6, §7, §8, §10 |
| Module mass | 501.6 g (77 solids) | **505.1 g** (83 solids, rev 6) | §1, §2, §3, §4, §9, §10, §11 |
| Thrust, central | 14.7 N (14.68) | **14.55 N** | §1, §2, §3, §5.3, §6, §10 |
| Thrust band | 13.2–16.2 N (13.21 low) | **13.09–16.10 N** | §1, §3, §5, §10 |
| Thrust margin over 10 N | +46.8 % / +32.1 % | **+45.5 % / +30.9 %** [CALC from the json] | §1, §3, §10 |
| T/W central / low edge | 2.986 / 2.687 | **2.937 / 2.642** | §1, §2, §3, §4, §9, §10 |
| T/W margin over 2.5 | +19.4 % / +7.4 % | **+17.4 % / +5.6 %** [CALC] | §1, §3, §10 |
| Mass allowed for T/W 2.5 at the low edge | ≤ 538.8 g (margin 37.2 g) | **≤ 533.9 g (margin 28.8 g)** [CALC: 13.09 / (2.5 × 9.80665)] | §1 margins table |
| rpm for 10 N | 1953–2166 | **1976–2191** (1953–2166 is the json's *fixed e = 14* comparison, not the design value) | §1, §2, §3, §10 |
| Shaft power, central / band | 347.6 W / 272–432 | **343.4 W / 268–426** | §1, §2, §5, §8 |
| Electrical power | ≈ 457.3 W | **451.8 W** | §1, §2, §5, §8 |
| Rotor torque central / high edge | 1.33 / 1.65 N·m | **1.322 / 1.64** | §2, §4, §7 loads |
| Motor phase current, design point | 25.7 A in §1/§10, 25.8 A in §8 (inconsistent within the report) | **25.51 A** (25.6 rounded up) | §1, §8, §10 |
| Current vs 0.6 × 41.4 A proxy | −3.5 % | **−2.7 %** | §1, §8, §10 |
| Current, high-power edge | 31.7 A (76 %), +4.4 % vs 0.8 rule | **31.41 A (75.9 %)**, ≈ +5.4 % [CALC: 33.12 / 31.41] | §1, §8, §10 |
| % of 10 s rating | 62 % / 76 % | **61.6 % / 75.9 %** | §1, §8 |
| Throttle (end of 6S pack) | 82.0 % (+3.6 %) | **81.6 %** | §1, §8, §10 |
| Belt safety factor | 1.96 / 1.57 | **1.97 / 1.59** | §1, §10, ref [15] |
| Actuator | Pololu #5198 298:1, 7.7× (stall basis) | **#5200 380:1; 2.1× (max-efficiency basis); 11.5× stall (reference)** | §1, §2, §3, §6, §8, §10, ref [14] |
| Actuator demand at the gearmotor | 0.0427 N·m | **0.0424 N·m** | §6, §8 |
| Vibration separation | 10.3 % over 2465–2515 rpm | **10.2 %** (soft supports) over 2455–2505 rpm; 11.4 % frame / stiff; 12.7 % at 30 N/µm | §1, §2 Q5 |
| Offset-growth limit rule | ≥ 1.1 × 2490 = 2739 rpm; 2980 → +8.8 % | **1.1 × 2480 = 2728 rpm; 2980 → +9.2 %** [CALC] | §1 |
| T/W vs 2.75 team target (low edge) | −2.3 % | **−3.9 %** (json open item: −4.0 %) | §3 requirements table |

Also to update, because they derive from the values above:
- the ESC loading (47 % / 58 %);
- motor speed 13 695 rpm (13 640 at 2480 × 5.5);
- the per-blade spin load (≈ 195 N);
- the pin force (≈ 37 N);
- the BT-11 test points (25.7 A / 31.7 A).

The belt rating in `design_point.json` `source.drive_package` is still interpolated at 2490 × 5.5 = 13 695 rpm. That is conservative, so leave it or note it.

Report statements that are now **out of date (text, not numbers)**:
- §1 confidence paragraph, §1 risk 2 and §10 build-readiness statement say the as-built Campbell is a next-phase check. It has been run.
- §1 risk 2 says "the speed governor caps the rotor at 2490 rpm"; it is 2480.
- §6 control workflow: "governor cap 2490 rpm, ± 25 rpm".

## 4. Supporting documents the report cites that are also stale

These are submitted as supplementary files, so a reader can see the mismatch:

| File | Stale content |
|---|---|
| `docs/research/BOM_v21_1.csv` | TOTAL row 502.62 g, T/W at 2490 rpm 2.98 / 2.680; cost total differs from the report (78,278 vs 78,270) |
| `docs/research/risk_register.md` | 2490 rpm, 502.6 g / 79 solids, 10.5 g floor margin (now ≈ 3.4 g), 10.3 %, R2 currents 25.71 / 31.65 A |
| `docs/research/build_test_plan.md` | 2490 governor and trip at 2515, 502.6 g gates (≤ 513 g hard), 12.32 N hard thrust, BT-3 "Pololu #5198", A6 10.3 % with "Campbell re-run pending", A2 2.978 / 2.680 |

`component_selection.md`, `design_margin_study.md` and `FEA_template_tables.md` were not audited line by line. `FEA_template_tables.md` already carries the 2480 decision (as-built Campbell section).

## 5. Suggested order for the final rebuild

1. When `design_point.json` is final (after the GCI on 14 Nov), re-total `BOM_v21_1.csv` at 505.1 g and fix the single cost figure.
2. Update `risk_register.md` and `build_test_plan.md`: rated speed, mass gates, R1 floor margin ≈ 3.4 g, actuator #5200, as-built Campbell done.
3. Re-run `fill_template.py` and check every row in §3 above. Search the built docx for "2490", "501.6", "2.986", "2.687", "5198", "298:1", "7.7×", "77 solids", "347.6", "457.3", "1953" and "first check of the next phase".
4. Add the render, the date and the signature.
5. Optional, for items 10 and 11: a short top-risks table and a phase/gate table in §10.
