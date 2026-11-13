# Research Progress Log

## 2026-11-07 — Session 1

### Phase A: project and requirements inspection — DONE (audit details pending from audit agent)
- Repo contents: `cyclorotor_industry_v14_audited.py` (13,341 lines, FreeCAD macro), `cyclorotor_industry_v13_reviewed_candidate.py` (13,174 lines), `cyclorotor.lsp` (1,430 lines, AutoLISP), and an AutoCAD Mechanical 2027 web installer (.exe, not a project file). No git, STEP, DXF, CFD results, or test data exist.
- The v14 header says: *"This file has NOT been executed inside FreeCAD or OpenFOAM."*
- Official challenge requirements found and recorded in `challenge_requirements.md`. Key facts: ≥10 N, T/W > 2.5 on the complete module (≤ ~408 g), thrust vectoring mandatory, **Stage 2 deadline 02 Dec 2026**, finale 16–18 Dec 2026.

### Tools available on this machine (checked)
| Tool | Status |
|---|---|
| FreeCAD 1.1 (`freecadcmd.exe`) | Installed |
| ANSYS Student 2026 R1 (v261) | Installed. Student licence has cell/node limits; check the current limit for Fluent before meshing |
| MATLAB R2026b | Installed |
| Python 3.13 + numpy 2.5, scipy 1.18, pandas, matplotlib, pytest | Installed |
| AutoCAD 2027 | Installed |
| OpenFOAM | **Not installed.** WSL is present but has no Linux distribution |
| Hardware | i5-14450HX (10 cores / 16 threads), 15.7 GB RAM, RTX 3050 6 GB laptop GPU |

### First independent calculation [CALC]
`tools/cyclo/kinematics.py` gives an exact four-bar solution, tested by `tools/tests/test_kinematics.py` (5 tests pass).
- For v14 geometry (R = 100 mm, crank a = 44 mm, e = 5.95 mm, L = √(R²+a²)), the first-harmonic pitch amplitude is **8.48°** (max +8.73°, min −8.26°). This independently reproduces the ±8.48° stated in the v14 header.
- Reaching a ~40° amplitude with a = 44 mm needs e ≈ 26–27 mm. The four-bar then becomes visibly asymmetric (2nd harmonic ≈ 5°, max/min ≈ +44°/−33° at e = 25 mm). The linkage fails to close at e ≈ 35 mm.
- v14 solidity σ = 0.395, c/R = 0.62. Re_c = 4.4×10⁴ at 1000 rpm and 8.8×10⁴ at 2000 rpm.
- Momentum theory with A = 2Rb = 0.044 m² gives an ideal hover power of 96.3 W at 10 N.

### Open items carried forward
- Literature streams (UMD, international, CFD, mechanisms) are running; their notes go to `papers/` in ID ranges 01xx–04xx.
- Need to compare the v14 pitch amplitude against the optimal amplitudes reported in the literature.

### Phase C (first pass) — literature search, 2026-11-07
- Four streams finished: UMD/TAMU (PAPER_0101–0114), international/historical (0201–0218), CFD/unsteady aero (0301–0320), mechanisms/patents/builds (0401–0416).
- 68 catalogue rows, 63 unique; 5 cross-stream duplicates are flagged in `paper_catalog.csv`. Merged into `paper_catalog.csv`, `paper_library.bib` and `research_search_log.md`; the stream files are kept.
- Access: about 19 full text, 26 abstract only, 10 metadata only, plus others marked "open" but not yet read. Publisher PDFs (AIAA, Elsevier, SAGE, MDPI, HAL) mostly blocked scripted access. Nothing was bypassed.
- One OpenAlex API response contained text addressed to AI agents (asking them to register with an e-mail). The UMD stream agent ignored it. Noted as a prompt-injection-style artefact in third-party data.
- Kinematics solver validated against Parsons 2005 Table 3.1 (PAPER_0401): +24.40/−26.47° vs reported +24.07/−26.11°.
- Master v0.1, equation catalog v0.1 and unresolved questions v0.1 written.

### Phase status
| Phase | Status |
|---|---|
| A Inspect project & rules | Done |
| B Tools/integrations | Done (no literature MCP; web + open APIs used) |
| C Broad search | First pass done; citation chaining incomplete |
| D Full-text examination | Partial (about 19 papers) |
| E Formula/config extraction | Started (equation catalog v0.1) |
| F Comparison matrix | Not started (preview table in master §7) |
| G Candidate architectures | Listed (A0–A6), not scored |
| H CFD/mech/test methodology | Not started (consensus summary in master §8–9) |
| I KB verification | Ongoing |

