# Linkage load set, CAD v21.3, re-run of 26 Nov 2026 (task 1)

**Status:** done for the 115.08 mm rod. The 113.5 mm rod has its kinematic and inertia parts only; its CFD (`cyclo2d_og_rod1135`) is still running.

- The envelope for the crank / pin / insert FEA is in **`LOADS.md`**.
- Nothing was measured. Every value is a model prediction from the inputs listed below.
- No existing file was changed.
- The preparation notes written during the pause (26 Nov, 19:40) are replaced by this file. Their content is in §2 and §3.

## 1. Method

Rigid-body Newton-Euler model of one pitching assembly and its rod (`linkage_model.py`), solved over a revolution on a 3600-point azimuth grid.

**Kinematics.** Exact four-bar with R 110, crank 25, rod L, e_eff 14.0 mm, using the CAD branch (`c211:solve`). The schedule matches `tools/cyclo/vectoring.py` to 3e-15 rad and the CAD crank-pin positions in the STEP to 1.3e-9 mm. Rates come from spectral derivatives.

**Pitching assembly B** (blade shell, spar, root plug, crank with its Ø4 bore, crank pin), moments about the moving pivot:

    a T (c x u)_z + a Q (c . u) = (S x a_P)_z + I_P α_b - M_aero - M_fric

**Rod body R** (CFRP rod with mass + crank-end 684ZZ) turns about the fixed eccentric:
- its transverse end force is Q = I_E α_rod / L;
- the force on the eccentric pin is -(F_C + m_R a_G,R).

**Bushing reactions.** Each part is lumped at its own z centroid, the aero force at mid-span, and the rod force at the 684ZZ centre. The reactions come from force and moment balance about the bushing centres (z -4 and 261).

**Friction.** M_fric = -μ · 4 mm · (|F_lo| + |F_hi|) · sign(θ̇), iterated to 1e-10 N·m (7 iterations).

**Rotor.** The four blades are superposed at 90° spacing, with rod level j on blade j.

**Aerodynamics** (`cfd_blade_loads.py`), from the production 2D CFD `cfd/results/cyclo2d_og_prod`:
- each blade's force and moment, moved from the fixed CofR to the moving pivot;
- last 2 revolutions, all four blades pooled;
- time-weighted least-squares Fourier fit with 36 harmonics;
- scaled x 250 (the case is 1 mm deep, `span = 0.001`) and x (rpm/2284)²;
- applied at the pivot, uniform over the span (2D).

**Cases.**
- Blade {U16, SF16, U14, SF14};
- e_eff {14.0, 14.4};
- rpm {2495, 2505};
- μ {0, 0.09};
- aero factor {0, 0.85, 1.0, 1.25}.

That makes 128 cases at 115.08 mm and 32 inertia-only cases at 113.5 mm.

## 2. Inputs and sources

