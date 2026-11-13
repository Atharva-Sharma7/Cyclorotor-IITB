# Existing Design Inventory - Cyclorotor CAD / Analysis Project

Audit date: 2026-11-07. Auditor read the files only; nothing was executed, modified or installed.
Line numbers refer to `cyclorotor_industry_v14_audited.py` ("v14") unless another file is named.
Any number marked **(computed by auditor)** was derived by the auditor, either by hand from the parameters or with an independent re-implementation of the code's equations in a scratch script (not the project files). Such numbers are not in the repo.

---

## 1. Files, purpose and version lineage

| File | Size / lines | Date | Purpose |
|---|---|---|---|
| `cyclorotor_industry_v14_audited.py` | 13,341 lines (CRLF line endings) | Nov 4 19:13 | Latest FreeCAD Python macro. Single-file parametric CAD + kinematics + screening analysis + manufacturing docs + OpenFOAM / CalculiX case generation. Auto-calls `build()` at the end of the file (lines 13339-13341) unless env var `CYCLOPROP_NO_AUTOBUILD` is set. |
| `cyclorotor_industry_v13_reviewed_candidate.py` | 13,174 lines (LF) | Oct 12 23:21 | Previous revision. Same architecture and parameters; v14 is a refactor plus bug fixes (section 7). |
| `cyclorotor.lsp` | 1,430 lines | Nov 4 19:24 | AutoLISP/ActiveX (VLA) port of v14 CAD + kinematics + simple audits (section 8). No aero / CFD / FEM. |
| `Autodesk_AutoCAD_Mechanical_2027_0_1_English_en-US_setup_webinstall.exe` | 34 MB | Nov 7 15:02 | AutoCAD Mechanical 2027 web installer. Ignored, not run. |

### 1.1 Version lineage as stated in comments (headers lines 1-47, 12062-12075, and scattered comments)

The file never contains a complete V4-to-V14 change log. Only the following can be stated from comments; versions with no description are listed as "not documented".

| Version | What the comments say | Line refs |
|---|---|---|
| V4 | Parametric cyclorotor with "existing CAD/kinematics/CFD/FEM scaffolding"; "physically consistent linkage". Original eccentricity ECC = 15 mm. | 14-16, 53-61 |
| V5 | "Revision B engineering-control upgrade of the v4": requirements + analysis + verification layer. Default `KINEMATICS_MODE` becomes `MECHANICAL_4BAR` (rigid constant-length rods, +/-8.48 deg symmetric swing). ECC 15 -> 5.95 mm and `ECC_ANGLE_DEG` 66.5 so the rigid rod reproduces an 8.5 deg sinusoid; rod length auto-solved for symmetric swing; `audit_pitch_law` no longer passes trivially; added missing `_phase7_write_text`; fixed a wrong MotionReference label. | 14-16, 53-61 |
| V6 | "Revision C / V6": corrected bearing interfaces, kinematic derivative indexing, master parameter control, spanwise aero screening, load-path traceability, rotor dynamics, imbalance, uncertainty, regression tests, release gates. Design ID `CYCLOPROP-V6-REV-C`. | 626-634, 12078-12080 |
| V7 - V9 | Not documented in this file. (Phase 7 transient overset CFD exists, lines 466-545, 5030-7245, but no version tag.) Comment at 10434-10436 refers to "the exact failures found during the previous real FreeCAD run", so some earlier revision was apparently run in FreeCAD; which one is not recorded. | 10432-10436 |
| V10 | "Assembly-correction candidate" (title strings at lines 12 and 23). Assembly geometry corrections listed at lines 32-51 (pitch shafts through crank plane, common eccentric pin, main shaft overlapping coupling, housings tied to frame, etc.). | 12, 23, 32-51 |
| V11 | Manual pitch panel added (`show_manual_pitch_panel`, +/-90 deg sliders, lines 13182-13330). Upper bearing crossmember removed "per user request"; upper housing left unsupported. | 12062-12066, 13182 |
| V12 | "Corrected review candidate"; "conservative source-level fixes from the external audits. This file has NOT been executed inside FreeCAD or OpenFOAM. Aerodynamic force-sign convention, rotor direction, CAD clearances, structural support, bearing seats, and CFD mesh/motion remain validation items." | 5-10 |
| V13 | Review notes at 12062-12075: file passes AST parse; truncation claim by another tool referred to a different file; aero model, lift sign, thrust axis, rotor direction, spanwise induced-flow / tip-loss "remain unvalidated"; shaft stress routine is an axial-thrust assumption only; OpenFOAM mesh boundary topology, bolt/nut placement, 6DoF STL reference pose and real FreeCAD checks "require application-level tests". | 12062-12075 |
| V14 | "Audited candidate": hard-coded detail dimensions moved to named parameters (lines 219-368), single `assembly_layout()` Z source (1600-1645), master-parameter overwrite bug fixed (12142-12171), undefined `Gui` reference fixed (13182-13186), entry point moved to end of file, output dir made OS-independent (83-88). `PROJECT_VERSION = "14.0-audited-candidate"` (line 627). Header still says "NOT executed inside FreeCAD or OpenFOAM" (line 8). | 1-10, 219-368 |

Labelling inconsistencies inside v14 (cosmetic but confusing for traceability): `V5_DESIGN_ID = "CYCLOPROP-V6-REV-C"` (626); `PHASE5_PROJECT_NAME = "CycloProp Industry V5"` and `PHASE5_PART_NUMBER = "CYCLO-V5-001"`, revision "B" (1504-1506); output folder name `cycloprop_v6_industry` (85-88); docstring title still "V10" (lines 12, 23); the docstring also still claims 'Main-shaft bearing housings are physically tied into a stationary frame' (line 39), which is no longer true for the upper housing.

---

## 2. User parameters (v14)

The complete machine-extracted table (all 411 top-level named constants in the parameter and control sections, with line numbers) is in **Appendix A** at the end of this file. The table below is the curated set that defines the rotor, mechanism, drive and analysis assumptions. All lengths are mm unless stated; "R" below always means the pitch-axis orbit radius.

### 2.1 Rotor and blade

| Name | Value | Unit | Meaning | Line |
|---|---|---|---|---|
| `N_BLADES` | 4 | - | Blade count (validated `== 4` by v5/v6 checks, lines 783, 12282) | 95 |
| `R` | 100.0 | mm | Radius of the circle on which blade pitch axes orbit | 96 |
| `SPAN` | 220.0 | mm | Blade span (axis parallel to rotor shaft) | 97 |
| `CHORD` | 62.0 | mm | Blade chord, constant along span | 98 |
| `NACA_M` / `NACA_P` / `NACA_T` | 0.025 / 0.40 / 0.12 | fraction of chord | Max camber / position of max camber / thickness (4-digit family, "2.5-4-12" if written as m,p,t) | 100-102 |
| `NACA_POINTS` | 48 | - | Points per surface for spline | 103 |
| `PIVOT_FRAC` | 0.25 | fraction of chord from LE | Pitch axis at quarter chord | 104 |
| `BLADE_PROFILE` | "NACA" | - | "NACA" or "FLAT" | 107 |
| `FLAT_BLADE_T` | 3.5 | mm | Thickness if FLAT | 108 |
| `ROOT_BOSS_R` | 10.0 | mm | Fused root boss radius | 128 |
| `ROOT_BOSS_H` / `ROOT_BOSS_Z0` | 12.0 / -3.0 | mm | Boss height / start relative to blade datum | 230-231 |
| `PIVOT_SHAFT_R` | 4.0 | mm | Pitch shaft radius (8 mm diameter), "fit class still needs specification" | 129 |
| `PIVOT_CLEARANCE` | 0.15 | mm | Radial clearance, blade bore over pitch shaft ("preliminary") | 126 |
| `BLADE_Z0` | `PLATE_T + BLADE_GAP` = 10.0 | mm | Z of blade root datum (above lower plate) | 125 |
| Blade material | Aluminium 6061-T6 (via name matching: "blade", "spider", "plate" -> 2700 kg/m^3) | - | `_density_for_object` | 3872-3889 |

Blade construction (`make_blade_local`, 1905-1960): solid extrusion of the airfoil face along span; local x = chord direction from -0.25c to +0.75c (LE at -x, TE at +x), pitch axis at local origin; pitch-shaft bore + keyway cut; fused root boss. No hollowing, ribs or spar: the blade is a **solid** aluminium extrusion in the CAD.

### 2.2 Pitch linkage

| Name | Value | Unit | Meaning | Line |
|---|---|---|---|---|
| `D_CRANK` | 44.0 | mm | Crank arm **radius** (pitch axis to crank pin), not diameter (comment line 111) | 111 |
| `ECC` | 5.95 | mm | Distance of fixed eccentric (steering) point E from rotor centre | 112 |
| `ECC_ANGLE_DEG` | 66.5 | deg | Direction of E from rotor centre (fixed; E = ECC*(cos,sin)) | 113 |
| `THETA_DEG` | 0.0 | deg | Initial rotor angle | 114 |
| `TANGENT_SENSE` | -1 | - | Chord tangent = azimuth + TANGENT_SENSE*90 deg, i.e. chord LE->TE vector points at azimuth-90 deg when pitch = 0 | 115 |
| `AUTO_ROD_LENGTH` | True | - | Rod length auto-solved for symmetric pitch swing | 117 |
| `MANUAL_ROD_LENGTH` | 109.09 | mm | Used if AUTO is False | 118 |
| Rod length, auto | **109.09 mm** | mm | **computed by auditor** (same algorithm, lines 2154-2193) - matches `MANUAL_ROD_LENGTH` to 0.01 mm | - |
| `ROD_W` / `ROD_T` | 9.0 / 3.5 | mm | Rod width / thickness | 148-149 |
| `ROD_LAYER_GAP` | 4.0 | mm | Gap between stacked rod layers (7.5 mm pitch) | 150 |
| `ROD_EYE_R` / `ROD_EYE_BORE_R` / `ROD_EYE_T` | 6.0 / 2.45 / 5.0 | mm | Rod eye hardware | 183-185 |
| `ROD_PIN_R` | 2.2 | mm | Rod pin radius | 188 |
| `CRANK_W` / `CRANK_T` | 12.0 / 6.0 | mm | Crank arm width / thickness | 144-145 |
| `CRANK_Z_GAP` | 24.0 | mm | Axial gap between lower plate and crank plane | 147 |
| `KINEMATICS_MODE` | "MECHANICAL_4BAR" | - | Other modes: SINUSOIDAL_RESEARCH, GEOMETRIC_ECCENTRIC (IDEAL_CYCLOIDAL alias) | 393 |
| `PITCH_AMPLITUDE_DEG` | 8.5 | deg | Target (research-style) sinusoid amplitude; used literally only in SINUSOIDAL mode and as audit target | 395 |
| `PITCH_PHASE_DEG` / `PITCH_SIGN` | 0.0 / 1.0 | deg / - | Phase and sign of sinusoid | 396-397 |

### 2.3 Plates, spiders, shaft, bearings, frame, drive

| Name | Value | Unit | Meaning | Line |
|---|---|---|---|---|
| `PLATE_T` | 6.0 | mm | Spider/plate thickness (aluminium) | 121 |
| `BLADE_GAP` | 4.0 | mm | Axial gap blade end to plate | 122 |
| `HUB_R` / `SPIDER_ARM_W` / `SPIDER_RIM_W` | 18.0 / 16.0 / 12.0 | mm | Spider hub radius / arm width / rim width | 136-138 |
| `SPIDER_BOLT_R` / `_PC` / `_N` | 2.1 / 13.0 / 6 | mm / mm / - | Spider hub bolt radius, pitch-circle radius, count | 139-141 |
| `SHAFT_R` | 6.0 | mm | Main shaft radius (12 mm dia.), "fit class still needs specification" | 153 |
| `SHAFT_BOTTOM` / `SHAFT_TOP_EXT` | -44.0 / 72.0 | mm | Shaft extents (BOTTOM only used in bottom-drive layout) | 154-155 |
| `BEARING_OUTER_R` / `INNER_R` / `WIDTH` | 14.0 / 6.0 / 8.0 | mm | Main bearing graphic 28 x 12 x 8 | 163-165 |
| `PITCH_BEARING_OUTER_R` / `INNER_R` / `WIDTH` | 8.0 / 4.0 / 5.0 | mm | Pitch bearing graphic 16 x 8 x 5 ("688-class") | 170-172 |
| `ECC_BEARING_OUTER_R` / `INNER_R` / `WIDTH` | 6.0 / 2.0 / 4.0 | mm | Eccentric-pin bearing 12 x 4 x 4 | 199-201 |
| `ECC_PIN_R` | 1.8 | mm | Eccentric pin radius | 198 |
| `MAIN_BEARING_HOUSING_R` | 17.0 | mm | Housing seat boss radius (housing OD = 17 + 4 wall) | 191, 314 |
| `FRAME_MARGIN` / `FRAME_COLUMN_R` | 70.0 / 6.0 | mm | Side columns at R + 70 = 170 mm, 6 mm radius | 192-193 |
| `FRAME_MEMBER_W` / `_T` | 50.0 / 10.0 | mm | Cross-member width / thickness | 194-195 |
| `COUPLING_HUB_R` / `_HUB_L` / `_FLANGE_R` / `_FLANGE_T` | 15 / 18 / 21 / 5 | mm | Flange coupling | 208-211 |
| `MOTOR_MOUNT_W` / `_D` / `_T` | 90 / 65 / 8 | mm | Motor mounting **plate** only (no motor model, see section 2.6) | 215-217 |
| `DRIVE_SIDE` | "TOP" | - | Motor above the rotor | 417 |
| `ADD_UPPER_BEARING_CROSSMEMBER` | False | - | Upper bearing housing has **no** frame support in this configuration | 339 |

### 2.4 Operating point, air and aero-model constants

