# CFD Results v18: wall-resolved 2D URANS of the CAD v18 rotor, and the 3D thrust/power band

Date: 2026-11-13; verification results added 2026-11-25. Status: **production result final; 1880 rpm O-grid point done (2026-11-21, §3.2a); medium-mesh, time-step and outer-iteration runs done (24–25 Nov 2026, results in §3.3a and §4).**
- **Not yet propagated.** The band in §1 and §5, `summary_v18.json`, `design_point.json` and the report still use the planned allowance of ± 5 % on thrust and ± 8 % on power. The measured values (§4) are 4.9 % on thrust and 24 % on power, and the grid-only thrust index may be as large as about 13.5 % (inferred, §4).
- **Power caveat.** The powers in §1–§3.2a, §3.5 and §5–§7 (for example 178.8 W) are orbital power only. `tools/cfd/post_forces.py` was corrected on 22 Nov 2026 to add the work of pitching the blades: production then gives 210.0 W (22 Nov audit, finding C01). The new results in §3.3a and §4 use the corrected power; the older numbers in this document are not yet regenerated.
Supersedes `CFD_results_v16.md` for thrust, power and FM at rated speed. The template tables for the report are in `CFD_template_tables.md`.
**Verification vs validation (applies to every statement below).** Each section and check carries one of two labels.
- **[Verification: numerics]** asks whether the equations of the 2D model are solved accurately. This covers cycle convergence, y⁺, signal noise, the grid GCI, the time-step check, the post-processing regression, and model-to-model cross-checks.
- **[Validation: vs measured data]** asks whether the model represents the real rotor. Today this rests only on a level comparison with measured cyclorotors of different geometry, plus the published factors behind the 2D→3D band. The same-geometry validation is the bench test, still to come.

A passed GCI or time-step check bounds the numerical error of the 2D solution. It is not evidence that the 3D correction or the real-world thrust is accurate.

Tags: [CFD] our simulation · [CALC] our calculation · [FT nnnn] paper read in full (`papers/PAPER_nnnn.md`) · [HYP] assumption.

## 1. Headline (rotor, hover, e_eff = 14 mm)

| Quantity | Central | Band (low – high) | Basis | Status |
|---|---|---|---|---|
| 2D-equivalent thrust at 2284 rpm (b = 250 mm) | **13.01 N** | ± 5.0 % numerical (allowance; measured 4.9 %, grid-only possibly up to ≈ 13.5 %, §4) | [CFD] O-grid, last 2 rev, time-weighted | verified (numerics); not validated |
| 2D aerodynamic power at 2284 rpm | **178.8 W** (orbital only; 210.0 W with blade pitching work, see Status) | ± 8.1 % numerical (allowance; measured 24 %, §4) | [CFD] | numerics checked (§4); not validated |
| **3D thrust at rated 2284 rpm** | **12.4 N** | 11.1 – 13.7 N | [CALC] 2D × k_T band (§5) | not validated; band from literature factors on other rotors |
| **rpm for 12 N** | **2251 rpm** | 2140 – 2373 rpm | [CALC] T ∝ rpm² | not validated |
| **shaft power at 12 N** (aero + 10 % tare) | **257 W** | 173 – 373 W | [CALC] P ∝ rpm³ | not validated; tare assumed |
| shaft torque at 12 N | 1.09 N·m | 0.77 – 1.50 N·m | [CALC] | not validated |
| **rpm for 10 N** | **2054 rpm** | 1954 – 2166 rpm | [CALC] | not validated |
| shaft power at 10 N | 195 W | 132 – 284 W | [CALC] | not validated |
| **FM (rotor, 3D, A = 2Rb)** | **0.50** | 0.34 – 0.74 | [CALC] | level-checked vs measured FM of other rotors (§3.6) |
| FM (shaft, incl. tare) | 0.45 | 0.31 – 0.66 | [CALC] | not validated |
| FM 2D (CFD as computed) | 0.72 | | [CFD] | verified (numerics) |
| Thrust direction | 80.9° from +x toward +y (9° from the 90° design axis) | | [CFD] | not validated; ± 10° |

The numerical uncertainty (verification) used in this table is the ± 5 % / ± 8 % allowance on the 2D rows. The verification runs of 24–25 Nov (§4) measured 4.9 % on thrust and 24 % on power; the 3D rows below are not yet recomputed with them. The width of the 3D band is set by the 2D→3D factors, which are not validated for this rotor.

Reading the band: the low edge pairs the lowest thrust factor with the highest power factor and the numerical uncertainty in the unfavourable direction, so the "low" column is the pessimistic design case (least thrust, most power), and the "high" column the optimistic one.

**Design consequence.** The rated speed of 2284 rpm meets 12 N at the central estimate with 3 % margin (12.4 N); 12 N needs 2251 rpm central, 2373 rpm at the pessimistic edge. The drivetrain should be sized for **257 W / 1.09 N·m** at the operating point and checked at the pessimistic edge, **373 W / 1.50 N·m** at 2373 rpm.

