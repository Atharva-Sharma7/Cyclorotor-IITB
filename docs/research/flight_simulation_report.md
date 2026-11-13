# Quad-cyclocopter v21.1: CAD build and 6-DOF flight simulation

Date: 2026-11-13. **Presentation piece.** The competition deliverable remains the single module, CAD v21.1 (`cad_v21_1_report.md`).

This report covers four things:
- the drone rebuilt in AutoCAD from four verified v21.1 modules, at the final rev 6 (13 Nov 11:38). Rev 5 added the adjustable eccentric stop (an M3 set screw and jam nut in the turntable insert) and the Pololu #5200 label. Rev 6 added a CF plug in each spar root;
- a 6-DOF flight simulation driven by the CAD mass properties and the final design point;
- the results of the simulated missions;
- the package that renders the simulated flight on cloud hardware.

Origin tags follow `README.md`: [CAD] AutoCAD measurement, [DP] `design_point.json` (final, 13 Nov 10:54), [CALC], [HYP].

## 1. CAD build (`cyclocopter_v21_1.lsp`, AutoCAD Mechanical 2027)
The generator derives from the v18 showcase (`cyclocopter_showcase.lsp`, unchanged). It loads `cyclorotor_v21_1.lsp` and runs `(c211:build 0.0)` once. It then copies the 83 module solids into moving block groups, so every pose only transforms block references:
- frame;
- turntable, including the M3 stop;
- cage;
- four blades, each with its spar root plug;
- one rod with its two eye bearings.

| Check (fresh drawing, 13 Nov) | Result |
|---|---|
| `c211:param-check` / `c211:table-check` / material map | none missing / none missing / every v21.1 material mapped |
| Pitch range at e = 14 | +45.70 / −27.13° (= `cad_v21_1_report.md`) |
| Build | 111 block references in 3 s; all 83 module solids in exactly one block (28 frame, 5 turntable, 18 cage, 4 × 5 blade, 4 × 3 rod) |
| Mirror check (aft modules are mirror images of the front ones) | pitch schedules identical to **0.000°** |
| Clearance sweep `(ccx:check 15.0 '(0 90 180 270))` | **0 contacts in 6,230,700 pair tests**: rotor parts vs airframe 1,440,000; vs the other three modules 4,780,800; module frames vs airframe 9,900; 708 s |
| Module mass in the drone build | 476.6 + 28.5 purchased = **505.1 g** (= `cad/cyclorotor_v21_1_mass_breakdown.csv`, rev 6) |
| STEP export | 407 solids (4 × 83 + 75 airframe), 10.6 MB, `cad/cyclocopter_v21_1.stp`; DWG `cad/cyclocopter_v21_1.dwg` |

**Airframe change for v21.1.** The v21.1 drive end has three struts from the cartridge collar to the standoff tops. The v18 outboard ladder beam was bolted exactly there. The outboard beam now rests on an Al spacer post, Ø8 × 6 mm, standing on each 210° and 330° strut foot. It sits at y = ±500.6 mm instead of ±479 mm. A washer plate stays under the upper plate pad. The inboard washer sits on the 12.6 mm lower plate. The sweep above includes the posts.

**Mass [CAD]** (`cad/cyclocopter_v21_1_mass.csv`):

| Group | g |
|---|---|
| Modules, 4 × 505.1 | 2020.3 |
| Airframe structure (pod, ladder beams, cross beams, skids, legs, feet, brackets, posts, cables) | 955.7 |
| Battery, 6S 4000 mAh class [HYP] | 560.0 |
| Electronics (FC, GPS, PDB, RX; ESCs are in the modules) | 94.0 |
| Wiring/connector and joint/fastener adders [HYP] | 100.0 |
| **All-up weight** | **3730.0** |

**Mass properties [CAD]** come from AutoCAD's own per-solid volume, centroid, moments and products (`cad/cyclocopter_v21_1_export/massprops.csv`), assembled by `tools/flight/cadmass.py`:

| Property | Value |
|---|---|
| CG (body frame: origin at the rotor-axis height between the modules) | x −0.3 mm, y 0.0, z **−29.7 mm** |
| Inertia about the CG, Ixx / Iyy / Izz | **0.422 / 0.139 / 0.529 kg·m²**; Ixz 0.0003 |
| Rotating group per module, about its axis | 216.4 g, **1.700 × 10⁻³ kg·m²**; its CG lies 0.7 mm off the axis at rotor angle 0 |

