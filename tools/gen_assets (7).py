import json
import os
import struct
from collections import deque
from PIL import Image, ImageDraw, ImageEnhance

RAW_DIR = "raw_png"
OUT_DIR = "graphics"
SRC_DIR = "src"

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

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = px[x, y]
            if a >= 128:
                dist = abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)
                if dist <= 34 and b > 95 and (b - r) > 55:
                    px[x, y] = (0, 0, 0, 0)

    if strip_floor_shadow:
        shadow_y = int(h * 0.74)
        for y in range(shadow_y, h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a >= 128 and r < 34 and g < 46 and b > 58 and (b - r) > 28:
                    px[x, y] = (0, 0, 0, 0)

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
                cp[x, y] = (min(255, (r * 255) // a), min(255, (g * 255) // a), min(255, (b * 255) // a), 255)

    rgb = clean.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(1.08)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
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
# 1. HARDWARE BG UI LAYERS (0 SPRITES! 100% READABLE WHITE FONT!)
# ==============================================================================

def process_giant_sea_king_128(keywords):
    """Build a colossal 128x128 anime-scale Lord of the Coast sliced into 4 seamless 64x64 quadrants."""
    src_path = find_raw_file("sea_king", keywords)
    cells_rc = [(r, c) for r in range(4) for c in range(4)]
    num_frames = 16

    if src_path is None:
        print(f"[WARN] Missing raw image for 'sea_king' in {RAW_DIR}/ -> 128x128 placeholder.")
        full_strip = make_placeholder_sheet(128, 128, num_frames, (208, 64, 72))
    else:
        print(f"[OK]   Colossal 128x128 Convert {src_path} -> 4x 64x64 seamless quadrants (16f)")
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

            if r == 3 and c == 3:
                cw, ch = cell.size
                cpx = cell.load()
                bg_sample = cpx[2, 2]
                sx0 = int(cw * 0.78)
                sy0 = int(ch * 0.78)
                for yy in range(sy0, ch):
                    for xx in range(sx0, cw):
                        cpx[xx, yy] = bg_sample

            cell = clean_cell_hq(cell, strip_floor_shadow=False)
            bbox = cell.getbbox()
            if bbox:
                max_cw = max(max_cw, bbox[2] - bbox[0])
                max_ch = max(max_ch, bbox[3] - bbox[1])
            cleaned.append(cell)

        shared_scale = min(124.0 / max_cw, 124.0 / max_ch)
        full_strip = Image.new("RGBA", (128, 128 * num_frames), (0, 0, 0, 0))
        for idx, cell in enumerate(cleaned):
            framed = downscale_cell_hq(cell, 128, 128, fixed_scale=shared_scale, anchor_bottom=True)
            full_strip.paste(framed, (0, idx * 128))

    # Quantize ALL 4 quadrants together into ONE unified 15-color palette -> ZERO seams!
    full_indices, palette = quantize_rgba_to_4bpp_hq(full_strip)

    quads = [
        ("sea_king_tl", 0, 0),
        ("sea_king_tr", 64, 0),
        ("sea_king_bl", 0, 64),
        ("sea_king_br", 64, 64),
    ]
    for qname, qx, qy in quads:
        q_idx = bytearray(64 * 64 * num_frames)
        dst = 0
        for f_i in range(num_frames):
            base_y = f_i * 128 + qy
            for dy in range(64):
                row_off = (base_y + dy) * 128 + qx
                q_idx[dst:dst + 64] = full_indices[row_off:row_off + 64]
                dst += 64
        bmp_path = os.path.join(OUT_DIR, f"{qname}.bmp")
        json_path = os.path.join(OUT_DIR, f"{qname}.json")
        write_bmp_4bpp(bmp_path, q_idx, 64, 64 * num_frames, palette)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)


def save_bg_4bpp_ui(name, rgb_img, palette_rgb):
    assert palette_rgb[0] == TRANS_KEY
    w, h = rgb_img.size
    px = rgb_img.load()
    c2i = {c: i for i, c in enumerate(palette_rgb)}
    indices = [c2i[px[x, y]] for y in range(h) for x in range(w)]
    write_bmp_4bpp(os.path.join(OUT_DIR, f"{name}.bmp"), indices, w, h, palette_rgb)
    with open(os.path.join(OUT_DIR, f"{name}.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_4_manual"}, jf, indent=4)
    print(f"[OK]   Hardware BG UI {OUT_DIR}/{name}.bmp ({w}x{h})")


def generate_bg_ui_layers():
    pal = [
        TRANS_KEY,       # 0 transparent
        (20, 30, 56),    # 1 deep pirate navy fill
        (30, 44, 78),    # 2 navy inner bevel
        (14, 20, 38),    # 3 dark navy socket
        (244, 200, 72),  # 4 bright gold trim
        (196, 144, 42),  # 5 antique gold shade
        (120, 72, 34),   # 6 mahogany frame
        (40, 24, 16),    # 7 crisp dark outline
        (248, 248, 248), # 8 corner gleam
    ] + [(0, 0, 0)] * 7

    def draw_frame(d, x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=pal[7])
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=pal[6])
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=pal[4])
        d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=pal[5])
        d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=pal[1])
        d.line([(x0 + 5, y0 + 5), (x1 - 5, y0 + 5)], fill=pal[2])
        for rx, ry in ((x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x0 + 3, y1 - 3), (x1 - 3, y1 - 3)):
            d.point([(rx, ry)], fill=pal[8])

    # 1. RPG Dialogue Box (bottom: by=164..205)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    draw_frame(ImageDraw.Draw(img), 10, 164, 245, 205)
    save_bg_4bpp_ui("bg_ui_dialog", img, pal)

    # 2. Top + Bottom HUD Strips (Sailing & Sea King)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_frame(d, 10, 49, 245, 69)
    draw_frame(d, 10, 186, 245, 206)
    save_bg_4bpp_ui("bg_ui_bars", img, pal)

    # 3. Boss Fight HUD: Top-left Luffy HP Plate + Top-right Boss HP/Poise Plate + Bottom Strip!
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_frame(d, 10, 50, 104, 72)   # Luffy HP plate
    draw_frame(d, 122, 50, 245, 76)  # Morgan HP + Poise plate
    draw_frame(d, 10, 186, 245, 206) # Bottom move banner
    save_bg_4bpp_ui("bg_ui_boss", img, pal)

    # 4. Victory & Bounty Plaque
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_frame(d, 24, 74, 231, 182)
    d.rectangle([34, 102, 74, 142], fill=pal[3], outline=pal[4])
    save_bg_4bpp_ui("bg_ui_victory", img, pal)


