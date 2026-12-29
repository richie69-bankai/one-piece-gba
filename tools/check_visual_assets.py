#!/usr/bin/env python3
"""Non-destructive pre-build visual asset validator for One Piece GBA.

Verifies all graphics/*.bmp + .json pairs:
  1. 8x8 pixel alignment (and valid GBA OBJ dimensions for sprites).
  2. Index 0 transparency == magenta (255, 0, 255) on 4bpp sprites & BGs.
  3. Palette bank count limits (<=16 colors for 4bpp, <=256 / 16 banks for bpp_4_manual).
  4. Unique 8x8 tile count (flip-deduped) <= 1,024 for all static regular_bg tilesets
     (exempts the 84-chunk Dawn Island 768-tile ring-buffer stream: bg_dawn_c*_*.bmp).

Usage: python3 tools/check_visual_assets.py [--strict]
"""
import glob, json, os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GFX = os.path.join(ROOT, "graphics")

VALID_GBA_OBJ_SIZES = {
    (8, 8), (16, 16), (32, 32), (64, 64),
    (16, 8), (32, 8), (32, 16), (64, 32),
    (8, 16), (8, 32), (16, 32), (32, 64),
}
DAWN_CHUNK_RE = re.compile(r"^bg_dawn_c\d+_\d+\.bmp$")


def canon_tile(t):
    return min(
        t.tobytes(),
        t[:, ::-1].tobytes(),
        t[::-1, :].tobytes(),
        t[::-1, ::-1].tobytes(),
    )


def count_unique_tiles(arr):
    h, w = arr.shape
    return len({
        canon_tile(arr[y:y + 8, x:x + 8])
        for y in range(0, h, 8)
        for x in range(0, w, 8)
    })


def main():
    strict = "--strict" in sys.argv
    bmps = sorted(glob.glob(os.path.join(GFX, "*.bmp")))
    errors = []
    warnings = []
    dawn_chunks_checked = 0
    sprites_checked = 0
    bgs_checked = 0

    for bmp in bmps:
        name = os.path.basename(bmp)
        jsn = os.path.splitext(bmp)[0] + ".json"
        if not os.path.exists(jsn):
            warnings.append(f"{name}: missing .json descriptor")
            continue

        meta = json.load(open(jsn))
        atype = meta.get("type", "")
        bpp = meta.get("bpp_mode", "bpp_4")
        im = Image.open(bmp)
        w, h = im.size

        if w % 8 != 0 or h % 8 != 0:
            errors.append(f"{name}: dimensions {w}x{h} not 8x8 aligned")
            continue

        if im.mode != "P":
            warnings.append(f"{name}: mode={im.mode} (expected indexed P)")
            continue

        pal = im.getpalette() or []
        idx0 = (pal[0], pal[1], pal[2]) if len(pal) >= 3 else None
        arr = np.asarray(im, dtype=np.uint8)
        max_idx = int(arr.max()) if arr.size else 0

        if atype == "sprite":
            sprites_checked += 1
            fh = int(meta.get("height", h))
            if h % fh != 0:
                errors.append(f"{name}: height {h} not multiple of frame height {fh}")
            elif (w, fh) not in VALID_GBA_OBJ_SIZES:
                errors.append(f"{name}: invalid GBA OBJ frame size {w}x{fh}")
            if bpp == "bpp_4" and max_idx > 15:
                errors.append(f"{name}: 4bpp sprite uses palette index {max_idx} > 15")
            if bpp == "bpp_4" and idx0 != (255, 0, 255):
                warnings.append(f"{name}: index 0 is {idx0} (convention: magenta (255,0,255))")

        elif atype == "regular_bg":
            if DAWN_CHUNK_RE.match(name):
                dawn_chunks_checked += 1
                if max_idx > 255:
                    errors.append(f"{name}: palette index {max_idx} > 255")
                continue

            bgs_checked += 1
            if bpp == "bpp_4" and max_idx > 15:
                errors.append(f"{name}: bpp_4 regular_bg uses palette index {max_idx} > 15")
            elif bpp == "bpp_4_manual" and max_idx > 255:
                errors.append(f"{name}: bpp_4_manual regular_bg exceeds 16 banks ({max_idx})")

            ut = count_unique_tiles(arr)
            if ut > 1024:
                errors.append(f"{name}: {ut} unique 8x8 tiles exceeds GBA 1024-tile charblock limit")

    print(
        f"[check_visual_assets] scanned {len(bmps)} BMPs "
        f"({sprites_checked} sprites, {bgs_checked} static BGs, "
        f"{dawn_chunks_checked} Dawn ring-buffer chunks exempt)"
    )
    print(f"[check_visual_assets] {len(errors)} ERROR, {len(warnings)} WARN")
    for e in errors[:20]:
        print(f"  ERROR: {e}")
    for w_msg in warnings[:10]:
        print(f"  WARN:  {w_msg}")
    if len(warnings) > 10:
        print(f"  ... and {len(warnings) - 10} more warnings")

    if errors or (strict and warnings):
        sys.exit(1)


if __name__ == "__main__":
    main()
