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

    # Frame 0: ICONIC SHELLS TOWN FROM FAR SEA (Huge Spiral Blue Conical Towers + Tiered Fortress + Colorful Hillside Town!)
    # Flagpole atop central Marine spiral tower
    d.line([(32, 0), (32, 9)], fill=pal[15])
    d.polygon([(32, 1), (41, 3), (32, 6)], fill=pal[1], outline=pal[15])
    # Central Giant Conical Spiral-Striped Blue Marine Tower (from anime/voxel refs!)
    d.polygon([(22, 34), (26, 8), (38, 8), (42, 34)], fill=pal[5], outline=pal[15])
    d.line([(25, 14), (39, 10)], fill=pal[14], width=2)
    d.line([(24, 22), (40, 17)], fill=pal[14], width=2)
    d.line([(23, 30), (41, 25)], fill=pal[14], width=2)
    # Right secondary spiral blue tower
    d.polygon([(40, 34), (43, 16), (51, 16), (54, 34)], fill=pal[5], outline=pal[15])
    d.line([(42, 22), (52, 19)], fill=pal[14], width=1)
    d.line([(41, 29), (53, 26)], fill=pal[14], width=1)
    # Left white barracks + smaller left blue spiral tower
    d.rectangle([12, 22, 22, 34], fill=pal[1], outline=pal[15])
    d.rectangle([11, 20, 23, 23], fill=pal[6], outline=pal[15])
    d.polygon([(6, 38), (9, 27), (15, 27), (18, 38)], fill=pal[5], outline=pal[15])
    # Tiered Cream/Sandstone Fortress Wall across mid-island
    d.rectangle([6, 33, 58, 43], fill=pal[2], outline=pal[15])
    d.rectangle([12, 30, 52, 35], fill=pal[1], outline=pal[15])
    # Lush Green Hillside & Colorful Town Roofs tumbling down to the Harbor!
    d.polygon([(2, 57), (8, 40), (56, 40), (62, 57)], fill=pal[12], outline=pal[13])
    for hx, hy, rc in [(10, 46, 11), (19, 44, 7), (28, 47, 11), (37, 45, 5), (46, 47, 8), (15, 51, 5), (32, 51, 7), (43, 51, 11)]:
        d.rectangle([hx, hy + 2, hx + 6, hy + 6], fill=pal[1], outline=pal[15])
        d.polygon([(hx - 1, hy + 2), (hx + 3, hy - 1), (hx + 7, hy + 2)], fill=pal[rc], outline=pal[15])
    # Coastal cliffs + sparkling harbor surf
    d.rectangle([4, 56, 60, 59], fill=pal[8], outline=pal[15])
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

    # Frame 3: REVERSE MOUNTAIN GRAND LINE CANAL ENTRANCE (Twin Gold/Crimson Pillar Arch + Climbing Waterfall!)
    yo = 192
    d.polygon([(2, yo + 58), (12, yo + 12), (24, yo + 12), (26, yo + 58)], fill=pal[11], outline=pal[15])
    d.polygon([(38, yo + 58), (40, yo + 12), (52, yo + 12), (62, yo + 58)], fill=pal[11], outline=pal[15])
    # Climbing ocean current surging UP Reverse Mountain!
    d.polygon([(24, yo + 58), (27, yo + 14), (37, yo + 14), (40, yo + 58)], fill=pal[5], outline=pal[15])
    d.line([(30, yo + 18), (29, yo + 56)], fill=pal[14], width=2)
    d.line([(34, yo + 18), (35, yo + 56)], fill=pal[1], width=1)
    # Ornate Golden Grand Line Gateway Arch & Lighthouse Pillars
    d.rectangle([14, yo + 8, 50, yo + 15], fill=pal[7], outline=pal[15])
    d.rectangle([16, yo + 10, 48, yo + 13], fill=pal[1], outline=pal[15])
    d.rectangle([16, yo + 15, 22, yo + 56], fill=pal[1], outline=pal[15])
    d.rectangle([42, yo + 15, 48, yo + 56], fill=pal[1], outline=pal[15])
    d.rectangle([2, yo + 57, 62, yo + 61], fill=pal[14])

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

