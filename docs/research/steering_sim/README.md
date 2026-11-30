# Steering actuator and speed governor: time simulation (CAD v21.3)

27 Nov 2026; re-run on 30 Nov with the rotor torque of the final design point (421 / 600 W). Script: `tools/cyclo/steering_sim.py` (about 8 s to run). Data: `results.json`. Figures: `steering_steps.png`, `governor.png`.

These are model predictions. No hardware exists, and nothing here was measured. This answers roadmap §12-13: the actuator is judged on its torque-speed line with the real load waveform, not on one peak value, and the 102 °/s slew used earlier is replaced.

## Model

**Gearmotor:** Pololu #5200, 380:1, HPCB 6 V. Linear DC model at the gearbox output, fitted to Pololu's data (85 rpm / 0.15 A no-load, 5.0 kg·cm / 1.5 A stall).
- It reproduces Pololu's maximum-efficiency point: 0.42 A and 68 rpm, against Pololu's 0.40 A and 68 rpm.
- Running friction comes from the no-load current.
- Static friction holds the gearmotor when the net torque is below that friction.

**Gear:** 15T/68T, 4.53:1, efficiency 0.85. Losses are applied according to the power direction.

**Encoder:** 12 counts per motor revolution, which is 0.0175° at the turntable. Control runs at 1 kHz: a PD position law with the output saturating at the supply voltage.
- The gains (kp 4 V/°, kd 0.02 V·s/°) were picked as the fastest 1° settle with less than 0.5° overshoot, for the worst case (90° against the friction load, 6 V).
- The same gains are used for every other case.

**Load:** the turntable torque from the 26 Nov load set (`tools/fea/rerun_2026_11_26/loads/LOADS.md`, 2505 rpm, 16.13 g blade), applied as a mean plus a 4P sine.

| Case | Turntable torque |
|---|---|
| With pivot friction μ 0.09 | −0.304 ± 0.303 N·m |
| Without friction | −0.157 ± 0.297 N·m |
| Rotor stopped | 0 |

Negative means the load pushes the turntable clockwise, so a + (counter-clockwise) step works against it.

**Not published, so swept:**
- the micro-motor rotor inertia: 0.02 / 0.05 / 0.10 g·cm², reflected through 379:1 and 4.53:1;
- the supply voltage: 6.0 and 5.0 V.

**Governor:**
- Rotor inertia 1.76 × 10⁻³ kg·m², from the AutoCAD v21.3 rotating solids at their densities, plus an estimate for the V2812 bell.
- V2812 KV925 (Kt = Ke = 0.01032 N·m/A, no-load 1.16 A), 5.5:1 belt at 0.95.
- Rotor torque 1.611 N·m central and 2.296 N·m at the high-power edge (421 / 600 W at 2495 rpm).
- PI on eRPM telemetry at 1 kHz with a 2 ms delay.
- The motor + ESC + wiring resistance is not published, so it is swept: 0.05 / 0.10 / 0.17 Ω.

## Results

### Actuator torque: compare the mean and the peak against the right ratings

The 4P ripple is at 167 Hz. The gearmotor's reflected inertia turns that into a turntable angle ripple of only 0.0005-0.0027°. So the motor current follows the mean load, while the gear teeth carry the peak.

| Load case | Mean at gearmotor | vs max-efficiency 1.0 kg·cm | Peak at gearmotor | vs gearbox limit 2.5 kg·cm | Torque keeps one sign? |
|---|---|---|---|---|---|
| μ 0.09 | 0.80 kg·cm | **1.24×** | 1.61 kg·cm | **1.56×** | yes (−0.607 to −0.001 N·m) |
| μ 0 | 0.42 kg·cm | **2.41×** | 1.20 kg·cm | **2.08×** | **no** (−0.454 to +0.140 N·m) |