| Name | Value | Unit | Meaning | Line |
|---|---|---|---|---|
| `ANALYSIS_RPM` (= `V5_OPERATING_RPM`, `PHASE7_RPM`) | 1200.0 | rpm | Operating point for all analyses | 427, 651, 485 |
| `FORWARD_SPEED_MPS` | 0.0 | m/s | Hover / static | 428 |
| `AIR_DENSITY_KG_M3` | 1.225 | kg/m^3 | ISA sea level | 429 |
| `PHASE7_KINEMATIC_VISCOSITY` | 1.5e-5 | m^2/s | Air | 514 |
| `THRUST_ANGLE_DEG` / `THRUST_SIGN` | 0.0 / 1.0 | deg / - | Direction in which "thrust" is projected: +X axis | 432-433 |
| `CL_MAX` / `CL_MIN` | 1.20 / -1.20 | - | Lift-coefficient clip (STALL_MODEL "CLIP") | 436-440 |
| `CD0` / `CD_K` | 0.020 / 0.080 | - | Parabolic drag polar, CD = CD0 + K*CL^2 | 438-439 |
| `USE_FINITE_WING_CL_SLOPE` | True | - | CL slope = 2*pi*AR/(AR+2), AR = SPAN/CHORD | 441, 4209-4214 |
| `V6_POLAR_CSV` | "" | - | Optional airfoil polar file; empty -> internal analytic model | 12088 |
| `V6_SPANWISE_STATIONS` | 12 | - | Spanwise strips (all identical in practice, see 4.3) | 12089 |

### 2.5 Materials and strength allowables (all "preliminary" per comments)

| Name | Value | Unit | Line |
|---|---|---|---|
| `BLADE_YIELD_MPA` (= `V5_AL6061T6_YIELD_MPA`) | 276.0 | MPa | 444, 660 |
| `SHAFT_YIELD_MPA` (= `V5_STEEL_YIELD_MPA`) | 355.0 | MPa | 445, 661 |
| `PHASE6_FEM_BLADE_YOUNGS_MODULUS_MPA` / `_POISSON` / `_DENSITY` | 68900 / 0.33 / 2700 | MPa / - / kg/m^3 | 580-582 |
| `PHASE6_FEM_SHAFT_YOUNGS_MODULUS_MPA` / `_POISSON` / `_DENSITY` | 200000 / 0.30 / 7850 | MPa / - / kg/m^3 | 584-586 |
| `V5_ROD_E_MPA` / `V5_ROD_NU` | 200000 / 0.30 | MPa / - | 667-668 |
| `V6_FATIGUE_SE_MPA` / `V6_FATIGUE_UTS_MPA` / `V6_FATIGUE_SURFACE_FACTOR` | 180 / 550 / 0.85 | MPa / MPa / - | 12094-12096 |
| Density rules in `_density_for_object` | Al 2700; bronze 8800; everything else (bearing, pin, washer, frame, support, rod, shaft, coupling, crank) 7850 | kg/m^3 | 3872-3889 |
| Phase 5 material labels | Al 6061-T6; "Steel / EN8 equivalent"; SS 304; bronze alloy | - | 1517-1520 |

### 2.6 Motor, RPM envelope, requirements

| Name | Value | Unit | Meaning | Line |
|---|---|---|---|---|
| Motor specification | **none in code** | - | Only a mount plate (90 x 65 x 8 mm), 4 plate bolts (M3.6-ish radius 1.8) and a "motor shaft stub" exist. No kV, torque, power, mass or voltage anywhere. | 215-217, 330-334, 1535 |
| `V5_MIN_RPM` / `V5_MAX_RPM` | 600 / 1500 | rpm | Frozen RPM envelope | 642-643 |
| `V5_RPM_ENVELOPE`, `V5_WIND_ENVELOPE_MPS`, `V5_ECCENTRICITY_ENVELOPE_MM` | [600,900,1200,1500], [0,2.5,5], [5,10,15,20] | rpm / m/s / mm | Sweeps; `V5_ECCENTRICITY_ENVELOPE_MM` never referenced | 654-656 |
| `V5_TARGET_THRUST_N` / `V5_TARGET_TW` | 10.0 / 2.5 | N / - | "Frozen system requirements" (match docs/research/challenge_requirements.md hard requirements) | 637-638 |
| `V5_MIN_STRUCTURAL_FOS` | 1.50 | - | | 639 |
| `V5_MIN_BEARING_LIFE_H` | 1000.0 | h | | 640 |
| `V5_MIN_CLEARANCE_MM` | 0.80 | mm | (but `CLEARANCE_WARNING_MM` = 1.0, line 412) | 641 |
| `V5_MAX_PITCH_DEG` | 12.0 | deg | | 644 |
| `V5_MAX_ANGULAR_ACCEL_DEG_S2` | 25000 | deg/s^2 | Pitch angular acceleration limit | 645 |
| `V5_MAX_SHAFT_DEFLECTION_MM` | 0.30 | mm | | 646 |
| `V5_MIN_MODAL_SEPARATION` | 1.20 | - | | 647 |
| `V6_MIN_TRANSMISSION_ANGLE_DEG` | 20.0 | deg | | 12087 |
| `V5_MAIN_BEARING_DYNAMIC_C_N` / `STATIC_C0_N` | 5100 / 2800 | N | "6001-2RS class" candidate; status "ASSUMPTION / VERIFY CATALOG" | 677-679 |
| `V5_PIVOT_BEARING_DYNAMIC_C_N` | 2750 | N | "688-2RS" candidate; static rating deliberately None | 685-686, 12191 |
| `V5_PITCH_LOAD_ARM_FRACTION` | 0.30 | - | Pitch-torque arm = 0.30*chord (assumption) | 689 |
| `V5_SHAFT_OVERHANG_MM` | 35.0 | mm | Cantilever length used for shaft bending screen | 690 |
| `V5_DESIGN_LOAD_FACTOR` / `V5_ROD_END_FACTOR` | 1.25 / 1.15 | - | | 692, 696 |
| `V5_UNBALANCE_G_MM` | 1.0 | g.mm | Imbalance, assumed | 693 |

### 2.7 CFD / FEM settings (detail in section 5)

| Name | Value | Unit | Line |
|---|---|---|---|
| `PHASE7_SOLVER` | "overPimpleDyMFoam" | - | 484 |
| `PHASE7_CYCLES` / `PHASE7_STEPS_PER_REV` | 2.0 / 720 | rev / - | 488-489 |
| `PHASE7_BACKGROUND_CELLS` / `PHASE7_BLADE_CELLS` (unused) | (96,96,32) / (48,12,48) | cells | 507-508 |
| `PHASE7_MAX_COURANT` | 0.5 | - | 509 |
| `PHASE7_TURBULENCE_MODEL` / `_INTENSITY` | kOmegaSST / 0.05 | - | 515-516 |
| `PHASE7_BLADE_DOMAIN_RADIUS_M` | max(1.8*CHORD, 0.060 m) = 0.1116 m **(computed by auditor)** | m | 495-498 |
| `PHASE6_OPENFOAM_APP` | simpleFoam (steady) | - | 570 |
| `PHASE6_CFD_INLET_SPEED_MPS` | 5.0 | m/s | 571 |
| `PHASE6_CFD_SNAPSHOT_ANGLES_DEG` | 0,30,...,330 | deg | 563 |
| `PHASE6_FEM_MESH_MAX_MM` / `_MIN_MM` | 4.0 / 1.5 | mm | 577-578 |
| `PHASE6_RPM_CANDIDATES` | 600, 900, 1200, 1500 | rpm | 610 |
| `PHASE6_ECC_CANDIDATES_MM` | 5, 10, 15, 20 | mm | 611 |
| `PHASE6_CHORD_CANDIDATES_MM` | 50, 62, 70 | mm | 612 |
| `PHASE6_CRANK_CANDIDATES_MM` | 38, 44, 50 | mm | 613 |

### 2.8 Derived quantities (computed by auditor, 1200 rpm, default parameters)

| Quantity | Value | How |
|---|---|---|
| Angular speed omega | 125.66 rad/s | 2*pi*1200/60 |
| Pitch-axis speed V = omega*R | 12.57 m/s (600 rpm: 6.28; 900: 9.42; 1500: 15.71) | |
| Chord / radius c/R | 0.62 | 62/100 |
| Aspect ratio AR = SPAN/CHORD | 3.548 | line 4475 definition |
| Solidity, code definition `N*c/(2R)` | **1.24** | line 4476-4478 (`_phase4_geometry_metrics`, 4473-4487) |
| Solidity, `N*c/(2*pi*R)` (rotor-disc style) | 0.395 | auditor's alternative; code does not use it |
| Reduced frequency c/(2R) | 0.31 | auditor |
| Chord Reynolds number Re = V*c/nu | **51,941** at 1200 rpm; 25,970 at 600 rpm; 64,926 at 1500 rpm | V*0.062/1.5e-5 (same formula as line 12602) |
| Blade area (one) | 0.01364 m^2; total 0.05456 m^2 | 62 x 220 mm |
| Projected frontal area 2R x SPAN | 0.0440 m^2 | line 4481 |
| Finite-wing lift slope used | 4.018 per rad (= 0.0701 per deg) | 2*pi*AR/(AR+2) |
| Rotor sweep radius to blade tip/TE | R + hypot(0.75c, max(t/2)) = 146.65 mm; sweep diameter about 293 mm | `audit_rotating_envelope` formula, lines 3442-3454 |
| Pitch swing produced by default 4-bar | -8.483 / +8.483 deg (fundamental amplitude 8.47 deg; max deviation from 8.5*sin = 0.52 deg) | independent re-implementation of `solve_alpha` + `rod_length_for_zero_pitch` |
| Geometric "ideal" steering law amplitude asin(ECC/R) | 3.41 deg | for GEOMETRIC_ECCENTRIC mode (not the default) |
| Min transmission angle (crank-rod) over 360 deg | 58.7 deg (requirement 20 deg) | auditor re-implementation of lines 12376-12456 |
| Peak pitch angular acceleration | about 1.34e5 deg/s^2 at 1200 rpm (= A*omega^2 with A = 8.47 deg); about 3.4e4 deg/s^2 at 600 rpm | vs `V5_MAX_ANGULAR_ACCEL_DEG_S2` = 25,000 (line 645): **limit exceeded across the whole 600-1500 rpm envelope** |
| Euler buckling load of rod (pinned, K=1, weak axis 9 x 3.5 mm, L=109.09) | 5.33 kN | line 998 formula |
| Approx. mass of one solid NACA blade | about 0.188 kg (area approx 0.685*t*c^2 = 316 mm^2; x 220 mm; 2700 kg/m^3) | rough, ignores camber/boss/bore |
| Centrifugal force per blade at 1200 rpm | about 296 N (m*R*omega^2 with 0.188 kg, 0.1 m) | auditor; the code computes `Fc` (lines 1030, 12786) but never feeds it into bearing / shaft / rod loads (the V5 loop hard-codes `centripetal_force = 0.0`, line 887) |
| Module-mass budget implied by 10 N and T/W 2.5 | 0.408 kg | 10/(2.5*9.80665), per docs/research/challenge_requirements.md. Four solid-Al blades alone are about 0.75 kg (auditor estimate). |

Assembly Z levels from `assembly_layout()` (lines 1606-1645), **computed by auditor** from defaults: lower plate 0 to 6; blades 10 to 230; upper plate 234 to 240; crank plane -30 to -24; rod layers from -37.5 (top) down to -60; lower main bearing starts z = -16; upper main bearing z = 248; coupling z = 264; motor plate z = 300; eccentric pin bottom -66; eccentric post bottom -98; eccentric base bottom -106. Overall assembly height about 414 mm (-106 to 308) **(computed by auditor)**.

---

## 3. Rotor architecture

- **Rotor type**: vertical-axis cycloidal rotor (cyclorotor / cycloidal propeller): 4 blades, spanwise axis parallel to the main shaft (Z), pitch axes on a circle of radius R = 100 mm, 90 deg spacing (`2*pi*i/N_BLADES`, line 2306). Blades sit between a lower and an upper aluminium "spider" (plate with hub, 4 arms, rim; `make_spider_zero`, 2394).
- **Pitch mechanism**: passive crank + rod "fixed-eccentric" mechanism. Each blade has a pitch shaft (8 mm) through its pitch axis. A crank arm (radius `D_CRANK` = 44 mm) is keyed to the pitch shaft below the lower plate (crank plane z = -30..-24). A rod links each crank pin to a **common fixed eccentric pin E** (offset 5.95 mm from rotor centre at 66.5 deg), supported on a stationary post underneath. The four rods are stacked in four layers (7.5 mm pitch) so they can share the same pin. Because E is off-axis, a rigid rod of fixed length forces a once-per-revolution pitch oscillation. This is a four-bar loop per blade: ground (rotor centre / E), rotating spider radius arm R, crank D_CRANK, rod L.
- **Solver**: `solve_alpha` (2091): solves |P + D*u(alpha) - E| = L (circle intersection), picks the branch nearest the tangent guess. Rod length auto-solved by scanning +/-12 mm in 0.05 mm steps around sqrt(R^2 + D^2) = 109.25 mm for minimum asymmetry (|max+min|/2) of the pitch curve, then golden-style refinement (`rod_length_for_zero_pitch`, 2154-2193). Closure sweep over 720 steps x 4 blades with toggle warning at ratio 0.97 (`sweep_linkage_check`, 2196-2252).
- **Pitch law modes** (`kinematic_state`, 2286-2391):
  - `SINUSOIDAL_RESEARCH`: pitch = `PITCH_SIGN * A * sin(azimuth + phase)`.
  - `GEOMETRIC_ECCENTRIC` / `IDEAL_CYCLOIDAL`: chord perpendicular to line from pitch axis P to E (`ideal_cyclorotor_pitch`, 2255). Docstring claims equivalence to beta = atan2(e sin psi, R + e cos psi) "up to sign convention".
  - `MECHANICAL_4BAR` (default): constant-length rod.
