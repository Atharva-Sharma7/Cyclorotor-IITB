"""Redraws of the stale project diagrams with current (v21.2 + adopted fixes) content:
E_workflow, E_power_signal, E_control_logic, E_assembly_sequence, A8_test_rig, E_architecture, and the exploded
view with numbered part labels (E_exploded)."""
from __future__ import annotations

import csv
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

import facts as F  # noqa: E402
from style import PALETTE as P, save, setup  # noqa: E402

REPO = Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2])
FILL = {"req": "#EAF2FB", "cad": "#F1F1EF", "aero": "#E7F1FA", "fea": "#FAF0EA", "pt": "#EFEDF8", "open": "#FCE9E9",
        "ok": "#E9F5EF", "plain": "#F7F7F7"}


def box(ax, x, y, w, h, title, body="", kind="plain", ec=None, fs=7.2, tfs=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.012", fc=FILL[kind],
                                ec=ec or "#555555", lw=0.9))
    ax.text(x + w / 2, y + h - 0.012, title, ha="center", va="top", fontsize=tfs or fs + 0.6, fontweight="bold",
            color=P["ink"])
    if body:
        ax.text(x + w / 2, y + h * 0.52, body, ha="center", va="top", fontsize=fs, color="#444444", linespacing=1.25)


def arrow(ax, a, b, col="#222222", ls="-", rad=0.0, lw=1.1):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, ls=ls,
                                                   connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return fig, ax


def workflow():
    fig, ax = canvas(7.0, 8.2)
    X, W, H = 0.27, 0.42, 0.072
    steps = [
        ("1  Requirements", "challenge brief: T \u2265 10 N, T/W > 2.5,\ncyclic pitch, thrust vectoring", "req"),
        ("2  Geometry / CAD", "AutoCAD Mechanical + AutoLISP, v15 \u2192 v21.1;\nv21.2 change package; mass ledger, STEP", "cad"),
        ("3  Kinematics (exact four-bar)", "vectoring.py: \u03b8(\u03c8) +45.70 / \u221227.13\u00b0 at e 14 mm;\nclosure check; \u03c6_T = \u03b5 + \u03c6\u2080", "aero"),
        ("4  Aerodynamics", "2D URANS (OpenFOAM v14, k-\u03c9 SST, 248k cells)\n+ LOM-1: 13.01 N / 210.0 W (2D) at 2284 rpm", "aero"),
        ("5  Numerical checks and 3D band", "grid, time step, outer iterations: U_T 4.86 %,\nU_P 24.2 %; k_T 0.90-1.00, k_P 1.15-1.55", "aero"),
        ("6  Loads and structures", "LOAD-1 link loads; CalculiX FEA of blade, crank,\ninsert, frame, cage; several re-runs open", "fea"),
        ("7  Powertrain and actuation", "V2812 KV925, 55 A ESC, belt 5.5 : 1, #5200 380 : 1;\nmargins disclosed; gates BT-8 and BT-11", "pt"),
        ("8  Mass / T-W", f"{F.t('mass_build_g')} expected build;\nT/W {F.t('tw_central')} / {F.t('tw_low')} at 2485 rpm", "pt"),
        ("9  DFMA, build and test plan", "BOM, make/buy, assembly sequence;\ngates BT-4, BT-7, BT-8, BT-11", "cad"),
    ]
    ys = [0.86 - i * 0.1 for i in range(len(steps))]
    for (t, b, k), y in zip(steps, ys):
        box(ax, X, y, W, H, t, b, k, fs=6.9)
    for y0, y1 in zip(ys[:-1], ys[1:]):
        arrow(ax, (X + W / 2, y0), (X + W / 2, y1 + H))
    right = [(3, 2, 0.74, "A  screening CFD of\nthree pitch schedules\n\u2192 keep e = 14 mm"),
             (5, 1, 0.80, "B  link loads \u2192\nshaft, bearings, static\npre-set, trim gate"),
             (7, 0, 0.86, "C  mass vs T/W \u2192\nmass cuts (v21.2), governed\n2495 \u00b1 10 rpm")]
    for frm, to, xr, lab in right:
        y_f = ys[frm] + H / 2; y_t = ys[to] + H / 2
        ax.plot([X + W, xr, xr], [y_f, y_f, y_t], color=P["vermillion"], lw=1.4)
        arrow(ax, (xr, y_t), (X + W, y_t), col=P["vermillion"], lw=1.4)
        ax.text(0.872, y_t, lab, fontsize=6.5, va="center", color=P["ink"])     # right of every line
    y_f, y_t = ys[3] + H / 2, ys[6] + H / 2
    ax.plot([X, 0.2, 0.2], [y_f, y_f, y_t], color=P["purple"], lw=1.4, ls="--")
    arrow(ax, (0.2, y_t), (X, y_t), col=P["purple"], lw=1.4)
    ax.text(0.01, ys[6] + H / 2 + 0.045, "D  corrected CFD power\n(pitching work) \u2192\ndrive kept, disclosed", fontsize=6.5,
            va="center")
    y_f, y_t = ys[5] + H / 2, ys[1] + H / 2
    ax.plot([X, 0.17, 0.17], [y_f, y_f, y_t], color=P["vermillion"], lw=1.4)
    arrow(ax, (0.17, y_t), (X, y_t), col=P["vermillion"], lw=1.4)
    ax.text(0.01, ys[2] + 0.0, "E  22 Nov audit \u2192\nrods 2.0 mm,\niglidur X, equal\ncrank pins", fontsize=6.5, va="center")
    ax.text(0.02, 0.985, "Design workflow: tools, data flow and the feedback loops that changed the design",
            fontsize=9, fontweight="bold", va="top")
    for i, (c, ls, lab) in enumerate((("#222222", "-", "forward data flow"), (P["vermillion"], "-", "feedback that changed the design"),
                                      (P["purple"], "--", "sizing input (power \u2192 drive)"))):
        x0 = 0.02 + i * 0.33
        ax.plot([x0, x0 + 0.04], [0.952, 0.952], color=c, ls=ls, lw=1.4)
        ax.text(x0 + 0.05, 0.952, lab, fontsize=6.8, va="center")
    return save(fig, "E_workflow")