| Input | Value | Source |
|---|---|---|
| Geometry and z levels | R 110, a 25, L 115.08, e 14; crank z -19.5..-15.0; pin -42.5..-15.0; 684ZZ centres -25.5 / -30.5 / -35.5 / -40.5; MR84ZZ -25 / -30 / -35 / -40; bushings -8..0 and 257..265; blade 4..254; insert boss top -43 | `cad/v21_3/cyclorotor_v21_3.lsp`; z values confirmed on the STEP (`mass_props_v21_3.json`) |
| CAD blade solid | 14.502 g; CG 13.079 mm aft of the pivot; Izz about the pivot 6613 g·mm² | STEP via gmsh (`mass_props_v21_3.py`). The 40-point CAD polygon reproduces the area, centroid and inertia exactly |
| **Blade used: 16.13 g (primary)** | Expected-build blade: skins 12.11 + core 3.34 + spar bond 0.36 + end seals 0.32 g | Audit A07-004 ("likely"), the basis of the 534 g T/W mass; coordinator instruction of 26 Nov |
| **U16** (uniform) | 16.13 g at the CAD solid's density distribution: CG 13.079 mm aft, Izz scaled x 16.13/14.50 | Assumption: lay-up growth spread like the solid |
| **SF16** (skin and foam) | Skins 12.11 g on the outer profile (perimeter 143.97 mm, centroid 16.825 mm aft, 722.85 mm² per mm of length about the pivot); core and seals 3.66 g like the solid; bond 0.36 g at r 4. Assembly CG 4.40 mm aft; I_P 13 195 g·mm² | A07-004 split; the profile is the CAD polygon |
| U14 / SF14 (sensitivity) | CAD 14.50 g uniform; or skin 11.13 + core 3.37 g | CAD; audit A04 (the 25 Nov basis) |
| Spar, root plug | 8.064 g and 0.608 g on the axis | STEP |
| Crank | 3.344 g, CG 14.34 mm from the pivot (S 47.96 g·mm) | STEP crank 3.503 g minus the Ø4 x 4.5 bore that the CAD leaves out (A07-006). Hand check of the LISP link: 3.503 g / 47.96 g·mm |
| Crank pin | 2.7128 g, z -42.5..-15.0, at 25 mm | STEP; V21_3_INPUTS.md |
| Rod (2.0 mm) | 2.6380 g, CG 54.756 mm from the crank-pin centre, Izz_G 4090 g·mm² | STEP (matches V21_3_INPUTS.md) |
| 684ZZ | 1.0 g at the crank pin, rod side | LISP `C211_684_G` [HYP, catalogue class] |
| MR84ZZ | 0.55 g | Not needed: its centre is fixed |
| Retainer | Not included | Not chosen (V21_3_INPUTS.md) |
| Aero | 2D CFD per blade; 2284 rpm, ρ 1.20 kg/m³, e 14, L 115.08 | `cyclo2d_og_prod` (forces_blade1..4, case_meta.txt) |
| Friction | μ 0.09 greased, on r 4 mm | CHANGES.md v21.2 §9 (iglidur X greased); audit A03 |
| Speeds | 2495 nominal, 2505 top, 2515 watchdog | CHANGES.md v21.2 fix 1 |
| 113.5 mm rod | 2.609 g, CG 53.97 mm from C, Izz_G 3950 g·mm² | **Approximation:** strip + two end lumps fitted to the CAD rod, strip shortened 1.58 mm. Not in CAD |

**CFD fit quality.**
- The fitted per-blade means reproduce `post_forces` (blade 1: 3.28 / 0.59 N).
- The pitching power is 31.16 W both from the fit and sample by sample (the audit had 31.2 W).
- The mean pivot moment is 0.127 N·m per blade (audit A04: 0.128).
- Changing to 24 or 48 harmonics, or to 4 revolutions, moves the peak moment by at most 0.6 % and the peak force by at most 1.8 %.
- What the fit leaves out is the 0.5° numerical oscillation of the raw samples: 16 % of the RMS force and 32 % of the RMS moment.

## 3. Errors found in the old load models

| Old model | Problem | Treatment here |
|---|---|---|
| LOAD-1 (`tools/cyclo/vectoring.py`) | v18 default masses; massless rod; x_cp = 0 (no aerodynamic pitching moment); no friction | Current masses from the STEP, rod with mass, CFD moment, friction |
| 25 Nov torques (`fixes_2026_11_25.py`) | The uniform and skin-and-foam cases had different rod and aero bases; 14.5 g blade; pin mass not stated | One basis. Reconstructed and stepped, §5 |
| Fold-model F(e) (`post_netload.py`) | Magnitude instead of the component along the slot; no aero or friction | Vector form (task 2) |

## 4. Results (design case, 2505 rpm; full table in `LOADS.md`)

| Quantity | Value | Target | Verdict |
|---|---|---|---|
| Rod compression, crank eye (design / bound) | 48.7 / 56.4 N | Buckling SF ≥ 2 with P_cr 149.0 N (QI 50 GPa, 6 x 2, pinned, 115.08) | **Pass: 3.06 / 2.64** |
| Rod tension (design / bound) | 65.4 / 77.0 N | none set | - |
| Crank-pin force (design / bound) | 55.0 / 62.6 N, 106-107° from the crank axis | For the FEA (pending) | - |
| Crank moment into the spar | 2.13 N·m total; 1.34 N·m from the rod force alone | For the FEA | - |
| Eccentric-pin resultant | Mean 67.7 N along / -21.7 N across the slot; peak 110.4 N (bound 120.7 N) | For the FEA | - |
| Insert / pin bending at the boss top | 1.56 N·m (bound 1.76) | For the FEA | - |
| Turntable torque peak, μ 0.09 / μ 0 | 0.610 / 0.454 N·m (bound 0.706) | Team rule 2x the #5200 max-efficiency torque | **Fail: 0.62x / 0.83x** (25 Nov: 0.67x / 0.90x). Gearbox limit 1.55x, stall 3.10x (bound 1.34x / 2.68x). The failed team rule was already disclosed |
| Lower bushing time-mean p·v (L 8 / L 7 mm) | 1.17 / 1.34 MPa·m/s (bound 1.31 / 1.50) | iglidur X 1.32 dry, about 2.6 greased | **Dry 1.13x at L 8; fails dry at L 7 (0.98x).** Greased 2.2x / 1.9x. The instantaneous peak p·v is 2.0 (L 8) |
| Lower bushing radial load | Mean 175 N, peak 199 N (bound 216) | - | 8-10 % above the audit's 161 / 184 N, from the heavier blade and pins |

