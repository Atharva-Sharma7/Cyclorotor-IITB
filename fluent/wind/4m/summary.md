# Wind case 4m: xw4p_match

T4 matched to OpenFOAM OF-1 (xw4p): wind +x, ramp 2, OF turbulence. Wind vector [4.0, 0.0] m/s (0.00° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND4m_xw4p_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 9.722 N (2D × 0.25 m) |
| Force along n (lateral) | -0.032 N |
| Resultant, angle from t | 9.722 N, -0.19° |
| Axial force per step: mean / min / max / RMS | 9.72 / 1.67 / 20.44 / 4.53 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **9.24 N** (8.75–9.72 N); BELOW 10 N |
| Torque about the rotor axis | 0.5323 N·m |
| Aero power / blade pitching power | 139.1 W / 42.9 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 273 W |
| Last-revolution change: axial (thrust) / resultant abs(F) | **+62.19 %** / +53.33 % |

Per-revolution means, last 5 revolutions (2D × 0.25 m):

| Revolution | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|
| Axial (thrust), N | 8.96 | 8.84 | 7.86 | 7.41 | 12.02 |
| Lateral, N | -1.36 | +1.36 | +5.70 | +3.36 | -3.42 |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | -38.0 % / -38.8 % |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 3.144 | 0.065 | 3.094 | -0.561 | 3.145 |
| 2 | 3.293 | -0.409 | 3.145 | -1.056 | 3.318 |
| 3 | 2.927 | -0.276 | 2.814 | -0.853 | 2.940 |
| 4 | 3.379 | 0.123 | 3.336 | -0.551 | 3.382 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git and not on the shared Drive: they are kept on the team's Fluent workstation (Akshat) and are available on request.
