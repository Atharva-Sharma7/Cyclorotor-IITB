# CycloDrone-M2: 2D URANS in Ansys Fluent 2026 R1 Student

Created 21 Nov 2026. Stage 2 deadline **2 Dec 2026**.
Reference work: the team's OpenFOAM v14 study (`..\Git_files\Cyclorotor-IITB-main`, summarised in `..\CFD_work_summary.md`).
Goal: rebuild the 2D URANS in Fluent, simulate the **rated 2480 rpm directly** (OpenFOAM only ran 2284 rpm and scaled), and close the verification gaps listed in §4.

> **Status, 30 Nov 2026.** This is the set-up plan, written for CAD v21.1 (2480 rpm). The final design runs at 2495 ± 10 rpm, with thrust and T/W quoted at 2485 rpm (14.84 N, T/W 2.797 / 2.607; `cad/v21_3/design_point_v21_3.json`). The Fluent hover run and the wind study at 2495 rpm (`wind/`) and the CAD v21.1 → v21.3 comparison (`results/CAD_v21_1_vs_v21_3_comparison.md`) carry this work to the final design.

Folders: `mesh\` (Fluent mesh), `udf\` (pitch-motion UDF), `journal\` (scripted set-up), `case\` (Fluent working directory: .cas/.dat), `results\` (cyclo_forces.csv, plots, summary).

---

## 1. Parameters to verify before and during the Fluent set-up

Status: **[F]** = fixed by the frozen design (only verify), **[D]** = decision for us, **[C]** = calculated from [F], **[V]** = verify in Fluent.

### 1a. Design / operating point (CAD v21.1 rev 6, `design_point.json`)
| # | Parameter | Value | Status | Source |
|---|---|---|---|---|
| 1 | Number of blades | **4** (HANDOFF.md "3" is a typo) | F | `cyclorotor_v21_1.lsp` L89 (`C211_N 4`) |
| 2 | Airfoil | **NACA 0015**, open (blunt) TE 0.315 % c (HANDOFF.md "0012" is a typo) | F | lsp L71, L89 (`C211_T 0.15`) |
| 3 | Chord c | **70 mm** | F | lsp L89 |
| 4 | Pivot (orbit) radius R | **110 mm** | F | lsp L89 |
| 5 | Blade span b | **250 mm** (2D result × 0.25 m) | F | lsp L89 |
| 6 | Pivot location | **25 % chord** from the LE | F | lsp L89 |
| 7 | Shaft | Ø15 mm in the CFD (central wall; CAD shaft 20 × 17.5) | F | `make_cyclo2d.py` |
| 8 | Four-bar linkage | crank **25 mm**, rod **115.08 mm**, eccentric angle 0°, rotation **clockwise** (viewed from +z) | F | lsp L91 |
| 9 | Eccentricity e_eff (loaded) | **14.0 mm** (static pre-set 12.42 mm; build trim 14.0–14.5 mm) | F | `design_point.json` |
| 10 | Pitch range at e 14 | **+45.7° / −27.1°** (exact four-bar, not a sinusoid) | F/V | CFD_template_tables §1 |
| 11 | Pitch at t = 0 (blades at 0/90/180/270° from +x) | **+45.14 / +10.59 / −26.41 / −3.92°** | V | `og_prod/case_meta.txt` |
| 12 | Rated speed | **2480 ± 25 rpm** | F | `design_point.json` |
| 13 | Module mass | **505.1 g** → weight 4.953 N | F | `design_point.json` |
| 14 | Design thrust (3D) | **14.55 N** central, band 13.09–16.10 N (scaled, never simulated at 2480) | V | `design_point.json` |
| 15 | T/W | **2.937** central / 2.642 low edge | V | `design_point.json` |
| 16 | Shaft power | 343.4 W central | V | `design_point.json` |
| 17 | Thrust direction | design axis **90°** (OpenFOAM: 80.9°; tolerance ±10°) | V | CFD_results_v18 §1 |

### 1b. Requirements the CFD must support
| Requirement | Limit | 3D thrust needed at 505.1 g |
|---|---|---|
| Official thrust | ≥ 10 N | 10 N |
| Official T/W | > 2.5 | > 12.38 N |
| Team floor (2.5 × 1.05) | ≥ 2.625 | ≥ 13.00 N |
| Team target | 2.75 | 13.62 N |
| 2D thrust needed for 14.55 N at k_T 0.95 | | **15.32 N (2D)** |
| OpenFOAM 2D at 2284 rpm, scaled by rpm² to 2480 | | 15.34 N 2D, 229 W aero (prediction to check) |

### 1c. Fluid
| # | Parameter | Value | Status | Note |
|---|---|---|---|---|
| 18 | Fluid | **Air**, incompressible (Mach 0.08) | F | |
| 19 | Density ρ | **1.2 kg/m³** (OpenFOAM value) vs 1.225 ISA (Fluent default) | **D** | keep 1.2 to compare with OpenFOAM (≈ 2 % conservative vs ISA) |
| 20 | Viscosity μ | **1.8e-5 Pa·s** (ν 1.5e-5 m²/s) | D | Fluent default 1.7894e-5 |
| 21 | Gravity | off | F | |

### 1d. Derived at 2480 rpm [C]
| Quantity | 2480 rpm | 2284 rpm (OpenFOAM check) |
|---|---|---|
| Ω (rad/s) | 259.71 | 239.18 |
| Period (s) | 0.024194 | 0.026270 |
| Pivot speed ΩR (m/s) | 28.57 | 26.31 |
| Re_c = ΩR·c/ν | 1.33 × 10⁵ | 1.23 × 10⁵ |
| Reduced frequency c/2R | 0.318 | 0.318 |
| Δt at 0.5° / 0.25° per step (s) | 3.360e-5 / 1.680e-5 | 3.648e-5 / 1.824e-5 |
| Reference area A = 2Rb | 0.055 m² | 0.055 m² |

### 1e. Domain and mesh (copy of the validated OpenFOAM layout)
| # | Parameter | Value | Status |
|---|---|---|---|
| 22 | Far field radius | 2.2 m (20 R) | F (domain study recommended) |
| 23 | Rotor zone radius | 0.178 m | F |
| 24 | Blade-disc radius (about each pivot) | 0.060 m | F |
| 25 | Interfaces | **5**: rotor↔far field, 4 × blade disc↔rotor | F |
| 26 | Blade O-grid | 22 layers, first cell 2e-5 m, growth ≈ 1.14, 150 points per side, 4 across the TE | F (y⁺ must be re-checked at 2480 rpm) |
| 27 | Cell count | ≈ 248 k (coarse), ≈ 446 k (medium) | V (Student cell limit: check at mesh load) |
| 28 | Thickness | 2D (Fluent 2D, no extrusion) | F |

### 1f. Solver set-up
| # | Parameter | Value | Status |
|---|---|---|---|
| 29 | Fluent mode | 2D, **double precision (2ddp)**, pressure-based, transient | F |
| 30 | Turbulence | **k-ω SST**, fully turbulent; Transition SST as one sensitivity run | D |
| 31 | Far-field BC | pressure outlet, 0 Pa gauge, backflow Tu 1 %, length 0.7 mm (0.01 c) | D |
| 32 | Walls | blades + shaft: no-slip, moving with their zone | F |
| 33 | Motion | rotor zone: −259.71 rad/s about z; each blade disc: **relative to the rotor zone**, pitch rate dθ/dt from a **UDF** (`DEFINE_ZONE_MOTION`) using the exact four-bar formula | F |
| 34 | Spin-up | smooth ramp ω(t) = Ω(1 − cos(πt/Tr))/2 over 2 rev (an impulsive start diverged in OpenFOAM) | F |
| 35 | Time step | 0.5°/step production (3.36e-5 s); 0.25° check | D |
| 36 | Inner iterations | 10–20 per step, until forces change < 0.1 % in the step | D |
| 37 | Run length | ≥ 12 rev; average over the last 2–4 rev | F |
| 38 | Reference depth | 0.25 m, or scale per-metre forces by 0.25 | V |

### 1g. Outputs (written every step to `results\cyclo_forces.csv`)
Per blade and total: Fx, Fy, moment about each pivot and about the shaft; derived: thrust |F|, direction atan2(Fx,Fy), torque Q, power P = QΩ (+ pitch power), CT = T/(ρA(ΩR)²), FM = (T/P)·√(T/(2ρA)), per-revolution means, phase-resolved curves; y⁺; contours (vorticity, Cp, velocity) at several azimuths.

---

## 2. Pass / fail checks

| Check | Criterion |
|---|---|
| Pitch kinematics | θ(t) matches the four-bar within 0.05°; closes within 0.01° per rev |
| Cycle convergence | per-rev mean thrust and torque change < 1 % for 3 consecutive revs |
| y⁺ | ≈ 1 on the blades (max < 5) |
| Blade periodicity | the 4 blade mean forces within 2 % |
| Interfaces | mass imbalance negligible; no force jumps tied to interface position |
| Force signal | no large step-to-step oscillation (the OpenFOAM run had ±4 N); inner iterations converge |
| Code-to-code | Fluent at 2284 rpm within ±5 % of OpenFOAM (13.01 N / 178.8 W, 80.9°) |
| Grid (GCI, Celik 2008) | coarse vs medium: GCI < 5 % on T and P |
| Time step | 0.5° vs 0.25°: mean T, P change < 2 % |

---

## 3. Proposed Fluent run matrix (to confirm)

| Run | rpm | Mesh | Δt | Purpose |
|---|---|---|---|---|
| F0 smoke | 2480 | coarse | 1° | set-up, UDF, interfaces, 1–2 rev |
| F1 | 2284 | coarse | 0.5° | code-to-code vs OpenFOAM |
| **F2** | **2480** | coarse | 0.5° | **rated point, direct (replaces rpm² scaling)** |
| F3 | 2480 | medium | 0.5° | grid GCI |
| F4 | 2480 | coarse | 0.25° | time-step check (restart from F2) |
| F5 (optional) | 2480 | coarse | 0.5° | Transition SST sensitivity |

---

## 4. Known gaps in the OpenFOAM work and how this Fluent work closes them

| # | Gap (from the team's OpenFOAM study) | Fluent action |
|---|---|---|
| G1 | **Accuracy not checked:** no mesh-independence (GCI), time-step, domain-size or turbulence-model study completed | F3 (GCI), F4 (Δt), F5 (turbulence); domain study if time allows |
| G2 | **No validation** against a published experiment (Irwin hover rotor, Benedict) | Code-to-code F1 vs OpenFOAM; experimental validation only if time allows; state clearly as verification, not validation |
| G3 | **Noisy forces:** ±4 N step-to-step, bursts to ±56 N; PIMPLE not converged within the step (p residual stalls near 1 %, max Co 12) | Fixed small Δt (0.5°), enough inner iterations to converge each step, monitor in-step convergence |
| G4 | **Thrust direction** 80.9° vs 90° design axis | Report Fluent direction; compare at 2284 and 2480 rpm |
| G5 | **Physics left out:** fully turbulent, 2D only (3D from literature factors k_T 0.90–1.00, k_P 1.15–1.55), rigid blades and linkage | Transition SST sensitivity (F5); keep the documented 2D→3D band; state limits |
| G6 | **Missing files:** no meshes, no flow states, no `og_medium/remesh.py` | New Fluent mesh built from the same geometry; all case/data files saved in `case\` |
| G7 | **External review:** aerodynamics 12/18; "numerical convergence not closed" | G1 + G3 give closed verification evidence for the report |
| G8 | Rated 2480 rpm **never simulated** (scaled with rpm²/rpm³ from 2284) | F2 simulates 2480 directly |
