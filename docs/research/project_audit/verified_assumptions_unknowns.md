# Verified Facts, Assumptions and Unknowns - Existing Cyclorotor Design

Audit date: 2026-11-07. Scope: `cyclorotor_industry_v14_audited.py` ("v14"), `cyclorotor_industry_v13_reviewed_candidate.py`, `cyclorotor.lsp`. Nothing was executed or modified. Line numbers refer to v14 unless stated. Companion file: `existing_design_inventory.md` (full parameter table and model descriptions).

Legend: **VERIFIED** = stated directly in the files (reading only). **AUDITOR-COMPUTED** = derived by the auditor from file contents, using hand arithmetic or an independent scratch re-implementation of the code's equations; correct only if the re-implementation is faithful and not confirmed by running the macro.

---

## 1. VERIFIED (facts directly in the files)

### 1.1 Provenance and status of the code
| # | Fact | Evidence |
|---|---|---|
| V1 | v14 is a refactor of v13: hard-coded literals promoted to named parameters, one `assembly_layout()` Z source, master-parameter overwrite bug fixed, `Gui` NameError fixed, `build()` moved to end of file. No dimension, aero constant or CFD/FEM setting changed (diff, 138 hunks after stripping CR). | lines 1-5, 219-222, 1600-1645, 12142-12171, 13182-13341 |
| V2 | The file states it "has NOT been executed inside FreeCAD or OpenFOAM" and that force-sign convention, rotor direction, CAD clearances, structural support, bearing seats and CFD mesh/motion "remain validation items". | 7-10 |
| V3 | No CFD, FEM or test result files exist in the project folder; solver execution switches are all off (`PHASE6_RUN_EXTERNAL_SOLVERS`, `PHASE6_RUN_CFD_SNAPSHOT`, `PHASE6_RUN_FEM_SOLVER`, `PHASE7_RUN_SOLVER` = False). | 541, 588-590 |
| V4 | Version tags are inconsistent: `PROJECT_VERSION` "14.0-audited-candidate"; `V5_DESIGN_ID` "CYCLOPROP-V6-REV-C"; Phase 5 name "CycloProp Industry V5", part number "CYCLO-V5-001", revision "B"; docstring title "V10". | 627, 626, 1504-1506, 12, 23 |
| V5 | A comment says "the exact failures found during the previous real FreeCAD run", so an earlier revision was apparently run in FreeCAD; which revision and what output is not recorded. | 10434-10436 |
| V6 | The lsp states it is a port of v14, with the same default values, and does not implement aero / CFD / FEM / release packages. 196 of 197 compared parameters are identical; the exception is `AUDIT_ANGLE_STEP_DEG` (5 in Python, 30 in lsp). | lsp 1-32, 121; v14 410 |