def power_signal():
    fig, ax = canvas(7.4, 4.8)
    W, H = 0.225, 0.22
    cols = [0.015, 0.265, 0.515, 0.765]
    rows = [0.68, 0.38, 0.08]
    cells = {
        (0, 0): ("6S LiPo", "22.2 V nominal\n(off-module)", "plain"),
        (0, 1): ("Kill switch + fuse", "XT60; arming\ninterlock", "plain"),
        (0, 2): ("ESC iFlight BLITZ E55", "55 A cont., 60 A 10 s;\nBLHeli_32; low-ESR cap", "pt"),
        (0, 3): ("Motor T-Motor V2812", "KV925, 6S;\n10-s rating 41.4 A", "pt"),
        (1, 0): ("Vehicle FC / bench PC", "|T| and \u03c6 commands;\narming; logging", "plain"),
        (1, 2): ("Controller: Pico 2", "RP2350; DShot (bidir.),\nposition PID, UART/USB", "aero"),
        (1, 3): ("Belt 2MGT 12 mm 130T", "16T / 88T = 5.5 : 1\n\u2192 rotor 2495 \u00b1 10 rpm", "cad"),
        (2, 0): ("Hall index sensor", "A3144 / DRV5032;\nmagnet in turntable", "plain"),
        (2, 2): ("Gearmotor #5200", "380 : 1, 6 V, 12 CPR\nencoder; DRV8838", "pt"),
        (2, 3): ("Turntable + pin", "68T / 15T = 4.53 : 1;\nslot e 10-16 mm", "cad"),
    }
    for (r, c), (t, b, k) in cells.items():
        box(ax, cols[c], rows[r], W, H, t, b, k, fs=6.6, tfs=7.0)
    mid = lambda c: cols[c] + W / 2  # noqa: E731
    ym = lambda r: rows[r] + H / 2  # noqa: E731
    for c in range(3):
        arrow(ax, (cols[c] + W, ym(0)), (cols[c + 1], ym(0)), col=P["vermillion"], lw=1.6)
    arrow(ax, (mid(3), rows[0]), (mid(3), rows[1] + H), col=P["green"], lw=1.6)
    ax.text(mid(3) + 0.01, rows[0] - 0.04, "shaft", fontsize=6.3)
    arrow(ax, (mid(2), rows[1] + H), (mid(2), rows[0]), col=P["blue"], ls="--", lw=1.2)
    ax.text(mid(2) + 0.01, rows[0] - 0.04, "DShot / eRPM", fontsize=6.3)
    arrow(ax, (cols[0] + W, ym(1)), (cols[2], ym(1)), col=P["blue"], ls="--", lw=1.2)
    ax.text(cols[1] + 0.01, ym(1) + 0.015, "commands / telemetry", fontsize=6.3)
    arrow(ax, (mid(2), rows[1]), (mid(2), rows[2] + H), col=P["blue"], ls="--", lw=1.2)
    ax.text(mid(2) + 0.01, rows[1] - 0.04, "PWM / encoder", fontsize=6.3)
    arrow(ax, (cols[2] + W, ym(2)), (cols[3], ym(2)), col=P["green"], lw=1.6)
    yh = rows[2] + H - 0.03                                  # hall index: along the top of the bottom row
    ax.plot([cols[0] + W, 0.40, 0.40], [yh, yh, ym(1) - 0.06], color=P["blue"], ls="--", lw=1.2)
    arrow(ax, (0.40, ym(1) - 0.06), (cols[2], ym(1) - 0.06), col=P["blue"], ls="--", lw=1.2)
    ax.text(cols[0] + W + 0.012, yh + 0.012, "index (homing)", fontsize=6.3)
    box(ax, cols[1], rows[2], W, 0.14, "6 V rail", "vehicle / bench supply\n(off-module)", "plain", fs=6.6, tfs=7.0)
    arrow(ax, (cols[1] + W, rows[2] + 0.07), (cols[2], rows[2] + 0.07), col=P["vermillion"], lw=1.6)
    for i, (c, ls, lab) in enumerate(((P["vermillion"], "-", "power"), (P["blue"], "--", "signal / data"),
                                      (P["green"], "-", "mechanical drive"))):
        x0 = 0.02 + i * 0.2
        ax.plot([x0, x0 + 0.04], [0.965, 0.965], color=c, ls=ls, lw=1.6)
        ax.text(x0 + 0.05, 0.965, lab, fontsize=6.8, va="center")
    ax.text(0.62, 0.965, "battery, controller and 6 V rail are off-module (not in the module mass)", fontsize=6.3, va="center",
            color=P["grey"])
    return save(fig, "E_power_signal")


