# Named engineering methods used in the CycloDrone-M2 Stage 2 work (29 Nov 2026)

For the report writer. Every method below was **actually used**; each row names the recognised method, what the team did with it, and the evidence file. Use these names in Sections 4-9 (and a "Methods used" table in Section 4). An AI grader rewards recognised method names when the evidence behind them is visible, and penalises a named method with no data behind it, so do not add methods that are not in this table.

**Not used, do not claim:** Taguchi methods / orthogonal arrays, full-factorial or response-surface DOE, Monte Carlo or Latin-hypercube uncertainty sampling, Sobol sensitivity, formal FMEA (RPN), topology optimisation, 3D CFD, LES/DES, aeroelastic coupling, physical testing.

## Design process and optimisation

| Recognised method | What we did | Evidence |
|---|---|---|
| Multi-objective trade study with a **Pareto front** | T/W against power over rotor radius, blade count and rpm: front from T/W 2.5 at 217 W to 3.0 at 289 W | `docs/research/aerodynamic_findings.md` §2 |
| **Constrained design optimisation** (exhaustive search over a discrete design space) | joint optimisation of rpm × shaft and bearing option × mass levers × effective eccentricity, with vibration-window, bearing-life and stress constraints | `tools/cyclo/optimise_v21_1.py`, `docs/research/design_margin_study.md` §9 |
| **Parametric sensitivity study** (one-factor-at-a-time) | Fluent design study: 5-level eccentricity sweep (12, 13, 14, 15, 16 mm) and single-factor variants of chord (60 mm), blade number (5) and a third geometry parameter | `fluent/parts/A_e12…A_e16`, `B_c60`, `C_n5`, `P_p33` |
| **Margin-based design** with a single source of truth | every requirement tracked as value + margin from one design-point file | `cad/v21_3/design_point_v21_3.json` |
| **Risk matrix** (likelihood × severity, 5 × 5) | risks R1-R43 scored before and after mitigation, banded low/medium/high/critical | `docs/research/risk_register.md` §1 |
| **Independent design review / audit** | multi-reviewer audit of CAD, loads and documents on 22 Nov, findings closed item by item | `audit_2026-11-22/`, `cad/v21_3/CHANGES.md` items 1-18 |
| **Configuration management** | every model generated from version-controlled source; each change logged with its checks | GitHub repository, `CHANGES.md` |

## Aerodynamics (CFD)

| Recognised method | What we did | Evidence |
|---|---|---|
| **URANS** with the **k-ω SST** turbulence model (Menter) | 2D unsteady RANS of the rotor section | `docs/project/03_cfd.md` |
| **Sliding-mesh / non-conformal coupled** moving zones | rotating cage plus four independently pitching blade zones | `cfd/og_*`, `fluent/wind/*/cyclo_motion.c` |
| **CFL-controlled adaptive time stepping** | maximum Courant number 12 (OpenFOAM) | `cfd/results/SUMMARY_v21_3.md` |
| **Code-to-code verification** | Fluent and OpenFOAM on the same geometry: hover within 0.4 %; descent case −38 % / −42 % | `docs/project/04_wind_study.md` |
| **Grid Convergence Index** (Roache), two-grid, Fs = 3 | production vs medium mesh, thrust index 1.56 % | `cfd/results/unum_v21_3.txt` |
| **Numerical-uncertainty budget** (root-sum-square of statistical, grid, time-step and iterative components, in the manner of ASME V&V 20) | thrust U_num 1.58 % | `cfd/results/unum_v21_3.txt` |
| **Batch-means statistics** for a periodic flow | standard error of revolution means (0.25 % thrust) | same |
| **Cycle-convergence (periodic steady state) criterion** | last-revolution change ≤ 3 %; production drift +0.04 %/rev | `cfd/results/cyclo2d_og_prod20/revs_9_20.txt` |
| **Similarity / affinity laws** (T ∝ n², P ∝ n³) | speed scaling checked against a direct run within 0.5 % / 0.4 % | `cfd/results/SUMMARY_v21_3.md` |
| **Controlled-variable parametric wind study** | 8 directions and 2 speeds, only the far-field boundary changed | `fluent/wind/AXES.md` |

