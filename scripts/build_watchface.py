#!/usr/bin/env python3
"""Build a .watchface file by cloning a real exported template.

Reverse-engineered from a Photos face exported from the Watch app
(see docs/WATCHFACE-STRUCTURE.md). A .watchface is a plain ZIP:
face.json + metadata.json + snapshots + Resources/ with four
552x672 HEIC base renders (one per Time Size layout) and subject
masks. This script keeps the template's JSON/plist byte-identical
and swaps in new artwork, rendered at the exact frame sizes.

Usage:
    build_watchface.py <artwork-image> <output.watchface>

Requires pillow-heif on PYTHONPATH for HEIC encoding.
UNVERIFIED: installability of a rebuilt file must be tested on a
real iPhone/Watch before trusting this path.
"""
import sys, os, zipfile, shutil, tempfile
from PIL import Image
from pillow_heif import register_heif_opener
register_heif_opener()

TEMPLATE = os.path.join(os.path.dirname(__file__), "..", "template", "Photos-template.watchface")
FRAME_W, FRAME_H = 552, 672  # rendered base size in the template

def frame_image(im):
    """Center-crop to the 552:672 frame ratio and resize to frame size."""
    im = im.convert("RGB")
    tr = FRAME_W / FRAME_H
    w, h = im.size
    if w / h > tr:
        nw = int(h * tr); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / tr); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
    return im.resize((FRAME_W, FRAME_H), Image.LANCZOS)

def main():
    artwork_path, out_path = sys.argv[1], sys.argv[2]
    art = Image.open(artwork_path)
    base = frame_image(art)

    tmp = tempfile.mkdtemp()
    with zipfile.ZipFile(TEMPLATE) as z:
        names = z.namelist()
        z.extractall(tmp)

    # Replace the four base renders (same filenames, same 552x672 size)
    res = os.path.join(tmp, "Resources")
    for name in os.listdir(res):
        if name.startswith("base_") and name.endswith(".heic"):
            base.save(os.path.join(res, name), format="HEIF", quality=90)
        if name.startswith("mask_"):
            # No foreground subject in generated art: black mask = time stays in front
            old = Image.open(os.path.join(res, name))
            Image.new("L", old.size, 0).save(os.path.join(res, name))

    # Regenerate snapshots from the new base
    nb = base.resize((633, 771), Image.LANCZOS)
    nb.save(os.path.join(tmp, "no_borders_snapshot.png"))
    snap = Image.new("RGBA", (811, 949), (0, 0, 0, 255))
    snap.paste(nb, ((811 - 633) // 2, (949 - 771) // 2))
    snap.save(os.path.join(tmp, "snapshot.png"))

    # Rezip, preserving the template's entry order
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in names:
            p = os.path.join(tmp, name)
            if os.path.isdir(p):
                z.writestr(zipfile.ZipInfo(name if name.endswith("/") else name + "/"), "")
            else:
                z.write(p, name)
    shutil.rmtree(tmp)
    print(f"built {out_path} ({os.path.getsize(out_path)} bytes)")

if __name__ == "__main__":
    main()
