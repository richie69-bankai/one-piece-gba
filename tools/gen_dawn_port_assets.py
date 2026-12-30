#!/usr/bin/env python3
"""Generate GBA 4bpp BMPs for Dawn Island Port, Vessels, Fishing, and TPS Ocean/Sky themes:
  - graphics/vessel_dinghy.bmp   + .json  (64x64, 4 frames, active starter dinghy)
  - graphics/vessel_sailboat.bmp + .json  (64x64, 4 frames, reserved upgrade)
  - graphics/vessel_sailship.bmp + .json  (64x64, 4 frames, reserved upgrade)
  - graphics/fishing_icons.bmp   + .json  (16x16, 8 frames, rod/bait/fish icons)
  - graphics/luffy_rod.bmp       + .json  (32x32, 2 frames, rod + line + bobber overlay)
  - graphics/bg_tps_sky_{day,sunset,night,storm}.bmp + .json (256x256 4bpp regular_bg)
"""
import glob, os, struct
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw_maps", "dawn_island", "port_assets")


def snap15(v):
    v5 = (int(v) * 31 + 127) // 255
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
    print(f"[OK] {bmp_path} ({fw}x{fh*len(frames)}, {len(frames)}f, 4bpp)")


def save_bg_4bpp(im_rgb, name):
    im = im_rgb.resize((256, 256), Image.NEAREST).convert("RGB")
    q = im.convert("P", palette=Image.ADAPTIVE, colors=15, dither=Image.Dither.NONE)
    pal = (q.getpalette() or [])[:45]
    pal += [0] * (45 - len(pal))
    entries = [(255, 0, 255)] + [tuple(snap15(c) for c in pal[i * 3:i * 3 + 3]) for i in range(15)]
    px = [min(int(p) + 1, 15) for p in np.asarray(q).reshape(-1)]
    bmp_path = os.path.join(ROOT, "graphics", f"{name}.bmp")
    write_4bpp_bmp(px, 256, 256, entries, bmp_path)
    with open(os.path.join(ROOT, "graphics", f"{name}.json"), "w") as f:
        f.write('{\n    "type": "regular_bg",\n    "bpp_mode": "bpp_4"\n}\n')
    print(f"[OK] {bmp_path} (256x256 regular_bg, 4bpp)")


def build_vessels():
    # boat.png is a 384x128 4x2 sheet (96x64 cells) containing all 8 directions:
    #   row 0: (0,0)=SW, (0,1)=S(front), (0,2)=SE, (0,3)=E
    #   row 1: (1,0)=NE, (1,1)=N(back),  (1,2)=NW, (1,3)=W
    # Export 5 unique frames for vessel_dinghy so H-flip covers SW/W/NW cleanly with 0 extra VRAM:
    #   frame 0: S/front (bow toward viewer)
    #   frame 1: SE      (H-flip -> SW)
    #   frame 2: E       (H-flip -> W)
    #   frame 3: NE      (H-flip -> NW)
    #   frame 4: N/back  (bow away from viewer, stern toward viewer)
    dinghy_cells = [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1)]
    for src_fn, out_name in [
        ("boat.png", "vessel_dinghy"),
        ("sailboat.png", "vessel_sailboat"),
        ("sailship.png", "vessel_sailship"),
    ]:
        im = Image.open(os.path.join(RAW, src_fn)).convert("RGBA")
        cell_w = im.width / 4.0
        cell_h = im.height / 2.0
        cells = dinghy_cells if out_name == "vessel_dinghy" else [(0, i) for i in range(4)]
        frames = []
        for r, i in cells:
            x0 = int(round(i * cell_w))
            x1 = int(round((i + 1) * cell_w))
            y0 = int(round(r * cell_h))
            y1 = int(round((r + 1) * cell_h))
            cell = im.crop((x0, y0, x1, y1))
            bbox = cell.getbbox()
            if bbox:
                cell = cell.crop(bbox)
            w, h = cell.size
            sc = min(56 / max(1, w), 56 / max(1, h))
            nw, nh = max(8, int(round(w * sc))), max(8, int(round(h * sc)))
            cell = cell.resize((nw, nh), Image.NEAREST)
            c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            c.paste(cell, ((64 - nw) // 2, (64 - nh) // 2), cell)
            frames.append(c)
        save_sprite_4bpp(frames, 64, 64, out_name)


def build_fishing():
    im = Image.open(os.path.join(RAW, "global_free_recoloured.png")).convert("RGBA")
    icons = [im.crop(((i % 4) * 16, (i // 4) * 16, (i % 4 + 1) * 16, (i // 4 + 1) * 16)) for i in range(8)]
    save_sprite_4bpp(icons, 16, 16, "fishing_icons")

    # Compact 32x32 fishing rod + line + bobber overlay (2 frames: calm / bite-bob)
    rod_frames = []
    for bob_y in (26, 29):
        c = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        # Bamboo rod pole extending down-right toward water
        d.line([(4, 6), (22, 14)], fill=(160, 104, 48, 255), width=2)
        d.line([(4, 5), (22, 13)], fill=(216, 160, 88, 255), width=1)
        # Fishing line down into water
        d.line([(22, 14), (24, bob_y)], fill=(232, 240, 248, 255), width=1)
        # Red/white bobber
        d.rectangle([22, bob_y - 2, 26, bob_y + 1], fill=(232, 48, 48, 255))
        d.rectangle([22, bob_y + 1, 26, bob_y + 3], fill=(248, 248, 248, 255))
        rod_frames.append(c)
    save_sprite_4bpp(rod_frames, 32, 32, "luffy_rod")


def build_ocean_skies():
    # Extracted Craftpix packs in raw_maps/dawn_island/port_assets/ocean_packs/:
    # Ocean_1 (bright day), Ocean_2 (warm sunset/dusk), Ocean_3 (morning clouds),
    # Ocean_5 (twilight), Ocean_6 (deep night), Ocean_7 (overcast), Ocean_8 (storm).
    # Keep 4 GBA 4bpp regular_bg themes to stay within GBA VRAM/ROM limits.
    ocean_root = os.path.join(RAW, "ocean_packs")
    themes = [
        ("Ocean_1", "bg_tps_sky_day"),
        ("Ocean_2", "bg_tps_sky_sunset"),
        ("Ocean_6", "bg_tps_sky_night"),
        ("Ocean_8", "bg_tps_sky_storm"),
    ]
    for folder, out_name in themes:
        layers = sorted(glob.glob(os.path.join(ocean_root, folder, "*.png")))
        assert layers, f"Missing Craftpix ocean layers in {os.path.join(ocean_root, folder)}"
        base = Image.new("RGBA", (576, 324), (24, 64, 128, 255))
        for lp in layers:
            ly = Image.open(lp).convert("RGBA")
            if ly.size != (576, 324):
                ly = ly.resize((576, 324), Image.NEAREST)
            base = Image.alpha_composite(base, ly)
        save_bg_4bpp(base.convert("RGB"), out_name)


if __name__ == "__main__":
    build_vessels()
    build_fishing()
    build_ocean_skies()
