"""Numbered-callout version of annotate_figure.py, sized for print.

The figure is built at a physical width (default 16 cm) so every text is at least FONT pt
when the PNG is placed at that width (saved at 300 dpi). Each kept anchor gets a numbered
badge in a narrow column beside the image (leader line to the part); the full names go in a
legend below the image. Only anchors listed in the --labels JSON are drawn, with the short
name given there (fewer, larger labels). DIM_A / DIM_B rows draw a dimension arrow.

Usage:
  python tools/cad/annotate_numbered.py base.png anchors.csv labels.json out.png
         [--title T] [--dim-text "..."] [--width-cm 16] [--font-pt 9] [--autocrop 20]
labels.json: [["anchor label prefix", "short legend text"], ...] in legend order.
"""
import argparse
import csv
import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("base")
ap.add_argument("anchors")
ap.add_argument("labels")
ap.add_argument("out")
ap.add_argument("--title", default="")
ap.add_argument("--dim-text", default="")
ap.add_argument("--width-cm", type=float, default=16.0)
ap.add_argument("--font-pt", type=float, default=9.0)
ap.add_argument("--autocrop", type=int, default=20)
ap.add_argument("--legend-cols", type=int, default=2)
ap.add_argument("--max-img-height-cm", type=float, default=0.0)
a = ap.parse_args()

img = Image.open(a.base).convert("RGB")
ox = oy = 0
if a.autocrop >= 0:
    box = Image.eval(img.convert("L"), lambda v: 255 - v).point(lambda v: 255 if v > 8 else 0).getbbox()
    if box:
        m = a.autocrop
        box = (max(0, box[0] - m), max(0, box[1] - m), min(img.size[0], box[2] + m), min(img.size[1], box[3] + m))
        img = img.crop(box)
        ox, oy = box[0], box[1]
w, h = img.size
rows = {r["label"]: (float(r["px"]) - ox, float(r["py"]) - oy) for r in csv.DictReader(open(a.anchors, encoding="utf-8"))}
spec = json.load(open(a.labels, encoding="utf-8"))
pts = []
for prefix, short in spec:
    hit = [k for k in rows if k.startswith(prefix)]
    if not hit:
        raise SystemExit("anchor not found: " + prefix)
    pts.append((short, rows[hit[0]][0], rows[hit[0]][1]))
dims = {k: v for k, v in rows.items() if k.startswith("DIM_")}

IN = 1 / 2.54
W = a.width_cm * IN                      # figure width, inches
fs = a.font_pt
badge_col = 0.42                         # inches per side for the numbered badges
img_w = W - 2 * badge_col
img_h = img_w * h / w
if a.max_img_height_cm > 0 and img_h > a.max_img_height_cm * IN:
    img_h = a.max_img_height_cm * IN
    img_w = img_h * w / h
title_h = (fs + 3) / 72 * 1.9 if a.title else 0.08
n = len(pts)
lrows = math.ceil(n / a.legend_cols)
leg_h = lrows * fs / 72 * 1.55 + 0.12
H = title_h + img_h + 0.1 + leg_h
fig = plt.figure(figsize=(W, H), dpi=300, facecolor="white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
ax.axis("off")
x0, y0 = (W - img_w) / 2, title_h
ax.imshow(img, extent=(x0, x0 + img_w, y0 + img_h, y0))
if a.title:
    ax.text(W / 2, title_h / 2, a.title, ha="center", va="center", fontsize=fs + 1.5, weight="bold", color="#1a1a1a")
s = img_w / w
lead, fg = "#c96a00", "#1a1a1a"
# badges: anchors split left/right at the median x, each side spread evenly in y (sorted by y)
order = sorted(range(n), key=lambda i: pts[i][1])
half = (n + 1) // 2
sides = {"L": sorted(order[:half], key=lambda i: pts[i][2]), "R": sorted(order[half:], key=lambda i: pts[i][2])}
# renumber in reading order (left column top to bottom, then right) and reorder the legend
newpos = sides["L"] + sides["R"]
pts = [pts[i] for i in newpos]
sides = {"L": list(range(len(sides["L"]))), "R": list(range(len(sides["L"]), n))}
for side, idx in sides.items():
    k = len(idx)
    for j, i in enumerate(idx):
        _, px, py = pts[i]
        axx, ayy = x0 + px * s, y0 + py * s
        by = y0 + img_h * (j + 0.5) / max(k, 1)
        bx = (x0 - badge_col / 2) if side == "L" else (x0 + img_w + badge_col / 2)
        ax.plot([axx], [ayy], "o", ms=2.6, color=lead, zorder=3)
        ax.plot([axx, bx + (0.11 if side == "L" else -0.11)], [ayy, by], "-", lw=0.7, color=lead, zorder=2)
        ax.text(bx, by, str(i + 1), ha="center", va="center", fontsize=fs, weight="bold", color="white", zorder=4,
                bbox=dict(boxstyle="circle,pad=0.25", fc=lead, ec="none"))
if "DIM_A" in dims and "DIM_B" in dims:
    (xa, ya), (xb, yb) = dims["DIM_A"], dims["DIM_B"]
    ax.annotate("", xy=(x0 + xa * s, y0 + ya * s), xytext=(x0 + xb * s, y0 + yb * s),
                arrowprops=dict(arrowstyle="<->", color="#1f5fa8", lw=1.0))
    ax.text(x0 + xa * s - 0.05, y0 + (ya + yb) / 2 * s, a.dim_text, color="#1f5fa8", fontsize=fs,
            ha="right", va="center", rotation=90,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
# legend
ly0 = y0 + img_h + 0.1
colw = (W - 0.2) / a.legend_cols
for i, (short, _, _) in enumerate(pts):
    c, r = divmod(i, lrows)
    tx, ty = 0.1 + c * colw, ly0 + (r + 0.5) * fs / 72 * 1.55
    ax.text(tx, ty, str(i + 1), ha="center", va="center", fontsize=fs - 0.5, weight="bold", color="white",
            bbox=dict(boxstyle="circle,pad=0.2", fc=lead, ec="none"))
    ax.text(tx + 0.14, ty, short, ha="left", va="center", fontsize=fs, color=fg)
fig.savefig(a.out, dpi=300, facecolor="white")
print("saved", a.out, f"{W * 2.54:.1f} x {H * 2.54:.1f} cm at 300 dpi; font {fs} pt; {n} callouts")
