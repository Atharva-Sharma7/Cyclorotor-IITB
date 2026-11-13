# CFD Results: v16 Rotor, 2D URANS (OpenFOAM Foundation v14)

Date: 2026-11-07. Status: **screening level** (coarse mesh, wall functions, no BL prisms). The numbers are trustworthy for *trends and design decisions*, not as final absolute predictions. The production path (BL O-grid, mesh and time-step independence, validation) is in `CFD_methodology.md`.

## 1. Setup (as run)
| Item | Value |
|---|---|
| Solver | OpenFOAM v14 (openfoam.org) `foamRun`, `incompressibleFluid`, PIMPLE (3 outer, 2 inner), backward time |
| Turbulence | k-ω SST, wall functions (`omegaWallFunction`, `nutLowReWallFunction`) |
| Geometry | v16 mid-span section: 4 × NACA 0015 (open TE), c = 70 mm, R = 110 mm, pivot 25 % c; shaft Ø15 |
| Mesh | Gmsh, 109 k cells, 1 cell thick (2D); far field 20 R; airfoil surface ~0.8 mm, no BL prisms; max non-orthogonality 34°, skewness 0.52 |
| Motion | NCC sliding interfaces; `multiSolidBody`: rotor `rotatingMotion` (1880 rpm, clockwise); blades `multiMotion` = rotation + `sixDoFMotion` with the **exact four-bar pitch table** (repeat, 360 points/rev). NCC coverage 1.000 throughout |
| Time step | 1° of rotor rotation per step (8.87 × 10⁻⁵ s); max Courant ≈ 20 (near-wall cells) |
| Run | 6 revolutions on 8 cores, 19 min wall; averages over the last 2 revolutions |
| Generator | `tools/cfd/make_cyclo2d.py`; post-processing `tools/cfd/post_forces.py` |

## 2. Results
Forces per 1 mm span are scaled ×250 to the 250 mm blade span (2D, infinite-span equivalent).

| Case | Linkage | Pitch range | 2D thrust | Direction | Aero power | Power loading | FM (A = 2Rb) | Convergence |
|---|---|---|---|---|---|---|---|---|
| **B0 (as-built v16)** | e 14, L 115.08 | +45.7 / −27.1° | **8.38 N** | 89.7° | 101.5 W | 0.083 N/W | **0.66** | 10 rev, flat from rev 5, last-cycle Δ +0.2 % |
| E15 | e 15, L 114.65 | +47.9 / −30.6° | 9.54 N | 89.4° | 139.0 W | 0.069 N/W | 0.58 | 10 rev, last-cycle Δ +0.6 % (still creeping, ≈ +1 % possible) |
| E16 | e 16, L 114.30 | +50.6 / −33.8° | 9.47 N | 94.7° | 159 W | 0.060 N/W | 0.51 | 10 rev, last-cycle Δ +0.8 % (slower settling, consistent with stall onset at 50° top pitch) |
| **E15** (added 2026-11-07, see §4a) | e 15, L 114.65 | +47.9 / −30.6° | **9.59 N** | 89.0° | 140 W | 0.068 N/W | 0.58 | 10 rev, last-cycle Δ +0.6 % (per-rev mean still rising slowly: 9.29, 9.45, 9.51) |

Blade-mean forces are equal within ±5 % (2.06–2.29 N), as expected for a periodic solution.

### Cross-check against the low-order model (independent method)
LOM-1 with the same first-harmonic schedule predicts 7.8–9.2 N (two calibrations) at 1880 rpm. **The CFD thrust of 8.36 N lies inside that band.** LOM-1 power (165–206 W) is higher than the CFD's 100 W. Two reasons:
- 2D CFD overpredicts efficiency because it has no tip or end losses: 3D/2D power ≈ 1.03–1.20 [CFD 0208].
- The coarse wall-function mesh under-resolves skin friction.
Power is therefore the less certain quantity.

