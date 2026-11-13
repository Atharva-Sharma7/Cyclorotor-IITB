# Blade-Pitch Kinematics and Thrust-Vectoring Demonstration (v18 module)

Date: 2026-11-12. Stage 2 deliverable 2 ("thrust vectoring demonstrated through kinematic and performance analysis", 15 % of score; `challenge_requirements.md`).
Geometry: `cyclorotor_v18.lsp` (R 110, crank a 25, rod L 115.08, eccentric e 14 mm, pivot at 25 % chord, 4 × NACA 0015, c 70, span 250, clockwise rotation).
Code: `tools/cyclo/vectoring.py` (models KIN-V18, LOAD-1, VEC-1), `tools/cyclo/plot_kinematics.py` (all figures and `results.json`), tests in `tools/tests/test_vectoring.py` (28 tests; the full suite has 44 tests and all pass).
Figures: `docs/research/figures/kinematics/fig01…fig10` (PNG at 200 dpi plus vector PDF). Every number below is in `figures/kinematics/results.json`. Regenerate with `python tools/cyclo/plot_kinematics.py` (about 2 min).

Evidence tags as elsewhere in the project: **[CALC]** our computation, **[CAD]** the v18 model, **[CFD]** 2D URANS of `CFD_results_v16.md`, **[HYP]** an assumption.

## 0. Summary
| Question | Answer | Basis |
|---|---|---|
| Does the kinematic model reproduce the CAD? | Yes. c18:pitch-range gives **+45.70° / −27.13°**. Our model matches it exactly and matches an independent port of the LISP solver to 2 × 10⁻¹⁵ rad. It also reproduces every row of the v17 eccentricity table (e 12–16) to 0.006°, and the CFD E15/E16 schedules to 0.05°. | tests 1–4 [CALC] |
| Schedule shape | Mean **+6.13°** (nose-out), 1st harmonic **35.53°**, 2nd 3.03°, 3rd 0.93°, ≤ 0.21° above that. Maximum at ψ = 7.8°, just before the blade passes the eccentric direction. Minimum at 192.7°. | fig01, fig02 |
| Pitch rate / acceleration at 2290 rpm | **9 030 °/s** (157.7 rad/s) and **62 200 rad/s²** peak; reduced pitch rate k_p ≤ 0.21 | fig03 |
| Linkage health | Closes everywhere with \|cos\| ≤ 0.71 (toggle at 1). Transmission angle 74.8–**144.0°**: it exceeds the 140° guideline by 4°, at the top of the circle. Closure window at e = 14: L 99–121 mm; at L = 115.08: e ≤ 19.9 mm | fig04, fig05 |
| Sensitivity | Per mm of e: top +3.85°, bottom −2.37°, mean +0.15°. Per mm of rod length: top +3.85°, bottom +2.37°, **mean +2.71°**. A ±0.1 mm rod mismatch gives a ±0.27° bias difference between blades. | fig06 |
| **Thrust direction vs turntable angle** | **φ = ε + φ₀ exactly** (slope 1, \|T\| invariant to 10⁻¹² %). This follows from symmetry, so it does not depend on any aerodynamic model. φ₀ is model dependent: **+0.5° (2D CFD B0)** vs **+21.8° / +21.4° (LOM-1, two calibrations)**. It must be trimmed once on the test stand. | fig08 [CALC, CFD] |
| Thrust magnitude vs e (1880 rpm, 2D) | LOM-1 (converged): **9.18 / 8.40 N at e = 14** vs CFD **8.40 N**. e = 16: 9.63 / 8.92 N vs CFD 9.49 N. Gain flattens above e ≈ 13 (stall); power loading peaks at e ≈ 10–12. | fig09 |
| Loads (2290 rpm) | Rod **+38 / −11 N** with the CG balanced. With the CG **5.0 mm aft** (our mass model of the as-drawn blade), the rods stay in compression, **−7 to −46 N**, which reproduces the FEA's 46 N. Eccentric-pin resultant 35 N mean, **50 N peak**. **Turntable torque ≈ 0 mean, ±0.14 N·m 4P ripple (153 Hz)** | fig07 |
| **Actuator** | The CAD gear envelope (27/6 mm, about 4.5 : 1) lets a 120° servo cover only **±13°**. The showcase manoeuvres need ±19°. **Use about 2 : 1 for ±30° on a 120° servo.** That needs 1.4 kg·cm including SF 2 and 0.20 s/60° for a 0.2 s full slew. The sibling selection (multi-turn XL330 at 4.53 : 1) gives 360° of travel and about 7 × torque margin. | fig10 |
| Model defect found **and fixed** | `aero.hover()` did not converge for the biased four-bar schedule: it cycled between 2–3 inflow states and returned the one at iteration 200 (residual 15 m/s; T 11.23 N instead of 9.18 N). Since 2026-11-12 it falls back to Newton and raises if no root is found. Converged cases are bit-identical; the re-run sizing sweep is unchanged. | §8, tests |