AutoCAD reports products of inertia as −∫ab dV. The test suite checks this sign on the motor pad.

**Spin senses.** The aft modules are mirror images, and an angular velocity is a pseudovector, so their rotors turn opposite to the front ones. FL and AR turn about −Y; FR and AL turn about +Y. Their angular momenta and drag torques therefore cancel in every primary manoeuvre: collective, roll, pitch and yaw. `ccx:spin-axis` in the v18 showcase omitted det R for the mirrored modules. That affects only a printed check; it is fixed in the v21.1 file.

## 2. Flight simulation model (`tools/flight/`)
The simulation is a 6-DOF rigid body about the CG with quaternion attitude. It has four rotor, drive and actuator sets, a battery, wind, and skid contact with the ground. RK4 integrates it at a 4 ms step, and the controller runs at 250 Hz. Every number comes from the CAD export, the final design point or a project report; assumed values are tagged [HYP], and the robustness case varies the important ones.

| Element | Model | Source |
|---|---|---|
| Mass, CG, inertia, rotor spin inertia, rotor positions and senses | Assembled from AutoCAD per-solid mass properties | [CAD] |
| Thrust vs rpm | 14.68 N × (n/2490)² × k(n). k(n) is the offset–speed coupling: 0.960 at 2000 rpm, 1.000 at 2490 rpm. The model reproduces the design point's 10.0 N at 2088 rpm | [DP] `figures/summary/coupled_thrust.json`, `design_margin_study.md` §9.7 |
| Thrust vs flight condition | Blade element (linear in inflow) + momentum on A = 2Rb = 0.055 m². Hover thrust is exact. Climb loses about 4 % per m/s and edgewise flight gains a few % | inflow sensitivity σ_in = 1.0 [HYP]; 0.5–1.5 tested |
| Thrust direction | Turntable angle + φ₀ in the module frame, magnitude unchanged (EQ-VEC-001); φ₀ = +0.5° | `kinematics_vectoring_report.md` §4 |
| Shaft power | T (V⊥ + κ v_i) + P₀ (n/2490)³ (1 + 3 μ²). κ = 1.15; P₀ = 171.4 W, so the rated point gives 347.6 W | [DP]; κ and the μ² term [HYP] |
| Rotor drag in edgewise flow | H = c_H ω u_edge, c_H = 4.7 × 10⁻⁴ N/(rad/s · m/s) (blade Cd 0.10) | [HYP] |
| Skid download | 2.9 % of thrust: a 12 mm tube across each 250 mm wake, Cd 1.2 | [CALC] |
| Drive | Belt 5.5 : 1, efficiency 0.95. Effective inertia 1.94 × 10⁻³ kg·m², from the rotor [CAD] plus the reflected motor bell, 8 × 10⁻⁶ kg·m² [HYP] | [DP] |
| Motor and ESC | KV 925, Ri 0.06 Ω, I₀ 1 A, current limit 41.4 A. Iron loss is calibrated so the rated point draws 457.3 W. The model gives 25.71 A at rated (= [DP]) | [DP] |
| rpm governor | PI on rotor speed, 40 rad/s bandwidth, ceiling 2490 rpm. Command slew: 1000 rpm/s on the ground, 3000 rpm/s in flight | [DP] ceiling; bandwidth [HYP] |
| Vectoring actuator | Pololu #5200 380 : 1 via 68/15: 102°/s slew, 3.2 Hz small-signal bandwidth | `handover/kinematics-vectoring.md` addendum 7; `design_point.json` |
| Battery | 6S 4.0 Ah LiPo, 25 mΩ, cell open-circuit voltage vs state of charge; avionics 6 W | [HYP] |
| Airframe drag | CdA 0.14 / 0.20 / 0.15 m² (x / y / z), from the CAD frontal areas | [HYP] |
| Ground | Six skid contact points, spring–damper, friction 0.8 | [HYP] |

