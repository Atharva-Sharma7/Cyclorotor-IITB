"""Post-processing of the prepared compliance decks (run only after run_decks.sh has produced the .dat files).
Reads the NODE PRINT block 'displacements ... for set NPINS' of the static step of each deck (first block, before
any eigen output), averages ux over the four crank-pin load nodes, and forms c_cage = -(u(35) - u(0)) / 35 mm/N.
Then c_total = c_cage + 0.008 (frame, window_v21.py) + 0.001 (struts) + 0.00017 (eccentric pin, limit_speed.py),
compared with the superposition values in ../limit_speed.json.
Parser check: on tools/fea/runs/netload/st_S50_F35_B100_k15000_2290_v19f.dat it must return the stored
netload_final.json 'pins' x value of that job.
Usage: python -P -E -B post_decks.py [--check]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FEA = HERE.parents[2]
NUM = r"[-+]?\d*\.?\d+(?:[EeDd][-+]?\d+)?"


def pins_ux(dat: Path):
    vals, on = [], False
    for line in dat.read_text(errors="replace").splitlines():
        s = line.strip().lower()
        if s.startswith("e i g e n"):
            break
        if s.startswith("displacements") and "set npins" in s:
            on, vals = True, []
            continue
        if on:
            p = line.split()
            if len(p) == 4 and re.fullmatch(r"\d+", p[0]):
                vals.append(float(p[1].replace("D", "E")))
            elif vals:
                break
    if len(vals) != 4:
        raise ValueError("expected 4 pin nodes in %s, got %d" % (dat, len(vals)))
    return sum(vals) / 4.0


def check():
    job = "st_S50_F35_B100_k15000_2290_v19f"
    u = pins_ux(FEA / "runs" / "netload" / (job + ".dat"))
    stored = next(r for r in json.loads((FEA / "runs" / "netload" / "netload_final.json").read_text())["static"]
                  if r["job"] == job)["pins"][0]
    print("parser check: %.6e from .dat vs %.6e stored -> %s" % (u, stored, "PASS" if abs(u - stored) < 1e-9 else "FAIL"))


def main():
    if "--check" in sys.argv:
        check()
        return
    ref = json.loads((HERE.parent / "limit_speed.json").read_text())["compliance"]
    out = {}
    for tag, k in (("k7500", "7.5"), ("k15000", "15.0"), ("k30000", "30.0"), ("rigid", None)):
        u0 = pins_ux(HERE / ("v213_S70_F0_%s.dat" % tag))
        u35 = pins_ux(HERE / ("v213_S70_F35_%s.dat" % tag))
        c = -(u35 - u0) / 35.0
        tot = c + 0.008 + 0.001 + ref["C_ECC_PIN"]
        out[tag] = dict(c_cage=c, c_total=tot, superposition=ref["cases"].get(k) if k else None)
        print(tag, out[tag])
    (HERE / "post_decks.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