### 2026-11-07 (continued): Stage 2 pivot
- Team confirmed Stage 2 (due 02 Dec) and asked for **open-source tools**.
- Agents delivered `CFD_methodology.md` and `CFD_validation_plan.md` (written for Fluent, revised the same day to v0.2 OpenFOAM, Fluent text kept and marked superseded), `mechanical_design_research.md` + `component_catalog.csv` (38 rows), and `experimental_testing_plan.md`.
- New precedent found: PAPER_0321 (Kasper 2022, Stuttgart MSc), OpenFOAM `overPimpleDyMFoam` 2D cyclorotor with arbitrary pitching. Metadata only, because the repository bot-protection blocked the fetch (not bypassed).
- LOM-1 aero model + MM-2 mass model + 504-case sizing sweep; aero tests added (10 tests pass).
- Architecture scoring (`design_architecture_matrix.csv`): A2 = A5 = 80 > A3 = A4 = 74 > A1 71 > A6 64 > A7 52 > A0 32.
- `design_recommendation.md` v0.1: baseline A2, gates G0–G3, deliverable map.

### 2026-11-07 (continued): CAD v15 in AutoCAD
- The team connected an AutoCAD MCP server (`autocad_mcp/server.py`, registered in the project `.mcp.json`). It was not loaded into this session, so its functions were driven from a shell wrapper (`tools/cad/acad.py`). The server code was reviewed first: COM automation only.
- FreeCAD v14 macro executed headless for the first time (FreeCAD 1.1, 6 s, no errors).
- v15 generated (`tools/cad/make_v15_lsp.py` → `cyclorotor_v15.lsp`) and built in AutoCAD Mechanical 2027: 242 solids.
- Verified: pitch +45.70/−27.13°; 0 collisions (5° sweep); vectoring at 0/90/180/270° with 0 collisions and an invariant pitch range.
- Mass 2193 → 707 g after the material map and lightweighting. Still over budget, so a v16 architecture change is needed (side-plate frame, belt drive, integrated vectoring ring). See `cad_v15_report.md`.
- Incident: the first `PNGOUT` attempt left AutoCAD waiting at a selection prompt, which blocked COM. It was cleared with Escape keystrokes. Lesson: drive interactive commands through `(command ...)` inside AutoLISP, never as raw command strings.

### 2026-11-07 (continued): CAD v16 flight-module layout
- Team direction: AutoCAD only (FreeCAD dropped for CAD), carbon fibre / light materials, use saved research, integrate tools as needed.
- Root cause of the v14/v15 frame problem identified: no tie-able support on the axis at the mechanism end (rods sweep the axis region, spars sweep r = R).
- v16 written from scratch (`cyclorotor_v16.lsp`): rotor cantilevered on two 6800 bearings at the drive end, CFRP side plates + standoffs, PA-CF gear turntable carrying the eccentric pin (vectoring), CFRP spars/shaft/rods/spiders, belt drive.
- Verified: 51 solids, pitch +45.70/−27.13°, 0 collisions (5° sweep), vectoring 0/90/180/270° with 0 collisions. Module **436.7 g → T/W 2.80 at 12 N**.
- Exports: DWG, STEP AP214 (51 solids), SAT. Report: `cad_v16_report.md`.
- New risk R6: shaft cantilever deflection (up to ≈ 3.5 mm shaft-only estimate) needs FEA.
- Plugin search: nothing relevant beyond the existing AutoCAD MCP. OpenFOAM: **not found in WSL Ubuntu-24.04** (no package or binary), so the team needs to install it.

### 2026-11-07 (continued): FEA (open source)
- Installed Gmsh 4.15 (pip) and CalculiX 2.23 (conda-forge via micromamba in WSL user space, no sudo).
- Model A rotor cage: found a critical speed (26 Hz < 1P) → shaft 15 × 13 CFRP + 6802 bearings → 50.6 Hz. Model B frame: 35 mm sway / 12–15 Hz → sandwich plates + mount at both plates → 0.037 mm / 57.9 Hz. Model C spider solid from STEP: max 85 MPa (SF ≈ 1.8 screening).
- Method checks: single-spar validation 0.3 %; beam RF unreliable (not used); parser fixed for CalculiX print carry-over.
- CAD v16 updated and re-verified: 459.8 g, T/W 2.66 at 12 N. Report: `FEA_report_v16.md`.

