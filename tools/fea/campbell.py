"""Campbell diagram of the v16 rotor cage (rigid joints, 15x13 shaft) with CalculiX
*COMPLEX FREQUENCY,CORIOLIS after centrifugal prestress, for several rotor speeds.
Usage: python tools/fea/campbell.py  (expects runs/cage_rigid_s15.inp from cage_model.py)"""
import math, re, subprocess, os
from pathlib import Path
RUNS = Path(__file__).parent / "runs"
base = (RUNS / "cage_rigid_s15.inp").read_text()
pre = base.split("*STEP\n*STATIC")[0]
for rpm in (300, 900, 1500, 1880, 2400):
    w2 = (rpm * 2 * math.pi / 60) ** 2
    deck = pre + ("*STEP\n*STATIC\n*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*END STEP\n"
                  "*STEP,PERTURBATION\n*FREQUENCY,STORAGE=YES\n16\n*END STEP\n"
                  "*STEP,PERTURBATION\n*COMPLEX FREQUENCY,CORIOLIS\n10\n"
                  "*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*END STEP\n") % (w2, w2)
    (RUNS / ("campbell_%d.inp" % rpm)).write_text(deck)
print("decks written")
