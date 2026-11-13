"""Risk-matrix and Gantt figures for risk_register.md / build_test_plan.md.
Run: python make_figs.py <repo>/docs/research/figures
"""
import sys, os, csv, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch

OUT = sys.argv[1]
INK, INK2, GRID, AXIS, SURF = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7", "#fcfcfb"
STATUS = {"low": "#0ca30c", "medium": "#fab219", "high": "#ec835a", "critical": "#d03b3b"}
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK,
                     "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2,
                     "figure.facecolor": SURF, "axes.facecolor": SURF})

# id, category, L0, S0, L1, S1  (must match risk_register.md table)
RISKS = [
 ("R1","T",4,5,2,4),("R2","T",4,4,3,3),("R3","T",3,4,1,3),("R4","T",4,4,2,3),
 ("R5","Sc",3,3,1,2),("R6","T",4,5,1,4),("R7","T",3,3,2,2),("R8","T",3,4,1,3),
 ("R9","T",4,5,1,4),("R10","T",4,4,1,3),("R11","T",5,5,1,4),
 ("R12","Sa",2,5,1,5),("R13","T",3,3,1,2),("R14","T",4,3,2,2),("R15","T",3,4,2,3),
 ("R16","T",4,3,2,2),("R17","T",3,4,2,3),("R18","T",3,2,1,2),("R19","T",3,3,2,2),
 ("R20","T",3,3,1,2),("R21","T",3,4,2,3),("R22","T",3,3,1,2),("R23","T",3,3,2,2),
 ("R24","Sc",4,3,2,3),("R25","Sc",3,4,2,3),("R26","Sc",3,3,2,2),
 ("R27","Su",4,4,2,3),("R28","Su",3,4,2,3),("R29","Su",2,2,1,2),("R30","Su",3,3,2,2),
 ("R31","Sa",2,5,1,4),("R32","Sa",2,4,1,4),("R33","Sa",3,3,1,3),("R34","Sa",2,5,1,4),
 ("R35","T",5,5,1,4),("R36","T",4,3,2,2),("R37","T",3,3,1,2),("R38","T",4,3,1,2),("R39","T",5,5,2,4),("R40","T",3,4,1,4),("R41","T",4,3,1,2),("R42","T",3,4,2,3),("R43","T",3,4,1,3),
    ("R44","T",3,4,2,3),
]

def band(s):
    return "low" if s <= 4 else "medium" if s <= 9 else "high" if s <= 15 else "critical"

def panel(ax, li, si, title):
    for L in range(1, 6):
        for S in range(1, 6):
            b = band(L * S)
            ax.add_patch(Rectangle((S - 0.5, L - 0.5), 1, 1, facecolor=STATUS[b], alpha=0.22,
                                   edgecolor=SURF, linewidth=2))
            ax.text(S + 0.44, L - 0.44, str(L * S), ha="right", va="bottom", fontsize=7, color=INK2)
    cells = {}
    for r in RISKS:
        cells.setdefault((r[li], r[si]), []).append(r[0])
    for (L, S), ids in cells.items():
        lines = [", ".join(ids[i:i + 3]) for i in range(0, len(ids), 3)]
        ax.text(S, L, "\n".join(lines), ha="center", va="center", fontsize=7.6, color=INK,
                fontweight="bold", linespacing=1.25)
    ax.set_xlim(0.5, 5.5); ax.set_ylim(0.5, 5.5); ax.set_aspect("equal")
    ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6))
    ax.set_xticklabels(["1\nnegligible", "2\nminor", "3\nmoderate", "4\nmajor", "5\nsevere"], fontsize=7.5)
    ax.set_yticklabels(["1 rare", "2 unlikely", "3 possible", "4 likely", "5 almost\ncertain"], fontsize=7.5)
    ax.set_xlabel("Severity"); ax.set_ylabel("Likelihood")
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, pad=8)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0)