`derived_checks.json` holds the rod, actuator and p·v numbers. The p·v uses the audit method: projected area 8 x L mm, v = 4 mm x |θ̇|. The time mean is the basis of the 25 Nov comparison.

## 5. Checks (`check_loads.py` → `checks_loads.json`)

1. **Newton-Euler residuals.** The accelerations were recomputed independently, by spectral differentiation of the CG positions and body angles:
   - force on the blade 1.7e-9;
   - moment about the CG 2.3e-9;
   - rod moment about E 4e-15;
   - rod force 1.6e-9 (all relative);
   - every blade; SF16 with friction and aero, and U16 at e 14.4.
2. **Energy.** d(KE)/dt equals the power of the pivot force, aero and friction to 4e-8.
3. **Mean turntable torque identity.** −(pitching work + friction dissipation)/Ω gives −0.30423 N·m against the model's −0.30428.
   - Pitching work: 41.1 W.
   - Pivot friction: 38.7 W at 2505 rpm.
4. **LOAD-1 limit case.** Massless rod, no aero, no friction, against `vectoring.link_loads` with the same m, x_cg and I_p:
   - rod force within 2e-7 N;
   - pin resultant within 2e-7 N;
   - torque within 3e-9 N·m.
5. **Centrifugal hand check.** m Ω² R = 30.858 g x 262.32² x 0.110 = 233.6 N. The model's mean radial inertia load is 232.7 N, which equals m Ω² (R + x_G <sin θ>) exactly.
6. **Reconciliation with the audit and 25 Nov.** The auditor 03 values are reproduced within 0.6 % on their basis. The reconstructed basis (not stated in the audit) is: equal pins of the as-drawn mean mass 1.825 g, and a 1.5 mm rod made from the CAD rod minus the 0.5 mm strip (2.159 g). Turntable peak at 2480 rpm:

   | Basis | This model | Audit |
   |---|---|---|
   | Uniform, massless rod, 2D moment | 0.344 | 0.346 |
   | + rod and bearing | 0.367 | 0.368 |
   | + friction | 0.502 | 0.504 |
   | Skin-and-foam, x 0.95 | 0.409 | 0.410 |
   | Same + friction | 0.551 | 0.552 |

   At 2505 rpm, against `fixes_2026_11_25.py`: 0.351 / 0.417 / 0.562 here, against 0.353 / 0.418 / 0.563 there.

**Why the values differ from 25 Nov** (skin-and-foam, turntable peak at 2505 rpm, without / with μ 0.09). Each step adds one change; differences over 3 % are explained by these steps:

| Step | Without friction | With μ 0.09 |
|---|---|---|
| 25 Nov basis | 0.417 | 0.562 |
| Equal pins 2.71 g instead of 1.83 g | 0.428 (+2.6 %) | 0.573 |
| 2.0 mm rod | 0.430 | 0.575 |
| Aero x 1.0 instead of 0.95 | 0.439 | 0.584 |
| 16.13 g blade | **0.454 (+8.9 %)** | **0.610 (+8.5 %)** |

For the uniform blade: 0.351 → 0.400 (+14 %).

The mean pin force along the slot goes 61.2 → 68.2 N (+11 %):
- +4 % from the pins;
- +0.6 % from the rod;
- +6 % from the blade.

The crank-pin force goes 49.7 → 50.9 N without friction, and 53.6 → 55.0 N with it. Heavier pins lower it, and the heavier blade raises it.

