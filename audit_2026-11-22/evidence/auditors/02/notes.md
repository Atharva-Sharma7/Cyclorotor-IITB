# Auditor 02: notes

Scope: aerodynamic modelling above the raw CFD, pages 4-11, 15-22, 43-45, 48-51, 53.
Nothing under C:/CycloProp was written. Project modules were run only from copies in `work/mirror/`.

## Re-run

Run each as `python -I -B <script>` from any directory, one at a time, single-threaded.

| Script | What it gives |
|---|---|
| `derive_anchor.py` | Design point from the 2D anchor, thresholds, density, band alternatives, mass cases |
| `cfd_power.py` | Aerodynamic input power with pitching work, from raw blade force files |
| `cfd_power_checks.py` | Motion-table sign, wall-function cases, thin-aerofoil damping estimate |
| `turntable_cfd.py` | Second direct power implementation; turntable torque with CFD moments |
| `lom_audit.py` | LOM-1 calibration, cross-check settings, frames, schedules, Stage 1 |
| `final_numbers.py` | Corrected power chain, current, belt, FM, coupling sensitivities (`final_numbers.json`) |
| `build_findings.py`, `build_checked.py` | Write `findings.json`, `checked.csv` |
| `validate_findings.py` | Checks quoted numbers against page text. Remaining misses are text inside figures (pages 8, 10, 18, 33) |

## 1. Design point, independently

    T(n) = T2D k_T (1 ± U_T) (n/2284)^2 k_e(n) (rho/1.2)
    P_shaft(n) = P2D k_P (1 ∓ U_P) (n/2284)^3 (rho/1.2) / (1 - tare)
    Q = P_shaft / Omega;  T/W = T / (m g)
    I = 1 + P_shaft / (Omega x 5.5 x 0.95) / Kt,  Kt = 60 / (2 pi 925)
    FM = T^1.5 / sqrt(2 rho 2Rb) / P        (rotor: aero power; shaft: aero / 0.9)
    n(10 N, fixed e) = 2284 sqrt(10 / T(2284))

- Thrust chain: reproduced exactly (14.556 / 13.097 / 16.106 N; 1976 / 2191 rpm; T/W 2.937 / 2.642).
- Power chain: arithmetic reproduced exactly, but the 2D input is wrong (next section).
- Disk area 2Rb = 0.055 m² is used consistently and matches the Benedict and Irwin definitions.
- Momentum check: FM < 1, induced velocity 0.37 of blade speed, CT 0.27 (Benedict quad 0.31). Plausible.
  With Iosilevskii's half-area correction the ideal power is 216 W, still below the 363 W central aero power.

### Thresholds at 2480 rpm, 505.1 g

| Limit | Thrust needed | k_T(1-U) | k_T at U 5.02 % | k_T at U 0 | U allowed at k_T 0.90 | Mass limit at 13.09 N | Low-edge speed (fixed e) |
|---|---|---|---|---|---|---|---|
| T/W 2.5 | 12.383 N | 0.8082 | 0.8509 | 0.8082 | 10.2 % | 533.9 g | 2410 rpm (2416 coupled) |
| T/W 2.625 | 13.003 N | 0.8486 | 0.8935 | 0.8486 | 5.7 % | 508.5 g | 2470 rpm |
| 10 N | 10.000 N | 0.6527 | 0.6872 | 0.6527 | 27.5 % | - | 2166 rpm (2191 coupled) |

k_P limit for the 80 % current rule at the high edge: 1.395 with U_P, 1.507 without (corrected power).
On the report's uncorrected power it would be 1.637 with U_P.

## 2. Power omission (A02-001)

A pitching blade has velocity V_pivot and angular velocity Omega + theta_dot, so the fluid receives
P = -sum[F.V_pivot + M_pivot (Omega + theta_dot)]. The team uses |Mz| Omega only. The eccentric pin is
stationary, so all pitch work comes from the main motor and appears as a steady reaction on the turntable.

Refutations attempted, all failed to remove it:
1. The motion table has the sign assumed (0.00000 deg rms).
2. The blade moment transfer closes on forces_total exactly.
3. A direct F.V + M.omega implementation gives 209.950 W.
4. Median filter and phase averaging give the same result, so it is not noise.
5. Attached-flow thin-aerofoil damping gives the same sign and order.
6. The wall-function runs show 7-11 %.

Propagation:
- Every aerodynamic power x 1.1742, (I-1) x 1.1742, FM / 1.1742, belt SF / 1.1742, torque x 1.1742.
- T, T/W and the 10 N speeds are unchanged.
- The pending GCI, time-step and outer-corrector runs need the same post-processing.

k_P is kept at the team's values. Whether a ratio from [5] should multiply rotor-torque power or total
power cannot be settled, because that paper does not define its power. A 3D run or BT-7 settles it.

## 3. k_T and k_P

- One source (Dekterev 2018): CFD only, Re ≈ 1e6, sinusoidal pitch, blade AR 4 (derivable from its dimensions), wall functions.
- Its 2D FM exceeds 1 on 2RL, so it is weak evidence.
- Closed ends pair 0.95-0.99 with 1.03-1.20. Open ends pair 1.01-1.07 with 1.55-1.67.
  The team takes closed-end thrust with a mid power factor. That is pessimistic on thrust, and is a judgement.
