import json
import os
import struct
from collections import deque
from PIL import Image, ImageDraw, ImageEnhance

RAW_DIR = "raw_png"
OUT_DIR = "graphics"
SRC_DIR = "src"

# Classic GBA transparent key color at palette index 0
TRANS_KEY = (255, 0, 255)


def write_bmp_4bpp(path, indices, width, height, palette_rgb):
    """Write an uncompressed 4-bit indexed BMP (16 colors, GBA-safe)."""
    pal = list(palette_rgb[:16])
    while len(pal) < 16:
        pal.append((0, 0, 0))

    row_bytes = (width + 1) // 2
    stride = (row_bytes + 3) & ~3
    pad = b"\x00" * (stride - row_bytes)
    img_size = stride * height
    pixel_offset = 14 + 40 + 16 * 4
    file_size = pixel_offset + img_size

    file_header = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, pixel_offset)
    info_header = struct.pack(
        "<IIIHHIIIIII",
        40, width, height, 1, 4, 0, img_size, 2835, 2835, 16, 16
    )

    pal_bytes = bytearray()
    for r, g, b in pal:
        pal_bytes.extend((b & 0xFF, g & 0xFF, r & 0xFF, 0))

    rows = bytearray()
    for y in range(height - 1, -1, -1):
        row_start = y * width
        for x in range(0, width, 2):
            hi = indices[row_start + x] & 0x0F
            lo = indices[row_start + x + 1] & 0x0F if (x + 1) < width else 0
            rows.append((hi << 4) | lo)
        rows.extend(pad)

    with open(path, "wb") as f:
        f.write(file_header)
        f.write(info_header)
        f.write(pal_bytes)
        f.write(rows)


def write_bmp_8bpp(path, indices, width, height, palette_rgb):
    """Write an uncompressed 8-bit indexed BMP (256 colors, Butano bpp_8 regular_bg)."""
    pal = list(palette_rgb[:256])
    while len(pal) < 256:
        pal.append((0, 0, 0))

    stride = (width + 3) & ~3
    pad = b"\x00" * (stride - width)
    img_size = stride * height
    pixel_offset = 14 + 40 + 256 * 4
    file_size = pixel_offset + img_size

    file_header = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, pixel_offset)
    info_header = struct.pack(
        "<IIIHHIIIIII",
        40, width, height, 1, 8, 0, img_size, 2835, 2835, 256, 256
    )

    pal_bytes = bytearray()
    for r, g, b in pal:
        pal_bytes.extend((b & 0xFF, g & 0xFF, r & 0xFF, 0))

    rows = bytearray()
    for y in range(height - 1, -1, -1):
        row_start = y * width
        rows.extend(indices[row_start:row_start + width])
        rows.extend(pad)

    with open(path, "wb") as f:
        f.write(file_header)
        f.write(info_header)
        f.write(pal_bytes)
        f.write(rows)


