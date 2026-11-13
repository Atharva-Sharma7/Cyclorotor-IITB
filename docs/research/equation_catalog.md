# Equation Catalog

Version 0.1, 2026-11-07. Only equations whose mathematics we have checked appear in the "Verified" table. Equations reported by papers but not yet independently checked are queued in the second table, with a pointer to the paper note.

Confidence: **H** = derived and numerically tested · **M** = standard relation, convention-dependent · **L** = reported, not yet checked.

## Verified

| ID | Name | Expression | Units | Assumptions / validity | Source | Conf. | Python | Validation |
|---|---|---|---|---|---|---|---|---|
| EQ-GEO-001 | Solidity (circumferential) | σ = N c / (2πR) | – | Definition. **Papers also use N c/(2R)**, so always state which | Benedict thesis uses both (PAPER_0101) | M | `kinematics.solidity` | unit test |
| EQ-KIN-002 | First-harmonic cyclic pitch | θ(ψ) = θ₀ + θ₁ cos(ψ + φ) | rad | Idealised schedule; phase convention varies by paper | generic; e.g. NACA TN-467 (PAPER_0201) | M | `kinematics.sinusoidal_pitch` | – |
| EQ-KIN-004 | Four-bar pitch closure | β = g + s·arccos[(a² + d² − L²)/(2 a d)], with d, g = magnitude and angle of (E − P); θ = β − ψ − π/2 − δ | rad | Rigid planar links, pin joints, fixed eccentric E. Reconstructed from geometry by us | own derivation; equivalent to Parsons Eqs 3.13–3.34 (PAPER_0401) | **H** | `kinematics.FourBarPitch` | closure < 1e-12 m; reproduces Parsons Table 3.1 range within 0.4°; reproduces v14 ±8.48° |
| EQ-KIN-006 | Reduced frequency (hover) | k = ωc/(2U) = c/(2R) | – | One pitch cycle per revolution; U = ΩR | derived | H | `kinematics.reduced_frequency` | – |
| EQ-RE-001 | Chord Reynolds number | Re_c = Ω R c / ν | – | Blade speed only (ignores induced inflow) | standard | M | `kinematics.chord_reynolds` | unit test |
| EQ-MOM-001 | Ideal hover power | P_i = T^{3/2} / √(2ρA), A = 2Rb | W | Actuator disc on the projected rectangle. 0213 [ABS] suggests effective area ≈ ½ projected, so this is optimistic | standard momentum theory (reconstructed) | M | `sizing.ideal_power` | unit test (96.3 W at 10 N, A = 0.044 m²) |
| EQ-MOM-002 | Figure of merit | FM = P_i / P_shaft | – | Same A as in EQ-MOM-001 | standard | M | `sizing.shaft_power` | – |
| EQ-MOM-003 | Thrust coefficient | C_T = T / (ρ A (ΩR)²) | – | **Definition differs between papers**. Check before comparing | convention | M | `sizing.thrust_coefficient` | – |
| EQ-REQ-001 | Module mass limit | m < T / (2.5 g₀) | kg | Official rule (T/W > 2.5) | `challenge_requirements.md` | H | `sizing.max_module_mass` | unit test |
| EQ-STR-001 | Blade centrifugal load | F = m Ω² R_cg | N | Rigid blade, radial | standard | H | `sizing.centrifugal_load` | – |

## Queued for extraction and verification
| Topic | Paper note | Status |
|---|---|---|
| Four-bar pitch law (citable form) | PAPER_0402 Eq. (5) | Greek symbols lost in extraction; reconstruct |
| Four-bar kinematics (water rotor) | PAPER_0207 Eq. (1) | Read; to be cross-checked against EQ-KIN-004 |
| Cyclorotor C_T, C_P, power loading definitions | PAPER_0101 | Reconstructed from garbled PDF text; verify against the scanned page |
| Cyclogiro theory (thrust, power vs pitch amplitude) | PAPER_0201 (NACA TN-467) | Full text; extract |
| Single-streamtube / inflow model | PAPER_0309 | Full text; extract |
| Virtual camber / incidence transformation | PAPER_0314 App. B | Not read (OCR scan) |
| Leishman–Beddoes dynamic stall | not yet catalogued | Need original source |
| Bearing life L10, shaft stress, fatigue | standard texts (Shigley; manufacturer catalogues) | Phase H |