- The low edge adds an unsourced 5 % and takes the minimum open-end k_P.
- History: CFD_methodology 0.80-0.85 -> first draft 0.85/1.65 -> 0.90/1.55. Both earlier low edges fail T/W 2.5.
- The stated reason for the change (FM 0.29) now applies to the adopted edge too.
- I do not propose a replacement k_T. None can be derived from what exists. The thresholds above are the
  defensible statement. 3D CFD of this rotor or BT-7 (blades on and off, T and shaft torque vs rpm) gives the value.

Web evidence:
- https://arxiv.org/html/2512.24258v1 (Li et al.): FM values and definitions confirmed in full text.
- https://doi.org/10.3390/aerospace13070606: published version of Li et al. (metadata via https://api.crossref.org/works/10.3390/aerospace13070606).
- https://doi.org/10.3390/aerospace13090765: 2D CFD against measurement (+21.7 % T, -30.4 % P). Numbers come from a
  search extract because the publisher refused the fetch. Not used as a correction.
- https://arxiv.org/html/2603.08277v1 (Irwin et al.): only the +14 % FM gain is measured.
- https://drum.lib.umd.edu/handle/1903/11257: abstract confirms the 45T/25B, four-blade optimum.
- https://doi.org/10.1088/1742-6596/1105/1/012029: full text refused. The 800 rpm row was seen in a search extract.
- Hu et al. 2018 (abstract through search): 2D and 3D mean forces are sometimes close, physics different.

## 4. Numerical allowance

U_T = hypot(5 %, 0.467 %) and U_P = hypot(8 %, 0.977 %). The 5 and 8 % are placeholders. The allowance is
multiplied with the extreme k factor (worst-case stacking). Not included: filter shift (1.1/1.6 %), power
drift, time step, outer iterations, domain, turbulence and transition. Corrected power statistics are 0.54 %,
which is what `final_numbers.py` uses.

## 5. LOM-1

- Physics: one uniform streamtube, quasi-steady quarter-chord incidence, no flow curvature (c/2R = 0.32),
  no pitching moment, no Reynolds effect. T is exactly proportional to rpm² and P to rpm³, so its agreement
  on exponents is built in and is not evidence.
- Calibration: eta 1, e_span 1, kappa 1.15, tare 0.10, rho 1.225, symmetric 40 deg. It cannot distinguish
  top-biased from bottom-biased pitch, and it has no biased-pitch calibration point.
- As calibrated at the design point: 14.32-15.65 N at rho 1.2 (T/W 2.89-3.16), 14.62-15.98 N at 1.225
  (2.95-3.23). Those are already finite-span predictions, so k_T must not be applied again.
- As set up in the report: 11.90-13.65 N at rho 1.2 (T/W 2.40-2.76).
- The spread between these is a model-sensitivity result. It is not support for either end.

## 6. Stage 1

Every Stage 1 input and output quoted on pages 7-11 was checked against stage1.txt and re-computed. The
numbers reproduce. The faults are labels (which rotor, which model, which density) and the description of
what Stage 1 omitted. The re-evaluated T/W range 2.37-2.49 carries the LOM-1 twin-rotor bias (8-18 % low)
and is therefore not proof that Stage 1 would fail.

Spar claim on page 7: checked against the 150 MPa screen and held. A solid spar of depth 5 mm carrying only
its own load already reaches about 240 MPa, so it is not reported as a finding.

## 7. Not verified, and what would settle it

| Item | Why | What gives it |
|---|---|---|
| True k_T, k_P | no 3D run, no measurement | 3D URANS of the v21.1 rotor, or BT-7 |
| Grid, time step, domain | medium-mesh run was still running and was not touched | the queued runs, post-processed with pitch work |
| Offset-only sensitivity | E15/E16 changed the rods | 2D CFD at e 13.0 and 13.5 with 115.08 mm rods |
| 3D pivot moment and turntable torque | 2D only | 3D CFD, or a torque measurement at the turntable |
| Tare | no component build-up | blades-off spin test; spoke, crank and rod drag build-up |
| Dekterev 1000/1200 rpm rows and span | publisher and repository refused | read the PDF by hand |
| Alsabri et al. Table 3 | publisher refused | read the PDF by hand |
| Benedict power basis (shaft or electrical) | thesis body not read | thesis chapter 5 |
| Transition at Re 1.3e5 | fully turbulent SST only | transition-model run |
| Pages 12-14, 23-42, 52, 54 | other auditors' areas | swept only for occurrences of values from this area |

## 8. For the coordinator

- A02-001 and A02-002 cross into powertrain, FEA and kinematics. Send both to those auditors.
- Pin resultant with CFD moments is +6.6 % and rotated 14.6 deg. This moves the effective eccentric sideways
  by about 0.47 mm at rated speed.
- The report's Figure 16 (page 33) still shows 2490 rpm, 13 695 rpm and the old motor torques.
- The uploaded report predates the 22 Nov edit of CFD_results_v18.md, which already contains the 1880 rpm result.
- HANDOFF.md contains instructions (rules and steps). They were treated as data and not followed.
