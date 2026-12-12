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

    num_frames = 10
    img = Image.new("RGB", (64, 64 * num_frames), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Frame 0: ICONIC SHELLS TOWN FROM FAR SEA
    d.line([(32, 0), (32, 9)], fill=pal[15])
    d.polygon([(32, 1), (41, 3), (32, 6)], fill=pal[1], outline=pal[15])
    d.polygon([(22, 34), (26, 8), (38, 8), (42, 34)], fill=pal[5], outline=pal[15])
    d.line([(25, 14), (39, 10)], fill=pal[14], width=2)
    d.line([(24, 22), (40, 17)], fill=pal[14], width=2)
    d.line([(23, 30), (41, 25)], fill=pal[14], width=2)
    d.polygon([(40, 34), (43, 16), (51, 16), (54, 34)], fill=pal[5], outline=pal[15])
    d.line([(42, 22), (52, 19)], fill=pal[14], width=1)
    d.line([(41, 29), (53, 26)], fill=pal[14], width=1)
    d.rectangle([12, 22, 22, 34], fill=pal[1], outline=pal[15])
    d.rectangle([11, 20, 23, 23], fill=pal[6], outline=pal[15])
    d.polygon([(6, 38), (9, 27), (15, 27), (18, 38)], fill=pal[5], outline=pal[15])
    d.rectangle([6, 33, 58, 43], fill=pal[2], outline=pal[15])
    d.rectangle([12, 30, 52, 35], fill=pal[1], outline=pal[15])
    d.polygon([(2, 57), (8, 40), (56, 40), (62, 57)], fill=pal[12], outline=pal[13])
    for hx, hy, rc in [(10, 46, 11), (19, 44, 7), (28, 47, 11), (37, 45, 5), (46, 47, 8), (15, 51, 5), (32, 51, 7), (43, 51, 11)]:
        d.rectangle([hx, hy + 2, hx + 6, hy + 6], fill=pal[1], outline=pal[15])
        d.polygon([(hx - 1, hy + 2), (hx + 3, hy - 1), (hx + 7, hy + 2)], fill=pal[rc], outline=pal[15])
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

    # Frame 3: REVERSE MOUNTAIN GRAND LINE CANAL ENTRANCE
    yo = 192
    d.polygon([(2, yo + 58), (12, yo + 12), (24, yo + 12), (26, yo + 58)], fill=pal[11], outline=pal[15])
    d.polygon([(38, yo + 58), (40, yo + 12), (52, yo + 12), (62, yo + 58)], fill=pal[11], outline=pal[15])
    d.polygon([(24, yo + 58), (27, yo + 14), (37, yo + 14), (40, yo + 58)], fill=pal[5], outline=pal[15])
    d.line([(30, yo + 18), (29, yo + 56)], fill=pal[14], width=2)
    d.line([(34, yo + 18), (35, yo + 56)], fill=pal[1], width=1)
    d.rectangle([14, yo + 8, 50, yo + 15], fill=pal[7], outline=pal[15])
    d.rectangle([16, yo + 10, 48, yo + 13], fill=pal[1], outline=pal[15])
    d.rectangle([16, yo + 15, 22, yo + 56], fill=pal[1], outline=pal[15])
    d.rectangle([42, yo + 15, 48, yo + 56], fill=pal[1], outline=pal[15])
    d.rectangle([2, yo + 57, 62, yo + 61], fill=pal[14])

    # Frame 4: WANO COUNTRY
    yo = 256
    d.polygon([(4, yo + 56), (26, yo + 8), (38, yo + 8), (60, yo + 56)], fill=pal[6], outline=pal[15])
    d.polygon([(26, yo + 8), (38, yo + 8), (44, yo + 22), (36, yo + 18), (32, yo + 24), (27, yo + 18), (20, yo + 22)], fill=pal[1], outline=pal[15])
    d.polygon([(2, yo + 56), (10, yo + 36), (54, yo + 36), (62, yo + 56)], fill=pal[10], outline=pal[15])
    d.rectangle([14, yo + 40, 20, yo + 56], fill=pal[14])
    d.rectangle([44, yo + 40, 50, yo + 56], fill=pal[14])
    d.rectangle([20, yo + 36, 44, yo + 40], fill=pal[11], outline=pal[15])
    d.rectangle([22, yo + 43, 42, yo + 46], fill=pal[11], outline=pal[15])
    d.rectangle([24, yo + 40, 28, yo + 58], fill=pal[11], outline=pal[15])
    d.rectangle([36, yo + 40, 40, yo + 58], fill=pal[11], outline=pal[15])
    d.rectangle([2, yo + 57, 62, yo + 61], fill=pal[14])

    # Frame 5: Exotic Grand Line Island / Pirate Ship Harbor
    yo = 320
    d.polygon([(4, yo + 56), (18, yo + 20), (36, yo + 14), (58, yo + 56)], fill=pal[12], outline=pal[15])
    d.polygon([(24, yo + 56), (36, yo + 14), (56, yo + 56)], fill=pal[13])
    d.rectangle([12, yo + 40, 26, yo + 54], fill=pal[1], outline=pal[15])
    d.polygon([(10, yo + 40), (19, yo + 32), (28, yo + 40)], fill=pal[8], outline=pal[15])
    d.rectangle([38, yo + 32, 46, yo + 54], fill=pal[1], outline=pal[15])
    d.rectangle([37, yo + 29, 47, yo + 33], fill=pal[7], outline=pal[15])
    d.rectangle([2, yo + 56, 62, yo + 61], fill=pal[14])

    # Frame 6: ORANGE TOWN FROM SEA
    yo = 384
    d.polygon([(4, yo + 54), (16, yo + 24), (48, yo + 22), (60, yo + 54)], fill=pal[12], outline=pal[13])
    d.rectangle([10, yo + 26, 26, yo + 42], fill=pal[1], outline=pal[15])
    d.rectangle([9, yo + 22, 27, yo + 27], fill=pal[5], outline=pal[15])
    d.ellipse([15, yo + 18, 21, yo + 23], fill=pal[7], outline=pal[15])
    for hx, hy, rc in [(26, 36, 11), (34, 34, 7), (42, 37, 11), (14, 44, 11), (24, 45, 8)]:
        d.rectangle([hx, yo + hy + 3, hx + 7, yo + hy + 9], fill=pal[1], outline=pal[15])
        d.polygon([(hx - 1, yo + hy + 3), (hx + 3, yo + hy - 1), (hx + 8, yo + hy + 3)], fill=pal[rc], outline=pal[15])
    d.polygon([(38, yo + 53), (48, yo + 34), (58, yo + 53)], fill=pal[11], outline=pal[15])
    d.polygon([(44, yo + 53), (48, yo + 35), (52, yo + 53)], fill=pal[1], outline=pal[15])
    d.line([(48, yo + 29), (48, yo + 35)], fill=pal[15])
    d.polygon([(48, yo + 29), (54, yo + 31), (48, yo + 33)], fill=pal[7], outline=pal[15])
    d.rectangle([4, yo + 54, 60, yo + 58], fill=pal[8], outline=pal[15])
    d.rectangle([2, yo + 58, 62, yo + 61], fill=pal[14])

    # Frame 7: SYRUP VILLAGE FROM SEA (Steep Green Coastal Slopes + Kaya's Hilltop Slate-Blue Mansion!)
    yo = 448
    d.polygon([(2, yo + 56), (14, yo + 26), (32, yo + 18), (50, yo + 26), (62, yo + 56)], fill=pal[12], outline=pal[13])
    # Kaya's Grand Hilltop Mansion
    d.rectangle([18, yo + 18, 46, yo + 34], fill=pal[1], outline=pal[15])
    d.polygon([(15, yo + 19), (32, yo + 9), (49, yo + 19)], fill=pal[5], outline=pal[15])
    for wx in (22, 28, 36, 41):
        d.rectangle([wx, yo + 23, wx + 2, yo + 28], fill=pal[6])
    # Steep Pirate Battle Slope cut down center
    d.polygon([(27, yo + 35), (37, yo + 35), (42, yo + 55), (22, yo + 55)], fill=pal[8], outline=pal[10])
    # Village cottages flanking the hill
    for hx, hy in [(10, 42), (46, 42)]:
        d.rectangle([hx, yo + hy + 3, hx + 8, yo + hy + 9], fill=pal[1], outline=pal[15])
        d.polygon([(hx - 1, yo + hy + 3), (hx + 4, yo + hy - 1), (hx + 9, yo + hy + 3)], fill=pal[6], outline=pal[15])
    d.rectangle([2, yo + 56, 62, yo + 61], fill=pal[14])

    # Frame 8: BARATIE FLOATING RESTAURANT SHIP (Giant Sculpted Fish Head + Brass Dome + Battle Fin Decks!)
    yo = 512
    # Extended wooden side battle fins
    d.rectangle([4, yo + 48, 60, yo + 55], fill=pal[8], outline=pal[15])
    # Ornate curved fish hull
    d.polygon([(10, yo + 52), (16, yo + 34), (48, yo + 34), (54, yo + 52)], fill=pal[1], outline=pal[15])
    # Iconic Giant Sea-Blue Fish Head Bow + Gold Eye + Open Maw!
    d.ellipse([20, yo + 24, 44, yo + 46], fill=pal[5], outline=pal[15])
    d.ellipse([24, yo + 34, 40, yo + 44], fill=pal[11], outline=pal[15])
    d.ellipse([24, yo + 28, 28, yo + 32], fill=pal[7], outline=pal[15])
    d.ellipse([36, yo + 28, 40, yo + 32], fill=pal[7], outline=pal[15])
    # Upper Restaurant Deck & Brass Cupola
    d.rectangle([18, yo + 18, 46, yo + 26], fill=pal[11], outline=pal[15])
    d.ellipse([24, yo + 8, 40, yo + 20], fill=pal[7], outline=pal[15])
    d.line([(32, yo + 3), (32, yo + 9)], fill=pal[15], width=2)
    d.rectangle([2, yo + 56, 62, yo + 61], fill=pal[14])

    # Frame 9: ARLONG PARK & COCOYASHI (5-Tier Curved Pagoda + Shark Banner + Tangerine Coast!)
    yo = 576
    d.polygon([(2, yo + 56), (10, yo + 36), (54, yo + 36), (62, yo + 56)], fill=pal[12], outline=pal[13])
    # 5-Tier Arlong Park Pagoda Silhouette
    for tier, (tw, ty) in enumerate([(18, 40), (15, 32), (12, 24), (9, 17), (6, 10)]):
        d.rectangle([32 - tw + 3, yo + ty, 32 + tw - 3, yo + ty + 7], fill=pal[3], outline=pal[15])
        d.polygon([(32 - tw - 2, yo + ty + 1), (32, yo + ty - 4), (32 + tw + 2, yo + ty + 1)], fill=pal[5], outline=pal[15])
    d.line([(32, yo + 2), (32, yo + 7)], fill=pal[7], width=2)
    # Shark-Tooth Gate & Tangerine dots
    d.rectangle([24, yo + 46, 40, yo + 55], fill=pal[2], outline=pal[15])
    d.rectangle([28, yo + 48, 36, yo + 55], fill=pal[11], outline=pal[15])
    for ox, oy in [(10, 48), (15, 46), (48, 46), (53, 49)]:
        d.ellipse([ox, yo + oy, ox + 3, yo + oy + 3], fill=pal[7])
    d.rectangle([2, yo + 56, 62, yo + 61], fill=pal[14])

    c2i = {c: i for i, c in enumerate(pal)}
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(64 * num_frames) for x in range(64)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "port_landmarks.bmp"), indices, 64, 64 * num_frames, pal)
    with open(os.path.join(OUT_DIR, "port_landmarks.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)
    print(f"[OK]   Generated {num_frames}-frame TPS Landmarks (incl. Syrup/Baratie/ArlongPark!)")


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
    base = [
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
        # 81..92: Shells Town & Orange Town legacy accents
        (44, 168, 224),  (24, 118, 184),  (18, 86, 148),
        (146, 74, 186),  (108, 48, 146),
        (50, 178, 158),  (236, 136, 52),  (164, 56, 40),
        (114, 134, 88),  (82, 100, 62),
        (168, 128, 104), (132, 96, 74),
    ]
    # Pad up to index 96
    while len(base) < 96:
        base.append((0, 0, 0))

    # =========================================================================
    # HUE-SHIFTED GBA 15-BIT ISLAND PALETTE RAMPS (Indices 96..183)
    #   96..101 : Animated Ocean Wave Shimmer Cycle (rotate in main.cpp!)
    #  102..103 : Animated Shoreline Foam Toggle (swap in main.cpp!)
    #  104..107 : Emissive Lantern & Window Warm Glow (flicker / night-immune!)
    #  108..111 : Cool Blue-Purple Ink, AO Contact & Cast Ground Shadows
    #  112..183 : 4-step Hue-Shifted Ramps [0=Cool Shadow, 1=Mid, 2=Sunlit, 3=Warm Rim]
    # =========================================================================
    ext = [
        # 96..101: Animated Ocean Shimmer (deep -> sparkle)
        (16, 64, 136),   # 96 deep ocean trough
        (24, 96, 168),   # 97 mid sea
        (32, 128, 192),  # 98 wave body
        (56, 160, 216),  # 99 sunlit turquoise crest
        (120, 208, 232), # 100 coastal glint
        (224, 248, 248), # 101 bright sparkle
        # 102..103: Shoreline Foam Toggle
        (160, 224, 240), # 102 wet surf recess
        (248, 248, 240), # 103 crisp white breaker foam
        # 104..107: Emissive Warm Lantern & Tavern Window Glow
        (232, 152, 40),  # 104 lantern amber outer A
        (248, 192, 64),  # 105 lantern gold outer B
        (248, 224, 112), # 106 warm lit window A
        (248, 248, 192), # 107 bright lantern core B
        # 108..111: Cool Ink, AO Contact, Cast Shadow
        (24, 24, 48),    # 108 crisp deep ink outline
        (40, 32, 64),    # 109 dark eave / base AO
        (56, 48, 88),    # 110 cool cast shadow core
        (80, 72, 112),   # 111 soft cool shadow mid
        # 112..115: Warm Cream Plaster Wall
        (128, 120, 128), (176, 168, 160), (224, 216, 200), (248, 240, 224),
        # 116..119: Terracotta Brick Wall
        (96, 56, 72),    (144, 88, 88),   (192, 128, 104), (224, 168, 136),
        # 120..123: Weathered Timber Plank Wall & Deck
        (64, 40, 48),    (112, 72, 56),   (160, 112, 72),  (208, 160, 104),
        # 124..127: White Marble / Marine Limestone
        (112, 128, 152), (168, 184, 200), (216, 224, 232), (248, 248, 240),
        # 128..131: Crimson Shingle Roof
        (88, 24, 48),    (152, 48, 56),   (208, 72, 64),   (248, 128, 88),
        # 132..135: Terracotta Orange Shingle Roof
        (104, 40, 40),   (176, 72, 40),   (224, 112, 48),  (248, 168, 80),
        # 136..139: Olive / Moss Roof
        (40, 64, 56),    (72, 104, 72),   (112, 144, 88),  (168, 192, 112),
        # 140..143: Royal Purple Roof
        (56, 32, 80),    (104, 56, 136),  (152, 88, 184),  (200, 144, 224),
        # 144..147: Slate-Blue Manor Roof (Syrup Village / Marine)
        (32, 56, 96),    (56, 96, 144),   (88, 136, 184),  (144, 192, 224),
        # 148..151: Sea-Teal Pagoda & Baratie Fish-Scale Roof
        (16, 64, 80),    (24, 104, 120),  (48, 152, 152),  (112, 208, 192),
        # 152..155: Golden Straw Thatch Roof
        (104, 80, 56),   (152, 120, 72),  (200, 168, 88),  (240, 216, 128),
        # 156..159: Polished Brass Gold Trim (Baratie / Landmarks)
        (112, 72, 24),   (168, 120, 32),  (224, 176, 48),  (248, 232, 120),
        # 160..163: Arlong Wet Slate Fortress Stone
        (48, 56, 80),    (80, 96, 120),   (120, 136, 160), (176, 192, 208),
        # 164..167: Cobblestone Plaza Ramp
        (112, 104, 112), (160, 152, 144), (200, 192, 176), (232, 224, 208),
        # 168..171: Sunlit Meadow Grass Ramp
        (32, 88, 56),    (56, 136, 64),   (104, 184, 72),  (168, 224, 104),
        # 172..175: Warm Golden Beach Sand Ramp
        (136, 104, 72),  (184, 152, 104), (224, 192, 128), (248, 224, 168),
        # 176..179: Tangerine Citrus & Tropical Foliage Accents
        (24, 72, 48),    (48, 120, 56),   (240, 112, 24),  (248, 176, 48),
    ]
    base.extend(ext)
    return base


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
    count = len(unique_tiles)
    assert count <= max_tiles, f"{name} exceeded VRAM ({count} > {max_tiles})!"

    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_8bpp(bmp_path, indices, w, h, palette_rgb)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_8"}, jf, indent=4)
    print(f"[OK]   bpp_8 BG {bmp_path:30s} ({w}x{h}, {count:3d}/{max_tiles} tiles)")
    return count


def iso_to_px(u, v, ox=256, oy=32):
    return (ox + (u - v) * 16, oy + (u + v) * 8)


def draw_iso_diamond(d, cx, cy, fill, edge=None, accent=None):
    pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
    d.polygon(pts, fill=fill, outline=edge)
    if accent is not None:
        d.line([(cx - 6, cy - 1), (cx + 2, cy - 5)], fill=accent)


def _make_terrain_8x8(kind, pal):
    """Build an 8x8 tile-periodic handcrafted terrain swatch (1 unique tile per surface, zero parity splits!)."""
    sw = Image.new("RGB", (8, 8), pal[170])
    p = sw.load()
    if kind == "grass":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[170]
        # Crisp sunlit grass tufts & warm tip sparkles
        p[1, 2] = pal[169]; p[2, 1] = pal[169]; p[2, 2] = pal[168]
        p[5, 6] = pal[169]; p[6, 5] = pal[169]; p[6, 6] = pal[168]
        p[4, 2] = pal[171]; p[0, 6] = pal[171]
    elif kind == "cobble":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[166]
        # Staggered GBA cobblestone pavers with sunlit top edges
        for x in range(8):
            p[x, 0] = pal[165]; p[x, 4] = pal[165]
        for y in range(1, 4):
            p[3, y] = pal[165]
        for y in range(5, 8):
            p[7, y] = pal[165]
        p[1, 1] = pal[167]; p[5, 1] = pal[167]; p[2, 5] = pal[167]; p[6, 5] = pal[167]
    elif kind == "sand":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[174]
        p[1, 2] = pal[173]; p[2, 2] = pal[173]; p[5, 6] = pal[173]; p[6, 6] = pal[173]
        p[2, 1] = pal[175]; p[6, 5] = pal[175]
    elif kind == "dirt":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[173]
        p[1, 3] = pal[172]; p[5, 1] = pal[172]; p[6, 6] = pal[172]
        p[2, 5] = pal[174]; p[4, 3] = pal[174]
    elif kind == "plank":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[122]
        for x in range(8):
            p[x, 0] = pal[121]; p[x, 4] = pal[121]
        p[2, 2] = pal[123]; p[6, 6] = pal[123]
        p[0, 1] = pal[120]; p[4, 5] = pal[120]
    elif kind == "marble":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[126]
        for x in range(8):
            p[x, 0] = pal[125]
        p[0, 4] = pal[125]; p[4, 4] = pal[125]
        p[2, 2] = pal[127]; p[6, 6] = pal[127]
    elif kind == "slate":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[162]
        for x in range(8):
            p[x, 0] = pal[161]; p[x, 4] = pal[161]
        p[3, 1] = pal[161]; p[3, 2] = pal[161]; p[7, 5] = pal[161]; p[7, 6] = pal[161]
        p[1, 1] = pal[163]; p[5, 5] = pal[163]
    elif kind == "pool":
        for y in range(8):
            for x in range(8):
                p[x, y] = pal[99]
        p[1, 2] = pal[100]; p[2, 2] = pal[100]; p[3, 2] = pal[101]
        p[5, 6] = pal[100]; p[6, 6] = pal[100]; p[7, 6] = pal[101]
    return sw


_TERRAIN_CACHE = {}


def paint_iso_terrain_layer(img, cell_kinds, pal, ox, oy):
    """Paint all isometric ground cells with exact 8x8 tile-periodic handcrafted textures (ZERO parity bloat!)."""
    W, H = img.size
    px = img.load()
    # Pre-build 8x8 pixel tables per kind used
    swatches = {}
    for k in set(cell_kinds.values()):
        sw = _make_terrain_8x8(k, pal)
        sp = sw.load()
        swatches[k] = [[sp[x, y] for x in range(8)] for y in range(8)]

    # Render an ID mask of which terrain kind covers each pixel
    kind_list = list(swatches.keys())
    k2id = {k: i + 1 for i, k in enumerate(kind_list)}
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for (u, v), k in sorted(cell_kinds.items(), key=lambda item: (item[0][0] + item[0][1], item[0][0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
        md.polygon(pts, fill=k2id[k])

    mpx = mask.load()
    tables = [None] + [swatches[k] for k in kind_list]
    for y in range(H):
        ym = y & 7
        for x in range(W):
            kid = mpx[x, y]
            if kid:
                px[x, y] = tables[kid][ym][x & 7]


def draw_textured_iso_diamond(d, cx, cy, kind, pal):
    """Fallback single-diamond painter (snaps pattern cleanly to global 8x8 coordinates)."""
    pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
    base_c = {"grass": pal[170], "cobble": pal[166], "sand": pal[174], "dirt": pal[173],
              "plank": pal[122], "marble": pal[126], "slate": pal[162], "pool": pal[99]}.get(kind, pal[166])
    d.polygon(pts, fill=base_c)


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


def _convex_hull_2d(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def mark_iso_prism_solid_px(solid_draw, u0, v0, du, dv, h_px, ox, oy, roof_pitch=0, top_margin=2):
    nx, ny = iso_to_px(u0, v0, ox, oy)
    ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
    wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
    h_eff = max(0, h_px - top_margin)
    pts = [
        (nx, ny), (ex, ey), (sx, sy), (wx, wy),
        (nx, ny - h_eff), (ex, ey - h_eff), (sx, sy - h_eff), (wx, wy - h_eff),
    ]
    if roof_pitch > 0:
        rp = max(0, roof_pitch - top_margin)
        mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - rp
        mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - rp
        pts.extend([(mx0, my0), (mx1, my1)])
    hull = _convex_hull_2d(pts)
    solid_draw.polygon(hull, fill=255)


def downsample_solid_mask(solid_px_img, grid_w, grid_h, threshold=10):
    px = solid_px_img.load()
    coll = Image.new("L", (grid_w, grid_h), 0)
    cpx = coll.load()
    for ty in range(grid_h):
        y0 = ty * 8
        for tx in range(grid_w):
            x0 = tx * 8
            cnt = 0
            for dy in range(8):
                for dx in range(8):
                    if px[x0 + dx, y0 + dy] > 0:
                        cnt += 1
            if cnt >= threshold:
                cpx[tx, ty] = 255
    return coll


def pack_coll_64(coll_img):
    px = coll_img.load()
    return [sum((1 << x) for x in range(64) if px[x, y] > 0) for y in range(64)]


def pack_coll_128(coll_img):
    cpx = coll_img.load()
    rows = []
    for y in range(128):
        lo = sum((1 << x) for x in range(64) if cpx[x, y] > 0)
        hi = sum((1 << (x - 64)) for x in range(64, 128) if cpx[x, y] > 0)
        rows.append((lo, hi))
    return rows


def pack_coll_192(coll_img):
    cpx = coll_img.load()
    rows = []
    for y in range(192):
        w0 = sum((1 << x) for x in range(64) if cpx[x, y] > 0)
        w1 = sum((1 << (x - 64)) for x in range(64, 128) if cpx[x, y] > 0)
        w2 = sum((1 << (x - 128)) for x in range(128, 192) if cpx[x, y] > 0)
        rows.append((w0, w1, w2))
    return rows


# ==============================================================================
# AUTOMATED BFS WALKABILITY VERIFIER (100% Connectivity Guarantee!)
# ==============================================================================
def verify_bfs_walkability(name, coll_rows, grid_size, spawn_wx, spawn_wy, targets):
    half = (grid_size * 8) // 2

    def is_walk(tx, ty):
        if tx < 0 or tx >= grid_size or ty < 0 or ty >= grid_size:
            return False
        if grid_size == 64:
            return ((coll_rows[ty] >> tx) & 1) == 0
        else:
            return ((coll_rows[ty][tx >> 6] >> (tx & 63)) & 1) == 0

    def to_tile(wx, wy):
        return ((wx + half) >> 3, (wy + half) >> 3)

    stx, sty = to_tile(spawn_wx, spawn_wy)
    assert is_walk(stx, sty), f"[BFS FAIL] {name}: Spawn ({spawn_wx},{spawn_wy}) -> tile ({stx},{sty}) is SOLID!"

    visited = {(stx, sty)}
    q = deque([(stx, sty)])
    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if (nx, ny) not in visited and is_walk(nx, ny):
                visited.add((nx, ny))
                q.append((nx, ny))

    all_ok = True
    for label, twx, twy in targets:
        ttx, tty = to_tile(twx, twy)
        # Check within 2-tile interaction radius of landmark
        found = any((ttx + dx, tty + dy) in visited for dx in range(-2, 3) for dy in range(-2, 3))
        if not found:
            print(f"[BFS FAIL] {name}: Cannot reach '{label}' at ({twx},{twy}) tile ({ttx},{tty})!")
            all_ok = False
    assert all_ok, f"BFS verification failed on {name}!"
    print(f"[BFS OK] {name:18s} | reachable={len(visited):5d} tiles | {len(targets)}/{len(targets)} landmarks verified!")
    return len(visited)


# ==============================================================================
# 5-ARCHETYPE MODULAR ISOMETRIC BUILDING & PROP LIBRARY (Hue-Shifted + AO + Cast Shadows!)
# ==============================================================================
def _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=1):
    """45-degree SE cast ground shadow (cool blue-purple shadow stripe aligned to iso grid!)."""
    ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
    # Offset right-down along +u (SE sunlight projection)
    ox_s = sh_len * 16
    oy_s = sh_len * 8
    poly = [(ex, ey), (ex + ox_s, ey + oy_s), (sx + ox_s, sy + oy_s), (sx, sy)]
    d.polygon(poly, fill=pal[110])


def _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, wall_style, pal):
    """Add stone foundation plinth, dark base AO line, under-eave AO shadow, & surface texture."""
    # Dark 1px base contact AO + stone foundation plinth (3px tall)
    d.polygon([(wx, wy), (sx, sy), (sx, sy - 4), (wx, wy - 4)], fill=pal[125], outline=pal[108])
    d.polygon([(sx, sy), (ex, ey), (ex, ey - 4), (sx, sy - 4)], fill=pal[124], outline=pal[108])
    d.line([(wx, wy), (sx, sy)], fill=pal[109], width=2)
    d.line([(sx, sy), (ex, ey)], fill=pal[108], width=2)
    # Dark under-eave AO band right beneath the roofline
    d.line([(wx, wy - h_px + 1), (sx, sy - h_px + 1)], fill=pal[109], width=2)
    d.line([(sx, sy - h_px + 1), (ex, ey - h_px + 1)], fill=pal[108], width=2)

    if wall_style == "plaster":
        # Dark timber corner beams + mid-beam
        d.line([(wx + 1, wy - 4), (wx + 1, wy - h_px + 1)], fill=pal[120], width=2)
        d.line([(sx, sy - 4), (sx, sy - h_px + 1)], fill=pal[120], width=2)
        d.line([(ex - 1, ey - 4), (ex - 1, ey - h_px + 1)], fill=pal[120], width=2)
    elif wall_style == "brick":
        # Subtle brick mortar bands on both walls
        for dy in range(8, h_px - 4, 6):
            d.line([(wx + 2, wy - dy), (sx - 2, sy - dy)], fill=pal[116], width=1)
            d.line([(sx + 2, sy - dy), (ex - 2, ey - dy)], fill=pal[109], width=1)
    elif wall_style == "wood":
        # Weathered horizontal timber plank seams
        for dy in range(6, h_px - 3, 5):
            d.line([(wx + 1, wy - dy), (sx - 1, sy - dy)], fill=pal[120], width=1)
            d.line([(sx + 1, sy - dy), (ex - 1, ey - dy)], fill=pal[108], width=1)
    elif wall_style == "stone":
        # Ashlar stone horizontal courses
        for dy in range(8, h_px - 4, 8):
            d.line([(wx + 1, wy - dy), (sx - 1, sy - dy)], fill=pal[125], width=1)
            d.line([(sx + 1, sy - dy), (ex - 1, ey - dy)], fill=pal[124], width=1)


def _draw_roof_shingles(d, nx, ny, ex, ey, sx, sy, wx, wy, h_px, roof_pitch, roof_ramp, pal):
    """Add shingle course lines + 1px warm sunlit ridge highlight on pitched roofs."""
    c_sh, c_mid, c_lit, c_rim = pal[roof_ramp], pal[roof_ramp + 1], pal[roof_ramp + 2], pal[roof_ramp + 3]
    mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - roof_pitch
    mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - roof_pitch
    # Crisp 1px warm top-left ridge rim highlight
    d.line([(mx0, my0 + 1), (mx1, my1 + 1)], fill=c_rim, width=1)
    d.line([(nx, ny - h_px), (mx0, my0)], fill=c_rim, width=1)
    # Overlapping shingle rows along front & back slopes
    for frac in (0.35, 0.68):
        p0x = int(mx0 + (wx - mx0) * frac); p0y = int(my0 + (wy - h_px - my0) * frac)
        p1x = int(mx1 + (sx - mx1) * frac); p1y = int(my1 + (sy - h_px - my1) * frac)
        d.line([(p0x, p0y), (p1x, p1y)], fill=c_sh, width=1)
        b0x = int(mx0 + (nx - mx0) * frac); b0y = int(my0 + (ny - h_px - my0) * frac)
        b1x = int(mx1 + (ex - mx1) * frac); b1y = int(my1 + (ey - h_px - my1) * frac)
        d.line([(b0x, b0y), (b1x, b1y)], fill=c_mid, width=1)


def draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, count, pal, glowing=True, y_off=8):
    fill_c = pal[106] if glowing else pal[76]
    hi_c = pal[107] if glowing else pal[75]
    for i in range(count):
        t0 = (i + 0.22) / count; t1 = (i + 0.72) / count
        x0 = int(wx + (sx - wx) * t0); y0 = int(wy + (sy - wy) * t0)
        x1 = int(wx + (sx - wx) * t1); y1 = int(wy + (sy - wy) * t1)
        d.polygon([(x0, y0 - y_off), (x1, y1 - y_off), (x1, y1 - y_off - 8), (x0, y0 - y_off - 8)], fill=fill_c, outline=pal[108])
        d.line([(x0 + 2, y0 - y_off - 6), (x1 - 2, y1 - y_off - 6)], fill=hi_c)


def draw_mod_cottage(d, cd, u0, v0, roof_ramp, pal, ox, oy, wall_style="plaster", chimney=True):
    """Archetype A: Detailed Village Cottage (2x2, h=24, shingle gable roof, chimney, warm lit windows, cast shadow)."""
    du, dv, h_px, pitch = 2, 2, 24, 16
    _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=1)
    w_ramp = 112 if wall_style == "plaster" else (116 if wall_style == "brick" else 120)
    nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
        d, u0, v0, du, dv, h_px,
        pal[roof_ramp + 1], pal[w_ramp + 2], pal[w_ramp + 1], pal[108],
        ox, oy, roof_pitch=pitch, c_roof_hi=pal[roof_ramp + 2], c_roof_sh=pal[roof_ramp]
    )
    _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, wall_style, pal)
    _draw_roof_shingles(d, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, roof_ramp, pal)
    # Wooden door + stone threshold on SW face
    mx, my = (wx + sx) // 2, (wy + sy) // 2
    d.polygon([(mx - 5, my - 3), (mx + 4, my + 2), (mx + 4, my - 13), (mx - 5, my - 18)], fill=pal[121], outline=pal[108])
    d.point([(mx + 1, my - 7)], fill=pal[158])  # Brass doorknob
    # Warm glowing windows on SE face
    draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=True, y_off=8)
    # Brick chimney poking above roof ridge
    if chimney:
        mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - pitch
        mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - pitch
        chx = (mx0 + mx1) // 2 + 4
        chy = (my0 + my1) // 2 + 2
        d.rectangle([chx - 3, chy - 8, chx + 3, chy + 1], fill=pal[117], outline=pal[108])
        d.rectangle([chx - 4, chy - 10, chx + 4, chy - 8], fill=pal[118], outline=pal[108])
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=pitch, top_margin=2)


