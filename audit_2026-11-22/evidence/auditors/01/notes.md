# Auditor 01 notes: CFD

Deliverables: `findings.json` (30 findings), `checked.csv` (coverage ledger), the scripts below and their `.out` files.
Nothing under C:/CycloProp was written. No WSL call, solver or CFD run was made.

## 1. First-principles derivation

Written before opening the source of `tools/cfd/post_forces.py`. I had seen the team's printed result line
("torque Mz → aero power"), but not how it was computed.

Prescribed motion (make_cyclo2d.py, dynamicMeshDict): rotor spin psi(t) = −theta(t) about +z (clockwise).
Blade i: x(t) = Rz(psi) [C_i + Rz(phi_i) (x0 − C_i)]. So the pivot is P_i(t) = Rz(psi) C_i and the absolute blade rate
is psi' + phi_i', where phi_i is the pitch relative to the spinning rotor.

The forces object reports the moment about the fixed point C_i (the t = 0 pivot), so

    M_O,i = M_Ci + (C_i × F_i)_z
    M_P,i = M_O,i − (P_i(t) × F_i)_z

The wall velocity of a rigid-blade point is v = psi' z×P_i + (psi' + phi_i') z×(x − P_i). The work rate the machine
must supply is minus the traction power:

    W = −Σ_faces f·v = theta' M_O,total − Σ_i phi_i' M_P,i          (1)

- The rod is a two-force member about a fixed eccentric pin, so the pin does no work and all of W enters through the shaft.
- Q_shaft = W/theta' is not M_O. The fixed eccentric reacts E × F_rod, so a thrust-stand reaction torque would read
  M_O while the motor supplies W.
- Mean turntable torque = P_pitch/Omega for any inertia loads, which do no net work.
- Thrust = |time mean of Σ F| over blades and shaft. Time weight = t_n − t_(n−1). On a restart the later segment supersedes.
- Span factor 250, rho 1.2, FM = T^1.5/(sqrt(2 rho 2Rb) W).

post_forces.py:78 uses `P = abs(Mz * omega)`, the first term of (1) only. `docs/research/CFD_methodology.md:176`
states equation (1) and warns against exactly that shortcut.

## 2. How the pitch-work result was attacked

| Test | Script | Result |
|---|---|---|
| Moment transfer closes on the total | recompute.py | blades + shaft = total to 1e-5 N·m |
| Pressure integrated on the archived field, about the moving pivot | field_check.py | 0.1721 / 0.1721, 0.2690 / 0.2690 N·m |
| Power as a surface integral of p n·v (no moments) | surface_work.py | blade 4: 103.1 W, against 67.8 W for Mz·Omega |
| Wall velocity in the solver's own field | surface_work.py | fitted pitch rates match the prescribed ones |
| Linkage statics, no pitch-rate term | power_proof.py (a) | identical to 1e-12 W at every step |
| Noise | power_proof.py (b, c, d) | 98 % first harmonic; filter 0.1 %; discrete velocity 0.01 % |
| Motion | motion_check.py, order_and_periodicity.py | tables = four-bar to 1e-6°; sense, order and pivot confirmed |
| rho and span used by the run | field_check.py | pressure integral reproduces the force files with 1.2 and 250 |

Main table (time-weighted, last two periods, 2D × 250 mm, rho 1.2):

| Case | T (N) | Fy (N) | φ0 (°) | Mz·Omega (W) | pitch (W) | W (W) | Q shaft (N·m) | FM | T change, last | W change, last |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 8.396 | 0.073 | +0.50 | 101.88 | 10.87 | 112.76 | 0.573 | 0.594 | +0.23 % | +0.74 % |
| E15 | 9.585 | 0.158 | +0.95 | 140.27 | 11.20 | 151.46 | 0.769 | 0.539 | +1.50 % | +2.02 % |
| E16 | 9.486 | −0.741 | −4.48 | 159.07 | 10.53 | 169.60 | 0.862 | 0.474 | +0.81 % | +1.27 % |
| Production 2284 | 13.011 | 2.062 | +9.12 | 178.76 | 31.16 | 209.93 | 0.878 | 0.615 | +0.05 % | +0.46 % |
| O-grid 1880 | 8.662 | 0.739 | +4.90 | 98.62 | 16.47 | 115.09 | 0.585 | 0.610 | −1.08 % | −1.11 % |

