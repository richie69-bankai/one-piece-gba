#!/usr/bin/env python3
"""Generate GBA 4bpp NPC sprites, portraits, dialogue textbox, and verified NPC positions.

Outputs:
  - graphics/dawn_npcs.bmp      + .json  (32x32, 12 frames: Makino 0..3, Mayor 4..7, Dadan 8..11)
  - graphics/dawn_portraits.bmp + .json  (32x32, 4 frames: Luffy 0, Makino 1, Mayor 2, Dadan 3)
  - graphics/dawn_textbox.bmp   + .json  (64x32, 3 frames: left/mid/right panel from UI Pack 3 01.png)
  - src/dawn_npcs.h                      (3 verified walkable outdoor NPC spawns)
"""
import os, re, struct
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HDR_REG = os.path.join(ROOT, "src", "world_registry.h")
NPC_SRC = os.path.join(ROOT, "raw_maps", "dawn_island", "npcs", "foosha_npcs.png")
UI01_SRC = os.path.join(ROOT, "raw_maps", "ui_pack3", "01.png")


def snap15(v):
    v5 = (int(v) * 31 + 127) // 255
    return (v5 << 3) | (v5 >> 2)


def save_4bpp_sheet(frames, fw, fh, name):
    sheet = Image.new("RGBA", (fw, fh * len(frames)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * fh))
    a = np.asarray(sheet)
    alpha = a[..., 3].reshape(-1)
    rgb_all = a[..., :3].reshape(-1, 3)
    opaque_rgb = rgb_all[alpha >= 128]
    # Build palette strictly from opaque character pixels (no black bg dilution)
    sample = Image.fromarray(opaque_rgb.reshape(1, -1, 3).astype(np.uint8), "RGB")
    q = sample.quantize(colors=15, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)
    pal = (q.getpalette() or [])[:45]
    pal += [0] * (45 - len(pal))
    entries = [(255, 0, 255)] + [tuple(snap15(c) for c in pal[i * 3:i * 3 + 3]) for i in range(15)]
    pal_arr = np.array(entries[1:], dtype=int)
    d2 = ((rgb_all.astype(int)[:, None, :] - pal_arr[None, :, :]) ** 2).sum(axis=-1)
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
    print(f"[OK] {bmp_path} ({w}x{h}, {len(frames)} frames, 4bpp)")


def key_blue(im):
    a = np.asarray(im.convert("RGBA")).copy()
    bg = np.array([24, 45, 136], dtype=int)
    diff = np.abs(a[..., :3].astype(int) - bg).sum(axis=-1)
    # Key out solid royal-blue background (and slightly darker/lighter blue edge)
    is_bg = (diff < 85) | ((a[..., 2].astype(int) > 90) & (a[..., 2].astype(int) > a[..., 0].astype(int) + 30) & (a[..., 2].astype(int) > a[..., 1].astype(int) + 20))
    m = ~is_bg
    # 3px alpha erosion on 500x500 cell removes anti-aliased blue fringe before 32x32 downscale
    for _ in range(3):
        er = m.copy()
        er[1:, :] &= m[:-1, :]; er[:-1, :] &= m[1:, :]
        er[:, 1:] &= m[:, :-1]; er[:, :-1] &= m[:, 1:]
        m = er
    a[~m, 3] = 0
    return Image.fromarray(a, "RGBA")


def fit_nearest(im, tw, th, pad=2):
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    scale = min((tw - pad * 2) / max(1, w), (th - pad * 2) / max(1, h))
    nw, nh = max(8, int(round(w * scale))), max(8, int(round(h * scale)))
    im = im.resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    canvas.paste(im, ((tw - nw) // 2, th - nh - pad), im)
    return canvas


def build_npcs_and_portraits():
    sheet = Image.open(NPC_SRC).convert("RGBA")
    cw, ch = sheet.width // 4, sheet.height // 4
    npc_frames = []
    for r in range(3):  # Row 0=Makino, Row 1=Mayor Woop Slap, Row 2=Curly Dadan
        for c in range(4):
            cell = key_blue(sheet.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)))
            npc_frames.append(fit_nearest(cell, 32, 32, pad=1))
    save_4bpp_sheet(npc_frames, 32, 32, "dawn_npcs")

    portraits = []
    for c in range(4):  # Row 3: Luffy, Makino, Mayor, Dadan
        cell = key_blue(sheet.crop((c * cw, 3 * ch, (c + 1) * cw, 4 * ch)))
        portraits.append(fit_nearest(cell, 32, 32, pad=1))
    save_4bpp_sheet(portraits, 32, 32, "dawn_portraits")