### 2026-11-07 (continued): FEA part 2
- Composite CLT/Tsai–Wu, sandwich (wrinkling, core shear, inserts), joints, blade torsion box: all pass except bushing p·v (fixed: 8 mm bushings) and the eccentric pin (hardened dowel or Ø5 required, R10).
- Crank solid (STEP): 7.5 MPa max, oversized (8 × 3 possible).
- Campbell with Coriolis (CalculiX): spider out-of-plane backward whirl ≈ 1P at 1880 rpm with 1.5 mm spiders → sandwich spiders give ≥1.95 × 1P and ≥14 % from 4P. CAD updated: 457.3 g, T/W 2.68, 0 collisions.

### 2026-11-07 (continued): CFD (OpenFOAM v14 + OpenFOAM MCP)
- Installed solver is Foundation v14 (no overset). Working route: NCC sliding interfaces + `multiSolidBody` (rotor rotation; blades = rotation ∘ exact four-bar pitch table via `sixDoFMotion`/`repeat`). Generator `tools/cfd/make_cyclo2d.py`.
- Gmsh BL fans at the airfoil TE caused divergence (isolated by switching pitch off and locating max-|U| cells); screening runs use no BL prisms (wall functions).
- B0 (as built): 8.36 N 2D at 1880 rpm, 100 W, FM 0.67, agreeing with LOM-1 (7.8–9.2 N). E16: 9.47 N, 159 W, FM 0.51.
- Decision: keep e = 14; rated ≈ 2290 rpm for 12 N (≈ 200 W). New risk R11. Results: `CFD_results_v16.md`, data in `cfd/results/`.

### 2026-11-07 (late): E15 result recorded
- The e = 15 mm run (10 rev, 8 cores) had finished in WSL (exit 0) and its forces were copied to `cfd/results/cyclo2d_e15/`, but the session ended before post-processing. Post-processed afterwards with `post_forces.py --revs_avg 2` (B0 and E16 reproduce their recorded values this way).
- E15: 9.59 N 2D, 140 W, FM 0.58 → 12 N at ≈ 2135 rpm, ≈ 226 W [CFD/CALC]. Slightly more thrust than E16 for 12 % less power.
- New finding from `campbell_v16.csv`: at either rated speed, 4P sits only ≈ 3.5–5 % from the ≈ 146–152 Hz rotor mode, so a stiffening change is needed regardless of the linkage choice. B0 vs E15 left open for the team. Written up in `CFD_results_v16.md` §4a; R11 updated.

### 2026-11-08: CAD v17 correction pass (AutoCAD Mechanical 2027 via the AutoCAD MCP)
- `cyclorotor_v17.lsp` = v16 with prefixes renamed (`c17:`, `C17_`, layer `C17_MODEL`, `CY17*`); v16 LISP, DWG, STEP, SAT and CSV untouched (SHA-256 of the LISP checked).
- Bug reproduced and fixed: `C16_CART_RO` / `C16_CART_L` were only inside a comment; in a fresh drawing `(c16:build 0.0)` stopped after 1 solid and returned nil with no message. v17 assigns them and adds `c17:param-check` (source scan + `boundp`; `atoms-family` cannot see nil symbols).
- Eccentric pin Ø4 → Ø5: 172 → 88 MPa fully reversed [CALC]. Rod eye at the Ø5.2 bore: bearing 2.9, net tension 4.0, shear-out 4.0 MPa [CALC] (e/d 0.87 noted). Bridge support tried in CAD: 24/24 collision steps with the rods, so the cantilever dowel stays (R10).
- Belt parameterised (60T/16T, pitch 2 mm → 19.099 / 5.093 mm, ratio 3.75; belt length ≈ 228.6 mm). Motor rpm: 7050 / 8006 / 8063 / 8588 for rotor 1880 / 2135 / 2150 / 2290. No motor or ratio chosen (R2).
- Eccentricity study with rods fixed at 115.08: e 12/13/14/15/16 → +38.5/−22.4, +42.0/−24.8, +45.7/−27.1, +49.7/−29.5, +54.1/−31.9°; 0 collisions at e = 12 and 16 (5° sweeps). e = 14 restored. Fixed rods shift the bias, so a slotted eccentric also needs adjustable rods.
- Verified in a fresh drawing on the final file: nil check none; 51 solids; pitch +45.70/−27.13; 0 collisions (5° at eccentric 0°, 15° at 90/180/270°); **458.8 g (rotating 196.2 g) → T/W 2.67 at 12 N**; bbox 331.8 × 307 × 407 mm. v16 baseline rebuilt in-session with the v16 values reproduces 457.3 g, so the +1.5 g is the pin (+1.66) and rod bores (−0.14).
- Exports: `cad/cyclorotor_v17.dwg`, `.stp` (AP214, 51 solids), `.SAT`, `_mass_breakdown.csv`; figures `v17_iso/top/front.png`. Report: `cad_v17_report.md`.
- Lessons: AutoLISP errors after a `(command …)` call are swallowed by `vl-catch-all-apply` (function returns nil) → all MCP checks now return tagged lists; `STEPOUT` with FILEDIA 0 asks only for the file name; `ACISOUT` = selection, Enter, name; `PNGOUT` = name, Enter.