## 1. Model and conventions (KIN-V18)
Module frame: x–y is the rotor plane and z is the rotor axis. Azimuth ψ is measured CCW from +x. The rotor turns **clockwise** (`C18_SENSE −1`), so a blade's azimuth decreases with time, ψ(t) = ψ₀ − Ωt, and its direction of motion is ψ − 90°. The eccentric pin sits at **E = e(cos ε, sin ε)**, where ε is the turntable angle (`C18_ECC_ANG`).

Closure, in the same form as EQ-KIN-004. Pivot P = R(cos ψ, sin ψ). The crank of length a lies along the chord and points to the leading edge (the CAD places the LE on the +crank side), so the crank tip is C = P + a·ĉ(φ). The rod enforces |C − E| = L:

  φ = g + s·arccos[(a² + d² − L²)/(2ad)], with d, g = |E − P| and arg(E − P); s = the branch nearest the tangent (as in `c18:solve`, which gives s = +1)
  **θ = wrap(φ − (ψ − π/2))**: geometric pitch, positive = **nose-out**

This is `kinematics.FourBarPitch(R, a, L, e, ε, δ = −π, branch = +1).pitch(ψ)`. We reuse the tested module, and `vectoring.pitch_lisp` is a line-by-line port of the LISP that is used as an independent check. All four blades share the same θ(ψ), 90° apart (fig01 right; test).

**Thrust direction φ_T** is quoted CCW from +x in the same frame as ε. The CFD post-processor prints atan2(Fx, Fy), so φ_T = 90° − that value.

## 2. Pitch schedule, harmonics and rates
### 2.1 Schedule (fig01)
| | Value |
|---|---|
| Max / min (1° sampling, as `c18:pitch-range`) | **+45.70° / −27.13°** (+45.71° on a 0.1° grid) |
| Azimuth of max / min | 7.8° / 192.7°: the extremes are 184.9° apart, not 180° (2nd harmonic) |
| Peak-to-peak | 72.83° |
| Closure error \| \|C − E\| − L \| | < 10⁻¹² m |

The blade on the eccentric side (ψ ≈ 0) is pitched nose-out by 45.7° and moves along −y. Its lift points outward, along +x. The blade on the opposite side is nose-in by 27°, and its lift also points along +x. So the mean force points along the eccentric offset. This is the physical basis of the vectoring and agrees with the CFD (§4.2).

### 2.2 Harmonic content (fig02)
θ(ψ) = θ₀ + Σ θ_k cos(kψ − ϕ_k):
| k | 0 (mean) | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| θ_k (deg) | **+6.13** | **35.53** | 3.03 | 0.93 | 0.21 | 0.07 | 0.02 |
| ϕ_k (deg) | – | 11.8 | 8.8 | 2.4 | 1.0 | 0.3 | 0.1 |

The four-bar is a first-harmonic schedule with a +6.1° nose-out bias and a 3° second harmonic. The bias costs thrust. LOM-1 at 1880 rpm gives 9.18 N for the exact schedule, 10.42 N with the mean removed and 10.50 N for the first harmonic alone (optimistic calibration). So **the bias costs about 12–15 % thrust**, which is consistent with the CFD report's observation that asymmetric pitching trades thrust for power loading.
Note on the helper: `kinematics.pitch_harmonics` returns θ ≈ amp·cos(kψ − phase). Its docstring said "+ phase" and was corrected on 2026-11-12; the values were never wrong.

