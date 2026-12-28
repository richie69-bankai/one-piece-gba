#!/usr/bin/env python3
"""Generate GBA 4bpp wildlife sprite sheets + verified walkable spawn table for Dawn Island.

Outputs:
  - graphics/dawn_boar.bmp  + .json  (32x32, 20 frames: Idle/Walk/Run/Attack/Hurt/Death)
  - graphics/dawn_fauna.bmp + .json  (32x32, 24 frames: Deer/Fox/Hare/Black_grouse Idle+Walk)
  - src/dawn_wildlife.h              (verified walkable spawn points from COLL_DAWN_192x192)

Reads COLL_DAWN_192x192 from src/world_registry.h (read-only) and dawn_island_192x192.csv (read-only).
Does NOT modify COLL_DAWN_192x192, dawn_world_walkable, or any map chunk BMPs.
"""
import csv, os, re, struct
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw_maps", "dawn_island", "wildlife")
CSV_PATH = os.path.join(ROOT, "raw_maps", "dawn_island", "dawn_island_192x192.csv")
HDR_REG = os.path.join(ROOT, "src", "world_registry.h")
FW, FH = 32, 32
SIDE_ROW = 3  # Row 3 = side-view facing right (flip horizontally for left)


def snap15(v):
    v5 = (v * 31 + 127) // 255
    return (v5 << 3) | (v5 >> 2)


def slice_row(rel_path, count, row=SIDE_ROW):
    im = Image.open(os.path.join(RAW, rel_path)).convert("RGBA")
    cols = im.width // FW
    idxs = [int(round(i * (cols - 1) / max(1, count - 1))) for i in range(count)] if count < cols else list(range(count))
    return [im.crop((c * FW, row * FH, (c + 1) * FW, (row + 1) * FH)) for c in idxs]


def save_sprite_4bpp(frames, name):
    sheet = Image.new("RGBA", (FW, FH * len(frames)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * FH))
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
        f.write('{\n    "type": "sprite",\n    "height": %d,\n    "bpp_mode": "bpp_4"\n}\n' % FH)
    print(f"[OK] {bmp_path} ({w}x{h}, {len(frames)} frames, 4bpp)")


def load_walkable_mask():
    s = open(HDR_REG).read()
    t = s[s.index("COLL_DAWN_192x192[192][6]"):]
    t = t[:t.index("\n};")]
    W = [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]{8})u", t)]
    assert len(W) == 1152
    walk = np.zeros((192, 192), dtype=bool)
    for y in range(192):
        for x in range(192):
            walk[y, x] = (((W[y * 6 + (x >> 5)] >> (x & 31)) & 1) == 0)
    return walk