### 2026-11-08: showcase quad-cyclocopter (presentation piece, not the competition deliverable)
- `cyclocopter_showcase.lsp` + `tools/showcase/` build a four-module drone from the verified v17 build: one `(c17:build 0.0)`, its 51 solids copied into blocks (frame, turntable, cage, 4 blade+crank blocks, rod), 103 block references posed by 4×4 matrices; blade pitch always from the v17 four-bar solver. v16/v17 files untouched.
- Layout: modules at x ±190, y ±320 mm, rotor axes along Y; FL base, FR yawed copy, AL/AR mirror images (det −1) → diagonal pairs spin alike (reaction torque cancels for L/R and F/A differential commands). Mirror check: pitch_AL(az) = pitch_FL(−az) to 0.000°; all +45.70/−27.13°.
- CFD convention corrected for the vectoring map: `post_forces.py` reports atan2(Fx,Fy); 90.7° at eccentric 0 means the thrust points **along the eccentric offset** (−0.7°), not 90° ahead of it. One mapping function `ccx:ecc-for-thrust`.
- Airframe: two ladder frames (16×16×1 CFRP tubes) clamping both side plates of every module at the lower pads (R8), Ø14 cross beams, pod 260×140×90 with 6S 4000 mAh class battery, FC, PDB, RX, GPS mast, 4 ESCs on the inboard beams, cables, skid gear (48 mm under the blade sweep).
- Mass [CALC]: 4 × 458.8 + structure 938.5 + electronics 94 + battery 560 + adders 100 = **3527.9 g**; hover 8.65 N per module at ≈ 1944 rpm; **margin 1.39 vs 4 × 12 N (below the 1.5 target, stated plainly; battery/motor UNVERIFIED)**; ≈ 490 W aero at hover, ≈ 6.6 min on 4000 mAh [HYP].
- Clearance sweep (15° rotor steps × eccentric 0/90/180/270°, v17 solids copied into place, `vla-CheckInterference`): **0 hits** over 2.9 M pairs; the static pass first caught cables grazing the plate arms and washer plates on the standoffs, both fixed.
- 16 named drawing materials (entmake MATERIAL; Autodesk library not scriptable); materials check empty. SHOWCASE layout on A2 with hero + 3 orthos, CAD mass table, key numbers, title "CycloProp – Team …" placeholder. STEP of the drone (271 solids) from exploded copies because STEPOUT ignores block references.
- Report: `cyclocopter_showcase_report.md`. Animation facts are appended below once rendered.
- E15 run (10 rev): 9.54 N, 139 W, FM 0.58. B0 extended to 10 rev: 8.38 N, 101.5 W, FM 0.66 (flat from rev 5). Three-way comparison: E16 dominated; nominal stays e = 14 at ≈ 2290 rpm (223 W shaft); e = 15 kept as the thrust-margin slot setting. Cage FEA/Campbell at 2141/2284 rpm: statics OK; 4P margin 3–5 % against a 148–150 Hz mode (follow-up: include blade-skin stiffness).

