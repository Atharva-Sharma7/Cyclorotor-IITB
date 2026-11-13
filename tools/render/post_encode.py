"""Captions and video encoding for the rendered frames (system Python with Pillow, plus ffmpeg).

python post_encode.py --preset max                # out/frames_max -> out/cyclocopter_v21_1_flight_max.mp4
python post_encode.py --preset max --no-captions  # clean version
Captions come from scene.json (numbers taken from the simulation summary); they fade in and out.
For a 4K render a 1080p copy is written as well, for sharing.
"""
import argparse
import glob
import json
import os
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = {"max": 60, "high": 30, "fast": 30, "draft": 30}
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "C:/Windows/Fonts/segoeui.ttf",
         "/System/Library/Fonts/Supplemental/Arial.ttf"]


def font(size, bold=False):
    for f in FONTS:
        g = f.replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf").replace("segoeui.ttf", "segoeuib.ttf") if bold else f
        for cand in (g, f):
            if os.path.exists(cand):
                return ImageFont.truetype(cand, size)
    return ImageFont.load_default(size=size)


def caption_alpha(t, c, fade=0.35):
    if t < c["t0"] or t > c["t1"]:
        return 0.0
    return max(0.0, min(1.0, (t - c["t0"]) / fade, (c["t1"] - t) / fade))


def draw(img, caps, t):
    W, H = img.size
    s = H / 1080.0
    ft, fl = font(int(34 * s), True), font(int(24 * s))
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for c in caps:
        a = caption_alpha(t, c)
        if a <= 0:
            continue
        x, y = int(60 * s), int(H - 170 * s)
        wt = max(d.textlength(c["title"], font=ft), d.textlength(c["line"], font=fl))
        d.rounded_rectangle([x - 22 * s, y - 18 * s, x + wt + 22 * s, y + 98 * s], radius=int(10 * s),
                            fill=(10, 10, 12, int(150 * a)))
        d.text((x, y), c["title"], font=ft, fill=(255, 255, 255, int(255 * a)))
        d.text((x, y + 50 * s), c["line"], font=fl, fill=(225, 225, 220, int(255 * a)))
    return Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="draft")
    ap.add_argument("--fps", type=int, default=None)
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--no-captions", action="store_true")
    a = ap.parse_args()
    fps = a.fps or FPS.get(a.preset, 30)
    src = os.path.join(a.out, f"frames_{a.preset}")
    frames = sorted(glob.glob(os.path.join(src, "f_*.png")))
    if not frames:
        raise SystemExit(f"no frames in {src}")
    caps = [] if a.no_captions else json.load(open(os.path.join(HERE, "scene.json")))["captions"]
    dst = os.path.join(a.out, f"final_{a.preset}")
    os.makedirs(dst, exist_ok=True)
    for i, f in enumerate(frames):
        n = int(os.path.basename(f)[2:7])
        out = os.path.join(dst, f"f_{i + 1:05d}.png")
        if not os.path.exists(out):
            draw(Image.open(f), caps, (n - 1) / fps).save(out)
    ff = shutil.which("ffmpeg")
    mp4 = os.path.join(a.out, f"cyclocopter_v21_1_flight_{a.preset}{'_clean' if a.no_captions else ''}.mp4")
    cmd = [ff or "ffmpeg", "-y", "-framerate", str(fps), "-i", os.path.join(dst, "f_%05d.png"),
           "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4]
    if not ff:
        print("ffmpeg not found; run:\n  " + " ".join(cmd))
        return
    subprocess.run(cmd, check=True)
    print("video:", mp4)
    W, H = Image.open(frames[0]).size
    if H > 1080:
        small = mp4.replace(".mp4", "_1080p.mp4")
        subprocess.run([ff, "-y", "-i", mp4, "-vf", "scale=1920:-2:flags=lanczos", "-c:v", "libx264", "-preset", "slow",
                        "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", small], check=True)
        print("video (1080p):", small)


if __name__ == "__main__":
    main()
