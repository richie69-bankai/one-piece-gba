import json
import os
import struct

os.makedirs("graphics", exist_ok=True)


def save_bmp_4bpp(path, width, height, pixels, palette):
    pal = list(palette[:16])
    while len(pal) < 16:
        pal.append((0, 0, 0))

    row_bytes = (width + 1) // 2
    pad = (4 - (row_bytes % 4)) % 4
    img_data = bytearray()

    for y in range(height - 1, -1, -1):
        row = pixels[y]
        for x in range(0, width, 2):
            p0 = row[x] & 0x0F
            p1 = (row[x + 1] & 0x0F) if (x + 1 < width) else 0
            img_data.append((p0 << 4) | p1)
        img_data.extend(b"\x00" * pad)

    pal_data = bytearray()
    for r, g, b in pal:
        pal_data.extend(struct.pack("<BBBB", b, g, r, 0))

    pixel_offset = 14 + 40 + len(pal_data)
    file_size = pixel_offset + len(img_data)

    bmp_header = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, pixel_offset)
    dib_header = struct.pack(
        "<IIIHHIIIIII",
        40,
        width,
        height,
        1,
        4,
        0,
        len(img_data),
        2835,
        2835,
        16,
        16,
    )

    with open(path, "wb") as f:
        f.write(bmp_header)
        f.write(dib_header)
        f.write(pal_data)
        f.write(img_data)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def make_canvas(w, h, fill=0):
    return [[fill] * w for _ in range(h)]


def rect(img, x, y, w, h, c):
    ih = len(img)
    iw = len(img[0])
    for yy in range(max(0, y), min(ih, y + h)):
        row = img[yy]
        for xx in range(max(0, x), min(iw, x + w)):
            row[xx] = c


def circle(img, cx, cy, r, c):
    ih = len(img)
    iw = len(img[0])
    r2 = r * r
    for yy in range(max(0, cy - r), min(ih, cy + r + 1)):
        row = img[yy]
        dy2 = (yy - cy) * (yy - cy)
        for xx in range(max(0, cx - r), min(iw, cx + r + 1)):
            if (xx - cx) * (xx - cx) + dy2 <= r2:
                row[xx] = c


