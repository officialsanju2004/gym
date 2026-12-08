#!/usr/bin/env python3
"""
Add product photos to the website in one step.

1. Put raw photos in  client/photos-to-add/
   Name each file with the product's slug from scripts/product-photo-checklist.csv,
   e.g.  c4.jpg   gat-nitraflex.png   avvatar-5kg-bucket.jpeg
   For a 2nd/3rd photo of the same product add -2, -3:  c4-2.jpg
2. Run (from the client folder):   python scripts/add_product_photos.py
   (needs Pillow once:  pip install pillow)

Each photo is trimmed, centred and saved as an 800x600 JPEG on the same light-grey
(#F7F7F7) background as the existing product photos, into public/images/products/.
Then src/data/productImages.json is rebuilt, so the site shows the photo automatically.
Photos already on a plain white/light background look best (same as the current ones).
"""
import csv
import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageOps
except ImportError:
    sys.exit("Pillow is missing. Run:  pip install pillow")

ROOT = Path(__file__).resolve().parent.parent          # client/
INBOX = ROOT / "photos-to-add"
OUT = ROOT / "public" / "images" / "products"
MANIFEST = ROOT / "src" / "data" / "productImages.json"
CHECKLIST = ROOT / "scripts" / "product-photo-checklist.csv"

W, H = 800, 600
BG = (247, 247, 247)
MAX_W, MAX_H = 560, 520        # product fits inside this box, like the existing photos
EXTS = {".jpg", ".jpeg", ".png", ".webp"}

slugs = {row["slug"] for row in csv.DictReader(CHECKLIST.open(encoding="utf-8"))}


def slug_of(stem):
    """'c4-2' -> 'c4' if 'c4' is a product slug; otherwise the stem itself."""
    if stem in slugs:
        return stem
    m = re.match(r"^(.*)-(\d+)$", stem)
    return m.group(1) if m and m.group(1) in slugs else None


def normalise(src, dest):
    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        flat = Image.new("RGB", im.size, BG)
        flat.paste(im, mask=im.split()[-1])
        im = flat
    else:
        im = im.convert("RGB")
    # trim plain border around the product
    diff = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((0, 0))))
    box = ImageChops.add(diff, diff, 2.0, -20).getbbox()
    if box:
        im = im.crop(box)
    im.thumbnail((MAX_W, MAX_H), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), BG)
    canvas.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    canvas.save(dest, "JPEG", quality=85, optimize=True, progressive=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    added, skipped = [], []
    for f in sorted(INBOX.iterdir()) if INBOX.exists() else []:
        if f.suffix.lower() not in EXTS:
            continue
        stem = f.stem.lower().strip()
        if not slug_of(stem):
            skipped.append(f.name)
            continue
        normalise(f, OUT / f"{stem}.jpg")
        added.append(f"{stem}.jpg")

    # rebuild the manifest from every photo in public/images/products
    manifest = {}
    for f in sorted(OUT.glob("*.jpg")):
        s = slug_of(f.stem)
        if s:
            manifest.setdefault(s, []).append(f.name)
    for s, files in manifest.items():   # main photo first, then -2, -3 ...
        files.sort(key=lambda n: (n != f"{s}.jpg", n))
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"Added/updated: {len(added)}  {', '.join(added)}")
    if skipped:
        print(f"SKIPPED (name doesn't match a product slug in the checklist): {', '.join(skipped)}")
    print(f"Products with a photo: {len(manifest)} of {len(slugs)}")
    if added:
        print("You can now delete the originals from photos-to-add/.")


if __name__ == "__main__":
    main()
