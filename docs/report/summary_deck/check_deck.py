#!/usr/bin/env python3
"""Checks for the CycloDrone-M2 Stage 2 summary deck (1_CycloDrone-M2_Summary.pptx).

Usage: python check_deck.py DECK --assets DIR [--only name,name]

Prints "PASS <check>" or "FAIL <check>: <detail>" for each check and exits with 1 on any FAIL.
Python standard library only. The spec is docs/report/SUMMARY_PPT_BRIEF.md (cad-v21_3) and the plan
docs/superpowers/plans/2026-11-29-summary-deck.md (slide-by-slide specification).
"""
import argparse
import hashlib
import html
import os
import re
import sys
import zipfile
from collections import namedtuple

Deck = namedtuple("Deck", "zip slides notes rels charts")

SLIDE_COUNT = 16
SLIDE_SIZE = ('cx="12192000"', 'cy="6858000"')  # LAYOUT_WIDE, 13.33 x 7.5 in
SECTIONS = ["Opening", "Requirement and design", "Aerodynamics", "Structures and drive", "Build", "Close"]
THEME_COLOURS = {
    "dk1": "E6EDF3", "lt1": "0D1117", "dk2": "8B949E", "lt2": "161B22",
    "accent1": "58A6FF", "accent2": "F0883E", "accent3": "3FB950", "accent4": "F85149",
    "accent5": "D2A8FF", "accent6": "79C0FF", "hlink": "58A6FF", "folHlink": "D2A8FF",
}
MEDIA_COUNT = 11  # the 11 images of docs/report/ppt_assets, each stored once


def xml_text(xml):
    """Text of the a:t runs, one line per a:p paragraph, entities decoded."""
    lines = []
    for para in re.findall(r"<a:p[ >].*?</a:p>", xml, flags=re.S):
        lines.append("".join(html.unescape(t) for t in re.findall(r"<a:t(?: [^>]*)?>(.*?)</a:t>", para, flags=re.S)))
    return "\n".join(lines)


def rel_targets(rels_xml, kind):
    """Targets of the relationships whose Type ends with /<kind>."""
    out = []
    for rel in re.findall(r"<Relationship [^>]*>", rels_xml):
        rtype = re.search(r'Type="([^"]*)"', rel).group(1)
        if rtype.endswith("/" + kind):
            out.append(re.search(r'Target="([^"]*)"', rel).group(1))
    return out


def load(path):
    """Read the deck: slide XML, rels, notes text and chart XML, keyed by slide number in show order."""
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    read = lambda name: z.read(name).decode("utf-8")
    pres_rels = read("ppt/_rels/presentation.xml.rels")
    rid_target = dict(re.findall(r'<Relationship [^>]*?Id="([^"]+)"[^>]*?Target="([^"]+)"', pres_rels))
    rid_target.update({rid: t for t, rid in re.findall(r'<Relationship [^>]*?Target="([^"]+)"[^>]*?Id="([^"]+)"', pres_rels)})
    order = re.findall(r'<p:sldId [^>]*r:id="([^"]+)"', read("ppt/presentation.xml"))
    slides, rels, notes, charts = {}, {}, {}, {}
    for n, rid in enumerate(order, start=1):
        part = "ppt/" + rid_target[rid]
        slides[n] = read(part)
        rel_name = part.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
        rels[n] = read(rel_name) if rel_name in names else ""
        notes[n] = "".join(xml_text(read("ppt/notesSlides/" + os.path.basename(t)))
                           for t in rel_targets(rels[n], "notesSlide"))
        charts[n] = [read("ppt/charts/" + os.path.basename(t)) for t in rel_targets(rels[n], "chart")]
    return Deck(z, slides, notes, rels, charts)


def check_structure(deck, args):
    fails = []
    if len(deck.slides) != SLIDE_COUNT:
        fails.append(f"{len(deck.slides)} slides, expected {SLIDE_COUNT}")
    pres = deck.zip.read("ppt/presentation.xml").decode("utf-8")
    size = re.search(r"<p:sldSz [^>]*>", pres)
    if not size or not all(s in size.group(0) for s in SLIDE_SIZE):
        fails.append(f"slide size {size.group(0) if size else 'missing'}, expected 12192000 x 6858000 EMU")
    for n in deck.slides:
        if len(re.sub(r"[\s\d]", "", deck.notes.get(n, ""))) < 20:
            fails.append(f"slide {n}: no speaker notes")
    sections = [html.unescape(s) for s in re.findall(r'<p14:section name="([^"]*)"', pres)]
    if sections != SECTIONS:
        fails.append(f"sections {sections}, expected {SECTIONS}")
    return fails


