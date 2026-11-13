"""BOM / mass report figures (print, 300 dpi PNG + SVG), dataviz method.
Run from the repo root:  python docs/research/figures/bom/make_bom_figs.py
Input: docs/research/BOM_v19.csv if it exists, else docs/research/BOM_v18.csv (column
mass_v19_projected_g, or mass_v19_cad_g when present). Waterfall history numbers are
quoted from cad_v16/v17/v18 reports, mass_ledger_v18.md and handover/bom-manufacturing.md.
Palette: default dataviz reference palette (validated: slots 1-3 light; blue/red pair)."""
import os, csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
import argparse as _ap
_p = _ap.ArgumentParser(); _p.add_argument("--bom"); _p.add_argument("--cad"); _p.add_argument("--out")
ARGS = _p.parse_args()
OUTDIR = ARGS.out or HERE
RES = os.path.join(ROOT, "docs", "research")
G = 9.80665

# ---- tokens (palette.md, light) ----
SURF, INK, INK2, MUTED = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
GRID, AXIS = "#e1e0d9", "#c3c2b7"
S1, S2, S3, S8 = "#2a78d6", "#eb6834", "#1baf7a", "#e34948"
CRIT = "#d03b3b"
plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 8.5,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.6, "axes.labelcolor": INK2,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
    "xtick.major.size": 0, "ytick.major.size": 0, "axes.titlecolor": INK,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "legend.frameon": False, "legend.fontsize": 8, "text.color": INK2,
})

def style(ax, grid_axis="x"):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    if grid_axis == "x": ax.spines["left"].set_visible(False)
    ax.grid(axis=grid_axis, color=GRID, lw=0.6, ls="-"); ax.set_axisbelow(True)

def title(fig, t, sub):
    fig.text(0.012, 0.975, t, fontsize=11, weight="bold", color=INK, va="top")
    fig.text(0.012, 0.915, sub, fontsize=8.5, color=INK2, va="top")

def rbar(ax, fig, base, length, pos, thick, color, horizontal=True):
    """Bar with a rounded data-end (~4 px at 300 dpi scale) and a square baseline end."""
    fig.canvas.draw()
    tr = ax.transData
    (x0, y0), (x1, y1) = tr.transform((0, 0)), tr.transform((1, 1))
    px_x, px_y = abs(x1 - x0), abs(y1 - y0)            # pixels per data unit
    rpx = 4 * fig.dpi / 96                              # 4 css px
    if length == 0: return
    sgn = 1 if length > 0 else -1
    if horizontal:
        r = min(rpx / px_x, abs(length) / 2)
        ax.add_patch(FancyBboxPatch((base if sgn > 0 else base + length, pos - thick / 2), abs(length), thick,
                     boxstyle=f"round,pad=0,rounding_size={r}", mutation_aspect=px_x / px_y, fc=color, ec="none", lw=0))
        ax.add_patch(Rectangle((base if sgn > 0 else base - r, pos - thick / 2), r if sgn > 0 else r, thick, fc=color, ec="none", lw=0)
                     if sgn > 0 else Rectangle((base - r, pos - thick / 2), r, thick, fc=color, ec="none", lw=0))
    else:
        r = min(rpx / px_y, abs(length) / 2)
        lo = base if sgn > 0 else base + length
        ax.add_patch(FancyBboxPatch((pos - thick / 2, lo), thick, abs(length),
                     boxstyle=f"round,pad=0,rounding_size={r}", mutation_aspect=px_y / px_x, fc=color, ec="none", lw=0))
        # square the baseline end
        ax.add_patch(Rectangle((pos - thick / 2, base if sgn > 0 else base - r), thick, r, fc=color, ec="none", lw=0))

def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUTDIR, f"{name}.{ext}"), dpi=300)
    plt.close(fig)