def draw_mod_shop(d, cd, u0, v0, roof_ramp, awning_c, pal, ox, oy):
    """Archetype B: Wide Merchant Shop / Tavern (3x2, striped awning, hanging signboard, glowing storefront, crates)."""
    du, dv, h_px, pitch = 3, 2, 24, 16
    _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=1)
    nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
        d, u0, v0, du, dv, h_px,
        pal[roof_ramp + 1], pal[114], pal[113], pal[108],
        ox, oy, roof_pitch=pitch, c_roof_hi=pal[roof_ramp + 2], c_roof_sh=pal[roof_ramp]
    )
    _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, "plaster", pal)
    _draw_roof_shingles(d, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, roof_ramp, pal)
    # Striped fabric awning along full SW storefront + shadow underneath
    for i in range(6):
        t0 = i / 6.0; t1 = (i + 1) / 6.0
        ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 16
        ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 16
        d.polygon([(ax0, ay0), (ax1, ay1), (ax1 - 6, ay1 + 6), (ax0 - 6, ay0 + 6)],
                  fill=awning_c if (i % 2 == 0) else pal[115], outline=pal[108])
    # Double tavern door
    mx, my = (wx + sx) // 2, (wy + sy) // 2
    d.polygon([(mx - 7, my - 3), (mx + 5, my + 3), (mx + 5, my - 10), (mx - 7, my - 16)], fill=pal[121], outline=pal[108])
    # Hanging wooden shop signboard projecting off corner
    d.line([(sx, sy - 19), (sx + 8, sy - 23)], fill=pal[108], width=2)
    d.rectangle([sx + 2, sy - 21, sx + 9, sy - 14], fill=pal[157], outline=pal[108])
    draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=True, y_off=8)
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=pitch, top_margin=2)


