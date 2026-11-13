# Hand-over: Stage 2 deliverables 10 (risk) and 11 (build and test plan)

Date: 2026-11-12. Session: risk-testplan.
**v1.1** reconciles both documents with `component_selection.md` (drivetrain), `kinematics_vectoring_report.md` and `BOM_v18.csv`. The BOM was read at 19:55.

## Files written (and nothing else)
- `docs/research/risk_register.md` (v1.1): 38 risks.
  - R1–R11 carried forward; R12–R38 new.
  - Each risk has a cause, effect, L×S before and residual, mitigation, owner, and verification evidence linked to the build-and-test IDs BT-x.
  - Before mitigation: 9 critical, 15 high. Residual: 0 critical, 1 high (R1, mass), 13 medium, 24 low.
- `docs/research/build_test_plan.md` (v1.1):
  - the build standard is **CAD v19** (v18 + drivetrain + R35 bearing span + R10 insert);
  - acceptance criteria A1–A8;
  - phases P0–P10 with BT-1…BT-11 (**BT-11 = motor thermal bench, new**) and 7 gates;
  - instrumentation, safety, budget **≈ Rs 2.2 lakh**, and 17 weeks from T0 (T0 = 4 Jan 2027 is an assumption).
- `docs/research/figures/risk/`: `risk_matrix.png`, `risk_score_shift.png`, `risk_scores.csv`, and `make_risk_testplan_figs.py`. The script regenerates all figures with `python figures/risk/make_risk_testplan_figs.py figures` run from `docs/research`.
- `docs/research/figures/testplan/`: `build_test_gantt.png`, `test_rig_schematic.png`.
- The L/S scores live in two places: the register tables and the `RISKS` list in the script. Change both together.

## Changes in v1.1
| Risk | Change |
|---|---|
| R2 | Closed for selection (V2812 KV925 / 6S / 2MGT 9 mm 72T:16T / Tekko32). Residual = motor thermal in still air → BT-11 (5 min at rated, 60 s at the 30 A slot point, Ri rise) |
| R13 | 9 mm belt, SF 1.95 / 1.43; slip checked against ESC eRPM / (7 × 4.5) |
| R16 | Greased iglidur J (wear rig still in BT-3) |
| R3 | Turntable demand 1.4 kg·cm (2.8 with SF 2); XL330 at 4.53:1 ≈ 7× margin → residual low. The turntable torque measurement stays in BT-8 (from XL330 current) |
| R14 | Hall index on the turntable + XL330 encoder |
| R10 | Pin 35 / 50 N → ≈ 73 MPa peak. The insert is still open |
| **R35 (new)** | Main-bearing overload from the rod-force resultant, **critical 25 → 8**. Mitigation: ≥ 40 mm bearing spacing in CAD v19 + FEA net-load case. Gate B and BT-1 depend on it; BT-6 / BT-9 track bearing temperature and shaft run-out |
| **R36 (new)** | Blade CG 4.96 mm aft → balance each blade to ±0.5 mm (BT-5a) |
| **R37 (new)** | Rod-length bias 2.7°/mm → adjustable rod ends, set by static pitch (BT-5b) |
| **R38 (new)** | φ₀ +0.5° (CFD) vs +21.8° (LOM) → measured at ε = 0 at three rpm values in BT-7; trim stored in BT-8 |

**Mass:**
- BOM v19 projection: 476.7 g → T/W 2.57, needing ≥ 11.69 N for T/W 2.5.
- As-built estimate: ≈ 478–482 g (7–11 g headroom), so R1 residual is high (12).
- Fallback: rate the module at 12.5 N (≈ 2340 rpm, allows 510 g) or use the crank 8×3.

**Budget:**
- The hardware placeholder is replaced by the **BOM prototype total of Rs 61,229**.
- Added: spares Rs 20,000, BT-11 bench Rs 6,000, and a **PSU upgrade to ≥ 35 A** (the rig plan assumed ≥ 20 A, but the slot point draws 30 A).
- **If the BOM total changes again, update §6 of `build_test_plan.md`:** the line itself, the contingency (20 % of the non-rig lines) and the total.