### 2026-11-12: 4P resonance fix
- Mode at 185.6 Hz (rotating frame; 148–150 Hz stationary) identified as axial blade translation on spiders bending out of plane (not spar bending).
- Spider sandwich core 4 → 6 mm: 4P margin 3 % → 30 % at 2284 rpm, ≥ 13 % across 1700–2400 rpm; 1P ≥ 62 %; +1.1 g. LISP updated (`C16_SPD_T 7.0`). AutoCAD rebuild pending: the instance launched from the shell was not reachable over COM.
- AutoCAD rebuild (fresh session, user-started): found and fixed the commented-out cartridge parameters; 51 solids, 0 collisions at 0/90/180/270°, 459.3 g. DWG/STEP/SAT re-exported.

### 2026-11-12 (later): v18 = v17 + 4P fix (the two CAD lines merged)
- The 4P fix had gone into v16 while v17 (Ø5 pin, belt tooth counts, load-bug fix) was the current file. `cyclorotor_v18.lsp` = v17 with `C18_SPD_T 7.0` and `SANDWICH_SP` 264 kg/m³. v16/v17 untouched.
- Fresh-session verification on the final file: nil-parameter audit none, material-table audit none, 51 solids, pitch +45.70/−27.13°, 0 collisions (5° at eccentric 0°, 15° at 90/180/270°), **460.9 g (rotating 197.9 g) → T/W 2.65 at 12 N**, bbox 331.8 × 307 × 411 mm. Consistent with v16-of-today + pin (460.8) and v17 + spiders (458.8 + 2.1).
- Exports `cad/cyclorotor_v18.{dwg,stp,SAT}`, `_mass_breakdown.csv`, figures `v18_iso/top/front.png`; report `cad_v18_report.md`.
- Lesson: a comment appended to the density line swallowed `("POLY" . 1400.0)` (same bug class as the cartridge parameters); `c18:table-check` now audits the material tables. Comments in parameter blocks go on their own line.
- Still on v17: the showcase drone (needs a rebuild + re-check + animation if moved to v18).

### 2026-11-12 (evening): showcase drone moved to v18
- `cyclocopter_showcase.lsp` and `tools/showcase/*` now load v18 (`c18:` functions). Fresh rebuild: 103 references, materials check empty, mirror check 0.000°, clearance sweep 15° × eccentric 0/90/180/270° **0 hits** (874 752 / 1 997 568 / 4 556 pairs, 278 s). AUW **3537.2 g** (4 × 460.9 + structure 939.8 + electronics 94 + battery 560 + adders 100); hover 8.67 N per module at ≈ 1947 rpm; margin 1.38 (unchanged conclusion: below 1.5). DWG (+SHOWCASE layout), STEP (271 solids), mass CSV and six stills re-exported; report updated.
- Animation still not rendered: two attempts stopped at storyboard t ≈ 4.75 s with the frame renderer returning nil (deterministic; AutoCAD not blocked on 11-12). Rendering deferred by the team; diagnosis notes in the session hand-over file.

### 2026-11-12 (night): parallel Stage 2 sessions
- Work split into parallel sessions, each owning its own files; hand-overs in `docs/research/handover/`.
- Done: `kinematics_vectoring_report.md` (+ `tools/cyclo/vectoring.py`, 26 new tests, 36 pass; vectoring φ_T = ε + φ₀ with |T| constant; φ₀ +0.5° CFD vs +21.8° LOM-1 → trim on stand; `aero.hover()` found non-convergent for the four-bar schedule), `component_selection.md` (V2812 KV925, 4.5 : 1 9 mm GT3, Tekko32 45A 6S, XL330 + m0.8 68T/15T, 6802 pair ≥ 40 mm apart; module ≈ 474 g → T/W 2.58), `BOM_v18.csv` / `mass_ledger_v18.md` / `manufacturing_assembly_plan.md` (prototype ≈ Rs 63,800, 5-off Rs 34,730 each), `risk_register.md` (34 risks) and `build_test_plan.md`.
- New critical finding: the rod-force resultant (33 N nominal / 60 N design) about 315 mm below the 6802 pair overloads the bearings at the v18 20 mm spacing → FEA net-load case and CAD v19 (≥ 40 mm) started.
- In progress: wall-resolved O-grid CFD (`cyclo2d_prod`, 2284 rpm), FEA net load, CAD v19, report draft (`docs/report/`), aero.py fixes, BOM/risk reconciliation.