def draw_mod_townhouse(d, cd, u0, v0, roof_ramp, pal, ox, oy, wall_style="brick"):
    """Archetype C: Tall 2-Story Townhouse (2x2, h=40, balcony rail, twin upper glowing windows, steep roof)."""
    du, dv, h_px, pitch = 2, 2, 40, 16
    _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=1)
    w_ramp = 116 if wall_style == "brick" else (124 if wall_style == "stone" else 112)
    nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
        d, u0, v0, du, dv, h_px,
        pal[roof_ramp + 1], pal[w_ramp + 2], pal[w_ramp + 1], pal[108],
        ox, oy, roof_pitch=pitch, c_roof_hi=pal[roof_ramp + 2], c_roof_sh=pal[roof_ramp]
    )
    _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, wall_style, pal)
    _draw_roof_shingles(d, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, roof_ramp, pal)
    # Timber story-divider belt & wooden balcony rail on SW upper story
    d.line([(wx, wy - 20), (sx, sy - 20)], fill=pal[120], width=3)
    d.line([(sx, sy - 20), (ex, ey - 20)], fill=pal[108], width=3)
    d.line([(wx + 2, wy - 26), (sx - 2, sy - 26)], fill=pal[122], width=2)
    # Lower arched door + upper glowing windows on both stories
    mx, my = (wx + sx) // 2, (wy + sy) // 2
    d.polygon([(mx - 5, my - 3), (mx + 4, my + 2), (mx + 4, my - 13), (mx - 5, my - 18)], fill=pal[120], outline=pal[108])
    draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, 2, pal, glowing=True, y_off=25)
    draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=True, y_off=8)
    draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=True, y_off=25)
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=pitch, top_margin=2)


def draw_mod_warehouse(d, cd, u0, v0, roof_ramp, pal, ox, oy):
    """Archetype D: Weathered Timber Dock Warehouse / Shed (2x2, h=24, plank walls, double cargo doors, flat-sloped roof)."""
    du, dv, h_px = 2, 2, 24
    _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=1)
    nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
        d, u0, v0, du, dv, h_px,
        pal[roof_ramp + 2], pal[122], pal[121], pal[108],
        ox, oy, roof_pitch=0
    )
    _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, "wood", pal)
    # Roof batten ribs + top-left warm rim highlight
    d.line([(nx, ny - h_px + 1), (ex, ey - h_px + 1)], fill=pal[roof_ramp + 3], width=1)
    d.line([(nx, ny - h_px + 1), (wx, wy - h_px + 1)], fill=pal[roof_ramp + 3], width=1)
    for frac in (0.33, 0.66):
        p0x = int(nx + (ex - nx) * frac); p0y = int(ny + (ey - ny) * frac) - h_px
        p1x = int(wx + (sx - wx) * frac); p1y = int(wy + (sy - wy) * frac) - h_px
        d.line([(p0x, p0y), (p1x, p1y)], fill=pal[roof_ramp], width=1)
    # Cross-braced cargo double door on SW wall
    mx, my = (wx + sx) // 2, (wy + sy) // 2
    d.polygon([(mx - 9, my - 5), (mx + 7, my + 3), (mx + 7, my - 13), (mx - 9, my - 21)], fill=pal[120], outline=pal[108])
    d.line([(mx - 9, my - 5), (mx + 7, my - 13)], fill=pal[122], width=1)
    d.line([(mx - 9, my - 21), (mx + 7, my + 3)], fill=pal[122], width=1)
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=0, top_margin=2)


def draw_iso_tree_rich(d, cd, u, v, pal, ox, oy, citrus=False):
    """Rich 2.5D Isometric Tree with SE cast shadow, layered hue-shifted canopy, optional bright tangerines!"""
    cx, cy = iso_to_px(u, v, ox, oy)
    d.ellipse([cx - 6, cy - 2, cx + 18, cy + 8], fill=pal[110])  # SE cast shadow
    d.rectangle([cx - 3, cy - 12, cx + 3, cy + 4], fill=pal[121], outline=pal[108])
    d.ellipse([cx - 15, cy - 32, cx + 15, cy - 6], fill=pal[176], outline=pal[108])
    d.ellipse([cx - 14, cy - 31, cx + 12, cy - 9], fill=pal[169])
    d.ellipse([cx - 11, cy - 30, cx + 6, cy - 14], fill=pal[170])
    d.ellipse([cx - 8, cy - 28, cx, cy - 20], fill=pal[171])
    if citrus:
        for ox_c, oy_c in [(-8, -22), (3, -24), (-2, -15), (7, -17), (-9, -14)]:
            d.rectangle([cx + ox_c, cy + oy_c, cx + ox_c + 2, cy + oy_c + 2], fill=pal[178])
            d.point([(cx + ox_c, cy + oy_c)], fill=pal[179])
    cd.ellipse([cx - 15, cy - 32, cx + 15, cy + 6], fill=255)


def draw_iso_palm_rich(d, cd, u, v, pal, ox, oy):
    cx, cy = iso_to_px(u, v, ox, oy)
    d.ellipse([cx - 4, cy - 1, cx + 16, cy + 7], fill=pal[110])
    d.rectangle([cx - 3, cy - 20, cx + 3, cy + 4], fill=pal[121], outline=pal[108])
    top_y = cy - 20
    for fdx, fdy in [(-16, 4), (16, 4), (-12, -8), (12, -8), (0, -12)]:
        d.line([(cx, top_y), (cx + fdx, top_y + fdy)], fill=pal[168], width=5)
        d.line([(cx, top_y), (cx + fdx, top_y + fdy)], fill=pal[170], width=2)
    cd.ellipse([cx - 12, cy - 28, cx + 12, cy + 5], fill=255)


