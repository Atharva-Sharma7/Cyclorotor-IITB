"""Independent checks of cad/v21_2 (does not import the build script). Run from the repository root."""
import csv, math, itertools
from pathlib import Path
import gmsh
R = Path(__file__).resolve().parents[3]; O = R/"cad"/"v21_2"; g = 9.80665; bad = []
def ok(name, cond, info=""):
    print("PASS" if cond else "FAIL", name, info)
    if not cond: bad.append(name)
gmsh.initialize(); n = gmsh.option.setNumber; n("General.Verbosity", 1); n("General.NumThreads", 1); o = gmsh.model.occ
def load(p):
    gmsh.clear(); v = o.importShapes(str(p)); o.synchronize()
    return v, [(o.getMass(*t),) + o.getBoundingBox(*t) for t in v]
_, a = load(R/"cad"/"cyclorotor_v21_1.stp")
v, b = load(O/"cyclorotor_v21_2.stp")
ok("solid count 83 -> 84", (len(a), len(b)) == (83, 84), f"{len(a)} -> {len(b)}")
left = list(range(len(b)))
for x in a:
    hit = [i for i in left if abs(b[i][0]-x[0]) < .02 and all(abs(p-q) < .002 for p, q in zip(b[i][1:], x[1:]))]
    if hit: left.remove(hit[0])
ok("all v21.1 solids unchanged", len(left) == 1, f"{84-len(left)} matched")
i = left[0]; vol, *bb = b[i]
exp = math.pi/4*((21.2**2-20.1**2)*59 + (22**2-20.1**2)*4)
ok("spacer volume equals hand formula", abs(vol-exp) < .05, f"{vol:.2f} vs {exp:.2f} mm3 = {vol*.0027:.3f} g")
ok("spacer spans exactly between bearings (274..337)", abs(bb[2]-274) < .002 and abs(bb[5]-337) < .002)
near = [j for j in range(84) if j != i and all(b[j][1+k] <= bb[k+3]+.01 and b[j][4+k] >= bb[k]-.01 for k in range(3))]
worst = 0
for j in near:
    c = o.intersect(o.copy([v[i]]), o.copy([v[j]]))[0]
    worst = max(worst, sum(o.getMass(*x) for x in c if x[0] == 3))
    if c: o.remove(c, recursive=True)
ok("spacer overlaps no other solid", worst < 1e-3, f"{len(near)} neighbours, {worst:.2e} mm3")
gmsh.finalize()

rows = [r for r in csv.reader((O/"cyclorotor_v21_2_mass_breakdown.csv").open()) if r]
d = {r[0]: float(r[1]) for r in rows if r[0] != "part"}
geo = sum(x for k, x in d.items() if not k.startswith("purchased:") and not k.endswith("_g"))
pur = sum(x for k, x in d.items() if k.startswith("purchased:"))
ok("CSV sums", abs(geo-d["GEOMETRIC_g"]) < .11 and abs(pur-d["PURCHASED_g"]) < .06 and abs(geo+pur-d["MODULE_TOTAL_g"]) < .11, f"{geo:.2f} + {pur:.2f} = {geo+pur:.2f}")
s = (O/"cyclorotor_v21_2.lsp").read_text(); depth = low = 0; q = c = esc = False
for ch in s:
    if c: c = ch != "\n"
    elif q:
        if esc: esc = False
        elif ch == "\\": esc = True
        elif ch == '"': q = False
    elif ch == ";": c = True
    elif ch == '"': q = True
    elif ch in "()": depth += 1 if ch == "(" else -1; low = min(low, depth)
ok("LISP brackets and strings balanced", depth == low == 0 and not q)

L = [r for r in csv.DictReader((R.parent/"audit_2026-11-22/evidence/auditors/07/mass_ledger_corrected.csv").open(encoding="utf-8-sig")) if r.get("step") in ("A", "B", "C")]
A = [r for r in L if r["step"] == "A"]; C = [r for r in L if r["step"] == "C" and "ballast" not in r["item"].lower()]
keep = lambda r: not r["item"].startswith(("Panel lamination", "Al inner-ring spacer", "Spacer with"))
total = lambda rs: sum(float(r["delta_g"]) for r in rs)
spec0 = 505.072+total(A); likely0 = spec0+total(C)
spec = geo+pur+total(filter(keep, A)); likely = spec+total(filter(keep, C))
ok("audit start values reproduced", abs(spec0-519.9) < .1 and abs(likely0-539.1) < .1, f"{spec0:.2f} / {likely0:.2f} g")
down = lambda x: math.floor(x*1000)/1000
tw = lambda T, m: down(T/(m/1000*g))
fl = (2455/2480)**2; hot = 101325/(287.05*303.15)/1.2
for k, m in (("spec before", spec0), ("likely before", likely0), ("spec after", spec), ("likely after", likely), ("ballast kept, spec", spec+41.06)):
    print(f"{k:20s} {m:.2f} g central {tw(14.55,m)} low {tw(13.09,m)} floor {tw(13.09*fl,m)} 30C {tw(13.09*hot,m)} both {tw(13.09*fl*hot,m)} | no trim {tw(13.09*.9455,m)}-{tw(13.09*.9986,m)} | margin {100*(13.09/(m/1000*g)/2.5-1):+.2f} % | central margin {100*(14.55/(m/1000*g)/2.5-1):+.2f} % | spare {13.09/2.5/g*1000-m:.2f} g | to 2.625 {13.09/2.625/g*1000-m:.2f} g | 2.5 up to {101325/(287.05*1.2*2.5*m/1000*g/13.09)-273.15:.1f} C")
ok("expected-build low edge above 2.5", tw(13.09, likely) > 2.5)
A0 = math.pi/4*(21.2**2-20.1**2); t, r = .55, 10.325; P = 150.
print(f"spacer at 150 N clamp (assumed): body {P/A0:.1f} MPa, yield SF {240/(P/A0):.0f}, local buckling {.6*69000*t/r:.0f} MPa; wall +/-0.05 mm = +/-{math.pi*2*r*.05*59*.0027:.2f} g")
print("RESULT", "ALL PASS" if not bad else bad)
