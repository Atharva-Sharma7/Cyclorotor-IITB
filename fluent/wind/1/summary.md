# Wind case 1: H2

headwind: air moves against the thrust, -V t. Wind vector [-1.9601, -0.3977] m/s (191.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 13.937 N (2D × 0.25 m) |
| Force along n (lateral) | -1.138 N |
| Resultant, angle from t | 13.983 N, -4.67° |
| Axial force per step: mean / min / max / RMS | 13.94 / 6.21 / 20.94 / 3.93 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **13.24 N** (12.54–13.94 N); above 10 N |
| Torque about the rotor axis | 0.7780 N·m |
| Aero power / blade pitching power | 203.3 W / 42.3 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 368 W |
| Last-revolution change of the resultant \|F\| | -1.24 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | -11.1 % / -10.6 % |

Axial force per revolution, last 5 revolutions (along t at 11.47°, 2D × 0.25 m; same revolution windows as post_cyclo.py, time-weighted; from `forces.csv`). Axial last-revolution change: **-1.22 %**. `thrust_per_rev.png` plots the resultant |F| per revolution, not the axial force.

| Revolution | Axial force along t (N) | Resultant \|F\| (N) |
|---|---|---|
| 8 | 13.816 | 13.862 |
| 9 | 14.011 | 14.066 |
| 10 | 13.898 | 13.938 |
| 11 | 14.031 | 14.079 |
| 12 | 13.860 | 13.904 |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 3.645 | 0.527 | 3.677 | -0.209 | 3.683 |
| 2 | 3.560 | 0.615 | 3.612 | -0.105 | 3.613 |
| 3 | 3.378 | 0.576 | 3.425 | -0.108 | 3.426 |
| 4 | 3.400 | 0.422 | 3.416 | -0.263 | 3.426 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND1_H2_cas_dat.zip` (part01-05, snap1-4 and the starting case; about 450 MB) in the Google Drive folder "CycloDrone wind Fluent - Pritesh": https://drive.google.com/drive/folders/1cg18i4_0CdXA1sZQrWHnr93gicQM-a5O . The originals are also kept on Pritesh’s SSD in `F:\wind\WIND1_H2\`.
