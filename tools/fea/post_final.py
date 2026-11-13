"""Post-processing of the CAD v19 FINAL rotor runs (cage_netload.py final: 6802 at 269.5 / 319.5,
blade shell 14.5 g) combined with the frame compliance from template_fea.py.
Writes docs/research/figures/fea_template/final_summary.json and eeff_final.png.
Usage: python tools/fea/post_final.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT))
import post_netload as pn  # noqa: E402
from tools.cyclo import vectoring as v  # noqa: E402

NL = HERE / "runs" / "netload"
FIG = ROOT / "docs" / "research" / "figures" / "fea_template"
G19 = v.GEOM.with_(m_blade=0.0145)


def fcurve():
    return np.array([v.load_summary(v.link_loads(g=G19.with_(e=e / 1000), rpm=2290.0, aero=False))["F_pin_mean"]
                     for e in pn.E_GRID])


def main():
    res = json.loads((NL / "netload_final.json").read_text())
    st = res["static"]
    F = fcurve()

    def get(f, belt, k):
        return next(r for r in st if r["F_net"] == f and r["belt"] == belt and bool(r["k"]) == k)

    out = {"F_pin_curve_v19": dict(zip([float(e) for e in pn.E_GRID], [float(x) for x in F]))}
    rows = []
    for k in (False, True):
        r0 = get(0, 100.0, k)
        for f, belt in ((35, 100.0), (60, 100.0), (60, 130.0)):
            r = get(f, belt, k)
            R1, R2 = pn.reactions(NL / (r["job"] + ".inp"))
            P = max(R1, R2)
            rows.append(dict(bearings="sprung" if k else "rigid", F_net=f, belt=belt, R_lo=R1, R_hi=R2,
                             R_spring=[r.get("R_brg1"), r.get("R_brg2")], L10h=pn.l10h(P), s0=1100.0 / P,
                             shaft_vm=r["smax"]["ESHAFT"], dpin=r["pins"][0] - r0["pins"][0],
                             c=-(r["pins"][0] - r0["pins"][0]) / f, f1=r["modes_prestressed"][0]))
    out["statics"] = rows
    c_shaft = {"rigid": rows[0]["c"], "sprung": rows[3]["c"]}
    # 50 N peak by interpolation (sprung = rigid reactions; determinate)
    P35 = max(rows[0]["R_lo"], rows[0]["R_hi"]); P60 = max(rows[1]["R_lo"], rows[1]["R_hi"])
    P50 = P35 + (P60 - P35) * 15 / 25
    out["peak50"] = dict(P=P50, L10h=pn.l10h(P50), s0=1100 / P50)
    # P at the v19 mean resultant 31.6 N and peak 45.5 N
    Fm, Fp = float(np.interp(14.0, pn.E_GRID, F)), 45.5
    for nm, ff in (("mean_v19", Fm), ("peak_v19", Fp)):
        P = P35 + (P60 - P35) * (ff - 35) / 25
        out[nm] = dict(F=ff, P=P, L10h=pn.l10h(P), s0=1100 / P)
    # total compliance with the frame variants (template_fea frame *_unit)
    tf = json.loads((HERE / "runs" / "template" / "template_results.json").read_text())["frame"]
    cf = {x["model"].split("_")[1]: x["c_frame_mm_per_N"] for x in tf if x["model"].endswith("unit")}
    fb = []
    for var, c_fr in cf.items():
        ct = c_shaft["sprung"] + c_fr
        es = pn.e_set_for(14.0, ct, F)
        fb.append(dict(frame=var, c_frame=c_fr, c_total=ct, fold_set14=pn.fold_rpm(14.0, ct, F),
                       e_set=es, fold_comp=pn.fold_rpm(es, ct, F),
                       e_1880=pn.equilibrium(es, ct, 1880, F), e_2141=pn.equilibrium(es, ct, 2141, F),
                       sens_c125=pn.fold_rpm(es, 1.25 * ct, F), e_c075=pn.equilibrium(es, 0.75 * ct, 2290, F)))
    out["feedback"] = fb
    # Campbell final (sprung and rigid)
    cbs = {}
    for k in (False, True):
        rows_c = [r for r in res["campbell"] if bool(r["k"]) == k]
        cb = pn.campbell(pn.drop_spurious(rows_c))
        band = [o for o in cb if 1700 <= o["rpm"] <= 2400]
        def m2(o):
            P1 = o["rpm"] / 60
            return min(abs(fs - 2 * P1) / (2 * P1) for _, _, fs in o["modes"])
        cbs["sprung" if k else "rigid"] = dict(
            min1P=min(o["m1"] for o in band), min2P=min(m2(o) for o in band), min4P=min(o["m4"] for o in band),
            at2290=[dict(m1=o["m1"], m2=m2(o), m4=o["m4"], modes=o["modes"]) for o in cb if o["rpm"] == 2290][0],
            rows=[dict(rpm=o["rpm"], m1=o["m1"], m2=m2(o), m4=o["m4"]) for o in cb])
    out["campbell"] = cbs
    (FIG / "final_summary.json").write_text(json.dumps(out, indent=1, default=float))
    # figure: e_eff vs rpm for the frame options (pre-set to 14 at 2290)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    SER = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
    fig, ax = plt.subplots(figsize=(6.8, 4.0), facecolor="#fcfcfb")
    pn._style(ax)
    rpms = np.arange(0, 2701, 25)
    lab = {"v18": "v18 upper plate", "core10": "plate core 10 mm", "core15": "plate core 15 mm",
           "struts": "3 cartridge struts"}
    for i, x in enumerate(fb):
        y = [pn.equilibrium(x["e_set"], x["c_total"], n, F) for n in rpms]
        y = [q if q is not None else np.nan for q in y]
        ax.plot(rpms, y, color=SER[i], lw=2, label="%s: pre-set %.1f mm, fold %s rpm" % (
            lab[x["frame"]], x["e_set"], "%.0f" % x["fold_comp"] if x["fold_comp"] else "> 3000"))
    ax.axvline(2290, color="#52514e", lw=1, ls=":")
    ax.axhline(14, color="#52514e", lw=0.8)
    ax.set_ylim(0, 19.5); ax.set_xlabel("rotor speed (rpm)", fontsize=9); ax.set_ylabel("loaded eccentricity e_eff (mm)", fontsize=9)
    ax.set_title("CAD v19 final: eccentricity under load, slot pre-set for 14 mm at 2290 rpm", fontsize=9.5, loc="left")
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    fig.tight_layout(); fig.savefig(FIG / "eeff_final.png", dpi=170); plt.close(fig)
    print(json.dumps({k: out[k] for k in ("peak50", "mean_v19", "peak_v19", "feedback")}, indent=1, default=float))
    print({k: {kk: vv for kk, vv in d.items() if kk.startswith("min")} for k, d in cbs.items()})
    for r in rows:
        print(r["bearings"], r["F_net"], r["belt"], round(r["R_lo"]), round(r["R_hi"]), round(r["L10h"]), round(r["s0"], 2),
              round(r["shaft_vm"], 1), round(r["c"], 4), round(r["f1"], 1))


if __name__ == "__main__":
    main()