def check_theme(deck, args):
    fails = []
    theme = deck.zip.read("ppt/theme/theme1.xml").decode("utf-8")
    scheme = re.search(r"<a:clrScheme .*?</a:clrScheme>", theme, flags=re.S)
    if not scheme:
        return ["ppt/theme/theme1.xml has no a:clrScheme"]
    for key, want in THEME_COLOURS.items():
        got = re.search(rf'<a:{key}>\s*<a:srgbClr val="([^"]*)"', scheme.group(0))
        if not got or got.group(1).upper() != want:
            fails.append(f"{key} is {got.group(1) if got else 'not an sRGB colour'}, expected {want}")
    for name in deck.zip.namelist():
        if name.endswith((".xml", ".rels")):
            for val in re.findall(r'srgbClr val="([^"]*)"', deck.zip.read(name).decode("utf-8", "replace")):
                if not re.fullmatch(r"[0-9A-Fa-f]{6}", val):
                    fails.append(f'{name}: srgbClr val="{val}" is not 6 hex digits')
    for name in sorted(n for n in deck.zip.namelist() if re.fullmatch(r"ppt/notesMasters/notesMaster\d+\.xml", n)):
        cmap = re.search(r"<p:clrMap [^>]*>", deck.zip.read(name).decode("utf-8"))
        got = dict(re.findall(r'(\w+)="(\w+)"', cmap.group(0))) if cmap else {}
        for key, want in NOTES_CLRMAP.items():
            if got.get(key) != want:
                fails.append(f"{name}: clrMap {key}={got.get(key)!r}, expected {want!r} (notes text would be light on "
                             f"the white notes pane)")
    return fails


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def check_media(deck, args):
    if not args.assets or not os.path.isdir(args.assets):
        return [f"--assets {args.assets!r} is not a folder"]
    assets = {}
    for f in sorted(os.listdir(args.assets)):
        with open(os.path.join(args.assets, f), "rb") as fh:
            assets[sha256(fh.read())] = f
    fails, seen = [], {}
    media = sorted(n for n in deck.zip.namelist() if n.startswith("ppt/media/") and not n.endswith("/"))
    for name in media:
        h = sha256(deck.zip.read(name))
        short = os.path.basename(name)
        if h not in assets:
            fails.append(f"{short} matches no file in {args.assets}")
        if h in seen:
            fails.append(f"{short} duplicates {seen[h]}")
        seen.setdefault(h, short)
    if len(media) != MEDIA_COUNT:
        fails.append(f"{len(media)} media parts, expected {MEDIA_COUNT}")
    return fails


# ---------------------------------------------------------------- content: the plan's slide-by-slide specification
NBSP = " "
# a space between a number and its unit or % must be a non-breaking space (same pattern as nbsp() in build_deck.js)
NBSP_RE = re.compile(r"(\d) (?=(?:%|N|g|mm|rpm|s|A|W|MPa|m/s)(?![A-Za-z]))")
# number tokens; the look-behind keeps identifiers (M2, V2812, verify_stage2) and range ends (13-20) whole
TOKEN_RE = re.compile(r"(?<![\w.])[−+-]?\d[\d,.]*")