### 2026-11-12 (late night): scope = fill the official Stage 2 template
- Team decision: the Stage 2 submission is the official template `Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx`, filled in with CAE evidence (graphs, CFD/FEA plots, CAD renders and drawings). No hardware build is part of this phase; the build/test plan shrinks to a "next phase" note. The filled report goes to `docs/report/Stage2_CycloProp_Report.docx`.
- Results since the last entry:
  - FEA net-load (`FEA_report_v19_netload.md`): main bearings 50 mm apart in a 55 mm cartridge (L10 1306 h steady). **Critical:** under load the eccentricity grows with rpm (hub shift adds to e) and runs away before 2290 rpm when the slot is set at 14 mm. Fix: slot 10–16 mm, static pre-set ≈ 10.7 mm → 14 mm loaded at 2290 rpm (equilibrium to ≈ 2515 rpm). Not yet checked on hardware.
  - BOM rev 2: v19 projected 476.7 g (T/W 2.57); as-built estimate 491.2 g (T/W 2.49, fails) → mass-recovery task opened.
  - aero.py fixed (44 tests pass); risk register v1.1 (38 risks).
  - Report draft v0.1 (`docs/report/Stage2_report.md`, 32 pp, 23 consistency issues logged).
- Watch item C-10: spin-up CFD figure showed ≈ 6 N (3D) at 2284 rpm; to be checked against the converged wall-resolved result.
- Stage 1 report not in the folder: requested from the team for the template's section 2.

### 2026-11-12 (≈ 22:00): v19 verified, FEA findings → CAD v20
- CAD v19 verified on disk: 465.5 g (rotating 198.7 g), T/W 2.63 at 12 N, 61 solids, 0 collisions; 9 drawings in `cad/drawings/`; screenshots, assembly-sequence and section figures in `docs/research/figures/v19_*`. BOM v19: Rs 63,529 prototype.
- FEA template pass (`FEA_template_tables.md`, 40 contour/mode figures):
  - the upper frame plate is too flexible (cartridge tilt 2.9°, 0.27 mm/N), so the eccentric pre-set is not predictable;
  - the lower-plate mode at 162.5 Hz is 6.4 % from 4P at rated;
  - the spider-boss peak is 207 MPa;
  - the Ø3 crank pin is at 273 MPa.
  The first strut fix adds ≈ 20 g (T/W ≈ 2.52), so stiffening is being optimised for minimum mass, a second round of mass cuts is under way, and **CAD v20** will carry both.
- Independent rubric pre-review (`docs/report/review_round1.md`): ≈ 71.5/100 now, ≈ 83–88 after the fixes; the fixes are being applied to the docx.
- Stage 1 tables 5–8 rebuilt from the actual Stage 1 report (CycloDrone-M1). Re-evaluated with LOM-1, the Stage 1 design gives 5.6–5.8 N (claimed 11.4 N) (`stage1_vs_stage2.md`).
- Supplementary package script `tools/package_submission.py` (dry run: 655 files, ≈ 41.5 MB zipped).

## 2026-11-13 (≈ 06:40 IST): coordinator decision on the v21.1 drive
- The production CFD high edge is 332.8 W at 2284 rpm (summary_v18.json). drivetrain-select withdrew the V3115 + E80 (+40 g) fix.
- **Decision: accept the shaft-pulley change 72T → 88T (5.5 : 1, +1.9 g); keep the V2812 KV925, the BLITZ E55 and the 9 mm belt.** At 2440 rpm: 24.7 / 30.4 A, ESC 45 / 55 %, throttle 82 %, belt SF 1.74 / 1.40 (component_selection.md §3c).
- Mass 492.9 → ≈ 494.8 g. The T/W 2.75 target is ours, not an official limit. Central T/W ≈ 2.91 meets it. The low-edge T/W ≈ 2.615 is the pessimistic CFD-uncertainty bound and is reported as such; the low-edge thrust of 12.69 N stays above the 12.5 N target and 27 % above the official 10 N.
- CAD v21.1 = design_margin_study.md §9 final spec + the 88T shaft pulley.