**Why the shaft power is higher than the v16 screening value (223 W).** The 2D CFD power is essentially unchanged: the wall-function B0 run scaled to 2284 rpm gives 182.7 W, the wall-resolved run 178.8 W. The difference is the 3D power factor: v16 used k_P = 1.10; v18 uses k_P = 1.35 central, because the v18 end frames are lightened spiders that sit between the "closed" and "open" ends of [FT 0208] (§5). With k_P = 1.10 the v18 CFD would give 219 W, matching v16.

**C-10 check (wall-resolved vs wall-function)** [Verification: numerics; model-to-model cross-check, not validation]. The wall-resolved thrust is **5 % higher** than the wall-function B0 result scaled to the same speed (13.01 N vs 8.40 × (2284/1880)² = 12.40 N), and the power is 2 % lower (178.8 W vs 182.7 W). The near-wall model does not reduce the predicted thrust; the earlier wall-function screening was slightly conservative.

**Eccentricity represented.** The CFD uses the exact four-bar pitch schedule at **effective eccentricity 14 mm** (pitch +45.7° / −27.1°), rigid. `FEA_report_v19_netload.md` §4 shows that e_eff grows with rotor load; to sit at e_eff = 14 mm at 2290 rpm the slot must be pre-set to **≈ 10.7–11.1 mm**. With the slot set at 14 mm the linkage folds at 1905 rpm (rigid) / 1590 rpm (sprung), so the CFD numbers above apply only with the pre-set.

## 2. Case and set-up (as run)

| Item | Value |
|---|---|
| Case | `cyclo2d_prod` (WSL `~/OpenFOAM/atharva-14/run/cyclo2d_prod`); local copy `cfd/og_prod/`; results `cfd/results/cyclo2d_og_prod/` |
| Generator | `tools/cfd/make_cyclo2d.py --ogrid --rpm 2284 --revs 12 --dtheta 0.5 --maxco 12 --ramp_revs 2 --y1 2e-5 --nbl_layers 22 --nsurf 150 --nte 4` |
| Mesh | 248,194 cells; O-grid 22 layers, first cell 2×10⁻⁵ m, 150 points per side, 4 points across the blunt TE; far field 20 R. `log.checkMesh`: OK |
| Solver | OpenFOAM Foundation v14, `foamRun` incompressibleFluid, PIMPLE 3 × 2 (+1 non-orthogonal), backward, k-ω SST, low-Re wall treatment |
| Time step | adaptive, max Co ≤ 12 (last step: max Co 11.57). Last 2 revolutions: 0.05–0.28° per step, median 0.16° (4448 steps) |
| Length | 12 rotor periods of simulated time (spin-up ramp over the first 2) = 11 complete rotor turns (the ramp leaves exactly one turn of phase lag; azimuths mod 360° are exact) |
| Run | 8 MPI ranks, 10.9 h wall clock, ended `End` / exit 0 at 2026-11-13 00:33 UTC; no FOAM warnings (`log.mpirun.tail`) |
| Averaging | last 2 revolutions, **time-weighted** (§6, post-processing fix) |

## 3. Results

### 3.1 Convergence (figure f1) [Verification: numerics]
Per-revolution 2D thrust (N): 2.44, 12.16 (spin-up), 10.64, 11.22, 11.92, 12.75, 12.89, 12.87, 12.83, 12.93, 13.01, 13.01. Revolutions 6–12 lie within 2 %; the last cycle-to-cycle change is +0.6 % (last two full revs +0.04 %). Statistical uncertainty of the 4-revolution mean: 0.47 % (thrust), 0.98 % (power).

### 3.2 Forces and power at 2284 rpm [result; the y⁺ row is Verification: numerics]
| Quantity | Value |
|---|---|
| Fx, Fy (2D-equivalent, b = 250 mm) | 12.85 N, 2.06 N → |F| = 13.01 N at 80.9° |
| Torque, aero power | 0.7475 N·m, 178.8 W |
| Power loading (2D) | 0.0728 N/W |
| CT = T/(ρ·2Rb·(ΩR)²) | 0.285 |
| FM 2D (A = 2Rb = 0.055 m²) | 0.723 |
| Mean force per blade (N) | (3.28, 0.59), (3.27, 0.57), (3.29, 0.59), (3.25, 0.55): blades within 1.2 % of each other, i.e. the solution is 4-fold periodic |
| y⁺ on blades (final time) | mean 1.0–1.3, max 3.9 (`foamPostProcess -func yPlus`) → wall-resolved as designed |

### 3.2a Second rpm point: 1880 rpm on the production O-grid [result; Verification: numerics for the scaling check]
Case `cyclo2d_og_1880` (`cfd/og_1880/`): identical mesh and numerics to production (248,194 cells, maxCo 12, PIMPLE 3 × 2), 1880 rpm, 8 rotor periods with the 2-revolution spin-up ramp. Run 2026-11-20/21 in WSL (OpenFOAM Foundation v14, 6 MPI ranks); ended `End` / exit 0, no FOAM warnings. The run was resumed twice from its last written time after Windows Update rebooted the computer (at revs 4.88 and 5.06; the written state includes U_0, k_0, omega_0, Uf_0). `post_forces.py` merges only exactly repeated times, so it keeps 128 superseded samples from the two overlaps; removing them changes rev 5 by less than 0.01 N and does not change the revs 7–8 mean (`audit_1880.txt`). Evidence: `cfd/results/cyclo2d_og_1880/`.

