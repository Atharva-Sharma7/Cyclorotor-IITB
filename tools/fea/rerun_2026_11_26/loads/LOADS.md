# Linkage load set for the crank, crank-pin and insert FEA (CAD v21.3, rod 115.08 mm)

26 Nov 2026. Model, inputs, checks and limitations: `README.md`. Script: `linkage_loads.py` (rod length is a parameter); envelope: `make_envelope.py` → `envelope_L115p08.json`; figure: `loads_L115p08.png`.

These are predictions from a rigid-body model with 2D CFD aerodynamics. Nothing has been measured. Peaks are rounded away from zero.

## Envelope

**Design case.**
- 16.13 g expected-build blade, skin-and-foam distribution (SF16).
- e_eff 14.0 mm, **2505 rpm** (top of the governed band).
- Pivot friction μ 0.09.
- 2D CFD force and pivot moment × 1.0.
- Rod 115.08 mm.

This case sets every design-set extreme except two, where the frictionless case (μ 0) is higher:
- mean pin force along the slot: 68.2 N against 67.7 N;
- crank root in-plane force: 103.9 N against 99.4 N.

The design column below shows the higher (frictionless) value for these two rows.

**Bound.**
- The worst value over: blade {uniform, skin-and-foam, both 16.13 g} × aero {0, 0.85, 1.0, 1.25} × e_eff {14.0, 14.4 mm} × μ {0, 0.09}, all at 2505 rpm.
- Aero 0 is the "no aerodynamic relief" case.
- At e_eff 14.4 the aero comes from the e = 14 CFD, mapped by azimuth.

**Speed scaling.** All loads scale with rpm²: multiply by **0.99203 for 2495 rpm** and 1.00801 for the 2515 rpm watchdog.

| Quantity (per blade unless stated) | Design max | Design min | Mean / alternating per revolution | Bound | Bound case |
|---|---|---|---|---|---|
| **Rod axial force, strip at the crank eye** (tension +) | **+51.1 N** | **−48.7 N** | −23.8 / 49.9 N | **+62.6 / −56.4 N** | e 14.4, μ 0.09: aero 1.25 (tension), aero 0 (compression) |
| Rod axial force, strip at the eccentric eye | +65.4 N | −40.0 N | −12.8 / 52.7 N | +77.0 / −47.9 N | as above |
| **Crank-pin force, 684ZZ on the pin**, magnitude | **55.0 N** | 0.4 N | 38.6 / 27.3 N | **62.6 N** | SF16, e 14.4, μ 0.09, aero 0 |
| Direction at the design peak | 105.9° from the crank axis, at blade azimuth 173.5°. Almost square to the crank, leaning back towards the pivot | | | 107° (bound peak) | |
| Crank-pin force along the crank (pivot → pin +) | +27.4 N | −34.6 N | +1.2 / 31.0 N | +33.9 / −44.6 N | |
| Crank-pin force across the crank (z × crank +) | +53.4 N | −21.8 N | +31.2 / 37.6 N | +59.9 / −27.3 N | |
| **Crank moment into the spar** about z: rod force + crank and pin inertia | **2.13 N·m** | 0.27 N·m | 1.568 / 0.929 N·m | **2.19 N·m** | SF16, e 14.0, μ 0.09, aero 0 |
| Same, rod force alone (a × F⊥) | +1.34 N·m | −0.55 N·m | 0.779 / 0.938 N·m | +1.50 / −0.68 N·m | |
| Crank root in-plane force: rod force + crank and pin inertia | 103.9 N (μ 0; 99.4 N with μ 0.09) | 20.6 N | 79.7 / 39.4 N | 109.6 N | SF16, e 14.4, μ 0, aero 0 |
| Pin bending at the crank face (z −19.5), blade 4 (longest lever) | 1.33 N·m | ≈ 0 | 0.954 / 0.651 N·m | 1.48 N·m | |
| Same, blades 1 / 2 / 3 | 0.53 / 0.78 / 1.05 N·m | | | 0.59 / 0.86 / 1.17 N·m | |
| **Eccentric-pin resultant**, 4 rods, magnitude | **110.4 N** | 40.4 N | 72.7 / 35.0 N | **120.7 N** | SF16, e 14.4, μ 0.09, aero 1.25 |
| Along the slot (+x opens e) | +107.3 N | +39.2 N | **+67.7 / 34.0 N** (4P amplitude 33.1). Mean 68.2 N with μ 0 | mean up to +72.5 N; peak +116.9 N | |
| Across the slot (+y) | +2.3 N | −43.6 N | **−21.7 / 23.0 N** (4P amplitude 21.7) | mean to −24.5 N; −49.1 N | |
| Single rod on the eccentric pin, at its MR84ZZ level | 65.4 N | 0.3 N | 28.4 / 32.6 N | 77.0 N | |
| **Insert / eccentric-pin bending at the boss top (z −43)**, \|Σ h_j F_j\| | **1.56 N·m** | 0.13 N·m | 0.80 / 0.72 N·m. Components: x 0.711 / 0.671, y −0.228 / 0.561 | **1.76 N·m** | SF16, e 14.4, μ 0.09, aero 1.25 |
| **Turntable torque** (on the turntable, about z, counter-clockwise +) | +0.031 N·m | **−0.610 N·m** | −0.304 / 0.321 N·m (4P amplitude 0.303) | −0.706 N·m | SF16, e 14.4, μ 0.09, aero 1.25 |
| Same, without friction (SF16 / U16) | | −0.454 / −0.400 N·m | mean −0.157 N·m | | |
| Pivot bushing, lower (blade 4) | 199.3 N | 101.6 N | 175.1 / 48.9 N | 216.1 N | SF16, e 14.4, μ 0.09, aero 0 |
| Pivot bushing, upper (blade 1) | 90.4 N | 66.4 N | 79.6 / 12.0 N | 95.0 N | |

