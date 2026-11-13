# CFD tables for the Stage 2 report template (aerodynamic analysis, deliverable 3)

Status: **final for the production case, 2026-11-13.** The two cells marked "running" (grid GCI, 1880 rpm O-grid point) are filled when those runs end (medium mesh started 2026-11-13 00:33 UTC, ≈ 20–24 h; 1880 rpm follows, ≈ 10 h); until then the band carries a ± 5 % thrust / ± 8 % power numerical allowance. Full detail and evidence: `CFD_results_v18.md`.
Tags: [CFD] our simulation · [CALC] our calculation · [FT nnnn] paper read in full (`docs/research/papers/PAPER_nnnn.md`) · [HYP] assumption.

## 1. Methodology

| Item | What we did |
|---|---|
| **Method** | 2D unsteady RANS (URANS) of the rotor mid-span section; the 2D forces per unit span are scaled to the 250 mm blade span, then corrected 2D→3D with an empirical band from published 3D CFD and experiment (`CFD_results_v18.md` §5). An independent low-order model (LOM-1: single-streamtube momentum + quasi-steady blade element, `tools/cyclo/aero.py`) gives the cross-check. |
| **Software / version** | OpenFOAM Foundation **v14** (build 14-a4867fc914c1), solver `foamRun -solver incompressibleFluid`, in WSL Ubuntu 24.04, 8 MPI ranks. Mesh: Gmsh 4.15.2 (Python API) via `tools/cfd/make_cyclo2d.py --ogrid` and `tools/cfd/mesh_ogrid.py`. Post-processing: `tools/cfd/post_forces.py`; fields: `foamToVTK` + ParaView 5.11.2 `pvpython` + matplotlib. |
| **Geometry** | CAD v18 rotor (v16 aerodynamic geometry): 4 blades, NACA 0015 with open (blunt) TE, chord 70 mm, radius 110 mm, span 250 mm, pivot at 25 % chord, shaft Ø15 mm. Passive four-bar pitch: crank 25 mm, rod 115.08 mm, **effective eccentricity 14 mm** → pitch +45.7° / −27.1° (the exact four-bar θ(ψ) table, not a sinusoid). |
| **Mesh** | Wall-resolved structured O-grid around each blade (22 layers, first cell 2×10⁻⁵ m, growth 1.14, 150 points per surface, 3 cells across the blunt TE), unstructured triangles to the blade-disc interface; rotor disc and far field (radius 20 R = 2.2 m) as separate zones. Coarse 248 k cells; medium 446 k. One cell thick (2D). Nested non-conformal sliding interfaces (NCC): far field / rotor / 4 blade discs. checkMesh: max non-orthogonality 59° (coarse), 73° (medium); skewness ≤ 2.0. |
| **Motion** | `multiSolidBody`: rotor zone `rotatingMotion` (clockwise); each blade disc = rotor rotation composed with the four-bar pitch table (`multiMotion`, 720 points per revolution). Spin-up: smooth rpm ramp over the first 2 revolutions. |
| **Turbulence / near wall** | k-ω SST, fully turbulent; low-Re wall treatment; y⁺ on blades at the final time: mean 1.0–1.3, max 3.9. Inlet turbulence ≈ 1 % of U_tip. |
| **Numerics** | PIMPLE, 3 outer × 2 pressure correctors, 1 non-orthogonal corrector; 2nd-order backward time; linearUpwind for U, upwind for k/ω; limited-corrected Laplacians. Time step ≤ 0.5° of rotation, reduced automatically to keep max Courant ≤ 12 (production, last 2 rev: 0.05–0.28°/step, median 0.16°). |
| **Boundary / operating conditions** | Air, ρ = 1.2 kg/m³, ν = 1.5×10⁻⁵ m²/s. Hover: quiescent far field, `totalPressure` p₀ = 0 with `pressureInletOutletVelocity` at the outer boundary; moving no-slip walls on blades and shaft. Rated 2284 rpm (U_tip 26.3 m/s, Re_c = 1.23×10⁵, reduced frequency k = c/2R = 0.32). Also 1880 rpm. |
| **Outputs** | Thrust vector (magnitude and direction), aerodynamic torque/power, FM, per-blade forces vs azimuth, per-revolution convergence; vorticity, Cp and velocity fields (one snapshot shows a blade at each of ψ ≈ 0/90/180/270°). Averaging: last 2 revolutions, time-weighted. |
| **Verification (numerics)** | (1) Cycle convergence: revs 6–12 within 2 %, last change +0.6 %, statistical uncertainty 0.5 % (thrust). (2) Grid: coarse vs medium (r = 1.34), GCI per Celik et al. (2008), medium run in progress; ± 5 % / ± 8 % allowance until then. (3) Time step / near-wall: wall-function B0 (1°/step) vs wall-resolved O-grid (≤ 0.5°/step) agree within 5 % (thrust) and 2 % (power) at 2284 rpm. (3a) y⁺ ≈ 1 on blades. (3b) 4-fold periodicity: mean blade forces within 1.2 % of each other. (3c) Force-signal noise: a step-to-step odd-even oscillation (rms ≈ 4 N) from incomplete PIMPLE pressure–velocity convergence (p residual stalls near 1 %), plus 19 short bursts at one rotor phase. It is zero-mean: filtering changes the mean thrust by +1.1 %, each revolution by +0.8 / +1.5 %, each blade by +0.8–1.5 %, and the bursts alone by −0.001 % (`CFD_results_v18.md` §3.3a). (3d) Time-step independence: production restarted from its converged state at maxCo 6 (half), 2 rev, queued (ETA ≈ 04:30–08:30 UTC 14 Nov); 6-outer-corrector restart follows. (4) Kinematics: pitch tables are the exact CAD four-bar (pitch at t = 0: +45.1°, +10.6°, −26.4°, −3.9° for blades 1–4). (5) Model-to-model cross-check (verification-type; validates neither model): LOM-1 (two calibrations), and earlier wall-function CFD (B0/E15/E16). These checks bound the numerical error of the 2D solution only; a passed GCI or time-step check is not evidence that the 3D thrust is accurate. |
| **Validation (vs measured data)** | (1) Level check against published cyclorotor CT and FM (Benedict [FT 0101], Irwin et al. [FT 0309], Li et al. [FT 0206]; figure f6). This is a comparison with different rotors, so it checks the level, not the thrust value. (2) 2D→3D factors from published 3D CFD [FT 0208] and measured end-plate FM [FT 0206] on other rotors; not validated for this rotor. (3) Same-geometry validation: bench test of thrust and shaft power vs rpm (`build_test_plan.md`), pending. |
| **Limitations** | 2D: no tip vortices, end-frame effects or spanwise flow, so these enter only through the 2D→3D band. Fully turbulent SST (no transition model) at Re_c ≈ 10⁵. URANS under-resolves deep dynamic stall (ranking reliable, absolute strength less so [FT 0309]). The 2D→3D band is a modelling band from published factors on other rotors (low edge = lower edge of the assumed factors, not a proven bound); laminar–transitional effects, end-frame spoke drag and installation interference could put the rotor below it. Rigid blades and rigid linkage: the FEA shows the effective eccentricity grows with rotor load (`FEA_report_v19_netload.md` §4), so the CFD represents e_eff = 14 mm, which needs a slot pre-set of ≈ 10.7–11.1 mm at 2290 rpm. No same-geometry experimental validation yet (bench test planned). |

