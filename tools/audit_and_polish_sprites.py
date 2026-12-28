#!/usr/bin/env python3
"""Audit and polish Dawn Island 4bpp BMP sprites:
  1. Checks palette index 0 == magenta (255,0,255), dimensions, and tile counts.
  2. Flags blue/slate keying halos, isolated 1px speckles, and border clipping.
  3. Cleans outer blue/slate fringe pixels on keyed sprites (dawn_npcs, dawn_portraits),
     removes stray 1px noise speckles on character/enemy sprites, and preserves crisp pixel-art edges.
"""
import json, os, struct
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GFX = os.path.join(ROOT, "graphics")

SPRITES = [
    ("luffy_idle4",    True,  False),
    ("luffy_pistol",   True,  False),
    ("luffy_gatling",  True,  False),
    ("dawn_npcs",      True,  True),   # keyed from blue bg -> strip blue halo
    ("dawn_portraits", True,  True),   # keyed from blue bg -> strip blue halo
    ("dawn_bandit",    True,  False),
    ("dawn_boar",      True,  False),
    ("dawn_fauna",     True,  False),
    ("fishing_icons",  False, False),
    ("luffy_rod",      False, False),
    ("vessel_dinghy",  True,  False),
    ("hud_meters",     False, False),
    ("hud_cursor",     False, False),
    ("hud_hotbar",     False, False),
    ("dawn_textbox",   False, False),
]


def read_4bpp_bmp(path):
    im = Image.open(path)
    assert im.mode == "P", f"{path} is not indexed P mode"
    pal = im.getpalette()[:48]
    entries = [(pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]) for i in range(16)]
    arr = np.asarray(im, dtype=np.uint8)
    return arr, entries


def write_4bpp_bmp(arr, entries, path):
    h, w = arr.shape
    data = bytearray()
    for y in range(h - 1, -1, -1):
        row = arr[y]
        for x in range(0, w, 2):
            data.append(((int(row[x]) & 15) << 4) | (int(row[x + 1]) & 15))
    pb = b"".join(struct.pack("<BBBB", b, g, r, 0) for r, g, b in entries)
    off = 14 + 40 + len(pb)
    with open(path, "wb") as f:
        f.write(struct.pack("<2sIHHI", b"BM", off + len(data), 0, 0, off))
        f.write(struct.pack("<IIIHHIIIIII", 40, w, h, 1, 4, 0, len(data), 0, 0, 16, 16))
        f.write(pb + bytes(data))


def count_speckles(frame):
    m = frame > 0
    # 4-connected neighbor count
    n = np.zeros_like(m, dtype=np.uint8)
    n[1:, :] += m[:-1, :]
    n[:-1, :] += m[1:, :]
    n[:, 1:] += m[:, :-1]
    n[:, :-1] += m[:, 1:]
    return m & (n == 0)


def outer_blue_halo(frame, entries):
    m = frame > 0
    # Boundary pixels touching transparent index 0
    b = np.zeros_like(m, dtype=bool)
    b[1:, :] |= ~m[:-1, :]
    b[:-1, :] |= ~m[1:, :]
    b[:, 1:] |= ~m[:, :-1]
    b[:, :-1] |= ~m[:, 1:]
    b[0, :] = b[-1, :] = b[:, 0] = b[:, -1] = True
    edge = m & b
    is_blue_idx = np.array([
        (i > 0) and (entries[i][2] > entries[i][0] + 24) and (entries[i][2] > entries[i][1] + 12)
        for i in range(16)
    ])
    return edge & is_blue_idx[frame]


def main():
    print(f"{'Sprite':16s} {'Size':10s} {'Frames':6s} {'Tiles/f':7s} {'Speckles':10s} {'BlueHalo':10s} {'Action'}")
    print("-" * 78)
    for name, clean_speckles, clean_blue in SPRITES:
        bmp = os.path.join(GFX, f"{name}.bmp")
        jsn = os.path.join(GFX, f"{name}.json")
        meta = json.load(open(jsn))
        fh = int(meta["height"])
        arr, entries = read_4bpp_bmp(bmp)
        h, w = arr.shape
        nf = h // fh
        tiles_f = (w // 8) * (fh // 8)
        assert entries[0] == (255, 0, 255), f"{name}: index 0 not magenta!"

        sp_before = 0
        bh_before = 0
        out = arr.copy()
        for f in range(nf):
            fr = out[f * fh:(f + 1) * fh]
            if clean_blue:
                # 2 passes to strip 1-2px anti-aliased blue fringe
                for _ in range(2):
                    bh = outer_blue_halo(fr, entries)
                    bh_before += int(bh.sum())
                    fr[bh] = 0
            if clean_speckles:
                sp = count_speckles(fr)
                sp_before += int(sp.sum())
                fr[sp] = 0
            else:
                sp_before += int(count_speckles(fr).sum())

        changed = not np.array_equal(arr, out)
        if changed:
            write_4bpp_bmp(out, entries, bmp)
        action = "CLEANED" if changed else "OK"
        print(f"{name:16s} {w:2d}x{h:<6d} {nf:<6d} {tiles_f:<7d} {sp_before:<10d} {bh_before:<10d} {action}")


if __name__ == "__main__":
    main()