### 2.3 Rates (fig03)
Spectral derivatives of θ(ψ) (checked against finite differences, test). Along the blade path dθ/dt = −Ω·dθ/dψ and d²θ/dt² = Ω²·d²θ/dψ².
| rpm | Pitch frequency | max \|dθ/dt\| | max \|d²θ/dt²\| | max k_p = θ̇c/(2ΩR) |
|---|---|---|---|---|
| 1880 (CFD) | 31.3 Hz | 7 420 °/s (129 rad/s) | 41 900 rad/s² | 0.209 |
| 2290 (rated, `CFD_results_v16.md` §4) | 38.2 Hz | **9 030 °/s (158 rad/s)** | **62 200 rad/s²** | 0.209 |
k_p does not depend on rpm. Values above about 0.05 put the blade in the dynamic-stall-delay regime, which supports LOM-1's elevated stall angle [HYP, literature trend].

## 3. Linkage limits and sensitivity
### 3.1 Transmission angle (fig04)
μ = angle between the crank (P → C) and the rod (C → E). The rod's lever arm about the pivot is a·|sin μ|.
| e (mm), L = 115.08 | μ min (at ψ = 180°) | μ max (at ψ = 0°) | min \|sin μ\| | max \|closure cos\| |
|---|---|---|---|---|
| 12 | 79.8° | 137.8° | 0.67 | 0.62 |
| **14** | **74.8°** | **144.0°** | **0.59** | **0.71** |
| 16 | 69.6° | 151.0° | 0.48 | 0.80 |
At e = 14 the linkage is 4° outside the usual 40–140° guideline, at the top of the circle, where the pitch and the rod tension peak. It is acceptable (lever arm still 59 % of a, no toggle risk at \|cos\| = 0.71), but the mechanism gets steadily worse with e. At e = 16, sin μ = 0.48 doubles the rod force needed for a given pitch moment compared with the ideal. This is a second argument, besides the 50° stall onset, against e = 16 with the 115.08 rod.

### 3.2 Closure window (fig05)
|E − P| ranges from R − e to R + e. The linkage closes at every azimuth if and only if **R + e − a ≤ L ≤ R − e + a** [CALC, test checks both edges]:
- at e = 14: **99.0 ≤ L ≤ 121.0 mm** (as built: 115.08, 5.9 mm from the upper edge);
- at L = 115.08: **e ≤ 19.92 mm**. The slotted 12–16 mm eccentric is well inside the window.

fig05 maps the (e, L) plane. Contours show the top pitch and the mean pitch, and a shaded band marks where μ leaves 40–140°. The as-built point and the two CFD variants are marked.

### 3.3 Sensitivity (fig06)
Central differences at v18 (deg per mm):
| | top | bottom | mean | 1st harmonic | μ_min | μ_max |
|---|---|---|---|---|---|---|
| ∂/∂e | +3.85 | −2.37 | +0.15 | +2.86 | −2.56 | +3.25 |
| ∂/∂L | +3.85 | +2.37 | **+2.71** | +0.62 | +2.51 | +3.21 |
- **Rod length mostly shifts the bias** (2.7°/mm). A rod-length mismatch between blades (±0.1 mm → ±0.27°) produces a 1P force imbalance. Rods should be matched to ±0.05 mm, or have adjustable ends.
- **e mostly scales the amplitude.** With the rod fixed, raising e from 14 to 16 mm adds +8.4° at the top and −4.8° at the bottom (as in `cad_v17_report.md` §2 item 5).
- **Rod lengths that hold the mean at 6.13° while e changes:** e = 12 → 115.18, 13 → 115.13, **14 → 115.08**, 15 → 115.02, 16 → 114.94 mm (purple line in fig05). The CFD variants E15 (114.65) and E16 (114.30) chose shorter rods. They lower the bias and make the schedule more symmetric. A slotted eccentric therefore needs adjustable rods (threaded ends, about ±1 mm) to reach either schedule family. This confirms `cad_v17_report.md` open item 3.