# ---- data ----
import glob as _glob, re as _re
vnum = lambda t: float(t.replace("_", "."))
_boms = [(vnum(m_.group(1)), f) for f in _glob.glob(os.path.join(RES, "BOM_v*.csv")) for m_ in [_re.match(r"BOM_v(\d+(?:_\d+)?)\.csv$", os.path.basename(f))] if m_]
bom_path = ARGS.bom or max(_boms)[1]
rows = [r for r in csv.DictReader(open(bom_path, encoding="utf-8")) if r["item"]]
_cadcols = sorted((vnum(c[6:-6]), c, c[6:-6]) for c in rows[0] if c.startswith("mass_v") and c.endswith("_cad_g") and _re.fullmatch(r"\d+(_\d+)?", c[6:-6]))
mcol = _cadcols[-1][1] if _cadcols and _cadcols[-1][0] >= 19 else "mass_v19_projected_g"
CADV = _cadcols[-1][0] if mcol != "mass_v19_projected_g" else None
CADT = _cadcols[-1][2] if CADV else None; CADL = CADT.replace("_", ".") if CADV else None
PREVT = _cadcols[-2][2] if CADV and len(_cadcols) > 1 else None; PREVL = PREVT.replace("_", ".") if PREVT else None
FINAL = bool(CADV and CADV > 21)   # v21.1+: design point 2490 rpm, 14.68 N central / 13.21 N low edge, floor 2.625 (design_point.json)
RPM = None
if FINAL:   # read the final design point; nothing typed by hand
    import json as _json
    _dp = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "design_point.json"), encoding="utf-8"))
    T_C, T_L, RPM, FLOOR = float(_dp["T_rated_N"]), float(_dp["T_lit_band_N"][0]), int(_dp["rpm_rated"]), 2.625
else:
    T_C, T_L, FLOOR = 12.0, 12.0, 2.5
SUB = [("Rotor and blades", ("Blade", "Spar", "PivotBushing", "Spider", "Hub", "MainShaft", "BossDoubler")),
       ("Frame", ("SidePlate", "Standoff", "BearingCartridge", "Strut", "MotorPad", "MotorRiser")),
       ("Drivetrain", ("Motor", "Pulley", "Belt")),
       ("Pitch mechanism", ("Crank", "Rod_", "Rod", "VectorTurntable", "TurntableInsert", "EccentricPin", "EccStop", "TurntableSpigot")),
       ("Bearings", ("MainBearing", "TurntableBearing", "RodEyeBearing")),
       ("Actuator", ("VectorServo", "ServoPinion", "ServoOutputShaft")),
       ("Electronics and wiring", ("ESC", "Wiring", "Hall")),
       ("Fasteners and adhesive", ("Fasteners",))]
def subsystem(pid):
    # bearings first (RodEyeBearing must not fall into "Rod")
    for name, keys in [SUB[4]] + SUB[:4] + SUB[5:]:
        if any(pid.startswith(k) or k in pid for k in keys): return name
    return None
mass = {n: 0.0 for n, _ in SUB}; cost_p, cost_b = {}, {}
for r in rows:
    cat = r["category"]
    if cat in ("part", "purchased"):
        s = subsystem(r["part_id"]); assert s, r["part_id"]
        mass[s] += float(r[mcol])
    else:
        s = {"consumable": "Consumables", "import": "Import duty and freight"}.get(cat, "Tooling (NRE)")
    cost_p[s] = cost_p.get(s, 0) + int(r["total_inr_proto"]); cost_b[s] = cost_b.get(s, 0) + int(r["total_inr_batch5_per_module"])
total = sum(mass.values()); proto, batch = sum(cost_p.values()), sum(cost_b.values())
if CADV:   # display the CAD's own total (unrounded volumes) instead of the sum of rounded rows
    for r_ in csv.reader(open(ARGS.cad or os.path.join(ROOT, "cad", f"cyclorotor_v{CADT}_mass_breakdown.csv"))):
        if r_ and r_[0] == "MODULE_TOTAL_g": total = float(r_[1])
state = f"CAD v{CADL}" if CADV else "v19 projected (CAD v18 + selected parts)"
print(f"{bom_path}: {state} {total:.1f} g; proto Rs {proto}; batch Rs {batch}")

# ---- F1 mass by subsystem: ranked horizontal bars, one hue ----
items = sorted(mass.items(), key=lambda kv: kv[1])
fig = plt.figure(figsize=(6.3, 3.4)); ax = fig.add_axes([0.25, 0.13, 0.66, 0.68])
ax.set_xlim(0, max(mass.values()) * 1.22); ax.set_ylim(-0.6, len(items) - 0.4)
style(ax, "x"); ax.set_yticks(range(len(items))); ax.set_yticklabels([k for k, _ in items], color=INK)
for i, (k, v) in enumerate(items):
    rbar(ax, fig, 0, v, i, 0.56, S1)
    ax.text(v + total * 0.006, i, f"{v:.1f} g  ({100 * v / total:.0f} %)", va="center", fontsize=8, color=INK)