URL = {  # docs/report/EVIDENCE_LINKS.md on cad-v21_3 (11ed519), every ID checked on 30 Nov
    "pack": "https://drive.google.com/drive/folders/1Yf2KuEzN20y1UnuLH4Pfy44ckcNuJeG1",
    "index": "https://drive.google.com/file/d/1p7RT8pE-uoJE_gSVSeZm4dCUbFaC6cJE/view",
    "repo": "https://github.com/Atharva-Sharma7/Cyclorotor-IITB",
    "dp": "https://drive.google.com/file/d/1FHcphVrw3ufCzlRLweIP-5z8lVQ7QLbI/view",
    "revs": "https://drive.google.com/file/d/1GXq-rOHeXk4IYyI8PiKSoVawBovHiDx9/view",
    "history": "https://drive.google.com/file/d/12u8poKksPPBXpJnqYaYfXSdC7-Vgk4v0/view",
    "of": "https://drive.google.com/file/d/1AwKQAtoIi8kEXpwCablQFxARFLFhjuGK/view",
    "flhover": "https://drive.google.com/file/d/17peP3QvVQz5Oi-8VYT77wkFRie-Rm3Wt/view",
    "cmp": "https://drive.google.com/file/d/1wl-5ISNyK2ogDOPWlacsAxgi0Bm8gK7l/view",
    "wind": "https://drive.google.com/drive/folders/1aBGfqbxo1dum3x6KYza4TOdTtso0ZJGc",
    "fe": "https://drive.google.com/drive/folders/1rSeaQq3jjndIJVUwM2MWHxC0lXh1xX1F",
    "plan": "https://drive.google.com/file/d/1eWjd68yWEGYT-Hvg5MAFw2rQAiqanq1X/view",
    "bom": "https://drive.google.com/file/d/1aOO5NGGWocu-pYHqmLFCjt8jhdkPlctI/view",
    "step": "https://drive.google.com/file/d/1ZXGThdhlGR429PL1CoDh11q-f0fOnAeD/view",
    "mass": "https://drive.google.com/file/d/1LDFLpMZwW7J4TA8XVa5voG2Ytluv0Xhp/view",
    "s01": "https://drive.google.com/file/d/1zu4575yfFJHR-Qjlp3r4w8FkgG6QKrXs/view",
    "s05": "https://drive.google.com/file/d/1SxQK8GqROz7A8a_MPaexL9HR8ike-kJk/view",
    "s06": "https://drive.google.com/file/d/1YHAA8xEAxlOD49wGYiZ1jS2hOroNJBXy/view",
    # GitHub copies on main for files the Drive pack does not hold (Atharva, 30 Nov; HTTP 200 signed out, 30 Nov)
    "unum": "https://github.com/Atharva-Sharma7/Cyclorotor-IITB/blob/main/cfd/results/unum_v21_3.txt",
    "drive": "https://github.com/Atharva-Sharma7/Cyclorotor-IITB/blob/main/docs/report/drive_margin_wind_v21_3.md",
    "results": "https://github.com/Atharva-Sharma7/Cyclorotor-IITB/blob/main/tools/fea/rerun_2026_11_26/RESULTS_v21_3.md",
}
LINKS = {  # the links each slide must carry, and no others
    1: set(), 2: {"dp"}, 3: {"s01", "step"}, 4: {"s05"}, 5: {"index", "repo"}, 6: {"of", "flhover"},
    7: {"revs", "unum"}, 8: {"wind", "cmp"}, 9: {"cmp", "of"}, 10: {"results", "fe"}, 11: {"drive", "dp"},
    12: {"step", "s05", "s06"}, 13: {"plan", "bom"}, 14: {"plan", "bom"}, 15: {"dp", "mass"}, 16: {"pack", "repo"},
}
EVIDENCE_ROW = range(2, 16)  # result slides carry an "Evidence:" row

