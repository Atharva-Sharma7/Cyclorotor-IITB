# 4. Wind study: the rotor in 2 and 4 m/s wind from every direction

## 4.1 Set-up

Each wind case is the hover case (2495 rpm, e 14 mm, same mesh, same pitch law) with only the outer boundary changed: a velocity inlet on the upwind half of the far circle and a pressure outlet on the downwind half. Directions are defined from the hover thrust axis t (11.47° from +x) and its normal n. The full definition is in `fluent/wind/AXES.md`; every case folder holds `case.json` with its wind vector.

Each case ran 12 revolutions (cases 4 and 7 were extended to 17 to settle), averaged over the last two complete revolutions, with the axial force (along t) checked for settling revolution by revolution.

## 4.2 Results (Fluent, 3D module, against hover)

| Case | Wind | Thrust (3D) | vs hover | Shaft power | Folder |
|---|---|---|---|---|---|
| 1 H2 | 2 m/s headwind | 13.24 N | −11.1 % | 368 W | `fluent/wind/1` |
| 2 H4 | 4 m/s headwind | 12.52 N | −15.9 % | 363 W | `fluent/wind/2` |
| 3 T2 | 2 m/s tailwind | 15.22 N | +2.2 % | 384 W | `fluent/wind/3` |
| 4 T4 | 4 m/s tailwind | 18.94 N (revolutions 16-17, still rising slowly) | +27.2 % | 515 W | `fluent/wind/4` |
| 5 C+4 | 4 m/s crosswind (+n) | 31.80 N (upper estimate: its wake reaches the far field) | +113.5 % | 916 W | `fluent/wind/5` |
| 6 C−4 | 4 m/s crosswind (−n) | 12.94 N | −13.1 % | 146 W | `fluent/wind/6` |
| 7 O+45 | 4 m/s oblique | 22.47 N | +50.9 % | 701 W | `fluent/wind/7` |
| 8 O−45 | 4 m/s oblique | 12.40 N | −16.7 % | 235 W | `fluent/wind/8` |

Every case has a `summary.md` (forces, per-revolution table, per-blade loads), `thrust_per_rev.png`, `residuals.png`, a pitch check over every step and pressure, velocity and vector contours at four rotor positions.

## 4.3 What the study shows

- **Rotation-direction asymmetry.** The rotor turns one way, so wind from the +n side (cases 5, 7) meets the advancing blades and raises thrust strongly, while wind from the −n side (cases 6, 8) lowers it. The set-ups of C+4 and C−4 differ only in the sign of the wind; the asymmetry is a property of the rotor, and case 7 confirmed it as predicted.
- **Head and tail wind** change thrust by −16 % to +27 %, and the 2 m/s cases stay within about ±11 %.
- **Descent-like wind (along the thrust axis, against the wake).** At about 0.36 × the hover wake speed the wake recirculates ahead of the rotor, the 2D analogue of a helicopter's vortex-ring state. **Both codes, on matched set-ups, agree on a large thrust loss**: Fluent −38.0 % (`fluent/wind/4m/COMPARISON.md`) and OpenFOAM −42.4 % (`cfd/farm/results/post_OF1_OF2.txt`), with the force direction swinging by about ±30°. A Fluent run with the wind exactly along t and a shorter spin-up found a second flow state, with the wake rolled into a vortex pair and thrust +27 %. This regime is kept outside the operating envelope; even at −42 % T/W stays above 1.5.
- **Climb-like wind** (OpenFOAM OF-2): −4.2 % thrust, +6.9 % power.

## 4.4 Two-code check

| Case | Fluent | OpenFOAM |
|---|---|---|
| Hover, 2495 rpm (2D axial) | 15.68 N | 15.61 N (−0.4 %) |
| Descent-like 4 m/s, matched set-up | −38.0 % | −42.4 % |

The full Fluent case and data files are on Google Drive, linked from each case summary and from `docs/report/EVIDENCE_LINKS.md`.
