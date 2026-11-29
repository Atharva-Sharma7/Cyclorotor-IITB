"""Build the result tables for README.md from results/*.json (no hand-copied numbers). Writes results/summary.md.
Usage: python -B summary.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE / "results"
CASES = ["K4.1", "K7.5", "K15", "K30", "Faud"]
CLAB = {"K4.1": "4.1", "K7.5": "7.5", "K15": "15", "K30": "30", "Faud": "audit seats"}
NAMES = {"T0": "torsion (ND 0)", "WB": "whirl backward", "WF": "whirl forward", "A0": "axial / umbrella (ND 0)",
         "R0": "radial (ND 0)", "D2": "ND 2 (rotating frame)"}


def load(tag):
    f = R / ("%s.json" % tag)
    return json.loads(f.read_text()) if f.exists() else None


def mode_rows(res, fmax=200.0):
    out = []
    for n, d in res["margins"].items():
        if d["f2495"] > fmax:
            continue
        s = d["sep"]
        k = min(s, key=lambda x: s[x])
        out.append((d["f2495"], n, d, s, k))
    return sorted(out)


def fmt_case(prefix, case, G):
    res = load("%s%s_G%d" % (prefix, case, G))
    if res is None:
        return []
    lines = []
    for f, n, d, s, k in mode_rows(res):
        adm = "" if d["frame"] == "stationary" else " (rot. frame; only 2P/6P admissible)"
        worst = s[str(k)] if isinstance(k, str) else s[k]
        ss = {int(kk): vv for kk, vv in s.items()}
        lines.append("| %s | %s | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f %% vs %sP%s | %s |" % (
            n, NAMES.get(n[:2], n), f, ss[1], ss[2], ss[3], ss[4], min(ss.values()), min(ss, key=ss.get), adm,
            "**below 10 %**" if (min(ss.values()) < 10 and d["frame"] == "stationary") else ("ok" if d["frame"] == "stationary" else "n/a")))
    return lines


def main():
    md = []
    for prefix, title in (("A_", "Model A (blade pitch locked; the brief's model)"),
                          ("B_", "Model B (screening: blade pitch held by the rods; eccentric on the axis)")):
        for G in (5000, 9000):
            md.append("\n#### %s, CFRP tube shear modulus %d GPa\n" % (title, G // 1000))
            for case in CASES:
                res = load("%s%s_G%d" % (prefix, case, G))
                if res is None:
                    continue
                b = res["bound"]
                md.append("\n%s N/um: lower bound respected at every speed: %s (all roots within the bound pair: %s); "
                          "max |G|/(2 Om M) %.4f%s\n" % (CLAB[case], b["all_first_ok"], b["all_ok"], b["max_G_norm"],
                          ("; rod force at 2495 rpm %.1f N" % res["rod_force_2495_N"][0]) if res.get("rod_force_2495_N") else ""))
                md.append("| mode | type | f at 2495 rpm, Hz | 1P % | 2P % | 3P % | 4P % | worst in 2485-2505 | verdict |")
                md.append("|---|---|---|---|---|---|---|---|---|")
                md += fmt_case(prefix, case, G)
                cr = res["crossings"]
                md.append("\nRun-up crossings 0-2756 rpm: " + "; ".join(
                    "%s %dP at %.0f rpm (%.1f Hz)" % (c["family"], c["order"], c["rpm"], c["f_hz"]) for c in cr if c["f_hz"] < 200) + "\n")
    (R / "summary.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