# ==============================================================================
# 2. PROCEDURAL VFX, BARS, RUBBER ARM, MEAT, DUST, TPS WAVES & SEA ROCKS
# ==============================================================================
def generate_ui_fx_sheet():
    pal = [
        TRANS_KEY,       # 0 transparent
        (248, 248, 248), # 1 pure white / foam / dust
        (196, 224, 244), # 2 sea spray light blue
        (96, 176, 232),  # 3 sea wake cyan
        (32, 22, 18),    # 4 crisp outline black
        (248, 208, 64),  # 5 gold / poise / parry
        (220, 52, 48),   # 6 crimson red / boss HP / danger
        (56, 196, 88),   # 7 emerald green / Luffy HP
        (248, 196, 148), # 8 Luffy skin peach
        (212, 144, 96),  # 9 skin shade
        (148, 84, 42),   # 10 meat / dirt
        (88, 48, 24),    # 11 dark fissure / meat shade
        (244, 132, 44),  # 12 warm orange glow
        (52, 62, 86),    # 13 bar track dark slate
        (132, 24, 34),   # 14 dark crimson
        (252, 244, 168), # 15 highlight yellow
    ]

    num_frames = 36
    img = Image.new("RGB", (16, 16 * num_frames), TRANS_KEY)
    d = ImageDraw.Draw(img)

    def box(frame):
        return frame * 16

    for step in range(5):
        y0 = box(step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[7])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[15])

    for step in range(5):
        y0 = box(5 + step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[6])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[12])
            d.line([(0, y0 + 10), (fw, y0 + 10)], fill=pal[14])

    for step in range(5):
        y0 = box(10 + step)
        d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
        d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 6, fw, y0 + 9], fill=pal[5])
            d.line([(0, y0 + 6), (fw, y0 + 6)], fill=pal[15])

    y0 = box(15)
    d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4]); d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[8])
    d.line([(0, y0 + 9), (15, y0 + 9)], fill=pal[9])

    y0 = box(16)
    d.rectangle([5, y0, 10, y0 + 15], fill=pal[4]); d.rectangle([6, y0, 9, y0 + 15], fill=pal[8])
    d.line([(9, y0), (9, y0 + 15)], fill=pal[9])

    y0 = box(17)
    d.rectangle([0, y0 + 5, 4, y0 + 10], fill=pal[4]); d.rectangle([0, y0 + 6, 4, y0 + 9], fill=pal[8])
    d.rounded_rectangle([3, y0 + 2, 14, y0 + 13], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([5, y0 + 9, 13, y0 + 12], fill=pal[9])
    d.line([(10, y0 + 3), (10, y0 + 11)], fill=pal[4])
    d.line([(12, y0 + 6), (14, y0 + 6)], fill=pal[4]); d.line([(12, y0 + 9), (14, y0 + 9)], fill=pal[4])

    y0 = box(18)
    d.rectangle([5, y0, 10, y0 + 4], fill=pal[4]); d.rectangle([6, y0, 9, y0 + 4], fill=pal[8])
    d.rounded_rectangle([2, y0 + 3, 13, y0 + 14], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([3, y0 + 10, 12, y0 + 13], fill=pal[9])
    d.line([(5, y0 + 10), (5, y0 + 13)], fill=pal[4]); d.line([(8, y0 + 10), (8, y0 + 13)], fill=pal[4])
    d.line([(11, y0 + 10), (11, y0 + 13)], fill=pal[4])

    # Frame 19: Ground-Splitter Earth Crack Fissure
    y0 = box(19)
    d.polygon([(1, y0 + 11), (5, y0 + 6), (9, y0 + 8), (14, y0 + 5), (13, y0 + 12), (8, y0 + 13), (3, y0 + 14)], fill=pal[11], outline=pal[4])
    d.line([(2, y0 + 10), (6, y0 + 8), (10, y0 + 10), (13, y0 + 7)], fill=pal[4], width=2)
    d.rectangle([3, y0 + 3, 5, y0 + 5], fill=pal[10], outline=pal[4])

    # Frame 20: Crimson Axe Telegraph Danger Zone
    y0 = box(20)
    d.ellipse([1, y0 + 3, 14, y0 + 13], outline=pal[6], width=2)
    d.line([(4, y0 + 5), (11, y0 + 11)], fill=pal[12], width=2)
    d.line([(11, y0 + 5), (4, y0 + 11)], fill=pal[12], width=2)

    # Frame 21: Bone-In Meat Pickup
    y0 = box(21)
    d.ellipse([0, y0 + 5, 4, y0 + 9], fill=pal[1], outline=pal[4]); d.ellipse([0, y0 + 8, 4, y0 + 12], fill=pal[2], outline=pal[4])
    d.ellipse([11, y0 + 5, 15, y0 + 9], fill=pal[1], outline=pal[4]); d.ellipse([11, y0 + 8, 15, y0 + 12], fill=pal[2], outline=pal[4])
    d.ellipse([3, y0 + 3, 12, y0 + 13], fill=pal[10], outline=pal[4]); d.ellipse([5, y0 + 4, 10, y0 + 8], fill=pal[12])
    d.line([(6, y0 + 5), (9, y0 + 5)], fill=pal[15])

    # Frame 22: Hit Impact Star Burst
    y0 = box(22)
    pts = [(8, y0), (10, y0 + 5), (15, y0 + 4), (11, y0 + 8), (14, y0 + 14), (9, y0 + 11),
           (6, y0 + 15), (6, y0 + 10), (0, y0 + 10), (5, y0 + 7), (2, y0 + 2), (7, y0 + 5)]
    d.polygon(pts, fill=pal[5], outline=pal[12]); d.ellipse([5, y0 + 5, 10, y0 + 10], fill=pal[1])

    # Frame 23: Gold Perfect Parry Ring
    y0 = box(23)
    d.ellipse([1, y0 + 1, 14, y0 + 14], outline=pal[5], width=2)
    d.ellipse([3, y0 + 3, 12, y0 + 12], outline=pal[15], width=1)

    # Frame 24: Bounty Star Emblem
    y0 = box(24)
    star = [(8, y0 + 1), (10, y0 + 6), (15, y0 + 6), (11, y0 + 9), (12, y0 + 14),
            (8, y0 + 11), (4, y0 + 14), (5, y0 + 9), (1, y0 + 6), (6, y0 + 6)]
    d.polygon(star, fill=pal[5], outline=pal[4])

    # Frame 25: Red/Gold Alert "!"
    y0 = box(25)
    d.rounded_rectangle([2, y0 + 1, 13, y0 + 14], radius=2, fill=pal[5], outline=pal[6])
    d.rectangle([6, y0 + 3, 9, y0 + 9], fill=pal[6], outline=pal[4])
    d.rectangle([6, y0 + 11, 9, y0 + 13], fill=pal[6], outline=pal[4])

    # Frame 26: Soft 2.5D Dithered Character Ground Shadow Oval
    y0 = box(26)
    for dy in range(5, 13):
        for dx in range(1, 15):
            nx = (dx - 7.5) / 6.8; ny = (dy - 8.5) / 3.4
            if nx * nx + ny * ny <= 1.0 and ((dx + dy) % 2 == 0):
                d.point([(dx, y0 + dy)], fill=pal[4])

    # Frame 27..28: Running Foot Dust Puffs
    y0 = box(27)
    d.ellipse([4, y0 + 6, 11, y0 + 12], fill=pal[15], outline=pal[9]); d.ellipse([6, y0 + 5, 10, y0 + 9], fill=pal[1])
    y0 = box(28)
    d.ellipse([2, y0 + 5, 8, y0 + 11], fill=pal[15]); d.ellipse([7, y0 + 6, 13, y0 + 12], fill=pal[1])
    d.ellipse([5, y0 + 3, 11, y0 + 9], fill=pal[1])

    # Frame 29..30: 3rd-Person TPS Sea Wave Crest & Trailing Stern Foam!
    y0 = box(29)
    d.line([(1, y0 + 9), (14, y0 + 9)], fill=pal[3], width=2)
    d.line([(3, y0 + 7), (12, y0 + 7)], fill=pal[2], width=2)
    d.line([(5, y0 + 6), (10, y0 + 6)], fill=pal[1], width=1)
    y0 = box(30)
    d.polygon([(7, y0 + 2), (2, y0 + 13), (5, y0 + 13), (8, y0 + 6), (11, y0 + 13), (14, y0 + 13)], fill=pal[2])
    d.line([(7, y0 + 3), (3, y0 + 12)], fill=pal[1]); d.line([(8, y0 + 3), (12, y0 + 12)], fill=pal[1])

    # Frame 31: 3rd-Person TPS Sea Rock / Reef
    y0 = box(31)
    d.ellipse([0, y0 + 8, 15, y0 + 14], fill=pal[2])
    d.polygon([(2, y0 + 12), (5, y0 + 3), (10, y0 + 2), (14, y0 + 12)], fill=pal[13], outline=pal[4])
    d.polygon([(5, y0 + 9), (6, y0 + 4), (9, y0 + 4), (10, y0 + 8)], fill=pal[2])
    d.line([(1, y0 + 12), (14, y0 + 12)], fill=pal[1])

    # Frame 32: World Sea Chart Cursor Reticle (Gold & White)
    y0 = box(32)
    d.rectangle([2, y0 + 2, 13, y0 + 13], outline=pal[4])
    d.rectangle([3, y0 + 3, 12, y0 + 12], outline=pal[5])
    d.point([(3, y0 + 3), (12, y0 + 3), (3, y0 + 12), (12, y0 + 12)], fill=pal[1])
    d.line([(7, y0 + 0), (8, y0 + 0)], fill=pal[5]); d.line([(7, y0 + 15), (8, y0 + 15)], fill=pal[5])
    d.line([(0, y0 + 7), (0, y0 + 8)], fill=pal[5]); d.line([(15, y0 + 7), (15, y0 + 8)], fill=pal[5])

    # Frame 33: Sea Chart Pin - Gold (LIVE Isometric Town!)
    y0 = box(33)
    d.ellipse([4, y0 + 4, 11, y0 + 11], fill=pal[5], outline=pal[4])
    d.point([(6, y0 + 6), (7, y0 + 6)], fill=pal[15])

    # Frame 34: Sea Chart Pin - Cyan/White (Passage Gate / Charted Island)
    y0 = box(34)
    d.polygon([(8, y0 + 3), (12, y0 + 8), (8, y0 + 13), (4, y0 + 8)], fill=pal[3], outline=pal[4])
    d.point([(8, y0 + 6), (7, y0 + 7)], fill=pal[1])

    # Frame 35: Sea Chart Pin - Crimson (Player Boat / Major Boss / Wano!)
    y0 = box(35)
    d.ellipse([4, y0 + 4, 11, y0 + 11], fill=pal[6], outline=pal[4])
    d.point([(6, y0 + 6), (7, y0 + 6)], fill=pal[1])

    c2i = {c: i for i, c in enumerate(pal)}
    w, h = img.size
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(h) for x in range(w)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "ui_fx.bmp"), indices, w, h, pal)
    with open(os.path.join(OUT_DIR, "ui_fx.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 16, "bpp_mode": "bpp_4"}, jf, indent=4)


# ==============================================================================
# 3. 3RD-PERSON APPROACHING ISLAND PORT & MARINE BASE GATE (64x64 x 3 Frames)
# ==============================================================================
def generate_port_landmarks():
    pal = [
        TRANS_KEY,       # 0 transparent
        (238, 240, 244), # 1 sunlit white fortress stone
        (206, 212, 224), # 2 mid stone
        (164, 174, 190), # 3 shaded stone
        (114, 124, 142), # 4 stone crevice / iron bars
        (54, 108, 192),  # 5 Marine blue roof / banner
        (32, 68, 140),   # 6 Marine dark blue
        (248, 212, 80),  # 7 gold emblem / beacon
        (188, 136, 78),  # 8 pier wood light
        (140, 92, 48),   # 9 pier wood mid
        (92, 56, 28),    # 10 pier wood dark
        (196, 62, 46),   # 11 Red Line crimson / Foosha roof / Wano Torii
        (88, 168, 68),   # 12 island hill green
        (48, 112, 46),   # 13 dark foliage / cliff shadow
        (168, 228, 248), # 14 surf foam
        (28, 24, 34),    # 15 dark outline
    ]

    img = Image.new("RGB", (64, 64 * 6), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Frame 0: Marine Base Twin-Tower Fortress Gate (Shells Town, Marineford, Enies Lobby)
    d.polygon([(2, 50), (10, 22), (54, 22), (62, 50)], fill=pal[13])
    d.polygon([(4, 48), (12, 25), (52, 25), (60, 48)], fill=pal[12])
    d.rectangle([6, 24, 58, 56], fill=pal[1], outline=pal[15])
    d.rectangle([42, 24, 58, 56], fill=pal[2])
    for bx in range(6, 56, 8):
        d.rectangle([bx, 20, bx + 5, 25], fill=pal[1], outline=pal[15])
    for tx in (6, 44):
        d.rectangle([tx, 8, tx + 14, 56], fill=pal[1], outline=pal[15])
        d.rectangle([tx - 1, 6, tx + 15, 10], fill=pal[5], outline=pal[15])
        d.line([(tx + 7, 0), (tx + 7, 6)], fill=pal[15])
        d.polygon([(tx + 7, 0), (tx + 15, 2), (tx + 7, 5)], fill=pal[5], outline=pal[15])
        d.rectangle([tx + 4, 16, tx + 10, 28], fill=pal[5], outline=pal[6])
        d.ellipse([tx + 5, 19, tx + 9, 23], fill=pal[7])
    d.pieslice([22, 28, 42, 48], 180, 360, fill=pal[6], outline=pal[15])
    d.rectangle([22, 38, 42, 56], fill=pal[6], outline=pal[15])
    for gx in (26, 30, 34, 38):
        d.line([(gx, 32), (gx, 54)], fill=pal[4])
    d.rectangle([18, 54, 46, 59], fill=pal[2], outline=pal[15])
    d.rectangle([2, 59, 62, 62], fill=pal[14])

    # Frame 1: Perspective Harbor Quay & Wooden Docking Pier
    yo = 64
    d.rectangle([2, yo + 24, 62, yo + 38], fill=pal[1], outline=pal[15])
    d.rectangle([2, yo + 38, 62, yo + 46], fill=pal[3], outline=pal[15])
    for sx in range(8, 60, 10):
        d.line([(sx, yo + 38), (sx, yo + 46)], fill=pal[4])
    d.rectangle([6, yo + 18, 18, yo + 30], fill=pal[8], outline=pal[15])
    d.line([(7, yo + 19), (17, yo + 29)], fill=pal[10]); d.line([(17, yo + 19), (7, yo + 29)], fill=pal[10])
    d.rectangle([46, yo + 19, 57, yo + 30], fill=pal[9], outline=pal[15])
    d.polygon([(22, yo + 36), (42, yo + 36), (48, yo + 56), (16, yo + 56)], fill=pal[8], outline=pal[15])
    for py in (40, 45, 50):
        d.line([(20, yo + py), (44, yo + py)], fill=pal[10])
    for bx in (18, 30, 44):
        d.rectangle([bx, yo + 56, bx + 3, yo + 62], fill=pal[10], outline=pal[15])
    d.ellipse([17, yo + 50, 22, yo + 55], fill=pal[7], outline=pal[15])
    d.ellipse([42, yo + 50, 47, yo + 55], fill=pal[7], outline=pal[15])
    d.line([(2, yo + 61), (62, yo + 61)], fill=pal[14], width=2)

    # Frame 2: Foosha Village / East Blue Windmill Harbor
    yo = 128
    d.polygon([(2, yo + 54), (16, yo + 24), (48, yo + 20), (62, yo + 54)], fill=pal[12], outline=pal[13])
    d.rectangle([14, yo + 14, 28, yo + 44], fill=pal[1], outline=pal[15])
    d.polygon([(12, yo + 16), (21, yo + 4), (30, yo + 16)], fill=pal[11], outline=pal[15])
    for dx, dy in [(-12, -10), (12, 10), (12, -10), (-12, 10)]:
        d.line([(21, yo + 18), (21 + dx, yo + 18 + dy)], fill=pal[15], width=3)
        d.line([(21, yo + 18), (21 + dx, yo + 18 + dy)], fill=pal[8], width=1)
    d.rectangle([34, yo + 28, 56, yo + 36], fill=pal[11], outline=pal[15])
    d.rectangle([36, yo + 36, 54, yo + 48], fill=pal[1], outline=pal[15])
    d.polygon([(24, yo + 48), (42, yo + 48), (46, yo + 58), (20, yo + 58)], fill=pal[8], outline=pal[15])
    d.line([(2, yo + 60), (62, yo + 60)], fill=pal[14], width=2)

    # Frame 3: TOWERING RED LINE CRIMSON CONTINENT CLIFF WALL (Seamless tileable horizon!)
    yo = 192
    d.polygon([(0, yo + 58), (0, yo + 10), (16, yo + 4), (34, yo + 8), (50, yo + 3), (63, yo + 10), (63, yo + 58)], fill=pal[11], outline=pal[15])
    # Rugged red-rock vertical ridges & shadow striations
    d.polygon([(8, yo + 58), (16, yo + 8), (24, yo + 58)], fill=pal[9])
    d.polygon([(38, yo + 58), (48, yo + 6), (58, yo + 58)], fill=pal[10])
    d.line([(16, yo + 6), (16, yo + 57)], fill=pal[15])
    d.line([(34, yo + 10), (32, yo + 57)], fill=pal[10], width=2)
    d.line([(50, yo + 5), (51, yo + 57)], fill=pal[15])
    # Distant misty cloud caps + crashing surf along the base of the Red Line!
    d.ellipse([6, yo + 14, 24, yo + 22], fill=pal[1])
    d.ellipse([40, yo + 18, 60, yo + 26], fill=pal[2])
    d.rectangle([0, yo + 56, 63, yo + 61], fill=pal[14])
    d.line([(0, yo + 57), (63, yo + 57)], fill=pal[1])

    # Frame 4: WANO COUNTRY (Mount Fuji + Crimson Torii Gate + Onigashima Horned Cliff!)
    yo = 256
    # Mount Fuji towering snow-capped volcano silhouette
    d.polygon([(4, yo + 56), (26, yo + 8), (38, yo + 8), (60, yo + 56)], fill=pal[6], outline=pal[15])
    d.polygon([(26, yo + 8), (38, yo + 8), (44, yo + 22), (36, yo + 18), (32, yo + 24), (27, yo + 18), (20, yo + 22)], fill=pal[1], outline=pal[15])
    # Wano Waterfall Cliffs & Pagoda Roofs
    d.polygon([(2, yo + 56), (10, yo + 36), (54, yo + 36), (62, yo + 56)], fill=pal[10], outline=pal[15])
    d.rectangle([14, yo + 40, 20, yo + 56], fill=pal[14])  # Climbing waterfall!
    d.rectangle([44, yo + 40, 50, yo + 56], fill=pal[14])
    # Iconic Giant Crimson Wano Torii Gate at the harbor!
    d.rectangle([20, yo + 36, 44, yo + 40], fill=pal[11], outline=pal[15])
    d.rectangle([22, yo + 43, 42, yo + 46], fill=pal[11], outline=pal[15])
    d.rectangle([24, yo + 40, 28, yo + 58], fill=pal[11], outline=pal[15])
    d.rectangle([36, yo + 40, 40, yo + 58], fill=pal[11], outline=pal[15])
    d.rectangle([2, yo + 57, 62, yo + 61], fill=pal[14])

    # Frame 5: Exotic Grand Line Island / Pirate Ship Harbor (Alvida, Alabasta, Drum, Sabaody)
    yo = 320
    d.polygon([(4, yo + 56), (18, yo + 20), (36, yo + 14), (58, yo + 56)], fill=pal[12], outline=pal[15])
    d.polygon([(24, yo + 56), (36, yo + 14), (56, yo + 56)], fill=pal[13])
    # Island harbor town silhouettes & lighthouse/mast
    d.rectangle([12, yo + 40, 26, yo + 54], fill=pal[1], outline=pal[15])
    d.polygon([(10, yo + 40), (19, yo + 32), (28, yo + 40)], fill=pal[8], outline=pal[15])
    d.rectangle([38, yo + 32, 46, yo + 54], fill=pal[1], outline=pal[15])
    d.rectangle([37, yo + 29, 47, yo + 33], fill=pal[7], outline=pal[15])
    d.rectangle([2, yo + 56, 62, yo + 61], fill=pal[14])

    c2i = {c: i for i, c in enumerate(pal)}
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(64 * 6) for x in range(64)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "port_landmarks.bmp"), indices, 64, 64 * 6, pal)
    with open(os.path.join(OUT_DIR, "port_landmarks.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)
    print(f"[OK]   Generated 6-frame TPS Landmarks (Marine/Pier/Foosha/RedLine/Wano/GrandLine)")


# ==============================================================================
# 4. ISOMETRIC 2.5D WORLDS + 3RD-PERSON TPS OCEAN HORIZON
# ==============================================================================
def make_iso_palette():
    return [
        TRANS_KEY,
        (130, 184, 74), (108, 166, 64), (88, 148, 56), (72, 130, 48),
        (54, 106, 42),  (44, 86, 36),   (32, 66, 30),  (22, 46, 26),
        (146, 198, 82), (104, 166, 62), (70, 132, 50), (46, 98, 42), (30, 70, 34),
        (244, 224, 172), (228, 204, 144), (210, 182, 124), (188, 158, 104),
        (164, 132, 84),  (138, 108, 68),  (108, 82, 52),   (82, 58, 36), (132, 92, 54),
        (238, 248, 252), (168, 228, 246), (92, 192, 226),  (52, 154, 210),
        (34, 120, 194),  (24, 94, 172),   (18, 74, 146),   (14, 54, 114),
        (10, 38, 86),    (124, 212, 238),
        (214, 164, 104), (184, 132, 76),  (152, 102, 54),  (118, 74, 38),
        (88, 52, 26),    (62, 36, 18),    (40, 22, 12),    (228, 188, 128),
        (232, 104, 72),  (206, 74, 52),   (176, 54, 40),   (142, 38, 32),
        (106, 26, 24),   (248, 242, 226), (234, 222, 198),
        (222, 210, 186), (208, 194, 168), (192, 178, 152), (174, 160, 134),
        (150, 136, 114), (122, 112, 96),  (240, 244, 248), (216, 224, 234),
        (180, 190, 204), (138, 148, 164), (94, 102, 118),  (56, 62, 76),
        (86, 142, 222),  (52, 106, 190),  (36, 76, 152),   (24, 50, 110),
        (250, 216, 88),  (220, 164, 42),  (252, 248, 220),
        (72, 160, 240),  (112, 190, 248), (164, 220, 252), (214, 238, 252),
        (248, 250, 252), (212, 228, 244), (174, 198, 222), (56, 124, 154),
        (114, 188, 244), (48, 92, 148),   (240, 108, 120), (248, 236, 116),
        (28, 24, 34),    (248, 196, 84),
    ]


def save_bg_8bpp(name, rgb_img, palette_rgb, allow_transparent=False, max_tiles=520):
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
    assert len(unique_tiles) <= max_tiles, f"{name} exceeded VRAM ({len(unique_tiles)} > {max_tiles})!"

    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_8bpp(bmp_path, indices, w, h, palette_rgb)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_8"}, jf, indent=4)
    print(f"[OK]   bpp_8 BG {bmp_path:30s} ({w}x{h}, {len(unique_tiles):3d} tiles)")
    return len(unique_tiles)


def iso_to_px(u, v, ox=256, oy=32):
    return (ox + (u - v) * 16, oy + (u + v) * 8)


def draw_iso_diamond(d, cx, cy, fill, edge=None, accent=None):
    pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
    d.polygon(pts, fill=fill, outline=edge)
    if accent is not None:
        d.line([(cx - 6, cy - 1), (cx + 2, cy - 5)], fill=accent)


def draw_iso_prism(d, u0, v0, du, dv, h_px, c_top, c_left, c_right, c_outline, ox=256, oy=32, roof_pitch=0, c_roof_hi=None, c_roof_sh=None):
    nx, ny = iso_to_px(u0, v0, ox, oy)
    ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
    wx, wy = iso_to_px(u0, v0 + dv, ox, oy)

    d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=c_left, outline=c_outline)
    d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=c_right, outline=c_outline)

    if roof_pitch > 0:
        mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - roof_pitch
        mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - roof_pitch
        d.polygon([(nx, ny - h_px), (ex, ey - h_px), (mx1, my1), (mx0, my0)], fill=c_roof_hi or c_top, outline=c_outline)
        d.polygon([(wx, wy - h_px), (sx, sy - h_px), (mx1, my1), (mx0, my0)], fill=c_top, outline=c_outline)
        d.polygon([(sx, sy - h_px), (ex, ey - h_px), (mx1, my1)], fill=c_roof_sh or c_right, outline=c_outline)
    else:
        d.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=c_top, outline=c_outline)
    return (nx, ny, ex, ey, sx, sy, wx, wy)


