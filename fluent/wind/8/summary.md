# Wind case 8: O-45

oblique: V(-cos45 t - sin45 n). Wind vector [-2.2095, -3.3344] m/s (236.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND8_Om45_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 13.057 N (2D × 0.25 m) |
| Force along n (lateral) | -11.833 N |
| Resultant, angle from t | 17.621 N, -42.18° |
| Axial force per step: mean / min / max / RMS | 13.06 / 4.47 / 18.09 / 2.97 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **12.40 N** (11.75–13.06 N); above 10 N |
| Torque about the rotor axis | 0.5404 N·m |
| Aero power / blade pitching power | 141.2 W / 15.5 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 235 W |
| Last-revolution change: axial (thrust) / resultant abs(F) | **+0.66 %** / +0.65 % |

Per-revolution means, last 5 revolutions (2D × 0.25 m):

| Revolution | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|
| Axial (thrust), N | 12.36 | 11.93 | 12.22 | 13.01 | 13.10 |
| Lateral, N | -10.42 | -10.03 | -9.85 | -11.80 | -11.86 |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | -16.7 % / -37.9 % |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 3.782 | -2.486 | 3.212 | -3.189 | 4.526 |
| 2 | 3.489 | -2.243 | 2.973 | -2.892 | 4.147 |
| 3 | 3.889 | -1.857 | 3.442 | -2.593 | 4.310 |
| 4 | 3.938 | -2.056 | 3.451 | -2.798 | 4.443 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND8_Om45_cas_dat.zip` (part01-05, snap1-4 and the starting case; about 463 MB) in the Google Drive folder "CycloDrone wind Fluent - Akshat": https://drive.google.com/drive/folders/13yPjytvmarTlPmhQ7xlS2k_lB9cA424W . The originals are also kept on Akshat’s laptop in `D:\CYCLOROTOR_CLAUDE\fluent\wind\8\`.
