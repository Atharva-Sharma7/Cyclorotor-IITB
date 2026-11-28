# Wind case 5: C+4

crosswind +: +V n, n = t turned +90 deg. Wind vector [-0.7954, 3.9201] m/s (101.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND5_Cp4_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 33.470 N (2D × 0.25 m) |
| Force along n (lateral) | +19.790 N |
| Resultant, angle from t | 38.883 N, +30.59° |
| Axial force per step: mean / min / max / RMS | 33.47 / 7.32 / 67.13 / 13.23 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **31.80 N** (30.12–33.47 N); above 10 N |
| Torque about the rotor axis | 2.1588 N·m |
| Aero power / blade pitching power | 564.0 W / 46.3 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 916 W |
| Last-revolution thrust change | +2.05 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +113.5 % / +148.0 % |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 7.997 | 6.343 | 9.098 | +4.626 | 10.207 |
| 2 | 7.293 | 7.003 | 8.540 | +5.413 | 10.111 |
| 3 | 7.069 | 6.302 | 8.181 | +4.770 | 9.470 |
| 4 | 7.416 | 6.675 | 8.596 | +5.067 | 9.978 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: link _to be added_.

## Settling check (Jeet, 28 Nov 2026)

**Status: computed; size of the crosswind effect under check (C−4 running).** No motor or rpm conclusion yet (Akshat, 28 Nov): +113 % thrust and +148 % power against hover are checked against case 6 (C−4).

**Flag: axial settled (+2.1 %/rev), lateral still rising (|F| +4.8 %/rev, rev 11 → 12).** No extension for now; restart files kept on E:. Under Akshat's rule (≤3 % settled, 3–5 % use with flag, >5 % extend), |F| is in the 3–5 % band; the time-weighted axial thrust changed +2.05 % over the last revolution.

Mean force per revolution (4-blade total, 2D per unit span, mesh axes; ×0.25 m for the module section):

| Rev | Fx (N/m) | Fy (N/m) | \|F\| (N/m) | Change |
|---|---|---|---|---|
| 1 | 27.3 | 48.8 | 56.0 | (spin-up) |
| 2 | 67.9 | 21.7 | 71.3 | |
| 3 | 64.1 | 41.6 | 76.4 | |
| 4 | 78.2 | 57.5 | 97.1 | +27.1 % |
| 5 | 84.6 | 66.7 | 107.7 | +10.9 % |
| 6 | 93.0 | 75.2 | 119.6 | +11.0 % |
| 7 | 101.2 | 78.4 | 128.0 | +7.1 % |
| 8 | 107.9 | 85.7 | 137.8 | +7.7 % |
| 9 | 112.1 | 91.5 | 144.7 | +5.0 % |
| 10 | 107.4 | 98.0 | 145.4 | +0.4 % |
| 11 | 113.7 | 99.1 | 150.8 | +3.7 % |
| 12 | 119.2 | 103.8 | 158.0 | +4.8 % |

Run checks: no NaN or divergence; pitch_check error 0.000000° on all 4500 steps; TE-to-pivot distance 0.05250 m (max deviation about 1e-7 m); outlet reversed flow 1 face (1.7 %) on most iterations, 2 faces (3.4 %) on 352 and 3 faces (5.2 %) on 3; below Akshat’s 10 % note level. The "translational and rotational mesh motion" warning is printed every step; Akshat confirmed it is harmless.

Run: Jeet's laptop, Fluent 2026 R1 Student, 2D double precision, 4 processes; 28 Nov 11:07 → 19:13 (about 5.6–8.7 s/step). Final case/data (`part05.cas.h5`/`.dat.h5`, `snap1-4`) kept on E:\wind\WIND5_Cp4 for a possible extension.
