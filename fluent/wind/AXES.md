# Fluent wind study: axes, wind vectors, how to run (CycloDrone-M2, CAD v21.3)

Akshat, 28 Nov 2026. Same mesh cells, UDF (`cyclo_motion.c`, unchanged pitch law), k-ω SST, 1°/step × 8 iterations,
2495 rpm, e 14 mm and 12 revolutions as the hover runs. **Only the outer boundary changes.**

## 1. Thrust axis t

Fluent coordinates: x, y in the rotor plane, rotor turns clockwise about +z.

From the hover run `A_e14` (1°/step × 8 it, revolutions 11–12, `results/A_e14_summary.json`): mean force
(Fx, Fy) = (15.080, 3.059) N (2D × 0.25 m span).

| Vector | Components (x, y) | Angle from +x (counter-clockwise) |
|---|---|---|
| **t** (thrust axis) | **(0.9800, 0.1988)** | **11.47°** |
| **n** = t turned +90° | (−0.1988, 0.9800) | 101.47° |

**Note on "≈ 80°".** The report and `post_cyclo.py` quote the force direction as atan2(Fx, Fy), measured **from +y**
(78.5° here). That is the same direction as 11.47° from +x. Use t above, not the 78.5° number, for wind vectors.

## 2. Wind vectors (air velocity), defined from t

| ID | Case | Speed | Air velocity | Angle from +x | Along t / along n (m/s) | Run on |
|---|---|---|---|---|---|---|
| 0 | Hover baseline | 0 | — | — | — | Akshat |
| 1 | Headwind H2 | 2 m/s | −V t | 191.47° | −2.00 / 0 | Pritesh |
| 2 | Headwind H4 | 4 m/s | −V t | 191.47° | −4.00 / 0 | Pritesh |
| 3 | Tailwind T2 | 2 m/s | +V t | 11.47° | +2.00 / 0 | Akshat |
| 4 | Tailwind T4 | 4 m/s | +V t | 11.47° | +4.00 / 0 | Akshat |
| 5 | Crosswind C+4 | 4 m/s | +V n | 101.47° | 0 / +4.00 | Jeet |
| 6 | Crosswind C−4 | 4 m/s | −V n | 281.47° | 0 / −4.00 | Jeet |
| 7 | Oblique O+45 | 4 m/s | V(−cos45 t + sin45 n) | 146.47° | −2.83 / +2.83 | Pritesh |
| 8 | Oblique O−45 | 4 m/s | V(−cos45 t − sin45 n) | 236.47° | −2.83 / −2.83 | Jeet |

Each case folder holds `case.json` with these numbers.

## 3. Outer boundary

- Hover: the far circle (r 2.2 m = 20 R) is one pressure outlet, 0 Pa, backflow Tu 1 %, μt/μ 10.
- Wind: the same circle is cut into two halves at ±90° from the wind direction (`mesh/make_mesh_fluent.py --wind_angle`).
  - Upwind half: **velocity inlet**, magnitude V, direction = wind vector, Tu 1 %, μt/μ 10.
  - Downwind half: **pressure outlet**, 0 Pa, Tu 1 %, μt/μ 10.
  - The flow starts with the wind already blowing (initial velocity = wind vector).
- Only the 4 points on the far circle move between hover and wind meshes. The rotor and blade cells are checked identical
  to the hover mesh every time a case is built (70 810 rotor cells, 39 205 / 39 171 / 38 977 / 39 287 blade cells).
- Inlet checked on a test mesh (27 Nov, `journal/04_check_wind_inlet.jou`, `05_try_C.jou`): mass flow 15.84 kg/s per m
  for 3 m/s, as expected for a uniform stream.

## 4. Running a case (any Windows PC with Ansys Fluent 2026 R1 Student)

1. Copy the folder `fluent/wind/<ID>/` to the laptop (any path without special characters).
2. Double-click `RUN.cmd`. It unpacks the mesh from the `.msh.gz` if needed, compiles the UDF with Fluent's built-in
   compiler, and runs 5 parts of 900 steps (1 spin-up + 12 revolutions; about 50 min per part on 4 cores).
3. It resumes where it stopped if you double-click it again. `STOP_AFTER_THIS_PART.cmd` stops it safely.
4. When `STATUS.txt` ends with `RUN COMPLETE`, run `python fluent/wind/post_wind.py fluent/wind/<ID>` (needs numpy and
   matplotlib). It writes `forces.csv`, `summary.md`, `summary.json`, `thrust_per_rev.png`, `residuals.png`.
5. The last part also saves 4 flow snapshots (`snap1-4.dat.h5`, at 90/180/270/360° of the last revolution) for the
   contour pictures (`contours/`). Keep `.cas.h5` / `.dat.h5` out of git: zip them to Google Drive and put the link in
   `summary.md`.

The folders were built by `fluent/wind/make_wind_case.py` (all cases: `python make_wind_case.py all`). Why not one journal
for all cases: each wind direction needs its inlet half-circle cut at its own angle, so each case has its own mesh;
`part01.jou` in each folder is that case's journal.

Case 0 (hover at 2495 rpm, 1°/step) continues the converged hover run `A_e14` for 3 revolutions at 2495 rpm
(`journal/make_a2_runs.py --src A_e14 --deg 1 --iters 8`), with `udf/cyclo_motion_switch.c` keeping the rotor angle
continuous at the speed change (checked: rotor +0.5° per step exactly, pitch error 0.000000°, `parts/A2_smoke`).

## 5. Vectoring check (cases 9–10)

The UDF fixes the eccentric (turntable) at angle 0: **turning it is not supported as written, and the pitch law is not
changed.** Turning the turntable by ε rotates the whole pitch pattern, and with it the rotor's flow, by ε about the
rotor axis (the linkage identity, verified to 10⁻¹²). So in still air a vectored rotor is the same flow turned by ε, and
in wind, a vectored rotor in wind direction ψ is the same flow as the unvectored rotor in wind direction ψ − ε.
Cases 9–10 can therefore be run as wind cases with the wind angle shifted by −ε (`make_wind_case.py`, add a line to
CASES), with the forces rotated back by +ε.

## 6. Earlier wind run W3 (27 Nov)

`parts/W3`: 3 m/s along +x at 2480 rpm, which is 11.5° from +t, so close to a 3 m/s tailwind. Against hover A_e14:
axial force −0.3 %, aero power −8.2 %, lateral force −2.7 N (resultant turned −10° from t); the power was still rising
at the end (last-revolution change +2.5 %).