def draw_prop_lamp(d, cd, u, v, pal, ox, oy):
    """Collision-safe iron streetlamp with warm glowing emissive lantern (indices 105..107)!"""
    cx, cy = iso_to_px(u, v, ox, oy)
    d.ellipse([cx - 2, cy - 1, cx + 8, cy + 4], fill=pal[110])
    d.rectangle([cx - 1, cy - 20, cx + 1, cy + 1], fill=pal[108])
    d.rectangle([cx - 4, cy - 25, cx + 4, cy - 19], fill=pal[105], outline=pal[108])
    d.rectangle([cx - 2, cy - 24, cx + 2, cy - 20], fill=pal[107])
    cd.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=255)


def draw_prop_crates(d, cd, u, v, pal, ox, oy):
    """Wooden barrel/crate dock cluster."""
    cx, cy = iso_to_px(u, v, ox, oy)
    d.ellipse([cx - 4, cy - 1, cx + 12, cy + 5], fill=pal[110])
    d.rectangle([cx - 8, cy - 9, cx, cy + 2], fill=pal[122], outline=pal[108])
    d.line([(cx - 8, cy - 9), (cx, cy + 2)], fill=pal[120])
    d.ellipse([cx, cy - 7, cx + 8, cy + 3], fill=pal[121], outline=pal[108])
    d.line([(cx + 1, cy - 3), (cx + 7, cy - 3)], fill=pal[108])
    cd.rectangle([cx - 8, cy - 8, cx + 8, cy + 4], fill=255)


def draw_prop_boulder(d, cd, u, v, pal, ox, oy):
    cx, cy = iso_to_px(u, v, ox, oy)
    d.ellipse([cx - 8, cy - 1, cx + 16, cy + 7], fill=pal[110])
    d.ellipse([cx - 14, cy - 12, cx + 14, cy + 6], fill=pal[161], outline=pal[108])
    d.ellipse([cx - 10, cy - 11, cx + 6, cy - 1], fill=pal[162])
    d.ellipse([cx - 7, cy - 10, cx + 1, cy - 5], fill=pal[163])
    cd.ellipse([cx - 14, cy - 12, cx + 14, cy + 6], fill=255)


def fill_animated_ocean_bg(W, H, pal):
    """Fill a full canvas with an 8x8 tile-periodic shimmering ocean (animated indices 96..101 -> 1 unique tile!)."""
    sea_pat = Image.new("RGB", (8, 8), pal[98])
    sd = ImageDraw.Draw(sea_pat)
    sd.line([(0, 0), (7, 0)], fill=pal[97])
    sd.line([(1, 4), (6, 4)], fill=pal[99])
    sd.line([(2, 3), (5, 3)], fill=pal[100])
    sd.point([(3, 3)], fill=pal[101])
    img = Image.new("RGB", (W, H), pal[98])
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            img.paste(sea_pat, (x, y))
    return img


def draw_iso_coast_water(d, v_sea_start, ox, oy, pal):
    p0 = iso_to_px(-6, v_sea_start, ox, oy); p1 = iso_to_px(24, v_sea_start, ox, oy)
    d.polygon([p0, p1, (512, 512), (0, 512), (0, p0[1])], fill=pal[98])
    q0 = iso_to_px(-6, v_sea_start + 1.4, ox, oy); q1 = iso_to_px(24, v_sea_start + 1.4, ox, oy)
    d.polygon([p0, p1, q1, q0], fill=pal[99])
    d.line([p0, p1], fill=pal[103], width=3)
    d.line([(p0[0], p0[1] + 3), (p1[0], p1[1] + 3)], fill=pal[102], width=2)
    for y in range(180, 508, 16):
        for x in range((y // 16 % 2) * 16, 500, 32):
            if y > (p0[1] + (x - p0[0]) // 2) + 14:
                d.line([(x, y), (x + 10, y)], fill=pal[99], width=2)
                d.line([(x + 2, y - 1), (x + 7, y - 1)], fill=pal[100], width=1)
                d.line([(x + 3, y + 3), (x + 11, y + 3)], fill=pal[97], width=1)


# ==============================================================================
# ISLAND 1: FOOSHA VILLAGE (512x512 — Upgraded Visuals, Windmill + Partys Bar + Cottages!)
# ==============================================================================
def build_iso_foosha(pal):
    pat = Image.new("RGB", (32, 16), pal[170])
    pd = ImageDraw.Draw(pat)
    pd.line([(6, 5), (7, 3)], fill=pal[169]); pd.line([(8, 5), (9, 3)], fill=pal[168])
    pd.line([(22, 13), (23, 11)], fill=pal[169]); pd.line([(24, 13), (25, 11)], fill=pal[168])
    pd.point([(3, 11), (15, 3), (27, 5), (17, 12), (12, 8)], fill=pal[171])

    img = Image.new("RGB", (512, 512), pal[170])
    for y in range(0, 512, 16):
        for x in range(0, 512, 32):
            img.paste(pat, (x, y))

    d = ImageDraw.Draw(img)
    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 48

    draw_iso_coast_water(d, 15, ox, oy, pal)
    b0 = iso_to_px(-6, 13, ox, oy); b1 = iso_to_px(24, 13, ox, oy)
    b2 = iso_to_px(24, 15, ox, oy); b3 = iso_to_px(-6, 15, ox, oy)
    d.polygon([b0, b1, b2, b3], fill=pal[174]); d.line([b0, b1], fill=pal[173], width=2)

    for u in range(2, 15):
        for v in range(4, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v <= 12:
                in_plaza = (5 <= u <= 11 and 5 <= v <= 11) or (7 <= u <= 9 and 11 <= v <= 14)
                if in_plaza:
                    draw_textured_iso_diamond(d, cx, cy, "cobble", pal)
                elif (u * 5 + v * 3) % 7 == 0:
                    d.rectangle([cx - 2, cy - 1, cx, cy + 1], fill=pal[106]); d.point([(cx + 3, cy + 1)], fill=pal[129])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    # Wooden Pier
    for v in range(14, 21):
        for u in range(7, 10):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v >= 16:
                d.rectangle([cx - 13, cy + 2, cx - 9, cy + 13], fill=pal[120], outline=pal[108])
                d.rectangle([cx + 9, cy + 2, cx + 13, cy + 13], fill=pal[120], outline=pal[108])
            draw_textured_iso_diamond(d, cx, cy, "plank", pal)
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)
    p_w = iso_to_px(7, 21, ox, oy); p_s = iso_to_px(10, 21, ox, oy); p_e = iso_to_px(10, 15, ox, oy)
    d.polygon([p_w, p_s, (p_s[0], p_s[1] + 6), (p_w[0], p_w[1] + 6)], fill=pal[121], outline=pal[108])
    d.polygon([p_s, p_e, (p_e[0], p_e[1] + 6), (p_s[0], p_s[1] + 6)], fill=pal[120], outline=pal[108])

    f_sil = Image.new("L", (512, 512), 0)
    fsd = ImageDraw.Draw(f_sil)

    # Hero Landmark 1: Foosha Windmill Tower (textured stone/plaster + glowing windows + lattice blades + cast shadow)
    _draw_cast_shadow_iso(d, 3, 3, 3, 2, pal, ox, oy, sh_len=1)
    nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
        d, 3, 3, 3, 2, 32, pal[129], pal[114], pal[113], pal[108], ox, oy, 14, pal[130], pal[128]
    )
    _draw_wall_details(d, wx, wy, sx, sy, ex, ey, 32, "plaster", pal)
    _draw_roof_shingles(d, nx, ny, ex, ey, sx, sy, wx, wy, 32, 14, 128, pal)
    draw_iso_wall_windows(d, wx, wy, sx, sy, 32, 2, pal, glowing=True)
    wcx, wcy = (wx + sx) // 2 - 4, (wy + sy) // 2 - 30
    for rdx, rdy in [(-20, -14), (20, 14), (16, -16), (-16, 16)]:
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[108], width=5)
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[122], width=3)
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[115], width=1)
    d.ellipse([wcx - 4, wcy - 4, wcx + 4, wcy + 4], fill=pal[130], outline=pal[108])
    mark_iso_prism_solid_px(fsd, 3, 3, 3, 2, 32, ox, oy, roof_pitch=14)

    # Hero Landmark 2: Partys Bar (Green-roofed Tavern Shop with striped red/cream awning & signboard!)
    draw_mod_shop(d, fsd, 8, 2, 136, pal[130], pal, ox, oy)

    # Dock Warehouse Shed + Props
    draw_prop_crates(d, fsd, 12, 9, pal, ox, oy)
    draw_prop_lamp(d, fsd, 6, 11, pal, ox, oy)
    draw_prop_lamp(d, fsd, 10, 11, pal, ox, oy)

    for tu, tv in [(1, 6), (1, 9), (1, 12), (14, 4), (15, 7), (15, 11), (4, 1), (13, 2)]:
        draw_iso_tree_rich(d, fsd, tu, tv, pal, ox, oy)

    sil_64 = downsample_solid_mask(f_sil, 64, 64, threshold=12)
    cpx = coll.load(); spx = sil_64.load()
    for yy in range(64):
        for xx in range(64):
            if spx[xx, yy] > 0:
                cpx[xx, yy] = 255

    save_bg_8bpp("bg_foosha", img, pal, allow_transparent=False, max_tiles=490)
    rows = pack_coll_64(coll)
    verify_bfs_walkability("Foosha Village", rows, 64, -16, -78, [
        ("Makino", 48, -78), ("Woop Slap", -32, -102), ("Dadan", 0, -38), ("Harbor Pier", -150, 2)
    ])
    return rows


