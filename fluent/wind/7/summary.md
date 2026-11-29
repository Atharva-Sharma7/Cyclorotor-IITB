# Wind case 7: O+45

oblique: V(-cos45 t + sin45 n). Wind vector [-3.3344, 2.2095] m/s (146.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 22.125 N (2D × 0.25 m) |
| Force along n (lateral) | +13.392 N |
| Resultant, angle from t | 25.862 N, +31.19° |
| Axial force per step: mean / min / max / RMS | 22.12 / 6.66 / 36.33 / 7.69 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **21.02 N** (19.91–22.12 N); above 10 N |
| Torque about the rotor axis | 1.4995 N·m |
| Aero power / blade pitching power | 391.8 W / 53.1 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 667 W |
| Last-revolution change of the resultant \|F\| | +5.65 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +41.1 % / +72.3 % |

Axial force per revolution, last 5 revolutions (along t at 11.47°, 2D × 0.25 m; same revolution windows as post_cyclo.py, time-weighted; from `forces.csv`). Axial last-revolution change: **+6.13 %**. `thrust_per_rev.png` plots the resultant |F| per revolution, not the axial force.

| Revolution | Axial force along t (N) | Resultant \|F\| (N) |
|---|---|---|
| 8 | 20.954 | 23.984 |
| 9 | 21.423 | 24.570 |
| 10 | 22.482 | 25.559 |
| 11 | 21.469 | 25.158 |
| 12 | 22.786 | 26.580 |

**Not settled.** The axial force is still rising: per-revolution axial means 19.36, 20.17, 20.77, 20.95, 21.42, 22.48, 21.47, 22.79 N for revolutions 5–12 (about +0.4 N per revolution), and the last-revolution change is +6.1 %. Cases 1 and 2 were flat to within ±1.3 % from revolution 6. The revolution 11–12 mean above (22.13 N, 3D 21.02 N) is therefore likely a lower estimate, not a converged value; whether to extend this case is for Akshat/Atharva to decide.

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 4.716 | 4.551 | 5.527 | +3.522 | 6.554 |
| 2 | 4.712 | 4.700 | 5.553 | +3.669 | 6.655 |
| 3 | 5.281 | 4.470 | 6.065 | +3.331 | 6.919 |
| 4 | 5.546 | 4.409 | 6.312 | +3.218 | 7.085 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: link _to be added_.
