"""Loaded eccentricity vs rotor speed for CAD v21.1 (20 x 17.5 CFRP shaft, 61804, span 70, 2490 rpm rated).
Total pin compliance c_total 0.043 mm/N (shaft + bearings + calibrated frame; design_margin_study.md s9 rev 4,
from window_v21.py fold() at the final point), slot pre-set so that e_eff = 14 mm at 2490 rpm.
Pin-force curve F(e): post_final.fcurve() (LOAD-1, tools/cyclo/vectoring.py), as used by window_v21.py.
Overwrites docs/research/figures/fea_template/eeff_final.png (same name, v21.1 content).
Usage: python tools/fea/eeff_v21_1.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import post_netload as pn  # noqa: E402
import post_final as pf  # noqa: E402

RPM, C = 2490.0, 0.043
FIG = HERE.parents[1] / "docs" / "research" / "figures" / "fea_template"


def main():
    F = pf.fcurve()
    es = pn.e_set_for(14.0, C, F, rpm=RPM)
    fold = pn.fold_rpm(es, C, F)
    fold125 = pn.fold_rpm(es, 1.25 * C, F)
    out = dict(c_total=C, rpm=RPM, e_set=es, fold=fold, fold125=fold125, line_1p1=1.1 * RPM)
    print(json.dumps(out))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.8, 4.0), facecolor="#fcfcfb")
    pn._style(ax)
    rpms = np.arange(0, 3001, 10)
    for cc, col, lab, fd in ((C, "#2a78d6", "nominal c = %.3f mm/N" % C, fold),
                             (1.25 * C, "#eb6834", "+25 %% compliance (%.4f mm/N)" % (1.25 * C), fold125)):
        y = [pn.equilibrium(es, cc, n, F) for n in rpms]
        y = [q if q is not None else np.nan for q in y]
        ax.plot(rpms, y, color=col, lw=2, label="%s: fold %s" % (lab, "%.0f rpm" % fd if fd else "> 3000 rpm"))
    ax.axvline(RPM, color="#52514e", lw=1, ls=":")
    ax.text(RPM - 20, 1.0, "rated 2490", fontsize=7.5, color="#52514e", ha="right")
    ax.axvline(1.1 * RPM, color="#52514e", lw=1, ls="--")
    ax.text(1.1 * RPM + 20, 1.0, "1.1 x rated = %.0f" % (1.1 * RPM), fontsize=7.5, color="#52514e")
    ax.axhline(14, color="#52514e", lw=0.8)
    ax.set_xlim(0, 3000); ax.set_ylim(0, 19.5)
    ax.set_xlabel("rotor speed (rpm)", fontsize=9); ax.set_ylabel("loaded eccentricity e_eff (mm)", fontsize=9)
    ax.set_title("CAD v21.1 (20 x 17.5 shaft, span 70): slot pre-set %.1f mm for e_eff 14 mm at 2490 rpm" % es,
                 fontsize=9.0, loc="left")
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    fig.tight_layout(); fig.savefig(FIG / "eeff_final.png", dpi=170); plt.close(fig)
    (HERE / "runs" / "netload" / "eeff_v21_1.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
