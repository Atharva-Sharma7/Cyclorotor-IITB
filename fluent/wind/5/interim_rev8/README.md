# Case 5 (C+4, WIND5_Cp4): interim force files at revolution 8

Copied from `E:\wind\WIND5_Cp4` on Jeet's laptop at 16:04, 28 Nov 2026, while the run continued (part 4 of 5). Akshat asked for these at the rev-8 check.

- `forces_part01.out`: steps 1-900. `forces_part02.out`: steps 901-1800. `forces_part03.out`: steps 1801-2700.
- Columns: time step, flow time, fx/fy/mz for blades 1-4, fx-tot, fy-tot, mz-tot (per unit span, mesh axes).

Mean force per revolution (4-blade total, N/m):

| rev | Fx | Fy | \|F\| | change |
|---|---|---|---|---|
| 1 | 27.3 | 48.8 | 56.0 | |
| 2 | 67.9 | 21.7 | 71.3 | |
| 3 | 64.1 | 41.6 | 76.4 | |
| 4 | 78.2 | 57.5 | 97.1 | +27 % |
| 5 | 84.6 | 66.7 | 107.7 | +10.9 % |
| 6 | 93.0 | 75.2 | 119.6 | +11.0 % |
| 7 | 101.2 | 78.4 | 128.0 | +7.1 % |
| 8 | 107.9 | 85.7 | 137.8 | +7.7 % |

Checks at rev 8: pitch_check max error 0.000000 deg over 2884 steps, TE-to-pivot 0.05250 m (max deviation 1.2e-7 m), no NaN. Outlet reversed flow is 1-2 faces (1.7-3.4 %) and not growing.

Interim data only. The final `forces.csv` and `summary.md` follow when the run completes.