| Quantity (revs 7–8, time-weighted, **no correction factor**) | Value |
|---|---|
| 2D-equivalent thrust (b = 250 mm) | **8.66 N** (Fx 8.63, Fy 0.74) at 85.1° |
| Torque, aero power | 0.5010 N·m, **98.6 W** |
| FM 2D (A = 2Rb) / power loading | 0.712 / 0.0878 N/W |
| Per-revolution thrust, revs 1–8 (N) | 1.65, 8.08 (spin-up), 7.18, 7.51, 7.93, 8.69, 8.71, 8.62; last change (rev 7 → 8) −1.1 % (`audit_1880.txt`; the per-revolution printout of `post_forces.py` omits rev 8 because endTime is rounded just below 8 periods) |
| Mean force per blade (N) | (2.15, 0.19), (2.25, 0.26), (2.17, 0.23), (2.22, 0.24); largest / smallest magnitude differ by 4.9 % (production: 1.4 %) |

- **Scaling check.** Production at 2284 rpm scaled by (1880/2284)² and ³ predicts 8.81 N / 99.7 W. The direct result is 1.8 % lower in thrust and 1.1 % lower in power, but that compares revs 7–8 at 1880 rpm with revs 11–12 at 2284 rpm. Over the same window (revs 7–8 at both speeds: production 12.88 N / 172.0 W) it is 0.8 % lower in thrust and 2.8 % higher in power. Fitted exponents: thrust 2.04 (same window) to 2.09, power 2.86 (same window) to 3.06.
- **Cycle convergence.** Production power still rose 3.9 % between revs 7–8 and revs 11–12 (thrust 1.0 %). The 8-revolution 1880 rpm power is therefore not shown to be cycle-converged and may be low by a similar amount; no correction is applied.
- **Same-rpm link to B0** (wall functions, 109 k cells, 1880 rpm, 8.40 N / 101.9 W): the wall-resolved result is 3.1 % higher in thrust and 3.2 % lower in power, the same sign and size as the C-10 comparison at 2284 rpm (+5 % / −2 %, §1).
- The thrust direction rotates from 85.1° at 1880 rpm to 80.9° at 2284 rpm, inside the ± 10° direction uncertainty.
- This checks the rpm scaling of the 2D model at two speeds on one mesh, to within 3 %. It is not a validation of the 3D thrust (§5, §7).

### 3.3 Phase-resolved loads (figures f2, f7)
- Total force and power repeat 4 times per revolution (f2), as expected for four blades.
- Each blade carries most of its thrust between ψ ≈ 100° and 260° (upper half of the orbit, positive pitch), peaking at ≈ 16 N (2D-equivalent). There is a negative lobe of ≈ −17 N near ψ ≈ 320° (f7). All four blade traces collapse onto one curve.
- The raw force signal carries high-frequency numerical content (source and evidence below). Figures show the raw signal faint and a 9-sample running median bold. The reported means use the raw signal.

### 3.3a Force-signal noise: source, evidence, and effect on the result [Verification: numerics]
The total force carries two kinds of high-frequency content, both numerical:
- **A step-to-step odd-even oscillation:** rms ≈ 4 N on the 13 N mean; 80 % of consecutive samples change sign; lag-1 autocorrelation −0.45.
- **Isolated bursts:** 19 bursts of 2–4 samples in the last 8 revolutions, up to ±56 N.

| Observation (last 2 revolutions unless stated) | Value | What it shows |
|---|---|---|
| Pressure initial residual at the start of outer iterations 1, 2, 3 (production log, every step) | ≈ 0.029, 0.024, 0.014 | The PIMPLE outer loop does not converge the pressure–velocity coupling inside a step |
| Same, smoke test with 6 outer iterations (`cfd/og_checks/outer6/log.smoke_2steps`) | 0.032, 0.025, 0.0145, 0.0116, 0.0106, 0.0096 | The residual stalls near 1 % after iteration 3. More outer iterations alone do not converge it; the floor most likely comes from the per-step mesh-motion / interface flux update (confirmed by the outer-iteration restart, next row) |
| Outer-iteration restart, 2nd restart revolution (rev 14, 2255 steps); mean initial residual of the first pressure solve in each outer iteration (`cfd/results/cyclo2d_og_outer6/p_residuals_by_outer_iteration.txt`) | 0.039, 0.033, 0.021, 0.019, 0.018, 0.019. Production re-run, rev 12, same measure: 0.046, 0.039, 0.028 | The residual stops falling after the 3rd–4th outer iteration and stays near 2 %. This measure differs from the one in the first row, so compare these numbers only with each other |
| Correlation of oscillation amplitude with time-step change (adaptive dt, 17 % of steps change by > 1 %) | r = 0.02 | Not caused by time-step jumps (backward-scheme variable-dt error ruled out) |
| Cross-correlation of the oscillation between blades | opposite blades 0.67–0.76; adjacent 0.17–0.20 | A coherent pressure mode spanning the rotor, not a local defect at one blade's interface |
| Oscillation on the shaft (total − 4 blades) | rms 0.02 N | |
| Non-conformal interface quality (every step) | openness ≤ 6×10⁻¹⁶, mapping error ≤ 1.5×10⁻³, coverage 1/1/1 | The sliding interfaces are geometrically exact; the interface flux enters only through the coupling iteration above |
| Bursts | all at one rotor phase (52–72° mod 90°); several followed by a 3–5× cut in the adaptive time step | A local velocity peak (Courant spike) at a fixed blade position: the trailing-edge vortex crossing the blade-disc interface, under-converged within the step |