**Controller (`control.py`).** It has four stages:
1. **Position loop.** A PID (1.5 rad/s horizontal, 2.2 rad/s vertical) with drag feed-forward gives the force needed.
2. **Attitude target.** Pitch is held at zero, because the turntables provide the forward force. All rotor axes are lateral, so the drone cannot push sideways without rolling; roll is set to put the lateral force into the body X–Z plane.
3. **Attitude loop.** A geometric SO(3) law, with gyroscopic and rotor-torque compensation, holds the attitude (9 / 9 / 4 rad/s).
4. **Allocation.** A least-norm allocation splits forward force, vertical force, roll, pitch and yaw moments over the four thrust vectors. If a rotor saturates, vertical force, roll and pitch keep priority.

Each thrust becomes an rpm command on the design-point curve. Each direction becomes a turntable angle with the nominal φ₀, unwrapped multi-turn. The controller always uses nominal values; the robustness case changes only the plant.

**Verification (`tools/tests/test_flight.py`, 10 tests; full suite 54 passed).** The tests check that:
- the Python four-bar matches AutoCAD's `c211:blade-state` to 5 × 10⁻⁷ over 10,080 values, with pitch range +45.70 / −27.13°;
- the AutoCAD product-of-inertia sign is handled;
- the mass equals the CAD table, 3.730 kg and 505.1 g per module, with 216.4 g rotating;
- the diagonal spin pairs cancel;
- the rated point gives 14.68 N, 347.6 W, 25.71 A and 457.3 W, and the coupled curve gives 10.0 N at 2088 rpm;
- the thrust direction follows the turntable exactly;
- hover turntable angles point the thrust up;
- the allocation reproduces any wrench;
- a take-off and hover settle within 3 cm.

## 3. Results
### 3.1 Hover and level flight
| Airspeed | Rotor speed | Thrust tilt (body level) | Body pitch (multirotor style) | Shaft power, 4 rotors | Battery power |
|---|---|---|---|---|---|
| hover | **2032 rpm** | 0 | 0 | 742 W | **1003 W** |
| 2 m/s | 2026 rpm | 1.8° | −1.8° | 743 W | 1004 W |
| 4 m/s | 2012 rpm | 4.6° | −4.6° | 750 W | 1013 W |
| 6 m/s | 2004 rpm | 8.5° | −8.5° | 776 W | 1046 W |
| 8 m/s | 2020 rpm | 13.3° | −13.3° | 840 W | 1129 W (pitched: 1132 W) |

- Hover needs 9.42 N per module. That is the weight share plus the 2.9 % skid download, at 2032 rpm. It leaves **458 rpm to the 2490 rpm ceiling**.
- The drone's T/W at the rated speed is **1.60** with the central thrust and **1.44** at the low edge of the band. Phase current in hover is 17.2 A, 41 % of the 41.4 A limit.
- **Level body and pitched body cost the same power**, within 0.4 % at 8 m/s (figure 7). What the cyclorotors add is the attitude: the airframe stays level and the thrust vectors tilt instead.

### 3.2 Demonstration mission (figures 1–4)
Take-off, then hover, forward flight, sideways flight, a 90° yaw, a climb, a 4 m/s gust, the return while yawing, and landing. The flight lasts 73.5 s, 68.2 s of it airborne over 63.8 m. Setpoints are minimum-jerk paths for the CG.

