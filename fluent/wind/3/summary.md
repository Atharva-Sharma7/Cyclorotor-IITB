# Wind case 3: T2

tailwind: air moves along the thrust, into the wake, +V t. Wind vector [1.9601, 0.3977] m/s (11.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND3_T2_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 16.024 N (2D × 0.25 m) |
| Force along n (lateral) | -1.692 N |
| Resultant, angle from t | 16.113 N, -6.03° |
| Axial force per step: mean / min / max / RMS | 16.02 / 5.52 / 23.60 / 4.88 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **15.22 N** (14.42–16.02 N); above 10 N |
| Torque about the rotor axis | 0.8446 N·m |
| Aero power / blade pitching power | 220.7 W / 35.6 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 384 W |
| Last-revolution change: axial (thrust) / resultant abs(F) | **-1.06 %** / -1.30 % |

Per-revolution means, last 5 revolutions (2D × 0.25 m):

| Revolution | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|
| Axial (thrust), N | 16.18 | 16.18 | 16.25 | 16.11 | 15.94 |
| Lateral, N | -2.21 | -1.66 | -1.96 | -1.99 | -1.40 |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +2.2 % / -3.0 % |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 4.013 | 0.680 | 4.068 | -0.131 | 4.070 |
| 2 | 4.110 | 0.555 | 4.138 | -0.274 | 4.147 |
| 3 | 3.940 | 0.800 | 4.020 | +0.000 | 4.020 |
| 4 | 4.054 | 0.293 | 4.031 | -0.519 | 4.064 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND3_T2_cas_dat.zip` (part01-05, snap1-4 and the starting case; about 463 MB) in the Google Drive folder "CycloDrone wind Fluent - Akshat": https://drive.google.com/drive/folders/13yPjytvmarTlPmhQ7xlS2k_lB9cA424W . The originals are also kept on Akshat’s laptop in `D:\CYCLOROTOR_CLAUDE\fluent\wind\3\`.
