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
# NATURAL HIGH-FIDELITY SPRITE PIPELINE (Preserves natural colors & crisp edges)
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
# 1. HARDWARE BG UI LAYERS (ZERO SPRITES! 100% VISIBLE WHITE TEXT!)
#    - bg_ui_dialog  : Bottom pirate-navy RPG dialogue box + portrait frame
#    - bg_ui_bars    : Top + Bottom HUD banner strips for Ocean / Sailing / Boss
#    - bg_ui_victory : Centered Bounty & Victory Plaque (Zero OAM crash!)
# ==============================================================================
def save_bg_4bpp_ui(name, rgb_img, palette_rgb):
    assert palette_rgb[0] == TRANS_KEY
    w, h = rgb_img.size
    px = rgb_img.load()
    c2i = {c: i for i, c in enumerate(palette_rgb)}
    indices = [c2i[px[x, y]] for y in range(h) for x in range(w)]
    write_bmp_4bpp(os.path.join(OUT_DIR, f"{name}.bmp"), indices, w, h, palette_rgb)
    with open(os.path.join(OUT_DIR, f"{name}.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_4_manual"}, jf, indent=4)
    print(f"[OK]   Hardware BG UI {OUT_DIR}/{name}.bmp ({w}x{h}, 0 sprites!)")


def generate_bg_ui_layers():
    pal = [
        TRANS_KEY,       # 0 transparent (game world shines through!)
        (20, 30, 56),    # 1 deep pirate navy fill (MAXIMUM contrast for white font!)
        (30, 44, 78),    # 2 subtle navy inner bevel
        (14, 20, 38),    # 3 dark navy shadow / portrait socket
        (244, 200, 72),  # 4 bright gold trim
        (196, 144, 42),  # 5 antique gold shade
        (120, 72, 34),   # 6 mahogany wood frame
        (40, 24, 16),    # 7 crisp dark outer outline
        (248, 248, 248), # 8 corner gleam
    ] + [(0, 0, 0)] * 7

    def draw_frame(d, x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=pal[7])
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=pal[6])
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=pal[4])
        d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=pal[5])
        d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=pal[1])
        d.line([(x0 + 5, y0 + 5), (x1 - 5, y0 + 5)], fill=pal[2])
        # Corner gold rivets
        for rx, ry in ((x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x0 + 3, y1 - 3), (x1 - 3, y1 - 3)):
            d.point([(rx, ry)], fill=pal[8])

    # Screen visible area inside 256x256 BG centered at (0,0): bx=8..247, by=48..207
    # 1. RPG Dialogue Box (bottom: screen y=+36..+78 -> by=164..206)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_frame(d, 10, 164, 245, 205)
    save_bg_4bpp_ui("bg_ui_dialog", img, pal)

    # 2. Top + Bottom HUD Strips (top: by=49..69, bottom: by=186..206)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_frame(d, 10, 49, 245, 69)
    draw_frame(d, 10, 186, 245, 206)
    save_bg_4bpp_ui("bg_ui_bars", img, pal)

    # 3. Bottom-only HUD Strip for Boss Fight (leaves top clean for HP/Poise bars!)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_frame(d, 10, 186, 245, 206)
    save_bg_4bpp_ui("bg_ui_boss", img, pal)

    # 4. Victory & Bounty Plaque (centered: bx=24..231, by=74..182)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_frame(d, 24, 74, 231, 182)
    d.rectangle([34, 102, 74, 142], fill=pal[3], outline=pal[4])  # Portrait frame
    save_bg_4bpp_ui("bg_ui_victory", img, pal)


