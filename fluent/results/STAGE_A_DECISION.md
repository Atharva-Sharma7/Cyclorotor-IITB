# Stage A decision: four-bar eccentricity

**Decided by the user on 23-11-2026: e = 14 mm is the final eccentricity.** e = 12 and e = 16 were skipped under the agreed adaptive rule.

Rotor for all runs: 4 x NACA 0015, chord 70 mm, pivot radius 110 mm, span 250 mm, 2480 rpm.
Method: Fluent 2026 R1 Student, 2D double precision, transient nested sliding mesh, k-omega SST. Fast settings: 1 deg/step, 8 iterations, 12 revolutions; averages are over revolutions 11-12.
The fast settings matched the fine F2 run within 0.2 % in thrust and 0.5 % in power. Fast runs are for averages and ranking only.

| 2D, 2480 rpm | e = 13 | **e = 14** | e = 15 |
|---|--:|--:|--:|
| Pitch range (deg) | +42.0 / -24.8 | **+45.7 / -27.1** | +49.7 / -29.5 |
| Thrust (N) | 13.03 | **15.39** | 17.53 |
| Aero power Mz x omega (W) | 170.3 | **222.5** | 284.7 |
| Pitching power (W) | 38.6 | **43.0** | 50.4 |
| Total power (W) | 209.0 | **265.5** | 335.1 |
| FM including pitching | 0.619 | **0.626 (best)** | 0.603 |
| 3D T/W cautious (k_T 0.90, 505.1 g) | 2.37 (fails > 2.5) | **2.80** | 3.19 |
| Power at the same 2D thrust 13.76 N (W) | 226.8 (needs 2549 rpm) | **224.5 (2345 rpm)** | 233.1 (2197 rpm) |
| Peak pitch moment per blade (N m) | 0.335 | **0.344** | 0.399 |

Skipped runs:
- **e = 12** would have run only if e = 13 reached T >= 14.6 N and FM >= 0.626. It reached 13.03 N and 0.619.
- **e = 16** would have run only if e = 15 reached FM > 0.639. It reached 0.603. Its revolutions were also uneven, a sign that the airflow was starting to separate.

Checks:
- Pitch error was 0 deg in all runs.
- Each run's pitch record matched its own exact linkage to about 1e-6 deg.
- The wall-velocity test against Fluent's mesh-motion warning passed for e = 14 (9.5 revolutions) and e = 13 (12 revolutions).
- Each run's results were recalculated independently from the raw force files; they matched to 0.0002 %.

Motor note:
- The 24.8 A limit is the team's proxy, 0.6 x the V2812's 41.4 A 10-second rating (docs/research/component_selection.md section 1 and lines 153-157).
- It is not a competition requirement. e = 14 needs about 29.4 A (middle 3D estimate).
- To be settled by bench test BT-11, or by the documented fix: the BLITZ E80 ESC and, if needed, the V3115 900KV motor.
- With up to about 37 A available, e = 14 still gives more thrust per amp than e = 15.

Files: results/A_e13|A_e14|A_e15_summary.json, *_cyclo_forces.csv, *_behaviour.png, *_plots.png; case_post/A_e13, A_e14 (motion tests).