def mark_iso_coll(coll_img, u0, v0, du, dv, solid_val, ox=256, oy=32):
    cd = ImageDraw.Draw(coll_img)
    nx, ny = iso_to_px(u0, v0, ox, oy)
    ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
    wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
    cd.polygon([(nx // 8, ny // 8), (ex // 8, ey // 8), (sx // 8, sy // 8), (wx // 8, wy // 8)], fill=solid_val)


def pack_coll_64(coll_img):
    px = coll_img.load()
    return [sum((1 << x) for x in range(64) if px[x, y] > 0) for y in range(64)]


def draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, count, pal):
    for i in range(count):
        t0 = (i + 0.22) / count; t1 = (i + 0.72) / count
        x0 = int(wx + (sx - wx) * t0); y0 = int(wy + (sy - wy) * t0)
        x1 = int(wx + (sx - wx) * t1); y1 = int(wy + (sy - wy) * t1)
        d.polygon([(x0, y0 - 8), (x1, y1 - 8), (x1, y1 - 17), (x0, y0 - 17)], fill=pal[76], outline=pal[79])
        d.line([(x0 + 2, y0 - 14), (x1 - 2, y1 - 14)], fill=pal[75])


def draw_iso_coast_water(d, v_sea_start, ox, oy, pal):
    p0 = iso_to_px(-6, v_sea_start, ox, oy); p1 = iso_to_px(24, v_sea_start, ox, oy)
    d.polygon([p0, p1, (512, 512), (0, 512), (0, p0[1])], fill=pal[27])
    q0 = iso_to_px(-6, v_sea_start + 1.4, ox, oy); q1 = iso_to_px(24, v_sea_start + 1.4, ox, oy)
    d.polygon([p0, p1, q1, q0], fill=pal[26])
    d.line([p0, p1], fill=pal[23], width=3)
    d.line([(p0[0], p0[1] + 3), (p1[0], p1[1] + 3)], fill=pal[24], width=2)
    for y in range(180, 508, 16):
        for x in range((y // 16 % 2) * 16, 500, 32):
            if y > (p0[1] + (x - p0[0]) // 2) + 14:
                d.line([(x, y), (x + 10, y)], fill=pal[26], width=2)
                d.line([(x + 2, y - 1), (x + 7, y - 1)], fill=pal[32], width=1)
                d.line([(x + 3, y + 3), (x + 11, y + 3)], fill=pal[28], width=1)


def build_iso_foosha(pal):
    pat = Image.new("RGB", (32, 16), pal[3])
    pd = ImageDraw.Draw(pat)
    # Seamless organic sunlit meadow grass (ZERO grid boxes!)
    pd.line([(6, 5), (7, 3)], fill=pal[5]); pd.line([(8, 5), (9, 3)], fill=pal[4])
    pd.line([(22, 13), (23, 11)], fill=pal[5]); pd.line([(24, 13), (25, 11)], fill=pal[4])
    pd.point([(3, 11), (15, 3), (27, 5), (17, 12), (12, 8)], fill=pal[2])
    pd.point([(14, 3), (28, 4)], fill=pal[1])

    img = Image.new("RGB", (512, 512), pal[3])
    for y in range(0, 512, 16):
        for x in range(0, 512, 32):
            img.paste(pat, (x, y))

    d = ImageDraw.Draw(img)
    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 48

    draw_iso_coast_water(d, 15, ox, oy, pal)
    b0 = iso_to_px(-6, 13, ox, oy); b1 = iso_to_px(24, 13, ox, oy)
    b2 = iso_to_px(24, 15, ox, oy); b3 = iso_to_px(-6, 15, ox, oy)
    d.polygon([b0, b1, b2, b3], fill=pal[15]); d.line([b0, b1], fill=pal[17], width=2)

    for u in range(2, 15):
        for v in range(4, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v <= 12:
                in_plaza = (5 <= u <= 11 and 5 <= v <= 11) or (7 <= u <= 9 and 11 <= v <= 14)
                if in_plaza:
                    draw_iso_diamond(d, cx, cy, pal[49], edge=None, accent=pal[48])
                elif (u * 5 + v * 3) % 7 == 0:
                    d.rectangle([cx - 2, cy - 1, cx, cy + 1], fill=pal[78]); d.point([(cx + 3, cy + 1)], fill=pal[77])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    for v in range(14, 21):
        for u in range(7, 10):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v >= 16:
                d.rectangle([cx - 13, cy + 2, cx - 9, cy + 13], fill=pal[38], outline=pal[39])
                d.rectangle([cx + 9, cy + 2, cx + 13, cy + 13], fill=pal[38], outline=pal[39])
            draw_iso_diamond(d, cx, cy, pal[34], edge=pal[35], accent=pal[33])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)
    p_w = iso_to_px(7, 21, ox, oy); p_s = iso_to_px(10, 21, ox, oy); p_e = iso_to_px(10, 15, ox, oy)
    d.polygon([p_w, p_s, (p_s[0], p_s[1] + 6), (p_w[0], p_w[1] + 6)], fill=pal[36], outline=pal[39])
    d.polygon([p_s, p_e, (p_e[0], p_e[1] + 6), (p_s[0], p_s[1] + 6)], fill=pal[37], outline=pal[39])

    _, _, _, _, sx, sy, wx, wy = draw_iso_prism(d, 3, 3, 3, 2, 30, pal[42], pal[46], pal[48], pal[79], ox, oy, 14, pal[41], pal[44])
    draw_iso_wall_windows(d, wx, wy, sx, sy, 30, 2, pal)
    wcx, wcy = (wx + sx) // 2 - 4, (wy + sy) // 2 - 30
    for rdx, rdy in [(-20, -14), (20, 14), (16, -16), (-16, 16)]:
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[79], width=5)
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[34], width=3)
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[46], width=1)
    d.ellipse([wcx - 4, wcy - 4, wcx + 4, wcy + 4], fill=pal[42], outline=pal[79])
    mark_iso_coll(coll, 3, 3, 3, 2, 255, ox, oy)

    _, _, _, _, sx, sy, wx, wy = draw_iso_prism(d, 8, 2, 4, 2, 26, pal[42], pal[46], pal[48], pal[79], ox, oy, 14, pal[41], pal[44])
    for i in range(6):
        t0 = i / 6.0; t1 = (i + 1) / 6.0
        ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 17
        ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 17
        d.polygon([(ax0, ay0), (ax1, ay1), (ax1 - 6, ay1 + 6), (ax0 - 6, ay0 + 6)], fill=pal[42] if (i % 2 == 0) else pal[46], outline=pal[79])
    dx0 = (wx + sx) // 2; dy0 = (wy + sy) // 2
    d.polygon([(dx0 - 6, dy0 - 3), (dx0 + 4, dy0 + 2), (dx0 + 4, dy0 - 11), (dx0 - 6, dy0 - 16)], fill=pal[36], outline=pal[79])
    mark_iso_coll(coll, 8, 2, 4, 2, 255, ox, oy)

    draw_iso_prism(d, 12, 9, 1, 1, 12, pal[33], pal[34], pal[36], pal[39], ox, oy)
    draw_iso_prism(d, 13, 10, 1, 1, 10, pal[33], pal[35], pal[37], pal[39], ox, oy)
    mark_iso_coll(coll, 12, 9, 2, 2, 255, ox, oy)

    for tu, tv in [(1, 6), (1, 9), (1, 12), (14, 4), (15, 7), (15, 11), (4, 1), (13, 2)]:
        tcx, tcy = iso_to_px(tu, tv, ox, oy)
        d.ellipse([tcx - 10, tcy - 2, tcx + 12, tcy + 8], fill=pal[6])
        d.rectangle([tcx - 3, tcy - 8, tcx + 3, tcy + 3], fill=pal[22], outline=pal[39])
        d.ellipse([tcx - 13, tcy - 24, tcx + 13, tcy - 4], fill=pal[11], outline=pal[8])
        d.ellipse([tcx - 10, tcy - 23, tcx + 8, tcy - 9], fill=pal[9])
        mark_iso_coll(coll, tu, tv, 1, 1, 255, ox, oy)

    save_bg_8bpp("bg_foosha", img, pal, allow_transparent=False, max_tiles=520)
    return pack_coll_64(coll)


def build_iso_shells_town(pal):
    pat = Image.new("RGB", (32, 16), pal[49])
    pd = ImageDraw.Draw(pat)
    # Smooth warm Mediterranean limestone ground (ZERO grid boxes or polka dots!)
    pd.point([(4, 3), (19, 11), (27, 4), (11, 13)], fill=pal[48])
    pd.point([(14, 6), (29, 12), (7, 10), (22, 2)], fill=pal[50])
    pd.line([(6, 4), (8, 4)], fill=pal[48]); pd.line([(21, 12), (23, 12)], fill=pal[50])

    img = Image.new("RGB", (512, 512), pal[49])
    for y in range(0, 512, 16):
        for x in range(0, 512, 32):
            img.paste(pat, (x, y))

    d = ImageDraw.Draw(img)
    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 48

    draw_iso_coast_water(d, 16, ox, oy, pal)

    for u in range(3, 15):
        for v in range(5, 16):
            cx, cy = iso_to_px(u, v, ox, oy)
            draw_iso_diamond(d, cx, cy, pal[48] if (7 <= u <= 10) else pal[49], edge=None)
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    q_l = iso_to_px(0, 16, ox, oy); q_r = iso_to_px(20, 16, ox, oy)
    d.polygon([q_l, q_r, (q_r[0], q_r[1] + 12), (q_l[0], q_l[1] + 12)], fill=pal[55], outline=pal[79])
    d.line([q_l, q_r], fill=pal[54], width=2)
    for u in range(1, 20):
        bx, by = iso_to_px(u, 16, ox, oy)
        d.line([(bx, by), (bx, by + 12)], fill=pal[57])

    for v in range(16, 21):
        for u in range(7, 10):
            cx, cy = iso_to_px(u, v, ox, oy)
            d.rectangle([cx - 12, cy + 2, cx - 8, cy + 12], fill=pal[38], outline=pal[39])
            draw_iso_diamond(d, cx, cy, pal[34], edge=pal[35], accent=pal[33])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)
    p_w = iso_to_px(7, 21, ox, oy); p_s = iso_to_px(10, 21, ox, oy); p_e = iso_to_px(10, 16, ox, oy)
    d.polygon([p_w, p_s, (p_s[0], p_s[1] + 6), (p_w[0], p_w[1] + 6)], fill=pal[36], outline=pal[39])
    d.polygon([p_s, p_e, (p_e[0], p_e[1] + 6), (p_s[0], p_s[1] + 6)], fill=pal[37], outline=pal[39])

    draw_iso_prism(d, 2, 2, 4, 2, 32, pal[54], pal[54], pal[56], pal[79], ox, oy)
    draw_iso_prism(d, 6, 2, 2, 2, 46, pal[54], pal[54], pal[56], pal[79], ox, oy)
    _, _, _, _, gsx, gsy, gwx, gwy = draw_iso_prism(d, 8, 2, 2, 2, 34, pal[61], pal[62], pal[63], pal[79], ox, oy)
    d.polygon([(gwx + 3, gwy - 2), (gsx - 3, gsy - 2), (gsx - 3, gsy - 24), (gwx + 3, gwy - 24)], fill=pal[63], outline=pal[79])
    for i in range(1, 5):
        bx = int(gwx + (gsx - gwx) * (i / 5.0)); by = int(gwy + (gsy - gwy) * (i / 5.0))
        d.line([(bx, by - 2), (bx, by - 24)], fill=pal[57], width=2)
    draw_iso_prism(d, 10, 2, 2, 2, 46, pal[54], pal[54], pal[56], pal[79], ox, oy)
    draw_iso_prism(d, 12, 2, 4, 2, 32, pal[54], pal[54], pal[56], pal[79], ox, oy)
    for tu in (6, 10):
        tx, ty = iso_to_px(tu + 1, 4, ox, oy)
        d.rectangle([tx - 6, ty - 34, tx + 4, ty - 18], fill=pal[61], outline=pal[63])
        d.ellipse([tx - 4, ty - 30, tx + 2, ty - 24], fill=pal[64])
        ftx, fty = iso_to_px(tu + 1, 3, ox, oy)
        d.line([(ftx, fty - 46), (ftx, fty - 58)], fill=pal[79], width=2)
        d.polygon([(ftx, fty - 58), (ftx + 12, fty - 54), (ftx, fty - 50)], fill=pal[61], outline=pal[79])
    mark_iso_coll(coll, 2, 2, 14, 2, 255, ox, oy)

    for hu, hv in [(3, 7), (12, 8)]:
        _, _, _, _, sx, sy, wx, wy = draw_iso_prism(d, hu, hv, 3, 2, 22, pal[61], pal[54], pal[56], pal[79], ox, oy, 12, pal[60], pal[63])
        draw_iso_wall_windows(d, wx, wy, sx, sy, 22, 2, pal)
        mark_iso_coll(coll, hu, hv, 3, 2, 255, ox, oy)

    draw_iso_prism(d, 4, 13, 1, 1, 11, pal[33], pal[34], pal[36], pal[39], ox, oy)
    draw_iso_prism(d, 12, 13, 1, 1, 11, pal[33], pal[34], pal[36], pal[39], ox, oy)
    mark_iso_coll(coll, 4, 13, 1, 1, 255, ox, oy)
    mark_iso_coll(coll, 12, 13, 1, 1, 255, ox, oy)

    save_bg_8bpp("bg_shells_town", img, pal, allow_transparent=False, max_tiles=520)
    return pack_coll_64(coll)


def build_iso_boss_arena(pal):
    pat = Image.new("RGB", (32, 16), pal[49])
    pd = ImageDraw.Draw(pat)
    # Smooth warm Mediterranean limestone ground (ZERO grid boxes or polka dots!)
    pd.point([(4, 3), (19, 11), (27, 4), (11, 13)], fill=pal[48])
    pd.point([(14, 6), (29, 12), (7, 10), (22, 2)], fill=pal[50])
    pd.line([(6, 4), (8, 4)], fill=pal[48]); pd.line([(21, 12), (23, 12)], fill=pal[50])

    img = Image.new("RGB", (512, 512), pal[49])
    for y in range(0, 512, 16):
        for x in range(0, 512, 32):
            img.paste(pat, (x, y))

    d = ImageDraw.Draw(img)
    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 64

    for u in range(3, 15):
        for v in range(3, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            is_ring = (u == 3 or u == 14 or v == 3 or v == 14)
            draw_iso_diamond(d, cx, cy, pal[50] if is_ring else pal[49], edge=None)
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    draw_iso_prism(d, 1, 1, 2, 2, 42, pal[61], pal[54], pal[56], pal[79], ox, oy)
    draw_iso_prism(d, 3, 1, 12, 2, 28, pal[54], pal[54], pal[56], pal[79], ox, oy)
    draw_iso_prism(d, 1, 3, 2, 12, 28, pal[54], pal[54], pal[56], pal[79], ox, oy)
    for bu in (6, 11):
        bx, by = iso_to_px(bu, 3, ox, oy)
        d.polygon([(bx - 8, by - 24), (bx + 8, by - 16), (bx + 8, by - 3), (bx - 8, by - 11)], fill=pal[61], outline=pal[63])
        d.ellipse([bx - 3, by - 17, bx + 3, by - 11], fill=pal[64])

    px, py = iso_to_px(5, 5, ox, oy)
    d.polygon([(px, py + 4), (px + 26, py + 12), (px + 30, py + 9), (px + 6, py + 1)], fill=pal[52])
    d.rectangle([px - 3, py - 24, px + 3, py + 4], fill=pal[35], outline=pal[39])
    d.rectangle([px - 14, py - 18, px + 14, py - 13], fill=pal[35], outline=pal[39])

    save_bg_8bpp("bg_shells", img, pal, allow_transparent=False, max_tiles=520)
    return pack_coll_64(coll)


def build_tps_sailing_bgs(pal):
    # 1. Sky & Horizon Layer (256x256, pans smoothly as you steer Left/Right in TPS!)
    sky = Image.new("RGB", (256, 256), pal[67])
    d = ImageDraw.Draw(sky)
    d.rectangle([0, 0, 255, 80], fill=pal[67])
    d.rectangle([0, 80, 255, 102], fill=pal[68])
    d.rectangle([0, 102, 255, 118], fill=pal[69])
    d.rectangle([0, 118, 255, 130], fill=pal[70])
    # TPS Ocean depth gradient beneath horizon (y=130..255)
    for y0, y1, ci in [(130, 144, 25), (144, 162, 26), (162, 186, 27), (186, 216, 28), (216, 255, 29)]:
        d.rectangle([0, y0, 255, y1], fill=pal[ci])
    d.line([(0, 130), (255, 130)], fill=pal[24])
    # Warm sun & distant clouds + horizon silhouettes
    d.ellipse([180, 56, 210, 86], fill=pal[66]); d.ellipse([184, 60, 206, 82], fill=pal[80])
    d.polygon([(8, 130), (38, 114), (74, 120), (104, 130)], fill=pal[74])
    d.polygon([(164, 130), (192, 118), (222, 130)], fill=pal[74])
    for cx, cy in ((46, 86), (138, 80), (222, 92)):
        d.ellipse([cx - 26, cy - 5, cx + 26, cy + 10], fill=pal[73])
        d.ellipse([cx - 24, cy - 9, cx + 24, cy + 6], fill=pal[72])
        d.ellipse([cx - 18, cy - 14, cx + 18, cy + 2], fill=pal[71])
    save_bg_8bpp("bg_sailing_sky", sky, pal, allow_transparent=False, max_tiles=360)

    # 2. Side-Scrolling Ocean Layer for Sea King Minigame (512x256, top transparent)
    sea = Image.new("RGB", (512, 256), TRANS_KEY)
    ds = ImageDraw.Draw(sea)
    for y0, y1, ci in [(132, 146, 26), (146, 166, 27), (166, 192, 28), (192, 224, 29), (224, 255, 30)]:
        ds.rectangle([0, y0, 511, y1], fill=pal[ci])
    ds.line([(0, 132), (511, 132)], fill=pal[24])
    for y, wlen, step in [(138, 10, 32), (154, 14, 32), (174, 20, 64), (198, 28, 64), (228, 36, 64)]:
        for x in range(0, 512, step):
            ox = (x + ((y // 8) % 2) * (step // 2)) % 512
            if ox + wlen < 512:
                ds.line([(ox, y), (ox + wlen, y)], fill=pal[25], width=2)
                ds.line([(ox + 2, y - 1), (ox + wlen - 3, y - 1)], fill=pal[23], width=1)
                ds.line([(ox + 3, y + 3), (ox + wlen, y + 3)], fill=pal[31], width=1)
    save_bg_8bpp("bg_sailing_sea", sea, pal, allow_transparent=True, max_tiles=360)


def write_collision_header(foosha_64, shells_town_64, shells_arena_64):
    os.makedirs(SRC_DIR, exist_ok=True)
    path = os.path.join(SRC_DIR, "world_maps.h")

    def fmt(name, rows):
        lines = [f"constexpr unsigned long long {name}[64] = {{"]
        for m in rows:
            lines.append(f"    0x{m:016X}ULL,")
        lines.append("};")
        return "\n".join(lines)

    header = "\n".join([
        "#ifndef WORLD_MAPS_H",
        "#define WORLD_MAPS_H",
        "",
        fmt("COLL_FOOSHA", foosha_64),
        "",
        fmt("COLL_SHELLS_TOWN", shells_town_64),
        "",
        fmt("COLL_SHELLS_ARENA", shells_arena_64),
        "",
        "inline bool map_point_walkable(const unsigned long long grid[64], int wx, int wy)",
        "{",
        "    int tx = (wx + 256) >> 3;",
        "    int ty = (wy + 256) >> 3;",
        "    if(tx < 0 || tx >= 64 || ty < 0 || ty >= 64) return false;",
        "    return ((grid[ty] >> tx) & 1ULL) == 0ULL;",
        "}",
        "",
        "inline bool map_box_walkable(const unsigned long long grid[64], int wx, int wy, int half_w, int half_h)",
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



# ==============================================================================
# 5. FULL ONE PIECE WORLD SEA CHART BG (256x256 bpp_8, toggled via SELECT at sea!)
#    - Exact linear projection matching (world_x: 0..4095, world_z: -1024..+1023)
#    - Shows: RED LINE walls, North & South CALM BELTS, 4 BLUES, PARADISE, NEW WORLD!
# ==============================================================================
def build_world_sea_chart_bg(pal):
    img = Image.new("RGB", (256, 256), pal[30])
    d = ImageDraw.Draw(img)

    # Outer dark pirate-navy border framing the visible 240x160 GBA screen (bx=8..247, by=48..207)
    d.rectangle([0, 0, 255, 255], fill=pal[63])

    # Top & Bottom HUD banner plates inside the chart screen
    def draw_plate(x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=pal[79])
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=pal[64])
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=pal[63])

    draw_plate(10, 49, 245, 70)
    draw_plate(10, 185, 245, 206)

    # Main Sea Chart Canvas: screen x=-104..+104 (bx=24..232), screen y=-52..+52 (by=76..180)
    mx0, my0, mx1, my1 = 20, 74, 236, 182
    d.rectangle([mx0 - 2, my0 - 2, mx1 + 2, my1 + 2], fill=pal[79])
    d.rectangle([mx0 - 1, my0 - 1, mx1 + 1, my1 + 1], fill=pal[64])

    # 1. Fill the 4 Blues (North/East/South/West)
    d.rectangle([mx0, my0, mx1, my1], fill=pal[27])          # East & South Blue bright azure
    d.rectangle([128, my0, mx1, my1], fill=pal[28])          # North & West Blue deeper sea

    # 2. Fill the Grand Line Equator Band (world_z = -250..+250 -> by = 115..141)
    d.rectangle([mx0, 115, 128, 141], fill=pal[26])          # Paradise (tropical turquoise-blue!)
    d.rectangle([128, 115, mx1, 141], fill=pal[29])          # New World (deep stormy indigo!)

    # 3. Fill the Two Calm Belts (world_z = -370..-250 -> by=109..115, +250..+370 -> by=141..147)
    for cy0, cy1 in ((109, 115), (141, 147)):
        d.rectangle([mx0, cy0, mx1, cy1], fill=pal[74])
        d.line([(mx0, cy0), (mx1, cy0)], fill=pal[24])
        d.line([(mx0, cy1), (mx1, cy1)], fill=pal[24])

    # Subtle cartography lat/long lines (8px aligned -> minimal VRAM tiles!)
    for gx in range(40, 232, 32):
        d.line([(gx, my0), (gx, my1)], fill=pal[28])
    d.line([(mx0, 128), (mx1, 128)], fill=pal[25])  # Equator line!

    # 4. Draw the Iconic Crimson RED LINE Continents (X=0 at left/right edges, X=2048 at center bx=128!)
    for rx0, rx1 in ((mx0, mx0 + 5), (124, 132), (mx1 - 5, mx1)):
        d.rectangle([rx0, my0, rx1, my1], fill=pal[42], outline=pal[79])
        d.line([(rx0 + 2, my0 + 1), (rx0 + 2, my1 - 1)], fill=pal[41])
        d.line([(rx1 - 1, my0 + 1), (rx1 - 1, my1 - 1)], fill=pal[44])

    # Mark Reverse Mountain Canal (bx=22, by=115) & Fish-Man Island Passage (bx=128, by=128) in gold!
    d.rectangle([mx0, 113, mx0 + 6, 118], fill=pal[64], outline=pal[79])
    d.rectangle([124, 125, 132, 131], fill=pal[64], outline=pal[79])

    save_bg_8bpp("bg_world_map", img, pal, allow_transparent=False, max_tiles=420)


def write_world_registry_header():
    """Generate src/world_registry.h containing the ENTIRE 4096x2048 One Piece Globe & 32 Islands!"""
    import math
    os.makedirs(SRC_DIR, exist_ok=True)
    path = os.path.join(SRC_DIR, "world_registry.h")

    # 256-entry fixed-point sine LUT (scaled by 256, 0..255 = 0..360 deg, 100% crash-proof!)
    sin_vals = [int(round(math.sin(i * 2.0 * math.pi / 256.0) * 256.0)) for i in range(256)]

    # Master One Piece Planet Registry (32 Iconic Islands & Passages!)
    # (name, region, arc, x, z, landmark_frame, live_town_id, is_passage)
    # landmark_frame: 0=MarineGate, 2=FooshaWindmill, 3=RedLine, 4=Wano, 5=GrandLineIsland
    # live_town_id: 1=Foosha Village, 2=Shells Town, 10=Reverse Mtn Passage, 11=Fish-Man Passage, 0=Preview
    islands = [
        # --- EAST BLUE (X: 80..1970, Z: -960..-390) ---
        ("FOOSHA VILLAGE",  "EAST BLUE",  "CH.1 ROMANCE DAWN",   320, -760, 2,  1, 0),
        ("ALVIDA'S SHIP",   "EAST BLUE",  "CH.1 COBY RESCUE",    540, -710, 5,  0, 0),
        ("SHELLS TOWN",     "EAST BLUE",  "CH.1 MORGAN & ZORO",  780, -640, 0,  2, 0),
        ("ORANGE TOWN",     "EAST BLUE",  "CH.2 BUGGY ARC",     1020, -690, 2,  0, 0),
        ("SYRUP VILLAGE",   "EAST BLUE",  "CH.2 USOPP & KURO",  1260, -580, 2,  0, 0),
        ("BARATIE",         "EAST BLUE",  "CH.2 SANJI & KRIEG", 1480, -660, 5,  0, 0),
        ("ARLONG PARK",     "EAST BLUE",  "CH.3 NAMI'S ARC",    1680, -540, 0,  0, 0),
        ("LOGUETOWN",       "EAST BLUE",  "CH.3 GOLD ROGER",    1860, -450, 0,  0, 0),
        ("REVERSE MTN",     "RED LINE",   "GATE TO PARADISE",    105, -405, 3, 10, 1),
        # --- GRAND LINE: PARADISE (X: 80..1970, Z: -230..+230) ---
        ("TWIN CAPE",       "PARADISE",   "CH.4 LABOON GATE",    160,    0, 5, 10, 1),
        ("WHISKY PEAK",     "PARADISE",   "CH.4 BAROQUE WKS",    360,  -75, 5,  0, 0),
        ("LITTLE GARDEN",   "PARADISE",   "CH.4 GIANTS ISLE",    560,   85, 5,  0, 0),
        ("DRUM ISLAND",     "PARADISE",   "CH.4 CHOPPER ARC",    760,  -95, 5,  0, 0),
        ("ALABASTA",        "PARADISE",   "CH.5 CROCODILE",      980,   45, 5,  0, 0),
        ("JAYA / SKYPIEA",  "PARADISE",   "CH.6 ENEL SKY ARC",  1180,  -55, 5,  0, 0),
        ("WATER 7",         "PARADISE",   "CH.7 FRANKY ARC",    1420,  -20, 0,  0, 0),
        ("ENIES LOBBY",     "PARADISE",   "CH.7 CP9 ROB LUCCI", 1560,  125, 0,  0, 0),
        ("THRILLER BARK",   "FLORIAN",    "CH.8 BROOK & MORIA", 1720,  -90, 5,  0, 0),
        ("SABAODY ARCH.",   "PARADISE",   "CH.9 DIVE TO NW",    1880,   10, 5, 11, 1),
        ("MARINEFORD HQ",   "PARADISE",   "CH.9 SUMMIT WAR",    1940,  120, 0,  0, 0),
        # --- CALM BELT SPECIAL ISLANDS ---
        ("AMAZON LILY",     "CALM BELT",  "CH.9 BOA HANCOCK",   1780,  310, 5,  0, 0),
        ("IMPEL DOWN",      "CALM BELT",  "CH.9 GREAT PRISON",  1920,  305, 0,  0, 0),
        # --- GRAND LINE: NEW WORLD (X: 2120..4020, Z: -230..+230) ---
        ("FISH-MAN PORT",   "NEW WORLD",  "GATE TO PARADISE",   2180,    0, 5, 11, 1),
        ("PUNK HAZARD",     "NEW WORLD",  "POST-SKIP ICE/FIRE", 2400,  -65, 5,  0, 0),
        ("DRESSROSA",       "NEW WORLD",  "DOFLAMINGO ARC",     2680,   55, 0,  0, 0),
        ("ZOU",             "NEW WORLD",  "MINK TRIBE ISLE",    2980,  -85, 5,  0, 0),
        ("WHOLE CAKE IS.",  "NEW WORLD",  "BIG MOM / KATAKURI", 3260,   75, 0,  0, 0),
        ("WANO COUNTRY",    "NEW WORLD",  "KAIDO (ONIGASHIMA)", 3580,  -30, 4,  0, 0),
        ("ELBAF",           "NEW WORLD",  "WARLAND OF GIANTS",  3860,   45, 5,  0, 0),
        # --- NORTH, SOUTH & WEST BLUES ---
        ("LVNEEL KINGDOM",  "NORTH BLUE", "NOLAND'S HOMELAND",  2920, -720, 2,  0, 0),
        ("BATERILLA",       "SOUTH BLUE", "ACE'S BIRTHPLACE",   1020,  710, 2,  0, 0),
        ("OHARA RUINS",     "WEST BLUE",  "ROBIN'S HOMELAND",   3040,  720, 5,  0, 0),
    ]

    lines = [
        "#ifndef WORLD_REGISTRY_H",
        "#define WORLD_REGISTRY_H",
        "",
        "// Auto-generated Master 4096x2048 Wrapping One Piece World Map Registry",
        "constexpr int WORLD_W = 4096;",
        "constexpr int WORLD_Z_MIN = -980;",
        "constexpr int WORLD_Z_MAX = 980;",
        "constexpr int ISLAND_COUNT = " + str(len(islands)) + ";",
        "",
        "struct IslandNode",
        "{",
        "    const char* name;",
        "    const char* region;",
        "    const char* arc;",
        "    int x;",
        "    int z;",
        "    int landmark_frame; // 0=Marine, 2=Foosha, 3=RedLine, 4=Wano, 5=GrandLine",
        "    int town_id;        // 1=Foosha, 2=Shells, 10=ReverseMtn, 11=FishMan, 0=Preview",
        "    bool is_passage;",
        "};",
        "",
        "constexpr IslandNode WORLD_ISLANDS[ISLAND_COUNT] = {",
    ]
    for name, reg, arc, ix, iz, lf, tid, isp in islands:
        lines.append(f'    {{"{name}", "{reg}", "{arc}", {ix}, {iz}, {lf}, {tid}, {"true" if isp else "false"}}},')
    lines += [
        "};",
        "",
        "// 256-step fixed-point sine LUT (scaled by 256, 0=North, 64=East, 128=South, 192=West)",
        "constexpr int TRIG_SIN[256] = {",
    ]
    for r in range(0, 256, 16):
        lines.append("    " + ", ".join(f"{v:4d}" for v in sin_vals[r:r + 16]) + ",")
    lines += [
        "};",
        "",
        "inline int lut_sin(int a) { return TRIG_SIN[a & 255]; }",
        "inline int lut_cos(int a) { return TRIG_SIN[(a + 64) & 255]; }",
        "",
        "inline int wrap_world_x(int x)",
        "{",
        "    int r = x & 4095;",
        "    return r;",
        "}",
        "",
        "inline int wrap_dx(int from_x, int to_x)",
        "{",
        "    int d = (to_x - from_x) & 4095;",
        "    if(d >= 2048) d -= 4096;",
        "    return d;",
        "}",
        "",
        "// Red Line Crimson Continents at X=0 (+-55) and X=2048 (+-55)",
        "inline bool is_red_line(int x)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(wx < 55 || wx > 4041) return true;",
        "    if(wx > 1993 && wx < 2103) return true;",
        "    return false;",
        "}",
        "",
        "// Distance signed along X to nearest Red Line meridian (X=0 or X=2048)",
        "inline int nearest_red_line_dx(int x)",
        "{",
        "    int d0 = wrap_dx(x, 0);",
        "    int d1 = wrap_dx(x, 2048);",
        "    int a0 = (d0 < 0) ? -d0 : d0;",
        "    int a1 = (d1 < 0) ? -d1 : d1;",
        "    return (a0 <= a1) ? d0 : d1;",
        "}",
        "",
        "// North & South Calm Belts flanking the Grand Line",
        "inline bool is_calm_belt(int z)",
        "{",
        "    return (z >= -370 && z <= -250) || (z >= 250 && z <= 370);",
        "}",
        "",
        "inline const char* get_sea_region_name(int x, int z)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(is_calm_belt(z)) return \"CALM BELT\";",
        "    if(z < -370) return (wx < 2048) ? \"EAST BLUE\" : \"NORTH BLUE\";",
        "    if(z > 370) return (wx < 2048) ? \"SOUTH BLUE\" : \"WEST BLUE\";",
        "    if(wx >= 1630 && wx <= 1810 && z >= -160 && z <= -20) return \"FLORIAN TRI.\";",
        "    return (wx < 2048) ? \"PARADISE\" : \"NEW WORLD\";",
        "}",
        "",
        "inline int get_sea_region_id(int x, int z)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(is_calm_belt(z)) return 1; // Calm Belt",
        "    if(z < -370 || z > 370) return 0; // Four Blues",
        "    if(wx >= 1630 && wx <= 1810 && z >= -160 && z <= -20) return 3; // Florian Triangle",
        "    return (wx < 2048) ? 2 : 4; // 2=Paradise, 4=New World",
        "}",
        "",
        "#endif",
        "",
    ]

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"[OK]   Generated {path} ({len(islands)} One Piece islands, Red Line + Calm Belt math!)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    all_16 = [(r, c) for r in range(4) for c in range(4)]
    walk_12 = [(r, c) for r in range(3) for c in range(4)]

    # 1. Core Sprites - NOTE: boat_battle & boat_tps are now FULL 64x64 so Luffy scales naturally!
    process_sprite_cells("luffy_walk", 32, 32, walk_12, ["luffy_walk", "walk", "1797044224642"], (220, 48, 48))
    process_sprite_cells("luffy_combat_side", 32, 32, all_16, ["luffy_combat_side", "combat_side", "wa0000", "side"], (220, 64, 48), clean_sparkle=True)
    process_sprite_cells("luffy_combat_ud", 32, 32, all_16, ["luffy_combat_ud", "combat_ud", "4dir", "up_down", "ud"], (240, 120, 48), clean_sparkle=True)
    process_sprite_cells("morgan_boss", 64, 64, all_16, ["morgan_boss", "morgan", "1797044286847"], (232, 232, 240), clean_sparkle=True)
    process_sprite_cells("boat_props", 32, 32, all_16, ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=True, strip_floor_shadow=False, anchor_bottom=False, uniform_scale=False)
    # Full 64x64 Side-View Battle Boat (Row 1 of boat_props - 2x bigger than old 64x32!)
    process_sprite_cells("boat_battle", 64, 64, [(1, 0), (1, 1), (1, 2), (1, 3)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False, anchor_bottom=True)
    # Full 64x64 3rd-Person (TPS) Behind-the-Boat Dinghy (Row 0 Col 1 = sailing away toward horizon!)
    process_sprite_cells("boat_tps", 64, 64, [(0, 1), (0, 0)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False, anchor_bottom=False)
    process_giant_sea_king_128(["sea_king", "seaking", "lord", "monster"])

    # 2. Split Foosha NPCs & Portraits (Dedicated 15-color natural palette per character)
    npc_kw = ["foosha_npcs", "foosha", "npc", "makino"]
    process_sprite_cells("npc_makino",  32, 32, [(0, 0), (0, 1), (0, 2), (0, 3)], npc_kw, (72, 168, 84))
    process_sprite_cells("npc_woop",    32, 32, [(1, 0), (1, 1), (1, 2), (1, 3)], npc_kw, (148, 104, 68))
    process_sprite_cells("npc_dadan",   32, 32, [(2, 0), (2, 1), (2, 2), (2, 3)], npc_kw, (216, 112, 56))
    process_sprite_cells("port_luffy",  32, 32, [(3, 0)], npc_kw, (220, 60, 48),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_makino", 32, 32, [(3, 1)], npc_kw, (72, 168, 84),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_woop",   32, 32, [(3, 2)], npc_kw, (148, 104, 68), strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_dadan",  32, 32, [(3, 3)], npc_kw, (216, 112, 56), strip_floor_shadow=False, anchor_bottom=False)

    # 3. Hardware BG UI Layers + Dynamic VFX + Approaching TPS Port Landmarks
    generate_bg_ui_layers()
    generate_ui_fx_sheet()
    generate_port_landmarks()

    # 4. Isometric 2.5D Worlds + TPS Sailing Ocean
    iso_pal = make_iso_palette()
    foosha_coll = build_iso_foosha(iso_pal)
    shells_town_coll = build_iso_shells_town(iso_pal)
    shells_arena_coll = build_iso_boss_arena(iso_pal)
    write_collision_header(foosha_coll, shells_town_coll, shells_arena_coll)
    build_tps_sailing_bgs(iso_pal)
    build_world_sea_chart_bg(iso_pal)
    write_world_registry_header()
    print("[DONE] TPS Sailing + Isometric 2.5D + Rebalanced Boss Assets generated!")


if __name__ == "__main__":
    main()