ax.set_xlabel("Mass (g)")
title(fig, f"Module mass by subsystem: {total:.1f} g", f"{state}; from {os.path.basename(bom_path)}")
save(fig, "fig_bom_mass_by_subsystem")

# ---- F2 mass history (left) + v18 -> v19 bridge (right, zoomed; totals as level markers, not bars) ----
LIM = T_L / (FLOOR * G) * 1000  # 489.5 g at 12 N / 2.5; 513.2 g at 13.21 N / 2.625 (v21.1)
hist = [("v15", 707.0), ("v16", 457.3), ("v17", 458.8), ("v18", 460.9)]
NL = chr(10)
V19 = 465.5
def cad_total(v):
    for r_ in csv.reader(open(os.path.join(ROOT, "cad", f"cyclorotor_v{v}_mass_breakdown.csv"))):
        if r_ and r_[0] == "MODULE_TOTAL_g": return float(r_[1])
if CADV and CADV >= 21:
    hist.append(("v19", V19))
    for v_, c_, t_ in _cadcols:
        if 20 <= v_ < CADV: hist.append((f"v{t_.replace('_', '.')}", cad_total(t_)))
    PREV = hist[-1][1]; pcol = f"mass_v{PREVT}_cad_g"
    deltas = []
    for r in rows:
        if r["category"] not in ("part", "purchased"): continue
        pid = r["part_id"]   # a replaced part and its replacement are one step
        for k_, g_ in (("ESC", "ESC swap"), ("MainBearing", "Main bearings"), ("VectorServo", "Actuator swap"), ("Belt", "Belt"), ("RodEyeBearing_MR", "Eye bearings")):
            if pid.startswith(k_): pid = g_
        deltas.append((pid, float(r[mcol]) - float(r.get(pcol) or 0)))
    _agg = {}
    for p_, d_ in deltas: _agg[p_] = _agg.get(p_, 0.0) + d_
    deltas = list(_agg.items())
    big = sorted([d for d in deltas if abs(d[1]) >= 1.0], key=lambda d: -abs(d[1]))[:6 if FINAL else 5]
    other = (total - PREV) - sum(d[1] for d in big)
    _SH = {"Main bearings": "Main" + NL + "bearings", "Actuator swap": "Actuator" + NL + "swap", "MotorRiser": "Motor" + NL + "riser", "MotorStandoff": "Motor" + NL + "standoffs",
           "BearingCartridge": "Cartridge", "ShaftPulley_2MGT_88T": "88T" + NL + "pulley", "MainShaft": "Main" + NL + "shaft", "ESC swap": "ESC" + NL + "swap"}
    short = lambda pid: _SH[pid] if pid in _SH else _re.sub(r"(?<=[a-z])(?=[A-Z])", " ", pid.replace("_", " ").replace("Motor V2812 KV925", "Motor").replace("ESC Tekko32 F4 45A", "ESC").replace("Shaft Pulley 2MGT 88T", "88T pulley").replace("Bearing Cartridge", "Cartridge"))[:18]
    bridge = [(f"v{PREVL} CAD", PREV, "total")] + [(short(p), d, "delta") for p, d in big] +              ([("Other", other, "delta")] if abs(other) >= 0.05 else []) + [(f"v{CADL} CAD", None, "total")]
    SUBT = f"v15 707 g → v18 460.9 g → v19 {V19:.1f} g → v{PREVL} {PREV:.1f} g → v{CADL} CAD {total:.1f} g (T/W {T_L/(total/1000*G):.2f} at {T_L:g} N)"
