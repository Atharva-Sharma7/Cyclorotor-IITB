# Aerodynamic Findings

Version 0.1, 2026-11-07. Literature synthesis is in `CYCLOROTOR_RESEARCH_MASTER.md` §4. This file covers our own low-order modelling and how its predictions trace back to the evidence.

## 1. LOM-1: single-streamtube quasi-steady blade-element model
Code: `tools/cyclo/aero.py`. It is a screening tool, not final evidence.
- Uniform induced velocity v, opposite to the mean force: |F| = 2ρAv², A = 2Rb, times an induced factor κ = 1.15. This follows the single-streamtube approach shown by Irwin et al. to give throughflow within 5–7 % of PIV for 4-blade rotors [FT PAPER_0309].
- Blade relative velocity W = V_i − ΩR·t̂. The angle of attack is taken from the blade's motion direction to the chord. Quasi-steady lift and drag use a polar with an elevated effective stall angle (dynamic-stall delay) and a flat-plate post-stall model.
- Power = Ω·(aerodynamic torque) / (1 − tare). Tare is 10 %, the structural/friction share of total power [FT 0101].
- **Not modelled**: flow curvature (virtual camber; our c/R ≈ 0.6 is outside Migliore's tested range [FT 0314]), dynamic-stall hysteresis, wake interaction, and the stronger inflow in the lower half of the rotor.

### Sign and limit checks
- Zero pitch gives T = 0 and power equal to profile drag only. Verified.
- Thrust direction follows the pitch phase. Verified through the kinematics test of eccentric rotation.

### Calibration against measured data [EXP in PAPER_0101, FT]
| Rotor | Geometry | rpm | Measured T | LOM-1 T (η = 1, α_s = 20°) | Error |
|---|---|---|---|---|---|
| Benedict quad-cyclocopter rotor | 4 bl, R 76.2 mm, c 33.0 mm, b 158.75 mm, ±40° | 1800 | 1.91 N | 1.99 N | +4 % |
| Benedict twin-cyclocopter rotor | 3 bl, R 76.2 mm, c 25.4 mm, b 152.4 mm, ±40° | 2000 | 1.47 N (300 g total ÷ 2) | 1.39 N | −5 % |

**Power calibration is uncertain.** The measured power loadings (0.076 and 0.062 N/W) come from vehicle-chapter figures. The paper note does not say whether they are mechanical or electrical. LOM-1 with cd0 = 0.05 gives 0.096 N/W. Matching 0.076 N/W needs cd0 ≈ 0.12, k_d = 1.5. We therefore carry **two calibrations**:

| Calibration | cd0 | k_d | Quad PL (N/W) | Quad FM (A = 2Rb) |
|---|---|---|---|---|
| optimistic | 0.05 | 1.0 | 0.096 | 0.55 |
| conservative | 0.12 | 1.5 | ≈ 0.08 | ≈ 0.41–0.47 |

Cross-check: Li et al. measured FM = 0.54 without end plates and 0.72 with stationary thick plates at D = 450 mm, Re ~1e5 [FT 0206]. Irwin et al. measured FM 0.39 to 0.65 in water at Re 3e4 [FT 0309]. Our bracket of 0.41–0.55 sits in this range for a rotor without end-plate benefit.

### Pitch-amplitude behaviour (quad rotor, fixed rpm)
Thrust rises up to 45° and saturates or drops at 50°, consistent with "rises to 45° without stall" [FT 0101]. At fixed rpm, power loading falls as thrust rises. Benedict's 40° power-loading optimum is defined **at equal thrust**, so amplitude choices must be compared at equal thrust. The sizing sweep does this by solving for rpm at T = 12 N.

## 2. Sizing sweep (LOM-1 × mass model MM-1), T = 12 N
Script: `tools/sweep_sizing.py`. Output: `figures/comparison_charts/sizing_sweep.csv` (504 cases).

The mass model is PRELIMINARY. The coefficients in `tools/cyclo/massmodel.py` are engineering estimates awaiting catalogue data from `component_catalog.csv`.

Findings [CALC]:
1. **Module T/W is limited by structural mass scaling with rotor size**: end discs ∝ R², blades ∝ c·b, frame ∝ b + 2R. Aerodynamic power is not the limit. Compact rotors (R ≈ 90–110 mm) running 2000–3000 rpm give the highest T/W. Large rotors (R ≥ 130 mm) need less power but are heavier.
2. At the conservative calibration with rpm ≤ 2800, the T/W–power Pareto front runs from 2.5 at 217 W (R = 120 mm, 3 bl, 1484 rpm) to 3.0 at 289 W (R = 100 mm, 3 bl, 2562 rpm).
3. For 4-blade, c/R = 0.65, ±40° rotors at R = 110 mm, b = 220 mm (about 1950–2000 rpm): T/W is 2.86 (optimistic, 219 W) or 2.71 (conservative, 297 W).
4. 3 blades beat 4 by about 0.05–0.1 in T/W at equal geometry, through lower blade and mechanism mass. Aerodynamically the two are equal within model resolution. This is consistent with Benedict's finding that fewer, larger blades are better at constant solidity [FT 0101], but needs CFD confirmation.
5. Every passing design needs about 200–300 W of shaft power, so a **motor of about 60–100 g** is required. The motor is the single largest mass item. Its specific-power assumption (3.5 kW/kg) is the most sensitive coefficient.

## 3. Implications
- The thrust target is aerodynamically easy at this scale. T/W is a **mass-engineering problem**: blade areal density, end-disc design and motor selection dominate.
- Stationary end plates [FT 0206] would raise FM, but they add parts and need a non-rotating support. Their mass penalty must be paid for by lower power, and so a lighter motor. This needs a dedicated trade study.
- 2D CFD should confirm the LOM-1 thrust at the selected point, using an independent method, and resolve the 3- vs 4-blade question.
