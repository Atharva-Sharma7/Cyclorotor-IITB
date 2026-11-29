"""Render and encode the showcase cyclocopter flight animation.

Pipeline (re-runnable):
  1. AutoCAD Mechanical 2027 must be running with the showcase drawing active
     (or pass --build to open a new drawing and run CCX_BUILD first).
  2. tools/showcase/ccx_anim.lsp renders one PNG per frame with PNGOUT through
     (command ...) and writes frames.csv (time, phase, rpm per module, ...).
  3. This script prepends a title card, overlays the honesty caption and the
     rotor slow-down factor, and encodes MP4 (OpenCV) + GIF (Pillow).

Usage:  python tools/showcase/make_animation.py [--fps 24] [--build] [--encode-only]
                                                  [--width 1280] [--keep-frames]
Outputs: docs/showcase/cyclocopter_flight.mp4, .gif, docs/showcase/frames/still_*.png
"""
import argparse
import csv
import os
import shutil
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "autocad_mcp"))
import server as ACAD  # noqa: E402  (project AutoCAD MCP server functions, COM)

# Frames are rendered OUTSIDE the OneDrive-synced project folder: both renders into
# docs/showcase/frames stopped after ~40 s (frame 42/43) with PNGOUT failing silently,
# consistent with the OneDrive sync client locking freshly written PNGs. The stills and
# frames.csv are copied into docs/showcase/frames after encoding.
FRAMES = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "ccx_frames"
FRAMES_KEEP = ROOT / "docs" / "showcase" / "frames"
OUT_MP4 = ROOT / "docs" / "showcase" / "cyclocopter_flight.mp4"
OUT_GIF = ROOT / "docs" / "showcase" / "cyclocopter_flight.gif"
LISP_DIR = ROOT.as_posix() + "/"
T_TITLE = 3.0
STILL_TIMES = (5.5, 9.0, 13.0, 18.0, 24.0, 30.5)   # representative stills (storyboard seconds)


def lisp(expr, timeout=7200):
    r = ACAD.autocad_eval_lisp(expr, timeout)
    print(">>", expr[:90], "->", r[:300])
    if r.startswith("ERROR") or r.startswith("TIMEOUT") or r == "nil":
        raise SystemExit("AutoCAD step failed: " + r)
    return r


def render(fps, build):
    FRAMES.mkdir(parents=True, exist_ok=True)
    for p in FRAMES.glob("frame_*.png"):
        p.unlink()
    if build:
        print(ACAD.autocad_new_drawing())
        print(ACAD.autocad_load_lisp(str(ROOT / "cad/showcase/cyclocopter_showcase.lsp")))
        lisp('(list "ok" (ccx:build))', 1800)
    else:
        lisp('(if (not ccx:render-frames) (load "%scad/showcase/cyclocopter_showcase.lsp"))(list "ok" (length *ccx-refs*))' % LISP_DIR, 600)
    t0 = time.time()
    lisp('(ccx:render-frames "%s" %d CCX_T_START CCX_T_END)' % (FRAMES.as_posix() + "/", fps), 4 * 3600)
    print("rendered in %.0f s" % (time.time() - t0))