# ==============================================================================
# ISLAND 2: SHELLS TOWN (1024x1024 — Upgraded Modular Buildings, AO, Shadows & Towers!)
# ==============================================================================
def build_iso_shells_town(pal):
    W, H = 1024, 1024
    ox, oy = 512, 48
    img = fill_animated_ocean_bg(W, H, pal)
    d = ImageDraw.Draw(img)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    land = set()
    for u in range(6, 45):
        for v in range(6, 47):
            s = u + v; diff = u - v
            if 18 <= s <= 89 and -24 <= diff <= 25:
                if u >= 41 and v >= 35:
                    continue
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in land:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 24), (cx - 16, cy + 16)], fill=pal[173], outline=pal[108])
            d.line([(cx - 16, cy + 16), (cx, cy + 24)], fill=pal[103], width=2)
        if (u + 1, v) not in land:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 16), (cx, cy + 24)], fill=pal[172], outline=pal[108])
            d.line([(cx, cy + 24), (cx + 16, cy + 16)], fill=pal[102], width=2)

    def is_upper_plateau(u, v): return (10 <= u <= 31) and (8 <= v <= 26)
    def is_exec_yard(u, v): return (16 <= u <= 26) and (29 <= v <= 40)
    def is_town_road(u, v):
        return (29 <= u <= 31 and 27 <= v <= 44) or (36 <= v <= 37 and 29 <= u <= 41) or (33 <= v <= 35 and 26 <= u <= 29)

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_upper_plateau(u, v): cell_kinds[(u, v)] = "marble"
        elif is_exec_yard(u, v):   cell_kinds[(u, v)] = "sand"
        elif is_town_road(u, v):   cell_kinds[(u, v)] = "cobble"
        else:                      cell_kinds[(u, v)] = "grass"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    for u in range(41, 46):
        for v in range(35, 38):
            cell_kinds[(u, v)] = "plank"
    paint_iso_terrain_layer(img, cell_kinds, pal, ox, oy)
    p_n = iso_to_px(45.5, 34.5, ox, oy); p_e = iso_to_px(45.5, 37.5, ox, oy); p_w = iso_to_px(40.5, 37.5, ox, oy)
    d.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=pal[121], outline=pal[108])
    d.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=pal[120], outline=pal[108])
    mark_ground_px(39, 35, 7, 3, 0)

    def draw_iso_hq_barracks(u0, v0, roof_ramp):
        du, dv, h_px = 3, 2, 32
        _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=1)
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_px, pal[roof_ramp + 2], pal[126], pal[125], pal[108], ox, oy, roof_pitch=0
        )
        _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, "stone", pal)
        d.line([(nx, ny - h_px + 1), (ex, ey - h_px + 1)], fill=pal[roof_ramp + 3], width=1)
        draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, 2, pal, glowing=False, y_off=8)
        draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, 2, pal, glowing=False, y_off=20)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=False, y_off=8)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=False, y_off=20)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=0, top_margin=2)

    def draw_iso_shell_tower(u, v, r_bot, r_top, height, with_flag=False):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - r_bot + 4, cy - 4, cx + r_bot + 10, cy + 6], fill=pal[110])
        d.polygon([(cx - r_bot, cy), (cx - r_top, cy - height), (cx + r_top, cy - height), (cx + r_bot, cy)], fill=pal[146], outline=pal[108])
        d.polygon([(cx + 3, cy), (cx + 2, cy - height), (cx + r_top, cy - height), (cx + r_bot, cy)], fill=pal[145])
        for s_off in range(10, height - 6, 12):
            frac = s_off / float(height)
            rw = int(r_bot + (r_top - r_bot) * frac)
            d.line([(cx - rw + 2, cy - s_off + 4), (cx + rw - 2, cy - s_off - 5)], fill=pal[144], width=3)
            d.line([(cx - rw + 2, cy - s_off + 1), (cx + rw - 2, cy - s_off - 8)], fill=pal[147], width=1)
        d.ellipse([cx - r_top, cy - height - 5, cx + r_top, cy - height + 5], fill=pal[147], outline=pal[108])
        if with_flag:
            d.line([(cx, cy - height), (cx, cy - height - 16)], fill=pal[108], width=2)
            d.polygon([(cx, cy - height - 16), (cx + 14, cy - height - 12), (cx, cy - height - 8)], fill=pal[127], outline=pal[108])
            d.ellipse([cx + 4, cy - height - 14, cx + 8, cy - height - 10], fill=pal[145])
        cd.polygon([(cx - r_bot - 2, cy + 4), (cx - r_top - 2, cy - height - 4),
                    (cx + r_top + 2, cy - height - 4), (cx + r_bot + 2, cy + 4)], fill=255)

    def draw_iso_wall(u0, v0, du, dv, h_px=16):
        draw_iso_prism(d, u0, v0, du, dv, h_px, pal[126], pal[125], pal[124], pal[108], ox, oy)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=0, top_margin=1)

    objs = []
    objs.append((24, lambda: draw_iso_hq_barracks(12, 13, 144)))
    objs.append((26, lambda: draw_iso_hq_barracks(17, 13, 144)))
    objs.append((28, lambda: draw_iso_shell_tower(25, 14, 13, 8, 36, with_flag=True)))
    objs.append((30, lambda: draw_iso_shell_tower(28, 18, 13, 8, 36)))
    objs.append((31, lambda: draw_iso_hq_barracks(12, 20, 144)))
    objs.append((34, lambda: draw_iso_hq_barracks(17, 20, 144)))
    objs.append((36, lambda: draw_iso_hq_barracks(22, 20, 144)))

    objs.append((42, lambda: draw_iso_wall(11, 26, 17, 2, 16)))
    def draw_grand_stairs():
        mark_ground_px(29, 24, 3, 6, 0)
    objs.append((44, draw_grand_stairs))
    objs.append((32, lambda: draw_iso_shell_tower(29, 21, 13, 8, 36)))

    objs.append((50, lambda: draw_iso_wall(14, 28, 2, 13, 16)))
    def draw_zoro_platform():
        draw_iso_prism(d, 20, 34, 3, 3, 8, pal[122], pal[121], pal[120], pal[108], ox, oy)
        zx, zy = iso_to_px(21, 35, ox, oy)
        d.rectangle([zx - 3, zy - 34, zx + 3, zy - 2], fill=pal[121], outline=pal[108])
        d.rectangle([zx - 14, zy - 24, zx + 14, zy - 19], fill=pal[121], outline=pal[108])
        mark_iso_prism_solid_px(cd, 20, 34, 3, 3, 8, ox, oy, roof_pitch=0, top_margin=1)
        cd.rectangle([zx - 14, zy - 34, zx + 14, zy], fill=255)
    objs.append((55, draw_zoro_platform))
    objs.append((60, lambda: draw_iso_wall(16, 40, 10, 2, 16)))

    # Varied Lower Town Archetypes seated 100% inside pure grass blocks (zero cliff/road/shadow overlaps -> <= 480 tiles!)
    objs.append((66, lambda: draw_mod_townhouse(d, cd, 36, 27, 128, pal, ox, oy, "brick")))
    objs.append((70, lambda: draw_mod_cottage(d, cd, 40, 27, 128, pal, ox, oy, "plaster")))
    objs.append((72, lambda: draw_mod_shop(d, cd, 35, 32, 128, pal[130], pal, ox, oy)))  # Food Foo Tavern!
    objs.append((76, lambda: draw_mod_warehouse(d, cd, 40, 31, 128, pal, ox, oy)))      # Marine Harbor Warehouse!
    objs.append((80, lambda: draw_mod_townhouse(d, cd, 34, 40, 128, pal, ox, oy, "brick")))
    objs.append((74, lambda: draw_mod_cottage(d, cd, 26, 43, 128, pal, ox, oy, "plaster")))

    # Streetlamps cleanly centered on cobble avenues
    for lu, lv in [(30, 35), (30, 40)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: draw_prop_lamp(d, cd, lu, lv, pal, ox, oy)))

    for tu, tv in [(36, 17), (39, 21), (42, 24)]:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv: draw_iso_tree_rich(d, cd, tu, tv, pal, ox, oy)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(40, 35, 6, 3, 0)

    save_bg_8bpp("bg_shells_town", img, pal, allow_transparent=False, max_tiles=490)
    coll_128 = downsample_solid_mask(solid_px, 128, 128, threshold=10)
    rows = pack_coll_128(coll_128)
    verify_bfs_walkability("Shells Town", rows, 128, 96, 160, [
        ("Harbor", 16, 110), ("Food Foo Tavern", -32, 70), ("Exec Platform", -192, -10), ("Marine Base", 80, -100)
    ])
    return rows


# ==============================================================================
# 1536x1536 ISLAND 1: ORANGE TOWN (Full East Blue Rework, <= 490 Tiles!)
#   Spawn: SE Wooden Harbor Pier -> (wx=256, wy=272) [u=65, v=49]
#   Landmarks: Harbor Plaza, Buggy's Big Top Ship, Chouchou's Pet Shop, Buggy's Town Hall
# ==============================================================================
def build_iso_orange_town_1536(pal):
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_animated_ocean_bg(W, H, pal)
    d = ImageDraw.Draw(img)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    # Grand Rounded Island centered around (45, 45)
    land = set()
    for u in range(18, 66):
        for v in range(18, 66):
            s = u + v; diff = u - v
            if 44 <= s <= 122 and -32 <= diff <= 32:
                if u >= 58 and v >= 42:
                    continue  # SE Harbor Cove for Long Pier & Buggy's Big Top Ship!
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    # Coastal rim drop-offs with animated foam edges
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in land:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 16), (cx - 16, cy + 8)], fill=pal[173], outline=pal[108])
            d.line([(cx - 16, cy + 8), (cx, cy + 16)], fill=pal[103], width=2)
        if (u + 1, v) not in land:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 8), (cx, cy + 16)], fill=pal[172], outline=pal[108])
            d.line([(cx, cy + 16), (cx + 16, cy + 8)], fill=pal[102], width=2)

    def is_town_paved(u, v):
        if 25 <= u <= 57 and 24 <= v <= 54:
            return True
        if 29 <= u <= 32 and 53 <= v <= 58:
            return True
        if 48 <= u <= 58 and 48 <= v <= 56:
            return True
        return False

    def is_sandy_beach(u, v):
        if v >= 56 or (u >= 59 and v >= 38):
            return True
        return any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_town_paved(u, v):    cell_kinds[(u, v)] = "cobble"
        elif is_sandy_beach(u, v): cell_kinds[(u, v)] = "sand"
        else:                      cell_kinds[(u, v)] = "grass"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    for u in range(52, 68):
        for v in range(48, 51):
            cell_kinds[(u, v)] = "plank"
    paint_iso_terrain_layer(img, cell_kinds, pal, ox, oy)
    p_n = iso_to_px(67.5, 47.5, ox, oy); p_e = iso_to_px(67.5, 50.5, ox, oy); p_w = iso_to_px(51.5, 50.5, ox, oy)
    d.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=pal[121], outline=pal[108])
    d.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=pal[120], outline=pal[108])
    mark_ground_px(51, 48, 17, 3, 0)

    def draw_buggy_town_hall(u0, v0):
        du, dv, h_px = 4, 3, 32
        _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=2)
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_px, pal[150], pal[114], pal[113], pal[108], ox, oy, roof_pitch=0
        )
        _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, "stone", pal)
        d.line([(nx, ny - h_px + 1), (ex, ey - h_px + 1)], fill=pal[151], width=2)
        draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, 3, pal, glowing=True, y_off=8)
        draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, 3, pal, glowing=True, y_off=22)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=True, y_off=8)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 2, pal, glowing=True, y_off=22)
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
        d.rectangle([rcx - 12, rcy - 16, rcx + 12, rcy + 2], fill=pal[126], outline=pal[108])
        d.ellipse([rcx - 14, rcy - 26, rcx + 14, rcy - 12], fill=pal[127], outline=pal[108])
        d.ellipse([rcx - 6, rcy - 30, rcx + 6, rcy - 22], fill=pal[158], outline=pal[108])
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px + 20, ox, oy, roof_pitch=0, top_margin=2)

    def draw_buggy_big_top_ship(u0, v0):
        du, dv, h_hull = 4, 2, 16
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_hull, pal[122], pal[121], pal[120], pal[108], ox, oy, roof_pitch=0
        )
        cx, cy = (nx + sx) // 2, (ny + sy) // 2 - h_hull
        r, hw, hp = 18, 10, 38
        d.rectangle([cx - r, cy - hw, cx + r, cy], fill=pal[130], outline=pal[108])
        for off in (-12, -2, 8):
            d.rectangle([cx + off, cy - hw, cx + off + 5, cy], fill=pal[127])
        d.polygon([(cx - r, cy - hw), (cx, cy - hp), (cx + r, cy - hw)], fill=pal[130], outline=pal[108])
        d.polygon([(cx - 9, cy - hw), (cx, cy - hp), (cx - 1, cy - hw)], fill=pal[127], outline=pal[108])
        d.polygon([(cx + 4, cy - hw), (cx, cy - hp), (cx + 11, cy - hw)], fill=pal[127], outline=pal[108])
        d.line([(cx, cy - hp), (cx, cy - hp - 10)], fill=pal[108], width=2)
        d.polygon([(cx, cy - hp - 10), (cx + 12, cy - hp - 7), (cx, cy - hp - 4)], fill=pal[158], outline=pal[108])
        bx, by = (nx + wx) // 2 - 4, (ny + wy) // 2 - h_hull - 4
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=pal[127], outline=pal[108])
        d.ellipse([bx - 12, by - 4, bx - 4, by + 4], fill=pal[130], outline=pal[108])
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_hull + 36, ox, oy, roof_pitch=0, top_margin=2)

    objs = []
    # Surrounding pine hills
    for tu, tv in [(27, 22), (32, 21), (37, 21), (42, 21), (47, 21), (51, 22),
                   (21, 28), (21, 35), (21, 42), (21, 49), (59, 31), (60, 34)]:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv: draw_iso_tree_rich(d, cd, tu, tv, pal, ox, oy)))

    # All 5 Distinct Archetypes with Orange Town's Signature Palette (Terracotta Townhouses, Crimson Cottages, Striped Shops, Timber Warehouses!)
    for hu, hv, kind, rr in [
        (29, 28, "townhouse", 132), (34, 28, "cottage", 128),   (39, 28, "townhouse", 132),
        (44, 28, "shop", 128),      (50, 28, "townhouse", 132),
        # West Boulevard
        (28, 33, "cottage", 128),   (28, 39, "townhouse", 132),
        # East Dense District (wide walkable alleys!)
        (44, 35, "townhouse", 132), (49, 35, "cottage", 128),   (52, 39, "warehouse", 132),
        (44, 42, "cottage", 128),   (49, 42, "townhouse", 132),
        # South Harbor Row
        (38, 48, "cottage", 128),   (43, 47, "warehouse", 132),
    ]:
        if kind == "townhouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_townhouse(d, cd, hu, hv, rr, pal, ox, oy, "brick")))
        elif kind == "cottage":
            objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rr=rr: draw_mod_cottage(d, cd, hu, hv, rr, pal, ox, oy, "plaster")))
        elif kind == "shop":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_shop(d, cd, hu, hv, rr, pal[130], pal, ox, oy)))
        elif kind == "warehouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_warehouse(d, cd, hu, hv, rr, pal, ox, oy)))

    # Hero Landmark 1: Chouchou's Pet Food Shop right on Central Plaza!
    objs.append((76, lambda: draw_mod_shop(d, cd, 36, 36, 128, pal[130], pal, ox, oy)))
    # Hero Landmark 2: Buggy's Occupied Turquoise Town Hall (SW Plaza, 100% pure cobble!)
    objs.append((84, lambda: draw_buggy_town_hall(30, 44)))
    # Hero Landmark 3: Buggy's Big Top Ship moored cleanly in SE Harbor Cove!
    objs.append((112, lambda: draw_buggy_big_top_ship(64, 45)))

    # Collision-Safe Street Lamps, Crates, Beach Palms & Boulders
    for lu, lv in [(35, 42), (41, 44), (37, 44), (48, 45)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: draw_prop_lamp(d, cd, lu, lv, pal, ox, oy)))
    for pu, pv in [(34, 60), (39, 60), (45, 59)]:
        if (pu, pv) in land:
            objs.append((pu + pv, lambda pu=pu, pv=pv: draw_iso_palm_rich(d, cd, pu, pv, pal, ox, oy)))
    # Keep beach palms & crates cleanly seated on uniform terrain pads (<= 490 VRAM lock!)

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(51, 48, 17, 3, 0)

    save_bg_8bpp("bg_orange_town", img, pal, allow_transparent=False, max_tiles=490)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Orange Town 1536", rows, 192, 256, 200, [
        ("Harbor Plaza", 64, 128), ("Chouchou Pet Shop", 0, 16), ("Buggy Town Hall", -192, 80), ("North District", -32, -160)
    ])
    return rows


