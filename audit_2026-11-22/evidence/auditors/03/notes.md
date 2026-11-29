# Auditor 03: derivations, hand-off and limits

Area: pitch kinematics, mechanism loads, turntable and actuator, vectoring, control, error budget.
Detail per finding is in `findings.json`; the coverage ledger is `checked.csv`.

## 0. Load set recommended to the other areas (`recommended_loads.csv`)

Use mass set B for every area:
- v21.1 STEP/CSV parts as drawn, with the four different crank pins and the rod and bearing mass;
- skin + 32 kg/m3 foam blade distribution (the project's own construction and blade FEA);
- no balance mass, 505.1 g;
- e = 14 mm; CFD pivot moment x 0.95.

| at 2480 rpm | without bushing friction | with friction (mu 0.09) | at 2505 rpm, with friction |
|---|---|---|---|
| turntable mean / peak / RMS (N m) | -0.146 / 0.571 / 0.261 | -0.281 / 0.714 / 0.356 | -0.286 / 0.729 / 0.363 |
| pin resultant mean / peak (N) | 61.1 / 100.9 | 63.1 / 109.3 | 64.4 / 111.5 |
| pin mean along / across the slot (N) | 60.2 / -10.4 | 59.8 / -20.0 | 61.0 / -20.5 |
| rod compression end / mid, tension (N) | -45.9 / -42.3, +59.4 | -49.6 / -46.1, +63.5 | -50.6 / -47.0, +64.7 |
| crank moment (N m) / crank-pin force (N) | 1.289 / 52.3 | 1.378 / 55.8 | 1.406 / 57.0 |
| lower bushing mean / peak (N) | 158 / 178 | 158 / 180 | 161 / 184 |

- For sizing (actuator, fatigue, bearings, coupons) use the last column.
- For the report use the two 2480 rpm columns. The frictionless column is the floor that does not depend on the assumed grease coefficient.
- Do not add the friction power on top of the 10 % tare without removing it from the tare (A06-024).
- If the team keeps the balance-on-pivot requirement, set B no longer applies: use case C or D in `loads_for_structures.csv` and the higher module mass.

Reconciliation of the turntable peak (`run_reconcile.py`, `reconciliation.json`):

| model at 2480 rpm | this model (N m) | other auditor (N m) |
|---|---|---|
| uniform blade, equal pins, massless rod, 2D CFD moment | 0.346 | 0.347 (A02-002), 0.316-0.350 (A01-002) |
| the same + rod and bearing mass | 0.368 | 0.370 (A06-002/016) |
| the same + friction | 0.504 | 0.513 (A06-002) |
| + unequal crank pins as drawn (frictionless) | 0.531 | not modelled by them |
| + skin + foam, aero x 0.95 = recommended | 0.571 without / 0.714 with friction | - |
| recommended set if the team equalises the pins | 0.410 without / 0.552 with friction | - |

The methods agree to within 2 %. The higher recommended values come only from two as-drawn features the others kept simplified.

Re-verified by the coordinator and only referenced here: CFD power (A01-001, A02-001, A06-001), LOM-1 settings and frame (A01-007/008, A02-004/008), V3115 fallback (A06-004/005), Pololu data (A06-007).

## 1. Conventions (confirmed consistent in CAD, CFD and LOM-1 via the mirror)
- Rotor axis is z. The rotor turns clockwise. Azimuth `az` is CCW from +x. Eccentric E = e(cos eps, sin eps).
- The crank points to the leading edge, so theta > 0 is nose-out.
- Thrust direction in the module frame is atan2(Fy, Fx). The project's post-processor prints atan2(Fx, Fy).
- LOM-1 is a CCW model: a module-frame force is (Fx, -Fy) of the LOM-1 force. `analyse_v18.py` forgot this (A03-013).
- The kinematics are correct. My circle-intersection solver matches the 1440-row AutoCAD export to 7e-7 rad and the CFD motion tables to 1e-6 deg.

## 2. Balance equations (dyn03.py)
Each chain has six unknowns: pivot reaction, rod force at the crank pin, rod force at the eccentric pin.

Blade + spar + plug + crank + pin, about the moving pivot P:

    (C-P) x F_C + M_aero + M_friction = sum_k [ (X_k-P) x m_k a_k + I_k alpha ]

Rod + crank bearing, about E (fixed):

    (C-E) x F_C = -sum_k [ (X_k-E) x m_k a_k + I_k alpha_rod ]

Pin, turntable and shaft:

    F_pin = -sum_chains F_E
    tau   = (E x F_pin)_z
    Q     = sum_chains [ P x F_P + M_friction ]          (motor torque on the cage)

Centrifugal pitching moment (contained in the first equation): m x_cg Omega^2 R cos(theta). There is no propeller moment in a planar section and the Coriolis force has no moment about P. It does load the spar (A03-025).

Energy for the whole mechanism (the turntable is fixed, so the pin does no work in the module frame):

    P_shaft = Omega <M_O,aero> + <sum -M_P theta_dot> + D_pivot + main-bearing and windage losses
    <tau>   = -( <sum -M_P theta_dot> + D_pivot ) / Omega

So the mean turntable torque is zero only if the pitching motion exchanges no net work. CFD says 31.2 W at 2284 rpm.

Aerodynamic pivot moment from OpenFOAM (CofR is the fixed initial pivot):

    M_P(t) = M_CofR(t) - ((P(t) - CofR) x F(t))_z

Verification:
- LOAD-1 is reproduced to 1e-10 in its limit case (point-mass body, massless rod, no aero).
- The instantaneous power balance closes to 2e-8 W, the angular-momentum balance to 6e-11 N m.
- The pivot moment agrees with integration of the archived wall-pressure field to 0.2 %.

## 3. Load cases
| case | blade mass distribution | added mass | x_cg of the pitching assembly (mm aft) | module mass (g) |
|---|---|---|---|---|
| A | CAD uniform 129 kg/m3 | none | 4.0 / 3.5 / 3.0 / 2.5 | 505.1 |
| B (central) | skin + 32 kg/m3 foam, as in the project's own blade FEA and DFMA | none | 5.5 / 4.9 / 4.4 / 3.9 | 505.1 |
| C | B, whole assembly balanced on the axis | 34.4 g | 0 | 539.5 |
| D | B, blade + spar balanced (the wording of p33) | 59.6 g | -1.9 to -2.6 | 564.7 |

Central aero: production CFD phase average x 0.95 x (n/2284)^2. Central friction: mu 0.09 (greased iglidur J on steel).

The raw CFD samples carry a numerical force oscillation with a period of 0.5 deg (about three time steps): the knots of the linearly interpolated motion table (A01-015). Sampling them on a 0.5 deg grid aliases (+18 % on Fx), so `cfd03.resample` band-limits to 36 harmonics and preserves the time mean. Anyone re-using the per-blade files must do the same.

## 4. Corrected loads for the structural auditors and the coordinator
Full table with ten cases: `loads_for_structures.csv`.

| quantity | used in report | B inertia only 2480 | B + CFD, no friction 2480 | **B central 2480** | B central 2505 | bound (B, 2505, 2D aero, mu 0.18) |
|---|---|---|---|---|---|---|
| turntable mean (N m) | 0 | 0 | -0.146 | **-0.281** | -0.286 | -0.431 |
| turntable peak (N m) | 0.163 | 0.392 | 0.571 | **0.714** | 0.729 | 0.884 |
| turntable RMS (N m) | - | 0.191 | 0.261 | **0.356** | 0.363 | 0.488 |
| pin resultant mean (N) | 37 | 59.0 | 61.1 | **63.1** | 64.4 | 67.9 |
| pin along / across slot, mean (N) | 37 / 0 | 59.0 / 0 | 60.2 / -10.4 | **59.8 / -20.1** | 61.0 / -20.5 | 60.6 / -30.8 |
| pin resultant peak (N) | 53 (design 70) | 95.2 | 100.9 | **109.3** | 111.5 | 120.6 |
| largest single rod on pin (N) | - | 45.5 | 59.4 | **63.5** | 64.7 | 69.4 |
| rod axial (N) | -34.3 / +20.1 | -52.0 / +45.5 | -45.9 / +59.4 | **-49.6 / +63.5** | -50.6 / +64.7 | -54.2 / +69.4 |
| crank moment max (N m) | 0.829 | 1.396 | 1.289 | **1.378** | 1.406 | 1.496 |
| crank-pin force max (N) | 35 | 58.1 | 52.3 | **55.8** | 57.0 | 60.6 |
| lower bushing mean / peak (N) | 98 | 171 / 191 | 158 / 178 | **158 / 180** | 161 / 184 | 161 / 188 |
| moment on the 6800 (N m, peak) | 1.3 | 2.15 | 2.12 | **2.27** | 2.32 | 2.48 |
| eccentric-pin bending stress, 4 mm (MPa) | - | 202 | 191 | **204** | 208 | 222 |

Heights (mm, CAD z): rod bearings on the eccentric -25/-30/-35/-40; crank-end bearings -25.5/-30.5/-35.5/-40.5; crank face -19.5; insert boss top -43; 6800 centre -52.5; bushing centres -4.5 and 260.5.

Contribution to the 2480 rpm torque peak: 0.160 -> +0.020 rod mass -> +0.160 unequal pins -> +0.052 mass distribution -> +0.179 CFD moment -> +0.143 friction = 0.714 N m.
The contributions are not independent (peaks do not add linearly in another order).

Gear direction rule used (i = 68/15, eta 0.85):
- motor drives against the load: T = tau/(i eta);
- load drives (holding, over-hauling): T = tau eta/i (the exact back-drive value is 2 - 1/eta = 0.82 in place of 0.85).

Quantities for the other areas:
- Power: multiply every CFD-derived power by 1.1743 (2284/2480 production mesh), 1.1670 (1880 production mesh), 1.107 (B0), 1.080 (E15), 1.066 (E16).
- Motor current: I = 1 + (I_reported - 1) x 1.1743.
- T/W with ballast dm: 13.09 / ((505.1 + dm) x 0.00980665); it crosses 2.5 at dm = 28.8 g.
- Eccentric shift per newton: cage 0.0323 mm/N at the rod level (the project's FEA gives 0.0336), 0.0137 mm/N per newton of mid-span thrust, frame 0.009 mm/N.

## 5. What is an identity and what is a prediction
- Identity: phi_T = eps + phi0 and |T| independent of eps, for an axisymmetric rigid rotor in free air. Also LOM-1's independence of phi0 from rpm.
- Prediction, unresolved: phi0 itself (+0.5 wall-function, +4.9 at 8 turns and +9.1 drifting on the production mesh, +21.8 LOM-1), its speed dependence, the structural shift of -2 to -5 deg, and any real-rotor constancy of |T|.
- Never shown: closed-loop bandwidth, rotor-speed loop bandwidth, continuous actuator duty, accuracy of 1 deg class.

## 6. Assumptions and their effect
- 2D URANS pitching moment, not validated. The wall-function cases give about 35 % less pitching power than the production mesh. Conclusions on the actuator hold with inertia alone.
- 3D factor on M_P: 0.95 assumed. No data.
- k_P applied to the total power. Without a 3D factor on the pitching part the shaft power is 387.7 W, not 403.3 W.
- Friction on a CFRP journal is unknown (0.04–0.18 covered). Grease film and break-in are not modelled.
- Rigid links. The pitch natural frequency is estimated at 400–600 Hz against 41–165 Hz excitation, so amplification is under about 10 % (not included).
- Constant rotor speed. Torque ripple at the belt is not resolved between rotor and motor inertia.
- rho 1.2 as in the CFD. Aero loads are 2 % higher at 1.225.
- Structural margins in A03-004, 005 and 007 are scaled with the project's own linear rules or a re-solved beam model. They are not new FEA.

- The CAD crank has no crank-pin bore (A03-044): 0.16 g per crank is counted twice; under 2 % effect on the loads.
- Rotor, frame and turntable are treated quasi-statically. Backlash rattle under the 1P/4P reversals could add impact loads.

## 7. Not verified, and what would settle it
1. Absolute phi0 and its rpm law: continue the production runs until Fy is periodic (the trend suggests well over 20 turns), then measure in BT-7/BT-8.
2. Medium-mesh GCI and time-step sensitivity of M_P and pitching power: the runs are not in the repository. The WSL job was not touched.
3. Crank, crank-pin, blade and insert stresses: re-run `final_checks_v21_1.py` with the corrected sign, body forces and loads.
4. Bushing friction and wear on CFRP: rig at 158/180 N, +/-36 deg, 41 Hz.
5. Continuous torque and fatigue life of the gearmotor under 41/165 Hz reversals: no maker data; bench test.
6. 6800 tilt and clearance effect on e and direction: static load test of the turntable.
7. Collision sweeps: AutoCAD was not run. Radial and level clearances looked plausible from the STEP positions.
8. Gearbox backlash (3 deg), hall repeatability and phi0 repeatability (1 deg) are [HYP] inputs in the budget, with no source.

## 8. Reproduce (in this folder, one at a time, single thread)
    python -B run_kin.py
    python -B verify_cad_kin.py
    python -B verify_motion.py
    python -B run_cfd.py            # writes work/*_phase.npz, needed by the rest
    python -B run_cfd_checks.py
    python -B verify_npz2.py
    python -B step_props.py         # gmsh OCC import of the STEP, no meshing
    python -B verify_dyn.py
    python -B run_loads.py
    python -B beam_coupling.py
    python -B run_derived.py
    python -B run_propagation.py
    python -B run_vectoring.py
    python -B run_lom2284.py
    python -B run_crank.py
    python -B run_fixed_frame.py
    python -B run_fold_project_rule.py
    python -B run_misc.py
    python -B run_blade_peak.py
    python -B run_reconcile.py
    python -B write_recommended.py
    python -B build_deliverables.py
    python -B build_checked.py
    python -B -X utf8 validate_deliverables.py
    cd work/proj && python -B -m pytest tools/tests -q -p no:cacheprovider     # 54 passed

Sources used from the web (generic part data only):
- https://www.pololu.com/product/5200/specs, https://www.pololu.com/product/5200, https://www.pololu.com/product/4796/specs, https://www.pololu.com/product/5198/specs
- https://www.igus.com/info/iglide-material-j, https://www.igus.eu/plain-bearing/wiki/px-v-value-and-lubrication
- https://www.oss.nsk.com/6800-apn.html (via search result text)

Nothing under C:/CycloProp or in Downloads was written. All copies and outputs are in this folder.
