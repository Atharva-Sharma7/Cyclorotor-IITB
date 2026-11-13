# CFD METHODOLOGY (Stage 2 CAE plan), cyclorotor hover — OPEN-SOURCE TOOLCHAIN

Version 0.4, 2026-11-12. Companion file: `CFD_validation_plan.md`.

> **Revision 0.4 (2026-11-12): wall-resolved production mesh working.** `make_cyclo2d.py --ogrid --ramp_revs 2` (mesher `tools/cfd/mesh_ogrid.py`, WSL prep `tools/cfd/prep_case.sh`).
> - **Mesh:** per blade, a structured O-grid (upper / blunt-TE / lower transfinite strips) between the airfoil and a 2.5 mm normal-offset curve. First cell 1e-5 m (y+ ≈ 1 at about 24 m/s), 26 layers, growth 1.15, 149 points per surface with Bump clustering. Triangles out to the NCC disc. 253 k cells; max non-orthogonality 60°, skewness 1.85, Mesh OK.
> - **Gmsh lessons:**
>   - (a) Use `gmsh.model.geo.mesh.setTransfinite*`; `gmsh.model.mesh.*` constraints are silently reset by later `geo.synchronize()`.
>   - (b) Keep `Geometry.AutoCoherence` on. Turning it off breaks node sharing on the extruded side faces, so every boundary face lands in `defaultFaces`. Keep the duplicated NCC circles apart by starting their arcs 45° apart instead.
>   - (c) `Mesh.SaveWithoutOrphans` removes unused arc-centre points.
> - **Impulsive start diverges on wall-resolved meshes:** a pitched blade suddenly moving partly normal to its surface through 10 µm cells gives a Courant number of 443 at the first step. Fix: **smooth spin-up** ω(t) = Ω(1 − cos(πt/Tr))/2 over 2 rev. All zones are driven by explicit `sixDoFMotion` angle tables; blade pitch is computed from the ramped rotor angle, so the four-bar relation stays exact. Inside `multiMotion` the rotor child must not be named `rotation` (clash with the `sixDoFMotion` keyword).
> - **Cost:** 1.3 s/step on 8 cores at 0.5°/step, so 12 rev (2 ramp + 10 at speed) ≈ 3.2 h.

> **Revision 0.3 (2026-11-07): installed solver is OpenFOAM Foundation v14 (openfoam.org), not ESI v2606.** v14 has no overset (`overPimpleDyMFoam` absent). The working route, verified by smoke tests, is:
> - **NCC sliding interfaces** (`createNonConformalCouples`) between a stationary far field, a rotating rotor disc and four blade discs.
> - **`multiSolidBody` mover**: the rotor zone uses `rotatingMotion`. Each blade zone uses `multiMotion` = `rotatingMotion` + `sixDoFMotion`, where the rotation is a `repeat`-ed `table` of the **exact four-bar pitch history** about the initial pivot, so asymmetry and phase are kept. Per-zone entries need a `solidBodyMotionFunction {type ...}` sub-dictionary.
> - **Solver** `foamRun` (`solver incompressibleFluid`), k-ω SST.
> - **Generator**: `tools/cfd/make_cyclo2d.py` (Gmsh → `gmshToFoam`). Driven through the project OpenFOAM MCP server (`openfoam_mcp/server.py`).
>
> Smoke-test results:
> 1. The impeller NCC tutorial runs (1.1e-5 s per cell-step serial).
> 2. The full cyclorotor case runs with exact pitch tables; NCC coverage stays at 1.000 throughout.
> 3. Lesson: the Gmsh boundary-layer fans at the airfoil trailing edge (sharp **and** blunt TE) made cells with up to 83° non-orthogonality, and the run diverged from step 1. This was isolated by switching pitch off (still diverged) and by locating the max-|U| cells at the TE. Without BL prisms (max non-ortho 34°) the run is stable. **Next: a structured airfoil O/C-grid (or rounded TE) for wall-resolved y+ ≈ 1 production meshes.**
> 4. Other v14 specifics: plain dimension vectors in 0/ files; `correctMeshPhi no`; wall-function patches must be type `wall`; OCC bounding boxes are padded (use tolerance ≥ 1e-5 m when classifying faces).

> **Revision 0.2 (2026-11-07), team decision: use open-source tools only.** The primary solver changes from ANSYS Fluent Student to **OpenFOAM (ESI/OpenCFD v2606)**. Sections 2–4 and 7–9 (staging, mesh resolution, BCs, time step, convergence, outputs, 2D→3D correction, quality gates) are solver-agnostic and **still apply**. Fluent-specific items are marked *[superseded v0.2]* but kept below for the record. Section 0A replaces Section 0 and Section 1.

## 0A. Decision summary (v0.2, open source)

