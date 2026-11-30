# F1 - Fluent against OpenFOAM at 2284 rpm

Written 26-11-2026 12:40 by tools\tmp\f1_report.py. Run folder `fluent\parts\F1`.

Same design as A_e14: 4 blades, NACA 0015, 70 mm chord, R = 110 mm, e = 14 mm, pivot 25 % chord, same mesh (cyclo2d_e14.msh), SST k-omega, sliding mesh, 1 deg per step, 8 iterations per step, 12 revolutions simulated. Fluent values are time-averaged over revolutions 11-12.

## 1. Fluent F1 against OpenFOAM (same rpm, same geometry)

| Quantity | Unit | Fluent F1 | OpenFOAM | Fluent - OpenFOAM |
|---|---|--:|--:|--:|
| Thrust (2D) | N | 12.92 | 13.01 | -0.7 % |
| Thrust direction | deg | 79.34 | 80.9 | -1.6 deg |
| Torque | N m | 0.7218 | 0.7475 | -3.4 % |
| Aero power (Mz x Omega) | W | 172.6 | 178.8 | -3.4 % |
| FM (aero power only) | - | 0.7408 | 0.722 | +2.6 % |
| CT | - | 0.2829 | 0.285 | -0.7 % |

Fluent only (OpenFOAM did not report these):

| Quantity | Value |
|---|--:|
| Pitching power | 31.8 W |
| Total power (aero + pitching) | 204.5 W |
| FM with pitching power | 0.626 |
| Peak linkage moment | 0.287 N m |
| Cautious T/W at 505.1 g (k_T 0.90) | 2.35 |
| Revolution-to-revolution change | 0.46 % |
| Blade-to-blade spread | 2.0 % |

## 2. Scaling check against A_e14 (Fluent, 2480 rpm, revolutions 11-12)

Ideal scaling: thrust with rpm^2 (x 0.8482), power with rpm^3 (x 0.7811).

| Quantity | A_e14 at 2480 | scaled to 2284 | Fluent F1 | F1 vs scaled |
|---|--:|--:|--:|--:|
| Thrust N | 15.39 | 13.05 | 12.92 | -1.0 % |
| Aero power W | 222.5 | 173.8 | 172.6 | -0.7 % |
| Pitching power W | 43.0 | 33.6 | 31.8 | -5.3 % |
| Total power W | 265.5 | 207.4 | 204.5 | -1.4 % |

## 3. Per revolution (Fluent F1)

| Revolution | Thrust N | Total power W |
|--:|--:|--:|
| 2 | 10.63 | 168.6 |
| 3 | 11.71 | 165.9 |
| 4 | 11.79 | 178.8 |
| 5 | 12.21 | 183.3 |
| 6 | 12.58 | 193.0 |
| 7 | 12.66 | 193.9 |
| 8 | 12.76 | 196.8 |
| 9 | 12.93 | 201.4 |
| 10 | 12.93 | 202.6 |
| 11 | 12.90 | 203.9 |
| 12 | 12.95 | 205.1 |

Pictures: `results\F1_plots.png`, `results\F1_behaviour.png`.
## 4. Conclusions

- **Fluent and OpenFOAM agree.** Thrust and CT are within 0.7 %, the thrust direction within 1.6 deg, torque and aero power within 3.4 %. Two independent codes give the same rotor performance, so the Fluent setup (mesh, motion UDF, turbulence model, time step) is validated.
- **Fluent is slightly more efficient than OpenFOAM** (aero power 3.4 % lower, FM 0.741 against 0.722). The difference is small and in the usual range between two codes with different solvers and wall treatment; it does not change any design decision.
- **The Fluent results scale with rpm as expected.** F1 is within 1.0 % (thrust) and 1.4 % (total power) of A_e14 scaled by rpm^2 and rpm^3, so the 2480 rpm design numbers are consistent with the 2284 rpm check.
- **F1 is well settled:** revolution-to-revolution change 0.46 %, blade spread 2.0 %.
- T/W 2.35 here is only for 2284 rpm; the design point on 26 Nov was 2480 rpm (A_e14 / F2ext: cautious T/W 2.77-2.80). Final design (30 Nov): 2495 ± 10 rpm, thrust and T/W quoted at 2485 rpm, T/W 2.797 / 2.607 (`cad/v21_3/design_point_v21_3.json`).