def pick_spawns():
    walk = load_walkable_mask()
    R = np.array([[int(v) for v in r] for r in csv.reader(open(CSV_PATH))])

    # Kind: 0=Boar (huntable), 1=Deer, 2=Fox, 3=Hare, 4=Black_grouse
    # Target chunks: (zr, zc, kind, preferred_csv_ids)
    plan = [
        # Huntable Boars in eastern / Mt. Corvo forest & highland zones
        (5, 9,  0, {6, 5, 4}),
        (5, 9,  0, {6, 5, 4}),
        (5, 10, 0, {4, 5, 6}),
        (5, 10, 0, {4, 5, 6}),
        (6, 8,  0, {6, 5, 4}),
        (6, 9,  0, {6, 5, 4}),
        (6, 10, 0, {4, 5, 6}),
        (5, 8,  0, {6, 5, 4}),
        # Ambient wildlife in meadows & woods around Foosha and Mt. Corvo
        (7, 10, 3, {4, 5}),      # Hare near Foosha east meadow
        (7, 10, 4, {4, 5}),      # Black grouse near Foosha east meadow
        (7, 8,  1, {4, 5, 6}),   # Deer west of Foosha
        (7, 8,  3, {4, 5, 6}),   # Hare west of Foosha
        (6, 9,  1, {4, 5, 6}),   # Deer north of Foosha
        (6, 9,  2, {6, 5, 4}),   # Fox north of Foosha
        (6, 10, 1, {4, 5}),      # Deer NE meadow
        (6, 10, 3, {4, 5}),      # Hare NE meadow
        (6, 8,  2, {6, 5, 4}),   # Fox NW woods
        (6, 8,  4, {6, 5, 4}),   # Black grouse NW woods
        (6, 7,  2, {6, 5, 4}),   # Fox west woods
        (7, 7,  4, {6, 5, 4}),   # Black grouse SW woods
        (8, 8,  3, {4, 5}),      # Hare south meadow
        (8, 7,  1, {5, 6, 4}),   # Deer SW meadow
        (4, 9,  1, {4, 5}),      # Deer northern highlands
        (4, 9,  4, {4, 5}),      # Black grouse northern highlands
    ]

    used = []
    spawns = []
    for zr, zc, kind, pref in plan:
        cands = []
        for ty in range(zr * 16 + 2, (zr + 1) * 16 - 2):
            for tx in range(zc * 16 + 2, (zc + 1) * 16 - 2):
                # Require 3x3 walkable neighborhood in COLL_DAWN_192x192
                if not walk[ty - 1:ty + 2, tx - 1:tx + 2].all():
                    continue
                # Keep away from Luffy's Foosha spawn (156, 120)
                if abs(tx - 156) < 4 and abs(ty - 120) < 4:
                    continue
                if any(abs(tx - ux) < 4 and abs(ty - uy) < 4 for ux, uy in used):
                    continue
                score = 0 if int(R[ty, tx]) in pref else 1
                # Prefer closer to chunk center for clean roaming
                dist = abs(tx - (zc * 16 + 8)) + abs(ty - (zr * 16 + 8))
                cands.append((score, dist, tx, ty))
        if not cands:
            continue
        cands.sort()
        _, _, tx, ty = cands[0]
        used.append((tx, ty))
        spawns.append((tx * 16 + 8, ty * 16 + 8, kind))

    lines = [
        "// Generated by tools/gen_dawn_wildlife.py.",
        "// Verified walkable Dawn Island wildlife spawns (3x3 walkable in COLL_DAWN_192x192).",
        "#ifndef DAWN_WILDLIFE_H",
        "#define DAWN_WILDLIFE_H",
        "",
        "// Boar sheet (graphics/dawn_boar.bmp): 20 frames (32x32)",
        "constexpr int BOAR_IDLE_BASE   = 0;   // 2f",
        "constexpr int BOAR_WALK_BASE   = 2;   // 4f",
        "constexpr int BOAR_RUN_BASE    = 6;   // 4f",
        "constexpr int BOAR_ATTACK_BASE = 10;  // 4f",
        "constexpr int BOAR_HURT_BASE   = 14;  // 2f",
        "constexpr int BOAR_DEATH_BASE  = 16;  // 4f",
        "",
        "// Fauna sheet (graphics/dawn_fauna.bmp): 24 frames (32x32, 6f each: 2f Idle + 4f Walk)",
        "constexpr int FAUNA_DEER_BASE   = 0;",
        "constexpr int FAUNA_FOX_BASE    = 6;",
        "constexpr int FAUNA_HARE_BASE   = 12;",
        "constexpr int FAUNA_GROUSE_BASE = 18;",
        "",
        "struct DawnWildlifeSpawn {",
        "    short gx;           // global px X (0..3071)",
        "    short gy;           // global px Y (0..3071)",
        "    unsigned char kind; // 0=Boar(huntable), 1=Deer, 2=Fox, 3=Hare, 4=Black_grouse",
        "};",
        "",
        f"constexpr int DAWN_WILDLIFE_COUNT = {len(spawns)};",
        f"constexpr DawnWildlifeSpawn DAWN_WILDLIFE_SPAWNS[{max(1, len(spawns))}] = {{",
    ]
    for gx, gy, kind in spawns:
        lines.append(f"    {{{gx}, {gy}, {kind}}},")
    lines += ["};", "", "#endif", ""]
    out_h = os.path.join(ROOT, "src", "dawn_wildlife.h")
    open(out_h, "w").write("\n".join(lines))
    boars = sum(1 for _, _, k in spawns if k == 0)
    print(f"[OK] {out_h} ({len(spawns)} spawns: {boars} boars, {len(spawns) - boars} ambient)")


def main():
    boar_frames = (
        slice_row("Boar/Boar_Idle.png", 2) +
        slice_row("Boar/Boar_Walk.png", 4) +
        slice_row("Boar/Boar_Run.png", 4) +
        slice_row("Boar/Boar_Attack.png", 4) +
        slice_row("Boar/Boar_Hurt.png", 2) +
        slice_row("Boar/Boar_Death.png", 4)
    )
    save_sprite_4bpp(boar_frames, "dawn_boar")

    fauna_frames = (
        slice_row("Deer/Deer_Idle.png", 2) + slice_row("Deer/Deer_Walk.png", 4) +
        slice_row("Fox/Fox_Idle.png", 2) + slice_row("Fox/Fox_walk.png", 4) +
        slice_row("Hare/Hare_Idle.png", 2) + slice_row("Hare/Hare_Walk.png", 4) +
        slice_row("Black_grouse/Black_grouse_Idle.png", 2) + slice_row("Black_grouse/Black_grouse_Walk.png", 4)
    )
    save_sprite_4bpp(fauna_frames, "dawn_fauna")
    pick_spawns()


if __name__ == "__main__":
    main()
