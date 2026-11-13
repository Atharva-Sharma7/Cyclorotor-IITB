"""Turn an AutoCAD PNGOUT viewport screenshot into a white-background figure.

AutoCAD's model background is one flat colour (here 33,40,48); every pixel within
--tol of that colour becomes white, so the AutoCAD display preferences stay untouched.
The viewport min/max/close buttons (top-right corner) are blanked. With --crop the
image is cropped to the drawn content plus --margin pixels (clean framing).

Usage: python tools/cad/whiten_png.py in.png out.png [--crop] [--margin 40] [--tol 1]
"""
import argparse
from collections import Counter

from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--crop", action="store_true")
ap.add_argument("--margin", type=int, default=40)
ap.add_argument("--tol", type=int, default=1)
a = ap.parse_args()

im = Image.open(a.src).convert("RGB")
w, h = im.size
corners = [im.getpixel(p) for p in ((2, h - 3), (w // 2, h - 3), (2, h // 2), (w - 3, h - 3))]
bg = Counter(corners).most_common(1)[0][0]
px = im.load()
for y in range(h):
    for x in range(w):
        r, g, b = px[x, y]
        if abs(r - bg[0]) <= a.tol and abs(g - bg[1]) <= a.tol and abs(b - bg[2]) <= a.tol:
            px[x, y] = (255, 255, 255)
# viewport window buttons, top-right (PNGOUT only; a -PLOT image already has a white sheet)
if bg != (255, 255, 255):
    for y in range(0, min(32, h)):
        for x in range(max(0, w - 90), w):
            px[x, y] = (255, 255, 255)
if a.crop:
    inv = Image.eval(im.convert("L"), lambda v: 255 - v)
    box = inv.point(lambda v: 255 if v > 8 else 0).getbbox()
    if box:
        m = a.margin
        box = (max(0, box[0] - m), max(0, box[1] - m), min(w, box[2] + m), min(h, box[3] + m))
        im = im.crop(box)
im.save(a.dst)
print("saved", a.dst, im.size, "bg", bg)
