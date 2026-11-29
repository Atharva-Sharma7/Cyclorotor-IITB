# 5. Structures: FE and hand checks

## 5.1 Method

- **Loads.** Aerodynamic loads from the CFD, plus the linkage inertia and kinematic loads at 2495 rpm, for a design case and a bound case (e 14.4 mm, worst of ten instants per revolution). Load set: `tools/fea/rerun_2026_11_26/loads/`.
- **FE.** Gmsh meshes and CalculiX solves of the crank, crank pin, cross-pin joint, eccentric pin and insert, and strut joints, with at least two mesh levels per part. Fatigue is read as a critical-plane Goodman factor at least 0.5 mm from every singular line. Decks and post-processing: `tools/fea/rerun_2026_11_26/`.
- **Criteria.** Each factor is taken against minimum material ratings, maker ratings or typical published values; the target for each row is the one stated in the FE record.
- **Full record:** `tools/fea/rerun_2026_11_26/RESULTS_v21_3.md` (Table 7.2 summary in §2).

## 5.2 Results

| Component | Check | Factor (design / bound) | Target | Result |
|---|---|---|---|---|
| Crank, 7075 (bore edge at the crank pin) | fatigue, FE, converged | 1.85 / 1.80 | 1.5 | meets |
| Crank-spar cross-pin joint, bond not credited | static, FE fine mesh | crank wall bearing 2.48 / **2.38**; pin 3.08 / 2.96; spar bearing 2.71 / 2.60; spar shear-out 4.77 / 4.44 | 1.5 | meets; at least 2.07 with the pin carrying the whole joint load |
| Crank-spar bond | share of the joint load while the bond holds | the pin carries 3.3-3.5 % | — | the pin is the second load path |
| Eccentric pin, clamped | fatigue, FE, converged | above the collar 3.25 / 2.88; shank 5.86 / 5.54 | 1.5 | meets |
| Turntable insert, 6061 | fatigue, FE, edge-refined | 2.32 / 2.07 (lower estimate on the sharp edge; R0.5 added on drawing 06) | 1.5 | meets |
| Strut spigot joints | bond shear, FE | 1.48 on the 8 MPa average-shear allowable | 1.5 (allowable) | meets the average-shear rule |
| Blade spar root (with root plug) | FE at 2490 rpm | 2.02 | 2.0 | meets |
| Rods, 2.0 mm QI CFRP | buckling at 47.6 N, pinned ends | 3.13 | — | meets |

## 5.3 Checks handled at commissioning

These are listed in the build-phase plan (`docs/research/manufacturing_assembly_plan.md`, §7) rather than closed by analysis:

| Item | Status | Build-phase step |
|---|---|---|
| Crank pin at the press-fit exit | meets at Kf 1 (2.88 / 2.74); depends on a fretting factor with no handbook value | slip-fit option on drawing 05; inspection I-9 |
| Cross-pin joint in fatigue after a bond failure | static meets (2.38); fatigue estimate 0.9-2.3 against 1.5; pin-contact FE model running | contact-model result; 12 mm crank ring pre-checked in CAD as the fallback |
| Rotor modes | Python modal model; CalculiX cross-check not established | modal tap test before the first spin (I-7c) |
| Eccentric limit speed | met at nominal compliance; at +25 % compliance 2618-2718 rpm against 2756 needed | compliance pull test and pre-set trim (I-7c) |
| Blade spar at the lower pivot bushing | audit estimate 1.68 against 2.0; FE not run | first item of the next FE batch |
