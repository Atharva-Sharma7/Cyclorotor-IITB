"""Safe-rpm window for the v21 rotor cage (and design options): every stationary mode image >= 10 % away from
1P, 2P and 4P (and from the 188 Hz frame mode for 4P / 2P) over 1900-2600 rpm, for a bracket of bearing-support
stiffness (the 6802 radial stiffness and the frame compliance in series are uncertain: 7.5 / 15 / 30 N/um, rigid).

Rotor model: cage_netload.py with the v21 geometry (CART_Z0 267, blade shell 14.5 g, M3 spar 8 x 6.4 (SPAR_T 0.8),
Ø4 crank pins + 684ZZ (EPIN_R 2.0, x1.9 density)).  Options vary the shaft section and the bearing span.
Fold speed: static net-load compliance at the rods (sprung 15 N/um) + frame 0.008 mm/N, pin-force curve F(e) of the
v19 blade (post_final.fcurve), slot pre-set for e_eff = 14 mm at the chosen rpm.
Usage: python tools/fea/window_v21.py  -> runs/netload/window_v21.json, figures/fea_template/safe_rpm_window_v21.png
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ.update(CART_Z0="267", BLADE_SHELL_G="14.5", EPIN_R="2.0", EPIN_RHO_X="1.9", SPAR_T="0.8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
import cage_netload as cn  # noqa: E402
import post_netload as pn  # noqa: E402
import post_final as pf  # noqa: E402

RPMS = list(range(1900, 2601, 50))
KS = [7500.0, 15000.0, 30000.0, None]          # N/mm per bearing per axis; None = rigid
F_FRAME = 188.3                               # Hz, v20/v21 frame first mode (calibrated beam model)
C_FRAME = 0.008                               # mm/N frame compliance at the rods (v20 calibrated)
N_MIN_THRUST = 2400.0 * math.sqrt(13.0 / 13.27)   # rpm for >= 13 N at the study's 13.27 N @ 2400


def images(cfg, k):
    cn.SHAFT_RO, cn.SHAFT_T = cfg["ro"], cfg["t"]
    os.environ["HUB_MASS_G"] = str(cfg.get("hub_g", 0.0))
    os.environ["TAG"] = "_W%s" % cfg["name"]
    rows = [cn.campbell_case(cfg["span"], rpm, k=k) for rpm in RPMS]
    cb = pn.campbell(pn.drop_spurious(rows))
    return [(int(o["rpm"]), [(round(fs, 2), kind) for _, kind, fs in o["modes"]]) for o in cb]


def margin(rpm, imgs, frame=True):
    P1 = rpm / 60.0
    m = 9.9
    for fs, _ in imgs:
        for h in (1, 2, 4):
            m = min(m, abs(fs - h * P1) / (h * P1))
    if frame:
        for h in (2, 4):
            m = min(m, abs(F_FRAME - h * P1) / (h * P1))
    return m


def fold(cfg, rpm, F):
    cn.SHAFT_RO, cn.SHAFT_T = cfg["ro"], cfg["t"]
    os.environ["HUB_MASS_G"] = str(cfg.get("hub_g", 0.0))
    os.environ["TAG"] = "_W%s" % cfg["name"]
    r0 = cn.static_case(cfg["span"], 0, rpm=rpm, belt=100.0, k=15000.0)
    r35 = cn.static_case(cfg["span"], 35, rpm=rpm, belt=100.0, k=15000.0)
    c = -(r35["pins"][0] - r0["pins"][0]) / 35.0 + C_FRAME
    es = pn.e_set_for(14.0, c, F, rpm=rpm)
    return dict(c_total=c, e_set=es, fold=pn.fold_rpm(es, c, F), fold125=pn.fold_rpm(es, 1.25 * c, F),
                shaft_vm35=r35["smax"]["ESHAFT"], R_brg=max(pn.reactions(cn.RUNS / (r35["job"] + ".inp"))))


def shaft_mass(ro, t, span):
    L = 337.0 + (span - 50.0)
    return math.pi * (ro ** 2 - (ro - t) ** 2) * L * 1.55e-3


OPTIONS = [
    dict(name="v21", ro=7.5, t=1.75, span=50.0, note="v21 as built: 15 x 11.5, 6802 at 50 mm"),
    dict(name="s15x13", ro=7.5, t=1.0, span=50.0, note="15 x 13 (v20 shaft)"),
    dict(name="s15x12_5", ro=7.5, t=1.25, span=50.0, note="15 x 12.5"),
    dict(name="v21_span70", ro=7.5, t=1.75, span=70.0, note="15 x 11.5, span 70 (cartridge +20 mm)"),
    dict(name="s17x14", ro=8.5, t=1.5, span=50.0, note="17 x 14, 6803 bearings (17 x 26 x 5)"),
    dict(name="s17x14_span70", ro=8.5, t=1.5, span=70.0, note="17 x 14, 6803, span 70"),
    dict(name="s20x17", ro=10.0, t=1.5, span=50.0, note="20 x 17, 6804 / 61804 bearings (20 x 32 x 7)"),
    dict(name="s20x17_span70", ro=10.0, t=1.5, span=70.0, note="20 x 17, span 70"),
    dict(name="s20x18", ro=10.0, t=1.0, span=50.0, note="20 x 18, 61804-2RS1 bearings"),
    dict(name="s20x18_span70", ro=10.0, t=1.0, span=70.0, note="20 x 18, 61804-2RS1, span 70"),
    dict(name="s20x18_span90", ro=10.0, t=1.0, span=90.0, note="20 x 18, 61804-2RS1, span 90"),
    dict(name="s20x17_5_span70", ro=10.0, t=1.25, span=70.0, note="20 x 17.5, 61804-2RS1, span 70"),
    dict(name="s20x17_5_span90", ro=10.0, t=1.25, span=90.0, note="20 x 17.5, 61804-2RS1, span 90"),
    dict(name="v21_hub20", ro=7.5, t=1.75, span=50.0, hub_g=20.0, note="v21 + 20 g detuning mass on the lower hub"),
    dict(name="v21_hub30", ro=7.5, t=1.75, span=50.0, hub_g=30.0, note="v21 + 30 g detuning mass on the lower hub"),
]


def main(only=None):
    F = pf.fcurve()
    out = {}
    path = cn.RUNS / "window_v21.json"
    if path.exists():
        out = json.loads(path.read_text())
    for cfg in OPTIONS:
        if only and cfg["name"] not in only:
            continue
        if cfg["name"] in out and "safe" in out[cfg["name"]]:
            continue
        res = dict(cfg=cfg, imgs={})
        for k in KS:
            res["imgs"][str(k)] = images(cfg, k)
        # safe rpm list: margin >= 10 % for every support stiffness in the bracket
        safe, worst = [], []
        for i, rpm in enumerate(RPMS):
            m = min(margin(rpm, dict(res["imgs"][str(k)])[rpm]) for k in KS)
            worst.append(round(m, 3))
            if m >= 0.10:
                safe.append(rpm)
        res["worst_margin"] = worst
        res["safe"] = safe
        res["safe_7_30"] = [rpm for rpm in RPMS if min(margin(rpm, dict(res["imgs"][str(k)])[rpm]) for k in KS[:3]) >= 0.10]
        res["safe_15"] = [rpm for rpm in RPMS if margin(rpm, dict(res["imgs"]["15000.0"])[rpm]) >= 0.10]
        cand = [r for r in safe if r >= N_MIN_THRUST]
        res["chosen_rpm"] = min(cand) if cand else None
        res["fold_at_2400"] = fold(cfg, 2400.0, F)
        if res["chosen_rpm"] and res["chosen_rpm"] != 2400:
            res["fold_at_chosen"] = fold(cfg, float(res["chosen_rpm"]), F)
        res["shaft_mass_g"] = shaft_mass(cfg["ro"], cfg["t"], cfg["span"])
        out[cfg["name"]] = res
        path.write_text(json.dumps(out, indent=1, default=float))
        print(cfg["name"], "safe", safe, "chosen", res["chosen_rpm"], "fold@2400", res["fold_at_2400"]["fold"],
              res["fold_at_2400"]["fold125"], "mass %.1f" % res["shaft_mass_g"], flush=True)
    return out


def plot(name="v21", ks=("7500.0", "15000.0", "30000.0"), tag=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    out = json.loads((cn.RUNS / "window_v21.json").read_text())
    res = out[name]
    safe_rt, trk = windows(name, ks)                 # re-tracked modes; safe for the support bracket ks
    res = dict(res, imgs={k: [[rpm, v] for rpm, v in trk[k].items()] for k in trk}, safe=safe_rt)
    INK, INK2, SURF = "#0b0b0b", "#52514e", "#fcfcfb"
    fig, ax = plt.subplots(figsize=(8.6, 5.2), facecolor=SURF)
    ax.set_facecolor(SURF)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.grid(True, color="#e4e3df", lw=0.6); ax.set_axisbelow(True)
    r = np.array(RPMS)
    sty = {"7500.0": ":", "15000.0": "-", "30000.0": "--", "None": "-."}
    colk = {"F": "#2a78d6", "B": "#eb6834", "0": "#1baf7a"}
    for k in ("7500.0", "15000.0", "30000.0", "None"):
        im = dict(res["imgs"][k])
        nm = len(im[RPMS[0]])
        for m in range(nm):
            fs = np.array([im[rpm][m][0] for rpm in RPMS]); kind = im[RPMS[0]][m][1]
            if fs.min() > 210:
                continue
            ax.plot(r, fs, sty[k], color=colk[kind], lw=1.4 if k == "15000.0" else 1.0)
    rr = np.linspace(1880, 2620, 60)
    for mult, ls, lab in ((1, "--", "1P"), (2, ":", "2P"), (4, "-.", "4P")):
        ax.plot(rr, mult * rr / 60, color=INK, lw=1.3, ls=ls)
        ax.fill_between(rr, 0.9 * mult * rr / 60, 1.1 * mult * rr / 60, color="#d9d8d3", alpha=0.45, lw=0)
        ax.text(2625, mult * 2620 / 60, lab, fontsize=8, va="center")
    ax.axhline(F_FRAME, color="#e87ba4", lw=1.3, ls=(0, (6, 2))); ax.text(1905, F_FRAME + 2, "frame 188 Hz", fontsize=7.5, color=INK2)
    # safe windows
    safe = res["safe"]
    for rpm in safe:
        ax.axvspan(rpm - 25, rpm + 25, color="#1baf7a", alpha=0.12, lw=0)
    ax.axvline(N_MIN_THRUST, color=INK2, lw=0.9)
    ax.text(N_MIN_THRUST + 5, 205, "≥ 13 N above %.0f rpm" % N_MIN_THRUST, fontsize=7.5, color=INK2)
    ax.set_xlim(1880, 2660); ax.set_ylim(0, 215)
    ax.set_xlabel("rotor speed (rpm)", fontsize=9); ax.set_ylabel("stationary-frame frequency (Hz)", fontsize=9)
    ax.set_title("Safe-rpm window, %s (%s): green = ≥ 10 %% from 1P/2P/4P/frame for supports %s N/µm"
                 % (name, res["cfg"]["note"], "–".join("%g" % (float(k) / 1000) for k in ks)), fontsize=9, loc="left")
    ax.legend([Line2D([], [], color=colk["F"], lw=2), Line2D([], [], color=colk["B"], lw=2), Line2D([], [], color=colk["0"], lw=2),
               Line2D([], [], color=INK2, ls=":"), Line2D([], [], color=INK2, ls="-"), Line2D([], [], color=INK2, ls="--"),
               Line2D([], [], color=INK2, ls="-.")],
              ["forward whirl", "backward whirl", "non-whirling", "bearings 7.5 N/µm", "15 N/µm", "30 N/µm", "rigid"],
              frameon=False, fontsize=7.5, loc="upper left", ncol=2)
    fig.tight_layout()
    fn = ROOT / "docs" / "research" / "figures" / "fea_template" / ("safe_rpm_window_%s%s.png" % (name, tag))
    fig.savefig(fn, dpi=170); plt.close(fig)
    return fn


if __name__ == "__main__":
    only = sys.argv[1:] or None
    main(only)
    for nm in (only or ["v21"]):
        print(plot(nm))


def retrack(res):
    """Rebuild mode tracks by nearest-neighbour continuity of the rotating-frame frequencies (the index order
    swaps where modes cross), re-classify each track by its slope (F < -0.5, B > +0.5, else non-whirling) and
    return {k: {rpm: [(f_stationary, kind), ...]}}."""
    new = {}
    for k, rows in res["imgs"].items():
        rows = dict((int(r), v) for r, v in rows)
        fr = {}
        for rpm, im in rows.items():
            Om = rpm / 60.0
            fr[rpm] = sorted((fs - Om) if kind == "F" else ((fs + Om) if kind == "B" else fs) for fs, kind in im)
        tracks = [[f] for f in fr[RPMS[0]]]
        for rpm in RPMS[1:]:
            avail = list(fr[rpm])
            for tr in tracks:
                j = int(np.argmin([abs(a - tr[-1]) for a in avail])) if avail else None
                tr.append(avail.pop(j) if j is not None else np.nan)
        Om = np.array(RPMS) / 60.0
        out = {rpm: [] for rpm in RPMS}
        for tr in tracks:
            tr = np.array(tr, float)
            ok = np.isfinite(tr)
            slope = np.polyfit(Om[ok], tr[ok], 1)[0] if ok.sum() > 2 else 0.0
            kind = "F" if slope < -0.5 else ("B" if slope > 0.5 else "0")
            for i, rpm in enumerate(RPMS):
                if np.isfinite(tr[i]):
                    f = tr[i]
                    fs = f + Om[i] if kind == "F" else (abs(f - Om[i]) if kind == "B" else f)
                    out[rpm].append((float(fs), kind))
        new[k] = out
    return new


def windows(name, ks=("7500.0", "15000.0", "30000.0")):
    out = json.loads((cn.RUNS / "window_v21.json").read_text())
    tr = retrack(out[name])
    safe = [rpm for rpm in RPMS if min(margin(rpm, tr[k][rpm]) for k in ks) >= 0.10]
    return safe, tr
