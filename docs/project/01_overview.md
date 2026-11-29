# 1. Design overview: CycloDrone-M2

CycloDrone-M2 is a single cyclorotor propulsion module: a rotor whose four blades travel round the shaft axis while each blade pitches once per revolution. The periodic pitch turns the rotor into a thrust producer whose direction is set by a mechanical eccentric, so the module can point its thrust anywhere in the plane of rotation without tilting.

<p align="center"><img src="../media/cyclorotor_kinematics.gif" alt="Top view: blade pitch from the four-bar and 360° thrust vectoring by the eccentric turntable" width="460"></p>

*Top view, end-on to the shaft: first the rotor turns with the eccentric fixed (the pitch schedule), then the turntable carries the eccentric round a full turn, which turns the thrust through 360°. Kinematics from the CAD four-bar ([`tools/render/make_rotor_gif.py`](../../tools/render/make_rotor_gif.py)).*

## 1.1 Architecture

| Sub-system | Design | Why |
|---|---|---|
| Rotor | 4 blades, NACA 0015, chord 70 mm, span 250 mm, on 8 × 6.4 CFRP spars at a 110 mm pivot radius | symmetric section for the ± pitch swing; 4 blades for a smooth 4P thrust ripple |
| Pitch linkage | each blade spar carries a 25 mm crank; a 115.08 mm rod joins the crank to a common eccentric pin | a four-bar that gives +45.7° / −27.1° pitch at a 14 mm eccentric |
| Vectoring | the eccentric pin sits on a turntable gear (m 0.8, 68T) turned by a Pololu #5200 gearmotor through a 15T pinion | rotating the eccentric rotates the thrust through 360° |
| Rotor support | CFRP shaft 20 × 17.5 on two SKF 61804-2RS1 bearings, 70 mm apart, in a 6061 cartridge | the rotor is cantilevered from the drive end |
| Drive | T-Motor V2812 KV925, Gates 2MGT 12 mm belt, 16T/88T (5.5 : 1), BLITZ E55 ESC, speed-governed at 2495 ± 10 rpm | high motor speed geared down to rotor speed |
| Frame | sandwich side plates, three CFRP standoffs, struts to the bearing cartridge; vehicle interface 6 × M3 | stiff, light, one load path from rotor to vehicle |

## 1.2 Design point

| Quantity | Value | Source |
|---|---|---|
| Thrust at 2485 rpm (lowest governed speed) | 14.84 N, band 13.83-15.88 N | `cad/v21_3/design_point_v21_3.json` |
| Thrust-to-weight | 2.797 central, 2.607 low edge | same |
| Mass | 530.8 g CAD; 540.9 g expected build | `cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv` |
| Shaft power | about 421 W central at 2495 rpm | production CFD, power factor 1.35, 10 % losses |
| Rotating mass | 232.4 g | CAD |

## 1.3 How the work is organised

1. **CAD** (`cad/v21_3/`) is the single source of geometry. Every analysis takes its dimensions from it, and every design change is recorded with its checks in `cad/v21_3/CHANGES.md`.
2. **Aerodynamics** (`cfd/`, `fluent/`) gives thrust, power and loads, verified by a grid, time-step and statistics study and by a second, independent code.
3. **Structures** (`tools/fea/`) checks the parts on the main load path against the CFD loads and the linkage inertia loads.
4. **Drive, control and manufacturing** close the loop: maker ratings, actuator and governor response, fits, jigs, assembly and cost.

Next: [2. CAD](02_cad.md) · [3. CFD](03_cfd.md) · [4. Wind study](04_wind_study.md) · [5. Structures](05_structures.md) · [6. Drive and control](06_drive_and_control.md) · [7. Manufacturing](07_manufacturing.md)