## 4. Thrust vectoring (VEC-1)
### 4.1 Why the map is exactly linear
Rotating the turntable by Δε rotates E about the rotor axis. Every blade's schedule shifts by the same Δε in azimuth, θ(ψ; ε + Δε) = θ(ψ − Δε; ε), and this is proved numerically to 10⁻¹² in a test. For an axisymmetric rotor in hover, the mean force therefore rotates by exactly Δε, and its magnitude does not change:

  **φ_T(ε) = ε + φ₀,  |T(ε)| = const**  (EQ-VEC-001, `equation_catalog.md` v0.3)

This holds for any aerodynamic model, CFD included, and for any rpm. Only the offset φ₀ needs a model or a measurement. Real departures come from non-axisymmetric surroundings (frame plates, standoffs, the second module) and are a test item.

### 4.2 Offset φ₀ and the cross-check against CFD (fig08, fig09 right)
| Source (e = 14 unless noted) | φ₀ = φ_T − ε | \|T\| 2D (N), 1880 rpm |
|---|---|---|
| **2D URANS B0** (`post_forces.py --revs_avg 2`: Fx 8.40, Fy 0.07) | **+0.5°** | **8.40** |
| 2D URANS E15 / E16 | +1.0° / −4.5° | 9.59 / 9.49 |
| LOM-1 optimistic (converged) | +21.8° | 9.18 |
| LOM-1 conservative (converged) | +21.4° | 8.40 |
| LOM-1 optimistic at 2290 rpm | +21.8° (rpm independent in LOM-1) | 13.62 |
| Showcase mapping (`ccx:ecc-for-thrust`) | −0.7° (from one CFD read-out; the same data give +0.5° with the 2-rev average used here) | – |

Positive φ₀ means the thrust is rotated CCW from the eccentric, i.e. against the clockwise rotation (it lags). LOM-1 places the thrust about 21° behind the CFD direction. LOM-1 has no flow curvature (virtual camber), no wake and no blade–vortex interaction, and the literature reports rpm-dependent tilts of tens of degrees (≈ 30° at the UMD operating point [FT PAPER_0101]). The bracket is therefore **φ₀ ∈ [−5°, +22°]**. The sign convention is now unambiguous: both models put the thrust on the eccentric side of the rotor, and a sign error would show as ≈ 180° (test).
**Calibration procedure (test stand):** set ε = 0, measure the force direction on the load cell, and record φ₀ at 3 rpm values (e.g. 1500 / 1880 / 2290). Then command **ε = φ_desired − φ₀(rpm)** (`vectoring.eps_for_thrust`). For hover in the showcase frame, ε = 90° − φ₀.

### 4.3 Magnitude vs eccentricity (fig09)
LOM-1 (converged, 2D-equivalent, 1880 rpm) with the rod fixed at 115.08 / re-tuned to hold the mean:
| e (mm) | 8 | 10 | 12 | 13 | **14** | 15 | 16 |
|---|---|---|---|---|---|---|---|
| T optimistic (N) | 3.59 | 5.38 | 7.45 | 8.50 | **9.18** | 9.24 / 9.34 | 9.63 / 9.79 |
| T conservative (N) | 3.42 | 5.12 | 7.07 | 8.00 | **8.40** | 8.49 / 8.57 | 8.92 / 9.05 |
| P_shaft optimistic (W) | 58 | 82 | 116 | 136 | 156 | 173 | 197 |
| φ₀ optimistic (deg) | 25.0 | 24.2 | 23.4 | 22.8 | 21.8 | 20.1 | 18.8 |
| 2D CFD (N) | | | | | **8.40** | 9.59 (L 114.65) | 9.49 (L 114.30) |
- LOM-1's two calibrations bracket the CFD at e = 14 (test) and come within 1–6 % at e = 16. The CFD E15 point lies above LOM-1 (+3 %) because of its shorter rod, i.e. its smaller bias.
- **Thrust is quadratic in e at small e** (gain per mm grows), saturates **above e ≈ 13** as the top blade passes the 20° effective stall angle, and gains only about 0.5 N/mm beyond that while power keeps rising (+12 % per mm). Power loading peaks at e ≈ 10–12 mm (0.066 / 0.044 N/W). This is the same trade as the CFD (§4a of `CFD_results_v16.md`): **e = 14 sits at the knee**.
- **Magnitude modulation** is a second control channel: a variable-eccentricity mechanism could throttle thrust at constant rpm. The v18 slotted eccentric is set on the ground only, so in flight the magnitude is controlled by rpm (T ∝ Ω², checked in LOM-1).