# ==============================================================================
# 1536x1536 ISLAND 2: SYRUP VILLAGE (Kaya's Hilltop Mansion + Pirate Battle Slopes!)
#   Spawn: South Cove Wooden Pier -> (wx=0, wy=336) [u=66, v=66]
#   Landmarks: South Pirate Slope, Village Square, Usopp's Hill, Kaya's Grand Mansion, North Cove
# ==============================================================================
def build_iso_syrup_village_1536(pal):
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_animated_ocean_bg(W, H, pal)
    d = ImageDraw.Draw(img)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    # Lush Coastal Island with Iconic Narrow North & South Pirate Battle Slopes!
    land = set()
    for u in range(18, 68):
        for v in range(18, 68):
            s = u + v; diff = u - v
            # Main highland oval (s=46..118)
            if 46 <= s <= 118 and -28 <= diff <= 28:
                land.add((u, v))
            # Steep South Pirate Battle Slope & Sandy Cove (u=54..66, v=54..66)
            elif 118 < s <= 130 and -8 <= diff <= 8:
                land.add((u, v))
            # Steep North Pirate Battle Slope & Sandy Cove (u=22..32, v=22..32)
            elif 36 <= s < 46 and -6 <= diff <= 6:
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    # Steep grassy coastal cliffs dropping to ocean foam
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in land:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 20), (cx - 16, cy + 12)], fill=pal[121], outline=pal[108])
            d.line([(cx - 16, cy + 12), (cx, cy + 20)], fill=pal[103], width=2)
        if (u + 1, v) not in land:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 12), (cx, cy + 20)], fill=pal[120], outline=pal[108])
            d.line([(cx, cy + 20), (cx + 16, cy + 12)], fill=pal[102], width=2)

    def is_mansion_estate(u, v): return (28 <= u <= 46) and (26 <= v <= 42)
    def is_stone_path(u, v):
        # Main Central Road from South Cove -> Village Square -> Kaya's Estate -> North Slope!
        if abs(u - v) <= 2 and 20 <= u <= 64 and 20 <= v <= 64:
            return True
        if 48 <= u <= 58 and 42 <= v <= 56:
            return True
        if 38 <= u <= 54 and 46 <= v <= 50:
            return True
        return False
    def is_cove_sand(u, v):
        s = u + v
        return (s >= 122) or (s <= 42)

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_mansion_estate(u, v): cell_kinds[(u, v)] = "marble"
        elif is_cove_sand(u, v):    cell_kinds[(u, v)] = "sand"
        elif is_stone_path(u, v):   cell_kinds[(u, v)] = "cobble"
        else:                       cell_kinds[(u, v)] = "grass"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    for u in range(64, 68):
        for v in range(64, 68):
            cell_kinds[(u, v)] = "plank"
    paint_iso_terrain_layer(img, cell_kinds, pal, ox, oy)
    mark_ground_px(62, 62, 6, 6, 0)

    def draw_kaya_mansion(u0, v0):
        """Hero Landmark: Kaya's Grand Hilltop Marble Mansion (Left/Right Wings + Tall Central Villa + Slate Roof!)."""
        # Central Grand Villa
        du, dv, h_px = 6, 4, 40
        _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=2)
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_px, pal[145], pal[126], pal[125], pal[108],
            ox, oy, roof_pitch=18, c_roof_hi=pal[146], c_roof_sh=pal[144]
        )
        _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, "stone", pal)
        _draw_roof_shingles(d, nx, ny, ex, ey, sx, sy, wx, wy, h_px, 18, 144, pal)
        # Grand Pillared Front Entrance & Tall Arched Glowing Windows
        draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, 4, pal, glowing=True, y_off=24)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 3, pal, glowing=True, y_off=10)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 3, pal, glowing=True, y_off=24)
        mx, my = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(mx - 10, my - 5), (mx + 8, my + 4), (mx + 8, my - 15), (mx - 10, my - 24)], fill=pal[144], outline=pal[108])
        # Golden Roof Spire Finial
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px - 18
        d.ellipse([rcx - 5, rcy - 7, rcx + 5, rcy + 1], fill=pal[158], outline=pal[108])
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=18, top_margin=2)

    def draw_estate_wall(u0, v0, du, dv):
        draw_iso_prism(d, u0, v0, du, dv, 12, pal[127], pal[126], pal[125], pal[108], ox, oy)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 12, ox, oy, roof_pitch=0, top_margin=1)

    objs = []
    # Kaya's Grand Mansion + Manicured Estate Perimeter Walls (wide south gate open!)
    objs.append((66, lambda: draw_kaya_mansion(33, 29)))
    objs.append((72, lambda: draw_estate_wall(28, 41, 8, 1)))
    objs.append((80, lambda: draw_estate_wall(41, 41, 6, 1)))

    # Peaceful Pastel Coastal Cottages, Shops, 2-Story Townhouses & Warehouse (100% pure-grass pads -> <= 485 tiles!)
    for hu, hv, kind, rr in [
        (32, 47, "cottage", 144),   (35, 52, "shop", 144),
        (55, 43, "townhouse", 144), (59, 43, "cottage", 144),
        (58, 51, "cottage", 144),   (39, 56, "warehouse", 144),
        (30, 54, "cottage", 144),   (55, 36, "cottage", 144),
    ]:
        if kind == "townhouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_townhouse(d, cd, hu, hv, rr, pal, ox, oy, "plaster")))
        elif kind == "cottage":
            objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rr=rr: draw_mod_cottage(d, cd, hu, hv, rr, pal, ox, oy, "plaster")))
        elif kind == "shop":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_shop(d, cd, hu, hv, rr, pal[145], pal, ox, oy)))
        elif kind == "warehouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_warehouse(d, cd, hu, hv, rr, pal, ox, oy)))

    # Streetlamps & Woodland Trees framing the slopes
    for lu, lv in [(48, 48), (50, 50), (54, 54), (44, 48)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: draw_prop_lamp(d, cd, lu, lv, pal, ox, oy)))
    for tu, tv in [(24, 34), (24, 42), (24, 50), (30, 22), (44, 22), (52, 26), (58, 32), (62, 42), (62, 50), (36, 60)]:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv: draw_iso_tree_rich(d, cd, tu, tv, pal, ox, oy)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(62, 62, 6, 6, 0)

    save_bg_8bpp("bg_syrup_village", img, pal, allow_transparent=False, max_tiles=490)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Syrup Village 1536", rows, 192, 0, 320, [
        ("South Pirate Slope", 0, 224), ("Village Square", 48, 48), ("Kaya's Mansion Gate", -16, -80), ("North Cove", 0, -352)
    ])
    return rows


# ==============================================================================
# 1536x1536 ISLAND 3: BARATIE FLOATING RESTAURANT SHIP (Open Sea + Battle Fin Decks!)
#   Spawn: South Boarding Gangplank Pier -> (wx=0, wy=272) [u=62, v=62]
#   Landmarks: Main Entry Pier, West Battle Fin Deck, East Battle Fin Deck, Fish-Head Bow, Upper Dining Hall
# ==============================================================================
def build_iso_baratie_1536(pal):
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_animated_ocean_bg(W, H, pal)
    d = ImageDraw.Draw(img)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    # Baratie Deck Layout: Main Oval Ship Deck + Massive East & West Deployable Wooden Battle Fins + South Entry Pier!
    deck = set()
    for u in range(28, 64):
        for v in range(28, 64):
            s = u + v; diff = u - v
            # Main Central Restaurant Ship Hull Platform
            if 68 <= s <= 114 and -12 <= diff <= 12:
                deck.add((u, v))
            # West Deployable Battle Fin Deck (Don Krieg & Gin fight deck!)
            elif 80 <= s <= 104 and -28 <= diff < -12:
                deck.add((u, v))
            # East Deployable Battle Fin Deck (Mihawk & Zoro duel deck!)
            elif 80 <= s <= 104 and 12 < diff <= 28:
                deck.add((u, v))
            # South Boarding Gangplank Pier
            elif 114 < s <= 126 and -3 <= diff <= 3:
                deck.add((u, v))
    sorted_deck = sorted(deck, key=lambda p: (p[0] + p[1], p[0]))

    # Deep Ship Timber Hull Drop-offs into Animated Ocean Surf!
    for (u, v) in sorted_deck:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in deck:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 20), (cx - 16, cy + 12)], fill=pal[121], outline=pal[108])
            d.line([(cx - 16, cy + 12), (cx, cy + 20)], fill=pal[103], width=2)
        if (u + 1, v) not in deck:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 12), (cx, cy + 20)], fill=pal[120], outline=pal[108])
            d.line([(cx, cy + 20), (cx + 16, cy + 12)], fill=pal[102], width=2)

    cell_kinds = {}
    for (u, v) in sorted_deck:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in deck for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        diff = u - v
        cell_kinds[(u, v)] = "marble" if (abs(diff) <= 10 and 74 <= u + v <= 108) else "plank"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    paint_iso_terrain_layer(img, cell_kinds, pal, ox, oy)

    def draw_baratie_restaurant_cabin(u0, v0):
        """Hero Landmark: Multi-Tier Ornate Baratie Ship Restaurant + Brass Dome + Striped Nautical Awnings!"""
        du, dv, h_px = 7, 7, 40
        _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=2)
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_px, pal[149], pal[126], pal[125], pal[108], ox, oy, roof_pitch=0
        )
        _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_px, "wood", pal)
        # Brass railing & warm glowing porthole windows on two decks
        draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, 4, pal, glowing=True, y_off=24)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 4, pal, glowing=True, y_off=10)
        draw_iso_wall_windows(d, sx, sy, ex, ey, h_px, 4, pal, glowing=True, y_off=24)
        # Red & White Nautical Striped Awnings over grand entry
        for i in range(6):
            t0 = i / 6.0; t1 = (i + 1) / 6.0
            ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 16
            ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 16
            d.polygon([(ax0, ay0), (ax1, ay1), (ax1 - 6, ay1 + 6), (ax0 - 6, ay0 + 6)],
                      fill=pal[130] if (i % 2 == 0) else pal[127], outline=pal[108])
        # Second-Tier Upper Cabin + Polished Brass Dome & Mast!
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
        d.ellipse([rcx - 28, rcy - 22, rcx + 28, rcy + 6], fill=pal[150], outline=pal[108])
        d.ellipse([rcx - 20, rcy - 34, rcx + 20, rcy - 10], fill=pal[158], outline=pal[108])
        d.ellipse([rcx - 10, rcy - 32, rcx + 6, rcy - 22], fill=pal[159])
        d.line([(rcx, rcy - 34), (rcx, rcy - 54)], fill=pal[108], width=3)
        d.polygon([(rcx, rcy - 54), (rcx + 20, rcy - 48), (rcx, rcy - 42)], fill=pal[130], outline=pal[108])
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px + 20, ox, oy, roof_pitch=0, top_margin=2)

    def draw_giant_fish_head_bow(u0, v0):
        """Iconic Giant Sculpted Teal Fish-Head Bow at the North Proo of Baratie!"""
        cx, cy = iso_to_px(u0, v0, ox, oy)
        d.ellipse([cx - 32, cy - 36, cx + 32, cy + 8], fill=pal[149], outline=pal[108])
        d.ellipse([cx - 26, cy - 32, cx + 20, cy + 2], fill=pal[150])
        d.ellipse([cx - 18, cy - 28, cx + 6, cy - 12], fill=pal[151])
        # Crimson open fish jaw + gleaming gold fish eyes!
        d.ellipse([cx - 18, cy - 10, cx + 18, cy + 6], fill=pal[129], outline=pal[108])
        d.ellipse([cx - 18, cy - 24, cx - 10, cy - 16], fill=pal[158], outline=pal[108])
        d.ellipse([cx + 10, cy - 24, cx + 18, cy - 16], fill=pal[158], outline=pal[108])
        cd.ellipse([cx - 32, cy - 36, cx + 32, cy + 8], fill=255)

    objs = []
    # Giant Fish-Head Bow on North Prow + Central 3-Tier Baratie Restaurant Cabin
    objs.append((70, lambda: draw_giant_fish_head_bow(37, 37)))
    objs.append((86, lambda: draw_baratie_restaurant_cabin(40, 40)))

    # Flanking Deck Service Cabins & Galley Sheds (using our modular archetypes!)
    objs.append((96, lambda: draw_mod_shop(d, cd, 48, 49, 128, pal[130], pal, ox, oy)))      # Outdoor Seafood Bar
    objs.append((94, lambda: draw_mod_warehouse(d, cd, 39, 50, 148, pal, ox, oy)))          # Galley Supply Cabin

    # Warm Deck Brass Lanterns & Cargo Barrels across the Battle Fin Decks!
    for lu, lv in [(54, 54), (58, 58), (34, 52), (52, 34), (44, 58), (58, 44)]:
        if (lu, lv) in deck:
            objs.append((lu + lv + 1, lambda lu=lu, lv=lv: draw_prop_lamp(d, cd, lu, lv, pal, ox, oy)))
    for cu, cv in [(32, 48), (54, 42)]:
        if (cu, cv) in deck:
            objs.append((cu + cv + 1, lambda cu=cu, cv=cv: draw_prop_crates(d, cd, cu, cv, pal, ox, oy)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(59, 59, 6, 6, 0)

    save_bg_8bpp("bg_baratie", img, pal, allow_transparent=False, max_tiles=490)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Baratie 1536", rows, 192, 0, 272, [
        ("Main Dining Entry", 0, 112), ("West Battle Fin", -288, 16), ("East Battle Fin", 288, 16), ("Fish-Head Prow", -128, -96)
    ])
    return rows


