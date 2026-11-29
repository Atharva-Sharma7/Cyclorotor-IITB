# CFD summary for the v21.3 task list (A2), 27 Nov 2026, updated 29 Nov

**Status: all A2 runs done** (grid study 28 Nov, `og_prod20` 29 Nov); the wind cases and the 2495 rpm hover ran on Atharva's laptop (section at the end). Set-up, scripts and decisions are in `cfd/rerun_v21_3/README.md`. All runs are OpenFOAM Foundation 14: 2D hover, 2284 rpm, e 14 mm, production settings unless stated, 6 ranks on the OpenFOAM laptop.

| Item | Case | State (29 Nov, 03:30 UTC = 09:00 IST) | Result |
|---|---|---|---|
| Grid study at one time step | `cyclo2d_og_gridcheck`: production mesh at the medium run's time step (maxCo 7.526), 8 revs | **Done** 28 Nov 11:30 UTC (17:00 IST): 8 revs, the log ends with "End", no FOAM warnings. Archived in `cyclo2d_og_gridcheck/` (history made with `tools/cfd/post_forces.py`) | Revs 7-8, `cfd/og_checks/compare_gridcheck.py`; the time steps agree within 1.7 % (3457 against 3516 steps per revolution). **Grid only** (medium against this run, r = 1.341 from 248,194 / 446,224 cells): thrust +0.23 %, two-grid index 0.9 % on the medium mesh, 1.6 % on the production mesh; **power +5.0 %**, index 18 % / 32 % (Fs 3, p = 2 assumed). **Time step only** (this run against the production re-run, same mesh): thrust −0.72 %, power −1.15 %. Neither run is cycle-converged at rev 8 (this run, rev 7 → 8: thrust +0.68 %, power +1.86 %), so the window still holds some start-up drift |
| Production to 20 revs | `cyclo2d_og_prod20`: restart of the production re-run at rev 12, to rev 20 | **Done** 29 Nov 03:22 UTC (08:52 IST): revs 12 → 20, about 18,000 steps at 3.0-3.2 s per step, the log ends with "End", no FOAM warnings. Archived in `cyclo2d_og_prod20/` (history made with `tools/cfd/post_forces.py` as `history_prod20.csv`; the revolution table is in `revs_9_20.txt`) | Time-weighted revolution means (revs 9-12 from the production re-run): thrust 12.90, 12.97, 13.02, 13.05 N (revs 9-12), then 13.07, 13.25, 13.32, 13.26, 13.37, 13.28, 13.19, 13.18 N (revs 13-20); power 205.7 → 210.8 W (revs 9-12), then 213.0, 216.1, 217.0, 217.0, 216.9, 215.1, 213.7, 212.4 W. **The drift stops:** over revs 13-20 the linear trend is thrust +0.04 %/rev and power −0.12 %/rev, and the revolution means scatter by 0.70 % (thrust) and 0.88 % (power) (standard deviation). Revs 13-20 mean: **13.24 N, 215.2 W**, i.e. +1.6 % and +2.3 % on the revs 11-12 values used so far (13.04 N, 210.2 W); revs 19-20: 13.19 N, 213.0 W (+1.2 %, +1.3 %). Thrust direction 9-10.5° from +x |
| Rod 113.5 mm | `cyclo2d_og_rod1135` | Archived to rev 11 (`cyclo2d_og_rod1135/`). The last revolution was dropped from the queue on 27 Nov (Atharva's decision; the result below does not need it) | **5.7-8.0 % less thrust and 5.2-7.9 % more power** than production over the same revolutions. Fails the +5 % gate: rods stay 115.08 mm, checklist item 15 closed as "no change" |

**Why the grid study is not "og_medium at the production time step".** The production time step is Courant-limited (mean 1.183e-5 s, 4-20 µs within a revolution), not fixed. On the medium mesh:
- replaying that step diverged in 12 steps;
- raising maxCo to 26.9 gave Courant spikes up to 162 and a mean step of 4.3e-6 s.

The production mesh run at the medium step (`og_gridcheck`) separates grid and time step in the same way. See `cfd/rerun_v21_3/README.md` §1.

**What these replace in the report.**
- **Grid study.** The 25 Nov grid comparison (medium against production, revs 7-8: thrust −0.65 %, power +3.69 %) mixed grid and time step: the medium run used 0.627 × the production step. `og_gridcheck` splits them (`cfd/og_checks/compare_gridcheck.py`, the same revolutions and definitions as `compare_runs.py`):
  - the grid alone (medium against production mesh at the same step): thrust +0.23 %, power +5.0 %;
  - the smaller step alone (production mesh): thrust −0.72 %, power −1.15 %;
  - together (medium against the production re-run): thrust −0.49 %, power +3.81 %. The two effects partly cancelled in the 25 Nov number.
  
  So the thrust is grid-converged to about 1.6 % (two-grid index on the production mesh). The full input power is not: the production mesh gives about 5 % less power than the medium mesh, and the two-grid index is 32 % (Fs = 3, which is conservative for two grids; p = 2 assumed, not measured). For the report: thrust keeps its grid band; the power needs a grid band of about +5 % (medium against production) at least.
- **Production run.** Production drifted at revs 9-12 (thrust +0.2-0.6 %/rev, power +0.6-1.1 %/rev). `og_prod20` shows it settles: revs 13-20 have no trend (+0.04 / −0.12 %/rev) and scatter by about ±0.7 % (thrust) and ±0.9 % (power) from revolution to revolution. The settled values (revs 13-20 mean, 2D, ×250 span) are 13.24 N and 215.2 W, 1.6 % and 2.3 % above the revs 11-12 values. For the report: either use the revs 13-20 mean, or keep revs 11-12 and state the +1.6 % / +2.3 % settling difference. The statistics line of U_num (0.47 % / 0.79 %, last 4 revs of the re-run) can now come from revs 13-20: standard error of the 8 revolution means 0.25 % (thrust) and 0.31 % (power).

**Interruptions.** WSL stopped the distribution three times on 27 Nov: at 11:56, 13:10 and 13:14 UTC (memory; see the README). The CFD was also paused while CalculiX ran, because both are limited by the laptop's memory bandwidth (`cfd/rerun_v21_3/pause_cfd_for_fe.sh`): 13:58-15:20 and 15:44-16:30 UTC on 27 Nov, 2 h 8 min in all. Pauses do not change the results, only the finish time. Once the CalculiX runs ended, the grid check ran at 2.7-3.3 s per step (the 5.0-5.6 s measured on 27 Nov included the pauses and the memory-bandwidth contention), so it finished on 28 Nov at 17:00 IST, half a day earlier than estimated here on 27 Nov. `og_prod20` ran without interruption and finished on 29 Nov at 08:52 IST. The rod case's last revolution is no longer queued, so the CFD supervisor now idles and can be stopped. Since 08:56 IST the laptop runs the cross-pin FE (CAD v21.3 items 17 / 17b, `tools/fea/rerun_2026_11_26/crank_pin_insert/build_crank_xpin.py`); no more CFD is planned here.

**Wind cases and the 2495 rpm hover** (OpenFOAM 14 on Atharva's laptop; branch `cfd-xwind-v21_3`, numbers from `cfd/farm/results/post_OF1_OF2.txt`, made by `cfd/farm/post_wind_of.py` with `tools/cfd/post_forces.py`; commit c19eab0). Revs 11-12, time-weighted, component along the 11.47° thrust axis, 2D ×250 span:

| Case | Wind | Axial thrust | Power | Against `og_2495` |
|---|---|---|---|---|
| `cyclo2d_og_2495` (8 MPI ranks) | none (still air), 2495 rpm | 15.61 N (direction 9.4°, still turning towards 11.47°) | 273.0 W | reference; last revolution −1.0 %, settled |
| `cyclo2d_og_2495_xw4m`, OF-2 (6 ranks) | 4 m/s along −x, with the wake (climb-like) | 14.96 N | 291.9 W | thrust −4.2 %, power +6.9 % (revs 7-12: −4.4 %, +7.8 %) |
| `cyclo2d_og_2495_xw4p`, OF-1 (6 ranks) | 4 m/s along +x, against the wake (descent-like) | 8.98 N; unsteady, 7.4-11.5 N over revs 7-12 | 241.4 W | thrust −42 %, power −12 % (revs 7-12: −38 %, −22.5 %) |

- The wind in both cases is about 11.5° off the thrust axis: near-axial, not crosswind (relabelled in 1d9a184). The Fluent crosswind cases C±4 have no OpenFOAM twin and are reported as Fluent-only; OF-2 pairs roughly with Fluent WIND2_H4.
- Two-code hover check: `og_2495` 15.61 N against Fluent WIND0_HOVER 15.676 N, −0.4 %.
- rpm scaling check: the production re-run at 2284 rpm scaled to 2495 rpm (thrust × n², power × n³) gives 15.54 N and 274.1 W, within 0.5 % (axial thrust) and 0.4 % (power) of `og_2495`.
- The OF-2 difference (−4.2 %) is larger than the unmeasured effect of 8 against 6 MPI ranks (expected well under 1 %), so it is read as a real, small wind effect.

**Two-code check of OF-1, the descent-like case (29 Nov).** Source: branch `fluent-wind-v21_3` at 62304a2, `fluent/wind/4m/COMPARISON.md`. The Fluent run was set up to match OF-1:
- wind along +x;
- inlet/outlet split across +x;
- 2-revolution ramp;
- inlet k 0.1239 and ω 918.1.

| Run | Axial thrust, revs 11-12 (2D) | Against own hover | Force direction | Behaviour |
|---|---|---|---|---|
| Fluent, matched | 9.72 N | −38.0 % (hover 15.676 N) | −22° to +36° | Oscillating; last revolution +62 % |
| OpenFOAM OF-1 | 8.98 N | −42.4 % | −20° to +41° | Oscillating |

- **Agreement:** on the same set-up the two codes agree on a large, oscillating thrust loss.
- **Fluent case 4 (T4):** a second flow state. Its set-up differs in four ways:
  - wind exactly along the thrust axis (11.5° from OF-1's +x);
  - 1-revolution ramp;
  - inlet turbulence of 1 % with viscosity ratio 10;
  - Fluent's default starting field.

  There the wake rolls up into a vortex pair about 1 m ahead of the rotor. Thrust is +3 % at revs 11-12 and +27.2 % at revs 16-17, still rising. Which of the four differences selects the state was not tested.
- **Boundary conditions:** this session compared the set-ups on 29 Nov. The two codes' boundary conditions act the same on the upwind half: none of OF-1's 58 upwind faces has outflow, so OpenFOAM's `freestreamVelocity` holds the inflow there as Fluent's velocity inlet does. The inlet-half static pressure is about 8.9 Pa in OF-1, 13.7 Pa in the matched run and 15.5 Pa in case 4. These follow each run's thrust and do not explain the difference.
- **For the report:** descent-like 4 m/s, V/v_h ≈ 0.36. The lead value is −38 to −42 % (two codes); the state is sensitive to set-up, up to +27 %. It is the 2D analogue of the vortex-ring state. Even at −42 %, T/W stays at about 1.5-1.6 (2.628 and 2.82 × 0.58: a 2D relative change applied to the whole vehicle). The drive check keeps case 4's 515 W, the higher power.

**Numerical uncertainty, v21.3 update (29 Nov; `unum_v21_3.txt`).** The 25 Nov U_num (thrust 4.86 %, power 24.2 %; `docs/research/CFD_results_v18.md` §4) is recomputed with the v21.3 runs:
- statistics: standard error of the 8 revolution means of `og_prod20` revs 13-20, thrust 0.25 %, power 0.31 % (was 0.47 / 0.79 %, last 4 revs of the re-run);
- grid alone: two-grid index on the production mesh from `og_gridcheck` against `og_medium`, revs 7-8, thrust 1.56 %, power 32.3 % (the 25 Nov line, 4.40 / 24.1 %, mixed grid and time step);
- time step and outer iterations, now at the same revolutions: `og_dtcheck` and `og_outer6` revs 13-14 against `og_prod20` revs 13-14, thrust +0.11 % and 0.00 %, power −0.53 % and −0.73 %. The 25 Nov lines (1.66 / 1.14 % thrust) compared rev 14 with revs 11-12, so they mostly measured the drift that `og_prod20` has now shown.
- **U_num = RSS: thrust 1.58 %, power 32.3 %.** The thrust index rests on a drifting window (revs 7-8: the grid difference is −1.3 % at rev 7 and +1.8 % at rev 8), so 1.6 % is what two grids allow. The power result means the production mesh reads about 5 % low against the medium mesh; the index (Fs = 3, p = 2 assumed) is conservative, but the 8.1 % power allowance in the band does not cover the measured grid effect.
