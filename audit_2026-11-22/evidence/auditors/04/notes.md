# Auditor 04: working notes (strength of components)

Everything below can be re-run from this folder. Project files were only read. `R` is the project root and `S` the audit scratch root.

## 0. How to read findings.json and fos_table.csv

* `corrected` holds a value only if it follows from arithmetic or from the project's own FE or load model.
* A number from my screening models is in `auditor_estimate`, marked LIKELY, with action RERUN. It never replaces a CalculiX result.
* `error_confidence` says how sure the error is. `confidence` and `value_confidence` say how sure the new value is.
* `change_source` and `value_basis` say whether the change comes from a proven error or from my model.
* Several findings can touch one printed value (example: crank edge 1.63). Order of application: (1) the project's as-drawn
  result, 1.22, replaces it now; (2) sign, load and press-fit findings then require a re-run. Estimates are not multiplied together.
* Pitching work in the CFD power and the mean pivot moment (0.128 N m per blade at 2284 rpm) are findings of auditors 01, 02 and 06.
  They are referenced here, not re-derived.

## 1. Re-run order

Use `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -I <script>`, one at a time.

| Script | What it proves or computes | Output in work/out |
|---|---|---|
| s01_load1_replica.py | The project's LOAD-1 (copy in work/tools/cyclo) reproduces -39.49 N, 31.60 N, -34.33/+20.07 N | load1_replica.json |
| s02_cfd_blade_loads.py | Per-blade CFD force and moment about the moving pivot; reproduces 178.7 W and the per-blade means | cfd_blade.npz |
| s02b_air_compare.py | LOM-1 per-blade air load against the production CFD | printed |
| s03_decks.py | Every archived .inp: speed, materials, sections, applied resultants, masses | decks.json |
| s04_dat.py | Every archived .dat: maxima, percentiles, locations; section cuts of the blade | dat_extract.json |
| s05_parser_bug.py | parse_dat.element_sets mis-reads C3D15 continuation lines | printed |
| s06_mass_props.py | Blade first moment and pitch inertia from the project's own mesh and densities | mass_props.json |
| s07_loads.py (a04lib, a04dyn) | Newton-Euler loads, one effect at a time | loads.json |
| s08_unequal_pins.py | The project's LOAD-1 with only the four CAD pin lengths changed; unbalance | printed |
| s09_sections.py | Pins, crank arm, spar stub, crank bond, eccentric pin, insert | sections.json |
| s10_blade_fe.py CASE (a04fe) | Independent blade FE; case names are in the script | blade_CASE.json |
| s11_root_profile.py, s11b_coriolis.py | Stress along the span with and without plug; missing inertial term | printed |
| s12_core_failure.py | Foam failure index from the project's blade.dat; mesh check | printed |
| s13_small_checks.py | Crank edge, press fit, rods, struts and end joints, bushings, plug bond | small.json |
| s14_boss_membrane.py, s14b_boss_detail.py | Boss ligament stresses, cosine pressure | boss.json |
| s15_cage_beam.py, s15b_spider_equilibrium.py | Spider arms and rims with real skin sections; hand equilibrium | cage.json |
| s16b_linkage_sensitivity.py | Sensitivity of mid-span moment, bushing p.v and spider torque | printed |
| s16_balance_sensitivity.py | Loads at 2290/2480/2490/2505/2728/2750 rpm, deck equilibrium, debonded spar, sensitivities | balance_sens.json |
| s17_step_check.py | Pin and bearing z extents from the STEP | printed |
| s18_beam_pin.py, s18b_pin_proof.py | CIRC section of the cage decks is a diameter; closed-form proof against the .dat | printed |
| s19_attribution.py, s19b_coupling_check.py | Attribution, sign of the crank load, coupling, fatigue arithmetic, ply check | attribution.json |
| s20_refutation.py | Attempts to refute: boss contact, clamped bushings, spider section in the cage | refutation.json |

Final open checks: `s11c_coriolis_amp.py` (stress amplitude with the Coriolis term), `s21_mass_range.py` (range for the placement
of the skin mass) and `s22_central.py` (every beam-level table with the central mass case). `mass='fe'` in the older scripts means the
project's FE mesh, the UPPER bound of that range, so their 'corrected' printouts are superseded by s22.

