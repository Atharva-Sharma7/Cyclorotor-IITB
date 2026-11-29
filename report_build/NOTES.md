# Working notes: fresh Stage 2 report (started 25 Nov 2026)

These are the facts gathered while designing, kept so they survive a context reset. The design is in `DESIGN.md`.

## User decisions (25 Nov, this session)
- Fresh report from the official template, not built on the v21.2 copy.
- Key figures inline; full sets in a new appendix ("Flow-field and design-study atlas").
- Design approval still pending.
- Open questions in DESIGN.md section 12: the level check (N9) and the mass basis given equal pins.

## Reference thesis
- File: `C:\Users\ATHARV KSHATRIYA\Downloads\DesignandDevelomentofaCyclorotor.pdf`, 101 pages.
- Kareer, IIT Bombay DDP June 2024, guided by D. Shukla and B. Puranik.
- Text: `scratchpad\ref\ref.txt`. Page PNGs: `scratchpad\ref\pages\p###.png`. Contact sheets: `scratchpad\ref\sheets\`.
  The scratchpad is session temp and may be cleared.
- Figure types:
  - concept schematics (1.1-1.5, 2.1-2.8);
  - CFD settings, mesh and BCs (2.9);
  - CFD airflow and force vs pitch (2.10);
  - thrust vs rpm and vs pitch amplitude (2.11, 2.15);
  - pitch vs e, vs pivot length, vs azimuth, ideal vs actual (3.1-3.4);
  - CAD views (3.5) and blade (3.6, 3.7);
  - VPM (4.1);
  - 2D geometries (4.2) and mesh (4.3);
  - UDF code (4.4);
  - velocity contour sequences (4.5-4.39) and pressure contours (4.15-4.18);
  - lift vs time per wing (4.9, 4.40-4.43);
  - single-airfoil validation (4.44-4.46);
  - prototype CAD, photos and dimension drawings (5.x);
  - gears (5.11, 5.12);
  - Arduino wiring (5.13), rpm vs throttle (5.14), load cell bridge and calibration (5.15-5.17);
  - thrust vs rpm per offset angle with error bars and trend line (6.1-6.16);
  - thrust vs offset angle at several rpm with the max-thrust line (6.17, 6.18);
  - offset-length comparison (6.19-6.22);
  - non-dimensional thrust Z = T / (0.5 ρ (ΩR)² · 2R·H) validation (6.23).

## Data and tools found
- **CFD fields in WSL** (read-only): `/home/atharv_kshatriya/OpenFOAM/atharv_kshatriya-14/run/`.
  Cases: cyclo2d_prod (re-run), og_medium, og_1880, og_dtcheck, og_outer6. Each is decomposed into 6 processors with binary fields.
  - cyclo2d_prod saved times: 0, 0.006567425569, 0.01313485114, 0.01970227671, 0.02626970228 (first turn, quarter steps);
    then 0.2692644483 to 0.3152364273 in quarter turns (8 snapshots, turns 10.25-12).
    Period 0.02626970228 s, 2284 rpm, ω 239.18 rad/s, R 0.110.
  - og_medium: 1/16-turn snapshots over the last half turn (0.1987-0.2102) and earlier.
    og_1880: 1/16-turn snapshots. dtcheck and outer6: quarter turns 0.3152-0.3678.
  - Fields: U, p, k, omega, nut, phi, plus polyMesh/points per time (moving mesh).
  - Motion: dynamicMeshDict uses multiSolidBody. The rotor zone is a tabulated sixDoFMotion rotation.
    blade1-4 use multiMotion {spin (rotor table), pitch (table about the pivot at R 0.11)}. NCC interfaces.
  - BCs:
    - outer: pressureInletOutletVelocity + totalPressure p0 0;
    - walls: movingWallVelocity / zeroGradient p;
    - frontAndBack: empty.
  - Solver: kOmegaSST, incompressibleFluid, maxCo 12, writeInterval a quarter turn, purgeWrite 8.
- **WSL tools:** ParaView 6.0.1 (pvpython, pvbatch), VTK 9.5.2, python3 with numpy, matplotlib and PIL.
  Run WSL scripts as `MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu -- bash "/mnt/c/Users/ATHARV KSHATRIYA/.../script.sh"`
  (Git Bash otherwise mangles `/mnt` paths and `$vars`).
- **Existing render chain** (repo, adapt paths, do not edit):
  `cfd/results/cyclo2d_og_prod/render/extract_vtk.sh` (reconstructPar + foamToVTK into a scratch copy),
  then `slice_npz.py` (pvpython, giving x, y, ux, uy, p, wz, tri), then `render_fields.py` (matplotlib tripcolor).
- **Frame.** The module frame has the rotor turning clockwise, with the thrust along +x (eps = 0).
  The CFD direction atan2(Fx, Fy) = 80.9° means φ = 9.1° CCW from +x.
  For thesis-style "thrust up" pictures, rotate (x, y) to (−y, x); the rotation sense is preserved.
- **Corrected forces:** `python tools/cfd/post_forces.py cfd/results/<case>` from the repo root, read-only.
  It reproduces the audit values:

  | Case | Thrust (2D) | Power (orbital + pitching) | Direction |
  |---|---|---|---|
  | og_prod, 2284 rpm | 13.01 N | 210.0 W (178.8 + 31.2) | 80.9° |
  | og_1880 | 8.66 N | 115.1 W (98.6 + 16.5) | 85.1° |
  | B0 (nobl, wall functions, e14, 1880) | 8.40 N | 112.8 W (101.9 + 10.9) | 89.5° |
  | E15 | 9.59 N | 151.6 W | 89.0° |
  | E16 | 9.49 N | 169.6 W | 94.5° |

  FM (2D) is 0.615 for prod. `--csv` writes the history.
- **History CSVs** (with P_W): cfd/results/cyclo2d_og_medium/history_medium.csv, _dtcheck, _outer6, _prod_rerun, _1880; og_prod/history_coarse.csv.
- **Kinematics:** `tools/cyclo/vectoring.py` V18 GEOM (R 0.110, a 0.025, L 0.11508, e 0.014, c 0.070, b 0.250, pivot 25 %).
  pitch(az) is CAD nose-out and gives +45.70 / −27.13°.
  vectoring.CFD_2D stores the OLD powers (101.9 / 140.3 / 159.1). Do not use them.
- **LOM-1:** `tools/cyclo/aero.py` (hover, Polar, Rotor, fourbar).
  Calibrations are in vectoring.CALIBRATIONS (optimistic cd0 0.05, conservative cd0 0.12).
- **Edge PDF printing works:**
  `msedge --headless=new --disable-gpu --no-first-run --no-pdf-header-footer --user-data-dir=<own dir> --print-to-pdf=<pdf> file:///...html`,
  started through PowerShell Start-Process. It needs its own user-data-dir.
