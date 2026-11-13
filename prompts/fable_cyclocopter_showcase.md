# Task: build a showcase "cyclocopter" drone from our cyclorotor module, with materials and a flight animation

You are working in the Techfest project folder (`C:\Users\athar\OneDrive\Desktop\Techfest`) on our entry for the IIT Bombay PUSHPAK "CycloProp" Grand Challenge (Stage 2 due **2 December 2026**, finale 16–18 Dec). The competition judges a single cyclorotor **module**. This task builds a **presentation piece** on top of it: a complete drone that uses four of our modules, in its own CAD file, with realistic materials, presentation views and an animation of it spinning up, taking off, flying, turning and landing. It goes in the final presentation and viva (CAD/integration and presentation make up 15 % of the score), so it must look polished **and** stay physically honest.

CAD runs in **AutoCAD Mechanical 2027**, driven through the project's AutoCAD MCP server (`mcp__autocad__*`: `autocad_status`, `autocad_new_drawing`, `autocad_load_lisp`, `autocad_eval_lisp`, `autocad_command`, `autocad_screenshot`, `autocad_save`, `autocad_list_entities`, `autocad_layers`).

## Prerequisite: stop if it is missing
This builds on the **corrected v17 module** (`cyclorotor_v17.lsp`, `cad/cyclorotor_v17.*`, `docs/research/cad_v17_report.md`), produced by the task in `prompts/fable_cad_v17_correction.md`. Check that it exists and that its report shows all six verification checks passing. **If v17 is missing or failed, stop and tell me. Do not fall back to v16**: v16 has a bug that stops it loading in a fresh session, and an overstressed eccentric pin.

## Read first
1. `docs/research/README.md` (conventions: origin tags [CALC]/[CFD]/[FT]/[HYP]; dated notes, never overwrite).
2. `docs/research/cad_v17_report.md` and `cyclorotor_v17.lsp` (the module, its parts, materials and data functions).
3. `docs/research/challenge_requirements.md`, and `design_recommendation.md` §2 and §6. Note especially **R8: the module must be mounted at both side plates**, and the vectoring concept (servo-rotated eccentric).
4. `docs/research/CFD_results_v16.md` §4–4a: thrust direction is ≈ 89–95° ahead of the eccentric offset direction; 12 N needs ≈ 2290 rpm (e = 14).
5. Literature on flown multi-rotor cyclocopters in `docs/research/paper_catalog.csv` and `papers/`: PAPER_0114 (UMD quad cyclocopter), PAPER_0413 (twin-rotor), PAPER_0313 (quadrotor cyclogyro). Several are metadata or abstract only. **Do not invent details from papers you have not read**; tag anything inferred as [HYP].

## Ground rules
- **Never modify** `cyclorotor_v16.lsp`, `cyclorotor_v17.lsp`, or any v16/v17 file in `cad/`. Everything new goes into new files (below). The module geometry must stay **exactly** the verified v17 geometry. Reuse it by loading `cyclorotor_v17.lsp` and calling its build functions, not by redrawing it.
- Build in a new drawing (`autocad_new_drawing`), and save as the new file only.
- AutoCAD lessons (see `cad_v16_report.md` §8): interactive commands (PNGOUT, JPGOUT, RENDER, -VIEW, STEPOUT, SAVEAS, MATERIALATTACH…) only through `(command ...)` inside AutoLISP, then confirm `CMDACTIVE` = 0, because an open prompt blocks COM for every later call. Force `UCS World`. If AutoCAD is not running or a call hangs, stop and tell me.
- Keep it honest. This is a **kinematic visualisation and packaging study, not a flight simulation**, and every caption, the report and the video title card must say so. Real rotor speed (≈ 2000+ rpm) cannot be shown, so slow the rotors for visibility and state the slow-down factor on screen. Blade pitch in every frame must still come from the **validated four-bar solver** at the correct azimuth and eccentric angle, never a made-up wobble.