# ==============================================================================
# 2. PROCEDURAL VFX, BARS, RUBBER ARM, MEAT, DUST PUFFS, WAKE & 2.5D SHADOWS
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

    num_frames = 32
    img = Image.new("RGB", (16, 16 * num_frames), TRANS_KEY)
    d = ImageDraw.Draw(img)

    def box(frame):
        return frame * 16

    # Frames 0..4: Luffy HP Bar Segment (0..4 green)
    for step in range(5):
        y0 = box(step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[7])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[15])

    # Frames 5..9: Boss HP Bar Segment (0..4 crimson)
    for step in range(5):
        y0 = box(5 + step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[6])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[12])
            d.line([(0, y0 + 10), (fw, y0 + 10)], fill=pal[14])

    # Frames 10..14: Boss Poise Bar Segment (0..4 amber gold)
    for step in range(5):
        y0 = box(10 + step)
        d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
        d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[13])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 6, fw, y0 + 9], fill=pal[5])
            d.line([(0, y0 + 6), (fw, y0 + 6)], fill=pal[15])

    # Frame 15..18: Stretching Rubber Arm & Fist (H, V, Fist H, Fist V)
    y0 = box(15)
    d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[8])
    d.line([(0, y0 + 9), (15, y0 + 9)], fill=pal[9])

    y0 = box(16)
    d.rectangle([5, y0, 10, y0 + 15], fill=pal[4])
    d.rectangle([6, y0, 9, y0 + 15], fill=pal[8])
    d.line([(9, y0), (9, y0 + 15)], fill=pal[9])

    y0 = box(17)
    d.rectangle([0, y0 + 5, 4, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 4, y0 + 9], fill=pal[8])
    d.rounded_rectangle([3, y0 + 2, 14, y0 + 13], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([5, y0 + 9, 13, y0 + 12], fill=pal[9])
    d.line([(10, y0 + 3), (10, y0 + 11)], fill=pal[4])
    d.line([(12, y0 + 6), (14, y0 + 6)], fill=pal[4])
    d.line([(12, y0 + 9), (14, y0 + 9)], fill=pal[4])
    d.point([(15, y0 + 4), (15, y0 + 8), (15, y0 + 11)], fill=pal[1])

    y0 = box(18)
    d.rectangle([5, y0, 10, y0 + 4], fill=pal[4])
    d.rectangle([6, y0, 9, y0 + 4], fill=pal[8])
    d.rounded_rectangle([2, y0 + 3, 13, y0 + 14], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([3, y0 + 10, 12, y0 + 13], fill=pal[9])
    d.line([(5, y0 + 10), (5, y0 + 13)], fill=pal[4])
    d.line([(8, y0 + 10), (8, y0 + 13)], fill=pal[4])
    d.line([(11, y0 + 10), (11, y0 + 13)], fill=pal[4])

    # Frame 19: Ground-Splitter Earth Crack Fissure
    y0 = box(19)
    d.polygon([(1, y0 + 11), (5, y0 + 6), (9, y0 + 8), (14, y0 + 5), (13, y0 + 12), (8, y0 + 13), (3, y0 + 14)], fill=pal[11], outline=pal[4])
    d.line([(2, y0 + 10), (6, y0 + 8), (10, y0 + 10), (13, y0 + 7)], fill=pal[4], width=2)
    d.rectangle([3, y0 + 3, 5, y0 + 5], fill=pal[10], outline=pal[4])
    d.rectangle([10, y0 + 2, 12, y0 + 4], fill=pal[9], outline=pal[4])

    # Frame 20: Crimson Axe Telegraph Danger Zone
    y0 = box(20)
    d.ellipse([1, y0 + 3, 14, y0 + 13], outline=pal[6], width=2)
    d.line([(4, y0 + 5), (11, y0 + 11)], fill=pal[12], width=2)
    d.line([(11, y0 + 5), (4, y0 + 11)], fill=pal[12], width=2)
    d.point([(7, y0 + 8), (8, y0 + 8)], fill=pal[15])

    # Frame 21: Bone-In Meat Pickup
    y0 = box(21)
    d.ellipse([0, y0 + 5, 4, y0 + 9], fill=pal[1], outline=pal[4])
    d.ellipse([0, y0 + 8, 4, y0 + 12], fill=pal[2], outline=pal[4])
    d.ellipse([11, y0 + 5, 15, y0 + 9], fill=pal[1], outline=pal[4])
    d.ellipse([11, y0 + 8, 15, y0 + 12], fill=pal[2], outline=pal[4])
    d.ellipse([3, y0 + 3, 12, y0 + 13], fill=pal[10], outline=pal[4])
    d.ellipse([5, y0 + 4, 10, y0 + 8], fill=pal[12])
    d.line([(6, y0 + 5), (9, y0 + 5)], fill=pal[15])

    # Frame 22: Hit Impact Star Burst
    y0 = box(22)
    pts = [
        (8, y0 + 0), (10, y0 + 5), (15, y0 + 4), (11, y0 + 8),
        (14, y0 + 14), (9, y0 + 11), (6, y0 + 15), (6, y0 + 10),
        (0, y0 + 10), (5, y0 + 7), (2, y0 + 2), (7, y0 + 5),
    ]
    d.polygon(pts, fill=pal[5], outline=pal[12])
    d.ellipse([5, y0 + 5, 10, y0 + 10], fill=pal[1])

    # Frame 23: Gold Perfect Parry Ring
    y0 = box(23)
    d.ellipse([1, y0 + 1, 14, y0 + 14], outline=pal[5], width=2)
    d.ellipse([3, y0 + 3, 12, y0 + 12], outline=pal[15], width=1)
    d.line([(8, y0), (8, y0 + 3)], fill=pal[1])
    d.line([(8, y0 + 12), (8, y0 + 15)], fill=pal[1])
    d.line([(0, y0 + 8), (3, y0 + 8)], fill=pal[1])
    d.line([(12, y0 + 8), (15, y0 + 8)], fill=pal[1])

    # Frame 24: Bounty Star Emblem
    y0 = box(24)
    star = [
        (8, y0 + 1), (10, y0 + 6), (15, y0 + 6), (11, y0 + 9),
        (12, y0 + 14), (8, y0 + 11), (4, y0 + 14), (5, y0 + 9),
        (1, y0 + 6), (6, y0 + 6),
    ]
    d.polygon(star, fill=pal[5], outline=pal[4])
    d.point([(8, y0 + 5), (7, y0 + 7)], fill=pal[15])

    # Frame 25: Red/Gold Alert "!"
    y0 = box(25)
    d.rounded_rectangle([2, y0 + 1, 13, y0 + 14], radius=2, fill=pal[5], outline=pal[6])
    d.rectangle([6, y0 + 3, 9, y0 + 9], fill=pal[6], outline=pal[4])
    d.rectangle([6, y0 + 11, 9, y0 + 13], fill=pal[6], outline=pal[4])

    # Frame 26: Soft 2.5D Dithered Character Ground Shadow Oval
    y0 = box(26)
    for dy in range(5, 13):
        for dx in range(1, 15):
            nx = (dx - 7.5) / 6.8
            ny = (dy - 8.5) / 3.4
            if nx * nx + ny * ny <= 1.0 and ((dx + dy) % 2 == 0):
                d.point([(dx, y0 + dy)], fill=pal[4])

    # Frame 27..28: Dynamic Running Foot Dust Puffs (Small & Expanding)
    y0 = box(27)
    d.ellipse([4, y0 + 6, 11, y0 + 12], fill=pal[15], outline=pal[9])
    d.ellipse([6, y0 + 5, 10, y0 + 9], fill=pal[1])

    y0 = box(28)
    d.ellipse([2, y0 + 5, 8, y0 + 11], fill=pal[15])
    d.ellipse([7, y0 + 6, 13, y0 + 12], fill=pal[1])
    d.ellipse([5, y0 + 3, 11, y0 + 9], fill=pal[1])

    # Frame 29..30: Animated 2.5D Sea Wake & Foam Spray behind Boat
    y0 = box(29)
    d.line([(2, y0 + 9), (13, y0 + 9)], fill=pal[3], width=2)
    d.line([(4, y0 + 7), (12, y0 + 7)], fill=pal[2], width=2)
    d.line([(6, y0 + 6), (11, y0 + 6)], fill=pal[1], width=1)

    y0 = box(30)
    d.line([(1, y0 + 10), (14, y0 + 10)], fill=pal[3], width=2)
    d.line([(3, y0 + 8), (11, y0 + 8)], fill=pal[1], width=2)
    d.point([(13, y0 + 6), (5, y0 + 5), (9, y0 + 5)], fill=pal[1])

    # Frame 31: 2.5D Floating Sea Rock / Wave Obstacle (Sailing Lane)
    y0 = box(31)
    d.ellipse([1, y0 + 8, 14, y0 + 14], fill=pal[2])
    d.polygon([(2, y0 + 11), (5, y0 + 3), (10, y0 + 2), (13, y0 + 11)], fill=pal[13], outline=pal[4])
    d.polygon([(5, y0 + 9), (6, y0 + 4), (9, y0 + 4), (10, y0 + 8)], fill=pal[2])
    d.line([(2, y0 + 12), (13, y0 + 12)], fill=pal[1])

    c2i = {c: i for i, c in enumerate(pal)}
    w, h = img.size
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(h) for x in range(w)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "ui_fx.bmp"), indices, w, h, pal)
    with open(os.path.join(OUT_DIR, "ui_fx.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 16, "bpp_mode": "bpp_4"}, jf, indent=4)
    print(f"[OK]   Generated dynamic VFX & bar sprite sheet {OUT_DIR}/ui_fx.bmp")


# ==============================================================================
# 3. 2.5D APPROACHING ISLAND PORT & FORTRESS GATE SPRITE (64x64, 3 Frames!)
#    - Frame 0: Shells Town 153rd Marine Base Fortress Arch Gate + Watchtower + Banners
#    - Frame 1: Shells Town 2.5D Stone Quay + Wooden Pier + Bollards + Crates
#    - Frame 2: Foosha Village 2.5D Windmill Harbor + Red-Roof Port + Wooden Pier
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
        (248, 212, 80),  # 7 gold emblem / lamp / anchor
        (188, 136, 78),  # 8 pier wood light
        (140, 92, 48),   # 9 pier wood mid
        (92, 56, 28),    # 10 pier wood dark
        (204, 72, 52),   # 11 Foosha terracotta roof
        (88, 168, 68),   # 12 island palm / grass
        (48, 112, 46),   # 13 dark foliage
        (168, 228, 248), # 14 surf foam
        (28, 24, 34),    # 15 crisp dark outline
    ]

    img = Image.new("RGB", (64, 192), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # --- FRAME 0 (y=0..63): Shells Town 153rd Marine Base Fortress Arch Gate & Watchtower ---
    # Island green cliff behind battlements
    d.polygon([(4, 48), (12, 24), (54, 22), (62, 48)], fill=pal[13])
    d.polygon([(6, 46), (14, 26), (52, 25), (60, 46)], fill=pal[12])
    # Main white-stone fortress wall + crenellations (battlements)
    d.rectangle([6, 24, 58, 56], fill=pal[1], outline=pal[15])
    d.rectangle([38, 24, 58, 56], fill=pal[2])  # Right face 2.5D shading!
    for bx in range(6, 56, 8):
        d.rectangle([bx, 20, bx + 5, 25], fill=pal[1], outline=pal[15])
    # Left Watchtower rising tall with blue flag
    d.rectangle([8, 8, 24, 56], fill=pal[1], outline=pal[15])
    d.rectangle([18, 8, 24, 56], fill=pal[2])
    d.rectangle([6, 6, 26, 10], fill=pal[5], outline=pal[15])
    d.line([(16, 0), (16, 6)], fill=pal[15])
    d.polygon([(16, 0), (26, 2), (16, 5)], fill=pal[5], outline=pal[15])
    d.point([(19, 2), (20, 2)], fill=pal[7])
    # Iconic Arched Iron Harbor Gate with stone steps!
    d.pieslice([26, 28, 48, 50], 180, 360, fill=pal[6], outline=pal[15])
    d.rectangle([26, 38, 48, 56], fill=pal[6], outline=pal[15])
    for gx in (30, 34, 38, 42, 46):
        d.line([(gx, 32), (gx, 54)], fill=pal[4])
    d.rectangle([24, 52, 50, 56], fill=pal[2], outline=pal[15])
    d.rectangle([22, 56, 52, 60], fill=pal[3], outline=pal[15])
    # Marine Blue & Gold Banners on tower & right wall
    d.rectangle([12, 16, 18, 28], fill=pal[5], outline=pal[6])
    d.ellipse([13, 19, 17, 23], fill=pal[7])
    d.rectangle([50, 30, 56, 42], fill=pal[5], outline=pal[6])
    d.ellipse([51, 33, 55, 37], fill=pal[7])
    # Harbor water foam at base
    d.rectangle([2, 58, 62, 62], fill=pal[14])

    # --- FRAME 1 (y=64..127): Shells Town 2.5D Stone Quay + Wooden Pier + Crates ---
    yo = 64
    # Angled stone quay harbor wall
    d.polygon([(2, yo + 44), (16, yo + 30), (62, yo + 30), (62, yo + 48), (2, yo + 48)], fill=pal[1], outline=pal[15])
    d.polygon([(2, yo + 48), (62, yo + 48), (62, yo + 56), (2, yo + 56)], fill=pal[3], outline=pal[15])
    for sx in range(8, 60, 10):
        d.line([(sx, yo + 48), (sx, yo + 56)], fill=pal[4])
    # Crates & wooden barrels on the stone quay
    d.rectangle([22, yo + 26, 34, yo + 38], fill=pal[8], outline=pal[15])
    d.line([(23, yo + 27), (33, yo + 37)], fill=pal[10]); d.line([(33, yo + 27), (23, yo + 37)], fill=pal[10])
    d.rectangle([36, yo + 28, 46, yo + 38], fill=pal[9], outline=pal[15])
    d.ellipse([48, yo + 29, 56, yo + 39], fill=pal[9], outline=pal[15])
    d.line([(49, yo + 34), (55, yo + 34)], fill=pal[4])
    # Wooden pier jutting out left into the ocean for your boat to dock!
    d.polygon([(0, yo + 46), (26, yo + 46), (28, yo + 54), (0, yo + 54)], fill=pal[8], outline=pal[15])
    for px in range(4, 26, 5):
        d.line([(px, yo + 46), (px, yo + 54)], fill=pal[10])
    # Pier pilings & golden docking beacon bollard
    for bx in (4, 14, 24):
        d.rectangle([bx, yo + 54, bx + 3, yo + 61], fill=pal[10], outline=pal[15])
    d.rectangle([6, yo + 40, 11, yo + 47], fill=pal[9], outline=pal[15])
    d.ellipse([6, yo + 37, 11, yo + 42], fill=pal[7], outline=pal[15])
    d.line([(0, yo + 61), (62, yo + 61)], fill=pal[14], width=2)

    # --- FRAME 2 (y=128..191): Foosha Village 2.5D Windmill & Red-Roof Harbor ---
    yo = 128
    # Green Dawn Island hillside
    d.polygon([(2, yo + 54), (16, yo + 24), (48, yo + 20), (62, yo + 54)], fill=pal[12], outline=pal[13])
    # Foosha Windmill Tower + Sails
    d.rectangle([14, yo + 14, 28, yo + 44], fill=pal[1], outline=pal[15])
    d.polygon([(12, yo + 16), (21, yo + 4), (30, yo + 16)], fill=pal[11], outline=pal[15])
    for dx, dy in [(-12, -10), (12, 10), (12, -10), (-12, 10)]:
        d.line([(21, yo + 18), (21 + dx, yo + 18 + dy)], fill=pal[15], width=3)
        d.line([(21, yo + 18), (21 + dx, yo + 18 + dy)], fill=pal[8], width=1)
    # Partys Bar red-roof cottage
    d.rectangle([34, yo + 28, 56, yo + 36], fill=pal[11], outline=pal[15])
    d.rectangle([36, yo + 36, 54, yo + 48], fill=pal[1], outline=pal[15])
    d.rectangle([42, yo + 40, 48, yo + 48], fill=pal[10])
    # Wooden Harbor Pier jutting right
    d.rectangle([30, yo + 48, 62, yo + 55], fill=pal[8], outline=pal[15])
    for px in range(34, 62, 6):
        d.line([(px, yo + 48), (px, yo + 55)], fill=pal[10])
    for bx in (36, 48, 58):
        d.rectangle([bx, yo + 55, bx + 3, yo + 61], fill=pal[10], outline=pal[15])
    d.line([(2, yo + 60), (62, yo + 60)], fill=pal[14], width=2)

    c2i = {c: i for i, c in enumerate(pal)}
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(192) for x in range(64)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "port_landmarks.bmp"), indices, 64, 192, pal)
    with open(os.path.join(OUT_DIR, "port_landmarks.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)
    print(f"[OK]   Generated 2.5D approaching port landmarks {OUT_DIR}/port_landmarks.bmp (64x64 x 3f)")


# ==============================================================================
# 4. TRUE ISOMETRIC 2.5D WORLD ENGINE (2:1 Diamond Geometry + 64x64 Exact Collisions!)
#    - Uses natural 90-color bpp_8 palette (NO flat squares, NO harsh checkerboards!)
#    - Every 32x16 diamond tile aligns cleanly to GBA 8x8 hardware tiles -> tiny VRAM!
#    - Builds true 2.5D angled left/right shaded walls, sloped roofs, piers & watchtowers!
# ==============================================================================
def make_iso_palette():
    return [
        TRANS_KEY,        # 0 transparent
        # Sunlit Isometric Meadow Grass (1..8)
        (130, 184, 74), (108, 166, 64), (88, 148, 56), (72, 130, 48),
        (54, 106, 42),  (44, 86, 36),   (32, 66, 30),  (22, 46, 26),
        # Tree Canopy (9..13)
        (146, 198, 82), (104, 166, 62), (70, 132, 50), (46, 98, 42), (30, 70, 34),
        # Earth, Cobblestone & Beach Sand (14..22)
        (244, 224, 172), (228, 204, 144), (210, 182, 124), (188, 158, 104),
        (164, 132, 84),  (138, 108, 68),  (108, 82, 52),   (82, 58, 36), (132, 92, 54),
        # East Blue Tropical Sea (23..32)
        (238, 248, 252), (168, 228, 246), (92, 192, 226),  (52, 154, 210),
        (34, 120, 194),  (24, 94, 172),   (18, 74, 146),   (14, 54, 114),
        (10, 38, 86),    (124, 212, 238),
        # Warm Wood, Pier & Timber (33..40)
        (214, 164, 104), (184, 132, 76),  (152, 102, 54),  (118, 74, 38),
        (88, 52, 26),    (62, 36, 18),    (40, 22, 12),    (228, 188, 128),
        # Terracotta Roofs & Warm Plaster (41..47)
        (232, 104, 72),  (206, 74, 52),   (176, 54, 40),   (142, 38, 32),
        (106, 26, 24),   (248, 242, 226), (234, 222, 198),
        # Isometric Limestone & 2-Tone Shaded Walls (48..59)
        (222, 210, 186), (208, 194, 168), (192, 178, 152), (174, 160, 134),
        (150, 136, 114), (122, 112, 96),  (240, 244, 248), (216, 224, 234),
        (180, 190, 204), (138, 148, 164), (94, 102, 118),  (56, 62, 76),
        # Marine Blue & Gold Accents (60..66)
        (86, 142, 222),  (52, 106, 190),  (36, 76, 152),   (24, 50, 110),
        (250, 216, 88),  (220, 164, 42),  (252, 248, 220),
        # 2.5D Sky & Clouds (67..74)
        (72, 160, 240),  (112, 190, 248), (164, 220, 252), (214, 238, 252),
        (248, 250, 252), (212, 228, 244), (174, 198, 222), (56, 124, 154),
        # Glass, Flowers & Charcoal Outline (75..80)
        (114, 188, 244), (48, 92, 148),   (240, 108, 120), (248, 236, 116),
        (28, 24, 34),    (248, 196, 84),
    ]


def save_bg_8bpp(name, rgb_img, palette_rgb, allow_transparent=False, max_tiles=480):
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
    assert len(unique_tiles) <= max_tiles, f"{name} exceeded VRAM budget ({len(unique_tiles)} > {max_tiles} tiles)!"

    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_8bpp(bmp_path, indices, w, h, palette_rgb)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_8"}, jf, indent=4)
    print(f"[OK]   Isometric bpp_8 {bmp_path:28s} ({w}x{h}, {len(unique_tiles):3d} tiles)")
    return len(unique_tiles)


# --- Isometric 2:1 Diamond & 3D Extruded Architecture Drawing Primitives ---
# Tile size: 32px wide x 16px tall (exact 2:1 isometric diamond, GBA 8x8 tile aligned!)
def iso_to_px(u, v, ox=256, oy=32):
    return (ox + (u - v) * 16, oy + (u + v) * 8)


def draw_iso_diamond(d, cx, cy, fill, edge=None, accent=None):
    pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
    d.polygon(pts, fill=fill, outline=edge)
    if accent is not None:
        d.line([(cx - 6, cy - 1), (cx + 2, cy - 5)], fill=accent)


def draw_iso_prism(d, u0, v0, du, dv, h_px, c_top, c_left, c_right, c_outline, ox=256, oy=32, roof_pitch=0, c_roof_hi=None, c_roof_sh=None):
    """Draw a true 2.5D Isometric 3D building / wall / watchtower block spanning (u0..u0+du, v0..v0+dv)."""
    # Base corners in clockwise order: N=(u0,v0), E=(u0+du,v0), S=(u0+du,v0+dv), W=(u0,v0+dv)
    nx, ny = iso_to_px(u0, v0, ox, oy)
    ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
    wx, wy = iso_to_px(u0, v0 + dv, ox, oy)

    # Left-facing wall (W -> S): sunlit warm face!
    d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=c_left, outline=c_outline)
    # Right-facing wall (S -> E): cooler shaded 2.5D side!
    d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=c_right, outline=c_outline)

    if roof_pitch > 0:
        # Pitched 2.5D isometric gable roof rising to ridge!
        mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - roof_pitch
        mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - roof_pitch
        # Back-top slope
        d.polygon([(nx, ny - h_px), (ex, ey - h_px), (mx1, my1), (mx0, my0)], fill=c_roof_hi or c_top, outline=c_outline)
        # Front-left sunlit roof slope
        d.polygon([(wx, wy - h_px), (sx, sy - h_px), (mx1, my1), (mx0, my0)], fill=c_top, outline=c_outline)
        # Right gable triangle
        d.polygon([(sx, sy - h_px), (ex, ey - h_px), (mx1, my1)], fill=c_roof_sh or c_right, outline=c_outline)
    else:
        # Flat masonry / crenellated roof cap
        d.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=c_top, outline=c_outline)

    return (nx, ny, ex, ey, sx, sy, wx, wy)


