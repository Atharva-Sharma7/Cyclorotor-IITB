"""Design-space sweep: LOM-1 aero (two calibrations) x MM-1 mass model.
Writes docs/research/figures/comparison_charts/sizing_sweep.csv
Run:  python tools/sweep_sizing.py
"""
import csv
import math
from pathlib import Path

from scipy.optimize import brentq

from cyclo.aero import Rotor, Polar, hover, sinusoid
from cyclo.massmodel import module_mass
from cyclo.sizing import G0

CAL = {  # see docs/research/aerodynamic_findings.md section LOM-1 calibration
    "optimistic": Polar(eta=1.0, alpha_s=math.radians(20), cd0=0.05, k_d=1.0),
    "conservative": Polar(eta=1.0, alpha_s=math.radians(20), cd0=0.12, k_d=1.5),
}
T_TARGET = 12.0
OUT = Path(__file__).resolve().parents[1] / "docs/research/figures/comparison_charts/sizing_sweep.csv"


def rpm_for(rot, T):
    f = lambda rpm: hover(rot, rpm, npsi=360)["T"] - T
    return brentq(f, 300, 9000, xtol=1.0)


rows = []
for cal, pol in CAL.items():
    for N in (3, 4):
        for R in (0.09, 0.10, 0.11, 0.12, 0.13, 0.14, 0.15):
            for b_over_R in (2.0, 2.5, 3.0):
                for cR in (0.5, 0.65):
                    for amp in (35, 40, 45):
                        b, c = b_over_R * R, cR * R
                        rot = Rotor(N, R, c, b, sinusoid(amp), pol, e_span=1.0)
                        try:
                            rpm = rpm_for(rot, T_TARGET)
                        except ValueError:
                            continue
                        o = hover(rot, rpm, npsi=360)
                        m = module_mass(N, R, c, b, o["P_shaft"])
                        rows.append(dict(cal=cal, N=N, R_mm=R * 1e3, b_mm=b * 1e3, c_mm=c * 1e3,
                                         amp=amp, rpm=round(rpm), P_shaft=round(o["P_shaft"], 1),
                                         FM=round(o["FM"], 3), PL=round(o["PL"], 4),
                                         tip=round(o["omega"] * R, 1),
                                         Re=round(o["omega"] * R * c / 1.48e-5),
                                         mass_g=round(m["total"] * 1e3, 1),
                                         TW=round(T_TARGET / (m["total"] * G0), 2)))
OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(len(rows), "rows ->", OUT)
for cal in CAL:
    best = sorted([r for r in rows if r["cal"] == cal], key=lambda r: -r["TW"])[:8]
    print("\nTop T/W @12 N,", cal)
    for r in best:
        print(r)
