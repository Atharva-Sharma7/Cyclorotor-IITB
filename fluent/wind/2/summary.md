# Wind case 2: H4

headwind: -V t. Wind vector [-3.9201, -0.7954] m/s (191.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 13.179 N (2D × 0.25 m) |
| Force along n (lateral) | -1.677 N |
| Resultant, angle from t | 13.285 N, -7.25° |
| Axial force per step: mean / min / max / RMS | 13.18 / 6.02 / 19.10 / 3.24 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **12.52 N** (11.86–13.18 N); above 10 N |
| Torque about the rotor axis | 0.7729 N·m |
| Aero power / blade pitching power | 201.9 W / 39.9 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 363 W |
| Last-revolution change of the resultant \|F\| | -0.24 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | -15.9 % / -11.2 % |

Axial force per revolution, last 5 revolutions (along t at 11.47°, 2D × 0.25 m; same revolution windows as post_cyclo.py, time-weighted; from `forces.csv`). Axial last-revolution change: **-0.42 %**. `thrust_per_rev.png` plots the resultant |F| per revolution, not the axial force.

| Revolution | Axial force along t (N) | Resultant \|F\| (N) |
|---|---|---|
| 8 | 13.102 | 13.213 |
| 9 | 13.109 | 13.198 |
| 10 | 13.207 | 13.296 |
| 11 | 13.214 | 13.308 |
| 12 | 13.158 | 13.277 |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 3.354 | 0.423 | 3.371 | -0.252 | 3.380 |
| 2 | 3.334 | 0.426 | 3.352 | -0.246 | 3.361 |
| 3 | 3.291 | 0.355 | 3.296 | -0.307 | 3.310 |
| 4 | 3.449 | 0.119 | 3.403 | -0.569 | 3.451 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND2_H4_cas_dat.zip` (part01-05, snap1-4 and the starting case; about 450 MB) in the Google Drive folder "CycloDrone wind Fluent - Pritesh": https://drive.google.com/drive/folders/1cg18i4_0CdXA1sZQrWHnr93gicQM-a5O . The originals are also kept on Pritesh’s SSD in `F:\wind\WIND2_H4\`.