def control_logic():
    fig, ax = canvas(6.4, 7.4)
    L = [("Desired thrust angle \u03c6_T", "from the vehicle flight controller", "req"),
         ("\u03b5_cmd = \u03c6_T \u2212 \u03c6\u2080(rpm)", f"\u03c6\u2080 {F.t('tilt_2284')} from 2D CFD at 2284 rpm;\nto be re-measured on the test stand", "aero"),
         ("Pololu #5200 gearmotor", "380 : 1 + encoder, DRV8838;\nposition PID on the Pico 2", "pt"),
         ("Spur gear 68T / 15T", "4.53 : 1 (m 0.8)", "pt"),
         ("Turntable + eccentric pin", "angle \u03b5; static pre-set to be re-established;\ntrim gate e_eff 14.0-14.4 mm at 2495 rpm", "pt"),
         ("Four-bar linkages", "\u03b8_j(\u03c8) = \u03b8(\u03c8 + \u03b5)", "aero")]
    R_ = [("Desired |T|", "from the vehicle flight controller", "req"),
          ("rpm command", "thrust map T(rpm); governor set-point\n2495 \u00b1 10 rpm; watchdog trip 2515 rpm", "aero"),
          ("rpm PI loop (Pico 2)", "ESC eRPM telemetry + hall index", "fea"),
          ("ESC iFlight BLITZ E55", "BLHeli_32, DShot; current limit set", "fea"),
          ("Motor T-Motor V2812", "KV925, 6S", "fea"),
          ("Belt 16T / 88T, 12 mm", "Gates 2MGT, 5.5 : 1 \u2192 rotor \u03a9", "fea")]
    W, H = 0.40, 0.09
    for items, x in ((L, 0.05), (R_, 0.55)):
        for i, (t, b_, k) in enumerate(items):
            y = 0.83 - i * 0.118
            box(ax, x, y, W, H, t, b_, k, fs=6.7)
            if i:
                arrow(ax, (x + W / 2, y + 0.118), (x + W / 2, y + H))
    ax.text(0.25, 0.945, "Direction", ha="center", fontsize=10, fontweight="bold", color=P["purple"])
    ax.text(0.75, 0.945, "Magnitude", ha="center", fontsize=10, fontweight="bold", color=P["vermillion"])
    box(ax, 0.2, 0.02, 0.6, 0.085, "Cyclorotor \u2192 thrust vector |T|, \u03c6_T",
        f"4 blades, R 110 mm; thrust \u221d \u03a9\u00b2: {F.t('T_2485_c')} central at 2485 rpm (2D CFD + 3D factor)", "ok", fs=6.7)
    arrow(ax, (0.25, 0.24), (0.35, 0.105)); arrow(ax, (0.75, 0.24), (0.65, 0.105))
    ax.plot([0.02, 0.02, 0.05], [0.36, 0.71, 0.71], color=P["purple"], lw=1.2)
    arrow(ax, (0.02, 0.71), (0.05, 0.71), col=P["purple"])
    ax.text(0.008, 0.53, "hall index \u2192 homing", rotation=90, fontsize=6.5, va="center")
    ax.plot([0.97, 0.98, 0.98], [0.595, 0.595, 0.475], color=P["vermillion"], lw=1.2)
    ax.text(0.985, 0.535, "eRPM", rotation=90, fontsize=6.5, va="center")
    ax.plot([0.55, 0.5, 0.5], [0.24, 0.24, 0.75], color=P["green"], lw=1.1, ls="--")
    arrow(ax, (0.5, 0.75), (0.45, 0.75), col=P["green"], ls="--")
    ax.text(0.505, 0.5, "rotor rpm \u2192 \u03c6\u2080, e_eff", rotation=90, fontsize=6.3, va="center")
    ax.text(0.02, 0.995, "Control logic of one module: direction by turntable angle, magnitude by rotor speed",
            fontsize=8.8, fontweight="bold", va="top")
    return save(fig, "E_control_logic")