## v0.2 additions (2026-11-07): low-order aerodynamic model LOM-1 (`tools/cyclo/aero.py`)
| ID | Name | Expression | Assumptions | Source | Conf. | Validation |
|---|---|---|---|---|---|---|
| EQ-AERO-001 | Single-streamtube induced velocity | v = κ √(\|F\| / (2ρA)), A = 2Rb, **v** opposite to mean force | uniform throughflow; κ = 1.15 | approach of Cogan & Gagnon as used in PAPER_0309 [FT]; our implementation | M | throughflow error 5–7 % at 4 blades in 0309 (their model) |
| EQ-AERO-002 | Blade relative velocity, AoA | **W** = **V**_i − ΩR **t̂**; α = ∠(−**W**, chord) | quasi-steady; no flow curvature | derived | H (geometry) | unit tests: zero pitch → T = 0; phase shift rotates force 1:1 |
| EQ-AERO-003 | Section forces | L' = ½ρ\|W\|² c Cl(α) ⊥ W; D' = ½ρ\|W\|² c Cd(α) ∥ W; Cl blends linear (a₀η sinα cosα) → flat plate (2 sinα cosα) about α_s | elevated effective stall α_s = 20° (dynamic-stall delay, calibrated) | derived | M | calibration: Benedict quad +4 %, twin −5 % thrust [FT 0101] |
| EQ-AERO-004 | Shaft power | P = −Ω Σ τ_aero / (1 − tare), tare = 0.10 | tare from 0101 (structure power about 10 %) | derived | L–M | power calibration uncertain (two-calibration bracket) |
| EQ-MASS-001 | Module mass (MM-2) | m = (1 + growth) [N(ρ_A c b + m_fix) + 2ρ_disc πR² + m_mech + m_servo + m_shaft + m_motor + m_red + m_frame + m_fast] | coefficients from `mechanical_design_research.md` nominal budget | ours | L–M | reproduces 378 g nominal budget at R 110 / c 70 / b 250 within 10 g |

## v0.3 additions (2026-11-12): thrust vectoring and pitch-link dynamics (`tools/cyclo/vectoring.py`)
Report: `kinematics_vectoring_report.md`. Frame: module x–y = rotor plane, ψ CCW from +x, v18 rotor turns clockwise, eccentric E = e(cos ε, sin ε), θ nose-out positive (CAD convention, = `FourBarPitch.pitch` with δ = −π, branch +1).

| ID | Name | Expression | Units | Assumptions / validity | Source | Conf. | Python | Validation |
|---|---|---|---|---|---|---|---|---|
| EQ-VEC-001 | Thrust-vector map | θ(ψ; ε + Δε) = θ(ψ − Δε; ε) ⇒ **φ_T(ε) = ε + φ₀**, \|T(ε)\| = const; φ₀ = offset of the mean force from the eccentric direction | deg | Axisymmetric rotor and surroundings, hover, any aero model (follows from rotational symmetry of the linkage). φ₀ is model and rpm dependent: +0.5° (2D URANS B0, 1880 rpm), +21.8° / +21.4° (LOM-1 opt./cons., rpm independent); trim by measurement | own derivation | **H** (kinematic part), M (φ₀) | `vectoring.vectoring_map`, `vectoring.eps_for_thrust` | schedule shift to 1e-12; LOM-1 slope 1 and \|T\| constant to 1e-12 %; CFD and LOM-1 both put T on the eccentric side |
| EQ-DYN-001 | Pitch-link moment balance (rigid blade, moving pivot) | M_rod + M_aero = I_p θ̈ + m x_cg Ω² R cos θ; T_rod = M_rod / (a (ĉ × û)_z); F_pin = −Σ_j T_rod,j û_j; τ_turntable = (E × F_pin)_z | N·m, N | Planar rigid pitching assembly about the spar axis; constant Ω; x_cg > 0 aft of the axis; rod = two-force member (rod mass, friction, elastic twist neglected); M_aero from LOM-1 force at x_cp aft of the axis [HYP 0–0.15c]. No tennis-racket term in 2D | own derivation (Newton–Euler about the accelerating pivot) | **H** | `vectoring.link_loads` | independent Newton–Euler finite-difference check; lever arm = −d\|C−E\|/dφ (virtual work); reproduces the FEA's 46 N rod load (CG 5 mm aft); zero mean turntable torque without aero moment |

Corrections recorded with v0.3 (code and docstrings, 2026-11-12):
- **EQ-KIN-004 sign:** θ = β − ψ − π/2 − δ is **nose-in** positive for a CCW rotor. The `kinematics.py` docstring said "outward". `aero.fourbar()` now negates it so LOM-1 receives nose-out pitch (EQ-AERO-002 convention).
- **EQ-KIN-002 vs `pitch_harmonics`:** the helper returns θ ≈ mean + Σ amp_k cos(kψ − phase_k), so φ = −phase1 in EQ-KIN-002's cos(ψ + φ) form.
- **EQ-AERO-001 solution:** `aero.hover()` falls back to damped Newton when the 0.5-relaxed fixed point has not converged in 200 iterations (biased four-bar schedules limit-cycle). It raises if no root is found. Converged cases, including the whole sizing sweep, are bit-identical.