# Strings must appear in the slide's text or chart text (U+00A0 read as a space); floats must be chart values.
EXPECT = {
    1: ["CycloDrone-M2: a build-ready cyclorotor propulsion module",
        "Team VAYU CRAFT · TM-68617291604 · IIT Bombay PUSHPAK Grand Challenge 2026 · CycloProp Stage 2"],
    2: ["Every requirement is met with margin", "14.84 N", "thrust (target ≥ 10 N): +48 %", "T/W 2.797",
        "target > 2.5: +12 % (low edge 2.607)", "360°", "thrust vectoring, no tilting parts",
        10, 14.84, 13.83, 2.5, 2.797, 2.607],
    3: ["One compact module: rotor, linkage, vectoring and drive", "4 blades NACA 0015, chord 70, span 250, R 110 mm",
        "2495 ± 10 rpm, governed", "530.8 g CAD / 540.9 g build", "V2812 KV925 + Gates 2MGT 5.5 : 1 belt",
        "Pololu #5200 gearmotor", "CFRP shaft on an SKF 61804 pair"],
    4: ["A four-bar turns one eccentric into the whole pitch schedule", "+45.70° / −27.13°", "crank 25 mm",
        "rod 115.08 mm", "eccentric 14 mm",
        0, 30, 60, 90, 120, 150, 165, 180, 210, 240, 270, 300, 330, 345, 360,
        45.1, 33.5, 14.3, -3.9, -17.9, -25.8, -27.1, -26.4, -19.3, -6.0, 10.6, 27.8, 41.6, 45.2],
    5: ["A margin-based workflow with one source of truth", "Requirements", "5 × 5 risk matrix",
        "Pareto front · constrained design optimisation · one-factor-at-a-time study", "digital-mock-up collision sweep",
        "URANS k-ω SST · Grid Convergence Index · RSS uncertainty budget (ASME V&V 20 style)",
        "critical-plane Goodman · Campbell / Dunkerley / Rayleigh · ISO 21940-11 balancing", "PD / PI control",
        "ISO 286 fits", "9 drawing sheets · STEP · assembly plan", "Two-code CFD", "Build package"],
    6: ["Two independent CFD codes agree within 0.4 %", "−0.4 %",
        "OpenFOAM 15.61 N vs Fluent 15.68 N, hover at 2495 rpm, 2D", "OpenFOAM 14", "Ansys Fluent 2026 R1",
        "2D URANS, k-ω SST", "rotating cage + 4 pitching zones, sliding interfaces", "sliding mesh, pitch law in a UDF",
        "248,194 cells (O-grid)", "247,990 cells", "adaptive, Courant ≤ 12", "1° per step",
        "Fluent pressure field, wind case T2 (2 m/s)"],
    7: ["The thrust prediction is converged: 1.58 % numerical uncertainty",
        "Settled mean (revs 13-20) 13.239 N · drift +0.04 %/rev · affinity-law scaling checked within 0.5 %",
        "Grid term from two grids; 2.6 % is the conservative alternative.",
        "Power: the production mesh reads about 5 % low, so the power band carries +5 %.",
        0.25, 1.56, 0.11, 0, 1.58, 12.898, 12.974, 13.021, 13.049, 13.069, 13.249, 13.315, 13.262, 13.369, 13.28,
        13.188, 13.183, 13.239],
    8: ["The rotor was simulated in wind from every direction",
        "The rotor turns one way, so wind on the advancing side boosts thrust: a rotation-direction asymmetry "
        "predicted from C±4 and confirmed by O+45.",
        "Orange: a 4 m/s tailwind is descent-like and state-sensitive, from −38 to +27 % (slide 9).",
        "H2 · 2 m/s head", "H4 · 4 m/s head", "T2 · 2 m/s tail", "T4 · 4 m/s tail, on the thrust axis",
        "T4m · 4 m/s tail, matched set-up", "C+4 · 4 m/s cross (+n)", "C−4 · 4 m/s cross (−n)",
        "O+45 · 4 m/s oblique", "O−45 · 4 m/s oblique",
        -11.1, -15.9, 2.2, 27.2, -38.0, 113.5, -13.1, 50.9, -16.7],
    9: ["Both codes identify the one regime to avoid", "−38 %", "Fluent, matched set-up", "−42 %", "OpenFOAM",
        "the 2D analogue of helicopter vortex-ring state (V/v_h ≈ 0.36)",
        "Kept outside the operating envelope; T/W stays above 1.5 even there.",
        "A second flow state (wind exactly on the thrust axis) reached +27 % and was still rising, so the regime is "
        "state-sensitive.",
        "Fluent, matched set-up: the wake is held ahead of the rotor"],
    10: ["FE confirms the main load path; four items go to the next phase",
         "Cross-pin hole, fatigue after a bond failure (12 mm ring)", "3.29", "Cross-pin joint, static (spar bearing)",
         "2.54", "Eccentric pin (clamped)", "2.88", "Turntable insert", "2.07",
         "Crank bore edge (10 mm width; conservative)", "1.80", "Blade spar root", "2.02", "2.0",
         "Pitch rods, buckling", "3.13", "Next phase",
         "Crank pin: 2.88 / 2.74 (design / bound) with Kf 1; the design case meets 1.5 if the press-fit fretting "
         "factor is 1.9 or less",
         "Blade spar at the lower bushing: analytical estimate 1.68 vs 2.0; FE of that section",
         "Rotor modes: Python modal model with Dunkerley / Rayleigh bounds; FE cross-check",
         "Eccentric limit speed: met with 15-30 N/µm bearing seats; 30 rpm short with 7.5 N/µm seats and not met "
         "with +25 % compliance; pre-set trimmed on the rig",
         "Crank Goodman map: slip fit, design case (table: as-drawn press fit, bound case)",
         "Turntable insert Goodman map: design case (table: bound case)", "FE fatigue maps"],
    11: ["The drive runs inside its maker ratings at the central prediction",
         "Vectoring: 90° step to 90 % in 0.87 s (PD control, encoder)",
         "Speed governor holds 2495 rpm within 2.5-4.7 rpm for ±10 % torque steps", "Belt factor 1.66",
         "Limit: at the full setting in a 4 m/s crosswind or oblique wind on the advancing side, the motor would exceed "
         "its peak rating (up to 171 %, C+4). The operating envelope holds the setting below full rated speed in such "
         "winds.",
         "Hover, central", "Hover, +5 % grid allowance", "Wind H2, H4, T2, C−4, O−45: 26-68 %", "Tailwind T4",
         "Motor current, % of the 41.4 A peak rating (100 % = peak)", 75, 79, 68, 92],
    12: ["112 parts, zero interferences over a full revolution", "collisions at 36 rotor angles × 8 turntable angles",
         "Parametric AutoLISP model", "9 drawing sheets (8 drawings and a parts list)", "STEP, 115 bodies",
         "Two-plane balance: static unbalance 0", "Sheet 05: crank, pitch rod and cross-pin",
         "Sheet 06: turntable and insert"],
    13: ["Designed to be built: few unique parts, simple processes", "530.8 g",
         "module mass in CAD (540.9 g expected as built)", "Identical blades, spars, cranks and rods",
         "Both spiders from one CNC program", "ISO 286 fits", "Jigs for rod length (±0.05 mm) and crank angle",
         "Composite made in house", "CFRP tube and strip", "Machined metal", "PA-CF printed", "Bought as supplied",
         "Purchased, not modelled", "Mass by class (g), total 530.8 g CAD", 122.8, 109.2, 97.8, 18.0, 147.3, 35.7],
    14: ["Rs 90,347 and five weeks to the first module", "Rs 90,347", "first module", "Rs 52,646",
         "per module in a batch of 5", "5 weeks", "from the go-ahead to the spin programme",
         "W1: orders, CNC RFQ, prints, mould", "W2-3: panels, blades, machined parts, sub-assemblies",
         "W4: bench test, final assembly, tap test, balancing", "W5: spin programme and thrust measurements"],
    15: ["23 g of weight headroom before T/W reaches 2.5", "540.9 g", "expected build", "564 g",
         "where the low edge reaches T/W 2.5", "23 g", "headroom", "T/W, central", "T/W, low edge", "Requirement 2.5",
         500, 520, 540.9, 550, 564, 580, 3.027, 2.91, 2.797, 2.751, 2.683, 2.609, 2.821, 2.712, 2.607, 2.564, 2.5,
         2.431],
    16: ["Build-ready, traceable and reproducible",
         "The CycloDrone-M2 module is build-ready: complete CAD, drawings, costed BOM and assembly plan, every "
         "requirement predicted to be met with margin, confirmed by two CFD codes, a converged uncertainty study, an "
         "8-case wind study and FE of the main load path.",
         "Evidence pack (Google Drive)", "Project repository (GitHub)",
         "3_Project_Files/ in this zip: run python tools/verify_stage2.py to re-check every headline number "
         "(10 of 10 pass)"],
}

