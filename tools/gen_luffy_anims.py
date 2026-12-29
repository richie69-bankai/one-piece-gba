#!/usr/bin/env python3
"""Generate shared-palette, foot-baseline-anchored 4bpp GBA sprites for Luffy:
  - graphics/luffy_idle4.bmp   + .json  (32x32,  4 frames: front/back/left/right)
  - graphics/luffy_pistol.bmp  + .json  (64x64, 12 frames: front/back/left/right x 3)
  - graphics/luffy_gatling.bmp + .json  (64x64, 12 frames: front/back/left/right x 3)
  - graphics/luffy_bazooka.bmp + .json  (64x64, 12 frames: front/back/left/right x 3)
All 4 sheets share a single 16-color BGR555 palette (index 0 = magenta),
locked to a consistent ground/foot baseline (32x32: y=30; 64x64: y=46) so
Luffy's body/head never pops up or shrinks mid-punch. Stray 1px speckles are stripped.
"""
import os, struct
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw_maps", "dawn_island")


def snap15(v):
    v5 = (int(v) * 31 + 127) // 255
    return (v5 << 3) | (v5 >> 2)


def fit_foot_anchored(im, tw, th, target_h, foot_y, max_w):
    """Scale NEAREST by target_h (clamped to max_w) and anchor bottom to foot_y."""
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    sc = min(target_h / max(1, h), max_w / max(1, w))
    nw, nh = max(8, int(round(w * sc))), max(8, int(round(h * sc)))
    im = im.resize((nw, nh), Image.NEAREST)
    c = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    px = (tw - nw) // 2
    py = max(0, min(th - nh, foot_y - nh))
    c.paste(im, (px, py), im)
    return c


def find_frame(folder, idx):
    for pat in (f"frame {idx}.png", f"frame{idx}.png"):
        p = os.path.join(folder, pat)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Missing frame {idx} in {folder}")


def build_shared_palette(all_frames):
    chunks = []
    for f in all_frames:
        a = np.asarray(f)
        op = a[..., :3][a[..., 3] >= 128]
        if len(op):
            chunks.append(op)
    all_op = np.concatenate(chunks, axis=0)
    sample = Image.fromarray(all_op.reshape(1, -1, 3).astype(np.uint8), "RGB")
    q = sample.quantize(colors=15, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)
    pal = (q.getpalette() or [])[:45]
    pal += [0] * (45 - len(pal))
    return [(255, 0, 255)] + [tuple(snap15(c) for c in pal[i * 3:i * 3 + 3]) for i in range(15)]


def strip_speckles(arr, fh):
    removed = 0
    for f in range(arr.shape[0] // fh):
        fr = arr[f * fh:(f + 1) * fh]
        m = fr > 0
        n = np.zeros_like(m, dtype=np.uint8)
        n[1:, :] += m[:-1, :]
        n[:-1, :] += m[1:, :]
        n[:, 1:] += m[:, :-1]
        n[:, :-1] += m[:, 1:]
        sp = m & (n == 0)
        removed += int(sp.sum())
        fr[sp] = 0
    return removed


def save_with_palette(frames, fw, fh, entries, name):
    pal_rgb = np.array(entries[1:], dtype=int)
    sheet = Image.new("RGBA", (fw, fh * len(frames)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * fh))
    a = np.asarray(sheet)
    alpha = a[..., 3].reshape(-1)
    rgb = a[..., :3].reshape(-1, 3).astype(int)
    d2 = ((rgb[:, None, :] - pal_rgb[None, :, :]) ** 2).sum(axis=-1)
    idx = np.argmin(d2, axis=-1) + 1
    arr = np.where(alpha < 128, 0, idx).astype(np.uint8).reshape(fh * len(frames), fw)
    sp = strip_speckles(arr, fh)

    h, w = arr.shape
    data = bytearray()
    for y in range(h - 1, -1, -1):
        row = arr[y]
        for x in range(0, w, 2):
            data.append(((int(row[x]) & 15) << 4) | (int(row[x + 1]) & 15))
    pb = b"".join(struct.pack("<BBBB", b, g, r, 0) for r, g, b in entries)
    off = 14 + 40 + len(pb)
    bmp_path = os.path.join(ROOT, "graphics", f"{name}.bmp")
    with open(bmp_path, "wb") as f:
        f.write(struct.pack("<2sIHHI", b"BM", off + len(data), 0, 0, off))
        f.write(struct.pack("<IIIHHIIIIII", 40, w, h, 1, 4, 0, len(data), 0, 0, 16, 16))
        f.write(pb + bytes(data))
    with open(os.path.join(ROOT, "graphics", f"{name}.json"), "w") as f:
        f.write('{\n    "type": "sprite",\n    "height": %d,\n    "bpp_mode": "bpp_4"\n}\n' % fh)
    # Report foot-baseline consistency across frames
    ys = [int(np.where(arr[f * fh:(f + 1) * fh] > 0)[0].max()) for f in range(len(frames))]
    print(f"[OK] {name:14s} ({w}x{h}, {len(frames):2d}f, speckles_stripped={sp}, foot_y={min(ys)}..{max(ys)})")


def load_move(subdir):
    frames = []
    for d in ("front", "back", "left", "right"):
        for i in (1, 2, 3):
            im = Image.open(find_frame(os.path.join(RAW, subdir, d), i)).convert("RGBA")
            # Keep body height consistent (30px on side, up to 44px on vertical reach)
            # with foot baseline anchored at y=46 (same screen offset as 32x32 y=30!)
            if d in ("left", "right"):
                frames.append(fit_foot_anchored(im, 64, 64, 30, 46, 62))
            else:
                th = 44 if i == 2 else 32
                foot = 56 if (d == "front" and i == 2) else 46
                frames.append(fit_foot_anchored(im, 64, 64, th, foot, 56))
    return frames


def main():
    idle_frames = [
        fit_foot_anchored(Image.open(os.path.join(RAW, "luffy_idle", f"{d}.png")).convert("RGBA"), 32, 32, 28, 30, 30)
        for d in ("front", "back", "left", "right")
    ]
    pistol_frames = load_move("gumgum_pistol")
    gatling_frames = load_move("gumgum_gatling")
    bazooka_frames = load_move("gumgum_bazooka")

    entries = build_shared_palette(idle_frames + pistol_frames + gatling_frames + bazooka_frames)
    save_with_palette(idle_frames, 32, 32, entries, "luffy_idle4")
    save_with_palette(pistol_frames, 64, 64, entries, "luffy_pistol")
    save_with_palette(gatling_frames, 64, 64, entries, "luffy_gatling")
    save_with_palette(bazooka_frames, 64, 64, entries, "luffy_bazooka")


if __name__ == "__main__":
    main()