| Phase | Time (s) | Max / RMS position error | Peak speed | Max roll / pitch | Rotor speed | Max thrust tilt | Mean battery power |
|---|---|---|---|---|---|---|---|
| take-off to 1.7 m | 2–6 | 3.8 / 2.3 cm | 0.68 m/s | 0.0 / 0.01° | 1200–2128 rpm | 0.1° | 1029 W |
| hover | 6–9, 21–24 | 3.7 / 2.5 cm | 0.03 m/s | 0.0 / 0.04° | 2029–2035 rpm | 0.1° | 1002 W |
| **forward 24 m, body level** | 9–21 | 6.6 / 4.1 cm | **3.75 m/s** | 0.0 / **0.06°** | 2001–2053 rpm | **7.6°** | 1009 W |
| **sideways 8 m** | 24–32 | 4.0 / 2.9 cm | 1.87 m/s | **4.4°** / 0.0° | 2013–2051 rpm | 0.0° | 1001 W |
| **yaw 90° in place** | 32–36 | 4.1 / 1.9 cm, yaw 2.2° | 0.05 m/s | 0.9 / 0.02° | 2015–2050 rpm | 1.8° (left and right opposite) | 1003 W |
| climb to 3.5 m | 36–40 | 5.0 / 3.3 cm | 0.82 m/s | 0.0 / 0.01° | 1985–2106 rpm | 0.3° | 1026 W |
| hover in a 4 m/s gust | 40–48 | **11.2** / 3.9 cm | 0.15 m/s | 3.4 / 0.0° | 1996–2042 rpm | 0.0° | 999 W |
| return 25 m while yawing back | 48–62 | 5.6 / 3.6 cm | 3.37 m/s | 4.4 / 0.08° | 2008–2044 rpm | 4.1° | 1001 W |
| descent | 62–67 | 4.2 / 3.2 cm | 0.88 m/s | 0.2 / 0.03° | 1963–2069 rpm | 0.1° | 980 W |
| touchdown | 67–70 | 2.7 / 2.0 cm | 0.27 m/s | 0.0 / 0.0° | 2000–2041 rpm | 0.0° | 986 W |

Over the whole flight:

| Quantity | Value |
|---|---|
| Body pitch, maximum | **0.08°** |
| Roll, maximum | 4.4° |
| Highest rotor speed | **2128 rpm** (362 rpm under the ceiling) |
| Phase current, peak | 30.4 A (73 % of the 10-s rating), during the spool-up to take-off |
| Battery current, peak | 79.4 A (19.9C), during the spool-up |
| Pack voltage, minimum | 23.0 V |
| Energy | **19.3 Wh**, 20 % of the pack's charge |
| Touchdown speed | **0.06 m/s** |

### 3.3 Gust rejection (figure 5)
A 1-cosine gust, 4 m/s peak over 2 s, hits the hovering drone from its left. The CG moves 10.5 cm along the gust and 4 cm vertically, and returns within about 2 s.

The drone rolls 3.4° into the gust. It does this with a left–right rotor-speed difference of about 30 rpm, while the turntables stay put. A sideways force can only come from rolling, because the thrust vectors cannot point along the rotor axes.

### 3.4 Robustness (figure 6)
The same mission and the same controller are flown with every adverse plant error at once:
- thrust at the low edge of the production band (−10 %);
- thrust direction offset φ₀ = +21.8° in the plant (the LOM-1 extreme) while the controller still assumes +0.5°;
- CG 15 mm forward;
- inflow sensitivity 1.5;
- a 2.2 m/s headwind with 0.6 m/s turbulence, plus the same gust.

| Result | Nominal | Robustness case |
|---|---|---|
| Max position error after take-off | 11.2 cm (gust) | 10–42 cm by phase; the largest is during forward flight into the turbulent headwind |
| Max position error, take-off | 3.8 cm | 50.5 cm, while the integrators absorb the 16 % vertical thrust shortfall |
| Highest rotor speed | 2128 rpm | **2374 rpm** (116 rpm under the ceiling) |
| Max pitch / roll | 0.08 / 4.4° | 2.1 / 4.3° |
| Phase current, peak | 30.4 A | 30.0 A |
| Energy | 19.3 Wh | 22.6 Wh (+17 %) |
| Touchdown speed | 0.06 m/s | 0.10 m/s |

The mission completes in every phase. A uniform φ₀ error rotates all four thrusts by the same angle. Forward and aft modules sit mirrored, so the horizontal components cancel in hover and only cos 21.3° = 0.93 of the thrust stays vertical. The controller recovers that through rpm. This is why φ₀ is a calibration item (test-stand procedure in `kinematics_vectoring_report.md` §4.2) and not a safety item.

### 3.5 Climb and endurance
**Climb.** The steady vertical climb rate with all rotors at 2490 rpm is **7.3 m/s** at σ_in = 1.0. Over σ_in 1.5 to 0.5 it is 6.3–9.3 m/s.

**Endurance** (figure 8): quasi-steady hover at 1.7 m until 20 % state of charge, batteries of the same 6S family at 0.14 kg/Ah [HYP].