# Chart values by category: (category text, U+00A0 read as a space, or the x value of an XY chart; value).
EXPECT_PAIRS = {
    2: [("Target", 10), ("Achieved, central", 14.84), ("Achieved, low edge", 13.83),
        ("Target", 2.5), ("Achieved, central", 2.797), ("Achieved, low edge", 2.607)],
    4: list(zip([0, 30, 60, 90, 120, 150, 165, 180, 210, 240, 270, 300, 330, 345, 360],
                [45.1, 33.5, 14.3, -3.9, -17.9, -25.8, -27.1, -26.4, -19.3, -6.0, 10.6, 27.8, 41.6, 45.2, 45.1])),
    7: [("Statistics", 0.25), ("Grid", 1.56), ("Time step", 0.11), ("Outer iterations", 0), ("RSS total", 1.58)]
       + list(zip(range(9, 21), [12.898, 12.974, 13.021, 13.049, 13.069, 13.249, 13.315, 13.262, 13.369, 13.28,
                                 13.188, 13.183]))
       + [(rev, 13.239) for rev in range(13, 21)],
    8: [("H2 · 2 m/s head", -11.1), ("H4 · 4 m/s head", -15.9), ("T2 · 2 m/s tail", 2.2),
        ("T4 · 4 m/s tail, on the thrust axis", 27.2), ("T4m · 4 m/s tail, matched set-up", -38.0),
        ("C+4 · 4 m/s cross (+n)", 113.5), ("C−4 · 4 m/s cross (−n)", -13.1), ("O+45 · 4 m/s oblique", 50.9),
        ("O−45 · 4 m/s oblique", -16.7)],
    11: [("Hover, central", 75), ("Hover, +5 % grid allowance", 79), ("Wind H2, H4, T2, C−4, O−45: 26-68 %", 68),
         ("Tailwind T4", 92)],
    13: [("Composite made in house", 122.8), ("CFRP tube and strip", 109.2), ("Machined metal", 97.8),
         ("PA-CF printed", 18.0), ("Bought as supplied", 147.3), ("Purchased, not modelled", 35.7)],
    14: [(label, v) for label, start, weeks in [("W1: orders, CNC RFQ, prints, mould", 0, 1),
                                                 ("W2-3: panels, blades, machined parts, sub-assemblies", 1, 2),
                                                 ("W4: bench test, final assembly, tap test, balancing", 3, 1),
                                                 ("W5: spin programme and thrust measurements", 4, 1)]
         for v in (start, weeks)],
    15: list(zip([500, 520, 540.9, 550, 564, 580], [3.027, 2.910, 2.797, 2.751, 2.683, 2.609]))
        + list(zip([500, 520, 540.9, 550, 564, 580], [2.821, 2.712, 2.607, 2.564, 2.500, 2.431]))
        + [(m, 2.5) for m in [500, 520, 540.9, 550, 564, 580]] + [(540.9, 2.35), (540.9, 3.05)],
}

