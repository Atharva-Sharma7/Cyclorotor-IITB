# Design Recommendation (preliminary, v0.1, 2026-11-07)

Status: **preliminary architecture freeze for Stage 2 work**. It may change at the decision gates in §5. Every number carries its origin tag. LOM-1 and MM-2 are our models (see `aerodynamic_findings.md`, `tools/cyclo/`).

## 1. What we are designing for
- Official requirements (`challenge_requirements.md`): ≥ 10 N thrust; T/W > 2.5 on the complete module (rotor, frame, pitch mechanism, motor, actuator, mounts); thrust vectoring demonstrated through kinematics and performance analysis; CAD, kinematic, aerodynamic and structural evidence.
- **Design point: rated thrust 12 N.** At the predicted module mass of about 430 g (with a 10 % growth allowance), 10 N would give T/W = 2.4. That fails, so the module must be rated at ≥ 10.6 N. 12 N gives T/W ≈ 2.9 with margin [CALC].
- Battery and ESC: the rules do not list them. The ESC (about 10 g) is included in our mass. The battery is excluded, as an UNKNOWN to confirm with the organisers.

## 2. Recommended baseline: architecture A2 — "servo-vectored four-bar cyclorotor"

| Parameter | Value | Evidence |
|---|---|---|
| Blades | 4 (3-blade variant A5 kept open, see gate G1) | Power loading improves up to 4 blades at fixed chord [FT 0101]; 4 blades is the configuration of the main validation datasets [FT 0101, 0206, 0309] |
| Radius R | 110 mm | Sizing sweep: T/W optimum is compact (R 100–110) at rpm < 2500 [CALC, MM-2 × LOM-1] |
| Chord c | 70 mm (c/R = 0.64) | Optimum c/R 0.5–0.8 [ABS 0102]; 0.65 [FT 0206]; 0.66 at UAV scale [ABS 0108] |
| Span b | 250 mm (b/R 2.3) | Larger span lowers power. Blade and frame mass rise with span. Trade in MM-2 |
| Airfoil | NACA 0015 (symmetric, 15 %) | Best power loading of 0006/0010/0015 [FT 0101]; better with end plates [FT 0206] |
| Pivot | 25–30 % chord, **blade CG on the pivot axis ±1 mm** | Pivot 25 % optimum for 45°/25° [FT 0101]. CG offset adds 0.14 N·m per mm of steady pitch torque [CALC, mechanical_design_research.md] |
| Pitch schedule | ≈ +45° / −26° (first-harmonic amplitude 35°, +7° bias) produced by the four-bar | 45°/25° best power loading [FT 0101] |
| Four-bar linkage | Crank a = 25 mm, rod L = 112.8 mm (= √(R² + a²)), eccentricity **e = 14 mm (adjustable 12–16 mm by slotted eccentric)**, crank mounting bias +7° | `tools/cyclo/kinematics.py` (validated: Parsons ±0.4°, v14 ±8.48° reproduced). e = 14 mm gives +37.6/−32.6° before bias |
| Thrust vectoring | Eccentric hub rotated 360° about the rotor axis by a servo through a reduction gear sector. **Force direction rotates 1:1 with eccentric phase** (exact kinematic identity, unit-tested), plus an rpm-dependent tilt offset to be trimmed | TAMU servo-rotated offset, flown [FT 0405]; phase controls direction [FT 0202]; tilt about 30° needs a trim offset [FT 0101] |
| End plates | Lightened CFRP rotating end frames (spiders) carry the blades at both ends. **Stationary end plates not adopted in the baseline** (+45 g pushes the module over budget) | FM 0.54 → 0.72 with stationary plates [FT 0206], but the mass penalty is decisive here. Revisit at gate G2 |
| Blade construction | Foam core + closed 2-ply CFRP skin + CFRP spar; ≈ 25 g per blade | A bare spar twists about 7.4°, a closed skin about 0.4° [CALC, mech]. Flexibility hurts thrust [FT 0101; ABS 0107] |
| rpm at 12 N | ≈ 1830 (optimistic) – 1880 (conservative) | LOM-1 [CALC] |
| Shaft power at 12 N | 205 – 280 W; torque 1.07 – 1.41 N·m | LOM-1 two calibrations [CALC] |
| Drive | BLDC outrunner (T-Motor MN4006-class, about 68 g) + GT2 belt, about 3.5–3.7:1 | Mechanical research. **Current margin is marginal at 1.4 N·m (about 16 A vs a 14–16 A rating), see risk R2** |
| Module mass | 388 g nominal + 10 % growth = **427 g** | MM-2 calibrated to the component budget in `mechanical_design_research.md` [CALC; components partly UNVERIFIED] |
| T/W at 12 N | **2.86** (with growth margin); 3.15 without | [CALC] |
| Blade centrifugal load | ≈ 100–107 N per blade at 1830–1880 rpm | F = mΩ²R [CALC] |