### 1.2 Geometry and mechanism
| # | Fact | Evidence |
|---|---|---|
| V7 | 4 blades, orbit radius R = 100 mm, span 220 mm, chord 62 mm, NACA-type section m=0.025, p=0.40, t=0.12, pitch axis at 0.25 chord, solid extrusion of the airfoil face with 8 mm pitch shaft bore, keyway and fused 10 mm-radius root boss. | 95-104, 1905-1990 |
| V8 | Pitch mechanism: crank arm radius 44 mm on each pitch shaft; rigid rods to one fixed eccentric pin at ECC = 5.95 mm, angle 66.5 deg; rods in 4 stacked layers (7.5 mm pitch); default `KINEMATICS_MODE = "MECHANICAL_4BAR"`; rod length auto-solved (manual fallback 109.09 mm). E is a fixed point. | 111-118, 148-150, 393, 2154-2193 |
| V9 | There is no thrust-vectoring mechanism or actuator in v14 or in the lsp (no code varies ECC or ECC_ANGLE at run time; the only run-time pitch override is the manual CAD panel). | grep of v14 for "vector"; 13182-13330 |
| V10 | Drive: motor on top (`DRIVE_SIDE = "TOP"`), flange coupling, 12 mm keyed main shaft, two 28 x 12 x 8 bearing graphics in housings; upper bearing housing has no frame support (`ADD_UPPER_BEARING_CROSSMEMBER = False`) and the code's own audit flags this FAIL. | 417, 163-165, 339, 13040-13044 |
| V11 | No motor model: only a 90 x 65 x 8 mm mount plate, four plate bolts and a motor-shaft stub; no kV, torque, power, voltage, mass. | 215-217, 330-334 |
| V12 | Part densities by name: blade / spider / plate = 2700; bronze = 8800; all others (bearing, pin, washer, frame, support, rod, shaft, coupling, crank) = 7850 kg/m^3. | 3872-3889 |
| V13 | The lower pitch bearing is offset by the main bearing width (8 mm) instead of the pitch bearing width (5 mm); the code flags "review it". | 252-256 |
| V14 | Pitch and eccentric bearings have no modelled outer-race seat / retainer (the code's bearing interface audit marks them `seat_present=False`, status FAIL). | 12337-12349 |

### 1.3 Operating point, requirements and models
| # | Fact | Evidence |
|---|---|---|
| V15 | Analysis operating point: 1200 rpm, 0 m/s forward speed, rho = 1.225 kg/m^3, nu = 1.5e-5 m^2/s. RPM envelope 600-1500. | 427-429, 514, 642-643 |
| V16 | Frozen requirements in code: T >= 10 N, T/W >= 2.5, FoS >= 1.5, bearing life >= 1000 h, clearance >= 0.8 mm, pitch <= 12 deg, pitch angular acceleration <= 25,000 deg/s^2, shaft deflection <= 0.30 mm, modal separation >= 1.2, transmission angle >= 20 deg. | 637-647, 12087 |
| V17 | Aero model: quasi-steady, one strip per blade at the pitch axis, pivot velocity only, CL = 2 pi AR/(AR+2) * alpha clipped at +/-1.2, CD = 0.02 + 0.08 CL^2, no induced velocity, no wake or blade-blade interaction, no dynamic stall, no camber effect. | 4209-4349, 436-441 |
| V18 | Thrust is projected on a fixed axis (`THRUST_ANGLE_DEG` = 0, +X). | 432-433, 4320-4324 |
| V19 | The V5/V6 load-path model estimates pitch torque as |F| x 0.30 chord x 1.25, rod force = torque / crank radius x 1.15, and hard-codes `centripetal_force = 0.0`. Centrifugal force is computed in separate functions but not used in bearing, rod or shaft checks. | 881-887, 1030, 12786 |
| V20 | Bearing life uses pure radial L10 with C = 5100 N (main, "6001-2RS class") and 2750 N (pitch, "688-2RS"), explicitly labelled "ASSUMPTION / VERIFY CATALOG"; eccentric bearing has no rating. | 677-686, 12201 |
| V21 | `v6_validate_pitch_derivatives` returns `CONSISTENCY_ONLY_NOT_INDEPENDENTLY_VALIDATED` and its own comment says never label it PASS; but `v6_regression_tests` demands `"PASS"`, so the regression suite always fails that test. | 12485-12498, 12943 |
| V22 | Phase 7 overset case: `overPimpleDyMFoam`, `dynamicOversetFvMesh`, `tabulated6DoFMotion` per blade, kOmegaSST, 720 steps/rev, 2 cycles, maxCo 0.5, background mesh 96 x 96 x 32 on +/-0.3 m box; forceCoeffs reference velocity 1 m/s. Overset patches and cellZones must be created by the user (README generated). | 484-542, 5370-5455, 5933-6040, 6042-6115 |
| V23 | Phase 6 steady CFD template: `simpleFoam`, 5 m/s uniform inlet, no rotation modelling, 12 frozen rotor poses. | 563-573, 7399-8014 |
| V24 | The shaft FEM case passes `max_abs_torque_Nm` as `peak_force_n` into a force constraint. | 8605-8613 |
| V25 | The challenge rules file in the repo (`docs/research/challenge_requirements.md`, compiled by someone else, 2026-11-07, from the official PUSHPAK website) lists hard requirements: thrust >= 10 N, T/W > 2.5 on the **complete module including motor, actuator, frame and mounting hardware**, blade-pitch variation, thrust vectoring demonstrated through kinematic and performance analysis, CAD + CAE (kinematic, aerodynamic, structural). Detailed design submission due 2 December 2026. (Not independently re-verified by this audit; it is repo content.) | that file |

### 1.4 AUDITOR-COMPUTED (not in the files)
| # | Result | Basis |
|---|---|---|
| C1 | Default 4-bar rod length 109.09 mm; pitch swing -8.483 / +8.483 deg; fundamental amplitude 8.47 deg; max difference to 8.5 sin(az) = 0.52 deg (audit tolerance 1 deg is met); min crank-rod transmission angle 58.7 deg. | Re-implementation of `solve_alpha` and `rod_length_for_zero_pitch`. |
| C2 | omega = 125.66 rad/s; V = omega R = 12.57 m/s; chord Re = 51,941 at 1200 rpm (25,970 at 600; 64,926 at 1500); c/R = 0.62; AR = 3.548; code solidity N c/(2R) = 1.24 (N c/(2 pi R) = 0.395); lift slope 4.018/rad. | Hand arithmetic from parameters. |
| C3 | Quasi-steady model output at defaults: mean force vector (Fx, Fy) = (-0.008, +1.567) N at 1200 rpm. Resultant 1.57 N along about +90 deg; code would report thrust on +X as about -0.008 N. Resultant 2.46 N at 1500 rpm. Mean drive power about 2.3 W at 1200 rpm. Peak single-blade force 0.79 N. Max |alpha| 8.48 deg. | Independent re-implementation of `_phase4_blade_force` / `_phase4_cycle_analysis`. |
| C4 | In that model, forcing a sinusoidal pitch amplitude at 1500 rpm gives resultant 3.5 N (12 deg), 5.4 N (20 deg), 5.9 N (30 deg), 6.1 N (40 deg): 10 N is not reached. | Same. |
| C5 | Peak pitch angular acceleration about 1.34e5 deg/s^2 at 1200 rpm (about 3.4e4 at 600 rpm): exceeds the 25,000 deg/s^2 limit over the whole envelope. | A omega^2 with A = 8.47 deg. |
| C6 | Pitch swing for other eccentricities (D_CRANK 44): ECC 5 -> +/-7.1 deg; 10 -> +/-14.3; 15 -> +/-21.7; 20 -> +/-29.2. D_CRANK 38 -> +/-9.6; 50 -> +/-7.6 (ECC 5.95). The Phase 6 ECC candidate list therefore includes values beyond the 12 deg limit. | Same re-implementation. |
| C7 | One solid NACA blade is about 0.188 kg (approx. area 0.685 t c^2 x 220 mm x 2700); four blades about 0.75 kg vs a module budget of 0.408 kg at 10 N and T/W 2.5. Centrifugal force per blade at 1200 rpm about 296 N (0.188 kg x 0.1 m x omega^2). | Hand arithmetic; blade volume approximate (+/- few %, ignores camber, boss, bore). |
| C8 | Euler buckling load of the rod about 5.3 kN; shaft bending stress for a 10 N load on the 35 mm cantilever surrogate 2.6 MPa and deflection 0.0009 mm; bare-shaft first bending frequency 427 Hz. | Formulas at lines 998, 968, 975, 1039. |
| C9 | Phase 7 time step 6.94e-5 s; background cell size 6.25 x 6.25 x 10.3 mm; blade domain radius 111.6 mm vs adjacent pivot spacing 141.4 mm (domains overlap). | Parameters 484-508. |
| C10 | Z layout: blades z 10-230 mm, plates 0-6 and 234-240, crank plane -30..-24, rods down to -60, upper bearing 248, coupling 264, motor plate 300; overall height about 414 mm; sweep diameter about 293 mm. | `assembly_layout()` with defaults. |

---

## 2. ASSUMPTIONS (values labelled preliminary / assumed, or with no justification in the repo)

| # | Item | Value | Status in file | Why it matters |
|---|---|---|---|---|
| S1 | Pitch amplitude 8.5 deg, labelled a "research-aligned" sinusoidal law matching "recent four-bladed cyclorotor CFD studies" | 8.5 deg | Comment only (lines 47-49, 391-392); **no citation, no data file** | Sets whole force level; design is built around reproducing it. |
| S2 | Airfoil section NACA m=0.025, p=0.4, t=0.12 | | No justification or low-Re polar | Re about 2.6e4-6.5e4 is in a regime where thin cambered sections differ strongly from the thin-airfoil assumption. |
| S3 | Chord, span, R (62, 220, 100 mm) | | No sizing derivation; Phase 6 offers chord candidates 50/62/70 | Governs thrust and mass. |
| S4 | Operating RPM 1200; envelope 600-1500 | | "Frozen" requirements but no source | No motor data to check achievability. |
| S5 | CL slope = 2 pi AR/(AR+2); CL clip +/-1.2; CD0 = 0.02, K = 0.08 | | "Preliminary aerodynamic polar" (line 435) | No Reynolds, camber or stall data. |
| S6 | `V5_PITCH_LOAD_ARM_FRACTION` 0.30 chord for pitch torque | 0.30 | `ASM-003` in `v6_assumption_register` | Pitch torque and rod loads are derived from it. |
| S7 | Design load factor 1.25; rod-end factor 1.15; bearing load share 1.0; shaft overhang 35 mm | | Comments: "conservative"; `ASM-004/005` | Not derived from the geometry. |
| S8 | Imbalance 1.0 g.mm | | `V5_UNBALANCE_G_MM` | No balancing spec. |
| S9 | Fatigue: Se = 180 MPa, Sut = 550 MPa, surface factor 0.85, alt = mean = 0.5 sigma | | "preliminary screening assumption" (12094-12096), `ASM-007` | |
| S10 | Material allowables: Al 6061-T6 yield 276 MPa, steel yield 355 MPa, E 68.9 / 200 GPa | | "Preliminary ... replace with certified data" (657-658) | Steel grade "EN8 equivalent" is a label; no heat-treat condition. |
| S11 | Bearings: 6001-2RS class (28 x 12 x 8, C 5100 N, C0 2800 N) and 688-2RS class (16 x 8 x 5, C 2750 N), 604-class eccentric bearing | | `ASSUMPTION / VERIFY CATALOG` (669-686) | Not verified against any manufacturer datasheet. |
| S12 | Fits and clearances: 0.10 mm bearing seat radial clearance, 0.15 mm pitch bore clearance, 0.55 mm crank bore, 0.30 / 0.25 mm pin holes | | "fit class still needs specification" (129, 153) | No tolerance stack-up or ISO fit selection. |
| S13 | Tolerances: general 0.20 mm, shaft 0.03 mm, bearing seat 0.02 mm, hole 0.10 mm | | "preliminary design values, not manufacturing release values" (1488-1493) | |
| S14 | Uncertainty fractions 2% rpm, 1% geometry, 1% density, 10% model | | Arbitrary | Reported as +/-10.3% on all outputs but not derived. |
| S15 | Rod joints are rigid, zero-clearance, no friction; pivots on perfect bearings | | Implicit | Real pitch-angle error and loads depend on backlash. |
| S16 | Hover/static, sea-level air, uniform inflow along span | | `ASM-002` | |
| S17 | Phase 7/6 CFD numerics (domain +/-3R, 96 x 96 x 32 cells, kOmegaSST, wall functions, TI 5%, L 0.02 m, 5 m/s inlet) | | "starting values" (516-517, 505-510) | No mesh/time-step study. |
| S18 | Pitch angular acceleration limit 25,000 deg/s^2 | | Frozen requirement with no source; the design itself violates it | |
| S19 | Frame/plate/spider geometry (6 mm plates, 10 mm frame members, columns at R + 70 mm) | | Parametric defaults | No FEA or loads justify them. |
| S20 | Cost, manufacturing process labels (CNC / waterjet / turn) | | Phase 5 text only | |

---

## 3. UNKNOWNS (not in the repo, must not be invented)

### 3.1 Competition rules and evaluation conditions
(Items taken from `docs/research/challenge_requirements.md`, which itself lists these as unknown.)
- Maximum rotor envelope / dimensions.
- Power, voltage or battery limits; whether ESC, controller, wiring or battery count in the module mass (rule text says "motor, actuator, and associated mounting hardware").
- Operating condition for the 10 N requirement (static hover at sea level is assumed, not stated).
- Required safety factors; report format / page limits.
- Whether the team passed Stage 1 and the exact submission requirements for Stage 2 (deadline 2 Dec 2026 per the rules file).
- Whether the lift sign convention and direction of thrust vector that the judges want shown (angle range, speed of vectoring) - unspecified.

### 3.2 Hardware actually available or chosen
- Motor type, kV, rated torque / power, mass, shaft diameter, voltage, controller. (No motor data anywhere.)
- Thrust-vectoring actuator type, stroke, torque, mass (no actuator in the design).
- Actual bearing part numbers, dynamic / static ratings, mass, price, availability (all "class" placeholders).
- Raw material stock available: aluminium alloy and temper, steel grade, composites, 3D-print materials, hardware sizes.
- Manufacturing process capabilities, tolerances achievable, budget.

### 3.3 Measured or simulated data
- Any measured thrust, power, rpm, vibration, temperature, noise, or mass of any physical part. None exists.
- Any CFD or FEM solution for this geometry, with mesh independence and time-step studies. None exists.
- Airfoil polars at Re about 2.6e4-6.5e4 for the chosen section (and with pitch rate / curved flow). `V6_POLAR_CSV` is empty.
- Whether the macro (v14) builds and passes its audits in FreeCAD: collision results, B-rep validity, `mass_report()` output (actual module mass), exported STEP/STL. Unknown; the code declares it untested. FreeCAD version, OpenFOAM flavour (ESI vs Foundation), CalculiX / Gmsh versions are not stated.
- Whether the lsp builds in AutoCAD (full AutoCAD with ActiveX required). Never run.
- The literature basis of 8.5 deg, the NACA section, and the "four-bladed cyclorotor CFD studies" cited in comments.
- Real rotor mass and moment of inertia, blade pitch inertia, balancing precision.
- Pitch-mechanism friction, backlash, rod-end play; real joint clearances.
- Induced velocity / internal flow field of this rotor (affects true effective angle of attack and thrust).
- Which earlier revision was "run in FreeCAD" and what failed (line 10434).

---

## 4. Recommendations

### 4.1 Retain
| Item | Reason |
|---|---|
| 4-bar solver (`solve_alpha`, rod-length search, closure sweep, transmission angle) and the `ECC / D_CRANK` to pitch-amplitude relation | Independent re-implementation reproduces the stated +/-8.48 deg swing, symmetric, with 58.7 deg minimum transmission angle; the model is small, closed-form and cheap to check. |
| Parametric single-source structure of v14 (named parameters, `assembly_layout()`, V6 master object) | Removes the earlier silent-overwrite bug and gives one place to change geometry; reuse for any redesign. |
| Requirement matrix SYS-001..013 and the "never auto-pass an OPEN gate" philosophy | Honest status labelling; matches the official criteria categories (thrust, T/W, kinematics, aero, structure, manufacturability). |
| Overset motion-table generation (unwrapped yaw, translation relative to initial pose) and motion audit | Reusable for any later transient CFD; the time-step and CofG logic is clear. |
| lsp port (as a cross-check CAD) | Matches v14 parameters; useful for drawings if AutoCAD is the required deliverable tool. |
| Assembly Z-stack and clearance audit concept | The architecture (blades between plates, linkage plane below, common eccentric pin) is workable for visualisation. |

### 4.2 Redesign
| Item | Reason |
|---|---|
| Thrust definition and axis | Replace fixed `THRUST_ANGLE_DEG` projection with the actual mean force vector (magnitude and angle); otherwise reported thrust and every dependent metric is wrong for the default pitch phase (C3). |
| Aerodynamic model | Current model gives 1.6-2.5 N at 1200-1500 rpm and cannot reach 10 N at any pitch amplitude (C3, C4). Need an induced-flow / double-multiple-streamtube or equivalent model, low-Re polars, dynamic-stall treatment, and a decision on which of R, chord, span, rpm and pitch amplitude must change. Validate trend against CFD, then against a thrust stand. |
| Mass budget | 0.408 kg for the whole module (rules file, C7). Solid aluminium blades alone exceed it; blades, spiders, shaft, frame must be re-architected (hollow or sandwich blades, carbon or printed spars, lighter frame), and the motor mass included. |
| Thrust vectoring | Mandatory per the rules file but absent here (V9). Needs an actuated eccentric (phase, and probably magnitude), with its own mass and kinematic study. |
| Pitch acceleration / inertia | 1.3e5 deg/s^2 at 1200 rpm exceeds the code's own limit by 5x (C5); rod and bearing loads from pitching inertia and centrifugal moment are missing. Lighter blades, smaller amplitude, or lower rpm; include these loads. |
| Load path for structure | Add centrifugal load (about 296 N/blade), inertial pitch torque, propeller moment, shaft as a two-support beam with rotor mass, bearing stiffness. Replace the 35 mm cantilever surrogate. |
| Upper bearing support | Currently no load path (V10). Either restore a crossmember or use a single cantilevered bearing pair with proper analysis. |
| Pitch and eccentric bearing seats; pitch-bearing offset (8 mm vs 5 mm) | Missing seats make the code's own interface audit fail (V13, V14). |
| CFD setup | Normalise force coefficients by blade speed, enlarge domain, define overset zones, add y+ and mesh/time-step studies; do not use the frozen-pose 5 m/s steady case for thrust. |
| FEM torque-as-force bug and load cases | Shaft FEM case applies torque as force (V24). Add combined aero + centrifugal + inertial cases. |
| Release gate logic | `v6_regression_tests` can never pass (V21); `audit_rotating_envelope` has stale literals; `RUN_PHASEn_ON_BUILD` flags are dead. |

### 4.3 Verify experimentally (or with independent tools) before relying on numbers
| Item | How / why |
|---|---|
| Airfoil lift/drag at Re 2.6e4-6.5e4 including pitch-rate effects | Wind tunnel or published low-Re data; the whole thrust estimate rests on CL slope and CL clip assumptions (S5). |
| Static thrust and power vs rpm, eccentricity and phase on a thrust stand | Only way to confirm the 10 N claim and the thrust vector direction; compare with the quasi-steady and CFD predictions. |
| Motor/ESC performance at the needed torque and speed | Motor data are unknown (3.2); required mechanical power from the code (about 2.3 W) excludes drive losses and mechanism friction. |
| Real module mass | Run `mass_report()` in FreeCAD, then weigh parts; the density rules are name-matched (V12). |
| Pitch mechanism: backlash, friction, joint clearance effect on pitch curve | Bench-measure pitch angle vs rotor angle with a dial/encoder; the model has zero clearance (S15). |
| Vibration and balance at 1200 rpm | Rotor dynamics model is a bare-shaft surrogate (C8); measure with accelerometer or at least run-up test. |
| Bearing fits, life and temperature | Vendor datasheets; load estimates must include centrifugal loads (A5 in inventory). |
| Run the macro in FreeCAD and the lsp in AutoCAD | Neither has a recorded successful run; collision audit, B-rep validity, mass, and exports are unverified (V2, V6). |
| Literature support for 8.5 deg and the section choice | Add citations or replace (S1, S2). |

Order of work suggested by the evidence: (1) fix the thrust-axis definition and re-run the screening to see the true force magnitude; (2) settle mass budget and blade architecture; (3) add thrust vectoring; (4) only then spend effort on CFD/FEM cases and manufacturing detail.