| Item | Decision | Evidence / status |
|---|---|---|
| CFD solver | **OpenFOAM v2606 (openfoam.com)**, incompressible transient `overPimpleDyMFoam` (overset, PIMPLE) | Precedent: 2D cyclorotor URANS with arbitrary pitching on `overPimpleDyMFoam` (Kasper 2022, Univ. Stuttgart MA thesis, best 4-blade FM 0.758 [D: search-result metadata only, repository blocks automated access — read manually; catalogued as PAPER_0321]). v2606 API online, `multiMotion` class reference confirmed [WEB, api.openfoam.com/2606] |
| Why ESI (.com), not Foundation (.org) | ESI ships overset (`overPimpleDyMFoam`, `overset` patch type, `cellVolumeWeight`/`inverseDistance` interpolation) and `solidBody` motion functions including `multiMotion`, `oscillatingRotatingMotion`, `tabulated6DoFMotion` | [WEB] API docs; confirm with the tutorials `incompressible/overPimpleDyMFoam/*` on install |
| Platform | **WSL2 + Ubuntu 24.04**, ESI apt repository (`dl.openfoam.com/add-debian-repo.sh`, then `apt install openfoam2606-default`). Fallback: the official OpenFOAM Docker image | WSL is present but has no distribution: **the team must run `wsl --install -d Ubuntu-24.04` (admin, may need a reboot)** |
| Pitch motion | Each blade is a separate overset component mesh (O-grid). Motion = rotation Ω about the rotor axis + pitch θ(ψ) about the moving pivot. **Route 1:** `solidBody` with a periodic table of the exact four-bar output (`tabulated6DoFMotion`, CofG = pivot). **Route 2:** small custom `solidBodyMotionFunction` (C++, ~150 lines) evaluating the four-bar closure EQ-KIN-004 directly, which is the same approach Kasper used for B-spline motions. **Route 3:** sinusoid-only screening with `multiMotion` (`rotatingMotion` + `oscillatingRotatingMotion`) | Day-1 smoke test: blade angle must return to start within 0.01° after 10 rev (closure requirement, [FT 0310]). Whether the table wraps periodically and the `multiMotion` composition order must be verified on install [HYP] |
| Meshing | Blade O-grids: **Gmsh** (scripted from Python, structured transfinite boundary layer) or `blockMesh`. Background: `blockMesh` + refinement (`refineMesh` / `snappyHexMesh` boxes). 2D = one cell thick, `empty` front/back | Kasper merged structured blade grids with an unstructured Cartesian background [D] |
| Cell count | **No licence cap.** Medium 2D ≈ 250–400 k (overset needs fringe overlap), fine ≈ 800 k (= Irwin's overset mesh [FT 0308]) | Memory ≈ 1 GB per 1 M cells (rule of thumb [HYP]), so 2D is trivial on 15.7 GB |
| Turbulence | `kOmegaSST` baseline; `kOmegaSSTLM` (γ–Re_θ transition) and `SpalartAllmaras` as sensitivity cases | as v0.1 |
| 3D | Optional stretch, **only for the final design**: one coarse 3D half-span (symmetry) run of ~3–5 M cells to measure the end-plate / finite-span factor directly instead of only borrowing it from [CFD 0208]. Go/no-go after the 2D production runs finish | 16 GB RAM is borderline. Estimated at ~1–2 days per 10 revolutions on 10 cores [HYP] |
| Parallel | `decomposePar` (scotch), `mpirun -np 8–10` | |
| Post-processing | **ParaView** (bundled with the ESI packages or installed on Windows), OpenFOAM `forces`/`forceCoeffs` function objects per blade patch, Python (numpy/pandas/matplotlib) for cycle averaging, FM and GCI | Scripts go in `tools/cfd/` |
| Optimisation driver | Python DOE/response surface first. **Dakota** (open source; Kasper used it with an evolutionary algorithm [D]) only if time allows | |
| Low-order / airfoil | `tools/cyclo` LOM-1 (calibrated, see `aerodynamic_findings.md`). **XFOIL** for low-Re polars (Re 5e4–1.5e5), with caution: XFOIL is steady and transition-model dependent | |
| FEA (structures, for the mechanical team) | **CalculiX** through **FreeCAD FEM** (already installed: FreeCAD 1.1). Gmsh/Netgen meshers. No node cap (Ansys Student Mechanical's ~128 k cap no longer applies) | |
| CAD | FreeCAD 1.1 (existing v14 parametric framework) | |

### 0A.1 Day-1 to day-3 smoke tests (replace Stage 0)
1. Install WSL2 Ubuntu 24.04 and OpenFOAM v2606. Run the tutorial `incompressible/overPimpleDyMFoam/simpleRotor` (or the closest overset rotating tutorial) to confirm overset works and to measure seconds per cell per iteration on this CPU. That figure recalibrates the Section 8 cost model, which assumed Fluent.
2. Single blade O-grid in a Cartesian background, NACA 0015, sinusoidal pitch about the pivot plus rotation: check overset hole-cutting and the interpolation quality (no orphan cells; `oversetMesh` diagnostics), and force continuity across the fringe.
3. Implement Route 1 or Route 2 four-bar motion. Log θ(t). Closure < 0.01° after 10 rev; max |θ − θ_target| < 0.05°.
4. Four blades, coarse mesh, 5 revolutions: verify that the cycle-mean force direction rotates exactly with the eccentric phase (a kinematic identity in 2D; it is the evidence for the vectoring criterion).
- Exit criterion: one working four-blade overset case by **2026-11-10**. If overset fails, the fallback is **nested AMI** (`cyclicAMI` interfaces: a rotating ring zone containing four blade discs that rotate relative to it with `solidBody` + `multiMotion`). This is the topological equivalent of the Fluent nested sliding mesh in Section 2.

### 0A.2 Effect on schedule and budget
- No cell cap means the grid study can use 3 levels with r = √2 up to about 800 k cells, and the Irwin validation case (V1) can be run on its original overset resolution.
- OpenFOAM time per cell per step on this machine is unknown until smoke test 1. Keep the v0.1 core-hour budget (about 1,040 core-h + 40 %) as the planning figure and replan on 2026-11-10.
- Learning-curve risk is higher than Fluent's GUI. Mitigation: everything is scripted (case templates generated from Python in `tools/cfd/`), and one person owns the CFD pipeline.

---

*(v0.1 content follows; Fluent-specific parts superseded by 0A)*

Version 0.1, 2026-11-07. Author role: CFD research engineer.
Tags as in `CYCLOROTOR_RESEARCH_MASTER.md`: [FT] full-text paper read · [ABS] abstract only · [FIG~] approximate figure read · [CALC] our calculation · [CFD] numerical result in a paper · [EXP] measured · [HYP] hypothesis / needs a check on our machine · [WEB] web page or forum, not a primary document.
Paper IDs refer to `papers/PAPER_####.md`. Nothing here has been run yet. Every cost number is an estimate calibrated on published numbers (Section 8).

---

## 0. Decision summary *[superseded v0.2 by 0A]*

| Item | Decision |
|---|---|
| Primary solver | **ANSYS Fluent Student 2026 R1 (v261), 2D URANS**, nested sliding meshes (stationary far field, rotating rotor disc, one pitching disc per blade). Precedent: three-level sliding mesh in Fluent [FT 0206]; overset + UDF in Fluent [FT 0308/0309]. |
| Secondary | OpenFOAM in WSL only as a stretch (3D coarse run or independent 2D check). Go/no-go on 2026-11-16. See Section 11. |
| 3D | **Not run in the baseline plan.** Student limit and RAM make a wall-resolved 3D rotor impossible (4 to 18 M cells in the literature). Replaced by a literature-calibrated 2D-to-3D correction with a stated uncertainty band (Section 4). |
| Turbulence | k-omega SST baseline. Transition SST (gamma-Re_theta) and Spalart-Allmaras as sensitivity runs on one case. |
| Mesh size | Medium mesh about 200 to 250 k cells, fine mesh at most about 450 k (under the 512 k cap). |
| Time step | 1 deg/step for screening, 0.5 deg/step production, 0.25 and 0.18 deg/step only in the time-step study and for the final design. |
| Compute budget | About 1,040 core-hours (about 150 h wall on 10 cores, about 6 days of continuous running) plus 40 % contingency. Fits the 20 days of compute window (08 Nov to 28 Nov). |
| Benchmark | Primary: Irwin et al. hover cyclorotor (R = 150 mm, c = 80 mm, 4 blades, NACA 0015, +/-45 deg, Re about 3e4) [FT 0308/0309]. Secondary: Benedict (UMD) 4-blade rotor [FT 0101]. Tertiary: Li et al. FM data for the 2D-to-3D factor [FT 0206]. Details in `CFD_validation_plan.md`. |
| What CFD is used for | Ranking candidates, phase and amplitude response of the thrust vector, force and pitch-moment histories for the structures and mechanism teams. It is **not** used to claim an absolute 3D thrust without the correction band. |

---

## 1. What the solver licence allows *[superseded v0.2: Fluent Student only]*

| Question | Finding | Status |
|---|---|---|
| Cell/node limit for Fluent in Ansys Student | 512,000 cells. Forum posts by Ansys staff and users state 512 K for the free Student licence, and say the check is on cells (one poster says cells plus nodes). Sources: https://forum.ansys.com/forums/topic/unable-to-work-with-more-than-512000-cells/ , https://innovationspace.ansys.com/forum/forums/topic/limitations-to-student-license/ , https://forum.ansys.com/forums/topic/2020-r2-student-version-element-limits/ | [WEB]. I could not load the official Ansys student FAQ (the page redirected and then returned 404). **Verify on the machine on day 1** by loading a 600 k mesh. |
| Core limit | One Ansys staff reply (2018) says Student is limited to 16 cores [WEB, old]. Our CPU has 10 cores / 16 threads, so this is not binding, but test `-t10`. | [WEB] |
| Structural limit (for the structures team) | 128 K nodes/elements for Mechanical in 2020 R2 forum posts (older posts 32 K). | [WEB] |
| UDF compile, DEFINE_CG_MOTION / DEFINE_ZONE_MOTION in Student | **Not documented in anything I could retrieve.** Web search found no statement that Student blocks UDFs, and no statement that it allows them. DEFINE_CG_MOTION can only run as a *compiled* UDF (Fluent UDF manual, mirrored at https://www.afs.enea.it/project/neptunius/docs/fluent/html/udf/node82.htm [WEB]). Compiling on Windows needs a C compiler (Visual Studio Build Tools) [HYP]. | [HYP] **Day-1 smoke test, Section 2 Stage 0.** |
| Sliding mesh, dynamic mesh, overset in Student | Not stated anywhere I found. The Student build is the normal Fluent with a size cap, so these are expected to work [HYP]. Overset cell counting (do hole/fringe cells count?) is unknown, so overset is the riskier choice for the 512 k cap. | [HYP] |
| No-UDF fallback | Fluent (recent releases) accepts expressions and transient profiles for cell-zone rotational velocity, so omega_pitch(t) could be entered as a Fourier sum of sines or a table, with no compiler. | [HYP] verify in 2026 R1 GUI. |

Consequence: the plan has two pitch-implementation routes (UDF, expression/profile) and a third (OpenFOAM) so that one failed test does not stop the project.

---

## 2. Staged method

Conventions used in every stage:
- Rotor axis out of the plane (z). Fixed frame x (horizontal), y (vertical, up). Azimuth psi measured from the top (+y) of the blade-circle, in the sense of rotation. [HYP: confirm sign with the kinematics code `tools/cyclo/`.]
- Forces are per unit span in 2D (N/m). Total = per-span force x span b. A = 2 R b (projected area) as in [FT 0101, 0206].
- CT = T / (rho A Omega^2 R^2); FM = (T/P) sqrt(T/(2 rho A)) [FT 0206, 0101].
- Air: rho = 1.2 kg/m^3, mu = 1.8e-5 Pa s (nu 1.5e-5 m^2/s) at 20 to 25 C. Incompressible (tip Mach about 0.1) [CALC].

### Stage 0 (days 0 to 1): licence and tool smoke tests (new, necessary)
1. Load a dummy 600 k-cell mesh: confirm the cap and the error text.
2. Run `-t10` and `-t8`; time one iteration on a 200 k 2D case to calibrate the cost model of Section 8.
3. Compile a trivial DEFINE_CG_MOTION and DEFINE_ZONE_MOTION UDF. If the compile fails, install Visual Studio Build Tools and retry; if still blocked, switch to the expression/profile route.
4. Build **one** blade disc inside a rotating disc inside a far field, rotate the blade disc relative to the rotor disc with a prescribed sinusoid, and confirm the interface fluxes are conservative and the blade angle returns to its start after each revolution (drift < 0.01 deg per revolution).
5. Check whether PyFluent / journal scripting works in Student, so all later cases are scripted [HYP].
Exit criterion: one working pitching-blade route by end of 09 Nov, or escalate to the OpenFOAM stretch.

### Stage 1 (days 0 to 2): analytical and low-order sizing (MATLAB or `tools/cyclo`)
- **Geometry/kinematics input:** four-bar pitch schedule from `tools/cyclo` (validated against Parsons, within 0.4 deg [master]). Also the pure sinusoid and the 45/25 deg asymmetric schedule as references.
- **Momentum theory (actuator disc):** P_ideal = T^1.5 / sqrt(2 rho A); FM = P_ideal / P. For T = 10 N: A = 0.0625 m^2 (R = 125 mm, span 250 mm) gives P_ideal = 81.6 W; A = 0.044 m^2 (R = 100 mm, span 220 mm) gives 97 W [CALC]. At FM 0.44 these become 185 W and 220 W [CALC]. The FM 0.44 comes from the UMD quad cyclocopter data point (1.91 N per rotor, 0.076 N/W, A = 0.0242 m^2) [CALC from FT 0101]; it assumes the quoted power loading is shaft power.
- **Required speed:** with CT about 0.3 [HYP, from CT 0.32 for the UMD quad point and CT about 0.35 for the Irwin baseline; both CALC], T = 10 N needs Omega R = 21 m/s at A = 0.0625 m^2 (R = 125 mm: about 1,610 rpm, Re_c = 1.05e5 for c = 75 mm) and Omega R = 25 m/s at A = 0.044 m^2 (R = 100 mm: about 2,400 rpm) [CALC].
- **Blade-element / single streamtube** model with linear-lift throughflow iteration (Cogan and Gagnon, as used in [FT 0309]: predicts mean throughflow within 7 % at 4 blades), virtual camber and virtual incidence from flow curvature [FT 0314, ABS 0317; FT 0101 gives 5.3 % camber, 6.1 deg incidence for c/R = 0.43], section data from Sheldahl and Klimas [FT 0315] (check Re range first: their tables start at Re 1e4 but quality at 5e4 is variable). Add dynamic-stall correction only after reading [ABS 0320].
- **Outputs used downstream:** (a) CFD operating points (rpm, expected thrust, Re, Courant estimate), (b) expected effective angle of attack range (decides whether SST or transition matters), (c) the first-guess ranking that the CFD will confirm or overturn.
- **Limits:** outside validated range for c/R = 0.6 (Migliore tested c/R <= 0.26) [FT 0314]; 5 to 7 % thrust error at 4 blades [FT 0309]. Not a substitute for CFD.

### Stage 2 (days 2 to 5): 2D URANS baseline
**Geometry (baseline candidate A2, to be updated from the design team):** 4 blades, NACA 0015, R = 100 to 125 mm, c = 0.6 R, pivot 25 % c, pitch schedule from the four-bar (about 45 / 25 deg asymmetric) and the sinusoidal +/-40 deg reference. Trailing edge: truncated to a 0.2 to 0.5 % chord blunt edge so the O-grid closes [HYP]; use the same TE for all candidates.

**Zones and interfaces (Fluent nested sliding):**
1. Far field: disc of radius R_d (stationary).
2. Rotor disc: radius R + 0.9 c, rotating at Omega about the shaft. It also contains the hub region (the flow passes through the cyclorotor, so the hub is open fluid, not a solid).
3. Four blade discs: radius 0.9 c about the pivot point, each rotating relative to the rotor disc with the pitch rate d(theta)/dt.
- Clearance check [CALC]: for R = 125 mm, c = 75 mm the pivot spacing is sqrt(2) R = 177 mm and the blade disc diameter is 135 mm, leaving 42 mm gap. For c/R = 0.8 the discs would nearly touch, so reduce the disc radius to 0.8 c or rotate the blade discs about the pivot with a tighter fit.
- Sliding interfaces: rotor/far-field (1) and rotor/blade (4). Keep cell sizes equal on both sides of each interface (mismatch causes spurious flux and noise).

**Pitch implementation, in order of preference:**
- **A. Nested sliding mesh with relative motion, pitch rate by UDF.** Blade disc motion defined relative to the rotor disc (Cell Zone Conditions, Mesh Motion, "relative to cell zone", [HYP, verify in 2026 R1 GUI]) with omega_pitch from DEFINE_ZONE_MOTION or from a transient profile. Precedent: three-level sliding mesh in Fluent [FT 0206 (fixed, revolving, pitching blocks, no remeshing)]; CFX analogue with a CEL script for 4 blade domains [FT 0310].
- **B. Overset (Irwin et al.)**: Fluent overset (outer, rotating, blade regions) with UDF pitching, about 800 k cells total in their case [FT 0308]. Likely **exceeds 512 k** (cap behaviour for overset cells unknown). Use only if A fails and the mesh can be cut below about 450 k.
- **C. OpenFOAM** (Section 11).

**Kinematic closure (critical).** The polynomial pitch fit of Stasko et al. drifted and failed; they switched to a sum-of-sines fit of the angle increment [FT 0310]. Implement the pitch rate from the *angle difference over the step*: omega_n = (theta(t_n + dt) - theta(t_n)) / dt, with theta a periodic function (Fourier series of the four-bar output, 8 to 12 harmonics, or the exact four-bar function). The discrete sum of omega_n dt then telescopes to theta(end) - theta(start) = 0 over a revolution. Acceptance: logged blade angle after 10 revolutions equals the initial angle within 0.01 deg; and max |theta_CFD - theta_target| < 0.05 deg.

**Mesh strategy and cell estimate [CALC, based on 0310, 0306, 0308 meshes]:**
| Region | Strategy | Cells (medium) |
|---|---|---|
| Per blade O-grid | 240 around the section (clustered at LE/TE), 30 to 35 prism layers, first layer about 12 micron, growth 1.12 to 1.15, y+ < 1 | about 9 k each |
| Per blade disc outside the O-grid | quad-dominant, size grows to the interface size | about 3 k each |
| Rotor disc | size c/40 to c/50 (1.5 to 2 mm) so wakes shed by upstream blades are resolved | about 35 to 50 k |
| Far field | refined jet/wake corridor (about 2 R wide, along the thrust direction and the opposite side), coarse beyond | about 60 to 100 k |
| **Total medium** | | **about 200 to 250 k** |
- First-layer height: y+ = 1 at u_tau about 0.05 U (U = 26 m/s at 2,000 rpm, R = 125 mm) gives y about 12 micron [CALC]. Check y+ from the solution at the high-loading azimuths; y+ must stay below 1 on the suction side during the LEV.
- Reference points: 200 k elements for a 4-blade fan, NACA 0012 [FT 0310]; 300 k and 600 k for the 6-blade IAT21 cyclogyro [FT 0306]; about 800 k overset for R = 150 mm [FT 0308].
- Fluent/Student cap: keep every production mesh at or below 480 k, medium about 220 k.

**Boundary conditions (hover).**
- Outer boundary: pressure outlet, 0 Pa gauge, on the whole circle (the rotor entrains from all sides and ejects a jet; a circle outlet allows both directions; Xisto et al. used the outer circle as pressure outlet for their cyclogyro validation [FT 0306]). Backflow turbulence: Tu 1 %, viscosity ratio 1 to 10, with a test at Tu 0.1 % and 5 % [FT 0306 used I = 5 %, length scale 0.02 c].
- No-slip walls, wall velocity = mesh velocity (moving wall relative to the cell zone: absolute 0).
- No freestream, quiescent initial condition, rotation ramp over the first 0.5 to 1 revolution (halves startup shock; the ramp must be identical in every comparison).
- **Domain size:** hover has no freestream rule of thumb (the VAWT rule of 15 D / 10 D [ABS 0301] does not apply). Justify by a domain study with three radii: **10 R, 20 R, 40 R** on the coarse mesh at 1 deg/step. Criterion: change in mean |F| and torque < 1 % between the two largest. For reference: >= 20 D radial in the 3D Fluent study [FT 0206]; 10 R lateral/top/bottom in the 3D IDDES [FT 0307]. Caveat: a 2D jet does not decay like a 3D jet, so 2D thrust may keep drifting with domain size; if the 20 R to 40 R change exceeds 1 %, fix R_d at 20 R for all runs and *document the residual as a bias common to all candidates* [HYP].

**Solver settings (Fluent, pressure-based, double precision).**
- Transient, 2nd-order implicit time, bounded 2nd-order implicit if oscillations appear; spatial: 2nd-order upwind for momentum, turbulence 2nd-order upwind; pressure PRESTO! or 2nd-order [HYP].
- P-V coupling: **Coupled** with 5 to 8 inner iterations per step (precedent: pressure-based coupled in [FT 0306]); **PISO** (precedent [FT 0206]) as a cheaper alternative with 3 to 4 inner iterations and neighbour correction. Pick by cost-vs-force-change in Stage 4.
- Turbulence: k-omega SST (baseline; [FT 0308, 0206] and the most common choice), with low-Re correction on; **transition SST (gamma-Re_theta)** and **SA** as sensitivity on the baseline case only (SA gave power within about 10 % on the cyclogyro validation, better than SST [FT 0306]; the VAWT-focused study [ABS 0303] does not recommend SA, so the choice is case-dependent). Pass a case where the choice changes the ranking of candidates to the report.
- Residuals: scaled residuals < 1e-5 for continuity/momentum at each step as a target, but the controlling criterion is force convergence within the step (forces change < 0.1 % between the last two inner iterations) [HYP].
- Gravity off.

**Time step.** Azimuthal increment. 1 deg/step screening, 0.5 deg/step production, 0.25 deg/step check, 0.18 deg/step (2,000 per rev) for the final design [FT 0308/0309]. Literature range: 0.1 to 0.5 deg for VAWTs with dynamic stall [ABS 0301]; 1 deg with Courant < 1 in a 3D IDDES [FT 0307]; 0.5 deg chosen and 0.25 deg unchanged for the cycloidal fan [FT 0310]. dt for 2,000 rpm at 0.5 deg: 41.7 microseconds [CALC].

**Convergence and periodicity.**
- Run until the cycle-averaged |F|, Fx, Fy and torque change by **< 1 % between consecutive revolutions for 3 consecutive revolutions**, and the per-azimuth phase-averaged force curves differ by < 2 % of the cycle mean (RMS). Averages use the last 3 to 5 revolutions.
- Literature: periodic after about 10 rev, last 10 averaged for a cyclogyro [FT 0306]; 120 blade-passes (30 rev for 4 blades) with the last 10 revolutions averaged [FT 0308/0309]; 20 to 30 revolutions for VAWTs [ABS 0301]; 15 revolutions in 3D [FT 0307]. Startup in hover is limited by the wake travelling to the boundary: at jet speed about 16 m/s [CALC] a 20 R = 2.5 m domain takes about 0.16 s, about 5 revolutions at 2,000 rpm [CALC].
- Plan: screening 12 revolutions from rest; production restarts from the interpolated 1 deg solution and needs about 6 to 7 more.
- Stop and re-run if the cycle-to-cycle difference is a *drift* instead of noise (domain too small, or interface leak).

**Required outputs (every run, written each step to a file).**
1. Per blade: Fx, Fy (pressure + viscous, fixed frame), moment about the pivot M_p (pitch moment, needed by the mechanism and structures teams to size the linkage and servo), moment about the shaft, instantaneous theta and azimuth.
2. Totals: Fx, Fy, |F|, direction phi_T = atan2(Fx, Fy) from vertical (per time step and cycle mean), shaft torque Q, and **power P = -sum_b [ F_b . v_pivot,b + M_p,b . omega_abs,b ]** with omega_abs = Omega + d(theta)/dt. This includes the power spent pitching the blades (the four-bar loads the shaft), which a naive Q Omega misses [CALC from the rigid-body power balance].
3. Cycle-mean thrust T = |mean(F)|, CT, FM, power loading T/P, and the 4-per-revolution force ripple amplitude (vibration input).
4. Fields at 8 azimuths (vorticity, pressure, velocity magnitude) and the mean through-flow velocity at the rotor mid-plane (used in V1 of the validation plan).
5. y+ distribution, Courant number (mean and max), mesh-quality log.

### Stage 3 (days 5 to 8): grid independence
- Three meshes with a systematic ratio: about 100 k, 200 k, 400 k cells (2D linear ratio r = sqrt(2) = 1.41 > 1.3, the minimum recommended in Celik et al.). Refine in *all* directions (surface, wall-normal, wake zone) with the same growth ratios; keep y+ < 1 on all three (first-layer height scaled only if y+ cannot be kept; prefer keeping it fixed and refining the rest).
- Run at 1 deg/step (isolates spatial error), same domain, restart each from a converged coarse field.
- Quantities: cycle-mean T, Q, P, FM, and phi_T; plus peak force magnitude per cycle (indicates LEV resolution).
- Analysis: GCI by the Celik/Roache procedure (formulas in `CFD_validation_plan.md` Section 5). Acceptance: GCI_fine < 3 % on T and P; apparent order p between 0.5 and 2.5, otherwise report as non-monotone.
- Same stage: **domain study** (10 R, 20 R, 40 R, coarse mesh) and **turbulence-model sensitivity** (SST, transition SST, SA on the medium mesh).
- Tooling gotcha: cap 512 k. A 400 k fine mesh with 4 blade O-grids leaves little margin; if the fine mesh exceeds the cap, use 80 k / 160 k / 320 k (r = 1.41).

### Stage 4 (days 8 to 10): time-step independence
- Medium mesh. 1, 0.5, 0.25 deg/step (360, 720, 1440 per rev; same set as [FT 0310], which also used 1440). Also the inner-iteration check (5 vs 10 per step).
- Same GCI treatment (temporal refinement ratio 2). Acceptance: mean T and P change < 1 % between 0.5 and 0.25 deg; phase-averaged curves differ < 2 %; otherwise use 0.25 deg for the final results.
- Check the LEV timing (phase of the thrust peak) is stable within 2 deg of azimuth.
- 0.18 deg/step at least once on the final design [FT 0308/0309].

### Stage 5: 3D, feasibility on this hardware
| Route | Cells | Fits Student 512 k? | RAM (15.7 GB) | Wall time (10 cores) | Verdict |
|---|---|---|---|---|---|
| Wall-resolved half-span 3D, structured (as [FT 0206]) | 4 to 7 M | **No** (10x over) | about 10 to 20 GB [HYP] | many weeks [CALC] | Not possible |
| IDDES 3D (as [FT 0307]) | 6.5 to 18 M | **No** | exceeds RAM | not feasible | Not possible |
| Coarse 3D, wall functions (y+ 30 to 100), one blade-span slab, symmetry plane | 0.4 to 0.5 M | Yes, barely | OK | 0.5 M x 20 us x 6 x 1.2 = 72 core-s/step; 360 steps x 12 rev = 311 core-h = 44 h wall | Not recommended: wall functions at Re 5e4 to 1.5e5 with laminar separation are not credible, resolution too low to capture tip vortices, and it burns 30 % of the budget. |
| OpenFOAM 3D coarse, 2 to 3 M, wall functions | 2 to 3 M | n/a | 3 to 6 GB [HYP] | about 30 to 40 s/step; 10 revs at 1 deg = 3,600 steps = 30 to 40 h | **Stretch only**, after Stage 7, go/no-go 16 Nov. |
| **2.5D (one-cell-thick slab, as [FT 0310])** | same as 2D | Yes | OK | same as 2D | No new physics; skip. |
**Decision:** skip 3D in the baseline plan. Justification: (i) literature 3D meshes are 10 to 35 times larger than the cap; (ii) 2D plus a calibrated correction is the standard use for ranking [FT 0306, 0308, 0309; CFD 0208]; (iii) the rest of the 15 days is better spent on validation and independence studies, which are what the scoring sheet can verify. The 3D effects are handled by Section 4 and carried as an uncertainty band; the team's own bench test (build-and-test plan) closes the loop.

### Stage 6 (days 8 to 14, overlaps 3 and 4): validation
See `CFD_validation_plan.md`. Summary: V0 kinematics/closure and static-airfoil sanity; V1 Irwin et al. hover cyclorotor (primary); V2 Benedict 4-blade rotor (trends, CT, PL, thrust phase); V3 Li et al. FM data for the 2D-to-3D factor.

### Stage 7 (days 12 to 19): candidate comparison
- 6 to 8 candidates from the architecture matrix (A1 to A6 in the master Section 11), same domain, mesh recipe, time step and turbulence model fixed by Stages 3 and 4; screening run (1 deg/step, 12 rev) plus a 0.5 deg/step restart for the top 3.
- Quantities to rank on: T (per unit span and with Section 4 correction), P, FM, T/P, force ripple, peak pitch moment, thrust direction phi_T.
- **Thrust-vectoring evidence (the part scoring values).** In 2D the flow around a circular-domain rotor is rotationally equivariant: advancing the pitch-schedule phase by phi_p rotates the whole solution (for a 4-blade rotor with 90 deg symmetry) so the force vector rotates by phi_p and its magnitude is unchanged [CALC argument]. Hence the CFD sweep is cheap: **run phi_p = 0 and phi_p = 45 deg (not a multiple of 90 deg, so the grid cannot hide a mismatch) and check** (a) |F| equal within 1 % (a numerical-symmetry check), (b) phi_T - phi_p = constant offset (the lag offset to be applied by the mechanism's control law, about 30 deg in the UMD twin cyclocopter [FT 0101]). The real vectoring characteristic is then **thrust magnitude and offset versus pitch amplitude** (variable eccentricity) and versus rpm: sweep amplitude = 20, 30, 40 deg (and the asymmetric 45/25). Results feed the control-law table the mechanism team needs.
- Vectoring and the four-bar: the pitch schedule is not a pure phase shift of a sinusoid when the eccentric rotates (asymmetry changes with phase). Use the real four-bar function for each eccentric angle, from `tools/cyclo`.

### Stage 8 (days 19 to 22): final optimisation
- Low-order model (Stage 1) sweeps R, b, c/R, amplitude, rpm against the mass model; small DOE (8 to 15 points) in 2D CFD around the optimum (outline of master Section 8; Kriging/surrogate precedent [FT 0308, ABS 0319]).
- Final design: fine mesh (about 400 k) at 0.25 deg/step, 20+ revolutions, phase-averaged results and fields, 0.18 deg/step check, Section 4 correction with band, GCI for the final case.
- Do **not** run surrogate optimisation with more than about 15 CFD evaluations: Irwin et al. needed about 60 h on 40 cores per configuration (2,400 core-h each) for their 800 k-cell, 0.18 deg case [FT 0309]. Our cheaper setting is a reduction, not a free lunch.

---

## 3. Pitch-moment and mechanism loads (extra deliverable)
The CFD gives M_p(psi) per blade about the pivot. This is the aerodynamic part of the load the pitch link and servo must carry. Pass `M_p(psi)` (peak and RMS) and the pitch power to the structures and kinematics team; add inertial loads separately (centrifugal about 20 times the aerodynamic force in the UMD blades [FT 0101]).

## 4. 2D-to-3D thrust correction strategy
No cyclorotor finite-span correction formula was found in the notes (no analytical Prandtl-type correction published for cyclorotors in the papers read). Use an **empirical correction with an uncertainty band**, calibrated on the best data available:

1. **Data in hand [CALC from FT 0208, D = 1.2 m, c/R = 0.5, 800 to 1200 rpm, 3D CFD without experimental validation].** 3D/2D ratios:
   | rpm | thrust 3D closed/2D | power 3D closed/2D | thrust 3D open/2D | power 3D open/2D |
   |---|---|---|---|---|
   | 800 | 150.8/158.0 = 0.954 | 35.6/32 = 1.11 | 165.1/158.0 = 1.045 | 51/32 = 1.59 |
   | 1000 | 234.4/247.2 = 0.948 | 63/61 = 1.03 | 249.1/247.2 = 1.008 | 94.5/61 = 1.55 |
   | 1200 | 345.5/349.6 = 0.988 | 121/101 = 1.20 | 374.1/349.6 = 1.070 | 169/101 = 1.67 |
   Closed ends: k_T = 0.95 to 0.99, k_P = 1.03 to 1.20. Open ends: k_T = 1.01 to 1.07, k_P = 1.55 to 1.67.
2. **Correction:** T_3D = k_T T_2D b, P_3D = k_P P_2D b, FM_3D = FM_2D k_T^1.5 / k_P. With closed ends the central estimate is k_T = 0.96, k_P = 1.12, so FM_3D = 0.84 FM_2D [CALC]. For open ends FM_3D = 0.4 to 0.5 FM_2D [CALC]. (Check: the 0208 text gives the 2D overprediction of efficiency as +18 % vs 3D closed at 800 rpm, which matches 1/0.84 = 1.19.)
3. **Scale caveat.** 0208 is a 1.2 m, multi-kW rotor, 3D CFD only (no experiment), wall functions, mesh not reported. Applying its ratios to a 0.25 m rotor at Re 1e5 is a [HYP]. Therefore carry a wider band: k_T = 0.85 to 1.00 and k_P = 1.0 to 1.4 for stationary or closed end plates; k_T = 0.8 to 1.0 and k_P = 1.5 to 2 for no plates [HYP, wider than the 0208 spread].
4. **Cross-check with the experimental FM data of Li et al.** [FT 0206, medium confidence]: no plates 0.54; rotating plates 0.64; stationary thick plates 0.72 at AR 3.0. Compute FM_2D for their geometry (c/R = 0.65, 40 deg, 4 blades, about Re 1e5) in our model (validation V3). The ratio FM_exp/FM_2D is the empirical 3D factor for our solver and kinematics; compare with the 0.84 estimate. If they disagree by more than 25 %, use the experimental ratio.
5. **Aspect ratio.** For the same chord, aspect ratios from very small to large gave similar performance [ABS 0311] but with end plates the FM falls at lower AR [FT 0206]. So the span-scaling T = T' b is acceptable for AR >= 2.5 and uncertain below 1.5.
6. **Experimental closure.** The prototype test (thrust stand, 1 DOF load cell) gives the final k_T, k_P. Put the planned test in the Stage 2 report as the build-and-test plan; the 15 % aerodynamics score values a stated uncertainty more than a bold absolute number.
7. **How to report:** "Predicted 3D thrust = [lower, central, upper] N" with T_3D lower = k_T,low T_2D b etc. The design margin (target 12 N at 400 g) has to cover the lower value [CALC].

## 5. How the CFD supports the scoring
Official scoring (from `challenge_requirements.md`): aerodynamic analysis or simulation quality 15 %; thrust and T/W feasibility 30 %; Stage 2 requires an aerodynamic analysis or simulation for thrust prediction. The rubric detail is not published, so the plan targets what an evaluator can verify:
- Method stated and justified (this document), each setting traceable to a paper ID.
- Evidence of independence: grid (GCI), time step, domain, turbulence model, iteration.
- Validation against published data, with error numbers.
- Thrust prediction with band, not a single number, plus the Section 4 correction.
- Thrust-vector demonstration: |F| and phi_T versus phase and amplitude, with force-vector polar plot and time history.
- Physical insight: vorticity/pressure at 8 azimuths, LEV timing, effect of asymmetric pitch.
- Honest limitations: 2D, no end-plate/tip effects, 512 k cap. A clearly stated limitation reads as quality; an unstated one reads as an error.
- Hand-offs to structures (pitch moment, peak loads) and mass budget (power for motor sizing).

## 6. Fluent Student vs OpenFOAM: recommendation *[superseded v0.2: team chose open source]*

| Criterion | Fluent Student (v261) | OpenFOAM (WSL Ubuntu, not installed) |
|---|---|---|
| Cell cap | 512 k [WEB]; 2D cases fit, 3D wall-resolved does not | None; RAM (15.7 GB) is the limit |
| Setup time | GUI/journal; team likely familiar; 0 days to install | 1 to 2 days: WSL distro, OpenFOAM, gmsh/snappy, learning curve [HYP] |
| Pitching blade in a rotating rotor | Nested sliding (precedent [FT 0206]) or overset (precedent [FT 0308/0309]) | Overset with `dynamicMultiMotionSolverFvMesh`-style multiple motion solvers per cellZone (see https://api.openfoam.com/2506/dynamicMultiMotionSolverFvMesh_8H_source.html [WEB]; development commit adding multi-motion-solver support to overset: https://develop.openfoam.com/Development/openfoam/-/merge_requests/428 [WEB]); nested AMI + solidBody per blade. I found **no cyclorotor tutorial**; a forum thread asks the same spin-plus-pitch question without an answer (https://www.cfd-online.com/Forums/openfoam-pre-processing/203939-coupled-two-motion-dynamic-mesh-print.html [WEB]). 3D OpenFOAM cyclogyro precedent: Gagnon, Quaranta, Schwaiger (OpenFOAM book chapter) [metadata only, PAPER_0313]. |
| Turbulence models | SST, transition SST, SA built in, well validated for rotating blades | kOmegaSST, kOmegaSSTLM (transition), SA available; less cyclorotor precedent |
| Documentation and published use | Many papers use Fluent for cyclorotors [FT 0206, 0308, 0309] | Fewer; one conference chapter |
| Cost per case | Calibrated by literature (Section 8) | Similar per cell or somewhat cheaper (no licence), parallel scaling better on many cores |
| Risks | UDF/compiler/overset behaviour in Student is unverified [HYP] | Setup risk in a 25-day project; first-time overset debugging could take the whole window |
| 3D | Not possible | Possible but coarse (2 to 3 M cells) |
**Decision:** Fluent Student 2D URANS is primary and carries the scored deliverables. OpenFOAM is a conditional stretch (3D coarse run for the 2D-to-3D factor, or an independent 2D check), started only if Stages 2 to 4 finish by 16 Nov and the Stage 0 smoke test did not already fail. If Stage 0 fails for **both** UDF and the expression route, move to OpenFOAM on 09 Nov and drop Stages 7 and 8 to 4 candidates.

## 7. Risks and mitigations
| Risk | Likelihood | Mitigation |
|---|---|---|
| 512 k cap hit by the fine mesh | medium | 80 k / 160 k / 320 k grid set; cell-count logging; avoid overset |
| UDF unavailable in Student | unknown | expression/profile route; OpenFOAM stretch |
| Pitch-drift or interface leak | medium | angle-increment formulation; angle log; mass-balance report on interfaces |
| 2D jet does not converge with domain | medium | fixed R_d = 20 R, same bias for all candidates, stated in report |
| Time per step 2x higher than estimate | medium | drop to 6 candidates; final design only at 0.25 deg; use 1 deg ranking |
| Laptop thermal throttling (i5-14450HX in a laptop) | high | cap at 8 solver processes; run overnight; monitor core temperature; two 5-core jobs in parallel may give better throughput [HYP] |
| Transition modelling disagrees with SST | medium | report as a sensitivity band; do not claim absolute accuracy |
| Kinematics mismatch between CFD and the real four-bar | medium | take theta(psi) from `tools/cyclo`, same function used by the structural model |

## 8. Compute plan: cost model and budget

### Cost model (calibrated)
Per step cost about N_cells x 20 micro-s x N_inner x 1.2 (moving-mesh overhead) core-seconds [HYP].
Calibration against [FT 0309]: 800 k cells, 2,000 steps/rev, 30 rev = 60,000 steps, 60 h on 40 cores = 2,400 core-h = 8.64e6 core-s gives 144 core-s/step, i.e. 180 micro-s per cell per step, about 18 micro-s per cell per iteration at 10 inner iterations. Matches the 20 micro-s assumption (their cluster cores may be faster than our laptop E-cores, so I assume effective speed-up of 7 on our 10-core CPU, not 10) [CALC].

### Per-run costs [CALC]
| Run type | Cells | Step | Inner | Core-s/step | Steps | Core-h | Wall at 7 effective cores |
|---|---|---|---|---|---|---|---|
| Screening | 150 k | 1 deg | 5 | 18 | 4,320 (12 rev) | 22 | 3.1 h |
| Production restart | 250 k | 0.5 deg | 6 | 36 | 5,040 (7 rev) | 50 | 7 h |
| Grid study coarse / medium / fine | 100 k / 200 k / 400 k | 1 deg | 5 | 12 / 24 / 48 | 2,880 (8 rev) | 10 / 19 / 38 | 1.4 / 2.7 / 5.4 h |
| Time step 0.5 / 0.25 deg | 200 k | 0.5 / 0.25 | 6 | 29 | 4,320 / 7,200 | 35 / 58 | 5 / 8.3 h |
| Final fine | 400 k | 0.18 deg | 6 | 58 | 12,000 (6 rev) | 192 | 27 h |

### Stage budget
| Stage | Content | Core-h | Wall at 7 cores | Calendar |
|---|---|---|---|---|
| 0 | smoke tests, calibration | 5 | 1 h | 08 to 09 Nov |
| 1 | analytical (MATLAB) | 0 | negligible | 07 to 09 Nov |
| 2 | baseline: 2 screening + 1 production | 94 | 13 h | 09 to 12 Nov |
| 3 | 3 grids (67) + 3 domains (30) + 2 turbulence variants (50) | 150 | 21 h | 12 to 15 Nov |
| 4 | time step 0.5 and 0.25 deg (1 deg reused) | 93 | 13 h | 15 to 17 Nov |
| 5 | 3D | 0 (skipped) | 0 | none |
| 6 | validation V0 to V3 (about 4 runs at 50) | 190 | 27 h | 15 to 20 Nov |
| 7 | 8 candidates x 22 + vectoring 2 x 22 + amplitude 3 x 22 | 286 | 41 h | 20 to 26 Nov |
| 8 | 2 final designs at fine settings (about 110 each) | 220 | 31 h | 26 to 28 Nov |
| **Total** | | **about 1,040** | **about 148 h (6.2 days continuous)** | |
| With 40 % contingency | | about 1,450 | about 207 h (8.6 days) | |

- Calendar: today 07 Nov; compute freeze 28 Nov midnight; report writing 29 Nov to 01 Dec; submission 02 Dec. At a realistic 60 % machine utilisation (laptop, overnight runs, restarts) the 1,450 core-h need about 14 days, inside the 20 available [CALC].
- RAM: 2D 200 to 450 k cells needs roughly 1 to 2 GB; two concurrent cases are fine [HYP].
- Fallback rule: if the Stage 0 calibration gives more than 2 x the 20 micro-s assumption, cut Stage 7 to 5 candidates and Stage 8 to one design; keep Stages 3 and 4 intact (they are the scored evidence).
- Not used: the RTX 3050 6 GB (Fluent's native GPU solver is not documented for Student, and 6 GB is small) [HYP].

## 9. Quality gates (what must be true before a number goes in the report)
1. Pitch angle log closes (drift < 0.01 deg/rev) and tracks the four-bar function within 0.05 deg.
2. y+ < 1 on blades at all times (max y+ reported).
3. Interface mass imbalance < 1e-6 of through-flow.
4. Cycle-to-cycle change of mean |F|, torque < 1 % for 3 revolutions.
5. GCI (grid) < 3 % and time-step change < 1 % for the final mesh and step.
6. Domain change < 1 % (or bias statement).
7. Validation V1 and V2 within the criteria of the validation plan.
8. Raw time histories, journals and mesh files archived with a hash (reproducibility).

## 10. Open items
- Exact four-bar linkage dimensions of the UMD optimum rotor (Fig 2.6, pp. 80 to 81 of [FT 0101]) not extracted: needed to run V2 with the real pitch schedule rather than a pure sinusoid.
- Pitch-axis location of the Irwin rotor is not stated in the text read (HTML summary) [FT 0308 per fetch]; must be read from the figures or the experiment section.
- Official Ansys Student limit page not retrieved; verify on the machine.
- [ABS 0312, 0313, 0316, 0319, 0320]: model comparison, OpenFOAM cyclogyro, optimal schedules, airfoil surrogate; full texts not read.

## 11. OpenFOAM stretch recipe *[v0.2: now the primary route, see 0A]*
1. `wsl --install -d Ubuntu`, then OpenFOAM (ESI v2312 or later) from the official apt repository [HYP].
2. Mesh with gmsh (2D extruded one cell) or `blockMesh` + `snappyHexMesh` with overset zones (cellZones for the far field, rotor, 4 blade regions).
3. Motion: overset with multiple motion solvers per zone (merge request 428 above) or nested AMI. A first test with one blade is mandatory (a day or two) before committing [HYP].
4. Solver: `overPimpleDyMFoam` (incompressible overset PIMPLE) with kOmegaSST, 3 outer correctors [HYP]; verify the solver name in the installed version.
Triggers: Stage 0 failure, or a 3D coarse run wanted after 16 Nov.

## 12. References (paper IDs and URLs)
- PAPER_0101 Benedict 2010 UMD thesis [FT]: https://hdl.handle.net/1903/11257
- PAPER_0206 Li et al., arXiv 2512.24258 [FT]: https://arxiv.org/abs/2512.24258
- PAPER_0208 Dekterev et al. 2018, J. Phys. Conf. Ser. 1105, 012029 [FT]: https://doi.org/10.1088/1742-6596/1105/1/012029
- PAPER_0301 Rezaeiha et al. 2018 [ABS]; PAPER_0302 [ABS]; PAPER_0303 [ABS]
- PAPER_0306 Xisto et al. 2015, IMECE2015-51581 [FT]
- PAPER_0307 Wang and Shi 2026, JAFM 19(8) [FT]
- PAPER_0308 Irwin, Toal, Krishna, arXiv 2603.08277 [FT; geometry re-checked on arXiv HTML 2026-11-07: R = 150 mm, c = 80 mm, span 200 mm, +/-45 deg, 24 rpm in water, Re about 3e4, k = 0.27]: https://arxiv.org/abs/2603.08277
- PAPER_0309 Irwin et al., arXiv 2608.20951 [FT]
- PAPER_0310 Stasko et al. 2022, J. Phys. Conf. Ser. 2367, 012005 [FT]
- PAPER_0311 [ABS]; PAPER_0313 [metadata]; PAPER_0314 Migliore and Wolfe [FT]; PAPER_0315 Sheldahl and Klimas [FT]; PAPER_0316, 0317, 0319, 0320 [ABS/metadata]
- Celik et al. 2008, J. Fluids Eng. 130(7):078001 and Roache 1994, J. Fluids Eng. 116(3):405 (see validation plan)
- Ansys limits [WEB]: https://forum.ansys.com/forums/topic/unable-to-work-with-more-than-512000-cells/ ; https://innovationspace.ansys.com/forum/forums/topic/limitations-to-student-license/ ; https://forum.ansys.com/forums/topic/2020-r2-student-version-element-limits/
- Fluent UDF CG motion macro [WEB]: https://www.afs.enea.it/project/neptunius/docs/fluent/html/udf/node82.htm
- OpenFOAM [WEB]: https://api.openfoam.com/2506/dynamicMultiMotionSolverFvMesh_8H_source.html ; https://develop.openfoam.com/Development/openfoam/-/merge_requests/428 ; https://develop.openfoam.com/Development/openfoam/-/merge_requests/423 ; https://www.cfd-online.com/Forums/openfoam-pre-processing/203939-coupled-two-motion-dynamic-mesh-print.html