# Numbers a slide (text, charts, notes) may show beyond those in its EXPECT strings and chart pairs, with sources.
# Signs count; unsigned integers up to 12 are exempt; each slide may also show its own slide number.
EXTRA = {
    2: {2485: "design_point_v21_3.json: thrust and T/W quoted at the lowest governed speed, 2485 rpm",
        2495: "design_point_v21_3.json: governed 2495 ± 10 rpm",
        15.88: "design_point_v21_3.json T_lit_band_N: band 13.83-15.88 N",
        540.9: "brief §15: expected build"},
    4: {360: "brief §4 notes: vectoring through 360°"},
    7: {13.69: "design_point_v21_3.json T_lit_band_N: band with the conservative 2.6 %",
        16.04: "design_point_v21_3.json T_lit_band_N: band with the conservative 2.6 %",
        2.580: "T/W low edge with the conservative 2.6 %: 13.69 N / (540.9 g x 9.80665), rounded down "
               "(Atharva, 30 Nov; replaces 2.601, which was for an earlier mass)",
        540.9: "brief §15: expected build"},
    8: {11.5: "fluent/wind/4m/COMPARISON.md: matched set-up 11.47° off the thrust axis",
        -42: "post_OF1_OF2.txt / cfd/results/SUMMARY_v21_3.md: OpenFOAM −42 %"},
    9: {0.58: "cfd/results/SUMMARY_v21_3.md: T/W x 0.58 at −42 %", 2.607: "brief §2", 2.797: "brief §2"},
    10: {0.5: "RESULTS_v21_3.md: Goodman read 0.5 mm from every singular line",
         3.42: "RESULTS_v21_3.md §2: cross-pin fatigue, design case",
         14.4: "RESULTS_v21_3.md §2: 14.4 mm eccentric trim"},
    11: {107: "drive_margin_wind_v21_3.md: high-power edge, 107 % of the motor peak",
         112: "drive_margin_wind_v21_3.md: high-power edge with +5 %, 112 % of the motor peak"},
}

# Strings the speaker notes must contain (facts the review found missing or wrong, 30 Nov).
EXPECT_NOTES = {
    2: ["at 2485 rpm, the low end of the governed 2495 ± 10 rpm"],
    7: ["T/W low edge 2.580"],
    12: ["nine drawing sheets (eight drawings and a parts list)"],
    10: ["2.88 / 2.74 with Kf 1", "15-30 N/µm", "7.5 N/µm"],
    11: ["about 107 % of the 41.4 A peak", "112 % with the +5 % grid allowance", "up to 171 %"],
}

# Notes master colour map: notes text dark on the white notes pane (the theme's lt1 is the dark colour).
NOTES_CLRMAP = {"bg1": "dk1", "tx1": "lt1", "bg2": "dk2", "tx2": "lt2"}

FORBIDDEN = [  # in slide text and notes
    (r"\bflown\b", "Stage 2 is CAE only"),
    (r"stage2-final", "repository root only"),
    (r"[Ee]very part on the main load path passes", "RESULTS_v21_3.md §2 has open items"),
    (r"stays inside its ratings", "not established at a reduced setting"),
    (r"\b(?:measured|tested)\b", "Stage 2 is CAE only"),
    (r"central prediction at the governed 2495 rpm", "design_point_v21_3.json quotes thrust and T/W at 2485 rpm"),
    (r"\bThe one limit\b", "the hover high edge also reaches the motor peak rating (drive_margin_wind_v21_3.md)"),
    (r"met at nominal cage stiffness", "RESULTS_v21_3.md §2: 30 rpm short with 7.5 N/µm seats"),
    (r"2\.74 with Kf 1; meets if", "the 1.9 limit is 2.88 / 1.5, the design case (RESULTS_v21_3.md §3)"),
    (r"\b(?:9|nine) (?:manufacturing )?drawings\b", "sheet 09 is a parts list: 9 drawing sheets, 8 drawings"),
]