φ0 is measured from the eccentric direction (+x) toward +y, which is against the clockwise rotation. The project prints
atan2(Fx, Fy) = 90° − φ0.

## 3. Propagation (project formulas unchanged; corrected_numbers.py)

| Quantity | Printed | Corrected | Favourable variant (k_P on the rotation part only) | Corrected at rho 1.225 |
|---|---|---|---|---|
| Shaft at 2480, central | 343.4 W | 403.2 W | 387.6 W | 411.5 W |
| Band | 268–426 W | 315–501 W | 309–474 W | 322–511 W |
| Electrical | 451.8 W | 530.5 W | 510.0 W | 541.5 W |
| Motor, central / high edge | 25.5 / 31.4 A | 29.8 / 36.7 A | 28.7 / 34.8 A | 30.4 / 37.5 A |
| ESC | 47 / 57 % | 55 / 67 % | 53 / 64 % | 56 / 69 % |
| Belt | 1.97 / 1.59 | 1.68 / 1.35 | 1.75 / 1.43 | 1.64 / 1.32 |
| FM 3D | 0.50 (0.34–0.74) | 0.42 (0.29–0.63) | 0.44 (0.31–0.64) | unchanged |

Thrust, T/W and the rpm for a given thrust do not change with A01-001. They are affected by the choice of k_T
(A01-003: T/W 2.5 at k_T 0.851), by density (A01-021) and by the unfinished verification.

If the drive is re-sized the mass changes: +32.6 g already puts the low-edge T/W at 2.482 (A01-013).

## 4. What the report may validly say now

§5.1 verification cell: use the replacement_text of A01-011 (page 16). It also covers A01-004, 005, 006, 010 and 017.

§5.2 new row:

> P3 | 1880 | offset 14 mm | 2D URANS, production O-grid (248 k cells), 8 rotor periods | speed scaling |
> 8.66 N (2D), 115.1 W (98.6 W rotation + 16.5 W pitching), FM 0.61, φ0 +4.9°; mean of periods 7–8, no correction;
> power not shown cycle-converged

§5.3 sensitivity:

> Speed: thrust ∝ rpm², power ∝ rpm³. The two production-mesh runs follow them within 1.7 % and 1.9 % (the less
> favourable of two averaging windows; exponents 2.04–2.09 and 2.90–3.09).

Confidence statement:

> Verification (numerics): the 2D solution is wall-resolved (y+ ≈ 1) and its mean thrust is steady; power and thrust
> direction were still settling at the end of the run. A second speed on the same mesh follows the rpm laws within 2 %.
> Grid, time-step, iteration and domain independence are open, so the numerical allowance is an assumption. The
> force signal carries numerical noise from the interpolated motion table; mean values use the raw time average.
> Validation: none on this geometry. The predicted figure of merit (0.42) is below the closest measured rotor (0.54).
> The thrust stand measures thrust and shaft power, including the pitching work.

When the medium run finishes, valid claims are:
- a two-grid difference over the same window, for T, Fy and the full power, with its nominal ratio (1.34);
- an indicative uncertainty for an assumed order (both p = 1 and p = 2, Fs = 3).

It is not valid to claim "GCI per Celik", "grid-independent" or "replaces the allowance". The medium values at periods
7–8 must not replace the 11–12 baseline (analyse_v18.py:123,132 would do that).

Re-runs needed, in order of value:
1. post-processing fix (no CFD);
2. production continued to 20 or more periods until T, Fy, W and φ0 meet the 1 % criterion;
3. smooth or much finer motion table;
4. third grid, half time step against a parallel continuation, 10/20/40 R domains;
5. e = 13.5 and 15 mm with the 115.08 mm rod;
6. Ø20 shaft;
7. transition and turbulence-model sensitivity.

## 5. Judgement on the numerics

