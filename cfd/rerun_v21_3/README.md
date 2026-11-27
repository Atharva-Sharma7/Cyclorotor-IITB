# CFD runs for the v21.3 task list (A2), 27 Nov 2026

Task A2 of `TASKS_OPENFOAM_FRIEND.md` (and roadmap item V1 in `docs/report/roadmap_decisions_2026-11-27.md`):
1. a grid study in which grid and time step are no longer mixed;
2. the production run extended to 20 revolutions, to settle the power drift;
3. the 113.5 mm rod case, if it has finished.

All runs are on the OpenFOAM laptop (WSL Ubuntu, OpenFOAM Foundation 14, 6 ranks), with the production settings unless stated.

## 1. Grid study at one time step

**Why the planned run was changed.** The plan was "`og_medium` (446k cells) with the production run's fixed time step". The production run has no fixed time step: it is Courant-limited (maxCo 12). Over revs 9-12 its step averages 1.183e-5 s and varies from about 4 to 20 µs within each revolution (`prod_dt_history.txt`, taken from its log). Two ways of giving the medium mesh that step were tried on 27 Nov, as restarts from the medium run's rev-8 state:

| Attempt | Result |
|---|---|
| `adjustTimeStep no`, with the production dt(t) replayed by the `setTimeStep` function object | Diverged after 12 steps: max Courant 21 → 27 → 83 → 364 → 6348 |
| Adaptive, with maxCo raised from 17 to 26.9 (so that the *mean* step would match production's) | Courant spikes up to 162. The step was cut to a mean of 4.3e-6 s over the first 45 steps, *smaller* than the medium run's own 7.5e-6 s |

So the medium mesh cannot run at the production step. Its finer cells need the Courant control to ride through local spikes, and its own run cut the step to 2e-7 s at times.

**What runs instead:** `cyclo2d_og_gridcheck` (case `cfd/og_gridcheck`, staged on 26 Nov). It is the production (coarse) mesh run with the medium case's dictionaries but maxCo 7.526 = 12 × 2205.5 / 3516.5. That is the ratio of production to medium steps per revolution, so it runs at the medium run's time step. Comparing its revs 7-8 with `cyclo2d_og_medium` gives the grid effect at an equal time step. That is the same separation of grid and time step the task asked for, done from the other side.

The `cyclo2d_og_medium_dtprod` case of the first attempt was dropped. Its staging code stays in `stage_a2.sh` for the record.

## 2. Production run to 20 revolutions

`cyclo2d_og_prod20` is the production re-run (`cyclo2d_prod`) restarted from its rev-12 state (t = 0.3152364273 s) and run to rev 20 (endTime 0.5253940455 s), with unchanged settings.
- **Motion tables.** The production tables end at 13.0 revolutions. `make_tables.py` re-runs the unchanged generator `tools/cfd/make_cyclo2d.py` (production options, `--revs 21`) with the mesher stubbed out, and keeps only `constant/dynamicMeshDict`.
- **Check of the new tables.** `compare_tables.py` compares the new and old tables over the overlap. The largest difference is 5.9e-4° in pitch and 2.3e-5° in rotation, against the 2e-4° accepted for the dtcheck/outer6 restarts. All non-table lines are identical. The medium case's tables are byte-identical to production's.

## 3. Rod 113.5 mm

`cyclo2d_og_rod1135` reached rev 11.2 before WSL stopped on 27 Nov (11:56 UTC). The archived result to rev 11 is in `../results/cyclo2d_og_rod1135/`: 5.7-8.0 % less thrust and 5.2-7.9 % more power than production over the same revolutions. It failed the +5 % gate, so the rods stay 115.08 mm and checklist item 15 is closed as "no change". Its last revolution runs after the two runs above, for completeness only.

## Scripts

| File | Use |
|---|---|
| `supervise_a2.sh` | Queue: runs the cases one after another, restart-safe from latestTime. Each case needs a `READY` file. A force segment left by an aborted attempt at the same restart time is moved to `postProcessing_superseded/`. Status in `$FOAM_RUN/a2_v21_3.status` |
| `stage_a2.sh` | Stages `cyclo2d_og_prod20` (and the dropped `_medium_dtprod`) as restarts of finished runs, with checks |
| `make_tables.py`, `compare_tables.py` | Motion tables for longer runs, and their check |
| `prod_dt_history.txt` | Time-step history of the production re-run (start time of each step, deltaT), from its log |

**Start or resume** (WSL; keep one `wsl.exe` session open, otherwise WSL stops the distro and the run):
```
R=$FOAM_RUN; sed 's/\r$//' supervise_a2.sh > $R/supervise_a2.sh
CASES="cyclo2d_og_gridcheck cyclo2d_og_prod20 cyclo2d_og_rod1135" setsid nohup bash $R/supervise_a2.sh >/dev/null 2>&1 &
```

**Post-processing:** `python -E tools/cfd/post_forces.py <case>` (thrust and full input power per revolution, including the blade pitching work), then `cfd/og_checks/compare_runs.py` for the grid comparison over matching revolution windows. The summary goes to `cfd/results/SUMMARY_v21_3.md`.

**Interruptions on 27 Nov.** WSL stopped the distro at 11:56, 13:10 and 13:14 UTC:
- the first was an orphaned 4.6 GB CalculiX job from a deleted session;
- the second and third came from memory pressure after a 7 GB CalculiX job, which the kernel had killed.

The CalculiX runner now caps ccx at 4.5 GB of virtual memory (`tools/fea/rerun_2026_11_26/run_fe_v21_3.sh`).
