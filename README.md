# CycloProp — cyclorotor module for the IIT Bombay PUSHPAK Grand Challenge 2026

Team **VAYU CRAFT** (TM-68617291604). Stage 2 (detailed design, report-only) is due **2 December 2026**; finale 16–18 Dec at IIT Bombay.

> **New here or continuing the work? Read [`HANDOFF.md`](HANDOFF.md) first.** It has the current status, the working rules, the file map and the remaining steps in order.

The competition deliverable is the **single cyclorotor module, CycloDrone-M2** (current CAD: **v21.1 rev 6**). The quad-cyclocopter drone is a presentation piece only.

### Current design at a glance (source: `docs/research/design_point.json`)
| Item | Value |
|---|---|
| Module mass (incl. motor, ESC, vectoring actuator, mounts) | **505.1 g** |
| Rated speed | **2480 ± 25 rpm** |
| Thrust | 14.55 N central (modelled band 13.09–16.10 N); official minimum 10 N |
| Thrust-to-weight | **2.937 central / 2.642 lower edge**; official minimum > 2.5 |
| Drive | T-Motor V2812 KV925 → 16T/88T (5.5 : 1) Gates 2MGT 12 mm belt, BLITZ E55 ESC |
| Rotor shaft / bearings | 20 × 17.5 CFRP, SKF 61804-2RS1, 70 mm span |
| Vectoring | 360° eccentric turntable, Pololu #5200 380:1 + DRV8838 |

Stage 2 deliverables:
- **Report:** `docs/report/Stage2_CycloProp_Report.docx` / `.pdf`. Its final rebuild is pending; see HANDOFF §4.
- **Sources of truth:** `docs/research/design_point.json`, `design_margin_study.md` §9, `CFD_results_v18.md`, `FEA_template_tables.md`.
- **Hand-over notes per area:** `docs/research/handover/`.
- **Research index:** `docs/research/README.md`, which explains the origin tags [CALC]/[CFD]/[FT]/[HYP].

**Repository:** https://github.com/Atharva-Sharma7/Cyclorotor-IITB (private).

## What is where
| Path | Content |
|---|---|
| `cyclorotor_v21_1.lsp` | **Current module CAD, v21.1 rev 6** (AutoLISP/ActiveX, AutoCAD Mechanical 2027). Commands `CY211`, `CY211ANGLE`, `CY211VECTOR`, `CY211MASS`, `CY211CSV`; 83 solids. Report: `docs/research/cad_v21_1_report.md`; exports in `cad/cyclorotor_v21_1.*` |
| `cyclorotor_v21_1_drawings.lsp`, `cyclorotor_v21_1_figures.lsp` | The 9 official drawing sheets (`cad/drawings/CycloDrone-M2_RevV21.1/`; sheet 09 reads `design_point.json`) and the report figures |
| `docs/report/` | Report builder (`fill_template.py`, `report_lib.py`, `export_pdf_word.py`), the report, reviews, `evidence_matrix.md`, `evidence_repro.py` (re-checks every headline number; 17 checks), `evidence_link.txt` (optional online-evidence URL) |
| `tools/package_submission.py` | Builds the submission zip and self-tests it from a clean extract |
| `cyclorotor_v15`–`v21.lsp` (+ v19–v21 drawings/figures), `cyclorotor.lsp`, `cyclorotor_industry_v1*.py` | Earlier versions (history; v14 is a FreeCAD macro). Do not edit |
| `cyclocopter_showcase.lsp` + `tools/showcase/` | Showcase quad-cyclocopter (4 × v18), materials, SHOWCASE layout, animation. Report: `docs/research/cyclocopter_showcase_report.md` |
| `cyclocopter_v21_1.lsp` + `tools/showcase/v21_1/` | **Current quad-cyclocopter: 4 × v21.1 rev 6 modules**, 3730 g. Builds the drone, runs the clearance sweep, and exports the STEP, mass properties, placements and STL meshes. Commands `CCX_BUILD`, `CCX_CHECK`, `CCX_STEP`, `CCX_EXPORT`. Exports are in `cad/cyclocopter_v21_1.*` and `cad/cyclocopter_v21_1_export/` |
| `tools/flight/` | 6-DOF flight simulation of the v21.1 drone. It covers the CAD mass properties, design-point rotors with the offset–speed coupling, the motor, ESC governor and battery, the #5200 vectoring actuators, wind, gusts and ground contact, plus the controller and allocation. Report: `docs/research/flight_simulation_report.md`; results in `docs/research/flight_sim/` |
| `tools/render/`, `render/v21_1_flight/` | Cloud render package for the simulated flight: Blender Cycles, 4K/60 preset, captions and MP4. See `render/v21_1_flight/CLOUD_BRIEF.md` |
| `cad/` | Saved DWG / STEP / SAT exports and mass CSVs (v15 to v21.1, showcase drones) and `cad/drawings/` |
| `docs/research/` | All research, CFD, FEA, CAD reports; `figures/`; paper notes in `papers/` |
| `docs/showcase/` | Flight animation (MP4/GIF) and stills, once rendered |
| `tools/cyclo/` | Verified Python: four-bar kinematics, low-order aero model, mass model, sizing (`python -m pytest tools/tests`) |
| `tools/cfd/` | OpenFOAM 2D URANS case generator (`make_cyclo2d.py`, O-grid `mesh_ogrid.py`, `prep_case.sh`) and post-processing (`post_forces.py`); current results in `docs/research/CFD_results_v18.md` |
| `tools/fea/` | Gmsh + CalculiX models (cage, frame, spider solid, crank, Campbell); `tools/fea/runs/` holds the solver output (large, regenerable) |
| `cfd/` | OpenFOAM case setups (`og_prod`, `og_medium`, `og_1880`, `og_checks/`; meshes and time folders not in git) and `cfd/results/` force histories |
| `autocad_mcp/`, `openfoam_mcp/` | MCP servers that let Claude Code drive AutoCAD (COM) and OpenFOAM (WSL) |
| `prompts/` | Task briefs used to drive the AI sessions |
| `tools/cad/` | Shell driver for the AutoCAD MCP functions, v15 generator |