## 2. Simulation matrix

| Case | RPM | Pitch / phase setting | Fidelity | Purpose | Output |
|---|---|---|---|---|---|
| smoke (`cfd/smoke_coarse`, `smoke_nobl`) | 1880 | e 14 (+45.7/−27.1°), eccentric 0° | 2D URANS, 108–109 k cells, wall functions, 2 rev | Toolchain check: NCC sliding interfaces, pitch tables, forces | Ran; no performance numbers used |
| **B0** (`cyclo2d_nobl`) | 1880 | e 14 (+45.7/−27.1°) | 2D URANS, 109 k, wall functions, 1°/step, 10 rev | Baseline screening of the as-built linkage | T₂D 8.40 N, P 101.9 W, FM₂D 0.66, direction 89.5° |
| **E15** (`cyclo2d_e15`) | 1880 | e 15 (+47.9/−30.6°) | as B0 | Eccentricity / pitch-amplitude sensitivity | T₂D 9.59 N, P 140.3 W, FM₂D 0.58, 89.0° |
| **E16** (`cyclo2d_e16`) | 1880 | e 16 (+50.6/−33.8°) | as B0 | Eccentricity sensitivity (stall onset) | T₂D 9.49 N, P 159.1 W, FM₂D 0.51, 94.5° |
| og_test (`cyclo2d_og`) | 2284 | e 14 | 2D URANS O-grid 253 k (26 layers, y₁ 1×10⁻⁵) | O-grid mesh/stitching test; stopped < 1 rev | Mesh accepted; superseded by og_prod |
| **OG-prod** (`cyclo2d_prod`) | 2284 | e 14 | 2D URANS, wall-resolved O-grid 248 k, ≤ 0.5°/step, 12 rev | **Production thrust/power at rated rpm** | **T₂D 13.01 N, P 178.8 W, FM₂D 0.72, direction 80.9°** → 3D: 12.4 N (11.1–13.7), 268 W shaft |
| **OG-medium** (`cyclo2d_og_medium`) | 2284 | e 14 | as OG-prod, 446 k cells, 8 rev (GCI window revs 7–8 on both grids) | Grid independence (GCI) | running (started 2026-11-13 00:33 UTC) |
| **OG-1880** (`cyclo2d_og_1880`) | 1880 | e 14 | as OG-prod (identical mesh), 8 rev (revs 7–8 mean) | Second rpm point (T ∝ rpm²), same-rpm link to B0 | queued after OG-medium |
| LOM-1 sweep | 1500–3000 | e 14, first-harmonic fit +45.7/−27.1° | Low-order model, 2 calibrations | Independent cross-check, rpm curves | Figure f5; at 2284 rpm T 10.3–11.8 N, P_aero 246–318 W (e_span = 1) |