| Pack | AUW | Hover rpm | Battery power | Hover time to 20 % |
|---|---|---|---|---|
| 6S 4000 mAh (CAD) | 3.730 kg | 2032 | 1003 W | **4.2 min** |
| 6S 5000 mAh | 3.870 kg | 2066 | 1053 W | 5.1 min |
| 6S 6000 mAh | 4.010 kg | 2100 | 1104 W | 5.8 min |

Hover is 269 W per kg of aircraft, so endurance is short; the mission above uses 20 % of the 4000 mAh pack. A larger pack buys 0.7–0.8 min per extra ampere-hour.

## 4. What the model does not cover
These limits are what a test flight would settle:
- **Rotor aerodynamics are low order.** Thrust and power at the design point are exact; their change with climb and edgewise speed rests on σ_in, κ and c_H [HYP]. The robustness case and the climb sensitivity bracket them. The model is meant for advance ratio up to about 0.35, which is 8 m/s at hover rpm.
- **The thrust offset φ₀ is held constant with speed.** The literature reports tens of degrees of change with advance ratio. The robustness case covers a 21° error.
- **No rotor-to-rotor wake interaction**, and no blade-level unsteady loads; those are the CFD and FEA reports' domain.
- **A rigid airframe**, an ideal state estimate with no sensor noise or delay, and a battery model of catalogue class.

## 5. Video: cloud render package
Nothing is rendered on the local PC; at the user's direction, rendering runs on cloud hardware at the best available quality. `python tools/render/prepare_render.py` builds the self-contained package `render/v21_1_flight/` (5.9 MB):
- the 49 CAD meshes, from AutoCAD STLOUT at FACETRES 10;
- `scene.json`, with placements, physically based materials, the camera plan and captions;
- `track.csv`, the nominal flight at 240 Hz;
- `kin211.py`, the four-bar, validated against AutoCAD;
- `render_cyclocopter.py`, the Blender Cycles script;
- `post_encode.py`, for captions and the MP4;
- `CLOUD_BRIEF.md`, the run instructions.

The **`max` preset** renders 3840 × 2160 at 60 fps with 1024 adaptive samples and OpenImageDenoise. It uses depth of field, motion blur on the rotors, a physical sky and 16-bit frames, 4411 frames in all. `--every`, `--start/--end` and resume make chunked runs safe.

**Package checks (`prepare_render.py --check`):**
- 106 instances and 49 meshes;
- 17,641 samples;
- the landed pose puts the skids on the ground;
- the four-bar closes on every checked sample;
- at most 53° of rotor travel between samples.

The Blender script itself runs only on the render machine; its draft pass is the first step of the brief.

**Status.** The package is pushed to the private repository Atharva-Sharma7/cyclocopter-v21-1-render (`main` at baef752: the package plus the rev 5 and rev 6 updates). Two cloud render attempts failed before any work: the first on an API error, the second because Claude's GitHub app was not yet authorised for the private repository. After the owner authorised it, a third cloud session was started. It renders the commit that was on `main` when it began; rev 5 and rev 6 look the same, since the plugs are inside the spars. It delivers to the branch `render/output`. Nothing has been rendered on the local PC.

## 6. Reproduce
```bash
python -m tools.flight.missions
```
```bash
python -m tools.flight.plots
```
```bash
python -m pytest tools/tests
```
```bash
python tools/render/prepare_render.py
```
In AutoCAD, run these in a new drawing:
```
(load "C:/Users/athar/OneDrive/Desktop/Techfest/cyclocopter_v21_1.lsp")
(ccx:build)
(ccx:check 15.0 '(0.0 90.0 180.0 270.0))
(ccx:export-all)
(ccx:export-meshes (strcat *ccx-root* "cad/cyclocopter_v21_1_export/meshes/"))
(ccx:step (strcat *ccx-root* "cad/cyclocopter_v21_1.stp"))
```
The missions run takes about 3 min, the AutoCAD sweep 622 s and the exports under 10 s. The figures are `flight_sim/figures/fig1…fig8`. Logs are `flight_sim/mission_nominal.csv` and `mission_robust.csv` at 50 Hz, plus the `*_full.npz` files at 250 Hz. The numbers are in `flight_sim/summary.json`.
