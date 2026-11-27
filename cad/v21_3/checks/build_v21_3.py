"""v21.3 audit fixes (HANDOFF_CAD.md): derive LISP, STEP and mass CSV from v21.2 without changing any v21.2 file.
Run from the repository root: python -P -E cad/v21_3/checks/build_v21_3.py

Changes (decided 25 Nov 2026, built by script on 26 Nov 2026; NOT yet run in AutoCAD):
  1. rods 1.5 -> 2.0 mm QI CFRP. The strip's top face stays at its v21.2 level, so the strip grows 0.5 mm downward
     outside the two eye bosses (the bosses are built down from the top face and keep their height).
     TT_GAP 6.0 -> 5.5 keeps the turntable stack (ttz) at its v21.2 height.
  2. all four crank pins the same length, from the crank top (z -15.0) to the bottom of the lowest crank-end 684ZZ
     (z -42.5): 27.5 mm each, full bearing width on every pin, equal pin masses (no balance masses needed).
  3. pivot bushings iglidur X, same size; density 1.44 g/cm3 (igus iglidur X datasheet; Material Hub) instead of the
     1.40 placeholder of material "POLY".
STEP coordinates equal the LISP coordinates (checked: rods at z -27.5..-23.5 for layer 1, pins 11/16/21/26 mm).
"""
import math
from pathlib import Path
import gmsh

R = Path(__file__).resolve().parents[3]
I, O = R/"cad"/"v21_2", R/"cad"/"v21_3"
RHO_CFRP, RHO_STEEL, RHO_POLY, RHO_X = 1.55e-3, 7.85e-3, 1400.0, 1440.0   # g/mm3, g/mm3, kg/m3, kg/m3
ROD_T0, ROD_T1, ROD_W, EYE_RC, EYE_R = 1.5, 2.0, 6.0, 6.5, 6.0
PIN_R, Z_PIN_TOP, Z_PIN_BOT = 2.0, -15.0, -42.5
ROD0_V212, PITCH = -25.0, 5.0                                               # strip bottom of layer 1 in v21.2

# ---------------------------------------------------------------- LISP
s = (I/"cyclorotor_v21_2.lsp").read_bytes().decode("ascii"); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old)
    s = s.replace(old, new)


s = (";;; cyclorotor_v21_3.lsp = v21.2 + audit fixes of 2026-11-25 (HANDOFF_CAD.md): rods 2.0 mm, equal crank\n"
     ";;;  pins 27.5 mm through the full bearing width (bearing retainer still to be chosen), pivot bushings iglidur X.\n"
     ";;;  TT_GAP 5.5 keeps the turntable stack at its v21.2 height. Derived by script 2026-11-26\n"
     ";;;  (cad/v21_3/checks/build_v21_3.py). NOT yet run in AutoCAD.\n") + s
sub("      ;; spar / pivots. BUSH_H 8 mm: bushing p*v 0.27 MPa m/s (greased iglidur J, BOM note)\n",
    "      ;; v21.3 audit C11: pivot bushings iglidur X (was J), same size ID 8 / OD 11 / flange 14 x 1 / L 8.\n"
    "      ;; Lower-bushing p*v up to 1.17 MPa m/s at 2505 rpm; X 1.32 dry / about 2.6 greased (fixes_2026_11_25.py)\n")
sub("      C211_ROD_W 6.0  C211_ROD_T 1.5  C211_ROD_PITCH 5.0  C211_ROD_BOSS_E 3.0\n",
    "      ;; v21.3 audit C09: rods back to 2.0 mm QI plate (buckling SF 3.13 at 47.6 N, pinned ends); bosses unchanged\n"
    "      C211_ROD_W 6.0  C211_ROD_T 2.0  C211_ROD_PITCH 5.0  C211_ROD_BOSS_E 3.0\n")
sub("      C211_TT_T 4.0  C211_TT_R 24.0  C211_TT_GAP 6.0\n",
    "      ;; v21.3: TT_GAP 6.0 -> 5.5 so that the turntable stack keeps its v21.2 height with the 2.0 mm rods\n"
    "      C211_TT_T 4.0  C211_TT_R 24.0  C211_TT_GAP 5.5\n")
