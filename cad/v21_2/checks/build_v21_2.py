"""v21.2 mass cuts: derive LISP, STEP and mass CSV from v21.1 without changing any v21.1 file.
Run from the repository root: python -P -E cad/v21_2/checks/build_v21_2.py
Kept in cad/v21_2/ because the report and package scripts pick the newest CSV directly under cad/."""
import math
from pathlib import Path
import gmsh
R = Path(__file__).resolve().parents[3]; O = R/"cad"/"v21_2"
FILM, A_FACES = 100.0, 2*0.035943      # g/m2; bonded panel faces, m2 (audit A07-002)
L, AB, ID, OD, SH = 63.0, 2.0, 20.1, 21.2, 22.0
Z0 = 274.0                              # top face of the lower main bearing in the v21.1 STEP
film = FILM*A_FACES

# LISP
s = (R/"cad/v21_1/cyclorotor_v21_1.lsp").read_bytes().decode("ascii"); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
def sub(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)
s = (";;; cyclorotor_v21_2.lsp = v21.1 + mass cuts of 2026-11-22 (cad/v21_2/CHANGES.md). NOT yet run in AutoCAD.\n"
     ";;;  * stepped Al inner-ring spacer (body 21.2, 2 mm abutments 22, bore 20.1) instead of a plain 22 tube\n"
     ";;;  * panel adhesive 100 g/m2 epoxy film instead of 150 g/m2 laminating epoxy, now booked\n"
     ";;;  * 24 Nov spec fixes (no geometry change): governor 2495 +/-10 rpm (top 2505 as before), trim gate\n"
     ";;;    e_eff 14.0-14.4 mm measured at 2495 rpm (pre-set 12.4 nominal unchanged), per-blade CG ballast\n"
     ";;;    withdrawn (unbalanced blade, whole-rotor balance only). Older rpm notes below are v21.1 history.\n") + s
sub("      C211_BRG_SPAN 70.0\n",
    "      C211_BRG_SPAN 70.0\n"
    "      ;; v21.2: stepped inner-ring spacer, length = span - bearing width\n"
    "      C211_SPC_RI 10.05  C211_SPC_RO 10.6  C211_SPC_AB_RO 11.0  C211_SPC_AB_H 2.0\n")
sub('  (c211:add (c211:pulley (c211:zbelt)) (strcat',
    '  ;; v21.2: stepped spacer between the inner rings (rotates with the shaft)\n'
    '  (c211:add (c211:spacer) "BearingSpacer" "AL" T)\n'
    '  (c211:add (c211:pulley (c211:zbelt)) (strcat')
sub("(defun c211:zbelt ()",
    "(defun c211:spacer (/ z0 l s)\n"
    "  (setq z0 (+ (c211:zcart) C211_BRG_W) l (- C211_BRG_SPAN C211_BRG_W)\n"
    "        s (c211:cyl 0.0 0.0 z0 C211_SPC_RO l))\n"
    "  (c211:uni s (c211:cyl 0.0 0.0 z0 C211_SPC_AB_RO C211_SPC_AB_H))\n"
    "  (c211:uni s (c211:cyl 0.0 0.0 (- (+ z0 l) C211_SPC_AB_H) C211_SPC_AB_RO C211_SPC_AB_H))\n"
    "  (c211:sub s (c211:cyl 0.0 0.0 (- z0 1.0) C211_SPC_RI (+ l 2.0)))\n"
    "  s)\n\n"
    "(defun c211:zbelt ()")
sub("'(\"Gates_2MGT_12mm_130T\" 4.3) '(\"Hall_index\" 1.0)))",
    f"'(\"Gates_2MGT_12mm_130T\" 4.3) '(\"Hall_index\" 1.0)\n                      '(\"Panel_film_adhesive\" {film:.2f})))")
sub("Techfest/cad/v21_1/cyclorotor_v21_1.lsp", "Techfest/cad/v21_2/cyclorotor_v21_2.lsp")
sub("Techfest/cad/cyclorotor_v21_1_mass_breakdown.csv", "Techfest/cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv")
sub("cyclorotor_v21_1.lsp loaded", "cyclorotor_v21_2.lsp loaded")
(O/"cyclorotor_v21_2.lsp").write_bytes(s.replace("\n", nl).encode("ascii"))

# STEP
gmsh.initialize(); n = gmsh.option.setNumber; n("General.Verbosity", 1); n("General.NumThreads", 1)
o = gmsh.model.occ; old = o.importShapes(str(R/"cad"/"cyclorotor_v21_1.stp")); assert len(old) == 83
cy = lambda z, h, d: (3, o.addCylinder(0, 0, z, 0, 0, h, d/2))
t, _ = o.fuse([cy(Z0, L, OD)], [cy(Z0, AB, SH), cy(Z0+L-AB, AB, SH)])
t, _ = o.cut(t, [cy(Z0-1, L+2, ID)]); assert len(t) == 1
o.synchronize(); gmsh.write(str(O/"cyclorotor_v21_2.stp"))
m = o.getMass(*t[0])*2.7e-3; gmsh.finalize()

# CSV
lines = (R/"cad"/"cyclorotor_v21_1_mass_breakdown.csv").read_text().splitlines(); out = []; added = False
add = dict(GEOMETRIC_g=m, PURCHASED_g=film, MODULE_TOTAL_g=m+film, ROTATING_g=m)
base = dict(GEOMETRIC_g=476.6, PURCHASED_g=28.5, MODULE_TOTAL_g=505.072, ROTATING_g=216.431)  # unrounded: audit 07 rebuild
for l in lines:
    k = l.split(",")[0]
    if not l.strip() and not added:
        out.append(f"BearingSpacer,{m:.2f},1,AL"); added = True
    if k in add:
        l = f"{k},{base[k]+add[k]:.1f}"
    out.append(l)
out.append(f"purchased:Panel_film_adhesive,{film:.2f},1,-"); assert added
(O/"cyclorotor_v21_2_mass_breakdown.csv").write_text("\n".join(out)+"\n")
print(f"spacer {m:.3f} g, film {film:.3f} g, CAD total {505.072+m+film:.2f} g")