- **Against the team's 2× rule.** The rule is met on the mean only without pivot friction. With friction it is 1.24×, which is better than the 0.67× from comparing the peak against the maximum-efficiency torque, but still below 2×. The report should state both numbers and say which rating each one is checked against.
- **Holding current**, over all supplies and inertias: 0.08-0.21 A with the friction load, and 0.02-0.13 A without it. That is half the maximum-efficiency current or less, so holding a direction continuously is not a thermal problem.
- **Backlash.** With friction the gear stays on one flank. Without friction the load torque changes sign 4 times per rotor turn (167 Hz), so the gear mesh and gearbox backlash would rattle. Two ways to deal with it:
  - a light anti-backlash bias, for example a torsion spring on the turntable giving about 0.15-0.2 N·m clockwise;
  - or measure the rattle in BT-8 before deciding.

### Steering steps (rotor at 2505 rpm)

Times are for 0.05 g·cm²; the inertia sweep changes them by less than 0.02 s.

| Step | Load | t to 90 % at 6 V | Settled to 1° at 6 V | t to 90 % at 5 V | Final error |
|---|---|---|---|---|---|
| +90° (against the load) | μ 0.09 | **0.87 s** | 0.96 s | 1.11 s | −0.17° |
| −90° (with the load) | μ 0.09 | 0.66 s | 0.72 s | 0.79 s | −0.16° |
| +90° | μ 0 | 0.80 s | 0.88 s | 1.00 s | −0.08° |
| +90° | rotor stopped | 0.73 s | 0.81 s | 0.90 s | 0.03° |
| +180° | μ 0.09 | 1.73 s | 1.91 s | 2.22 s | −0.17° |
| −180° | μ 0.09 | 1.30 s | 1.44 s | 1.56 s | −0.17° |

- **The 1.0 s target for 90 % of a 90° step is met at 6 V in every case** (worst 0.87 s, against the load with friction). The loaded slew is about 95 °/s against the load, compared with the 79-91 °/s estimated on 25 Nov.
- **At 5 V it is missed** (1.11 s). So the DRV8838 needs a regulated 6.0 V supply, not an unregulated 5 V rail.
- **Overshoot** is below 0.2° at 0.05 g·cm² and up to 0.74° at 0.10 g·cm². Tune the gains on the real gearmotor in BT-8.
- **Final error:** the proportional law leaves at most 0.2° in every case, against a direction budget of ±1.14°. A small integral term would remove it.
- **Current at start-up.** The current reaches the stall value, 1.5 A, for a few milliseconds while the motor starts from rest. That is the motor accelerating its own rotor, not output torque. A duty ramp of about 20 ms in the firmware removes the spikes.

### Governor (2495 rpm set point, ±10 rpm band)

**±10 % rotor-torque step at 22.2 V:** the largest speed deviation is 2.6 / 3.4 / 4.9 rpm for R 0.05 / 0.10 / 0.17 Ω. The ±10 rpm band holds. The throttle does not saturate.

**Steady throttle needed** (the motor current is 31.0 A central, 43.7 A at the high-power edge, independent of R):

| R (Ω) | 25.2 V central / high | 22.2 V central / high | 21.0 V central / high |
|---|---|---|---|
| 0.05 | 65 / 68 % | 74 / 77 % | 78 / 81 % |
| 0.10 | 71 / 76 % | 81 / 87 % | 85 / **91 %** |
| 0.17 | 80 / 88 % | **91 / 100 %** | **96 / 106 %** |

- The 85 % throttle rule late in the pack holds only if the total resistance is about 0.10 Ω or less.
- At 0.17 Ω and the high-power edge, the motor cannot hold 2495 rpm late in the pack.
- The resistance is what BT-11 must measure, along with the temperature. Until then the report keeps the audit's "93-96 % late in the pack" as the conservative value.

## What this changes in the report

- **Section 6, actuator:**
  - state the mean-torque margin (1.24× with friction, 2.41× without) against the maximum-efficiency torque, and the peak against the gearbox limit (1.56×);
  - replace "the 1.0 s target is not met on paper" with "met at 6 V: 0.87 s, simulated; BT-8 confirms";
  - specify a regulated 6.0 V gearmotor supply.
- **Section 6, control:** add the two figures and the step table. Add the backlash finding and the anti-backlash bias as an option.
- **Section 8:** add the throttle-against-resistance table, with R named as the quantity BT-11 measures.