sub('("SANDWICH" . 113.6) ("SANDWICH_SP" . 264.0) ("POLY" . 1400.0)\n',
    '("SANDWICH" . 113.6) ("SANDWICH_SP" . 264.0) ("POLY" . 1400.0)\n'
    '                ;; v21.3: iglidur X 1440 kg/m3 (igus iglidur X data sheet)\n'
    '                ("IGLIDUR_X" . 1440.0)\n')
sub('("PACF" 200 120 40) ("POLY" 230 230 210)', '("PACF" 200 120 40) ("POLY" 230 230 210) ("IGLIDUR_X" 40 40 40)')
sub('"SANDWICH" "SANDWICH_SP" "POLY"\n', '"SANDWICH" "SANDWICH_SP" "POLY" "IGLIDUR_X"\n')
sub('(strcat "PivotBushing_" (itoa (1+ j))) "POLY" T))', '(strcat "PivotBushing_" (itoa (1+ j))) "IGLIDUR_X" T))')
sub("(defun c211:build-moving (theta / j st p q zc zr e rodz z0 zl zh zb s)",
    "(defun c211:build-moving (theta / j st p q zc zr e rodz z0 zl zh zb s zpin)")
sub("    (c211:add (c211:cyl (car q) (cadr q) (- rodz 1.0) C211_PIN_R (- (+ zc C211_CRANK_T) (- rodz 1.0)))\n"
    "             (strcat \"CrankPin_\" (itoa (1+ j))) \"STEEL\" T)\n",
    "    ;; v21.3 audit C02 / A07-012 / A07-015: all four crank pins the same length, down to the bottom of the\n"
    "    ;; LOWEST crank-end bearing, so every pin carries its bearing over the full width and the rotor is balanced\n"
    "    (setq zpin (- (c211:zv \"rod0\") (* (1- C211_N) C211_ROD_PITCH) (- C211_ROD_BOSS C211_ROD_T)))\n"
    "    (c211:add (c211:cyl (car q) (cadr q) zpin C211_PIN_R (- (+ zc C211_CRANK_T) zpin))\n"
    "             (strcat \"CrankPin_\" (itoa (1+ j))) \"STEEL\" T)\n")
sub("Techfest/cad/v21_2/cyclorotor_v21_2.lsp", "Techfest/cad/v21_3/cyclorotor_v21_3.lsp")
sub("Techfest/cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv", "Techfest/cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv")
sub("cyclorotor_v21_2.lsp loaded", "cyclorotor_v21_3.lsp loaded")
O.mkdir(exist_ok=True)
(O/"cyclorotor_v21_3.lsp").write_bytes(s.replace("\n", nl).encode("ascii"))

# ---------------------------------------------------------------- STEP
gmsh.initialize(); n = gmsh.option.setNumber; n("General.Verbosity", 1); n("General.NumThreads", 1)
o = gmsh.model.occ
old = o.importShapes(str(I/"cyclorotor_v21_2.stp")); assert len(old) == 84
info = {t: (o.getMass(*t), o.getBoundingBox(*t)) for t in old}
pins = sorted([t for t, (v, b) in info.items() if abs(b[3]-b[0]-4) < 1e-3 and abs(b[4]-b[1]-4) < 1e-3
               and abs(b[5]+15.0) < 1e-3], key=lambda t: -info[t][1][2])
rods = sorted([t for t, (v, b) in info.items() if abs(v-1392.7) < 0.5 and 100 < max(b[3]-b[0], b[4]-b[1]) < 140],
              key=lambda t: -info[t][1][5])