## Still open for other owners
1. **R35 / R39:** CAD v19 with 50 mm bearing centres (55 mm cartridge) and the eccentric slot extended to 10–16 mm, pre-set ≈ 10.7 mm. The FEA net-load case is done (`FEA_report_v19_netload.md`).
2. **R1:** the as-built mass is 491.2 g, so T/W is 2.49 at 12 N. Decide between the 12.5 N rating and the mass levers before submission.
3. **R36:** specify the blade balance mass and add it to the ledger.
4. **R10:** add the turntable Al insert to the CAD.
5. **R27:** order the XL330 by 14 Nov 2026.
6. `design_recommendation.md` §6 was not edited. The suggested R2 text is in `handover/drivetrain-select.md`.

## v1.2 update (2026-11-12, late) and the template-tables task
**C-2 fixed** in `risk_register.md` and `build_test_plan.md` (both now v1.2):
- Reference as-built mass = **491.2 g** (ledger rev. 2) → **T/W 2.49 at 12 N**; 12.04 N is needed for T/W 2.5.
- The earlier 478–482 g figure is withdrawn.
- R1 now states the module fails at 12 N without action. The options are the 12.5 N rating (T/W 2.59) or the mass levers. The test-plan acceptance criterion A2 is updated to match.

**`FEA_report_v19_netload.md` folded in:**
- **R35:** 50 mm bearing centres, 55 mm cartridge, L10 1306 h, s0 ≥ 2.2; shaft SF 1.3 at the 60 N design load. Status Closed-A, waiting on CAD v19.
- **New R39, eccentricity runaway** (critical before mitigation, high residual):
  - slot 10–16 mm, pre-set ≈ 10.7 mm;
  - rpm limiter ≤ 2400;
  - e_eff trimmed and the fold located on the spin rig (BT-6, Gate S).
- **The 1.2× overspeed proof is now done at e = 0 (pitch locked)**, because the fold is ≈ 2515 rpm.
- Thrust is to be measured as a curve, no longer scaled by rpm².

**Register totals:** 39 risks. Before mitigation: 10 critical, 15 high, 13 medium, 1 low. Residual: 0 critical, 2 high (R1, R39), 13 medium, 24 low. Figures regenerated.

**New file `docs/report/template_tables_traceability.md`**, with sections (a)–(f):
- (a) Stage 1 assumptions and open questions. These are **provisional**: they are derived from the v13/v14 code and `unresolved_research_questions.md` because the Stage 1 report is missing.
- (b) 16 references with DOI or datasheet links.
- (c) The tools and AI-use table, honest about how extensively Claude Code was used and listing what the team must verify.
- (d) The package checklist and the build-readiness table, with [[PENDING]] markers for CFD v18, CAD v19 and the drawings.
- (e) The top-10 risks plus the top three uncertainties and the top three build-ready reasons.
- (f) The proposed `VAYU_CRAFT_TM-68617291604_Stage2/` tree (not created). Team ID TM-68617291604 and name VAYU CRAFT are in the title-block note. The Stage 1 tables stay provisional.

**Check of the test suite:** `python -m pytest tools/tests`: 44 passed (2026-11-12).

## Template pre-fill (2026-11-12, latest)
`docs/report/template_tables_traceability.md` now also has:
- **(g)** Tables 3/4: 14 key parameters, each with a value and an evidence reference. Table 9: requirements, with the team target and status (T/W is flagged **at risk**: 2.49 at 12 N as-built).
- **(h)** Tables 5/6: the Stage 2 column is complete. The Stage 1 and Change columns are `[[STAGE 1]]`, with the v14 baseline in italics as a provisional guide.

Markers `[[v19]]` and `[[CFD v18]]` flag values that change when `cad_v19_report.md` / `CFD_results_v18.md` appear.

**Waiting on the Stage 1 report** (not found in the project root or `docs/` as of this note). When it arrives:
- rewrite sections (a), tables 7/8, and (h), tables 5/6, from it;
- remove the provisional labels.

## Stage 1 tables filled from the Stage 1 report (2026-11-12)
Source: `Grand Challenge CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.docx` (CycloDrone-M1), read in full.

