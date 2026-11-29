import re, sys
rows = {}
for ln in open(sys.argv[1], encoding="utf-8"):
    if not ln.startswith("|"):
        continue
    c = [x.strip() for x in ln.strip()[1:-1].split("|")]
    m = re.fullmatch(r"(\*\*)?(R\d+)(\*\*)?", c[0])
    if not m:
        continue
    p = re.findall(r"(\d)\s*×\s*(\d)\s*=\s*\**\s*(\d+)", " | ".join(c[1:]))
    if len(p) < 2:
        continue
    rows[m.group(2)] = dict(bold=bool(m.group(1)), before=int(p[0][2]), after=int(p[-1][2]),
                            bad=any(int(a) * int(b) != int(n) for a, b, n in p))
print("risks", len(rows), "bold-id rows", sum(r["bold"] for r in rows.values()), sorted([k for k, r in rows.items() if r["bold"]], key=lambda k: int(k[1:])))
print("critical before (>=15)", sum(r["before"] >= 15 for r in rows.values()), "after", sum(r["after"] >= 15 for r in rows.values()), "bad products", [k for k, r in rows.items() if r["bad"]])
for k, r in sorted(rows.items(), key=lambda kv: (-kv[1]["after"], -kv[1]["before"], int(kv[0][1:])))[:10]:
    print("  ", k, r)
