# Report-Template Tables: Methodology (Section 4) and Kinematics / Vectoring / Control (Section 6)

Date: 2026-11-12; **revised 2026-11-13 for the final design** (`design_point.json`, status final; CAD v21.1 rev 6 as built with the eccentric-pin stop and spar root plugs, 505.1 g; rated 2490 rpm). The submission is report-only (no hardware), so every number below is computed or taken from a cited project document. None is measured.
**Revision 7 (13 Nov): the rated speed is now 2480 ± 25 rpm** (`design_margin_study.md` §9.8: as-built Campbell with the spar plugs). Thrust at 2480 rpm 14.55 N (band 13.09–16.10 N), **T/W 2.937 / 2.642**. Loads, torques and actuator demand below are quoted at 2490 rpm (rated) and 2515 rpm (old band top); at 2480 rpm with a 2505 rpm band top they are conservative bounds (∝ rpm², ≤ +0.8 %). The pre-set that gives 14.0 mm at 2480 rpm is 12.42 mm (nominal compliance).
Figures: `docs/research/figures/workflow/w1…w5` (PNG at 200 dpi + PDF). Numbers: `figures/workflow/workflow_numbers.json`. Generator: `python tools/cyclo/plot_workflow.py` (about 15 s, one core). It reads the rated speed, pre-set and drive from `design_point.json`.
Models: KIN-V18 / LOAD-1 / VEC-1 in `tools/cyclo/vectoring.py` (`kinematics_vectoring_report.md`); LOM-1 in `tools/cyclo/aero.py`. The linkage geometry (R 110, crank 25, rod 115.08 mm, slot 10–16 mm) is unchanged from v18 to v21.1.
**Final eccentric setting (CAD v21.1):** slot 10–16 mm, pre-set **12.4 mm static**, loading to **14.0 mm at 2490 rpm** through the hub shift. e_eff(rpm) = e_set + c_total F_pin(e) (n/2290)² with c_total 0.0426 mm/N (20 × 17.5 shaft on 61804 at span 70, plus the 4.5 × 2.5 struts; `design_margin_study.md` §9.4).
Tags: [CALC] our computation, [CAD], [CFD], [FEA], [M] maker data as quoted in `component_selection.md` / `handover/drivetrain-select.md`, [HYP] assumption to be measured. Loads, times and masses are rounded up; thrust, T/W and margins are rounded down. **T/W is generated once** (`design_point.json`): reported thrust (rounded down to 0.01 N) ÷ (505.1 g × 9.80665), rounded down, so 13.09 / (0.5051 × 9.80665) = 2.64266 → **2.642** and 14.55 / 4.95334 = **2.937** (final 2480 rpm). These include the offset–speed coupling (`design_margin_study.md` §9.7).

---

## Section 4: Integrated design methodology

**Figure W1** (`w1_methodology_flow.png`): the tool chain from requirements to DFMA, with the five loops that actually changed the design:
- **A: 4P resonance → spider core.** FEA Part 3 found the 4P excitation ≈ 3 % from the rotor mode. The spider sandwich core went 4 → 6 mm in CAD v18, raising the 4P margin to ≥ 13 % (`FEA_report_v16.md` Part 3, `cad_v18_report.md`).
- **B: rod resultant → shaft, bearings and eccentric pre-set.** LOAD-1 gives the steady resultant at the eccentric pin, and the net-load FEA showed it acting on the cantilevered rotor. v19 spread the 6802 bearings to 50 mm. The final design uses a **20 × 17.5 CFRP shaft on SKF 61804 bearings at span 70** and a **12.4 mm static pre-set** (`design_margin_study.md` §9.4, `cad_v21_1_report.md`).
- **C: mass → T/W.** Mass margin to T/W 2.5 at 12 N went from 28.6 g (v18) to 12.7 g (v19) (`mass_ledger_v18.md`). Final: 505.1 g, T/W **2.937** central / **2.642** at the low edge, **3.3 g** to the 2.5 + 5 % floor (`design_margin_study.md` §9.6).
- **D: CFD rpm → motor and belt (feed-forward).** The production CFD gives 12.36 N (3D, central) at 2284 rpm. Scaled ∝ rpm², the rated speed was set at 2490 rpm (14.68 N) and finally **2480 rpm** (14.55 N) after the as-built Campbell check (§9.8). The power (∝ rpm³) set the drive: **16T/88T 5.5 : 1 on a 12 mm Gates 2MGT belt, BLITZ E55 ESC** (`CFD_results_v18.md`, `component_selection.md` §3c, `design_margin_study.md` §9.2).
- **E: CFD stall → eccentricity.** E16 (+50.6° top pitch) is past stall, so e stays at 14 mm loaded (`CFD_results_v16.md` §4a).