elif CADV == 20:
    hist.append(("v19", V19))
    STIFF = ("StrutCollar", "StrutFoot", "Strut", "MotorPad", "MotorPadRoot", "UpperSidePlate", "MotorRiser", "BearingCartridge")
    CUTN = ("Cut L9", "Cut L10", "Cut L11", "Cut L12", "Cut L13", "Cut L14", "Cut L15", "Cuts L2 + L15", "Cut M1")
    HAS_M1 = any(r["notes_status"].startswith("Cut M1") for r in rows)
    d_st = d_cut = d_oth = 0.0
    for r in rows:
        if r["category"] not in ("part", "purchased"): continue
        d = float(r["mass_v20_cad_g"]) - float(r["mass_v19_cad_g"] or 0)
        if r["part_id"] in STIFF: d_st += d
        elif any(r["notes_status"].startswith(c) for c in CUTN): d_cut += d
        else: d_oth += d
    d_oth += (total - V19) - (d_st + d_cut + d_oth)   # rounding of the row sums into "other"
    bridge = [("v19 CAD" + NL + "final", V19, "total"), ("Frame" + NL + "stiffening", d_st, "delta"),
              ("Other FEA" + NL + "changes", d_oth, "delta"), ("Mass cuts" + NL + ("L9-L15, M1" if HAS_M1 else "L9-L15"), d_cut, "delta"),
              ("v20 CAD", None, "total")]
    SUBT = f"v15 707 g → v18 460.9 g → v19 {V19:.1f} g → v20 CAD {total:.1f} g (T/W {12/(total/1000*G):.2f} at 12 N)"
elif mcol == "mass_v19_cad_g":
    # final: v18 CAD -> v19 projection -> v19 CAD before cuts (export 20:44, 484.4 g) -> v19 CAD final
    v19p = sum(float(r["mass_v19_projected_g"]) for r in rows)
    PRECUT = 484.4
    bridge = [("v18 CAD", 460.9, "total"), ("Selected" + NL + "parts", v19p - 460.9, "delta"),
              ("FEA + DFM" + NL + "changes", PRECUT - v19p, "delta"), ("v19 CAD" + NL + "before cuts", None, "total"),
              ("Mass cuts" + NL + "L1-L4, L6, L7", total - PRECUT, "delta"), ("v19 CAD" + NL + "final", None, "total")]
    SUBT = f"v15 707 g → v18 460.9 g → v19 CAD {PRECUT:.1f} g before cuts → {total:.1f} g final (T/W {12/(total/1000*G):.2f} at 12 N)"
else:
    v19p = total
    bridge = [("v18 CAD", 460.9, "total"), ("Selected" + NL + "parts", v19p - 460.9, "delta"),
              ("Cartridge" + NL + "+ riser", 7.4, "delta"), ("As-built" + NL + "allowances", 14.5, "delta"),
              ("v19" + NL + "baseline", None, "total"), ("Low-risk" + NL + "cuts", -32.2, "delta"), ("After" + NL + "cuts", None, "total")]
    SUBT = "v15 707 g → v18 460.9 g (CAD) → realistic v19 baseline 498.6 g → 466.4 g after low-risk cuts (T/W 2.62 at 12 N)"
fig = plt.figure(figsize=(6.3, 3.7))
wl = 0.2 if len(hist) <= 4 else 0.25
axL = fig.add_axes([0.085, 0.17, wl, 0.62]); axR = fig.add_axes([0.185 + wl, 0.17, 0.80 - wl, 0.62])
axL.set_xlim(-0.6, len(hist) - 0.4); axL.set_ylim(0, 780); style(axL, "y"); axL.spines["bottom"].set_color(AXIS)
for i, (lab, v) in enumerate(hist):
    rbar(axL, fig, 0, v, i, 0.56, MUTED, horizontal=False)
    axL.text(i, v + 14, f"{v:.0f}", ha="center", fontsize=7.6, color=INK)
axL.set_xticks(range(len(hist))); axL.set_xticklabels([h[0] for h in hist], color=INK2)
axL.set_ylabel("Module mass (g)"); axL.set_title("CAD versions", fontsize=8.5, color=INK, loc="left", pad=6)
n = len(bridge); axR.set_xlim(-0.6, n - 0.4); axR.set_ylim(450, max(510, 10 * round((max(t for t in [b_[1] for b_ in bridge if b_[1]] + [total]) + 14) / 10))); style(axR, "y"); axR.spines["bottom"].set_color(AXIS)
run = 0.0
for i, (lab, v, kind) in enumerate(bridge):
    if kind == "total":
        val = v if v is not None else run; run = val
        axR.plot([i - 0.28, i + 0.28], [val, val], color=INK2, lw=2.2, solid_capstyle="round")
        axR.plot([i], [val], "o", ms=5.5, mfc=INK2, mec=SURF, mew=1.2, zorder=5)
        axR.text(i, val + 1.6, f"{val:.1f} g", ha="center", fontsize=7.8, color=INK, weight="bold")
    else:
        col = S8 if v > 0 else S1
        rbar(axR, fig, run, v, i, 0.5, col, horizontal=False)
        top = max(run, run + v)
        axR.text(i, top + 1.2, f"{v:+.1f}", ha="center", fontsize=7.8, color=INK, zorder=6, bbox=dict(fc=SURF, ec="none", pad=0.6))
        run = run + v
    if i < n - 1:
        axR.plot([i + 0.28, i + 1 - 0.28], [run, run], color=AXIS, lw=0.6, zorder=0)
