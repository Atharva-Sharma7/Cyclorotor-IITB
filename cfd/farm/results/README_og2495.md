# og_2495: still-air hover reference at 2495 rpm (OpenFOAM, Atharva's laptop)

Run 28 Nov 19:21 – 29 Nov 04:14 IST, 12 revolutions, 24219 steps, 8 MPI ranks (OF-1/OF-2 used 6; OpenMPI here allows 8 physical cores). Same mesh (md5 0e2c49064d969ee91ce2a8e1dd552eb8) and case files as `cfd/og_2495`. No errors in the log; max Courant about 11.9 (adaptive step, maxCo 12).

Pack: `cyclo2d_og_2495__Atharva-Windows__20261128T2346Z.tar.gz` (the timestamp is the UTC pack time, written by farm.sh; 23:46 UTC = 05:16 IST).

**Quote the time-weighted values in `post_OF1_OF2.txt` (c19eab0), not this table.** The table below is the quick sample mean from `revmeans.py`; with the adaptive time step it over-weights small-step azimuths and reads about 1.7 % high.

Sample means from `revmeans.py` (unit span 0.001 m; ×250 gives the 0.25 m 2D force), axial = along the hover thrust axis at 11.47° from +x:

| Rev | Fx | Fy | Axial | Axial ×250 (N) | Angle from +x |
|---|---|---|---|---|---|
| 9 | 0.06179 | 0.00875 | 0.06229 | 15.57 | 8.06° |
| 10 | 0.06218 | 0.01063 | 0.06305 | 15.76 | 9.70° |
| 11 | 0.06289 | 0.01095 | 0.06381 | 15.95 | 9.87° |
| 12 | 0.06207 | 0.01211 | 0.06324 | 15.81 | 11.04° |

- Time-weighted (post_wind_of.py): revolutions 11–12 axial **15.61 N** (2D × 0.25 m), power 273.0 W; last revolution −1.0 % axial, −0.05 % power, settled. (Sample mean: 15.88 N.)
- Against the Fluent hover case WIND0_HOVER (15.676 N axial, 2495 rpm): **−0.4 %**.
- The force angle drifts from 8° to 11° over revolutions 9–12, towards the 11.47° thrust axis. The axial value is flat.
- Δ % for OF-1/OF-2 against this reference: Atharv, `post_wind_of.py`.