**Source.** The odd-even content is the incompletely converged PIMPLE pressure–velocity coupling at maximum Courant ≈ 12 on a moving, non-conformally coupled mesh. The bursts are the same mechanism, amplified locally by a fixed-phase flow event.

**Effect on the result.** The content is zero-mean:

| Quantity | Raw | Filtered (9-sample median) | Change |
|---|---|---|---|
| Mean thrust, last 2 rev | 13.01 N | 13.15 N | +1.1 % |
| Mean power, last 2 rev | 178.8 W | 181.7 W | +1.6 % |
| Rev 11 / rev 12 thrust | 13.01 / 13.00 N | 13.12 / 13.20 N | +0.8 % / +1.5 % |
| Blade 1 / 2 / 3 / 4 mean force | | | +1.2 / +0.8 / +1.2 / +1.5 % |
| Bursts only replaced by the median | | | −0.001 % |

All changes are inside the ± 5 % / ± 8 % numerical band. They are carried in §4 as a separate line.

**Check result (run 24–25 Nov 2026).** Two 2-revolution restarts at revolution 12, at the same mesh, rpm and motion (`cfd/og_checks/`):
- **(a)** maxCo 6 and half the maximum step: the time-step check, §4.
- **(b)** 6 outer correctors instead of 3, maxCo 12.

The original production fields were not kept, so production was re-run first (`cfd/results/cyclo2d_og_prod_rerun/`). The re-run reproduces the committed run within 0.2 % at revolutions 11–12 (thrust +0.19 %, power +0.16 %). Both restarts start from the re-run. Their 2nd restart revolution (rev 14) is compared with re-run revolutions 11–12, as planned. Numbers from `cfd/og_checks/compare_runs.py`; power includes blade pitching work.

| Run (2nd restart revolution) | Thrust | Power | Steps per rev | Noise rms (N) | Lag-1 autocorrelation | Spikes > 15 N per rev (largest) |
|---|---|---|---|---|---|---|
| Production re-run, revs 11–12 (reference) | 13.04 N | 210.2 W | 2220 | 4.21 | −0.45 | 1.0 (20 N) |
| (b) 6 outer iterations, rev 14 | 13.18 N (+1.14 %) | 214.1 W (+1.83 %) | 2256 | 4.39 | −0.34 | 6 (45 N) |
| (b) 6 outer iterations, revs 13–14 | 13.16 N (+0.95 %) | 213.0 W (+1.30 %) | 2248 | 4.26 | −0.37 | 3.5 (46 N) |
| (a) maxCo 6, rev 14 | 13.25 N (+1.66 %) | 214.4 W (+2.00 %) | 4389 | 5.81 | −0.37 | not comparable (see below) |
| (a) maxCo 6, revs 13–14 | 13.17 N (+1.06 %) | 213.4 W (+1.50 %) | 4381 | 5.80 | −0.37 | not comparable |

Noise measures used here: the force along the mean thrust direction, minus its 9-sample running median. "Spikes" are runs of samples more than 15 N from that median. This is not the burst definition behind the "19 bursts" above, so compare only within this table.

- **Six outer iterations do not reduce the noise.** The rms and lag-1 value stay at the production level, and spikes are not fewer: rev 14 has 6, up to 45 N. Together with the residual floor in the table above, this supports the explanation that the coupling stalls at a floor set by the per-step mesh-motion and interface update. The cause is not the number of outer iterations.
- **The mean moves up by about 1 %.** Thrust rises 1.0–1.1 % and power 1.3–1.8 %, depending on the window. So the incomplete coupling also biases the mean slightly low, in both thrust and power.
- **Time-step run noise.** It cannot be compared in newtons: with twice as many steps per revolution, the 9-sample median spans half the rotation angle. Its pressure residual is about half of production's (0.021, 0.017, 0.010; `cfd/results/cyclo2d_og_dtcheck/p_residuals_by_outer_iteration.txt`).
- **Production drift.** The re-run was still drifting (rev 11 → 12: thrust +0.22 %, power +0.57 %), so part of each difference is drift and the effect of the setting alone is somewhat smaller. The raw differences are carried in §4.

The 1880 rpm run keeps the production settings, so that its rpm comparison changes only one variable.

### 3.4 Flow fields (figures og_prod_vorticity / og_prod_cp / og_prod_wake)
- One snapshot at t = 0.3152 s (rotor angle 0°). Because the rotor is 4-fold symmetric, it shows a blade at each of ψ ≈ 0°, 90°, 180° and 270°.
- Vorticity: attached thin shear layers on the upper and lower blades. The trailing-edge vortex shed from the blade near ψ ≈ 270° passes through the rotor interior. A shear layer separates from the blade near ψ ≈ 180° (high pitch).
- Cp: suction (Cp ≈ −2 to −3) on the inner side of the upper and lower blades.
- Wake: a jet leaving the rotor toward −x at 0.5–0.7 U_tip, consistent with the +x thrust.
- The medium-mesh contours (intermediate azimuths 22.5°, 45° and 67.5°) are not rendered yet; its fields are only in the WSL run folder.

