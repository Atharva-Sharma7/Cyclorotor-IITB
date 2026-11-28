# CFD summary for the v21.3 task list (A2), 27 Nov 2026, updated 28 Nov

**Status: grid study done (28 Nov); `og_prod20` running.** The numbers fill in when each case ends. Set-up, scripts and decisions are in `cfd/rerun_v21_3/README.md`. All runs are OpenFOAM Foundation 14: 2D hover, 2284 rpm, e 14 mm, production settings unless stated, 6 ranks on the OpenFOAM laptop.

| Item | Case | State (28 Nov, 11:40 UTC = 17:10 IST) | Result |
|---|---|---|---|
| Grid study at one time step | `cyclo2d_og_gridcheck`: production mesh at the medium run's time step (maxCo 7.526), 8 revs | **Done** 28 Nov 11:30 UTC (17:00 IST): 8 revs, the log ends with "End", no FOAM warnings. Archived in `cyclo2d_og_gridcheck/` (history made with `tools/cfd/post_forces.py`) | Revs 7-8, `cfd/og_checks/compare_gridcheck.py`; the time steps agree within 1.7 % (3457 against 3516 steps per revolution). **Grid only** (medium against this run, r = 1.341 from 248,194 / 446,224 cells): thrust +0.23 %, two-grid index 0.9 % on the medium mesh, 1.6 % on the production mesh; **power +5.0 %**, index 18 % / 32 % (Fs 3, p = 2 assumed). **Time step only** (this run against the production re-run, same mesh): thrust −0.72 %, power −1.15 %. Neither run is cycle-converged at rev 8 (this run, rev 7 → 8: thrust +0.68 %, power +1.86 %), so the window still holds some start-up drift |
| Production to 20 revs | `cyclo2d_og_prod20`: restart of the production re-run at rev 12, to rev 20 | **Running** since 28 Nov 11:30 UTC (17:00 IST), from rev 12. About 17.7k steps (revs 13-20 at production's step count); at the grid check's 2.7-3.2 s per step that is 15-19 h, so done 29 Nov about 07:30-11:30 IST (target 30 Nov 10:00) | *pending*: thrust and power per revolution, revs 11-20; drift per revolution |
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
- **Production run.** Production drifts at revs 9-12 (thrust +0.2-0.6 %/rev, power +0.6-1.1 %/rev). `og_prod20` shows whether that settles by rev 20.

**Interruptions.** WSL stopped the distribution three times on 27 Nov: at 11:56, 13:10 and 13:14 UTC (memory; see the README). The CFD was also paused while CalculiX ran, because both are limited by the laptop's memory bandwidth (`cfd/rerun_v21_3/pause_cfd_for_fe.sh`): 13:58-15:20 and 15:44-16:30 UTC on 27 Nov, 2 h 8 min in all. Pauses do not change the results, only the finish time. Once the CalculiX runs ended, the grid check ran at 2.7-3.3 s per step (the 5.0-5.6 s measured on 27 Nov included the pauses and the memory-bandwidth contention), so it finished on 28 Nov at 17:00 IST, half a day earlier than estimated here on 27 Nov. Expected finish of `og_prod20`, if nothing interrupts: 29 Nov about 07:30-11:30 IST. The rod case's last revolution is no longer queued; after `og_prod20` the laptop runs the cross-pin FE (CAD v21.3 item 17, `tools/fea/rerun_2026_11_26/crank_pin_insert/build_crank_xpin.py`) and no more CFD.
