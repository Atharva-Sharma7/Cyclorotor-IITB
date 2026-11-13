"""Design-margin study: margins of every design-point quantity against the user's margin targets,
for the current v20 point and for candidate design points.

Run from the repository root:  python tools/cyclo/margin_study.py       (about 2 min, one core)
Writes docs/research/figures/summary/s5_screening_margins.(png|pdf) and
docs/research/figures/summary/margin_study.json. Report: docs/research/design_margin_study.md.

Scaling laws and anchors (every one is named in the report):
  thrust   T = 8.40 N (2D CFD B0, 1880 rpm) x k_T x (n/1880)^2 x (1 + rod gain);  k_T 0.97 [0.95-0.99]
           rod gain from converged LOM-1 (two calibrations), minus 5 points on the low side
           (LOM-1 vs CFD thrust-gain error seen on the E15/E16 cases).
  power    P = 223 W x (n/2290)^3 x (1 + rod power penalty); penalty = LOM-1 value x 2.9
           (LOM-1 under-predicted the CFD power rise of E15 by that factor).
  pin load mean 31.6 N / peak 45.5 N / design 60 N at 2290 rpm (FEA v20), x (n/2290)^2 x rod factor
           (LOAD-1 ratio). Blade/spar centrifugal x (n/2290)^2.
  motor    I = T_m / Kt + 1.0 A, Kt = 60/(2 pi 925), T_m = P / (w_rotor x 4.5 x 0.95), Ri 0.06 ohm [HYP]
           (component_selection.md section 9; reproduces 22.1 A at 223 W).
  bearing  P_brg = 117 + 6.0 F_pin (+36 N for the 130 N belt case), from FEA v20 statics;
           L10 = (1900/P)^3 1e6 / (60 n); s0 = 1100 / P.
  fold     e - e_set = c F(e) (n/2290)^2, c = 0.084 mm/N, F(e) = FEA F_pin_curve_v19 x rod factor
           (reproduces the FEA's 2640 / 2360 rpm within 1 %).
  Campbell v19-final sprung-bearing table (fea_template/final_summary.json), interpolated in rpm;
           v20 at 2290 rpm reads 1P 68 / 2P 16 / 4P 29 %, within 2 points of it.
  stresses FEA v20 values at 2290 rpm (FEA_template_tables.md), scaled linearly with their load.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from cyclo import vectoring as v  # noqa: E402
else:
    from . import vectoring as v

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "research" / "figures" / "summary"
FEA = json.loads((ROOT / "docs/research/figures/fea_template/final_summary.json").read_text())
G0 = 9.80665
KV = 925.0
KT = 60 / (2 * math.pi * KV)
RI, I0 = 0.060, 1.0
BURST_A, ESC_A, BELT_NM = 41.4, 45.0, 0.425
C_COMP = 0.084
RATIO, ETA_BELT, ETA_DRIVE = 4.5, 0.95, 0.80          # belt 72T/16T; belt; motor+ESC (report convention)
GEAR_TT, ETA_GEAR, XL330_STALL = 68 / 15, 0.85, 0.52   # vectoring gear, gear efficiency [HYP], XL330 stall @ 5 V [M]


# --------------------------------------------------------------------------- inputs read from files
def read_mass(version=None):
    """cad/cyclorotor_v<N>_mass_breakdown.csv (newest, or the given version). Also reports which geometry
    the rows represent, so a change already exported is not applied twice (CSV can lag the LISP)."""
    import csv
    import re
    best = None
    for p in (ROOT / "cad").glob("cyclorotor_v*_mass_breakdown.csv"):
        m = re.fullmatch(r"cyclorotor_v(\d+)_mass_breakdown\.csv", p.name)
        if m and (version is None or int(m.group(1)) == version) and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), p)
    rows = {r[0]: r for r in csv.reader(best[1].open(encoding="utf-8")) if r}
    total = float(rows["MODULE_TOTAL_g"][1])
    stand = [float(r[1]) for k, r in rows.items() if k.startswith("Standoff")]
    spar = float(rows["Spar"][1]); shaft = float(rows["MainShaft"][1]); crank = float(rows["Crank"][1])
    esc = [k for k in rows if k.startswith("purchased:ESC")]
    m_esc = re.search(r"E(\d+)$", esc[0]) if esc else None
    # per-piece masses of the v20 geometry: standoff 6 x 4 = 8.49 g, spar 8 x 6 = 9.78 g, shaft 15 x 13 = 23.11 g,
    # crank 10 x 4 = 12.45 g for 4 (v21 10 x 4.5 = 14.01 g); ESC continuous rating from the part name (BLITZ E55 -> 55 A)
    return dict(version=best[0], path=str(best[1].relative_to(ROOT)).replace("\\", "/"), total=total,
                standoff_sum=sum(stand), standoff_6x4=bool(stand) and max(stand) > 6.5,
                spar_sum=spar, spar_8x6=spar / 4 > 8.9, shaft=shaft, shaft_15x13=shaft < 28.0,
                crank=crank, crank_10x4=crank < 13.2,
                esc=esc[0].split(":", 1)[1] if esc else None, esc_A=float(m_esc.group(1)) if m_esc else ESC_A)


def area(od, idd):
    return math.pi / 4 * (od ** 2 - idd ** 2)


def mass_changes(M):
    """Mass deltas for the R2 changes that the CSV does not already contain (area ratio x CSV mass)."""
    d = {}
    if M["standoff_6x4"]:
        d["M1 standoffs 6x4 -> 6x5"] = -M["standoff_sum"] * (1 - area(6, 5) / area(6, 4))
    if M["spar_8x6"]:
        d["M3 spar 8x6 -> 8x6.4"] = -M["spar_sum"] * (1 - area(8, 6.4) / area(8, 6))
    if M["shaft_15x13"]:
        d["shaft 15x13 -> 15x12"] = M["shaft"] * (area(15, 12) / area(15, 13) - 1)
    return d


def read_anchor():
    """Thrust/power anchor. Production CFD band when final, else the screening CFD (see module doc)."""
    js = ROOT / "cfd" / "results" / "cyclo2d_og_prod" / "summary_v18.json"
    flag = [p for p in (ROOT / "docs/research/handover/cfd-production.md", ROOT / "docs/research/CFD_results_v18.md")
            if p.exists()]
    # "--production": the run finished (cfd-production session message, 13 Nov) before its docs landed; the summary
    # itself must still pass the convergence test below
    if (flag or "--production" in sys.argv) and js.exists():
        import re
        d = json.loads(re.sub(r"\bNaN\b", "null", js.read_text(encoding="utf-8")))
        band = d.get("band", {}); run = d.get(band.get("source", ""), {})
        drift = run.get("drift_T_last")
        if run.get("nrev", 0) >= 6 and drift is not None and abs(drift) < 0.02 and "central" in band:
            ref = band["rpm_ref"]
            T = {k: band[k]["T3D_at_ref"] for k in ("low", "central", "high")}
            P = {k: band[k]["Pshaft_at_ref"] for k in ("low", "central", "high")}
            doc = flag[0].name if flag else "cfd-production session message 13 Nov; CFD_results_v18.md / handover cfd-production.md pending"
            return dict(kind="production", ref=ref, source=f"production CFD 3D band ({doc}; cfd/results/cyclo2d_og_prod/{js.name} 'band': "
                        f"T3D {T['low']:.2f} / {T['central']:.2f} / {T['high']:.2f} N, P_shaft {P['high']:.0f} / {P['central']:.0f} / {P['low']:.0f} W at {ref:.0f} rpm; "
                        "T scaled with rpm^2, P with rpm^3)",
                        T=dict(c=T["central"], lit_lo=T["low"], lit_hi=T["high"], cons_lo=T["low"], cons_hi=T["high"]),
                        P=dict(c=P["central"], hi=P["low"], lo=P["high"]))
    T2D = 8.40
    return dict(kind="screening", ref=1880.0,
                source="screening 2D CFD B0 (CFD_results_v16.md §2/§7; 8.40 N 2D at 1880 rpm, k_T 0.97 [0.95-0.99; 0.80-1.00])",
                T=dict(c=T2D * 0.97, lit_lo=T2D * 0.95, lit_hi=T2D * 0.99, cons_lo=T2D * 0.80, cons_hi=T2D * 1.00),
                P=dict(c=223.0 * (1880 / 2290) ** 3, lo=202.0 * (1880 / 2290) ** 3, hi=364.0 * (1880 / 2290) ** 3))


ANCHOR = None

# --------------------------------------------------------------------------- LOM-1 / LOAD-1 deltas
def rod_effects(L_mm):
    g0 = v.GEOM; g = g0.with_(L=L_mm * 1e-3)
    T, P = [], []
    for c in v.CALIBRATIONS:
        a, b = v.lom1(g0, 2290, c), v.lom1(g, 2290, c)
        T.append(b["T"] / a["T"] - 1); P.append(b["P_shaft"] / a["P_shaft"] - 1)
    I_bal = v.pitching_assembly(g0, balanced=True)
    s0 = v.load_summary(v.link_loads(g0, 2290, I_bal, aero=False))
    s1 = v.load_summary(v.link_loads(g, 2290, v.pitching_assembly(g, balanced=True), aero=False))
    u0 = v.load_summary(v.link_loads(g0, 2290, v.pitching_assembly(g0), x_cp=0.15 * g0.c))
    u1 = v.load_summary(v.link_loads(g, 2290, v.pitching_assembly(g), x_cp=0.15 * g.c))
    m = v.schedule_metrics(g)
    return dict(T_gain=(min(T), max(T)), P_pen_lom=float(np.mean(P)),
                k_mean=s1["F_pin_mean"] / s0["F_pin_mean"], k_peak=s1["F_pin_max"] / s0["F_pin_max"],
                k_rod=abs(u1["T_rod_min"]) / abs(u0["T_rod_min"]), k_tau=max(s1["tau_absmax"], u1["tau_absmax"]) /
                max(s0["tau_absmax"], u0["tau_absmax"]), top=m["top"], bot=m["bot"], mean=m["mean"],
                mu=(m["mu_min"], m["mu_max"]))


def fpin_curve():
    cur = FEA["F_pin_curve_v19"]
    E = np.array(sorted(float(k) for k in cur)); F = np.array([cur[k] for k in sorted(cur, key=float)])
    return E, F


def fold(e_set, c, k, E, F):
    ee = np.linspace(e_set + 1e-3, E.max(), 4000)
    g = (ee - e_set) / (c * k * np.interp(ee, E, F))
    return 2290 * math.sqrt(g.max())


def campbell(rpm):
    rows = FEA["campbell"]["sprung"]["rows"]
    r = np.array([x["rpm"] for x in rows])
    return {m: float(np.interp(rpm, r, [x[m] for x in rows])) for m in ("m1", "m2", "m4")}


# --------------------------------------------------------------------------- one design point
def shaft_option(di_mm):
    """15 mm OD CFRP shaft with bore di: section-modulus ratio vs 15 x 13, compliance, mass change.
    Shaft bending is 0.076 of the 0.084 mm/N total (FEA v20); frame 0.008 unchanged."""
    zr = (15 ** 4 - di_mm ** 4) / (15 ** 4 - 13 ** 4)
    ar = (225 - di_mm ** 2) / (225 - 169)
    return dict(di=di_mm, z_ratio=zr, c=0.076 / zr + 0.008, dmass=23.11 * (ar - 1))


def evaluate(name, rpm, L_mm, mass_g, spar_cut=False, rod=None, shaft_di=13.0, crank_t=4.0, esc_A=ESC_A):
    """crank_t: crank arm thickness (mm). The rod force bends the 10 mm-wide arm in its own plane, so the
    section modulus (t w^2 / 6) and the Goodman FOS scale with t / 4 (FEA v20 value 1.6 is for 10 x 4)."""
    s = (rpm / 2290) ** 2
    sh = shaft_option(shaft_di)
    C_COMP = sh["c"]
    rod = rod or dict(T_gain=(0.0, 0.0), P_pen_lom=0.0, k_mean=1.0, k_peak=1.0, k_rod=1.0, k_tau=1.0,
                      top=45.70, bot=-27.13, mean=6.13, mu=(74.8, 144.0))
    g_lo, g_hi = rod["T_gain"]
    A = ANCHOR
    q = (rpm / A["ref"]) ** 2
    g_low = max(g_lo - 0.05, 0.0) if g_lo > 0 else 0.0
    T_c = A["T"]["c"] * q * (1 + g_lo)
    T_lo = A["T"]["lit_lo"] * q * (1 + g_low)
    T_hi = A["T"]["lit_hi"] * q * (1 + g_hi)
    T_k80 = A["T"]["cons_lo"] * q * (1 + g_low)
    T_k100 = A["T"]["cons_hi"] * q * (1 + g_hi)
    pen = rod["P_pen_lom"] * 2.9
    P = A["P"]["c"] * (rpm / A["ref"]) ** 3 * (1 + pen)
    P_band = (A["P"]["lo"] * (rpm / A["ref"]) ** 3 * (1 + rod["P_pen_lom"]), A["P"]["hi"] * (rpm / A["ref"]) ** 3 * (1 + pen))
    # rpm for 10 N: fastest-thrust model (lit_hi, full gain) and slowest (cons_lo, reduced gain)
    rpm10 = (A["ref"] * math.sqrt(10 / (A["T"]["lit_hi"] * (1 + g_hi))), A["ref"] * math.sqrt(10 / (A["T"]["cons_lo"] * (1 + g_low))))
    w = rpm * 2 * math.pi / 60
    Tm = P / (w * RATIO * 0.95)
    I = Tm / KT + I0
    thr = (rpm * RATIO / KV + I * RI) / (21.0 * 0.95)
    W = mass_g / 1000 * G0
    Fm, Fp, Fd = 31.6 * rod["k_mean"] * s, 45.5 * rod["k_peak"] * s, 60 * rod["k_peak"] * s
    Pm, Pp, Pd = 117 + 6.0 * Fm, 117 + 6.0 * Fp, 117 + 6.0 * Fd + 36
    L10 = lambda Pb: (1900 / Pb) ** 3 * 1e6 / (60 * rpm)
    E, F = fpin_curve()
    k = rod["k_mean"]
    e_set = 14 - C_COMP * k * np.interp(14, E, F) * s
    f_nom, f_soft = fold(e_set, C_COMP, k, E, F), fold(e_set, C_COMP * 1.25, k, E, F)
    cb = campbell(rpm)
    cf_blade = (22.55 / 24.3 if spar_cut else 1.0)                     # M3 spar 8 x 6.4 lowers blade+spar mass
    boss_lo = 76.8 * s * cf_blade + 42.1 * rod["k_rod"] * s           # N per lower-spider boss
    boss_up = 76.8 * s * cf_blade
    spar_sig = (61.0 if spar_cut else 53.0) * s
    shaft = lambda F_: 116.3 * F_ / 60 / sh["z_ratio"]
    rows = [
        # (group, item, value, unit, limit, kind) kind: 'min' value >= limit; 'max' value <= limit
        ("Performance", "Thrust, best estimate", T_c, "N", 12.5, "min"),
        ("Performance", "Thrust, low end of band", T_lo, "N", 12.5, "min"),
        ("Performance", "T/W, best estimate", T_c / W, "", 2.75, "min"),
        ("Performance", "T/W, low end of band", T_lo / W, "", 2.75, "min"),
        ("Drive", "Motor phase current vs 0.6 × 10-s rating (proxy)", I, "A", 0.6 * BURST_A, "max"),
        ("Drive", f"ESC current vs 50 % of {esc_A:g} A", I, "A", 0.5 * esc_A, "max"),
        ("Drive", "Throttle (late 6S pack)", thr * 100, "%", 85.0, "max"),
        ("Drive", "Belt SF (9 mm 2MGT)", BELT_NM / Tm, "", 1.5, "min"),
        ("Actuator", "Vectoring actuator margin", 2.0 / (0.139 * rod["k_tau"] * s), "×", 2.0, "min"),
        ("Rotor", "Fold speed vs 1.10 × rated", f_nom, "rpm", 1.10 * rpm, "min"),
        ("Rotor", "Fold speed, +25 % compliance, vs 1.10 × rated", f_soft, "rpm", 1.10 * rpm, "min"),
        ("Rotor", "Campbell 1P margin", cb["m1"] * 100, "%", 10.0, "min"),
        ("Rotor", "Campbell 2P margin", cb["m2"] * 100, "%", 10.0, "min"),
        ("Rotor", "Campbell 4P margin", cb["m4"] * 100, "%", 10.0, "min"),
        ("Bearings", "6802 L10 at the peak load", L10(Pp), "h", 500.0, "min"),
        ("Bearings", "6802 s0 at the design load", 1100 / Pd, "", 1.5, "min"),
        ("Composite FOS", "Blade spar (vs 150 MPa screen)", 150 / spar_sig, "", 2.0, "min"),
        ("Composite FOS", "Blade skin (vs 150 MPa screen)", 150 / (33.8 * s), "", 2.0, "min"),
        ("Composite FOS", "Shaft at peak load (vs 150 screen)", 150 / shaft(Fp), "", 2.0, "min"),
        ("Composite FOS", "Shaft at peak load (vs 240 UD fatigue est.)", 240 / shaft(Fp), "", 2.0, "min"),
        ("Composite FOS", "Shaft at 60 N-class design load (vs 240)", 240 / shaft(Fd), "", 2.0, "min"),
        ("Composite FOS", "Lower-spider boss, p99 (with doubler)", 150 / (68 * boss_lo / 118.9), "", 2.0, "min"),
        ("Composite FOS", "Lower-spider boss, single-node peak", 150 / (138 * boss_lo / 118.9), "", 2.0, "min"),
        ("Composite FOS", "Upper-spider boss, p99", 150 / (71 * boss_up / 76.8), "", 2.0, "min"),
        ("Composite FOS", "Rods, Euler buckling", 8.3 / (rod["k_rod"] * s), "", 2.0, "min"),
        ("Metal FOS", "Crank 7075 (Goodman)", 1.6 * crank_t / 4.0 / (rod["k_rod"] * s), "", 1.5, "min"),
        ("Metal FOS", "Crank pin Ø4 (Goodman)", 5.8 / (rod["k_rod"] * s), "", 1.5, "min"),
        ("Metal FOS", "Turntable Al insert (Goodman)", 2.2 / (rod["k_peak"] * s), "", 1.5, "min"),
        ("Metal FOS", "Eccentric pin Ø5", 8.0 / (rod["k_peak"] * s), "", 1.5, "min"),
    ]
    out = []
    for grp, item, val, unit, lim, kind in rows:
        margin = (val / lim - 1) * 100 if kind == "min" else (1 - val / lim) * 100
        out.append(dict(group=grp, item=item, value=float(val), unit=unit, limit=float(lim), kind=kind,
                        margin_pct=float(margin), met=bool(margin >= 0)))
    tau_tt = 0.139 * rod["k_tau"] * s
    P_hiedge = P_band[1]
    Tm_hi = P_hiedge / (w * RATIO * 0.95)
    extra = dict(P_hiedge=P_hiedge, Tm_hi=Tm_hi, I_hi=Tm_hi / KT + I0, T_k080=T_k80, T_k100=T_k100, P_band=P_band, rpm10=rpm10, throttle=thr * 100, tau_tt=tau_tt,
                 tau_servo=tau_tt / (GEAR_TT * ETA_GEAR), T_c=T_c, T_lo=T_lo, T_hi=T_hi, P=P, I=I, Tm=Tm, copper_W=I ** 2 * RI, e_set=float(e_set),
                 fold=f_nom, fold_soft=f_soft, F_mean=Fm, F_peak=Fp, boss_lo=boss_lo, pitch=(rod["top"], rod["bot"]),
                 mean_pitch=rod["mean"], mu=rod["mu"], rod_gain=rod["T_gain"], P_pen=pen, mass=mass_g,
                 shaft=f"15 x {shaft_di:g}", c_total=C_COMP)
    return dict(name=name, rpm=rpm, L=L_mm, mass=mass_g, rows=out, extra=extra)


def fig(results):
    import textwrap
    BLUE, ORANGE, GOOD, BAD, INK, INK2, MUTED, GRID, SURF = ("#2a78d6", "#eb6834", "#0ca30c", "#d03b3b", "#0b0b0b",
                                                            "#52514e", "#8a8984", "#e4e3df", "#fcfcfb")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "figure.facecolor": SURF, "axes.facecolor": SURF,
                         "savefig.facecolor": SURF, "axes.edgecolor": MUTED, "axes.spines.top": False,
                         "axes.spines.right": False, "xtick.color": INK2, "ytick.color": INK2})
    now = results[0]
    rec = next(r for r in results if r["name"].startswith("S:"))
    items = [r["item"] for r in now["rows"]]
    y = np.arange(len(items))[::-1]
    fig_, ax = plt.subplots(figsize=(13.33, 9.0))
    fig_.subplots_adjust(left=0.36, right=0.80, top=0.85, bottom=0.08)
    cap = lambda m: max(min(m, 150), -60)
    for res, dy, col, lab in ((now, 0.19, ORANGE, f"today: CAD v20, {now['rpm']:.0f} rpm, rods 115.08 mm, {now['mass']:.1f} g"),
                              (rec, -0.19, BLUE, f"recommended: {rec['rpm']:.0f} rpm, rods {rec['L']:.2f} mm, {rec['mass']:.1f} g")):
        m = [cap(r["margin_pct"]) for r in res["rows"]]
        ax.barh(y + dy, m, height=0.36, color=col, label=lab, zorder=2)
        for yi, r, mm in zip(y, res["rows"], m):
            if not r["met"]:
                ax.text(mm - 2, yi + dy, "✘", color=BAD, fontsize=10, ha="right", va="center", fontweight="bold", zorder=3)
    ax.axvline(0, color=INK, lw=1.3, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([textwrap.shorten(i, 58) for i in items], fontsize=9)
    ax.set_xlim(-60, 150); ax.grid(axis="x", color=GRID)
    ax.set_xlabel("Margin over the target limit (%)   ·   bars left of 0 miss the target   ·   values above 150 % are cut off")
    for res, xx, col in ((now, 1.005, ORANGE), (rec, 1.125, BLUE)):
        for yi, r in zip(y, res["rows"]):
            u = r["unit"]
            val = f"{r['value']:.0f}" if abs(r["value"]) >= 100 else f"{r['value']:.2f}" if abs(r["value"]) < 10 else f"{r['value']:.1f}"
            ax.text(xx, yi, val + (f" {u}" if u and u not in ("×",) else ""), transform=ax.get_yaxis_transform(),
                    fontsize=8.3, color=col, va="center")
    ax.text(1.005, len(items) - 0.1, "today", transform=ax.get_yaxis_transform(), fontsize=9, color=ORANGE, fontweight="bold")
    ax.text(1.125, len(items) - 0.1, "recommended", transform=ax.get_yaxis_transform(), fontsize=9, color=BLUE, fontweight="bold")
    fig_.text(0.02, 0.955, "Design margins: today vs the recommended design point", fontsize=19, fontweight="bold", color=INK)
    fig_.text(0.02, 0.92, "Every value against the margin targets (thrust ≥ 12.5 N, T/W ≥ 2.75, FOS ≥ 2 composites / 1.5 metals, "
              "Campbell ≥ 10 %, fold ≥ 1.1 × rated, actuator ≥ 2×).", fontsize=10.5, color=INK2)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=9, frameon=False)
    fig_.text(0.02, 0.015, "Source: tools/cyclo/margin_study.py; anchors CFD_results_v16.md (B0), FEA_template_tables.md (v20), "
              "component_selection.md, FEA final_summary.json; details in docs/research/design_margin_study.md.",
              fontsize=7.5, color=INK2)
    OUT.mkdir(parents=True, exist_ok=True)
    # screening comparison (revision 2); the final-design s5_design_margins figure is drawn by optimise_v21_1.py
    fig_.savefig(OUT / "s5_screening_margins.png", dpi=300); fig_.savefig(OUT / "s5_screening_margins.pdf")
    plt.close(fig_)


def write_design_point(r, M, deltas, final):
    """docs/research/design_point.json for the report (numbers only; units in the key names)."""
    e = r["extra"]
    A = ANCHOR
    sec = "design_margin_study.md"
    dn = lambda x, nd: math.floor(x * 10 ** nd) / 10 ** nd      # favourable-if-larger values round down
    up = lambda x, nd: math.ceil(x * 10 ** nd) / 10 ** nd       # favourable-if-smaller values round up
    row = {x["item"]: x for x in r["rows"]}
    dp = {
        "status": "final" if final else "provisional",
        "design_point": r["name"],
        "generated_by": "tools/cyclo/margin_study.py" + (" --final" if final else ""),
        "anchor": A["source"],
        "rounding": "thrust, T/W and margins rounded down; mass, power, current, throttle, torque and rpm-for-10N rounded outward/up",
        "mass_g": up(r["mass"], 1),
        "mass_basis": f"{M['path']} MODULE_TOTAL_g {M['total']} g " + "".join(f"{k} {v:+.2f} g; " for k, v in deltas.items()),
        "T_rated_N": dn(e["T_c"], 2),
        "rpm_rated": r["rpm"],
        "P_shaft_W": up(e["P"], 1),
        "P_elec_W": up(e["P"] / ETA_BELT / ETA_DRIVE, 1),
        "T_lit_band_N": [dn(e["T_lo"], 2), dn(e["T_hi"], 2)],
        "T_cons_band_N": [dn(e["T_k080"], 2), dn(e["T_k100"], 2)],
        "rpm_for_10N": [math.floor(e["rpm10"][0]), math.ceil(e["rpm10"][1])],
        "rpm_limit": int(math.floor(e["fold_soft"] / 1.1 / 10) * 10),
        "motor_phase_A": up(e["I"], 1),
        "motor_throttle_pct": up(e["throttle"], 1),
        "servo_torque_Nm": up(e["tau_servo"], 4),
        "servo_margin_x": dn(XL330_STALL / e["tau_servo"], 1),
        "TW_rated": dn(e["T_c"] / (r["mass"] / 1000 * G0), 3),
        "TW_lit_low": dn(e["T_lo"] / (r["mass"] / 1000 * G0), 3),
        "source": {
            "T_rated_N": f"{sec} §2 (best estimate) / §5 row 'Thrust, best estimate'; anchor: {A['source']}",
            "rpm_rated": f"{sec} §0, §6 (controller)",
            "P_shaft_W": f"{sec} §2 'Power': P x (n/n_ref)^3 on the simulated geometry (no rod change, no penalty); anchor: {A['source']}",
            "P_elec_W": f"{sec} §2: P_shaft / 0.95 belt / 0.80 motor+ESC (report §8 convention, component_selection.md §1)",
            "T_lit_band_N": f"{sec} §2: low end k_T 0.95 x (rod gain - 5 pts), high end k_T 0.99 x LOM-1 high gain"
                            if A["kind"] == "screening" else f"{sec} §2 with the production band low/high",
            "T_cons_band_N": f"{sec} §2: k_T 0.80 x (rod gain - 5 pts) to k_T 1.00 x LOM-1 high gain"
                             if A["kind"] == "screening" else f"{sec} §2 with the production band low/high",
            "rpm_for_10N": f"{sec} §2: fastest = lit-band high model, slowest = conservative-band low model (rounded outward)",
            "rpm_limit": f"{sec} §6: fold speed with +25 % compliance ({e['fold_soft']:.0f} rpm) / 1.1",
            "motor_phase_A": f"{sec} §5 'Motor phase current'; motor model component_selection.md §9 (Kt 925 KV, I0 1 A, Ri 0.06 ohm [HYP])",
            "motor_throttle_pct": f"{sec} §5 'Throttle (late 6S pack)'; component_selection.md §9",
            "servo_torque_Nm": f"{sec} §5 'Vectoring actuator': turntable peak torque {e['tau_tt']:.4f} N m (LOAD-1, kinematics_vectoring_report.md §5) / (68/15 x 0.85)",
            "servo_margin_x": f"{sec} §5: XL330-M288 stall 0.52 N m @ 5 V (component_selection.md §4) / servo_torque_Nm",
        },
        "margins_not_met": [x["item"] for x in r["rows"] if not x["met"]],
    }
    path = ROOT / "docs" / "research" / "design_point.json"
    path.write_text(json.dumps(dp, indent=1))
    return dp


def main():
    global ANCHOR
    final = "--final" in sys.argv
    ANCHOR = read_anchor()
    if final and ANCHOR["kind"] != "production":
        raise SystemExit("--final refused: the production CFD band is not final/converged yet")
    M = read_mass()                       # newest CSV (the design point S is built from it)
    M20 = read_mass(20)                   # v20 baseline ("today", options A and R2 were defined on it)
    d = mass_changes(M20)
    rod = rod_effects(114.1)
    m0 = M20["total"]
    m_R2 = m0 + sum(d.values())
    m1 = d.get("M1 standoffs 6x4 -> 6x5", 0.0)
    m3 = d.get("M3 spar 8x6 -> 8x6.4", 0.0)
    # recommended point S: simulated geometry (rods 115.08, e 14), rpm lever, shaft 15 x 11.5, crank 10 x 4.5
    # only the changes the newest CSV does not already contain (v21 contains all of them)
    dS = {k: x for k, x in mass_changes(M).items() if not k.startswith("shaft")}
    if M["shaft_15x13"]:
        dS["shaft 15x13 -> 15x11.5"] = M["shaft"] * (area(15, 11.5) / area(15, 13) - 1)
    if M["crank_10x4"]:
        dS["crank 10x4 -> 10x4.5"] = M["crank"] * (4.5 / 4.0 - 1)
    m_S = M["total"] + sum(dS.values())
    escS = M["esc_A"]
    res = [evaluate("v20 today", 2290, 115.08, m0),
           evaluate("A: rpm only", 2380, 115.08, m0),
           evaluate("R2 (not adopted): rods 114.1, 2350 rpm, shaft 15x12, M1 + M3", 2350, 114.1, m_R2, spar_cut=True,
                    rod=rod, shaft_di=12.0),
           evaluate("S: rods 115.08, 2400 rpm, shaft 15x11.5, crank 10x4.5, M1 + M3", 2400, 115.08, m_S, spar_cut=True,
                    shaft_di=11.5, crank_t=4.5, esc_A=escS),
           evaluate("S at 2290 rpm (check)", 2290, 115.08, m_S, spar_cut=True, shaft_di=11.5, crank_t=4.5, esc_A=escS)]
    fig(res)
    (OUT / "margin_study.json").write_text(json.dumps(dict(anchor=ANCHOR, mass=M, mass_v20=M20, mass_changes_R2=d, mass_changes_S=dS,
                                                           rod_114_1=rod, results=res), indent=1, default=float))
    # design_point.json is now written by optimise_v21_1.py (v21.1 joint optimisation); S only on request
    dp = write_design_point(res[3], M, dS, final) if "--write-dp" in sys.argv else {}
    print("anchor:", ANCHOR["kind"], "|", ANCHOR["source"])
    print("mass:", M, "\nchanges:", d)
    for r in res:
        print(f"\n== {r['name']} ({r['rpm']} rpm, L {r['L']}, {r['mass']:.1f} g)")
        e = r["extra"]
        print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in e.items()})
        for row in r["rows"]:
            print(f"  {'OK ' if row['met'] else 'NO '} {row['item']:<52} {row['value']:9.2f} {row['unit']:<4} lim {row['limit']:8.2f}  {row['margin_pct']:+6.1f} %")
    print("\ndesign_point.json:", json.dumps({k: v for k, v in dp.items() if k != "source"}, indent=1))


if __name__ == "__main__":
    main()
