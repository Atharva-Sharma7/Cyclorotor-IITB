"""Coupled offset-speed thrust: the working eccentricity e_eff grows with rpm (static pre-set + hub shift), so the
thrust is not simply T_ref (n/n_ref)^2 at a fixed e = 14 mm.

    e_eff(n) = e_set + c_total F_pin(e_eff) (n / 2290)^2            (design_margin_study.md section 9.4, fixed point)
    k_e(n)   = T_LOM1(e_eff(n), n) / T_LOM1(14 mm, n)                (LOM-1 thrust ratio, both calibrations)
    T(n)     = T3D_ref (n / n_ref)^2 k_e(n)                           (production CFD band at n_ref = 2284 rpm, e = 14)

The production CFD was run at the geometric e = 14 mm; k_e carries it to the as-built pre-set (12.4 mm, machined to
0.1 mm) and the as-built compliance.  k_e is tabulated once on an (rpm, e) grid (LOM-1 is ~0.3 s per call) and
interpolated; the table is cached in docs/research/figures/summary/coupled_k_table.json.

Run from the repository root:  python tools/cyclo/coupled_thrust.py   (about 2 min the first time, one core)
Writes docs/research/figures/summary/s6_thrust_vs_rpm_coupled.(png|pdf) and coupled_thrust.json.
"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from cyclo import vectoring as v  # noqa: E402
    from cyclo import margin_study as ms  # noqa: E402
else:
    from . import vectoring as v
    from . import margin_study as ms

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "research" / "figures" / "summary"
TABLE = OUT / "coupled_k_table.json"
RPM_GRID = list(range(1600, 2801, 100))
E_GRID = [round(12.0 + 0.25 * i, 2) for i in range(13)]          # 12.0 ... 15.0 mm
E_REF = 14.0
N_REF_FPIN = 2290.0
_E, _F = ms.fpin_curve()


def e_eff(n, e_set, c_total):
    e = e_set
    for _ in range(80):
        e = e_set + c_total * float(np.interp(e, _E, _F)) * (n / N_REF_FPIN) ** 2
    return e


def _build_table():
    tab = {}
    for cal in v.CALIBRATIONS:
        rows = []
        for n in RPM_GRID:
            t0 = v.lom1(v.GEOM.with_(e=E_REF * 1e-3), n, cal)["T"]
            rows.append([v.lom1(v.GEOM.with_(e=e * 1e-3), n, cal)["T"] / t0 for e in E_GRID])
        tab[cal] = rows
    data = dict(rpm=RPM_GRID, e_mm=E_GRID, e_ref_mm=E_REF, k=tab,
                source="tools/cyclo/coupled_thrust.py: LOM-1 (vectoring.lom1) thrust at e / thrust at 14 mm, same rpm")
    OUT.mkdir(parents=True, exist_ok=True)
    TABLE.write_text(json.dumps(data, indent=1))
    return data


@lru_cache(maxsize=1)
def table():
    if TABLE.exists():
        d = json.loads(TABLE.read_text())
        if d.get("rpm") == RPM_GRID and d.get("e_mm") == E_GRID:
            return d
    return _build_table()


def _interp2(rows, n, e):
    n = min(max(n, RPM_GRID[0]), RPM_GRID[-1]); e = min(max(e, E_GRID[0]), E_GRID[-1])
    col = [float(np.interp(e, E_GRID, r)) for r in rows]
    return float(np.interp(n, RPM_GRID, col))


def k_e(n, e_set, c_total):
    """(k_min, k_max) over the two LOM-1 calibrations at the coupled e_eff(n)"""
    d = table(); e = e_eff(n, e_set, c_total)
    ks = [_interp2(d["k"][cal], n, e) for cal in d["k"]]
    return min(ks), max(ks)


def k_rel(n, e_set, c_total, e_target):
    """(k_min, k_max): LOM-1 thrust at the actual e_eff(n) over the thrust at the target eccentricity, same rpm"""
    d = table(); e = e_eff(n, e_set, c_total)
    ks = [_interp2(d["k"][cal], n, e) / _interp2(d["k"][cal], n, e_target) for cal in d["k"]]
    return min(ks), max(ks)


def thrust(n, T_ref, n_ref, e_set, c_total, which="min"):
    kmin, kmax = k_e(n, e_set, c_total)
    return T_ref * (n / n_ref) ** 2 * (kmin if which == "min" else kmax)


def rpm_for(T_target, T_ref, n_ref, e_set, c_total, which="min"):
    lo, hi = 1000.0, 3200.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if thrust(mid, T_ref, n_ref, e_set, c_total, which) < T_target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


CFD_DKDE = 0.14          # thrust change per mm of e_eff (CFD_results_v18.md section 5, from the e 14 -> 15 sensitivity)


def k_cfd(e):
    """CFD-based thrust factor: -14 % per mm below 14 mm; no credit taken above 14 mm"""
    return 1.0 - CFD_DKDE * max(0.0, E_REF - e)


def preset_for(n, c_total, target=E_REF):
    lo, hi = 6.0, target
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if e_eff(n, mid, c_total) < target:
            lo = mid
        else:
            hi = mid
    return hi


def compliance_study(n, e_set, c_total, T_ref_lo, n_ref, W, factors=(0.75, 1.0, 1.25)):
    """low-edge T/W at rated for c_total x factor with a fixed pre-set (LOM-1 and CFD sensitivities), reported-T rule"""
    out = {}
    T14 = T_ref_lo * (n / n_ref) ** 2
    for f in factors:
        e = e_eff(n, e_set, c_total * f)
        klom = min(k_e(n, e_set, c_total * f)[0], 1.0)
        kc = k_cfd(e)
        tw = lambda k: math.floor(math.floor(T14 * k * 100) / 100 / W * 1000) / 1000
        out[f"{f:.2f}"] = dict(e_eff=e, top_pitch=float(v.schedule_metrics(v.GEOM.with_(e=e * 1e-3))["top"]),
                               k_lom=klom, k_cfd=kc, TW_low_lom=tw(klom), TW_low_cfd=tw(kc),
                               preset_for_14=preset_for(n, c_total * f))
    return out


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    dp = json.loads((ROOT / "docs" / "research" / "design_point.json").read_text(encoding="utf-8"))
    sm = json.loads(re_nan((ROOT / "cfd" / "results" / "cyclo2d_og_prod" / "summary_v18.json").read_text(encoding="utf-8")))
    band = sm["band"]; n_ref = float(band["rpm_ref"])
    T = {k: float(band[k]["T3D_at_ref"]) for k in ("low", "central", "high")}
    e_set = float(dp["static_preset_mm"]); c_tot = float(dp.get("c_total_mm_per_N", 0.0426))
    n_rated = float(dp["rpm_rated"]); W = dp["mass_g"] / 1000 * ms.G0
    ns = np.arange(1700, 2701, 10)
    cur = {k: [thrust(n, T[k], n_ref, e_set, c_tot, "max" if k == "high" else "min") for n in ns] for k in T}
    fix = {k: [T[k] * (n / n_ref) ** 2 for n in ns] for k in T}
    ee = [e_eff(n, e_set, c_tot) for n in ns]
    res = dict(
        e_set_mm=e_set, c_total_mm_per_N=c_tot, n_ref=n_ref, T3D_ref=T,
        e_eff_rated_mm=e_eff(n_rated, e_set, c_tot), k_rated=k_e(n_rated, e_set, c_tot),
        T_rated_coupled=dict(low=thrust(n_rated, T["low"], n_ref, e_set, c_tot, "min"),
                             central=thrust(n_rated, T["central"], n_ref, e_set, c_tot, "min"),
                             high=thrust(n_rated, T["high"], n_ref, e_set, c_tot, "max")),
        rpm_for_10N_fixed_e14=[n_ref * math.sqrt(10 / T["high"]), n_ref * math.sqrt(10 / T["low"])],
        rpm_for_10N_coupled=[rpm_for(10, T["high"], n_ref, e_set, c_tot, "max"), rpm_for(10, T["low"], n_ref, e_set, c_tot, "min")],
        rpm_for_10N_central_coupled=rpm_for(10, T["central"], n_ref, e_set, c_tot, "min"),
        rpm_for_TW25_low_coupled=rpm_for(2.5 * W, T["low"], n_ref, e_set, c_tot, "min"),
        k_vs_rpm={str(int(n)): k_e(n, e_set, c_tot) for n in (1800, 1900, 2000, 2100, 2200, 2284, 2400, 2490, 2515)},
        e_eff_vs_rpm={str(int(n)): e_eff(n, e_set, c_tot) for n in (0, 1800, 2000, 2200, 2284, 2400, 2490, 2515)})
    cs = compliance_study(n_rated, e_set, c_tot, T["low"], n_ref, W)
    res["compliance_pm25"] = cs
    e_floor = E_REF - (1 - 2.625 / (math.floor(T["low"] * (n_rated / n_ref) ** 2 * 100) / 100 / W)) / CFD_DKDE
    res["trim"] = dict(e_eff_min_for_floor_cfd=e_floor, window=[13.95, 14.5], target=[14.0, 14.1],
                       TW_low_at_window_min_cfd=math.floor(math.floor(T["low"] * (n_rated / n_ref) ** 2 * k_cfd(13.95) * 100) / 100 / W * 1000) / 1000,
                       pin_force_rated_N=(E_REF - preset_for(n_rated, c_tot)) / c_tot)
    (OUT / "coupled_thrust.json").write_text(json.dumps(res, indent=1))

    BLUE, ORANGE, INK, INK2, MUTED, GRID, SURF = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "figure.facecolor": SURF, "axes.facecolor": SURF,
                         "savefig.facecolor": SURF, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": MUTED, "xtick.color": INK2, "ytick.color": INK2})
    fig = plt.figure(figsize=(7.4, 10.4))
    gs = fig.add_gridspec(3, 1, height_ratios=[3, 1.2, 2.0], hspace=0.32)
    ax = fig.add_subplot(gs[0]); ax2 = fig.add_subplot(gs[1], sharex=ax); ax3 = fig.add_subplot(gs[2])
    ax.fill_between(ns, cur["low"], cur["high"], color=BLUE, alpha=0.15, lw=0, label="coupled e_eff(rpm): CFD band")
    ax.plot(ns, cur["central"], color=BLUE, lw=2.2, label="coupled e_eff(rpm): central")
    ax.plot(ns, fix["central"], color=MUTED, lw=1.4, ls="--", label="fixed e = 14 mm: central (T ∝ rpm²)")
    ax.plot(ns, fix["low"], color=MUTED, lw=1.0, ls=":", label="fixed e = 14 mm: low edge")
    ax.axhline(10, color=INK, lw=1.0, ls="--"); ax.text(1705, 10.15, "10 N (official)", fontsize=8.8, color=INK2)
    ax.axhline(2.5 * W, color=ORANGE, lw=1.0, ls="--")
    ax.text(1705, 2.5 * W + 0.15, f"T/W 2.5 at {dp['mass_g']:.1f} g ({2.5 * W:.2f} N)", fontsize=8.8, color=INK2)
    ax.axvline(n_rated, color=INK2, lw=0.9, ls=":")
    r10 = res["rpm_for_10N_coupled"]
    ax.plot([r10[1]], [10], "o", color=BLUE, ms=6, mec="white")
    ax.annotate(f"10 N at the low edge: {math.ceil(r10[1])} rpm\n(fixed-e estimate {math.ceil(res['rpm_for_10N_fixed_e14'][1])} rpm)",
                (r10[1], 10), (1720, 14.0), fontsize=8.6, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED))
    Tr = res["T_rated_coupled"]
    ax.annotate(f"rated {n_rated:.0f} rpm: {math.floor(Tr['central'] * 100) / 100:.2f} N central,\n"
                f"{math.floor(Tr['low'] * 100) / 100:.2f}–{math.floor(Tr['high'] * 100) / 100:.2f} N band",
                (n_rated, Tr["central"]), (2190, 16.4), fontsize=8.6, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED))
    ax.set_ylabel("Thrust, 3D (N)"); ax.set_ylim(6, 18); ax.grid(color=GRID)
    ax.legend(loc="upper left", fontsize=8.2, frameon=False)
    ax.set_title("Thrust vs rotor speed with the offset–speed coupling (12.4 mm pre-set, CAD v21.1)", loc="left", fontsize=10.5)
    ax2.plot(ns, ee, color=ORANGE, lw=2)
    ax2.axhline(14.0, color=MUTED, lw=0.9, ls="--"); ax2.text(1705, 14.03, "14 mm (CFD geometry)", fontsize=8.4, color=INK2)
    for f, ls in ((0.75, ":"), (1.25, "--")):
        ax2.plot(ns, [e_eff(n, e_set, c_tot * f) for n in ns], color=ORANGE, lw=1.1, ls=ls,
                 label=f"c_total {'−' if f < 1 else '+'}25 %")
    ax2.legend(loc="upper left", fontsize=8, frameon=False)
    ax2.set_ylabel("e_eff (mm)"); ax2.set_xlabel("Rotor speed (rpm)"); ax2.grid(color=GRID); ax2.set_ylim(12.6, 14.8)
    # panel 3: low-edge T/W at rated vs compliance
    fs = np.linspace(0.70, 1.30, 61)
    twl = lambda k: math.floor(T["low"] * (n_rated / n_ref) ** 2 * k * 100) / 100 / W
    ax3.plot(fs, [twl(min(k_e(n_rated, e_set, c_tot * f)[0], 1.0)) for f in fs], color=BLUE, lw=2,
             label=f"pre-set fixed at {e_set:.1f} mm, LOM-1 sensitivity")
    ax3.plot(fs, [twl(k_cfd(e_eff(n_rated, e_set, c_tot * f))) for f in fs], color=ORANGE, lw=2,
             label="pre-set fixed, CFD sensitivity (−14 %/mm)")
    ax3.plot(fs, [twl(1.0) for f in fs], color=INK, lw=1.4, ls="--", label="slot trimmed at build to e_eff 14.0 mm")
    ax3.axhline(2.625, color=INK2, lw=1.0, ls=":"); ax3.text(0.705, 2.628, "2.5 + 5 % = 2.625", fontsize=8.4, color=INK2)
    ax3.axvspan(0.75, 1.25, color=MUTED, alpha=0.08, lw=0)
    c75 = cs["0.75"]
    ax3.annotate(f"−25 %: e_eff {c75['e_eff']:.2f} mm,\nT/W {c75['TW_low_cfd']:.3f} (CFD) / {c75['TW_low_lom']:.3f} (LOM-1)",
                 (0.75, c75["TW_low_cfd"]), (0.80, 2.53), fontsize=8.4, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED))
    ax3.set_xlabel("Compliance c_total ÷ nominal (0.0426 mm/N)"); ax3.set_ylabel(f"T/W, low edge, {n_rated:.0f} rpm")
    ax3.set_ylim(2.45, 2.72); ax3.grid(color=GRID); ax3.legend(loc="lower right", fontsize=8, frameon=False)
    fig.text(0.01, 0.005, "T = production CFD band at 2284 rpm × (n/2284)² × k_e(n); k_e = LOM-1 thrust at e_eff(n) ÷ thrust at 14 mm "
             "(lower of the two calibrations; upper for the high edge). Source: tools/cyclo/coupled_thrust.py.",
             fontsize=7.6, color=INK2, wrap=True)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.96, bottom=0.08)
    fig.savefig(OUT / "s6_thrust_vs_rpm_coupled.png", dpi=200); fig.savefig(OUT / "s6_thrust_vs_rpm_coupled.pdf")
    plt.close(fig)
    print(json.dumps(res, indent=1))


def re_nan(t):
    import re
    return re.sub(r"\bNaN\b", "null", t)


if __name__ == "__main__":
    main()
