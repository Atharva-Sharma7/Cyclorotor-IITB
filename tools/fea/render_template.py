"""Renders the FEA evidence figures for the report template -> docs/research/figures/fea_template/.
Sources: runs/template/*.frd (template_fea.py), runs/netload/*.frd and netload_results.json
(cage_netload.py).  Also writes stress percentiles per element set (stats.json) and the v19
Campbell diagram with 1P / 2P / 4P (campbell_v19_template.png, campbell_2P.csv).
Usage: python tools/fea/render_template.py
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import render_frd as rf  # noqa: E402
from parse_dat import element_sets  # noqa: E402

T = HERE / "runs" / "template"
NL = HERE / "runs" / "netload"
FIG = ROOT / "docs" / "research" / "figures" / "fea_template"
FIG.mkdir(parents=True, exist_ok=True)
STATS = {}


def ip_stats(dat, inp):
    """von Mises percentiles over integration points, per element set (static step only)."""
    e2s = element_sets(inp)
    vals = {}
    on = False
    for line in Path(dat).read_text(errors="replace").splitlines():
        s = line.strip().lower()
        if s.startswith("stresses"):
            on = True
            continue
        if s.startswith(("e i g e n", "displacements", "step")) and on:
            if s.startswith("e i g e n"):
                break
            on = s.startswith("stresses")
            continue
        p = line.split()
        if on and len(p) == 8 and p[0].isdigit():
            sx, sy, sz, txy, txz, tyz = map(float, p[2:])
            vm = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + txz ** 2 + tyz ** 2))
            vals.setdefault(e2s.get(int(p[0]), "?"), []).append(vm)
    return {k: dict(max=float(np.max(v)), p99=float(np.percentile(v, 99)), p95=float(np.percentile(v, 95)),
                    median=float(np.median(v)), n=len(v)) for k, v in vals.items()}


def setfilter(inp, sets):
    e2s = element_sets(inp)
    return lambda eid, et, conn: e2s.get(eid) in sets


def do(job, folder, title, view=(22, -55), sets=None, scale=0.0, factor=1.0, unit="von Mises (MPa)",
       name=None, dscale=None, vmax=None, zoom=1.0, cmap="inferno", note=None):
    frd = rf.read_frd(folder / (job + ".frd"))
    inp = folder / (job + ".inp")
    filt = setfilter(inp, sets) if sets else None
    vm = rf.von_mises(frd.field("STRESS"))
    if factor != 1.0:
        vm = {k: v * factor for k, v in vm.items()}
    disp = frd.field("DISP")
    name = name or job
    smax = rf.render(frd, vm, FIG / (name + "_vm.png"), title + ": stress", unit, disp=disp, scale=scale,
                     view=view, cmap=cmap, elem_filter=filt, vmax=vmax, zoom=zoom, note=note)
    umax = rf.render(frd, rf.umag(disp), FIG / (name + "_disp.png"), title + ": displacement",
                     "|U| (mm)", disp=disp, scale=dscale if dscale is not None else scale, view=view,
                     cmap="viridis", elem_filter=filt, zoom=zoom)
    STATS[name] = dict(nodal_vm_max=smax, umax=umax, ip=ip_stats(folder / (job + ".dat"), inp))
    print(name, round(smax, 1), round(umax, 3), flush=True)


def modes(job, folder, nmodes, title, name, view=(20, -60), scale=60.0):
    frd = rf.read_frd(folder / (job + ".frd"))
    blocks = [b for b in frd.results if b["name"] == "DISP"][1:]     # first DISP = static step
    seen = []
    for b in blocks:
        f = b["value"]
        if any(abs(f - s) / max(f, 1) < 0.01 for s in seen):
            continue                                                 # skip the twin of a pair
        seen.append(f)
        k = len(seen)
        rf.render(frd, rf.umag(b), FIG / ("%s_mode%d.png" % (name, k)),
                  "%s mode %d: %.1f Hz (prestressed, rotating frame)" % (title, k, f), "relative |U| (-)",
                  disp=b, scale=scale, view=view, cmap="viridis")
        if k >= nmodes:
            break
    STATS[name + "_modes_Hz"] = seen


def campbell():
    """v19 Campbell (S50, sprung bearings) with 1P, 2P, 4P + frame mode; 2P margins (C-15)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import post_netload as pn
    res = json.loads((NL / "netload_final.json").read_text())
    out = {}
    for key, k in ((("v19f", 50, "rigid"), False), (("v19f", 50, "sprung"), True)):
        rows = [r for r in res["campbell"] if bool(r["k"]) == k]
        out[key] = pn.campbell(pn.drop_spurious(rows))
    tf = json.loads((T / "template_results.json").read_text()).get("frame", [])
    ffr = {x["model"]: x["freq"][0] for x in tf if isinstance(x, dict)}
    lines = []
    for key, cb in out.items():
        for o in cb:
            P1 = o["rpm"] / 60
            imgs = [fs for _, _, fs in o["modes"]]
            m2 = min(abs(fs - 2 * P1) / (2 * P1) for fs in imgs)
            near = min(imgs, key=lambda fs: abs(fs - 2 * P1))
            fr_rows = {nm: abs(ff - 2 * P1) / (2 * P1) for nm, ff in ffr.items() if nm.endswith("_design")}
            lines.append(dict(config="v19 final, bearings %s" % key[2], rpm=int(o["rpm"]), P2_Hz=round(2 * P1, 1),
                              nearest_rotor_image_Hz=round(near, 1), margin_2P_rotor=round(m2, 3),
                              margin_1P=round(o["m1"], 3), margin_4P=round(o["m4"], 3),
                              **{"margin_2P_frame_" + nm.split("_")[1]: round(v, 3) for nm, v in fr_rows.items()}))
    with open(FIG / "campbell_2P.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lines[0].keys()))
        w.writeheader(); w.writerows(lines)
    # figure: S50 sprung
    cb = out[("v19f", 50, "sprung")]
    INK, INK2, SURF = "#0b0b0b", "#52514e", "#fcfcfb"
    col = {"F": "#2a78d6", "B": "#eb6834", "0": "#1baf7a"}
    fig, ax = plt.subplots(figsize=(7.6, 5.0), facecolor=SURF)
    ax.set_facecolor(SURF)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.grid(True, color="#e4e3df", lw=0.6); ax.set_axisbelow(True)
    r = np.array([o["rpm"] for o in cb])
    for m in range(len(cb[0]["modes"])):
        kind = cb[0]["modes"][m][1]
        fs = np.array([o["modes"][m][2] for o in cb])
        if fs.min() > 300:
            continue
        ax.plot(r, fs, "-", color=col[kind], lw=1.8)
    rr = np.linspace(1400, 2500, 50)
    for mult, ls, lab in ((1, "--", "1P"), (2, ":", "2P"), (4, "-.", "4P")):
        ax.plot(rr, mult * rr / 60, color=INK, lw=1.2, ls=ls)
        ax.text(2505, mult * 2500 / 60, lab, fontsize=8, color=INK, va="center")
    fr_all = {x["model"]: x["freq"] for x in tf if isinstance(x, dict)}
    for ff, lab in ((fr_all["frame_v18_design"][0], "frame 53 Hz: v18 upper plate tilt (removed by struts)"),
                    (fr_all["frame_struts_pad_design"][0], "frame 162 Hz: lower plate + turntable (all variants)")):
        ax.axhline(ff, color="#e87ba4", lw=1.4, ls=(0, (6, 2)))
        ax.text(1405, ff + 2, lab, fontsize=7.5, color=INK2)
    ax.axvspan(1700, 2400, color="#e4e3df", alpha=0.45, lw=0)
    ax.axvline(2290, color=INK2, lw=0.8)
    ax.text(2295, 285, "rated 2290", fontsize=7.5, color=INK2)
    ax.set_xlim(1400, 2560); ax.set_ylim(0, 300)
    ax.set_xlabel("rotor speed (rpm)", fontsize=9, color=INK); ax.set_ylabel("stationary-frame frequency (Hz)", fontsize=9, color=INK)
    ax.set_title("Campbell, CAD v19 final: 6802 at 269.5 / 319.5 mm, bearings 15 N/µm", fontsize=10, color=INK, loc="left")
    from matplotlib.lines import Line2D
    ax.legend([Line2D([], [], color=col["F"], lw=2), Line2D([], [], color=col["B"], lw=2),
               Line2D([], [], color=col["0"], lw=2), Line2D([], [], color="#e87ba4", lw=1.4, ls=(0, (6, 2)))],
              ["rotor forward whirl", "rotor backward whirl", "rotor non-whirling", "frame (beam model)"],
              frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout(); fig.savefig(FIG / "campbell_v19_template.png", dpi=170); plt.close(fig)
    STATS["campbell_2P"] = lines


if __name__ == "__main__" and len(sys.argv) == 1:
    do("blade", T, "Blade (skin, outer surface)", view=(18, -40), sets={"ESKIN"}, scale=0.0, name="blade_skin")
    do("blade", T, "Blade (spar)", view=(18, -40), sets={"ESPAR"}, scale=0.0, name="blade_spar")
    do("spider_lower", T, "Lower spider, 118.9 N/boss (skin = 7 × equivalent)", view=(55, -60), factor=7.0, scale=50,
       name="spider_lower", unit="skin von Mises (MPa)")
    do("spider_upper_L4", T, "Upper spider, hub OD 23 (L4), 76.8 N/boss", view=(55, -60), factor=7.0, scale=50,
       name="spider_upper_L4", unit="skin von Mises (MPa)")
    do("crank", T, "Crank (7075) + Ø3 crank pin", view=(20, -50), scale=20, name="crank")
    do("ecc_asbuilt", T, "Eccentric pin in PA-CF turntable (v18)", view=(20, -60), scale=50, name="ecc_asbuilt")
    do("ecc_insert", T, "Eccentric pin with Al insert (v19)", view=(20, -60), scale=50, name="ecc_insert")
    do("ecc_asbuilt", T, "PA-CF turntable only (v18)", view=(35, -60), sets={"ETT"}, scale=50, name="ecc_asbuilt_tt")
    do("ecc_insert", T, "PA-CF turntable only (v19 insert)", view=(35, -60), sets={"ETT"}, scale=50, name="ecc_insert_tt")
    do("frame_v18_design", T, "Frame, v18 upper plate (design load)", view=(18, -60), scale=20, name="frame_v18",
       note="beam model; plate skin stress = 1.23 × beam stress")
    do("frame_struts_design", T, "Frame with cartridge struts (design load)", view=(18, -60), scale=20,
       name="frame_struts", note="beam model; plate skin stress = 1.23 × beam stress")
    do("st_S50_F60_B130_k15000_2290_v19f", NL, "Rotor cage + shaft, v19 final (60 N net, belt 130 N)", view=(15, -60),
       scale=10, name="cage_v19", note="beam model (B32R expanded)")
    modes("st_S50_F35_B100_k15000_2290_v19f", NL, 4, "Rotor v19", "cage_v19")
    modes("frame_v18_design", T, 2, "Frame v18", "frame_v18", scale=40)
    campbell()
    (FIG / "stats.json").write_text(json.dumps(STATS, indent=1, default=float))


def hub_region(job, r_out):
    """Max / p99 equivalent von Mises in spider elements whose centroid lies inside r_out
    (the hub-bond edge region; L4 check).  Integration-point values from the .dat."""
    inp = (T / (job + ".inp")).read_text().splitlines()
    xyz, conn, mode = {}, {}, None
    for line in inp:
        if line.startswith("*"):
            mode = "n" if line.strip() == "*NODE" else ("e" if line.startswith("*ELEMENT") else None)
            continue
        p = line.split(",")
        if mode == "n" and len(p) == 4:
            xyz[int(p[0])] = tuple(map(float, p[1:]))
        elif mode == "e" and len(p) >= 5:
            conn[int(p[0])] = [int(x) for x in p[1:5]]
    inside = {e for e, c in conn.items() if math.hypot(*np.mean([xyz[n][:2] for n in c], 0)) < r_out}
    vals = []
    on = False
    for line in (T / (job + ".dat")).read_text(errors="replace").splitlines():
        if line.strip().lower().startswith("stresses"):
            on = True; continue
        p = line.split()
        if on and len(p) == 8 and p[0].isdigit() and int(p[0]) in inside:
            sx, sy, sz, txy, txz, tyz = map(float, p[2:])
            vals.append(math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + txz ** 2 + tyz ** 2)))
    return dict(max=float(max(vals)), p99=float(np.percentile(vals, 99)), n=len(vals))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "hub":
    for job, rh in (("spider_lower", 13.5), ("spider_upper_L4", 11.5), ("spider_upper_v18hub", 13.5)):
        print(job, {k: (round(v * 7, 1) if k != "n" else v) for k, v in hub_region(job, rh + 4.0).items()}, "(skin MPa)")
