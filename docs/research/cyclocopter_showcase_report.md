# Showcase Quad-Cyclocopter Drone: Layout, Materials, Animation (AutoCAD Mechanical 2027)

Date: 2026-11-08, rebuilt on **v18** on 2026-11-12 (the first build used v17; v18 = v17 + the 4P resonance fix, `cad_v18_report.md`).
**This is a kinematic visualisation and packaging study, not a flight simulation.** The competition deliverable remains the **single cyclorotor module (v18)**; the drone exists for the final presentation and viva. Every number carries its origin tag ([CALC] from the CAD, [CFD] from `CFD_results_v16.md`, [HYP] assumed, UNVERIFIED for catalogue classes not yet confirmed).

## 1. Files
| File | Content |
|---|---|
| `cyclocopter_showcase.lsp` | Generator core (prefix `ccx:` / `CCX_`): configuration, matrices, module placement, thrust-direction mapping, blocks from the v18 build, materials. Commands `CCX_BUILD`, `CCX_POSE`, `CCX_EXPLODE`, `CCX_DEMO`, `CCX_CHECK`, `CCX_LAYOUT`, `CCX_STILLS`, `CCX_STEP` |
| `tools/showcase/ccx_airframe.lsp` | Airframe parts, block inserts, pose / explode, `CCX_BUILD` |
| `tools/showcase/ccx_checks.lsp` | Mass table, mirrored-schedule check, clearance sweep, named views, stills, SHOWCASE layout, STEP export |
| `tools/showcase/ccx_anim.lsp` | Storyboard, frame renderer (PNGOUT per frame), live `CCX_DEMO` |
| `tools/showcase/make_animation.py` | Drives the frame render through the project AutoCAD MCP server module, adds the title card and captions, encodes MP4 (OpenCV) and GIF (Pillow), keeps 6 stills |
| `cad/cyclocopter_showcase.dwg` | Model (103 block references, 30 block definitions) + paper-space layout **SHOWCASE** (A2) |
| `cad/cyclocopter_showcase.stp` | STEP AP214 of the whole drone: 271 solids (4 × 51 module solids + 67 airframe solids), 7.7 MB |
| `cad/cyclocopter_showcase_mass.csv` | Part and mass table written from the CAD (`ccx:write-mass-csv`) |
| `docs/research/figures/showcase/iso_hero.png`, `front.png`, `side.png`, `top.png`, `mechanism.png`, `exploded.png` | Stills (viewport PNGOUT, Realistic visual style, parallel projection) |
| `docs/showcase/cyclocopter_flight.mp4`, `.gif`, `docs/showcase/frames/still_*.png`, `frames.csv` | Animation and per-frame log |
| `cyclorotor_v18.lsp`, `cad/cyclorotor_v18.*`, all v16/v17 files | **Unchanged.** The module geometry is reused by calling `(c18:build 0.0)` and copying its 51 solids into blocks; nothing is redrawn |

## 2. Part A: configuration and why
### 2.1 Layout decision: quad-cyclocopter, rotor axes along the lateral (Y) axis
Body frame: X forward, Y left (port), Z up, origin at rotor-axis height between the modules. Four v18 modules at x = ±190 mm (front / aft), rotor mid-span at y = ±320 mm (left / right), all rotor axes parallel to Y. Each module's thrust therefore vectors in the vertical–longitudinal plane: lift and forward thrust come from the eccentric angle, the body stays level. No other layout was built; the twin-rotor + tail-rotor alternative of the UMD 2011 vehicle [ABS PAPER_0413] needs an extra tail rotor for pitch and was not pursued (the brief prescribes the quad unless a strong reason appears; none did).

