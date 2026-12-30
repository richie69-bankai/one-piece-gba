#!/usr/bin/env python3
"""Extract MedievalTownKit_FREE_v2.0 building animations and generate GBA 4bpp liveliness assets.

Note on attached MedievalTownKit.zip contents:
  Contains tiles/medievaltown_buildings.png (5376x336, 24 tiles of 224x336) and
  tiled/medievaltown_buildings.tsx:
    - tiles 0..5:   bld_goblin_hut2 (static, all 6 frames identical)
    - tiles 6..11:  bld_house2      (2 unique frames: chimney smoke animation)
    - tiles 12..17: bld_house2_flip (2 unique frames: mirrored chimney smoke)
    - tiles 18..23: empty
  (bld_house2_dark/, torch_post/, lamp_post/, tree_oak/, bush/, grass_flowers/, cobble/
   were not present in the attached zip.)

Outputs:
  - graphics/dawn_chimney_smoke.bmp + .json (16x32, 2 frames, 4bpp — active on Dawn Island roofs)
  - graphics/dawn_house_anim.bmp    + .json (64x64, 2 frames, 4bpp — saturation-boosted bld_house2)
  - graphics/dawn_house_dark.bmp    + .json (64x64, 2 frames, 4bpp — night/dark variant of bld_house2)
"""
import io, os, struct, zipfile
import numpy as np
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP_PATH = "/home/antigravity/upload/d54e9c25-6049-4f2a-a7ba-e58fe6e28160/MedievalTownKit.zip"
RAW_OUT = os.path.join(ROOT, "raw_maps", "dawn_island", "medieval_town")


def snap15(v):
    v5 = (max(0, min(255, int(v))) * 31 + 127) // 255
    return (v5 << 3) | (v5 >> 2)


def write_4bpp_bmp(px, w, h, entries, path):
    data = bytearray()
    for y in range(h - 1, -1, -1):
        row = px[y * w:(y + 1) * w]
        for x in range(0, w, 2):
            data.append(((row[x] & 15) << 4) | (row[x + 1] & 15))
    pb = b"".join(struct.pack("<BBBB", b, g, r, 0) for r, g, b in entries)
    off = 14 + 40 + len(pb)
    with open(path, "wb") as f:
        f.write(struct.pack("<2sIHHI", b"BM", off + len(data), 0, 0, off))
        f.write(struct.pack("<IIIHHIIIIII", 40, w, h, 1, 4, 0, len(data), 0, 0, 16, 16))
        f.write(pb + bytes(data))


def boost_saturation(rgba_im, sat=1.28, bright=1.06, contrast=1.08):
    rgb = rgba_im.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(sat)
    rgb = ImageEnhance.Brightness(rgb).enhance(bright)
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    out = rgb.convert("RGBA")
    out.putalpha(rgba_im.split()[3])
    return out


def make_dark_variant(rgba_im):
    arr = np.asarray(rgba_im, dtype=np.float32).copy()
    alpha = arr[:, :, 3] > 128
    # Cool indigo night shift while keeping warm highlights/lantern pixels glowing
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    warm = (r > g + 20) & (r > 130) & alpha
    arr[:, :, 0] *= 0.48
    arr[:, :, 1] *= 0.50
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.68 + 14.0, 0, 255)
    # Warm candlelit amber glow on warm accents
    arr[warm, 0] = np.clip(r[warm] * 1.15 + 24.0, 0, 255)
    arr[warm, 1] = np.clip(g[warm] * 1.05 + 16.0, 0, 255)
    arr[warm, 2] = np.clip(b[warm] * 0.60, 0, 255)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def save_sprite_4bpp(frames, fw, fh, name):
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
    bmp_path = os.path.join(ROOT, "graphics", f"{name}.bmp")
    write_4bpp_bmp(px, fw, fh * len(frames), entries, bmp_path)
    with open(os.path.join(ROOT, "graphics", f"{name}.json"), "w") as f:
        f.write('{\n    "type": "sprite",\n    "height": %d,\n    "bpp_mode": "bpp_4"\n}\n' % fh)
    print(f"[OK] {bmp_path} ({fw}x{fh * len(frames)}, {len(frames)}f, 4bpp)")


