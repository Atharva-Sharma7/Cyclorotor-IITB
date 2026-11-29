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
        lines.append("".join(html.unescape(t) for t in re.findall(r"<a:t>(.*?)</a:t>", para, flags=re.S)))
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


CHECKS = {
    "structure": check_structure,
    "theme": check_theme,
    "media": check_media,
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck")
    ap.add_argument("--assets", help="folder with the 11 images of docs/report/ppt_assets")
    ap.add_argument("--only", help="comma-separated check names: " + ", ".join(CHECKS))
    args = ap.parse_args(argv)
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
            print(f"FAIL {name}: " + "; ".join(fails))
        else:
            print(f"PASS {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