In `docs/report/template_tables_traceability.md`:
- **(a)** is rewritten from the Stage 1 report: tables 7 (15 assumptions) and 8 (8 open questions, from §12.2 + §13.3). It includes a quantified "why the numbers changed" summary:
  - **Mass, 239 → 460.9 g by category:** blades +80, structure +59, mechanism +30, bearings +24, drive/ESC +21, shaft +7, actuator +7, misc −5. Then +15.8 g (selected parts) → 476.7 g, and +14.5 g (as-built items) → 491.2 g.
  - **Speed and thrust, 4000 → 2290 rpm:** the rotor is larger (R 75 → 110, blade area +67 %). The Stage 1 coefficient C = CL_eff·k = 0.45 at ±20° compares with the CFD value of 0.40 for the Stage 2 35.5° schedule. Rough scaling gives the Stage 1 rotor ≈ 5.7 N at 4000 rpm, with ≈ 5300 rpm needed for 10 N.
  - **Power:** FM 0.83 (idealised) → ≈ 0.51 on shaft power.
- **(h)** tables 5/6 are complete, with Yes/No and reasons. Stage 1 decisions that were kept are listed.
- **The rough Stage 1 thrust re-estimate is marked `[[PENDING: stage1_vs_stage2.md]]`.** Replace it with the kinematics session's LOM-1 result when that file appears (it did not exist at the time of writing).
- **Constructive points:**
  - A single linear actuator gives one vectoring axis, not 360°, which is why Stage 2 uses a rotary turntable.
  - The Stage 1 "mass growth" risk did happen and consumed its 95 % margin.

**For the report session (title page):**
- Institution: Indian Institute of Information Technology (IIIT) Nagpur.
- Team leader: Atharva Rajesh Sharma.
- Members as parsed: Atharv Kishor Kshatriya, Gondaliya Jeet Sureshkumar, Akshat Joshi, Beladiya Priteshkumar Nareshbhai. The names run together in one docx cell, so the team should confirm the split.
- Stage 1 design name: CycloDrone-M1; Stage 1 submitted 27-9-26.
- **No contact details were written to any file.**

## CAD v19 adopted (2026-11-12, 21:20)
Source: `cad/cyclorotor_v19_mass_breakdown.csv` (re-exported 21:11: MODULE_TOTAL 465.5 g, ROTATING 198.7 g) and `cad_v19_report.md`.
- The 20:44 export (484.4 g) was pre-cut geometry. I held the update until the re-export and report existed.

**`template_tables_traceability.md`:**
- All `[[v19]]` markers are replaced.
- Mass 465.5 g → **T/W 2.63 at 12 N** (11.41 N needed; 24 g margin); as-built range 461–474 g → 2.58–2.65 (`mass_ledger_v19.md`).
- Pitch +45.70/−27.13° loaded (e = 14) and +34.25/−19.43° at the 10.7 mm pre-set.
- Stage 1→2 mass history: 239 → 460.9 → 465.5 g.
- The (d) checklist now shows CAD v19 and 9 drawing sheets (`cad/drawings/`) as submitted.
- Prototype cost ₹63,529 (`BOM_v19.csv`).
- T/W status changed from "at risk" to **met**.

**`risk_register.md` v1.3:**
- R1 residual 12 → 8: open, monitored.
- R10 Closed-A: Al insert, 7 mm embedment, 59 MPa.
- R35 Closed-A in CAD.
- R39 slot is modelled.
- R11 has an open check: the FEA owner must re-run Campbell with the lighter blades.
- Residual totals: 1 high (R39), 13 medium, 25 low. Figures regenerated.

**`build_test_plan.md` v1.3:**
- A2: ≥ 11.41 N at 465.5 g; mass goal ≤ 474 g.
- A5 adds the pre-set pitch.
- Budget: prototype ₹63,529, total ≈ Rs 2.25 lakh.

**Still open (other owners):**
- FEA re-run of `cage_model.py` / Campbell with the lighter blades, and of `cage_netload.py` at the v19 bearing position.
- V2812 shaft stick-out check.
- Production CFD [[CFD v18]].

## Tables 7/8 rebuilt from the Stage 1 report; tables 5/6 aligned (2026-11-12, late)
In `docs/report/template_tables_traceability.md`:
- **Table 7** has exactly the five Stage 1 §2.3 constraints/assumptions, each quoted.
  - Item 1 (ρ) is retained.
  - Items 2 (CL_eff/k), 3 (CD) and 5 (masses) are revised, "as Stage 1 itself proposed".
  - Item 4 (efficiencies) is retained in form and revised in values.
