# F2: current design at the rated 2480 rpm

Status: **finished, provisional**. Thrust and power were still rising at the end (table 7).

| Folder | Contents |
|---|---|
| `1_tables` | every table below as CSV (opens in Excel), plus the per-step results and summary |
| `2_plots` | summary, behaviour and convergence graphs |
| `3_flow_pictures` | air speed, wake, pressure, vorticity, blade pressure and y+ (final instant) |
| `4_raw_outputs` | Fluent's report file, transcript, pitch log, unit-check transcript, wall data |
| `5_fluent_case_data` | final case and data (GUI: File > Read > Case & Data) |
| `6_inputs` | journal, UDF source and mesh used |

**Units warning:** in `cyclo_forces_F2.out` forces are N per metre of depth, but `mz-*` are moment coefficients:
multiply by 0.6125 for N m per metre, then by 0.25 for the real span. The CSV files in `1_tables` are already converted.
To reopen the case with its motion, start Fluent in `fluent\case`, where the compiled `libudf` is.
The flow pictures are one instant, not averages.

## 1. Main results (mean of revolutions 8 and 9)

| Quantity | Value | Unit |
|---|---|---|
| Thrust, 2D x 0.25 m span | 15.23 | N |
| Fx | 15.05 | N |
| Fy | 2.33 | N |
| Thrust direction from +y towards +x | 81.2 | deg |
| Torque about the shaft, Mz | 0.831 | N m |
| Power Mz x Omega (same definition as OpenFOAM) | 215.8 | W |
| Pitch-linkage power (not in the line above) | 42.9 | W |
| Total aerodynamic power the motor supplies | 258.7 | W |
| Thrust / power (Mz x Omega) | 0.0706 | N/W |
| Thrust / total aerodynamic power | 0.0589 | N/W |
| Thrust coefficient CT | 0.283 | - |
| Figure of merit, OpenFOAM definition | 0.758 | - |
| Figure of merit, including pitch power | 0.632 | - |

## 2. 3D estimate (literature factors, not simulated)

| Case | k_T | k_P | 3D thrust N | T/W at 505.1 g | Shaft power W (OpenFOAM definition / 0.9) | Shaft power W (with pitch power / 0.9, same k_P assumed) |
|---|---|---|---|---|---|---|
| low | 0.9 | 1.55 | 13.71 | 2.77 | 372 | 445 |
| central | 0.95 | 1.35 | 14.47 | 2.92 | 324 | 388 |
| high | 1.0 | 1.15 | 15.23 | 3.07 | 276 | 331 |

## 3. Requirements (provisional until the run has settled)

| Requirement | Needed 3D N | Low estimate | Central estimate |
|---|---|---|---|
| Official thrust | 10.00 | 13.71 meets | 14.47 meets |
| Official T/W 2.5 | 12.38 | 13.71 meets | 14.47 meets |
| Team floor T/W 2.625 | 13.00 | 13.71 meets | 14.47 meets |
| Team target T/W 2.75 | 13.62 | 13.71 meets | 14.47 meets |
| Design thrust | 14.55 | 13.71 below | 14.47 below |

## 4. Against OpenFOAM scaled from 2284 rpm (T, Q by rpm^2; P by rpm^3)

| Quantity | OpenFOAM at 2284 | Scaled to 2480 | Fluent F2 | Difference |
|---|---|---|---|---|
| Thrust N | 13.01 | 15.34 | 15.23 | -0.7 % |
| Torque N m | 0.7475 | 0.881 | 0.831 | -5.7 % |
| Power Mz x Omega W | 178.8 | 228.9 | 215.8 | -5.7 % |
| Figure of merit | 0.722 | 0.722 | 0.758 | +5.0 % |
| Direction deg | 80.9 | 80.9 | 81.2 | +0.3 deg |

## 5. Each revolution