## 3. Sensitivity study

| Parameter | Cases | Result | Source |
|---|---|---|---|
| *Labels:* | rows on mesh, time step and filtering are **verification (numerics)**; RPM, eccentricity and near-wall rows are **model sensitivities** (not validation); the 2D→3D row rests on **published data from other rotors** (not validated for this rotor) | | |
| RPM | B0 (1880) vs OG-prod (2284); LOM-1 1500–3000; OG-1880 queued | CFD points follow T ∝ rpm² within 5 % and P ∝ rpm³ within 2 %; 3D: 10 N at 2054 rpm (195 W), 12 N at 2251 rpm (257 W), 12.4 N at 2284 rpm | f3, f5 |
| Eccentricity / pitch amplitude (e 14 / 15 / 16 = top pitch 45.7 / 47.9 / 50.6°) | B0, E15, E16 (wall functions, 1880 rpm) | e 14 → 15: +14 % thrust, +38 % power; e 15 → 16: −1 % thrust, +13 % power (stall onset) | `CFD_results_v16.md` §7, f5 |
| Near-wall model | B0 (wall functions, scaled to 2284) vs OG-prod (wall-resolved) | wall-resolved thrust +5 %, power −2 %; thrust direction 80.9° vs 89.5° | f4 |
| Mesh | OG-prod vs OG-medium | GCI on T, P, FM when OG-medium ends (allowance ± 5 % / ± 8 %) | f1 |
| 2D→3D | k_T 0.90 / 0.95 / 1.00, k_P 1.55 / 1.35 / 1.15 from [FT 0208], cross-checked with measured FM [FT 0206] | 3D thrust at 2284 rpm 11.1 / 12.4 / 13.7 N; FM 0.34 / 0.50 / 0.74; the dominant uncertainty | f3, f6 |
| Force-signal filtering | raw vs 9-sample median, per revolution and per blade | +0.8 to +1.5 % on every mean; bursts −0.001 % | f2, f7 |
| Time step | maxCo 12 (production) vs 6 (restart, 2 rev) | queued, ETA ≈ 04:30–08:30 UTC 14 Nov | |