def line(img, x0, y0, x1, y1, c, thick=1):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = int(x0 + (x1 - x0) * i / steps)
        y = int(y0 + (y1 - y0) * i / steps)
        rect(img, x - thick // 2, y - thick // 2, thick, thick, c)


def stack_frames(frames):
    out = []
    for fr in frames:
        out.extend(fr)
    return out


# 1. SHELLS TOWN MARINE BASE ARENA (256x256 Regular BG)
def build_shells_bg():
    pal = [
        (72, 168, 240),   # 0 sky top
        (112, 196, 248),  # 1 sky mid
        (168, 224, 255),  # 2 sky horizon
        (248, 248, 255),  # 3 cloud white
        (32, 96, 176),    # 4 sea blue
        (232, 232, 240),  # 5 marine wall light
        (184, 192, 208),  # 6 marine wall shade
        (40, 88, 168),    # 7 marine stripe blue
        (48, 56, 72),     # 8 dark doorway / window
        (184, 168, 144),  # 9 courtyard stone light
        (152, 136, 112),  # 10 courtyard stone mid
        (112, 96, 80),    # 11 stone cracks / curb
        (64, 56, 48),     # 12 deep shadow
        (32, 28, 36),     # 13 dark slate bottom HUD strip
        (216, 184, 72),   # 14 brass trim
        (16, 16, 24),     # 15 black outline
    ]
    img = make_canvas(256, 256, 0)
    rect(img, 0, 0, 256, 78, 0)
    rect(img, 0, 78, 256, 26, 1)
    rect(img, 0, 104, 256, 18, 2)
    for cx, cy in [(42, 68), (128, 62), (210, 74)]:
        circle(img, cx, cy, 10, 3)
        circle(img, cx + 10, cy + 2, 8, 3)
        circle(img, cx - 10, cy + 3, 7, 3)
    rect(img, 0, 116, 256, 10, 4)
    rect(img, 16, 94, 224, 64, 5)
    rect(img, 16, 104, 224, 6, 7)
    rect(img, 16, 146, 224, 12, 6)
    for x in range(16, 240, 16):
        rect(img, x, 86, 10, 8, 5)
        rect(img, x + 10, 86, 6, 8, 1)
    rect(img, 96, 72, 64, 86, 5)
    rect(img, 96, 80, 64, 6, 7)
    rect(img, 118, 118, 20, 40, 8)
    rect(img, 116, 116, 24, 3, 14)
    for wx in [42, 68, 174, 200]:
        rect(img, wx, 118, 12, 18, 8)
        rect(img, wx - 1, 136, 14, 2, 6)
    rect(img, 0, 158, 256, 3, 11)
    rect(img, 0, 161, 256, 17, 9)
    rect(img, 0, 178, 256, 8, 10)
    for x in range(0, 256, 24):
        line(img, x, 161, x - 8, 185, 11, 1)
    rect(img, 0, 186, 256, 2, 15)
    rect(img, 0, 188, 256, 68, 13)
    rect(img, 0, 188, 256, 1, 14)

    save_bmp_4bpp("graphics/shells_bg.bmp", 256, 256, img, pal)
    save_json("graphics/shells_bg.json", {"type": "regular_bg"})


# 2. LUFFY (32x32, 5 frames: Idle, Run, Attack, Roll, Guard)
def build_luffy():
    pal = [
        (255, 0, 255),    # 0 transparent
        (20, 20, 28),     # 1 black outline / hair
        (248, 200, 152),  # 2 skin
        (208, 152, 104),  # 3 skin shade
        (248, 208, 64),   # 4 straw hat gold
        (208, 152, 32),   # 5 straw hat shade
        (224, 32, 40),    # 6 red vest / ribbon
        (152, 16, 24),    # 7 red shade
        (48, 96, 200),    # 8 blue shorts
        (32, 64, 136),    # 9 shorts shade
        (248, 248, 248),  # 10 white trim
        (248, 184, 48),   # 11 yellow sash
        (120, 88, 56),    # 12 sandals
        (255, 128, 80),   # 13 attack glow
        (255, 240, 120),  # 14 spark
        (64, 64, 80),     # 15 guard tint
    ]
    frames = []
    for f in range(5):
        img = make_canvas(32, 32, 0)
        if f == 3:
            circle(img, 16, 20, 9, 1)
            circle(img, 16, 20, 7, 6)
            circle(img, 14, 18, 4, 4)
            rect(img, 11, 19, 10, 2, 11)
        else:
            bob = 1 if f == 1 else 0
            rect(img, 8, 3 + bob, 16, 4, 4)
            rect(img, 6, 7 + bob, 20, 2, 5)
            rect(img, 10, 6 + bob, 12, 2, 6)
            rect(img, 10, 9 + bob, 12, 2, 1)
            rect(img, 11, 11 + bob, 10, 6, 2)
            rect(img, 17, 12 + bob, 2, 2, 1)
            rect(img, 10, 17 + bob, 12, 7, 6)
            rect(img, 14, 17 + bob, 4, 6, 2)
            rect(img, 10, 23 + bob, 12, 2, 11)
            rect(img, 10, 25, 5, 4, 8)
            rect(img, 17, 25, 5, 4, 8)
            if f == 1:
                rect(img, 8, 29, 4, 3, 2)
                rect(img, 20, 28, 4, 3, 2)
            else:
                rect(img, 11, 29, 3, 3, 2)
                rect(img, 18, 29, 3, 3, 2)
                rect(img, 11, 31, 4, 1, 12)
                rect(img, 18, 31, 4, 1, 12)
            if f == 2:
                rect(img, 20, 18, 10, 4, 2)
                rect(img, 27, 16, 5, 7, 13)
                rect(img, 28, 17, 4, 5, 2)
            elif f == 4:
                rect(img, 18, 15, 5, 8, 2)
                rect(img, 23, 14, 2, 10, 10)
            else:
                rect(img, 7, 18 + bob, 3, 6, 2)
                rect(img, 22, 18 + bob, 3, 6, 2)
        frames.append(img)

    save_bmp_4bpp("graphics/luffy.bmp", 32, 32 * 5, stack_frames(frames), pal)
    save_json("graphics/luffy.json", {"type": "sprite", "height": 32})


# 3. ZORO (32x32, 5 frames)
def build_zoro():
    pal = [
        (255, 0, 255),    # 0 transparent
        (20, 20, 28),     # 1 black outline / boots
        (248, 200, 152),  # 2 skin
        (56, 176, 80),    # 3 moss green hair
        (32, 120, 56),    # 4 dark green haramaki
        (240, 240, 248),  # 5 white shirt / blade glint
        (176, 184, 200),  # 6 steel katana blade
        (232, 184, 48),   # 7 gold guard
        (120, 248, 144),  # 8 green slash aura
        (40, 56, 48),     # 9 dark pants
        (200, 48, 48),    # 10 sheath accent
        (144, 112, 80),   # 11 belt
        (248, 248, 255),  # 12 bright white
        (80, 224, 112),   # 13 aura mid
        (24, 88, 40),     # 14 deep green
        (16, 16, 24),     # 15 black
    ]
    frames = []
    for f in range(5):
        img = make_canvas(32, 32, 0)
        if f == 3:
            circle(img, 16, 20, 9, 1)
            circle(img, 16, 20, 7, 4)
            circle(img, 15, 18, 4, 3)
        else:
            bob = 1 if f == 1 else 0
            rect(img, 10, 5 + bob, 12, 5, 3)
            rect(img, 9, 7 + bob, 14, 3, 3)
            rect(img, 11, 10 + bob, 10, 6, 2)
            rect(img, 17, 12 + bob, 2, 2, 1)
            rect(img, 10, 16 + bob, 12, 6, 5)
            rect(img, 10, 21 + bob, 12, 4, 4)
            rect(img, 10, 25, 5, 7, 9)
            rect(img, 17, 25, 5, 7, 9)
            rect(img, 10, 29, 5, 3, 1)
            rect(img, 17, 29, 5, 3, 1)
            if f == 2:
                line(img, 18, 14, 31, 8, 8, 3)
                line(img, 19, 18, 31, 18, 5, 2)
                line(img, 18, 22, 31, 27, 8, 3)
                rect(img, 18, 17, 3, 4, 7)
            elif f == 4:
                line(img, 20, 9, 25, 25, 6, 2)
                line(img, 25, 9, 20, 25, 5, 2)
                rect(img, 21, 16, 3, 3, 7)
            else:
                line(img, 4, 24 + bob, 14, 21 + bob, 6, 2)
                rect(img, 12, 20 + bob, 2, 4, 7)
                rect(img, 21, 17 + bob, 3, 5, 2)
        frames.append(img)

    save_bmp_4bpp("graphics/zoro.bmp", 32, 32 * 5, stack_frames(frames), pal)
    save_json("graphics/zoro.json", {"type": "sprite", "height": 32})


# 4. SANJI (32x32, 5 frames)
def build_sanji():
    pal = [
        (255, 0, 255),    # 0 transparent
        (20, 20, 28),     # 1 black suit
        (44, 48, 64),     # 2 suit highlight
        (248, 200, 152),  # 3 skin
        (248, 216, 72),   # 4 blonde hair
        (208, 160, 40),   # 5 blonde shade
        (80, 144, 232),   # 6 blue dress shirt
        (240, 240, 248),  # 7 white accent
        (255, 96, 24),    # 8 diable fire orange
        (255, 224, 64),   # 9 diable fire yellow
        (224, 32, 32),    # 10 deep flame red
        (96, 96, 112),    # 11 shoe sheen
        (16, 16, 24),     # 12 outline
        (248, 248, 255),  # 13 glint
        (200, 152, 104),  # 14 skin shade
        (32, 32, 44),     # 15 dark
    ]
    frames = []
    for f in range(5):
        img = make_canvas(32, 32, 0)
        if f == 3:
            circle(img, 16, 19, 8, 1)
            circle(img, 16, 19, 5, 2)
            rect(img, 12, 14, 8, 3, 4)
        else:
            bob = 1 if f == 1 else 0
            rect(img, 10, 5 + bob, 12, 5, 4)
            rect(img, 16, 8 + bob, 5, 4, 4)
            rect(img, 11, 10 + bob, 10, 6, 3)
            rect(img, 10, 16 + bob, 12, 9, 1)
            rect(img, 14, 16 + bob, 4, 4, 6)
            rect(img, 15, 17 + bob, 2, 5, 2)
            if f == 2:
                rect(img, 11, 25, 4, 7, 1)
                line(img, 17, 23, 29, 15, 1, 4)
                circle(img, 28, 15, 4, 8)
                circle(img, 28, 15, 2, 9)
                rect(img, 24, 12, 5, 3, 10)
            elif f == 4:
                rect(img, 11, 25, 4, 7, 1)
                rect(img, 18, 18, 4, 9, 2)
                rect(img, 23, 15, 2, 10, 7)
            else:
                rect(img, 11, 25, 4, 7, 1)
                rect(img, 17, 25, 4, 7, 1)
                rect(img, 11, 30, 5, 2, 11)
                rect(img, 17, 30, 5, 2, 11)
        frames.append(img)

    save_bmp_4bpp("graphics/sanji.bmp", 32, 32 * 5, stack_frames(frames), pal)
    save_json("graphics/sanji.json", {"type": "sprite", "height": 32})


# 5. CAPTAIN AXE-HAND MORGAN (64x64 Boss, 5 frames)
def build_morgan():
    pal = [
        (255, 0, 255),    # 0 transparent
        (20, 20, 28),     # 1 black outline / boots
        (232, 180, 136),  # 2 skin
        (184, 128, 88),   # 3 skin shade
        (240, 208, 72),   # 4 blonde spiky hair / epaulettes
        (184, 196, 212),  # 5 steel jaw & axe blade
        (240, 244, 255),  # 6 bright steel / white coat
        (112, 124, 144),  # 7 dark steel
        (48, 88, 176),    # 8 marine blue pants
        (24, 48, 108),    # 9 dark blue shade
        (208, 40, 48),    # 10 crimson rage
        (248, 224, 96),   # 11 gold belt / stagger star
        (120, 76, 48),    # 12 leather straps
        (255, 88, 48),    # 13 unblockable flame / glint
        (208, 208, 224),  # 14 coat shade
        (40, 40, 56),     # 15 deep shadow
    ]
    frames = []
    for f in range(5):
        img = make_canvas(64, 64, 0)
        if f == 4:
            # Phase 2 Tyrant Roar
            rect(img, 24, 18, 24, 32, 6)
            rect(img, 23, 6, 16, 6, 4)
            rect(img, 24, 11, 14, 10, 2)
            rect(img, 24, 17, 14, 5, 5)
            rect(img, 26, 13, 3, 2, 13)
            rect(img, 20, 22, 22, 16, 2)
            rect(img, 20, 36, 22, 4, 12)
            rect(img, 21, 40, 9, 15, 8)
            rect(img, 32, 40, 9, 15, 8)
            rect(img, 19, 55, 11, 9, 1)
            rect(img, 32, 55, 11, 9, 1)
            rect(img, 12, 12, 9, 14, 7)
            rect(img, 4, 6, 16, 16, 5)
            rect(img, 2, 6, 4, 16, 13)
            for sx, sy in [(8, 30), (52, 20), (50, 44), (14, 48), (32, 2)]:
                rect(img, sx, sy, 4, 6, 10)
                rect(img, sx + 1, sy + 1, 2, 3, 13)
            frames.append(img)
            continue

        y_off = 10 if f == 3 else 0
        rect(img, 24, 20 + y_off, 24, 30 - y_off // 2, 6)
        rect(img, 26, 22 + y_off, 20, 26 - y_off // 2, 14)
        rect(img, 23, 8 + y_off, 16, 6, 4)
        rect(img, 24, 13 + y_off, 14, 10, 2)
        rect(img, 24, 19 + y_off, 14, 5, 5)
        rect(img, 25, 20 + y_off, 12, 2, 6)
        rect(img, 26, 15 + y_off, 3, 2, 1)
        rect(img, 20, 24 + y_off, 22, 16, 2)
        rect(img, 22, 26 + y_off, 18, 4, 3)
        rect(img, 18, 23 + y_off, 6, 4, 4)
        rect(img, 38, 23 + y_off, 6, 4, 4)
        rect(img, 20, 38 + y_off, 22, 4, 12)
        rect(img, 28, 38 + y_off, 6, 4, 11)

        if f == 3:
            rect(img, 18, 52, 12, 10, 8)
            rect(img, 32, 50, 12, 12, 8)
            rect(img, 16, 58, 12, 6, 1)
            rect(img, 34, 58, 12, 6, 1)
            rect(img, 22, 4, 3, 3, 11)
            rect(img, 36, 6, 3, 3, 11)
            rect(img, 6, 48, 14, 14, 5)
            rect(img, 4, 52, 4, 10, 7)
        else:
            rect(img, 21, 42, 9, 14, 8)
            rect(img, 32, 42, 9, 14, 8)
            rect(img, 19, 55, 11, 9, 1)
            rect(img, 32, 55, 11, 9, 1)
            if f == 0:
                rect(img, 12, 28, 10, 8, 7)
                rect(img, 4, 24, 12, 18, 5)
                rect(img, 2, 26, 4, 14, 6)
            elif f == 1:
                rect(img, 14, 10, 10, 16, 7)
                rect(img, 8, 2, 18, 14, 5)
                rect(img, 6, 2, 16, 4, 6)
                rect(img, 4, 4, 4, 10, 13)
            elif f == 2:
                line(img, 20, 26, 4, 44, 7, 6)
                rect(img, 0, 36, 18, 22, 5)
                rect(img, 0, 38, 6, 20, 6)
                line(img, 2, 18, 2, 56, 13, 3)

        frames.append(img)

    save_bmp_4bpp("graphics/morgan.bmp", 64, 64 * 5, stack_frames(frames), pal)
    save_json("graphics/morgan.json", {"type": "sprite", "height": 64})


# 6. FX, PROJECTILES & BONE-IN MEAT (32x32, 6 frames)
def build_fx():
    pal = [
        (255, 0, 255),    # 0 transparent
        (20, 20, 28),     # 1 outline
        (248, 200, 152),  # 2 skin fist
        (232, 48, 48),    # 3 red impact / meat
        (168, 88, 48),    # 4 roasted meat brown
        (248, 248, 248),  # 5 white bone / core glint
        (255, 224, 64),   # 6 gold parry / fire core
        (255, 128, 32),   # 7 orange fire
        (80, 248, 128),   # 8 zoro green wave
        (32, 176, 80),    # 9 zoro green dark
        (112, 192, 255),  # 10 shockwave blue
        (224, 240, 255),  # 11 shockwave bright
        (255, 64, 96),    # 12 crimson core
        (200, 152, 104),  # 13 fist shade
        (128, 32, 32),    # 14 dark red
        (64, 64, 80),     # 15 dark grey
    ]
    frames = []

    f0 = make_canvas(32, 32, 0)
    rect(f0, 0, 13, 20, 6, 2)
    rect(f0, 0, 17, 20, 2, 13)
    circle(f0, 23, 16, 7, 3)
    circle(f0, 22, 16, 5, 2)
    rect(f0, 26, 12, 4, 8, 5)
    frames.append(f0)

    f1 = make_canvas(32, 32, 0)
    circle(f1, 14, 16, 13, 9)
    circle(f1, 16, 16, 11, 8)
    circle(f1, 10, 16, 11, 0)
    rect(f1, 22, 10, 4, 12, 5)
    frames.append(f1)

    f2 = make_canvas(32, 32, 0)
    circle(f2, 16, 16, 11, 3)
    circle(f2, 18, 16, 8, 7)
    circle(f2, 20, 16, 4, 6)
    frames.append(f2)

    f3 = make_canvas(32, 32, 0)
    rect(f3, 8, 6, 16, 24, 10)
    rect(f3, 6, 10, 8, 20, 11)
    rect(f3, 12, 12, 8, 18, 12)
    rect(f3, 4, 24, 24, 6, 5)
    frames.append(f3)

    f4 = make_canvas(32, 32, 0)
    line(f4, 16, 2, 16, 30, 6, 3)
    line(f4, 2, 16, 30, 16, 6, 3)
    line(f4, 6, 6, 26, 26, 7, 2)
    line(f4, 26, 6, 6, 26, 7, 2)
    circle(f4, 16, 16, 5, 5)
    frames.append(f4)

    f5 = make_canvas(32, 32, 0)
    rect(f5, 6, 14, 20, 4, 5)
    circle(f5, 6, 13, 3, 5)
    circle(f5, 6, 18, 3, 5)
    circle(f5, 25, 13, 3, 5)
    circle(f5, 25, 18, 3, 5)
    circle(f5, 16, 16, 7, 4)
    rect(f5, 11, 12, 10, 6, 3)
    rect(f5, 13, 11, 5, 2, 6)
    frames.append(f5)

    save_bmp_4bpp("graphics/fx.bmp", 32, 32 * 6, stack_frames(frames), pal)
    save_json("graphics/fx.json", {"type": "sprite", "height": 32})


# 7. HUD BAR TILES (8x8, 5 frames)
def build_ui_bar():
    pal = [
        (255, 0, 255),    # 0 transparent
        (16, 16, 24),     # 1 dark border
        (44, 44, 56),     # 2 empty track
        (224, 40, 48),    # 3 player HP red
        (255, 104, 104),  # 4 player HP sheen
        (48, 200, 88),    # 5 stamina green
        (128, 248, 152),  # 6 stamina sheen
        (248, 192, 40),   # 7 posture gold
        (255, 240, 136),  # 8 posture sheen
        (176, 24, 48),    # 9 boss crimson
        (232, 64, 88),    # 10 boss crimson sheen
        (200, 176, 112),  # 11 brass border
    ]
    frames = []
    fills = [(2, 2), (3, 4), (5, 6), (7, 8), (9, 10)]
    for main_c, hi_c in fills:
        fr = make_canvas(8, 8, 1)
        rect(fr, 0, 1, 8, 6, 11)
        rect(fr, 0, 2, 8, 4, main_c)
        rect(fr, 0, 2, 8, 1, hi_c)
        frames.append(fr)

    save_bmp_4bpp("graphics/ui_bar.bmp", 8, 8 * 5, stack_frames(frames), pal)
    save_json("graphics/ui_bar.json", {"type": "sprite", "height": 8})


# 8. BUILT-IN 8x8 PIXEL FONT (ASCII '!' to '~', 94 frames)
def build_pixel_font():
    glyphs = {
        "!": ["..#..", "..#..", "..#..", ".....", "..#.."],
        "'": ["..#..", "..#..", ".....", ".....", "....."],
        "(": ["..#..", ".#...", ".#...", ".#...", "..#.."],
        ")": ["..#..", "...#.", "...#.", "...#.", "..#.."],
        "+": [".....", "..#..", ".###.", "..#..", "....."],
        ",": [".....", ".....", ".....", "..#..", ".#..."],
        "-": [".....", ".....", ".###.", ".....", "....."],
        ".": [".....", ".....", ".....", ".....", "..#.."],
        "/": ["....#", "...#.", "..#..", ".#...", "#...."],
        ":": [".....", "..#..", ".....", "..#..", "....."],
        "<": ["...#.", "..#..", ".#...", "..#..", "...#."],
        ">": [".#...", "..#..", "...#.", "..#..", ".#..."],
        "?": [".###.", "....#", "..##.", ".....", "..#.."],
        "0": [".###.", "#..##", "#.#.#", "##..#", ".###."],
        "1": ["..#..", ".##..", "..#..", "..#..", ".###."],
        "2": [".###.", "#...#", "..##.", ".#...", "#####"],
        "3": ["####.", "....#", ".###.", "....#", "####."],
        "4": ["#..#.", "#..#.", "#####", "...#.", "...#."],
        "5": ["#####", "#....", "####.", "....#", "####."],
        "6": [".###.", "#....", "####.", "#...#", ".###."],
        "7": ["#####", "...#.", "..#..", ".#...", ".#..."],
        "8": [".###.", "#...#", ".###.", "#...#", ".###."],
        "9": [".###.", "#...#", ".####", "....#", ".###."],
        "A": [".###.", "#...#", "#####", "#...#", "#...#"],
        "B": ["####.", "#...#", "####.", "#...#", "####."],
        "C": [".####", "#....", "#....", "#....", ".####"],
        "D": ["####.", "#...#", "#...#", "#...#", "####."],
        "E": ["#####", "#....", "####.", "#....", "#####"],
        "F": ["#####", "#....", "####.", "#....", "#...."],
        "G": [".####", "#....", "#.###", "#...#", ".####"],
        "H": ["#...#", "#...#", "#####", "#...#", "#...#"],
        "I": [".###.", "..#..", "..#..", "..#..", ".###."],
        "J": ["..###", "...#.", "...#.", "#..#.", ".##.."],
        "K": ["#...#", "#..#.", "###..", "#..#.", "#...#"],
        "L": ["#....", "#....", "#....", "#....", "#####"],
        "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
        "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
        "O": [".###.", "#...#", "#...#", "#...#", ".###."],
        "P": ["####.", "#...#", "####.", "#....", "#...."],
        "Q": [".###.", "#...#", "#.#.#", "#..#.", ".##.#"],
        "R": ["####.", "#...#", "####.", "#..#.", "#...#"],
        "S": [".####", "#....", ".###.", "....#", "####."],
        "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
        "U": ["#...#", "#...#", "#...#", "#...#", ".###."],
        "V": ["#...#", "#...#", "#...#", ".#.#.", "..#.."],
        "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
        "X": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
        "Y": ["#...#", ".#.#.", "..#..", "..#..", "..#.."],
        "Z": ["#####", "...#.", "..#..", ".#...", "#####"],
    }
    pal = [
        (255, 0, 255),    # 0 transparent
        (16, 16, 24),     # 1 drop shadow
        (248, 248, 255),  # 2 bright white text
    ]
    frames = []
    for code in range(33, 127):
        ch = chr(code).upper()
        fr = make_canvas(8, 8, 0)
        pat = glyphs.get(ch)
        if pat:
            for r, row in enumerate(pat):
                for c, pix in enumerate(row):
                    if pix == "#":
                        fr[r + 2][c + 2] = 1
            for r, row in enumerate(pat):
                for c, pix in enumerate(row):
                    if pix == "#":
                        fr[r + 1][c + 1] = 2
        frames.append(fr)

    save_bmp_4bpp("graphics/pixel_font.bmp", 8, 8 * len(frames), stack_frames(frames), pal)
    save_json("graphics/pixel_font.json", {"type": "sprite", "height": 8})


if __name__ == "__main__":
    build_shells_bg()
    build_luffy()
    build_zoro()
    build_sanji()
    build_morgan()
    build_fx()
    build_ui_bar()
    build_pixel_font()
    print("Generated all One Piece GBA assets!")
