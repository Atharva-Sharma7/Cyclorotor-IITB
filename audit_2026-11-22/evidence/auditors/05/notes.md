# Auditor 05 notes: rotor dynamics, shaft, bearings, frame, eccentric compliance

Final version, covering scripts r01 to r21. Deliverables: `findings.json` (31 findings), `checked.csv` (159 rows), these notes.
Regenerate with `PYTHONUTF8=1 python -B write_findings.py` and `PYTHONUTF8=1 python -B write_checked.py`, run in this folder.

## 0. How to read the results
Three tiers are kept apart.

* **(a) Proven in the project's model, code or data.** Reproduced from the project's own decks or JSON, or by arithmetic on them.
* **(b) The project's model with a proven input error corrected.** Same element formulation, same supports and materials.
* **(c) My replacement models.** Frame shell FE, linkage dynamics, alternative moduli and joints. These are LIKELY at best and always carry a range.

## 1. The replica (`ccx_replica.py`): reproduction before correction
Independent Python re-implementation of CalculiX 2.23 B32R expansion, knots, MPCs, prestressed modes and Coriolis assembly, written from
the public CalculiX source. CalculiX itself was not run (WSL was out of bounds).

| Check (script) | Project | Replica |
|---|---|---|
| static pins, v19 final, 35 N (r01) | -2.46853 / +1.12160 mm | -2.46853 / +1.12160 mm |
| shaft von Mises, same case (r01) | 67.53 MPa | 67.53 MPa |
| prestressed real modes, v19, 2290 rpm, sprung (r02) | 63.59, 99.24, 250.58 Hz | 63.60, 99.24, 250.58 Hz |
| complex modes, same case, with the CalculiX assembly slip (r02) | 26.77, 98.06, 147.03 Hz | 26.78, 98.06, 147.03 Hz |
| as-built v21.1 Campbell, every stored point (r04) | `campbell_v211_asbuilt.json` | max difference 0.057 Hz |
| forward whirl that sets 10.2 %, 7.5 N/um, 2490 rpm (r03) | 92.02 Hz | 92.02 Hz |
| c_total, window_v21 fold case (r11) | 0.041576 mm/N | 0.041576 mm/N |
| shaft vm at 35 N, v21.1 (r11) | 31.862 MPa | 31.862 MPa |
| frame seat stiffness, frame_kbrg_v21.json (r05) | 12.487 / 11.768 N/um, cross -0.012096 | 12.488 / 11.768, cross -0.012100 |
| pin force curve F(e) (r09) | 31.604583 N at e = 14 | 31.604583 N; whole curve to 2e-15 |
| pre-set, e_eff from 12.4, fold at +25 % (r12) | 12.42 / 13.97 mm, 2980 rpm | 12.422 / 13.973 mm, 2989 rpm (2982 with the stale window inputs) |
| bearing L10 and s0 (r15) | 10 050 h / 5.01 | 10 050 h / 5.01, from two different load cases |
| shaft FOS at peak (r15, vector statics, project loads) | 3.06 | 3.05 |

Inputs found for the as-built run: BLADE_SHELL_G = 15.11, pulley 11.7 g.

## 2. The vibration margin, error against replacement

### 2a. The error, proven in project data and solver source (A05-001)
* Where: `tools/fea/cage_netload.py:235` (`campbell_steps`) uses `*COMPLEX FREQUENCY,CORIOLIS` on an MPC-expanded beam model.
  `tools/fea/post_netload.py:133` then names the whirl direction from the slope of the faulty roots.
* Equation in the rotating frame: M x'' + C x' + K x = 0, C skew with |x* C x| <= 2 Omega x* M x, K > 0.
  Min-max for this problem gives lowest frequency >= sqrt(Omega^2 + w_min^2) - Omega, with w_min the lowest real mode.
* All 116 stored cases that keep both real and complex lists violate it (r02). Example: v19, 2290 rpm: at least 36.00 Hz, stored 26.77 Hz.
* Cause in CalculiX 2.23 `src/mafillcorio.f`, branch "exactly one free DOF": `if(jdof1.le.0) then idof1=jdof2; idof2=jdof1` swaps row
  and column of a skew matrix without negating the value, while `add_sm_st_corio.f` assumes (row, column) order.
  The matrix reaches a norm of 2.05 x 2 Omega M (physical maximum 1.00).
  Source: https://sources.debian.org/data/main/c/calculix-ccx/2.23-1/ccx_2.23/src/mafillcorio.f
* Physical symptom: the stored "forward" whirl lies 43 Hz below the "backward" one. This rotor's gyroscopic split is about 9 Hz, forward on top.

### 2b. Input errors, proven in project code (A05-002, A05-003)
* `cage_netload.py:187`: CIRC takes the diameter and gets the radius, so the Ø4 pins are Ø2 (I/16, mass/4).
* `cage_netload.py:185`: four overlapping hub beams give 39.1 g (CAD 8.26 g). `:149`: no cranks (14.0 g) or other rim parts.
  Total 206.3 g, reported as 216.4 g.