def build_textbox():
    ui01 = Image.open(UI01_SRC).convert("RGBA")
    # Dark opaque navy interior (18,24,44) framed by crisp Pixel UI Pack 3 border so white text pops cleanly
    panel = ui01.crop((0, 100, 160, 140)).resize((192, 32), Image.NEAREST)
    a = np.asarray(panel).copy()
    # Fill interior (y=3..29, x=3..189) with solid dark navy so there is zero cutout washout
    a[3:29, 3:189] = [18, 24, 44, 255]
    # Crisp 2px outer border + 1px warm gold inner trim
    a[0:2, :] = [12, 16, 28, 255]; a[30:32, :] = [12, 16, 28, 255]
    a[:, 0:2] = [12, 16, 28, 255]; a[:, 190:192] = [12, 16, 28, 255]
    a[2:3, 2:190] = [216, 176, 88, 255]; a[29:30, 2:190] = [216, 176, 88, 255]
    a[2:30, 2:3] = [216, 176, 88, 255]; a[2:30, 189:190] = [216, 176, 88, 255]
    panel = Image.fromarray(a, "RGBA")
    frames = [panel.crop((i * 64, 0, (i + 1) * 64, 32)) for i in range(3)]
    # Frame 3: borderless solid dark navy (18,24,44) for clean non-striped START menu backing
    solid = Image.new("RGBA", (64, 32), (18, 24, 44, 255))
    frames.append(solid)
    save_4bpp_sheet(frames, 64, 32, "dawn_textbox")


def build_npc_spawns():
    s = open(HDR_REG).read()
    t = s[s.index("COLL_DAWN_192x192[192][6]"):]
    t = t[:t.index("\n};")]
    W = [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]{8})u", t)]
    walk = np.zeros((192, 192), dtype=bool)
    for y in range(192):
        for x in range(192):
            walk[y, x] = (((W[y * 6 + (x >> 5)] >> (x & 31)) & 1) == 0)

    def find_near(zr, zc, pref_tx, pref_ty, avoid):
        cands = []
        for ty in range(zr * 16 + 1, (zr + 1) * 16 - 1):
            for tx in range(zc * 16 + 1, (zc + 1) * 16 - 1):
                if not walk[ty - 1:ty + 2, tx - 1:tx + 2].all():
                    continue
                if any(abs(tx - ax) < 3 and abs(ty - ay) < 3 for ax, ay in avoid):
                    continue
                cands.append((abs(tx - pref_tx) + abs(ty - pref_ty), tx, ty))
        cands.sort()
        return cands[0][1], cands[0][2]

    # Spawn is (156, 120) in z(7,9)
    avoid = [(156, 120)]
    # 0: Makino outside Partys Bar in Foosha Village (just north-west of spawn)
    mx, my = find_near(7, 9, 152, 118, avoid); avoid.append((mx, my))
    # 1: Mayor Woop Slap near village square / dock path (south of spawn toward pier)
    wx, wy = find_near(7, 9, 156, 125, avoid); avoid.append((wx, wy))
    # 2: Curly Dadan on Mt. Corvo in front of mountain hideout (z5_9)
    dx, dy = find_near(5, 9, 152, 88, avoid); avoid.append((dx, dy))

    lines = [
        "// Generated by tools/gen_dawn_npcs.py.",
        "// Verified walkable outdoor NPC positions on Dawn Island.",
        "#ifndef DAWN_NPCS_H",
        "#define DAWN_NPCS_H",
        "",
        "struct DawnNpcDef {",
        "    short gx;           // global px X",
        "    short gy;           // global px Y",
        "    unsigned char id;   // 0=Makino, 1=Mayor Woop Slap, 2=Curly Dadan",
        "};",
        "",
        "constexpr int DAWN_NPC_COUNT = 3;",
        "constexpr DawnNpcDef DAWN_NPCS[DAWN_NPC_COUNT] = {",
        f"    {{{mx * 16 + 8}, {my * 16 + 8}, 0}}, // Makino (Foosha Partys Bar)",
        f"    {{{wx * 16 + 8}, {wy * 16 + 8}, 1}}, // Mayor Woop Slap (Village Square / Dock Path)",
        f"    {{{dx * 16 + 8}, {dy * 16 + 8}, 2}}, // Curly Dadan (Mt. Corvo Hideout)",
        "};",
        "",
        "#endif",
        "",
    ]
    out_h = os.path.join(ROOT, "src", "dawn_npcs.h")
    open(out_h, "w").write("\n".join(lines))
    print(f"[OK] {out_h} (Makino=({mx},{my}), Mayor=({wx},{wy}), Dadan=({dx},{dy}))")


if __name__ == "__main__":
    build_npcs_and_portraits()
    build_textbox()
    build_npc_spawns()