### 4.4 Thrust at the rated speed
LOM-1 at 2290 rpm gives 13.6 / 12.5 N 2D, or about **11.8–13.5 N 3D** with the CFD report's 2D→3D factor of 0.95–0.99. That supports the CFD-based decision (12 N at ≈ 2290 rpm). Power is less certain (LOM-1 shaft 282–364 W vs the CFD-scaled 200 W aero), as already noted in `CFD_results_v16.md` §2.

## 5. Link-load inputs (LOAD-1)
### 5.1 Model
A rigid pitching assembly (blade + spar + crank + crank pin) rotates about its pivot, and the pivot moves on the circle at constant Ω. Moment balance about the pivot (z) [own derivation, EQ-DYN-001 in `equation_catalog.md` v0.3; checked against an independent Newton–Euler evaluation]:

  M_rod + M_aero = I_p·θ̈ + m·x_cg·Ω²R·cos θ

- The second term is the moment of the pivot's centripetal acceleration acting on a CG x_cg aft of the axis. For a planar (2D) blade there is no "tennis-racket" term: that needs a spanwise mass distribution, which is out of the plane.
- The rod is a two-force member, so T_rod = M_rod / (a·(ĉ × û)_z). The lever arm was checked by virtual work, as −d|C − E|/dφ (test).
- The eccentric pin carries the sum of the four rod forces. The turntable torque is τ = (E × ΣF)_z.
- M_aero is the LOM-1 blade force acting x_cp aft of the pivot: x_cp = 0 (quarter chord = aerodynamic centre, attached flow) or 0.15c (post-stall bound) [HYP].
- Neglected: rod inertia (3.3 g), bushing friction, elastic twist (0.04°, `FEA_report_v16.md` §8).

Pitching assembly [CALC from the CAD masses and a uniform-density NACA 0015 shell with the spar removed]: **m = 30.3 g, I_p = 9.02 × 10⁻⁶ kg·m², x_cg = 4.96 mm aft** (blade 16.3 g with its CG 11.9 mm aft; crank and pin 4.2 g forward). The 5 mm "worst case" of the FEA is therefore the as-drawn state, not a bound, unless the blade is balanced. The mechanical design rule requires a CG within ±1 mm (`mechanical_design_research.md` item 4).

### 5.2 Results (fig07)
| 2290 rpm | Max pivot moment | Rod tension max / min | Pin \|F\| mean / max | Turntable τ mean / max \|τ\| |
|---|---|---|---|---|
| Balanced CG, x_cp = 0 | 0.56 N·m | **+38.1 / −11.0 N** | 34.8 / **50.4 N** | 0.000 / 0.138 N·m |
| **CG 4.96 mm aft**, x_cp = 0 | **1.11 N·m** | **−7.1 / −46.3 N** (always compressive) | 34.8 / 50.1 N | 0.000 / 0.139 N·m |
| Balanced CG, x_cp = 0.15c | 0.46 N·m | +31.5 / −9.9 N | 25.1 / 40.6 N | −0.004 / 0.135 N·m |
| (1880 rpm, balanced, x_cp = 0) | 0.38 N·m | +25.7 / −7.4 N | 23.5 / 34.0 N | 0.000 / 0.093 N·m |
All inertial terms scale with Ω² (test). Findings:
1. **Rod 46 N** reproduces the FEA's crank load (46 N, CG 5 mm aft) independently. Balancing the CG halves the rod and pivot loads. The rods are in compression for most of the cycle: the Euler load of a 6 × 3 CFRP strip over 115 mm is about 700 N (E ≈ 70 GPa, screening), so SF ≈ 15 [CALC].
2. **Eccentric pin:** 35 N steady plus a 4P component, 50 N peak. The FEA's 60 N rotating resultant is conservative by 20 %, and the Ø5 pin margin of `cad_v17_report.md` §2 stands.
3. **CG offset does not load the pin or the servo.** With four rods spaced 90°, the steady rod forces from the CG term almost cancel at the pin (residual ≤ 1.7 N, zero mean; test). The CG offset matters for the rods, the crank, the spar torsion and the bushings, but not for the actuator.
4. **The turntable torque has ≈ zero mean.** The inertial and centrifugal loads are conservative (no net work per revolution), so with the aerodynamic centre on the pivot the mean is exactly 0 (test). The post-stall CP bound adds only −0.004 N·m. The servo sees mainly a **±0.14 N·m 4P ripple at 153 Hz** (2290 rpm). The bound in `mechanical_design_research.md` §4.7 (0.58–1.15 N·m, "6–12 kg·cm") assumed the whole rod force acts at the eccentric lever and is about 4–8 × too high. The real risk is fretting and backlash chatter under the 153 Hz ripple, not static torque.
5. Unsteady (dynamic-stall) pitching moments are not in LOM-1. They could add a mean torque. **Keep SF 2 and measure the turntable torque on the spin rig** (`mechanical_design_research.md` test item 6) before freezing the servo.