axR.axhline(LIM, color=CRIT, lw=1.0, ls=(0, (4, 3)))
axR.set_xticks(range(n)); axR.set_xticklabels([b_[0] for b_ in bridge], fontsize=7, color=INK2)
axR.set_title((f"v{PREVL} CAD → v{CADL}" if CADV and CADV >= 20 else "v18 CAD → v19") + " (axis starts at 450 g)", fontsize=8.5, color=INK, loc="left", pad=6)
axR.legend(handles=[Line2D([], [], color=INK2, lw=2.2, marker="o", ms=5), Rectangle((0, 0), 1, 1, fc=S8), Rectangle((0, 0), 1, 1, fc=S1),
                    Line2D([], [], color=CRIT, lw=1.0, ls=(0, (4, 3)))],
           labels=["Total", "Increase", "Decrease", f"T/W {FLOOR:g} limit at {T_L:g} N ({LIM:.1f} g)"], ncol=2, loc="lower right", handlelength=1.6, fontsize=7.2)
title(fig, f"Module mass history and the T/W {FLOOR:g} limit",
      SUBT)
save(fig, "fig_bom_mass_waterfall")

# ---- F3 cost by category: grouped horizontal bars, 2 series ----
order = sorted(cost_p, key=lambda k: cost_p[k])
fig = plt.figure(figsize=(6.3, 3.9)); ax = fig.add_axes([0.25, 0.12, 0.66, 0.68])
ax.set_xlim(0, max(cost_p.values()) * 1.18); ax.set_ylim(-0.6, len(order) - 0.4); style(ax, "x")
ax.set_yticks(range(len(order))); ax.set_yticklabels(order, color=INK)
th = 0.34; gap = 0.03
for i, k in enumerate(order):
    rbar(ax, fig, 0, cost_p[k], i + (th + gap) / 2, th, S1)
    rbar(ax, fig, 0, cost_b[k], i - (th + gap) / 2, th, S2)
    ax.text(cost_p[k] + 120, i + (th + gap) / 2, f"₹{cost_p[k]:,}", va="center", fontsize=7.2, color=INK)
    ax.text(cost_b[k] + 120, i - (th + gap) / 2, f"₹{cost_b[k]:,}", va="center", fontsize=7.2, color=INK2)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x/1000:g}K" if x else "0"))
ax.set_xlabel("Cost per module (INR)")
ax.legend(handles=[Rectangle((0, 0), 1, 1, fc=S1), Rectangle((0, 0), 1, 1, fc=S2)],
          labels=[f"Prototype, first module (₹{proto:,})", f"Batch of 5, per module (₹{batch:,})"],
          loc="lower right", handlelength=1.0)
title(fig, "Module cost by category", f"{os.path.basename(bom_path)} cash cost; labour excluded; most structural prices are estimates [HYP]")
save(fig, "fig_bom_cost_by_category")

# ---- F4 T/W vs mass at 10 / 12 / 12.5 N ----
import numpy as np
m = np.linspace(380, 540, 200)
fig = plt.figure(figsize=(6.3, 3.8)); ax = fig.add_axes([0.1, 0.13, 0.8, 0.6]); style(ax, "y")
ax.grid(axis="x", color=GRID, lw=0.6)
ax.spines["left"].set_visible(True); ax.spines["bottom"].set_color(AXIS)
S4 = "#eda100"
THR = [(12.5, S3), (12.0, S1), (10.0, S2)]
if FINAL:
    THR = [(T_C, S4), (T_L, S3), (12.0, S1), (10.0, S2)]   # v21.1: 2490 rpm central / low edge (design_point.json)
elif CADV and CADV >= 21:
    THR = [(13.27, S4)] + THR          # v21 design point S, 2400 rpm (cad_v21_report.md)
for T, c in THR:
    ax.plot(m, T / (m / 1000 * G), color=c, lw=1.6, solid_capstyle="round")
    ax.text(m[-1] + 2, T / (m[-1] / 1000 * G), f"{T:g} N", va="center", fontsize=8, color=INK)
