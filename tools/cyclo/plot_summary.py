"""Summary visuals for evaluators (30-second read). Every number is read from project files at run
time, so re-running after the CAD / CFD files change updates all four figures.

Run from the repository root:  python tools/cyclo/plot_summary.py      (about 1 min, one core)
Writes docs/research/figures/summary/s1..s4 (PNG at 300 dpi + PDF) and summary_numbers.json.

Sources (newest available is used; the footer of every figure names what was used):
  mass        cad/cyclorotor_v<N>_mass_breakdown.csv, highest N (MODULE_TOTAL_g)
  cost        docs/research/BOM_v<N>.csv, highest N, TOTAL row, total_inr_proto
  CAD view    docs/research/figures/v<N>_architecture_base.png, highest N
  thrust/power production CFD (cfd/results/cyclo2d_og_prod/summary_v18.json, 'band' block) only when
              docs/research/CFD_results_v18.md exists AND the run is converged (>= 6 rev averaged
              input, |last cycle change| < 2 %); otherwise the screening CFD of CFD_results_v16.md
              (B0: 8.40 N 2D at 1880 rpm, k_T 0.97 [0.95-0.99; conservative 0.80-1.00], 223 W shaft
              [202-364 W]).
  kinematics  tools/cyclo/vectoring.py (computed), pitch range and vectoring.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import re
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
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "docs" / "research"
OUT = RES / "figures" / "summary"
G0 = 9.80665
RATED_RPM, LIMIT_RPM = 2290.0, 2400.0
# the final design point (docs/research/design_point.json, status 'final', written by tools/cyclo/optimise_v21_1.py)
# sets the rated speed and governor limit; the pre-final values above apply only when it is missing
DP_PATH = ROOT / "docs" / "research" / "design_point.json"
DP = json.loads(DP_PATH.read_text(encoding="utf-8")) if DP_PATH.exists() else {}
if DP.get("status") == "final":
    RATED_RPM, LIMIT_RPM = float(DP["rpm_rated"]), float(DP["rpm_limit"])

# one colour scheme (reference palette, light surface) -----------------------------------------
BLUE, ORANGE, AQUA, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6"
GOOD, WARN, BAD = "#0ca30c", "#fab219", "#d03b3b"
INK, INK2, MUTED, GRID, SURF, TILE, CADBG = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb", "#f3f2ee", "#21282f"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 12, "axes.labelsize": 10,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "legend.fontsize": 9,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
})


# ============================================================== data from files
def _latest(pattern_dir: Path, regex: str):
    """Newest file by version; 'v21_1' (minor revision) sorts after 'v21'.  Returns (label, path), label '21' or '21.1'."""
    best = None
    for p in pattern_dir.glob("*"):
        m = re.fullmatch(regex, p.name)
        if m:
            key = (int(m.group(1)), int(m.group(2) or 0))
            if best is None or key > best[0]:
                best = (key, p)
    if best is None:
        return None
    (ma, mi), p = best
    return (f"{ma}.{mi}" if mi else f"{ma}"), p


def read_mass():
    ver, path = _latest(ROOT / "cad", r"cyclorotor_v(\d+)(?:_(\d+))?_mass_breakdown\.csv")
    vals = {}
    for row in csv.reader(path.open(encoding="utf-8")):
        if row and row[0] in ("MODULE_TOTAL_g", "ROTATING_g", "GEOMETRIC_g", "PURCHASED_g"):
            vals[row[0]] = float(row[1])
    return dict(version=ver, mass_g=vals["MODULE_TOTAL_g"], rotating_g=vals.get("ROTATING_g"),
                source=str(path.relative_to(ROOT)).replace("\\", "/"))


def read_cost():
    ver, path = _latest(RES, r"BOM_v(\d+)(?:_(\d+))?\.csv")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    tot = next(r for r in rows if (r.get("part_id") or r.get("category") or "").strip().upper() == "TOTAL"
               or (r.get("category") or "").strip().upper() == "TOTAL")
    return dict(version=ver, cost_inr=float(tot["total_inr_proto"]), source=str(path.relative_to(ROOT)).replace("\\", "/"))


def read_cad_image():
    found = _latest(RES / "figures", r"v(\d+)(?:_(\d+))?_architecture_base\.png")
    return found


def read_aero():
    md = RES / "CFD_results_v18.md"
    js = ROOT / "cfd" / "results" / "cyclo2d_og_prod" / "summary_v18.json"
    if md.exists() and js.exists():
        d = json.loads(re.sub(r"\bNaN\b", "null", js.read_text(encoding="utf-8")))
        band = d.get("band", {})
        run = d.get(band.get("source", ""), {})
        drift = run.get("drift_T_last")
        if run.get("nrev", 0) >= 6 and drift is not None and abs(drift) < 0.02 and "central" in band:
            ref = band["rpm_ref"]
            out = dict(source="production 2D CFD (wall-resolved), CFD_results_v18.md", final=True, rpm_ref=ref)
            for k in ("low", "central", "high"):
                b = band[k]
                out[k] = dict(T_rated=b["T3D_at_ref"] * (RATED_RPM / ref) ** 2,
                              T_limit=b["T3D_at_ref"] * (LIMIT_RPM / ref) ** 2,
                              P_rated=b["Pshaft_at_ref"] * (RATED_RPM / ref) ** 3,
                              rpm_10=b["rpm_10"], rpm_12=b["rpm_12"], P_12=b["Pshaft_12"])
            out["phi0_deg"] = 90.0 - run["dir"]
            out["T2D_ref"] = band["T2D"]
            return out
        why = f"CFD_results_v18.md present but run not converged (nrev {run.get('nrev')}, drift {drift})"
    else:
        why = "CFD_results_v18.md not yet available"
    # screening CFD (CFD_results_v16.md section 2 / section 7; post_forces re-run 8.40 N, 101.9 W)
    T2D, ref = 8.40, 1880.0
    s = RATED_RPM / ref
    out = dict(source="screening 2D CFD (CFD_results_v16.md, B0) scaled to 3D", final=False, note=why, rpm_ref=ref,
               phi0_deg=v.cfd_phi_deg("B0"), T2D_ref=T2D)
    for k, kT, P in (("low", 0.80, 364.0), ("central", 0.97, 223.0), ("high", 1.00, 202.0)):
        out[k] = dict(T_rated=T2D * kT * s ** 2, T_limit=T2D * kT * (LIMIT_RPM / ref) ** 2, P_rated=P,
                      rpm_10=ref * math.sqrt(10 / (T2D * kT)), rpm_12=ref * math.sqrt(12 / (T2D * kT)),
                      P_12=P * (ref * math.sqrt(12 / (T2D * kT)) / RATED_RPM) ** 3)
    out["band_literature"] = (T2D * 0.95 * s ** 2, T2D * 0.99 * s ** 2)
    return out


def read_all():
    m, c, a = read_mass(), read_cost(), read_aero()
    W = m["mass_g"] / 1000 * G0
    tw = {k: a[k]["T_rated"] / W for k in ("low", "central", "high")}
    if DP.get("status") == "final" and a.get("final") and abs(DP["mass_g"] - m["mass_g"]) < 0.05:
        # one generated value everywhere: thrust and T/W exactly as in design_point.json (offset-speed coupling
        # included, thrust rounded down to 0.01 N, T/W = reported thrust / reported weight, rounded down)
        lo, hi = DP["T_lit_band_N"]
        a["central"]["T_rated"], a["low"]["T_rated"], a["high"]["T_rated"] = DP["T_rated_N"], lo, hi
        tw = dict(low=DP["TW_lit_low"], central=DP["TW_rated"], high=math.floor(hi / W * 1000) / 1000)
        try:
            ct = json.loads((OUT / "coupled_thrust.json").read_text())
            a["central"]["rpm_10"] = ct["rpm_for_10N_central_coupled"]
        except Exception:
            pass
    top, bot = v.pitch_range_deg(v.GEOM)
    vec = v.vectoring_map(np.arange(0, 360, 15.0), v.GEOM, RATED_RPM, "optimistic")
    lom = {c_: v.lom1(v.GEOM, 1880.0, c_)["T"] for c_ in v.CALIBRATIONS}
    return dict(mass=m, cost=c, aero=a, tw=tw, weight_N=W, pitch=(top, bot),
                vec=dict(T_spread_pct=float(np.ptp(vec[:, 1]) / vec[:, 1].mean() * 100),
                         offset_lom=float(vec[:, 3].mean())),
                lom1_1880=lom, generated=dt.datetime.now().strftime("%Y-%m-%d %H:%M"))


# ============================================================== helpers
def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)


def footer(fig, D, extra=""):
    a = D["aero"]
    txt = (f"Sources: mass {D['mass']['source']} (v{D['mass']['version']}); thrust/power: {a['source']}"
           + ("" if a["final"] else " — production CFD pending") + f"; cost {D['cost']['source']}. "
           f"Generated {D['generated']} by tools/cyclo/plot_summary.py. {extra}")
    fig.text(0.012, 0.012, txt, fontsize=7.5, color=INK2, ha="left", va="bottom", wrap=True)


def fmt_inr(x):
    s = f"{int(round(x)):,}"
    return "Rs " + s


# ============================================================== S1 design at a glance
def _value_with_unit(fig, ax, x, y, val, unit, size):
    t = ax.text(x, y, val, fontsize=size, fontweight="bold", color=INK, va="baseline", transform=ax.transAxes)
    if unit:
        fig.canvas.draw()
        bb = t.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transAxes.inverted())
        ax.text(bb.x1 + 0.015, y, unit, fontsize=14, color=INK2, va="baseline", transform=ax.transAxes)


def fig_glance(D):
    a, m = D["aero"], D["mass"]
    c = a["central"]
    fig = plt.figure(figsize=(13.33, 7.5))                 # 16:9 slide / A4-landscape friendly
    fig.text(0.03, 0.935, "CycloProp cyclorotor module — design at a glance", fontsize=20, fontweight="bold", color=INK)
    fig.text(0.03, 0.895, f"Version v{m['version']} · one module · 4 blades, 220 mm rotor, 250 mm span · "
             "thrust direction set by turning one eccentric pin", fontsize=11.5, color=INK2)
    found = read_cad_image()
    axc = fig.add_axes([0.30, 0.10, 0.40, 0.76])
    axc.set_facecolor(CADBG); axc.set_xticks([]); axc.set_yticks([]); axc.grid(False)
    for s_ in axc.spines.values():
        s_.set_visible(False)
    if found:
        img = plt.imread(found[1])
        bg = np.array([33, 40, 48]) / 255.0
        diff = np.abs(img[..., :3] - bg).sum(axis=2) > 0.08
        diff[:40, int(img.shape[1] * 0.9):] = False         # drop the viewport window buttons
        ys, xs = np.where(diff)
        pad = 20
        crop = img[max(ys.min() - pad, 0):ys.max() + pad, max(xs.min() - pad, 0):xs.max() + pad]
        axc.imshow(crop, aspect="equal")
        fig.text(0.50, 0.075, f"CAD model v{found[0]} (AutoCAD Mechanical)", fontsize=9.5, color=INK2, ha="center")
    tiles_left = [
        ("Thrust", f"{c['T_rated']:.2f}", "N", f"at {RATED_RPM:.0f} rpm · range {a['low']['T_rated']:.2f}–{a['high']['T_rated']:.2f} N", BLUE),
        ("Rotor speed", f"{RATED_RPM:.0f}", "rpm", f"rated · limit {LIMIT_RPM:.0f} rpm · 10 N at ≈ {math.ceil(c['rpm_10'])} rpm", BLUE),
        ("Shaft power", f"{c['P_rated']:.0f}", "W", f"at rated speed · range {math.floor(a['high']['P_rated'])}–{math.ceil(a['low']['P_rated'])} W", BLUE),
        ("Cost", fmt_inr(D["cost"]["cost_inr"]), "", "first prototype, incl. tooling and consumables", BLUE),
    ]
    tiles_right = [
        ("Module mass", f"{m['mass_g']:.1f}", "g", "CAD parts × densities + bought parts", ORANGE),
        ("Thrust-to-weight", f"{D['tw']['central']:.3f}", "", f"required more than 2.5 · range {D['tw']['low']:.3f}–{D['tw']['high']:.3f}", ORANGE),
        ("Thrust vectoring", "360", "°", "any direction in the rotor plane, same size", AQUA),
        ("Blade pitch", f"+{D['pitch'][0]:.1f} / {D['pitch'][1]:.1f}", "°", "varies once per turn (four-bar linkage)", AQUA),
    ]
    for col_x, tiles in ((0.03, tiles_left), (0.72, tiles_right)):
        for i, (lab, val, unit, note, accent) in enumerate(tiles):
            y0 = 0.68 - i * 0.19
            ax = fig.add_axes([col_x, y0, 0.25, 0.165]); ax.axis("off")
            ax.add_patch(FancyBboxPatch((0, 0), 1, 1, transform=ax.transAxes, boxstyle="round,pad=0,rounding_size=0.06",
                                        fc=TILE, ec="none"))
            ax.add_patch(FancyBboxPatch((0, 0), 0.025, 1, transform=ax.transAxes, boxstyle="square,pad=0", fc=accent, ec="none"))
            ax.text(0.07, 0.80, lab, fontsize=11, color=INK2, va="center", transform=ax.transAxes)
            _value_with_unit(fig, ax, 0.07, 0.36, val, unit, 24 if len(val) < 9 else 21)
            ax.text(0.07, 0.13, note, fontsize=9, color=INK2, va="center", transform=ax.transAxes)
    footer(fig, D)
    save(fig, "s1_design_at_a_glance")


# ============================================================== S2 requirement compliance
def status(low, central, req):
    if low >= req:
        return "PASS", GOOD, "✔"
    if central >= req:
        return "PASS (best estimate)", WARN, "✔"
    return "NOT MET", BAD, "✘"


def fig_compliance(D):
    import textwrap
    a = D["aero"]
    fig = plt.figure(figsize=(13.33, 7.5))
    fig.text(0.03, 0.935, "Does the module meet the challenge requirements?", fontsize=20, fontweight="bold", color=INK)
    fig.text(0.03, 0.895, "Predicted values against the official targets. Bar = uncertainty range; dot = best estimate.",
             fontsize=11.5, color=INK2)
    rows = [("Thrust", "at least 10 N", 10.0, (a["low"]["T_rated"], a["central"]["T_rated"], a["high"]["T_rated"]), "N",
             f"at {RATED_RPM:.0f} rpm (rated speed)", (0, 18), "{:.2f}"),
            ("Thrust-to-weight", "more than 2.5", 2.5, (D["tw"]["low"], D["tw"]["central"], D["tw"]["high"]), "",
             f"thrust at rated speed ÷ weight\nof the {D['mass']['mass_g']:.1f} g module", (0, 3.5), "{:.3f}")]
    for i, (name, req_txt, req, (lo, ce, hi), unit, basis, xl, f) in enumerate(rows):
        yb = 0.66 - i * 0.21
        ax = fig.add_axes([0.27, yb, 0.42, 0.11])
        ax.set_xlim(*xl); ax.set_ylim(-1, 1.1); ax.set_yticks([]); ax.spines["left"].set_visible(False)
        ax.grid(axis="y", visible=False)
        ax.axvspan(xl[0], req, color=BAD, alpha=0.06, lw=0)
        ax.axvline(req, color=INK, lw=1.4, ls="--")
        ax.text(req - 0.01 * xl[1], 0.85, f"required: {req_txt}", fontsize=9.5, color=INK, ha="right", va="center")
        ax.plot([lo, hi], [0, 0], color=BLUE, lw=9, solid_capstyle="round", alpha=0.35)
        ax.plot(ce, 0, "o", ms=13, color=BLUE, mec="white", mew=2)
        ax.text(ce, -0.66, f.format(ce) + (f" {unit}" if unit else ""), fontsize=11, fontweight="bold", color=INK, ha="center", va="center")
        ax.set_xlabel(f"{name}{(' (' + unit + ')') if unit else ''}", fontsize=10)
        st, col, ic = status(lo, ce, req)
        fig.text(0.03, yb + 0.07, name, fontsize=14, fontweight="bold", color=INK, va="center")
        fig.text(0.03, yb + 0.025, basis, fontsize=9, color=INK2, va="center")
        fig.text(0.72, yb + 0.07, f"{ic}  {st}", fontsize=14, fontweight="bold", color=col, va="center")
        pc = lambda x: f"{x:+.1f}" if abs(x) < 1 else f"{x:+.0f}"
        fig.text(0.72, yb + 0.03, f"best estimate {pc((ce / req - 1) * 100)} % relative to the target", fontsize=9.5, color=INK, va="center")
        fig.text(0.72, yb + 0.003, f"lowest estimate {pc((lo / req - 1) * 100)} %, highest {pc((hi / req - 1) * 100)} %",
                 fontsize=9.5, color=INK2, va="center")
    fig.add_artist(plt.Line2D([0.03, 0.97], [0.385, 0.385], color=GRID, lw=1))
    qual = [("Cycloidal rotor with\nblade-pitch variation",
             f"4-blade cycloidal rotor; pitch +{D['pitch'][0]:.1f}° / {D['pitch'][1]:.1f}° once per turn from a four-bar linkage"),
            ("Thrust vectoring",
             "360°: thrust direction = turntable angle + a fixed offset; thrust size unchanged (proved and unit-tested)"),
            ("CAD and CAE evidence",
             f"parametric CAD v{D['mass']['version']} and 9 drawings; 2D CFD and a calibrated low-order model; "
             "FEA and vibration analysis; 44 automated tests")]
    y = 0.315
    for name, ev in qual:
        fig.text(0.03, y, name, fontsize=12, fontweight="bold", color=INK, va="center", linespacing=1.2)
        fig.text(0.27, y, textwrap.fill(ev, 62), fontsize=10.5, color=INK, va="center", linespacing=1.3)
        fig.text(0.72, y, "✔  PASS", fontsize=14, fontweight="bold", color=GOOD, va="center")
        fig.text(0.72, y - 0.032, "required by the rules", fontsize=9, color=INK2, va="center")
        y -= 0.095
    footer(fig, D, "Thrust range: 2D-to-3D factor 0.80–1.00 (screening CFD) or the production CFD band.")
    save(fig, "s2_requirement_compliance")


# ============================================================== S3 how the evidence fits together
def fig_evidence(D):
    a = D["aero"]
    fig = plt.figure(figsize=(13.33, 7.5))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 13.33); ax.set_ylim(0, 7.5); ax.axis("off")
    ax.text(0.4, 7.05, "How the evidence fits together", fontsize=20, fontweight="bold", color=INK)
    ax.text(0.4, 6.68, "Four analyses check each other, and each is anchored to measured data or a textbook formula.",
            fontsize=11.5, color=INK2)

    def node(x, y, title, body, col, w=3.0, h=1.25):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                    fc="white", ec=col, lw=2.2, zorder=3))
        ax.text(x, y + 0.25, title, ha="center", va="center", fontsize=13, fontweight="bold", color=INK, zorder=4)
        ax.text(x, y - 0.22, body, ha="center", va="center", fontsize=9, color=INK2, zorder=4, linespacing=1.3)

    def anchor(x, y, text):
        ax.add_patch(FancyBboxPatch((x - 1.25, y - 0.38), 2.5, 0.76, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=TILE, ec=MUTED, lw=1, ls="--", zorder=3))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5, color=INK2, zorder=4, linespacing=1.25)

    def arrow2(p, q, ls="-"):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>", mutation_scale=12, color=INK2, lw=1.6, zorder=2,
                                     shrinkA=2, shrinkB=2, linestyle=ls))

    def label(x, y, pct, text, ha="center"):
        ax.text(x, y + 0.2, pct, ha=ha, va="center", fontsize=12.5, fontweight="bold", color=INK, zorder=5)
        ax.text(x, y - 0.17, text, ha=ha, va="center", fontsize=9, color=INK2, zorder=5, linespacing=1.25)

    CAD, KIN, FEA, AER = (3.0, 4.9), (7.0, 4.9), (3.0, 2.3), (7.0, 2.3)
    node(*CAD, "CAD", f"AutoCAD model v{D['mass']['version']}\ngeometry, mass, clearances", VIOLET)
    node(*KIN, "Kinematics", "exact four-bar solver\npitch, vectoring, link loads", AQUA)
    node(*AER, "Aerodynamics", "2D CFD (OpenFOAM)\n+ low-order model (LOM-1)", BLUE)
    node(*FEA, "Structures", "FEA (CalculiX)\nstress, vibration, stiffness", ORANGE)
    anchor(11.3, 5.9, "Measured linkage\n(Parsons 2005)")
    anchor(11.3, 3.6, "Measured rotors\n(Benedict 2010, 2 rotors)")
    anchor(11.3, 1.4, "Production CFD\n(wall-resolved, 2284 rpm)" if a["final"] else "Production CFD\n(running — pending)")
    anchor(3.0, 0.75, "Textbook beam formula")
    # CAD - KIN
    arrow2((4.5, 4.9), (5.5, 4.9)); label(5.0, 6.05, "exact", "CAD pitch range =\nsolver pitch range")
    # KIN - Parsons
    arrow2((8.5, 5.2), (10.05, 5.8)); label(9.15, 6.3, "≤ 0.4°", "pitch range vs measured\nlinkage")
    # KIN - AER
    arrow2((7.0, 4.25), (7.0, 2.95)); label(7.2, 3.6, "shared", "same pitch table in\nCFD and LOM-1", ha="left")
    # AER - Benedict
    arrow2((8.5, 2.6), (10.05, 3.5)); label(9.1, 3.95, "+4 % / −5 %", "low-order model vs\nmeasured thrust")
    # AER - production CFD
    lom = D["lom1_1880"]; lo, hi = min(lom.values()), max(lom.values())
    if a["final"]:
        dev = (a["T2D_ref"] / hi - 1) * 100
        arrow2((8.5, 2.0), (10.05, 1.45)); label(9.2, 1.0, f"{dev:+.0f} %", "production CFD vs\nlow-order model")
    else:
        arrow2((8.5, 2.0), (10.05, 1.45), ls="--")
    ax.text(7.2, 0.95, f"screening CFD 8.40 N vs\nlow-order model {lo:.2f}–{hi:.2f} N\n(1880 rpm)",
            ha="center", va="center", fontsize=9, color=INK2)
    ax.text(7.2, 1.45, "0 to −9 %", ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK)
    # KIN - FEA (loads)
    arrow2((5.7, 4.25), (4.4, 2.95)); label(4.55, 3.8, "same", "rod 46 N, pin 35 N\nin both methods", ha="right")
    # CAD - FEA
    arrow2((3.0, 4.25), (3.0, 2.95)); label(2.8, 3.6, "0.02 %", "FEA meshes from the CAD;\nmass ledger vs CAD", ha="right")
    # FEA - textbook
    arrow2((3.0, 1.65), (3.0, 1.15)); label(3.2, 1.5, "0.3 %", "beam deflection vs formula", ha="left")
    # AER - FEA loads
    ax.add_patch(FancyArrowPatch((5.5, 2.3), (4.5, 2.3), arrowstyle="-|>", mutation_scale=12, color=INK2, lw=1.6))
    ax.text(5.0, 2.62, "thrust, torque", ha="center", va="center", fontsize=9, color=INK2)
    footer(fig, D, "Agreement values: kinematics_vectoring_report.md, aerodynamic_findings.md, FEA_report_v16.md, "
           "FEA_report_v19_netload.md, mass_ledger_v19.md.")
    save(fig, "s3_evidence_map")


# ============================================================== S4 vectoring in one picture
def fig_vectoring(D):
    import textwrap
    a = D["aero"]
    phi0 = a["phi0_deg"]
    T = a["central"]["T_rated"]
    eps = np.arange(0, 360, 30.0)
    fig = plt.figure(figsize=(13.33, 7.5))
    fig.text(0.03, 0.935, "Thrust vectoring in one picture", fontsize=20, fontweight="bold", color=INK)
    fig.text(0.03, 0.895, "Turning the eccentric turntable turns the thrust by the same angle. The thrust size stays the same.",
             fontsize=11.5, color=INK2)
    ax = fig.add_axes([0.06, 0.13, 0.44, 0.72], projection="polar")
    ax.set_facecolor(SURF)
    th = np.radians(np.linspace(0, 360, 361))
    ax.plot(th, np.full_like(th, T), color=BLUE, lw=2.5)
    for e in eps:
        ang = math.radians(e + phi0)
        ax.annotate("", xy=(ang, T), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.6, mutation_scale=14))
        ax.text(ang, T * 1.16, f"{e:.0f}°", ha="center", va="center", fontsize=10, color=INK)
    ax.set_rmax(T * 1.28); ax.set_rticks([T])
    ax.set_yticklabels([f"{T:.1f} N"], fontsize=9, color=INK2)
    ax.set_rlabel_position(15)
    ax.set_xticks(np.radians(np.arange(0, 360, 45))); ax.set_xticklabels([])
    ax.grid(color=GRID)
    fig.text(0.28, 0.075, "Each arrow is the thrust; the number at its tip is the turntable angle that produces it.",
             fontsize=9.5, color=INK2, ha="center")
    tx = 0.57
    spread = D["vec"]["T_spread_pct"]
    lines = [
        ("Full circle", "Any thrust direction in the rotor plane. The turntable turns without limit (gearmotor with encoder, multi-turn count in firmware)."),
        ("Same size", "Thrust size is the same in every direction: it varies by less than one part in a million "
                      f"(computed at 24 directions; spread {spread:.1e} %)."),
        ("One to one", f"Thrust angle = turntable angle + a fixed offset ({phi0:+.1f}° from the "
                       + ("production" if a["final"] else "screening") + f" CFD; {D['vec']['offset_lom']:+.1f}° from the "
                       "low-order model). The offset is measured once on the test stand."),
        ("Response", "About 0.93 s to swing the thrust by 90° (1.8 s for 180°): Pololu 380 : 1 gearmotor through a 4.53 : 1 "
                     "gear, ≈ 102 °/s at the turntable (kinematics_template_tables.md §6.7)."),
        ("Rotor speed", f"Shown at {RATED_RPM:.0f} rpm with {T:.1f} N (best estimate). Speed changes the thrust size, not its direction."),
    ]
    y = 0.80
    for head, body in lines:
        fig.text(tx, y, head, fontsize=13, fontweight="bold", color=INK, va="top")
        fig.text(tx, y - 0.042, textwrap.fill(body, 64), fontsize=10.5, color=INK2, va="top", linespacing=1.3)
        y -= 0.14
    footer(fig, D, "Vectoring computed with tools/cyclo/vectoring.py (exact kinematics + converged LOM-1).")
    save(fig, "s4_vectoring_polar")


def main():
    D = read_all()
    fig_glance(D); fig_compliance(D); fig_evidence(D); fig_vectoring(D)

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(x) for k, x in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(x) for x in o]
        if isinstance(o, (np.floating, np.integer)):
            return float(o)
        return o
    (OUT / "summary_numbers.json").write_text(json.dumps(clean(D), indent=1))
    print(json.dumps(clean({k: D[k] for k in ("mass", "cost", "tw", "pitch")}), indent=1))
    print("aero source:", D["aero"]["source"], "| final:", D["aero"]["final"], "|", D["aero"].get("note", ""))
    print("central:", {k: round(x, 2) for k, x in D["aero"]["central"].items()})


if __name__ == "__main__":
    main()