- **Phase / sign conventions**: rotor rotates counter-clockwise (positive theta; pivot velocity = omega x P, lines 4255-4256). Blade i azimuth = theta + i*90 deg. Pitch beta = chord_angle - tangent, tangent = azimuth + TANGENT_SENSE*90 deg = azimuth - 90 deg. With LE at local -x and chord vector LE->TE, pitch = 0 means the chord is tangent with the LE facing the direction of motion. Phase of pitch peak is set only by `ECC_ANGLE_DEG`; nothing in the mechanism changes it at run time.
- **Thrust vectoring**: **not present** in v14. E is a fixed point (no ECC/ECC_ANGLE actuation); `grep` finds no "vector" feature. Only the manual pitch panel (V11) exists, which overrides blade angles in CAD for visual purposes. The official challenge requirement for demonstrable thrust vectoring (docs/research/challenge_requirements.md) is therefore not met by this design.
- **Drive**: motor above rotor (`DRIVE_SIDE = "TOP"`), flexible flange coupling (hub R15, flange R21, 6 bolts on PC 18), keyed 12 mm main shaft, two 6001-class (28 x 12 x 8) bearings in aluminium/steel housings with 4 ears, stationary frame with lower pedestal and side columns at R + 70 = 170 mm. Upper housing is unsupported (line 339).
- **Mass-critical features**: solid aluminium blades (about 0.19 kg each), 6 mm aluminium spiders, steel frame / shafts / rods (density rule 7850 for everything not blade/spider/plate/bronze).

---

## 4. Analytical / aerodynamic / structural models implemented in the code

All of these are explicitly "screening" models (header lines 18-20 and 63, 4489-4509, 12877ff). None has been run against measured data. Results below marked **(auditor)** come from an independent re-implementation of the code's own equations (scratch Python, not the project files, nothing executed from the project) so they show what the code would output with default parameters. They have not been confirmed by running the macro in FreeCAD.

### 4.1 Linkage and pitch kinematics

| Function (line) | Formula / logic | Assumptions and remarks |
|---|---|---|
| `solve_alpha` (2091) | Crank angle alpha from |P + D u(alpha) - E| = L: k = (L^2 - D^2 - w^2)/(2D), alpha = atan2(w_y,w_x) -/+ acos(k/w); branch nearest tangent. | Planar; rigid rod, zero joint clearance, zero compliance. Raises if |k/w| > 1. |
| `rod_length_for_zero_pitch` (2154) | Scan L in sqrt(R^2+D^2) +/- 12 mm (step 0.05) minimising |max(pitch)+min(pitch)|/2, then ternary refinement. Falls back to "zero pitch at theta0" length. | Name is misleading (it now targets symmetric swing). Result for defaults 109.09 mm (auditor). |
| `ideal_cyclorotor_pitch` (2255) | Chord perpendicular to P->E. Docstring claims beta = atan2(e sin psi, R + e cos psi). | Not default. Amplitude only asin(e/R) = 3.4 deg for default e. |
| `kinematic_state` (2286) | Per-blade P, alpha, pitch = wrap(alpha - tangent), crank pin Q = P + D u(alpha), rod angle/length. | Sinusoid mode: pitch = sign*A*sin(az+phase). |
| `_v6_pitch_derivatives` (12353), `_v5_pitch_derivatives` (812) | Central differences of sampled pitch in rotor angle, x omega (and x omega^2 for second derivative). | v6 version fixes a blade/sample index ambiguity. Peak pitch accel about 1.34e5 deg/s^2 at 1200 rpm (auditor) vs 25,000 limit: V5 flag `pitch_acceleration_limit_pass` would be False (line 922). |
| `v6_kinematic_cycle_analysis` (12376) | Transmission angle gamma between crank and rod vectors, min(gamma, 180-gamma); mechanical advantage 1/sin(gamma). | Min over cycle 58.7 deg (auditor) vs 20 deg limit. |
| `v6_validate_pitch_derivatives` (12457) | Compares two finite-difference implementations on the same grid. | Returns status `CONSISTENCY_ONLY_NOT_INDEPENDENTLY_VALIDATED` (never "PASS") - see 6.3. |

### 4.2 Phase-4 quasi-steady blade force (`_phase4_blade_force`, 4234-4349)

Per blade, per rotor angle, treats the whole blade as one strip evaluated at the pitch axis:

1. Pivot velocity from rotor rotation: v_blade = omega x P (lines 4255-4256, P in mm -> m).
2. Ambient air velocity = forward speed along `THRUST_ANGLE_DEG` (zero in hover). Relative air velocity v_rel = v_air - v_blade, flow_angle = atan2(v_rel). No induced / inflow velocity, no interaction with other blades or the rotor's internal flow, no wake.
3. alpha_code = wrap_pi(chord_angle - flow_angle) (line 4294).
4. CL = a * alpha_code, a = 2 pi AR/(AR+2) = 4.018/rad (lines 4209-4214, 4296); clipped to [-1.2, 1.2]. CD = 0.02 + 0.08 CL^2 (line ~4300). No camber / zero-lift angle, Reynolds dependence, stall hysteresis, dynamic stall, added mass, pitch-rate or curved-flow (virtual camber) effects.
5. q = 0.5 rho v_rel^2; lift = q c b CL; drag = q c b CD (b = span). Lift direction = flow_angle + 90 deg (line 4308), drag along flow_angle.
6. Fx, Fy -> thrust = THRUST_SIGN*(F . t_hat), t_hat at `THRUST_ANGLE_DEG` (0 deg = +X); torque = x Fy - y Fx about the rotor centre with forces applied at the pivot position (4326-4329); power = torque*omega.
7. `_phase4_cycle_analysis` (4352): samples 180 rotor angles, sums 4 blades; mean thrust, mean torque, `required_drive_power_W` = |mean torque|*omega (line 4460).

Observations on sign convention and plausibility:
- **Sign convention (auditor derivation):** the chord vector runs LE->TE and the "flow" vector is the direction the air moves relative to the blade, so alpha_code = chord - flow is the *negative* of the conventional angle of attack (positive alpha_code = nose-down). Applying the lift at flow_angle + 90 deg is then physically consistent. So the sign appears self-consistent, but the label `alpha_deg` in all CSVs is opposite to the usual AoA, and the code comment (4283-4293) itself asks for a hand-calculated unit case; none exists in the repo.
- **Thrust-axis problem (auditor, high impact):** with defaults (ECC at 66.5 deg, `THRUST_ANGLE_DEG` = 0), the replicate gives mean force vector (Fx, Fy) = (-0.008, +1.567) N at 1200 rpm, i.e. the resultant (1.57 N) points along about +90 deg (+Y), while the code projects onto +X. The code would therefore report mean thrust of about -0.008 N (essentially zero) and every downstream quantity that uses `mean_thrust_N` (shaft bending, T/W, optimisation score thrust/power, requirement matrix SYS-001/002) is evaluated on the wrong axis. The force direction depends on ECC_ANGLE_DEG; sweeping E angle in the replicate changes the +X projection from -1.46 to +1.43 N with constant 1.57 N magnitude.
- **Magnitude (auditor):** resultant 1.57 N at 1200 rpm, 2.46 N at 1500 rpm (force scales about as rpm^2), mean drive power about 2.3 W at 1200 rpm, peak single-blade force 0.79 N, max |alpha| 8.48 deg. Even forcing a sinusoid pitch law at 1500 rpm in this model: 12 deg amplitude -> 3.5 N, 20 deg -> 5.4 N, 30 deg -> 5.9 N, 40 deg -> 6.1 N. No pitch amplitude gives 10 N within this model at <= 1500 rpm for R=100, c=62, span=220. The code's own requirement matrix will therefore mark SYS-001 PRELIMINARY with a large negative margin (or small positive/negative depending on axis).
- Power: the blade drag/lift moment about the pitch axis, pitching inertia, bearing friction and motor/ESC efficiency are not included in `required_drive_power_W`.

### 4.3 Spanwise screen (`v6_spanwise_aerodynamic_cycle`, 12577-12670)

12 spanwise strips, each using exactly the Phase-4 velocity and alpha (r_mid is computed but unused for velocity); identical CL/CD per strip, so it reproduces Phase 4 unless a polar CSV is supplied (`V6_POLAR_CSV` empty by default). Strips carry `model_status = PRELIMINARY_SPANWISE_QUASI_STEADY`, `validation_status = NOT_VALIDATED`. `pitch_velocity_deg_s` in its rows is hard-coded 0.0 (line ~12630). Reynolds = v_rel*c/1.5e-5 reported only. Assumption ASM-002 "uniform inflow through blade span".

### 4.4 Geometry metrics (`_phase4_geometry_metrics`, 4473-4487)
aspect_ratio = SPAN/CHORD (3.548); solidity = N*CHORD/(2R) = 1.24; blade area = c*b (0.01364 m^2); frontal area = 2R*b (0.044 m^2).

### 4.5 Structural screening (`_phase4_structural_estimate`, 4489-4545, and V5/V6 versions)

| Item | Formula | Concern |
|---|---|---|
| Blade root bending | M = F_max*SPAN/2 (uniform load cantilever); Z = c t^2/6 with t = NACA_T*c = 7.44 mm (4511-4520); FoS = 276 MPa / sigma | Rectangular-section approximation of an airfoil; no centrifugal tension; blade is rigidly clamped at root only in the model but physically supported by pitch shaft + two bearings. |
| Shaft stress (Phase 4) | tau = 16T/(pi d^3); sigma_axial = thrust/A; VM = sqrt(sigma^2 + 3 tau^2) | Docstring (4489-4505) says the axial-thrust load path is wrong for a vertical shaft with transverse thrust. |
| `v5_shaft_assessment` (961) / `v6_shaft_assessment` (12769) | M = max(1.25*|mean thrust|*35 mm, 0.25*1.25*F_bearing*35 mm); sigma_b = 32M/(pi d^3); tau = 16*1.25*T/(pi d^3); FoS = 355 MPa/VM; tip deflection = F L^3/(3EI) with L = 35 mm | 35 mm cantilever overhang is an assumption; real shaft spans about 264 mm between bearings carrying the rotor mid-span. Uses |mean thrust| which, per 4.2, is about zero with default axis => bending falls to the 0.25*F_bearing branch. For a 10 N load the formula gives sigma_b = 2.6 MPa and 0.0009 mm deflection (auditor). |
| `v5_rod_buckling_assessment` (990) / `v6_rod_buckling_assessment` (12758) | Euler: Pcr = pi^2 E I_weak/(K L)^2, K = 1 pinned-pinned, I_weak = 9*3.5^3/12 = 32.2 mm^4 -> 5.33 kN (auditor); FoS = Pcr/(1.25*max rod force) | Rod force is the tiny aerodynamic-derived value (see 4.6). Eye bending / pin shear / hole bearing stress not assessed. |
| `v6_blade_root_screening` (12782) | Fc = m r omega^2 (computed ~296 N per blade, auditor), root_M aero only, FoS vs 276 MPa | Fc is reported, never combined with bending, never used in bearing/pin/spider checks. |
| `v6_fatigue_screening` (12798) | alt = mean = 0.5*sigma_VM; Goodman-type 1/FoS = sa/Se + sm/Sut with Se = 180*0.85 MPa, Sut = 550 MPa | Single-point surrogate; no stress concentration at keyways/shoulders; `V5_FATIGUE_STRESS_FACTOR` unused. |
| `_phase4_inertia_estimate` (4548) | Izz = sum m r_com^2 for objects whose name contains blade, spider, crank, pitchshaft, bushing, pitchbearing, washers, spiderbolt, drivehub | Parallel-axis term only; own inertia omitted; masses from Shape.Volume x name-based density. |
| `v6_mass_balance` (12808) | Compares 4 blade masses | Will always show ~0 deviation for identical CAD blades; gives no information about manufactured balance. |

### 4.6 Mechanism load path (`v5_mechanism_load_analysis`, 840-924; `v6_mechanism_load_analysis`, 12713-12756)

Per blade: |F| = hypot(Fx, Fy) from the aero model; pitch_torque = |F| * (0.30*c) * 1.25 (line 881; 0.30 = `V5_PITCH_LOAD_ARM_FRACTION`); rod_force = pitch_torque/D_CRANK * 1.15 (882-883); bearing_reaction = hypot(|F|, rod_force) per blade (885); crank_force = eccentric_reaction = rod_force; `centripetal_force = 0.0` (887, hard-coded, unused). Suspicious / missing:
- Pitch torque is not derived from aerodynamic moment (CM), nor from blade pitching inertia, nor from friction. A rough auditor estimate of the inertial pitch torque: blade pitch inertia about the axis of order 8e-5 kg m^2 (0.188 kg, c^2/12 + (0.17c)^2) times pitch acceleration about 2.3e3 rad/s^2 gives about 0.19 N m, which would produce roughly 4 N rod force - several times the aero-derived value (aero rod force is below 1 N at 1200 rpm per the replicate). Marked as order-of-magnitude only.
- Centrifugal load (about 296 N per blade at 1200 rpm, auditor) and its moment about the pitch axis (propeller moment from COM offset) are absent, although for this geometry they dominate over aerodynamic forces.
- The per-blade bearing reaction is not summed over blades or combined with the shaft's own loads. `v6_bearing_assessment` then takes the max single-blade reaction as the "radial load" on one main bearing.

### 4.7 Bearings (`_v5_bearing_life` 927, `v5_bearing_assessment` 936, `_v6_bearing_l10` 12681, `v6_bearing_assessment` 12691)

L10 [rev] = (C/P)^3 * 1e6; L10 [h] = L10/(60 rpm); P = max single-blade reaction (pure radial, no axial, load share 1.0); static safety = C0/Fr. C = 5100 N, C0 = 2800 N for "6001-2RS class" - labelled `ASSUMPTION / VERIFY CATALOG` (677-679). Pitch bearing C = 2750 N (685); eccentric bearing C = None (12201). With P < 1 N the L10 is astronomically large and not meaningful; pitch and eccentric bearings (oscillating, not rotating continuously) have no life calculation at all. Status for bearing life is hard-set `ASSUMPTION` when `data_status != "VERIFIED"` (12698).

### 4.8 Rotor dynamics (`v5_rotor_dynamics_assessment` 1026-1056, `v6_rotor_dynamics_assessment` 12829)
f1 = (pi/(2 L^2)) sqrt(E I/(rho A)) - the simply-supported-beam first mode of a bare 12 mm steel shaft with L = SPAN + BLADE_GAP + 2*PLATE_T = 236 mm (auditor: f1 = 427 Hz; rotation 20 Hz; blade-pass 80 Hz). The rotor's own mass (blades, spiders, hubs; order 1 kg) is not included, bearing stiffness is not included, so f1 is strongly over-estimated. `minimum_frequency_separation_ratio = min(|f1-fr|/fr, |f1-bpf|/bpf) + 1.0` (line 12836) is an ad-hoc metric. `V5_MAX_BLADE_PASS_HARMONIC`, `V6_CRITICAL_SPEED_SEPARATION` and `V6_BEARING_SPEED_MARGIN` are defined but never used. Fc = m r omega^2 is reported.

