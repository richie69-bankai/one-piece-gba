#!/usr/bin/env python3
"""Generate GBA 4bpp combat sprites + starter bandit camp spawns for Dawn Island:
  - graphics/luffy_pistol.bmp + .json  (64x64, 12 frames: front/back/left/right x 3)
  - graphics/dawn_bandit.bmp  + .json  (32x32, 6 frames: idle, walk x2, attack x2, hurt)
  - graphics/dawn_boar.bmp    + .json  (64x64 Giant Anime Boar, 20 frames)
  - src/dawn_bandits.h                 (verified 3x3 walkable starter bandit camp + Higuma)
"""
import os, re, struct
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HDR_REG = os.path.join(ROOT, "src", "world_registry.h")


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


def fit_nearest(im, target_w, target_h, max_span):
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    scale = min(max_span / max(1, w), max_span / max(1, h))
    nw, nh = max(8, int(round(w * scale))), max(8, int(round(h * scale)))
    im = im.resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    canvas.paste(im, ((target_w - nw) // 2, (target_h - nh) // 2), im)
    return canvas


def build_pistol():
    base = os.path.join(ROOT, "raw_maps", "dawn_island", "gumgum_pistol")
    frames = []
    for d in ("front", "back", "left", "right"):
        for i in (1, 2, 3):
            im = Image.open(os.path.join(base, d, f"frame {i}.png")).convert("RGBA")
            # Frame 2 (extended punch) uses full 60px span; frames 1 & 3 (wind-up/retract) use 36px
            span = 60 if i == 2 else 36
            frames.append(fit_nearest(im, 64, 64, span))
    save_4bpp_sheet(frames, 64, 64, "luffy_pistol")


def build_bandit():
    src = os.path.join(ROOT, "raw_maps", "dawn_island", "bandits", "nes_pirate_sheet2.png")
    im = Image.open(src).convert("RGBA")
    # Slice 6 compact 32x32 frames from the pirate sheet body (y=24..88):
    # idle, walk1, walk2, atk1, atk2, hurt (red-tinted)
    boxes = [
        (17, 24, 31, 48),   # 0: idle (col 1, skips 'T' label at x=2..15)
        (34, 24, 46, 48),   # 1: walk 1 (col 2)
        (49, 24, 63, 48),   # 2: walk 2 (col 3)
        (65, 24, 79, 48),   # 3: attack 1 (col 4)
        (128, 24, 144, 48), # 4: attack 2 (col 8)
    ]
    frames = [fit_nearest(im.crop(b), 32, 32, 30) for b in boxes]
    # Hurt frame: bright red-flash tint of idle
    ha = np.asarray(frames[0]).astype(float)
    m = ha[..., 3] > 0
    ha[..., 0] = np.where(m, np.clip(ha[..., 0] * 0.5 + 160, 0, 255), 0)
    ha[..., 1] = np.where(m, ha[..., 1] * 0.4, 0)
    ha[..., 2] = np.where(m, ha[..., 2] * 0.4, 0)
    frames.append(Image.fromarray(ha.astype(np.uint8), "RGBA"))
    save_4bpp_sheet(frames, 32, 32, "dawn_bandit")


def build_giant_boar():
    raw = os.path.join(ROOT, "raw_maps", "dawn_island", "wildlife", "Boar")
    def sl(fn, cnt):
        im = Image.open(os.path.join(raw, fn)).convert("RGBA")
        cols = im.width // 32
        idxs = [int(round(i * (cols - 1) / max(1, cnt - 1))) for i in range(cnt)] if cnt < cols else list(range(cnt))
        return [im.crop((c * 32, 3 * 32, (c + 1) * 32, 4 * 32)).resize((64, 64), Image.NEAREST) for c in idxs]
    frames = (
        sl("Boar_Idle.png", 2) + sl("Boar_Walk.png", 4) + sl("Boar_Run.png", 4) +
        sl("Boar_Attack.png", 4) + sl("Boar_Hurt.png", 2) + sl("Boar_Death.png", 4)
    )
    save_4bpp_sheet(frames, 64, 64, "dawn_boar")


def build_bandit_spawns():
    s = open(HDR_REG).read()
    t = s[s.index("COLL_DAWN_192x192[192][6]"):]
    t = t[:t.index("\n};")]
    W = [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]{8})u", t)]
    walk = np.zeros((192, 192), dtype=bool)
    for y in range(192):
        for x in range(192):
            walk[y, x] = (((W[y * 6 + (x >> 5)] >> (x & 31)) & 1) == 0)

    # Starter Bandit Camp in Foosha outskirts/pier approach (z7_9, z7_10, z7_8, z8_8) + Higuma mini-boss
    targets = [
        (7, 9,  0), # Starter bandit near Foosha south/pier approach
        (7, 10, 0), # Starter bandit in Foosha east outskirts
        (7, 10, 0), # Starter bandit 2 in Foosha east outskirts
        (7, 8,  0), # Starter bandit in Foosha west outskirts
        (6, 9,  1), # Higuma mini-boss (story_stage 3 / dawn_quest_step >= 3)
    ]
    used = []
    spawns = []
    for zr, zc, is_boss in targets:
        cands = []
        for ty in range(zr * 16 + 2, (zr + 1) * 16 - 2):
            for tx in range(zc * 16 + 2, (zc + 1) * 16 - 2):
                if not walk[ty - 1:ty + 2, tx - 1:tx + 2].all():
                    continue
                if abs(tx - 156) < 4 and abs(ty - 120) < 4:
                    continue
                if any(abs(tx - ux) < 4 and abs(ty - uy) < 4 for ux, uy in used):
                    continue
                dist = abs(tx - (zc * 16 + 8)) + abs(ty - (zr * 16 + 8))
                cands.append((dist, tx, ty))
        if cands:
            cands.sort()
            _, tx, ty = cands[0]
            used.append((tx, ty))
            spawns.append((tx * 16 + 8, ty * 16 + 8, is_boss))

    lines = [
        "// Generated by tools/gen_dawn_combat_sprites.py.",
        "// Verified 3x3 walkable starter bandit camp + Higuma mini-boss spawns.",
        "#ifndef DAWN_BANDITS_H",
        "#define DAWN_BANDITS_H",
        "",
        "struct DawnBanditSpawn {",
        "    short gx;           // global px X",
        "    short gy;           // global px Y",
        "    unsigned char boss; // 0=Starter Bandit, 1=Higuma (story_stage 3 mini-boss)",
        "};",
        "",
        f"constexpr int DAWN_BANDIT_COUNT = {len(spawns)};",
        f"constexpr DawnBanditSpawn DAWN_BANDIT_SPAWNS[{max(1, len(spawns))}] = {{",
    ]
    for gx, gy, b in spawns:
        lines.append(f"    {{{gx}, {gy}, {b}}},")
    lines += ["};", "", "#endif", ""]
    out_h = os.path.join(ROOT, "src", "dawn_bandits.h")
    open(out_h, "w").write("\n".join(lines))
    print(f"[OK] {out_h} ({len(spawns)} spawns)")


if __name__ == "__main__":
    build_pistol()
    build_bandit()
    build_giant_boar()
    build_bandit_spawns()
