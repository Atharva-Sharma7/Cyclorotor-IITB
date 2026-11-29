# Wind case 7: O+45

oblique: V(-cos45 t + sin45 n). Wind vector [-3.3344, 2.2095] m/s (146.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 16–17 averaged. Files: `forces.csv` (per step), `summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 23.653 N (2D × 0.25 m) |
| Force along n (lateral) | +13.904 N |
| Resultant, angle from t | 27.437 N, +30.45° |
| Axial force per step: mean / min / max / RMS | 23.65 / 6.78 / 40.10 / 8.43 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **22.47 N** (21.29–23.65 N); above 10 N |
| Torque about the rotor axis | 1.5851 N·m |
| Aero power / blade pitching power | 414.2 W / 52.9 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 701 W |
| Last-revolution change of the resultant \|F\| | +1.77 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +50.9 % / +82.1 % |

Axial force per revolution, last 10 revolutions (along t at 11.47°, 2D × 0.25 m; same revolution windows as post_cyclo.py, time-weighted; from `forces.csv`). Axial last-revolution change: **+2.66 %**. `thrust_per_rev.png` plots the resultant |F| per revolution, not the axial force.

| Revolution | Axial force along t (N) | Resultant \|F\| (N) |
|---|---|---|
| 8 | 20.954 | 23.984 |
| 9 | 21.423 | 24.570 |
| 10 | 22.482 | 25.559 |
| 11 | 21.469 | 25.158 |
| 12 | 22.786 | 26.580 |
| 13 | 22.727 | 26.713 |
| 14 | 24.216 | 27.967 |
| 15 | 22.134 | 26.176 |
| 16 | 23.343 | 27.196 |
| 17 | 23.963 | 27.679 |

**Settled by the team rule** (axial last-revolution change +2.66 %, at most 3 %). The case was extended from 12 to 17 revolutions (`part06.jou`, `part07.jou`: same settings as `part05.jou`, only file names changed); pitch check OK on all 6301 rows. Revolution-to-revolution scatter is still about ±4 %: revolutions 12–17 range 22.13–24.22 N axial, mean 23.20 N. The revolution 16–17 mean above (23.65 N, 3D 22.47 N) is therefore good to roughly ±1 N. The earlier 12-revolution result (22.13 N, 3D 21.02 N) was about 6 % low.

Mean force per blade over the last revolution (revolution 17; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 5.324 | 5.088 | 6.230 | +3.928 | 7.365 |
| 2 | 4.670 | 4.487 | 5.469 | +3.469 | 6.476 |
| 3 | 5.180 | 4.775 | 6.026 | +3.650 | 7.045 |
| 4 | 6.218 | 4.230 | 6.934 | +2.909 | 7.520 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND7_Op45_cas_dat.zip` (part01-07, snap1-4 of revolution 17 and the starting case; about 548 MB) in the Google Drive folder "CycloDrone wind Fluent - Pritesh": https://drive.google.com/drive/folders/1cg18i4_0CdXA1sZQrWHnr93gicQM-a5O . The originals are also kept on Pritesh’s SSD in `F:\wind\WIND7_Op45\`.