def mark_iso_coll(coll_img, u0, v0, du, dv, solid_val, ox=256, oy=32):
    """Paint exact diagonal isometric diamond area onto the 64x64 collision mask (8px/cell)."""
    cd = ImageDraw.Draw(coll_img)
    nx, ny = iso_to_px(u0, v0, ox, oy)
    ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
    wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
    pts = [(nx // 8, ny // 8), (ex // 8, ey // 8), (sx // 8, sy // 8), (wx // 8, wy // 8)]
    cd.polygon(pts, fill=solid_val)


def pack_coll_64(coll_img):
    """Pack 64x64 grayscale collision image (0=walkable, >0=solid) into 64 uint64 bitmasks."""
    px = coll_img.load()
    rows = []
    for y in range(64):
        mask = 0
        for x in range(64):
            if px[x, y] > 0:
                mask |= (1 << x)
        rows.append(mask)
    return rows


# ==============================================================================
# ISOMETRIC 2.5D MAP 1: FOOSHA VILLAGE & HARBOR PORT (512x512 bpp_8)
# ==============================================================================
def draw_iso_wall_windows(d, wx, wy, sx, sy, h_px, count, pal):
    """Draw recessed 2.5D isometric windows with sky reflection along a left-facing wall."""
    for i in range(count):
        t0 = (i + 0.22) / count
        t1 = (i + 0.72) / count
        x0 = int(wx + (sx - wx) * t0); y0 = int(wy + (sy - wy) * t0)
        x1 = int(wx + (sx - wx) * t1); y1 = int(wy + (sy - wy) * t1)
        d.polygon([(x0, y0 - 8), (x1, y1 - 8), (x1, y1 - 17), (x0, y0 - 17)], fill=pal[76], outline=pal[79])
        d.line([(x0 + 2, y0 - 14), (x1 - 2, y1 - 14)], fill=pal[75])


def draw_iso_coast_water(d, v_sea_start, ox, oy, pal):
    """Paint a crisp smooth 2:1 diagonal isometric sea & shoreline with zero jagged steps."""
    # Line along v = v_sea_start from u=-6 to u=24
    p0 = iso_to_px(-6, v_sea_start, ox, oy)
    p1 = iso_to_px(24, v_sea_start, ox, oy)
    # Deep sea polygon below the diagonal coastline
    d.polygon([p0, p1, (512, 512), (0, 512), (0, p0[1])], fill=pal[27])
    # Turquoise shallow coastal band right along the diagonal shore
    q0 = iso_to_px(-6, v_sea_start + 1.4, ox, oy)
    q1 = iso_to_px(24, v_sea_start + 1.4, ox, oy)
    d.polygon([p0, p1, q1, q0], fill=pal[26])
    # Crashing white surf foam right along the water's edge
    d.line([p0, p1], fill=pal[23], width=3)
    d.line([(p0[0], p0[1] + 3), (p1[0], p1[1] + 3)], fill=pal[24], width=2)
    # Clean repeating horizontal ocean wave glints inside the sea area
    # Slope of coast: dy/dx = +0.5 -> line y_coast(x) = p0[1] + (x - p0[0]) // 2
    for y in range(180, 508, 16):
        for x in range((y // 16 % 2) * 16, 500, 32):
            y_coast = p0[1] + (x - p0[0]) // 2
            if y > y_coast + 14:
                d.line([(x, y), (x + 10, y)], fill=pal[26], width=2)
                d.line([(x + 2, y - 1), (x + 7, y - 1)], fill=pal[32], width=1)
                d.line([(x + 3, y + 3), (x + 11, y + 3)], fill=pal[28], width=1)


def build_iso_foosha(pal):
    pat = Image.new("RGB", (32, 16), pal[3])
    pd = ImageDraw.Draw(pat)
    draw_iso_diamond(pd, 16, 8, pal[3], edge=pal[4])
    pd.point([(10, 8), (20, 6), (14, 11)], fill=pal[2])
    pd.point([(16, 4), (24, 9)], fill=pal[5])
    pd.polygon([(0, 0), (16, 0), (0, 8)], fill=pal[2]); pd.polygon([(31, 0), (16, 0), (31, 8)], fill=pal[2])
    pd.polygon([(0, 15), (16, 15), (0, 8)], fill=pal[3]); pd.polygon([(31, 15), (16, 15), (31, 8)], fill=pal[3])
    pd.line([(0, 8), (15, 0)], fill=pal[4]); pd.line([(16, 0), (31, 8)], fill=pal[4])
    pd.line([(0, 8), (15, 15)], fill=pal[4]); pd.line([(16, 15), (31, 8)], fill=pal[4])

    img = Image.new("RGB", (512, 512), pal[3])
    for y in range(0, 512, 16):
        for x in range(0, 512, 32):
            img.paste(pat, (x, y))

    d = ImageDraw.Draw(img)
    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 48

    # 1. Smooth diagonal East Blue coast & warm golden sand beach (v >= 15)
    draw_iso_coast_water(d, 15, ox, oy, pal)
    b0 = iso_to_px(-6, 13, ox, oy); b1 = iso_to_px(24, 13, ox, oy)
    b2 = iso_to_px(24, 15, ox, oy); b3 = iso_to_px(-6, 15, ox, oy)
    d.polygon([b0, b1, b2, b3], fill=pal[15])
    d.line([b0, b1], fill=pal[17], width=2)

    # 2. Walkable Isometric Meadow + Diagonal Cobblestone Plaza (u=2..14, v=4..14)
    for u in range(2, 15):
        for v in range(4, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v <= 12:
                in_plaza = (5 <= u <= 11 and 5 <= v <= 11) or (7 <= u <= 9 and 11 <= v <= 14)
                if in_plaza:
                    draw_iso_diamond(d, cx, cy, pal[49], edge=pal[51], accent=pal[48])
                elif (u * 5 + v * 3) % 7 == 0:
                    d.rectangle([cx - 2, cy - 1, cx, cy + 1], fill=pal[78])
                    d.point([(cx + 3, cy + 1)], fill=pal[77])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    # 3. Isometric Wooden Harbor Pier extending SW into the Ocean (u=7..10, v=14..20)
    for v in range(14, 21):
        for u in range(7, 10):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v >= 16:
                d.rectangle([cx - 13, cy + 2, cx - 9, cy + 13], fill=pal[38], outline=pal[39])
                d.rectangle([cx + 9, cy + 2, cx + 13, cy + 13], fill=pal[38], outline=pal[39])
            draw_iso_diamond(d, cx, cy, pal[34], edge=pal[37], accent=pal[33])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)
    # Clean continuous wooden pier rim along SW tip (v=21) & SE flank (u=10)
    p_w = iso_to_px(7, 21, ox, oy); p_s = iso_to_px(10, 21, ox, oy); p_e = iso_to_px(10, 15, ox, oy)
    d.polygon([p_w, p_s, (p_s[0], p_s[1] + 6), (p_w[0], p_w[1] + 6)], fill=pal[36], outline=pal[39])
    d.polygon([p_s, p_e, (p_e[0], p_e[1] + 6), (p_s[0], p_s[1] + 6)], fill=pal[37], outline=pal[39])

    # 4. Isometric 2.5D Buildings (Back-to-Front with windows, doors, awnings & windmill!)
    # A) Foosha Windmill Cottage (NW: u=3..6, v=3..5)
    _, _, _, _, sx, sy, wx, wy = draw_iso_prism(
        d, 3, 3, 3, 2, 30,
        c_top=pal[42], c_left=pal[46], c_right=pal[48], c_outline=pal[79],
        ox=ox, oy=oy, roof_pitch=14, c_roof_hi=pal[41], c_roof_sh=pal[44]
    )
    draw_iso_wall_windows(d, wx, wy, sx, sy, 30, 2, pal)
    wcx, wcy = (wx + sx) // 2 - 4, (wy + sy) // 2 - 30
    for rdx, rdy in [(-20, -14), (20, 14), (16, -16), (-16, 16)]:
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[79], width=5)
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[34], width=3)
        d.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[46], width=1)
    d.ellipse([wcx - 4, wcy - 4, wcx + 4, wcy + 4], fill=pal[42], outline=pal[79])
    mark_iso_coll(coll, 3, 3, 3, 2, 255, ox, oy)

    # B) Partys Bar (NE: u=8..12, v=2..4)
    _, _, _, _, sx, sy, wx, wy = draw_iso_prism(
        d, 8, 2, 4, 2, 26,
        c_top=pal[42], c_left=pal[46], c_right=pal[48], c_outline=pal[79],
        ox=ox, oy=oy, roof_pitch=14, c_roof_hi=pal[41], c_roof_sh=pal[44]
    )
    for i in range(6):
        t0 = i / 6.0; t1 = (i + 1) / 6.0
        ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 17
        ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 17
        col = pal[42] if (i % 2 == 0) else pal[46]
        d.polygon([(ax0, ay0), (ax1, ay1), (ax1 - 6, ay1 + 6), (ax0 - 6, ay0 + 6)], fill=col, outline=pal[79])
    dx0 = (wx + sx) // 2; dy0 = (wy + sy) // 2
    d.polygon([(dx0 - 6, dy0 - 3), (dx0 + 4, dy0 + 2), (dx0 + 4, dy0 - 11), (dx0 - 6, dy0 - 16)], fill=pal[36], outline=pal[79])
    mark_iso_coll(coll, 8, 2, 4, 2, 255, ox, oy)

    # C) Harbor Supply Crates near Dadan (u=12..14, v=9..11)
    draw_iso_prism(d, 12, 9, 1, 1, 12, pal[33], pal[34], pal[36], pal[39], ox, oy)
    draw_iso_prism(d, 13, 10, 1, 1, 10, pal[33], pal[35], pal[37], pal[39], ox, oy)
    mark_iso_coll(coll, 12, 9, 2, 2, 255, ox, oy)

    # D) Lush Isometric Trees around Village Perimeter
    for tu, tv in [(1, 6), (1, 9), (1, 12), (14, 4), (15, 7), (15, 11), (4, 1), (13, 2)]:
        tcx, tcy = iso_to_px(tu, tv, ox, oy)
        d.ellipse([tcx - 10, tcy - 2, tcx + 12, tcy + 8], fill=pal[6])
        d.rectangle([tcx - 3, tcy - 8, tcx + 3, tcy + 3], fill=pal[22], outline=pal[39])
        d.ellipse([tcx - 13, tcy - 24, tcx + 13, tcy - 4], fill=pal[11], outline=pal[8])
        d.ellipse([tcx - 10, tcy - 23, tcx + 8, tcy - 9], fill=pal[9])
        mark_iso_coll(coll, tu, tv, 1, 1, 255, ox, oy)

    save_bg_8bpp("bg_foosha", img, pal, allow_transparent=False, max_tiles=520)
    return pack_coll_64(coll)


# ==============================================================================
# ISOMETRIC 2.5D MAP 2: SHELLS TOWN HARBOR -> PLAZA -> 153RD MARINE GATE (512x512)
# ==============================================================================
def build_iso_shells_town(pal):
    pat = Image.new("RGB", (32, 16), pal[49])
    pd = ImageDraw.Draw(pat)
    draw_iso_diamond(pd, 16, 8, pal[49], edge=pal[51])
    pd.line([(16, 1), (29, 8)], fill=pal[48]); pd.line([(3, 8), (16, 1)], fill=pal[48])
    pd.line([(0, 8), (15, 0)], fill=pal[51]); pd.line([(16, 0), (31, 8)], fill=pal[51])
    pd.line([(0, 8), (15, 15)], fill=pal[51]); pd.line([(16, 15), (31, 8)], fill=pal[51])

    img = Image.new("RGB", (512, 512), pal[49])
    for y in range(0, 512, 16):
        for x in range(0, 512, 32):
            img.paste(pat, (x, y))

    d = ImageDraw.Draw(img)
    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 48

    # 1. Smooth Diagonal Harbor Ocean along SW (v >= 16)
    draw_iso_coast_water(d, 16, ox, oy, pal)

    # 2. Walkable Isometric Stone Quay & Town Avenue (u=3..15, v=5..16)
    for u in range(3, 15):
        for v in range(5, 16):
            cx, cy = iso_to_px(u, v, ox, oy)
            is_road = (7 <= u <= 10)
            draw_iso_diamond(d, cx, cy, pal[48] if is_road else pal[49], edge=pal[51])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    # Smooth Continuous 2.5D Stone Quay Sea Wall drop along v=16 (NO jagged notches!)
    q_l = iso_to_px(0, 16, ox, oy); q_r = iso_to_px(20, 16, ox, oy)
    d.polygon([q_l, q_r, (q_r[0], q_r[1] + 12), (q_l[0], q_l[1] + 12)], fill=pal[55], outline=pal[79])
    d.line([q_l, q_r], fill=pal[54], width=2)
    for u in range(1, 20):
        bx, by = iso_to_px(u, 16, ox, oy)
        d.line([(bx, by), (bx, by + 12)], fill=pal[57])

    # Isometric Wooden Harbor Pier extending SW from Quay (u=7..10, v=16..20)
    for v in range(16, 21):
        for u in range(7, 10):
            cx, cy = iso_to_px(u, v, ox, oy)
            d.rectangle([cx - 12, cy + 2, cx - 8, cy + 12], fill=pal[38], outline=pal[39])
            draw_iso_diamond(d, cx, cy, pal[34], edge=pal[37], accent=pal[33])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)
    p_w = iso_to_px(7, 21, ox, oy); p_s = iso_to_px(10, 21, ox, oy); p_e = iso_to_px(10, 16, ox, oy)
    d.polygon([p_w, p_s, (p_s[0], p_s[1] + 6), (p_w[0], p_w[1] + 6)], fill=pal[36], outline=pal[39])
    d.polygon([p_s, p_e, (p_e[0], p_e[1] + 6), (p_s[0], p_s[1] + 6)], fill=pal[37], outline=pal[39])

    # 3. TOWERING ISOMETRIC 153RD MARINE BASE FORTRESS & ARCHED GATE (Strict Back-to-Front!)
    # Left wall (u=2..6), Left Watchtower (u=6..8), Arched Gate (u=8..10), Right Watchtower (u=10..12), Right wall (u=12..16)
    draw_iso_prism(d, 2, 2, 4, 2, 32, pal[54], pal[54], pal[56], pal[79], ox, oy)
    draw_iso_prism(d, 6, 2, 2, 2, 46, pal[54], pal[54], pal[56], pal[79], ox, oy)
    _, _, _, _, gsx, gsy, gwx, gwy = draw_iso_prism(d, 8, 2, 2, 2, 34, pal[61], pal[62], pal[63], pal[79], ox, oy)
    d.polygon([(gwx + 3, gwy - 2), (gsx - 3, gsy - 2), (gsx - 3, gsy - 24), (gwx + 3, gwy - 24)], fill=pal[63], outline=pal[79])
    for i in range(1, 5):
        bx = int(gwx + (gsx - gwx) * (i / 5.0)); by = int(gwy + (gsy - gwy) * (i / 5.0))
        d.line([(bx, by - 2), (bx, by - 24)], fill=pal[57], width=2)
    draw_iso_prism(d, 10, 2, 2, 2, 46, pal[54], pal[54], pal[56], pal[79], ox, oy)
    draw_iso_prism(d, 12, 2, 4, 2, 32, pal[54], pal[54], pal[56], pal[79], ox, oy)
    # Blue & Gold Marine Banners on Twin Watchtowers + Flagpoles
    for tu in (6, 10):
        tx, ty = iso_to_px(tu + 1, 4, ox, oy)
        d.rectangle([tx - 6, ty - 34, tx + 4, ty - 18], fill=pal[61], outline=pal[63])
        d.ellipse([tx - 4, ty - 30, tx + 2, ty - 24], fill=pal[64])
        ftx, fty = iso_to_px(tu + 1, 3, ox, oy)
        d.line([(ftx, fty - 46), (ftx, fty - 58)], fill=pal[79], width=2)
        d.polygon([(ftx, fty - 58), (ftx + 12, fty - 54), (ftx, fty - 50)], fill=pal[61], outline=pal[79])
    mark_iso_coll(coll, 2, 2, 14, 2, 255, ox, oy)

    # 4. Isometric Marine Town Houses with Framed Windows & Doors
    for hu, hv in [(3, 7), (12, 8)]:
        _, _, _, _, sx, sy, wx, wy = draw_iso_prism(
            d, hu, hv, 3, 2, 22, pal[61], pal[54], pal[56], pal[79],
            ox=ox, oy=oy, roof_pitch=12, c_roof_hi=pal[60], c_roof_sh=pal[63]
        )
        draw_iso_wall_windows(d, wx, wy, sx, sy, 22, 2, pal)
        mark_iso_coll(coll, hu, hv, 3, 2, 255, ox, oy)

    # Harbor Supply Crates along Quay
    draw_iso_prism(d, 4, 13, 1, 1, 11, pal[33], pal[34], pal[36], pal[39], ox, oy)
    draw_iso_prism(d, 12, 13, 1, 1, 11, pal[33], pal[34], pal[36], pal[39], ox, oy)
    mark_iso_coll(coll, 4, 13, 1, 1, 255, ox, oy)
    mark_iso_coll(coll, 12, 13, 1, 1, 255, ox, oy)

    save_bg_8bpp("bg_shells_town", img, pal, allow_transparent=False, max_tiles=520)
    return pack_coll_64(coll)