### 3.5 Comparison with other methods (figures f4, f5) [Verification: model-to-model cross-check; neither model is validated by it]
| Method (2284 rpm, e 14, 2D-like) | T (N) | P_aero (W) | Direction |
|---|---|---|---|
| **O-grid wall-resolved (this run)** | **13.0** | **178.8** | 80.9° |
| B0 wall functions, 1880 rpm × (rpm ratio)² / ³ | 12.4 | 182.7 | 89.5° |
| LOM-1 optimistic (cd0 0.05) | 11.8 | 246.2 | 105.6° |
| LOM-1 conservative (cd0 0.12) | 10.3 | 318.4 | 104.7° |

- The two CFD near-wall treatments agree within 5 % in thrust and 2 % in power.
- LOM-1 brackets the CFD thrust from below (−9 % / −21 %) and over-predicts power by 38–78 %. That is consistent with its quasi-steady drag model: the CFD captures the unsteady lift augmentation that LOM-1 does not.
- On direction, the CFD says the resultant points 9° from the design axis; LOM-1 tilts it 15° the other way. The kinematics session should treat the thrust direction as ±10° uncertain.

### 3.5a Which model is trusted for which output [model roles; trust here means numerically and physically more complete, not validated]
LOM-1 (`tools/cyclo/aero.py`) is a single-streamtube momentum model with quasi-steady blade elements and a calibrated drag polar. It has no unsteady lift, no dynamic stall, no flow curvature and no blade–wake interaction. The CFD resolves all of these in 2D but has no 3D end effects.

| Output | Trusted source | Why | Role of the other model |
|---|---|---|---|
| Mean thrust at a given rpm and pitch schedule | **CFD** | Resolves unsteady and curvature lift; converged; two independent near-wall treatments agree within 5 % | LOM-1 is a lower cross-check: it under-predicts by 9–21 % because it lacks unsteady lift |
| Aerodynamic power | **CFD** | Profile and induced losses come from the resolved flow; LOM-1 depends on an assumed drag polar (cd0 0.05–0.12) | LOM-1 over-predicts by 38–78 %; use it only as a conservative upper bound |
| Thrust direction (phase) | **CFD**, ± 10° | Captures wake skew and blade–wake interaction; the 2D section has no 3D inflow | LOM-1 is off by 25° in the other direction (105° vs 81°); not used for direction |
| Per-blade loads vs azimuth (structure, linkage) | **CFD** only | Quasi-steady loads miss the dynamic-stall peaks | — |
| Trends and ranking in quick sweeps (rpm, eccentricity, chord) | **LOM-1**, spot-checked by CFD | Seconds per point; the CFD confirms the ranking (e 14/15/16 at 1880 rpm) | CFD at chosen points |
| Scaling with rpm | **CFD points** + T ∝ rpm², P ∝ rpm³ | The two wall-resolved O-grid points (1880, 2284 rpm) follow it within 3 % (exponents: thrust 2.04–2.09, power 2.86–3.06, depending on the averaging window); the 1880 wall-function point follows within 5 % (§3.2a) | LOM-1 gives the same exponents |
| 3D end and tip effects | **neither**; literature factors (§5) | 2D CFD excludes them; LOM-1's span-efficiency factor is assumed, not computed | Bench test |

### 3.6 Published-level check (figure f6) [Validation: vs measured data; level check on different rotors only]
- The 2D O-grid point (CT 0.285, FM 0.72) sits with our wall-function points at the top of the published range, as expected for 2D (no tip or end losses).
- After the 2D→3D band, the rotor point (CT 0.27, FM 0.50, band 0.34–0.74) falls among the measured 3D cyclorotors:
  - Benedict quad, FM 0.44 [FT 0101]
  - Li et al., FM 0.54 without end plates and 0.64 with rotating plates [FT 0206]
  - Irwin's 2D URANS baseline, FM 0.39 [FT 0309]
- These are different rotors, so this is a level check, not same-geometry validation; the same-geometry check is the bench test (§7).

## 4. Numerical uncertainty [Verification: numerics]

Everything in this section bounds the error of the 2D numerical solution. None of it tests the 2D→3D factors or the real rotor.

Results of the runs of 24–25 Nov 2026 (archived in `cfd/results/cyclo2d_og_medium/`, `cyclo2d_og_dtcheck/`, `cyclo2d_og_outer6/` and `cyclo2d_og_prod_rerun/`). Numbers from `cfd/og_checks/compare_runs.py`, which reads only the archived files. Power is full input power, including blade pitching work.