- **Table 8** has exactly the six Stage 1 §12.2 open questions, each quoted. The §13.3 limitations are listed separately below the table.
- **Evidence** is from `stage1_vs_stage2.md` and figures e1–e3:
  - the Stage 1 design re-evaluated at **5.6–5.8 N at 4000 rpm** (claim 11.4 N); **≈ 5240–5360 rpm** needed for 10 N;
  - effective incidence only ±5.5–5.8°;
  - spar in bending at **≈ 1.4 GPa**;
  - T/W 2.37–2.49 even at 239 g.
- **Tone:** "kept / learnt / changed".
- **Tables 5/6** are rewritten so each reason follows `stage1_vs_stage2.md` §2–5:
  - blades are presented as "a trade, not a correction";
  - the chord change is driven by the structure;
  - pin joints replace cam lift-off;
  - mass and T/W use CAD v19: 465.5 g / 2.63.
- **The thrust band is aligned to 11.8–12.3 N** (8.40 N × k_T 0.95–0.99 × rpm²) in the traceability doc, the risk register (R17) and the test plan (A1).
- **No provisional or [[STAGE 1]] marks remain.** The only open marker is [[CFD v18]].
- **Note for the kinematics owner:** `stage1_vs_stage2.md` §0/§5/§6 still quote the v19 projection (476.7 g, T/W 2.57). The final CAD v19 value is 465.5 g, T/W 2.63.

## Evidence appendix (2026-11-12, 23:50)
**New files:**
- `docs/report/evidence_matrix.md`: about 40 claim rows (aero, mass/cost, kinematics, structure, CAD, tests). Each row gives the method, the report figure, the source file, the command, and the re-run result. It also has a V&V summary table and a refresh log.
- `docs/report/evidence_repro.py`: one command, `python docs/report/evidence_repro.py`, ≈ 1 min. It writes only to a temporary folder; scripts that save files are run with their output redirected.

**Re-run 23:39–23:43; everything matched the report:**
- pytest: 44 passed.
- Kinematics: +45.70/−27.13°; LISP port 1.8e-15 rad; vector map residual 0.000°.
- CFD B0/E15/E16 via `post_forces.py`: 8.40/9.59/9.49 N.
- FEA via `parse_dat.py`: blade 33.83/53.03 MPa, crank 161/273, pin 84.7/50.2, spiders 29.57/19.96 × 7.
- `post_final.py`: L10 1737/844/370 h; Campbell 1P 63 %, 4P 13 %; fold 2630 rpm.
- Report figures r1–r3 redrawn to a temporary folder.
- `stage1_eval.py`: 5.83/5.56 N.
- BOM/CSV sums.
- Parsons test: 24.40/26.47° vs 24.07/26.11°.

**Notes:**
- The turntable torque 0.139/0.195 N·m in the report uses the v18 blade mass; it is conservative (0.126/0.176 with v19).
- The spar 0.3 % validation deck is not archived. It is cited from the FEA v16 §1 record and was not re-run.

**CAD v20 landed at 23:38:**
- 474.7 g, rotating 199.7 g → **T/W 2.58** (11.64 N for 2.5; 14.8 g margin); 72 solids.
- Pre-set 11.3 mm gives +36.18/−20.82°.
- `BOM_v20.csv`: Rs 66,709 / Rs 35,372.
- Rows M2, M4, K2 and C2 added.
- **My other files** (`risk_register.md`, `build_test_plan.md`, `template_tables_traceability.md`) **still quote v19** (465.5 g, T/W 2.63, Rs 63,529). They need a v20 refresh if the report moves to v20.

**Lower-spider boss closed (04:30, 13 Nov):**
- Source: `FEA_template_tables.md`; `tools/fea/runs/boss/boss_convergence.json` (03:13). The values were checked against the JSON.
- Worst case (no bushing bond): point stress 41.7 MPa → **FOS 7.2** (300 MPa) / **3.6** (150 MPa screen). As designed: ≈ 34 MPa.
- `risk_register.md` → v1.4: R15 and R21 updated. Scores are unchanged, so the figures were not regenerated.
- `evidence_matrix.md`: row S3b added; V&V mesh row and refresh log updated.
- **Wording caveat:** every sub-model case includes the v20 one-face 0.5 mm doubler. The evidence supports "no further doubler change is needed". It does not support removing the doubler; that would need a no-doubler run.