## Part A: drone configuration (decide, justify, document)
- Use a **quad-cyclocopter**: four v17 modules, two forward and two aft, rotor axes **horizontal and parallel to the drone's lateral (Y) axis**. Each module's thrust then vectors in the vertical–longitudinal plane, which gives lift and forward thrust without tilting the body. If you find a strong reason for another layout (e.g. twin rotor + tail), present the comparison and ask me before building it.
- Control logic, for the animation and the report, stated as the standard cyclocopter concept and tagged [HYP] unless the papers you read confirm it:
  - **Climb/descend:** all four modules change speed together.
  - **Forward flight:** all four eccentrics rotate so the thrust tilts forward. The body stays level.
  - **Yaw:** left and right modules vector in opposite directions (differential vectoring).
  - **Roll:** differential speed left vs right. **Pitch:** differential speed front vs back.
  - Map thrust direction to eccentric angle using the CFD offset (≈ 90° ahead of the eccentric, rotation-direction dependent). Put this mapping in one function and state the sign convention.
- Modules spin in **counter-rotating pairs** to cancel reaction torque. The four-bar is direction-dependent, so check what mirroring does to the pitch schedule and implement it correctly (mirror the module, not just negate the angle), then verify the pitch range of a mirrored module.
- **Airframe** (new parts; carbon-fibre style, light): a central fuselage/pod with a battery bay, flight controller, 4 ESCs, receiver/GPS mast, power distribution, wiring runs, landing gear (skids or legs) with ground clearance below the lowest rotor part, and two booms or a box frame that clamp **each module at both side plates** (R8). Keep 20 mm or more clearance between neighbouring rotor sweep envelopes, and between any rotor and the fuselage or gear. Use the module bounding box and blade sweep radius from v17 to place them.
- **Mass and thrust at drone level [CALC]:** module mass from v17 × 4, plus airframe parts from the CAD volumes × density, plus purchased items. For the battery, choose a realistic LiPo class and state the assumption; the battery and motor selection are still open in the module design (risk R2), so mark them UNVERIFIED. Report the all-up weight, hover thrust per module (AUW·g/4), the matching module rpm (T ∝ rpm², anchored to 12 N at ≈ 2290 rpm), and the thrust margin against 4 × 12 N. If the drone cannot hover with margin (thrust-to-weight ≥ 1.5 is a sensible target), **say so plainly**; don't shrink parts to make the numbers work.

## Part B: showcase CAD file
- Generator: `cyclocopter_showcase.lsp` (prefix `ccx:` / `CCX_`, commands `CCX_BUILD`, `CCX_DEMO`, `CCX_EXPLODE`, `CCX_POSE`). Output: `cad/cyclocopter_showcase.dwg`, plus `cad/cyclocopter_showcase.stp`.
- **Use blocks for speed and clean structure.** Build one v17 module at the origin, then turn it into block definitions that separate what moves differently: module frame (static to the drone), rotor cage (spiders, shaft, pulley: rotates), one blade+spar (pitches about its pivot and orbits), crank, rod, and the eccentric turntable (rotates with vectoring). Insert instances, so each animation frame only transforms block references and never rebuilds solids. Name blocks and layers clearly (e.g. `CCX_ROTOR_FL`, `CCX_FUSELAGE`, `CCX_BATTERY`).
- **Materials (real appearance, not just colour):** map every part to a named material that matches the engineering material in v17: CFRP (woven twill look), CFRP–foam sandwich, Rohacell-foam-core blade with carbon skin, Al 6061 and 7075 (brushed), steel (bearings and pins), PA-CF (dark matte printed), polymer bushings, motor (anodised), servo, LiPo battery, PCB/electronics, cables. Prefer Autodesk Material Library materials attached through AutoLISP. If library attachment cannot be scripted reliably, create named drawing materials and set realistic true colours plus the Realistic visual style, and say which method you used. Every solid must carry a material; write a check that lists any solid without one.
- **Presentation setup:** named views (iso, front, side, top, mechanism close-up, exploded iso), sun and sky or studio lighting, the Realistic visual style, and a clean background. Add a **paper-space layout** "SHOWCASE" with the hero image, three orthographic views, a part and mass table (from the CAD), the key numbers (module thrust/mass, drone AUW and margin) and a title block reading "CycloProp – Team …". Leave the team name as a placeholder for me to fill.
- `CCX_EXPLODE`: an exploded view of one module plus the airframe, with the parts in assembly order.