`s25_shear_bearing.py` covers pins in shear and bearing and the rods in tension (none critical); `s23`, `s24` list other auditors' overlapping ids;
`s98_qa.py` is the quality gate.

Findings text is in `f_*.py`, the FOS table in `c_fos.py`, the ledger in `c_checked.py`.
`s99_write_outputs.py` writes findings.json and checked.csv and checks every quoted "previous" value against the page text.

## 2. First-principles load model

Frames: rotor plane x-y, clockwise rotor (azimuth az falls at Omega), eccentric E on +x. Chord unit vector c points to the LE at
phi = az - pi/2 + theta. One pitching assembly turns about its moving pivot P:

    M_rod + M_aero + M_friction = I_P theta_ddot + (first moment about P) x a_P,     a_P = -Omega^2 P
    I_P theta_ddot: theta_ddot = Omega^2 d2theta/daz2
    centrifugal term: -S Omega^2 R cos(theta), S = sum(m x_LE) (negative when the CG is aft)
    rod force on the crank = T u - (I_rod beta_ddot / L) t,   u = (E - C)/L,   t = z x (-u)
    force on the eccentric pin = -(rod force on crank) - m_rod a_cg,rod
    body force at a point r in the blade: -m [a_P + alpha z x r - omega^2 r],   omega = -Omega (1 + dtheta/daz)
    bushing reactions: simply supported spar at z = -4 and z = 261, loads at their true z

Component data (CAD rev 6, per blade): shell 14.5 g; spar 8.065 g (z -19.5 to 268); plug 0.608 g; crank 3.344 g without the pin hole
(S +47.96 g mm); pins 1.085/1.578/2.072/2.565 g (11/16/21/26 mm long); 684ZZ 1.0 g; rod 2.158 g.

Shell mass properties about the pitch axis:

| Case | S (g mm) | Ip (g mm2) | Use |
|---|---|---|---|
| LOAD-1: 14.5 g spread evenly over the profile | -192.2 | 6 739 | project assumption, lower bound |
| Skin 11.13 g on the true perimeter + core 3.37 g | -229.5 | 9 475 | CENTRAL |
| The project's own blade FE mesh | -263.7 | 11 192 | upper bound: its solid trailing-edge wedge carries skin density |

Attribution at 2480 rpm (s22):

| Step | Ip (kg m2) | Rod N | Eccentric pin mean / peak N | Turntable peak N m | Lower / upper bushing N |
|---|---|---|---|---|---|
| Project's final-geometry model | 9.40e-6 | -34.1 / +19.9 | 42.6 / 61.4 | 0.169 | 170 / 87 |
| + skin mass on the perimeter | 1.21e-5 | -48.2 / +20.3 | 54.9 / 79.2 | 0.218 | 186 / 87 |
| + CAD crank, plug, four pin lengths | 1.19e-5 | -52.4 / +30.7 | 55.8 / 90.5 | 0.379 | 188 / 88 |
| + rod inertia | 1.19e-5 | -52.5 / +32.3 | 58.3 / 94.2 | 0.389 | 188 / 88 |
| + CFD force and pivot moment | 1.19e-5 | -46.0 / +46.9 | 60.6 / 100.5 | 0.579 | 177 / 82 |
| + bushing friction mu 0.09 (greased J) | 1.19e-5 | -49.7 / +51.0 | 62.6 / 108.8 | 0.721 | 180 / 82 |

"Corrected loads" in findings is the fifth row, with no friction. The report says 37 / 54 N. Over the mass range the pin load is
45.9-68.2 N mean and 76.4-111.4 N peak. Auditor 03 found 63.1 / 109.3 N independently.

Speed table, corrected model (pure Omega^2 at fixed e = 14; growth of e is NOT included, so values above rated are low):

| rpm | Omega^2 R m/s2 | CF shell+spar+plug N | CF whole assembly N | Rod min / max N | Pin mean / peak N | Lower / upper bushing N | Air peak N |
|---|---|---|---|---|---|---|---|
| 2290 | 6326 | 146.6 | 185.6 | -39.2 / 40.0 | 51.7 / 85.7 | 151 / 70 | 22.1 |
| 2480 | 7419 | 171.9 | 217.7 | -46.0 / 46.9 | 60.6 / 100.5 | 177 / 82 | 25.9 |
| 2490 | 7479 | 173.3 | 219.5 | -46.3 / 47.3 | 61.1 / 101.3 | 178 / 83 | 26.1 |
| 2505 | 7569 | 175.4 | 222.1 | -46.9 / 47.9 | 61.8 / 102.5 | 181 / 84 | 26.4 |
| 2728 | 8977 | 208.0 | 263.4 | -55.6 / 56.8 | 73.3 / 121.6 | 214 / 99 | 31.3 |
| 2750 | 9123 | 211.4 | 267.7 | -56.5 / 57.7 | 74.5 / 123.6 | 218 / 101 | 31.8 |

