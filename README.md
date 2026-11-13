# CycloProp — cyclorotor module for the IIT Bombay PUSHPAK Grand Challenge 2026

Team project folder (Techfest). Stage 2 (detailed design) is due **2 December 2026**; finale 16–18 Dec.
The competition deliverable is the **single cyclorotor module** (current CAD: **v18** = v17 + the 4P resonance fix). The quad-cyclocopter drone is a presentation piece only.

Stage 2 status and drafts: `docs/research/design_recommendation.md` §7, hand-overs in `docs/research/handover/`, report draft in `docs/report/`.

Start reading at `docs/research/README.md` (index of every report, conventions and origin tags [CALC]/[CFD]/[FT]/[HYP]).

## What is where
| Path | Content |
|---|---|
| `cyclorotor_v18.lsp` | **Current module CAD** (AutoLISP/ActiveX, AutoCAD Mechanical 2027). Commands `CY18`, `CY18ANGLE`, `CY18VECTOR`, `CY18MASS`, `CY18CSV`. Report: `docs/research/cad_v18_report.md` |
| `cyclorotor_v17.lsp`, `cyclorotor_v16.lsp`, `cyclorotor_v15.lsp`, `cyclorotor.lsp`, `cyclorotor_industry_v1*.py` | Earlier versions (history; v14 is a FreeCAD macro). Do not edit |
| `cyclocopter_showcase.lsp` + `tools/showcase/` | Showcase quad-cyclocopter (4 × v18), materials, SHOWCASE layout, animation. Report: `docs/research/cyclocopter_showcase_report.md` |
| `cyclocopter_v21_1.lsp` + `tools/showcase/v21_1/` | **Current quad-cyclocopter: 4 × v21.1 rev 6 modules**, 3730 g. Builds the drone, runs the clearance sweep, and exports the STEP, mass properties, placements and STL meshes. Commands `CCX_BUILD`, `CCX_CHECK`, `CCX_STEP`, `CCX_EXPORT`. Exports are in `cad/cyclocopter_v21_1.*` and `cad/cyclocopter_v21_1_export/` |
| `tools/flight/` | 6-DOF flight simulation of the v21.1 drone. It covers the CAD mass properties, design-point rotors with the offset–speed coupling, the motor, ESC governor and battery, the #5200 vectoring actuators, wind, gusts and ground contact, plus the controller and allocation. Report: `docs/research/flight_simulation_report.md`; results in `docs/research/flight_sim/` |
| `tools/render/`, `render/v21_1_flight/` | Cloud render package for the simulated flight: Blender Cycles, 4K/60 preset, captions and MP4. See `render/v21_1_flight/CLOUD_BRIEF.md` |
| `cad/` | Saved DWG / STEP / SAT exports and mass CSVs (v15, v16, v17, showcase) |
| `docs/research/` | All research, CFD, FEA, CAD reports; `figures/`; paper notes in `papers/` |
| `docs/showcase/` | Flight animation (MP4/GIF) and stills, once rendered |
| `tools/cyclo/` | Verified Python: four-bar kinematics, low-order aero model, mass model, sizing (`python -m pytest tools/tests`) |
| `tools/cfd/` | OpenFOAM 2D URANS case generator and post-processing; results summarised in `docs/research/CFD_results_v16.md` |
| `tools/fea/` | Gmsh + CalculiX models (cage, frame, spider solid, crank, Campbell); `tools/fea/runs/` holds the solver output (large, regenerable) |
| `cfd/` | OpenFOAM case folders (large, regenerable) and `cfd/results/` force histories |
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
`pip install -r requirements.txt`, then check with `python -m pytest tools/tests` (15 tests).

### AutoCAD set-up for unattended automation (once per machine)
AutoCAD asks **"Security - Unsigned Executable File: Load Once / Do Not Load"** for every `.lsp` loaded from a folder that is not a trusted location, and the automation waits until somebody clicks. Make the project folder trusted once:
1. In AutoCAD type `OPTIONS` → **Files** tab → expand **Trusted Locations** → **Add** → enter `C:\Users\athar\OneDrive\Desktop\Techfest\...` (the trailing `\...` includes all subfolders, e.g. `tools\showcase`).
2. Confirm AutoCAD's warning that the folder is not read-only → **OK**. Leave `SECURELOAD` at 1 (do not turn file security off).

The AutoCAD MCP server (v2, `autocad_mcp/server.py`) no longer loads temporary `.lsp` files for `autocad_eval_lisp`, so evaluations never prompt even without this step; only real `.lsp` loads (`autocad_load_lisp`, `(load ...)`) need the trusted folder. `autocad_status` shows `project_folder_trusted`, an open dialog box and a command waiting for input; `autocad_cancel` clears a waiting command through COM; `autocad_start` starts AutoCAD. After updating `server.py`, restart Claude Code (or reconnect the `autocad` MCP server) so sessions load the new version.

### Machine-specific paths to edit after copying the folder
These files contain absolute paths of the original machine (`C:\Users\athar\OneDrive\Desktop\Techfest`). Replace with your own folder:
1. `.mcp.json` — the Python executable and the two `server.py` paths.
2. `cyclorotor_v18.lsp` (`*c18-source*`, used only by the nil-parameter audit, and the `CY18CSV` output path) and the same two lines in `cyclorotor_v17.lsp` (lines 406 and 556).
3. `cyclocopter_showcase.lsp` line 25 and `cyclocopter_v21_1.lsp` line 34 (`*ccx-root*`).
4. `.mcp.json` `OPENFOAM_BASHRC` if OpenFOAM is installed elsewhere.

## How to run the main things
- **Module CAD**: start AutoCAD, open a new drawing, `APPLOAD` → `cyclorotor_v18.lsp`, type `CY18` (51 solids). Data functions for scripts: `(c18:build 0.0)`, `(c18:pitch-range)`, `(c18:check 5.0)`, `(c18:mass)`, `(c18:bbox)`, `(c18:param-check)`, `(c18:table-check)`.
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
The folder is ~900 MB mostly because of regenerable solver output. A zip or a git repository that skips `tools/fea/runs/`, the `cfd/*` case folders (keep `cfd/results/`), the AutoCAD installer `.exe`, `__pycache__`, `*.dwl*`, `*.bak` and `docs/showcase/frames/frame_*.png` is about 40 MB (`.gitignore` already lists these). The reports, CAD exports, figures and CSV results are all kept.