## Part C: animation
1. **Live demo in AutoCAD**, `CCX_DEMO`, for the viva: a scripted sequence played in the viewport (Esc stops it).
2. **Rendered video**: capture each frame to PNG (non-interactive, with no ribbon or UI in the image; use PNGOUT/JPGOUT or RENDER to file through `(command ...)` with an explicit view, or crop the viewport). Assemble the frames into **MP4 with OpenCV `cv2.VideoWriter`** (installed) and a smaller **GIF with Pillow** (installed). Do not download ffmpeg or other binaries without asking me.

Storyboard (about 25–35 s at 24 fps; adjust if render time is too long, and tell me):
- **0–3 s:** title card ("kinematic visualisation, rotor speed slowed ×N").
- **3–7 s:** on the ground; the rotors spin up; the camera orbits closer to one module to show the blades pitching and the rods and eccentric working.
- **7–10 s:** vertical take-off, body level.
- **10–16 s:** forward flight: the eccentrics rotate, the thrust tilts forward, the body stays level. Show an optional semi-transparent thrust arrow per module whose direction comes from the eccentric angle mapping.
- **16–22 s:** coordinated turn: a yaw rotation through differential vectoring along a curved path, then a short sideways or roll demonstration through differential speed.
- **22–27 s:** hover with a slow 360° camera orbit.
- **27–32 s:** descent and landing; the rotors spin down.

The camera should follow the drone smoothly (ease in/out, no jumps). Rotor speed on screen is constant within each phase, changes smoothly, and its slow-down factor is shown. Body motions must be the ones the control logic produces: no body tilt for forward flight with vectoring.

Outputs: `docs/showcase/cyclocopter_flight.mp4`, `docs/showcase/cyclocopter_flight.gif`, `docs/showcase/frames/` (you may delete the PNGs after encoding if they are large; keep 6 representative stills), and the frame-generation script `tools/showcase/make_animation.py` plus any LISP it uses, so that I can re-render.

## Verification (must pass, and report each)
1. The module geometry is unchanged: in the showcase drawing, one module's pitch range at e = 14 equals v17's (+45.70/−27.13°), and the mirrored modules show the correct mirrored schedule.
2. Clearance: no interference between any two rotors' moving parts, rotor vs airframe, or rotor vs landing gear, checked at rotor angle steps of 15° and eccentric angles 0/90/180/270°. Use the v17 collision method; list the pairs checked.
3. Every solid has a material (the check script's output is empty).
4. Mass table: the drone total reconciles with the v17 module masses × 4 plus the airframe (show the sum).
5. Hover margin computed and stated [CALC]; battery and motor marked UNVERIFIED.
6. The video plays: report resolution, fps, duration and file size; check 6 stills visually and include them in the report.
7. A fresh-session test: open a new drawing, load the LISP and run `CCX_BUILD` from scratch with no leftover state, and it builds.

## Deliverables
- `cyclocopter_showcase.lsp`, `cad/cyclocopter_showcase.dwg` (with the SHOWCASE layout), and `cad/cyclocopter_showcase.stp`.
- Stills in `docs/research/figures/showcase/`: iso hero, front, side, top, mechanism close-up, exploded.
- `docs/showcase/cyclocopter_flight.mp4` and `.gif`, plus `tools/showcase/`.
- `docs/research/cyclocopter_showcase_report.md`: the layout decision and why; control logic with its [HYP] tags; materials table; mass, hover-thrust and margin table; clearance results; animation method and slow-down factor; and the plain statement that this is a visualisation, not a flight simulation, while the competition deliverable remains the single module.
- Dated notes in `research_progress_log.md` and a README index row.

## When you finish, reply with
The layout chosen and why; the AUW, per-module hover thrust, rpm and margin; the verification results 1–7; the paths of the video and stills; and anything that looks good but is not physically backed, or that you could not do. If something failed or you simplified the storyboard, say so plainly.