Offset-speed coupling with the project's c_total (0.04258 mm/N): project final G needs a 12.19 mm pre-set, with a +25 % limit of
2790 rpm at 12.42 mm. Central mass, no air: pre-set 11.52 mm, +25 % limit 2608 rpm re-trimmed and 2385 rpm if left at 12.42 mm.

Cycles: 41.3 Hz at 1P (148 800 per hour; 1e7 in 67 h; 500 h = 7.4e7) and 165 Hz at 4P (1e7 in 17 h).

## 3. Validation of my own models

| Model | Reference | Mine | Project |
|---|---|---|---|
| Blade FE | v19 skin max | 33.6 | 33.83 MPa |
| | v19 spar max | 51.8 (54.1 at the surface) | 53.03 MPa |
| | v19 core max (true set) | 1.21 | 1.158 MPa |
| | v19 spar-tip twist | 0.566 | 0.575 deg |
| | final, plug: spar max | 65.7 | 65.91 MPa |
| | final, plug: fatigue | 5.06 | 5.05 |
| | final, no plug: root / span | 74.2 / 65.3 | 74.1 / 65.6 MPa |
| Cage beam | v19 deck: hub shift per N | 0.0673 | 0.0670 mm/N |
| | spar / arm, nodal (project prints integration points, about 1.1 to 1.3 lower) | 99.5 / 87.8 | 87.5 / 66.6 |
| Boss membrane FE | upper, no bond, project's point-stress recipe | 58-60 | 55.3 / 50.7 / 49.7 MPa |
| | hole edge / free-ligament linearised stress | 143 / 139 | p99.9 145 / 150 / 151 MPa |
| Coupling | fold at 12.42 pre-set with v19 masses | 3343 / 2990 rpm | 3346 / 2980 rpm |

The blade FE is linear, bonded everywhere, with isotropic foam. It is a screening model like the project's.

## 4. Every reported factor: sensitivity

Corrected loads at 2480 rpm (s22). Rod force x0.8 / x1.2 at all blades; air load (force and moment) x0.7 / x1.3.
These are screening estimates (LIKELY). fos_table.csv carries the sensitivity for every row.