### 4.9 Uncertainty and screening optimisers
- `v6_uncertainty` (12840): relative uncertainty = RSS(0.02 rpm, 0.01 geometry, 0.01 density, 0.10 model) = 10.3% (auditor), applied identically to thrust, power and stress. It is an assumed band, not derived.
- `phase6_optimize_design` (8879) / `_phase6_candidate` (8728): grid 4 rpm x 4 ECC x 3 chord x 3 crank = 144; score = thrust/power (default `MAX_THRUST_PER_POWER`), feasibility = linkage closure ratio < 0.98 and blade FoS >= 1.5. The score uses +X thrust (see 4.2). ECC candidates 10 / 15 / 20 mm give pitch swings of about +/-14.3 / 21.7 / 29.2 deg (auditor replicate) which violate the frozen `V5_MAX_PITCH_DEG = 12`, but the Phase 6 candidate check does not enforce that limit. ECC = 5 mm gives about +/-7.1 deg.
- `v6_constrained_optimization_screen` (12954): +/-10-20% variation of rpm, chord, span, ecc; feasible if thrust >= 10 N, transmission angle >= 20 deg, shaft FoS >= 1.5; Pareto on thrust / power / FoS. With the aero model above no candidate is expected to reach 10 N.

---

## 5. CFD and FEM preparation features

Everything below only **writes input files / FreeCAD objects**. `PHASE6_RUN_EXTERNAL_SOLVERS`, `PHASE6_RUN_CFD_SNAPSHOT`, `PHASE6_RUN_FEM_SOLVER`, `PHASE7_RUN_SOLVER` are all False (590, 589, 590, 541); `RUN_PHASE4/5/6/7_ON_BUILD` are False (424, 1495, 560, 481) and, per a reference count, those four `RUN_PHASEn_ON_BUILD` switches are never read anywhere else in the file (the suites are launched by `run_project_suite()` at line 10809 instead). No result from any solver exists in the repo.

### 5.1 Phase 7: transient overset OpenFOAM case (lines 466-545, 5030-7245)
| Feature | Setting | Line |
|---|---|---|
| Solver / mesh type | `overPimpleDyMFoam` (OpenFOAM-ESI-style name), `dynamicOversetFvMesh`, `multiSolidBodyMotionSolver` with one `tabulated6DoFMotion` per blade cell zone | 484, 5370-5455 |
| Motion tables | Per blade: time, translation relative to initial pose, rotation (0 0 yaw) in degrees, unwrapped; N = cycles*steps/rev + 1 entries; CofG at blade centre | 5111-5300 |
| Time step | dt = 60/rpm/PHASE7_STEPS_PER_REV; 1200 rpm, 720 steps/rev -> 6.94e-5 s; 2 cycles = 0.1 s total (auditor) | 5030-5044 |
| Time control | adjustTimeStep yes, maxCo 0.5, maxDeltaT = dt, write every 20 dt | 5602-5650 |
| Schemes | Euler time; Gauss linear gradients (cellLimited 1); bounded Gauss linearUpwind (U), upwind (k, omega); inverseDistance overset interpolation | 5459-5522 |
| Solvers | p: PBiCGStab/DILU tol 1e-7 relTol 0.05; U,k,omega smoothSolver symGaussSeidel; PIMPLE momentumPredictor yes, nOuter 2, nCorr 2, nNonOrth 1; relaxation 0.7 | 5524-5600 |
| Turbulence | RAS kOmegaSST, nu = 1.5e-5, I = 5%, `nutkWallFunction` on blade walls | 5665-5720, 5886-5889 |
| Boundaries | inlet fixedValue U = (Vfwd, 0, 0) = 0 in hover, outlet zeroGradient / fixed p 0, sides and top/bottom slip; four overset and four wall patches with empty face lists (user must create them) | 5721-5930, 5933-6040 |
| Background mesh | blockMesh box +/-0.300 m in x,y (3R), z from -0.055 to +0.275 m, 96 x 96 x 32 cells = 6.25 x 6.25 x 10.3 mm (auditor); about 10 cells across the 62 mm chord | 5933-6040, 502-508 |
| Blade domain | radius max(1.8*chord, 60 mm) = 111.6 mm; neighbouring pivots are 141.4 mm apart (R*sqrt2), so adjacent blade domains overlap (auditor). `PHASE7_BLADE_CELLS` (48,12,48) is defined but unused. | 495-499, 508 |
| Force output | `#includeFunc forces` plus `forceCoeffs` per blade; liftDir (0 1 0), dragDir (1 0 0), CofR (0 0 0), magUInf = max(Vfwd, 1) = **1 m/s**, lRef = chord, Aref = chord*span | 5602-5650, 6042-6115, 521-531 |
| Motion audit | `phase7_validate_motion` checks phase error and pitch-axis radius error < 1e-6 (kinematic self-consistency only) | 6219, 10479-10491 |
| README | Generated case README states cellZones / overset interfaces / zoneID must be supplied locally | 6405-6490 |
| Batch cases | `phase7_create_batch_cases` (6731) over `PHASE7_BATCH_*` lists (empty by default) | 6731-7134 |

Concerns (auditor judgement, not statements in the code): magUInf = 1 m/s makes force coefficients meaningless for a rotor with 12.6 m/s blade speed (normalise by tip speed instead); +/-0.3 m domain with inlet/outlet/slip walls is only 3R from the rotor, small for a thrust-producing wake; wall functions at chord Re of about 5e4 are questionable; no mesh independence, y+ or overset donor-quality criteria are specified; patch/cellZone creation (topoSet / createPatch / mesh merge) is left to the user.

### 5.2 Phase 6: quasi-steady snapshots (7247-9340)
- `phase6_export_cfd_snapshots` (8030): rotor shape at each of 12 angles (0..330 deg, step 30) exported to STL (deflection 0.15 mm, 8 deg) with a per-pose kinematic record.
- `_phase6_make_openfoam_case` (7399): box +/-3R in x,y, 48 x 48 x 24 blockMesh, surfaceFeatureExtract + snappyHexMesh, `simpleFoam` steady, kOmegaSST, GAMG pressure solver, endTime 500 iterations (deltaT 1, write 100), `nutkWallFunction` on patch `cyclorotor`, uniform inlet 5 m/s (`PHASE6_CFD_INLET_SPEED_MPS`), TI 5%, L 0.02 m. Allrun: blockMesh -> snappyHexMesh -overwrite -> simpleFoam (8010-8014).
- Assessment (auditor): a frozen geometry in a 5 m/s cross-flow with no rotation (no MRF / moving mesh) cannot represent hover thrust of a rotating cyclorotor; it is at best a blade-orientation drag/lift scan.
- `phase6_import_cfd_results` (9022) and `phase6_compare_cfd_to_phase4` (9065) import an external CSV (`PHASE6_CFD_RESULT_CSV` = "") and compare to Phase 4. No such CSV exists.

### 5.3 FEM (CalculiX via FreeCAD FEM workbench)
- `_phase6_prepare_fem_geometry` (8221), `_phase6_create_fem_analysis` (8377), `phase6_prepare_fem` (8570): Analysis container, CalculiX solver, material (Al 6061: E 68.9 GPa, nu 0.33; steel: E 200 GPa, nu 0.30), fixed-root face constraint, one force constraint on the "largest face", Gmsh mesh 1.5-4.0 mm. Also writes `fem_load_envelope.json` with blade mass, centrifugal estimate m*omega^2*R.
- **Bug (auditor):** the shaft case passes `metrics["max_abs_torque_Nm"]` (a torque in N m) as `peak_force_n` (line 8613), so the shaft FEM force constraint applies a torque magnitude as a force. The blade case applies `max_blade_force_N` as a single force on the largest face, with no centrifugal load.
- No FEM result, mesh-convergence study or load case combining aero + centrifugal + inertial loads exists.

---

## 6. Built-in audit / verification features and recorded issues

### 6.1 Audit functions

| Function (line) | What it checks | Notes |
|---|---|---|
| `v5_validate_parameters` (770) | blade count = 4, positive R/chord/span/ECC/crank/rod, |pitch amplitude| <= 12 deg, FoS target >= 1.2, clearance target > 0 | Mostly positivity checks. |
| `v6_validate_parameters` (12276) | rpm in 600-1500, bearing bore/OD/width vs geometry, shaft = bearing bore | Passes with defaults (shaft 12 mm = bore 12 mm). |
| `v6_bearing_interface_audit` (12300) | Shaft-bore difference < 0.05 mm and housing diametral clearance 0.05-0.30 mm | Main bearing seat 28.2 mm vs 28 mm OD passes; **pitch and eccentric bearings have `seat_present=False` so they FAIL by construction** (12331-12349). |
| `audit_mechanical_joints` (3314) | Eccentric pin and crank pin joint positions vs rod eyes over rotation; radial clearance rod-eye bore minus pin radii (2.45-1.8 = 0.65 mm, 2.45-2.2 = 0.25 mm) | Needs FreeCAD geometry. |
| `audit_rotating_envelope` (3433) | Analytical clearances pedestal / side column / crossmember vs rotating envelope | Contains **stale hard-coded literals** (`+ 8.0`, `-9.0`, lines 3458-3475) that do not follow `assembly_layout()`, and still audits an upper crossmember that is disabled. Side column clearance is 17.35 mm, pitch-shaft-to-pedestal 42.26 mm (auditor, default parameters). |
| `audit_pitch_law` (3505) | Compares pitch vs 8.5*sin(az+phase) over 360 samples | In 4-bar mode tolerance is 1.0 deg (line 3556); auditor replicate shows max deviation 0.52 deg, i.e. passes. |
| `check_clearances` (3578) | At rotor angles every `AUDIT_ANGLE_STEP_DEG` = 5 deg: blade-spider, blade-blade, crank-spider, rod-spider, rod-shaft, rod-frame, etc.; B-rep intersection volume > 1e-5 mm^3 counts as collision; warning threshold 1.0 mm | Requires FreeCAD; no result stored in repo. |
| `v6_static_attachment_design_audit` (12997) | ~21 parameter-level interface checks (bolt circles, rod-eye stack 7.4 vs 7.5 mm, bearing seat 0.1 mm radial gap, eccentric post/base contact...) | Many items deliberately `OPEN`; "upper_bearing_housing_support" is **FAIL** with default `ADD_UPPER_BEARING_CROSSMEMBER = False` (13040-13044). |
| `audit_runtime_preflight` (10432) | Joint, envelope, mass_report, BLADE_Z0, motion | |
| `audit_project` (10505) | Parameter positivity, Z-stack sanity, required object list, collision audit | |
| `v6_regression_tests` (12925) | 12 tests (blade count, bearing matches, rod length > 0, pitch derivative validation, kinematic cycle, interface audit) | See 6.3. |
| `v6_quality_gate` (12908), `v6_requirement_matrix` (12880), `v6_release_review` (13149), `v5_release_review` (1463) | Compiles SYS-001..013 status | CFD / FEA / vendor bearing data / physical test are hard-coded `open_items`, so overall status can never be PASS. |

### 6.2 Recorded known issues, TODOs, validation items (verbatim themes from comments)
1. File "has NOT been executed inside FreeCAD or OpenFOAM" (line 7-8).
2. Aerodynamic force-sign convention, rotor direction, CAD clearances, structural support, bearing seats, CFD mesh / motion are "validation items" (9-10).
3. Quasi-steady aero model, lift sign, thrust axis, rotor direction, spanwise induced-flow / tip-loss assumptions unvalidated (12069-12071).
4. Upper bearing housing unsupported pending redesigned load path (12066-12067, printed at build time 12053-12055).
5. Shaft stress routine reports an axial-thrust assumption only; transverse thrust bending between supports is not solved (12072-12073, 4489-4505).
6. OpenFOAM mesh boundary topology, bolt/nut placement and 6DoF STL reference pose need application-level tests (12074-12075).
7. Lower pitch bearing is dropped by the *main* bearing width (8 mm) rather than the pitch-bearing width (5 mm); "review it" (252-256).
8. Bearing ratings, vendor, fits and seat tolerances are placeholders (670-671, 12191, 12310 comments); Phase 5 note: "preliminary design values, not manufacturing release values" (1488-1493).
9. Eccentric bearing "has no defined radial housing or retaining feature" and pitch bearing "no separate stationary/rotating outer-race seat or retainer" (12336-12348 comments).
10. "no constrained multibody joint solver" - placements are script-driven (13045).
11. Defined-but-never-referenced parameters (auditor count of occurrences): `SHAFT_SHOULDER_R`, `IDEAL_ROD_VISUALIZATION`, `REPORT_IDEAL_VS_MECHANICAL`, `RUN_PHASE4_ON_BUILD`, `RUN_PHASE5_ON_BUILD`, `RUN_PHASE6_ON_BUILD`, `RUN_PHASE7_ON_BUILD`, `STRUCTURAL_FOS_TARGET`, `GENERATE_PHASE4_PLOTS`, `PHASE7_BLADE_CELLS`, `PHASE7_REFERENCE_LENGTH_M`, `PHASE7_RUN_SOLVER`, `PHASE7_OPENFOAM_EXECUTABLE`, `PHASE6_EXPORT_CFD_STEP`, `PHASE6_CFD_LINEAR_DEFLECTION_MM`, `PHASE6_CFD_ANGULAR_DEFLECTION_DEG`, `PHASE6_CFD_TURBULENCE_LENGTH_M`, `PHASE6_RUN_CFD_SNAPSHOT`, `PHASE6_RUN_FEM_SOLVER`, `PHASE6_CFD_RESULT_CSV`, `V5_ENGINEERING_ENABLED`, `V5_MAX_BLADE_PASS_HARMONIC`, `V5_ECCENTRICITY_ENVELOPE_MM`, `V5_AL_E_MPA`, `V5_AL_DENSITY_KG_M3`, `V5_STEEL_NU`, `V5_ROD_NU`, `V5_FATIGUE_STRESS_FACTOR`, `V5_BEARING_ROTATION_FACTOR`, `V6_BEARING_SPEED_MARGIN`, `V6_CRITICAL_SPEED_SEPARATION`, `V6_MIN_BLADE_BALANCE_RATIO`. (Some of these are consumed via strings inside templates; count was by identifier only.)