def assembly_sequence():
    fig, ax = canvas(7.4, 5.2)
    top = [("SA1  Blades \u00d74 (+1 spare)", "closed mould, vacuum bag,\n60 \u00b0C post-cure; weigh-match\n\u00b10.02 g; record chordwise CG\n(no ballast)"),
           ("SA2  Rotor cage", "spars into the lower-spider\nbushings (iglidur X); close the\nupper spider over the 4 spars\nin the jig, then bond its hub"),
           ("SA3  Pitch linkage", "cranks with equal pins;\n2.0 mm rods 115.08 \u00b1 0.05\nin the jig; rod-eye bearings\n684ZZ / MR84ZZ"),
           ("SA4  Upper plate", "cartridge, 2 \u00d7 61804 70 mm\napart, stepped spacer, end\nplay 0.1-0.2 mm; motor on\n4 standoffs; 16T pulley")]
    bot = [("SA5  Lower plate", "spigot, 6800, Al insert,\n\u00d84 dowel, 68T turntable,\n#5200 + 15T pinion"),
           ("SA6  Standoffs, struts", "bonded in the jig;\nlengths matched\nwithin 0.05 mm"),
           ("Final assembly", "top-down; rod eyes on\nthe pin; 12 mm belt,\ntension by motor slot"),
           ("Checks", "run-out; pitch +45.7 / \u221227.1\n\u00b1 0.5\u00b0; two-plane balance\nG6.3; trim e_eff 14.0-14.4 mm\nat 2495 rpm")]
    W, H = 0.225, 0.29
    for i, (t, b_) in enumerate(top):
        box(ax, 0.02 + i * 0.245, 0.6, W, H, t, b_, "aero", fs=6.4)
        if i:
            arrow(ax, (0.02 + (i - 1) * 0.245 + W, 0.745), (0.02 + i * 0.245, 0.745))
    for i, (t, b_) in enumerate(bot):
        box(ax, 0.02 + i * 0.245, 0.25, W, H, t, b_, "ok" if i == 3 else "aero", fs=6.4)
        if i:
            arrow(ax, (0.02 + (i - 1) * 0.245 + W, 0.395), (0.02 + i * 0.245, 0.395))
    arrow(ax, (0.02 + 3 * 0.245 + W / 2, 0.6), (0.02 + 2 * 0.245 + W / 2, 0.54))
    ax.add_patch(FancyBboxPatch((0.02, 0.015), 0.96, 0.18, boxstyle="round,pad=0.005", fc=FILL["open"], ec=P["vermillion"], lw=1.0))
    ax.text(0.03, 0.185, "Difficult or open steps: to be closed in the CAD before the build", fontsize=7.2,
            fontweight="bold", va="top", color=P["vermillion"])
    items = ["closing the upper spider over the four spars needs a jig (the spars cannot be slid through both bushings)",
             "bearing axial location in the cartridge is incomplete; the gearmotor mount and its shaft coupling are not yet modelled",
             "the eccentric pin needs a clamp that allows the trim (the drawn M4 clamp does not fit); crank pins engage only 2.5 of 4 mm",
             "motor pulley: bore for the real shaft (maker: 4 mm; the CAD uses a 5 mm drawing), rotation sense and positive thread locking",
             "vehicle mounting holes and inserts are not yet designed"]
    ax.text(0.03, 0.15, "\n".join("\u2022 " + s for s in items), fontsize=6.4, va="top", linespacing=1.4)
    ax.text(0.02, 0.985, "Assembly sequence, corrected for v21.2 and the 22 Nov audit", fontsize=8.8, fontweight="bold", va="top")
    return save(fig, "E_assembly_sequence")