def chart_strings(deck, n):
    """Chart titles, axis titles and cache values (series names, categories, numbers) of slide n."""
    out = []
    for xml in deck.charts[n]:
        out += [html.unescape(t) for t in re.findall(r"<a:t(?: [^>]*)?>(.*?)</a:t>", xml, flags=re.S)]
        out += [html.unescape(v) for v in re.findall(r"<c:v>(.*?)</c:v>", xml, flags=re.S)]
    return out


def shown_text(deck, n):
    """Everything slide n shows as text, U+00A0 read as a space."""
    return (xml_text(deck.slides[n]) + "\n" + "\n".join(chart_strings(deck, n))).replace(NBSP, " ")


def chart_numbers(deck, n):
    vals = []
    for s in chart_strings(deck, n):
        try:
            vals.append(float(s))
        except ValueError:
            pass
    return vals


def signed_value(tok):
    """'−38' -> -38.0, '+5' -> 5.0, '248,194' -> 248194.0 (U+2212 and '-' are minus signs)."""
    return float(tok.rstrip(".,").replace("−", "-").replace("+", "").replace(",", ""))


def tokens(text):
    return [t.rstrip(".,") for t in TOKEN_RE.findall(text)]


def category_key(cat):
    """Chart category as compared with EXPECT_PAIRS: a number for XY / numeric axes, else the text."""
    cat = cat.replace(NBSP, " ")
    try:
        return round(float(cat), 6)
    except ValueError:
        return cat


def chart_pairs(deck, n):
    """(category, value) pairs of every series in slide n's charts; blank values are skipped."""
    pairs = set()
    pt = r'<c:pt idx="(\d+)">\s*<c:v>(.*?)</c:v>\s*</c:pt>'
    for xml in deck.charts[n]:
        for ser in re.findall(r"<c:ser>.*?</c:ser>", xml, flags=re.S):
            cat = re.search(r"<c:(cat|xVal)>(.*?)</c:\1>", ser, flags=re.S)
            val = re.search(r"<c:(val|yVal)>(.*?)</c:\1>", ser, flags=re.S)
            if not (cat and val):
                continue
            cats = dict(re.findall(pt, cat.group(2), flags=re.S))
            for idx, v in re.findall(pt, val.group(2), flags=re.S):
                if v.strip() and idx in cats:
                    pairs.add((category_key(html.unescape(cats[idx])), round(float(v), 6)))
    return pairs


def allowed_for(n):
    """Signed numbers slide n may show: its slide number, its EXPECT strings and values, chart pairs and EXTRA."""
    vals = {float(n)}
    for item in EXPECT.get(n, []):
        vals.update(map(signed_value, tokens(item)) if isinstance(item, str) else [float(item)])
    for cat, v in EXPECT_PAIRS.get(n, []):
        vals.add(float(v))
        vals.update([float(cat)] if isinstance(cat, (int, float)) else map(signed_value, tokens(cat)))
    vals.update(float(v) for v in EXTRA.get(n, {}))
    return {round(v, 6) for v in vals}


def check_numbers(deck, args):
    fails = []
    for n, items in EXPECT.items():
        text, nums = shown_text(deck, n), chart_numbers(deck, n)
        for item in items:
            if isinstance(item, str):
                if item not in text:
                    fails.append(f'slide {n}: "{item}" missing')
            elif not any(abs(v - item) < 1e-9 for v in nums):
                fails.append(f"slide {n}: chart value {item} missing")
    for n, want in EXPECT_PAIRS.items():
        got = chart_pairs(deck, n)
        for cat, v in want:
            if (category_key(cat) if isinstance(cat, str) else round(float(cat), 6), round(float(v), 6)) not in got:
                fails.append(f"slide {n}: chart value {v} for {cat!r} missing")
    for n, items in EXPECT_NOTES.items():
        for item in items:
            if item not in deck.notes[n].replace(NBSP, " "):
                fails.append(f'slide {n} notes: "{item}" missing')
    for n in deck.slides:
        allowed = allowed_for(n)
        shown = shown_text(deck, n) + "\n" + deck.notes[n].replace(NBSP, " ")
        for tok in tokens(shown):
            v = signed_value(tok)
            if tok[0] not in "+-−" and v == int(v) and v <= 12:
                continue
            if round(v, 6) not in allowed:
                fails.append(f"slide {n}: {tok} is in no source for this slide")
    return fails


