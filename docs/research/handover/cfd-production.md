# Handover: CFD production (aerodynamic analysis, Stage 2 deliverable 3)

Updated 2026-11-13 13:20 IST (07:50 UTC). Owner: cfd-production session.

**Status**
- **Final:** the wall-resolved production run.
- **Stopped at the 13 Nov hand-over (WSL removed on this laptop):** the medium-mesh GCI run (was ≈ 37 % done), the 1880 rpm point and the two check restarts. No partial results are used.
- **To run (team, `HANDOFF.md` §4 step 1):**
  - medium mesh `cfd/og_medium/`: 8 revolutions, endTime 0.2101576182 s, ≈ 21 h; GCI compares revs 7–8 on both grids and replaces the ± 5 % / ± 8 % allowance;
  - 1880 rpm `cfd/og_1880/`: 8 revolutions, endTime 0.2553191489 s, ≈ 10 h; report the revs 7–8 mean, no correction factor;
  - checks `cfd/og_checks/`: time step at maxCo 6, then 6 outer correctors, 2-revolution restarts from the converged production state (production time 0.3152364273), ≈ 3.5 h each.
- The production final-time state lived only inside WSL, so the two check restarts need the production case re-run first (`cfd/og_prod/`, 12 revolutions, ≈ 9 h). The production results themselves (force histories, logs, summary, fields) are kept in `cfd/results/cyclo2d_og_prod/`.
- **Update 2026-11-25: all of the above have run and ended cleanly.** The 1880 rpm point ran 20–21 Nov, the production re-run ended 24 Nov, the medium mesh ended 24 Nov, and the time-step and outer-iteration checks ended 25 Nov.
  - Archived in `cfd/results/cyclo2d_og_1880/`, `cyclo2d_og_prod_rerun/`, `cyclo2d_og_medium/`, `cyclo2d_og_dtcheck/` and `cyclo2d_og_outer6/`.
  - Numbers: `cfd/og_checks/compare_runs.py`; write-up in `CFD_results_v18.md` §3.3a and §4.
  - Not yet propagated: the YAML band numbers below, `summary_v18.json`, `design_point.json` and the report still use the allowance and the orbital-only power.

## Headline (machine-readable)

```yaml
# cfd-production headline, v18 rotor, hover, e_eff = 14 mm (slot pre-set ~10.7-11.1 mm), rho 1.2
source: docs/research/CFD_results_v18.md
case: cyclo2d_prod (2D URANS, wall-resolved O-grid 248k cells, k-omega SST, OpenFOAM v14, 12 rev)
status: production final; medium-mesh, time-step and outer-iteration runs done 2026-11-25 (not yet propagated into the band)
# every {low, high} pair is the numeric min / max of the band; the pessimistic design case is
# (thrust low, rpm high, power high, FM low)
rpm_rated: 2284
thrust_2d_at_rated_N: 13.01
power_aero_2d_at_rated_W: 178.8                            # orbital only; 210.0 with blade pitching work (post_forces fix 22 Nov); not yet regenerated
thrust_at_rated_N: {central: 12.4, low: 11.1, high: 13.7}
rpm_for_12N: {central: 2251, low: 2140, high: 2373}      # low/high = least/most rpm needed
rpm_for_10N: {central: 2054, low: 1954, high: 2166}
shaft_power_at_12N_W: {central: 257, low: 173, high: 373} # aero / 0.9 (10 % tare)
shaft_torque_at_12N_Nm: {central: 1.09, low: 0.77, high: 1.50}
shaft_power_at_10N_W: {central: 195, low: 132, high: 284}
shaft_power_at_rated_W: {central: 268, low: 210, high: 333}
FM_rotor: {central: 0.50, low: 0.34, high: 0.74}           # A = 2Rb = 0.055 m^2, aero power
FM_shaft: {central: 0.45, low: 0.31, high: 0.66}
FM_2d: 0.72
thrust_direction_deg: 80.9                                 # from +x toward +y; design axis 90; treat as +-10 deg
gci_percent: {thrust: 4.40, power: 24.1}                  # 25 Nov: two-grid index on the coarse grid (medium -0.65 % T, +3.69 % P, revs 7-8); mixes grid and time step (medium maxCo 17, step 0.63x); grid-only thrust possibly ~12-13.5 % (inferred)
timestep_check_percent: {thrust: +1.66, power: +2.00}      # maxCo 6 restart, rev 14 vs production revs 11-12
outer_iterations_check_percent: {thrust: +1.14, power: +1.83}  # 6 outer correctors, rev 14 vs production revs 11-12
numerical_uncertainty_measured_percent: {thrust: 4.9, power: 24.2}  # RSS(grid, statistics, time step, outer iterations); not yet used in the band
numerical_uncertainty_percent: {thrust: 5.0, power: 8.1}  # allowance still used in the band below
cycle_stat_uncertainty_percent: {thrust: 0.47, power: 0.98} # power 0.79 with pitching work
wall_resolved_vs_wallfunction_thrust_percent: +5           # C-10: not lower
```