**Production CFD landed (06:10, 13 Nov), folded into the evidence matrix:**
- `CFD_results_v18.md`; `cfd/results/cyclo2d_og_prod/summary_v18.json`. `post_forces.py` re-run matches: 13.01 N, 178.8 W 2D, 80.9°.
- 3D: 12.4 N at 2284 rpm (11.1–13.7); 12 N at 2251 rpm (2140–2373); **shaft 257 W / 1.09 N·m at 12 N (173–373 W, 0.77–1.50 N·m)**.
- Rows A5 and A8 refreshed; A6b and a production CFD-numerics V&V row added.
- **Still pending:** the GCI medium mesh (`cfd/og_medium/`, ≈ 20–24 h from 00:33 UTC). It is marked [[PENDING: GCI]] in A8 and in the V&V rows.
- **Not yet carried into my other files:** `risk_register.md` (R11, R17, R23: 223 W, band 11.8–12.3 N), `build_test_plan.md` (A-criteria, 223 W) and `template_tables_traceability.md` still quote the v16 CFD band and 223 W. The 257 W central / 373 W pessimistic figure should also go to the drivetrain owner (Tekko32, belt SF and motor were sized at ≈ 223 W / 0.93 N·m).

## Final design point refresh (13 Nov, 08:50)
Sources:
- `design_margin_study.md` §9 rev. 4;
- `design_point.json` (final);
- CAD v21.1 final build (`cad_v21_1_report.md` and `handover/cad-v21-1.md`, rewritten at 08:15; `cad/cyclorotor_v21_1_mass_breakdown.csv` 504.5 g);
- `BOM_v21_1.csv` (Rs 75,355);
- `FEA_template_tables.md` / `runs/boss_upper/boss_convergence.json`;
- `handover/drivetrain-select.md` package C close-out.

**`risk_register.md` → v2.0 (40 risks):**
- Baseline: 2490 rpm, 14.68 / 13.21 N, CAD v21.1 504.5 g → T/W 2.97 / 2.670 (8.7 g to the 2.625 floor).
- Rows updated: R1–R4, R6, R7, R10–R19, R21, R23, R27–R29, R31, R34, R35, R39.
- **New R40:** firmware governor 2490 ± 25 rpm and ESC current limit 31.65 A. Not set yet; the 10.3 % vibration margin depends on them.
- Residual scores:
  - **R2 raised to 9** (motor current 62 % of the only published 10 s rating, BT-11 is the gate);
  - R4 → 6, R11 → 4, R35 → 4, R39 → 8.
- Residual bands: 0 critical, 0 high, 12 medium, 28 low.
- Closed by analysis: upper boss (≥ 2.6 / 4.9), lower boss (7.2), belt 12 mm (SF 1.96 / 1.57).
- Overspeed proof set at 1.1 × rated (2740 rpm, e = 0): 12.9 J, 236 N per blade.
- Figures regenerated: `risk_matrix.png`, `risk_score_shift.png`, `risk_scores.csv`, Gantt.

**`build_test_plan.md` → v2.0 (build standard CAD v21.1):**
- **BT-11** is the motor continuous / thermal gate: 25.7 A to thermal steady state, then 31.7 A for 60 s through the 12 mm 5.5 : 1 belt.
- **BT-4** checks the firmware limits (governor band, 31.65 A trip, DAQ trip at 2515 rpm).
- **BT-3** adds the spider boss coupon (≥ 2 × the 2490 rpm boss load: 266 N lower, 168 N upper; bonded and unbonded).
- Sweeps go to 2490 rpm; e_eff 15 is dropped.
- New contingency table: the speed cannot rise above 2490.
- Budget: Rs 75,355 module → total ≈ Rs 2.39 lakh.

