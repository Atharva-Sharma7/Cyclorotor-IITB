# Template Tables: Traceability, References, Tools, Build-Readiness, Risks, Supplementary Files

Date: 2026-11-12. Author: risk-testplan session.

**Team:** VAYU CRAFT, Team ID **TM-68617291604**, Indian Institute of Information Technology (IIIT) Nagpur. Team leader: Atharva Rajesh Sharma. Members as listed in the Stage 1 report: Atharv Kishor Kshatriya, Gondaliya Jeet Sureshkumar, Akshat Joshi, Beladiya Priteshkumar Nareshbhai. The member names run together in the Stage 1 table cell, so the team should confirm this split and the spelling. Stage 1 design name: CycloDrone-M1. Template table 0 (title block) and table 28 (declaration) take these values: Team ID TM-68617291604, Team Name VAYU CRAFT, Date of Submission [[PENDING]], Design Name / Version "CycloProp module v19" (`cad_v19_report.md`).

**Purpose.** Ready-to-paste content for the tables of the official template, `Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx` (read with python-docx; table numbers below are its 0-based table indices). The submission is the report only; no hardware is built in Stage 2.

**Conventions.**
- Tags: [CALC] our calculation, [FEA] / [CFD] our simulation, [HYP] assumed value, [M] maker datasheet, [S] search snippet only.
- `[[PENDING: …]]` marks a number that waits on CFD v18 (production).

**Mass values used throughout:**

| Source | Mass | T/W at 12 N |
|---|---|---|
| CAD v18, verified geometry (history) | 460.9 g | 2.65 |
| **CAD v19, verified geometry, the reference value** (`cad/cyclorotor_v19_mass_breakdown.csv`, `cad_v19_report.md` §4–5): 61 solids, rotating 198.7 g | **465.5 g** | **2.63** (11.41 N needed for 2.5; 24.0 g margin to 489.5 g) |
| As-built range (`mass_ledger_v19.md` §4) | ≈ 461–474 g | 2.58–2.65 |
| History: before the v19 mass cuts (same build) 484.4 g, T/W 2.53; earlier ledger rev. 2 as-built estimate 491.2 g, T/W 2.49 (superseded) | | |

---

## (a) Stage 1 traceability (template tables 7 and 8)

**Sources:**
- **Stage 1:** `Grand Challenge CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.docx` ("CycloDrone-M1", submitted 27-9-26). Table 7 is built from its §2.3 "Design Constraints and Assumptions" (items 1–5). Table 8 is built from its §12.2 "Open Technical Questions" (six items). The Stage 1 wording is quoted in the first column of each.
- **Evidence:** `docs/research/stage1_vs_stage2.md`. It re-evaluates the Stage 1 design with the converged LOM-1, which is calibrated at R = 76.2 mm, within 2 % of the Stage 1 75 mm (`tools/cyclo/stage1_eval.py`, `figures/evolution/evolution_numbers.json`). Supporting figures in `docs/research/figures/evolution/`:
  - e1: parameter comparison;
  - e2: Stage 1 claim vs re-evaluation vs Stage 2;
  - e3: design-evolution timeline.

### What Stage 1 got right, what we learnt, what we changed (summary)

**Kept from Stage 1:**
- The concept: one eccentric offset point drives cyclic pitch passively, and one slow actuator rotates it for **360° vectoring at constant rpm**.
- Its claim that thrust direction follows the offset azimuth 1 : 1. Stage 2 proves this exactly (φ_T = ε + φ₀).
- A symmetric NACA 00xx section.
- The momentum-area convention A = D·L.
- Its correct Reynolds number (1.06 × 10⁵).
- Its risk list, which named the right problems: dynamic stall, linkage wear at 66.7 Hz, mass growth.

**Learnt and changed:**
1. **Thrust.**
   - The Stage 1 lift model took blade lift at the geometric pitch, with C_L,eff·k = 0.45. With the induced inflow in the blade incidence (≈ 15° at 4000 rpm), the ±20° schedule leaves only ±5.5–5.8° effective incidence.
   - The re-evaluated Stage 1 design gives **5.6–5.8 N at 4000 rpm** (2D; 4.4–5.8 N in 3D) against the claimed 11.4 N. 10 N would need **≈ 5240–5360 rpm** (`stage1_vs_stage2.md` §2.1–2.2, figure e2).
   - **Changed:** pitch schedule to +45.7 / −27.1°, and a larger rotor.
