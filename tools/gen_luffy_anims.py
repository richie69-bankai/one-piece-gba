#!/usr/bin/env python3
"""Generate shared-palette 4bpp GBA sprites for Luffy:
  - graphics/luffy_idle4.bmp   + .json  (32x32,  4 frames: front/back/left/right)
  - graphics/luffy_pistol.bmp  + .json  (64x64, 12 frames: front/back/left/right x 3)
  - graphics/luffy_gatling.bmp + .json  (64x64, 12 frames: front/back/left/right x 3)
All 3 sheets share a single 16-color BGR555 palette (index 0 = magenta).
"""
import glob, os, struct
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw_maps", "dawn_island")


def snap15(v):
    v5 = (int(v) * 31 + 127) // 255
    return (v5 << 3) | (v5 >> 2)


def fit_nearest(im, tw, th, max_span):
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    sc = min(max_span / max(1, w), max_span / max(1, h))
    nw, nh = max(8, int(round(w * sc))), max(8, int(round(h * sc)))
    im = im.resize((nw, nh), Image.NEAREST)
    c = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    c.paste(im, ((tw - nw) // 2, (th - nh) // 2), im)
    return c


def find_frame(folder, idx):
    for pat in (f"frame {idx}.png", f"frame{idx}.png"):
        p = os.path.join(folder, pat)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Missing frame {idx} in {folder}")


def build_shared_palette(all_frames):
    # Sample opaque pixels across all frames to build one shared 15-color palette
    strip = Image.new("RGB", (64, 64 * len(all_frames)), (0, 0, 0))
    for i, f in enumerate(all_frames):
        fr = f.resize((64, 64), Image.NEAREST) if f.size != (64, 64) else f
        strip.paste(fr.convert("RGB"), (0, i * 64), fr.split()[3])
    q = strip.convert("P", palette=Image.ADAPTIVE, colors=15, dither=Image.Dither.NONE)
    pal = (q.getpalette() or [])[:45]
    pal += [0] * (45 - len(pal))
    entries = [(255, 0, 255)] + [tuple(snap15(c) for c in pal[i * 3:i * 3 + 3]) for i in range(15)]
    return entries


def save_with_palette(frames, fw, fh, entries, name):
    pal_rgb = np.array(entries[1:], dtype=int)  # 15 x 3
    sheet = Image.new("RGBA", (fw, fh * len(frames)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * fh))
    a = np.asarray(sheet)
    alpha = a[..., 3].reshape(-1)
    rgb = a[..., :3].reshape(-1, 3).astype(int)
    # Nearest-color lookup in the 15-color shared palette
    d2 = ((rgb[:, None, :] - pal_rgb[None, :, :]) ** 2).sum(axis=-1)
    idx = np.argmin(d2, axis=-1) + 1
    px = np.where(alpha < 128, 0, idx).tolist()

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
    tiles_per_frame = (fw // 8) * (fh // 8)
    print(f"[OK] {bmp_path} ({w}x{h}, {len(frames)}f, {tiles_per_frame} tiles/f = {tiles_per_frame*32} B active VRAM)")


def main():
    idle_frames = [
        fit_nearest(Image.open(os.path.join(RAW, "luffy_idle", f"{d}.png")).convert("RGBA"), 32, 32, 30)
        for d in ("front", "back", "left", "right")
    ]
    pistol_frames = []
    for d in ("front", "back", "left", "right"):
        for i in (1, 2, 3):
            im = Image.open(find_frame(os.path.join(RAW, "gumgum_pistol", d), i)).convert("RGBA")
            pistol_frames.append(fit_nearest(im, 64, 64, 60 if i == 2 else 36))
    gatling_frames = []
    for d in ("front", "back", "left", "right"):
        for i in (1, 2, 3):
            im = Image.open(find_frame(os.path.join(RAW, "gumgum_gatling", d), i)).convert("RGBA")
            gatling_frames.append(fit_nearest(im, 64, 64, 60 if i == 2 else 40))

    entries = build_shared_palette(idle_frames + pistol_frames + gatling_frames)
    save_with_palette(idle_frames, 32, 32, entries, "luffy_idle4")
    save_with_palette(pistol_frames, 64, 64, entries, "luffy_pistol")
    save_with_palette(gatling_frames, 64, 64, entries, "luffy_gatling")


if __name__ == "__main__":
    main()
