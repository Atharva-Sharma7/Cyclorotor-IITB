"""Add callout labels with leader lines to an AutoCAD PNGOUT screenshot.

Anchors come from cyclorotor_v19_figures.lsp (c19f:pix): CSV with label,px,py,size_w,size_h
in PNG pixels (x right, y down). Labels go in a left or right column (by anchor side),
spread evenly so they do not overlap. Rows whose label starts with DIM_ are paired into
one vertical dimension arrow (DIM_A -> DIM_B) with the text given by --dim-text.

Usage:
  python tools/cad/annotate_figure.py base.png anchors.csv out.png [--title T] [--dim-text "50 mm"]
         [--crop x0,y0,x1,y1]
"""
import argparse
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("base")
ap.add_argument("anchors")
ap.add_argument("out")
ap.add_argument("--title", default="")
ap.add_argument("--dim-text", default="")
ap.add_argument("--crop", default="")
ap.add_argument("--light", action="store_true", help="white background theme (use with whiten_png.py output)")
ap.add_argument("--balance", action="store_true", help="split labels left/right at the median anchor x")
ap.add_argument("--autocrop", type=int, default=-1, help="crop to non-white content + this margin (px)")
a = ap.parse_args()

img = Image.open(a.base).convert("RGB")
ox, oy = 0, 0
if a.crop:
    x0, y0, x1, y1 = (int(v) for v in a.crop.split(","))
    img = img.crop((x0, y0, x1, y1))
    ox, oy = x0, y0
if a.autocrop >= 0:
    box = Image.eval(img.convert("L"), lambda v: 255 - v).point(lambda v: 255 if v > 8 else 0).getbbox()
    if box:
        m = a.autocrop
        box = (max(0, box[0] - m), max(0, box[1] - m), min(img.size[0], box[2] + m), min(img.size[1], box[3] + m))
        img = img.crop(box)
        ox, oy = ox + box[0], oy + box[1]
w, h = img.size
rows = list(csv.DictReader(open(a.anchors, encoding="utf-8")))
pts = [(r["label"], float(r["px"]) - ox, float(r["py"]) - oy) for r in rows]
dims = {lab: (x, y) for lab, x, y in pts if lab.startswith("DIM_")}
pts = [p for p in pts if not p[0].startswith("DIM_")]

# side margin sized to the longest label (about 9.7 px per character at 8.5 pt, 150 dpi)
margin = int(max([len(p[0]) for p in pts] + [20]) * 9.7 + 60)
bg = "#ffffff" if a.light else "#20262f"
fg = "#1a1a1a" if a.light else "white"
lead = "#c96a00" if a.light else "#ffb000"
box_fc = "#ffffff" if a.light else "#2f3743"
dimc = "#1f5fa8" if a.light else "#7fd4ff"
fig_w, fig_h = w + 2 * margin, h + (70 if a.title else 20)
dpi = 150
fig = plt.figure(figsize=(fig_w / dpi, fig_h / dpi), dpi=dpi, facecolor=bg)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, fig_w)
ax.set_ylim(fig_h, 0)
ax.axis("off")
top = 60 if a.title else 10
ax.imshow(img, extent=(margin, margin + w, top + h, top))
if a.title:
    ax.text(fig_w / 2, 32, a.title, color=fg, ha="center", va="center", fontsize=13, weight="bold")

# balanced sides: the half of the anchors with the smaller x go left
by_x = sorted(pts, key=lambda p: p[1])
half = (len(by_x) + 1) // 2 if a.balance else None
if a.balance:
    left = sorted(by_x[:half], key=lambda p: p[2])
    right = sorted(by_x[half:], key=lambda p: p[2])
else:
    left = sorted([p for p in pts if p[1] < w / 2], key=lambda p: p[2])
    right = sorted([p for p in pts if p[1] >= w / 2], key=lambda p: p[2])
for side, group in (("L", left), ("R", right)):
    n = len(group)
    if not n:
        continue
    ys = [top + 30 + i * (h - 60) / max(n - 1, 1) for i in range(n)] if n > 1 else [top + group[0][2]]
    for (lab, x, y), ty in zip(group, ys):
        ax_x, ax_y = margin + x, top + y
        tx = margin - 20 if side == "L" else margin + w + 20
        ax.plot([ax_x], [ax_y], "o", ms=3.5, color=lead)
        ax.plot([ax_x, tx], [ax_y, ty], "-", lw=0.9, color=lead)
        ax.text(tx + (-6 if side == "L" else 6), ty, lab, color=fg, fontsize=8.5,
                ha="right" if side == "L" else "left", va="center",
                bbox=dict(boxstyle="round,pad=0.25", fc=box_fc, ec=lead, lw=0.6))
if "DIM_A" in dims and "DIM_B" in dims:
    (xa, ya), (xb, yb) = dims["DIM_A"], dims["DIM_B"]
    ax.annotate("", xy=(margin + xa, top + ya), xytext=(margin + xb, top + yb),
                arrowprops=dict(arrowstyle="<->", color=dimc, lw=1.2))
    ax.text(margin + xa - 8, top + (ya + yb) / 2, a.dim_text, color=dimc, fontsize=9,
            ha="right", va="center", rotation=90)
fig.savefig(a.out, dpi=dpi, facecolor=bg)
print("saved", a.out, fig_w, "x", fig_h)
