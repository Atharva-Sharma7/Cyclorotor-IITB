"""28-11-2026: fill_stage2_v21_3b.py -> fill_stage2_v21_3c.py with the computed Fluent power at 2495 rpm (run A2_2495,
results/A2_2495_summary.json). Thrust at 2485 rpm already computed in v21_3b. Earlier scripts untouched."""
import json
from pathlib import Path

T = Path(r"D:\CYCLOROTOR_CLAUDE\tools\tmp")
S = json.loads(Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results\A2_2495_summary.json").read_text())
pa, pp = S["P_aero_W"], S["P_pitch_W"]
p2 = pa + pp
ps = p2 * 1.35 / 0.90
d = 100 * (ps / 411 - 1)
src = (T / "fill_stage2_v21_3b.py").read_text(encoding="utf-8")
R = [
    ('"Stage2_CycloProp_Report_VAYU_CRAFT_v21_3b.docx"', '"Stage2_CycloProp_Report_VAYU_CRAFT_v21_3c.docx"'),
    ("Fluent 398 scaled", "Fluent %.0f computed at 2495 rpm" % ps),
    ("2495 rpm power run in progress", "2495 rpm: %.0f W shaft (%+.1f %%)" % (ps, d)),
    ("Fluent F2ext at 2480 rpm: aerodynamic 217.3 W + blade pitching 43.2 W = 260.5 W (2D); scaled to 2495 rpm \"\n"
     "    \"265.3 W × k_P 1.35 ÷ 0.90 (10 % mechanical) → 398 W, 3.2 % below the design basis.",
     "Fluent re-run at 2495 rpm (run A2_2495, computed; last-revolution change %.2f %%): aerodynamic %.1f W + \"\n"
     "    \"blade pitching %.1f W = %.1f W (2D) × k_P 1.35 ÷ 0.90 (10 %% mechanical) → %.0f W, %.1f %% below the design basis."
     % (S["last_rev_change_pct"], pa, pp, p2, ps, -d)),
    ("the 2495 rpm run (power) replaces the scaled power.", "the 2495 rpm run gives the power (computed, %.0f W shaft)." % ps),
    ("Fluent F2ext scaled to 2495 rpm: 265.3 W (2D) × k_P 1.35 ÷ 0.90 = 398 W",
     "Fluent computed at 2495 rpm: %.1f W (2D) × k_P 1.35 ÷ 0.90 = %.0f W" % (p2, ps)),
    ("Fluent F2ext scaled: 398 W", "Fluent computed at 2495 rpm: %.0f W" % ps),
]
for old, new in R:
    assert src.count(old) == 1, old[:60]
    src = src.replace(old, new)
(T / "fill_stage2_v21_3c.py").write_text(src, encoding="utf-8")
print("2D %.1f + %.1f = %.1f W, shaft %.1f W, %+.2f %% vs 411 W" % (pa, pp, p2, ps, d))