def risk_matrix():
    d = os.path.join(OUT, "risk"); os.makedirs(d, exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 6.4))
    panel(axs[0], 2, 3, "Before mitigation")
    panel(axs[1], 4, 5, "Residual (after planned mitigation)")
    handles = [Patch(facecolor=STATUS[k], alpha=0.35, label=f"{k}  ({rng})") for k, rng in
               [("low", "1-4"), ("medium", "5-9"), ("high", "10-15"), ("critical", "16-25")]]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8.5,
               title="Score = likelihood x severity", title_fontsize=8.5)
    fig.suptitle(f"CycloProp module: risk matrix ({len(RISKS)} risks, register v2.0, 2026-11-13)", x=0.06, ha="left",
                 fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.savefig(os.path.join(d, "risk_matrix.png"), dpi=170); plt.close(fig)

    # score shift chart: before vs residual per risk, sorted by initial score
    rs = sorted(RISKS, key=lambda r: (-(r[2] * r[3]), int(r[0][1:])))
    fig, ax = plt.subplots(figsize=(8.5, 9.4))
    for i, r in enumerate(rs):
        s0, s1 = r[2] * r[3], r[4] * r[5]
        ax.plot([s1, s0], [i, i], color=AXIS, lw=2, solid_capstyle="round", zorder=1)
        ax.scatter([s0], [i], s=60, color=STATUS[band(s0)], edgecolor=SURF, linewidth=2, zorder=3)
        ax.scatter([s1], [i], s=60, color=STATUS[band(s1)], edgecolor=SURF, linewidth=2, zorder=3, marker="D")
        ax.text(s0 + 0.6, i, str(s0), va="center", fontsize=7, color=INK2)
        ax.text(max(s1 - 0.6, 0.2), i, str(s1), va="center", ha="right", fontsize=7, color=INK2)
    ax.set_yticks(range(len(rs))); ax.set_yticklabels([r[0] for r in rs], fontsize=7.5)
    ax.invert_yaxis(); ax.set_xlim(0, 27)
    for x in (4.5, 9.5, 15.5): ax.axvline(x, color=GRID, lw=1, zorder=0)
    ax.set_xlabel("Risk score (likelihood x severity)")
    ax.scatter([], [], s=60, color=INK2, label="before mitigation (circle)")
    ax.scatter([], [], s=60, color=INK2, marker="D", label="residual (diamond)")
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    ax.set_title("Score reduction per risk (colour = band)", loc="left", fontsize=11, color=INK)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(os.path.join(d, "risk_score_shift.png"), dpi=170); plt.close(fig)

    with open(os.path.join(d, "risk_scores.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "category", "L0", "S0", "score0", "L1", "S1", "score1", "band0", "band1"])
        for r in RISKS:
            w.writerow([r[0], r[1], r[2], r[3], r[2] * r[3], r[4], r[5], r[4] * r[5], band(r[2] * r[3]), band(r[4] * r[5])])

# ---------------- Gantt ----------------
T0 = dt.date(2027, 1, 4)  # planning assumption: prototype support starts first Monday of Jan 2027
# (label, start_wk, end_wk, group)
TASKS = [
 ("P0  v21.1 drawings + long-lead orders (actuator, motor, ESC, belt)", -2, 0, "Procure"),
 ("P1  Procurement and goods-in inspection", 0, 4, "Procure"),
 ("P2  Test rig: build, calibrate, tap test, safety cell", 0, 5, "Rig"),
 ("P3  Coupons + components (spider boss, bonds, BT-11 motor)", 2, 6, "Component"),
 ("P4  Blade, spar and spider fabrication", 3, 7, "Build"),
 ("P5  Sub-assembly: frame, linkage, drive; CG, pitch, mass; firmware limits", 5, 8, "Build"),
 ("P6  Spin test in guard (blades off > dummies > blades, run-up, overspeed)", 8, 10, "Test"),
 ("P7  Static thrust stand: rpm sweep to 2490, tares, power", 10, 12, "Test"),
 ("P8  Vectoring: 24-point phase sweep, steps, backlash", 12, 13.5, "Test"),
 ("P9  Endurance and thermal (30 min cumulative + cycles)", 13.5, 15, "Test"),
 ("P10 Repeat days, data reduction, CFD/LOM comparison, design update", 14, 17, "Report"),
]
GATES = [(0, "T0"), (5, "TR: rig accepted"), (8, "B: build accepted"), (10, "S: spin cleared"),
         (12, "A: 10 N / T/W"), (15, "E: endurance"), (17, "F: final review")]
GROUPS = {"Procure": SERIES[0], "Rig": SERIES[1], "Component": SERIES[2], "Build": SERIES[3],
          "Test": SERIES[6], "Report": SERIES[4]}

def gantt():
    d = os.path.join(OUT, "testplan"); os.makedirs(d, exist_ok=True)
    fig, ax = plt.subplots(figsize=(13, 6.2))
    n = len(TASKS)
    for i, (lab, s, e, g) in enumerate(TASKS):
        ax.barh(i, e - s, left=s, height=0.56, color=GROUPS[g], edgecolor=SURF, linewidth=2)
        ax.text(-2.3, i, lab, ha="right", va="center", fontsize=8.3, color=INK)
    for k, (wk, lab) in enumerate(GATES):
        ax.axvline(wk, color=GRID, lw=1, zorder=0)
        ax.scatter([wk], [n - 0.15], marker="D", s=46, color=INK, zorder=4)
        ax.text(wk, n + 0.25 + 0.55 * (k % 2), lab, ha="right" if k == len(GATES) - 1 else "center", va="top", fontsize=7.6, color=INK)
    ax.set_ylim(n + 1.4, -0.8)
    ax.set_yticks([])
    ticks = list(range(-2, 18, 1))
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{w}\n{(T0 + dt.timedelta(weeks=w)).strftime('%d %b')}" if w % 2 == 0 else f"{w}"
                        for w in ticks], fontsize=7.5)
    ax.set_xlim(-2.2, 17.5)
    ax.set_xlabel("Week from T0 (date shown for the planning assumption T0 = Mon 4 Jan 2027)")
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    handles = [Patch(color=c, label=g) for g, c in GROUPS.items()]
    ax.legend(handles=handles, loc="lower right", ncol=6, frameon=False, fontsize=8,
              bbox_to_anchor=(1.0, -0.26))
    fig.suptitle("CycloProp prototype phase: build-and-test schedule (17 weeks from T0; diamonds = gates)",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.subplots_adjust(left=0.36, right=0.99, top=0.88, bottom=0.2)
    fig.savefig(os.path.join(d, "build_test_gantt.png"), dpi=170); plt.close(fig)

    # test-rig schematic (block diagram) - force path and instrumentation
    fig, ax = plt.subplots(figsize=(10, 5.6)); ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")
    def box(x, y, w, h, t, c):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=c, alpha=0.18, edgecolor=c, lw=1.5))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8.2, color=INK)
    def arrow(x0, y0, x1, y1, t=""):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.2))
        if t: ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 1.2, t, ha="center", fontsize=7.3, color=INK2)
    box(4, 40, 30, 14, "CycloProp module v18/v19\nbolted at BOTH side plates (R8)\nrotor axis horizontal", SERIES[0])
    box(4, 20, 30, 12, "2-axis flexure stage\n(Y, Z free; X, rotations blocked)\nf_n target 8-11 Hz", SERIES[1])
    box(4, 2, 30, 10, "Base plate >= 10 mm Al\non heavy bench / slab", SERIES[3])
    box(44, 40, 24, 14, "Fz cell 10 kg, Fy cell 5 kg\n(link + rod ends)\nTorque: cradle + 5 kg cell", SERIES[2])
    box(44, 20, 24, 12, "Hall 1/rev (rotor); ESC eRPM\n-> belt-slip check (4.5:1)\nTurntable hall index + XL330 enc.", SERIES[2])
    box(44, 2, 24, 10, "INA226 bus V/I, ESC telemetry\nADXL345 x2, T/p/RH, TC x4", SERIES[2])
    box(76, 26, 21, 20, "Teensy 4.1 + ADS1256\n>= 1 kHz, hall-synced\nwatchdog: vib, rpm,\n|F|, heartbeat", SERIES[6])
    box(76, 4, 21, 16, "Safety chain\nPC guard + steel mesh\nE-stop -> contactor\nCC-limited PSU, fuse\nguard interlock", SERIES[7])
    arrow(19, 40, 19, 32, "forces"); arrow(19, 20, 19, 12, "via load cells")
    arrow(34, 47, 44, 47); arrow(34, 26, 44, 26); arrow(68, 47, 76, 40); arrow(68, 26, 76, 33)
    arrow(68, 7, 76, 28); arrow(86.5, 26, 86.5, 20, "trip")
    ax.set_title("Static thrust / vectoring rig: force path and instrumentation", loc="left", fontsize=11, color=INK)
    fig.tight_layout(); fig.savefig(os.path.join(d, "test_rig_schematic.png"), dpi=170); plt.close(fig)

risk_matrix(); gantt(); print("ok")