**Rod compression.** The 25 Nov rod basis (46.7 N at 2480 rpm, "audit, unbalanced blade, no aerodynamic relief") could not be traced to one audit table. The closest reconstruction gives 48.7 N (+4 %). The current design case without aero gives 51.2 N at 2505 rpm.

## 6. Rod length 113.5 mm: kinematics and inertia only (`loads_L113p5_inertia.json`)

**Pitch** +39.9 / −30.9° (115.08 mm: +45.7 / −27.1°).

Without aero, at 2505 rpm, against 115.08 mm on the same basis:

| SF16, 2505 rpm, no aero | 115.08 mm | 113.5 mm | Ratio |
|---|---|---|---|
| Eccentric-pin peak (μ 0 / 0.09) | 96.6 / 104.9 N | 83.1 / 91.5 N | 0.86 / 0.87 |
| Pin mean along the slot | 66.8 N | 61.2 N | 0.92 |
| Turntable peak (μ 0 / 0.09) | 0.264 / 0.429 N·m | 0.214 / 0.377 N·m | 0.81 / 0.88 |
| Insert moment | 1.27 N·m | 1.17 N·m | 0.92 |
| Crank-pin force | 57.4 N | 57.8 N | 1.01 |
| Rod compression | 51.2 N | 51.7 N | 1.01 |
| Crank moment | 2.11 N·m | 2.08 N·m | 0.98 |
| Lower bushing | 210.2 N | 210.8 N | 1.00 |

The aero part is still to be added (commands in `LOADS.md`). Friction must be recomputed then, because it depends on the total bushing load.

## 7. Files

| File | Content |
|---|---|
| `mass_props_v21_3.py` → `mass_props_v21_3.json` | CAD mass properties per blade and rod (gmsh STEP import, no meshing); pose and polygon checks |
| `linkage_model.py` | Kinematics, mass model, dynamics, rotor superposition |
| `cfd_blade_loads.py` → `aero_og_prod_r2_h36.npz` | Phase-averaged CFD blade loads |
| `linkage_loads.py` → `loads_L115p08.json`, `loads_L113p5_inertia.json`, CSVs | All cases; rod length is a parameter |
| `make_envelope.py` → `envelope_L115p08.json`, `loads_L115p08.png`, CSVs of the governing cases | Design and bound envelope |
| `check_loads.py` → `checks_loads.json` | Verification (§5) |
| `derived_checks.py` → `derived_checks.json` | Rod buckling, actuator, bushing p·v |

Commands (folder `tools/fea/rerun_2026_11_26/loads`, `OMP_NUM_THREADS=2`):

    python -P -E -B mass_props_v21_3.py
    python -P -E -B cfd_blade_loads.py ../../../../cfd/results/cyclo2d_og_prod aero_og_prod_r2_h36.npz
    python -P -E -B linkage_loads.py --rod 115.08 --tag L115p08
    python -P -E -B make_envelope.py
    python -P -E -B check_loads.py
    python -P -E -B derived_checks.py
    python -P -E -B linkage_loads.py --rod 113.5 --aero none --tag L113p5_inertia

## 8. Limitations

1. **Blade mass and distribution are estimates.** The 16.13 g is the audit's "likely" lay-up; A07-004 gives 15.5-24 g as plausible. Blade-driven loads scale roughly with the blade's first moment: SF14 → SF16 raised the pin mean 6 % and the bushing load 8 %. Weigh a blade and measure its CG and pitch inertia (knife-edge and swing test).
2. **2D CFD aero, unvalidated.**
   - No 3D reduction is applied in the design case; the factor 0.85-1.25 is the bracket.
   - ρ 1.20; at 1.225 the aero part is 2 % higher.
   - At e_eff 14.4 the aero comes from the e = 14 CFD (approximation).
   - The pitching moment has the largest numerical uncertainty: the CFD power, which includes the pitching work, is uncertain by 24 %.
3. **Rigid links, quasi-static.** Pitch-mode amplification of up to about 10 % (A03 estimate) and backlash impact are not included. Coulomb friction with a sign switch gives the steps at θ̇ = 0; stick-slip is not modelled.
4. **Other unknowns.**
   - μ 0.09 is an assumed greased value on a CFRP counterface; dry iglidur X on CFRP is unknown.
   - The 684ZZ mass is a catalogue-class hypothesis.
   - The retainer is not included.
5. **Lumped spanwise distribution.** The bushing loads assume simple support at the bushing centres, with uniform spanwise aero and mass.