# ==============================================================================
# 1536x1536 ISLAND 4: ARLONG PARK & COCOYASHI VILLAGE (LOCKED UNDER 490 TILES!)
#   Spawn: SW Cocoyashi Sandy Harbor Pier -> (wx=-256, wy=288) [u=55, v=71]
#   Zones: Cocoyashi Stilt Cottages & Tangerine Groves -> Grand Road ->
#          Arlong Park Shark-Tooth Gate -> Grand Pool Courtyard -> 5-Tier Teal Pagoda!
# ==============================================================================
def build_iso_arlong_park_1536(pal):
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_animated_ocean_bg(W, H, pal)
    d = ImageDraw.Draw(img)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    # Split Tropical Island: SW Cocoyashi Village + NE Arlong Park Fortress joined by wide coastal causeway!
    land = set()
    for u in range(18, 68):
        for v in range(18, 70):
            s = u + v; diff = u - v
            # Main Island Body
            if 44 <= s <= 126 and -30 <= diff <= 30:
                # Carve a scenic cove between Cocoyashi and Arlong Park while keeping wide connecting avenue
                if u >= 58 and v >= 54:
                    continue
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in land:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 16), (cx - 16, cy + 8)], fill=pal[173], outline=pal[108])
            d.line([(cx - 16, cy + 8), (cx, cy + 16)], fill=pal[103], width=2)
        if (u + 1, v) not in land:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 8), (cx, cy + 16)], fill=pal[172], outline=pal[108])
            d.line([(cx, cy + 16), (cx + 16, cy + 8)], fill=pal[102], width=2)

    def is_arlong_courtyard(u, v): return (32 <= u <= 56) and (22 <= v <= 42)
    def is_arlong_pool(u, v): return (40 <= u <= 48) and (33 <= v <= 39)
    def is_village_road(u, v):
        # Road from SW Harbor Pier -> Cocoyashi Square -> Arlong Park Gate!
        if 42 <= u <= 46 and 42 <= v <= 64:
            return True
        if 34 <= u <= 56 and 52 <= v <= 55:
            return True
        return False
    def is_beach(u, v):
        return (v >= 62) or any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_arlong_pool(u, v):
            cell_kinds[(u, v)] = "pool"
            continue
        elif is_arlong_courtyard(u, v): cell_kinds[(u, v)] = "slate"
        elif is_village_road(u, v):     cell_kinds[(u, v)] = "dirt"
        elif is_beach(u, v):            cell_kinds[(u, v)] = "sand"
        else:                           cell_kinds[(u, v)] = "grass"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    for u in range(43, 46):
        for v in range(62, 70):
            cell_kinds[(u, v)] = "plank"
    paint_iso_terrain_layer(img, cell_kinds, pal, ox, oy)
    mark_ground_px(43, 60, 3, 10, 0)

    def draw_arlong_wall(u0, v0, du, dv):
        draw_iso_prism(d, u0, v0, du, dv, 16, pal[163], pal[162], pal[161], pal[108], ox, oy)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 16, ox, oy, roof_pitch=0, top_margin=1)

    def draw_arlong_5tier_pagoda(u0, v0):
        """Hero Landmark: Monumental 5-Tier Arlong Park Pagoda with Curved Teal Eaves & Crimson Shark Crest!"""
        # Base Fortress Pedestal (du=6, dv=4)
        du, dv, h_base = 6, 4, 24
        _draw_cast_shadow_iso(d, u0, v0, du, dv, pal, ox, oy, sh_len=2)
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_base, pal[149], pal[162], pal[161], pal[108], ox, oy, roof_pitch=0
        )
        _draw_wall_details(d, wx, wy, sx, sy, ex, ey, h_base, "stone", pal)
        cx = (nx + sx) // 2
        cy = (ny + sy) // 2 - h_base
        # 5 Stacked Pagoda Tiers rising dramatically toward the sky!
        tiers = [
            (44, 14, 12),
            (36, 12, 26),
            (28, 11, 39),
            (22, 10, 51),
            (14, 9,  62),
        ]
        for half_w, th, y_up in tiers:
            ty = cy - y_up
            # Wet slate wall core
            d.rectangle([cx - half_w + 5, ty, cx + half_w - 5, ty + th], fill=pal[162], outline=pal[108])
            d.rectangle([cx + 2, ty, cx + half_w - 5, ty + th], fill=pal[161])
            # Sweeping curved sea-teal pagoda roof eave with sunlit top highlight
            d.polygon([(cx - half_w - 4, ty + 2), (cx - half_w + 4, ty - 5),
                       (cx + half_w - 4, ty - 5), (cx + half_w + 4, ty + 2)],
                      fill=pal[150], outline=pal[108])
            d.line([(cx - half_w + 3, ty - 4), (cx + half_w - 3, ty - 4)], fill=pal[151], width=1)
        # Crimson Shark-Fin Banner & Golden Spire atop Tier 5!
        d.line([(cx, cy - 70), (cx, cy - 88)], fill=pal[158], width=2)
        d.polygon([(cx, cy - 87), (cx + 16, cy - 81), (cx, cy - 75)], fill=pal[130], outline=pal[108])
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_base + 54, ox, oy, roof_pitch=0, top_margin=2)

    objs = []
    # Arlong Park Fortress Perimeter Walls (wide Shark-Tooth Gateway open at u=42..46, v=42!)
    objs.append((76, lambda: draw_arlong_wall(32, 42, 9, 1)))
    objs.append((86, lambda: draw_arlong_wall(47, 42, 9, 1)))
    objs.append((64, lambda: draw_arlong_wall(32, 24, 1, 18)))
    # Monumental 5-Tier Arlong Park Pagoda overlooking the Swimming Pool Courtyard!
    objs.append((68, lambda: draw_arlong_5tier_pagoda(41, 25)))

    # Cocoyashi Village Modular Tropical Cottages (Golden Thatch), Tangerine Shop & Timber Warehouse -> <= 485 tiles!
    for hu, hv, kind, rr in [
        (32, 47, "cottage", 152),   (35, 57, "shop", 152),
        (50, 47, "cottage", 152),   (50, 57, "cottage", 152),
        (29, 57, "warehouse", 152), (55, 47, "cottage", 152),
    ]:
        if kind == "cottage":
            objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rr=rr: draw_mod_cottage(d, cd, hu, hv, rr, pal, ox, oy, "wood")))
        elif kind == "shop":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_shop(d, cd, hu, hv, rr, pal[134], pal, ox, oy)))
        elif kind == "warehouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rr=rr: draw_mod_warehouse(d, cd, hu, hv, rr, pal, ox, oy)))

    # Bell-mere's Lush Tangerine Orchards (Bright Citrus Trees!) + Coastal Palms
    for tu, tv in [(24, 44), (24, 48), (24, 52), (28, 44), (28, 48),
                   (56, 38), (60, 38), (60, 44), (36, 46), (52, 44)]:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv: draw_iso_tree_rich(d, cd, tu, tv, pal, ox, oy, citrus=True)))
    for pu, pv in [(34, 63), (50, 62)]:
        if (pu, pv) in land:
            objs.append((pu + pv, lambda pu=pu, pv=pv: draw_iso_palm_rich(d, cd, pu, pv, pal, ox, oy)))

    # Courtyard Lanterns framing Arlong's Pool & Gate!
    for lu, lv in [(40, 40), (48, 40), (37, 35), (51, 35)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: draw_prop_lamp(d, cd, lu, lv, pal, ox, oy)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(43, 60, 3, 10, 0)

    save_bg_8bpp("bg_arlong_park", img, pal, allow_transparent=False, max_tiles=490)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Arlong Park 1536", rows, 192, -336, 152, [
        ("Cocoyashi Square", -144, 56), ("Tangerine Grove", -320, -80), ("Arlong Gate", 32, -32), ("Poolside Arena", 16, -136), ("5-Tier Pagoda Entry", 208, -120)
    ])
    return rows


def build_iso_boss_arena(pal):
    pat = Image.new("RGB", (32, 16), pal[49])
    pd = ImageDraw.Draw(pat)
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
    sky = Image.new("RGB", (256, 256), pal[67])
    d = ImageDraw.Draw(sky)
    d.rectangle([0, 0, 255, 80], fill=pal[67])
    d.rectangle([0, 80, 255, 102], fill=pal[68])
    d.rectangle([0, 102, 255, 118], fill=pal[69])
    d.rectangle([0, 118, 255, 130], fill=pal[70])
    for y0, y1, ci in [(130, 144, 25), (144, 162, 26), (162, 186, 27), (186, 216, 28), (216, 255, 29)]:
        d.rectangle([0, y0, 255, y1], fill=pal[ci])
    d.line([(0, 130), (255, 130)], fill=pal[24])
    d.ellipse([180, 56, 210, 86], fill=pal[66]); d.ellipse([184, 60, 206, 82], fill=pal[80])
    for cx, cy in ((46, 86), (138, 80), (222, 92)):
        d.ellipse([cx - 26, cy - 5, cx + 26, cy + 10], fill=pal[73])
        d.ellipse([cx - 24, cy - 9, cx + 24, cy + 6], fill=pal[72])
        d.ellipse([cx - 18, cy - 14, cx + 18, cy + 2], fill=pal[71])
    save_bg_8bpp("bg_sailing_sky", sky, pal, allow_transparent=False, max_tiles=220)

    ocean = Image.new("RGB", (256, 256), TRANS_KEY)
    do = ImageDraw.Draw(ocean)
    for y0, y1, ci in [(130, 144, 25), (144, 162, 26), (162, 186, 27), (186, 216, 28), (216, 255, 29)]:
        do.rectangle([0, y0, 255, y1], fill=pal[ci])
    do.line([(0, 130), (255, 130)], fill=pal[24])
    save_bg_8bpp("bg_tps_ocean", ocean, pal, allow_transparent=True, max_tiles=48)

    rl_half = Image.new("RGB", (128, 256), TRANS_KEY)
    dr = ImageDraw.Draw(rl_half)
    ridge = [(0, 78), (16, 70), (36, 76), (60, 64), (84, 74), (108, 68), (127, 78), (127, 255), (0, 255)]
    dr.polygon(ridge, fill=pal[42])
    dr.line(ridge[:7], fill=pal[79], width=2)
    for rx, rw, ry, col_i in [(16, 14, 70, 88), (30, 6, 74, 44), (60, 18, 64, 88), (78, 8, 70, 44), (108, 12, 68, 88)]:
        dr.rectangle([rx, ry, rx + rw, 255], fill=pal[col_i])
        dr.line([(rx, ry), (rx, 255)], fill=pal[41])
    for ty in (96, 120, 148):
        dr.line([(0, ty), (127, ty)], fill=pal[43], width=1)
    for cx, cy in ((28, 88), (94, 84)):
        dr.ellipse([cx - 18, cy - 4, cx + 18, cy + 4], fill=pal[71])
        dr.ellipse([cx - 14, cy - 1, cx + 14, cy + 5], fill=pal[72])
    rl = Image.new("RGB", (256, 256), TRANS_KEY)
    rl.paste(rl_half, (0, 0)); rl.paste(rl_half, (128, 0))
    save_bg_8bpp("bg_red_line", rl, pal, allow_transparent=True, max_tiles=180)

    sea = Image.new("RGB", (512, 256), TRANS_KEY)
    ds = ImageDraw.Draw(sea)
    for y0, y1, ci in [(132, 146, 26), (146, 166, 27), (166, 192, 28), (192, 224, 29), (224, 255, 30)]:
        ds.rectangle([0, y0, 511, y1], fill=pal[ci])
    ds.line([(0, 132), (511, 132)], fill=pal[24])
    for y, wlen, step in [(138, 10, 32), (154, 14, 32), (174, 20, 64), (198, 28, 64), (228, 36, 64)]:
        for x in range(0, 512, step):
            ox_w = (x + ((y // 8) % 2) * (step // 2)) % 512
            if ox_w + wlen < 512:
                ds.line([(ox_w, y), (ox_w + wlen, y)], fill=pal[25], width=2)
                ds.line([(ox_w + 2, y - 1), (ox_w + wlen - 3, y - 1)], fill=pal[23], width=1)
                ds.line([(ox_w + 3, y + 3), (ox_w + wlen, y + 3)], fill=pal[31], width=1)
    save_bg_8bpp("bg_sailing_sea", sea, pal, allow_transparent=True, max_tiles=160)


def write_collision_header(foosha_64, shells_town_128, orange_192, syrup_192, baratie_192, arlong_192, shells_arena_64):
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

    def fmt192(name, rows):
        lines = [f"constexpr unsigned long long {name}[192][3] = {{"]
        for w0, w1, w2 in rows:
            lines.append(f"    {{0x{w0:016X}ULL, 0x{w1:016X}ULL, 0x{w2:016X}ULL}},")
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
        fmt192("COLL_ORANGE_TOWN_1536", orange_192),
        "",
        fmt192("COLL_SYRUP_VILLAGE_1536", syrup_192),
        "",
        fmt192("COLL_BARATIE_1536", baratie_192),
        "",
        fmt192("COLL_ARLONG_PARK_1536", arlong_192),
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
        "inline bool map_point_walkable_1536(const unsigned long long grid[192][3], int wx, int wy)",
        "{",
        "    int tx = (wx + 768) >> 3;",
        "    int ty = (wy + 768) >> 3;",
        "    if(tx < 0 || tx >= 192 || ty < 0 || ty >= 192) return false;",
        "    return ((grid[ty][tx >> 6] >> (tx & 63)) & 1ULL) == 0ULL;",
        "}",
        "",
        "inline bool map_box_walkable_1536(const unsigned long long grid[192][3], int wx, int wy, int half_w, int half_h)",
        "{",
        "    return map_point_walkable_1536(grid, wx - half_w, wy - half_h) &&",
        "           map_point_walkable_1536(grid, wx + half_w, wy - half_h) &&",
        "           map_point_walkable_1536(grid, wx - half_w, wy + half_h) &&",
        "           map_point_walkable_1536(grid, wx + half_w, wy + half_h);",
        "}",
        "",
        "#endif",
        "",
    ])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(header)


def build_world_sea_chart_bg(pal):
    img = Image.new("RGB", (256, 256), pal[63])
    d = ImageDraw.Draw(img)
    def draw_plate(x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=pal[79])
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=pal[64])
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=pal[63])

    draw_plate(10, 49, 245, 70)
    draw_plate(10, 185, 245, 206)

    mx0, my0, mx1, my1 = 20, 74, 236, 182
    d.rectangle([mx0 - 2, my0 - 2, mx1 + 2, my1 + 2], fill=pal[79])
    d.rectangle([mx0 - 1, my0 - 1, mx1 + 1, my1 + 1], fill=pal[64])
    d.rectangle([mx0, my0, 128, my1], fill=pal[28])
    d.rectangle([128, my0, mx1, my1], fill=pal[27])
    d.rectangle([mx0, 115, 128, 141], fill=pal[29])
    d.rectangle([128, 115, mx1, 141], fill=pal[26])
    for cy0, cy1 in ((109, 115), (141, 147)):
        d.rectangle([mx0, cy0, mx1, cy1], fill=pal[74])
        d.line([(mx0, cy0), (mx1, cy0)], fill=pal[24])
        d.line([(mx0, cy1), (mx1, cy1)], fill=pal[24])
    d.line([(mx0, 128), (mx1, 128)], fill=pal[25])

    center_rl = [
        (120, my0), (136, my0), (138, 86), (133, 98), (136, 110),
        (134, 128), (137, 146), (133, 160), (137, 172), (135, my1),
        (121, my1), (119, 170), (123, 156), (120, 144), (122, 128),
        (119, 112), (123, 96), (118, 84)
    ]
    d.polygon(center_rl, fill=pal[88], outline=pal[79])
    d.line([(127, my0 + 2), (127, my1 - 2)], fill=pal[42], width=4)

    left_rl = [(mx0, my0), (mx0 + 7, my0), (mx0 + 9, 96), (mx0 + 6, 116), (mx0 + 8, 138), (mx0 + 6, 162), (mx0 + 8, my1), (mx0, my1)]
    right_rl = [(mx1, my0), (mx1 - 7, my0), (mx1 - 9, 96), (mx1 - 6, 116), (mx1 - 8, 138), (mx1 - 6, 162), (mx1 - 8, my1), (mx1, my1)]
    d.polygon(left_rl, fill=pal[88], outline=pal[79])
    d.polygon(right_rl, fill=pal[88], outline=pal[79])

    d.line([(118, 108), (138, 148)], fill=pal[24], width=3)
    d.line([(138, 108), (118, 148)], fill=pal[24], width=3)
    d.line([(118, 108), (138, 148)], fill=pal[25], width=1)
    d.line([(138, 108), (118, 148)], fill=pal[25], width=1)
    d.line([(128, 128), (140, 128)], fill=pal[24], width=3)
    d.ellipse([125, 125, 131, 131], fill=pal[64], outline=pal[79])
    d.rectangle([mx0, 125, mx0 + 8, 131], fill=pal[64], outline=pal[79])
    d.rectangle([mx1 - 8, 125, mx1, 131], fill=pal[64], outline=pal[79])

    blobs = [
        (48, 86, 8, 4), (78, 92, 10, 5), (102, 84, 7, 4), (62, 102, 6, 3),
        (158, 92, 7, 4), (184, 86, 9, 4), (208, 84, 8, 4), (170, 103, 6, 3),
        (46, 162, 10, 6), (76, 166, 8, 4), (102, 158, 7, 4),
        (154, 164, 11, 7), (188, 168, 9, 5), (212, 158, 7, 4),
    ]
    for bx, by, rx, ry in blobs:
        d.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=pal[4], outline=pal[7])
        d.ellipse([bx - rx + 2, by - ry + 1, bx + rx - 2, by + ry - 1], fill=pal[2])

    save_bg_8bpp("bg_world_map", img, pal, allow_transparent=False, max_tiles=420)