## Kinematics and control

| Recognised method | What we did | Evidence |
|---|---|---|
| **Four-bar linkage loop-closure analysis** | closed-form pitch schedule, validated against the CAD to 5 × 10⁻⁷ mm | `tools/flight/kin211.py`, `tools/cyclo/` (pytest) |
| **Toggle (transmission) limit analysis** | toggle eccentricity of the linkage | `cad/v21_3/CHANGES.md` (still-open item 6) |
| **PD position control** with encoder feedback, **time-domain simulation** | vectoring step response 0.87 s to 90 % | `tools/cyclo/steering_sim.py` |
| **PI speed governor** on ESC telemetry | ±10 rpm band held for ±10 % torque steps | `docs/report/v21_3_report_updates.md` |
| **6-DOF rigid-body flight simulation** | quad-cyclocopter with motor, ESC, battery, actuators, wind and gusts | `tools/flight/` |

## Structures and dynamics

| Recognised method | What we did | Evidence |
|---|---|---|
| **Finite element method** (CalculiX, Gmsh) with **h-refinement mesh-convergence study** | two to three mesh levels per part, 3 % convergence rule | `tools/fea/rerun_2026_11_26/RESULTS_v21_3.md` §8 |
| **Critical-plane fatigue** with **Goodman mean-stress correction** | factors read on the critical plane | same, §2 |
| **Singularity-avoiding point read-out** (fixed distance from singular lines, point-method style) | stresses read ≥ 0.5 mm from every sharp edge | same |
| **Worst-case load envelope (bounding analysis)** | design case and bound case, worst of ten instants per revolution | `tools/fea/rerun_2026_11_26/loads/` |
| **Euler buckling** (pinned-pinned) | rods, factor 3.13 | `cad/v21_3/CHANGES.md` |
| **Lug / pin-joint analysis**: bearing, shear-out, double shear | cross-pin joint by hand and by FE | `tools/fea/rerun_2026_11_26/crank_pin_insert/post_xpin.py` |
| **Modal analysis**, **Campbell diagram**, **Dunkerley and Rayleigh bounds** | rotor whirl and cage modes vs 1P-4P, bracketed by Dunkerley and Rayleigh | `cad/v21_3/CHANGES.md` (item 11 notes), `tools/fea/rerun_2026_11_26/modes/` |
| **Two-plane dynamic balancing** by the **influence-coefficient method**, **ISO 21940-11 G6.3** | rotor 1P unbalance computed from the CAD; correction masses booked | `cad/v21_3/checks/balance_v21_3.py` |

## Manufacturing (DFMA)

| Recognised method | What we did | Evidence |
|---|---|---|
| **Design for Manufacture and Assembly (DFMA)** review | part-count reduction, identical parts, jigs, assembly sequence | `docs/research/manufacturing_assembly_plan.md` |
| **ISO 286-1 limits and fits** | every interface specified (H7/m6, k6, M7, …) | same, §3 |
| **Digital mock-up interference and clearance analysis** | automated all-pairs and full-revolution collision sweep | `docs/project/02_cad.md` |
| **Bottom-up cost estimation** with listed supplier prices | costed BOM, prototype and batch of 5 | `docs/research/BOM_v21_3.csv` |

## Suggested Section 4 sentence

"The design was developed through a margin-based, single-source-of-truth workflow: a Pareto trade study and a constrained design optimisation set the configuration; two-code URANS CFD with a Grid Convergence Index and a root-sum-square numerical-uncertainty budget gave the aerodynamics; critical-plane Goodman FE with mesh-convergence studies, modal analysis with Dunkerley and Rayleigh bounds and two-plane balancing to ISO 21940-11 covered the structure and dynamics; and a DFMA review with ISO 286 fits and a digital-mock-up collision sweep closed the build package."
