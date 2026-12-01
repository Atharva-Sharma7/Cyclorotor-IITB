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
| Crank-spar cross-pin joint, bond not credited (12 mm crank) | static, FE fine mesh, loads scaled to the 12 mm crank mass | spar bearing 2.63 / **2.54**; pin 2.99 / 2.89; crank wall bearing 4.94 / 4.77; spar shear-out 4.63 / 4.34 | 1.5 | meets |
| Cross-pin hole in the 12 mm crank ring, after a bond failure | fatigue, bearing-load FE, whole joint load through the pin, statics from the 12 mm crank mass | 3.42 / **3.29** | 1.5 | meets |
| Crank-spar bond | share of the joint load while the bond holds | the pin carries 3.3-3.5 % | — | the pin is the second load path |
| Eccentric pin, clamped | fatigue, FE, converged | above the collar 3.25 / 2.88; shank 5.86 / 5.54 | 1.5 | meets |
| Turntable insert, 6061 | fatigue, FE, edge-refined | 2.32 / 2.07 (lower estimate on the sharp edge; R0.5 added on drawing 06) | 1.5 | meets |
| Strut spigot joints | bond shear, FE, 252 N strut load | average shear 5.39 MPa: 1.48 on the 8 MPa average-shear allowable | average shear within the 8 MPa allowable | meets the average-shear rule |
| Blade spar, 8 × 6.4 CFRP, with the root plug | static and fatigue, FE at 2490 rpm (blade and spar unchanged since CAD v21.1 rev 6) | static 2.28 on the 150 MPa allowable, mid-span governs (root peak 44.7 MPa); fatigue 5.05 | 2.0 static, 1.5 fatigue | meets (static about 2.25 at the 2505 rpm top of the band) |
| Rods, 2.0 mm QI CFRP | Euler buckling, pinned ends, at the crank-eye compression of 48.7 / 56.4 N (`tools/fea/rerun_2026_11_26/loads/README.md`) | 3.06 / 2.64 | 2.0 | meets |

## 5.3 Checks handled at commissioning

These are listed in the build-phase plan (`docs/research/manufacturing_assembly_plan.md`, §7) rather than closed by analysis:

| Item | Status | Build-phase step |
|---|---|---|
| Crank pin at the press-fit exit | meets at Kf 1 (2.88 / 2.74); depends on a fretting factor with no handbook value | slip-fit option on drawing 05; inspection I-9 |
| Rotor modes | Python modal model; CalculiX cross-check not established | modal tap test before the first spin (I-7c) |
| Eccentric limit speed | met at nominal compliance; at +25 % compliance 2618-2718 rpm against 2756 needed | compliance pull test and pre-set trim (I-7c) |
| Blade spar at the lower pivot bushing | audit estimate 1.68 against 2.0; FE not run | first item of the next FE batch |