| Item | Value | Origin |
|---|---|---|
| Module placement (rotor mid-span) | FL (+190, +320, 0), FR (+190, −320, 0), AL (−190, +320, 0), AR (−190, −320, 0) mm | design |
| Module orientation | module x (eccentric-0 direction) → body −X, module y → +Z, module z (rotor axis, drive end) → +Y for FL; drive ends (motor, pulley) outboard, servo ends inboard on all four | design |
| Rotor sweep radius (blade TE at +45.7° pitch) | ≈ 152 mm | [CALC] `cad_v16_report.md` §2 |
| Front–aft rotor gap | 2 × (190 − 152) = **76 mm** | [CALC] |
| Rotor to fuselage pod (lateral) | blades span y = 195–445 mm, pod |y| ≤ 70 mm → **125 mm** | [CALC] |
| Rotor to ground when landed | 200 − 152 = **48 mm** | [CALC] |
| Rotor to central cross beam (x = 0, Ø14) | 38 − 7 = **31 mm**; to end legs (x = ±371, Ø10): **24 mm** | [CALC] |
| Overall size | ≈ 1020 mm wide (over the pulleys), 870 mm long (over the skids), 390 mm high plus a 92 mm GPS mast | [CALC] |

### 2.2 Counter-rotation and the mirrored modules
The four-bar is direction dependent, so a counter-rotating module cannot be the same geometry "run backwards". Implementation (`ccx:mod-R`):
- **FL** is the base module. **FR** is the same module yawed 180° (a proper rotation, det +1): identical parts, drive end still outboard, spin reversed.
- **AL** and **AR** are **mirror images** of FL and FR through the lateral (YZ) plane (det −1): mirrored side plates and servo mount, i.e. a second, mirror-image part set. The block references carry the reflection, so the mechanism in the drawing is the real mirrored mechanism, not a re-timed copy.
- Result: diagonal pairs spin alike — FL and AR about −Y, FR and AL about +Y. With diagonal pairing the net reaction torque (all reaction torques act about Y) cancels in hover **and** stays cancelled under differential left/right or front/aft speed commands (the two modules on either side, and on either end, spin oppositely), as in a quadcopter [CALC, pure kinematics; HYP that reaction torque is the dominant coupling].
- Mirror check (`ccx:mirror-check`, verification 1): the nose-out pitch of blade 1 versus body azimuth for AL equals that of FL at the mirrored azimuth to **0.000°** (same for AR vs FR). All four modules: +45.70° / −27.13°; maximum nose-out occurs 8° past the top in the direction of rotation (FL, AR at body azimuth +8°; FR, AL at −8°), i.e. where the eccentric points (up, for hover).

### 2.3 Control logic for the animation [HYP unless noted]
Standard cyclocopter concept, stated as hypotheses because the quad papers are metadata only (PAPER_0114, PAPER_0313); the twin-rotor abstract confirms roll and yaw by differential rpm and thrust vectoring on a two-rotor vehicle [ABS PAPER_0413]; the UMD quad of the 2010 thesis flew tethered at 809 g with four 4-bladed rotors at 1800 rpm and 1.91 N per rotor [FT PAPER_0101 Ch. 5].
| Command | What the four modules do | Tag |
|---|---|---|
| Climb / descend | all four change speed together | [HYP] |
| Forward flight | all four eccentrics rotate so the thrust tilts forward; **body level** | [HYP]; vectoring by servo-rotated eccentric flown on the TAMU MAV [FT PAPER_0405] |
| Yaw | left and right modules vector in opposite directions (differential tilt) | [HYP]; cf. [ABS 0413] |
| Roll | differential speed left vs right | [HYP]; cf. [ABS 0413] |
| Pitch | differential speed front vs aft | [HYP] |

**Thrust-direction mapping (one function, `ccx:ecc-for-thrust`, sign convention):** in the module frame the CFD puts the thrust at atan2(Fx, Fy) = 90.7° from +y for eccentric angle 0 (`tools/cfd/post_forces.py`), i.e. **0.7° clockwise of the eccentric direction: thrust angle (CCW from +x_mod) = eccentric angle − 0.7°** [CFD B0, e = 14, 1880 rpm]. The sentence "90° ahead of the eccentric" in `CFD_results_v16.md` §4 is that atan2 convention, not the physics: the thrust points *along* the eccentric offset (the blade at the eccentric side has the maximum nose-out pitch and its lift points outward there), which also agrees with the thesis description of vectoring by rotating the offset [FT PAPER_0101]. The offset is rpm dependent (≈ 30° tilt at the UMD operating point [FT 0101]; −0.7° here at 1880 rpm by 2D CFD), so it must be trimmed in flight. The mapping takes the desired body tilt β (from +Z toward +X), converts it to the module frame with the module's placement matrix (reflection included) and subtracts the offset; for hover every module's eccentric angle is 90.7° (eccentric pointing up).