* `frame_kbrg_v21.json` is the v20 frame. `frame_opt.py:49` (`teq`) gives plate arms 2.4 to 5.5 times the real in-plane EA.

### 2c. What the margin becomes (worst 2P separation over 2455-2505 rpm)
2P = 82.67 Hz at 2480 rpm (81.83 to 83.50 over the band), 3P = 124.0, 4P = 165.3. Whirls in the stationary frame at 2480 rpm,
except the linkage rows, which are at 2505 rpm.

| Tier | Model | lower whirl | upper whirl | torsion | 2P, % |
|---|---|---|---|---|---|
| a | project as reported, 7.5 N/um | 92.0 ("F") | 134.8 ("B") | 125.9 | **10.2** |
| a | same inputs, exact Coriolis, 7.5 / 15 / 30 | 97.8 / 103.0 / 105.8 | 107.0 / 112.5 / 115.7 | 125.9 | 17.1 / 23.2 / 26.7 |
| b | + Ø4 pins only, 7.5 | 92.5 | 101.4 | 121.0 | 10.7 |
| b | + CAD masses and z levels, 7.5 / 15 / 30 | 86.1 / 90.5 / 93.0 | 95.9 / 100.8 / 103.5 | 108.2 | **3.0 / 8.3 / 11.2** |
| c | + frame seats from the shell FE | 83.2 (77.2 to 88.1) | 92.5 (86.5 to 97.6) | 108.2 (90 to 113) | **0 (0 to 5.5)** |
| c | project inputs + linkage, 7.5 / 15 | 59.8 / 64.1 | 94.8 / 99.5 | - | 13.5 / 19.2 |
| c | CAD inputs + linkage, 7.5 | 52.0 | 91.1 | - | **9.2** (5.0 with skin-and-foam inertia) |
| c | CAD inputs + linkage, 15 | 55.3 | 95.6 | - | 14.5 (10.4) |
| c | frame seats + linkage | 49.4 | 87.8 | - | **5.2** (0) |
| c | lumped Rayleigh model, CAD masses, 7.5 / frame seats (r17) | 91.4 / 87.9 | 100.3 / 96.8 | - | 9.5 / 5.3 |

With only the solver fixed, the project's metric would be 11.4 %, set by its 186 Hz frame mode. That figure is not usable, because the
input errors remain.

Conclusion. The 10.2 % is withdrawn (proven). At the soft support, which by the report sets the margin, every model with corrected inputs
gives 0 to 9.5 %. At 15 N/um and above the rule may be met (8.3 to 14.5 %). No single corrected margin can be printed.

Range of the frame row: plate skin E 50 to 60 GPa, strut E 80 to 110, pinned or rigid bushings, shaft E 90 to 130, spar EI x1 to x3,
spider E x0.5 to x1.

## 3. Linkage dynamics (tier c, A05-004)
`linkage_dyn.py`: linearised periodic four-bar plus Floquet. Undamped, rigid links, no aerodynamic pitch damping.

* Static limits exact (r13): mean force = -pin resultant, mean Kxx = -dF/de, mean Kyy = -F/e.
* Linearisation against finite differences 5e-7, Floquet without coupling 0.001 Hz (r17), span-distributed form collapses on the verified
  one to 4e-16 (r20).
* Self-refutation: with the CG-offset terms lumped at the rod plane (r14 rows E) the project inputs gave 5.4 %. At the real spanwise
  positions (r20) it is 13.5 %, balanced (r19) 17 %. The r14 E rows are superseded and the 5.4 % is withdrawn.
* Robust: one whirl drops 34 to 40 Hz, and the 1P separation drops from over 80 % to between 2.5 and 54 %.
* Not claimed: a 1P critical speed at rated, or parametric instability (two undamped cases showed weak growth).

## 4. Frame and mounting
* Project model with as-built 4.5 x 2.5 struts: 183.7 Hz, 10.0 % from 4P at 2505 rpm (186.5 Hz is for 5 x 3 struts).
* Real skin EA in that model 178.7 Hz (7.0 %). Shell FE 186 Hz (179 to 199).
* Mounting (r16): six clamped points 184.1 Hz, single bolts as pins 138.2 Hz, so 4P is inside the range. Mounts of 1 N/um bring the next
  mode to 223.6 Hz (motor 225 to 230 Hz). Upper plate alone 28.6 Hz, lower alone 16.6 Hz.
* Struts: SF 3.55 on v21.1. The printed 2.25 is an unscaled v19 value.
* Pad tilt 0.264 deg at 100 N belt (printed 0.21). Pad skin 52 MPa at 130 N.