## 2026-11-13 (≈ 07:00 IST): v21.1 spec received; remaining gap
- kinematics §9 final spec: 2440 rpm, 20×17 / 61804 / span 50, e pre-set 12.5–12.6 mm, five levers, 492.9 g. Low-edge T/W 2.625 = exactly +5 % over the official 2.5; central 2.918.
- The 88T pulley (component_selection.md §3c) meets kinematics' drive limits but some only just:
  - central current 24.7 A vs the 24.8 A proxy;
  - high-edge belt SF 1.40 vs 1.4, on the 10 000 rpm Gates column; the 13 420 rpm column is unverified.
- The +1.9 g puts the low-edge T/W at ≈ 2.615 (+4.6 %), under the 5 % floor.
- **Plan (when messaging resumes):**
  1. drivetrain: confirm the Gates 13 000+ rpm rating. If high-edge SF < 1.45, take the 12 mm belt.
  2. kinematics + bom: find ≥ 2–4 g offset (pulley web, fasteners, wiring) to bring the low-edge T/W back to ≥ 2.625.
  3. then CAD v21.1 = §9 + 88T (+ belt width) + offset; BOM, evidence, report.

## 2026-11-13 (≈ 07:15 IST): v21.1 final = package C at 2445 rpm (accepted)
- design_margin_study.md §9 (rewritten), kinematics-vectoring.md 9a.
- Package C: V2812 + E55, 16T/88T 5.5:1, 9 mm 130T belt, 494.8 g, pre-set 12.5 mm, rated and governor limit 2445 rpm.
- Results: T/W 2.918 central / 2.626 low edge (official 2.5 + 5 %); current 60 % / 74 %; belt SF 1.72 / 1.39; vibration margin 10.3 %; fold 3027 rpm.
- Package B (V3115, +45 g) is rejected: low-edge T/W 2.497 < 2.5.
- The low edge stacks k_T 0.95 with the −5 % numerical allowance that stands in for the GCI. The medium-mesh GCI (≈ 20–24 h from 00:33 UTC) is the lever that frees margin; re-run optimise_v21_1.py when it lands.
- Open: the Gates 13k-rpm belt column, the governor/ESC firmware cap at 2445 rpm, coupon and thermal tests (test plan).
- Next (messaging is paused until the user replies): CAD v21.1 per §9 → BOM → evidence → report → review round 2.

## 2026-11-13 (day): final v21.1, report and package v1
- Final design: CAD v21.1, 2490 rpm, 20×17.5 / 61804 / span 70, V2812 + hubless threaded 16T / 88T 12 mm Gates belt + E55, 501.6 g; T/W 2.986 / 2.687 (design_point.json final).
- All FEA closed: upper boss 4.4 bonded / 2.61 worst case; lower boss 3.3 / 6.7 at 2490; spar 2.08 (beam 115 MPa = skin-debonded bound).
- Review round 2: 7 Critical / 22 Major / 27 Minor (docs/report/review_round2.md), all Critical and Major applied. Report: 49 pages, text scan clean.
- Package v1: submission/VAYU_CRAFT_TM-68617291604_Stage2_v1.zip (62.9 MB, 1,935 files).
- Next (14 Nov): medium GCI (ETA 23:30 13 Nov – 07:30 14 Nov IST) and 1880 rpm (ETA 07:30–15:30 IST) → kinematics re-run → report cells → package v2 (`--tag v2`).
- User items: cover date, signature, AI-statement team items.

## 2026-11-13 (≈ 10:30 IST): external-review follow-ups, pending sends
- Done:
  - CFD verification/validation split and model-roles table;
  - coupled offset–speed curve (s6) and T/W 2.984 / 2.685 generated once;
  - actuator → Pololu #5200 380:1 (2.1×; BOM done);
  - package self-test (44/44, 38 checks).
- Compliance FLAG: −25 % c_total → low-edge T/W 2.504–2.618 < 2.625. Fix = adjustable M3 set-screw stop (+0.3 g) plus a build trim (13.9–14.5 mm) → T/W 2.984 / 2.685 holds across ±25 %. CAD has been asked to model it, batched with the #5200 label.
- NOT SENT (message pause): risk-testplan → add the compliance risk and trim procedure, the #5200 change and the evidence_repro status; bom → M3 set screw + jam nut, dial gauge/strobe as build tooling.
- Waiting: FEA final-geometry checks → report rebuild → package v2.