## 6. Actuator travel, rate and torque (fig10)
Turntable travel = 2 × vector range. Servo travel = turntable travel × reduction ratio. The torque below uses the worst \|τ\| of §5.2 (0.139 N·m) with SF 2.
| Vector range | Turntable travel | 4.5 : 1 (CAD envelope 27/6 mm) | 3 : 1 | **2 : 1** | 1 : 1 |
|---|---|---|---|---|---|
| ±15° | 30° | 135° ✗ (120° servo) | 90° | 60° | 30° |
| ±20° (showcase 12° + 7°) | 40° | 180° ✗ | 120° | 80° | 40° |
| **±30°** | 60° | 270° ✗ | 180° ✗ | **120° ✓** | 60° |
| ±45° | 90° | 405° ✗ | 270° ✗ | 180° ✗ (✓ on a 180° servo) | 90° |
| Servo torque incl. SF 2 | | 0.63 kg·cm | 0.95 | **1.42** | 2.84 |
| Servo speed for a full ±30° slew in 0.2 s | | 0.09 s/60° | 0.13 | **0.20 s/60°** | 0.40 |
- **The CAD turntable/pinion (outer radii 27 and 6 mm, about 4.5 : 1) cannot vector far enough on a standard 120° servo: about ±13° maximum.** That is short of the showcase's 12° forward + 7° yaw differential (±19°) and of a convincing ±30° demonstration. No gear has been designed yet; this is the place to fix it.
- **Recommendation [CALC]:** a 2 : 1 reduction (e.g. a 24 mm turntable sector with a 12 mm pinion, or a servo horn plus link) gives ±30° on a 120° servo. It needs 1.4 kg·cm including SF 2, which is within the HS-5085MG class (3.5–8.5 kg·cm, voltage mapping UNVERIFIED, `mechanical_design_research.md` §2.3), and 0.20 s/60°, which is typical for that class [UNVERIFIED]. For ±45°, use a 180° servo at 2 : 1 or 1.33 : 1 on a 120° servo.
- **Rate:** forward-flight trim and yaw are slow (≪ 1 Hz), so even 0.4 s/60° suffices for flight. The 0.2 s figure is for a crisp test-stand demonstration.
- **Check against the sibling selection** (`handover/drivetrain-select.md`, same date): **Dynamixel XL330-M288-T in multi-turn mode, m 0.8 spur gear 68T / 15T = 4.53 : 1.**
  - Multi-turn removes the travel limit, so the full 360° vectoring of fig08 is possible.
  - Torque at the turntable: 20 kg·cm stall vs **2.8 kg·cm needed** (0.139 N·m with SF 2, this report), a margin of about 7. Its stated need of 6 / 12 kg·cm comes from the §4.7 bound, which this report shows is 4–8 × too high. The XL330 is therefore adequate with a large reserve. The same correction applies to the 8.9 / 18 kg·cm scaled R3 demand in `handover/risk-testplan.md`.
  - Rate: 136 °/s at the turntable gives a ±30° step in 0.22 s.
  - **With that selection, the 2 : 1 recommendation above applies only if a 120° hobby servo is kept.**
- **The 153 Hz torque ripple** goes through the gear into the servo's position loop. Use a low-backlash mesh, or a small friction or detent brake on the turntable so that the servo carries only the slew load.