def test_rig():
    fig, ax = canvas(7.4, 3.9)
    items = [("Module v21.x", "bolted to the rig at both side plates\n(mounting inserts to be designed);\nrotor axis horizontal", 0.02, 0.62, "aero"),
             ("2-axis flexure stage", "Y, Z free; X and rotations blocked;\nf_n target 8-11 Hz", 0.02, 0.33, "plain"),
             ("Base plate", "\u2265 10 mm Al on a heavy bench", 0.02, 0.06, "plain"),
             ("Force and torque", "Fz cell 10 kg, Fy cell 5 kg;\ntorque cradle + 5 kg cell;\nturntable torque sensor \u2265 0.75 N\u00b7m (BT-8)", 0.37, 0.62, "ok"),
             ("Speed and phase", "hall 1/rev on the rotor; ESC eRPM\n\u2192 belt-slip check (5.5 : 1);\nturntable hall index + gearmotor encoder", 0.37, 0.33, "ok"),
             ("Power and environment", "INA226 bus V/I, ESC telemetry;\nADXL345 \u00d72; T / p / RH; 4 thermocouples", 0.37, 0.06, "ok"),
             ("DAQ", "Teensy 4.1 + ADS1256,\n\u2265 1 kHz, hall-synced;\nwatchdog: vibration,\nrpm, |F|, heartbeat", 0.70, 0.50, "pt"),
             ("Safety chain", "PC guard + steel mesh; E-stop \u2192 contactor;\ncurrent-limited PSU, fuse; guard interlock", 0.70, 0.12, "open")]
    for t, b_, x, y, k in items:
        box(ax, x, y, 0.28 if x > 0.6 else 0.3, 0.24, t, b_, k, fs=6.4)
    for y in (0.74, 0.45):
        arrow(ax, (0.32, y), (0.37, y))
    arrow(ax, (0.17, 0.62), (0.17, 0.57)); arrow(ax, (0.17, 0.33), (0.17, 0.30))
    for y in (0.74, 0.45, 0.18):
        arrow(ax, (0.67, y), (0.70, 0.62))
    arrow(ax, (0.84, 0.50), (0.84, 0.36))
    ax.text(0.02, 0.975, "Planned thrust stand (bench tests BT-4, BT-7, BT-8, BT-11; no hardware built yet)", fontsize=8.6,
            fontweight="bold", va="top")
    return save(fig, "A8_test_rig")


