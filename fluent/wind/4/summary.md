# Wind case 4: T4

tailwind: +V t. Wind vector [3.9201, 0.7954] m/s (11.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 16–17 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND4_T4_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 19.937 N (2D × 0.25 m) |
| Force along n (lateral) | +2.182 N |
| Resultant, angle from t | 20.056 N, +6.25° |
| Axial force per step: mean / min / max / RMS | 19.94 / 7.42 / 32.38 / 6.48 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **18.94 N** (17.94–19.94 N); above 10 N |
| Torque about the rotor axis | 1.1331 N·m |
| Aero power / blade pitching power | 296.0 W / 47.4 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 515 W |
| Last-revolution change: axial (thrust) / resultant abs(F) | **+2.21 %** / +2.91 % |

Per-revolution means, last 5 revolutions (2D × 0.25 m):

| Revolution | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|
| Axial (thrust), N | 18.09 | 18.75 | 19.15 | 19.72 | 20.15 |
| Lateral, N | -1.82 | -0.92 | +0.46 | +1.52 | +2.85 |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +27.2 % / +30.2 % |

Mean force per blade over the last revolution (revolution 17; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 4.810 | 1.742 | 5.061 | +0.751 | 5.116 |
| 2 | 4.979 | 1.522 | 5.182 | +0.502 | 5.206 |
| 3 | 4.976 | 2.168 | 5.308 | +1.135 | 5.428 |
| 4 | 4.932 | 1.844 | 5.200 | +0.826 | 5.265 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND4_T4_cas_dat.zip` (part01-07, snap1-4 of revolution 17 and the starting case; about 564 MB) in the Google Drive folder "CycloDrone wind Fluent - Akshat": https://drive.google.com/drive/folders/13yPjytvmarTlPmhQ7xlS2k_lB9cA424W . The originals are also kept on Akshat’s laptop in `D:\CYCLOROTOR_CLAUDE\fluent\wind\4\`.
