"""What would separate the modes? Model A at the band edges 2485 / 2505 rpm for a grid of bearing + frame stiffness
and CFRP tube shear modulus, plus two mass levers. Writes results/fix_study.json.
Targets (10 % in 2485-2505 rpm): a mode near 2P must be >= 1.1 x 83.50 = 91.85 Hz or <= 0.9 x 82.83 = 74.55 Hz;
near 3P >= 137.78 or <= 111.83 Hz; near 4P >= 183.70 or <= 149.10 Hz.
Usage: python -B fix_study.py
"""
import json
import math
from pathlib import Path

import numpy as np

import analyse as an
import build_v21_3 as b

HERE = Path(__file__).resolve().parent
TAU = 2 * math.pi


def modes_at(kw, G):
    m, info = b.build(h=5.0, G=G, **kw)
    m.assemble()
    m.prestress()
    rows = an.sweep(m, [2485.0, 2495.0, 2505.0], nb=120, bound=False)
    mg = an.margins(rows)
    return {k: dict(f=v["f2495"], band=v["f_band"], worst=min(v["sep"].values()),
                    order=min(v["sep"], key=v["sep"].get)) for k, v in mg.items() if v["f2495"] < 200}


if __name__ == "__main__":
    out = []
    for G in (5000.0, 9000.0, 15000.0, 42300.0):
        for k in (7.5, 15.0, 30.0, 60.0, 120.0):
            r = modes_at(dict(k_seat=k * 1000.0), G)
            wf = [v for n, v in r.items() if n.startswith("WF")]
            wf1 = min(wf, key=lambda v: v["f"]) if wf else None
            line = dict(G=G, k=k, modes=r)
            out.append(line)
            print("G %5.1f GPa  k %5.1f N/um  WF1 %6.2f Hz (band %.2f-%.2f)  | %s" % (
                G / 1000, k, wf1["f"], wf1["band"][0], wf1["band"][1],
                "  ".join("%s %.1f(%.1f%%%dP)" % (n, v["f"], v["worst"], v["order"]) for n, v in sorted(r.items(), key=lambda kv: kv[1]["f"]))), flush=True)
    for label, kw in (("blade 14.50 g", dict(blade="cad")), ("inner rings 0 g", dict(m_inner=0.0))):
        r = modes_at(dict(k_seat=7500.0, **kw), 5000.0)
        print("%-16s k 7.5 G 5: %s" % (label, "  ".join("%s %.1f" % (n, v["f"]) for n, v in sorted(r.items(), key=lambda kv: kv[1]["f"]))))
        out.append(dict(G=5000.0, k=7.5, label=label, modes=r))
    (HERE / "results" / "fix_study.json").write_text(json.dumps(out, indent=1))
