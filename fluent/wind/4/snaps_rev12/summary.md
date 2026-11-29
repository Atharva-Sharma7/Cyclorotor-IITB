# Wind case 4: T4

tailwind: +V t. Wind vector [3.9201, 0.7954] m/s (11.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND4_T4_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 16.191 N (2D × 0.25 m) |
| Force along n (lateral) | -3.016 N |
| Resultant, angle from t | 16.469 N, -10.55° |
| Axial force per step: mean / min / max / RMS | 16.19 / 5.79 / 26.22 / 5.72 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **15.38 N** (14.57–16.19 N); above 10 N |
| Torque about the rotor axis | 0.8582 N·m |
| Aero power / blade pitching power | 224.2 W / 37.8 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 393 W |
| Last-revolution thrust change | +7.69 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +3.3 % / -1.4 % |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 4.270 | 0.360 | 4.256 | -0.496 | 4.285 |
| 2 | 4.214 | 0.141 | 4.158 | -0.699 | 4.216 |
| 3 | 4.385 | 0.594 | 4.416 | -0.290 | 4.425 |
| 4 | 4.436 | 0.021 | 4.351 | -0.862 | 4.436 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: link _to be added_.