assert len(pins) == 4 and len(rods) == 4, (pins, rods)
lens = [round(info[t][1][5]-info[t][1][2], 3) for t in pins]; assert lens == [11.0, 16.0, 21.0, 26.0], lens
E = (14.0, 0.0)                                                   # eccentric centre (eccentric pin bbox)
new_tags, m_rod, m_pin = [], 0.0, 0.0
for j, (tp, tr) in enumerate(zip(pins, rods)):
    b = info[tp][1]; q = ((b[0]+b[3])/2, (b[1]+b[4])/2)
    L = math.dist(q, E); assert abs(L-115.08) < 1e-2, L
    z0 = ROD0_V212 - PITCH*j                                      # v21.2 strip bottom of layer j
    assert abs(info[tr][1][5]-(z0+ROD_T0)) < 1e-3                 # strip top face = bbox top
    # strip extension 0.5 mm below the old strip, outside the eye circles (crank R 6.5, eccentric R 6.0)
    ang = math.atan2(E[1]-q[1], E[0]-q[0])
    slab = o.addBox(0, -ROD_W/2, z0-(ROD_T1-ROD_T0), L, ROD_W, ROD_T1-ROD_T0)
    o.rotate([(3, slab)], 0, 0, 0, 0, 0, 1, ang); o.translate([(3, slab)], q[0], q[1], 0)
    eyes = [(3, o.addCylinder(q[0], q[1], z0-2, 0, 0, 4, EYE_RC)), (3, o.addCylinder(E[0], E[1], z0-2, 0, 0, 4, EYE_R))]
    sl, _ = o.cut([(3, slab)], eyes)
    r_new, _ = o.fuse([tr], sl); assert len(r_new) == 1
    m_rod += o.getMass(*r_new[0])*RHO_CFRP
    o.remove([tp], recursive=True)
    pn = o.addCylinder(q[0], q[1], Z_PIN_BOT, 0, 0, Z_PIN_TOP-Z_PIN_BOT, PIN_R)
    m_pin += o.getMass(3, pn)*RHO_STEEL
    new_tags += [r_new[0], (3, pn)]
o.synchronize(); assert len(o.getEntities(3)) == 84
gmsh.write(str(O/"cyclorotor_v21_3.stp")); gmsh.finalize()

# ---------------------------------------------------------------- CSV
rows = (I/"cyclorotor_v21_2_mass_breakdown.csv").read_text().splitlines()
d212 = {l.split(",")[0]: float(l.split(",")[1]) for l in rows if l.strip() and l.split(",")[0] != "part"}
spacer = math.pi/4*((21.2**2-20.1**2)*59 + (22**2-20.1**2)*4)*2.7e-3
film = 100.0*2*0.035943
base = dict(GEOMETRIC_g=476.6+spacer, PURCHASED_g=28.5+film, MODULE_TOTAL_g=505.072+spacer+film,
            ROTATING_g=216.431+spacer)                            # unrounded v21.2 (audit 07 rebuild + build_v21_2)
m_bush = d212["PivotBushing"]*RHO_X/RHO_POLY
dm = dict(Rod=m_rod-d212["Rod"], CrankPin=m_pin-d212["CrankPin"], PivotBushing=m_bush-d212["PivotBushing"])
dsum = sum(dm.values())
new = dict(Rod=m_rod, CrankPin=m_pin, PivotBushing=m_bush)
mat = dict(PivotBushing="IGLIDUR_X")
out = []
for l in rows:
    k = l.split(",")[0]
    if k in new:
        f = l.split(","); f[1] = f"{new[k]:.2f}"; f[3] = mat.get(k, f[3]); l = ",".join(f)
    elif k in ("GEOMETRIC_g", "MODULE_TOTAL_g", "ROTATING_g"):
        l = f"{k},{base[k]+dsum:.1f}"
    elif k == "PURCHASED_g":
        l = f"{k},{base[k]:.1f}"
    out.append(l)
(O/"cyclorotor_v21_3_mass_breakdown.csv").write_text("\n".join(out)+"\n")
for k, v in dm.items():
    print(f"{k:13s} v21.2 {d212[k]:6.2f} g -> v21.3 {new[k]:6.2f} g ({v:+.2f} g)")
print(f"CAD module {base['MODULE_TOTAL_g']:.2f} -> {base['MODULE_TOTAL_g']+dsum:.2f} g ({dsum:+.2f}); "
      f"rotating {base['ROTATING_g']:.2f} -> {base['ROTATING_g']+dsum:.2f} g")
