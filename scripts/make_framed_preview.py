#!/usr/bin/env python3
"""Composite artwork into the real Ultra frame for gallery previews.

Usage: make_framed_preview.py <artwork> <output.jpg> [size] [bg R,G,B]

The frame (assets/frame-ultra-starlight.png) is a real Apple Watch
Ultra mockup (CityPNG) whose fake checkerboard transparency was
keyed out (neutral near-white -> alpha 0). The screen opening is
found by flood-filling the exterior; the enclosed transparent
region is the screen. Artwork is masked into the screen, the frame
is composited over it, and the result is centered on the given
background color.
"""
import sys
from collections import deque

import numpy as np
from PIL import Image

ROOT = __file__.rsplit("/scripts/", 1)[0]
FRAME_PATH = ROOT + "/assets/frame-ultra-starlight.png"


def screen_hole(frame):
    al = np.array(frame)[:, :, 3]
    transparent = al < 10
    h, w = transparent.shape
    ext = np.zeros_like(transparent)
    dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if transparent[y, x] and not ext[y, x]:
                ext[y, x] = True
                dq.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if transparent[y, x] and not ext[y, x]:
                ext[y, x] = True
                dq.append((x, y))
    while dq:
        x, y = dq.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and transparent[ny, nx] and not ext[ny, nx]:
                ext[ny, nx] = True
                dq.append((nx, ny))
    hole = transparent & ~ext
    ys, xs = np.where(hole)
    return hole, (xs.min(), ys.min(), xs.max(), ys.max())


def framed(art_path, out_path, size=640, bg=(12, 22, 38)):
    frame = Image.open(FRAME_PATH).convert("RGBA")
    w, h = frame.size
    hole, (hx0, hy0, hx1, hy1) = screen_hole(frame)
    hw, hh = hx1 - hx0 + 1, hy1 - hy0 + 1
    art = Image.open(art_path).convert("RGB")
    tr = hw / hh
    aw, ah = art.size
    if aw / ah > tr:
        nw = int(ah * tr)
        x = (aw - nw) // 2
        art = art.crop((x, 0, x + nw, ah))
    else:
        nh = int(aw / tr)
        y = (ah - nh) // 2
        art = art.crop((0, y, aw, y + nh))
    art = art.resize((hw, hh), Image.LANCZOS)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(art, (hx0, hy0))
    mask = Image.fromarray((hole * 255).astype("uint8"))
    canvas.paste(layer, (0, 0), mask)
    canvas.alpha_composite(frame)
    watch = canvas.crop(canvas.getbbox())
    out = Image.new("RGB", (size, size), bg)
    sc = (size * 0.96) / max(watch.size)
    nw, nh = int(watch.size[0] * sc), int(watch.size[1] * sc)
    wr = watch.resize((nw, nh), Image.LANCZOS)
    out.paste(wr, ((size - nw) // 2, (size - nh) // 2), wr)
    out.save(out_path, quality=90)
    return out_path


if __name__ == "__main__":
    art, out = sys.argv[1], sys.argv[2]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 640
    bg = tuple(int(v) for v in sys.argv[4].split(",")) if len(sys.argv) > 4 else (12, 22, 38)
    print("wrote", framed(art, out, size, bg))
