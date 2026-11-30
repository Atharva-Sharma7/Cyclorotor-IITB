<div align="center">

# CycloDrone-M2: a build-ready cyclorotor propulsion module

**Team VAYU CRAFT (TM-68617291604) · IIT Bombay PUSHPAK Grand Challenge 2026 · CycloProp Advanced UAV Propulsion Challenge, Stage 2**

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE) [![Design: CC BY 4.0](https://img.shields.io/badge/design-CC%20BY%204.0-lightgrey.svg)](LICENSE-DESIGN.md)

<img src="docs/media/cyclorotor_3d.gif" alt="CycloDrone-M2 cyclorotor in 3D: four blades rotating about the shaft, each pitching through the four-bar linkage" width="612">

*The four blades sweep round the shaft and each pitches once per revolution (+45.7° / −27.1°), driven by cranks and rods from a common eccentric. Blade motion comes from the same four-bar kinematics as the CAD model ([`tools/render/make_rotor_3d_gif.py`](tools/render/make_rotor_3d_gif.py)). How the eccentric vectors the thrust through 360°: [top-view animation](docs/project/01_overview.md).*

</div>

---

## At a glance

| Requirement | Challenge target | CycloDrone-M2 (Stage 2) | Margin |
|---|---|---|---|
| Thrust | ≥ 10 N | **14.84 N** (band 13.83-15.88 N) at 2485 rpm | **+48.4 %** |
| Thrust-to-weight | > 2.5 | **2.797** (low edge 2.607) | **+11.9 %** |
| Rotor type | cyclorotor with blade-pitch variation | 4-blade cyclorotor, four-bar pitch linkage | — |
| Thrust vectoring | required | **360°** eccentric turntable, closed-loop gearmotor | — |
| Design outcome | build-ready, CAE-supported | 112-part CAD, 9 drawing sheets, BOM, assembly plan, CFD + FE | — |

| Design point | Value |
|---|---|
| Rotor | 4 blades, NACA 0015, chord 70 mm, span 250 mm, pivot radius 110 mm |
| Speed | 2495 ± 10 rpm, governed (watchdog 2515 rpm) |
| Pitch schedule | +45.70° / −27.13° at a 14 mm eccentric (crank 25 mm, rod 115.08 mm) |
| Mass | 530.8 g CAD, **540.9 g expected build**; T/W stays above 2.5 up to 564 g |
| Shaft power | about 421 W central at 2495 rpm |
| Drive | T-Motor V2812 KV925 → Gates 2MGT 12 mm belt, 16T/88T (5.5 : 1), iFlight BLITZ E55 ESC |
| Vectoring | Pololu #5200 380:1 gearmotor + encoder, m 0.8 68T/15T turntable gear (4.53 : 1) |
| Structure | CFRP shaft 20 × 17.5 on an SKF 61804 pair; sandwich spiders and side plates; strut-stiffened frame |

Every number above is traceable to a file: see [Evidence and traceability](#evidence-and-traceability).

## How the design was proven

| Discipline | Method | Headline result | Details |
|---|---|---|---|
| CAD | Parametric AutoLISP model in AutoCAD Mechanical 2027, rebuilt from source; full-revolution collision sweep at 8 turntable angles | **112 solids, 0 overlaps, 0 collisions** | [docs/project/02_cad.md](docs/project/02_cad.md) |
| Aerodynamics | 2D URANS CFD in **two independent codes**: OpenFOAM 14 and Ansys Fluent 2026 R1 | Hover thrust agrees within **0.4 %**; numerical uncertainty **1.58 %** (thrust) | [docs/project/03_cfd.md](docs/project/03_cfd.md) |
| Wind study | 8 Fluent wind cases (2 and 4 m/s; head, tail, cross, oblique), 2 OpenFOAM cases and a matched two-code check | Thrust in wind mapped round the full circle; descent regime confirmed by both codes | [docs/project/04_wind_study.md](docs/project/04_wind_study.md) |
| Structures | Gmsh + CalculiX FE of the crank, cross-pin joint, eccentric insert and frame joints; hand checks against material and maker ratings | Cross-pin joint fatigue **3.29**, static **2.54**; insert **2.07**; blade spar **2.28** (target 2.0) | [docs/project/05_structures.md](docs/project/05_structures.md) |
| Drive and control | Drive checked against maker ratings at every CFD operating point; vectoring and speed-governor time simulations | Hover at 75 % of the motor's peak current; 90° vectoring step to 90 % in 0.87 s | [docs/project/06_drive_and_control.md](docs/project/06_drive_and_control.md) |
| Manufacturing | DFMA review, fits, jigs, assembly sequence, balancing to ISO 21940-11 G6.3, costed BOM | Rs 64,285 in components for the first module; 5-week build plan | [docs/project/07_manufacturing.md](docs/project/07_manufacturing.md) |

## Repository map

```
cad/
  v21_3/                 FINAL module CAD: cyclorotor_v21_3.lsp (source), .dwg/.stp/.SAT, mass CSV,
                         design_point_v21_3.json, CHANGES.md (every design change with its checks), checks/
  drawings/CycloDrone-M2_RevV21.3/   the 9 drawing sheets (8 drawings and a parts list; PDF/PNG) and the drawings DWG
  v21_1/, v21_2/         earlier module releases (sources and exports)
  showcase/              quad-cyclocopter showcase model (4 modules)
cfd/
  results/               OpenFOAM force histories and per-revolution tables (production, grid and time-step studies)
  farm/                  run packages and results of the OpenFOAM hover reference and wind cases
  og_*/                  OpenFOAM case set-ups
fluent/
  wind/1 … 8, 4m/        Fluent wind cases: set-up, per-step forces, summaries, thrust per revolution, contours
  results/, runs/, parts/   Fluent hover and design-study results
tools/
  cfd/                   OpenFOAM case generator (O-grid mesher, case prep) and post-processing
  fea/                   Gmsh + CalculiX models; rerun_2026_11_26/ holds the v21.3 FE (RESULTS_v21_3.md)
  cyclo/                 verified Python: four-bar kinematics, low-order aero, mass and sizing (pytest)
  flight/                6-DOF flight simulation of the quad-cyclocopter
  render/                render package and the homepage animation script
docs/
  project/               the engineering explanation of this repository (start here)
  report/                Stage 2 report sources, evidence links, drive and 3D-CFD notes
  research/              research notes, BOM, manufacturing and assembly plan, CFD and FE records
  competition/           the official Stage 2 template and the Stage 1 submission
  media/                 homepage animation
autocad_mcp/, openfoam_mcp/   automation servers that drive AutoCAD (COM) and OpenFOAM (WSL) from scripts
archive/                 earlier CAD generations (v13-v21) and team working notes, kept for history
```

## Evidence and traceability

The evidence pack is public on Google Drive (no sign-in needed): **[open the evidence pack](https://drive.google.com/drive/folders/1Yf2KuEzN20y1UnuLH4Pfy44ckcNuJeG1)**. It holds the design point, the CFD data, every wind-case summary and contour set, the FE maps, the assembly plan and BOM, the STEP model and all nine drawing sheets. A direct link for every proof file is in [docs/report/EVIDENCE_LINKS.md](docs/report/EVIDENCE_LINKS.md); the full Fluent case and data files (about 450 MB per case) are linked there too.

The engineering trail behind each number is in this repository:
- design changes and their checks: [cad/v21_3/CHANGES.md](cad/v21_3/CHANGES.md);
- design point and its derivation: [cad/v21_3/design_point_v21_3.json](cad/v21_3/design_point_v21_3.json);
- CFD summary: [cfd/results/SUMMARY_v21_3.md](cfd/results/SUMMARY_v21_3.md); numerical uncertainty: [cfd/results/unum_v21_3.txt](cfd/results/unum_v21_3.txt);
- FE results: [tools/fea/rerun_2026_11_26/RESULTS_v21_3.md](tools/fea/rerun_2026_11_26/RESULTS_v21_3.md);
- manufacturing: [docs/research/manufacturing_assembly_plan.md](docs/research/manufacturing_assembly_plan.md), [docs/research/BOM_v21_3.csv](docs/research/BOM_v21_3.csv).

## Reproducing the work

| Step | How | Needs |
|---|---|---|
| Build the CAD and run its checks | in AutoCAD: `(load "cad/v21_3/cyclorotor_v21_3.lsp")`, `CY211`, then `(c211:check 10)`, `(c211:param-check)`, `(c211:table-check)` | AutoCAD Mechanical 2027 |
| Re-plot the drawings | `(load "cad/v21_3/cyclorotor_v21_3_drawings.lsp")`, `(c211d:all "<output folder>/")` | AutoCAD |
| Regenerate the BOM | `python -P -E cad/v21_3/checks/make_bom_v21_3.py` | Python 3 |
| OpenFOAM hover or wind case | `bash cfd/farm/farm.sh run <case>` (see [docs/project/03_cfd.md](docs/project/03_cfd.md)) | WSL2, OpenFOAM 14 |
| FE models | `tools/fea/rerun_2026_11_26/` (README in each folder) | CalculiX 2.23, Gmsh |
| Kinematics and sizing tests | `python -m pytest tools/tests` | Python 3, `pip install -r requirements.txt` |
| Homepage animations | `python3 tools/render/make_rotor_3d_gif.py` and `python3 tools/render/make_rotor_gif.py` | numpy, matplotlib, Pillow |

Software: Windows 10/11, AutoCAD Mechanical 2027, Python 3.13, WSL2 Ubuntu 24.04 with OpenFOAM 14, CalculiX 2.23 and Gmsh, Ansys Fluent 2026 R1 (Student).

## Operating envelope and next steps

- **Operating envelope.** The rotor is designed for hover and manoeuvring flight. Slow axial descent near 4 m/s (the 2D analogue of vortex-ring state, identified by both CFD codes) is kept outside the envelope; even there T/W stays above 1.5. In strong crosswind the rotor setting is held below full rated speed, so the drive stays inside its maker ratings.
- **Next steps for the build phase.** A costed 3D CFD extension (3 million cells, 3.5-4.5 h per revolution on 24 cores; [docs/report/next_step_3d_cfd_v21_3.md](docs/report/next_step_3d_cfd_v21_3.md)), and the commissioning steps of the assembly plan: modal tap test, eccentric compliance pull test and pre-set trim, motor bench test, then the spin programme.

## Team

**VAYU CRAFT**: Atharva Sharma (CAD, integration), Atharv Kshatriya (OpenFOAM, FE, report), Akshat (Fluent, design studies), Pritesh (Fluent wind cases), Jeet Gondaliya (Fluent wind cases).

*Stage 2 is a design-and-analysis submission: every figure here is a computed (CAE) result.*

## License

- **Code** (Python, AutoLISP, scripts, case set-ups, automation servers): [MIT License](LICENSE).
- **Design and documentation** (CAD, drawings, CFD/FE results, docs, animations): [CC BY 4.0](LICENSE-DESIGN.md). Reuse is welcome with credit to *CycloDrone-M2, Team VAYU CRAFT*.
- The competition's official report template and cited third-party material stay with their owners (see [LICENSE-DESIGN.md](LICENSE-DESIGN.md)).