### 6.3 Issues found by the auditor (not recorded in the code)
| # | Finding | Evidence |
|---|---|---|
| A1 | Default thrust axis (+X) is about 90 deg off the resultant force direction produced by the default pitch phase, so reported mean thrust is about 0 although the resultant is 1.57 N. | 4.2; lines 432, 113, 4324 |
| A2 | Model resultant (1.6-2.5 N at 1200-1500 rpm) is 4-6x below the 10 N requirement before accounting for induced flow, which would lower it further. | 4.2 (auditor replicate) |
| A3 | Pitch angular acceleration (~1.3e5 deg/s^2 at 1200 rpm) exceeds the project's own limit of 25,000 deg/s^2 across the entire RPM envelope. | line 645, 4.1 |
| A4 | Mass budget: 10 N and T/W > 2.5 means < 0.408 kg for the whole module (rules file). Four solid Al blades alone are about 0.75 kg (auditor); frame, shafts, spiders, motor come on top. | 2.8 |
| A5 | Centrifugal loads (~296 N/blade at 1200 rpm) and inertial pitch torque are not in the bearing / rod / shaft load path; the structural margins reported are dominated by tiny aero forces. | 4.5-4.7 |
| A6 | `v6_regression_tests` can never pass: test `pitch_derivative_validation` requires status `"PASS"` but the function returns `"CONSISTENCY_ONLY_NOT_INDEPENDENTLY_VALIDATED"` (12488, 12943); `bearing_interface_audit` fails because pitch / eccentric bearings have no seat. `v6_quality_gate` likewise lists "pitch derivative validation" and "bearing interface" as issues on every run. | 12457-12498, 12908-12924, 12925-12952 |
| A7 | `v6_static_attachment_design_audit` returns overall FAIL with defaults (upper housing support). | 13040-13044 |
| A8 | Shaft FEM case applies torque (N m) as a force (N). | 8605-8613 |
| A9 | Phase 7 `forceCoeffs` reference speed is 1 m/s; coefficients are not normalised by blade speed. | 521-531 |
| A10 | Phase 6 steady snapshot at 5 m/s inlet has no rotation, so it cannot give rotor thrust. | 7399ff |
| A11 | Phase 6 optimiser offers ECC values giving pitch amplitudes up to about 29 deg while the frozen limit is 12 deg; its score uses the mis-aligned +X thrust. | 611, 644, 8728 |
| A12 | `CLEARANCE_WARNING_MM` = 1.0 vs `V5_MIN_CLEARANCE_MM` = 0.8: two different clearance thresholds. | 412, 641 |
| A13 | Rotor-dynamics f1 ignores rotor mass and bearing stiffness (427 Hz is unrealistic). | 4.8 |
| A14 | The four `RUN_PHASEn_ON_BUILD` flags are never read. | 6.2 item 11 |
| A15 | No thrust-vectoring capability although the official rules require it (challenge_requirements.md). | 3 |
| A16 | `audit_rotating_envelope` uses stale literal offsets and audits a removed crossmember. | 3458-3475 |

---

## 7. Diff summary: v13 -> v14

Method: `diff --strip-trailing-cr` (v14 has CRLF line endings, v13 LF; a raw diff reports all 13k lines as different). 138 hunks, 13,174 -> 13,341 lines (+167). **No change to any dimension, aerodynamic constant, material property, CFD or FEM setting**; V14 states "Defaults are identical to the old literals, so the CAD output is unchanged" (line 220-222).

| Category | Change | Lines (v14) |
|---|---|---|
| Header | Added coding line and V14 summary; `import tempfile`. | 1-5, 83 |
| Output dir | `PROJECT_OUTPUT_DIR` from fixed `/tmp/cycloprop_v6_industry` to env `CYCLOPROP_OUTPUT_DIR` or OS temp dir. | 83-88 |
| New named parameters | ~140 bare literals (keyway, boss, running clearances, rod ends, set screws, coupling hardware, eccentric support, bearing housing, frame, Z layout gaps, solver search window, exploded offsets, manual pitch limit) moved to named constants. | 219-368 |
| Single Z-layout source | New `assembly_layout()`, `_pedestal_half()`, `_cross4()`, bolt-point helpers; `build()`, `audit_project()` and `v6_static_attachment_design_audit()` now call it (previously three copies of the formulas). Fixes a shadowed local `BLADE_Z0`. | 1600-1670, 10557-10593, 10916-10944, 13008-13015 |
| Blade geometry | Duplicate flat / airfoil root code merged into `_finish_blade_root()` and `_blade_keyway_tool()`; same dimensions. | 1925-1990 |
| Single source for materials | `V5_AL6061T6_YIELD_MPA`, `V5_STEEL_*`, `V5_AL_*` now alias `BLADE_YIELD_MPA`, `SHAFT_YIELD_MPA`, `PHASE6_FEM_*` (previously typed twice); operating RPM / forward speed / density alias `ANALYSIS_RPM`, `FORWARD_SPEED_MPS`, `AIR_DENSITY_KG_M3`. | 651-666 |
| Master-parameter fix | `V6_REQUIREMENTS` / `V6_MASTER` / bearing specs are now instantiated from the user parameters. Before, dataclass defaults were retyped literals and `v6_apply_master_parameters()` copied them back over `R, SPAN, CHORD, ECC, D_CRANK, SHAFT_R, ...`, silently undoing edits made at the top of the file. | 12142-12200 |
| Set-screw default | `make_radial_set_screw(shaft_r=SHAFT_R)` froze the shaft radius at import; now resolved at call time. | 2736-2750 |
| Animation | `check_clearances` restores the user's current angle instead of 0 deg. | 4092-4093 |
| Upper crossmember | v13 built then deleted it (so it took part in the build-time clearance audit); v14 skips creating it (`ADD_UPPER_BEARING_CROSSMEMBER = False`) and adds a FAIL item to the attachment audit; static-audit text changed accordingly. | 339, 12053-12058, 13040-13044 |
| GUI | Undefined `Gui` replaced by `_v11_gui()` returning `FreeCADGui` (v13 `show_manual_pitch_panel()` raised NameError); hard-coded 4 blades / +/-90 limit replaced by `N_BLADES` and `MANUAL_PITCH_LIMIT_DEG`. | 13182-13294 |
| Entry point | `build()` call moved from before the manual-pitch code to the end of the file; skipped if env `CYCLOPROP_NO_AUTOBUILD` is set. | 13332-13341 |
| Build report text | Printed bolt-circle / rod-eye statements now computed instead of fixed strings. | 12000-12005 |
| `PROJECT_VERSION` | "10.0-assembly-correction-candidate" -> "14.0-audited-candidate". | 627 |

Not changed (still present in v14): aero model, thrust axis, sign convention, bearing placeholders, pitch-bearing 8 mm drop, stale literals in `audit_rotating_envelope`, regression-test logic.

---

## 8. `cyclorotor.lsp` - AutoLISP port

**What it does** (header lines 1-32): "AutoCAD port of cyclorotor_industry_v14_audited.py". Loads with `vl-load-com`, builds the same assembly as 3D solids through ActiveX (`vla-AddCylinder`, `vla-Boolean`, ...), with the same linkage solver (`cyc:solve-alpha`, `cyc:rod-length`, `cyc:sweep-check`, `cyc:kin-state` with the three modes), exploded view, manual pitch dialog (DCL generated at run time), animation, interference sweep, mass report, BOM CSV, pitch-law CSV, and a parameter / interface audit. Commands: `CYCLOROTOR, CYCLOANGLE, CYCLOANIM, CYCLOPITCHPANEL, CYCLOPAIR13, CYCLOPAIR24, CYCLOALLPITCH, CYCLOEXPLODE, CYCLOCHECK, CYCLOPITCH, CYCLOAUDIT, CYCLOMASS, CYCLOBOM, CYCLOHELP`. Parameter names are the Python names prefixed `CY_`.

**Not ported** (per header): OpenFOAM/CFD, FEM, TechDraw, V5/V6 release packages, aerodynamic and structural screening analyses. So the lsp has no thrust, power, stress, bearing life or rotor-dynamics capability.

**Status:** There is no evidence in the repo that the lsp has ever been loaded in AutoCAD. The AutoCAD Mechanical 2027 installer in the folder has not been run; VLA/ActiveX solid-modelling requires full AutoCAD (not LT).

Automated comparison (auditor script): 197 `CY_` parameters compared by name against the first ~470 lines of v14; 196 match exactly.

| Parameter | v14 (line) | lsp (line) | Comment |
|---|---|---|---|
| `AUDIT_ANGLE_STEP_DEG` | 5 (410) | `CY_AUDIT_ANGLE_STEP_DEG` 30.0 (121) | Interference sweep in lsp is 6x coarser (default prompt); may miss collisions. |
| `SHAFT_SHOULDER_R` | 9.0 (177) | absent | Unused in both effectively (single reference in v14). |
| `DEEP_COLLISION_CHECK`, `CLEARANCE_WARNING_MM` (1.0) | present (411-412) | absent | lsp interference check is bbox pre-check + `vla-CheckInterference`; no 1 mm proximity warning. |
| `ENABLE_PHASE2`, `AUTO_START_ANIMATION`, `ANIMATION_LOOP`, `IDEAL_ROD_VISUALIZATION`, `REPORT_IDEAL_VS_MECHANICAL`, `EXPLODE_DEFAULT_FACTOR`, `RUN_CLEARANCE_AUDIT_ON_BUILD` | present | absent | Behaviour flags not ported. |
| `ANALYSIS_RPM`, `AIR_DENSITY_KG_M3`, `CL_*`, `CD*`, yield strengths, RPM sweep, Phase 4/6/7 parameters | present | absent | By design (analyses not ported). |
| `CY_MAX_PITCH_DEG` 12.0 | v14 equivalent is `V5_MAX_PITCH_DEG` (644) | lsp (122) | Same value, different name. |
| `CY_DENSITY_AL/BRONZE/STEEL` 2700 / 8800 / 7850 | hard-coded in `_density_for_object` (3872) | lsp (181) | Same values. |
| `BLADE_Z0`, `PITCH_BEARING_LOWER_DROP` | derived constants | derived in lsp (168) | Equivalent. |

All geometric parameters (R 100, SPAN 220, CHORD 62, ECC 5.95, ECC_ANGLE_DEG 66.5, D_CRANK 44, MANUAL_ROD_LENGTH 109.09, PLATE_T 6, SHAFT_R 6, bearing sizes, etc.) and the full V14 hardware block match v14 exactly. The lsp `CYCLOAUDIT` labels the main bearing check "matches_6001" and the pitch bearing "matches_688" (hard-coded 28 and 16 mm) and reports the missing upper-bearing support as a FAIL, consistent with v14.

---

## Appendix A - Full parameter table (v14, machine-extracted)

Extracted by script from top-level `NAME = value` lines in lines 1-710, 1496-1530 and 12080-12100 (the three parameter regions). Units are inferred from names and comments and may be imprecise for non-physical items. "Note" is the inline source comment where present. Derived expressions are shown as written. Group names are the section headers in the source.