Why not the alternatives (scores in `design_architecture_matrix.csv`):
- **A0, v14 as-is** (32/100): ±8.5° pitch, no vectoring, solid Al blades.
- **A1, fixed eccentric**: fails the mandatory vectoring requirement.
- **A3, stationary end plates** (74): over budget.
- **A4, variable eccentricity** (74): a second actuator and higher bearing loads. We keep a *manually* adjustable eccentricity instead.
- **A6, cam** (64): the +25 % gain has only model or abstract evidence, and the cam is hard to make.
- **A7, per-blade servos** (52): ±40° at about 31 Hz is beyond servo bandwidth.

## 3. What we keep from v14 (retain / redesign / verify)
| Item | Decision | Reason |
|---|---|---|
| Parametric FreeCAD framework, audit and clearance tooling, documentation discipline | **Retain** | Works as infrastructure. Must actually be run in FreeCAD 1.1 |
| Overall envelope (R 100, b 220, c 62) | **Retain as a neighbour** of the new point (R 110, b 250, c 70) | Close to the T/W optimum [CALC] |
| Four-bar topology (crank on pitch shaft, rods to a common eccentric pin) | **Retain** | Literature-standard [FT 0101, 0401] |
| Crank 44 mm / eccentric 5.95 mm / fixed eccentric angle | **Redesign**: a = 25 mm, e = 14 mm, rotatable eccentric | Amplitude and vectoring |
| Cambered NACA (m 2.5 %, t 12 %) | **Redesign**: NACA 0015 | Evidence favours symmetric 15 % sections |
| Solid aluminium blades | **Redesign**: composite | Mass (about 0.75 kg → about 0.1 kg) |
| Thrust projection on +X | **Fix**: report the vector magnitude and direction | Audit found the wrong axis |
| Loads in shaft/bearing/rod checks | **Fix**: add centrifugal and pitch-inertia loads | Audit |
| CFD templates (Fluent/OpenFOAM steady) | **Replace** with the OpenFOAM v2606 overset transient pipeline | `CFD_methodology.md` v0.2 |

## 4. Evidence trail for the main decisions
| Decision | Independent sources (grade) | Residual risk |
|---|---|---|
| ~40° amplitude / 45°/25° asymmetry | 0101 (A), 0206 (A), 0108/0109 (D), 0405 (B) | 25° optimum in one model [0205, C], explained by its equal-rpm comparison |
| c/R ≈ 0.65 | 0206 (A), 0102 (D), 0108 (D), 0209 (D) | — |
| NACA 0015 | 0101 (A), 0206 (A) | 0101 internal inconsistency (0010 vs 0015) |
| Servo-rotated eccentric for vectoring | 0405 (B, flown), 0101 (A), 0202 (A), our kinematics test | rpm-dependent tilt must be characterised (CFD + test) |
| Composite stiff blades | 0101 (A), 0107 (D), mechanical calcs (C) | skin properties UNVERIFIED |
| 12 N with ~430 g | LOM-1 calibrated ±5 % on 2 measured rotors (B/C); MM-2 (C) | **Power calibration uncertain** (0.41–0.55 FM bracket); motor margin |