def architecture():
    base = Image.open(REPO / "docs/research/figures/v21_1_architecture_base.png").convert("RGB")
    x0, y0, x1, y1 = 300, 30, 1100, 1230                     # crop to the module (anchors span x 496-897, y 154-1144)
    img = base.crop((x0, y0, x1, y1))
    rows = list(csv.DictReader(open(REPO / "docs/research/figures/v21_1_architecture_anchors.csv")))
    fix = {"CFRP standoffs": "CFRP standoffs 6 \u00d7 5 (3 off)",
           "Four-bar": "Four-bar: 7075 cranks, CFRP rods 2.0 mm QI (v21.2; CAD shows 1.5 mm), 684ZZ / MR84ZZ",
           "Mounting": "Mounting interface: standoff bosses on the plate arms (holes and inserts to be designed)"}
    labels = []
    for r in rows:
        lab = r["label"]
        for k, v_ in fix.items():
            if lab.startswith(k):
                lab = v_
        labels.append((lab, float(r["px"]) - x0, float(r["py"]) - y0))
    fig = plt.figure(figsize=(7.0, 8.2))
    ax = fig.add_axes([0.12, 0.33, 0.76, 0.62]); ax.imshow(img); ax.axis("off")
    n = len(labels)
    order = sorted(range(n), key=lambda i: labels[i][2])
    w_img = x1 - x0
    for rank, i in enumerate(order):
        lab, px, py = labels[i]
        left = px < w_img * 0.52
        side_x = -60 if left else w_img + 60
        y = 40 + rank * ((y1 - y0 - 80) / max(n - 1, 1))
        ax.annotate("", xy=(px, py), xytext=(side_x, y), arrowprops=dict(arrowstyle="-", color="#C26A00", lw=0.8))
        ax.text(side_x + (-30 if left else 30), y, str(rank + 1), ha="center", va="center", fontsize=7.5, color="white",
                fontweight="bold", bbox=dict(boxstyle="circle,pad=0.25", fc="#C26A00", ec="none"))
        ax.plot(px, py, "o", ms=3, color="#C26A00")
    ax.set_xlim(-130, w_img + 130); ax.set_ylim(y1 - y0, 0)
    lx = fig.add_axes([0.03, 0.01, 0.94, 0.30]); lx.axis("off")
    half = (n + 1) // 2
    for rank, i in enumerate(order):
        c, r_ = divmod(rank, half)
        txt = textwrap.fill(f"{rank + 1}  {labels[i][0]}", 58, subsequent_indent="    ")
        lx.text(0.0 + c * 0.5, 0.97 - r_ * 0.14, txt, fontsize=6.5, va="top", transform=lx.transAxes)
    fig.suptitle(f"CycloDrone-M2 module architecture (CAD v21.1 geometry; expected build {F.t('mass_build_g')} with the v21.2 fixes)",
                 fontsize=8.4, y=0.995)
    return save(fig, "E_architecture")


