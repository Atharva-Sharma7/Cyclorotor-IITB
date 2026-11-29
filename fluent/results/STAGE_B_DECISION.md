# Stage B decision: blade chord

**Decided by the user on 23-11-2026: the chord stays at 70 mm.** The 60 mm chord is recorded and rejected.
User's reason: "we cannot sacrifice the required power for efficiency". The thrust margin matters more than a small gain in efficiency.

Both runs: e = 14 mm, 4 x NACA 0015, pivot at 25 % chord, pivot radius 110 mm, span 250 mm, 2480 rpm.
Settings: the same fast settings as Stage A (1 deg/step, 8 iterations, 12 revolutions; averages over revolutions 11-12).
60 mm mesh: the blade O-grid is scaled by 6/7 (band thickness and wall cell size). A fixed 2.5 mm band tangled at the 60 mm trailing edge.
The 70 mm generator output is byte-identical to the A_e14 mesh.

| 2D, 2480 rpm | 60 mm (B_c60) | **70 mm (A_e14)** |
|---|--:|--:|
| Thrust (N) | 13.75 | **15.39** |
| Aero power Mz x omega (W) | 196.0 | **222.5** |
| Pitching power (W) | 23.4 | **43.0** |
| Total power (W) | 219.4 | **265.5** |
| FM including pitching | 0.640 (+2.3 %, near a tie) | **0.626** |
| Rotor mass (g) | 497.1 | **505.1** |
| 3D T/W cautious (k_T 0.90) | 2.54 (1.6 % margin) | **2.80 (12 % margin)** |
| 3D T/W cautious, less another 5 % | 2.41 (fails) | **2.66** |
| Motor current, middle estimate (A) | 24.3 | **29.4** (team proxy 24.8 A) |
| Peak pitch moment per blade (N m) | 0.237 | **0.344** |

Caveat on the 60 mm run: it was not fully settled. The last revolution changed thrust by +1.8 % and power by +3.7 %, and FM fell each revolution (0.652 -> 0.637).
Checks on the 60 mm run:
- Pitch error was 0 deg.
- The pivot-to-trailing-edge distance measured in Fluent was 45.00 mm (0.75 x 60 mm).
- The raw-file recalculation matched the saved results to 0.0002 %.
- There was no divergence.

Files: results/B_c60_summary.json, B_c60_cyclo_forces.csv, B_c60_behaviour.png, B_c60_plots.png; parts/B_c60; mesh/cyclo2d_e14_c60.msh; parts/T_c60 (90-step setup test).