## Verification status (for the report's aero section)
- **Wording rule.** Keep verification and validation separate.
  - **Verification (numerics):** cycle convergence, y+, signal noise, GCI, time-step check. These show only that the 2D solution is numerically reliable.
  - **Validation (vs measured data):** at present only a CFD-vs-measured FM level check on different rotors, plus the published 2D-to-3D factors; the bench test is pending.
  - A passed GCI is not proof of the thrust value. The YAML 3D numbers are model estimates, not validated values.
- **Force-signal noise.** It is numerical and zero-mean: under-converged PIMPLE coupling, with the p residual stalling near 1 %. Filtering changes the means by ≤ 1.5 %, and the bursts by −0.001 % (`CFD_results_v18.md` §3.3a).
- **Model roles.** CFD is trusted for thrust, power, direction and blade loads. LOM-1 is used for trends and as a conservative power bound (§3.5a; table also in `CFD_template_tables.md` §3a).
- **3D band.** It is a modelling band, not a proven bound. The low edge is the lower edge of the assumed published factors. §5 lists the evidence and what could make the rotor worse. The bench test calibrates the band.

## What the other sessions need

- **Drivetrain.** Size for **257 W shaft / 1.09 N·m at 2251 rpm** (12 N, central) and check the pessimistic edge, **373 W / 1.50 N·m at 2373 rpm**.
  - The v16 interim value of 223 W at 2290 rpm (in `drivetrain-select.md`) is superseded.
  - The 2D CFD power did not change: 179 W wall-resolved vs 183 W wall-function. The increase comes from the 3D power factor for the lightened spider end frames: k_P 1.35 central, vs 1.10 in v16 (`CFD_results_v18.md` §5).
- **Rated speed.** 2284 rpm gives 12.4 N (central), so the rated speed can stay. 12 N needs 2251 rpm central and 2373 rpm pessimistic; the latter is inside the 2400 rpm limit in `cad-v21.md`.
- **Kinematics.**
  - Thrust direction is 80.9° in the CFD, 9° off the 90° design axis; LOM-1 says 105°. Treat the direction as ± 10° uncertain until the bench test.
  - The CFD represents e_eff = 14 mm. The speed scaling (T ∝ rpm²) assumes the slot pre-set holds e_eff at 14 mm at the operating speed (FEA v19 §4: pre-set ≈ 10.7–11.1 mm, trimmed on the rig).
- **C-10.** Closed. The wall-resolved thrust is 5 % above the wall-function result at the same rpm, and power is 2 % below.

## Evidence
- **Results doc:** `docs/research/CFD_results_v18.md`.
- **Template tables:** `docs/research/CFD_template_tables.md` (methodology, simulation matrix, sensitivity, figures, confidence statement).
- **Figures:** `docs/research/figures/cfd_v18/`, f1–f7 plus og_prod_vorticity / _cp / _wake.
- **Data and scripts:** `cfd/results/cyclo2d_og_prod/`: postProcessing, summary_v18.json, logs, analyse_v18.py, fig_rpm_validation.py, render/.
- **Case folders:** `cfd/og_prod/`, `cfd/og_medium/`, `cfd/og_1880/`.
- **Tool change:** `tools/cfd/post_forces.py` now uses time-weighted averages (results doc §6).

## Remaining steps (this session)
Status on 2026-11-25 in brackets.
1. When the medium run ends:
   - copy `postProcessing` to `cfd/results/cyclo2d_og_medium/` [done];
   - run `python cfd/results/cyclo2d_og_prod/analyse_v18.py --medium cfd/results/cyclo2d_og_medium` [run on a scratch copy only. Running it in place overwrites `summary_v18.json`, `history_coarse.csv` and the figures with the corrected (pitching-inclusive) power, which `tools/cyclo/coupled_thrust.py`, `margin_study.py`, `plot_summary.py` and `docs/report/evidence_repro.py` read: a team decision];
   - fill `gci_percent` and update the headline and §4 of the results doc [done; the headline band itself is not yet recomputed];
   - render the medium contours at 1/16-rev azimuths [not done].
2. When the 1880 rpm run ends: add the second O-grid rpm point to f5 / sensitivity (`fig_rpm_validation.py` picks it up automatically) [the point is in the docs; f5 not regenerated. `fig_rpm_validation.py` will now also pick up the medium case].
3. When the check restarts end (`~/OpenFOAM/atharva-14/run/checks.status`):
   - copy `postProcessing` to `cfd/results/cyclo2d_og_dtcheck/` and `cfd/results/cyclo2d_og_outer6/` [done];
   - compare the 2nd restart revolution with production revs 11–12 (mean T and P, odd-even rms, burst count) [done, `cfd/og_checks/compare_runs.py`];
   - add the time-step line to §4 and to U_num [done in §4; not yet in the band].