def generate_shells_sea_128():
    """Panoramic 128x64 Anime Shells Town from the Sea (matches One Piece anime ref 100%!)
    Sliced into 2 seamless 64x64 sprites (shells_sea_l + shells_sea_r) sharing one 15-color palette."""
    pal = [
        TRANS_KEY,       # 0 transparent
        (246, 248, 250), # 1 sunlit white Marine HQ / flag
        (224, 222, 204), # 2 sunlit pale cream fortress terrace
        (194, 194, 174), # 3 mid stone terrace
        (152, 158, 146), # 4 shaded terrace / cliff shadow
        (132, 186, 224), # 5 bright cyan-blue spiral shell highlight
        (82, 142, 198),  # 6 mid blue conical shell tower
        (46, 94, 154),   # 7 deep navy spiral shell groove
        (108, 176, 84),  # 8 sunlit lush coastal foliage
        (64, 134, 62),   # 9 mid green forest canopy
        (36, 86, 48),    # 10 deep forest shadow
        (206, 76, 54),   # 11 warm town roof / terracotta accent
        (178, 138, 86),  # 12 coastal rock cliff / quay
        (168, 228, 248), # 13 sparkling sea surf foam
        (84, 96, 114),   # 14 HQ windows / slate shade
        (28, 30, 42),    # 15 crisp pixel-art outline
    ]

    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # 1. Tall Marine Flagpole atop the Giant Central Spiral Tower (y=0..10)
    d.line([(68, 1), (68, 12)], fill=pal[15], width=1)
    d.polygon([(68, 1), (78, 3), (76, 6), (68, 6)], fill=pal[1], outline=pal[15])
    d.point([(71, 3), (72, 4)], fill=pal[7])

    # 2. GIANT CENTRAL SPIRAL BLUE CONICAL TOWER (x=54..78, y=10..38) + TWIN RIGHT TOWER (x=74..92, y=17..38)
    # Main tower body
    d.polygon([(53, 38), (60, 10), (74, 10), (79, 38)], fill=pal[6], outline=pal[15])
    d.polygon([(68, 10), (74, 10), (79, 38), (71, 38)], fill=pal[7])  # Right 3D shading
    # Iconic diagonal spiral shell grooves wrapping around the massive blue cone!
    for sy in (14, 20, 26, 32):
        d.line([(59 - (sy - 10) // 4, sy + 2), (74 + (sy - 10) // 5, sy - 3)], fill=pal[7], width=2)
        d.line([(59 - (sy - 10) // 4, sy), (73 + (sy - 10) // 5, sy - 5)], fill=pal[5], width=2)

    # Twin Secondary Blue Conical Tower nestled directly to the right!
    d.polygon([(74, 38), (77, 17), (87, 17), (92, 38)], fill=pal[6], outline=pal[15])
    d.polygon([(83, 17), (87, 17), (92, 38), (85, 38)], fill=pal[7])
    for sy in (21, 27, 33):
        d.line([(76, sy + 1), (89, sy - 2)], fill=pal[7], width=2)
        d.line([(76, sy - 1), (88, sy - 4)], fill=pal[5], width=1)

    # Far-right smaller peeking blue spire shoulder
    d.polygon([(89, 38), (91, 26), (96, 28), (98, 38)], fill=pal[6], outline=pal[15])

    # 3. UPPER-LEFT MULTI-STORY WHITE MARINE HQ BARRACKS (x=22..56, y=20..36)
    d.rectangle([42, 20, 56, 35], fill=pal[1], outline=pal[15])
    d.rectangle([24, 24, 43, 36], fill=pal[1], outline=pal[15])
    d.rectangle([16, 30, 26, 38], fill=pal[2], outline=pal[15])
    # Neat rows of dark Marine HQ windows
    for wx in range(26, 41, 3):
        d.point([(wx, 27), (wx, 30), (wx, 33)], fill=pal[14])
    for wx in range(44, 54, 3):
        d.point([(wx, 23), (wx, 26), (wx, 29)], fill=pal[14])

    # 4. STEPPED TIERED PALE-CREAM CITADEL FORTRESS TERRACES (Exact Pic 4 silhouette!)
    # Tier 1 (Highest terrace beneath towers)
    d.rectangle([28, 34, 102, 41], fill=pal[2], outline=pal[15])
    d.rectangle([78, 35, 101, 40], fill=pal[3])
    # Tier 2 (Wide middle fortress terrace)
    d.rectangle([14, 40, 112, 48], fill=pal[2], outline=pal[15])
    d.rectangle([82, 41, 111, 47], fill=pal[3])
    # Tier 3 (Lower wide fortified wall & right bastion)
    d.rectangle([8, 46, 118, 55], fill=pal[3], outline=pal[15])
    d.rectangle([10, 47, 76, 52], fill=pal[2])
    # Architectural terrace buttress lines & tiny town windows/roofs on ledges
    for bx in (24, 40, 60, 84, 100):
        d.line([(bx, 40), (bx, 54)], fill=pal[4])
    for hx, hy in [(32, 37), (46, 37), (22, 43), (50, 43), (70, 43), (92, 43), (104, 49)]:
        d.rectangle([hx, hy, hx + 4, hy + 2], fill=pal[11])

    # 5. LUSH GREEN FORESTED BASE & SMALL FLANKING BLUE SHELL ROCKS (Exact Pic 4 foreground!)
    # Forest canopy blobs sweeping across the lower island
    canopies = [
        (12, 54, 8, 5), (24, 53, 10, 6), (38, 52, 11, 7), (52, 53, 10, 6),
        (68, 54, 9, 5), (84, 53, 11, 6), (98, 52, 10, 6), (112, 53, 8, 5),
        (20, 48, 7, 4), (92, 47, 8, 5), (106, 48, 7, 5)
    ]
    for cx, cy, rx, ry in canopies:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=pal[10])
        d.ellipse([cx - rx + 1, cy - ry, cx + rx - 2, cy + ry - 1], fill=pal[9])
        d.ellipse([cx - rx + 2, cy - ry, cx + rx - 4, cy + ry - 3], fill=pal[8])

    # 3 Small Iconic Blue Spiral Rock Peaks at base (left, lower-center, far-right - exact Pic 4!)
    for sx, sy, sw, sh in [(18, 52, 5, 9), (62, 55, 6, 11), (116, 56, 6, 10)]:
        d.polygon([(sx - sw, sy), (sx - sw // 2, sy - sh), (sx + sw // 2, sy - sh), (sx + sw, sy)], fill=pal[6], outline=pal[15])
        d.line([(sx - sw + 1, sy - sh // 2), (sx + sw - 1, sy - sh // 2 - 2)], fill=pal[5])

    # Tiny harbor quay buildings & coastal rock base + sparkling waterline surf!
    for qx in (30, 42, 74, 86, 98):
        d.rectangle([qx, 54, qx + 5, 58], fill=pal[1], outline=pal[15])
        d.line([(qx, 54), (qx + 5, 54)], fill=pal[11])
    d.rectangle([6, 58, 122, 60], fill=pal[12], outline=pal[15])
    d.rectangle([2, 60, 126, 62], fill=pal[13])
    d.line([(8, 60), (120, 60)], fill=pal[1])

    c2i = {c: i for i, c in enumerate(pal)}
    px = img.load()
    for qname, x_off in (("shells_sea_l", 0), ("shells_sea_r", 64)):
        indices = [c2i[px[x_off + x, y]] for y in range(64) for x in range(64)]
        write_bmp_4bpp(os.path.join(OUT_DIR, f"{qname}.bmp"), indices, 64, 64, pal)
        with open(os.path.join(OUT_DIR, f"{qname}.json"), "w", encoding="utf-8") as jf:
            json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)
    print("[OK]   Generated 128x64 Panoramic Anime Shells Town Sea View (shells_sea_l + shells_sea_r)")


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
        # 81..88: Shells Town Iconic Spiral Blue Towers + Colorful Village Roofs + Red Line Rocks
        (44, 168, 224),  (24, 118, 184),  (18, 86, 148),   # 81..83 spiral cyan-blue shell towers
        (146, 74, 186),  (108, 48, 146),                   # 84..85 purple Marine roofs
        (50, 178, 158),  (236, 136, 52),  (164, 56, 40),   # 86 teal roof, 87 orange roof, 88 deep red rock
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
    """FULL 1024x1024 POKEMON-STYLE EXPLORABLE SHELLS TOWN (Exact Faithful Replica of Reference Map Pic 5!)
    64x64 Metatile Grid (16x16 px per tile = 1024x1024 px, Butano Big Regular BG, < 410 tiles!)
    """
    GW, GH = 64, 64
    img = Image.new("RGB", (GW * 16, GH * 16), pal[25])
    d = ImageDraw.Draw(img)
    coll = Image.new("L", (128, 128), 255)
    cd = ImageDraw.Draw(coll)

    def make_tile(bg_c):
        t = Image.new("RGB", (16, 16), bg_c)
        return t, ImageDraw.Draw(t)

    # 1. Tropical Turquoise Harbor Sea
    t_sea, td = make_tile(pal[25])
    td.line([(2, 5), (7, 5)], fill=pal[32]); td.line([(3, 4), (6, 4)], fill=pal[24])
    td.line([(9, 12), (14, 12)], fill=pal[26]); td.line([(10, 11), (13, 11)], fill=pal[32])

    # 2. Lush Sunlit Island Grass (gridless!)
    t_grass, td = make_tile(pal[2])
    td.point([(3, 4), (11, 11)], fill=pal[1])
    td.line([(6, 9), (7, 7)], fill=pal[4]); td.line([(13, 4), (14, 2)], fill=pal[4])

    # 3. Warm Cobblestone Lower Town Street
    t_road, td = make_tile(pal[48])
    td.rectangle([1, 1, 7, 6], fill=pal[47], outline=pal[50])
    td.rectangle([8, 1, 14, 6], fill=pal[48], outline=pal[50])
    td.rectangle([0, 8, 4, 14], fill=pal[48], outline=pal[50])
    td.rectangle([5, 8, 12, 14], fill=pal[47], outline=pal[50])
    td.rectangle([13, 8, 15, 14], fill=pal[48], outline=pal[50])

    # 4. Smooth Sunlit Upper Marine Base Plateau Stone (ZERO grid lines!)
    t_plaza, td = make_tile(pal[46])
    td.point([(3, 3), (12, 6), (7, 13)], fill=pal[47])
    td.point([(10, 2), (4, 11)], fill=pal[48])

    # 5. Sandy Execution Yard Dirt (Zoro's Courtyard!)
    t_sand, td = make_tile(pal[15])
    td.point([(3, 3), (12, 6), (7, 12)], fill=pal[14])
    td.point([(5, 9), (13, 13), (2, 14)], fill=pal[17])

    # 6. Coastal Rocky Cliffs overlooking the Turquoise Sea
    t_cliff, td = make_tile(pal[16])
    td.rectangle([0, 0, 15, 3], fill=pal[14])
    td.rectangle([0, 4, 15, 11], fill=pal[16])
    td.rectangle([0, 12, 15, 14], fill=pal[19])
    td.line([(0, 15), (15, 15)], fill=pal[24])
    td.line([(5, 3), (5, 13)], fill=pal[18]); td.line([(11, 4), (11, 14)], fill=pal[18])

    # 7. Dense Overlapping Pokemon Forest Canopy Block (32x32 -> lush continuous woods, NOT sparse dots!)
    t_forest32 = Image.new("RGB", (32, 32), pal[5])
    fd = ImageDraw.Draw(t_forest32)
    for cx, cy in [(8, 9), (24, 9), (16, 15), (7, 23), (24, 23)]:
        fd.ellipse([cx - 9, cy - 8, cx + 9, cy + 8], fill=pal[7])
        fd.ellipse([cx - 8, cy - 8, cx + 7, cy + 6], fill=pal[11])
        fd.ellipse([cx - 6, cy - 7, cx + 5, cy + 3], fill=pal[9])
        fd.ellipse([cx - 4, cy - 6, cx + 2, cy - 1], fill=pal[1])

    # Single Standalone Town Park Tree (16x16 on grass)
    t_tree, td = make_tile(pal[2])
    td.ellipse([1, 9, 14, 15], fill=pal[6])
    td.rectangle([6, 9, 9, 14], fill=pal[22], outline=pal[39])
    td.ellipse([0, 0, 15, 12], fill=pal[11], outline=pal[7])
    td.ellipse([2, 1, 13, 9], fill=pal[9])
    td.ellipse([4, 2, 10, 6], fill=pal[1])

    # Flower Patch tile (adds vibrant Pokemon town charm!)
    t_flower, td = make_tile(pal[2])
    td.point([(3, 4), (4, 4), (11, 10), (12, 10)], fill=pal[78])
    td.point([(9, 4), (10, 4), (4, 12), (5, 12)], fill=pal[77])

    # 8. Terracotta Fortress Retaining Wall + Grand Stone Stairs + Wooden Harbor Pier
    t_wall, td = make_tile(pal[35])
    td.rectangle([0, 0, 15, 3], fill=pal[33], outline=pal[39])
    td.rectangle([0, 4, 15, 15], fill=pal[34], outline=pal[39])
    td.line([(0, 9), (15, 9)], fill=pal[37])
    td.line([(5, 4), (5, 9)], fill=pal[37]); td.line([(11, 4), (11, 9)], fill=pal[37])
    td.line([(8, 9), (8, 15)], fill=pal[37])

    t_stair, td = make_tile(pal[47])
    for sy in (0, 4, 8, 12):
        td.rectangle([0, sy, 15, sy + 2], fill=pal[46])
        td.line([(0, sy + 3), (15, sy + 3)], fill=pal[51])
    td.line([(0, 0), (0, 15)], fill=pal[36], width=2)
    td.line([(15, 0), (15, 15)], fill=pal[36], width=2)

    t_pier, td = make_tile(pal[34])
    for sy in (0, 4, 8, 12):
        td.rectangle([0, sy, 15, sy + 3], fill=pal[34], outline=pal[37])
    td.line([(2, 0), (2, 15)], fill=pal[38]); td.line([(13, 0), (13, 15)], fill=pal[38])

    # Market Crate / Barrel Props (16x16 on road)
    t_crates, td = make_tile(pal[48])
    td.rectangle([1, 5, 8, 13], fill=pal[34], outline=pal[39])
    td.line([(2, 6), (7, 12)], fill=pal[37]); td.line([(7, 6), (2, 12)], fill=pal[37])
    td.rectangle([9, 7, 14, 14], fill=pal[35], outline=pal[39])
    td.line([(9, 10), (14, 10)], fill=pal[38])

    # 9. Crisp 32x32 Lower Town Houses (matching exact grass background -> ZERO gray corner halo!)
    def make_town_house_32(roof_top, roof_mid, roof_dark, bg_c, awning_c=None):
        h = Image.new("RGB", (32, 32), bg_c)
        hd = ImageDraw.Draw(h)
        hd.rectangle([3, 28, 29, 31], fill=pal[6] if bg_c == pal[2] else pal[51])
        hd.polygon([(2, 14), (7, 2), (24, 2), (29, 14)], fill=roof_mid, outline=pal[79])
        hd.polygon([(7, 2), (24, 2), (22, 8), (9, 8)], fill=roof_top)
        hd.rectangle([2, 13, 29, 16], fill=roof_dark, outline=pal[79])
        hd.rectangle([3, 16, 28, 28], fill=pal[46], outline=pal[79])
        hd.rectangle([24, 16, 28, 28], fill=pal[48], outline=pal[79])
        hd.rectangle([13, 20, 18, 28], fill=pal[36], outline=pal[79])
        hd.point([(17, 24)], fill=pal[64])
        for wx in (6, 20):
            hd.rectangle([wx, 19, wx + 4, 24], fill=pal[75], outline=pal[79])
            hd.line([(wx + 1, 20), (wx + 3, 20)], fill=pal[71])
        if awning_c is not None:
            for ax in range(4, 28, 4):
                hd.rectangle([ax, 16, ax + 3, 18], fill=awning_c if ((ax // 4) % 2 == 0) else pal[46])
        return h

    h_red_g    = make_town_house_32(pal[41], pal[42], pal[44], pal[2])
    h_orange_g = make_town_house_32(pal[87], pal[87], pal[35], pal[2])
    h_teal_g   = make_town_house_32(pal[86], pal[86], pal[74], pal[2])
    h_tavern_g = make_town_house_32(pal[64], pal[65], pal[35], pal[2], awning_c=pal[42])  # Food Foo / Rika's Tavern!
    h_red_r    = make_town_house_32(pal[41], pal[42], pal[44], pal[48])
    h_teal_r   = make_town_house_32(pal[86], pal[86], pal[74], pal[48])

    # 10. TALL MULTI-STORY 48x48 MARINE BASE HQ BARRACKS (Exact Pic 5 Upper-Left Plateau Buildings!)
    #     White 2-story fortress blocks with purple, navy-blue, yellow, and orange flat/pitched roofs!
    def make_marine_hq_48(roof_hi, roof_sh):
        b = Image.new("RGB", (48, 48), pal[46])
        bd = ImageDraw.Draw(b)
        bd.rectangle([3, 44, 45, 47], fill=pal[51])
        # Roof parapet
        bd.rectangle([2, 2, 45, 13], fill=roof_hi, outline=pal[79])
        bd.rectangle([4, 4, 43, 10], fill=roof_sh)
        bd.rectangle([2, 12, 45, 15], fill=pal[55], outline=pal[79])
        # Tall 2-story white fortress facade (identical across all barracks -> huge tile deduplication!)
        bd.rectangle([3, 15, 44, 44], fill=pal[54], outline=pal[79])
        bd.rectangle([38, 15, 44, 44], fill=pal[56], outline=pal[79])
        bd.line([(3, 29), (44, 29)], fill=pal[56])
        # Neat 2-story Marine HQ window rows + grand double doors
        for wy in (19, 32):
            for wx in (7, 15, 23, 31):
                if wy == 32 and (wx == 15 or wx == 23):
                    continue
                bd.rectangle([wx, wy, wx + 4, wy + 6], fill=pal[62], outline=pal[79])
                bd.line([(wx + 1, wy + 1), (wx + 3, wy + 1)], fill=pal[75])
        bd.rectangle([18, 33, 28, 44], fill=pal[63], outline=pal[79])
        bd.line([(23, 33), (23, 44)], fill=pal[57])
        return b

    hq_purple = make_marine_hq_48(pal[84], pal[85])
    hq_navy   = make_marine_hq_48(pal[60], pal[62])
    hq_yellow = make_marine_hq_48(pal[64], pal[65])
    hq_orange = make_marine_hq_48(pal[87], pal[41])

    # 11. ICONIC BLUE SPIRAL CONICAL SHELL TOWERS (Background matched cleanly to exact ground beneath!)
    def make_shell_tower(w, h, bg_c, rim_c, with_flag=False):
        st = Image.new("RGB", (w, h), bg_c)
        sd = ImageDraw.Draw(st)
        cx = w // 2
        cy = h - 4
        r_bot = w // 2 - 2
        r_top = w // 4 + 2
        top_y = 14 if with_flag else 6
        sd.ellipse([cx - r_bot - 1, cy - 5, cx + r_bot + 1, cy + 3], fill=pal[50] if bg_c == pal[46] else pal[6])
        sd.polygon([(cx - r_bot, cy), (cx - r_top, top_y), (cx + r_top, top_y), (cx + r_bot, cy)], fill=pal[81], outline=pal[79])
        sd.polygon([(cx + 3, cy), (cx + 2, top_y), (cx + r_top, top_y), (cx + r_bot, cy)], fill=pal[82])
        for sy in range(top_y + 8, cy - 3, 9):
            frac = (sy - top_y) / float(max(1, cy - top_y))
            rw = int(r_top + (r_bot - r_top) * frac)
            sd.line([(cx - rw + 2, sy + 3), (cx + rw - 2, sy - 4)], fill=pal[83], width=3)
            sd.line([(cx - rw + 2, sy + 1), (cx + rw - 2, sy - 6)], fill=pal[24], width=1)
        sd.ellipse([cx - r_top, top_y - 4, cx + r_top, top_y + 4], fill=rim_c, outline=pal[79])
        sd.ellipse([cx - r_top + 3, top_y - 2, cx + r_top - 3, top_y + 2], fill=pal[82])
        if with_flag:
            sd.line([(cx, top_y), (cx, 1)], fill=pal[79], width=2)
            sd.polygon([(cx, 1), (cx + 12, 4), (cx, 8)], fill=pal[54], outline=pal[79])
            sd.ellipse([cx + 3, 3, cx + 6, 6], fill=pal[61])
        return st

    tower_giant_plaza = make_shell_tower(64, 80, pal[46], pal[24], with_flag=True)  # Giant Central Marine Spire!
    tower_twin_plaza  = make_shell_tower(48, 48, pal[46], pal[24], with_flag=False) # Twin Right Marine Spire!
    tower_gate_grass  = make_shell_tower(48, 48, pal[2],  pal[41], with_flag=False) # Front-Center Terracotta-Rim Spire!
    tower_east_grass  = make_shell_tower(48, 48, pal[2],  pal[24], with_flag=False) # Far-East Coastal Spire!

    # =========================================================================
    # STEP 1: PAINT ISLAND SILHOUETTE + COASTAL CLIFFS + WALKABILITY
    # =========================================================================
    for ty in range(GH):
        for tx in range(GW):
            img.paste(t_sea, (tx * 16, ty * 16))

    land = [[0] * GW for _ in range(GH)]
    for ty in range(6, 57):
        for tx in range(6, 58):
            nx = (tx - 32.0) / 25.5
            ny = (ty - 31.0) / 24.5
            in_island = (nx * nx + ny * ny) <= 1.04
            if tx >= 49 and ty >= 51:
                in_island = False
            if in_island:
                land[ty][tx] = 1

    def set_walk(tx, ty, walkable):
        val = 0 if walkable else 255
        cd.rectangle([tx * 2, ty * 2, tx * 2 + 1, ty * 2 + 1], fill=val)

    for ty in range(GH):
        for tx in range(GW):
            if land[ty][tx]:
                is_coast = (ty + 1 < GH and not land[ty + 1][tx]) or (ty + 2 < GH and not land[ty + 2][tx])
                if is_coast:
                    img.paste(t_cliff, (tx * 16, ty * 16))
                    set_walk(tx, ty, False)
                else:
                    img.paste(t_grass, (tx * 16, ty * 16))
                    set_walk(tx, ty, True)

    def paint_rect(x0, y0, x1, y1, tile_img, walkable=True):
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                if 0 <= tx < GW and 0 <= ty < GH:
                    img.paste(tile_img, (tx * 16, ty * 16))
                    set_walk(tx, ty, walkable)

    # =========================================================================
    # STEP 2: DISTRICTS (Harbor -> Dense Lower Town -> Execution Yard -> Upper Marine Base!)
    # =========================================================================
    # A) SE HARBOR PIER & QUAY + MOORED MARINE SCHOONER
    paint_rect(47, 48, 52, 51, t_road, True)
    paint_rect(49, 51, 52, 56, t_pier, True)
    paint_rect(47, 49, 47, 50, t_crates, False)
    sx0, sy0 = 54 * 16, 48 * 16
    d.polygon([(sx0 + 2, sy0 + 26), (sx0 + 28, sy0 + 26), (sx0 + 24, sy0 + 34), (sx0 + 6, sy0 + 34)], fill=pal[36], outline=pal[79])
    d.line([(sx0 + 15, sy0 + 4), (sx0 + 15, sy0 + 26)], fill=pal[39], width=2)
    d.polygon([(sx0 + 16, sy0 + 5), (sx0 + 29, sy0 + 20), (sx0 + 16, sy0 + 23)], fill=pal[54], outline=pal[79])
    d.polygon([(sx0 + 14, sy0 + 8), (sx0 + 5, sy0 + 20), (sx0 + 14, sy0 + 22)], fill=pal[46], outline=pal[79])

    # B) LOWER TOWN COBBLESTONE AVENUES & WINDING STREETS
    paint_rect(28, 45, 51, 47, t_road, True)   # Southern harbor boulevard
    paint_rect(32, 27, 35, 48, t_road, True)   # Main Central Avenue up to Marine Gate!
    paint_rect(35, 36, 51, 38, t_road, True)   # Mid-East Market Street (Food Foo / Rika's Tavern!)
    paint_rect(44, 30, 46, 47, t_road, True)   # Eastern Harbor Street
    paint_rect(24, 37, 32, 39, t_road, True)   # West Avenue into Zoro's Execution Yard!
    paint_rect(36, 28, 48, 30, t_road, True)   # North-East Promenade beneath fortress wall

    # C) SW SANDY EXECUTION YARD (Behind Terracotta Wall with ZORO'S CROSS!)
    paint_rect(12, 31, 24, 39, t_sand, True)
    zx, zy = 18 * 16, 35 * 16
    d.polygon([(zx - 2, zy + 4), (zx + 22, zy + 10), (zx + 24, zy + 7), (zx + 4, zy + 1)], fill=pal[18])
    d.rectangle([zx - 3, zy - 22, zx + 3, zy + 6], fill=pal[35], outline=pal[39])
    d.rectangle([zx - 13, zy - 16, zx + 13, zy - 11], fill=pal[35], outline=pal[39])
    set_walk(17, 34, False); set_walk(18, 34, False)

    # D) UPPER 153RD MARINE BASE PLATEAU (Smooth sunlit limestone!)
    paint_rect(12, 10, 44, 24, t_plaza, True)

    # E) TERRACOTTA FORTRESS RETAINING WALL & GRAND STONE STAIRCASE GATE!
    paint_rect(10, 25, 45, 26, t_wall, False)
    paint_rect(10, 27, 11, 39, t_wall, False)
    paint_rect(10, 40, 24, 40, t_wall, False)
    paint_rect(32, 24, 35, 27, t_stair, True)  # Grand Stone Staircase Gate!

    # =========================================================================
    # STEP 3: DENSE FORESTS + 30 COLORFUL HOUSES + MULTI-STORY HQ + 4 BLUE SHELL TOWERS!
    # =========================================================================
    def place_block(tx, ty, spr, tw, th, walk_top_row=False):
        img.paste(spr, (tx * 16, ty * 16))
        y_start = ty + 1 if walk_top_row else ty
        for yy in range(y_start, ty + th):
            for xx in range(tx, tx + tw):
                set_walk(xx, yy, False)

    # 1. LUSH OVERLAPPING POKEMON FOREST BLOCKS (SW Bluffs + Yard Edge + N/E Perimeter!)
    forest_32_blocks = [
        # SW Lush Coastal Forest (exact Pic 5 bottom-left woods!)
        (11, 41), (13, 41), (15, 41), (17, 41), (19, 41), (21, 41), (23, 41),
        (13, 43), (15, 43), (17, 43), (19, 43), (21, 43), (23, 43),
        (15, 45), (17, 45), (19, 45), (21, 45), (23, 45),
        (19, 47), (21, 47), (23, 47), (25, 47),
        # Lush buffer woods between Terracotta Wall & Execution Yard (tx=12..25, ty=27..30)
        (12, 27), (14, 27), (16, 27), (18, 27), (20, 27), (22, 27),
        (12, 29), (14, 29), (16, 29), (18, 29), (20, 29), (22, 29),
        # East & North Rim Woods
        (46, 15), (48, 17), (48, 19), (50, 21), (52, 23), (53, 32), (53, 36), (52, 40),
        (9, 19), (9, 21), (9, 23), (10, 15), (10, 17),
    ]
    for fx, fy in forest_32_blocks:
        if 0 <= fx < GW - 1 and 0 <= fy < GH - 1 and land[fy][fx] and land[fy + 1][fx + 1]:
            place_block(fx, fy, t_forest32, 2, 2)

    # 2. DENSE LOWER TOWN HOUSES (28 Colorful Village Houses + Rika's Tavern / Food Foo!)
    lower_houses = [
        # Waterfront & SE Harbor Quarter
        (42, 48, h_red_g),    (45, 48, h_teal_g),   (38, 49, h_orange_g), (34, 49, h_red_g),
        (29, 49, h_teal_g),   (48, 43, h_red_g),    (48, 40, h_orange_g), (50, 43, h_teal_g),
        # Central Main Street & Food Foo / Rika's Tavern (36, 39)!
        (36, 39, h_tavern_g), (38, 39, h_red_g),    (40, 39, h_teal_g),   (42, 39, h_orange_g),
        (36, 42, h_orange_g), (38, 42, h_teal_g),   (40, 42, h_red_g),    (42, 42, h_tavern_g),
        (28, 41, h_red_g),    (30, 41, h_orange_g), (26, 43, h_teal_g),   (29, 43, h_red_g),
        # North-East Hillside Neighborhood
        (36, 32, h_red_g),    (38, 32, h_orange_g), (40, 32, h_teal_g),   (42, 32, h_red_g),
        (47, 33, h_red_g),    (49, 33, h_tavern_g), (47, 36, h_teal_r),   (49, 36, h_red_r),
        (37, 27, h_orange_g), (40, 27, h_red_g),    (43, 27, h_teal_g),
    ]
    for hx, hy, hspr in lower_houses:
        place_block(hx, hy, hspr, 2, 2)

    # 3. TALL MULTI-STORY 153RD MARINE BASE HQ BARRACKS ON UPPER PLATEAU (NW -> N -> NE, Exact Pic 5!)
    upper_hq = [
        (13, 12, hq_purple), (17, 11, hq_orange), (21, 11, hq_navy),
        (13, 17, hq_navy),   (17, 17, hq_yellow), (21, 18, hq_purple),
        (14, 21, hq_orange),
        (40, 11, hq_navy),   (40, 16, hq_purple), (40, 20, hq_navy),
    ]
    for hx, hy, hspr in upper_hq:
        place_block(hx, hy, hspr, 3, 3)

    # 4. ALL 4 ICONIC SPIRAL BLUE CONICAL SHELL TOWERS (Ground-Matched, ZERO halo!)
    place_block(28,  9, tower_giant_plaza, 4, 5, walk_top_row=True)  # Colossal Central Spire + Flag!
    place_block(35, 12, tower_twin_plaza,  3, 3, walk_top_row=True)  # Twin Secondary Blue Spire!
    place_block(26, 27, tower_gate_grass,  3, 3, walk_top_row=True)  # Front-Center Terracotta-Rim Gate Spire!
    place_block(51, 27, tower_east_grass,  3, 3, walk_top_row=True)  # Far-East Coastal Blue Spire!

    # 5. Vibrant Town Park Trees, Flowerbeds & Harbor Crates
    for fx, fy in [(30, 34), (31, 31), (45, 31), (36, 35), (41, 35), (26, 40), (35, 48), (46, 48)]:
        img.paste(t_flower, (fx * 16, fy * 16))
    for tx, ty in [(29, 32), (30, 35), (25, 34), (46, 27), (49, 28), (50, 31), (15, 10), (25, 10), (38, 10)]:
        if 0 <= tx < GW and 0 <= ty < GH and land[ty][tx]:
            img.paste(t_tree, (tx * 16, ty * 16))
            set_walk(tx, ty, False)

    save_bg_8bpp("bg_shells_town", img, pal, allow_transparent=False, max_tiles=425)

    cpx = coll.load()
    rows_128 = []
    for y in range(128):
        lo = sum((1 << x) for x in range(64) if cpx[x, y] > 0)
        hi = sum((1 << (x - 64)) for x in range(64, 128) if cpx[x, y] > 0)
        rows_128.append((lo, hi))
    return rows_128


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
    # 1. Sky & Horizon Panorama (256x256, BG3 priority 3 - pans 360 deg smoothly!)
    sky = Image.new("RGB", (256, 256), pal[67])
    d = ImageDraw.Draw(sky)
    d.rectangle([0, 0, 255, 80], fill=pal[67])
    d.rectangle([0, 80, 255, 102], fill=pal[68])
    d.rectangle([0, 102, 255, 118], fill=pal[69])
    d.rectangle([0, 118, 255, 130], fill=pal[70])
    # Backup ocean below horizon (used in Sea King fight too)
    for y0, y1, ci in [(130, 144, 25), (144, 162, 26), (162, 186, 27), (186, 216, 28), (216, 255, 29)]:
        d.rectangle([0, y0, 255, y1], fill=pal[ci])
    d.line([(0, 130), (255, 130)], fill=pal[24])
    d.ellipse([180, 56, 210, 86], fill=pal[66]); d.ellipse([184, 60, 206, 82], fill=pal[80])
    for cx, cy in ((46, 86), (138, 80), (222, 92)):
        d.ellipse([cx - 26, cy - 5, cx + 26, cy + 10], fill=pal[73])
        d.ellipse([cx - 24, cy - 9, cx + 24, cy + 6], fill=pal[72])
        d.ellipse([cx - 18, cy - 14, cx + 18, cy + 2], fill=pal[71])
    save_bg_8bpp("bg_sailing_sky", sky, pal, allow_transparent=False, max_tiles=220)

    # 2. TPS Foreground Ocean Plane (256x256, BG1 priority 1 - transparent sky above y=130, opaque water below!)
    #    Clips the rising continuous Red Line wall cleanly at the exact sea horizon line!
    ocean = Image.new("RGB", (256, 256), TRANS_KEY)
    do = ImageDraw.Draw(ocean)
    for y0, y1, ci in [(130, 144, 25), (144, 162, 26), (162, 186, 27), (186, 216, 28), (216, 255, 29)]:
        do.rectangle([0, y0, 255, y1], fill=pal[ci])
    do.line([(0, 130), (255, 130)], fill=pal[24])
    save_bg_8bpp("bg_tps_ocean", ocean, pal, allow_transparent=True, max_tiles=48)

    # 3. SEAMLESS CONTINUOUS RED LINE CONTINENT WALL (256x256, 128px repeating cliffs -> ~115 tiles, ZERO gaps!)
    rl_half = Image.new("RGB", (128, 256), TRANS_KEY)
    dr = ImageDraw.Draw(rl_half)
    # Jagged crimson Red Line peaks wrapping seamlessly from x=0 to x=127!
    ridge = [
        (0, 78), (16, 70), (36, 76), (60, 64), (84, 74), (108, 68), (127, 78),
        (127, 255), (0, 255)
    ]
    dr.polygon(ridge, fill=pal[42])
    dr.line(ridge[:7], fill=pal[79], width=2)
    # Sheer vertical crimson cliff faces & shaded crevices (vertical strips = ultra VRAM-efficient!)
    for rx, rw, ry, col_i in [(16, 14, 70, 88), (30, 6, 74, 44), (60, 18, 64, 88), (78, 8, 70, 44), (108, 12, 68, 88)]:
        dr.rectangle([rx, ry, rx + rw, 255], fill=pal[col_i])
        dr.line([(rx, ry), (rx, 255)], fill=pal[41])
    for ty in (96, 120, 148):
        dr.line([(0, ty), (127, ty)], fill=pal[43], width=1)
    # High misty cloud wisps clinging to the sheer Red Line summit
    for cx, cy in ((28, 88), (94, 84)):
        dr.ellipse([cx - 18, cy - 4, cx + 18, cy + 4], fill=pal[71])
        dr.ellipse([cx - 14, cy - 1, cx + 14, cy + 5], fill=pal[72])
    rl = Image.new("RGB", (256, 256), TRANS_KEY)
    rl.paste(rl_half, (0, 0))
    rl.paste(rl_half, (128, 0))
    save_bg_8bpp("bg_red_line", rl, pal, allow_transparent=True, max_tiles=180)

    # 4. Side-Scrolling Ocean Layer for Sea King Minigame (512x256, top transparent)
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
    save_bg_8bpp("bg_sailing_sea", sea, pal, allow_transparent=True, max_tiles=160)


def write_collision_header(foosha_64, shells_town_128, shells_arena_64):
    os.makedirs(SRC_DIR, exist_ok=True)
    path = os.path.join(SRC_DIR, "world_maps.h")

    def fmt64(name, rows):
        lines = [f"constexpr unsigned long long {name}[64] = {{"]
        for m in rows:
            lines.append(f"    0x{m:016X}ULL,")
        lines.append("};")
        return "\n".join(lines)

    def fmt128(name, rows):
        lines = [f"constexpr unsigned long long {name}[128][2] = {{"]
        for lo, hi in rows:
            lines.append(f"    {{0x{lo:016X}ULL, 0x{hi:016X}ULL}},")
        lines.append("};")
        return "\n".join(lines)

    header = "\n".join([
        "#ifndef WORLD_MAPS_H",
        "#define WORLD_MAPS_H",
        "",
        fmt64("COLL_FOOSHA", foosha_64),
        "",
        fmt128("COLL_SHELLS_TOWN_1024", shells_town_128),
        "",
        fmt64("COLL_SHELLS_ARENA", shells_arena_64),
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
        "inline bool map_point_walkable_1024(const unsigned long long grid[128][2], int wx, int wy)",
        "{",
        "    int tx = (wx + 512) >> 3;",
        "    int ty = (wy + 512) >> 3;",
        "    if(tx < 0 || tx >= 128 || ty < 0 || ty >= 128) return false;",
        "    return ((grid[ty][tx >> 6] >> (tx & 63)) & 1ULL) == 0ULL;",
        "}",
        "",
        "inline bool map_box_walkable_1024(const unsigned long long grid[128][2], int wx, int wy, int half_w, int half_h)",
        "{",
        "    return map_point_walkable_1024(grid, wx - half_w, wy - half_h) &&",
        "           map_point_walkable_1024(grid, wx + half_w, wy - half_h) &&",
        "           map_point_walkable_1024(grid, wx - half_w, wy + half_h) &&",
        "           map_point_walkable_1024(grid, wx + half_w, wy + half_h);",
        "}",
        "",
        "#endif",
        "",
    ])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(header)


# ==============================================================================
# 5. REAL CANONICAL ONE PIECE WORLD MAP (Matches User's Reference Maps 100%!)
#    - TOP-LEFT: North Blue   | CENTER RED LINE + REVERSE MTN X | TOP-RIGHT: East Blue
#    - MID-LEFT: NEW WORLD    | (Wano, Dressrosa, Whole Cake)   | MID-RIGHT: PARADISE
#    - BOT-LEFT: West Blue    | OUTER RED LINE (Mary Geoise)    | BOT-RIGHT: South Blue
# ==============================================================================
def build_world_sea_chart_bg(pal):
    img = Image.new("RGB", (256, 256), pal[63])
    d = ImageDraw.Draw(img)

    # Top & Bottom Gold-Trimmed Navy HUD plates
    def draw_plate(x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=pal[79])
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=pal[64])
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=pal[63])

    draw_plate(10, 49, 245, 70)
    draw_plate(10, 185, 245, 206)

    # World Map Canvas: screen x=-104..+104 (bx=24..232), screen y=-52..+52 (by=76..180)
    mx0, my0, mx1, my1 = 20, 74, 236, 182
    d.rectangle([mx0 - 2, my0 - 2, mx1 + 2, my1 + 2], fill=pal[79])
    d.rectangle([mx0 - 1, my0 - 1, mx1 + 1, my1 + 1], fill=pal[64])

    # 1. Ocean Quadrants: Left=North/West Blue, Right=East/South Blue
    d.rectangle([mx0, my0, 128, my1], fill=pal[28])        # North & West Blue
    d.rectangle([128, my0, mx1, my1], fill=pal[27])        # East & South Blue

    # 2. Grand Line Horizontal Equator Band (Z=-1024..+1024 -> by=115..141)
    d.rectangle([mx0, 115, 128, 141], fill=pal[29])        # Left Half: NEW WORLD (deep indigo!)
    d.rectangle([128, 115, mx1, 141], fill=pal[26])        # Right Half: PARADISE (bright turquoise!)

    # 3. North & South Calm Belts (Z=+-1024..1500 -> by=109..115 and by=141..147)
    for cy0, cy1 in ((109, 115), (141, 147)):
        d.rectangle([mx0, cy0, mx1, cy1], fill=pal[74])
        d.line([(mx0, cy0), (mx1, cy0)], fill=pal[24])
        d.line([(mx0, cy1), (mx1, cy1)], fill=pal[24])

    # Equator line
    d.line([(mx0, 128), (mx1, 128)], fill=pal[25])

    # 4. Organic Jagged RED LINE Continents (CENTER = Reverse Mountain, EDGES = Mary Geoise / Fish-Man!)
    # Center Red Line (bx ~ 121..135)
    center_rl = [
        (120, my0), (136, my0), (138, 86), (133, 98), (136, 110),
        (134, 128), (137, 146), (133, 160), (137, 172), (135, my1),
        (121, my1), (119, 170), (123, 156), (120, 144), (122, 128),
        (119, 112), (123, 96), (118, 84)
    ]
    d.polygon(center_rl, fill=pal[88], outline=pal[79])
    # Inner lighter red-rock highlight ridge
    d.line([(127, my0 + 2), (127, my1 - 2)], fill=pal[42], width=4)

    # Outer Left & Right Red Line (Mary Geoise / Fish-Man Island wrap meridian)
    left_rl = [(mx0, my0), (mx0 + 7, my0), (mx0 + 9, 96), (mx0 + 6, 116), (mx0 + 8, 138), (mx0 + 6, 162), (mx0 + 8, my1), (mx0, my1)]
    right_rl = [(mx1, my0), (mx1 - 7, my0), (mx1 - 9, 96), (mx1 - 6, 116), (mx1 - 8, 138), (mx1 - 6, 162), (mx1 - 8, my1), (mx1, my1)]
    d.polygon(left_rl, fill=pal[88], outline=pal[79])
    d.polygon(right_rl, fill=pal[88], outline=pal[79])

    # 5. ICONIC REVERSE MOUNTAIN 'X' CANALS right in the dead center (bx=128, by=128)!
    d.line([(118, 108), (138, 148)], fill=pal[24], width=3)
    d.line([(138, 108), (118, 148)], fill=pal[24], width=3)
    d.line([(118, 108), (138, 148)], fill=pal[25], width=1)
    d.line([(138, 108), (118, 148)], fill=pal[25], width=1)
    # Canal exit straight East into Paradise!
    d.line([(128, 128), (140, 128)], fill=pal[24], width=3)
    d.ellipse([125, 125, 131, 131], fill=pal[64], outline=pal[79])

    # Fish-Man Island Gold Passage Markers on Left & Right Outer Red Line
    d.rectangle([mx0, 125, mx0 + 8, 131], fill=pal[64], outline=pal[79])
    d.rectangle([mx1 - 8, 125, mx1, 131], fill=pal[64], outline=pal[79])

    # 6. Decorative Canon Archipelago Landmasses in the 4 Blues (matches Pic 2's rich cartography!)
    blobs = [
        # North Blue islands (top-left)
        (48, 86, 8, 4), (78, 92, 10, 5), (102, 84, 7, 4), (62, 102, 6, 3),
        # East Blue islands (top-right)
        (158, 92, 7, 4), (184, 86, 9, 4), (208, 84, 8, 4), (170, 103, 6, 3),
        # West Blue islands (bottom-left)
        (46, 162, 10, 6), (76, 166, 8, 4), (102, 158, 7, 4),
        # South Blue islands (bottom-right)
        (154, 164, 11, 7), (188, 168, 9, 5), (212, 158, 7, 4),
    ]
    for bx, by, rx, ry in blobs:
        d.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=pal[4], outline=pal[7])
        d.ellipse([bx - rx + 2, by - ry + 1, bx + rx - 2, by + ry - 1], fill=pal[2])

    save_bg_8bpp("bg_world_map", img, pal, allow_transparent=False, max_tiles=420)


def write_world_registry_header():
    """Generate src/world_registry.h with MASSIVE 16384x8192 Canon One Piece Globe!
    Exact Canonical Layout matching User's Reference Maps:
      - Center Red Line + Reverse Mountain at X = 8192 (+-320)
      - Outer Red Line (Mary Geoise / Fish-Man Island) at X = 0 / 16384 (+-320)
      - East Blue:  X = 8550..15950, Z = -3900..-1550 (Foosha NE -> Shells -> Orange -> Syrup -> Baratie -> Arlong -> Loguetown -> Reverse Mtn!)
      - Paradise:   X = 8550..15950, Z = -950..+950   (Twin Cape -> Whisky -> Little Garden -> Drum -> Alabasta -> Jaya -> Water 7 -> Enies Lobby -> Thriller Bark -> Sabaody -> Marineford!)
      - New World:  X = 450..7800,   Z = -950..+950   (Fish-Man Port -> Punk Hazard -> Dressrosa -> Zou -> Whole Cake -> WANO COUNTRY -> Elbaf -> Lodestar!)
      - North Blue: X = 450..7800,   Z = -3900..-1550
      - West Blue:  X = 450..7800,   Z = +1550..+3900
      - South Blue: X = 8550..15950, Z = +1550..+3900
    """
    import math
    os.makedirs(SRC_DIR, exist_ok=True)
    path = os.path.join(SRC_DIR, "world_registry.h")

    sin_vals = [int(round(math.sin(i * 2.0 * math.pi / 256.0) * 256.0)) for i in range(256)]

    # 32 Canon Islands in EXACT Canonical Order & Vast Open-Sea Spacing (~750m - 1200m apart!)
    # landmark_frame: 0=ShellsTown/Marine, 2=FooshaWindmill, 3=ReverseMtnArch, 4=Wano, 5=GrandLineIsle
    # town_id: 1=Foosha, 2=Shells Town, 10=Reverse Mtn Passage, 11=Fish-Man Passage, 0=Preview
    islands = [
        # --- EAST BLUE (Top-Right Quadrant: Dawn Island NE -> sweeping SW toward Reverse Mountain!) ---
        ("FOOSHA VILLAGE",  "EAST BLUE",  "CH.1 ROMANCE DAWN",  14850, -3350, 2,  1, 0),
        ("ALVIDA'S SHIP",   "EAST BLUE",  "CH.1 COBY RESCUE",   13950, -3100, 5,  0, 0),
        ("SHELLS TOWN",     "EAST BLUE",  "CH.1 MORGAN & ZORO", 13000, -2800, 0,  2, 0),
        ("ORANGE TOWN",     "EAST BLUE",  "CH.2 BUGGY ARC",     12050, -2950, 2,  0, 0),
        ("SYRUP VILLAGE",   "EAST BLUE",  "CH.2 USOPP & KURO",  11150, -2500, 2,  0, 0),
        ("BARATIE",         "EAST BLUE",  "CH.2 SANJI & KRIEG", 10400, -2050, 5,  0, 0),
        ("ARLONG PARK",     "EAST BLUE",  "CH.3 NAMI'S ARC",     9650, -2450, 0,  0, 0),
        ("LOGUETOWN",       "EAST BLUE",  "CH.3 GOLD ROGER",     8950, -1950, 0,  0, 0),
        ("REVERSE MTN",     "RED LINE",   "GATE TO PARADISE",    8600, -1620, 3, 10, 1),
        # --- GRAND LINE: PARADISE (Middle-Right Band: West -> East from Reverse Mtn to Sabaody!) ---
        ("TWIN CAPE",       "PARADISE",   "CH.4 LABOON GATE",    8720,     0, 3, 10, 1),
        ("WHISKY PEAK",     "PARADISE",   "CH.4 BAROQUE WKS",    9450,  -260, 5,  0, 0),
        ("LITTLE GARDEN",   "PARADISE",   "CH.4 GIANTS ISLE",   10200,   320, 5,  0, 0),
        ("DRUM ISLAND",     "PARADISE",   "CH.4 CHOPPER ARC",   10950,  -380, 5,  0, 0),
        ("ALABASTA",        "PARADISE",   "CH.5 CROCODILE",     11750,   180, 5,  0, 0),
        ("JAYA / SKYPIEA",  "PARADISE",   "CH.6 ENEL SKY ARC",  12550,  -220, 5,  0, 0),
        ("WATER 7",         "PARADISE",   "CH.7 FRANKY ARC",    13350,   -80, 0,  0, 0),
        ("ENIES LOBBY",     "PARADISE",   "CH.7 CP9 ROB LUCCI", 14100,   520, 0,  0, 0),
        ("THRILLER BARK",   "FLORIAN",    "CH.8 BROOK & MORIA", 14750,  -360, 5,  0, 0),
        ("SABAODY ARCH.",   "PARADISE",   "CH.9 DIVE TO NW",    15550,    40, 5, 11, 1),
        ("MARINEFORD HQ",   "PARADISE",   "CH.9 SUMMIT WAR",    15720,   640, 0,  0, 0),
        # --- CALM BELT SPECIAL ISLANDS (South Calm Belt beneath Sabaody/Marineford) ---
        ("AMAZON LILY",     "CALM BELT",  "CH.9 BOA HANCOCK",   14900,  1280, 5,  0, 0),
        ("IMPEL DOWN",      "CALM BELT",  "CH.9 GREAT PRISON",  15550,  1320, 0,  0, 0),
        # --- GRAND LINE: NEW WORLD (Middle-Left Band: West -> East from Fish-Man Port to Wano & Lodestar!) ---
        ("FISH-MAN PORT",   "NEW WORLD",  "GATE TO PARADISE",     650,     0, 5, 11, 1),
        ("PUNK HAZARD",     "NEW WORLD",  "POST-SKIP ICE/FIRE",  1550,  -280, 5,  0, 0),
        ("DRESSROSA",       "NEW WORLD",  "DOFLAMINGO ARC",      2600,   240, 0,  0, 0),
        ("ZOU",             "NEW WORLD",  "MINK TRIBE ISLE",     3700,  -340, 5,  0, 0),
        ("WHOLE CAKE IS.",  "NEW WORLD",  "BIG MOM / KATAKURI",  4750,   320, 0,  0, 0),
        ("WANO COUNTRY",    "NEW WORLD",  "KAIDO (ONIGASHIMA)",  5850,  -160, 4,  0, 0),
        ("ELBAF",           "NEW WORLD",  "WARLAND OF GIANTS",   6950,   220, 5,  0, 0),
        # --- NORTH, WEST & SOUTH BLUES ---
        ("LVNEEL KINGDOM",  "NORTH BLUE", "NOLAND'S HOMELAND",   3800, -2800, 2,  0, 0),
        ("OHARA RUINS",     "WEST BLUE",  "ROBIN'S HOMELAND",    3950,  2850, 5,  0, 0),
        ("BATERILLA",       "SOUTH BLUE", "ACE'S BIRTHPLACE",   12200,  2850, 2,  0, 0),
    ]

    lines = [
        "#ifndef WORLD_REGISTRY_H",
        "#define WORLD_REGISTRY_H",
        "",
        "// Auto-generated MASSIVE 16384x8192 Canonical One Piece Globe Registry",
        "constexpr int WORLD_W = 16384;",
        "constexpr int WORLD_Z_MIN = -3950;",
        "constexpr int WORLD_Z_MAX = 3950;",
        "constexpr int ISLAND_COUNT = " + str(len(islands)) + ";",
        "",
        "struct IslandNode",
        "{",
        "    const char* name;",
        "    const char* region;",
        "    const char* arc;",
        "    int x;",
        "    int z;",
        "    int landmark_frame; // 0=ShellsTown/Marine, 2=Foosha, 3=ReverseMtn, 4=Wano, 5=GrandLine",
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
        "    return x & 16383;",
        "}",
        "",
        "inline int wrap_dx(int from_x, int to_x)",
        "{",
        "    int d = (to_x - from_x) & 16383;",
        "    if(d >= 8192) d -= 16384;",
        "    return d;",
        "}",
        "",
        "// Canonical Red Line Continents: Center Reverse Mtn (X=8192 +-320) & Outer Mary Geoise (X=0 +-320)",
        "inline bool is_red_line(int x)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(wx < 320 || wx > 16064) return true;",
        "    if(wx > 7872 && wx < 8512) return true;",
        "    return false;",
        "}",
        "",
        "// Signed X distance to nearest Red Line wall edge",
        "inline int nearest_red_line_dx(int x)",
        "{",
        "    int d0 = wrap_dx(x, 0);",
        "    int d1 = wrap_dx(x, 8192);",
        "    int a0 = (d0 < 0) ? -d0 : d0;",
        "    int a1 = (d1 < 0) ? -d1 : d1;",
        "    return (a0 <= a1) ? d0 : d1;",
        "}",
        "",
        "// North & South Calm Belts flanking the Grand Line (Z = +-1024..1500)",
        "inline bool is_calm_belt(int z)",
        "{",
        "    return (z >= -1500 && z <= -1024) || (z >= 1024 && z <= 1500);",
        "}",
        "",
        "// Canonical 4 Blues + Paradise (Right) + New World (Left) matching official One Piece map!",
        "inline const char* get_sea_region_name(int x, int z)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(is_calm_belt(z)) return \"CALM BELT\";",
        "    if(z < -1500) return (wx < 8192) ? \"NORTH BLUE\" : \"EAST BLUE\";",
        "    if(z > 1500) return (wx < 8192) ? \"WEST BLUE\" : \"SOUTH BLUE\";",
        "    if(wx >= 14350 && wx <= 15200 && z >= -650 && z <= -50) return \"FLORIAN TRI.\";",
        "    return (wx < 8192) ? \"NEW WORLD\" : \"PARADISE\";",
        "}",
        "",
        "inline int get_sea_region_id(int x, int z)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(is_calm_belt(z)) return 1; // Calm Belt",
        "    if(z < -1500 || z > 1500) return 0; // Four Blues",
        "    if(wx >= 14350 && wx <= 15200 && z >= -650 && z <= -50) return 3; // Florian Triangle",
        "    return (wx < 8192) ? 4 : 2; // 4=New World (left), 2=Paradise (right)",
        "}",
        "",
        "#endif",
        "",
    ]

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"[OK]   Generated {path} (MASSIVE 16384x8192 Canon Globe, 32 Islands in exact order!)")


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
    generate_shells_sea_128()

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
