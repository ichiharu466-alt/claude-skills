#!/usr/bin/env python3
"""Render ONLY the given slides into ONE contact-sheet PNG (cheap to look at once).

usage: render.py DECK.pptx 26,27,30-34,aspire-why -o sheet.png [--width 1800] [--cols 3]
(numbers are FINAL numbers in DECK; new-slide ids are resolved via DECK.map.json)
Builds a temporary deck containing just those slides, so conversion is fast,
then tiles them with their slide numbers. Look at the sheet once per round.
"""
import sys, os, argparse, subprocess, tempfile, glob
from pptx import Presentation
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("deck"); ap.add_argument("slides"); ap.add_argument("-o", "--out", required=True)
ap.add_argument("--width", type=int, default=1800); ap.add_argument("--cols", type=int, default=3)
a = ap.parse_args()

want = []
mp = os.path.splitext(a.deck)[0] + ".map.json"
idmap = __import__("json").load(open(mp)) if os.path.exists(mp) else {}
for part in a.slides.split(","):
    if part in idmap:
        want.append(idmap[part]); continue
    if "-" in part and part.replace("-", "").isdigit():
        lo, hi = map(int, part.split("-")); want += range(lo, hi + 1)
    else:
        want.append(int(part))

want = list(dict.fromkeys(want))
prs = Presentation(a.deck)
lst = prs.slides._sldIdLst
ids = list(lst)
for i, el in enumerate(ids, 1):
    if i not in want:
        lst.remove(el)
tmp = tempfile.mkdtemp()
sub = os.path.join(tmp, "sub.pptx"); prs.save(sub)
subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/lo", "--headless", "--convert-to", "pdf",
                "--outdir", tmp, sub], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
cols = min(a.cols, len(want)); tw = a.width // cols
dpi = max(30, int(tw / 13.333))
subprocess.run(["pdftoppm", "-r", str(dpi), "-png", os.path.join(tmp, "sub.pdf"), os.path.join(tmp, "p")], check=True)
pages = sorted(glob.glob(os.path.join(tmp, "p-*.png")))
ims = [Image.open(p) for p in pages]
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (w * cols, (h + 4) * rows), "white")
d = ImageDraw.Draw(sheet)
for k, (im, no) in enumerate(zip(ims, sorted(want))):  # pages come out in deck order
    x, y = (k % cols) * w, (k // cols) * (h + 4)
    sheet.paste(im, (x, y)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=(180, 180, 180))
    d.rectangle([x + w - 46, y + h - 22, x + w - 1, y + h - 1], fill=(255, 255, 0))
    d.text((x + w - 42, y + h - 20), f"#{no}", fill=(0, 0, 0))
sheet.save(a.out)
print(a.out, sheet.size)