- **PDF pages to PNG:** `scratchpad\render_pdf.ps1` (Windows.Data.Pdf). No poppler on this machine.
- **No python-docx.** Write OOXML directly. The template is `Cyclorotor-IITB-main/Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx`.
- **Team:** VAYU CRAFT, Team ID TM-68617291604, design CycloDrone-M2. The date and signature are left for the team leader.

## Numbers (truth sources)
- **v21.2 copy basis** (`report_v21_2/values_out_486.txt`, U_T 4.86 %):
  - thrust at 2485 rpm, trim edge: 14.58 / 13.14 / 16.11 N; T/W 2.800 / 2.523;
  - 5.0 g spare, max 536.1 g; 10 N needs 1977-2190 rpm;
  - shaft at 2495 rpm 265-586 W (central 411); electrical 541 W;
  - motor 30.3 A (73 %) central, 42.8 A (103 %) high; ESC 55 / 78 %; belt SF 1.66 / 1.16;
  - 30 °C gives 2.448, so 2.5 holds only up to 23.8 °C; V3115 2.626 / 2.366; 2400 rpm cap 2.353.
- **Drive:** kept and disclosed (BT-11 is the gate).
- **Actuator:** option A (#5200 380:1, equal pins).
  Margin on max-efficiency torque 1.07× uniform / 0.90× skin+foam / 0.67× with friction; gearbox limit 2.68 / 2.26 / 1.68×; stall ≥ 3.35×; slew 91 / 88 / 79 °/s.
- **Rods 2.0 mm and iglidur X:** proposed, not adopted.
  With rods + equal pins (balance masses removed): 534.0 g, low edge 2.510, 2.1 g spare (CHANGES §9).
- **Audit corrected values** (`audit_2026-11-22/CycloProp_Stage2_Audit.md` §2): FM 0.615 (2D) / 0.42 (3D).
  Structural items "re-run / not established": crank, crank pin, foam, limit speed, insert, spar static, vibration.
  Rods about 1.3-2.5. Bushing p·v fails (0.96-1.14 vs 0.68). Spar fatigue 2.52 passes. Bearings pass.
- **CFD uncertainty** (CFD_results_v18 §4): U_T 4.86 % = RSS of grid+time-step 4.40, time step 1.66, outer 1.14 and statistics 0.47.
  U_P 24.23 %. Grid-only inferred 12-13.5 % (inference).
- **3D factors:** k_T 0.90 / 0.95 / 1.00 and k_P 1.55 / 1.35 / 1.15; tare 10 %.
- **Level check:** C_T (A = 2Rb) = 0.27 at 3D central. Benedict quad C_T ≈ 0.32, twin ≈ 0.21 (existing f6).
  The thesis's Z = 2·C_T.

## Stale existing figures (must be redrawn, not reused)
- `workflow/w1_methodology_flow.png`
- `workflow/power_signal_flow.png`
- `workflow/w5_control_logic.png`
- `v21_1_architecture_callouts.png` (title says 505.1 g)
- cfd_v18 f3 / f5 / f6 (old power)
- evolution e2 / e3, summary s6, bom figures (old mass)
