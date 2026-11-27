"""28-11-2026: fill_stage2_v21_3.py -> fill_stage2_v21_3b.py with the computed Fluent thrust at 2485 rpm (run A2_2485,
results/A2_2485_summary.json: 15.62 N 2D -> 14.84 N 3D). Power stays scaled until A2_2495. Original script untouched."""
import json
from pathlib import Path

T = Path(r"D:\CYCLOROTOR_CLAUDE\tools\tmp")
S = json.loads(Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results\A2_2485_summary.json").read_text())
t2 = S["T2D_N"]
t3 = 0.95 * t2
d = 100 * (t3 / 14.58 - 1)
src = (T / "fill_stage2_v21_3.py").read_text(encoding="utf-8")
R = [
    ('"Stage2_CycloProp_Report_VAYU_CRAFT_v21_3.docx"', '"Stage2_CycloProp_Report_VAYU_CRAFT_v21_3b.docx"'),
    ("The Fluent design point, scaled from 2480 to 2485 rpm, gives 14.57 N: 0.1 % from the design value.",
     "The Fluent design point re-run at 2485 rpm (28 Nov) gives %.2f N: %+.1f %% on the design value." % (t3, d)),
    ("Fluent 14.57 scaled to 2485 rpm", "Fluent %.2f computed at 2485 rpm" % t3),
    ("Fluent design point to be re-run at 2485 / 2495 rpm (same settings)",
     "Fluent design point re-run at 2485 rpm: %.2f N (%+.1f %%); 2495 rpm power run in progress" % (t3, d)),
    ("Stage 2: 2D CFD 15.27 N at 2480 rpm (Fluent, fine step) → 14.57 N in 3D at 2485 rpm",
     "Stage 2: 2D CFD %.2f N at 2485 rpm (Fluent, fine step, computed) → %.2f N in 3D" % (t2, t3)),
    ("Fluent F2ext with the fine step gives \"\n    \"15.27 N (2D) at 2480 rpm → 15.33 N at 2485 rpm → **14.57 N** at k_T 0.95, within 0.1 %.",
     "Fluent re-run at 2485 rpm (run A2_2485, fine step \"\n    \"0.5°, restarted from F2ext; last-revolution change %.2f %%): %.2f N (2D) → **%.2f N** at k_T 0.95, %+.1f %%."
     % (S["last_rev_change_pct"], t2, t3, d)),
    ("The Fluent design point is to be re-run at 2485 and 2495 rpm with the same settings to replace the scaled values.",
     "The Fluent design point was re-run at 2485 rpm (thrust, computed); the 2495 rpm run (power) replaces the scaled power."),
]
for old, new in R:
    assert src.count(old) == 1, old[:60]
    src = src.replace(old, new)
(T / "fill_stage2_v21_3b.py").write_text(src, encoding="utf-8")
print("2D %.3f N, 3D %.3f N, %+.2f %% vs 14.58" % (t2, t3, d))
