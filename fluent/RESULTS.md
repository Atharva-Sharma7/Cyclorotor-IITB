# Fluent results (CycloDrone-M2)

Ansys Fluent 2026 R1 Student, 2D double precision, k-ω SST, sliding mesh, compiled motion UDF (`udf/cyclo_motion.c`; the A2 runs use `udf/cyclo_motion_switch.c`, identical except a speed switch). Mesh: wall-resolved O-grid, 248 k cells (`mesh/`). Air 1.2 kg/m³. Values are **2D, scaled to the 250 mm span**; 3D thrust = T2D × k_T (0.95 central, 0.90–1.00 band). Means are time-weighted over the listed revolutions.

Columns: thrust T2D (N); aerodynamic power P_aero = Mz·Ω (W); blade pitching power P_pitch (W); FM includes the pitching power; direction = atan2(Fx, Fy); last-rev = change of thrust between the last two revolutions.

| Run | Purpose | rpm | Time step | Revs simulated | Revs averaged | T2D (N) | P_aero (W) | P_pitch (W) | P_total (W) | FM | Direction | Last-rev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FL-F1 | code-to-code check vs OpenFOAM (2284 rpm) | 2284 | 1°/step × 8 it | 12 | 11–12 | 12.92 | 172.6 | 31.8 | 204.5 | 0.626 | 79.3° | +0.46 % |
| FL-A13 | offset study, e 13 mm | 2480 | 1°/step × 8 it | 12 | 11–12 | 13.03 | 170.3 | 38.6 | 209.0 | 0.619 | 78.8° | +0.22 % |
| FL-A14 | design baseline, e 14 mm | 2480 | 1°/step × 8 it | 12 | 11–12 | 15.39 | 222.5 | 43.0 | 265.5 | 0.626 | 78.5° | +0.18 % |
| FL-A15 | offset study, e 15 mm | 2480 | 1°/step × 8 it | 12 | 11–12 | 17.53 | 284.7 | 50.4 | 335.1 | 0.603 | 80.1° | -1.13 % |
| FL-B60 | chord study, 60 mm | 2480 | 1°/step × 8 it | 12 | 11–12 | 13.75 | 196.0 | 23.4 | 219.4 | 0.640 | 81.9° | +1.77 % |
| FL-C5 | blade-count study, 5 blades | 2480 | 1°/step × 8 it | 12 | 11–12 | 15.55 | 225.1 | 60.5 | 285.6 | 0.591 | 83.6° | +1.27 % |
| FL-P33 | pivot study, 33 % chord | 2480 | 1°/step × 8 it | 9.5 | 8–9 | 14.30 | 213.8 | 26.9 | 240.7 | 0.619 | 85.9° | +1.92 % |
| FL-F2ext | design point (v21.1 speed) + time-step check; revs 1–9 at 1°/step × 8 it, revs 10–12 as listed | 2480 | 0.5°/step × 12 it | 12 | 11–12 | 15.27 | 217.3 | 43.2 | 260.5 | 0.630 | 79.9° | +0.80 % |
| FL-A2-2485 | v21.3 thrust point (A2), continued from F2ext | 2485 | 0.5°/step × 12 it | 15 | 14–15 | 15.62 | 223.2 | 44.0 | 267.2 | 0.636 | 79.3° | +0.28 % |
| FL-A2-2495 | v21.3 power point (A2), continued from F2ext | 2495 | 0.5°/step × 12 it | 15 | 14–15 | 15.75 | 225.8 | 44.6 | 270.3 | 0.636 | 79.4° | +0.16 % |
| FL-W3 | 3 m/s wind along the thrust axis (updraft case); power still rising, FM not meaningful in a freestream | 2480 | 1°/step × 8 it | 12 | 11–12 | 15.58 | 204.3 | 33.7 | 238.0 | 0.711 | 88.5° | +2.50 % |

## Design point for CAD v21.3 (A2)

The rotor geometry of v21.3 is unchanged from v21.1 (blades, R 110, chord 70, span 250, pivot 25 %, crank 25, rod 115.08, e 14), so the v21.1 mesh and UDF are used as they are.

- **Method.** A2_2485 and A2_2495 restart from the converged F2ext state (2480 rpm, 12 revolutions, 0.5°/step × 12 iterations) and continue for 3 revolutions at the new speed with the same settings; the first revolution after the switch is discarded and revolutions 14–15 are averaged. The time step is reset to 0.5° at the new speed. `journal/make_a2_runs.py` builds the run folders; `results/post_cyclo_switch.py` post-processes them.
- **Check.** The 10-step test `parts/A2_smoke` (2495 rpm): the rotor advances exactly 0.5° per step from 4320.000°, and the blade pitch error stays 0.000000° every step (`parts/A2_smoke/pitch_check.csv`). The force shows a one-step transient at the switch (second-order time scheme with a new step size) and settles within 2 steps.
- **A2_2485:** T2D 15.619 N → 3D 14.84 N at k_T 0.95 (band 14.06–15.62 N); P_aero 223.2 W + P_pitch 44.0 W; T/W at 535.7 g: 2.824 central, 2.676 at k_T 0.90.
- **A2_2495:** T2D 15.747 N → 3D 14.96 N at k_T 0.95 (band 14.17–15.75 N); P_aero 225.8 W + P_pitch 44.6 W; T/W at 535.7 g: 2.848 central, 2.698 at k_T 0.90.

## Files

| Folder | Content |
|---|---|
| `journal/` | set-up template, run builders (`make_parts.py`, `make_a2_runs.py`), check journals |
| `udf/` | `cyclo_motion.c` (motion + pitch check), `cyclo_motion_switch.c` (A2 speed switch) |
| `mesh/` | meshes (`.msh.gz`) and their parameter files (`.json`); `make_mesh_fluent.py` |
| `parts/<run>/` | per run: journals, `run_info.json`, force reports (`forces_partNN.out`, merged `cyclo_forces_<run>.out`), `pitch_check.csv`, `STATUS.txt` |
| `runs/F2_2480rpm_current_design/` | the first design-point run with tables, plots and flow pictures |
| `results/` | post-processing (`post_cyclo.py`, `merge_parts.py`), per-run `<run>_summary.json` and `<run>_cyclo_forces.csv`, figures (`report_figs/`), reports and `CFD_Code_Comparison_OpenFOAM_vs_Fluent.docx` |
| `scripts/` | report and figure builders (they use absolute paths on the original laptop, D:\CYCLOROTOR_CLAUDE) |

**Case and data files** (`.cas.h5` / `.dat.h5`, about 45 MB each, 3.2 GB in total) are not in git. Link: _to be added by the team (zip uploaded to Google Drive / OneDrive)_.