## 5. Decision gates (Stage 2)
| Gate | Date | Question | Decided by |
|---|---|---|---|
| G0 | 10 Nov | Does the OpenFOAM overset pitching-blade case work (closure < 0.01°)? | CFD smoke tests |
| G1 | 17 Nov | 3 vs 4 blades at equal thrust: thrust ripple, power, mass | 2D CFD + MM-2 + vibration estimate |
| G2 | 20 Nov | Power at 12 N confirmed within the LOM-1 bracket? If CFD + 3D correction gives P > 280 W, upsize the motor (+20–40 g) or the span. Does a power saving from end plates justify +45 g? | CFD + mechanical |
| G3 | 24 Nov | Design freeze: final linkage dimensions, blade layup, motor/ESC/servo part numbers | All |

## 6. Top risks
| # | Risk | Mitigation |
|---|---|---|
| R1 | Mass growth. **2026-11-07 CAD v16 (flight-module layout, CFRP) measures 436.7 g → T/W 2.80 at 12 N** (`cad_v16_report.md`). Earlier: high case 541 g; CAD v15 (AutoCAD, v14-derived stand layout) measures 707 g**, so an architecture change is needed (`cad_v15_report.md` §5) | Side-plate frame, belt drive, integrated vectoring ring, single pivot-bearing type; 3-blade fallback (−27 g); 1-ply skin; weigh-as-you-go mass ledger in the BOM |
| R2 | Motor and belt current margin at 1.4 N·m | **Closed for selection 2026-11-12 (`component_selection.md`): T-Motor Velox V2812 KV925 (78.6 g) + Gates 2MGT 9 mm 72T/16T (4.5 : 1) + Tekko32 F4 45A on 6S; ≈ 22 A at rated, 30 A at the e = 15 slot. Residual: motor thermal without prop airflow → bench test. Module ≈ 474 g → T/W 2.58 at 12 N (CAD v19 pending). New: the rod-force resultant overloads the 6802 pair at 20 mm spacing (L10 33 h, s0 < 1) → spacing ≥ 40 mm; FEA net-load case in progress** |
| R3 | Pitch-link and eccentric loads and fatigue; servo holding torque (about 6 kg·cm, ×2 SF) | CG on the pivot axis; self-locking worm or sector reduction; crank ≥ 10 × 4 mm 7075. **Update 2026-11-12 (`kinematics_vectoring_report.md`): turntable torque ≈ 0 mean ± 0.14 N·m 4P → 1.4 kg·cm (2.8 with SF 2); Dynamixel XL330 + m0.8 68T/15T gives ≈ 7× margin. Pin 35/50 N mean/peak at 2290 rpm. Blade CG 5 mm aft as drawn → balance blades (halves link loads)** |
| R4 | Absolute aero prediction uncertainty (2D CFD, low-order model) | Cross-code validation against Irwin [0308/0309]; report bands, not single numbers |
| R6 | Shaft cantilever deflection / rotor critical speed. **FEA 2026-11-07: 10 × 8 shaft gave a 26 Hz mode below 1P. Resolved with a 15 × 13 shaft (50.6 Hz, 0.39 mm)** | `FEA_report_v16.md` §3 |
| R9 | Spider out-of-plane backward whirl coincided with 1P (Campbell, 1.5 mm solid spiders) | **Resolved: sandwich spiders 0.5/4/0.5 → ≥1.95×1P, ≥14 % from 4P** (`FEA_report_v16.md` §10) |
| R10 | Eccentric pin Ø4 cantilever: 172 MPa fully reversed | Hardened dowel or Ø5, or top bridge support. **Update 2026-11-08 (CAD v17): pin changed to Ø5 → 88 MPa fully reversed [CALC], specified as a hardened dowel; rod eye at the Ø5.2 bore stays below 5 MPa (e/d 0.87 noted for an eyelet). A top bridge was modelled and collides with the rods at every rotor angle (24/24 steps), so it is rejected. Module 458.8 g, T/W 2.67. Still open: only 4 mm embedment in the PA-CF turntable (≈ 40 MPa bearing, fully reversed [CALC, rough]) → metal insert or boss recommended. `cad_v17_report.md` §2** |
| R11 | **CFD (2D, 2026-11-07): as-built linkage gives ≈ 8 N (3D) at 1880 rpm, so 12 N needs ≈ 2290 rpm** | **Decided after B0/E15/E16 CFD:** nominal e = 14, rated ≈ 2290 rpm / 223 W shaft; e = 15 is the thrust-margin slot setting (≈ +14 % thrust, +37 % power); e = 16 rejected. **4P mode fixed 2026-11-12: spider core 4 → 6 mm (axial blade-translation mode) → 4P margin ≥ 13 % over 1700–2400 rpm (30 % at rated), +1.1 g** (`FEA_report_v16.md` Part 3); re-size motor/belt (`CFD_results_v16.md` §7). **Update 2026-11-12 (later): the fix was in v16 only; merged with the v17 corrections into CAD v18 (`cad_v18_report.md`): 51 solids, 0 collisions, 460.9 g, T/W 2.65. v18 is the current module file** |
| R7 | Frame mode at 114 Hz crossed by 4P excitation near 1710 rpm | Stiffen motor arm / cartridge boss, or operate above about 1800 rpm; tap test |
| R8 | Module must be mounted at both side plates (upper-only mount sways 4.5 mm even with sandwich plates) | Interface requirement in the integration plan |
| R5 | OpenFOAM learning curve and schedule | Day-1 smoke tests; nested-AMI fallback; LOM-1 still provides an evidence-backed thrust estimate |