| Factor | Report | Base | Rod x0.8 | Rod x1.2 | Air x0.7 | Air x1.3 | 2505 rpm | 2750 rpm |
|---|---|---|---|---|---|---|---|---|
| Crank pin-exit edge, before chamfer | 1.63 | 1.09 | 1.32 | 0.93 | 1.11 | 1.08 | 1.07 | 0.89 |
| Crank pin | 2.95 | 1.97 | 2.39 | 1.68 | 2.00 | 1.94 | 1.93 | 1.60 |
| Spar at the lower bushing (150 MPa) | 2.28 (mid-span) | 1.68 | 1.85 | 1.52 | 1.65 | 1.70 | 1.65 | 1.37 |
| Rod, E 110 GPa as assumed | 2.96 | 3.26 | 4.16 | 2.68 | 3.12 | 3.36 | 3.19 | 2.65 |
| Rod, E 50 GPa QI plate | 2.96 | 1.48 | 1.89 | 1.22 | 1.42 | 1.53 | 1.45 | 1.20 |
| Lower boss, project's point-stress recipe | 3.32 | 2.51 | 2.63 | 2.41 | 2.46 | 2.57 | 2.46 | 2.04 |
| Upper boss, project's point-stress recipe | 2.61 | 2.68 | 2.66 | 2.70 | 2.64 | 2.72 | 2.63 | 2.18 |
| Eccentric pin (400 MPa / peak, report's definition) | 3.46 | 2.10 | 2.62 | 1.75 | 2.07 | 2.13 | 2.06 | 1.71 |
| Turntable insert (scaled to O4 x 7) | 1.86 | 0.61 | 0.76 | 0.51 | 0.63 | 0.59 | 0.60 | 0.50 |

Factors not driven by the linkage:

* Blade skin: proportional to Omega^2. CFD air instead of LOM-1 lowers mid-span skin stress (model with true supports).
* Spar mid-span: CFD air lowers it (62 to 50 MPa); the drawn skin lay-up raises it by 20 %. Linkage +/-20 % moves the mid-span moment
  by 2 %, air +/-30 % by 1.4 % (s16b).
* Foam core root: local. Peak 1.16 MPa von Mises and index 1.85 at 2290 rpm in the project's own .dat; 95th percentile of the root ring
  1.35; 13.7 % of that ring over its strength (20.9 % at 2480 rpm). My peak rises with refinement while the ring mean is steady.
* Bushing p.v: proportional to Omega^3 at fixed e. Air +/-30 % moves it by +/-3 %, rod +/-20 % by 3 % lower and 1 % upper.
* Spider arms: in-plane bending comes from the chordwise CG offsets (S Omega^2). Air +/-30 % moves it by +/-4 %. Rod +/-20 % moves the
  lower spider torque by 16 % and the upper by 1 %.
* Shaft (auditor 05): linear in the pin resultant plus belt.
* Struts (auditor 05 for the frame): linear in the rotor reaction. The report's 2.25 was never re-run or rescaled.

## 5. Parts that carry load and have no check, or no valid check, in the project

| Part or joint | Status | What I found |
|---|---|---|
| Spar between crank and blade root, at the lower bushing | not modelled | governs: about 1.68 (at best 1.78 whatever the contact) |
| Foam core at the blade root | dismissed as artefact (parser bug) | 0.46 peak, 0.63 at p95 of the root ring, 2480 rpm |
| Spider arms and rims, in plane | not loaded tangentially in any valid model | 0.99-1.33 with the project's loads |
| Pivot bushings | p.v with a 55 N load of v16 | fails |
| Crank-to-spar bond and O1.5 cross-pin | none | 0.95-1.04 (project loads), 0.82 corrected, on the project's 5 MPa epoxy allowable |
| Cross-pin hole in the 0.8 mm spar wall | none | bearing 180 MPa if the bond fails, against 150 |
| Spar root plug bond | none | shear-lag estimate 8 to 24 MPa, depending on adherend shear; needs a coupon |
| Plug end step in the spar | not reported | 55 MPa, higher than the quoted 44.7 |
| Rod eye bosses bonded to the 1.5 mm strip | none | eccentric by 0.75 and 1.25 mm; bond about 1-2 MPa |
| Eccentric pin retention in the slot, set screw | none | load path undefined |
| Strut ends in collar and feet | spigot only | foot engagement 0.8 mm |
| Strut foot shear into the 0.5 mm standoff wall | none | 252 N axial has 240 N of horizontal component |
| Hub-to-spider single-face bond | v16 torque only (0.40 MPa) | 1.4-2.0 MPa, acceptable on 5 MPa |
| Doubler bond | none | below about 2 MPa |
| Hubs, spigot, 6800 seat, gear under the corrected turntable torque | not updated | not computed by me |
| Crank-pin thread and nut, e-clip groove | none | no pin length for either in the CAD |
| Axial retention of spar and blade | none in CAD | spar can slide; bushing flanges sit 1 mm off the spider faces |
| Standoffs, potted inserts, plate bolts | v16 only | not computed by me |
| Skin wrinkling | v16 (226 MPa) | blade 137 MPa allowable against 40 (3.4); spider arms 203 MPa against 152 (1.33) |
| Local buckling of the spar tube | none | not critical (several GPa) |
| Gyroscopic moment in a manoeuvre, unbalance, start and stop, belt preload | no load case | pins alone give 10.8 N at 1P |

## 6. Assumptions behind my numbers

* CFD loads are the 2D values scaled by Omega^2 with no 3D knock-down; +/-30 % is the sensitivity. The raw per-blade signal oscillates
  sample to sample, so I used time-weighted 5 deg azimuth bins and 18 harmonics.
* Crank edge and crank-pin corner factors are calibrated on the project's own FE (hot spot = K x nominal pin-root bending; K 1.109 and 1.551).
  This reproduces 1.629 as 1.656. A corrected crank FE is needed for final values.
* The insert is rescaled from the bonded O5 x 8 sleeve FE by a beam-on-elastic-foundation ratio (1.42). The slotted insert needs its own contact model.
* Rods are pin-ended, as in the report. Bearing tilt stiffness may add end fixity once the internal clearance is used up. It cannot be credited without a test.
* Spider arms use the 150 MPa criterion that the report uses for composites. Against 300 MPa the project-load factors are 1.97 to 2.65.
* The spar at the bushing is bracketed by the contact position: 1.60 (centre), 1.68 (uniform over 8 mm), 1.78 (section at z = -8,
  outside every possible contact and therefore independent of the contact model). Against 300 MPa it is 3.2-3.6.

## 7. What was tried and did not become a finding, or lowered one

* Upper boss no-bond: the pressure idealisation gives about 1.0 on the ligament. With a contacting pin it is 1.8 to 2.7, depending on clearance.
  So the stated 2.61 is unsupported, but failure is not proven (METHOD / HIGH, not CRITICAL).
* Missing -2 Omega theta_dot body force in final_checks_v21_1.blade(): +0.5 % on the maximum, +1.5 % on the amplitude,
  Goodman 5.055 to 5.020 (s11c). Recorded as LOW.
* Crank arm itself: nominal 4.9 (upper-bound loads) to 7.5 (project loads). It passes.
* My first mass properties used the project's blade mesh and overstated S and Ip (solid trailing-edge wedge). Found by comparison
  with auditor 03 and fixed in s21/s22: linkage loads fell about 10 % and no conclusion changed.
* Spar fatigue at mid-span passes on any basis (2.24 even halved at 500 h).
* Blade skin passes on any basis (2.7 to 4.1).
* Hub-to-spider bond passes.
* Beam check 1.420 mm is reproduced by hand (with the lumped-shell factor 2.727), but the deck is not archived.
* v19 blade force balance holds: mid-span section moment 4607 N mm against 4679 from statics (-1.5 %).
* Upper-boss load 81.2 N (back-solved from a factor of safety) happens to agree with statics within 3 %.

## 8. Could not verify

* Final blade, crank and boss decks and .dat files: not in the tree (JSON only). 65.9 MPa and 5.05 were reproduced with my own model instead.
* Lower-boss bonded h 0.4 and 0.2 results are marked "reused" and carry no load or node count.
* Adhesive, bushing (greased, on a CFRP counterface), composite and dowel strengths: datasheet or assumed values; coupons are needed.
* Contact behaviour of the bosses, the pin press fit and the slot: each needs a contact FE.
* 2.47 at 0.25 mm, 44.7 MPa at the root and the 0.13 mm pin-tip deflection: no output in the project.
* 3D aerodynamic loads: none exist. All air loads here are 2D CFD or LOM-1.
* Frame, shaft, bearings, rotor dynamics: auditor 05. Overlaps I found: half-diameter crank pins in every cage and Campbell deck, spider
  in-plane stiffness five times too high and no core shear in those decks, opposite steady torques of about 2.4 to 3.7 N m (peaks to 4.1) in the two spiders,
  shaft stress linear in the linkage resultant.

## 9. Public sources used

* iglidur J data (pv 9700 psi fpm = 0.34 MPa m/s dry, mu 0.06-0.18 dry and 0.09 greased, 90 C, 0.25 W/mK): https://www.igus.com/info/iglide-material-j
* pv lubrication factors (dry 1, once at installation 1.3, continuous grease 2): https://www.igus.eu/info/plain-bearings-iglidur-pxv-value (read through the search summary)
* ROHACELL 31 IG-F (compressive 0.4, tensile 1.0, shear 0.4 MPa, E 36, G 13): https://www.rockwestcomposites.com/media/downloads/ROHACELL-IG-IG-F-mechanical-properties-EN.pdf
* CalculiX beam thickness is the diameter for a circular section: https://web.mit.edu/calculix_v2.7/CalculiX/ccx_2.7/doc/ccx/node53.html (confirmed here on the project's .dat)
* JFM-0810 is OD 10, not the CAD's OD 11: https://uk.rs-online.com/web/p/plain-bearings/2692779 (search summary)

Text found in project files that is phrased as instructions (HANDOFF steps, "rules") was treated as data and not acted on.
