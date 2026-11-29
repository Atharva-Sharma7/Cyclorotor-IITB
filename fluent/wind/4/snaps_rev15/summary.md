# Wind case 4: T4

tailwind: +V t. Wind vector [3.9201, 0.7954] m/s (11.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 13–14 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND4_T4_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 18.417 N (2D × 0.25 m) |
| Force along n (lateral) | -1.373 N |
| Resultant, angle from t | 18.469 N, -4.26° |
| Axial force per step: mean / min / max / RMS | 18.42 / 7.91 / 27.52 / 5.16 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **17.50 N** (16.58–18.42 N); above 10 N |
| Torque about the rotor axis | 1.0143 N·m |
| Aero power / blade pitching power | 265.0 W / 43.5 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 463 W |
| Last-revolution change: axial (thrust) / resultant abs(F) | **+3.68 %** / +3.28 % |

Per-revolution means, last 5 revolutions (2D × 0.25 m):

| Revolution | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|
| Axial (thrust), N | 14.94 | 15.57 | 16.81 | 18.09 | 18.75 |
| Lateral, N | -3.14 | -3.12 | -2.91 | -1.82 | -0.92 |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +17.5 % / +16.5 % |

Mean force per blade over the last revolution (revolution 14; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 4.886 | 0.634 | 4.915 | -0.350 | 4.927 |
| 2 | 4.823 | 0.671 | 4.860 | -0.302 | 4.870 |
| 3 | 4.865 | 1.229 | 5.013 | +0.237 | 5.018 |
| 4 | 4.279 | 0.929 | 4.378 | +0.060 | 4.378 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: link _to be added_.