| Revolution | Thrust N | Change | Direction deg | Power Mz x Omega W | Change |
|---|---|---|---|---|---|
| 1 | 8.48 | - | 71.9 | 97.9 | - |
| 2 | 12.16 | +43.4 % | 86.0 | 175.5 | +79.3 % |
| 3 | 13.24 | +8.9 % | 89.6 | 169.5 | -3.4 % |
| 4 | 13.97 | +5.6 % | 86.5 | 183.6 | +8.3 % |
| 5 | 14.54 | +4.1 % | 86.0 | 195.4 | +6.4 % |
| 6 | 14.57 | +0.2 % | 84.5 | 200.4 | +2.6 % |
| 7 | 14.85 | +1.9 % | 82.7 | 207.1 | +3.3 % |
| 8 | 15.15 | +2.0 % | 81.5 | 214.1 | +3.4 % |
| 9 | 15.31 | +1.0 % | 80.9 | 217.5 | +1.6 % |

## 6. Each blade (revolutions 8 and 9)

| Blade | Mean Fx N | Mean Fy N | Peak force N | Pivot moment mean N m | Pivot moment min N m | Pivot moment max N m |
|---|---|---|---|---|---|---|
| 1 | 3.788 | 0.649 | 25.48 | 0.151 | -0.026 | 0.320 |
| 2 | 3.796 | 0.676 | 26.46 | 0.151 | -0.024 | 0.320 |
| 3 | 3.808 | 0.831 | 27.28 | 0.153 | -0.026 | 0.338 |
| 4 | 3.831 | 0.740 | 27.86 | 0.152 | -0.025 | 0.323 |

## 7. Quality checks (criteria from fluent/README.md)

| Check | Criterion | F2 | Verdict |
|---|---|---|---|
| Pitch motion | < 0.05 deg error | 0.000000 deg max over 7201 rows | PASS |
| Settling | T and P change < 1 % for 3 revs | T 1.9, 2.0, 1.0; P 3.3, 3.4, 1.6 % | FAIL |
| Run length | >= 12 revolutions | 9.00 | FAIL |
| Blade periodicity | spread within 2 % | 1.52 % | PASS |
| y+ (last instant only) | about 1, max < 5 | mean 1.18, max 4.48 | PASS |
| Direction | 90 +/- 10 deg | 81.2 deg | PASS |
| Force noise | no large step-to-step jumps | 0.15 N rms | PASS |
| Inner-iteration convergence | force change < 0.1 % within a step | not recorded | NOT CHECKED |
| Mass imbalance at interfaces | negligible | not recorded | NOT CHECKED |
| Same-rpm code comparison (F1) | within 5 % | F1 not run | NOT CHECKED |
| Mesh independence (F3) | GCI < 5 % | not run | NOT CHECKED |
| Time-step independence (F4) | < 2 % | not run | NOT CHECKED |

## 8. Set-up as run

| Item | Value |
|---|---|
| Software | Ansys Fluent 2026 R1 Student, 2D double precision, 4 cores |
| Method | Transient nested sliding mesh, 5 interfaces, compiled UDF (DEFINE_ZONE_MOTION) |
| Geometry | 4 x NACA 0015 open TE, chord 70 mm, R 110 mm, span 250 mm (scaling only), pivot 25 % c |
| Linkage | crank 25 mm, rod 115.08 mm, e 14 mm, pitch +45.7 / -27.1 deg |
| Mesh | 248,194 cells, first cell 2e-5 m, 22 layers |
| Air | density 1.2 kg/m3, viscosity 1.8e-5 Pa s |
| Turbulence | k-omega SST, fully turbulent |
| Outer boundary | pressure outlet 0 Pa, Tu 1 %, viscosity ratio 10 (README planned length scale 0.7 mm) |
| Solver | Coupled, 2nd order transient |
| Time step | 3.360215e-05 s = 0.5 deg at full speed; 7,200 steps; 12 iterations each |
| Spin-up | smooth, lasts 2 rated periods and turns 1 revolution; 9 revolutions in total |
| Started / finished | 21 Nov 2026 12:20 / 22:53 |

## 9. Correction of the values reported on 21-22 Nov

| Quantity | Wrong value reported | Corrected |
|---|---|---|
| Torque N m | 1.357 | 0.831 |
| Power Mz x Omega W | 352 | 215.8 |
| Pitch power W | 39 | 42.9 |
| Figure of merit | 0.46 | 0.758 |
| Power vs OpenFOAM | +54 % | -5.7 % |
| Peak pivot moment N m | 0.85 | 0.34 |
| Design thrust 14.55 N | met | 14.47 N central, 0.6 % below; run not settled |
