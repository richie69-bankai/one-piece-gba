#!/usr/bin/env python3
"""Slice Pixel UI pack 3 (01.png, 02.png; ignoring All.png) into GBA 4bpp START menu assets:
  - graphics/bg_start_panel.bmp  + .json  (256x256 regular_bg, visible UI in centered 240x160)
  - graphics/ui_menu_widgets.bmp + .json  (32x320 sprite, 10 frames of 32x32:
      0: Skill Locked, 1: Skill Unlocked, 2: Skill Selected,
      3: Branch H, 4: Branch V,
      5: Bag Slot Normal, 6: Bag Slot Selected,
      7: Quest Row Active, 8: Quest Row Done, 9: Quest Row Selected)
Both use 15 visible BGR555-snapped colors + transparent index 0 magenta (255,0,255).
"""
import os, struct
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "raw_maps", "ui_pack3")


def snap15(v):
    v5 = (int(v) * 31 + 127) // 255
    return (v5 << 3) | (v5 >> 2)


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


def quantize_opaque_15(im_rgba):
    a = np.asarray(im_rgba)
    alpha = a[..., 3].reshape(-1)
    rgb = a[..., :3].reshape(-1, 3)
    op = rgb[alpha >= 128]
    sample = Image.fromarray(op.reshape(1, -1, 3).astype(np.uint8), "RGB")
    q = sample.quantize(colors=15, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)
    pal = (q.getpalette() or [])[:45]
    pal += [0] * (45 - len(pal))
    entries = [(255, 0, 255)] + [tuple(snap15(c) for c in pal[i * 3:i * 3 + 3]) for i in range(15)]
    pal_arr = np.array(entries[1:], dtype=int)
    d2 = ((rgb.astype(int)[:, None, :] - pal_arr[None, :, :]) ** 2).sum(axis=-1)
    idx = np.argmin(d2, axis=-1) + 1
    arr = np.where(alpha < 128, 0, idx).astype(np.uint8).reshape(im_rgba.height, im_rgba.width)
    return arr, entries


def tint_rgba(im, rgb_target):
    a = np.asarray(im).astype(float)
    m = a[..., 3] > 0
    if m.any():
        lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255.0
        lum = np.clip(0.45 + lum * 0.9, 0.0, 1.35)
        for ch in range(3):
            a[..., ch] = np.where(m, np.clip(rgb_target[ch] * lum, 0, 255), 0)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def build_panel_bg():
    # 256x256 regular_bg with visible 240x160 UI centered at x=8..248, y=48..208
    canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    # Main window frame inside 240x160 (margin 4px: x=12..244, y=52..204)
    d.rectangle([12, 52, 243, 203], fill=(18, 24, 44, 255), outline=(10, 14, 26, 255), width=2)
    d.rectangle([14, 54, 241, 201], outline=(216, 176, 88, 255), width=1)
    # Top tab bar divider (y=72)
    d.rectangle([15, 55, 240, 71], fill=(28, 38, 68, 255))
    d.line([(15, 72), (240, 72)], fill=(216, 176, 88, 255))
    # Bottom info/control bar divider (y=174)
    d.rectangle([15, 175, 240, 200], fill=(24, 32, 58, 255))
    d.line([(15, 174), (240, 174)], fill=(120, 144, 184, 255))

    arr, entries = quantize_opaque_15(canvas)
    tiles = len({arr[ty*8:(ty+1)*8, tx*8:(tx+1)*8].tobytes() for ty in range(32) for tx in range(32)})
    bmp_path = os.path.join(ROOT, "graphics", "bg_start_panel.bmp")
    write_4bpp_bmp(arr, entries, bmp_path)
    with open(os.path.join(ROOT, "graphics", "bg_start_panel.json"), "w") as f:
        f.write('{\n    "type": "regular_bg",\n    "bpp_mode": "bpp_4"\n}\n')
    print(f"[OK] {bmp_path} (256x256 regular_bg, 4bpp, unique_tiles={tiles})")


def build_widgets():
    ui02 = Image.open(os.path.join(SRC, "02.png")).convert("RGBA")
    slot_24 = ui02.crop((4, 20, 28, 44))

    def make_box(tint, border_col=None):
        c = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        im = tint_rgba(slot_24, tint)
        c.paste(im, (4, 4), im)
        if border_col:
            d = ImageDraw.Draw(c)
            d.rectangle([3, 3, 28, 28], outline=border_col, width=2)
        return c

    # 0..2: Skill Nodes (Locked, Unlocked, Selected)
    f0 = make_box((72, 80, 96))
    f1 = make_box((56, 168, 128), (120, 232, 168, 255))
    f2 = make_box((224, 152, 48), (255, 232, 88, 255))

    # 3: Horizontal branch connector, 4: Vertical branch connector
    f3 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(f3)
    d3.rectangle([0, 14, 31, 17], fill=(160, 184, 216, 255))
    d3.line([(0, 15), (31, 15)], fill=(232, 240, 255, 255))

    f4 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d4 = ImageDraw.Draw(f4)
    d4.rectangle([14, 0, 17, 31], fill=(160, 184, 216, 255))
    d4.line([(15, 0), (15, 31)], fill=(232, 240, 255, 255))

    # 5..6: Bag Slot (Normal, Selected)
    f5 = make_box((64, 96, 136))
    f6 = make_box((96, 152, 208), (255, 224, 64, 255))

    # 7..9: Quest Row Banner (Active, Completed, Selected)
    def make_banner(fill_c, rim_c):
        c = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rectangle([1, 7, 30, 24], fill=fill_c, outline=rim_c, width=1)
        return c

    f7 = make_banner((36, 48, 80, 255), (120, 144, 184, 255))
    f8 = make_banner((32, 88, 64, 255), (120, 232, 168, 255))
    f9 = make_banner((64, 80, 124, 255), (255, 224, 64, 255))

    frames = [f0, f1, f2, f3, f4, f5, f6, f7, f8, f9]
    sheet = Image.new("RGBA", (32, 32 * len(frames)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * 32))
    arr, entries = quantize_opaque_15(sheet)
    bmp_path = os.path.join(ROOT, "graphics", "ui_menu_widgets.bmp")
    write_4bpp_bmp(arr, entries, bmp_path)
    with open(os.path.join(ROOT, "graphics", "ui_menu_widgets.json"), "w") as f:
        f.write('{\n    "type": "sprite",\n    "height": 32,\n    "bpp_mode": "bpp_4"\n}\n')
    print(f"[OK] {bmp_path} (32x{32*len(frames)} sprite, {len(frames)}f, 4bpp)")


if __name__ == "__main__":
    build_panel_bg()
    build_widgets()
