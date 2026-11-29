# Case 4m (WIND4m_xw4p): Fluent matched to OpenFOAM OF-1, compared with OF-1 and Fluent case 4

29-11-2026. Requested by Atharva, approved by Akshat. Built by `../make_match_case.py`; run 13:41–17:53 (5 parts, 4680 steps).

## Result

The matched Fluent run reproduces OF-1: thrust drops strongly against hover and keeps oscillating instead of settling.

| | 2D axial, revolutions 11–12 (N) | vs hover (15.676 N) | Behaviour |
|---|---|---|---|
| **Fluent 4m (matched)** | **9.72** (3D × 0.95: 9.24) | **−38.0 %** | oscillating; last-revolution change +62 % |
| OpenFOAM OF-1 | 8.98 | −42.4 % | oscillating |
| Fluent case 4 (T4, revolutions 16–17) | 19.94 | +27.2 % | still creeping up (+2.2 %/rev) |

Per revolution (2D × 0.25 m, axial = along t; direction = angle of the mean force from t, + towards n):

| Revolution | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|
| 4m axial (N) | 10.59 | 9.12 | 7.26 | 8.96 | 8.84 | 7.86 | 7.41 | 12.02 |
| 4m direction (°) | −21 | −22 | −8 | −9 | +9 | +36 | +24 | −16 |
| OF-1 axial (N) | | | 7.4 | 9.5 | 11.5 | 10.8 | 9.4 | 8.6 |
| Case 4 axial (N) | 12.84 | 13.83 | 14.41 | 14.98 | 14.90 | 14.94 | 15.57 | 16.81 |

OF-1's force direction swings from about −20° to +41°; 4m's swings from −22° to +36°. Same kind of wandering wake.

Shaft power 4m: 273 W (3D, (aero + pitching) × 1.35 ÷ 0.9); aero power −38.8 % vs hover.

## Far field at snapshot 4 (end of revolution 12), `farfield/`

| | Inlet half: mean static pressure | Outlet | Mass flow in = out |
|---|---|---|---|
| 4m | +13.7 Pa | 0 Pa | 21.12 kg/s |
| Case 4 (revolution 17) | +15.5 Pa | 0 Pa | 21.12 kg/s |
| OF-1 (upwind half) | about +8.9 Pa | | |

The inlet pressure of 4m is close to case 4's, so the inlet-pressure difference to OpenFOAM does not explain the thrust difference.
Wide view: in case 4 the wake has rolled up into a vortex pair about 1 m ahead of the rotor; in 4m the wake is a
compact jet held about 0.4 m ahead of the rotor, with the blocked flow going round it (`farfield/snap4_velocity_0-12.png`).

## What differs between case 4 and 4m (same solver, same rpm, time step, iterations, domain, boundary types)

| | Case 4 | 4m (as OF-1) |
|---|---|---|
| Wind | 4 m/s exactly along t (pure tailwind; 0 along n) | 4 m/s along +x (3.92 along t, −0.80 along n) |
| Mesh cut (inlet/outlet split) | across t | across +x |
| Spin-up ramp | 1 revolution | 2 revolutions |
| Inlet/backflow turbulence | 1 %, viscosity ratio 10 | 7.185 %, viscosity ratio 8.997 (OF-1 k 0.1239, ω 918) |
| Starting field | Fluent default | wind (4, 0), OF-1 k and ω |

So the solver is not the cause: given OF-1's setup, Fluent gives OF-1's answer. The tailwind case has (at least) two
flow states, and the setup decides which one appears within 12–17 revolutions. Which of the differences above
selects the state was not tested (that would need one run per difference). For the report: T4 thrust is
setup-sensitive, between about −40 % (wake held at the rotor, oscillating) and +27 % (wake rolled up and shed).