### How to apply these loads in the FEA

**Crank-pin force.**
- It is the force of the 684ZZ inner ring on the crank pin.
- It acts at the bearing centre: z −25.5 / −30.5 / −35.5 / −40.5 mm for blades 1-4. The bearing spans ±2 mm around that height.
- It already includes the bearing's own inertia (1.0 g).
- It does **not** include the pin's or the crank's own inertia. Apply those as body loads from the accelerations in the per-blade CSV:
  - a_P at the pivot;
  - ω and α of the blade;
  - a_C, the acceleration of the pin axis, which is uniform along z.
- The total crank-root moment and the pin-face moment in the table do include the pin and crank inertia (pin 2.7128 g over z −42.5..−15.0; crank 3.344 g with the Ø4 bore).

**Crank moment.** This is the moment about the spar axis that the crank passes into the spar at the crank/spar joint.

**Eccentric pin and insert.**
- The four rods load the pin at z −25 / −30 / −35 / −40 mm (MR84ZZ centres, 3 mm wide).
- h_j = 18 / 13 / 8 / 3 mm above the insert boss top at z −43.
- Rod j belongs to blade j at azimuth ψ + (j − 1)·90°.
- The per-rod histories are in the rotor CSV.

**Frame.**
- Module x-y is the rotor plane and z the rotor axis (up).
- The eccentric is on +x, so +x is along the slot and opens e.
- The rotor turns clockwise; azimuth is counter-clockwise from +x.
- Blade 1 sits at azimuth ψ (the rotor angle). Time runs towards decreasing ψ.
- Pitch is positive nose-out: +45.7 / −27.1° at e 14.0, +47.3 / −28.1° at e 14.4.

### Files

All files are in this folder; values are at 0.1° and written every 1°.

**Per-blade histories:** `per_blade_L115p08_<case>.csv`
- Against blade azimuth: pitch, rates, accelerations;
- rod forces;
- the crank-pin force (x, y, along and across the crank) and the crank unit vector;
- crank moments and crank root force;
- aero and friction moments;
- the force on the eccentric pin;
- for each blade: lower and upper bushing load and the pin-face moment.

**Rotor histories:** `rotor_L115p08_<case>.csv`
- Against rotor angle: pin resultant (x, y, magnitude), turntable torque, insert Σ h·F (x, y, magnitude);
- the force of each rod on the pin.

**Cases written:**
- **`SF16_e14_n2505_mu0.09_a1` (design);**
- `SF16_e14_n2505_mu0.09_a0` (no aero);
- bound cases `SF16_e14.4_n2505_mu0.09_a0` and `..._a1.25`;
- U16 and SF16 with μ 0 or 0.09 and aero 0 or 1.

Every case's summary is in `loads_L115p08.json`; every bound value with its case is in `envelope_L115p08.json`.

## Rod length 113.5 mm (under CFD study)

**Done now:** the kinematic and inertia parts, `loads_L113p5_inertia.json`. Its CSVs are those with aero 0.

**To complete** when `cyclo2d_og_rod1135` ends:

    python -P -E -B cfd_blade_loads.py <rod1135 case dir> aero_og_rod1135_r2_h36.npz --revs 2 --harm 36
    python -P -E -B make_envelope.py --rod 113.5 --aero aero_og_rod1135_r2_h36.npz --tag L113p5

The comparison table is in `README.md` §6.

## Not included (see `README.md` §8)

- The crank-pin retainer mass (not chosen).
- Rotor unbalance, gyroscopic manoeuvre loads, belt pull and start/stop transients.
- Dynamic amplification from link compliance. Auditor 03 estimated the pitch mode at 400-600 Hz against 41-165 Hz excitation, which gives under about 10 %.
- Impact from bearing clearance.
- 3D aerodynamic effects. The 2D CFD is used unreduced; the aero factor 0.85-1.25 brackets it.