**`evidence_matrix.md`:**
- New §1.0, rows F1–F12, checked against the source files: thrust 14.69 / 13.22 N; power 347.5 / 431.5 W; current 25.71 / 31.68 A; belt SF 1.960 / 1.579; mass 504.43 g; 74 STEP solids; pitch at the pre-set 39.87 / −23.37°; upper boss FOS 2.62–2.91 / 4.48–4.94.
- GCI and the 1880 rpm CFD point: "running, results 14 Nov".
- The v19/v20 sections are kept as the trail.

**Not refreshed (outside this brief):** `template_tables_traceability.md` still quotes v19 values (465.5 g, 2290 rpm, 223 W).

**Open for 14 Nov:**
- GCI and the 1880 rpm point: refresh F12, A8 and the CFD numerics row.
- As-built v21.1 Campbell: refresh F8, R6, R7 and R35.


**Motor shaft and belt side load (13 Nov, 09:10).** Sources: `component_selection.md` §3c; `handover/drivetrain-select.md` "Motor shaft length".
- **R41 (new, Closed-A by design, 4×3 → 1×2):** the V2812 shaft sticks out only 14 mm (T-Motor drawing). The fix is a hubless threaded 16T 7075 pulley, 14.1 mm long, held by Loctite 243. Verify: measure the shaft on receipt (BT-2).
- **R42 (new, Open, 4×3 → 2×3):** the belt pull, ≈ 77 N at the high edge, loads the motor's own bearings.
- Test plan: new **BT-11b** bench side-load check alongside BT-11. It runs 2 h at 13 695 rpm with the real belt tension. Pass: radial play change ≤ 0.02 mm, no temperature or vibration trend, pulley not moved. BT-11b is also a prerequisite for A8 and BT-9. A belt-tension gauge is added.
- The register now has 42 risks. Residual: 0 critical, 0 high, 13 medium, 29 low. Figures regenerated.

