# CFD summary for the v21.3 task list (A2), 27 Nov 2026

**Status: runs in progress.** The numbers fill in when each case ends. Set-up, scripts and decisions are in `cfd/rerun_v21_3/README.md`. All runs are OpenFOAM Foundation 14: 2D hover, 2284 rpm, e 14 mm, production settings unless stated, 6 ranks on the OpenFOAM laptop.

| Item | Case | State (27 Nov, 14:00 UTC) | Result |
|---|---|---|---|
| Grid study at one time step | `cyclo2d_og_gridcheck`: production mesh at the medium run's time step (maxCo 7.526), 8 revs | Running from rev 0.56. About 26k steps left, about 26 h alone | *pending*: thrust and power over revs 7-8 against `cyclo2d_og_medium`, grid index |
| Production to 20 revs | `cyclo2d_og_prod20`: restart of the production re-run at rev 12, to rev 20 | Queued after the grid study. About 17.8k steps, about 18 h | *pending*: thrust and power per revolution, revs 11-20; drift per revolution |
| Rod 113.5 mm | `cyclo2d_og_rod1135` | Archived to rev 11 (`cyclo2d_og_rod1135/`). The last revolution is queued third | **5.7-8.0 % less thrust and 5.2-7.9 % more power** than production over the same revolutions. Fails the +5 % gate: rods stay 115.08 mm, checklist item 15 closed as "no change" |

**Why the grid study is not "og_medium at the production time step".** The production time step is Courant-limited (mean 1.183e-5 s, 4-20 µs within a revolution), not fixed. On the medium mesh:
- replaying that step diverged in 12 steps;
- raising maxCo to 26.9 gave Courant spikes up to 162 and a mean step of 4.3e-6 s.

The production mesh run at the medium step (`og_gridcheck`) separates grid and time step in the same way. See `cfd/rerun_v21_3/README.md` §1.

**What these replace in the report.**
- **Grid study.** The 25 Nov grid comparison (medium vs production, revs 7-8: thrust −0.65 %, power +3.69 %) mixes grid and time step: the medium run used 0.627 × the production step. `og_gridcheck` gives the grid-only difference; `cfd/og_checks/compare_runs.py` computes it over the same revolutions.
- **Production run.** Production drifts at revs 9-12 (thrust +0.2-0.6 %/rev, power +0.6-1.1 %/rev). `og_prod20` shows whether that settles by rev 20.

**Interruptions.** WSL stopped the distribution three times on 27 Nov: at 11:56, 13:10 and 13:14 UTC (memory; see the README). The CFD has also been paused while the CalculiX runs use the memory bandwidth, from 13:58 UTC, for at most 6 h (`cfd/rerun_v21_3/pause_cfd_for_fe.sh`).