def check_links(deck, args):
    fails, known = [], set(URL.values())
    for n in deck.slides:
        got = {html.unescape(t) for t in rel_targets(deck.rels[n], "hyperlink")}
        want = {URL[k] for k in LINKS.get(n, set())}
        for url in sorted(got - known):
            fails.append(f"slide {n}: {url} is not an EVIDENCE_LINKS URL")
        for url in sorted(want - got):
            fails.append(f"slide {n}: missing {url}")
        for url in sorted((got & known) - want):
            fails.append(f"slide {n}: {url} belongs on another slide")
        if n in EVIDENCE_ROW and "Evidence:" not in shown_text(deck, n):
            fails.append(f"slide {n}: no Evidence row")
    return fails


def check_wording(deck, args):
    fails = []
    for n in deck.slides:
        text = shown_text(deck, n) + "\n" + deck.notes[n].replace(NBSP, " ")
        for pattern, why in FORBIDDEN:
            m = re.search(pattern, text)
            if m:
                fails.append(f'slide {n}: "{m.group(0)}" ({why})')
    count171 = {n: shown_text(deck, n).count("171 %") for n in deck.slides}
    if sum(count171.values()) != 1 or count171.get(11) != 1:
        fails.append(f'"171 %" must appear once, on slide 11: {[n for n, c in count171.items() if c for _ in range(c)]}')
    slides27 = sorted(n for n in deck.slides if "+27" in shown_text(deck, n))
    if slides27 != [8, 9]:
        fails.append(f'"+27" must appear on slides 8 and 9 only: {slides27}')
    return fails


def check_nbsp(deck, args):
    fails = []
    for n in deck.slides:
        for xml in [deck.slides[n]] + deck.charts[n]:
            texts = re.findall(r"<a:t(?: [^>]*)?>(.*?)</a:t>", xml, flags=re.S) + re.findall(r"<c:v>(.*?)</c:v>", xml, flags=re.S)
            for t in map(html.unescape, texts):
                for m in NBSP_RE.finditer(t):
                    fails.append(f'slide {n}: "{t[max(0, m.start() - 12):m.end() + 6]}"')
    return fails


def check_layout(deck, args):
    """Layout points that PowerPoint's render shows but the text checks cannot (Task 3)."""
    fails = []
    if not any('<c:crossesAt val="-40"/>' in x for x in deck.charts[4]):
        fails.append("slide 4: the x axis is not at the bottom of the pitch chart (no crossesAt -40)")
    if not any('<c:tickLblPos val="low"/>' in x for x in deck.charts[8]):
        fails.append("slide 8: the wind-case labels are not at the low end of the axis")
    if not re.search(r'<a:srcRect\b[^>]*\b[lrtb]="[1-9]', deck.slides[3]):
        fails.append("slide 3: sheet 01 is not cropped (no a:srcRect)")
    if "Expected build 540.9 g" not in [s.replace(NBSP, " ") for s in chart_strings(deck, 15)]:
        fails.append('slide 15: no "Expected build 540.9 g" marker series')
    return fails


CHECKS = {
    "structure": check_structure,
    "theme": check_theme,
    "media": check_media,
    "numbers": check_numbers,
    "links": check_links,
    "wording": check_wording,
    "nbsp": check_nbsp,
    "layout": check_layout,
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck")
    ap.add_argument("--assets", help="folder with the 11 images of docs/report/ppt_assets")
    ap.add_argument("--only", help="comma-separated check names: " + ", ".join(CHECKS))
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # slide text has ≥, −, ± (Windows consoles default to cp1252)
    names = args.only.split(",") if args.only else list(CHECKS)
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        ap.error(f"unknown check(s) {unknown}; known: {list(CHECKS)}")
    deck = load(args.deck)
    failed = False
    for name in names:
        fails = CHECKS[name](deck, args)
        if fails:
            failed = True
            more = f" ... and {len(fails) - 12} more" if len(fails) > 12 else ""
            print(f"FAIL {name}: {len(fails)} problem(s): " + "; ".join(fails[:12]) + more)
        else:
            print(f"PASS {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