| # | Name | Value | Unit | Note (source comment) | Line |
|---|---|---|---|---|---|
| | **(output root)** | | | | |
| 1 | `PROJECT_OUTPUT_DIR` | `os.environ.get(` | path |  | 85 |
| | **rotor / blade** | | | | |
| 2 | `N_BLADES` | `4` | - |  | 95 |
| 3 | `R` | `100.0` | mm |  | 96 |
| 4 | `SPAN` | `220.0` | mm |  | 97 |
| 5 | `CHORD` | `62.0` | mm |  | 98 |
| 6 | `NACA_M` | `0.025` | fraction of chord |  | 100 |
| 7 | `NACA_P` | `0.40` | fraction of chord |  | 101 |
| 8 | `NACA_T` | `0.12` | fraction of chord |  | 102 |
| 9 | `NACA_POINTS` | `48` | - |  | 103 |
| 10 | `PIVOT_FRAC` | `0.25` | fraction of chord |  | 104 |
| 11 | `BLADE_PROFILE` | `"NACA"` | string |  | 107 |
| 12 | `FLAT_BLADE_T` | `3.5` | mm |  | 108 |
| | **pitch linkage** | | | | |
| 13 | `D_CRANK` | `44.0` | mm | CRANK ARM RADIUS (mm), not diameter | 111 |
| 14 | `ECC` | `5.95` | mm |  | 112 |
| 15 | `ECC_ANGLE_DEG` | `66.5` | deg |  | 113 |
| 16 | `THETA_DEG` | `0.0` | deg |  | 114 |
| 17 | `TANGENT_SENSE` | `-1` | - |  | 115 |
| 18 | `AUTO_ROD_LENGTH` | `True` | bool |  | 117 |
| 19 | `MANUAL_ROD_LENGTH` | `109.09` | mm |  | 118 |
| | **plates / rotor spacing** | | | | |
| 20 | `PLATE_T` | `6.0` | mm |  | 121 |
| 21 | `BLADE_GAP` | `4.0` | mm |  | 122 |
| 22 | `BLADE_Z0` | `PLATE_T + BLADE_GAP` | mm |  | 125 |
| 23 | `PIVOT_CLEARANCE` | `0.15` | mm | preliminary radial running clearance, mm | 126 |
| 24 | `ROOT_BOSS_R` | `10.0` | mm |  | 128 |
| 25 | `PIVOT_SHAFT_R` | `4.0` | mm | nominal 8.0 mm shaft; fit class still needs specification | 129 |
| 26 | `BUSHING_R` | `6.5` | mm |  | 130 |
| 27 | `BUSHING_H` | `7.0` | mm |  | 131 |
| 28 | `WASHER_R` | `8.5` | mm |  | 132 |
| 29 | `WASHER_T` | `2.0` | mm |  | 133 |
| | **spiders** | | | | |
| 30 | `HUB_R` | `18.0` | mm |  | 136 |
| 31 | `SPIDER_ARM_W` | `16.0` | mm |  | 137 |
| 32 | `SPIDER_RIM_W` | `12.0` | mm |  | 138 |
| 33 | `SPIDER_BOLT_R` | `2.1` | mm |  | 139 |
| 34 | `SPIDER_BOLT_PC` | `13.0` | mm | lies within the 18 mm-radius spider central hub | 140 |
| 35 | `SPIDER_BOLT_N` | `6` | - |  | 141 |
| | **crank / rods** | | | | |
| 36 | `CRANK_W` | `12.0` | mm |  | 144 |
| 37 | `CRANK_T` | `6.0` | mm |  | 145 |
| 38 | `CRANK_Z_GAP` | `24.0` | mm |  | 147 |
| 39 | `ROD_W` | `9.0` | mm |  | 148 |
| 40 | `ROD_T` | `3.5` | mm |  | 149 |
| 41 | `ROD_LAYER_GAP` | `4.0` | mm | gives 7.5 mm layer pitch for 7.4 mm rod-eye stack | 150 |
| | **main shaft / drive** | | | | |
| 42 | `SHAFT_R` | `6.0` | mm | nominal 12.0 mm shaft; fit class still needs specification | 153 |
| 43 | `SHAFT_BOTTOM` | `-44.0` | mm | permits bottom-drive coupling below the lower bearing | 154 |
| 44 | `SHAFT_TOP_EXT` | `72.0` | mm |  | 155 |
| 45 | `DRIVE_HUB_R` | `18.0` | mm | flange clears the stationary lower bearing housing | 156 |
| 46 | `DRIVE_FLANGE_T` | `5.0` | mm | leaves a 3 mm shaft-retainer space below the spider | 157 |
| 47 | `DRIVE_BOLT_R` | `2.3` | mm |  | 158 |
| 48 | `DRIVE_BOLT_PC` | `13.0` | mm | matched to spider bolt-circle radius | 159 |
| 49 | `DRIVE_BOLT_N` | `6` | - |  | 160 |
| | **bearing detail** | | | | |
| 50 | `BEARING_OUTER_R` | `14.0` | mm | main bearing OD/2 = 28 mm | 163 |
| 51 | `BEARING_INNER_R` | `6.0` | mm | main bearing bore/2 = 12 mm | 164 |
| 52 | `BEARING_WIDTH` | `8.0` | mm |  | 165 |
| 53 | `BEARING_BALL_R` | `2.0` | mm | fills the 4 mm radial race gap in the main bearing | 166 |
| 54 | `BEARING_BALL_COUNT` | `10` | - |  | 167 |
| 55 | `PITCH_BEARING_OUTER_R` | `8.0` | mm | 688-class: 16 mm OD | 170 |
| 56 | `PITCH_BEARING_INNER_R` | `4.0` | mm | 8 mm bore | 171 |
| 57 | `PITCH_BEARING_WIDTH` | `5.0` | mm |  | 172 |
| 58 | `PITCH_BEARING_BALL_R` | `1.0` | mm |  | 173 |
| 59 | `PITCH_BEARING_BALL_COUNT` | `8` | - |  | 174 |
| | **shaft shoulders / collars** | | | | |
| 60 | `SHAFT_SHOULDER_R` | `9.0` | mm |  | 177 |
| 61 | `SHAFT_SHOULDER_H` | `3.0` | mm |  | 178 |
| 62 | `SHAFT_COLLAR_R` | `10.0` | mm |  | 179 |
| 63 | `SHAFT_COLLAR_T` | `3.0` | mm |  | 180 |
| | **rod-end hardware** | | | | |
| 64 | `ROD_EYE_R` | `6.0` | mm |  | 183 |
| 65 | `ROD_EYE_BORE_R` | `2.45` | mm |  | 184 |
| 66 | `ROD_EYE_T` | `5.0` | mm |  | 185 |
| 67 | `ROD_EYE_WASHER_R` | `5.0` | mm |  | 186 |
| 68 | `ROD_EYE_WASHER_T` | `1.2` | mm |  | 187 |
| 69 | `ROD_PIN_R` | `2.2` | mm |  | 188 |
| | **main bearing / frame** | | | | |
| 70 | `MAIN_BEARING_HOUSING_R` | `17.0` | mm |  | 191 |
| 71 | `FRAME_COLUMN_R` | `6.0` | mm |  | 192 |
| 72 | `FRAME_MARGIN` | `70.0` | mm |  | 193 |
| 73 | `FRAME_MEMBER_W` | `50.0` | mm | wide enough to support a main-bearing seat boss | 194 |
| 74 | `FRAME_MEMBER_T` | `10.0` | mm |  | 195 |
| | **eccentric support** | | | | |
| 75 | `ECC_PIN_R` | `1.8` | mm | clearance fit in the nominal 4 mm bearing bore | 198 |
| 76 | `ECC_BEARING_OUTER_R` | `6.0` | mm |  | 199 |
| 77 | `ECC_BEARING_INNER_R` | `2.0` | mm |  | 200 |
| 78 | `ECC_BEARING_WIDTH` | `4.0` | mm |  | 201 |
| 79 | `ECC_POST_R` | `6.5` | mm |  | 202 |
| 80 | `ECC_BASE_W` | `36.0` | mm |  | 203 |
| 81 | `ECC_BASE_D` | `36.0` | mm |  | 204 |
| 82 | `ECC_BASE_T` | `8.0` | mm |  | 205 |
| | **drive coupling** | | | | |
| 83 | `COUPLING_HUB_R` | `15.0` | mm |  | 208 |
| 84 | `COUPLING_HUB_L` | `18.0` | mm |  | 209 |
| 85 | `COUPLING_FLANGE_R` | `21.0` | mm |  | 210 |
| 86 | `COUPLING_FLANGE_T` | `5.0` | mm |  | 211 |
| 87 | `COUPLING_BOLT_R` | `2.0` | mm |  | 212 |
| 88 | `COUPLING_BOLT_PC` | `18.0` | mm | bolt/nut envelope clears the 15 mm hub radius | 213 |
| 89 | `COUPLING_BOLT_N` | `6` | - |  | 214 |
| 90 | `MOTOR_MOUNT_W` | `90.0` | mm |  | 215 |
| 91 | `MOTOR_MOUNT_D` | `65.0` | mm |  | 216 |
| 92 | `MOTOR_MOUNT_T` | `8.0` | mm |  | 217 |
| | **V14 detail/hardware (formerly literals)** | | | | |
| 93 | `CUT_OVERSHOOT` | `1.0` | mm |  | 227 |
| | **blade root / pitch-shaft key** | | | | |
| 94 | `ROOT_BOSS_H` | `12.0` | mm | fused root-boss height | 230 |
| 95 | `ROOT_BOSS_Z0` | `-3.0` | mm | boss start relative to blade datum | 231 |
| 96 | `BLADE_KEYWAY_OFFSET` | `3.5` | mm | radial start of keyway from pitch axis | 232 |
| 97 | `BLADE_KEYWAY_DEPTH` | `2.2` | mm | radial depth of keyway in blade/boss/crank | 233 |
| 98 | `BLADE_KEYWAY_W` | `3.2` | mm | tangential width of keyway | 234 |
| 99 | `BLADE_KEYWAY_Z0` | `-4.0` | mm | keyway start relative to blade datum | 235 |
| 100 | `BLADE_KEYWAY_L` | `14.0` | mm | keyway length | 236 |
| 101 | `PITCH_KEY_DEPTH` | `2.0` | mm | key on pitch shaft (fits 2.2 keyway) | 237 |
| 102 | `PITCH_KEY_W` | `3.0` | mm | key on pitch shaft (fits 3.2 keyway) | 238 |
| 103 | `PITCH_SHAFT_END_EXT` | `3.0` | mm | shaft extension beyond crank / top bearing | 239 |
| | **running clearances** | | | | |
| 104 | `CRANK_BORE_CLEARANCE` | `0.55` | mm | crank bore over pitch shaft | 242 |
| 105 | `CRANK_PIN_HOLE_CLEARANCE` | `0.30` | mm | crank pin hole over rod pin | 243 |
| 106 | `ROD_WASHER_BORE_CLEARANCE` | `0.25` | mm | rod-eye washer bore over rod pin | 244 |
| 107 | `SEAT_RADIAL_CLEARANCE` | `0.10` | mm | bushing / bearing / shaft seats | 245 |
| 108 | `WASHER_BORE_CLEARANCE` | `0.60` | mm | pitch-shaft retaining washers | 246 |
| 109 | `COLLAR_BORE_CLEARANCE` | `0.40` | mm | crank-shaft collar bore | 247 |
| 110 | `ECC_WASHER_BORE_CLEARANCE` | `0.35` | mm | eccentric bottom washer | 248 |
| 111 | `SHAFT_COLLAR_BORE_CLEARANCE` | `0.05` | mm |  | 249 |
| | **pitch-bearing seat on spiders** | | | | |
| 112 | `PITCH_BEARING_AXIAL_GAP` | `0.5` | mm | gap between spider face and bearing | 252 |
| 113 | `PITCH_BEARING_LOWER_DROP` | `BEARING_WIDTH + PITCH_BEARING_AXIAL_GAP` | mm |  | 256 |
| 114 | `PITCH_SEAT_WALL` | `1.0` | mm | seat wall thickness beyond bearing OD | 257 |
| 115 | `PITCH_SEAT_LIP_OVERLAP` | `0.3` | mm | lip overlap onto outer race | 258 |
| 116 | `PITCH_SEAT_LIP_T` | `1.0` | mm |  | 259 |
| 117 | `CRANK_SHAFT_COLLAR_H` | `3.0` | mm |  | 260 |
| 118 | `CRANK_SHAFT_COLLAR_EXTRA_R` | `1.5` | mm | collar OD = ROOT_BOSS_R + this | 261 |
| | **rod ends** | | | | |
| 119 | `ROD_EYE_COLLAR_T` | `1.2` | mm |  | 264 |
| 120 | `ROD_EYE_COLLAR_GAP` | `0.8` | mm |  | 265 |
| 121 | `ROD_PIN_DEFAULT_H` | `10.0` | mm | placeholder length; set by kinematics | 266 |
| 122 | `ROD_PIN_BELOW_EYE` | `1.0` | mm |  | 267 |
| 123 | `ROD_PIN_ABOVE_CRANK` | `2.0` | mm |  | 268 |
| | **main shaft / keys** | | | | |
| 124 | `SHAFT_KEY_DEPTH` | `2.5` | mm |  | 271 |
| 125 | `SHAFT_KEY_W` | `4.0` | mm |  | 272 |
| 126 | `SHAFT_KEYWAY_DEPTH` | `2.7` | mm |  | 273 |
| 127 | `SHAFT_KEYWAY_W` | `4.2` | mm |  | 274 |
| 128 | `SHAFT_KEY_INSET` | `0.5` | mm | key starts this far inside the shaft surface | 275 |
| 129 | `MAIN_SHAFT_BELOW_BEARING` | `4.0` | mm |  | 276 |
| 130 | `MOTOR_SHAFT_EXT` | `5.0` | mm |  | 277 |
| 131 | `SHAFT_RETAINER_COLLAR_R` | `7.5` | mm |  | 278 |
| 132 | `SET_SCREW_R` | `0.7` | mm |  | 279 |
| 133 | `SET_SCREW_HOLE_R` | `0.8` | mm |  | 280 |
| 134 | `SET_SCREW_HEAD_R` | `1.2` | mm |  | 281 |
| 135 | `SET_SCREW_HEAD_H` | `1.2` | mm |  | 282 |
| | **coupling hardware** | | | | |
| 136 | `COUPLING_BOLT_HOLE_R` | `1.5` | mm |  | 285 |
| 137 | `COUPLING_NUT_R` | `2.5` | mm |  | 286 |
| 138 | `COUPLING_NUT_H` | `2.0` | mm |  | 287 |
| 139 | `COUPLING_BOLT_HEAD_H` | `2.0` | mm |  | 288 |
| 140 | `COUPLING_BOLT_STANDOFF` | `2.0` | mm |  | 289 |
| | **spider bolts** | | | | |
| 141 | `SPIDER_BOLT_SHANK_FACTOR` | `0.85` | - |  | 292 |
| 142 | `SPIDER_BOLT_HEAD_FACTOR` | `1.45` | - |  | 293 |
| 143 | `SPIDER_BOLT_HEAD_H` | `2.4` | mm |  | 294 |
| | **eccentric support** | | | | |
| 144 | `ECC_BEARING_BALL_R` | `1.0` | mm |  | 297 |
| 145 | `ECC_BEARING_BALL_COUNT` | `8` | - |  | 298 |
| 146 | `ECC_PIN_BELOW_RODS` | `2.0` | mm | pin bottom below lowest rod minus bearing width | 299 |
| 147 | `ECC_PIN_TOP_EXT` | `4.0` | mm |  | 300 |
| 148 | `ECC_POST_H` | `32.0` | mm |  | 301 |
| 149 | `ECC_POST_FLANGE_R` | `10.0` | mm |  | 302 |
| 150 | `ECC_POST_FLANGE_T` | `3.0` | mm |  | 303 |
| 151 | `ECC_POST_BOLT_OFFSET` | `7.0` | mm |  | 304 |
| 152 | `ECC_POST_BOLT_HOLE_R` | `1.6` | mm |  | 305 |
| 153 | `ECC_POST_BOLT_R` | `1.5` | mm |  | 306 |
| 154 | `ECC_POST_BOLT_HEAD_R` | `2.5` | mm |  | 307 |
| 155 | `ECC_BASE_BOLT_INSET` | `7.0` | mm |  | 308 |
| 156 | `ECC_BASE_BOLT_HOLE_R` | `2.2` | mm |  | 309 |
| 157 | `ECC_BOTTOM_WASHER_R` | `6.0` | mm |  | 310 |
| 158 | `ECC_BOTTOM_WASHER_T` | `1.2` | mm |  | 311 |
| | **main bearing housing** | | | | |
| 159 | `MAIN_HOUSING_WALL` | `4.0` | mm | housing OD = MAIN_BEARING_HOUSING_R + wall | 314 |
| 160 | `MAIN_HOUSING_LIP_T` | `1.0` | mm |  | 315 |
| 161 | `MAIN_HOUSING_LIP_OVERLAP` | `0.5` | mm |  | 316 |
| 162 | `MAIN_HOUSING_EAR_W` | `8.0` | mm |  | 317 |
| 163 | `MAIN_HOUSING_EAR_EXT` | `7.0` | mm |  | 318 |
| 164 | `MAIN_HOUSING_BOLT_PC` | `23.0` | mm |  | 319 |
| 165 | `MAIN_HOUSING_BOLT_HOLE_R` | `1.6` | mm |  | 320 |
| 166 | `MAIN_HOUSING_BOLT_R` | `1.5` | mm |  | 321 |
| 167 | `MAIN_HOUSING_BOLT_HEAD_R` | `3.0` | mm |  | 322 |
| 168 | `FRAME_OPENING_CLEARANCE` | `0.2` | mm | frame opening over housing OD | 323 |
| | **frame** | | | | |
| 169 | `PEDESTAL_HALF_MIN` | `28.0` | mm |  | 326 |
| 170 | `PEDESTAL_HALF_MAX` | `38.0` | mm |  | 327 |
| 171 | `PEDESTAL_PIVOT_MARGIN` | `50.0` | mm | pedestal half-width <= R - margin | 328 |
| 172 | `FRAME_COLUMN_END_CLEARANCE` | `5.0` | mm |  | 329 |
| 173 | `MOTOR_BOLT_INSET` | `12.0` | mm |  | 330 |
| 174 | `MOTOR_BOLT_HOLE_R` | `3.0` | mm |  | 331 |
| 175 | `MOTOR_BOLT_R` | `1.8` | mm |  | 332 |
| 176 | `MOTOR_BOLT_HEAD_R` | `3.4` | mm |  | 333 |
| 177 | `MOTOR_BOLT_L` | `5.0` | mm |  | 334 |
| 178 | `MOTOR_PLATE_OPENING_CLEARANCE` | `2.0` | mm |  | 335 |
| 179 | `ADD_UPPER_BEARING_CROSSMEMBER` | `False` | bool |  | 339 |
| | **assembly Z layout** | | | | |
| 180 | `ROD_STACK_GAP_BELOW_CRANK` | `4.0` | mm |  | 342 |
| 181 | `LOWER_MAIN_BEARING_GAP` | `2.0` | mm | below lower spider + plate allowance | 343 |
| 182 | `UPPER_MAIN_BEARING_GAP` | `8.0` | mm | above upper spider | 344 |
| 183 | `COUPLING_GAP_ABOVE_BEARING` | `8.0` | mm |  | 345 |
| 184 | `MOTOR_PLATE_GAP_ABOVE_COUPLING` | `18.0` | mm |  | 346 |
| 185 | `BOTTOM_COUPLING_OFFSET` | `2.0` | mm |  | 347 |
| 186 | `BOTTOM_MOTOR_PLATE_GAP` | `5.0` | mm |  | 348 |
| | **linkage solver** | | | | |
| 187 | `ROD_SEARCH_WINDOW_MM` | `12.0` | mm |  | 351 |
| 188 | `ROD_SEARCH_STEP_MM` | `0.05` | mm |  | 352 |
| 189 | `LINKAGE_TOGGLE_WARN_RATIO` | `0.97` | - |  | 353 |
| 190 | `LINKAGE_SWEEP_SAMPLES` | `720` | - |  | 354 |
| | **manual pitch panel** | | | | |
| 191 | `MANUAL_PITCH_LIMIT_DEG` | `90.0` | deg |  | 357 |
| | **exploded view (local Z offsets)** | | | | |
| 192 | `EXPLODE_OFFSETS` | `{` | dict (mm) |  | 360 |
| | **optional structural details** | | | | |
| 193 | `ADD_OUTER_TIES` | `True` | bool |  | 370 |
| 194 | `ADD_PIVOT_BEARINGS` | `True` | bool |  | 371 |
| 195 | `ADD_FRAME` | `True` | bool |  | 372 |
| | **guides** | | | | |
| 196 | `SHOW_REFERENCE_AXES` | `False` | bool |  | 375 |
| 197 | `SHOW_LINKAGE_GUIDES` | `False` | bool |  | 376 |
| | **Phase 2: research-based cyclorotor motion** | | | | |
| 198 | `ENABLE_PHASE2` | `True` | bool |  | 379 |
| 199 | `AUTO_START_ANIMATION` | `False` | bool |  | 380 |
| 200 | `ANIMATION_STEP_DEG` | `2.0` | deg |  | 381 |
| 201 | `ANIMATION_INTERVAL_MS` | `50` | ms |  | 382 |
| 202 | `ANIMATION_REVERSE` | `False` | bool |  | 383 |
| 203 | `ANIMATION_LOOP` | `True` | bool |  | 384 |
| 204 | `KINEMATICS_MODE` | `"MECHANICAL_4BAR"` | string |  | 393 |
| 205 | `PITCH_AMPLITUDE_DEG` | `8.5` | deg |  | 395 |
| 206 | `PITCH_PHASE_DEG` | `0.0` | deg |  | 396 |
| 207 | `PITCH_SIGN` | `1.0` | - |  | 397 |
| 208 | `IDEAL_ROD_VISUALIZATION` | `True` | bool |  | 403 |
| 209 | `REPORT_IDEAL_VS_MECHANICAL` | `True` | bool |  | 406 |
| | **Phase 3: engineering audit / presentation** | | | | |
| 210 | `RUN_CLEARANCE_AUDIT_ON_BUILD` | `True` | bool |  | 409 |
| 211 | `AUDIT_ANGLE_STEP_DEG` | `5` | deg |  | 410 |
| 212 | `DEEP_COLLISION_CHECK` | `True` | bool |  | 411 |
| 213 | `CLEARANCE_WARNING_MM` | `1.0` | mm |  | 412 |
| 214 | `EXPLODE_DEFAULT_FACTOR` | `1.0` | - |  | 413 |
| 215 | `DRIVE_SIDE` | `"TOP"` | string |  | 417 |
| | **Phase 4 analysis** | | | | |
| 216 | `RUN_PHASE4_ON_BUILD` | `False` | bool |  | 424 |
| 217 | `PHASE4_SAMPLES` | `180` | - |  | 425 |
| 218 | `ANALYSIS_RPM` | `1200.0` | rpm |  | 427 |
| 219 | `FORWARD_SPEED_MPS` | `0.0` | m/s |  | 428 |
| 220 | `AIR_DENSITY_KG_M3` | `1.225` | kg/m^3 |  | 429 |
| 221 | `THRUST_ANGLE_DEG` | `0.0` | deg |  | 432 |
| 222 | `THRUST_SIGN` | `1.0` | - |  | 433 |
| 223 | `CL_MAX` | `1.20` | - |  | 436 |
| 224 | `CL_MIN` | `-1.20` | - |  | 437 |
| 225 | `CD0` | `0.020` | - |  | 438 |
| 226 | `CD_K` | `0.080` | - |  | 439 |
| 227 | `STALL_MODEL` | `"CLIP"` | string |  | 440 |
| 228 | `USE_FINITE_WING_CL_SLOPE` | `True` | bool |  | 441 |
| 229 | `BLADE_YIELD_MPA` | `276.0` | MPa |  | 444 |
| 230 | `SHAFT_YIELD_MPA` | `355.0` | MPa |  | 445 |
| 231 | `STRUCTURAL_FOS_TARGET` | `1.50` | - |  | 446 |
| 232 | `EXPORT_PHASE4_CSV` | `True` | path |  | 449 |
| 233 | `EXPORT_PHASE4_REPORT` | `True` | bool |  | 450 |
| 234 | `GENERATE_PHASE4_PLOTS` | `False` | bool |  | 451 |
| 235 | `PHASE4_OUTPUT_DIR` | `str(Path(PROJECT_OUTPUT_DIR) / "analysis")` | path |  | 452 |
| 236 | `RPM_SWEEP_MIN` | `300.0` | rpm |  | 455 |
| 237 | `RPM_SWEEP_MAX` | `1800.0` | rpm |  | 456 |
| 238 | `RPM_SWEEP_STEP` | `150.0` | rpm |  | 457 |
| | **Phase 7 transient CFD** | | | | |
| 239 | `RUN_PHASE7_ON_BUILD` | `False` | bool |  | 481 |
| 240 | `PHASE7_OUTPUT_DIR` | `str(Path(PROJECT_OUTPUT_DIR) / "transient_cfd")` | path |  | 482 |
| 241 | `PHASE7_SOLVER` | `"overPimpleDyMFoam"` | string |  | 484 |
| 242 | `PHASE7_RPM` | `ANALYSIS_RPM` | rpm |  | 485 |
| 243 | `PHASE7_FORWARD_SPEED_MPS` | `FORWARD_SPEED_MPS` | m/s |  | 486 |
| 244 | `PHASE7_CYCLES` | `2.0` | rev |  | 488 |
| 245 | `PHASE7_STEPS_PER_REV` | `720` | - |  | 489 |
| 246 | `PHASE7_MOTION_TABLE_FORMAT` | `"tabulated6DoFMotion"` | string |  | 490 |
| 247 | `PHASE7_BLADE_DOMAIN_RADIUS_M` | `max(` | m |  | 495 |
| 248 | `PHASE7_BLADE_DOMAIN_SPAN_M` | `SPAN * 1.0e-3` | m |  | 499 |
| 249 | `PHASE7_BACKGROUND_RADIAL_MARGIN_M` | `3.0 * R * 1.0e-3` | m |  | 502 |
| 250 | `PHASE7_BACKGROUND_Z_MIN_M` | `-0.25 * SPAN * 1.0e-3` | m |  | 503 |
| 251 | `PHASE7_BACKGROUND_Z_MAX_M` | `1.25 * SPAN * 1.0e-3` | m |  | 504 |
| 252 | `PHASE7_BACKGROUND_CELLS` | `(96, 96, 32)` | cells |  | 507 |
| 253 | `PHASE7_BLADE_CELLS` | `(48, 12, 48)` | cells |  | 508 |
| 254 | `PHASE7_MAX_COURANT` | `0.5` | - |  | 509 |
| 255 | `PHASE7_MAX_DELTA_T` | `None` | s (None=dt) |  | 510 |
| 256 | `PHASE7_AIR_DENSITY` | `AIR_DENSITY_KG_M3` | kg/m^3 |  | 513 |
| 257 | `PHASE7_KINEMATIC_VISCOSITY` | `1.5e-5` | m^2/s |  | 514 |
| 258 | `PHASE7_TURBULENCE_MODEL` | `"kOmegaSST"` | string |  | 515 |
| 259 | `PHASE7_TURBULENCE_INTENSITY` | `0.05` | - |  | 516 |
| 260 | `PHASE7_REFERENCE_LENGTH_M` | `0.02` | m |  | 517 |
| 261 | `PHASE7_USE_FORCE_COEFFS` | `True` | bool |  | 520 |
| 262 | `PHASE7_FORCE_COEFFS_REF_AREA_M2` | `(` | m^2 |  | 521 |
| 263 | `PHASE7_FORCE_COEFFS_REF_LENGTH_M` | `(` | m |  | 524 |
| 264 | `PHASE7_FORCE_COEFFS_REF_VELOCITY_MPS` | `max(` | m/s |  | 527 |
| 265 | `PHASE7_CREATE_BATCH_CASES` | `True` | bool |  | 533 |
| 266 | `PHASE7_BATCH_ECCENTRICITY_MM` | `[]` | list/dict |  | 534 |
| 267 | `PHASE7_BATCH_RPM` | `[]` | list/dict |  | 535 |
| 268 | `PHASE7_BATCH_CHORD_MM` | `[]` | list/dict |  | 536 |
| 269 | `PHASE7_BATCH_CRANK_MM` | `[]` | list/dict |  | 537 |
| 270 | `PHASE7_RUN_SOLVER` | `False` | bool |  | 541 |
| 271 | `PHASE7_OPENFOAM_EXECUTABLE` | `PHASE7_SOLVER` | string |  | 542 |
| | **Phase 6 CFD/FEM/optimization** | | | | |
| 272 | `RUN_PHASE6_ON_BUILD` | `False` | bool |  | 560 |
| 273 | `PHASE6_OUTPUT_DIR` | `str(Path(PROJECT_OUTPUT_DIR) / "simulation")` | path |  | 561 |
| 274 | `PHASE6_CFD_SNAPSHOT_ANGLES_DEG` | `list(range(0, 360, 30))` | deg (list) |  | 563 |
| 275 | `PHASE6_EXPORT_CFD_STL` | `True` | bool |  | 564 |
| 276 | `PHASE6_EXPORT_CFD_STEP` | `False` | bool |  | 565 |
| 277 | `PHASE6_CFD_LINEAR_DEFLECTION_MM` | `0.15` | mm |  | 566 |
| 278 | `PHASE6_CFD_ANGULAR_DEFLECTION_DEG` | `8.0` | deg |  | 567 |
| 279 | `PHASE6_CREATE_OPENFOAM_CASES` | `True` | bool |  | 569 |
| 280 | `PHASE6_OPENFOAM_APP` | `"simpleFoam"` | string |  | 570 |
| 281 | `PHASE6_CFD_INLET_SPEED_MPS` | `5.0` | m/s |  | 571 |
| 282 | `PHASE6_CFD_TURBULENCE_INTENSITY` | `0.05` | - |  | 572 |
| 283 | `PHASE6_CFD_TURBULENCE_LENGTH_M` | `0.02` | m |  | 573 |
| 284 | `PHASE6_CREATE_FEM_SETUP` | `True` | bool |  | 575 |
| 285 | `PHASE6_FEM_CREATE_GMSH_OBJECT` | `True` | bool |  | 576 |
| 286 | `PHASE6_FEM_MESH_MAX_MM` | `4.0` | mm |  | 577 |
| 287 | `PHASE6_FEM_MESH_MIN_MM` | `1.5` | mm |  | 578 |
| 288 | `PHASE6_FEM_BLADE_YOUNGS_MODULUS_MPA` | `68900.0` | MPa |  | 580 |
| 289 | `PHASE6_FEM_BLADE_POISSON` | `0.33` | - |  | 581 |
| 290 | `PHASE6_FEM_BLADE_DENSITY_KG_M3` | `2700.0` | kg/m^3 |  | 582 |
| 291 | `PHASE6_FEM_SHAFT_YOUNGS_MODULUS_MPA` | `200000.0` | MPa |  | 584 |
| 292 | `PHASE6_FEM_SHAFT_POISSON` | `0.30` | - |  | 585 |
| 293 | `PHASE6_FEM_SHAFT_DENSITY_KG_M3` | `7850.0` | kg/m^3 |  | 586 |
| 294 | `PHASE6_RUN_EXTERNAL_SOLVERS` | `False` | bool |  | 588 |
| 295 | `PHASE6_RUN_CFD_SNAPSHOT` | `False` | bool |  | 589 |
| 296 | `PHASE6_RUN_FEM_SOLVER` | `False` | bool |  | 590 |
| 297 | `PHASE6_OPENFOAM_COMMAND` | `"simpleFoam"` | string |  | 592 |
| 298 | `PHASE6_BLOCKMESH_COMMAND` | `"blockMesh"` | string |  | 593 |
| 299 | `PHASE6_SNAPPY_COMMAND` | `"snappyHexMesh"` | string |  | 594 |
| 300 | `PHASE6_SURFACE_FEATURE_COMMAND` | `"surfaceFeatureExtract"` | string |  | 595 |
| 301 | `PHASE6_CCX_COMMAND` | `"ccx"` | string |  | 596 |
| 302 | `PHASE6_GMSH_COMMAND` | `"gmsh"` | string |  | 597 |
| 303 | `PHASE6_OPTIMIZE_ON_BUILD` | `True` | bool |  | 599 |
| 304 | `PHASE6_OPTIMIZATION_OBJECTIVE` | `"MAX_THRUST_PER_POWER"` | string |  | 600 |
| 305 | `PHASE6_TARGET_THRUST_N` | `None` | N |  | 605 |
| 306 | `PHASE6_MAX_POWER_W` | `None` | W |  | 606 |
| 307 | `PHASE6_MAX_BLADE_FORCE_N` | `None` | N |  | 607 |
| 308 | `PHASE6_MIN_BLADE_FOS` | `1.50` | - |  | 608 |
| 309 | `PHASE6_RPM_CANDIDATES` | `[600.0, 900.0, 1200.0, 1500.0]` | list/dict |  | 610 |
| 310 | `PHASE6_ECC_CANDIDATES_MM` | `[5.0, 10.0, 15.0, 20.0]` | list/dict |  | 611 |
| 311 | `PHASE6_CHORD_CANDIDATES_MM` | `[50.0, 62.0, 70.0]` | list/dict |  | 612 |
| 312 | `PHASE6_CRANK_CANDIDATES_MM` | `[38.0, 44.0, 50.0]` | list/dict |  | 613 |
| 313 | `PHASE6_CFD_RESULT_CSV` | `""` | path |  | 615 |
| | **V5 requirements/materials/bearings** | | | | |
| 314 | `V5_ENGINEERING_ENABLED` | `True` | bool |  | 624 |
| 315 | `V5_OUTPUT_DIR` | `str(Path(PROJECT_OUTPUT_DIR) / "v5_engineering")` | path |  | 625 |
| 316 | `V5_DESIGN_ID` | `"CYCLOPROP-V6-REV-C"` | string |  | 626 |
| 317 | `PROJECT_VERSION` | `"14.0-audited-candidate"` | string |  | 627 |
| 318 | `V5_RELEASE_STATUS` | `"V6 ENGINEERING DEVELOPMENT / DESIGN REVIEW"` | string |  | 628 |
| 319 | `V5_ENGINEER_OF_RECORD` | `"Project Engineering"` | string |  | 629 |
| 320 | `V5_REVISION_NOTE` | `(` | string |  | 630 |
| 321 | `V5_TARGET_THRUST_N` | `10.0` | N |  | 637 |
| 322 | `V5_TARGET_TW` | `2.5` | - |  | 638 |
| 323 | `V5_MIN_STRUCTURAL_FOS` | `1.50` | - |  | 639 |
| 324 | `V5_MIN_BEARING_LIFE_H` | `1000.0` | h |  | 640 |
| 325 | `V5_MIN_CLEARANCE_MM` | `0.80` | mm |  | 641 |
| 326 | `V5_MAX_RPM` | `1500.0` | rpm |  | 642 |
| 327 | `V5_MIN_RPM` | `600.0` | rpm |  | 643 |
| 328 | `V5_MAX_PITCH_DEG` | `12.0` | deg |  | 644 |
| 329 | `V5_MAX_ANGULAR_ACCEL_DEG_S2` | `25000.0` | deg/s^2 |  | 645 |
| 330 | `V5_MAX_SHAFT_DEFLECTION_MM` | `0.30` | mm |  | 646 |
| 331 | `V5_MIN_MODAL_SEPARATION` | `1.20` | - |  | 647 |
| 332 | `V5_MAX_BLADE_PASS_HARMONIC` | `6` | - |  | 648 |
| 333 | `V5_OPERATING_RPM` | `ANALYSIS_RPM` | rpm | was a second literal 1200.0 | 651 |
| 334 | `V5_OPERATING_FORWARD_SPEED_MPS` | `FORWARD_SPEED_MPS` | m/s | was a second literal 0.0 | 652 |
| 335 | `V5_OPERATING_AIR_DENSITY` | `AIR_DENSITY_KG_M3` | kg/m^3 | was a second literal 1.225 | 653 |
| 336 | `V5_RPM_ENVELOPE` | `[600.0, 900.0, 1200.0, 1500.0]` | list/dict |  | 654 |
| 337 | `V5_WIND_ENVELOPE_MPS` | `[0.0, 2.5, 5.0]` | list/dict |  | 655 |
| 338 | `V5_ECCENTRICITY_ENVELOPE_MM` | `[5.0, 10.0, 15.0, 20.0]` | list/dict |  | 656 |
| 339 | `V5_AL6061T6_YIELD_MPA` | `BLADE_YIELD_MPA` | MPa |  | 660 |
| 340 | `V5_STEEL_YIELD_MPA` | `SHAFT_YIELD_MPA` | MPa |  | 661 |
| 341 | `V5_STEEL_E_MPA` | `PHASE6_FEM_SHAFT_YOUNGS_MODULUS_MPA` | MPa |  | 662 |
| 342 | `V5_STEEL_NU` | `PHASE6_FEM_SHAFT_POISSON` | - |  | 663 |
| 343 | `V5_STEEL_DENSITY_KG_M3` | `PHASE6_FEM_SHAFT_DENSITY_KG_M3` | kg/m^3 |  | 664 |
| 344 | `V5_AL_E_MPA` | `PHASE6_FEM_BLADE_YOUNGS_MODULUS_MPA` | MPa |  | 665 |
| 345 | `V5_AL_DENSITY_KG_M3` | `PHASE6_FEM_BLADE_DENSITY_KG_M3` | kg/m^3 |  | 666 |
| 346 | `V5_ROD_E_MPA` | `200000.0` | MPa |  | 667 |
| 347 | `V5_ROD_NU` | `0.30` | - |  | 668 |
| 348 | `V5_MAIN_BEARING_VENDOR` | `"Candidate: 6001-2RS class (supplier verification required)"` | string |  | 672 |
| 349 | `V5_MAIN_BEARING_PART_NUMBER` | `"6001-2RS class"` | string |  | 673 |
| 350 | `V5_MAIN_BEARING_BORE_MM` | `12.0` | mm |  | 674 |
| 351 | `V5_MAIN_BEARING_OD_MM` | `28.0` | mm |  | 675 |
| 352 | `V5_MAIN_BEARING_WIDTH_MM` | `8.0` | mm |  | 676 |
| 353 | `V5_MAIN_BEARING_DYNAMIC_C_N` | `5100.0` | N |  | 677 |
| 354 | `V5_MAIN_BEARING_STATIC_C0_N` | `2800.0` | N |  | 678 |
| 355 | `V5_MAIN_BEARING_DATA_STATUS` | `"ASSUMPTION / VERIFY CATALOG"` | string |  | 679 |
| 356 | `V5_PIVOT_BEARING_VENDOR` | `"Candidate: standard 688-2RS class"` | string |  | 680 |
| 357 | `V5_PIVOT_BEARING_PART_NUMBER` | `"688-2RS (verify supplier)"` | string |  | 681 |
| 358 | `V5_PIVOT_BEARING_BORE_MM` | `8.0` | mm |  | 682 |
| 359 | `V5_PIVOT_BEARING_OD_MM` | `16.0` | mm |  | 683 |
| 360 | `V5_PIVOT_BEARING_WIDTH_MM` | `5.0` | mm |  | 684 |
| 361 | `V5_PIVOT_BEARING_DYNAMIC_C_N` | `2750.0` | N |  | 685 |
| 362 | `V5_PIVOT_BEARING_DATA_STATUS` | `"ASSUMPTION / VERIFY CATALOG"` | string |  | 686 |
| 363 | `V5_PITCH_LOAD_ARM_FRACTION` | `0.30` | - |  | 689 |
| 364 | `V5_SHAFT_OVERHANG_MM` | `35.0` | mm |  | 690 |
| 365 | `V5_BEARING_LOAD_SHARE` | `1.0` | - | conservative: all computed radial load assigned to critical bearing; no arbitrary split | 691 |
| 366 | `V5_DESIGN_LOAD_FACTOR` | `1.25` | - |  | 692 |
| 367 | `V5_UNBALANCE_G_MM` | `1.0` | g.mm |  | 693 |
| 368 | `V5_FATIGUE_STRESS_FACTOR` | `1.15` | - |  | 694 |
| 369 | `V5_BEARING_ROTATION_FACTOR` | `1.0` | - |  | 695 |
| 370 | `V5_ROD_END_FACTOR` | `1.15` | - |  | 696 |
| 371 | `V5_ALLOW_ANALYTICAL_PASS` | `True` | bool |  | 700 |
| 372 | `V5_EXTERNAL_SOLVER_REQUIRED_FOR_RELEASE` | `True` | bool |  | 701 |
| | **Phase 5 manufacturing** | | | | |
| 373 | `PHASE5_OUTPUT_DIR` | `str(Path(PROJECT_OUTPUT_DIR) / "manufacturing")` | path |  | 1496 |
| 374 | `EXPORT_INDIVIDUAL_STEP` | `True` | bool |  | 1498 |
| 375 | `EXPORT_INDIVIDUAL_STL` | `False` | bool |  | 1499 |
| 376 | `GENERATE_TECHDRAW_PAGES` | `True` | bool |  | 1501 |
| 377 | `TECHDRAW_INCLUDE_COMPONENT_PAGES` | `True` | bool |  | 1502 |
| 378 | `PHASE5_PROJECT_NAME` | `"CycloProp Industry V5"` | string |  | 1504 |
| 379 | `PHASE5_PART_NUMBER` | `"CYCLO-V5-001"` | string |  | 1505 |
| 380 | `PHASE5_REVISION` | `"B"` | string |  | 1506 |
| 381 | `PHASE5_DESIGNED_BY` | `"Engineering"` | string |  | 1507 |
| 382 | `PHASE5_STATUS` | `"ENGINEERING PROTOTYPE / DESIGN REVIEW"` | string |  | 1508 |
| 383 | `GENERAL_LINEAR_TOLERANCE_MM` | `0.20` | mm |  | 1510 |
| 384 | `GENERAL_ANGLE_TOLERANCE_DEG` | `0.50` | deg |  | 1511 |
| 385 | `SHAFT_DIAMETER_TOLERANCE_MM` | `0.03` | mm |  | 1512 |
| 386 | `BEARING_SEAT_TOLERANCE_MM` | `0.02` | mm |  | 1513 |
| 387 | `HOLE_DIAMETER_TOLERANCE_MM` | `0.10` | mm |  | 1514 |
| 388 | `PHASE5_MATERIAL_AL` | `"Aluminium 6061-T6"` | string |  | 1517 |
| 389 | `PHASE5_MATERIAL_STEEL` | `"Steel / EN8 equivalent"` | string |  | 1518 |
| 390 | `PHASE5_MATERIAL_SS` | `"Stainless steel 304"` | string |  | 1519 |
| 391 | `PHASE5_MATERIAL_BRONZE` | `"Bronze bearing alloy"` | string |  | 1520 |
| 392 | `PHASE5_FINISH_AL` | `"Deburr + 0.2-0.5 mm edge break; anodize optional"` | string |  | 1522 |
| 393 | `PHASE5_FINISH_STEEL` | `"Deburr + light corrosion protection"` | string |  | 1523 |
| 394 | `PHASE5_FINISH_SS` | `"Deburr + passivate/polish as required"` | string |  | 1524 |
| 395 | `PHASE5_FINISH_BRONZE` | `"Deburr + bearing-compatible finish"` | string |  | 1525 |
| 396 | `PHASE5_EXPORT_PARTS` | `[` | list |  | 1528 |
| | **V6 control layer** | | | | |
| 397 | `V6_STATUS_VALUES` | `{` | set |  | 12083 |
| 398 | `V6_MIN_TRANSMISSION_ANGLE_DEG` | `20.0` | deg |  | 12087 |
| 399 | `V6_POLAR_CSV` | `""` | path |  | 12088 |
| 400 | `V6_SPANWISE_STATIONS` | `12` | - |  | 12089 |
| 401 | `V6_UNCERTAINTY_RPM_FRAC` | `0.02` | - |  | 12090 |
| 402 | `V6_UNCERTAINTY_GEOMETRY_FRAC` | `0.01` | - |  | 12091 |
| 403 | `V6_UNCERTAINTY_AIR_DENSITY_FRAC` | `0.01` | - |  | 12092 |
| 404 | `V6_UNCERTAINTY_MODEL_FRAC` | `0.10` | - |  | 12093 |
| 405 | `V6_FATIGUE_SE_MPA` | `180.0` | MPa | preliminary screening assumption | 12094 |
| 406 | `V6_FATIGUE_UTS_MPA` | `550.0` | MPa | preliminary steel screening assumption | 12095 |
| 407 | `V6_FATIGUE_SURFACE_FACTOR` | `0.85` | - |  | 12096 |
| 408 | `V6_BEARING_SPEED_MARGIN` | `0.80` | - |  | 12097 |
| 409 | `V6_OVERSPEED_FACTOR` | `1.10` | - |  | 12098 |
| 410 | `V6_CRITICAL_SPEED_SEPARATION` | `1.20` | - |  | 12099 |
| 411 | `V6_MIN_BLADE_BALANCE_RATIO` | `0.995` | - |  | 12100 |