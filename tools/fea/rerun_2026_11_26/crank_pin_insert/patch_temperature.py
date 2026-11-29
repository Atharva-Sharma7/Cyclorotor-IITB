"""Patch the crank decks written on 26 Nov 2026 for CalculiX's temperature rule (27 Nov 2026).

The decks define *INITIAL CONDITIONS,TYPE=TEMPERATURE (for the press-fit analogue) but only the PF step had a
*TEMPERATURE card, so CalculiX 2.21 stops in step 1 with "*ERROR in checktemp: no final temperature defined in
node ...". This adds "*TEMPERATURE / NALLN,0." after *STATIC in every step that has none, which is what
build_crank.py now writes itself. Nothing else in the deck changes, so the meshes (meshes/*.npz) stay valid.

Usage:  python patch_temperature.py decks/crank_v213_L1.inp [...]      (in place; prints the count)
"""
import sys

for path in sys.argv[1:]:
    lines = open(path).read().split("\n")
    out, n_add, i = [], 0, 0
    while i < len(lines):
        ln = lines[i]
        out.append(ln)
        if ln.strip().upper() == "*STATIC":
            j = i + 1                      # does this step define a temperature before *END STEP?
            while j < len(lines) and lines[j].strip().upper() != "*END STEP":
                if lines[j].strip().upper().startswith("*TEMPERATURE"):
                    break
                j += 1
            if j >= len(lines) or lines[j].strip().upper() == "*END STEP":
                out += ["*TEMPERATURE", "NALLN,0."]
                n_add += 1
        i += 1
    open(path, "w", newline="\n").write("\n".join(out))
    print("%s: *TEMPERATURE added to %d steps" % (path, n_add))