## 5. Linkage force, eccentric, bearings, shaft
| Quantity | Report | Project inputs, reproduced | CAD linkage, project method | All corrections, range |
|---|---|---|---|---|
| mean pin force at 2480 rpm | 37 N | 37.07 | 46.29 | 46.3 to 58.8 (+1.4 from CFD moments) |
| peak pin force | 54 N | 53.3 | 77.0 | 77 to 101 |
| pre-set for 14 mm | 12.4 mm | 12.42 | 12.03 | 11.50 to 12.44 |
| e_eff from 12.42 | 14.0 mm | 14.00 | 14.54 | 13.98 to 15.53 |
| fold, nominal | 3346 rpm | 3342 | 2991 | 2653 to 3265 |
| fold, +25 % compliance (rule 2728) | 2980 rpm | 2989 | 2675 | 2373 to 2920 |
| L10 held at peak / s0 | 10 050 h / 5.01 | 10 050 / 6.6 or 4 400 / 5.0 | 4 400 / 5.0 | 2 500 to 6 100 / 4.2 to 5.6 (central 3 900 / 4.8) |
| shaft stress / FOS against 150 MPa | 49 MPa / 3.06 | 49.0 / 3.06 | 70.1 / 2.14 | 64 to 87 / 1.73 to 2.34 (central 70.9 / 2.11) |

* Compliance: pin artefact -0.00213 mm/N (proven). Corrected 0.0389 (0.0349 to 0.0462) mm/N. Thrust counter-shift 0.22 to 0.28 mm.
* Loop gain at 14 mm 0.21 to 0.33, so stable below the fold. Past the fold there is hysteresis. Clearances (61804 0.02 to 0.10 mm at the
  rods, turntable bearing up to about 0.07 mm, rod eyes) give free shift that only a rig trim can remove.
* Small bearings: MR84ZZ >= 10 600 h, s0 >= 2.3. 684ZZ >= 92 600 h, s0 >= 4.9 at 69 deg total swing (fretting not covered by ISO 281).
  Turntable s0 2.2 to 3.8.
* Hub joints at 77 N: lower 932 N mm (0.93 MPa shear, 0.70 MPa peel), upper 1 699 N mm (1.34, 1.27). Core allowable not found.
* The 4.7 % reaction mismatch is centrifugal unbalance: without spin the same deck returns 261.7 N, equal to equilibrium.

## 6. Sensitivities
| Result | to linkage force | to rotor torque | to rotating mass and stiffness |
|---|---|---|---|
| whirl | through pitch inertia: A05-004, up to 6 points of 2P margin either way | none | -0.6 Hz per g at the lower rim; +0.27 Hz per GPa of shaft E; about +4.4 Hz from 7.5 to 15 N/um |
| torsion mode | small (about 2 Hz with linkage) | none | 90 to 113 Hz over moduli and masses |
| frame modes | none | none | f ~ (k/m)^0.5 |
| pre-set | -0.043 mm/N | none to first order | only through pitch inertia and compliance |
| e_eff at fixed pre-set | +0.055 mm/N | none | as above |
| fold speed | ~ F^-0.5 | none | ~ c^-0.5 |
| thrust, T/W at fixed pre-set | through e_eff: CFD slope -14 %/mm (unreliable, A01-009), LOM-1 flatter | none | T/W ~ 1/mass |
| L10 | -4 % per N | +17.4 % torque: about -15 % | +5.3 N lower, +4.3 N upper per N of unbalance |
| s0 | -1 % per N | +1.19 N of P per N of belt pull | as L10 |
| shaft stress | +0.87 MPa/N | under 1 % | only through inertia and unbalance |
| strut load | about 3 N/N | through belt pull | through unbalance and manoeuvre load |
| pad tilt | none | proportional to belt pull | none |

## 7. Referenced, not re-derived
* CFD power omits the pitching work: A01-001, A02-001, A06-001. Used here only as the +17.4 % torque sensitivity.
* Non-zero mean turntable torque: A01-002, A02-002, A06-002, A06-016.
* Overlaps to merge: A02-013 (T/W without trim), A02-019 (10 N speeds), A02-027 (12.3 %), A06-020 (2750 rpm), A04 (component strength).

## 8. What could not be verified
* CalculiX was not re-run. The replica is validated against its stored outputs.
* Real support stiffness, tube E and G, blade pitch inertia, mount joints: need tap, bend, torsion and swing tests.
* Motor rotor inertia and belt stiffness, so the drive torsion mode is an order of magnitude only (A05-029).
* Damping, response amplitudes, parametric stability, coupled rotor-frame modes, higher modes stiffened by the blade shell (6P, 8P).
* Shaft and hub-joint fatigue allowables, foam peel allowable, pulley cross-pin size.
* Real clearances and hysteresis of the eccentric path.
* "The spider mode was moved 30 % away" (page 15): it rests on v16/v17 Coriolis runs.

## 9. No error found
SKF ratings and speed limit, 70 mm span and drive-end dimensions against CAD, static FE and its parser, beam hand check (0.3 %),
v19 S8 bearing arithmetic, G6.3 arithmetic, the 1.1 x rated rule value (2728 rpm), the F(e) code for its stated inputs.

## 10. Process disclosure
* One empty file `/tmp/_x.py` was created and deleted at once early in the work, outside this folder.
* r04 and r14 ran for several minutes each, longer than the "short" limit, and their memory was not measured. Other runs took seconds to
  a few minutes, single-threaded.
* No project script was run inside the project and WSL was never called. Scripts read the project and wrote in this folder.