### 2.4 Airframe (new parts; all CFRP unless stated)
- Two side **ladder frames**: an inboard and an outboard longitudinal square tube 16 × 16 × 1 (742 mm) each, bolted to the **two lower plate pads of both side plates of each module (R8)** through Ø7-holed Al washer plates (the standoff passes through the hole), joined by three round cross beams Ø14 × 1 (at x = 0, ±371). The inboard beam sits 1 mm inboard of the inboard (mechanism-end) plate, the outboard beam 1 mm outboard of the drive-end plate; both follow the v18 plate positions automatically.
- Two **fuselage cross tubes** Ø16 × 1 between the inboard beams carry the **pod** (260 × 140 × 90 mm, 1 mm CFRP shell): battery, flight controller, power distribution board, receiver; GPS/compass on an 80 mm mast. Four ESCs sit on the inboard beams next to their modules (short motor leads). Cable runs: ESC → inboard beam → parallel to the lower standoff (18 mm inboard of the pad) → outboard of the drive-end plate → motor; FC → servo.
- **Landing gear**: two skids Ø12 × 1 at y = ±300 mm on six legs Ø10 × 1 under the cross beams; ground plane 200 mm below the rotor axes (48 mm below the lowest blade point); rubber end plugs.
- Joints and fasteners are not modelled as solids; a 60 g adder [HYP] covers them, 40 g covers connectors and leads not modelled.