def main():
    os.makedirs(RAW_OUT, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH) as z:
        atlas = Image.open(io.BytesIO(z.read("tiles/medievaltown_buildings.png"))).convert("RGBA")

    # Save raw extracted building strips (no zip, no .tsx/docs)
    for b_idx, name in [(0, "bld_goblin_hut2"), (1, "bld_house2"), (2, "bld_house2_flip")]:
        strip = atlas.crop((b_idx * 6 * 224, 0, (b_idx + 1) * 6 * 224, 336))
        strip.save(os.path.join(RAW_OUT, f"{name}_strip.png"))

    f0_full = atlas.crop((6 * 224, 0, 7 * 224, 336))
    f1_full = atlas.crop((7 * 224, 0, 8 * 224, 336))

    # 1. Active Dawn Island chimney smoke sprite (16x32, 2 frames, extracted from bld_house2 smoke plume)
    smoke_frames = []
    for full in (f0_full, f1_full):
        crop = full.crop((146, 166, 174, 206))  # strictly above the solid chimney cap
        arr = np.asarray(crop).copy()
        # Lift cool charcoal smoke into crisp readable 2.5D village hearth smoke (warm white/lavender-blue)
        a = arr[:, :, 3] > 128
        lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])
        arr[a, 0] = np.clip(lum[a] * 1.65 + 108, 0, 248)
        arr[a, 1] = np.clip(lum[a] * 1.62 + 112, 0, 248)
        arr[a, 2] = np.clip(lum[a] * 1.55 + 128, 0, 248)
        smoke = Image.fromarray(arr, "RGBA").resize((16, 26), Image.NEAREST)
        canvas = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
        canvas.paste(smoke, (0, 4), smoke)
        smoke_frames.append(canvas)
    save_sprite_4bpp(smoke_frames, 16, 32, "dawn_chimney_smoke")

    # 2. Saturation-boosted bld_house2 (64x64, 2 unique frames) + night/dark variant
    house_frames = []
    house_dark_frames = []
    for full in (f0_full, f1_full):
        # Use shared bbox across both frames so chimney plume never pops vertically
        c = full.crop((0, 166, 224, 336))
        sc = min(62 / c.width, 62 / c.height)
        nw, nh = max(8, int(round(c.width * sc))), max(8, int(round(c.height * sc)))
        c = c.resize((nw, nh), Image.NEAREST)
        day_c = boost_saturation(c, sat=1.30, bright=1.08, contrast=1.10)
        dark_c = make_dark_variant(day_c)
        for dst, src in ((house_frames, day_c), (house_dark_frames, dark_c)):
            cv = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            cv.paste(src, ((64 - nw) // 2, 64 - nh), src)
            dst.append(cv)
    save_sprite_4bpp(house_frames, 64, 64, "dawn_house_anim")
    save_sprite_4bpp(house_dark_frames, 64, 64, "dawn_house_dark")


def build_water_ripples():
    # Slice 4 frames (cols 0,2,4,6 of row 0) from existing CoastBeachFishing water sheet
    # and keep only bright wave crest highlights so baked Dawn Island water shows cleanly underneath.
    src_path = os.path.join(ROOT, "raw_maps", "dawn_island", "coast_waves", "water_full_tiles_16x16_8f.png")
    sheet = Image.open(src_path).convert("RGBA")
    frames = []
    for c in (0, 2, 4, 6):
        tile = sheet.crop((c * 16, 0, (c + 1) * 16, 16))
        arr = np.asarray(tile).copy()
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        # Base water tile has flat lum ~161 (238/256 px); keep only crest highlights (>180) & subtle troughs (<140)
        crest = (lum > 180.0) & (arr[:, :, 3] > 128)
        trough = (lum < 140.0) & (arr[:, :, 3] > 128)
        out = np.zeros_like(arr)
        # Bright aqua/white sea foam crests matching saturated Foosha bay water
        out[crest, 0] = np.clip(arr[crest, 0].astype(int) + 20, 200, 248)
        out[crest, 1] = np.clip(arr[crest, 1].astype(int) + 20, 228, 248)
        out[crest, 2] = 248
        out[crest, 3] = 255
        # Soft deep-cyan ripple trough shadows for crisp water depth
        out[trough, 0] = 24
        out[trough, 1] = 104
        out[trough, 2] = 168
        out[trough, 3] = 255
        frames.append(Image.fromarray(out, "RGBA"))
    save_sprite_4bpp(frames, 16, 16, "dawn_water_ripple")


if __name__ == "__main__":
    main()
    build_water_ripples()
