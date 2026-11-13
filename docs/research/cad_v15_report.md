# CAD v15 — Build Report (AutoCAD Mechanical 2027)

Date: 2026-11-07. Status: **kinematics, vectoring and clearances verified in CAD. Mass not yet within budget (707 g vs ≈ 390 g target). An architecture change is needed (§5).**

## 1. Files
| File | Purpose |
|---|---|
| `cyclorotor_v15.lsp` | v15 AutoLISP model. It is **generated**; do not hand-edit |
| `tools/cad/make_v15_lsp.py` | Generator: applies named, exact-match patches to `cyclorotor.lsp` (v14 port, unchanged) |
| `tools/cad/v15_checks.lsp` | Data-returning audits: `cyc15:mass`, `cyc15:mass-total`, `cyc15:pitch-range`, `cyc15:bbox`, `cyc15:check` |
| `tools/cad/acad.py`, `tools/cad/grab.py` | Shell access to AutoCAD through the project's AutoCAD MCP server functions (`autocad_mcp/server.py`), plus a window capture |
| `cad/cyclorotor_v15.dwg` | Saved model (eccentric angle 0°) |
| `cad/cyclorotor_v15_mass_breakdown.csv` | Per-part mass |
| `docs/research/figures/cad/v15_iso.png`, `v15_top.png`, `v15_front.png` | Views |

Rebuild: in AutoCAD `APPLOAD cyclorotor_v15.lsp` → `CYCLOROTOR`; vectoring: `CYCLOVECTOR`. From a shell: `python tools/cad/acad.py load <path>/cyclorotor_v15.lsp CYCLOROTOR`.

## 2. Changes from v14 (all traceable in the generator)
- **Rotor**: R 100 → 110 mm, span 220 → 250, chord 62 → 70, NACA 2512-like → **NACA 0015**.
- **Linkage**: crank 44 → 25 mm, eccentricity 5.95 → 14 mm, rod auto-symmetric → **115.08 mm**. Result: **+45.70° / −27.13°** (design target 45°/25°–27°, [FT PAPER_0101]).
- **Thrust vectoring (new)**: the eccentric base sits on a turntable with a gear rim, rotating on a 6800-class bearing on the rotor axis. A servo pinion (HS-5085MG-class envelope, UNVERIFIED dimensions) drives it. `CY_ECC_ANGLE_DEG` is now the vectoring input; command `CYCLOVECTOR`.
- **Materials map (new)**: composite blades (effective 200 kg/m³), CFRP spiders and spars, 7075 links, Al frame and housings, PA-CF turntable, steel hardware. v14 counted everything not named blade, spider or plate as steel.
- **Lightweighting**: 2 mm CFRP spiders; hollow 8 × 6 CFRP pitch spar; 10 × 7 7075 main shaft on 6800 bearings; links 10 × 4 (crank) / 7 × 3 (rod); smaller housings, coupling, motor plate, eccentric base, bushings, washers, root boss.

## 3. Verification results (AutoCAD, model's own solver)
| Check | Result |
|---|---|
| Build | 242 solids, no errors |
| Pitch range (blade 1, 1° steps) | +45.70° / −27.13°. Matches the independent Python replica of the LISP solver, which also reproduces v14's ±8.48° |
| Clearance sweep, eccentric 0°, 5° steps, moving parts (blades, cranks, rods) vs all frame/turntable/servo parts + blade–blade | **0 collisions** |
| Vectoring: eccentric at 90°, 180°, 270° | eccentric point at the commanded angle; pitch range unchanged; **0 collisions** (15° steps) at each angle |
| Interference test sanity | self-interference returns T; blade vs its own spar (running clearance) returns nil |
| Bounding box (eccentric 0°) | 368 × 240 × 465 mm (includes the v14-style vertical stand frame) |

## 4. Mass (eccentric 0°)
| Family | CAD v15 (g) | Budget (g)¹ |
|---|---|---|
| Drive: shaft, bearings, housings, hub, coupling, motor stub | 118.9 | 14 (+ belt 14 purchased) |
| Vectoring: turntable, gear rim, eccentric post/base, base plate, servo envelope | 97.9 | 8 mount (+ servo 26) |
| Blades (4) | 89.5 | 100 (incl. spar) |
| Pitch mechanism: cranks, rods, eyes, pins, collars, eccentric pin and bearing | 80.6 | 28 |
| Frame: cross member, columns, motor plate | 63.6 | 45 |
| End spiders (2) | 60.4 | 28 |
| Pivot bearings + bronze bushings + washers | 42.4 | 12 |
| Pitch spars (4) | 41.5 | (in blades) |
| **Geometric total** | **594.8** | |
| Purchased, not modelled: motor 68, ESC 10, belt/pulleys 14, wiring 10, servo 21.9; minus servo envelope 11.3 | +112.6 | 128 |
| **Module total** | **707 g** | **≈ 378–390 g** |

¹ Nominal budget from `mechanical_design_research.md`. Mass history in AutoCAD: 2193 g (first v15 build with v14 hardware) → 995 → 770 → 733 → **707 g**.

At 707 g the module needs ≥ 17.3 N for T/W 2.5. At the 12 N design point T/W = 1.73: **fails**. The design target therefore needs the §5 changes, not more parameter trimming.

## 5. Why the gap is architectural, and what v16 must change
The v14 layout this model inherits is a **vertical-axis bench stand**: rotor axis vertical, top motor with a flexible coupling, two bearing housings on a pedestal plate, and columns to a motor plate. It also carries duplicated hardware (bronze bushings **and** ball bearings at every pivot, collars, keys). It is not a flight module layout. It also has a **structural defect**: the frame columns are not connected to the lower pedestal (the upper cross member was disabled in v11–v14), as the v14 audit noted.

Required v16 changes, with expected savings (estimates [CALC/HYP]):
1. **Side-plate module frame**: two CFRP side plates at the rotor ends carry the main bearings, servo and mounting points (horizontal rotor axis in flight). This replaces the columns, cross member, motor plate and housings, saving about 60–80 g, and fixes the disconnected frame.
2. **Belt drive at one rotor end**: pulley on the shaft, motor on the side plate. Removes the coupling, motor stub and drive hub, saving about 25 g.
3. **One pivot bearing type**: 688 or 623 ball bearings only. Remove the bronze bushings and steel washers, saving about 30 g.
4. **Integrated vectoring ring**: the eccentric pin is mounted directly in a thin gear ring riding on the side plate, with no separate post, base or base plate. Saves about 60 g.
5. **Pitch-link hardware**: Al collars and pins, a shorter crank pin stack, CFRP rods (fatigue check needed). Saves about 30–40 g.
6. **Spiders**: lightened 1.5–2 mm CFRP spoked discs sized by the centrifugal hoop load (about 100 N per blade [CALC]). Saves about 20–30 g.
- Combined estimate: about 230–270 g removed, giving **≈ 440–480 g**. That still needs blade and spar consolidation (spar inside the blade budget) and catalogue-verified purchased masses to reach ≈ 400 g. **Mass remains the top project risk (R1).**

## 6. Not done / open
- FreeCAD macro v14 now runs headless in FreeCAD 1.1 (first execution ever, 6 s, no errors). The **FreeCAD v15 equivalent has not been generated**. The AutoCAD LISP is the v15 master.
- Motor, belt, ESC and servo are not modelled as solids (mass is added as purchased items).
- Structural FEA (CalculiX) on spiders, spars and links: pending.
- AutoCAD MCP server: registered in the project `.mcp.json`. This session used the same functions through `tools/cad/acad.py`. After a session restart (and approving the project MCP server) they are available as native MCP tools.