### Sub-domain table
| Sub-domain | Tool / code | Inputs | Outputs | How verified |
|---|---|---|---|---|
| **Kinematics** | `tools/cyclo/kinematics.py` (`FourBarPitch`), `vectoring.py` (KIN-V18); AutoLISP `c18:blade-state` | R 110, crank 25, rod 115.08, e, turntable angle ε (CAD parameters) | θ(ψ) for 4 blades, harmonics, θ̇ / θ̈, transmission angle, closure window, φ_T = ε + φ₀ map | Matches `c18:pitch-range` +45.70/−27.13° exactly. CAD v21.1 static pre-set +39.87° / −23.37° matches the solver (+39.88 / −23.37). Line-by-line LISP port within 2 × 10⁻¹⁵ rad. Parsons 2005 Table 3.1 within 0.4°. CFD schedules E15/E16 within 0.05°. Closure < 10⁻¹² m. 44 pytest tests |
| **Aerodynamics** | LOM-1 `tools/cyclo/aero.py` (converged Newton solve); 2D URANS OpenFOAM v14 (`tools/cfd/make_cyclo2d.py`, `post_forces.py`) | exact θ(ψ) table, rpm, two polar calibrations, mesh / time step | thrust, power, FM, thrust direction offset φ₀, effect of e | LOM-1 calibrated on Benedict 2010: quad +4 %, twin −5 %. Screening CFD B0 8.40 N lies inside the LOM-1 band 8.40–9.18 N. **Production CFD (wall-resolved, converged): 12.36 N 3D central at 2284 rpm, band 11.12–13.66 N** (`CFD_results_v18.md`); at the final 2480 rpm 14.55 N (13.09–16.10 N) |
| **Structural** | CalculiX 2.x via `tools/fea/` (`cage_model.py`, `cage_netload.py`, `spider_solid.py`, `boss_submodel.py`, `crank_solid.py`, `frame_model.py`, `campbell.py`, `window_v21.py`) | STEP v18–v21.1 geometry, centrifugal loads, thrust, aero torque, LOAD-1 rod and pin loads, bearing stiffness 7.5–15 N/µm | stresses and safety factors, Coriolis Campbell 1P/2P/4P/frame margins, hub compliance, bearing L10 | Spar beam deflection vs hand formula: 1.424 vs 1.420 mm (0.3 %). v19 model reproduces the Part 3 Campbell (1P 67 % / 4P 31 %). Spring reactions vs statics within 2 %. LOAD-1 rod 46 N (at 2290 rpm) equals the FEA load case. Spider-boss sub-models converged over 3 mesh levels. Final: Campbell ≥ 10.3 % at 2490 ± 25 rpm (`design_margin_study.md` §9.3) |
| **Mass / T-W** | CAD solid volume × density table + mass ledgers (`mass_ledger_v21_1.md`) | CAD v21.1 rev 6 solids (with the eccentric-pin stop and four spar root plugs), density table, catalogue masses | module mass 476.7 g (v19) → **505.1 g (v21.1 rev 6)**; T/W **2.937** central / **2.642** low edge at 2490 rpm | CAD parameter and material audits clean (`cad_v21_1_report.md`). As-built 505.1 g (501.6 g + 1.0 g eccentric-pin stop + 2.43 g spar root plugs) vs spec 501.4 g (`cad_v21_1_report.md` §4, `design_margin_study.md` §9.6). The v16 rebuild reproduces 457.3 g exactly. Weighing on receipt planned |
| **Powertrain** | `component_selection.md` §3c, `tools/cyclo/optimise_v21_1.py` | rated 2490 rpm, rotor torque 1.333 N·m central (1.653 at the high-power edge), shaft power 348 W (band 272–432 W), turntable torque (LOAD-1), bearing loads (FEA) | T-Motor V2812 KV925 6S, **16T/88T 5.5 : 1, 12 mm Gates 2MGT belt**, **iFlight BLITZ E55**, **Pololu #5200 380:1 + encoder with DRV8838 driver** + 68T/15T, **SKF 61804** main bearings | Motor current 62.1 / 76.5 % of the 41.4 A 10-s rating (central / high edge). ESC 47 / 58 % of 55 A. Belt SF 1.96 / 1.57 (Gates LP&P at 13 695 motor rpm). Actuator margin 2.1 × on the max-efficiency torque, not stall (§6.5). 61804 L10 10 050 h at peak load (`design_margin_study.md` §9.3) |
| **DFMA** | `BOM_v21_1.csv`, `manufacturing_assembly_plan.md`, `mass_ledger_v21_1.md` | CAD part list, materials, suppliers, mass ledger | make/buy split, process per part, tolerances (ISO 286-1), balance grade (ISO 21940-11), inspection plan, cost **Rs 75 355** prototype (BOM v21.1) | The solid-to-BOM-to-ledger mapping was audited on v18 (59 solids + purchased items); the v21.1 BOM carries the final parts. Identical parts share programs and moulds. Design intent only; not built |