## 7. Demonstration plan (what the report shows the judges)
1. **Kinematic:** fig01, fig02 and fig05: the CAD-exact schedule, its harmonics and the design window. A CAD rendering at ε = 0/90/180/270° is already verified collision-free (`cad_v18_report.md` §3 check 4).
2. **Performance:** fig08 (φ = ε + φ₀, constant \|T\|), backed by two independent methods (LOM-1 converged and 2D URANS) that agree on the magnitude within the calibration band and on the side of the rotor.
3. **Hardware (finale):** load-cell test stand, ε stepped 0 → 360° in 30° steps at fixed rpm, plotting the measured φ_T vs ε. The prediction is a line of slope 1 with intercept φ₀ ∈ [−5°, +22°] and constant \|T\| (± the frame-asymmetry effect).

## 8. Issues found in existing code (fixed 2026-11-12 unless noted)
| Where | Issue | Effect | Suggested fix |
|---|---|---|---|
| `aero.hover()` | Fixed-point iteration (0.5 relaxation, 200 iters) had **no convergence check**. For the biased four-bar schedule it limit-cycles between 2–3 inflow states. | e = 14: returned 11.23 N (true root 9.18 N, unique from 24 starts), and the direction was wrong by up to ±60° at other e. Sinusoidal and `asym()` schedules converge. | **Fixed:** Newton fallback, `converged` / `residual` / `method` keys, `newton=False` keeps the legacy path with a `RuntimeWarning`. It agrees with the independent `vectoring.lom1_solve` to 10⁻⁶ N. `sweep_sizing.py` re-run: all 504 rows byte-identical (no case needed Newton). `cfd/results/cyclo2d_og_prod/analyse_v18.py` uses `asym(45.7, 27.1)`, which converged by fixed point, so its numbers are unaffected |
| `kinematics.py` docstring and `aero.fourbar()` | The docstring said θ > 0 = LE outward for chord angle ψ + π/2 + θ with CCW rotation. That chord angle is **LE inward**, while `aero.py` uses LE outward. `aero.fourbar(fb)` therefore fed LOM-1 a pitch of reversed sign. | Any LOM-1 run built through `aero.fourbar` had the bias sign reversed and the thrust about 180° off. No script used it. | **Fixed:** docstring corrected, `fourbar()` negates. Test: the mirrored v18 linkage through `fourbar()` reproduces +45.70/−27.13° and the `vectoring.lom1` thrust |
| `kinematics.pitch_harmonics` | Phase sign is opposite to its docstring | Phase comparisons with papers off by sign | **Fixed** (docstring: θ ≈ mean + Σ amp cos(kψ − phase)); values unchanged; test added |
| `CFD_results_v16.md` §2 | "LOM-1 predicts 7.8–9.2 N" for "the same first-harmonic schedule" is reproduced by `aero.asym(45.7, 27.1)` (θ = 9.3° + 36.4° cos ψ, extremes matched): 9.18 / 7.76 N. That is not the four-bar's own first harmonic (35.5°, mean 6.1°: 10.50 / 9.96 N). The **exact schedule, converged, gives 8.40–9.18 N.** | Wording only; the cross-check conclusion (CFD inside the LOM-1 band) holds either way | Not edited here; replacement sentence for the CFD owner in `handover/kinematics-vectoring.md` |
| `CFD_results_v16.md` §4 vs showcase | "≈ 91–95° from +y … 90° ahead of the eccentric" is the atan2(Fx, Fy) number; the physical offset is +0.5° (B0) | Already explained in the showcase report; the showcase's −0.7° differs from the 2-rev-average +0.5° | Use φ₀ from §4.2 |

## 9. Reproduce
```
python -m pytest tools/tests          # 44 tests
python tools/cyclo/plot_kinematics.py # figures + results.json, about 2 min
```
Public functions: `vectoring.pitch`, `blade_pitches`, `harmonics`, `pitch_rates`, `transmission_angle`, `closure_L_limits`, `closure_e_limit`, `sensitivity`, `rod_length_for_bias`, `pitching_assembly`, `link_loads`, `lom1`, `lom1_solve`, `vectoring_map`, `eps_for_thrust`, `actuator_requirements`.
