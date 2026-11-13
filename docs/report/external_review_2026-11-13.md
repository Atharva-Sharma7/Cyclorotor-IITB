# External judge-style review (13 Nov 2026)

The reviewer was an outside AI assistant (ChatGPT). It read the 09:20 report build and package v1 and scored them **73/100**. Most points were addressed afterwards (see HANDOFF.md §1 and §6). Keep this file for viva preparation.

## Section scores
| Section | Score |
|---|---|
| 1 Executive summary | 4/5 |
| 2 Stage 1 evolution | 7/8 |
| 3 Requirements & architecture | 6/7 |
| 4 Integrated methodology | 6/8 |
| 5 Aerodynamics & CAE | 12/18 |
| 6 Kinematics & control | 9/12 |
| 7 Structures & CAE | 10/14 |
| 8 Powertrain & electronics | 5/8 |
| 9 Manufacturing & assembly | 6/8 |
| 10 Build-ready package | 5/7 |
| 11 References & integrity | 3/5 |

## The eight points it raised, and what we did

1. **The low-edge thrust is conditional, not a proven lower bound.** It is now worded as "the lower edge of the modelled band", with the evidence for the 3D factors and the specific things that could make the rotor perform worse (CFD_results_v18 §4–5).
2. **The LOM-1 cross-check was presented too positively.** LOM-1 under-predicts thrust by 9–21 % and over-predicts power by 38–78 %. A model-roles table now says which model is trusted for which output (CFD_template_tables §3a).
3. **Numerical convergence isn't closed.** The odd–even force oscillation is explained and shown to have zero mean. The GCI, time-step and outer-corrector runs are planned (HANDOFF §4, step 1). Verification and validation are labelled separately.
4. **Structural margins are thin and were scaled.** All values were re-run on the final geometry at 2480 rpm: spar 2.28 (with root plug), crank arm ≥ 4.2, vibration 10.2 %. The Figure 12 criteria (150 vs 300 MPa) are explained in its caption.
5. **The motor's continuous rating is unproven.** It is stated as "selected; continuous rating to be confirmed by BT-11", with a fallback ladder (shroud, then rpm cap, then V3115) that is presented as a plan, not as closure. The actuator moved to #5200 for a 2.1× margin on Pololu's max-efficiency point.
6. **Ideal vectoring symmetry isn't physical accuracy.** A physical error budget was added: ±1.14° RSS calibrated. The ±5° bandwidth is labelled small-amplitude, and large-angle step times were added.
7. **The speed-thrust curve ignored compliance.** A coupled offset–speed curve was added (figure s6). Compliance uncertainty led to the adjustable eccentric stop and the build trim.
8. **Consistency pass.** Done:
   - Stage 1 report added to the package;
   - scripts run from a clean extract;
   - superseded documents bannered;
   - T/W generated once from design_point.json;
   - the TOC refreshed.

The reviewer's guidance: keep one final configuration and one open-items list, and test the exact release zip. A revised submission earns its score only through completed evidence.