| Component | Thrust | Power | Source |
|---|---|---|---|
| Cycle statistics (std of last 4 rev means / √2) | 0.47 % | 0.79 % (0.98 % for orbital power only, §3.1) | §3.1; `compare_runs.py` |
| Signal filtering sensitivity | 1.1 % | 1.6 % | §3.3a (not added to U_num) |
| Grid and time step together: medium (446,224 cells, maxCo 17) vs production, revs 7–8. Two-grid index on the production (coarse) grid: Celik et al. 2008, Fs = 3, p = 2 assumed, r = 1.341 | **4.40 %** (medium −0.65 %) | **24.1 %** (medium +3.69 %) | `compare_runs.py` |
| Time step alone: restart at maxCo 6 (0.51× the step), rev 14 vs production revs 11–12 | **1.66 %** (production reads low) | **2.00 %** (production reads low) | `compare_runs.py`, §3.3a |
| Outer iterations: restart with 6 instead of 3, rev 14 vs production revs 11–12 | **1.14 %** (production reads low) | **1.83 %** (production reads low) | `compare_runs.py`, §3.3a |
| **Measured U_num = RSS of the four lines above, excluding filtering** | **4.9 %** (4.86) | **24.2 %** (24.23) | `compare_runs.py` |
| Grid alone, inferred (see the bullet "Grid and time step are mixed") | about 12–13.5 % (upper estimate) | not estimated; expected below the 24 % above | inference, not a measurement |
| U_num used in the band (§1, §5) and in `summary_v18.json` today | 5.0 % | 8.1 % | allowance; not yet replaced |

`analyse_v18.py` (run on a scratch copy on 25 Nov, so `summary_v18.json` is unchanged) gives 4.25 % and 24.2 % for grid plus statistics. It is slightly lower on thrust because it works from the rounded printout of `post_forces.py`. `compare_runs.py` uses the unrounded histories (4.42 % and 24.1 %).

- **Medium mesh.** `cfd/og_medium/`, 8 revolutions, built with `cfd/og_medium/remesh.py` at refinement 1.414 in layers, first-cell height and cell sizes.
  - The surface count is 180 instead of 212, because 212 produced inverted cells at the blunt trailing-edge corners.
  - The mesh that ran has **446,224 cells** (`log.checkMesh`). `case_meta.txt` records 446,196 from the mesher; `remesh.py` had to be reconstructed before the run.
  - The cell-count ratio is r = (446224/248194)^½ = 1.341. The 446,196 count gives the same r to three decimals.
- **Comparison window.** Both grids are compared over the same window, revolutions 7–8 (time-weighted).
  - On the coarse grid, revolutions 6–12 lie within 2 % of the converged value (§3.1).
  - **The medium grid is not cycle-converged in that window.** Its thrust per revolution is 12.11, 12.55, 13.04 N for revs 6–8 (+3.9 % from rev 7 to 8), and its statistical uncertainty is 2.7 %.
  - Its blade mean forces still differ by up to 19 %. Production differs by 1.4 %, so the medium solution is not yet 4-fold periodic.
  - The single-revolution difference therefore swings: rev 8 alone gives thrust +1.4 % against the production re-run, where revs 7–8 give −0.5 %.
- **Grid and time step are mixed.** The medium case ran at maxCo 17, against 12 for production. Even so, it took 3516 steps per revolution against 2206, so its step was 0.63× production's.
  - The time-step check shows that a smaller step raises thrust.
  - Assume that effect carries over to the medium grid, at first or second order in time. Then about +1.3 % of the medium thrust comes from its smaller step, and the grid-only thrust difference is about −1.75 to −2.0 %. The two-grid index on thrust would then be 11.8–13.5 % instead of 4.4 %.
  - This is an upper estimate, because the raw time-step difference includes some production drift.
  - For power the same reasoning lowers the grid-only difference below +3.69 %.
  - A clean split needs one more run that changes only the grid, or only the time step, over revolutions 1–8.
- **Time step.** Restart from the production re-run at revolution 12 (t = 0.3152 s), same mesh, maxCo 12 → 6 and maximum step halved, for 2 revolutions; compare rev 14 with production revs 11–12.
  - The motion tables were regenerated with the same generator for 15 revolutions; they match production to 0.0002° over the overlap.
  - Against the planned criterion (a difference under 2 % counts as time-step independent): thrust +1.66 % meets it. Power +2.00 % (1.997 % unrounded) sits at the limit.
  - Both differences include production's own drift (+0.22 % thrust, +0.57 % power from rev 11 to 12). Rev 13 → 14 of the restart still changed thrust by +1.2 %, so two restart revolutions do not fully settle it.
  - The raw differences enter U_num.
- **Outer iterations.** Same restart with 6 outer correctors instead of 3: thrust +1.14 %, power +1.83 %. The pressure residual stalls near 2 % after the 3rd–4th iteration and the noise is unchanged (§3.3a).
- **Direction of the bias.** Both settings make production read slightly low, in thrust and in power. Low thrust is on the safe side for thrust-to-weight. Low power is not on the safe side for the drivetrain.

## 5. 2D → 3D band [Validation basis: published factors and measurements on other rotors; not validated for this rotor]

The 2D section has no tip vortices and no end-frame losses. The correction factors come from the published 2D/3D ratios of [FT 0208] (same rotor computed in 2D and in 3D with closed and with open ends) and are cross-checked with the measured end-plate FM levels of [FT 0206].

**What the band is.** The band is a modelling band, not a proven bound.
- The low edge is the lower edge of the assumed 2D→3D factors: the lowest published 2D/3D thrust ratio we hold, less a 5 % allowance, combined with the highest power ratio that applies to a partly open end.
- It is not a demonstrated worst case. No measurement on this rotor exists yet, and the factor sources are one CFD study on a much larger rotor and one experiment on a different rotor.
- The bench test of thrust and shaft power vs rpm is the measurement that turns the band into a calibrated value.