# Parts of the exploded view: (name, x, y on the 1600 x 1280 render, side of the callout). The groups and their
# order are the ones c211f:views moves in cyclorotor_v21_1_figures.lsp (pulleys +200 mm ... gearmotor -220 mm;
# the frame standoffs and struts are hidden there). Anchors were placed on the render and checked by eye.
EXPLODED_PARTS = [
    ("88T shaft pulley (PA-CF)", 754, 65, "L"),
    ("16T motor pulley (hubless)", 857, 74, "R"),
    ("Strut collar and upper SKF 61804 (the lower 61804 sits inside the cartridge here)", 750, 147, "L"),
    ("Motor V2812 KV925", 857, 168, "R"),
    ("Main-bearing cartridge (6061)", 754, 250, "L"),
    ("Motor standoffs (4 × Al)", 856, 257, "R"),
    ("Upper side plate with the motor pad", 598, 320, "L"),
    ("Upper spider and hub", 698, 392, "L"),
    ("Blades 4 × NACA 0015 on CFRP spars, with the pivot bushings", 600, 600, "L"),
    ("Main shaft, CFRP 20 × 17.5", 758, 785, "R"),
    ("Lower spider and hub", 680, 868, "L"),
    ("Cranks with crank pins (4 ×)", 634, 918, "L"),
    ("Pitch rods with rod-eye bearings (4 ×)", 824, 968, "R"),
    ("Eccentric pin (Ø4 dowel)", 769, 1000, "L"),
    ("68T turntable with the aluminium insert and the 15T pinion", 790, 1032, "R"),
    ("Turntable spigot and 6800 bearing", 755, 1077, "L"),
    ("Lower side plate", 880, 1083, "R"),
    ("Gearmotor (Pololu #5200)", 793, 1221, "R"),
]


def exploded():
    base = Image.open(REPO / "docs/research/figures/v21_1_exploded.png").convert("RGB")
    x0, y0, x1, y1 = 380, 20, 1070, 1265                    # crop to the parts (content spans x 496-948, y 44-1244)
    img = base.crop((x0, y0, x1, y1))
    w_img, h_img = x1 - x0, y1 - y0
    fig = plt.figure(figsize=(5.6, 6.9))
    ax = fig.add_axes([0.14, 0.275, 0.72, 0.685]); ax.imshow(img); ax.axis("off")
    gap, col = 60, "#C26A00"
    last = {"L": -1e9, "R": -1e9}
    for k, (_name, px, py, side) in enumerate(EXPLODED_PARTS):   # the list runs top to bottom on each side
        ax_, ay_ = px - x0, py - y0
        by = max(ay_, last[side] + gap)
        last[side] = by
        bx = -70 if side == "L" else w_img + 70
        ax.plot([bx, ax_], [by, ay_], color=col, lw=0.8, solid_capstyle="round")
        ax.plot(ax_, ay_, "o", ms=2.6, color=col)
        ax.text(bx + (-26 if side == "L" else 26), by, str(k + 1), ha="center", va="center", fontsize=7.0, color="white",
                fontweight="bold", bbox=dict(boxstyle="circle,pad=0.22", fc=col, ec="none"))
    ax.set_xlim(-150, w_img + 150); ax.set_ylim(h_img, 0)
    lx = fig.add_axes([0.03, 0.005, 0.94, 0.255]); lx.axis("off")
    half = (len(EXPLODED_PARTS) + 1) // 2
    y_ = [0.985, 0.985]
    for k, (name, *_rest) in enumerate(EXPLODED_PARTS):
        c = k // half
        txt = textwrap.fill(name, 47)
        lx.text(0.04 + c * 0.5, y_[c], str(k + 1), fontsize=6.9, va="top", ha="right", fontweight="bold", color=col,
                transform=lx.transAxes)
        lx.text(0.055 + c * 0.5, y_[c], txt, fontsize=6.9, va="top", transform=lx.transAxes, linespacing=1.2)
        y_[c] -= 0.094 + 0.066 * txt.count("\n")
    fig.suptitle("Exploded view (CAD v21.1): parts moved apart along the rotor axis; frame standoffs and struts hidden",
                 fontsize=7.8, y=0.992)
    return save(fig, "E_exploded")


if __name__ == "__main__":
    setup()
    for f in (workflow, power_signal, control_logic, assembly_sequence, test_rig, architecture, exploded):
        print("wrote", f())
