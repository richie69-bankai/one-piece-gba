#!/usr/bin/env python3
"""Slice Pixel UI pack 3 (04.png, 07.png) into GBA 4bpp HUD sprites.

Outputs:
  - graphics/hud_meters.bmp + .json  (64x16, 18 frames, 4bpp, index 0 = magenta)
      0: HP empty, 1: HP low-flash border, 2..6: HP 20..100% (red)
      7..11: Powerup/Gear 0..100% (gold), 12: Powerup 100% pulse
      13..17: Stamina/Guard 0..100% (green/cyan)
  - graphics/hud_cursor.bmp + .json  (16x16, 2 frames, 4bpp, index 0 = magenta)
"""
import os, struct
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "raw_maps", "ui_pack3")


def snap15(v):
    v5 = (int(v) * 31 + 127) // 255
    return (v5 << 3) | (v5 >> 2)


def save_4bpp_sheet(frames, fw, fh, name):
    sheet = Image.new("RGBA", (fw, fh * len(frames)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * fh))
    rgb = Image.new("RGB", sheet.size, (0, 0, 0))
    rgb.paste(sheet.convert("RGB"), mask=sheet.split()[3])
    q = rgb.convert("P", palette=Image.ADAPTIVE, colors=15, dither=Image.Dither.NONE)
    pal = (q.getpalette() or [])[:45]
    pal += [0] * (45 - len(pal))
    entries = [(255, 0, 255)] + [tuple(snap15(c) for c in pal[i * 3:i * 3 + 3]) for i in range(15)]
    alpha = np.asarray(sheet.split()[3]).reshape(-1)
    qpx = np.asarray(q).reshape(-1)
    px = [0 if a < 128 else min(int(p) + 1, 15) for p, a in zip(qpx, alpha)]
    w, h = sheet.size
    data = bytearray()
    for y in range(h - 1, -1, -1):
        row = px[y * w:(y + 1) * w]
        for x in range(0, w, 2):
            data.append(((row[x] & 15) << 4) | (row[x + 1] & 15))
    pb = b"".join(struct.pack("<BBBB", b, g, r, 0) for r, g, b in entries)
    off = 14 + 40 + len(pb)
    bmp_path = os.path.join(ROOT, "graphics", f"{name}.bmp")
    with open(bmp_path, "wb") as f:
        f.write(struct.pack("<2sIHHI", b"BM", off + len(data), 0, 0, off))
        f.write(struct.pack("<IIIHHIIIIII", 40, w, h, 1, 4, 0, len(data), 0, 0, 16, 16))
        f.write(pb + bytes(data))
    with open(os.path.join(ROOT, "graphics", f"{name}.json"), "w") as f:
        f.write('{\n    "type": "sprite",\n    "height": %d,\n    "bpp_mode": "bpp_4"\n}\n' % fh)
    print(f"[OK] {bmp_path} ({w}x{h}, {len(frames)} frames, 4bpp)")


def tint_rgba(im, rgb_target):
    a = np.asarray(im).astype(float)
    m = a[..., 3] > 0
    if m.any():
        lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255.0
        lum = np.clip(0.45 + lum * 0.9, 0.0, 1.35)
        for ch in range(3):
            a[..., ch] = np.where(m, np.clip(rgb_target[ch] * lum, 0, 255), 0)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def make_bar(frame_48, fill_48, frac, color_rgb, border_tint=None):
    canvas = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    fr = tint_rgba(frame_48, border_tint) if border_tint else frame_48
    canvas.paste(fr, (8, 8), fr)
    if frac > 0:
        fl = tint_rgba(fill_48, color_rgb)
        crop_w = max(4, int(round(42 * frac)))
        sub = fl.crop((3, 0, 3 + crop_w, 16))
        canvas.paste(sub, (11, 8), sub)
    return canvas


def main():
    ui04 = Image.open(os.path.join(SRC, "04.png")).convert("RGBA")
    frame_48 = ui04.crop((0, 0, 48, 16))
    fill_48 = ui04.crop((48, 0, 96, 16))

    meters = [
        make_bar(frame_48, fill_48, 0.0, (220, 40, 48)),                      # 0: HP empty
        make_bar(frame_48, fill_48, 0.2, (255, 64, 64), (255, 96, 96)),       # 1: HP <25% flash
    ]
    for f in (0.2, 0.4, 0.6, 0.8, 1.0):                                       # 2..6: HP
        meters.append(make_bar(frame_48, fill_48, f, (224, 44, 52)))
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):                                     # 7..11: Powerup/Gear
        meters.append(make_bar(frame_48, fill_48, f, (248, 184, 32)))
    meters.append(make_bar(frame_48, fill_48, 1.0, (255, 240, 128), (255, 224, 96)))  # 12: Powerup pulse
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):                                     # 13..17: Stamina/Guard
        meters.append(make_bar(frame_48, fill_48, f, (48, 208, 144)))
    save_4bpp_sheet(meters, 64, 32, "hud_meters")

    ui07 = Image.open(os.path.join(SRC, "07.png")).convert("RGBA")
    cur0 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    cur0.paste(ui07.crop((0, 32, 16, 48)), (0, 0))
    cur1 = tint_rgba(cur0, (255, 224, 80))
    save_4bpp_sheet([cur0, cur1], 16, 16, "hud_cursor")
    ui02 = Image.open(os.path.join(SRC, "02.png")).convert("RGBA")
    slot_24 = ui02.crop((4, 20, 28, 44))
    def make_slot(tint_rgb=None, hi=False):
        c = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        im = tint_rgba(slot_24, tint_rgb) if tint_rgb else slot_24
        c.paste(im, (4, 4), im)
        if hi:
            a = np.asarray(c).copy()
            # Crisp 2px gold selection border around the 24x24 slot
            a[3:5, 3:29] = [255, 224, 64, 255]
            a[27:29, 3:29] = [255, 224, 64, 255]
            a[3:29, 3:5] = [255, 224, 64, 255]
            a[3:29, 27:29] = [255, 224, 64, 255]
            c = Image.fromarray(a, "RGBA")
        return c
    hotbar = [
        make_slot((168, 72, 64), False),   # 0: Combat slot
        make_slot((224, 96, 80), True),    # 1: Combat selected
        make_slot((72, 136, 176), False),  # 2: Adventure slot
        make_slot((96, 176, 224), True),   # 3: Adventure selected
    ]
    save_4bpp_sheet(hotbar, 32, 32, "hud_hotbar")



if __name__ == "__main__":
    main()