## 3. Design consequence
- 3D estimate at 1880 rpm (2D→3D thrust factor 0.95–0.99): **≈ 7.9–8.3 N**, below the 12 N design point. The earlier 12 N at 1880 rpm came from a symmetric ±40° schedule; the as-built four-bar has a 36° first-harmonic amplitude plus bias, and asymmetric pitching trades thrust for power loading [FT 0101].
- Options:
  - (a) Raise the rated speed to ≈ 2290 rpm (T ∝ rpm²). The cost is centrifugal loads ×1.48 and 4P moving towards the 146 Hz rotor mode (Campbell at 2400 rpm: 9 % margin).
  - (b) Increase the eccentricity to 16 mm (+50.6/−33.8°). **Result (E16): +13 % thrust for +59 % power** (FM 0.67 → 0.51). This matches Benedict's finding that 50° top/20° bottom is worse than 45/25 (stall) [FT 0101].

## 4. Decision (2026-11-07)
Scaled to 12 N, with thrust ∝ rpm² and power ∝ rpm³, and the 3D factors applied (thrust ×0.97, power ×1.10):
| Option | Rated rpm for 12 N | Aero power at 12 N |
|---|---|---|
| **B0: keep e = 14 (as built)** | **≈ 2290** | **≈ 200 W** |
| E16 | ≈ 2150 | ≈ 260 W |

- **Recommendation: keep the as-built e = 14 mm linkage and raise the rated speed to ≈ 2290 rpm.** About 60 W less power means a lighter motor and battery margin.
- Consequences that must be re-checked:
  - Centrifugal loads ×1.48. Spar 69 → ≈ 102 MPa, Tsai–Wu ratio ≈ 2.5, still OK.
  - Campbell: at 2290–2400 rpm, 1P margin ≥ 1.45 is OK, but **4P (153–160 Hz) approaches the 146 Hz rotor mode (4–9 %)**.
  - Belt ratio and motor speed.
- Compromise to evaluate: **e = 15 mm** (+47.9/−30.6°) to bring the rated speed below about 2200 rpm.
- The slotted eccentric (12–16 mm) lets the build phase choose experimentally.
- **Thrust direction:** ≈ 91–95° from +y for eccentric angle 0, i.e. the thrust points roughly 90° ahead of the eccentric offset direction for clockwise rotation. That is the vectoring calibration offset (trim with the turntable).

## 4a. Update 2026-11-07 (late): e = 15 mm compromise evaluated
The E15 case was run (same mesh, solver and settings as B0/E16; 109 k cells, 10 rev on 8 cores) but was not post-processed in the original session. Post-processed afterwards with `tools/cfd/post_forces.py --revs_avg 2` (same 2-rev averaging as the table above; re-running B0 and E16 this way reproduces 8.36 N / 100 W and 9.49 N / 159 W). The §4 text above is kept unchanged.

**Result [CFD]:** 9.59 N 2D, 140 W, FM 0.58, thrust direction 89.0°. E15 gives slightly *more* thrust than E16 (+1 %) for 12 % less power, consistent with E16 being past stall onset at 50° top pitch. Relative to B0: +15 % thrust for +40 % power.

Scaled to 12 N with the §4 method (thrust ∝ rpm², power ∝ rpm³, 3D factors thrust ×0.97 and power ×1.10) [CALC]:

| Option | Rated rpm for 12 N | Aero power at 12 N | Centrifugal load vs 1880 rpm | 4P vs nearest stationary-frame mode (`campbell_v16.csv`, interpolated) |
|---|---|---|---|---|
| B0, e = 14 | ≈ 2290 | ≈ 200 W | ×1.48 | 4P 152.7 Hz vs ≈ 147.5 Hz → ≈ 3.5 % **above** |
| **E15, e = 15** | **≈ 2135** | **≈ 226 W** | **×1.29** | 4P 142.3 Hz vs ≈ 149.7 Hz → ≈ 5 % **below** |
| E16, e = 16 | ≈ 2150 | ≈ 260 W | ×1.31 | 4P 143.3 Hz vs ≈ 149.4 Hz → ≈ 4 % below |

