"""Part-by-part mass difference CAD v21.1 -> v21.3 (27-11-2026). Writes a new CSV; reads only the two ledgers."""
import csv
from pathlib import Path

R = Path(r"D:\CYCLOROTOR_CLAUDE\Cyclorotor-IITB\cad")
OUT = Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results\cad_v21_1_vs_v21_3_mass_diff.csv")


def load(p):
    d = {}
    for r in csv.DictReader(open(p, encoding="utf-8")):
        if not r.get("part"):
            continue
        try:
            d[r["part"]] = (float(r["mass_g"]), r.get("count", ""), r.get("material", ""))
        except ValueError:
            pass
    return d


a = load(R / "cyclorotor_v21_1_mass_breakdown.csv")
b = load(R / "v21_3" / "cyclorotor_v21_3_mass_breakdown.csv")
tot = [k for k in set(a) | set(b) if "TOTAL" in k.upper() or k.upper().startswith(("ROTATING", "GEOMETRIC", "PURCHASED"))]
rows = []
for k in sorted(set(a) | set(b)):
    if k in tot:
        continue
    m0 = a.get(k, (0.0, "", ""))
    m1 = b.get(k, (0.0, "", ""))
    d = m1[0] - m0[0]
    st = "new" if k not in a else "removed" if k not in b else "changed" if abs(d) >= 0.005 else "same"
    rows.append((k, m0[0], m1[0], d, m0[1], m1[1], m0[2], m1[2], st))
rows.sort(key=lambda r: -abs(r[3]))
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["part", "v21_1_g", "v21_3_g", "change_g", "count_v21_1", "count_v21_3", "material_v21_1", "material_v21_3", "status"])
    for r in rows:
        w.writerow([r[0], "%.2f" % r[1], "%.2f" % r[2], "%+.2f" % r[3], *r[4:]])
    for k in sorted(tot):
        w.writerow([k, a.get(k, ("", ))[0], b.get(k, ("", ))[0], "", "", "", "", "", "total row"])
s0 = sum(r[1] for r in rows)
s1 = sum(r[2] for r in rows)
print("parts v21.1 %d  v21.3 %d" % (len(a), len(b)))
print("sum of part rows: %.2f -> %.2f (%+.2f)" % (s0, s1, s1 - s0))
for k in sorted(tot):
    print("total row", k, a.get(k), b.get(k))
for r in rows:
    if r[8] != "same":
        print("%-28s %7.2f -> %7.2f  %+6.2f  %-7s %s->%s %s" % (r[0], r[1], r[2], r[3], r[8], r[4], r[5], r[7]))
print("unchanged parts:", sum(1 for r in rows if r[8] == "same"))
