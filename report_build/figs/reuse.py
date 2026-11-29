"""Reused project images: copies, composites, and drawings with VISIBLE patches over stale notes.
Every patch is an amber box that says what changed; the original pixels underneath are not imitated."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
REPO = Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2])
FIGS = REPO / "docs/research/figures"
DWG = REPO / "docs/report/figures/drawings"
FONT = r"C:\Windows\Fonts\arial.ttf"
FONTB = r"C:\Windows\Fonts\arialbd.ttf"
sys.path.insert(0, str(ROOT))
import facts as F  # noqa: E402

AMBER, EDGE = (255, 236, 170), (194, 106, 0)

# (sheet, box (x0, y0, x1, y1) in the 3640 x 2573 original, replacement lines)
PATCHES = {
    "01_general_arrangement": [((1375, 1905, 2915, 2114), [
        "REVISION v21.2 (see report): mounting holes and inserts at both side plates are an open design item.",
        "Rotor: 4 blades NACA 0015, c 70, span 250, pivot circle 220, e = 14 (loaded).",
        f"Expected build {F.t('mass_build_g')} with the v21.2 fixes; 61804 centres 70 mm; belt 88T/16T 2MGT 12 mm 130T;",
        "governed 2495 \u00b1 10 rpm (watchdog 2515). This box supersedes the v21.1 note."])],
    "03_spider": [((2370, 1590, 3425, 1646), [
        "Bushing bores 11.1 H7 for iglidur X 8 mm flange bushings (greased) - v21.2 change"])],
    "05_crank_rod": [((1688, 553, 2505, 604), ["FEA factor: see report Table 7.2 (re-run)"]),
                     ((1878, 773, 2465, 823), ["see report Table 7.2"]),
                     ((603, 1356, 908, 1407), ["2.0 mm QI (v21.2)"])],
    "06_turntable_insert": [((250, 1988, 2032, 2038), [
        "Static pre-set e = 12.4 nominal; trim gate e_eff 14.0-14.4 mm at 2495 rpm (v21.2); 3 web windows R12.5-23."]),
        ((250, 2254, 1742, 2304), ["accept e_eff 14.0-14.4 mm at 2495 rpm (v21.2). Stop usable over e = 10.35-16."])],
    "07_side_plate": [((1428, 2064, 1852, 2114), ["mounting inserts: open item"])],
    "09_parts_list": [((1850, 1645, 3342, 1922), [
        "REVISION v21.2 (see report Section 10): the totals below are superseded.",
        f"CAD ledger {F.t('mass_cad_g')} (stepped spacer, film adhesive added); expected build",
        f"{F.t('mass_build_g')} with 2.0 mm rods, equal crank pins and iglidur X; governed 2495 \u00b1 10 rpm;",
        f"thrust {F.t('T_2485_c')} / {F.t('T_2485_low')} at 2485 rpm; T/W {F.t('tw_central')} / {F.t('tw_low')}."])],
}


def patch_sheet(name: str) -> Path:
    im = Image.open(DWG / f"CycloDrone-M2_RevV21.1_{name}.png").convert("RGB")
    d = ImageDraw.Draw(im)
    for (x0, y0, x1, y1), lines in PATCHES.get(name, []):
        d.rectangle([x0, y0, x1, y1], fill=AMBER, outline=EDGE, width=4)
        lh = (y1 - y0 - 12) / len(lines)
        size = int(min(lh * 0.72, 34))
        font = ImageFont.truetype(FONT, size)
        while max(d.textlength(s, font=font) for s in lines) > (x1 - x0 - 20) and size > 14:
            size -= 1
            font = ImageFont.truetype(FONT, size)
        for k, s in enumerate(lines):
            d.text((x0 + 10, y0 + 6 + k * lh + (lh - size) / 2), s, fill=(60, 30, 0), font=font)
    w = 2400
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    out = OUT / f"E_dwg_{name}.png"
    im.save(out, optimize=True)
    return out


def composite(files, cols, name, labels=None, width=2400, pad=20):
    ims = [Image.open(f).convert("RGB") for f in files]
    cw = (width - pad * (cols - 1)) // cols
    ims = [im.resize((cw, int(im.height * cw / im.width)), Image.LANCZOS) for im in ims]
    rows = (len(ims) + cols - 1) // cols
    hs = [max(im.height for im in ims[r * cols:(r + 1) * cols]) for r in range(rows)]
    sheet = Image.new("RGB", (width, sum(hs) + pad * (rows - 1)), "white")
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONTB, 34)
    y = 0
    for r in range(rows):
        for c, im in enumerate(ims[r * cols:(r + 1) * cols]):
            x = c * (cw + pad)
            sheet.paste(im, (x, y))
            if labels:
                d.text((x + 12, y + 8), labels[r * cols + c], fill=(30, 30, 30), font=font)
        y += hs[r] + pad
    out = OUT / f"{name}.png"
    sheet.save(out, optimize=True)
    return out


def copy(src: Path, name: str, width=2000) -> Path:
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    out = OUT / f"{name}.png"
    im.save(out, optimize=True)
    return out


def patch_section_drive(src: Path, name: str) -> Path:
    """Figure 9.3.
    (1) An amber note replaces legend entry 7 ('Hubless 16T pulley (M5)'): the maker lists a 4 mm motor shaft
        (audit H16/H18).
    (2) The '61804 centres 70' dimension label is re-drawn on top of the leader line that crossed it; its text,
        colour and position are unchanged (pixel positions measured on the 1889 x 1565 original)."""
    from matplotlib import font_manager
    dv = font_manager.findfont("DejaVu Sans")
    im = Image.open(src).convert("RGB")
    d = ImageDraw.Draw(im)
    for y in range(398, 738):                         # label background: white, light grey where it sits on the plate
        d.line([(647, y), (681, y)], fill=(225, 225, 225) if y >= 690 else (255, 255, 255))
    f = ImageFont.truetype(dv, 37)
    x0, y0, x1, y1 = f.getbbox("61804 centres 70")
    t = Image.new("RGBA", (x1 - x0 + 2, y1 - y0 + 2), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((1 - x0, 1 - y0), "61804 centres 70", font=f, fill=(31, 95, 168, 255))
    t = t.rotate(90, expand=True)                     # reads bottom to top, as on the original
    im.paste(t, (648, 404), t)
    box = (986, 1186, 1880, 1234)
    d.rectangle(box, fill=AMBER, outline=EDGE, width=2)
    d.text((box[0] + 10, box[1] + 7), "Hubless 16T pulley, bore for the 4 mm motor shaft", font=ImageFont.truetype(dv, 30),
           fill=(26, 26, 26))
    out = OUT / f"{name}.png"
    im.save(out)
    return out


def main():
    made = []
    for n in ("01_general_arrangement", "02_blade", "03_spider", "04_shaft", "05_crank_rod", "06_turntable_insert",
              "07_side_plate", "08_bearing_cartridge", "09_parts_list"):
        made.append(patch_sheet(n))
    made.append(copy(FIGS / "v21_1_iso.png", "E_cad_iso"))
    made.append(composite([FIGS / "v21_1_front.png", FIGS / "v21_1_top.png", FIGS / "v21_1_iso.png",
                           FIGS / "v21_1_pitch_mechanism.png"], 2, "A2_cad_views",
                          ["(a) front", "(b) top", "(c) isometric", "(d) pitch mechanism"]))
    made.append(composite([FIGS / f"v21_1_vectoring_{a}.png" for a in (0, 90, 180, 270)], 4, "E_vectoring_cad",
                          ["\u03b5 = 0\u00b0", "\u03b5 = 90\u00b0", "\u03b5 = 180\u00b0", "\u03b5 = 270\u00b0"]))
    # E_exploded is drawn by fig_redraw.exploded (the same render with numbered part labels), not copied here
    made.append(patch_section_drive(FIGS / "v21_1_section_drive.png", "E_section_drive"))
    fea = FIGS / "fea_template"
    made.append(composite([fea / "blade_skin_vm.png", fea / "blade_spar_vm.png", fea / "crank_vm.png",
                           fea / "ecc_asbuilt_tt_vm.png", fea / "frame_struts_vm.png", fea / "cage_v19_vm.png"], 3, "E_fea",
                          ["(a)", "(b)", "(c)", "(d)", "(e)", "(f)"]))
    for m in made:
        print("wrote", m)


if __name__ == "__main__":
    main()
