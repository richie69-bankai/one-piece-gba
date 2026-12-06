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


def find_firebird_crop(clean_rgba):
    w, h = clean_rgba.size
    px = clean_rgba.load()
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
        return clean_rgba.crop((max(0, min_x - pad), max(0, min_y - pad), min(w, max_x + pad), min(h, max_y + pad)))
    return clean_rgba.crop((int(w * 0.44), int(h * 0.77), int(w * 0.58), int(h * 0.91)))


def generate_coup_beam():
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
    pixels = [[0] * w for _ in range(h)]
    cy = h // 2
    for y in range(h):
        for x in range(w):
            if x < 4 or x > 29:
                continue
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
                pixels[y][x] = idx

    bmp_path = os.path.join(OUT_DIR, "coup_beam.bmp")
    json_path = os.path.join(OUT_DIR, "coup_beam.json")
    save_bmp_4bpp(bmp_path, w, h, pixels, pal)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"type": "sprite", "height": h}, f, indent=2)
    print("Generated graphics/coup_beam.bmp + graphics/coup_beam.json")


def main():
    usopp_path = None
    for cand in ("raw_png/usopp.png", "raw_png/Usopp.png"):
        if os.path.isfile(cand):
            usopp_path = cand
            break

    if usopp_path:
        clean = remove_bg_from_sheet(Image.open(usopp_path))
        crop = find_firebird_crop(clean)
        if quantize_to_32x32_bmp(crop, "firebird"):
            print("Generated graphics/firebird.bmp + graphics/firebird.json")

    generate_coup_beam()


if __name__ == "__main__":
    main()