- Adequate: second-order backward time, linear-upwind momentum, SST with wall resolution (first cell 17–20 µm,
  blade-mean y+ 0.9–1.24, maximum 2.8 at the archived instant), mesh quality (59° / 2.0), 20 R far field with total pressure,
  low inflow turbulence, interface coverage 1.000. The interface patches typed `wall` should not corrupt the wall
  distance: the meshWave method only seeds faces more than 10 % uncovered (v13 source,
  https://cpp.openfoam.org/v13/meshWavePatchDistMethod_8H_source.html).
- Not demonstrated: first-order turbulence transport, the fully limited velocity gradient, Courant 12 with pressure
  residual 0.013 at the last of three outer iterations, domain size (the wake crosses the boundary at about 4 m/s),
  fully turbulent flow at Re 1.2e5.
- Wrong diagnosis in the project: the odd-even force noise is produced by the linearly interpolated motion table
  (Table default: https://cpp.openfoam.org/v14/Table_8C_source.html). It is not PIMPLE coupling (A01-015).
- Screening meshes: no layer cells, no momentum wall function
  (https://cpp.openfoam.org/v14/nutLowReWallFunctionFvPatchScalarField_8H_source.html), maximum Courant about 20,
  k bounded from −2 to −3 m²/s² in the log tails, and blade-to-blade asymmetry. They are usable for trends only.

## 6. Assumptions

- Cycle means use the last two nominal periods, as the report does. No drift correction or extrapolation is applied.
- The project's k_T, k_P, tare, efficiencies, Kt, I0 and ratings are used unchanged. Their validity belongs to other auditors.
- k_P is applied to the total power, as the report defines it (P3D/P2D). The favourable variant is given.
- Actuator peak: 2D moments scaled by rpm² and 0.9–1.0 for 3D, superposed on the team's rigid-body LOAD-1 inertia
  (v18/v19 blade masses; LOAD-1 reproduced independently). The mean torque needs none of this.
- Steering shift from the lateral pin load assumes isotropic compliance of 0.0426 mm/N.
- Phase-resolved numbers use bin averages before filtering. Point resampling aliases the knot-frequency noise.

## 7. Not checked, and why

- Solver re-runs, the running WSL job and any medium, dtcheck or outer6 progress: excluded by the brief. Nothing is archived.
- Dictionaries of B0, E15 and E16 are not archived. Their boundary conditions come from the generator and
  CFD_results_v16.md §1; motion, rpm, rod and offset were verified from the raw data and case_meta.
- Viscosity and turbulence model of the runs as executed: only the committed dictionaries exist (rho was confirmed from the data).
- The yPlus log and log.smoke_2steps are missing. y+ was estimated from the one archived field.
- The converged values of power and direction, the domain effect and the Ø20 shaft effect need runs.
- A momentum or energy control volume on the single snapshot is inconclusive, because the flow is unsteady inside
  the circle and still developing (field_check.out). It was not used in any finding.
- Dekterev et al. 2018 (HTTP 403 at both hosts): the power definition and rotor length are not verified (A01-024).
- Li et al. do not state whether their torque includes pitch work (https://arxiv.org/html/2512.24258v1).
- Spin load 194 N, mass, CAD and catalogue ratings, and the history band 202–364 W: other auditors or no archived derivation.

## 8. Reproduce

Run from this folder with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -X utf8 -B <script>`.
Each takes less than a minute and reads the project without writing to it.

| Script | Purpose |
|---|---|
| lib.py | independent reader, kinematics, power |
| recompute.py | all five cases from raw files |
| motion_check.py, order_and_periodicity.py | prescribed motion, composition order, periodicity |
| power_proof.py, surface_work.py, field_check.py | proofs of the power and the moment transfer |
| signal_check.py, robustness.py, restart_and_noise.py | convergence, noise, symmetry, loads, restarts |
| mesh_layers.py | first-cell height |
| lom_and_linkage.py, rod_loads.py, coverage_extra.py | LOM-1 and linkage (copy of tools/cyclo in work/) |
| corrected_numbers.py | propagation through the project's formulas |
| build_outputs.py | findings.json and checked.csv from findings_a/b/c.py and ledger.txt |
| validate_quotes.py, validate_quotes_docx.py | 'previous' quotes against the page text; unmatched quotes are text inside figures (read in the PNGs) or an added row |

`work/post_forces_copy.py` is an unmodified copy of the project's post-processor, run only to reproduce its output
(`post_forces_copy.out`). It takes the case path as its argument.