---

## Section 6: Kinematics, thrust vectoring and control

**Figures:**
- `w2_pitch_four_blades.png`: θ of all 4 blades over one revolution.
- `w3_pitch_vs_eccentricity.png`: θ(ψ) at e = 12.4 (static pre-set) / 14.0 (loaded at 2490 rpm) / 16.0 mm (slot maximum).
- `w4_vectoring_views.png`: rotor seen along its axis at ε = 0 / 90 / 180 / 270°. Blades, cranks, rods and thrust arrows are drawn from the solver.
- `w5_control_logic.png`: control block diagram (final parts).

From the earlier deliverable (`figures/kinematics/`): fig04 transmission angle, fig05 design map, fig08 vectoring map.

### 6.1 Mean pitch range (rod fixed at 115.08 mm) [CALC, KIN-V18]
| Slot setting e (mm) | 10.0 (slot min) | 12.0 | **12.4 (static pre-set)** | **14.0 (loaded, 2490 rpm)** | 16.0 (slot max) |
|---|---|---|---|---|---|
| Mean pitch θ₀ (deg, nose-out) | 5.70 | 5.88 | **5.92** | **6.13** | 6.52 |
- **Range over the slot: θ₀ = 5.7–6.5°.** The eccentricity barely changes the mean (+0.14° per mm).
- The mean is set by the rod length: **+2.7° per mm of rod**. The adjustable rod ends (±1 mm) therefore give a θ₀ range of about **3.4–8.8°** at e = 14 [CALC, `kinematics_vectoring_report.md` §3.3].

### 6.2 Pitch amplitude range [CALC, KIN-V18]
| e (mm) | 10.0 | 12.0 | **12.4 static** | **14.0 rated** | 16.0 |
|---|---|---|---|---|---|
| Max / min pitch (deg) | +32.1 / −17.8 | +38.5 / −22.4 | **+39.9 / −23.4** | **+45.7 / −27.1** | +54.1 / −31.9 |
| 1st-harmonic amplitude θ₁ (deg) | 24.7 | 30.0 | **31.1** | **35.5** | 41.5 |
| 2nd-harmonic amplitude (deg) | 1.4 | 2.1 | 2.3 | 3.0 | 4.2 |
| Transmission angle μ (deg) | 84.7–132.2 | 79.8–137.8 | 78.8–139.0 | 74.8–144.0 | 69.6–151.0 |
- **Amplitude range over the 10–16 mm slot: θ₁ = 24.7–41.5°** (peak-to-peak 49.9–86.1°).
- In operation (12.4 mm pre-set) the amplitude grows with rpm, because e_eff rises from 12.4 mm:

  | rpm | 0 | 1000 | 1500 | 1880 | 2290 | 2400 | **2490** | 2515 (governor band top) |
  |---|---|---|---|---|---|---|---|---|
  | e_eff (mm) [CALC] | 12.40 | 12.61 | 12.90 | 13.22 | 13.69 | 13.85 | **13.99** | 14.03 |
  | θ₁ (deg) [CALC] | 31.1 | 31.6 | 32.4 | 33.3 | 34.7 | 35.1 | **35.5** | 35.6 |