What this changes:
- E15 meets the "rated speed below about 2200 rpm" goal of the compromise and lowers centrifugal load (spar ≈ 69 → ≈ 89 MPa instead of ≈ 102 MPa), for about 26 W more than B0.
- **It does not fix the vibration margin.** The 4P blade-passing excitation sits about 5 % from the ≈ 146–152 Hz rotor mode (f4 in the Campbell data, which falls with rpm), versus ≈ 3.5 % for B0. Neither option reaches a typical 10 % separation target, so the mode needs moving (stiffening) whichever linkage is chosen, or the rated speed must avoid ≈ 2050–2350 rpm.
- E15 thrust was still creeping up (+0.6 % last cycle), so its true periodic value is likely a few tenths of a newton higher than 9.59 N. That slightly favours E15 but does not change the comparison.
- The B0 vs E15 choice therefore turns on 26 W of power (motor and battery) against 155 rpm of speed (centrifugal load, belt ratio and motor kV). It is left open for the team; the slotted eccentric (12–16 mm) still allows choosing it experimentally.
- Mode frequencies above are interpolated between the 2000 and 2400 rpm Campbell points; re-run the Campbell analysis at the chosen rated speed.

## 5. Data
Raw force histories and run logs: `cfd/results/cyclo2d_nobl/` (B0), `cfd/results/cyclo2d_e15/` (E15) and `cfd/results/cyclo2d_e16/` (E16).

## 6. Still required before quoting final numbers
1. Wall-resolved mesh (structured airfoil O/C-grid, y+ ≈ 1). The Gmsh BL fan approach failed at the TE (see methodology v0.3).
2. Mesh independence (3 levels, GCI) and time-step independence (1°, 0.5°, 0.25°).
3. Validation case (Irwin et al. benchmark, `CFD_validation_plan.md`).
4. Domain-size check (10 R / 20 R / 40 R).
5. 3D correction: use the literature band, or one coarse 3D run.

## 7. Three-way linkage comparison (added 2026-11-07, all cases 10 revolutions)
Scaled to 12 N with thrust ∝ rpm², power ∝ rpm³, 3D factors (thrust ×0.97, power ×1.10), 10 % structural tare:
| Linkage | 3D thrust @1880 | rpm for 12 N | Aero / shaft power | Centrifugal vs 1880 | Spar σ (FEA) | 4P margin to nearest rotor mode (Campbell) |
|---|---|---|---|---|---|---|
| **B0 e = 14** | 8.13 N | **2284** | **200 / 223 W** | ×1.48 | 99 MPa | **3 %** (152.3 vs 147.5 Hz) |
| E15 e = 15 | 9.25 N | 2141 | 226 / 251 W | ×1.30 | 88 MPa | 5 % (142.7 vs 149.5 Hz) |
| E16 e = 16 | 9.19 N | 2149 | 261 / 290 W | ×1.31 | — | — |

Findings:
1. **E16 is dominated.** It gives no more thrust than E15 for 35 W more power (stall onset at the 50° top pitch).
2. **B0 vs E15:** B0 saves about 28 W of shaft power (lighter motor, longer endurance). E15 needs 143 rpm less and has 13 % lower centrifugal loads.
3. Both pass statics at their rated speed (spar 88–99 MPa, Tsai–Wu ratio ≈ 3.5; hub 0.35 mm; 1P margin ≥ 58 %).
4. **Both fail a 10 % 4P separation target** against a rotor mode at about 148–150 Hz (rotating frame about 184–186 Hz, nearly speed-independent, so a structural mode, not the shaft). The cage model counts the blade-skin torsion box as mass only. Including the skin bending stiffness is expected to raise this mode, and it is the first action. If it does not raise it enough, stiffen the spar (9 × 7) or adjust the rated speed.

**Decision:**
- **Nominal linkage stays e = 14 mm (B0)**, rated **12 N at ≈ 2290 rpm, ≈ 223 W shaft**.
- The slotted eccentric keeps **e = 15 mm as the "thrust-margin" setting**: about +14 % thrust at the same rpm for about +37 % power. Final choice comes from bench tests (`experimental_testing_plan.md`).
- Required follow-ups: re-size the motor and belt for 223 W at 2290 rpm (torque ≈ 0.93 N·m); cage FEA with blade-skin stiffness for the 4P mode.
