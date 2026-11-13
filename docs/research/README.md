# Cyclorotor Research Knowledge Base — Index

Project: IIT Bombay PUSHPAK Grand Challenge 2026, "CycloProp" (Techfest). Started 2026-11-07.
Read this file first. It says where each type of engineering information lives.

## Start here
| File | Contents |
|---|---|
| `challenge_requirements.md` | **Official competition requirements** (verified source), weights, deadlines, UNKNOWNs |
| `CYCLOROTOR_RESEARCH_MASTER.md` | Master synthesis: the permanent source of engineering knowledge |
| `design_recommendation.md` | Current recommended architecture and its evidence trail |
| `unresolved_research_questions.md` | Open questions, assumptions awaiting verification |

## Existing project audit
| File | Contents |
|---|---|
| `project_audit/existing_design_inventory.md` | Parameters, architecture, models and revision history of the v13/v14 FreeCAD scripts and the .lsp |
| `project_audit/verified_assumptions_unknowns.md` | Verified facts vs. assumptions vs. unknowns; retain / redesign / verify list |

## Literature
| File | Contents |
|---|---|
| `research_scope_and_search_method.md` | Scope, inclusion criteria, databases, citation-chaining method |
| `research_search_log.md` | Consolidated search log (per-stream logs: `stream_*_search_log.md`) |
| `paper_catalog.csv` | One row per paper (ID, metadata, full-text status, verdict) |
| `paper_library.bib` | BibTeX for all catalogued papers (key = paper ID) |
| `papers/PAPER_####.md` | Per-paper technical notes (standard template A–H + verdict) |
| `paper_comparison_matrix.csv` | Published rotor configurations side by side (measured vs. predicted kept separate) |

Paper ID ranges: 0001–0099 general / added later · 0101–0199 UMD/TAMU lineage · 0201–0299 international + historical · 0301–0399 CFD and unsteady aero · 0401–0499 mechanisms, patents, builds.

## Engineering
| File | Contents |
|---|---|
| `equation_catalog.md` | Formula library (ID, expression, units, source page/eq, confidence, validation) |
| `equation_variables_and_units.csv` | Variable dictionary |
| `aerodynamic_findings.md` | Synthesised aerodynamic evidence |
| `design_architecture_matrix.csv` | Candidate architectures scored against official criteria |
| `CFD_methodology.md` / `CFD_validation_plan.md` | Staged CFD plan, hardware feasibility, validation benchmark |
| `mechanical_design_research.md` | Mechanism, structure, bearings, materials, manufacturing |
| `experimental_testing_plan.md` | Test rig, calibration, measurement table, uncertainty |
| `component_catalog.csv` | Real component data (motors, servos, bearings, materials) with source URLs; UNVERIFIED flags |
| `FEA_report_v16.md` | **Structural FEA (Gmsh + CalculiX)**: rotor cage, frame, spider solid; resonance map; design changes driven by FEA |
| `cad_v18_report.md` | **Current CAD (v18, 2026-11-12)**: v17 + the 4P resonance fix (7 mm sandwich spiders); 51 solids, 0 collisions, 460.9 g → T/W 2.65; the v16/v17 lines merged |
| `cad_v17_report.md` | CAD v17 (2026-11-08, superseded by v18): correction pass on v16 (load bug, Ø5 eccentric pin R10, belt parameterised, eccentricity 12–16 study), verification, mass 458.8 g → T/W 2.67, open items |
| `cad_v16_report.md` | CAD v16 (superseded by v17, kept for history): flight-module layout, CFRP structure, verification, mass 436.7 g → 457.3 g after FEA, structural hand calcs |
| `flight_simulation_report.md` | **Quad-cyclocopter v21.1 (2026-11-13), presentation piece, not the deliverable.** Covers four items:<br>• the CAD build of 4 × v21.1 rev 6 modules: 3730 g, 0 contacts in 6.23 M pair tests, STEP/DWG/STL exports;<br>• the 6-DOF flight simulation: CAD mass properties, design-point rotors with the offset–speed coupling, governor, battery, #5200 vectoring;<br>• the demonstration mission, robustness case, trims and endurance;<br>• the cloud render package.<br>Code is in `../../cyclocopter_v21_1.lsp`, `../../tools/showcase/v21_1/`, `../../tools/flight/` and `../../tools/render/`; results in `flight_sim/`. |
| `cyclocopter_showcase_report.md` | **Presentation piece (2026-11-08), not the deliverable**: quad-cyclocopter from four v17 modules; layout, control logic [HYP], materials, drone mass / hover margin [CALC], clearance sweep, SHOWCASE layout, flight animation (kinematic visualisation). Generator `../../cyclocopter_showcase.lsp` + `../../tools/showcase/`; stills in `figures/showcase/`; video in `../showcase/` |
| `cad_v15_report.md` | CAD v15 (AutoCAD) build, verification, mass breakdown, v16 architecture changes |
| `../../cad/` | Saved DWG + mass breakdown CSV; v15 LISP generator in `../../tools/cad/` |
| `research_progress_log.md` | Dated phase-by-phase progress log |
| `../../tools/cyclo/` | Verified Python: `kinematics.py` (four-bar, EQ-KIN-*), `aero.py` (LOM-1 low-order hover model), `massmodel.py` (MM-2), `sizing.py`; tests in `../../tools/tests/` (`python -m pytest tools/tests`) |
| `../../tools/sweep_sizing.py` | Design-space sweep → `figures/comparison_charts/sizing_sweep.csv` |

## Toolchain (open source, team decision 2026-11-07)
OpenFOAM v2606 (ESI) in WSL2 Ubuntu 24.04 · Gmsh / blockMesh · ParaView · Python (numpy/scipy/pandas) · AutoCAD Mechanical 2027 via the project AutoCAD MCP server (CAD, team decision) · CalculiX + Gmsh (FEA, from STEP) · XFOIL · optional Dakota.

## Conventions
- Every number carries its origin: **[FT]** full text, **[ABS]** abstract only, **[FIG~]** read approximately from a figure, **[CALC]** our calculation, **[CFD]** numerical prediction, **[EXP]** measurement, **[HYP]** hypothesis.
- Never overwrite findings. Supersede them with a dated note and keep the old text (see `research_history` sections).
- The original project files in the repo root are never modified by research work.