**Rev v21.1 sweep (13 Nov, 09:25).** Sources: CAD v21.1 re-export with the real V2812 mount (08:38): 501.6 g, 77 solids, 309 s collision sweep; `design_point.json` (08:42): T/W 2.986 / 2.687; `BOM_v21_1.csv` (08:42): Rs 78,270 / 45,854.
- **`evidence_matrix.md`** (backup of the 08:45 state in the session scratchpad):
  - F3 → 501.6 g / 77 solids / T/W 2.986 / 2.687 / 11.6 g headroom; F4 → Rs 78,270.
  - F7: lower boss rescaled to 2490 rpm (3.3 vs 150 / 6.7 vs 300).
  - F10: 77 solids, 309 s.
  - New rows: F13 (structural margins at 2490 rpm), F14 (Pololu #5198 + DRV8838, 7.7×), F15 (14 mm shaft, hubless pulley, 77 N belt pull).
  - K8 moved from the XL330 to the Pololu; K2 gives the 12.4 mm pre-set (39.87 / −23.37°); K7 adds 2490 rpm loads; C1–C3 are now v21.1.
  - Section titles reworded to final v21.1 wording. Pre-v21.1 rows are tagged "History", and S-rows "Method run (v19, 2290 rpm)".
- **`risk_register.md` / `build_test_plan.md`:**
  - mass 504.5 → 501.6 g; T/W 2.986 / 2.687; floor margin 11.6 g (+2.4 %).
  - Lower-boss FOS at 2490 rpm is 3.3 / 6.7 (it was 7.2 at 2400 rpm).
  - Test-plan budget: Rs 78,270 module → total ≈ Rs 2.43 lakh; hard T/W threshold 12.30 N at 501.6 g; riser now on 4 standoffs.
- **Correction to note:** the "lower boss 7.2" quoted to me earlier is the 2400 rpm value. At 2490 rpm it is 6.7 vs 300 MPa (3.3 vs 150).


## Compliance trim, #5200 actuator, T/W from the JSON (13 Nov, 10:45)
- **R43 (new): compliance uncertainty.** −25 % c_total with the pre-set fixed gives e_eff 13.52 mm and low-edge T/W 2.504–2.618 (< 2.625). Mitigated by design: adjustable M3 set-screw stop (CAD in progress, ≈ +0.3 g) plus the build trim. Status: mitigated by design, verified at build (not closed). Before 3×4 = 12, residual 1×3 = 3. Counts now: before 10 critical / 19 high / 13 medium / 1 low; residual 0 / 0 / 13 / 30.
- **Test plan:** BT-5b does the static part (37.4 N along the eccentric, dial gauge, e_set = 14.0 − c × 37.4 against the stop); BT-6 does the strobe trim at 2490 rpm (+45.7° ↔ 14 mm, 3.9°/mm). Gate S now accepts e_eff 13.9–14.5 mm (target 14.0–14.1). BT-1 drawings list the stop.
- **Actuator:** Pololu #5200 380 : 1 (2.1× on the max-efficiency torque, 2.8× on 25 % stall, 5.7× on the instantaneous limit) in R3, R14, R27, F14, K8 and the build standard. `design_point.json` servo fields still carry the #5198 stall basis (0.0427 N·m, 7.7×); logged as history in evidence_repro.
- **T/W 2.984 / 2.685** everywhere in the matrix, register and test plan (margins +2.3 % / +7.4 % / −2.4 % vs 2.625 / 2.5 / 2.75; headroom still 11.6 g). F4 batch cost to Rs 46,196 (BOM 10:10).
- **evidence_repro.py:** 17 asserted v21.1 checks, all values read from the source files. New `tw_consistency` scans the matrix, register, test plan, traceability, template_pending and the report .docx for any T/W other than the JSON; it currently FAILS only on `Stage2_CycloProp_Report.docx` (built 09:20: 2.986 / 2.687 in 4 paragraphs). Rebuilding the docx from the JSON clears it.

## CAD 10:50 re-export with the slot stop (13 Nov, 11:05)
- Matrix, register and test plan swept to **502.6 g, 79 solids, geometric 474.1, T/W 2.978 / 2.680** (`design_point.json` 10:15+), margins +2.1 % / +7.2 % / −2.6 % vs 2.625 / 2.5 / 2.75, headroom 10.6 g, hard T/W threshold 12.32 N. The 08:38 values (501.6 g, 77 solids) stay only where labelled as that export.
- evidence_repro: the solid count is now checked against the mass CSV count column (no typed 77/79), and no mass or T/W is typed in the checks. The T/W scan also flags a module mass of 499–506 g next to a T/W when it differs from the JSON; for "old → new" pairs only the new value counts. Repo result: 16/17 PASS. The only failure is `Stage2_CycloProp_Report.docx` (09:20 build: 501.6 g and 2.986 / 2.687 in 5 paragraphs).

## 12:30 (13 Nov), final refresh
- Sources: `design_point.json` 12:00 (2480 ± 25 rpm, 505.1 g, T/W 2.937 / 2.642, ≈ 3.3 g headroom), CAD rev 6 CSV/STEP 12:14 (83 solids, spar root plugs), FEA_template_tables FINAL (spar 2.28 / 4.55 / fatigue 5.05; crank arm ≥ 4.2, pin edge 1.63 singular, crank-pin coupon gate; vibration 10.2 % over 2455–2505 rpm), `BOM_v21_1.csv` 12:21 (Rs 85,239 / 47,538, 505.05 g).
- Risk register v2.1: new R44 weight growth during build (3×4 = 12 → 2×3 = 6; weigh-in gate per part; fallback M2 lever, then rpm within the window). Counts: High before 20, Medium residual 14. R43 window e_eff 14.0–14.5 mm at 2480 rpm, pre-set 12.42 mm. Figures regenerated.
- Test plan v2.1: BT-3 adds the spar root-plug bond coupon and the crank-pin press-fit coupon (10⁶ cycles at ±35 N); BT-2 / BT-5b weigh-in gate (R44).
- Evidence matrix: F1–F16 rewritten to the final values, new F17 (R44); C1, C2, V&V on rev 6.
- `evidence_repro.py`: rated rpm read from `design_point.json`; thrust applies k_couple_rated; FEA FINAL checks for spar, crank and vibration added (boss checks stay at the 2490 rpm FEA speed, conservative). Result 18/19; the only failure is `Stage2_CycloProp_Report.docx` (old 501.6 g, 2.986 / 2.687).
- Values computed at 2490 rpm (bosses, kinetic energy, bushing p·v, 4P cycles) are kept and labelled conservative for 2480 rpm.
