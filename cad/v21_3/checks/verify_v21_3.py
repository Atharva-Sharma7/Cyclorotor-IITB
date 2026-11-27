"""Independent checks of cad/v21_3 (does not import the build script). Run from the repository root:
python -P -E cad/v21_3/checks/verify_v21_3.py
Checks: solid count; every v21.2 solid except the 4 rods and 4 crank pins unchanged; rod and pin volumes against hand
formulas; pin z range; overlaps of the 8 changed solids with every other solid (same pose as the STEP only, not an
angle sweep); CSV sums; LISP parameters, z-stack and bracket balance."""
import csv, math, re
from pathlib import Path
import gmsh

R = Path(__file__).resolve().parents[3]; I, O = R/"cad"/"v21_2", R/"cad"/"v21_3"; bad = []


def ok(name, cond, info=""):
    print("PASS" if cond else "FAIL", name, info)
    if not cond:
        bad.append(name)


gmsh.initialize(); n = gmsh.option.setNumber; n("General.Verbosity", 1); n("General.NumThreads", 1); o = gmsh.model.occ


def load(p):
    gmsh.clear(); v = o.importShapes(str(p)); o.synchronize()
    return v, [(o.getMass(*t),) + o.getBoundingBox(*t) for t in v]


_, a = load(I/"cyclorotor_v21_2.stp")
v, b = load(O/"cyclorotor_v21_3.stp")
ok("solid count 84 -> 84", (len(a), len(b)) == (84, 84), f"{len(a)} -> {len(b)}")
left = list(range(len(b))); unmatched_old = []
for x in a:
    hit = [i for i in left if abs(b[i][0]-x[0]) < .02 and all(abs(p-q) < .002 for p, q in zip(b[i][1:], x[1:]))]
    if hit:
        left.remove(hit[0])
    else:
        unmatched_old.append(x)
ok("76 v21.2 solids unchanged, 8 changed", len(left) == 8 and len(unmatched_old) == 8, f"{84-len(left)} matched")
old_pins = [x for x in unmatched_old if abs(x[4]-x[1]-4) < 1e-3]
old_rods = [x for x in unmatched_old if x not in old_pins]
new_pins = [i for i in left if abs(b[i][4]-b[i][1]-4) < 1e-3 and abs(b[i][5]-b[i][2]-4) < 1e-3]
new_rods = [i for i in left if i not in new_pins]
ok("4 pins + 4 rods changed", len(old_pins) == len(new_pins) == 4 and len(old_rods) == len(new_rods) == 4)
vp = math.pi*2.0**2*27.5
for i in new_pins:
    vol, x0, y0, z0, x1, y1, z1 = b[i]
    same_xy = any(abs((x0+x1)-(p[1]+p[4])) < 2e-3 and abs((y0+y1)-(p[2]+p[5])) < 2e-3 for p in old_pins)
    ok(f"pin at ({(x0+x1)/2:.2f},{(y0+y1)/2:.2f}): z -42.5..-15.0, vol pi*4*27.5, same axis",
       abs(z0+42.5) < 2e-3 and abs(z1+15.0) < 2e-3 and abs(vol-vp) < .05 and same_xy, f"{vol:.2f} mm3")


def seg(R_, h=3.0):                       # circle area inside a strip of half-width h centred on the circle
    return 2*(h/2*math.sqrt(R_*R_-h*h) + R_*R_/2*math.asin(h/R_))


A_out = 115.08*6.0 - seg(6.5) - seg(6.0)
for i in new_rods:
    vol = b[i][0]; old = min(old_rods, key=lambda x: abs(x[3]-b[i][3]) + abs(x[1]-b[i][1]))
    ok(f"rod (z top {b[i][6]:.1f}): +0.5 mm strip outside the eyes, bbox unchanged",
       abs(vol-old[0]-0.5*A_out) < .2 and all(abs(p-q) < 2e-3 for p, q in zip(b[i][1:], old[1:])),
       f"{old[0]:.1f} -> {vol:.1f} mm3 (hand {old[0]+0.5*A_out:.1f})")

# overlaps of the changed solids with everything else (this pose only)
ov = []
for i in new_pins + new_rods:
    bb = b[i][1:]
    for j in range(84):
        if j == i or not all(b[j][1+k] <= bb[k+3]+.01 and b[j][4+k] >= bb[k]-.01 for k in range(3)):
            continue
        c = o.intersect(o.copy([v[i]]), o.copy([v[j]]))[0]
        w = sum(o.getMass(*x) for x in c if x[0] == 3)
        if c:
            o.remove(c, recursive=True)
        if w > 1e-3:
            ov.append((i, j, w, b[j][0]))
