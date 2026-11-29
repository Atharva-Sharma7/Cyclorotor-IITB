# 2. CAD: the parametric module model

## 2.1 Source and outputs

The module is generated, not drawn: `cad/v21_3/cyclorotor_v21_3.lsp` is an AutoLISP/ActiveX program for AutoCAD Mechanical 2027 that builds all 112 solids from one parameter block (`C211_*`).

| Output | File |
|---|---|
| Native drawing | `cad/v21_3/cyclorotor_v21_3.dwg` |
| Neutral exchange | `cad/v21_3/cyclorotor_v21_3.stp` (115 bodies), `.SAT` |
| Mass breakdown | `cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv` (530.8 g module, 232.4 g rotating) |
| Design point | `cad/v21_3/design_point_v21_3.json` |
| Drawings | `cad/drawings/CycloDrone-M2_RevV21.3/` sheets 01-09, from `cyclorotor_v21_3_drawings.lsp` |
| Change log | `cad/v21_3/CHANGES.md` |

Commands: `CY211` builds the module; `(c211:rebuild-moving theta)` rebuilds the moving parts at a rotor angle; `CY211MASS` writes the mass CSV.

## 2.2 Built-in checks (run after every change)

| Check | What it proves | Result |
|---|---|---|
| `(c211:check 10)` | no collision between any two parts at 36 rotor angles × 8 turntable angles | 0 collisions |
| Static all-pairs interference | no overlapping solids in the assembly | 0 overlaps |
| `(c211:stop-check)` | the eccentric stop clears everything over its range | 0 |
| `(c211:param-check)`, `(c211:table-check)` | every parameter set; every material has a density | nil (clean) |
| Live controls | each fine clearance check is shown to be live by moving a part 0.2 mm into contact | hits as expected |
| Two-plane balance (`checks/balance_v21_3.py`) | rotor 1P unbalance against ISO 21940-11 G6.3 | static 0; design couple corrected with 0.14 g per plane |

## 2.3 Design features of v21.3

| Item | Feature |
|---|---|
| 1 | gearmotor through a window in the lower-plate tab, in a bonded PA-CF cradle with backlash slots |
| 2 | two-part bearing cartridge that drops into the plate, with a bonded and bolted lower lug |
| 3 | clamped eccentric pin: collar on the boss, M3 tail into a captive DIN 562 nut |
| 4 | rotor located axially by two rings between the spider and the pulley; locating upper and floating lower bearing |
| 5 | bonded spar stops on every blade spar (0.2 mm end play) |
| 6, 16 | vehicle interface 6 × M3; every frame joint with a real hole or bonded spigot |
| 7 | positive pulley lock on the motor (bonded face + threadlocked M5) |
| 8, 9 | eccentric pre-set 11.0-11.6 mm, adjustable stop covering e 10.0-16.0 mm |
| 10-12 | equal crank pins with bonded retainers; catalogue igus XFM-0810-08 bushings; crank-pin hole cut |
| 17, 17b | Ø1.5 cross-pin through crank and spar (second load path behind the bond); spar runs 3 mm past the crank |
| 19 | crank ring 12 mm wide (1.95 mm wall beside the cross-pin hole), cross-pin ISO 8734 Ø1.5 × 12 |
| 18 | R0.5 internal radius on the turntable insert |

Each item in `CHANGES.md` gives the problem, the fix, the parameters, the AutoCAD checks and the mass change.