# ==============================================================================
# NATURAL HIGH-FIDELITY SPRITE PIPELINE
# - Strips royal-blue bg, trapped blue pockets, and AI dark-blue floor ovals
# - Defringes 1px blue edge halos at full resolution BEFORE downscaling
# - Premultiplied-alpha LANCZOS area-averaging preserves crisp anime lineart
# - Dedicated per-character 15-color MEDIANCUT palette (true skin, hat, clothes!)
# ==============================================================================
def clean_cell_hq(rgba_img, strip_floor_shadow=True, tol=62):
    img = rgba_img.copy()
    w, h = img.size
    px = img.load()

    corners = [px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3]]
    bg_r = sum(c[0] for c in corners) // 4
    bg_g = sum(c[1] for c in corners) // 4
    bg_b = sum(c[2] for c in corners) // 4

    def is_bg(r, g, b, a):
        if a < 128:
            return True
        dist = abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)
        if dist <= tol:
            return True
        if r < 46 and g < 66 and b > 82 and (b - r) > 42:
            return True
        return False

    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not visited[idx] and is_bg(*px[x, y]):
                visited[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx] and is_bg(*px[x, y]):
                visited[idx] = 1
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (0, 0, 0, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx] and is_bg(*px[nx, ny]):
                    visited[nidx] = 1
                    q.append((nx, ny))

    # Strip trapped royal-blue gaps inside arms/legs
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = px[x, y]
            if a >= 128:
                dist = abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)
                if dist <= 34 and b > 95 and (b - r) > 55:
                    px[x, y] = (0, 0, 0, 0)

    # Strip dark-blue AI oval shadows under feet (we render real 2.5D ground shadows!)
    if strip_floor_shadow:
        shadow_y = int(h * 0.74)
        for y in range(shadow_y, h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a >= 128 and r < 34 and g < 46 and b > 58 and (b - r) > 28:
                    px[x, y] = (0, 0, 0, 0)

    # Two-pass blue halo defringe along transparent edges
    for _ in range(2):
        to_clear = []
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                r, g, b, a = px[x, y]
                if a >= 128 and b > r + 24 and b > g + 14 and r < 96:
                    if (px[x - 1, y][3] == 0 or px[x + 1, y][3] == 0 or
                        px[x, y - 1][3] == 0 or px[x, y + 1][3] == 0):
                        to_clear.append((x, y))
        for x, y in to_clear:
            px[x, y] = (0, 0, 0, 0)

    return img


def downscale_cell_hq(cell_rgba, target_w, target_h, fixed_scale=None, anchor_bottom=True):
    """Premultiplied-alpha LANCZOS downscale keeping original natural tones & crisp outlines."""
    bbox = cell_rgba.getbbox()
    if not bbox:
        return Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))

    cropped = cell_rgba.crop(bbox)
    cw, ch = cropped.size
    scale = fixed_scale if fixed_scale is not None else min((target_w - 2) / max(1, cw), (target_h - 2) / max(1, ch))
    nw = max(1, min(target_w, int(round(cw * scale))))
    nh = max(1, min(target_h, int(round(ch * scale))))

    pre = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sp = cropped.load()
    dp = pre.load()
    for y in range(ch):
        for x in range(cw):
            r, g, b, a = sp[x, y]
            if a > 0:
                dp[x, y] = ((r * a) // 255, (g * a) // 255, (b * a) // 255, a)

    resized = pre.resize((nw, nh), Image.Resampling.LANCZOS)
    rp = resized.load()
    clean = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    cp = clean.load()
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = rp[x, y]
            if a >= 115:
                ur = min(255, (r * 255) // a)
                ug = min(255, (g * 255) // a)
                ub = min(255, (b * 255) // a)
                cp[x, y] = (ur, ug, ub, 255)

    # Very subtle lift for GBA RGB555 without distorting natural skin tones
    rgb = clean.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(1.06)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.04)
    rgbp = rgb.load()
    for y in range(nh):
        for x in range(nw):
            if cp[x, y][3] == 255:
                r, g, b = rgbp[x, y]
                cp[x, y] = (r, g, b, 255)

    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    ox = (target_w - nw) // 2
    oy = (target_h - nh - 1) if anchor_bottom else ((target_h - nh) // 2)
    canvas.paste(clean, (max(0, ox), max(0, oy)))
    return canvas


def quantize_rgba_to_4bpp_hq(rgba_img):
    """Per-character 15-color MEDIANCUT quantization + perceptual RGB nearest-color mapping."""
    w, h = rgba_img.size
    px = rgba_img.load()

    opaque_rgb = []
    mask = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= 128:
                mask[y * w + x] = 1
                opaque_rgb.append((r, g, b))

    if not opaque_rgb:
        palette = [TRANS_KEY] + [(200, 200, 200)] * 15
        return [0] * (w * h), palette

    sample = Image.new("RGB", (len(opaque_rgb), 1))
    sample.putdata(opaque_rgb)
    # On a single clean character, MEDIANCUT preserves exact natural skin, hair, eyes, and clothes!
    quant = sample.quantize(colors=15, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_pal = quant.getpalette() or []

    palette = [TRANS_KEY]
    for i in range(15):
        if i * 3 + 2 < len(raw_pal):
            c = (raw_pal[i * 3], raw_pal[i * 3 + 1], raw_pal[i * 3 + 2])
            if c == TRANS_KEY:
                c = (254, 0, 254)
            palette.append(c)
        else:
            palette.append((0, 0, 0))

    cache = {}
    pal_opaque = palette[1:]
    indices = [0] * (w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            i = row + x
            if mask[i]:
                r, g, b, _ = px[x, y]
                key = (r, g, b)
                idx = cache.get(key)
                if idx is None:
                    best_k = 1
                    best_d = 1 << 30
                    for k, (pr, pg, pb) in enumerate(pal_opaque, start=1):
                        dr = r - pr
                        dg = g - pg
                        db = b - pb
                        d = 2 * dr * dr + 4 * dg * dg + 3 * db * db
                        if d < best_d:
                            best_d = d
                            best_k = k
                    idx = best_k
                    cache[key] = idx
                indices[i] = idx

    return indices, palette


def find_raw_file(expected_stem, keywords):
    if not os.path.isdir(RAW_DIR):
        return None
    files = sorted(os.listdir(RAW_DIR))
    exts = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
    candidates = [f for f in files if f.lower().endswith(exts)]

    for f in candidates:
        stem = os.path.splitext(f)[0].lower().replace(" ", "_").replace("-", "_")
        if stem == expected_stem:
            return os.path.join(RAW_DIR, f)

    for kw in keywords:
        for f in candidates:
            if kw in f.lower():
                return os.path.join(RAW_DIR, f)

    return None


def make_placeholder_sheet(cell_w, cell_h, num_frames, accent_rgb):
    img = Image.new("RGBA", (cell_w, cell_h * num_frames), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for i in range(num_frames):
        y0 = i * cell_h
        pad = max(3, min(cell_w, cell_h) // 8)
        draw.rectangle(
            [pad, y0 + pad, cell_w - pad - 1, y0 + cell_h - pad - 1],
            fill=accent_rgb + (255,),
            outline=(24, 24, 32, 255),
            width=2,
        )
        draw.ellipse(
            [cell_w // 2 - 4, y0 + cell_h // 2 - 4, cell_w // 2 + 4, y0 + cell_h // 2 + 4],
            fill=(255, 240, 120, 255),
        )
    return img


def process_sprite_cells(name, cell_w, cell_h, cells_rc, keywords, accent_rgb,
                         clean_sparkle=False, strip_floor_shadow=True,
                         anchor_bottom=True, uniform_scale=True):
    src_path = find_raw_file(name, keywords)
    num_frames = len(cells_rc)

    if src_path is None:
        print(f"[WARN] Missing raw image for '{name}' in {RAW_DIR}/ -> placeholder.")
        stacked = make_placeholder_sheet(cell_w, cell_h, num_frames, accent_rgb)
    else:
        print(f"[OK]   HQ Convert {src_path} -> {OUT_DIR}/{name}.bmp ({cell_w}x{cell_h} x {num_frames}f)")
        raw = Image.open(src_path).convert("RGBA")
        w, h = raw.size
        grid_w = w / 4.0
        grid_h = h / 4.0

        cleaned = []
        max_cw = 1
        max_ch = 1
        for r, c in cells_rc:
            x0 = int(round(c * grid_w))
            y0 = int(round(r * grid_h))
            x1 = int(round((c + 1) * grid_w))
            y1 = int(round((r + 1) * grid_h))
            cell = raw.crop((x0, y0, x1, y1))

            if clean_sparkle and r == 3 and c == 3:
                cw, ch = cell.size
                cpx = cell.load()
                bg_sample = cpx[2, 2]
                sx0 = int(cw * 0.78)
                sy0 = int(ch * 0.78)
                for yy in range(sy0, ch):
                    for xx in range(sx0, cw):
                        cpx[xx, yy] = bg_sample

            cell = clean_cell_hq(cell, strip_floor_shadow=strip_floor_shadow)
            bbox = cell.getbbox()
            if bbox:
                max_cw = max(max_cw, bbox[2] - bbox[0])
                max_ch = max(max_ch, bbox[3] - bbox[1])
            cleaned.append(cell)

        shared_scale = min((cell_w - 2) / max_cw, (cell_h - 2) / max_ch) if uniform_scale else None
        stacked = Image.new("RGBA", (cell_w, cell_h * num_frames), (0, 0, 0, 0))
        for idx, cell in enumerate(cleaned):
            framed = downscale_cell_hq(cell, cell_w, cell_h, fixed_scale=shared_scale, anchor_bottom=anchor_bottom)
            stacked.paste(framed, (0, idx * cell_h))

    indices, palette = quantize_rgba_to_4bpp_hq(stacked)
    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_4bpp(bmp_path, indices, cell_w, cell_h * num_frames, palette)

    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": cell_h, "bpp_mode": "bpp_4"}, jf, indent=4)


# ==============================================================================
# WARM PARCHMENT SCROLL UI, HP/POISE BARS, RUBBER ARM, FISSURE, MEAT & SHADOWS
# ==============================================================================
def generate_ui_fx_sheet():
    pal = [
        TRANS_KEY,       # 0 transparent
        (246, 236, 208), # 1 warm parchment cream (HIGH CONTRAST for Butano black font!)
        (224, 206, 166), # 2 parchment bevel
        (248, 248, 248), # 3 pure white
        (42, 26, 18),    # 4 mahogany outline
        (232, 184, 56),  # 5 antique gold
        (216, 52, 48),   # 6 crimson red
        (56, 184, 84),   # 7 emerald green
        (248, 196, 148), # 8 Luffy skin peach
        (212, 144, 96),  # 9 skin shade
        (148, 84, 42),   # 10 wood border / meat
        (88, 48, 24),    # 11 deep wood / earth crack
        (244, 132, 44),  # 12 warm orange glow
        (68, 76, 96),    # 13 bar track slate
        (132, 24, 34),   # 14 dark crimson
        (252, 244, 168), # 15 bright flash gold
    ]

    num_frames = 30
    img = Image.new("RGB", (16, 16 * num_frames), TRANS_KEY)
    d = ImageDraw.Draw(img)

    def box(frame):
        return frame * 16

    # Frame 0: Parchment TOP rim
    y0 = box(0)
    d.rectangle([0, y0, 15, y0 + 15], fill=pal[1])
    d.line([(0, y0), (15, y0)], fill=pal[4])
    d.line([(0, y0 + 1), (15, y0 + 1)], fill=pal[10])
    d.line([(0, y0 + 2), (15, y0 + 2)], fill=pal[5])
    d.line([(0, y0 + 3), (15, y0 + 3)], fill=pal[2])

    # Frame 1: Parchment BOTTOM rim
    y0 = box(1)
    d.rectangle([0, y0, 15, y0 + 15], fill=pal[1])
    d.line([(0, y0 + 12), (15, y0 + 12)], fill=pal[2])
    d.line([(0, y0 + 13), (15, y0 + 13)], fill=pal[5])
    d.line([(0, y0 + 14), (15, y0 + 14)], fill=pal[10])
    d.line([(0, y0 + 15), (15, y0 + 15)], fill=pal[4])

    # Frames 2..6: Luffy HP Bar Segment
    for step in range(5):
        y0 = box(2 + step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[7])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[15])

    # Frames 7..11: Morgan HP Bar Segment
    for step in range(5):
        y0 = box(7 + step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[6])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[12])
            d.line([(0, y0 + 10), (fw, y0 + 10)], fill=pal[14])

    # Frames 12..16: Morgan Poise Bar Segment
    for step in range(5):
        y0 = box(12 + step)
        d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
        d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 6, fw, y0 + 9], fill=pal[5])
            d.line([(0, y0 + 6), (fw, y0 + 6)], fill=pal[15])

    # Frame 17..20: Stretching Rubber Arm & Fist
    y0 = box(17)
    d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[8])
    d.line([(0, y0 + 9), (15, y0 + 9)], fill=pal[9])

    y0 = box(18)
    d.rectangle([5, y0, 10, y0 + 15], fill=pal[4])
    d.rectangle([6, y0, 9, y0 + 15], fill=pal[8])
    d.line([(9, y0), (9, y0 + 15)], fill=pal[9])

    y0 = box(19)
    d.rectangle([0, y0 + 5, 4, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 4, y0 + 9], fill=pal[8])
    d.rounded_rectangle([3, y0 + 2, 14, y0 + 13], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([5, y0 + 9, 13, y0 + 12], fill=pal[9])
    d.line([(10, y0 + 3), (10, y0 + 11)], fill=pal[4])
    d.line([(12, y0 + 6), (14, y0 + 6)], fill=pal[4])
    d.line([(12, y0 + 9), (14, y0 + 9)], fill=pal[4])
    d.point([(15, y0 + 4), (15, y0 + 8), (15, y0 + 11)], fill=pal[3])

    y0 = box(20)
    d.rectangle([5, y0, 10, y0 + 4], fill=pal[4])
    d.rectangle([6, y0, 9, y0 + 4], fill=pal[8])
    d.rounded_rectangle([2, y0 + 3, 13, y0 + 14], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([3, y0 + 10, 12, y0 + 13], fill=pal[9])
    d.line([(5, y0 + 10), (5, y0 + 13)], fill=pal[4])
    d.line([(8, y0 + 10), (8, y0 + 13)], fill=pal[4])
    d.line([(11, y0 + 10), (11, y0 + 13)], fill=pal[4])

    # Frame 21: Earth Crack Fissure
    y0 = box(21)
    d.polygon([(1, y0 + 11), (5, y0 + 6), (9, y0 + 8), (14, y0 + 5), (13, y0 + 12), (8, y0 + 13), (3, y0 + 14)], fill=pal[11], outline=pal[4])
    d.line([(2, y0 + 10), (6, y0 + 8), (10, y0 + 10), (13, y0 + 7)], fill=pal[4], width=2)
    d.rectangle([3, y0 + 3, 5, y0 + 5], fill=pal[10], outline=pal[4])
    d.rectangle([10, y0 + 2, 12, y0 + 4], fill=pal[2], outline=pal[4])

    # Frame 22: Crimson Axe Telegraph Danger Zone
    y0 = box(22)
    d.ellipse([1, y0 + 3, 14, y0 + 13], outline=pal[6], width=2)
    d.line([(4, y0 + 5), (11, y0 + 11)], fill=pal[12], width=2)
    d.line([(11, y0 + 5), (4, y0 + 11)], fill=pal[12], width=2)
    d.point([(7, y0 + 8), (8, y0 + 8)], fill=pal[15])

    # Frame 23: Bone-In Meat Pickup
    y0 = box(23)
    d.ellipse([0, y0 + 5, 4, y0 + 9], fill=pal[3], outline=pal[4])
    d.ellipse([0, y0 + 8, 4, y0 + 12], fill=pal[2], outline=pal[4])
    d.ellipse([11, y0 + 5, 15, y0 + 9], fill=pal[3], outline=pal[4])
    d.ellipse([11, y0 + 8, 15, y0 + 12], fill=pal[2], outline=pal[4])
    d.ellipse([3, y0 + 3, 12, y0 + 13], fill=pal[10], outline=pal[4])
    d.ellipse([5, y0 + 4, 10, y0 + 8], fill=pal[12])
    d.line([(6, y0 + 5), (9, y0 + 5)], fill=pal[15])
    d.arc([4, y0 + 6, 11, y0 + 12], 0, 180, fill=pal[11])

    # Frame 24: Hit Impact Star Burst
    y0 = box(24)
    pts = [
        (8, y0 + 0), (10, y0 + 5), (15, y0 + 4), (11, y0 + 8),
        (14, y0 + 14), (9, y0 + 11), (6, y0 + 15), (6, y0 + 10),
        (0, y0 + 10), (5, y0 + 7), (2, y0 + 2), (7, y0 + 5),
    ]
    d.polygon(pts, fill=pal[5], outline=pal[12])
    d.ellipse([5, y0 + 5, 10, y0 + 10], fill=pal[3])

    # Frame 25: Gold Perfect Parry Ring
    y0 = box(25)
    d.ellipse([1, y0 + 1, 14, y0 + 14], outline=pal[5], width=2)
    d.ellipse([3, y0 + 3, 12, y0 + 12], outline=pal[15], width=1)
    d.line([(8, y0), (8, y0 + 3)], fill=pal[3])
    d.line([(8, y0 + 12), (8, y0 + 15)], fill=pal[3])
    d.line([(0, y0 + 8), (3, y0 + 8)], fill=pal[3])
    d.line([(12, y0 + 8), (15, y0 + 8)], fill=pal[3])

    # Frame 26: Victory / Bounty Star Emblem
    y0 = box(26)
    star = [
        (8, y0 + 1), (10, y0 + 6), (15, y0 + 6), (11, y0 + 9),
        (12, y0 + 14), (8, y0 + 11), (4, y0 + 14), (5, y0 + 9),
        (1, y0 + 6), (6, y0 + 6),
    ]
    d.polygon(star, fill=pal[5], outline=pal[4])
    d.point([(8, y0 + 5), (7, y0 + 7), (8, y0 + 7)], fill=pal[15])

    # Frame 27: Red/Gold Alert "!"
    y0 = box(27)
    d.rounded_rectangle([2, y0 + 1, 13, y0 + 14], radius=2, fill=pal[5], outline=pal[6])
    d.rectangle([6, y0 + 3, 9, y0 + 9], fill=pal[6], outline=pal[4])
    d.rectangle([6, y0 + 11, 9, y0 + 13], fill=pal[6], outline=pal[4])

    # Frame 28: Single-Row Parchment Banner
    y0 = box(28)
    d.rectangle([0, y0, 15, y0 + 15], fill=pal[1])
    d.line([(0, y0), (15, y0)], fill=pal[4])
    d.line([(0, y0 + 1), (15, y0 + 1)], fill=pal[5])
    d.line([(0, y0 + 14), (15, y0 + 14)], fill=pal[5])
    d.line([(0, y0 + 15), (15, y0 + 15)], fill=pal[4])

    # Frame 29: Soft 2.5D Dithered Character Ground Shadow Oval
    y0 = box(29)
    for dy in range(5, 13):
        for dx in range(1, 15):
            nx = (dx - 7.5) / 6.8
            ny = (dy - 8.5) / 3.4
            if nx * nx + ny * ny <= 1.0 and ((dx + dy) % 2 == 0):
                d.point([(dx, y0 + dy)], fill=pal[4])

    color_to_idx = {c: i for i, c in enumerate(pal)}
    w, h = img.size
    px = img.load()
    indices = [color_to_idx[px[x, y]] for y in range(h) for x in range(w)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "ui_fx.bmp"), indices, w, h, pal)
    with open(os.path.join(OUT_DIR, "ui_fx.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 16, "bpp_mode": "bpp_4"}, jf, indent=4)


def generate_scroll_card_tile():
    pal = [
        TRANS_KEY, (246, 236, 208), (232, 216, 178), (212, 190, 146),
        (152, 92, 46), (98, 54, 24), (46, 26, 16), (236, 188, 60), (252, 244, 176),
    ] + [(0, 0, 0)] * 7
    img = Image.new("RGB", (32, 96), TRANS_KEY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 31, 31], fill=pal[1])
    d.rectangle([0, 0, 31, 1], fill=pal[6]); d.rectangle([0, 2, 31, 4], fill=pal[4])
    d.line([(0, 5), (31, 5)], fill=pal[7]); d.line([(0, 6), (31, 6)], fill=pal[2])
    d.rectangle([0, 32, 31, 63], fill=pal[1])
    for y in range(36, 62, 8):
        d.line([(2, y), (29, y)], fill=pal[2])
    d.rectangle([0, 64, 31, 95], fill=pal[1])
    d.line([(0, 89), (31, 89)], fill=pal[2]); d.line([(0, 90), (31, 90)], fill=pal[7])
    d.rectangle([0, 91, 31, 93], fill=pal[4]); d.rectangle([0, 94, 31, 95], fill=pal[6])
    c2i = {c: i for i, c in enumerate(pal)}
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(96) for x in range(32)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "ui_card.bmp"), indices, 32, 96, pal)
    with open(os.path.join(OUT_DIR, "ui_card.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 32, "bpp_mode": "bpp_4"}, jf, indent=4)


# ==============================================================================
# TRUE 2.5D ZELDA: THE MINISH CAP STYLE BPP_8 (255-COLOR) WORLD ENGINE
# ==============================================================================
def save_bg_8bpp(name, rgb_img, palette_rgb, allow_transparent=False):
    assert palette_rgb[0] == TRANS_KEY
    w, h = rgb_img.size
    px = rgb_img.load()
    c2i = {c: i for i, c in enumerate(palette_rgb)}
    indices = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            c = px[x, y]
            if c == TRANS_KEY:
                indices[row + x] = 0 if allow_transparent else 1
                continue
            idx = c2i.get(c)
            if idx is None:
                best_i = 1
                best_d = 1 << 30
                for pi in range(1, len(palette_rgb)):
                    pc = palette_rgb[pi]
                    dr = c[0] - pc[0]; dg = c[1] - pc[1]; db = c[2] - pc[2]
                    d = dr * dr + dg * dg + db * db
                    if d < best_d:
                        best_d = d; best_i = pi
                idx = best_i
            indices[row + x] = idx

    unique_tiles = set()
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            unique_tiles.add(bytes(indices[(ty + dy) * w + (tx + dx)] for dy in range(8) for dx in range(8)))
    assert len(unique_tiles) < 750, f"{name} exceeded GBA 8bpp VRAM ({len(unique_tiles)} tiles)!"

    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_8bpp(bmp_path, indices, w, h, palette_rgb)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_8"}, jf, indent=4)
    print(f"[OK]   2.5D bpp_8 BG {bmp_path:30s} ({w}x{h}, {len(unique_tiles):3d} tiles)")
    return len(unique_tiles)


def make_shared_world_palette():
    return [
        TRANS_KEY,        # 0 transparent
        # Sunlit Minish Cap Meadow Grass (1..8)
        (134, 188, 76), (112, 170, 66), (92, 152, 58), (76, 134, 52),
        (58, 110, 44),  (48, 92, 42),   (36, 72, 34),  (24, 48, 28),
        # Tree Canopy (9..14)
        (148, 200, 82), (106, 168, 62), (72, 134, 52), (48, 102, 44),
        (32, 74, 38),   (118, 150, 64),
        # Warm Dirt & Beach Sand (15..24)
        (246, 228, 176), (232, 208, 148), (216, 186, 126), (196, 164, 106),
        (170, 136, 84),  (144, 112, 68),  (114, 86, 54),   (86, 62, 38),
        (132, 92, 54),   (160, 116, 70),
        # Tropical East Blue Ocean (25..34)
        (236, 248, 252), (168, 228, 246), (96, 194, 226),  (56, 158, 212),
        (36, 124, 196),  (26, 98, 174),   (20, 76, 148),   (14, 56, 118),
        (10, 38, 88),    (124, 212, 236),
        # Warm Wood & Pier (35..42)
        (212, 162, 102), (184, 132, 76),  (152, 102, 54),  (120, 76, 38),
        (90, 54, 28),    (64, 38, 20),    (42, 24, 14),    (228, 188, 128),
        # Terracotta Roofs & Plaster (43..49)
        (232, 104, 72),  (208, 76, 54),   (180, 56, 42),   (146, 40, 34),
        (110, 28, 26),   (248, 242, 226), (236, 226, 204),
        # Mediterranean Limestone & Marine Stone (50..61)
        (220, 208, 184), (206, 192, 164), (192, 176, 148), (174, 158, 130),
        (152, 138, 114), (124, 114, 98),  (238, 242, 246), (212, 220, 230),
        (176, 186, 200), (134, 144, 160), (92, 100, 116),  (56, 62, 76),
        # Marine Blue & Gold (62..68)
        (88, 144, 224),  (54, 108, 192),  (36, 78, 154),   (24, 52, 112),
        (250, 218, 92),  (224, 168, 44),  (252, 248, 220),
        # Sky & Clouds (69..76)
        (76, 164, 240),  (114, 192, 248), (164, 220, 252), (216, 238, 252),
        (248, 250, 252), (214, 228, 244), (178, 200, 224), (60, 128, 156),
        # Flowers, Glass & Outline (77..82)
        (240, 108, 120), (248, 236, 116), (112, 184, 244), (48, 92, 148),
        (32, 28, 36),    (248, 196, 84),
    ]


def make_tile_8(pal, bg_idx, fn):
    t = Image.new("RGB", (16, 16), pal[bg_idx])
    fn(ImageDraw.Draw(t), pal)
    return t


def render_512_from_grid(grid, tile_dict, fallback_tile):
    img = Image.new("RGB", (512, 512), TRANS_KEY)
    for gy, row in enumerate(grid):
        for gx, ch in enumerate(row):
            t = tile_dict.get(ch, fallback_tile)
            if t is not None:
                img.paste(t, (gx * 16, gy * 16))
    return img


def paint_angled_shadow(img, x0, y0, x1, y1, shadow_map):
    """Apply soft diagonal 2.5D cast shadow directly onto existing terrain pixels (zero ugly boxes!)."""
    px = img.load()
    w, h = img.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            c = px[x, y]
            if c in shadow_map:
                px[x, y] = shadow_map[c]


# ==============================================================================
# 2.5D MAP 1: FOOSHA VILLAGE & PORT (512x512 + Real 2.5D Windmill, Partys Bar & Shadows)
# ==============================================================================
def build_foosha_25d(pal):
    t = {}

    def grass_a(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[3])
        d.ellipse([1, 2, 7, 7], fill=p[2]); d.ellipse([9, 8, 15, 14], fill=p[2])
        d.line([(3, 5), (4, 3)], fill=p[5]); d.line([(11, 13), (12, 11)], fill=p[5])
        d.point([(12, 4), (4, 12)], fill=p[1])

    def grass_b(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[3])
        d.ellipse([8, 1, 14, 6], fill=p[2]); d.ellipse([1, 9, 8, 14], fill=p[4])
        d.line([(2, 12), (3, 10)], fill=p[5]); d.point([(7, 8), (13, 12)], fill=p[1])

    def flowers(d, p):
        grass_a(d, p)
        d.rectangle([3, 3, 5, 5], fill=p[48]); d.point([(4, 4)], fill=p[78])
        d.rectangle([10, 10, 12, 12], fill=p[77]); d.point([(11, 11)], fill=p[68])

    def path(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[17])
        d.ellipse([2, 2, 7, 6], fill=p[16]); d.ellipse([9, 9, 14, 13], fill=p[18])
        d.point([(4, 12), (12, 4)], fill=p[19])

    def sand(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[16])
        d.line([(2, 4), (7, 4)], fill=p[15]); d.line([(9, 11), (13, 11)], fill=p[15])
        d.point([(12, 3), (4, 13)], fill=p[18])

    def shore(d, p):
        d.rectangle([0, 0, 15, 5], fill=p[16]); d.rectangle([0, 5, 15, 7], fill=p[18])
        d.rectangle([0, 7, 15, 9], fill=p[26])
        d.line([(1, 8), (6, 8)], fill=p[25]); d.line([(9, 8), (14, 8)], fill=p[25])
        d.rectangle([0, 10, 15, 13], fill=p[27]); d.rectangle([0, 13, 15, 15], fill=p[28])

    def water(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[29])
        d.line([(1, 4), (9, 4)], fill=p[28], width=2); d.line([(3, 3), (7, 3)], fill=p[34])
        d.line([(6, 11), (14, 11)], fill=p[30], width=2)

    def pier_shadow_water(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[29])
        d.rectangle([0, 0, 15, 7], fill=p[32])
        d.rectangle([2, 0, 5, 10], fill=p[40], outline=p[41])
        d.rectangle([3, 0, 4, 8], fill=p[38])
        d.line([(0, 10), (7, 10)], fill=p[26])

    def pier(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[36])
        for x in (0, 5, 11):
            d.line([(x, 0), (x, 15)], fill=p[39]); d.line([(x + 1, 0), (x + 1, 15)], fill=p[35])
        d.line([(0, 0), (15, 0)], fill=p[40]); d.line([(0, 1), (15, 1)], fill=p[35])
        d.line([(0, 14), (15, 14)], fill=p[38]); d.line([(0, 15), (15, 15)], fill=p[40])

    def bollard(d, p):
        pier(d, p)
        d.ellipse([2, 6, 13, 14], fill=p[39])
        d.rectangle([3, 3, 12, 11], fill=p[37], outline=p[41])
        d.ellipse([3, 2, 12, 6], fill=p[35], outline=p[41])

    def tree_base(d, p):
        grass_a(d, p)
        d.ellipse([1, 7, 15, 15], fill=p[6]); d.ellipse([2, 8, 14, 14], fill=p[7])
        d.rectangle([5, 6, 10, 13], fill=p[23], outline=p[41])
        d.line([(6, 7), (6, 12)], fill=p[24])
        d.ellipse([0, 0, 15, 10], fill=p[12], outline=p[8])
        d.ellipse([2, 0, 13, 8], fill=p[11]); d.ellipse([3, 0, 11, 5], fill=p[10])

    def tree_crown(d, p):
        d.ellipse([0, 2, 15, 15], fill=p[12], outline=p[8])
        d.ellipse([1, 2, 14, 13], fill=p[11]); d.ellipse([2, 2, 12, 10], fill=p[10])
        d.ellipse([3, 3, 9, 7], fill=p[9]); d.point([(5, 4), (7, 5)], fill=p[1])

    def roof_top(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[44])
        d.rectangle([0, 0, 15, 2], fill=p[43]); d.line([(0, 0), (15, 0)], fill=p[47])
        for y in (4, 8, 12):
            d.line([(0, y), (15, y)], fill=p[46])
            for x in range((y // 4 % 2) * 4, 16, 8):
                d.line([(x, y - 3), (x, y)], fill=p[45])

    def awning(d, p):
        d.rectangle([0, 0, 15, 5], fill=p[45]); d.line([(0, 5), (15, 5)], fill=p[47])
        for x in range(0, 16, 4):
            c_top = p[44] if ((x // 4) % 2 == 0) else p[48]
            c_bot = p[46] if ((x // 4) % 2 == 0) else p[50]
            d.rectangle([x, 6, x + 3, 11], fill=c_top); d.rectangle([x, 12, x + 3, 14], fill=c_bot)
        d.line([(0, 15), (15, 15)], fill=p[41])

    def wall_win(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[49]); d.rectangle([0, 0, 15, 2], fill=p[53])
        d.line([(0, 0), (0, 15)], fill=p[39]); d.line([(15, 0), (15, 15)], fill=p[39])
        d.rectangle([3, 3, 12, 11], fill=p[40], outline=p[41])
        d.rectangle([4, 4, 11, 10], fill=p[80])
        d.line([(5, 5), (8, 5)], fill=p[79]); d.line([(7, 4), (7, 10)], fill=p[37]); d.line([(4, 7), (11, 7)], fill=p[37])
        d.rectangle([3, 11, 12, 12], fill=p[36])
        d.rectangle([0, 13, 15, 15], fill=p[58]); d.line([(0, 15), (15, 15)], fill=p[41])

    def wall_door(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[49]); d.rectangle([0, 0, 15, 2], fill=p[53])
        d.rectangle([2, 2, 13, 15], fill=p[39], outline=p[41]); d.rectangle([3, 3, 12, 14], fill=p[37])
        d.line([(7, 3), (7, 14)], fill=p[39]); d.point([(10, 10)], fill=p[66])
        d.line([(2, 15), (13, 15)], fill=p[57])

    def fence(d, p):
        grass_a(d, p)
        d.rectangle([0, 12, 15, 15], fill=p[6])
        d.rectangle([1, 4, 4, 13], fill=p[36], outline=p[41])
        d.rectangle([11, 4, 14, 13], fill=p[36], outline=p[41])
        d.rectangle([0, 6, 15, 8], fill=p[35], outline=p[39])
        d.rectangle([0, 10, 15, 12], fill=p[37], outline=p[39])

    t["."] = make_tile_8(pal, 3, grass_a); t[";"] = make_tile_8(pal, 3, grass_b)
    t[","] = make_tile_8(pal, 3, flowers); t["p"] = make_tile_8(pal, 17, path)
    t["s"] = make_tile_8(pal, 16, sand);   t["f"] = make_tile_8(pal, 28, shore)
    t["~"] = make_tile_8(pal, 29, water);  t["u"] = make_tile_8(pal, 29, pier_shadow_water)
    t["W"] = make_tile_8(pal, 36, pier);   t["B"] = make_tile_8(pal, 36, bollard)
    t["T"] = make_tile_8(pal, 3, tree_base); t["R"] = make_tile_8(pal, 44, roof_top)
    t["A"] = make_tile_8(pal, 48, awning); t["H"] = make_tile_8(pal, 49, wall_win)
    t["D"] = make_tile_8(pal, 49, wall_door); t["F"] = make_tile_8(pal, 3, fence)

    grid = [
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT", # 0
        "TTT;..RRRR.....RRRRRR...TTTT;.TT", # 1
        "TT;...RRRR.....AAAAAA....TT;..TT", # 2
        "TT;...HHDH.....HHDHHH.........TT", # 3
        "TT.,..pppp.....pppppp.,......,TT", # 4
        "T.;,,.ppppppppppppppp....RRR..TT", # 5
        "T.,...ppppppppppppppp....HDH..TT", # 6
        "T..FF.ppp.;.,,,.;.ppp....ppp.,TT", # 7
        "T;....ppp..,.;.,..ppp....ppp;.TT", # 8
        "T..T..ppp;........pppppppppp..TT", # 9
        "T.....ppp.;.FFF.;.ppp.......,;.T", # 10
        "T.,...ppppppppppppppp.........,T", # 11
        "T;....ppppppppppppppp....T.....T", # 12
        "TT;...,.....ppp.....,........,TT", # 13
        "TT..........ppp;............,.TT", # 14
        "TT..ssss....ppp....ssssssss...TT", # 15
        "TT.ssssssssspppssssssssssssss.TT", # 16
        "TT.ssssssssspppssssssssssssss.TT", # 17
        "~~.ssssssssspppssssssssssssss.~~", # 18
        "~~~ffssssssspppssssssssssssff~~~", # 19
        "~~~~~~ffffffpppffffffffffff~~~~~", # 20
        "~~~~~~~~~~~~WWW~~~~~~~~~~~~~~~~~", # 21
        "~~~~~~~~~~~~WWW~~~~~~~~~~~~~~~~~", # 22
        "~~~~~~~BWWWWWWWB~~~~~~~~~~~~~~~~", # 23
        "~~~~~~~WWWWWWWWW~~~~~~~~~~~~~~~~", # 24
        "~~~~~~~WWWWWWWWW~~~~~~~~~~~~~~~~", # 25
        "~~~~~~~BWWWWWWWB~~~~~~~~~~~~~~~~", # 26
        "~~~~~~~uuuuuuuuu~~~~~~~~~~~~~~~~", # 27
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 28
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 29
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 30
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 31
    ]

    ground_img = render_512_from_grid(grid, t, t["."])

    # Soft 2.5D cast shadows on the east & south edge of each building (6px strip, NOT ugly 16px blocks!)
    shadow_map = {
        pal[1]: pal[4], pal[2]: pal[5], pal[3]: pal[6], pal[4]: pal[6], pal[5]: pal[7],
        pal[15]: pal[18], pal[16]: pal[19], pal[17]: pal[19], pal[18]: pal[20], pal[19]: pal[21],
    }
    # Windmill building (cols 6..9, rows 1..3), Partys Bar (cols 15..20, rows 1..3), Cottage (cols 25..27, rows 5..6)
    for bx0, by0, bx1, by1 in [(6*16, 1*16, 10*16, 4*16), (15*16, 1*16, 21*16, 4*16), (25*16, 5*16, 28*16, 7*16)]:
        paint_angled_shadow(ground_img, bx1, by0 + 6, bx1 + 7, by1 + 6, shadow_map)
        paint_angled_shadow(ground_img, bx0 + 4, by1, bx1 + 7, by1 + 6, shadow_map)

    # Paint Iconic Big 2.5D Foosha Windmill Blades onto BOTH ground & overhead top layer!
    top_crown = make_tile_8(pal, 0, tree_crown)
    top_img = Image.new("RGB", (512, 512), TRANS_KEY)
    for gy in range(1, 32):
        for gx in range(32):
            if grid[gy][gx] == "T":
                top_img.paste(top_crown, (gx * 16, (gy - 1) * 16))

    # Draw iconic wooden Windmill Sails centered on Windmill roof (x=128, y=30)
    dt = ImageDraw.Draw(top_img)
    cx, cy = 128, 30
    for dx, dy in [(-24, -18), (24, 18), (24, -18), (-24, 18)]:
        dt.line([(cx, cy), (cx + dx, cy + dy)], fill=pal[41], width=5)
        dt.line([(cx, cy), (cx + dx, cy + dy)], fill=pal[36], width=3)
        dt.line([(cx, cy), (cx + dx, cy + dy)], fill=pal[48], width=1)
    dt.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=pal[44], outline=pal[41])

    walkable_chars = {".", ";", ",", "p", "s", "f", "W"}
    coll = [[0 if ch in walkable_chars else 1 for ch in row] for row in grid]
    save_bg_8bpp("bg_foosha", ground_img, pal, allow_transparent=False)
    save_bg_8bpp("bg_foosha_top", top_img, pal, allow_transparent=True)
    return coll


# ==============================================================================
# 2.5D MAP 2: EAST BLUE ARCHIPELAGO (Organic Curved 2.5D Islands + Sea Stacks!)
# ==============================================================================
def build_overworld_25d(pal):
    # Base ocean tiled across 512x512 so open sea uses only 4 shared 8x8 tiles!
    sea_tile = make_tile_8(pal, 30, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[30]),
        d.line([(1, 4), (8, 4)], fill=p[29], width=2),
        d.line([(3, 3), (6, 3)], fill=p[28]),
        d.line([(7, 11), (14, 11)], fill=p[31], width=2),
    ))
    img = Image.new("RGB", (512, 512), pal[30])
    for gy in range(32):
        for gx in range(32):
            img.paste(sea_tile, (gx * 16, gy * 16))

    d = ImageDraw.Draw(img)

    def draw_curved_island(x0, y0, x1, y1, kind):
        # Smooth organic turquoise shoal -> white surf -> raised 2.5D cliff edge -> sunlit beach -> lush emerald hill!
        d.rounded_rectangle([x0 - 8, y0 - 6, x1 + 8, y1 + 10], radius=20, fill=pal[28])
        d.rounded_rectangle([x0 - 4, y0 - 3, x1 + 4, y1 + 6], radius=16, fill=pal[27])
        d.rounded_rectangle([x0, y0 + 2, x1, y1 + 5], radius=14, fill=pal[32])     # Deep water cast shadow!
        d.rounded_rectangle([x0, y0, x1, y1 + 2], radius=14, fill=pal[26])         # White surf ring
        d.rounded_rectangle([x0 + 3, y0 + 2, x1 - 3, y1], radius=12, fill=pal[19]) # 2.5D sandy cliff skirt
        d.rounded_rectangle([x0 + 3, y0 + 2, x1 - 3, y1 - 4], radius=12, fill=pal[16]) # Sunlit sandy beach
        d.rounded_rectangle([x0 + 10, y0 + 8, x1 - 10, y1 - 10], radius=10, fill=pal[5])  # Grass hill edge
        d.rounded_rectangle([x0 + 10, y0 + 7, x1 - 10, y1 - 13], radius=10, fill=pal[3])  # Lush sunlit grass!
        d.rounded_rectangle([x0 + 14, y0 + 10, x1 - 18, y1 - 18], radius=8, fill=pal[2])

        # Mini 2.5D tree clusters on the hills
        cx = (x0 + x1) // 2
        cy = (y0 + y1) // 2
        for tx, ty in [(x0 + 18, y0 + 14), (x1 - 24, y0 + 14), (x0 + 20, y1 - 24), (x1 - 24, y1 - 22)]:
            d.ellipse([tx - 5, ty - 2, tx + 7, ty + 7], fill=pal[6])
            d.ellipse([tx - 6, ty - 6, tx + 6, ty + 4], fill=pal[11], outline=pal[8])
            d.ellipse([tx - 4, ty - 5, tx + 3, ty + 1], fill=pal[9])

        if kind == "foosha":
            # Red-roofed Foosha cottages + iconic Windmill tower!
            for hx in (cx - 18, cx + 2):
                d.rectangle([hx + 2, cy + 4, hx + 16, cy + 12], fill=pal[6])
                d.polygon([(hx, cy + 2), (hx + 7, cy - 5), (hx + 14, cy + 2)], fill=pal[44], outline=pal[81])
                d.rectangle([hx + 1, cy + 2, hx + 13, cy + 10], fill=pal[49], outline=pal[41])
                d.rectangle([hx + 6, cy + 5, hx + 9, cy + 10], fill=pal[39])
            # Foosha Pier jutting east (col 10, row 23 -> x=160..176, y=368..384)
            d.rectangle([x1 - 4, cy - 2, x1 + 16, cy + 8], fill=pal[36], outline=pal[41])
            d.rectangle([x1 + 4, cy + 1, x1 + 10, cy + 5], fill=pal[66])
        elif kind == "shells":
            # Towering 2.5D 153rd Marine Base White Citadel with Blue Roofs & Gold Crest!
            d.rectangle([cx - 16, cy - 8, cx + 22, cy + 12], fill=pal[6])
            d.rectangle([cx - 18, cy - 14, cx + 18, cy + 8], fill=pal[56], outline=pal[81])
            d.rectangle([cx - 20, cy - 18, cx + 20, cy - 10], fill=pal[63], outline=pal[81])
            d.line([(cx - 18, cy - 16), (cx + 18, cy - 16)], fill=pal[62])
            d.rectangle([cx - 4, cy - 2, cx + 4, cy + 8], fill=pal[65])
            d.ellipse([cx - 3, cy - 15, cx + 3, cy - 11], fill=pal[66])
            # Shells Town Harbor Dock jutting west (col 21, row 5 -> x=336..352, y=80..96)
            d.rectangle([x0 - 16, cy + 4, x0 + 6, cy + 14], fill=pal[36], outline=pal[41])
            d.rectangle([x0 - 12, cy + 7, x0 - 6, cy + 11], fill=pal[66])
        elif kind == "orange":
            # Buggy's Red & White Circus Big-Top Tent!
            d.ellipse([cx - 12, cy + 2, cx + 14, cy + 12], fill=pal[6])
            d.polygon([(cx - 12, cy + 6), (cx, cy - 12), (cx + 12, cy + 6)], fill=pal[44], outline=pal[81])
            d.polygon([(cx - 4, cy + 6), (cx, cy - 12), (cx + 4, cy + 6)], fill=pal[48])
            d.rectangle([x0 - 14, cy + 2, x0 + 6, cy + 10], fill=pal[36], outline=pal[41])
        elif kind == "syrup":
            # Kaya's Mansion on Syrup Village hill
            d.rectangle([cx - 12, cy - 6, cx + 12, cy + 6], fill=pal[49], outline=pal[41])
            d.polygon([(cx - 14, cy - 6), (cx, cy - 14), (cx + 14, cy - 6)], fill=pal[44], outline=pal[81])
            d.rectangle([cx - 4, y1 - 4, cx + 6, y1 + 8], fill=pal[36], outline=pal[41])

    # Paint all 4 Organic Curved 2.5D East Blue Islands aligned to exact collision coordinates!
    draw_curved_island(32, 336, 160, 416, "foosha")   # Dawn Island (SW)
    draw_curved_island(352, 32, 464, 112, "shells")   # Shells Town (NE)
    draw_curved_island(384, 320, 480, 396, "orange")  # Orange Town (SE)
    draw_curved_island(48, 32, 144, 100, "syrup")     # Syrup Village (NW)

    # 3/4 Perspective Rocky Sea Stacks (matched to exact collision grid!)
    rock_tile = make_tile_8(pal, 30, lambda dr, p: (
        dr.rectangle([0, 0, 15, 15], fill=p[30]),
        dr.ellipse([0, 5, 15, 15], fill=p[32]),
        dr.ellipse([1, 4, 14, 14], fill=p[26]),
        dr.polygon([(2, 11), (4, 3), (9, 1), (13, 5), (14, 11), (8, 13)], fill=p[61], outline=p[81]),
        dr.polygon([(3, 10), (5, 3), (9, 2), (11, 8), (7, 11)], fill=p[60]),
        dr.polygon([(5, 4), (8, 2), (10, 5), (7, 6)], fill=p[59]),
        dr.line([(3, 12), (12, 12)], fill=p[25]),
    ))
    grid = [
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 0
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 1
        "~~~wSSSSw~~~~~~~~~~~~wSSSSSSw~~~", # 2
        "~~wSGGGGSw~~~~~~~~~~wSGGMMGGSw~~", # 3
        "~~wSGVVGSw~~~~O~~~~~wSGGMMGGSw~~", # 4
        "~~~wSSDSw~~~~~~~~~~~wDSGGGGSSw~~", # 5
        "~~~~wwww~~~~~~~~~~~~~wSSSSSSw~~~", # 6
        "~~~~~~~~~~~~~~~~~~~~~~wwwwww~~~~", # 7
        "~~~~~~~~~~~wO~~~~~~~~~~~~~~~~~~~", # 8
        "~~~~~~~~~~~~~~w~~~~~~~~~~~~~~~~~", # 9
        "~~~~~~O~~~~~~~~~~~~~~~~~~~~~~~~~", # 10
        "~~~~~~~~~~~~~~~~~~O~~~~~~~~~~~~~", # 11
        "~~~~~~~~~~~~~~~~~~~~~~~~~w~~~~~~", # 12
        "~~~~~~~~~~~~~wOOw~~~~~~~~~~~~~~~", # 13
        "~~~~~~~~~~~~~wOOw~~~~~~~~~~~~~~~", # 14
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 15
        "~~~~~~~~w~~~~~~~~~~~~~~~~~~~~~~~", # 16
        "~~~~~~~~~~~~~~~~~~~~~O~~~~~~~~~~", # 17
        "~~~~~~~O~~~~~~~~~~~~~~~~~~~~~~~~", # 18
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 19
        "~~~~~~~~~~~~~~~~~w~~~~~~wSSSSw~~", # 20
        "~~wSSSSSSw~~~~~~~~~~~~~wSGGCGSw~", # 21
        "~wSGGGGGGSw~~~~O~~~~~~~wDSGCGSw~", # 22
        "~wSGVVVVGSDw~~~~~~~~~~~~wSSSSw~~", # 23
        "~wSGGGGGGSw~~~~~~~~~~~~~~wwww~~~", # 24
        "~~wSSSSSSw~~~~~~~~~~~~~~~~~~~~~~", # 25
        "~~~wwwwww~~~~~~~~~~~~~~~~~~~~~~~", # 26
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 27
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 28
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 29
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 30
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 31
    ]
    for gy, row in enumerate(grid):
        for gx, ch in enumerate(row):
            if ch == "O":
                img.paste(rock_tile, (gx * 16, gy * 16))

    sailable_chars = {"~", "w", "D"}
    coll = [[0 if ch in sailable_chars else 1 for ch in row] for row in grid]
    save_bg_8bpp("bg_overworld", img, pal, allow_transparent=False)
    return coll


# ==============================================================================
# 2.5D MAP 3: SHELLS TOWN (512x512 Sun-Warmed Limestone + Diagonal Cast Shadows!)
# ==============================================================================
def build_shells_town_25d(pal):
    t = {}

    def limestone(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[51])
        d.rectangle([1, 1, 14, 7], fill=p[50])
        d.line([(0, 8), (15, 8)], fill=p[53]); d.line([(8, 0), (8, 8)], fill=p[53]); d.line([(3, 8), (3, 15)], fill=p[53])

    def boulevard(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[50]); d.rectangle([1, 1, 14, 14], fill=p[49])
        d.line([(0, 0), (15, 0)], fill=p[53]); d.line([(0, 0), (0, 15)], fill=p[53])
        d.line([(1, 1), (14, 1)], fill=p[56])

    def stairs(d, p):
        for sy in (0, 4, 8, 12):
            d.rectangle([0, sy, 15, sy + 1], fill=p[56])
            d.rectangle([0, sy + 2, 15, sy + 2], fill=p[52])
            d.rectangle([0, sy + 3, 15, sy + 3], fill=p[55])

    def pier(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[36])
        for x in (0, 5, 11):
            d.line([(x, 0), (x, 15)], fill=p[39]); d.line([(x + 1, 0), (x + 1, 15)], fill=p[35])
        d.line([(0, 0), (15, 0)], fill=p[40]); d.line([(0, 15), (15, 15)], fill=p[40])

    def water(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[29])
        d.line([(2, 4), (10, 4)], fill=p[28], width=2); d.line([(4, 3), (8, 3)], fill=p[34])
        d.line([(6, 12), (14, 12)], fill=p[30], width=2)

    def quay(d, p):
        d.rectangle([0, 0, 15, 2], fill=p[56]); d.rectangle([0, 3, 15, 9], fill=p[57])
        d.line([(0, 6), (15, 6)], fill=p[58]); d.rectangle([0, 10, 15, 11], fill=p[32])
        d.rectangle([0, 12, 15, 13], fill=p[26]); d.rectangle([0, 14, 15, 15], fill=p[29])

    def marine_roof(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[63]); d.rectangle([0, 0, 15, 2], fill=p[62])
        for y in (4, 8, 12):
            d.line([(0, y), (15, y)], fill=p[64])
        d.rectangle([0, 14, 15, 15], fill=p[65])

    def town_wall(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[56]); d.rectangle([0, 0, 15, 2], fill=p[58])
        d.rectangle([3, 3, 12, 10], fill=p[65], outline=p[81]); d.rectangle([4, 4, 11, 9], fill=p[63])
        d.line([(5, 5), (8, 5)], fill=p[79]); d.line([(7, 4), (7, 9)], fill=p[56])
        d.rectangle([0, 13, 15, 15], fill=p[58]); d.line([(0, 15), (15, 15)], fill=p[81])

    def town_door(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[56]); d.rectangle([0, 0, 15, 2], fill=p[58])
        d.rectangle([3, 3, 12, 15], fill=p[37], outline=p[41])
        d.line([(7, 3), (7, 15)], fill=p[39]); d.point([(10, 10)], fill=p[66])

    def fortress_wall(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[56])
        d.line([(0, 0), (15, 0)], fill=p[58]); d.line([(0, 15), (15, 15)], fill=p[60])
        d.rectangle([3, 1, 12, 12], fill=p[63], outline=p[65])
        d.polygon([(3, 12), (8, 15), (12, 12)], fill=p[64])
        d.ellipse([6, 4, 10, 8], fill=p[66], outline=p[67])

    def gate(d, p):
        d.rectangle([0, 0, 15, 15], fill=p[61]); d.rectangle([1, 1, 14, 14], fill=p[65])
        for x in (3, 7, 11):
            d.rectangle([x, 0, x + 1, 15], fill=p[59])
        d.rectangle([0, 2, 15, 4], fill=p[66], outline=p[67])

    def hedge(d, p):
        limestone(d, p)
        d.ellipse([2, 8, 15, 15], fill=p[54])
        d.ellipse([1, 2, 14, 13], fill=p[12], outline=p[8])
        d.ellipse([2, 2, 12, 10], fill=p[10]); d.ellipse([3, 3, 9, 7], fill=p[9])

    def crate(d, p):
        limestone(d, p)
        d.rectangle([4, 11, 15, 15], fill=p[54])
        d.rectangle([2, 2, 13, 12], fill=p[36], outline=p[41]); d.rectangle([3, 3, 12, 5], fill=p[35])
        d.line([(3, 5), (12, 11)], fill=p[38]); d.line([(12, 5), (3, 11)], fill=p[38])

    t["."] = make_tile_8(pal, 51, limestone); t["p"] = make_tile_8(pal, 50, boulevard)
    t["^"] = make_tile_8(pal, 52, stairs);    t["W"] = make_tile_8(pal, 36, pier)
    t["~"] = make_tile_8(pal, 29, water);     t["Q"] = make_tile_8(pal, 57, quay)
    t["R"] = make_tile_8(pal, 63, marine_roof); t["H"] = make_tile_8(pal, 56, town_wall)
    t["D"] = make_tile_8(pal, 56, town_door); t["M"] = make_tile_8(pal, 56, fortress_wall)
    t["G"] = make_tile_8(pal, 65, gate);      t["T"] = make_tile_8(pal, 51, hedge)
    t["B"] = make_tile_8(pal, 51, crate)

    grid = [
        "RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR", # 0
        "MMMMMMMMMMMMMMGGGGMMMMMMMMMMMMMM", # 1
        "MMMMMMMMMMMMMMGGGGMMMMMMMMMMMMMM", # 2
        "TTTTTT........pppp........TTTTTT", # 3
        "TT....B.......pppp.......B....TT", # 4
        "TT............pppp............TT", # 5
        "TT..RRRRR.....^^^^.....RRRRR..TT", # 6
        "TT..RRRRR.....^^^^.....RRRRR..TT", # 7
        "TT..HHDHH.....pppp.....HHDHH..TT", # 8
        "TT............pppp............TT", # 9
        "TT..T.........pppp.........T..TT", # 10
        "TT.......pppppppppppppp.......TT", # 11
        "TT..RRR..pppppppppppppp..RRR..TT", # 12
        "TT..HDH..pppp..TT..pppp..HDH..TT", # 13
        "TT.......pppp..TT..pppp.......TT", # 14
        "TT..B....pppppppppppppp....B..TT", # 15
        "TT.......pppppppppppppp.......TT", # 16
        "TT............pppp............TT", # 17
        "TT..RRRR......pppp......RRRR..TT", # 18
        "TT..HHDH......pppp......HHDH..TT", # 19
        "TT............pppp............TT", # 20
        "TT..B..T......pppp......T..B..TT", # 21
        "TT............pppp............TT", # 22
        "QQQQQQQQQQQQQQWWWWQQQQQQQQQQQQQQ", # 23
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 24
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 25
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 26
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 27
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 28
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 29
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 30
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 31
    ]

    img = render_512_from_grid(grid, t, t["."])

    # Crisp 7px 2.5D architectural cast shadows along the Marine Fortress wall & all 6 town buildings!
    smap = {pal[49]: pal[53], pal[50]: pal[54], pal[51]: pal[54], pal[52]: pal[55], pal[53]: pal[55], pal[56]: pal[58]}
    paint_angled_shadow(img, 0, 3 * 16, 512, 3 * 16 + 8, smap)
    buildings = [
        (4*16, 6*16, 9*16, 9*16),   (23*16, 6*16, 28*16, 9*16),
        (4*16, 12*16, 7*16, 14*16), (25*16, 12*16, 28*16, 14*16),
        (4*16, 18*16, 8*16, 20*16), (24*16, 18*16, 28*16, 20*16),
    ]
    for bx0, by0, bx1, by1 in buildings:
        paint_angled_shadow(img, bx1, by0 + 6, bx1 + 7, by1 + 6, smap)
        paint_angled_shadow(img, bx0 + 4, by1, bx1 + 7, by1 + 6, smap)

    top_img = Image.new("RGB", (512, 512), TRANS_KEY)
    dt = ImageDraw.Draw(top_img)
    dt.rectangle([14 * 16, 16, 18 * 16 - 1, 24], fill=pal[63], outline=pal[81])
    dt.rectangle([14 * 16 + 4, 18, 18 * 16 - 5, 22], fill=pal[66])

    walkable_chars = {".", "p", "^", "W", "G"}
    coll = [[0 if ch in walkable_chars else 1 for ch in row] for row in grid]
    save_bg_8bpp("bg_shells_town", img, pal, allow_transparent=False)
    save_bg_8bpp("bg_shells_town_top", top_img, pal, allow_transparent=True)
    return coll


# ==============================================================================
# 2.5D ARENAS: OCEAN MINIGAME & MARINE BASE COURTYARD (256x256 bpp_8)
# ==============================================================================
def build_arenas_25d(pal):
    # 1. Sea King 2.5D Angled Ocean Horizon
    img = Image.new("RGB", (256, 256), pal[69])
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 255, 68], fill=pal[69])
    d.rectangle([0, 68, 255, 100], fill=pal[70])
    d.rectangle([0, 100, 255, 122], fill=pal[71])
    d.rectangle([0, 122, 255, 134], fill=pal[72])
    d.ellipse([182, 54, 214, 86], fill=pal[68]); d.ellipse([186, 58, 210, 82], fill=pal[82])
    d.polygon([(8, 134), (36, 114), (72, 120), (104, 134)], fill=pal[76])
    d.polygon([(20, 134), (40, 122), (62, 126), (82, 134)], fill=pal[31])
    for cx, cy in ((48, 86), (138, 80), (222, 92)):
        d.ellipse([cx - 28, cy - 6, cx + 28, cy + 11], fill=pal[75])
        d.ellipse([cx - 26, cy - 10, cx + 26, cy + 7], fill=pal[74])
        d.ellipse([cx - 22, cy - 14, cx + 20, cy + 3], fill=pal[73])
        d.ellipse([cx - 12, cy - 19, cx + 14, cy + 1], fill=pal[73])
    for y0, y1, ci in [(134, 148, 28), (148, 168, 29), (168, 194, 30), (194, 226, 31), (226, 255, 32)]:
        d.rectangle([0, y0, 255, y1], fill=pal[ci])
    d.line([(0, 134), (255, 134)], fill=pal[26])
    for y in (140, 154, 172, 194, 218, 242):
        wlen = 10 + (y - 134) // 7
        step = 24 + (y - 134) // 6
        for x in range((y * 3) % step, 256, step):
            d.line([(x, y), (x + wlen, y)], fill=pal[27], width=2)
            d.line([(x + 2, y - 1), (x + wlen - 3, y - 1)], fill=pal[25], width=1)
            d.line([(x + 3, y + 3), (x + wlen, y + 3)], fill=pal[33], width=1)
    save_bg_8bpp("bg_ocean", img, pal, allow_transparent=False)

    # 2. Shells Town 153rd Marine Base Courtyard (Sun-baked Limestone, ZERO Chessboard!)
    img = Image.new("RGB", (256, 256), pal[51])
    d = ImageDraw.Draw(img)
    for y in range(72, 256, 16):
        off = 8 if ((y // 16) % 2 == 1) else 0
        for x in range(-8, 256, 16):
            sx = x + off
            tone = pal[50] if ((sx * 3 + y * 7) % 5 == 0) else pal[51]
            d.rectangle([sx, y, sx + 15, y + 15], fill=tone)
            d.line([(sx, y), (sx + 15, y)], fill=pal[53])
            d.line([(sx, y), (sx, y + 15)], fill=pal[53])
            d.line([(sx + 1, y + 1), (sx + 14, y + 1)], fill=pal[49])
            if (sx * 5 + y * 3) % 41 == 0:
                d.line([(sx + 4, y + 5), (sx + 9, y + 9)], fill=pal[54])

    d.rectangle([0, 0, 255, 16], fill=pal[63]); d.line([(0, 16), (255, 16)], fill=pal[65], width=2)
    d.rectangle([0, 18, 255, 64], fill=pal[56]); d.rectangle([0, 56, 255, 68], fill=pal[57])
    d.rectangle([0, 68, 255, 72], fill=pal[58]); d.line([(0, 72), (255, 72)], fill=pal[81])
    d.rectangle([0, 73, 255, 84], fill=pal[54]); d.rectangle([0, 84, 255, 87], fill=pal[53])

    d.rectangle([108, 28, 148, 72], fill=pal[60], outline=pal[81])
    d.rectangle([114, 34, 142, 72], fill=pal[65], outline=pal[81])
    for gx in range(118, 142, 6):
        d.line([(gx, 34), (gx, 72)], fill=pal[59])
    d.rectangle([112, 30, 144, 34], fill=pal[66], outline=pal[67])

    for bx in (42, 184):
        d.rectangle([bx + 3, 24, bx + 31, 60], fill=pal[58])
        d.rectangle([bx, 20, bx + 28, 54], fill=pal[63], outline=pal[65])
        d.polygon([(bx, 54), (bx + 14, 62), (bx + 28, 54)], fill=pal[64], outline=pal[65])
        d.ellipse([bx + 8, 30, bx + 20, 42], fill=pal[66], outline=pal[67])
        d.ellipse([bx + 10, 32, bx + 16, 38], fill=pal[68])

    d.rectangle([10, 76, 245, 224], outline=pal[60], width=2)
    for x in range(18, 242, 16):
        d.line([(x, 76), (x, 84)], fill=pal[59]); d.rectangle([x - 1, 74, x + 1, 78], fill=pal[61])

    d.polygon([(46, 122), (76, 134), (82, 130), (54, 118)], fill=pal[54])
    d.rectangle([42, 86, 49, 122], fill=pal[37], outline=pal[41]); d.line([(43, 87), (43, 121)], fill=pal[35])
    d.rectangle([30, 94, 61, 100], fill=pal[37], outline=pal[41]); d.line([(31, 95), (60, 95)], fill=pal[35])

    for gx, gy in ((18, 86), (228, 88), (20, 212), (226, 210)):
        d.ellipse([gx, gy, gx + 10, gy + 6], fill=pal[4]); d.ellipse([gx + 2, gy - 1, gx + 8, gy + 4], fill=pal[2])
    save_bg_8bpp("bg_shells", img, pal, allow_transparent=False)


def write_collision_header(foosha_coll, overworld_coll, shells_town_coll):
    os.makedirs(SRC_DIR, exist_ok=True)
    path = os.path.join(SRC_DIR, "world_maps.h")

    def format_grid(name, grid):
        lines = [f"constexpr unsigned int {name}[32] = {{"]
        for row in grid:
            mask = 0
            for x, solid in enumerate(row):
                if solid:
                    mask |= (1 << x)
            lines.append(f"    0x{mask:08X}u,")
        lines.append("};")
        return "\n".join(lines)

    header = "\n".join([
        "#ifndef WORLD_MAPS_H",
        "#define WORLD_MAPS_H",
        "",
        format_grid("COLL_FOOSHA", foosha_coll),
        "",
        format_grid("COLL_OVERWORLD", overworld_coll),
        "",
        format_grid("COLL_SHELLS_TOWN", shells_town_coll),
        "",
        "inline bool map_point_walkable(const unsigned int grid[32], int wx, int wy)",
        "{",
        "    int tx = (wx + 256) >> 4;",
        "    int ty = (wy + 256) >> 4;",
        "    if(tx < 0 || tx >= 32 || ty < 0 || ty >= 32) return false;",
        "    return ((grid[ty] >> tx) & 1u) == 0u;",
        "}",
        "",
        "inline bool map_box_walkable(const unsigned int grid[32], int wx, int wy, int half_w, int half_h)",
        "{",
        "    return map_point_walkable(grid, wx - half_w, wy - half_h) &&",
        "           map_point_walkable(grid, wx + half_w, wy - half_h) &&",
        "           map_point_walkable(grid, wx - half_w, wy + half_h) &&",
        "           map_point_walkable(grid, wx + half_w, wy + half_h);",
        "}",
        "",
        "#endif",
        "",
    ])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(header)
    print(f"[OK]   Generated {path}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    all_16 = [(r, c) for r in range(4) for c in range(4)]
    walk_12 = [(r, c) for r in range(3) for c in range(4)]

    # 1. Core Luffy, Morgan, Boat & Sea King with HQ premultiplied-alpha LANCZOS + MEDIANCUT
    process_sprite_cells("luffy_walk", 32, 32, walk_12, ["luffy_walk", "walk", "1797044224642"], (220, 48, 48))
    process_sprite_cells("luffy_combat_side", 32, 32, all_16, ["luffy_combat_side", "combat_side", "wa0000", "side"], (220, 64, 48), clean_sparkle=True)
    process_sprite_cells("luffy_combat_ud", 32, 32, all_16, ["luffy_combat_ud", "combat_ud", "4dir", "up_down", "ud"], (240, 120, 48), clean_sparkle=True)
    process_sprite_cells("morgan_boss", 64, 64, all_16, ["morgan_boss", "morgan", "1797044286847"], (232, 232, 240), clean_sparkle=True)
    process_sprite_cells("boat_props", 32, 32, all_16, ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=True, strip_floor_shadow=False, anchor_bottom=False, uniform_scale=False)
    process_sprite_cells("boat_battle", 64, 32, [(1, 0), (1, 1), (1, 2), (1, 3)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False)
    process_sprite_cells("sea_king", 64, 64, all_16, ["sea_king", "seaking", "lord", "monster"], (208, 64, 72), clean_sparkle=True, strip_floor_shadow=False)

    # 2. Split Foosha NPCs & Portraits -> EVERY character gets their OWN full 15-color natural palette!
    npc_kw = ["foosha_npcs", "foosha", "npc", "makino"]
    process_sprite_cells("npc_makino",  32, 32, [(0, 0), (0, 1), (0, 2), (0, 3)], npc_kw, (72, 168, 84))
    process_sprite_cells("npc_woop",    32, 32, [(1, 0), (1, 1), (1, 2), (1, 3)], npc_kw, (148, 104, 68))
    process_sprite_cells("npc_dadan",   32, 32, [(2, 0), (2, 1), (2, 2), (2, 3)], npc_kw, (216, 112, 56))
    process_sprite_cells("port_luffy",  32, 32, [(3, 0)], npc_kw, (220, 60, 48),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_makino", 32, 32, [(3, 1)], npc_kw, (72, 168, 84),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_woop",   32, 32, [(3, 2)], npc_kw, (148, 104, 68), strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_dadan",  32, 32, [(3, 3)], npc_kw, (216, 112, 56), strip_floor_shadow=False, anchor_bottom=False)

    # 3. Warm Parchment UI & 2.5D Shadow Sprites
    generate_ui_fx_sheet()
    generate_scroll_card_tile()

    # 4. 2.5D Zelda-Style 255-Color (bpp_8) Maps + Overhead Layers
    world_pal = make_shared_world_palette()
    foosha_coll = build_foosha_25d(world_pal)
    overworld_coll = build_overworld_25d(world_pal)
    shells_town_coll = build_shells_town_25d(world_pal)
    write_collision_header(foosha_coll, overworld_coll, shells_town_coll)
    build_arenas_25d(world_pal)
    print("[DONE] Patch 2.5D Natural-Color Overhaul generated cleanly!")


if __name__ == "__main__":
    main()