def put(img, text, y, scale=0.6, color=(235, 235, 235), thick=1):
    cv2.putText(img, text, (18, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thick + 2, cv2.LINE_AA)
    cv2.putText(img, text, (18, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thick, cv2.LINE_AA)


def fit(img, w, h):
    """paint out the MDI window buttons PNGOUT captures top-right, crop to the target aspect ratio, resize"""
    H, W = img.shape[:2]
    img[0:36, W - 110:W] = img[60, 5]
    H, W = img.shape[:2]
    if W / H > w / h:
        nw = int(H * w / h); x0 = (W - nw) // 2; img = img[:, x0:x0 + nw]
    else:
        nh = int(W * h / w); y0 = (H - nh) // 2; img = img[y0:y0 + nh]
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)


def title_card(w, h, slow, fps):
    img = np.full((h, w, 3), (28, 24, 22), np.uint8)
    lines = [("CycloProp quad-cyclocopter", 1.4, (255, 200, 120), 3),
             ("Kinematic visualisation and packaging study - NOT a flight simulation", 0.75, (235, 235, 235), 2),
             ("Four cyclorotor modules (v18); blade pitch from the validated four-bar solver", 0.6, (200, 200, 200), 1),
             ("Rotor speed on screen slowed x%d; body motion prescribed by the control logic" % slow, 0.6, (200, 200, 200), 1),
             ("Competition deliverable: the single module.  IIT Bombay PUSHPAK Grand Challenge 2026", 0.55, (160, 160, 160), 1)]
    y = int(h * 0.36)
    for text, sc, col, th in lines:
        (tw, _), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, sc, th)
        cv2.putText(img, text, ((w - tw) // 2, y), cv2.FONT_HERSHEY_SIMPLEX, sc, col, th, cv2.LINE_AA)
        y += int(58 * sc) + 14
    return img


def encode(fps, width, keep):
    rows = list(csv.DictReader(open(FRAMES / "frames.csv", newline="")))
    if not rows:
        raise SystemExit("no frames.csv rows")
    frames = sorted(FRAMES.glob("frame_*.png"))
    if len(frames) != len(rows):
        print("warning: %d png vs %d csv rows" % (len(frames), len(rows)))
    first = cv2.imread(str(frames[0]))
    h = int(round(width * 9 / 16))
    slow = int(float(rows[0]["slow_factor"]))
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(str(OUT_MP4), fourcc, fps, (width, h))
    if not vw.isOpened():
        raise SystemExit("cv2.VideoWriter could not open " + str(OUT_MP4))
    gif_frames = []
    card = title_card(width, h, slow, fps)
    for i in range(int(T_TITLE * fps)):
        vw.write(card)
        if i % 3 == 0:
            gif_frames.append(card)
    stills_done = set()
    for n, (p, row) in enumerate(zip(frames, rows)):
        img = fit(cv2.imread(str(p)), width, h)
        t = float(row["t_s"])
        rpm = [float(row[k]) for k in ("rpm_FL", "rpm_FR", "rpm_AL", "rpm_AR")]
        put(img, "t = %4.1f s   %s" % (t, row["phase"]), 30, 0.65, (255, 220, 150), 2)
        put(img, "rotor rpm (real) FL %4.0f  FR %4.0f  AL %4.0f  AR %4.0f   |   on screen: slowed x%d" % (*rpm, slow), 58, 0.5)
        put(img, "thrust tilt L %+.1f deg  R %+.1f deg   |   body: x %.2f m  z %.2f m  yaw %.0f deg  roll %.0f deg" % (
            float(row["beta_L_deg"]), float(row["beta_R_deg"]), float(row["x_mm"]) / 1000, float(row["z_mm"]) / 1000,
            float(row["yaw_deg"]), float(row["roll_deg"])), 84, 0.5)
        put(img, "Kinematic visualisation, not a flight simulation. Blade pitch: validated four-bar solver. Module v18.", h - 16, 0.48, (180, 180, 180))
        vw.write(img)
        if n % 2 == 0:
            gif_frames.append(img)
        for st in STILL_TIMES:
            if st not in stills_done and t >= st:
                stills_done.add(st)
                cv2.imwrite(str(FRAMES / ("still_t%04.1fs.png" % st)), img)
    vw.release()
    # GIF: half frame rate, 640 px wide, adaptive palette
    gw = 640; gh = int(round(gw * 9 / 16))
    pil = [Image.fromarray(cv2.cvtColor(cv2.resize(f, (gw, gh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)).quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in gif_frames]
    pil[0].save(OUT_GIF, save_all=True, append_images=pil[1:], duration=int(1000 / (fps / 2)), loop=0, optimize=True)
    dur = (len(frames) + int(T_TITLE * fps)) / fps
    print("MP4 %s: %dx%d, %d fps, %.1f s, %.1f MB" % (OUT_MP4.name, width, h, fps, dur, OUT_MP4.stat().st_size / 1e6))
    print("GIF %s: %dx%d, %d fps, %.1f s, %.1f MB" % (OUT_GIF.name, gw, gh, fps // 2, len(pil) / (fps / 2), OUT_GIF.stat().st_size / 1e6))
    FRAMES_KEEP.mkdir(parents=True, exist_ok=True)
    for p in list(FRAMES.glob("still_*.png")) + [FRAMES / "frames.csv"]:
        shutil.copy(p, FRAMES_KEEP / p.name)
    print("stills and frames.csv copied to", FRAMES_KEEP)
    if not keep:
        for p in frames:
            p.unlink()
        print("frame PNGs deleted (stills kept)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--build", action="store_true", help="new drawing + CCX_BUILD before rendering")
    ap.add_argument("--encode-only", action="store_true")
    ap.add_argument("--keep-frames", action="store_true")
    a = ap.parse_args()
    if not a.encode_only:
        render(a.fps, a.build)
    encode(a.fps, a.width, a.keep_frames)