## 2026-11-13 (≈ 10:45 IST): quad-cyclocopter on v21.1, 6-DOF flight simulation, cloud render package
- **CAD** (`cyclocopter_v21_1.lsp` + `tools/showcase/v21_1/`; the v18 showcase files are unchanged):
  - 4 × v21.1 modules (77 solids each, in blocks), 111 references, **AUW 3716.0 g**.
  - The outboard beam now sits on Al spacer posts on the 210/330° strut feet; the v21.1 struts occupy the old bolt point.
  - **0 contacts in 5,414,484 pair tests** (15° steps, eccentric 0/90/180/270°, 622 s); mirror check 0.000°.
  - Exports: STEP 383 solids; DWG; mass properties, placements and 49 STL meshes in `cad/cyclocopter_v21_1_export/`.
  - `ccx:spin-axis` now includes det R: FL and AR turn about −Y, FR and AL about +Y.
- **Flight simulation** (`tools/flight/`, report `flight_simulation_report.md`). Inputs: CAD mass properties (CG z −29.7 mm, I 0.421/0.138/0.529 kg·m²), the design point with the offset–speed coupling (10.0 N at 2088 rpm reproduced) and the #5200 actuator (102°/s).
  - Hover: 2029 rpm, 998 W.
  - Demonstration mission (73.5 s, 63.8 m): error ≤ 6.6 cm, 11.2 cm in a 4 m/s gust; body pitch ≤ 0.08° in level forward flight at 3.75 m/s (thrust tilt 7.6°); roll 4.4° for sideways flight; touchdown 0.06 m/s; 19.2 Wh.
  - Robustness case (−10 % thrust, φ₀ +21.8°, CG +15 mm, wind and turbulence): completes, rotor speed ≤ 2369 rpm.
  - Climb at the ceiling 7.3 m/s; hover endurance 4.3 / 5.1 / 5.8 min for 4 / 5 / 6 Ah.
  - Tests: 54 passed (10 new).
- **Video:** at the user's direction, rendering is cloud-only at the best quality. Package `render/v21_1_flight/` (5.9 MB, Blender Cycles, `max` = 4K/60, 1024 spp, `CLOUD_BRIEF.md`).
  - Not started: the app reports cloud unavailable and the project has no GitHub remote.
- Open:
  - re-run on CAD v21.2 once the M3 stop and the #5200 label land;
  - the user's decision on how the render package reaches the cloud.

## 2026-11-13 (≈ 11:20 IST): quad-cyclocopter rebuilt on module v21.1 rev 5
- Rev 5 module (final 10:50: adjustable eccentric stop + #5200 label, 502.6 g, 79 solids): the drone was rebuilt in a new drawing. AUW 3720.2 g, mirror check 0.000°, **0 contacts in 5,521,068 pair tests** (603 s), STEP 391 solids, 49 meshes re-exported.
- Simulation re-run on the rev 5 mass properties, essentially unchanged: hover 2030 rpm / 999 W; nominal mission error ≤ 6.6 cm (11.2 cm in the gust), pitch ≤ 0.08°, touchdown 0.06 m/s; robustness case ≤ 2371 rpm. Tests: 54 passed. Report and figures updated.
- Render package pushed to the private repo Atharva-Sharma7/cyclocopter-v21-1-render (`main` 05a790a). Cloud render attempts:
  1. stopped on an API error;
  2. could not authenticate to the private repo, because Claude's GitHub integration is not authorised for it.
  Waiting on the owner to authorise it, or to render manually.

## 2026-11-13 (≈ 11:55 IST): quad-cyclocopter on module v21.1 rev 6
- Rev 6 module (final 11:38: CF spar root plug x4, 505.1 g, 83 solids, rotating 216.4 g): the drone was rebuilt in a new drawing.
  - AUW 3730.0 g, mirror check 0.000°, **0 contacts in 6,230,700 pair tests** (708 s), STEP 407 solids, 49 meshes re-exported.
- Simulation re-run:
  - hover 2032 rpm / 9.42 N per module;
  - nominal mission rotor speed ≤ 2128 rpm, pitch ≤ 0.08°, touchdown 0.06 m/s;
  - robustness case ≤ 2374 rpm;
  - T/W at rated 1.60 central / 1.44 low edge.
- Tests: 54 passed. Report tables regenerated.
- Render repo `main` at baef752, rev 6 package. The Claude GitHub app is now authorised; the third cloud render session was started.
- Not rebuilt for the later rev 6 correction (plug moved to the blade root, same mass, inside the spar).
