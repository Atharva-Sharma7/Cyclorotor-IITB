#!/usr/bin/env python3
"""Tests for check_deck.py: the built deck passes, and each planted error makes its check FAIL.

Usage: python test_check_deck.py [DECK] [--assets DIR]   (defaults: ../1_CycloDrone-M2_Summary.pptx, $ASSETS_DIR)
Python standard library only. Planted errors are written to copies in a temporary folder; the deck is not changed.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_deck.py")


def part_for(deck, slide, kind):
    """Part name of slide n's notes slide or first chart (kind: 'notesSlide' or 'chart')."""
    with zipfile.ZipFile(deck) as z:
        rels = z.read(f"ppt/slides/_rels/slide{slide}.xml.rels").decode("utf-8")
    target = re.search(rf'Target="(?:\.\./|/ppt/){kind}s/({kind}\d+\.xml)"', rels).group(1)  # relative or absolute
    return f"ppt/{kind}s/{target}"


def plant(src, dst, edits):
    """Copy src to dst, replacing bytes in the named parts; every old string must be present."""
    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            data = zi.read(item.filename)
            for old, new in edits.get(item.filename, []):
                if old not in data:
                    raise AssertionError(f"{item.filename}: {old!r} not found, cannot plant the error")
                data = data.replace(old, new, 1)
            zo.writestr(item, data)


def run(deck, *args):
    r = subprocess.run([sys.executable, CHECKER, deck, *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", nargs="?", default=os.path.join(HERE, "..", "1_CycloDrone-M2_Summary.pptx"))
    ap.add_argument("--assets", default=os.environ.get("ASSETS_DIR", os.path.join(HERE, "..", "ppt_assets")))
    args = ap.parse_args()
    deck = os.path.abspath(args.deck)
    chart8 = part_for(deck, 8, "chart")
    notes2 = part_for(deck, 2, "notesSlide")
    swap = "\x00"
    planted = [
        # (name, check expected to FAIL, edits)
        ("number in no source on slide 2 (14.84 -> 14.86)", "numbers",
         {"ppt/slides/slide2.xml": [(b"14.84", b"14.86")]}),
        ("signed number from another slide (+38 % on slide 2)", "numbers",
         {"ppt/slides/slide2.xml": [(b">thrust vectoring, no tilting parts<", b">thrust vectoring, no tilting parts (+38 %)<")]}),
        ("H2 and H4 values swapped in slide 8's chart", "numbers",
         {chart8: [(b"<c:v>-11.1</c:v>", swap.encode()), (b"<c:v>-15.9</c:v>", b"<c:v>-11.1</c:v>"),
                   (swap.encode(), b"<c:v>-15.9</c:v>")]}),
        ("wrong number in slide 2's notes (15.88 -> 15.98)", "numbers",
         {notes2: [(b"15.88", b"15.98")]}),
        ("banned wording on slide 8 (flown)", "wording",
         {"ppt/slides/slide8.xml": [(b"simulated in wind", b"flown through wind")]}),
        ("wrong evidence link on slide 10", "links",
         {"ppt/slides/_rels/slide10.xml.rels": [(b"1rSeaQq3jjndIJVUwM2MWHxC0lXh1xX1F", b"1rSeaQq3jjndIJVUwM2MWHxC0lXh1xX1G")]}),
        ("theme dk1 left at the Office default", "theme",
         {"ppt/theme/theme1.xml": [(b'<a:dk1><a:srgbClr val="E6EDF3"/></a:dk1>', b'<a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1>')]}),
        ("notes text mapped to the light colour (white notes pane)", "theme",
         {"ppt/notesMasters/notesMaster1.xml": [(b'tx1="lt1"', b'tx1="dk1"')]}),
    ]
    results = []
    code, out = run(deck, "--assets", args.assets)
    results.append(("built deck passes every check", code == 0, out.strip()))
    with tempfile.TemporaryDirectory() as tmp:
        for i, (name, check, edits) in enumerate(planted):
            copy = os.path.join(tmp, f"planted{i}.pptx")
            try:
                plant(deck, copy, edits)
            except AssertionError as exc:
                results.append((name, False, str(exc)))
                continue
            code, out = run(copy, "--only", check)
            results.append((f"{name} -> {check} FAILs", code == 1 and f"FAIL {check}" in out, out.strip()))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for name, ok, out in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else "\n    " + out[:400].replace("\n", "\n    ")))
    failed = sum(not ok for _, ok, _ in results)
    print(f"{len(results) - failed}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