2. **Blade structure.**
   - The centrifugal load (Stage 1's own 105 N per blade) acts transverse to the spar, so the Ø3 mm rod is in **bending at ≈ 1.4 GPa**, with a linear deflection estimate of ≈ 63 mm. It is not in tension at 14.9 MPa.
   - No adequate spar fits a 6 mm-thick NACA 0012 at c = 50 mm (§3.1).
   - **Changed:** NACA 0015 at c = 70 mm (10.5 mm thick), with an 8 × 6 CFRP tube at ≈ 136–139 MPa. This is the decisive reason the chord, thickness and diameter grew and the speed fell.
3. **Mass.**
   - Stage 1's 239 g was a component-level estimate. Several items were demonstrably light: an 8 g blade that cannot carry its load; 30 g for two end discs plus a ring (one solid Al Ø150 × 1.5 disc is 72 g); a 55 g direct-drive motor for 0.27–0.44 N·m.
   - Even with 239 g, the re-evaluated T/W is **2.37–2.49** (§5).
   - **Changed:** mass is now from CAD solids and catalogue parts: **465.5 g (CAD v19) → T/W 2.63 at 12 N** (`cad_v19_report.md`, `cad/cyclorotor_v19_mass_breakdown.csv`).

Category comparison, Stage 1 §8.1 vs `cad/cyclorotor_v18_mass_breakdown.csv` [CALC]. Stage 2 adds +4.6 g net from v18 to v19:

| Category | Stage 1 (g) | CAD v18 (g) | Δ (g) | What the CAD and load checks added |
|---|---|---|---|---|
| Blades incl. spars | 24 (3 × 8) | 104.3 | +80 | 4th blade, 40 % more chord, a spar that carries the bending, a closed torsion-box skin |
| Structure (end disks/spiders, hubs, side plates, standoffs, cartridge, mounting) | 59 | 117.6 | +59 | A stationary frame stiff enough to keep the eccentric aligned (2 mm plates swayed 35 mm in FEA); sandwich spiders against whirl and 4P resonance |
| Pitch mechanism | 20 | 49.6 | +30 | Four-bar parts for the 35–60 N rod resultant; geared 360° turntable; ball-bearing rod eyes |
| Bearings and bushings | 11 | 34.7 | +24 | Main pair and turntable bearing for centrifugal + rod loads; 8 mm pivot bushings |
| Shaft | 15 (Al Ø4) | 21.8 (CFRP 15 × 13) | +7 | A thin shaft puts a critical speed inside the run-up (FEA) |
| Motor / drive / ESC | 65 | 86.0 | +21 | Catalogue motor through a belt reduction |
| Actuator | 15 | 21.9 | +7 | Rotary servo for 360° |
| Wiring, fasteners, misc. | 30 | 25 | −5 | — |
| **Total** | **239** | **460.9** (→ **465.5** in v19) | **+222** | |

### Table 7: Stage 1 Assumptions Revisited

| Stage 1 Assumption (Stage 1 §2.3) | Retained / Revised / Rejected | Reason | Supporting Evidence |
|---|---|---|---|
| **1.** "Air density ρ = 1.225 kg/m³ (ISA, sea level)" | **Retained** | Correct reference condition. Stage 2 keeps it for all design calculations; the test plan corrects to measured density (≈ 1.15–1.18 kg/m³ expected) | `build_test_plan.md` §2; `experimental_testing_plan.md` §6 |
| **2.** "Effective mean lift coefficient CL_eff = 0.9 and thrust-recovery factor k = 0.5" (first-order estimate "to be refined via BEMT/CFD in Stage 2") | **Revised: refined as Stage 1 itself proposed** | With the induced inflow in the blade incidence, ±20° gives only ±5.5–5.8° effective incidence at 4000 rpm. The implied CL_eff·k is **0.22–0.23**, not 0.45, so the Stage 1 design makes **5.6–5.8 N, not 11.4 N**. Stage 2 uses the calibrated LOM-1 (±5 %) and 2D URANS instead of a fixed coefficient | `stage1_vs_stage2.md` §2.1–2.2; figure e2; `aerodynamic_findings.md` §1; `CFD_results_v16.md` |
| **3.** "Mean profile drag coefficient CD_mean = 0.03" | **Revised** | Under cyclic pitching the effective profile drag is higher. LOM-1 brackets cd0 0.05–0.12 plus an incidence term. Re-evaluated Stage 1 power is 112–183 W for 5.6–5.8 N, so FM 0.22–0.39 vs the claimed 0.83. Stage 2: FM_shaft ≈ 0.51 at 12 N | `stage1_vs_stage2.md` §2.2; `aerodynamic_findings.md` §1 |
| **4.** "Motor efficiency 85 %, ESC efficiency 95 %, mechanical loss margin 10 %" | **Retained in form, revised in values** | The same power-flow structure is kept. With the chosen parts: motor ≈ 0.8 at the rated point, ESC 0.95, belt 0.95; the 10 % structural tare is kept (Benedict [2]) → 223 W shaft, ≈ 300 W electrical | `component_selection.md` §2 |
| **5.** "Component masses (motor, blades, structure) are preliminary estimates … not yet vendor-verified" | **Revised: verified, as Stage 1 planned** | Replaced by CAD solids × density, catalogue masses and an itemised ledger: **239 g → 465.5 g (CAD v19)**. Blades, frame and motor were the items that grew (table above). T/W 4.87 → **2.63 at 12 N** | `cad_v19_report.md` §5; `mass_ledger_v19.md`; `stage1_vs_stage2.md` §5 |

The Stage 1 design choices that rest on these assumptions are compared row by row in tables 5/6, section (h): ±20° sinusoid, 3 blades, NACA 0012, 4000 rpm, direct drive, linear offset actuator.

### Table 8: Stage 1 Open Questions Addressed

| Open Question from Stage 1 (Stage 1 §12.2) | How Addressed in Stage 2 | Result / Evidence | Remaining Uncertainty |
|---|---|---|---|
| **1.** "Validate CL_eff and the thrust-recovery factor k against BEMT/CFD or a bench test rig — the current estimate … neglects dynamic stall." | Converged LOM-1 with an inflow-coupled blade incidence and dynamic-stall-delayed polar, calibrated on Benedict's rotors at the same radius (±5 %). 2D URANS (OpenFOAM, k-ω SST) for three linkage settings. Stage 1 geometry re-evaluated | Stage 1 rotor: 5.6–5.8 N at 4000 rpm (claim 11.4 N). Stage 2 rotor: CFD 8.40 N at 1880 rpm inside the LOM-1 band → 12 N at ≈ 2290 rpm (3D band 11.8–12.3 N) | Production CFD [[CFD v18]]; 2D → 3D factor 0.80–1.00; bench test BT-7 (`build_test_plan.md`) |
| **2.** "Detail the cam-profile / eccentric-ring geometry and verify the achievable pitch waveform matches the assumed ±20 deg sinusoid without mechanical binding at 4000 rpm." | Built the eccentric ring + pushrods as an exact four-bar (same topology as Stage 1's text); solved θ(ψ) exactly; AutoCAD clearance sweep; pin joints on ball bearings instead of a sliding cam follower | The real waveform is biased and asymmetric, not a pure sinusoid: +45.70 / −27.13° (first harmonic 35.5°, bias +6.1°). 0 collisions; transmission angle 74.8–144°. A true cam follower would lift off at every load reversal (2.4 × 10⁵ per hour at 66.7 Hz); pin joints remove this | Rod-length sensitivity 2.7°/mm (adjustable ends, R37); eccentricity runaway at speed, fixed by a 10.7 mm pre-set and spin-rig trim (R39) (`kinematics_vectoring_report.md`; `stage1_vs_stage2.md` §3.3, §4.1) |
| **3.** "Perform detailed FEA on the blade spar, hub, and end disks under combined centrifugal + aerodynamic loading (Stage 1 uses hand calculations only)." | CalculiX beam cage, frame and solid spider/crank models; CLT/Tsai–Wu checks; Campbell with Coriolis; net rod-load case | Found that the Stage 1 spar would be in bending at ≈ 1.4 GPa, not tension. Stage 2 spar 8 × 6 tube: 83 MPa (Tsai–Wu ≈ 4). FEA drove four design changes: 15 × 13 shaft, sandwich frame, 6 mm spider core, 50 mm bearing span | Ply data [HYP] → coupons (R21); shaft SF 1.3 at the 60 N design load; Campbell re-run with the v19 blades (`FEA_report_v16.md`; `FEA_report_v19_netload.md`) |
| **4.** "Confirm motor, ESC, and actuator selection against verified vendor datasheets; current specifications are representative targets." | Six motors, several ESCs and servos compared on maker data at the real rated torque | T-Motor V2812 KV925 on 6S via a 4.5 : 1 9 mm belt; Holybro Tekko32 45A; Dynamixel XL330 + 4.53 : 1 (≈ 7× torque margin). A 55 g direct-drive motor for the required 0.27–0.44 N·m was not found | Motor thermal in still air (BT-11); XL330 import lead time (R27) (`component_selection.md`) |
| **5.** "Quantify vibration and dynamic-balance requirements for the three-bladed, cyclically-loaded rotor." | Campbell diagram mapped to the stationary frame; frame modes; balance grade specified | 1P margin ≥ 50 %, 4P ≥ 19 % over 1700–2400 rpm (v19 bearings); balance G6.3 (target G2.5); blade sets matched ±0.02 g | 2P crossing of the lowest cage images; run-up test BT-6 |
| **6.** "Determine bearing life and wear under combined radial (centrifugal) and cyclic (pitch-actuation) loading." | ISO 281 L10 with FEA reactions, including the net rod resultant (35 N mean) that the cantilevered rotor carries; p·v checks for the pivots | 6802 pair at 50 mm centres: L10 1306 h steady / 415 h at the 60 N design load, s0 ≥ 2.2. Greased iglidur J pivots; MR85ZZ / 693ZZ rod eyes | Greased p·v rating to verify (BT-3 wear rig) (`FEA_report_v19_netload.md` §3) |

Stage 1 §13.3 limitations handled elsewhere:
- Vectoring response: 136 °/s at the turntable, ≈ 0.7 s for 90° (BT-8).
- Blade twist: not adopted; the torsion box keeps twist at 0.04–0.06°.
- Reaction torque: vehicle-level, as in Stage 1.

---

## (b) References (template table 26)

The numbering follows `docs/report/Stage2_report.md` where the same source appears there. Only sources the design actually used are listed.

| No. | Reference / Source | Link / DOI / Datasheet | Application in Design |
|---|---|---|---|
| 1 | IIT Bombay PUSHPAK, *CycloProp: Advanced UAV Propulsion Challenge* (official page, read 2026-11-07) | https://www.aero.iitb.ac.in/pushpak | Requirements: ≥ 10 N, T/W > 2.5 on the complete module, vectoring, CAE evidence (`challenge_requirements.md`) |
| 2 | Benedict, M., *Fundamental Understanding of the Cycloidal-Rotor Concept for MAV Applications*, PhD thesis, UMD, 2010 | https://drum.lib.umd.edu/handle/1903/11257 | Pitch schedule 45°/25°, pivot 25 %, NACA 0015, blade count; LOM-1 calibration data; tare power; test-rig method |
| 3 | Benedict, Jarugumilli, Chopra, *Effect of Rotor Geometry and Blade Kinematics on Cycloidal Rotor Hover Performance*, J. Aircraft, 2013 | doi:10.2514/1.C031461 | c/R optimum 0.5–0.8 used to choose c = 70 mm |
| 4 | Li, Hu, Zhang, Sun et al., *Hovering efficiency optimization of the cycloidal propeller with end plates*, arXiv:2512.24258, 2025 | doi:10.48550/arXiv.2512.24258 | c/R 0.65, NACA 0015; end-plate FM 0.54 → 0.72 (trade rejected on mass); FM cross-check |
| 5 | Dekterev et al., *Effects of end faces design on parameters of cycloidal rotor*, J. Phys. Conf. Ser. 1105, 2018 | doi:10.1088/1742-6596/1105/1/012029 | 2D → 3D power factor 1.03–1.20 applied to the CFD |
| 6 | Irwin, Toal, Krishna, *A Low-Fidelity Method for Aerofoil Shape Optimisation for Curvilinear Blade Kinematics*, arXiv:2608.20951, 2026 | doi:10.48550/arXiv.2608.20951 | Single-streamtube inflow (5–7 % vs PIV): basis of LOM-1; validation benchmark |
| 7 | Irwin, Toal, Krishna, *The Role of Dynamic Stall in Aerofoil Shape Optimisation for Curvilinear Blade Kinematics*, arXiv:2603.08277, 2026 | doi:10.48550/arXiv.2603.08277 | URANS methodology and the limits of 2D CFD (absolute loads need 3D) |
| 8 | Parsons, E., *Investigation and Characterization of a Cycloidal Rotor for Application to a MAV*, MS thesis, UMD, 2005 | http://hdl.handle.net/1903/3068 | Four-bar validation (solver within ±0.4°); test-rig resonance and pin-slip lessons used in the test plan |
| 9 | Benedict, Runco, Coleman, *Cycloidal rotor micro-air vehicle*, US Patent 11,591,084 B2, 2023 | https://patents.google.com/patent/US11591084 | Servo-rotated eccentric for thrust vectoring (flown concept) |
| 10 | Halder, Benedict, *Role of Blade Flexibility on Cycloidal Rotor Hover Performance*, J. Aircraft, 2018 | doi:10.2514/1.C034712 | Torsionally stiff blade requirement → closed CFRP skin |
| 11 | Wheatley, Windler, *Wind-Tunnel Tests of a Cyclogiro Rotor*, NACA TN-528, 1935 | https://ntrs.nasa.gov/citations/19930081270 | Eccentric phase controls force direction (vectoring principle) |
| 12 | T-Motor Velox V2812 KV925, product page / data | https://www.ligpower.com/product/v2812-fpv-motor.html | Motor selection: 78.6 g, 6S; 12 A / 300 W / 9962 rpm test point vs our 0.218 N·m at 10 305 rpm |
| 13 | Holybro Tekko32 F4 45A ESC (AM32) | https://holybro.com/products/tekko32-f4-45a-esc | 45 A (2 × the rated current), 2–6S, eRPM and current telemetry (belt-slip check) |
| 14 | ROBOTIS Dynamixel XL330-M288-T e-Manual | https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/ | Vectoring actuator: 0.52–0.60 N·m stall, multi-turn mode, 12-bit encoder; ≈ 7× margin at 4.53 : 1 |
| 15 | Gates, *Light Power & Precision Drive Manual* (PowerGrip GT3 2MGT) | https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf | 9 mm 2MGT belt rating: SF 1.95 rated, 1.43 at the e = 15 point |
| 16 | igus iglidur J material data; NSK 6800DD; SKF 61802 catalogue values (C 1.9 kN, C0 1.1 kN), ISO 281 | https://www.igus.eu/info/plain-bearings-iglidur-j-material-data ; https://www.nsk.com/engineering/6800dd-dgbb-sr.html | Pivot bushing p·v (greased); turntable bearing; main-bearing L10 / s0 |

Other sources available if the page limit allows ([10]–[20] of the report draft): Kellen & Benedict 2018; Migliore & Wolfe 1980 (flow curvature); Gagnon et al. 2019 (OpenFOAM 3D cyclogyro); Hu et al. 2012/2019; Xisto et al. 2017; Hwang et al. 2005.

---

## (c) Digital / AI / CAE Tools Used (template table 27)

| Tool | Purpose | Nature / Extent of Use | Team Verification Performed |
|---|---|---|---|
| **AutoCAD Mechanical 2027 + AutoLISP / ActiveX** (`cyclorotor_v15…v19.lsp`, driven through a local MCP bridge in `autocad_mcp/`) | Parametric 3D CAD of the complete module; mass properties; clearance sweep; STEP / SAT export | The whole CAD (51 solids) is generated by script. Built-in audits: `c18:param-check`, `c18:table-check`, a collision sweep at 4 eccentric angles, and the pitch range | Re-built in a fresh session: 0 collisions, 460.9 g, pitch +45.70 / −27.13° (`cad_v18_report.md` §3). **To do:** visual review of the model and of the v19 changes by a team member; dimensioned drawings |
| **OpenFOAM (Foundation v14, `foamRun` incompressibleFluid)** in WSL Ubuntu 24.04 | 2D URANS (k-ω SST) of the pitching four-blade rotor, NCC sliding interfaces, exact four-bar pitch table | Screening cases B0 / E15 / E16 (109 k cells, 10 revolutions); production case (wall-resolved O-grid) running | Periodic convergence (Δ < 1 % per revolution); cross-check against LOM-1 (thrust inside the band); post-processing re-run reproduces the values. **Pending:** mesh / time-step independence (GCI), Irwin validation, domain check |
| **Gmsh 4.15** | 2D CFD meshes; FEA meshes from the CAD STEP | Scripted (`tools/cfd/make_cyclo2d.py`, `mesh_ogrid.py`; FEA scripts) | Mesh quality reported (non-orthogonality 34°, skewness 0.52); FEA element convergence not yet formally reported |
| **CalculiX 2.23** | Beam and solid FEA: cage, frame, spider, crank; Campbell with Coriolis; net-load case | Scripted decks (`tools/fea/*.py`) | Beam deflection vs hand formula: 0.3 %; reaction-force artefact found and bypassed by equilibrium; parser bug found and fixed (`FEA_report_v16.md` §1) |
| **Python tools** (`tools/cyclo/`: aero LOM-1, kinematics, vectoring, mass model; `tools/sweep_sizing.py`; CFD / FEA pre- and post-processing) | Low-order aerodynamics, kinematics, sizing sweep, link loads, vectoring map, bearing and belt checks, plots | Core of the analysis chain | **44 unit tests pass** (`python -m pytest tools/tests`, re-run 2026-11-12). Kinematics matches the LISP solver to 2 × 10⁻¹⁵ rad and Parsons' data to ±0.4°; a non-converging `aero.hover()` was found and fixed |
| **Claude Code (Anthropic AI coding assistant)** | Writing and running scripts (AutoLISP, Python, CFD / FEA case generators), running the solvers, literature search and catalogue building, component search, drafting the research and report documents (including this one), consistency checking | **Extensive.** Most code, most analysis drafting and most literature summaries were produced with AI assistance under team direction. Several parallel AI sessions each owned specific files | Done so far: tests, hand checks and cross-method comparisons (above); a consistency audit between documents (`docs/report/consistency_issues.md`). **The team must still:** <br>1. re-run the key scripts and confirm the headline numbers; <br>2. check every cited paper against its PDF (some entries come from abstracts or snippets, marked [S] / [ABS]); <br>3. confirm datasheet values marked [S] / [HYP] against maker documents before ordering; <br>4. review the CAD in AutoCAD; <br>5. review the CFD set-up and the FEA boundary conditions; <br>6. take responsibility for every claim in the report and sign it off |

---

## (d) Final Build-Ready Design Package (template tables 24 and 25)

### Checklist

| Required Item | Submitted? Yes / No | File Name / Section Reference |
|---|---|---|
| Final CAD assembly | **Yes (v19)** | `cad/cyclorotor_v19.dwg`, `.stp`, `.SAT`; `cyclorotor_v19.lsp`; `cad/cyclorotor_v19_mass_breakdown.csv`; `cad_v19_report.md` (61 solids, 0 collisions, 50 mm bearing span, 10–16 mm eccentric slot, drivetrain and insert). v18 kept for history |
| Dimensioned drawings for key parts | **Yes** (A3 PDF, 9 sheets; sections only, tolerances as notes, no GD&T) | `cad/drawings/cyclorotor_v19_01…09_*.pdf`: general arrangement, blade, spider, shaft, crank/rod, turntable insert, side plate, bearing cartridge, parts list (`cad_v19_report.md` §6) |
| Aerodynamic analysis files / scripts / plots | Yes | `CFD_methodology.md`, `CFD_results_v16.md`, `cfd/results/`, `tools/cfd/`, `aerodynamic_findings.md`, `tools/cyclo/aero.py`; [[PENDING: `CFD_results_v18.md`]] |
| Structural analysis files / plots | Yes | `FEA_report_v16.md` (Parts 1–3), `FEA_report_v19_netload.md`, `tools/fea/`, `figures/fea_v19/`, `figures/comparison_charts/campbell_v16*.csv` |
| Kinematic / control model or plots | Yes | `kinematics_vectoring_report.md`, `tools/cyclo/vectoring.py`, `figures/kinematics/`, `tools/tests/` |
| Bill of materials | Yes | `BOM_v18.csv` (with a v19 column), `mass_ledger_v18.md` rev. 2 |
| Manufacturing and assembly notes | Yes | `manufacturing_assembly_plan.md` |
| Risk register | Yes | `risk_register.md` v1.2, `figures/risk/` |
| Final performance summary | Partly | `docs/report/Stage2_report.md` executive summary; table below; [[PENDING: CFD v18 / CAD v19 numbers]] |

### Performance and build readiness

| Performance / Build Readiness Item | Final Value / Status | Evidence |
|---|---|---|
| Predicted thrust ≥ 10 N? | **Yes (screening).** <br>• 12 N at ≈ 2290 rpm (3D band 11.8–12.3 N) <br>• 10 N is reached at 2050–2300 rpm across the whole band <br>• LOM-1 brackets the 2D CFD <br>[[PENDING: production CFD v18 value]]. An early, unconverged spin-up revolution of the v18 run indicated ≈ 6 N (consistency issue C-10); this must be ruled out by the converged result | `CFD_results_v16.md` §7; `kinematics_vectoring_report.md`; R4, R17 |
| Predicted T/W > 2.5? | **Yes.** 2.63 at 12 N on the verified CAD v19 mass (465.5 g); 2.58–2.65 over the as-built range 461–474 g; 11.41 N is enough for 2.5 | `cad_v19_report.md` §4; `mass_ledger_v19.md` §4; R1 |
| Maximum predicted stress acceptable? | **Yes at screening level; lowest margin is the shaft.** <br>• Spar 83 MPa (Tsai–Wu ≈ 4) <br>• Spider skin ratio ≈ 1.9 <br>• Eccentric pin ≈ 73 MPa vs ≥ 400 <br>• Crank SF ≥ 4.7 <br>• **15 × 13 shaft 69 / 119 MPa rotating bending, SF 2.2 / 1.3 at 35 / 60 N** <br>Allowables [HYP] with a 0.5 knock-down | `FEA_report_v16.md` §8–10, Part 3; `FEA_report_v19_netload.md` §3 |
| Motor and actuator margins acceptable? | **Yes, except motor thermal (to test).** <br>• V2812 at 22 A rated / 30 A slot vs 41.4 A (10 s), 62 % throttle <br>• ESC 45 A (2×) <br>• Belt SF 1.95 / 1.43 <br>• XL330 ≈ 7× torque margin <br>• Main bearings L10 1306 h / s0 ≥ 2.2 (50 mm span) <br>The continuous motor rating in still air is unknown (BT-11) | `component_selection.md`; `FEA_report_v19_netload.md`; R2, R3, R35 |
| Materials and components available? | **Mostly.** <br>• V2812 in stock in India (4 units at one seller) <br>• Tekko32 low stock <br>• **XL330 import only, 2–3 weeks** <br>• NTN 6802 ≈ 3 weeks backorder <br>• CFRP tubes, panels and Rohacell core need quotes <br>Prices mostly [HYP] | `BOM_v18.csv`; `component_selection.md`; R27, R28 |
| Design can be fabricated within next phase? | **Yes, with open items.** <br>• Outsourced CNC + vacuum-bag CFRP <br>• ≈ 44 h for the first module <br>• Prototype Rs 63,529 <br>• Build-and-test plan 17 weeks from T0 <br>Open before build: V2812 shaft stick-out check, FEA re-run with the lighter blades, blade balance mass | `manufacturing_assembly_plan.md`; `build_test_plan.md`; R25, R39 |

---

## (e) Executive summary: condensed top-10 risks

Full register: `docs/research/risk_register.md` v1.3 (39 risks). Scores are L × S, before → residual.

| # | Risk | Score before → residual | Main mitigation | Status |
|---|---|---|---|---|
| R1 | Mass growth: CAD v19 465.5 g, as-built range 461–474 g | 20 → 8 | Ledger per part; first blade weighed early; levers (crank 8×3, 3-blade) in reserve | Open, monitored (24 g margin) |
| R39 | Eccentricity runaway from rotor lateral compliance (as built, no equilibrium above ≈ 1590–1905 rpm) | 25 → 12 | Slot 10–16 mm (in CAD v19), pre-set ≈ 10.7 mm; trim on the spin rig; rpm limiter ≤ 2400 | Open (CAD v19) |
| R4 | Absolute aerodynamic prediction (2D screening CFD) | 16 → 9 | Production CFD, LOM cross-check, bands; e = 15 and rpm margin | Open ([[PENDING CFD v18]]) |
| R35 | Main-bearing overload from the rod resultant | 25 → 8 | 6802 centres 50 mm (L10 1306 h, s0 ≥ 2.2) | Closed-A (FEA + CAD v19) |
| R11 | 12 N not reached at the planned rpm | 25 → 8 | Rated speed ≈ 2290 rpm; 6 mm spider core for 4P | Mitigated |
| R2 | Drive train; residual motor thermal in still air | 16 → 6 | V2812 + 4.5 : 1 9 mm belt + Tekko32; thermal bench BT-11 | Closed for selection |
| R10 | Eccentric pin and turntable embedment | 16 → 3 | Ø5 hardened dowel, Al 6061 insert with 7 mm embedment (59 MPa at 60 N) | Closed-A (CAD v19) |
| R15 | Composite delamination or disbond (0.55 × 10⁶ 4P cycles per hour) | 12 → 6 | Coupons, tap-test NDI, endurance | Test phase |
| R27 | Import lead times (XL330, bearings) | 16 → 6 | Order the servo early; second sources | Open |
| R12 | Rotor burst / blade release (9–13 J per blade) | 10 → 5 | Guard with witness-panel proof, exclusion zone, overspeed proof at e = 0 | Test phase |

**Top three remaining uncertainties:**
1. **Thrust at rated rpm in 3D.** The production CFD (v18) is pending, and an unconverged early indication of ≈ 6 N must be ruled out. The 2D → 3D factor is 0.80–1.00, and thrust now has to be measured as a curve because e_eff rises with rpm.
2. **As-built mass against T/W.** CAD v19 gives 2.63 at 12 N with a 24 g margin; the blade layup (1K / spread-tow skin) and the purchased parts decide where in the 461–474 g range the module lands.
3. **Rotor lateral compliance.** It sets the eccentricity runaway fold (≈ 2515 rpm predicted, ±25 % compliance moves it to 2250 rpm) and is known only from FEA until the spin rig measures it.

**Top three reasons the design is build-ready** (proposed for the template sentence):
1. Every part is defined in a verified parametric CAD: 51 solids, 0 collisions, pitch range reproduced by an independent solver.
2. Every load path has a screening check with a stated margin, and both critical findings (bearing overload, runaway) already have a design fix.
3. All components are selected with part numbers, prices and suppliers, and a costed 17-week build-and-test plan sets acceptance criteria tied to 10 N and T/W 2.5.

---

## (f) Supplementary files: proposed `VAYU_CRAFT_TM-68617291604_Stage2/` layout (not created)

```
VAYU_CRAFT_TM-68617291604_Stage2/
  00_README.md                      index of this tree, versions, how to re-run
  01_report/                        Stage2_report.pdf (+ .md source), template .docx filled
  02_cad/
    cyclorotor_v19.stp, .dwg, .SAT  final assembly   [[PENDING: v19]]  (v18 kept for history)
    cyclorotor_v19.lsp              parametric source (AutoLISP)
    cyclorotor_v19_mass_breakdown.csv
    renders/                        iso / top / front PNG
  03_drawings/                      dimensioned PDFs of key parts   [[PENDING]]
  04_aero/
    CFD_methodology.md, CFD_results_v16.md, CFD_results_v18.md [[PENDING]]
    cases/                          OpenFOAM case dictionaries (no large time directories), mesh scripts
    scripts/                        tools/cfd/*.py, post_forces.py
    lom1/                           tools/cyclo/aero.py, sweep_sizing.py, aerodynamic_findings.md
    plots/
  05_structures/
    FEA_report_v16.md, FEA_report_v19_netload.md
    scripts/                        tools/fea/*.py, ccx.sh
    decks_results/                  .inp + key .dat/.frd excerpts, campbell_*.csv
    plots/
  06_kinematics_control/
    kinematics_vectoring_report.md, tools/cyclo/{kinematics,vectoring,plot_kinematics}.py
    tests/                          tools/tests/*.py (44 tests)
    plots/                          figures/kinematics/
  07_components/                    component_selection.md, component_catalog.csv, datasheet links
  08_bom_manufacturing/             BOM_v18.csv (v19 column), mass_ledger_v18.md, manufacturing_assembly_plan.md
  09_risk_and_test/                 risk_register.md, build_test_plan.md, experimental_testing_plan.md, figures/risk, figures/testplan
  10_references/                    paper_library.bib, reference list, links (no copyrighted PDFs)
  11_ai_use_statement.md            what the AI did and what the team verified (from table (c))
```

Notes:
- Copy files into this tree at freeze time; do not move the working files.
- Large CFD time directories and FEA result files should be excluded or zipped separately, and the size limit checked with the organisers.

---

## (g) Executive key parameters (template tables 3 and 4) and requirements (template table 9)

Markers:
- `[[v19]]` markers have been replaced with CAD v19 values (`cad_v19_report.md`, `cad/cyclorotor_v19_mass_breakdown.csv`, 21:11 export).
- `[[CFD v18]]` changes when the production CFD (`CFD_results_v18.md`) is published.

### Tables 3/4: key parameters

| Parameter | Final Stage 2 Value | Unit | Evidence / Section Reference |
|---|---|---|---|
| Rotor diameter | 220 (pivot-circle radius R 110) | mm | `cad_v18_report.md` §2; `design_recommendation.md` §2 |
| Rotor width | 250 (blade span) | mm | `cad_v18_report.md`; `design_recommendation.md` §2 |
| Number of blades | 4 | -- | `cad_v18_report.md` (51-solid assembly); `aerodynamic_findings.md` §2 |
| Blade chord | 70 (c/R 0.64) | mm | `design_recommendation.md` §2; `CFD_results_v16.md` §1 |
| Blade profile / airfoil | NACA 0015, pivot at 25 % chord | -- | `design_recommendation.md` §2; `CFD_results_v16.md` §1 |
| Operating RPM range | 1800–2400. Rated ≈ 2290 for 12 N; controller limiter 2400 rpm until the runaway fold is measured | rpm | `CFD_results_v16.md` §7; `FEA_report_v19_netload.md` §4.4; `risk_register.md` R39 [[CFD v18]] |
| Pitch amplitude / range | +45.70 / −27.13 at the loaded e_eff = 14 mm (first harmonic 35.5°, bias +6.1°); +34.25 / −19.43 at the 10.7 mm static pre-set. Eccentric slot 10–16 mm | deg | `kinematics_vectoring_report.md`; `cad_v19_report.md` §4 checks 3/3b; `FEA_report_v19_netload.md` §4.4 |
| Maximum vectoring angle | 360 (continuous turntable rotation, ±180°, 136 °/s; φ_T = ε + φ₀, \|T\| constant) | deg | `kinematics_vectoring_report.md`; `component_selection.md` |
| Predicted thrust | 12.0 at 2290 rpm (3D band 11.8–12.3; 10 N reached at 2050–2300 rpm across the band) | N | `CFD_results_v16.md` §7; `kinematics_vectoring_report.md` (LOM-1 bracket) [[CFD v18]] |
| Predicted shaft power | 223 at 12 N (band ≈ 202–364) | W | `CFD_results_v16.md` §7; report draft §4 [[CFD v18]] |
| Estimated electrical power | ≈ 300–310 at 12 N (≈ 13–14 A battery at 6S). From 223 W ÷ (belt 0.95 × motor ≈ 0.8 × ESC 0.95) [CALC]; matches the maker's V2812 test point of 300 W | W | `component_selection.md` §2 [[CFD v18]] |
| Estimated module mass | **0.4655** (CAD v19; rotating 0.1987); as-built range 0.461–0.474 | kg | `cad/cyclorotor_v19_mass_breakdown.csv`; `cad_v19_report.md` §5; `mass_ledger_v19.md` |
| Estimated thrust-to-weight ratio | **2.63** at 12 N (2.58–2.65 over the as-built range) | -- | `cad_v19_report.md` §4; `mass_ledger_v19.md` §4 [[CFD v18]] |
| Primary manufacturing method | CFRP composites: vacuum-bagged sandwich panels CNC-routed, wet-layup blades in a closed mould, roll-wrapped tubes. Plus CNC-machined Al 6061/7075 parts and FDM PA-CF parts | -- | `manufacturing_assembly_plan.md`; `DFMA_template_tables.md` §1 |

### Table 9: requirements

| Requirement / Target | Challenge Target | Final Team Target | Status / Comment |
|---|---|---|---|
| Thrust | ≥ 10 N | 12 N rated at ≈ 2290 rpm | **Met at screening level:** 12 N predicted; 10 N reached at 2050–2300 rpm. Production CFD [[CFD v18]] pending; an unconverged early value (C-10) must be ruled out |
| Thrust-to-weight ratio | > 2.5 | ≥ 2.55 at the rated thrust | **Met:** 2.63 at 12 N on the CAD v19 mass (465.5 g), 2.58–2.65 as-built range; 24 g margin (R1) |
| Rotor type | Cycloidal rotor with blade-pitch variation | 4-blade cyclorotor; four-bar pitch linkage with a common eccentric; +45.7 / −27.1° | **Met** (CAD v18; kinematics verified against an independent solver) |
| Thrust vectoring | Required | 360° thrust direction via a servo-rotated eccentric (XL330, 4.53 : 1), magnitude constant | **Met in analysis** (φ_T = ε + φ₀, exact by symmetry). φ₀ to be trimmed on the test stand (R38) |
| Design outcome | Build-ready CAE-supported design | CAD + kinematics + CFD + FEA + BOM + drawings + test plan | **Met at design level.** CAD v19 (61 solids, 0 collisions) with 9 dimensioned drawing sheets. Open: FEA re-run with the lighter blades, production CFD [[CFD v18]] |
| Manufacturability | Practical for subsequent prototype build | Outsourced CNC + in-house CFRP layup; prototype Rs 63,529; ≈ 44 h for the first module | **Met in plan** (`manufacturing_assembly_plan.md`). Long-lead items: XL330, NTN 6802 (R27) |

---

## (h) Stage 1 vs Stage 2 (template tables 5 and 6)

The Stage 1 column comes from the Stage 1 report (CycloDrone-M1, §1.2, §4–§10, §16). The reasons are aligned with `docs/research/stage1_vs_stage2.md` (§2–§5; figures e1–e3).

| Item | Stage 1 Value / Approach | Stage 2 Value / Approach | Change Made? | Reason / Evidence |
|---|---|---|---|---|
| Rotor diameter | 150 mm | 220 mm (R 110) | **Yes** | At 10 N with the same schedule and blade count, the larger rotor runs at 1960–2050 rpm instead of 3240–3380 (−40 %): centripetal acceleration ≈ 880 g → ≈ 470 g, power −12 %. It also gives room for a spar and crank geometry that work (`stage1_vs_stage2.md` §4.5) |
| Rotor width | 280 mm | 250 mm | **Yes** | Span traded against blade and frame mass and spar bending at the larger chord; momentum area still grows from 0.042 to 0.055 m² (§4.5) |
| Number of blades | 3 | 4 (3-blade kept as an open option) | **Yes (a trade, not a correction)** | 3 blades is marginally better in T/W in our own sweep. 4 blades were chosen for: <br>• 11 % lower rpm for 10 N (−21 % centrifugal load) <br>• 4-blade validation datasets <br>• symmetric rod-force cancellation <br>• a 4P line placed in a Campbell gap (§4.3) |
| Blade chord/profile | 50 mm, NACA 0012 (6 mm thick) | 70 mm, NACA 0015 (10.5 mm thick), pivot at 25 % c | **Yes** | **Structure:** a 6 mm section cannot house a spar for the 4000 rpm bending (≈ 1.4 GPa on the Ø3 rod); the 10.5 mm section houses an 8 × 6 tube (13 × the section modulus). **Aerodynamics:** best power loading for 0015 [2] (§3.1, §4.4) |
| Operating RPM range | 4000 rpm (3000–5000 sensitivity) | 1800–2400, rated ≈ 2290, limiter 2400 [[CFD v18]] | **Yes** | 2290 rpm is where the as-built schedule gives 12 N (CFD-scaled). Centripetal acceleration 1342 g → 645 g; pitch frequency 66.7 → 38.2 Hz; blade passing 200 → 153 Hz, placed in a Campbell gap (§4.6). The limiter follows the eccentricity runaway (R39) |
| Pitch law / amplitude | θ = 20° sin(ψ − φ), mean 0 | Four-bar: +45.70 / −27.13° (mean +6.1°, first harmonic 35.5°, second 3.0°); +34.25 / −19.43° at the 10.7 mm static pre-set | **Yes** | At 4000 rpm the inflow takes ≈ 15° of the ±20°, leaving ±5.5–5.8° effective. On the Stage 1 rotor the Stage 2 schedule doubles thrust (5.8 → 12.2 N) and cuts the rpm for 10 N from ≈ 5300 to ≈ 3000–3600. The 45°/25° class is the measured optimum [2] (§2.2, §4.2) |
| Pitch mechanism | "Passive cam/linkage": eccentric ring, pushrods, pitch horns; offset point moved by one linear actuator | Same topology, analysed as an exact four-bar: crank 25, rod 115.08, common Ø5 eccentric pin; ball-bearing pin joints; offset rotated 360° on a geared turntable; slot 10–16 mm | **Yes (same principle)** | Pin joints are positively constrained in both directions, so a cam follower's lift-off and impact (load reversal 66.7 times per second) are avoided. A rotary turntable gives continuous 360°, which one linear actuator cannot (§3.3, §4.1) |
| Motor / actuator choice | TBD ~270 KV direct drive, 4S, 55 g; TBD micro linear actuator ~10 N, 15 g | T-Motor V2812 KV925, 6S, 78.6 g + 4.5 : 1 9 mm GT3 belt + Tekko32 45A; Dynamixel XL330 + 68T/15T gear, 18 g | **Yes** | The required 0.27–0.44 N·m at 4000 rpm (Stage 1 rotor) or 0.93 N·m at 2290 rpm (Stage 2) is not available from a 55 g direct-drive motor; the belt lets a light high-KV motor run at its efficient 10 305 rpm (§4.6, `component_selection.md`) |
| Predicted thrust | 11.4 N at 4000 rpm (own model, reproduced: 11.43 N) | 12 N at ≈ 2290 rpm (CFD-scaled band 11.8–12.3 N; LOM-1 12.5–13.6 N 2D) [[CFD v18]] | **Yes (method)** | Re-evaluated Stage 1 design: **5.6–5.8 N at 4000 rpm** (2D), 4.4–5.8 N (3D). Inflow-coupled LOM-1, calibrated at the same radius, + 2D URANS cross-check (§2; figure e2) |
| Predicted power | 158.8 W shaft / 196.6 W electrical (FM 0.83) | 223 W shaft (band 202–364 W) / ≈ 300 W electrical (FM_shaft ≈ 0.51) [[CFD v18]] | **Yes** | Re-evaluated Stage 1: 112–183 W for 5.6–5.8 N (FM 0.22–0.39). Stage 2 power from CFD + 3D factor + 10 % tare (§2.2) |
| Estimated module mass | 0.239 kg (component-level estimate) | **0.4655 kg** (CAD v19, 61 solids; as-built range 0.461–0.474 kg) | **Yes** | CAD-volume and catalogue basis. Blades, frame and motor were the light items in the Stage 1 budget (8 g blade, 30 g for disks + ring vs 72 g for one solid Al disk, 55 g direct-drive motor) (§5; `cad_v19_report.md`) |
| Estimated T/W ratio | 4.87 | **2.63** at 12 N (2.58–2.65 as-built range) | **Yes** | Re-evaluated Stage 1 T/W is 2.37–2.49 even with 239 g. Stage 2 rests on verified mass and a thrust that two independent methods agree on (§5) |
| Material / manufacturing approach | CF spar + foam/balsa blades; Al 6061 end disks and frame (CNC/waterjet); Al 7075 Ø4 shaft; steel pushrods | Foam + 2-ply CFRP torsion-box blades on an 8 × 6 tube spar (closed mould); CFRP sandwich spiders and side plates (CNC-routed); CFRP 15 × 13 shaft and rods; Al hubs, cartridge, insert; 7075 cranks; FDM PA-CF turntable | **Yes** | Stiffness per mass against the load cases found by FEA: spar bending, frame sway, whirl, 4P, critical speed (`DFMA_template_tables.md`; `manufacturing_assembly_plan.md`) |

**Stage 1 decisions kept in Stage 2:**
- the single-offset passive pitch concept;
- 360° vectoring at constant rpm, with direction following the offset 1 : 1;
- a symmetric NACA 00xx section;
- composite blades;
- ISA design density;
- reaction torque left to the vehicle.

Note: `stage1_vs_stage2.md` §0/§5–6 still quote the earlier v19 projection (476.7 g, T/W 2.57). The tables above use the final CAD v19 value (465.5 g, T/W 2.63), which supersedes it.
