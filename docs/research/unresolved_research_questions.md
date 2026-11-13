# Unresolved Research Questions and Next Actions

Version 0.1, 2026-11-07.

## A. Questions for the team (blocking)
1. **Did we qualify for Stage 2?** The Stage 2 detailed design is due 02 Dec 2026. This sets the whole schedule: research depth versus producing the CAE package.
2. What was submitted in Stage 1 (sizing, mass, concept)? Stage 2 should be consistent with it, or justify any change.
3. Manufacturing access: 3D printer type and material, CNC, laser cutter, carbon-fibre stock?
4. Does the module mass include the ESC or controller? Ask the organisers.

## B. Technical unknowns
| # | Question | Why it matters | How to resolve |
|---|---|---|---|
| T1 | Realistic FM / power loading at T ≈ 10–12 N, R ≈ 100–150 mm | Sets motor mass, which dominates T/W | Calibrate low-order model on 0101 data; 2D CFD; 0206 full-text figures |
| T2 | Effective amplitude achievable with a four-bar at about 40°, and the asymmetry it produces | Mechanism geometry | `tools/cyclo/kinematics.py` sweep (solver validated) |
| T3 | Stationary end plates: support structure and how they coexist with the rotating eccentric hub | Possible FM gain from 0.54 to 0.72 | Read 0206 in full; CAD packaging study |
| T4 | Blade construction for torsional stiffness under about 100 N centrifugal load at our rpm | Mass and flexibility | Structural calc + FEA; see 0101 Table 2.1, 0411 |
| T5 | Thrust-vector trimming range needed (lateral force, rpm-dependent tilt) | Servo range | 0101 data; CFD force-direction output |
| T6 | Low-Re polars (Re 4–9e4) for NACA 0012/0015 | Low-order model | UIUC low-Re airfoil database; XFOIL with caution |
| T7 | ANSYS Student cell limit and sliding-mesh/overset availability in 2026 R1 | CFD plan | Check licence documentation and a test case |
| T8 | 3 vs 4 blades at our scale | Mass versus performance | Low-order model + 2D CFD |

## C. Literature not yet read (priority)
- PAPER_0216 Shi et al. 2023 (pivot point and camber), HAL copy, open in a browser.
- Shrestha 2017 (PAPER_0112): open access, but blocked to scripts.
- Adams 2013 cam (0408), Gagnon 2018 aeroelastic (0411/0215): open PDFs returned 403.
- Benedict thesis figures: power-loading curves need careful digitising, and must be marked [FIG~].
- Jarugumilli thesis (0410), Halder theses, forward-flight UMD papers.
- Gagnon OpenFOAM 3D chapter (0313); VAWT CFD guideline papers in full (0301–0305).
- NACA TM-727 (Strandgren); UBI plasma-actuator paper (MDPI Actuators 2023).
- India-specific cyclorotor literature: none found yet.

## D. Data-quality issues to fix
- Normalise the `verdict` column of `paper_catalog.csv`. Streams used different wording.
- Solidity definitions differ: N·c/(2πR) vs N·c/(2R). The v14 code uses N·c/(2R). The catalog must always state which one.
- The Benedict thesis is inconsistent about NACA 0015 vs 0010 between chapters.

## Next actions (in order)
1. Confirm Stage 2 status with the team.
2. Build the low-order performance model (streamtube + dynamic stall) and calibrate it on 0101.
3. Mass model of the module, by component, linked to the sizing sweep.
4. Score architectures A0–A6 against the official weights.
5. 2D CFD pilot case (Benedict optimum rotor as the validation benchmark).
6. Read the priority unread papers above.

## v0.2 additions (2026-11-07)
- Stage 2 confirmed (team). Open-source toolchain chosen (team).
- **Team action: install WSL2 Ubuntu 24.04** (`wsl --install -d Ubuntu-24.04`, needs admin, may need a reboot), then OpenFOAM v2606. This blocks gate G0 (10 Nov).
- Battery in the module mass? (organisers). Mechanical research found no 6S micro ESC. Recheck the ESC choice against the drive voltage.
- Motor current margin at 1.1–1.4 N·m rotor torque (LOM-1) versus the 0.8 N·m assumed in the mechanical research. Re-run the motor/belt sizing with the LOM-1 torque.
- Read PAPER_0321 (Kasper 2022, OpenFOAM overset cyclorotor) manually in a browser. The repository blocks automated access.
- Verify the GCI formulas against Celik et al. 2008 before reporting (CFD agent wrote them from memory).
- Verify the UNVERIFIED rows in `component_catalog.csv` before ordering or claiming masses.
