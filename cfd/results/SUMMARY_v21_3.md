# CFD summary for the v21.3 task list (A2), 27 Nov 2026

**Status: runs in progress.** The numbers fill in when each case ends. Set-up, scripts and decisions are in `cfd/rerun_v21_3/README.md`. All runs are OpenFOAM Foundation 14: 2D hover, 2284 rpm, e 14 mm, production settings unless stated, 6 ranks on the OpenFOAM laptop.

| Item | Case | State (27 Nov, 16:48 UTC = 22:18 IST) | Result |
|---|---|---|---|
| Grid study at one time step | `cyclo2d_og_gridcheck`: production mesh at the medium run's time step (maxCo 7.526), 8 revs | Running, at rev 1.27 of 8. About 21.4k steps left: production's steps per revolution (751, 1470, 1971, then about 2200 from rev 4) times 1.52, the ratio measured on this run. At the measured 5.0-5.6 s per step that is 30-35 h | *pending*: thrust and power over revs 7-8 against `cyclo2d_og_medium`, grid index |
| Production to 20 revs | `cyclo2d_og_prod20`: restart of the production re-run at rev 12, to rev 20 | Queued after the grid study. About 17.7k steps (revs 13-20 at production's step count); 17-25 h at 3.4-5.0 s per step | *pending*: thrust and power per revolution, revs 11-20; drift per revolution |
| Rod 113.5 mm | `cyclo2d_og_rod1135` | Archived to rev 11 (`cyclo2d_og_rod1135/`). The last revolution was dropped from the queue on 27 Nov (Atharva's decision; the result below does not need it) | **5.7-8.0 % less thrust and 5.2-7.9 % more power** than production over the same revolutions. Fails the +5 % gate: rods stay 115.08 mm, checklist item 15 closed as "no change" |

**Why the grid study is not "og_medium at the production time step".** The production time step is Courant-limited (mean 1.183e-5 s, 4-20 µs within a revolution), not fixed. On the medium mesh:
- replaying that step diverged in 12 steps;
- raising maxCo to 26.9 gave Courant spikes up to 162 and a mean step of 4.3e-6 s.

The production mesh run at the medium step (`og_gridcheck`) separates grid and time step in the same way. See `cfd/rerun_v21_3/README.md` §1.

**What these replace in the report.**
- **Grid study.** The 25 Nov grid comparison (medium vs production, revs 7-8: thrust −0.65 %, power +3.69 %) mixes grid and time step: the medium run used 0.627 × the production step. `og_gridcheck` gives the grid-only difference; `cfd/og_checks/compare_runs.py` computes it over the same revolutions.
- **Production run.** Production drifts at revs 9-12 (thrust +0.2-0.6 %/rev, power +0.6-1.1 %/rev). `og_prod20` shows whether that settles by rev 20.

**Interruptions.** WSL stopped the distribution three times on 27 Nov: at 11:56, 13:10 and 13:14 UTC (memory; see the README). The CFD was also paused while CalculiX ran, because both are limited by the laptop's memory bandwidth (`cfd/rerun_v21_3/pause_cfd_for_fe.sh`): 13:58-15:20 and 15:44-16:30 UTC on 27 Nov, 2 h 8 min in all. Pauses do not change the results, only the finish time. Expected finish, if nothing else interrupts (IST): grid study 29 Nov 04:00-09:30, then `og_prod20` 29 Nov 21:00 to 30 Nov 10:00, The rod case's last revolution is no longer queued. The earlier estimate in this file assumed 4 s per step.