## Requirements
### Software
| Tool | Used for | Notes |
|---|---|---|
| **Windows 10/11** | everything below | the AutoCAD automation is COM (Windows only) |
| **AutoCAD Mechanical 2027** (education licence works) | all CAD (`*.lsp`), exports, renders | plain AutoCAD 2024+ should also run the LISP (STEPOUT needed) |
| **Python 3.13** (Microsoft Store build is fine) | tools, MCP servers, animation encoding | `pip install -r requirements.txt` |
| **WSL2 + Ubuntu 24.04** | CFD and FEA | `wsl --install -d Ubuntu-24.04` |
| **OpenFOAM** (Foundation v14 at `/opt/openfoam14`, or ESI v2606 via `install_esi_openfoam.sh`) | 2D URANS runs in `tools/cfd/` | inside WSL |
| **CalculiX 2.23 + Gmsh** | FEA in `tools/fea/` | CalculiX from conda-forge via micromamba in WSL (`~/mamba/envs/fea`); Gmsh comes with `pip` (also used from Windows) |
| **Claude Code** (desktop app or CLI) | the AI-driven workflow; optional for a human reader | the project's `.mcp.json` registers the two MCP servers |
| ParaView, XFOIL | optional post-processing / airfoil polars | — |

### Python packages
`requirements.txt` (numpy, scipy, pandas, matplotlib, pytest, gmsh, pillow, opencv-python, pywin32, mcp). Install with
`pip install -r requirements.txt` (the report builder also needs `python-docx` and `pymupdf`), then check with `python -m pytest tools/tests` (54 tests) and `python docs/report/evidence_repro.py`.

### AutoCAD set-up for unattended automation (once per machine)
AutoCAD asks **"Security - Unsigned Executable File: Load Once / Do Not Load"** for every `.lsp` loaded from a folder that is not a trusted location, and the automation waits until somebody clicks. Make the project folder trusted once:
1. In AutoCAD type `OPTIONS` → **Files** tab → expand **Trusted Locations** → **Add** → enter your project folder followed by `\...` (for example `C:\Users\<you>\Cyclorotor-IITB\...`; the trailing `\...` includes all subfolders, e.g. `tools\showcase`).
2. Confirm AutoCAD's warning that the folder is not read-only → **OK**. Leave `SECURELOAD` at 1 (do not turn file security off).

The AutoCAD MCP server (v2, `autocad_mcp/server.py`) no longer loads temporary `.lsp` files for `autocad_eval_lisp`, so evaluations never prompt even without this step; only real `.lsp` loads (`autocad_load_lisp`, `(load ...)`) need the trusted folder. `autocad_status` shows `project_folder_trusted`, an open dialog box and a command waiting for input; `autocad_cancel` clears a waiting command through COM; `autocad_start` starts AutoCAD. After updating `server.py`, restart Claude Code (or reconnect the `autocad` MCP server) so sessions load the new version.