**Evidence for the factor range.**

| Source | Rotor | Method | Result used | Relevance to ours |
|---|---|---|---|---|
| Dekterev et al. 2018 [FT 0208] | D 1.2 m, c 0.3 m (c/R 0.5), NACA 0016, 800–1200 rpm | 2D and 3D URANS (SST, wall functions); no experiment; mesh and time step not reported | k_T closed 0.95 / 0.95 / 0.99, open 1.04 / 1.01 / 1.07; k_P closed 1.11 / 1.03 / 1.20, open 1.59 / 1.55 / 1.67 (800 / 1000 / 1200 rpm, from their Table 1) | Only same-rotor 2D-vs-3D comparison we hold. Re ~10⁶ against our 1.2×10⁵; blade aspect ratio not reported |
| Li et al. 2025 [FT 0206] | D 450 mm, 4 blades, c/R 0.65, AR 1.5–3, Re ~10⁵ | Experiment (6-component balance) + 3D URANS | Measured FM: 0.54 no end plates, 0.64 rotating plates, 0.72 stationary thick plates | Closest in size and Re (our c/R 0.64, AR 3.6). Preprint; values read from an HTML extraction, medium confidence |
| Benedict (PhD thesis) [FT 0101] | Quad- and twin-rotor MAV rotors, D ≈ 150 mm | Experiment, measured electrical/shaft power | FM 0.44 (quad), 0.32 (twin) | Smaller rotor and lower Re; power includes drivetrain losses |
| Irwin et al. [FT 0309] | 2D URANS | CFD | FM 0.39 baseline, 0.65 optimised aerofoil | 2D level reference |

Our end frames are rotating, lightened spiders: neither a closed plate nor an open end. Hence the central k_T 0.95 / k_P 1.35, between the 0208 closed and open values. The central 3D FM of 0.50 sits just below the 0206 no-plate measurement (0.54).

**What would make the rotor worse than the low edge.**
- **Laminar–transitional flow at Re_c = 1.2×10⁵.** The CFD is fully turbulent SST. A laminar separation bubble or earlier stall would cut lift at high pitch. This is not covered by the band; LOM-1's conservative polar (cd0 0.12) gives 21 % less thrust as an indication.
- **Lower effective eccentricity than 14 mm.**
  - Cause: a slot pre-set error or linkage compliance.
  - Effect: thrust falls about 14 % per mm, from the e 14 → 15 sensitivity (+14 % thrust).
  - Protection: the rig trim of the slot (FEA v19 §4).
- **End-frame drag above the open-end power ratio.** Rotating spokes add their own profile drag to the open-end flow loss, so k_P could exceed 1.55. The spider drag is not computed.
- **Shaft-power tare above 10 %.** Bearings, seals and belt windage are assumed, not measured.
- **Blade bending and twist.** These change the pitch along the 250 mm span; the blades are modelled rigid.
- **Installation effects.** Frame and second-rotor interference and inflow blockage; the rotor is modelled isolated and in free hover.
- **Deep dynamic stall.** URANS under-resolves its strength [FT 0309]. That can bias the thrust either way, but at the e 16 pitch amplitude it already showed as stall onset.

| | k_T = T3D/T2D | k_P = P3D/P2D | Rationale |
|---|---|---|---|
| [FT 0208] closed ends | 0.95 – 0.99 | 1.03 – 1.20 | |
| [FT 0208] open ends | 1.01 – 1.07 | 1.55 – 1.67 | |
| **v18 low (pessimistic)** | **0.90** | **1.55** | Lowest 0208 thrust ratio less 5 % for 2D-URANS model form; open-end power, since the spider ends are only partly closed |
| **v18 central** | **0.95** | **1.35** | Rotating lightened spider end frames: between closed and open |
| **v18 high** | **1.00** | **1.15** | Close to closed-end behaviour |

- **Cross-check against measured FM** [Validation: vs measured data, other rotor; level only]. The central factors give FM_3D / FM_2D = k_T^1.5 / k_P = 0.69, which takes our 0.72 to 0.50. Li et al. measured 0.54 with no end plates and 0.64 with rotating plates on a comparable rotor [FT 0206], so the central value is on the conservative side of the measured range.
- **Low edge, first draft.** It used k_T 0.85 / k_P 1.65. That implied a 3D FM of 0.29, below every measured cyclorotor in our library. It was revised (before the GCI, without reference to the medium-mesh result) to the data-anchored 0.90 / 1.55. The revised low edge gives FM 0.34, still below all measured values.
- **Scaling.** Shaft power = aero power / 0.9 (10 % bearing, seal and windage tare) [HYP]. The rpm dependence uses T ∝ rpm² and P ∝ rpm³, which the wall-function points at 1880 rpm and the O-grid point at 2284 rpm follow within 5 % (f5). The direct O-grid point at 1880 rpm (`cfd/og_1880/`, §3.2a) agrees with it on the same mesh within 1.8 % (thrust) and 2.8 % (power), taking the less favourable of the two averaging windows in §3.2a.