- **e = 16 is a geometric bound only.** The slot is set to 12.4 mm. A 16 mm static setting is not checked for eccentric fold; on the v19 shaft it ran away well before rated (`FEA_report_v19_netload.md` §4.3).

### 6.3 Phase control range [CALC, VEC-1; CAD]
| Quantity | Value |
|---|---|
| Phase (turntable / eccentric angle ε) range | **360°, continuous**. The Pololu gearmotor has no end stop; its encoder (12 CPR × 380 ≈ 4 560 counts per output revolution [M]) is counted in the Pico firmware, so the number of turns is not limited. Homing is by the hall index on the turntable |
| Thrust direction law | **φ_T = ε + φ₀**: slope exactly 1, \|T\| independent of ε **in the ideal rigid model** (symmetry proof and the physical error budget in §6.9: ±1.2° RSS after φ₀ calibration) |
| Offset φ₀ | +0.5° (2D CFD B0) to +21.8° (LOM-1; +21.4° to +21.8° at 2490 rpm); band −5° … +22°; calibrated on the test stand as φ₀(rpm) |
| Collision check | 0 collisions in every sweep, including ε = 0 / 90 / 180 / 270° (`cad_v21_1_report.md` status) |

### 6.4 Maximum actuator displacement [CALC; M]
| Quantity | Value |
|---|---|
| Turntable angle | 360° continuous (no end stop); ±180° covers every thrust direction |
| Actuator output angle | 4.53 gearmotor-output turns per turntable turn: **±815° of output for ±180°** of vectoring. ±90° of vectoring = ±408° of output |
| Eccentric-pin travel, e = 12.4 / 14.0 / 16.0 mm | full circle 77.9 / 88.0 / 100.5 mm of arc. Chord for a 90° step: 17.5 / 19.8 / 22.6 mm. Chord for a 180° step: 24.8 / 28.0 / 32.0 mm |
| Slot (radial) adjustment | 10–16 mm, set on the ground (not an in-flight actuator). Build trim with an adjustable stop: measure c_total statically (37.4 N, dial gauge), set e_set = 14.0 − c × 37.4 N, then check at 2490 rpm by strobe pitch; accept e_eff 14.0–14.5 mm (`design_margin_study.md` §9.7) |

