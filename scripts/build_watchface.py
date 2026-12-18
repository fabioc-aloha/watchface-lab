#!/usr/bin/env python3
"""Build a .watchface file by cloning a real exported template.

SOLVED AND INSTALL-VERIFIED 2026-12-18 on an Apple Watch Ultra 4
(test series A-F, see docs/WATCHFACE-STRUCTURE.md). The recipe:

1. Start from a genuine Photos face exported via Watch app >
   Share > Mail (the template, kept local, not in git).
2. Replace the four base_*.heic renders with new artwork at
   exactly 552x672, HEVC Main Still Picture, quality 90.
3. Replace the masks with artwork-derived masks: luminance of the
   new art, Gaussian-blurred, saved with the ORIGINAL mask's ICC
   profile and EXIF. A flat/black mask is REJECTED by iOS
   ("not available with your current version of watchOS").
4. Regenerate both snapshots from the new art.
5. Give the face a fresh identity: a new UUID replacing the
   template's in every resource filename and in the plist's
   localIdentifier. Keeping the template's ID makes the Watch app
   gallery preview show the template's original photo (it resolves
   the ID against the Photos library); a fresh ID previews right.
6. Rezip mimicking the template's per-entry zip metadata
   (compress type, create_system, external_attr, extra, dates).

Usage:
    build_watchface.py <artwork-image> <output.watchface>

Requires pillow-heif on PYTHONPATH for HEIC encoding.
"""
import sys, os, io, zipfile, uuid, plistlib
from PIL import Image, ImageFilter
from pillow_heif import register_heif_opener
register_heif_opener()

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "template", "Photos-template.watchface")
FRAME_W, FRAME_H = 552, 672

def frame_image(im):
    im = im.convert("RGB")
    tr = FRAME_W / FRAME_H
    w, h = im.size
    if w / h > tr:
        nw = int(h * tr); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / tr); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
    return im.resize((FRAME_W, FRAME_H), Image.LANCZOS)

def find_old_id(names):
    for n in names:
        if "base_ll_" in n:
            return n.split("base_ll_")[1].replace(".heic", "")
    raise SystemExit("template has no base_ll file; unexpected layout")

def walk_replace(o, old, new):
    if isinstance(o, str): return o.replace(old, new)
    if isinstance(o, dict): return {k: walk_replace(v, old, new) for k, v in o.items()}
    if isinstance(o, list): return [walk_replace(v, old, new) for v in o]
    return o

def main():
    artwork_path, out_path = sys.argv[1], sys.argv[2]
    base = frame_image(Image.open(artwork_path))

    bio = io.BytesIO(); base.save(bio, format="HEIF", quality=90)
    base_bytes = bio.getvalue()

    zin = zipfile.ZipFile(TEMPLATE)
    infos = zin.infolist()
    old_id = find_old_id([i.filename for i in infos])
    new_id = str(uuid.uuid4()).upper()

    orig_mask = Image.open(io.BytesIO(zin.read(f"Resources/mask_st_{old_id}.png")))
    icc, exif = orig_mask.info.get("icc_profile"), orig_mask.info.get("exif")
    mask_full = Image.open(io.BytesIO(base_bytes)).convert("L").filter(ImageFilter.GaussianBlur(6))
    def mask_bytes(w, h):
        b = io.BytesIO()
        mask_full.resize((w, h), Image.LANCZOS).save(b, format="PNG", icc_profile=icc, exif=exif)
        return b.getvalue()
    masks = {"xst": mask_bytes(551, 672), "st": mask_bytes(551, 672), "ll": mask_bytes(552, 672)}

    nb = base.resize((633, 771), Image.LANCZOS)
    nbio = io.BytesIO(); nb.save(nbio, format="PNG"); nob_bytes = nbio.getvalue()
    snap = Image.new("RGBA", (811, 949), (0, 0, 0, 255))
    snap.paste(nb, ((811 - 633) // 2, (949 - 771) // 2))
    sbio = io.BytesIO(); snap.save(sbio, format="PNG"); snap_bytes = sbio.getvalue()

    pl = walk_replace(plistlib.loads(zin.read("Resources/Images.plist")), old_id, new_id)
    if len(sys.argv) > 3:
        pl["imageList"][0]["preferredTimeLayout"]["scale"] = int(sys.argv[3])
    plist_bytes = plistlib.dumps(pl, fmt=plistlib.FMT_BINARY)

    # Optional 4th argument "comp": bake in Calendar (top) + Battery
    # (bottom) complications, transplanted from a genuine editor
    # export (verified live in Test J, 2026-12-18).
    face_bytes = meta_bytes = None
    if "red" in sys.argv[4:]:
        import json as _json
        fj = _json.loads(zin.read("face.json"))
        fj["customization"]["color"]["slots"]["time-color"] = "standard.red"
        face_bytes = _json.dumps(fj, separators=(",", ":")).encode()
    if len(sys.argv) > 4 and sys.argv[4] == "comp":
        import json as _json, time as _time
        fj = _json.loads(face_bytes) if face_bytes is not None else _json.loads(zin.read("face.json"))
        fj["complications"] = {
            "top": {"app": "com.apple.DateComplicationsHost",
                    "descriptor": {"containerBundleIdentifier": "com.apple.DateComplicationsHost",
                                   "kind": "com.apple.CalendarWidget.CalendarDateComplication",
                                   "extensionBundleIdentifier": "com.apple.DateComplicationsHost.DateComplications"},
                    "type": 56,
                    "extension": "com.apple.DateComplicationsHost"},
            "bottom": {"app": "battery"}}
        face_bytes = _json.dumps(fj, separators=(",", ":")).encode()
        md = _json.loads(zin.read("metadata.json"))
        md["complications_bundle_ids"] = {"bottom": "com.apple.nanotimekit.battery",
                                          "top": "com.apple.DateComplicationsHost"}
        md["complications_names"] = {"top": "Calendar", "bottom": "Battery"}
        md["complication_sample_templates"] = {"bottom": {
            "metadata": {}, "creationDate": _time.time(),
            "textProvider": {"class": "CLKSimpleTextProvider", "text": "100%"},
            "class": "CLKComplicationTemplateUtilitarianSmallFlat",
            "sdkVersion": 0, "version": 30000}}
        meta_bytes = _json.dumps(md, separators=(",", ":")).encode()

    with zipfile.ZipFile(out_path, "w") as zout:
        for i in infos:
            data = zin.read(i.filename)
            name = i.filename.replace(old_id, new_id)
            if i.filename.startswith("Resources/base_"): data = base_bytes
            elif i.filename == "snapshot.png": data = snap_bytes
            elif i.filename == "no_borders_snapshot.png": data = nob_bytes
            elif i.filename == "Resources/Images.plist": data = plist_bytes
            elif i.filename == "face.json" and face_bytes is not None: data = face_bytes
            elif i.filename == "metadata.json" and meta_bytes is not None: data = meta_bytes
            elif "/mask_" in i.filename:
                data = masks[i.filename.split("mask_")[1].split("_")[0]]
            ni = zipfile.ZipInfo(name, date_time=i.date_time)
            ni.compress_type = i.compress_type; ni.create_system = i.create_system
            ni.external_attr = i.external_attr; ni.extra = i.extra
            ni.internal_attr = i.internal_attr; ni.create_version = i.create_version
            ni.extract_version = i.extract_version
            zout.writestr(ni, data)
    print(f"built {out_path} ({os.path.getsize(out_path)} bytes), identity {new_id}")

if __name__ == "__main__":
    main()
