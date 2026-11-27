# Old moment and power values are wrong in these files

Found 22 Nov 2026: Fluent's moment reports are coefficients, and `post_cyclo.py` read them as N m.
True value = reported value x 0.6125 (before span scaling). Forces and thrust were never affected.

**Still contain wrong torque, power, FM and pivot moments (kept, not deleted):**

- `F0_cyclo_forces.csv`, `F0_summary.json` (smoke test)
- `F2partial_cyclo_forces.csv`, `F2partial_summary.json`, `F2partial_plots.png`, `F2partial_behaviour.png` (test of the plot scripts)

**Corrected:** `F2_cyclo_forces.csv`, `F2_summary.json`, `F2_plots.png`, `F2_behaviour.png`, and everything in `..\runs\`.
Use `..\runs\` for reporting. Evidence: `..\case_post\F2_audit.trn`.