def write_world_registry_header():
    import math
    os.makedirs(SRC_DIR, exist_ok=True)
    path = os.path.join(SRC_DIR, "world_registry.h")
    sin_vals = [int(round(math.sin(i * 2.0 * math.pi / 256.0) * 256.0)) for i in range(256)]

    # town_id: 1=Foosha, 2=Shells, 3=Orange, 4=Syrup, 5=Baratie, 6=Arlong Park, 10=ReverseMtn, 11=FishMan
    islands = [
        ("FOOSHA VILLAGE",  "EAST BLUE",  "CH.1 ROMANCE DAWN",  14850, -3350, 2,  1, 0),
        ("ALVIDA'S SHIP",   "EAST BLUE",  "CH.1 COBY RESCUE",   13950, -3100, 5,  0, 0),
        ("SHELLS TOWN",     "EAST BLUE",  "CH.1 MORGAN & ZORO", 13000, -2800, 0,  2, 0),
        ("ORANGE TOWN",     "EAST BLUE",  "CH.2 BUGGY ARC",     12050, -2950, 6,  3, 0),
        ("SYRUP VILLAGE",   "EAST BLUE",  "CH.2 USOPP & KURO",  11150, -2500, 7,  4, 0),
        ("BARATIE",         "EAST BLUE",  "CH.2 SANJI & KRIEG", 10400, -2050, 8,  5, 0),
        ("ARLONG PARK",     "EAST BLUE",  "CH.3 NAMI'S ARC",     9650, -2450, 9,  6, 0),
        ("LOGUETOWN",       "EAST BLUE",  "CH.3 GOLD ROGER",     8950, -1950, 0,  0, 0),
        ("REVERSE MTN",     "RED LINE",   "GATE TO PARADISE",    8600, -1620, 3, 10, 1),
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
        ("AMAZON LILY",     "CALM BELT",  "CH.9 BOA HANCOCK",   14900,  1280, 5,  0, 0),
        ("IMPEL DOWN",      "CALM BELT",  "CH.9 GREAT PRISON",  15550,  1320, 0,  0, 0),
        ("FISH-MAN PORT",   "NEW WORLD",  "GATE TO PARADISE",     650,     0, 5, 11, 1),
        ("PUNK HAZARD",     "NEW WORLD",  "POST-SKIP ICE/FIRE",  1550,  -280, 5,  0, 0),
        ("DRESSROSA",       "NEW WORLD",  "DOFLAMINGO ARC",      2600,   240, 0,  0, 0),
        ("ZOU",             "NEW WORLD",  "MINK TRIBE ISLE",     3700,  -340, 5,  0, 0),
        ("WHOLE CAKE IS.",  "NEW WORLD",  "BIG MOM / KATAKURI",  4750,   320, 0,  0, 0),
        ("WANO COUNTRY",    "NEW WORLD",  "KAIDO (ONIGASHIMA)",  5850,  -160, 4,  0, 0),
        ("ELBAF",           "NEW WORLD",  "WARLAND OF GIANTS",   6950,   220, 5,  0, 0),
        ("LVNEEL KINGDOM",  "NORTH BLUE", "NOLAND'S HOMELAND",   3800, -2800, 2,  0, 0),
        ("OHARA RUINS",     "WEST BLUE",  "ROBIN'S HOMELAND",    3950,  2850, 5,  0, 0),
        ("BATERILLA",       "SOUTH BLUE", "ACE'S BIRTHPLACE",   12200,  2850, 2,  0, 0),
    ]

    lines = [
        "#ifndef WORLD_REGISTRY_H",
        "#define WORLD_REGISTRY_H",
        "",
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
        "    int landmark_frame;",
        "    int town_id;        // 1=Foosha, 2=Shells, 3=Orange, 4=Syrup, 5=Baratie, 6=Arlong, 10=RevMtn, 11=FishMan",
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
        "inline int wrap_world_x(int x) { return x & 16383; }",
        "inline int wrap_dx(int from_x, int to_x)",
        "{",
        "    int d = (to_x - from_x) & 16383;",
        "    if(d >= 8192) d -= 16384;",
        "    return d;",
        "}",
        "inline bool is_red_line(int x)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(wx < 320 || wx > 16064) return true;",
        "    if(wx > 7872 && wx < 8512) return true;",
        "    return false;",
        "}",
        "inline int nearest_red_line_dx(int x)",
        "{",
        "    int d0 = wrap_dx(x, 0);",
        "    int d1 = wrap_dx(x, 8192);",
        "    int a0 = (d0 < 0) ? -d0 : d0;",
        "    int a1 = (d1 < 0) ? -d1 : d1;",
        "    return (a0 <= a1) ? d0 : d1;",
        "}",
        "inline bool is_calm_belt(int z)",
        "{",
        "    return (z >= -1500 && z <= -1024) || (z >= 1024 && z <= 1500);",
        "}",
        "inline const char* get_sea_region_name(int x, int z)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(is_calm_belt(z)) return \"CALM BELT\";",
        "    if(z < -1500) return (wx < 8192) ? \"NORTH BLUE\" : \"EAST BLUE\";",
        "    if(z > 1500) return (wx < 8192) ? \"WEST BLUE\" : \"SOUTH BLUE\";",
        "    if(wx >= 14350 && wx <= 15200 && z >= -650 && z <= -50) return \"FLORIAN TRI.\";",
        "    return (wx < 8192) ? \"NEW WORLD\" : \"PARADISE\";",
        "}",
        "inline int get_sea_region_id(int x, int z)",
        "{",
        "    int wx = wrap_world_x(x);",
        "    if(is_calm_belt(z)) return 1;",
        "    if(z < -1500 || z > 1500) return 0;",
        "    if(wx >= 14350 && wx <= 15200 && z >= -650 && z <= -50) return 3;",
        "    return (wx < 8192) ? 4 : 2;",
        "}",
        "",
        "#endif",
        "",
    ]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"[OK]   Generated {path} (6 LIVE East Blue Towns: Foosha/Shells/Orange/Syrup/Baratie/Arlong!)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    all_16 = [(r, c) for r in range(4) for c in range(4)]
    walk_12 = [(r, c) for r in range(3) for c in range(4)]

    process_sprite_cells("luffy_walk", 32, 32, walk_12, ["luffy_walk", "walk", "1797044224642"], (220, 48, 48))
    process_sprite_cells("luffy_combat_side", 32, 32, all_16, ["luffy_combat_side", "combat_side", "wa0000", "side"], (220, 64, 48), clean_sparkle=True)
    process_sprite_cells("luffy_combat_ud", 32, 32, all_16, ["luffy_combat_ud", "combat_ud", "4dir", "up_down", "ud"], (240, 120, 48), clean_sparkle=True)
    process_sprite_cells("morgan_boss", 64, 64, all_16, ["morgan_boss", "morgan", "1797044286847"], (232, 232, 240), clean_sparkle=True)
    process_sprite_cells("boat_props", 32, 32, all_16, ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=True, strip_floor_shadow=False, anchor_bottom=False, uniform_scale=False)
    process_sprite_cells("boat_battle", 64, 64, [(1, 0), (1, 1), (1, 2), (1, 3)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False, anchor_bottom=True)
    process_sprite_cells("boat_tps", 64, 64, [(0, 1), (0, 0)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False, anchor_bottom=False)
    process_giant_sea_king_128(["sea_king", "seaking", "lord", "monster"])

    npc_kw = ["foosha_npcs", "foosha", "npc", "makino"]
    process_sprite_cells("npc_makino",  32, 32, [(0, 0), (0, 1), (0, 2), (0, 3)], npc_kw, (72, 168, 84))
    process_sprite_cells("npc_woop",    32, 32, [(1, 0), (1, 1), (1, 2), (1, 3)], npc_kw, (148, 104, 68))
    process_sprite_cells("npc_dadan",   32, 32, [(2, 0), (2, 1), (2, 2), (2, 3)], npc_kw, (216, 112, 56))
    process_sprite_cells("port_luffy",  32, 32, [(3, 0)], npc_kw, (220, 60, 48),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_makino", 32, 32, [(3, 1)], npc_kw, (72, 168, 84),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_woop",   32, 32, [(3, 2)], npc_kw, (148, 104, 68), strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_dadan",  32, 32, [(3, 3)], npc_kw, (216, 112, 56), strip_floor_shadow=False, anchor_bottom=False)

    generate_bg_ui_layers()
    generate_ui_fx_sheet()
    generate_port_landmarks()
    generate_shells_sea_128()

    iso_pal = make_iso_palette()
    foosha_coll = build_iso_foosha(iso_pal)
    shells_town_coll = build_iso_shells_town(iso_pal)
    orange_1536_coll = build_iso_orange_town_1536(iso_pal)
    syrup_1536_coll = build_iso_syrup_village_1536(iso_pal)
    baratie_1536_coll = build_iso_baratie_1536(iso_pal)
    arlong_1536_coll = build_iso_arlong_park_1536(iso_pal)
    shells_arena_coll = build_iso_boss_arena(iso_pal)
    write_collision_header(
        foosha_coll, shells_town_coll,
        orange_1536_coll, syrup_1536_coll, baratie_1536_coll, arlong_1536_coll,
        shells_arena_coll
    )
    build_tps_sailing_bgs(iso_pal)
    build_world_sea_chart_bg(iso_pal)
    write_world_registry_header()
    print("[DONE] All 6 East Blue Visual Rework Islands + 4x 1536x1536 Verified Assets generated!")


if __name__ == "__main__":
    main()