# ==============================================================================
# ISOMETRIC 2.5D MAP 3: SPACIOUS BOSS FORTRESS COURTYARD (512x512 - KAIDO-READY!)
# ==============================================================================
def build_iso_boss_arena(pal):
    pat = Image.new("RGB", (32, 16), pal[49])
    pd = ImageDraw.Draw(pat)
    draw_iso_diamond(pd, 16, 8, pal[49], edge=pal[51])
    pd.line([(16, 1), (29, 8)], fill=pal[48]); pd.line([(3, 8), (16, 1)], fill=pal[48])
    pd.line([(0, 8), (15, 0)], fill=pal[51]); pd.line([(16, 0), (31, 8)], fill=pal[51])
    pd.line([(0, 8), (15, 15)], fill=pal[51]); pd.line([(16, 15), (31, 8)], fill=pal[51])

    img = Image.new("RGB", (512, 512), pal[49])
    for y in range(0, 512, 16):
        for x in range(0, 512, 32):
            img.paste(pat, (x, y))

    d = ImageDraw.Draw(img)
    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 64

    # Massive Open Isometric Battle Diamond (u=3..15, v=3..15 -> room for Morgan & Kaido!)
    for u in range(3, 15):
        for v in range(3, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            is_ring = (u == 3 or u == 14 or v == 3 or v == 14)
            draw_iso_diamond(d, cx, cy, pal[50] if is_ring else pal[49], edge=pal[51])
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    # Clean Non-Overlapping Corner Watchtower + Twin Isometric Battlement Walls!
    draw_iso_prism(d, 1, 1, 2, 2, 42, pal[61], pal[54], pal[56], pal[79], ox, oy)   # North Apex Tower
    draw_iso_prism(d, 3, 1, 12, 2, 28, pal[54], pal[54], pal[56], pal[79], ox, oy)  # NE Fortress Wall
    draw_iso_prism(d, 1, 3, 2, 12, 28, pal[54], pal[54], pal[56], pal[79], ox, oy)  # NW Fortress Wall
    for bu in (6, 11):
        bx, by = iso_to_px(bu, 3, ox, oy)
        d.polygon([(bx - 8, by - 24), (bx + 8, by - 16), (bx + 8, by - 3), (bx - 8, by - 11)], fill=pal[61], outline=pal[63])
        d.ellipse([bx - 3, by - 17, bx + 3, by - 11], fill=pal[64])

    # Iconic Wooden Execution Cross-Post (Zoro's post) with diagonal shadow
    px, py = iso_to_px(5, 5, ox, oy)
    d.polygon([(px, py + 4), (px + 26, py + 12), (px + 30, py + 9), (px + 6, py + 1)], fill=pal[52])
    d.rectangle([px - 3, py - 24, px + 3, py + 4], fill=pal[35], outline=pal[39])
    d.rectangle([px - 14, py - 18, px + 14, py - 13], fill=pal[35], outline=pal[39])

    save_bg_8bpp("bg_shells", img, pal, allow_transparent=False, max_tiles=520)
    return pack_coll_64(coll)


# ==============================================================================
# 5. 2.5D PARALLAX OCEAN SAILING & SEA KING ARENA BACKGROUNDS
#    - bg_sailing_sky (256x256): Sunlit East Blue sky + clouds + distant islands
#    - bg_sailing_sea (512x256): Seamless 2.5D foreshortened scrolling ocean waves!
# ==============================================================================
def build_25d_sailing_and_ocean(pal):
    # 1. Sky & Horizon Layer (256x256, wraps smoothly at 0.25x speed)
    sky = Image.new("RGB", (256, 256), pal[67])
    d = ImageDraw.Draw(sky)
    d.rectangle([0, 0, 255, 86], fill=pal[67])
    d.rectangle([0, 86, 255, 108], fill=pal[68])
    d.rectangle([0, 108, 255, 126], fill=pal[69])
    d.rectangle([0, 126, 255, 138], fill=pal[70])
    d.rectangle([0, 138, 255, 255], fill=pal[26])  # Horizon ocean base
    # Warm sun & distant hazy silhouettes
    d.ellipse([180, 62, 210, 92], fill=pal[66]); d.ellipse([184, 66, 206, 88], fill=pal[80])
    d.polygon([(8, 138), (38, 120), (74, 126), (104, 138)], fill=pal[74])
    d.polygon([(148, 138), (176, 126), (206, 138)], fill=pal[74])
    for cx, cy in ((46, 92), (138, 86), (222, 98)):
        d.ellipse([cx - 26, cy - 5, cx + 26, cy + 10], fill=pal[73])
        d.ellipse([cx - 24, cy - 9, cx + 24, cy + 6], fill=pal[72])
        d.ellipse([cx - 18, cy - 14, cx + 18, cy + 2], fill=pal[71])
    save_bg_8bpp("bg_sailing_sky", sky, pal, allow_transparent=False, max_tiles=360)

    # 2. 2.5D Foreshortened Scrolling Ocean Layer (512x256, top half transparent!)
    sea = Image.new("RGB", (512, 256), TRANS_KEY)
    ds = ImageDraw.Draw(sea)
    for y0, y1, ci in [(136, 150, 26), (150, 170, 27), (170, 196, 28), (196, 226, 29), (226, 255, 30)]:
        ds.rectangle([0, y0, 511, y1], fill=pal[ci])
    ds.line([(0, 136), (511, 136)], fill=pal[24])
    # Repeating 64px-aligned foreshortened wave swells (reuses few 8x8 tiles!)
    for y, wlen, step in [(142, 10, 32), (158, 14, 32), (178, 20, 64), (202, 28, 64), (230, 36, 64)]:
        for x in range(0, 512, step):
            ox = x + ((y // 8) % 2) * (step // 2)
            ox = ox % 512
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
        "// Auto-generated 64x64 bit-packed exact 8x8px Isometric Collision Masks (512x512 worlds)",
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
    print(f"[OK]   Generated {path} (exact 64x64 isometric diagonal collision masks)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    all_16 = [(r, c) for r in range(4) for c in range(4)]
    walk_12 = [(r, c) for r in range(3) for c in range(4)]

    # 1. Core Sprites (Natural Full-Color Pipeline)
    process_sprite_cells("luffy_walk", 32, 32, walk_12, ["luffy_walk", "walk", "1797044224642"], (220, 48, 48))
    process_sprite_cells("luffy_combat_side", 32, 32, all_16, ["luffy_combat_side", "combat_side", "wa0000", "side"], (220, 64, 48), clean_sparkle=True)
    process_sprite_cells("luffy_combat_ud", 32, 32, all_16, ["luffy_combat_ud", "combat_ud", "4dir", "up_down", "ud"], (240, 120, 48), clean_sparkle=True)
    process_sprite_cells("morgan_boss", 64, 64, all_16, ["morgan_boss", "morgan", "1797044286847"], (232, 232, 240), clean_sparkle=True)
    process_sprite_cells("boat_props", 32, 32, all_16, ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=True, strip_floor_shadow=False, anchor_bottom=False, uniform_scale=False)
    process_sprite_cells("boat_battle", 64, 32, [(1, 0), (1, 1), (1, 2), (1, 3)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False)
    process_sprite_cells("sea_king", 64, 64, all_16, ["sea_king", "seaking", "lord", "monster"], (208, 64, 72), clean_sparkle=True, strip_floor_shadow=False)

    # 2. Split Foosha NPCs & Portraits (Dedicated 15-color natural palette per character!)
    npc_kw = ["foosha_npcs", "foosha", "npc", "makino"]
    process_sprite_cells("npc_makino",  32, 32, [(0, 0), (0, 1), (0, 2), (0, 3)], npc_kw, (72, 168, 84))
    process_sprite_cells("npc_woop",    32, 32, [(1, 0), (1, 1), (1, 2), (1, 3)], npc_kw, (148, 104, 68))
    process_sprite_cells("npc_dadan",   32, 32, [(2, 0), (2, 1), (2, 2), (2, 3)], npc_kw, (216, 112, 56))
    process_sprite_cells("port_luffy",  32, 32, [(3, 0)], npc_kw, (220, 60, 48),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_makino", 32, 32, [(3, 1)], npc_kw, (72, 168, 84),  strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_woop",   32, 32, [(3, 2)], npc_kw, (148, 104, 68), strip_floor_shadow=False, anchor_bottom=False)
    process_sprite_cells("port_dadan",  32, 32, [(3, 3)], npc_kw, (216, 112, 56), strip_floor_shadow=False, anchor_bottom=False)

    # 3. Hardware BG UI Frames (0 sprites -> 100% readable white dialogue text!) + VFX + 2.5D Port Landmarks
    generate_bg_ui_layers()
    generate_ui_fx_sheet()
    generate_port_landmarks()

    # 4. Isometric 2.5D Worlds (512x512 bpp_8) + 2.5D Parallax Sailing Sea + 64x64 Collision Header
    iso_pal = make_iso_palette()
    foosha_coll = build_iso_foosha(iso_pal)
    shells_town_coll = build_iso_shells_town(iso_pal)
    shells_arena_coll = build_iso_boss_arena(iso_pal)
    write_collision_header(foosha_coll, shells_town_coll, shells_arena_coll)
    build_25d_sailing_and_ocean(iso_pal)

    print("[DONE] Isometric 2.5D Engine + Fixed Hardware BG Dialogue + 2.5D Sailing generated!")


if __name__ == "__main__":
    main()
