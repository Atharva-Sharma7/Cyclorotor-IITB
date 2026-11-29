# Stage C decision: 4 blades kept (23-11-2026, 21:00)

Run C_n5: 5 x NACA 0015, chord 70 mm, e = 14 mm, 2480 rpm, fast settings (1 deg/step, 8 iterations, 12 revolutions),
averages over revolutions 11-12. Independent recalculation from the raw forces_partNN.out and pitch_check.csv files
matches post_cyclo.py (15.552 N, 225.14 W aero, 60.49 W pitching).

| e = 14, 70 mm, 2480 rpm | 4 blades (A_e14) | 5 blades (C_n5) | change |
|---|--:|--:|--:|
| Thrust 2D | 15.39 N | 15.55 N | +1.1 % |
| Aero power | 222.5 W | 225.1 W | +1.2 % |
| Pitch-linkage power | 43.0 W | 60.5 W | +41 % |
| Total power | 265.5 W | 285.6 W | +7.6 % |
| FM incl. pitching | 0.626 | 0.591 | -5.6 % |
| Rotor mass | 505.1 g | 539.1 g (estimate, +34 g) | |
| Cautious T/W (kT 0.90) | 2.80 | 2.65 | |
| Central current | 29.4 A | 31.6 A | |
| Peak pivot moment | 0.344 N m | 0.397 N m | +15 % |
| Rev-to-rev change (last revs) | +-0.2 % | +-2 % | |

Thrust direction 78.5 deg (4 blades) vs 83.6 deg (5 blades). At equal thrust 15.39 N the 5-blade rotor needs
about 281 W (P ~ T^1.5), still 6 % more.

Forecast made before the run (estimate): T 17-18.5 N, "probably not chosen". Thrust came out well below the forecast;
the choice came out as forecast.

**Decision (user, 23-11-2026): keep 4 blades.** Final design for E_fine: 4 x NACA 0015 carbon fibre, chord 70 mm,
R 110 mm, e = 14 mm, 2480 rpm.
