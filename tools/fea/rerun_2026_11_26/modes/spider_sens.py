"""Spider sandwich sensitivity for the cage modes near 3P / 4P (model A, 15 N/um, G 9 GPa, band speeds).
Core shear modulus x0.7 / x1.3 (the audit's +/-30 % range, r08_plate_shell.py) and skin modulus x1.2.
Writes results/spider_sens.json.  Usage: python -B spider_sens.py"""
import json
from pathlib import Path
import analyse as an
import build_v21_3 as b

HERE = Path(__file__).resolve().parent
base = dict(b.INPUTS)
out = {}
for label, ch in (("nominal", {}), ("core G x0.7", {"G_core": 19.0 * 0.7}), ("core G x1.3", {"G_core": 19.0 * 1.3}),
                  ("skin E x1.2", {"E_skin": 50000.0 * 1.2})):
    b.INPUTS.clear()
    b.INPUTS.update(base)
    for k, v in ch.items():
        b.INPUTS[k] = (v, base[k][1] + " (sensitivity)")
    m, info = b.build(h=5.0, G=9000.0, k_seat=15000.0)
    m.assemble()
    m.prestress()
    rows = an.sweep(m, [2485.0, 2495.0, 2505.0], nb=120, bound=False)
    mg = an.margins(rows)
    out[label] = {n: dict(f=v["f2495"], worst=min(v["sep"].values()), order=min(v["sep"], key=v["sep"].get))
                  for n, v in mg.items() if v["f2495"] < 200}
    print("%-12s %s" % (label, "  ".join("%s %.1f(%.1f%%%dP)" % (n, d["f"], d["worst"], d["order"])
                                         for n, d in sorted(out[label].items(), key=lambda kv: kv[1]["f"]))), flush=True)
b.INPUTS.clear()
b.INPUTS.update(base)
(HERE / "results" / "spider_sens.json").write_text(json.dumps(out, indent=1))