ax.axhline(2.5, color=CRIT, lw=1.0, ls=(0, (4, 3)))
if FINAL: ax.axhline(FLOOR, color=MUTED, lw=1.0, ls=(0, (1, 2)))
if CADV and CADV >= 20:
    AB = round(total + 8.5)   # upper end of the as-built range (+6 blades, +2 adhesive, +0.5 bearings), mass ledger §4
    MK = [(total, f"v{CADL} CAD {total:.1f} g" + NL + f"T/W {T_L/(total/1000*G):.{3 if FINAL else 2}f}", -3, "right", 3.40),
          (AB, f"as-built upper {AB:.0f} g" + NL + f"T/W {T_L/(AB/1000*G):.{3 if FINAL else 2}f}", 3, "left", 3.40)]
elif mcol == "mass_v19_cad_g":
    MK = [(460.9, "v18 CAD" + NL + "460.9 g", -3, "right", 3.40), (total, f"v19 CAD final {total:.1f} g" + NL + f"T/W {12/(total/1000*G):.2f}", 3, "left", 3.40),
          (PRECUT, f"v19 before cuts" + NL + f"{PRECUT:.1f} g, T/W {12/(PRECUT/1000*G):.2f}", 3, "left", 3.12)]
else:
    MK = [(460.9, "v18 CAD 460.9 g", -3, "right", 3.40), (466.4, "after cuts 466.4 g" + NL + "T/W 2.62", 3, "left", 3.40), (498.6, "v19 baseline 498.6 g" + NL + "T/W 2.45", 3, "left", 3.40)]
marks = [(mm, lab) for mm, lab, _, _, _ in MK]
for mm, lab in marks:
    ax.axvline(mm, color=AXIS, lw=0.8)
    tw = T_L / (mm / 1000 * G)
    ax.plot([mm], [tw], "o", ms=5.5, mfc=S3 if FINAL else S1, mec=SURF, mew=1.2, zorder=5)
YT = 3.70 if CADV and CADV >= 21 else 3.45
for mm, lab, dx, ha, yy in MK:
    ax.text(mm + dx, yy + (YT - 3.45), lab, fontsize=7.2, color=INK2, ha=ha, va="top")
if CADV and CADV >= 21:   # design-point marker on the central line
    twd = (T_C if FINAL else 13.27) / (total / 1000 * G)
    ax.plot([total], [twd], "o", ms=5.5, mfc=S4, mec=SURF, mew=1.2, zorder=5)
    ax.text(total - 3, twd - 0.04, f"T/W {twd:.2f}", fontsize=7.2, color=INK2, ha="right", va="top")
ax.set_xlim(380, 540); ax.set_ylim(1.8, YT)
ax.set_xlabel("Module mass (g)"); ax.set_ylabel("Thrust-to-weight ratio")
_lab = {10.0: "10 N (official minimum)", 12.0: "12 N (Stage 2 reference)" if CADV and CADV >= 21 else "12 N (rated)", 12.5: "12.5 N (stretch)", 13.27: "13.27 N (design point, 2400 rpm)", }
if FINAL: _lab.update({T_C: f"{T_C:g} N (central, {RPM} rpm)", T_L: f"{T_L:g} N (low edge, {RPM} rpm)"})
ax.legend(handles=[Line2D([], [], color=c, lw=1.6) for _, c in sorted(THR)] + [Line2D([], [], color=CRIT, lw=1.0, ls=(0, (4, 3)))] + ([Line2D([], [], color=MUTED, lw=1.0, ls=(0, (1, 2)))] if FINAL else []),
          labels=[_lab[t] for t, _ in sorted(THR)] + ["T/W 2.5 requirement"] + ([f"T/W {FLOOR:g} agreed floor"] if FINAL else []),
          loc="lower left", ncol=3, bbox_to_anchor=(-0.01, 1.0), fontsize=7.4)
title(fig, "Thrust-to-weight versus module mass", (f"T/W = T / (m·g); green markers at the {T_L:g} N low edge; yellow marker at {T_C:g} N central ({RPM} rpm)" if FINAL else "T/W = T / (m·g); blue markers at 12 N" + ("; yellow marker at the 13.27 N design point" if CADV and CADV >= 21 else "")))
save(fig, "fig_bom_tw_vs_mass")
print("written to", OUTDIR)