crank_overlap = math.pi*2.0**2*4.5        # pin through the crank, which has no hole cut (audit A07-006, known)
other = [x for x in ov if abs(x[2]-crank_overlap) > .05]
for i, j, w, vj in ov:
    print(f"   overlap: {'pin' if i in new_pins else 'rod'} {i} with solid {j} (vol {vj:.1f}): {w:.2f} mm3")
ok("only overlaps are the 4 known pin-in-crank ones (no Ø4 hole in the crank, A07-006)",
   len(ov) == 4 and not other, f"{len(ov)} overlaps")
gmsh.finalize()

rows = [r for r in csv.reader((O/"cyclorotor_v21_3_mass_breakdown.csv").open()) if r]
d = {r[0]: float(r[1]) for r in rows if r[0] != "part"}
geo = sum(x for k, x in d.items() if not k.startswith("purchased:") and not k.endswith("_g"))
pur = sum(x for k, x in d.items() if k.startswith("purchased:"))
ok("CSV sums", abs(geo-d["GEOMETRIC_g"]) < .11 and abs(pur-d["PURCHASED_g"]) < .06
   and abs(geo+pur-d["MODULE_TOTAL_g"]) < .11, f"{geo:.2f} + {pur:.2f} = {geo+pur:.2f}")
ok("CSV rod / pin / bushing masses",
   abs(d["Rod"]-4*(1392.7+0.5*A_out)*1.55e-3) < .02 and abs(d["CrankPin"]-4*vp*7.85e-3) < .01
   and abs(d["PivotBushing"]-5.04*1440/1400) < .01, f"{d['Rod']} / {d['CrankPin']} / {d['PivotBushing']}")

s = (O/"cyclorotor_v21_3.lsp").read_text()
num = lambda k: float(re.search(rf"\b{k}\s+(-?[\d.]+)", s.split(";;; ---")[0] if False else re.sub(r";[^\n]*", "", s)).group(1))
P = {k: num(k) for k in ("C211_SPD_T", "C211_CRANK_GAP", "C211_CRANK_T", "C211_ROD_T", "C211_ROD_PITCH", "C211_TT_GAP",
                         "C211_TT_T", "C211_ROD_BOSS", "C211_ROD_BOSS_E")}
rod0 = -(P["C211_SPD_T"]+P["C211_CRANK_GAP"]+P["C211_CRANK_T"]+4.0+P["C211_ROD_T"])
ttz = rod0 - 3*P["C211_ROD_PITCH"] - P["C211_TT_GAP"] - P["C211_TT_T"]
zpin = rod0 - 3*P["C211_ROD_PITCH"] - (P["C211_ROD_BOSS"]-P["C211_ROD_T"])
ok("LISP: ROD_T 2.0, TT_GAP 5.5", P["C211_ROD_T"] == 2.0 and P["C211_TT_GAP"] == 5.5)
ok("z-stack: strip top -23.5, ttz -50.0, pin bottom -42.5, eye above ttz 8.5",
   abs(rod0+P["C211_ROD_T"]+23.5) < 1e-9 and abs(ttz+50) < 1e-9 and abs(zpin+42.5) < 1e-9
   and abs(P["C211_TT_T"]+P["C211_TT_GAP"]-(P["C211_ROD_BOSS_E"]-P["C211_ROD_T"])-8.5) < 1e-9,
   f"rod0 {rod0}, ttz {ttz}, zpin {zpin}")
ok("LISP: bushings IGLIDUR_X 1440 with colour and material entries",
   '("IGLIDUR_X" . 1440.0)' in s and '("IGLIDUR_X" 40 40 40)' in s and '"POLY" "IGLIDUR_X"' in s
   and '"PivotBushing_" (itoa (1+ j))) "IGLIDUR_X" T' in s)
ok("LISP: equal pins (zpin local + new pin call)", "zb s zpin)" in s and "(c211:cyl (car q) (cadr q) zpin C211_PIN_R" in s
   and "(- rodz 1.0) C211_PIN_R" not in s)
depth = low = 0; q = c = esc = False
for ch in s:
    if c:
        c = ch != "\n"
    elif q:
        if esc:
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == '"':
            q = False
    elif ch == ";":
        c = True
    elif ch == '"':
        q = True
    elif ch in "()":
        depth += 1 if ch == "(" else -1; low = min(low, depth)
ok("LISP brackets and strings balanced", depth == low == 0 and not q)
print("RESULT", "ALL PASS" if not bad else bad)