## 3. Materials (verification 3)
Autodesk Material Library materials cannot be attached from AutoLISP without the Materials Browser (no command-line form of MATERIALATTACH/MATBROWSEROPEN), so **named drawing materials** are created with `entmakex` (MATERIAL objects in the ACAD_MATERIAL dictionary: ambient, diffuse and specular colour overrides, gloss factor) and attached per solid; the Realistic visual style shows them. Method stated here as the brief asks. Every solid in every `CCX_*` block carries one (`ccx:materials-check` returns an empty list).
| Material (drawing name) | Used for | Appearance set |
|---|---|---|
| CCX_CFRP_twill | CFRP tubes, spars, rods, shaft, standoffs, beams, pod, skids, legs | near-black (38,38,42), gloss 0.55 |
| CCX_CFRP_sandwich | sandwich side plates and spiders | (46,46,52), gloss 0.35 |
| CCX_Blade_foam_carbon | blades (Rohacell core + CFRP skin) | (58,58,64), gloss 0.50 |
| CCX_Al6061_brushed / CCX_Al7075_brushed | cartridge, hubs, spigot, motor pulley, washer plates / cranks | light grey / blue-grey, gloss 0.45 |
| CCX_Steel | bearings, pins, servo shaft | (128,132,142), gloss 0.70 |
| CCX_PA-CF_matte | turntable gear, shaft pulley, pinion | dark matte, gloss 0.10 |
| CCX_Polymer_bushing | pivot bushings | ivory, gloss 0.20 |
| CCX_Motor_anodised, CCX_Servo, CCX_LiPo, CCX_PCB, CCX_Cable, CCX_Rubber | motor, servo, battery, electronics, cables, feet | red anodised / blue / black / green / black / black |
| CCX_Arrow, CCX_Concrete | thrust arrows (60 % transparent), ground apron | orange / grey (scene only) |
Limitation: no woven texture map (the library's twill bitmap is not reachable by script); the carbon parts render as dark glossy solids.

## 4. Mass, hover thrust and margin [CALC] (verifications 4 and 5)
Module mass is the v18 value (CAD volumes × densities + 37 g purchased per module, which already includes a 10 g ESC allowance). Airframe structure from CAD volumes × density (CFRP 1550, Al 2700, rubber 1100 kg/m³; cables 2400 kg/m³ ≈ 30 g/m 12 AWG silicone wire). Electronics and battery are catalogue-class envelopes, **UNVERIFIED**.
| Group | Items | Mass (g) |
|---|---|---|
| Modules | 4 × 460.9 (v18) | **1843.4** |
| Structure | pod 221.4; long beams 4 × 69.0 = 276.0; cross beams 6 × 21.8 = 131.0; skids 90.0; cables 88.2; washer plates 16 × 4.3 = 69.4; fuselage tubes 32.7; legs 23.7; feet 7.5 | **939.8** |
| Electronics | FC 32, GPS/compass 32, PDB 20, RX 10, ESCs 0 (in module mass) | **94.0** |
| Battery | 6S 4000 mAh LiPo class, 155 × 48 × 40 mm (assumption, UNVERIFIED) | **560.0** |
| Adders [HYP] | wiring/connectors not modelled 40, joints/fasteners 60 | **100.0** |
| **All-up weight** | sum (reconciles with `cad/cyclocopter_showcase_mass.csv`) | **3537.2 g = 34.69 N** |

| Quantity | Value | Basis |
|---|---|---|
| Hover thrust per module | 34.69 / 4 = **8.67 N** | [CALC] |
| Matching rotor speed | 2290 × √(8.67/12) = **≈ 1947 rpm** | T ∝ rpm², anchored to 12 N at ≈ 2290 rpm [CFD-scaled, e = 14] |
| Thrust margin against 4 × 12 N | 48.0 / 34.69 = **1.38** | [CALC] |
| Aero power at hover, 4 modules | 4 × 200 W × (1947/2290)³ ≈ **491 W**; ≈ 655 W electrical at an assumed 75 % motor+ESC+belt efficiency [HYP] | [CFD-scaled/CALC] |
| Hover endurance | 655 W / 22.2 V ≈ 29.5 A; 4.0 Ah × 0.8 / 29.5 A ≈ **6.5 min** | [CALC, HYP battery] |

**Plain statement: the as-modelled drone hovers with a thrust margin of 1.38, below the 1.5 target.** Parts were not shrunk to make the number work. To reach 1.5 the AUW would have to drop to ≤ 3263 g (−274 g); honest levers, not applied: a 6S 3000 mAh pack (≈ −140 g, ≈ 5 min hover), a true 2-ply pod shell (≈ −110 g), 2 mm washer plates (≈ −23 g). The module's 12 N rating itself is a CFD-scaled screening value (`CFD_results_v16.md`), and battery and motor remain open (risk R2), so all drone-level numbers are **UNVERIFIED** engineering estimates.

## 5. Part B: showcase CAD file
- **Blocks** (verification 7 confirms a fresh-session `CCX_BUILD`): one `(c18:build 0.0)` at the origin, then its 51 solids are copied into `CCX_MOD_FRAME` (16 static parts), `CCX_TURNTABLE` (gear turntable + eccentric pin), `CCX_CAGE` (spiders, hubs, shaft, pulley, 8 bushings), `CCX_BLADE_1..4` (blade + spar + crank + crank pin, canonicalised with the pivot at the origin and the chord along +X; four blocks because the crank pins differ in length), `CCX_ROD` (one rod, four instances per module at the four rod levels). Airframe blocks `CCX_BEAM_LONG`, `CCX_BEAM_CROSS`, `CCX_TUBE_FUSE`, `CCX_POD`, `CCX_BATTERY`, `CCX_FC`, `CCX_PDB`, `CCX_RX`, `CCX_ESC`, `CCX_GPS`, `CCX_SKID`, `CCX_LEG`, `CCX_FOOT`, `CCX_BRACKET`, `CCX_CABLES`, `CCX_GROUND`, `CCX_ARROW`. Layers `CCX_MOD_FL/FR/AL/AR`, `CCX_AIRFRAME`, `CCX_FUSELAGE`, `CCX_BATTERY`, `CCX_ELECTRONICS`, `CCX_GEAR`, `CCX_CABLES`, `CCX_ARROWS`, `CCX_GROUND`.
- **Pose** (`ccx:pose`): every frame only applies 4 × 4 matrices to the 103 references (body pose × module placement × part pose); blade and rod poses come from `c18:blade-state` (the validated four-bar solver) at the module's rotor angle and eccentric angle. The reference's last transform is inverted and re-applied, so no solid is ever rebuilt.
- **Named views** `CCX_ISO`, `CCX_FRONT`, `CCX_SIDE`, `CCX_TOP`, `CCX_MECH` (mechanism close-up of the FL module's crank/rod/turntable end); `CCX_EXPLODE` opens the FL module along its axis and radially (plates stay, cage +Y, turntable and rods −Y, blades radially) and lifts the pod, battery, electronics, beams and gear in assembly order; the other three modules move outboard.
- **Lighting / background**: Realistic visual style, photometric lighting units, default sun; the Sun & Sky background (`SKYSTATUS` 2) is accepted but not drawn in these viewport captures, so the frames have AutoCAD's plain dark background with a grey ground apron. Shadows off for render speed.
- **Layout SHOWCASE** (A2 594 × 420, `ccx:layout`): hero iso viewport, top / front / side viewports, the part-and-mass table generated from the CAD (22 rows), the key numbers (module 12 N / 460.9 g / T/W 2.65; drone AUW, hover thrust, rpm, margin; "battery and motor UNVERIFIED") and a title strip reading **"CycloProp - Team ..."** (placeholder left for the team name; `CCX_LAYOUT` asks for it).

## 6. Part C: animation
- **Method**: `ccx:render-frames` steps the storyboard at 24 fps, poses the drone, sets a perspective camera with `DVIEW` (points + distance; 50 mm lens; through `(command …)` with a `CMDACTIVE` clean-up) and captures the viewport with `PNGOUT` (no ribbon / UI in the image). `make_animation.py` prepends a 3 s title card, overlays the phase, the real rotor rpm of each module, the thrust tilt, the body state, the slow-down factor and the honesty line on every frame, encodes MP4 (OpenCV `mp4v`, 1280 × 720) and a 640 × 360 GIF at 12 fps (Pillow, 128-colour palette), and keeps six stills. `CCX_DEMO` plays the same storyboard live in the viewport (Esc stops it). **Do not click in AutoCAD while frames render**: a click is taken as DVIEW input and leaves the command open (this interrupted the first render on 2026-11-08).
- **Rotor speed on screen = real rpm / 60** (`CCX_SLOW`); the factor is on the title card and in every caption. Real rpm per module comes from the commanded thrust through T ∝ rpm² (1947 rpm at hover, 2133 rpm during the 1.2 × take-off command).
- **Storyboard** (seconds): 0–3 title card; 3–7 on the ground, spin-up, camera closes on the FL mechanism; 7–10 vertical take-off (thrust 1.2 × hover, body level); 10–16 forward flight (all eccentrics tilt the thrust 12° forward over 1.5 s, body stays level, speed 0.32 m/s on screen, semi-transparent thrust arrows from the mapping); 16–20 coordinated right turn (left modules +7°, right −7° differential tilt → yaw rate −35°/s, curved path); 20–22 roll demonstration (left modules +12 %, right −12 % thrust → 8° right roll and a 120 mm sideslip); 22–27 hover with a 360° camera orbit; 27–31.2 descent and touchdown; 31.2–33 spin-down. Body motion is prescribed from the control logic (no tilt in vectored forward flight, roll only in the differential-speed demo); it is **not** integrated from forces.
- **Video facts**: VIDEO_FACTS_TBD

## 7. Verification (all on the v18 rebuild of 2026-11-12)
| # | Check | Result |
|---|---|---|
| 1 | Module geometry unchanged; mirrored schedule | FL pitch range at e = 14 in the showcase drawing **+45.70 / −27.13°** (= v18); `ccx:mirror-check`: pitch_AL(az) − pitch_FL(−az) and AR vs FR: **max 0.000°**; FL & AR spin about −Y, FR & AL about +Y; max nose-out at body azimuth ±8° |
| 2 | Clearance sweep (`ccx:check 15.0 '(0 90 180 270)`): v18 solids rebuilt at every rotor step (15°) and eccentric angle (0/90/180/270°), copied to the four placements; pairs = each module's 36 moving parts × 67 airframe solids (beams, pod, battery, electronics, gear, cables, washer plates, ESCs) and × all 51 parts of the other three modules; plus a static pass of each module's 15 fixed parts × 67 airframe solids | **0 hits.** 874 752 rotor–airframe pairs, 1 997 568 rotor–other-rotor pairs, 4 556 fixed–airframe pairs (bounding-box pre-filter, `vla-CheckInterference` on overlaps), 278 s. During the first (v17) build the static pass caught two packaging errors (cables grazing the plate arms, washer plates on the standoffs); both were fixed before this run |
| 3 | Every solid has a material | `ccx:materials-check` → **empty** (all 30 `CCX_*` block definitions scanned) |
| 4 | Mass reconciliation | 4 × 460.9 + 939.8 + 94.0 + 560.0 + 100.0 = **3537.2 g** (`cad/cyclocopter_showcase_mass.csv`) |
| 5 | Hover margin | **8.67 N per module at ≈ 1947 rpm, margin 1.38 vs 4 × 12 N [CALC]; battery and motor UNVERIFIED** |
| 6 | Video plays | VIDEO_CHECK_TBD |
| 7 | Fresh-session build | FRESH_SESSION_TBD |

## 8. What looks good but is not physically backed (honest list)
- The flight path, climb rate, turn rate, roll angle and sideslip are prescribed; no aerodynamic, inertial or control-loop model produces them. The thrust arrows show direction (from the eccentric mapping) and a length proportional to the commanded thrust, not a measured force.
- The 12 N / 2290 rpm anchor is 2D URANS screening CFD with a 3D factor; drone thrust, rpm, power and endurance inherit that uncertainty and the motor/battery choice is open (R2).
- The thrust-direction offset (−0.7°) is one CFD point at 1880 rpm; the literature reports large rpm-dependent tilts, so the servo trim in a real vehicle would differ.
- Reaction-torque cancellation by diagonal pairing is kinematic bookkeeping; gyroscopic and aerodynamic cross-coupling are not assessed.
- The airframe has no structural analysis; sections were chosen by proportion to the module frame (R8 satisfied by clamping both plates). Joints, fasteners, connectors and leads are mass adders.
- Mirrored aft modules imply two part sets (plates, servo mount); the manufacturing consequence is noted, not optimised. An all-identical alternative (aft modules yawed instead of mirrored, drive ends inboard) was not modelled.
- The sky background did not render in the captured frames; the rendering is the Realistic viewport, not a ray-traced render.

## 9. AutoCAD lessons recorded (continue `cad_v17_report.md` §8)
- `vla-Boolean` inside a block definition leaves the tool solid behind and resets the result's material to ByLayer → delete the tool and re-apply the material (`ccx:sub`, `ccx:hollow`).
- `vla-CopyObjects` returns the copies in a different order than the input → set properties on the originals first.
- Block references can only be scaled uniformly through `TransformBy` ("Cannot scale nonuniformly"); the thrust arrow is a unit block scaled uniformly.
- `AcadViewport.Center` is a 2-D point; re-assigning `ActiveViewport` re-enables a perspective projection left by `DVIEW`, so `PERSPECTIVE` is forced to 0 before and after (setvar works; `DVIEW Off` and `-VIEW` presets did not stick here). The `DVIEW Zoom` lens option did not take a value from `(command …)`; the camera distance is derived from the actual `LENSLENGTH`.
- AutoLISP symbols are case-insensitive (`W` and `w` are one variable), and `t` is protected (binding it fails with "incorrect object to bind: T"); the first pod build and the first render failed on these.
- `STEPOUT` ignores block references: the STEP is written from exploded copies on a temporary layer (271 solids), then the copies are deleted.
- A function that has executed any `(command …)` returns nil on a later error instead of an error object; `ccx:build` therefore reports per-stage status and every check returns a tagged list.
- A mouse click in the AutoCAD window during a `(command "_.DVIEW" …)` sequence is consumed as command input and leaves DVIEW open, blocking COM for every later call; the machine must be left alone while frames render.