### Machine-specific paths to edit after copying the folder
These files contain absolute paths of the original machine (`C:\Users\athar\OneDrive\Desktop\Techfest`). Replace with your own folder:
1. `.mcp.json` — the Python executable and the two `server.py` paths.
2. `cyclorotor_v21_1.lsp` line 919 (`*c211-source*`) and line 1094 (`CY211CSV` output path); `cyclorotor_v21_1_drawings.lsp` line 29 (`C211D_DESIGN_POINT`). Older versions have the same kind of lines (e.g. `cyclorotor_v18.lsp`, `cyclorotor_v17.lsp` lines 406/556), which you only need to change if you re-run them.
3. `cyclocopter_showcase.lsp` line 25 and `cyclocopter_v21_1.lsp` line 34 (`*ccx-root*`).
4. `.mcp.json` `OPENFOAM_WSL_DISTRO` / `OPENFOAM_BASHRC` if your WSL distro or OpenFOAM install differs.

## How to run the main things
- **Module CAD (current)**: start AutoCAD, open a new drawing, `APPLOAD` → `cyclorotor_v21_1.lsp`, type `CY211` (83 solids); `CY211MASS` / `CY211CSV` for the mass breakdown, `CY211VECTOR` / `CY211ANGLE` for vectoring states. Drawings: load `cyclorotor_v21_1_drawings.lsp`. From Claude, drive AutoCAD only through the AutoCAD MCP, never with keystrokes.
- **Report**: `python docs/report/fill_template.py`, then `python docs/report/export_pdf_word.py` (needs Microsoft Word); then `python docs/report/evidence_repro.py` must pass.
- **Submission package**: `python tools/package_submission.py --build --max-deck-mb 1 --tag v2` (self-tests the zip it builds).
- **Showcase drone**: load `cyclocopter_showcase.lsp` (it loads v18 and `tools/showcase/*.lsp`), type `CCX_BUILD`, then `CCX_DEMO` (Esc stops), `CCX_EXPLODE`, `CCX_CHECK`, `CCX_LAYOUT`, `CCX_STILLS`, `CCX_STEP`. Video: `python tools/showcase/make_animation.py --fps 24 --build` with AutoCAD running (≈ 20 min; do not touch AutoCAD while it renders — a click interrupts the DVIEW camera command).
- **v21.1 drone (current)**: in a new drawing, load `cyclocopter_v21_1.lsp` (it loads `cyclorotor_v21_1.lsp`). Then run:
  - `CCX_BUILD`, which places 111 block references and takes about 8 s;
  - `CCX_CHECK`, the clearance sweep, about 10 min;
  - `CCX_EXPORT` and `CCX_STEP`.

  Meshes for rendering: `(ccx:export-meshes (strcat *ccx-root* "cad/cyclocopter_v21_1_export/meshes/"))`.
- **Flight simulation**:
  - `python -m tools.flight.missions` runs the nominal mission, the robustness case, the trims and the endurance study, about 3 min;
  - `python -m tools.flight.plots` draws the figures;
  - `python tools/render/prepare_render.py` builds the cloud render package.

  Rendering runs only on cloud hardware, never on this PC; see `render/v21_1_flight/CLOUD_BRIEF.md`.
- **Kinematics / aero / sizing**: `python -m pytest tools/tests`, `python tools/sweep_sizing.py`.
- **CFD**: `python tools/cfd/make_cyclo2d.py <case_dir> --rpm 1880` then run in WSL (see `docs/research/CFD_methodology.md`), post-process with `python tools/cfd/post_forces.py`.
- **FEA**: `python tools/fea/<model>.py`, `wsl -e bash tools/fea/ccx.sh <runs dir> <job>`, `python tools/fea/parse_dat.py` (see `docs/research/FEA_report_v16.md`).

## Sharing / cloning
Clone the private repository:

```bash
git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git
```

The repository (about 300 MB) keeps all reports, CAD exports, drawings, figures, CSV results, CFD case setups and the FEA result sets the evidence checker needs.

`.gitignore` leaves these out:
- the raw FEA solver runs in `tools/fea/runs/`, about 6.8 GB and regenerable; ask the team for a OneDrive link if needed;
- CFD meshes and time folders;
- the AutoCAD installer;
- AutoCAD lock and backup files;
- animation frames;
- personal records.

The Stage 1 report in the root contains personal contact details, so **keep this repository private**. Share evidence publicly only through the redacted submission package (HANDOFF §4, step 5b).
