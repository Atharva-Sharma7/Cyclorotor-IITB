# 6. Drive and control

## 6.1 Drive train against maker ratings

Shaft power comes from the CFD; motor current scales with shaft power at constant voltage (0.0737 A per W: 421 W ↔ 31.0 A, the report's Section 8 ratio). Maker ratings: T-Motor V2812 KV925 41.4 A peak; iFlight BLITZ E55 55 A continuous.

| Operating point | Shaft power | Motor current | Motor (41.4 A peak) | ESC (55 A) |
|---|---|---|---|---|
| Hover, central (production CFD) | about 421 W | 31.0 A | 75 % | 56 % |
| Hover with the +5 % grid allowance on power | about 442 W | 32.6 A | 79 % | 59 % |
| Wind cases 1, 2, 3, 6, 8 | 146-384 W | 10.8-28.3 A | 26-68 % | 20-52 % |
| Wind case 4 (4 m/s tailwind) | 515 W | 38.0 A | 92 % | 69 % |

At the full rated setting in a 4 m/s crosswind from the +n side (cases 5 and 7), the shaft power would exceed the motor's peak rating (up to 171 % with the grid allowance, case C+4); these are also the cases with the largest thrust surplus (+51 % to +114 %). The operating envelope holds the rotor setting below full rated speed in such winds; a reduced-setting case is the next CFD step. Full table: `docs/report/drive_margin_wind_v21_3.md`.

Other drive parts: Gates 2MGT 12 mm belt (0.500 N·m at the motor pulley, factor 1.62 central, 1.54 with the +5 % grid allowance); motor pulley lock about 5 N·m against 0.44 N·m at the 600 W high-power edge; battery 6S, throttle 78-96 % at the end of the pack depending on wiring resistance.

## 6.2 Thrust vectoring

- **Mechanism:** Pololu #5200 380:1 micro-metal gearmotor with a 12 CPR encoder and a DRV8838 driver, driving the 68T turntable through a 15T pinion (4.53 : 1). The turntable carries the eccentric, so its angle is the thrust direction.
- **Load:** the gearmotor works below its maximum-efficiency torque on average and below the gearbox limit at peak.
- **Response** (time simulation, `tools/cyclo/steering_sim.py`): a 90° step reaches 90 % in 0.87 s at 6 V; holding current 0.08-0.21 A; final error at most 0.2°, inside the ±1.14° budget. A light anti-backlash torsion spring keeps the gears on one flank.

## 6.3 Speed governor

PI control on ESC telemetry, with the rotor inertia from the CAD (1.76 × 10⁻³ kg·m²). It holds 2495 rpm within 2.6-4.9 rpm for ±10 % rotor-torque steps, inside the ±10 rpm band; a watchdog trips at 2515 rpm.