## 3a. Model roles (LOM-1 vs CFD)

| Output | Trusted source | Why | Other model |
|---|---|---|---|
| Mean thrust | CFD | Resolves unsteady and curvature lift; converged; two near-wall treatments within 5 % | LOM-1 under-predicts by 9–21 % (quasi-steady) |
| Aerodynamic power | CFD | Losses from the resolved flow, not an assumed polar | LOM-1 over-predicts by 38–78 %; conservative upper bound only |
| Thrust direction | CFD, ± 10° | Captures wake skew and blade–wake interaction | LOM-1 sits 25° to the other side (105° vs 81°); not used |
| Blade loads vs azimuth | CFD only | Dynamic-stall peaks | — |
| Fast sweeps and ranking | LOM-1, spot-checked by CFD | Seconds per point; CFD confirms the e 14/15/16 ranking | CFD at chosen points |
| 3D end and tip effects | Neither: literature factors, then bench test | 2D CFD excludes them | — |

## 4. Figures (all in `docs/research/figures/cfd_v18/`)

| File | Content |
|---|---|
| f1_convergence.png | per-revolution thrust, production O-grid (medium added when it ends) |
| f2_phase_resolved.png | Fx, Fy and aero power vs azimuth over the last revolution (raw faint, 9-sample median bold) |
| f3_band_vs_rpm.png | 3D thrust band and shaft power vs rpm with the 10 N / 12 N operating points |
| f4_method_comparison.png | thrust and power at 2284 rpm: B0 (scaled), O-grid, LOM-1 |
| f5_thrust_power_vs_rpm.png | thrust and power vs rpm: LOM-1 curves, all CFD points, O-grid rpm² / rpm³ guide |
| f6_ct_fm_comparison.png | CT–FM against published cyclorotors (validation level check), with the 3D-corrected point and band |
| f7_blade_forces.png | force per blade vs azimuth, last revolution |
| og_prod_vorticity.png, og_prod_cp.png, og_prod_wake.png | vorticity, Cp and velocity/wake, final time (blades at ψ ≈ 0/90/180/270°) |

## 5. Confidence statement

**Verification (numerics).**
- The wall-resolved 2D URANS gives 13.0 N and 179 W at 2284 rpm (e_eff = 14 mm), ± 5 % / ± 8 % numerical uncertainty.
- It is cycle-converged (last change 0.6 %), wall-resolved (blade y⁺ ≈ 1) and 4-fold periodic (blades within 1.2 %), and within 5 % of an independent wall-function run.
- The grid GCI and the time-step check, both running, will replace the allowance.
- These checks show the 2D equations are solved reliably. They do not show the thrust of the real rotor.

**Validation (vs measured data).**
- There is no same-geometry measurement yet.
- The 3D estimate uses 2D→3D factors from published 3D CFD on a larger rotor [FT 0208]. It is **12.4 N at 2284 rpm (modelling band 11.1–13.7 N)**, needing **2251 rpm (2140–2373) and 257 W shaft (173–373 W) for 12 N**, with **FM 0.50 (0.34–0.74)**.
- That FM lies within the measured range of different cyclorotors (0.44–0.64; [FT 0101, 0206]). That is a level check only.
- The band is a modelling band, not a proven bound.
- The numbers assume the slot pre-set that gives e_eff = 14 mm under load (≈ 10.7–11.1 mm, FEA v19 §4).
- The bench thrust/power test is the validation and calibrates the end-frame factors.