Full register (34 risks, L×S scoring, BT-x verification links): `risk_register.md`.

## 7. Stage 2 deliverable map (due 02 Dec 2026)
Status 2026-11-12: items 2, 5, 6, 8, 9, 10, 11 drafted (`kinematics_vectoring_report.md`, `component_selection.md`, `mass_ledger_v18.md`, `BOM_v18.csv`, `manufacturing_assembly_plan.md`, `risk_register.md`, `build_test_plan.md`); item 1 → CAD v19 in progress; item 3 → wall-resolved CFD (`CFD_results_v18.md`) in progress; item 4 → net-load FEA in progress; report draft in `docs/report/`.

| # | Official item | Source of evidence | Owner file(s) | Target date |
|---|---|---|---|---|
| 1 | CAD of complete module | FreeCAD 1.1, v14 framework re-parameterised to §2 | `cyclorotor_industry_v15*.py` (new file; v14 kept) | 24 Nov (after G3) |
| 2 | Kinematic model of pitch mechanism + vectoring | `tools/cyclo/kinematics.py` + plots of θ(ψ) and force direction vs eccentric phase | `tools/`, report chapter | 14 Nov |
| 3 | Aero analysis for thrust | LOM-1 sweep + OpenFOAM 2D URANS (validated) + 3D correction band | `CFD_methodology.md`, `tools/cfd/` | 28 Nov |
| 4 | Structural analysis (blades, supports, frame, shaft, linkages) | Hand calcs + CalculiX (FreeCAD FEM) | `mechanical_design_research.md` → FEA reports | 28 Nov |
| 5 | Motor, actuator, bearing, controller selection | Catalogue + duty cycle from CFD torque | `component_catalog.csv` | 24 Nov |
| 6 | Material selection + mass estimate | MM-2 → itemised mass ledger | BOM | 26 Nov |
| 7 | T/W estimate | with uncertainty band | report | 28 Nov |
| 8 | Manufacturability and assembly plan | processes in the mechanical doc | report | 28 Nov |
| 9 | BOM and cost | catalogue (INR) | BOM | 28 Nov |
| 10 | Risk assessment | §6 expanded | report | 28 Nov |
| 11 | Build and test plan | `experimental_testing_plan.md` | report | 26 Nov |
| — | Report assembly, figures, review | — | — | 29 Nov – 01 Dec |
