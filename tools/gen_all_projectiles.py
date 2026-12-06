import json
import math
import os
import struct
from collections import deque
from PIL import Image

OUT_DIR = "graphics"
os.makedirs(OUT_DIR, exist_ok=True)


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


def write_sprite_json(name, height):
    with open(os.path.join(OUT_DIR, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump({"type": "sprite", "height": height}, f, indent=2)


def color_dist2(c1, c2):
    dr = c1[0] - c2[0]
    dg = c1[1] - c2[1]
    db = c1[2] - c2[2]
    return dr * dr + dg * dg + db * db


def remove_bg_from_sheet(im):
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    samples = []
    for x in range(0, w, max(1, w // 32)):
        for y in (0, h - 1):
            r, g, b, a = px[x, y]
            if a >= 128:
                samples.append((r, g, b))
    for y in range(0, h, max(1, h // 32)):
        for x in (0, w - 1):
            r, g, b, a = px[x, y]
            if a >= 128:
                samples.append((r, g, b))

    if not samples:
        return rgba

    rs = sorted(c[0] for c in samples)
    gs = sorted(c[1] for c in samples)
    bs = sorted(c[2] for c in samples)
    bg_rgb = (rs[len(rs) // 2], gs[len(gs) // 2], bs[len(bs) // 2])

    tol2 = 42 * 42
    bg_mask = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, a = px[x, y]
            if a < 128 or color_dist2((r, g, b), bg_rgb) <= tol2:
                if not bg_mask[y][x]:
                    bg_mask[y][x] = True
                    q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, a = px[x, y]
            if a < 128 or color_dist2((r, g, b), bg_rgb) <= tol2:
                if not bg_mask[y][x]:
                    bg_mask[y][x] = True
                    q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg_mask[ny][nx]:
                r, g, b, a = px[nx, ny]
                if a < 128 or color_dist2((r, g, b), bg_rgb) <= tol2:
                    bg_mask[ny][nx] = True
                    q.append((nx, ny))

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if not bg_mask[y][x]:
                r, g, b, a = px[x, y]
                if a >= 128:
                    opx[x, y] = (r, g, b, 255)
    return out


def quantize_to_32x32_bmp(rgba_crop, out_name):
    bbox = rgba_crop.getbbox()
    if not bbox:
        return False
    cropped = rgba_crop.crop(bbox)
    bw, bh = cropped.size
    scale = min(30.0 / max(1, bw), 30.0 / max(1, bh))
    nw = max(1, int(round(bw * scale)))
    nh = max(1, int(round(bh * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.NEAREST)

    canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    canvas.paste(resized, ((32 - nw) // 2, (32 - nh) // 2), resized)

    cpx = canvas.load()
    opaque = [(cpx[x, y][0], cpx[x, y][1], cpx[x, y][2]) for y in range(32) for x in range(32) if cpx[x, y][3] >= 128]
    if not opaque:
        return False

    s_img = Image.new("RGB", (len(opaque), 1))
    s_img.putdata(opaque)
    q_img = s_img.quantize(colors=15, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_pal = q_img.getpalette()[: 15 * 3]

    pal = [(255, 0, 255)]
    for i in range(0, len(raw_pal), 3):
        r, g, b = (raw_pal[i] // 8) * 8, (raw_pal[i + 1] // 8) * 8, (raw_pal[i + 2] // 8) * 8
        if (r, g, b) == (255, 0, 255):
            r = 248
        pal.append((r, g, b))
    while len(pal) < 16:
        pal.append((0, 0, 0))

    fg_pal = pal[1:]
    indexed = [[0] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            r, g, b, a = cpx[x, y]
            if a >= 128:
                best_i = 1
                best_d = 10**9
                for pi, pc in enumerate(fg_pal, start=1):
                    d = color_dist2((r, g, b), pc)
                    if d < best_d:
                        best_d = d
                        best_i = pi
                indexed[y][x] = best_i

    bmp_path = os.path.join(OUT_DIR, f"{out_name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{out_name}.json")
    save_bmp_4bpp(bmp_path, 32, 32, indexed, pal)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"type": "sprite", "height": 32}, f, indent=2)
    return True


def gen_firebird():
    usopp_path = None
    for cand in ("raw_png/usopp.png", "raw_png/Usopp.png"):
        if os.path.isfile(cand):
            usopp_path = cand
            break
    if usopp_path:
        clean = remove_bg_from_sheet(Image.open(usopp_path))
        w, h = clean.size
        px = clean.load()
        min_x, min_y, max_x, max_y = w, h, -1, -1
        hits = 0
        for y in range(int(h * 0.75), int(h * 0.95)):
            for x in range(int(w * 0.40), int(w * 0.62)):
                r, g, b, a = px[x, y]
                if a >= 128 and r >= 180 and g >= 60 and b <= 110:
                    hits += 1
                    if x < min_x: min_x = x
                    if x > max_x: max_x = x
                    if y < min_y: min_y = y
                    if y > max_y: max_y = y
        if hits >= 20 and max_x > min_x and max_y > min_y:
            pad = max(4, w // 128)
            crop = clean.crop((max(0, min_x - pad), max(0, min_y - pad), min(w, max_x + pad), min(h, max_y + pad)))
            if quantize_to_32x32_bmp(crop, "firebird"):
                return

    # Fallback blazing bird if raw_png/usopp.png is absent
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (64, 16, 8),
        (176, 32, 8),
        (232, 80, 8),
        (248, 136, 16),
        (248, 192, 32),
        (252, 232, 88),
        (252, 248, 192),
        (200, 48, 8),
        (248, 160, 24),
        (248, 216, 64),
        (112, 24, 8),
        (248, 112, 12),
        (252, 244, 144),
        (144, 28, 8),
    ]
    px = [[0] * w for _ in range(h)]
    for y in range(6, 26):
        for x in range(4, 29):
            if abs(y - 16) <= max(2, 10 - abs(x - 16) // 2):
                px[y][x] = 7 if abs(y - 16) <= 2 else 5
    save_bmp_4bpp(os.path.join(OUT_DIR, "firebird.bmp"), w, h, px, pal)
    write_sprite_json("firebird", h)


def gen_gomu_fist():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (24, 12, 12),
        (140, 24, 24),
        (216, 40, 40),
        (168, 96, 64),
        (232, 152, 104),
        (248, 192, 148),
        (248, 224, 128),
        (248, 248, 248),
        (112, 64, 40),
        (200, 120, 80),
        (248, 136, 48),
        (248, 200, 56),
        (80, 40, 24),
        (248, 168, 120),
    ]
    px = [[0] * w for _ in range(h)]
    cy = h // 2
    for y in range(cy - 3, cy + 4):
        for x in range(2, 20):
            if y == cy - 3 or y == cy + 3:
                px[y][x] = 1
            elif y == cy - 2:
                px[y][x] = 6
            elif y == cy + 2:
                px[y][x] = 4
            else:
                px[y][x] = 5
    for y in range(cy - 5, cy + 6):
        for x in range(18, 28):
            if y in (cy - 5, cy + 5) or x == 27:
                px[y][x] = 1
            elif y < cy:
                px[y][x] = 6 if x < 25 else 5
            else:
                px[y][x] = 4 if x < 25 else 9
    for y in range(cy - 6, cy + 7):
        if y % 2 == 0:
            px[y][29] = 8
    save_bmp_4bpp(os.path.join(OUT_DIR, "gomu_fist.bmp"), w, h, px, pal)
    write_sprite_json("gomu_fist", h)


def gen_zoro_slash():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (8, 32, 16),
        (16, 88, 32),
        (32, 152, 48),
        (64, 208, 64),
        (128, 240, 96),
        (192, 252, 168),
        (240, 255, 232),
        (24, 120, 40),
        (96, 224, 80),
        (160, 248, 128),
        (16, 64, 24),
        (48, 184, 56),
        (216, 252, 200),
        (128, 240, 144),
    ]
    px = [[0] * w for _ in range(h)]
    cx, cy = 8.0, 16.0
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            if abs(ang) <= 1.08 and 11.0 <= r <= 21.5:
                edge_t = abs(ang) / 1.08
                rad_t = abs(r - 16.2) / 5.3
                if r >= 20.6 or r <= 11.6 or abs(ang) >= 1.02:
                    idx = 1
                elif rad_t < 0.25 and edge_t < 0.7:
                    idx = 7
                elif rad_t < 0.5:
                    idx = 6
                elif edge_t < 0.5:
                    idx = 5
                elif edge_t < 0.8:
                    idx = 4
                else:
                    idx = 3
                px[y][x] = idx
    save_bmp_4bpp(os.path.join(OUT_DIR, "zoro_slash.bmp"), w, h, px, pal)
    write_sprite_json("zoro_slash", h)


def gen_flame_kick():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (48, 8, 8),
        (160, 24, 8),
        (224, 64, 8),
        (248, 112, 16),
        (248, 168, 24),
        (248, 216, 48),
        (252, 248, 144),
        (252, 252, 232),
        (192, 40, 8),
        (248, 136, 16),
        (248, 192, 32),
        (112, 16, 8),
        (248, 232, 96),
        (200, 80, 12),
    ]
    px = [[0] * w for _ in range(h)]
    cy = h // 2
    for y in range(h):
        for x in range(3, 29):
            t = (x - 3) / 25.0
            flame_h = 3.0 + t * 9.5 + math.sin(x * 0.7) * 1.5
            dy = abs(y - cy) + math.cos(x * 0.55 + y * 0.3) * 1.2
            if dy <= flame_h:
                ny = dy / max(0.5, flame_h)
                if dy > flame_h - 1.1:
                    idx = 1
                elif ny < 0.25 and x > 10:
                    idx = 8 if x > 18 else 7
                elif ny < 0.48:
                    idx = 6
                elif ny < 0.72:
                    idx = 5
                elif ny < 0.9:
                    idx = 4
                else:
                    idx = 2
                px[y][x] = idx
    save_bmp_4bpp(os.path.join(OUT_DIR, "flame_kick.bmp"), w, h, px, pal)
    write_sprite_json("flame_kick", h)


def gen_thunder_bolt():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (48, 32, 0),
        (168, 112, 0),
        (224, 168, 0),
        (248, 208, 16),
        (248, 236, 64),
        (252, 248, 168),
        (252, 252, 240),
        (192, 136, 0),
        (248, 224, 32),
        (248, 244, 128),
        (128, 88, 0),
        (248, 192, 8),
        (252, 250, 200),
        (208, 176, 16),
    ]
    px = [[0] * w for _ in range(h)]
    pts = [(2, 16), (8, 10), (14, 21), (20, 11), (26, 19), (30, 15)]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
        for s in range(steps + 1):
            u = s / max(1, steps)
            bx = int(round(x0 + (x1 - x0) * u))
            by = int(round(y0 + (y1 - y0) * u))
            for oy in range(-3, 4):
                for ox in range(-2, 3):
                    nx, ny = bx + ox, by + oy
                    if 0 <= nx < w and 0 <= ny < h:
                        d = abs(oy) + abs(ox)
                        if d <= 1:
                            px[ny][nx] = 7
                        elif d <= 2:
                            px[ny][nx] = 6
                        elif d <= 3:
                            px[ny][nx] = 5
                        else:
                            px[ny][nx] = 3
    save_bmp_4bpp(os.path.join(OUT_DIR, "thunder_bolt.bmp"), w, h, px, pal)
    write_sprite_json("thunder_bolt", h)


def gen_heavy_fist():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (32, 16, 12),
        (112, 56, 32),
        (168, 96, 56),
        (208, 136, 88),
        (232, 168, 120),
        (248, 152, 184),
        (248, 192, 216),
        (252, 240, 248),
        (88, 40, 24),
        (184, 112, 72),
        (240, 120, 160),
        (248, 216, 232),
        (136, 72, 40),
        (224, 152, 104),
    ]
    px = [[0] * w for _ in range(h)]
    for y in range(8, 25):
        for x in range(10, 25):
            if y in (8, 24) or x in (10, 24):
                px[y][x] = 1
            elif y < 15:
                px[y][x] = 5
            elif y < 20:
                px[y][x] = 4
            else:
                px[y][x] = 3
    for y in range(6, 26):
        if y % 3 == 0:
            px[y][27] = 7
            px[y][29] = 8
    save_bmp_4bpp(os.path.join(OUT_DIR, "heavy_fist.bmp"), w, h, px, pal)
    write_sprite_json("heavy_fist", h)


def gen_giant_hand():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (32, 16, 24),
        (144, 88, 72),
        (192, 128, 104),
        (224, 168, 136),
        (240, 196, 168),
        (248, 144, 192),
        (248, 184, 216),
        (252, 224, 240),
        (112, 64, 56),
        (208, 144, 120),
        (232, 112, 168),
        (248, 208, 184),
        (168, 104, 88),
        (248, 168, 204),
    ]
    px = [[0] * w for _ in range(h)]
    for y in range(10, 24):
        for x in range(8, 23):
            if y in (10, 23) or x in (8, 22):
                px[y][x] = 1
            elif y < 16:
                px[y][x] = 5
            else:
                px[y][x] = 4
    for fy in (11, 14, 17, 20):
        for fx in range(22, 29):
            if fy in (11, 20) and fx > 26:
                continue
            px[fy][fx] = 1 if fx == 28 else 5
    for py_i, px_i in [(5, 9), (7, 25), (25, 11), (24, 26), (4, 18)]:
        px[py_i][px_i] = 6
        if px_i + 1 < w:
            px[py_i][px_i + 1] = 7
    save_bmp_4bpp(os.path.join(OUT_DIR, "giant_hand.bmp"), w, h, px, pal)
    write_sprite_json("giant_hand", h)


def gen_coup_beam():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (8, 24, 96),
        (16, 56, 168),
        (24, 96, 224),
        (32, 144, 248),
        (64, 192, 255),
        (128, 224, 255),
        (200, 244, 255),
        (248, 252, 255),
        (0, 128, 200),
        (0, 180, 240),
        (96, 208, 255),
        (16, 40, 128),
        (48, 168, 248),
        (160, 232, 255),
    ]
    px = [[0] * w for _ in range(h)]
    cy = h // 2
    for y in range(h):
        for x in range(4, 30):
            t = (x - 4) / 25.0
            half_spread = 2.0 + (t ** 1.35) * 11.5
            dy = abs(y - cy)
            jagged = math.sin(y * 0.85) * 2.2 + math.cos(y * 1.4) * 1.1
            front_x = 22.0 + jagged * (0.4 + 0.6 * t)
            if x > front_x:
                continue
            if dy <= half_spread:
                norm_y = dy / max(0.5, half_spread)
                if norm_y < 0.25 and t > 0.25:
                    idx = 8 if x > 14 else 7
                elif norm_y < 0.50:
                    idx = 6 if t > 0.4 else 5
                elif norm_y < 0.78:
                    idx = 4 if t > 0.3 else 3
                elif norm_y <= 1.0:
                    idx = 2 if t > 0.2 else 1
                else:
                    idx = 0
                px[y][x] = idx
    save_bmp_4bpp(os.path.join(OUT_DIR, "coup_beam.bmp"), w, h, px, pal)
    write_sprite_json("coup_beam", h)


def gen_ice_slash():
    w, h = 32, 32
    pal = [
        (255, 0, 255),
        (16, 48, 72),
        (32, 104, 144),
        (64, 160, 208),
        (112, 204, 240),
        (168, 232, 252),
        (216, 244, 255),
        (248, 252, 255),
        (48, 136, 184),
        (144, 220, 248),
        (192, 240, 255),
        (24, 80, 120),
        (88, 184, 224),
        (232, 248, 255),
        (128, 212, 244),
    ]
    px = [[0] * w for _ in range(h)]
    cy = h // 2
    for y in range(h):
        for x in range(3, 30):
            t = (x - 3) / 26.0
            spread = max(1.0, (1.0 - t * 0.75) * 9.5)
            dy = abs(y - cy)
            if dy <= spread:
                ny = dy / max(0.5, spread)
                if dy > spread - 1.1:
                    idx = 1
                elif ny < 0.22:
                    idx = 7
                elif ny < 0.48:
                    idx = 6
                elif ny < 0.75:
                    idx = 5
                else:
                    idx = 3
                px[y][x] = idx
    save_bmp_4bpp(os.path.join(OUT_DIR, "ice_slash.bmp"), w, h, px, pal)
    write_sprite_json("ice_slash", h)


def main():
    gen_gomu_fist()
    gen_zoro_slash()
    gen_flame_kick()
    gen_thunder_bolt()
    gen_firebird()
    gen_heavy_fist()
    gen_giant_hand()
    gen_coup_beam()
    gen_ice_slash()
    print("All 9 Straw Hat projectile sprites generated in graphics/")


if __name__ == "__main__":
    main()