### 6.5 Maximum actuator torque [CALC, LOAD-1; M]
Worst over balanced / 5 mm-aft CG and x_cp = 0 / 0.15c:
| Operating state | Turntable torque, mean | **Turntable torque, peak \|τ\|** (4P ripple) | Eccentric-pin force, peak |
|---|---|---|---|
| e_eff 14.0 mm, 2490 rpm (rated) | −0.005 N·m | **0.165 N·m** | 59.7 N |
| e_eff 14.0 mm, 2515 rpm (top of the ± 25 rpm governor band) | −0.005 N·m | **0.168 N·m** | 60.9 N |
| e 16.0 mm, 2515 rpm (geometric bound, not reachable with the 12.4 mm pre-set) | −0.010 N·m | 0.361 N·m | 97.2 N |
- **Design value at rated (2490 rpm): 0.165 N·m at the turntable.** Through 68T/15T (4.53 : 1, η 0.85 [HYP]) this is 0.043 N·m at the gearmotor output, i.e. 0.44 kg·cm. (`design_point.json` uses 0.164 N·m from the optimiser's load case, 0.0427 N·m at the gearmotor.)
- **Selected actuator (revision 5): Pololu #5200, 380:1.** Design basis: its maximum-efficiency torque, 0.944 kg·cm = 0.0926 N·m (scaled from the #5198 specs page [HYP]): **margin 2.1 ×** at 2490 rpm and at 2515 rpm (`design_point.json` `servo_margin_x`, basis named in `servo_margin_basis`). Against its theoretical stall (5.0 kg·cm) the ratio is 11.4 ×, reference only.
- At the top of the governor band (2515 rpm) the peak is 0.168 N·m (0.044 N·m at the gearmotor). §6.7 uses this worst case for the loaded speed.
- The earlier #5198 (298:1) figures of 7.7 × were against its theoretical stall; on the realistic bases below it has less than 2 ×.

**Margin on a realistic torque basis.** Pololu states that the stall torque is a theoretical (extrapolated) value and that stalling can damage the gearbox; the 7.7 × above is therefore not the design margin. Pololu data for #5198 (298:1 HPCB 6 V, 11 g; https://www.pololu.com/product/5198/specs and the micro-metal-gearmotor category page, read 13 Nov):
- stall 3.4 kg·cm (theoretical), stall current 1.5 A, no-load 110 rpm / 0.15 A;
- **maximum-efficiency point: 0.74 kg·cm at 85 rpm, 0.42 A, 26 %** (specs page);
- **recommended upper limit for instantaneous torque: 2 kg·cm** for this gear ratio (2.5 kg·cm for 380:1 and 1000:1); Pololu gives no continuous rating;
- general brushed-DC guidance: ≤ 25 % of stall current.

Demand at the gearmotor output (peak of the 4P ripple, mean ≈ 0): **0.436 kg·cm** at 2490 rpm, 0.445 kg·cm at 2515 rpm.

| Basis (Pololu #5198, 298:1) | Allowed torque | Margin at 2490 / 2515 rpm |
|---|---|---|
| Theoretical stall (not a design basis) | 3.4 kg·cm (0.33 N·m as used above) | 7.7 × / 7.5 × |
| Instantaneous limit (Pololu) | 2.0 kg·cm | 4.5 × / 4.4 × |
| 25 % of stall torque | 0.85 kg·cm | 1.9 × / 1.9 × |
| **Maximum-efficiency torque (design basis)** | **0.74 kg·cm** | **1.6 × / 1.6 ×** |
| 25 % of stall current (0.375 A → linear torque–current line) | 0.57 kg·cm | 1.3 × / 1.2 × |

- **On the continuous-torque bases the 298:1 has less than 2 × margin.** The peak basis is conservative: the load is a zero-mean ripple at 166 Hz whose RMS is ≈ 0.7 × peak (0.31 kg·cm → 2.4 × against the max-efficiency torque), but the design value is taken on the peak.
- **Selected: Pololu #5200, 380:1 Micro Metal Gearmotor HPCB 6 V with 12 CPR encoder, back connector** (same 10 × 12 mm frame, same encoder and connector, so a drop-in; steel gearbox plates; stall 5.0 kg·cm theoretical, no-load 85 rpm, instantaneous limit 2.5 kg·cm). Pololu publishes no mass for it; the same frame gives ≈ 11 g (0 g change, to be weighed) [HYP].

| Basis (Pololu #5200, 380:1) | Allowed torque | Margin at 2490 / 2515 rpm |
|---|---|---|
| Instantaneous limit (Pololu) | 2.5 kg·cm | 5.7 × / 5.6 × |
| 25 % of stall torque | 1.25 kg·cm | 2.8 × / 2.8 × |
| **Maximum-efficiency torque** (0.74 kg·cm × 380/297.92, same motor [HYP: not on the page]) | **0.94 kg·cm** | **2.1 × / 2.1 ×** |
| 25 % of stall current | 0.83 kg·cm | 1.9 × / 1.8 × |

- The other options are worse: 1000:1 (#5202, 11 kg·cm, 33 rpm) is too slow (90° in ≈ 2.1 s); keeping the 298:1 with a 68T/12T gear (5.67 : 1) gives 2.1 × on the max-efficiency basis but needs a new pinion and centre distance in CAD.
- The mean torque is ≈ 0, because the inertial loads are conservative. The actuator mainly holds a **4P ripple at ≈ 166 Hz** (4 × 2490 / 60). The 298:1 spur gearbox is not self-locking, so the position loop holds it (≈ 10 % of stall current, drivetrain-select). Keep the mesh low-backlash and measure the turntable reaction on the spin rig.

### 6.6 Maximum vectoring angle
| Quantity | Value |
|---|---|
| Thrust-vector range per module | **360°**: any direction in the rotor plane, at constant \|T\| |
| Range used by the vehicle concept | ±19° (12° forward + 7° differential yaw, `cyclocopter_showcase_report.md`). Hover is ε = 90° − φ₀ |
| Limits | None from the linkage (closure margin \|cos\| ≤ 0.71 at every ε). The thrust leaves the rotor plane only through 3D effects (not modelled) |

### 6.7 Bandwidth and response [CALC from M data; HYP where marked]
Pololu #5200 (380:1, selected) at 6 V: 85 rpm no-load [M], i.e. 510 °/s at the gearmotor output and **112.5 °/s at the turntable**. At the design torque (0.445 kg·cm at 2515 rpm = 8.9 % of the 5.0 kg·cm theoretical stall), the linear torque–speed line gives **102.4 °/s**. Pololu publishes 6 V data only; at 5 V the speed is ≈ 17 % lower [HYP].
| Response | Value |
|---|---|
| 0 → 90° vectoring step | **0.93 s** (0.88 s at 102 °/s + 0.05 s acceleration/settling [HYP]); 0.80 s at no-load speed |
| 0 → 180° vectoring step | **1.81 s** (1.60 s at no-load speed) |
| Small-signal bandwidth, rate-limited f = ω_max / (2π A) | **8.1 Hz at ±2°, 3.2 Hz at ±5°**, 1.6 Hz at ±10°, 0.8 Hz at ±20° |
| For comparison, #5198 (298:1, not selected) | 126 °/s loaded; 0 → 90° 0.77 s, 0 → 180° 1.48 s, ±5° 4.0 Hz |
| Position-loop bandwidth | set by the encoder PID on the Pico 2; ≈ 5–10 Hz expected for this class [HYP], so **≈ 3 Hz is quoted for ±5° commands** (rate limit 3.2 Hz) |
| Rotor flow re-establishment after a change in ε | ≈ 2–5 revolutions = 0.05–0.13 s at 2490 rpm [HYP]: not limiting |
| Magnitude (rpm) loop | Rotor inertia ≈ 1.6 × 10⁻³ kg·m² [CALC, v21.1 masses]. Aerodynamic time constant I·Ω/(2Q) = **0.16 s** (open-loop pole 1.0 Hz). With ≈ 0.77 N·m rotor torque headroom (motor 41.4 A 10-s rating vs 25.7 A at rated), a 10 % rpm step takes **≈ 0.06 s**, so a closed rpm loop of 2–5 Hz is feasible [CALC/HYP] |
| Conclusion | Direction takes ≈ 0.35 s for a 30° step (0.64 s for a −30° → +30° swing) and has ≈ 3 Hz bandwidth for ±5° corrections. That is adequate for trim, forward flight and yaw. It is slow for fast attitude stabilisation (`component_selection.md` §4 says the same), which should use the faster rpm (magnitude) channel [CALC] |

### 6.8 Control input → mechanical output → thrust-vector response
| # | Control input (actuator) | Mechanical output | Thrust-vector response | Gain / range |
|---|---|---|---|---|
| 1 | Turntable angle ε (Pololu #5200 position command through the DRV8838, 4.53 : 1) | Eccentric pin rotates about the rotor axis; every blade's schedule shifts in azimuth, θ_j(ψ − ε) | **Direction** φ_T = ε + φ₀; \|T\| unchanged | dφ_T/dε = 1 (exact); 360°; ≈ 102 °/s |
| 2 | Rotor speed Ω (BLITZ E55, DShot, rpm loop on the Pico 2) | Blade speed ΩR; e_eff grows with Ω through the hub shift (12.4 → 14.0 mm at 2490 rpm) | **Magnitude** \|T\| = 14.55 N at 2480 rpm (band 13.09–16.10 N). Not exactly ∝ Ω², because e_eff(Ω) is included (coupled curve `figures/summary/s6_thrust_vs_rpm_coupled.png`: 10 N at 2089 rpm central, 2191 rpm low edge); use the measured T(rpm) map. Direction unchanged (the shift lies along the eccentric) | ≈ 0.06 s for a 10 % step; governor ceiling 2480 rpm, band ± 25 rpm (as-built Campbell, `design_margin_study.md` §9.8) |
| 3 | Slot eccentricity e_set (ground adjustment, 10–16 mm; set to 12.4) | Pitch amplitude θ₁ = 24.7–41.5°, top pitch +32 … +54° | \|T\| at a given rpm (LOM-1 2D, 1880 rpm: 5.4 N at e = 10 → 9.2 N at e = 14); φ₀ shifts 24° → 22° (LOM-1) | +2.8° θ₁ per mm; stall above ≈ 50° top pitch |
| 4 | Rod length L (threaded rod ends, ±1 mm, ground) | Mean pitch bias θ₀ (+2.7° per mm); blade-to-blade matching | Fine trim of \|T\| and power loading; equalises the 4 blades (a 1P force imbalance if mismatched) | ±0.05 mm matching → ±0.14° |
| 5 | Differential ε between left and right modules (vehicle FC) | Opposite turntable angles on the two sides | Forward force with the body level (common ε), yaw moment (differential ε) | ±19° used in the showcase manoeuvres |

### 6.9 Vectoring accuracy: what the symmetry proves, and the physical error budget
**What the 10⁻¹² result proves (mathematics of the ideal model).** The four blades are identical and 90° apart, and the eccentric pin is the only element that breaks the rotational symmetry. Turning the pin by ε about the rotor axis is therefore the same as turning the whole linkage, so every blade runs the schedule θ(ψ − ε). The force field on the rotor is the ε = 0 field rotated by ε, and its revolution average rotates with it: **F(ε) = R(ε) F(0)**, hence φ_T(ε) = φ_T(0) + ε and |T(ε)| = |T(0)| exactly. The solver check (24 values of ε: |T| spread below 10⁻¹² %, slope dφ_T/dε = 1 to round-off) shows that the code implements this identity without discretisation artefacts (the azimuth grid shifts consistently with ε). It is a proof about the **ideal rigid model**. It says nothing about backlash, compliance, sensor resolution, part tolerances, blade-to-blade differences, 3D effects or the uncertainty in φ₀; those are budgeted below. The hub shift under load lies along the eccentric, so it turns with ε and adds no direction error.

**Error budget for the physical system (thrust direction, degrees).** [HYP] values are estimates to be measured on the spin rig.

| Source | Basis | ± deg |
|---|---|---|
| Gearmotor output backlash | ≈ 3° total at the 380:1 output [HYP: Pololu does not publish it], ÷ 4.53. The 4P torque ripple reverses sign, so the full band is exercised; the encoder sits on the motor and does not see it | ±0.33 |
| Spur mesh backlash 68T/15T (m 0.8) | 0.10 mm total [HYP] at the 68T pitch radius 27.2 mm | ±0.11 |
| Drive-train torsional compliance | 0.168 N·m peak ripple; printed 68T gear, pinion and 3 mm D-shaft, ≤ 0.2° total [HYP] | ±0.10 |
| Encoder quantisation | 12 CPR × 380 × 4.53 = 20 672 counts per turntable turn → 0.017° | ±0.009 |
| Homing (hall index on the turntable) | ±0.15 mm switching repeatability at r ≈ 25 mm [HYP] | ±0.34 |
| Eccentric-pin position, tangential | ±0.05 mm at e 14 mm (pin/insert fit) | ±0.20 |
| φ₀ calibration residual | measured on the test stand as φ₀(rpm); ±1° repeatability [HYP]. **Uncalibrated, the model band is −5° … +22°** | ±1.0 |
| φ₀ change inside the governor band | LOM-1 φ₀ at 2465 and 2515 rpm identical (21.79° / 21.43° per calibration); e_eff moves 0.03 mm → < 0.02° | ±0.02 |
| **Total, mechanical only** (first six rows) | RSS / worst-case sum | **±0.54 / ±1.09** |
| **Total, with the calibrated φ₀** | RSS / worst-case sum | **±1.14 / ±2.11** |

- The direction error is dominated by the φ₀ calibration; the mechanism itself holds the commanded angle to about ±0.5° (RSS).
- The backlash term can be removed with a light preload on the turntable (a torsion spring or a friction washer giving a one-sided torque larger than the 0.168 N·m ripple) or by closing the loop on a turntable-mounted encoder; neither is in the current design.
- With the earlier 298:1 the encoder term was ±0.011°; the totals are unchanged at the quoted precision.

