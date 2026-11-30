# 3. Aerodynamics: CFD method, verification and results

## 3.1 Method

The rotor is modelled as a 2D section (the blade's chordwise plane) with unsteady RANS, in two independent codes.

| | OpenFOAM 14 | Ansys Fluent 2026 R1 |
|---|---|---|
| Solver | incompressible, PIMPLE (3 outer iterations) | pressure-based, dual time stepping, 8 iterations per step |
| Turbulence | k-ω SST | k-ω SST |
| Motion | rotating cage + four pitching blade zones, non-conformal sliding interfaces | sliding mesh, pitch law in a UDF (`cyclo_motion.c`) |
| Mesh | O-grid, 248,194 cells (production), 446,224 (medium) | 247,990 cells, same rotor and blade cells |
| Time step | adaptive, maximum Courant number 12 (about 2,245 steps per revolution) | 1° per step |
| Domain | far field at 20 rotor radii | far field at 20 rotor radii |
| Case files | `cfd/og_*`, `cfd/farm/` | `fluent/case/`, `fluent/parts/`, `fluent/wind/` |

**2D to 3D.** Thrust uses the factor k_T = 0.95 (band 0.90-1.00) for tip and end losses; power uses k_P = 1.35 (band 1.15-1.55) and 10 % drive losses. The span is modelled as 0.25 m.

## 3.2 Verification

| Check | Result | File |
|---|---|---|
| Settling | production run extended to 20 revolutions; drift over revolutions 13-20 +0.04 %/rev (thrust), −0.12 %/rev (power) | `cfd/results/cyclo2d_og_prod20/revs_9_20.txt` |
| Statistics | standard error of the revolution means 0.25 % (thrust), 0.31 % (power) | `cfd/results/unum_v21_3.txt` |
| Grid | medium vs production mesh at the same time step: thrust +0.23 %, grid index 1.56 % | same |
| Time step | 0.11 % (thrust) | same |
| Outer iterations | 0.00 % (thrust) | same |
| **Numerical uncertainty (RSS)** | **thrust 1.58 %** | same |
| Two-code hover | OpenFOAM 15.61 N vs Fluent 15.68 N at 2495 rpm: **−0.4 %** | `cfd/farm/results/post_OF1_OF2.txt`, `fluent/results/WIND0_HOVER_summary.json` |
| Speed scaling | production run scaled to 2495 rpm (T ∝ n², P ∝ n³) vs a direct 2495 rpm run: within 0.5 % (thrust), 0.4 % (power) | `cfd/results/SUMMARY_v21_3.md` |
| Power grid effect | the production mesh reads about 5 % low on power against the medium mesh; the drive check carries +5 % | `docs/report/drive_margin_wind_v21_3.md` |

## 3.3 Results

| Quantity | 2D (per 0.25 m span) | 3D module |
|---|---|---|
| Thrust, production run, 2284 rpm, revolutions 13-20 | 13.24 N | — |
| Thrust at 2485 rpm (design point) | — | **14.84 N**, band 13.83-15.88 N |
| Shaft power at 2495 rpm | 215 W at 2284 rpm, scaled | about 421 W |

The per-step forces, per-revolution tables and force histories are in `cfd/results/`. The thrust design point is derived in `cad/v21_3/design_point_v21_3.json`.

## 3.4 Running a case

```bash
bash cfd/farm/farm.sh run <case>      # unpack, mesh check, decompose, run (NP ranks)
bash cfd/farm/farm.sh status          # progress, time left, Courant number, errors
bash cfd/farm/farm.sh pack <case>     # results pack for the team
```
`cfd/farm/TEAM_STEPS.md` has the full procedure; `cfd/farm/build_packages.sh` builds the run packages.

## 3.5 Next step: 3D

A costed 3D extension (the 2D mesh extruded along the span with real blade tips, about 3 million cells, 3.5-4.5 h per revolution on 24 cores) is planned in `docs/report/next_step_3d_cfd_v21_3.md`. It turns k_T and k_P from literature values into computed values for this rotor.