## 6. Post-processing fix (`tools/cfd/post_forces.py`, 2026-11-12) [Verification: numerics]
- **Change:** all means are now time-weighted, each sample weighted by its own step length. Earlier versions averaged samples by count, which over-weights the small steps an adaptive time step takes in high-load phases.
- **Effect:** the fixed-step wall-function runs (B0, E15, E16) are unchanged to the printed digits, which serves as the regression check: B0 8.40 N / 101.9 W; E15 9.59 N / 140.3 W; E16 9.49 N / 159.1 W.
- **New options:** `--t_end`, used for the GCI window, and `--csv`, used for the figures.
- The pre-fix version is kept in the session scratchpad. This is the only change to that tool.

## 7. Confidence statement

- **[Verification: numerics]**
  - The 2D solution at e_eff = 14 mm, 2284 rpm is 13.0 N and 179 W. The 179 W is orbital power only; with the blade pitching work it is 210 W (see Status).
  - The band in this document still uses the ± 5 % / ± 8 % allowance.
  - The verification runs of 24–25 Nov measured 4.9 % (thrust) and 24 % (power) as the RSS of grid, statistics, time step and outer iterations (§4).
  - The grid result mixes grid and time-step effects; separating them suggests the grid-only thrust index could be about 12–13.5 % (inference, §4).
  - The time step and the outer iterations each make production read 1–2 % low in thrust and power.
  - The solution is cycle-converged, wall-resolved (y⁺ ≈ 1) and 4-fold periodic. Its high-frequency signal noise is zero-mean (≤ 1.5 % on any mean). It agrees within 5 % with an independent near-wall treatment.
  - This shows the 2D equations are solved reliably. It does not show the 2D model, or the 3D number derived from it, matches the real rotor.
- **[Validation: vs measured data]**
  - There is no same-geometry measurement yet.
  - The 3D estimate, 12.4 N at 2284 rpm (11.1–13.7 N), uses 2D→3D factors from one published 3D CFD study on a larger rotor [FT 0208]. That estimate gives 12 N at 2251 rpm (2140–2373) with 257 W shaft (173–373 W), and FM 0.50 (0.34–0.74).
  - Its FM sits among measured cyclorotor FMs of different geometry (0.44–0.64; [FT 0101, 0206]). That is a level check, not a validation of the thrust value.
  - The band is a modelling band, not a proven bound. Its low edge is the lower edge of the assumed factors, not a demonstrated worst case.
  - The bench test of thrust and shaft power vs rpm (`build_test_plan.md`) is the validation. It calibrates k_T and k_P directly and replaces the band.
- **Model roles:** CFD for thrust, power, direction and blade loads; LOM-1 for fast trends and as a conservative power bound (§3.5a).
- **Effects that could put the rotor below the low edge** (§5): laminar–transitional flow at Re_c = 1.2×10⁵ (fully turbulent SST); e_eff below 14 mm (≈ −14 % thrust per mm); end-frame spoke drag; tare above 10 %; blade bending and twist; installation interference; deep dynamic-stall strength, which URANS under-resolves [FT 0309].

## 8. Evidence (files)
| What | Where |
|---|---|
| Force histories, case metadata, checkMesh, solver log head/tail | `cfd/results/cyclo2d_og_prod/` (`postProcessing/`, `case_meta.txt`, `log.checkMesh`, `log.mpirun.head`, `log.mpirun.tail`) |
| Numbers in this document | `cfd/results/cyclo2d_og_prod/summary_v18.json`, `rpm_points.json`, `history_coarse.csv` (§1–§3.2a, §3.5–§7; orbital power only, not yet regenerated) |
| Verification runs of 24–25 Nov 2026 (§3.3a, §4) | `cfd/results/cyclo2d_og_medium/`, `cyclo2d_og_dtcheck/`, `cyclo2d_og_outer6/` (`postProcessing/`, `case_meta.txt`, `log.checkMesh` where meshed, `log.mpirun.head`/`.tail`, `log.warnings.txt`, `history_*.csv` with full input power, `p_residuals_by_outer_iteration.txt` for the restarts); `cyclo2d_og_prod_rerun/` (the production re-run the restarts start from: force history, logs and residual summary only; its full `postProcessing/` stays in the WSL run folder) |
| Verification numbers | `cfd/og_checks/compare_runs.py` (reads only the archived files; writes nothing) |
| Scripts | `cfd/results/cyclo2d_og_prod/analyse_v18.py` (band, GCI, f1–f4, f7), `fig_rpm_validation.py` (f5, f6), `render/` (field pipeline: `render_case.sh` → `extract_vtk.sh` → `slice_npz.py` → `render_fields.py`) |
| Case files | `cfd/og_prod/` (production), `cfd/og_medium/` (GCI, incl. `remesh.py`), `cfd/og_1880/` (second rpm point), `cfd/og_checks/` (time-step and outer-corrector restarts, queue script, 6-outer smoke log) |
| Figures | `docs/research/figures/cfd_v18/`: f1_convergence, f2_phase_resolved, f3_band_vs_rpm, f4_method_comparison, f5_thrust_power_vs_rpm, f6_ct_fm_comparison, f7_blade_forces, og_prod_vorticity, og_prod_cp, og_prod_wake |
