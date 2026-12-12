import json
import os
import struct
from collections import deque
from PIL import Image, ImageDraw

RAW_DIR = "raw_png"
OUT_DIR = "graphics"

# Transparent key color at palette index 0 (classic GBA magenta)
TRANS_KEY = (255, 0, 255)


def write_bmp_4bpp(path, indices, width, height, palette_rgb):
    """Write a clean uncompressed 4-bit indexed BMP (BITMAPINFOHEADER, 16 colors)."""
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
        40,
        width,
        height,
        1,
        4,
        0,
        img_size,
        2835,
        2835,
        16,
        16,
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


def border_flood_remove_bg(rgba_img, tol=58):
    """Flood-fill from cell edges to strip royal-blue background while protecting blue clothes."""
    img = rgba_img.copy()
    w, h = img.size
    px = img.load()

    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    bg_r = sum(c[0] for c in corners) // 4
    bg_g = sum(c[1] for c in corners) // 4
    bg_b = sum(c[2] for c in corners) // 4

    def is_bg(r, g, b, a):
        if a < 128:
            return True
        dist = abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)
        if dist <= tol:
            return True
        if r < 45 and g < 62 and b > 85 and (b - r) > 45:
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

    return img


def quantize_rgba_to_4bpp(rgba_img):
    """Quantize RGBA image to 15 opaque colors + index 0 transparent."""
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

    pal_img = Image.new("P", (1, 1))
    flat = []
    for c in palette[1:]:
        flat.extend(c)
    while len(flat) < 768:
        flat.extend((0, 0, 0))
    pal_img.putpalette(flat)

    rgb_full = rgba_img.convert("RGB")
    mapped = rgb_full.quantize(palette=pal_img, dither=Image.Dither.NONE)
    mdata = list(mapped.getdata())

    indices = [0] * (w * h)
    for i in range(w * h):
        if mask[i]:
            indices[i] = (mdata[i] % 15) + 1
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
            outline=(20, 20, 30, 255),
            width=2,
        )
        draw.ellipse(
            [cell_w // 2 - 4, y0 + cell_h // 2 - 4, cell_w // 2 + 4, y0 + cell_h // 2 + 4],
            fill=(255, 240, 120, 255),
        )
    return img


def process_sprite_sheet(name, cell_w, cell_h, rows_to_keep, keywords, accent_rgb, clean_sparkle=False, tight_fit=False):
    src_path = find_raw_file(name, keywords)
    num_frames = len(rows_to_keep) * 4

    if src_path is None:
        print(f"[WARN] Missing raw image for '{name}' in {RAW_DIR}/ -> using placeholder.")
        stacked = make_placeholder_sheet(cell_w, cell_h, num_frames, accent_rgb)
    else:
        print(f"[OK]   Converting {src_path} -> {OUT_DIR}/{name}.bmp ({cell_w}x{cell_h} x {num_frames} frames)")
        raw = Image.open(src_path).convert("RGBA")
        w, h = raw.size
        grid_w = w / 4.0
        grid_h = h / 4.0

        stacked = Image.new("RGBA", (cell_w, cell_h * num_frames), (0, 0, 0, 0))
        frame_idx = 0
        for r in rows_to_keep:
            for c in range(4):
                x0 = int(round(c * grid_w))
                y0 = int(round(r * grid_h))
                x1 = int(round((c + 1) * grid_w))
                y1 = int(round((r + 1) * grid_h))
                cell = raw.crop((x0, y0, x1, y1))

                if clean_sparkle and r == 3 and c == 3:
                    cw, ch = cell.size
                    cpx = cell.load()
                    bg_sample = cpx[0, 0]
                    sx0 = int(cw * 0.78)
                    sy0 = int(ch * 0.78)
                    for yy in range(sy0, ch):
                        for xx in range(sx0, cw):
                            cpx[xx, yy] = bg_sample

                cell = border_flood_remove_bg(cell)
                if tight_fit:
                    bbox = cell.getbbox()
                    if bbox:
                        cropped = cell.crop(bbox)
                        cw, ch = cropped.size
                        scale = min((cell_w - 2) / max(1, cw), (cell_h - 2) / max(1, ch))
                        nw = max(1, int(round(cw * scale)))
                        nh = max(1, int(round(ch * scale)))
                        resized = cropped.resize((nw, nh), Image.Resampling.NEAREST)
                        canvas = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
                        ox = (cell_w - nw) // 2
                        oy = cell_h - nh - 1
                        canvas.paste(resized, (ox, max(0, oy)))
                        cell = canvas
                    else:
                        cell = cell.resize((cell_w, cell_h), Image.Resampling.NEAREST)
                else:
                    cell = cell.resize((cell_w, cell_h), Image.Resampling.NEAREST)

                stacked.paste(cell, (0, frame_idx * cell_h))
                frame_idx += 1

    indices, palette = quantize_rgba_to_4bpp(stacked)
    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_4bpp(bmp_path, indices, cell_w, cell_h * num_frames, palette)

    meta = {
        "type": "sprite",
        "height": cell_h,
        "bpp_mode": "bpp_4",
    }
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump(meta, jf, indent=4)


def generate_ui_fx_sheet():
    """Generate crisp 16x16 UI, HUD bars, rubber-arm Pistol, Earth Fissure, and Meat sprites."""
    pal = [
        TRANS_KEY,       # 0 transparent
        (16, 24, 52),    # 1 deep navy panel fill
        (40, 52, 88),    # 2 bar track dark slate
        (248, 248, 248), # 3 pure white
        (24, 20, 28),    # 4 crisp outline black
        (248, 208, 64),  # 5 gold / poise / parry
        (224, 52, 48),   # 6 crimson red / boss HP / danger
        (60, 208, 96),   # 7 emerald green / Luffy HP
        (248, 196, 148), # 8 Luffy skin peach
        (216, 144, 96),  # 9 skin shade
        (152, 84, 44),   # 10 meat brown / dirt
        (92, 52, 28),    # 11 dark fissure / meat shade
        (248, 132, 40),  # 12 orange glow
        (176, 184, 200), # 13 bone grey / stone
        (120, 24, 36),   # 14 dark crimson
        (252, 244, 168), # 15 bright flash yellow
    ]

    num_frames = 28
    img = Image.new("RGB", (16, 16 * num_frames), TRANS_KEY)
    d = ImageDraw.Draw(img)

    def box(frame):
        return frame * 16

    # Frame 0: Dark RPG Dialogue / HUD Panel Tile (navy fill + gold top/bottom rim)
    y0 = box(0)
    d.rectangle([0, y0, 15, y0 + 15], fill=pal[1])
    d.line([(0, y0), (15, y0)], fill=pal[4])
    d.line([(0, y0 + 1), (15, y0 + 1)], fill=pal[5])
    d.line([(0, y0 + 14), (15, y0 + 14)], fill=pal[5])
    d.line([(0, y0 + 15), (15, y0 + 15)], fill=pal[4])

    # Frame 1: Solid Navy Panel Fill (for middle rows of dialogue box)
    y0 = box(1)
    d.rectangle([0, y0, 15, y0 + 15], fill=pal[1])

    # Frames 2..6: Luffy HP Bar Segment (0/4 .. 4/4 green)
    for step in range(5):
        y0 = box(2 + step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[2])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[7])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[15])

    # Frames 7..11: Morgan HP Bar Segment (0/4 .. 4/4 crimson)
    for step in range(5):
        y0 = box(7 + step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[4])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[2])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[6])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[12])
            d.line([(0, y0 + 10), (fw, y0 + 10)], fill=pal[14])

    # Frames 12..16: Morgan Poise Bar Segment (0/4 .. 4/4 amber gold)
    for step in range(5):
        y0 = box(12 + step)
        d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
        d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[2])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 6, fw, y0 + 9], fill=pal[5])
            d.line([(0, y0 + 6), (fw, y0 + 6)], fill=pal[15])

    # Frame 17: Rubber Arm Horizontal (for Left/Right Pistol)
    y0 = box(17)
    d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[8])
    d.line([(0, y0 + 9), (15, y0 + 9)], fill=pal[9])

    # Frame 18: Rubber Arm Vertical (for Up/Down Pistol)
    y0 = box(18)
    d.rectangle([5, y0, 10, y0 + 15], fill=pal[4])
    d.rectangle([6, y0, 9, y0 + 15], fill=pal[8])
    d.line([(9, y0), (9, y0 + 15)], fill=pal[9])

    # Frame 19: Rubber Fist Right (HFLIP for Left)
    y0 = box(19)
    d.rectangle([0, y0 + 5, 4, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 4, y0 + 9], fill=pal[8])
    d.rounded_rectangle([3, y0 + 2, 14, y0 + 13], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([5, y0 + 9, 13, y0 + 12], fill=pal[9])
    d.line([(10, y0 + 3), (10, y0 + 11)], fill=pal[4])
    d.line([(12, y0 + 6), (14, y0 + 6)], fill=pal[4])
    d.line([(12, y0 + 9), (14, y0 + 9)], fill=pal[4])
    d.point([(15, y0 + 4), (15, y0 + 8), (15, y0 + 11)], fill=pal[3])

    # Frame 20: Rubber Fist Down (VFLIP for Up)
    y0 = box(20)
    d.rectangle([5, y0, 10, y0 + 4], fill=pal[4])
    d.rectangle([6, y0, 9, y0 + 4], fill=pal[8])
    d.rounded_rectangle([2, y0 + 3, 13, y0 + 14], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([3, y0 + 10, 12, y0 + 13], fill=pal[9])
    d.line([(5, y0 + 10), (5, y0 + 13)], fill=pal[4])
    d.line([(8, y0 + 10), (8, y0 + 13)], fill=pal[4])
    d.line([(11, y0 + 10), (11, y0 + 13)], fill=pal[4])
    d.point([(4, y0 + 15), (8, y0 + 15), (12, y0 + 15)], fill=pal[3])

    # Frame 21: Ground-Splitter Earth Crack Fissure
    y0 = box(21)
    d.polygon([(1, y0 + 11), (5, y0 + 6), (9, y0 + 8), (14, y0 + 5), (13, y0 + 12), (8, y0 + 13), (3, y0 + 14)], fill=pal[11], outline=pal[4])
    d.line([(2, y0 + 10), (6, y0 + 8), (10, y0 + 10), (13, y0 + 7)], fill=pal[4], width=2)
    d.rectangle([3, y0 + 3, 5, y0 + 5], fill=pal[10], outline=pal[4])
    d.rectangle([10, y0 + 2, 12, y0 + 4], fill=pal[13], outline=pal[4])
    d.rectangle([11, y0 + 11, 13, y0 + 13], fill=pal[10], outline=pal[4])

    # Frame 22: Crimson Axe Telegraph Danger Zone
    y0 = box(22)
    d.ellipse([1, y0 + 3, 14, y0 + 13], outline=pal[6], width=2)
    d.line([(4, y0 + 5), (11, y0 + 11)], fill=pal[12], width=2)
    d.line([(11, y0 + 5), (4, y0 + 11)], fill=pal[12], width=2)
    d.point([(7, y0 + 8), (8, y0 + 8)], fill=pal[15])

    # Frame 23: Iconic Anime Bone-In Meat Pickup
    y0 = box(23)
    # Bone ends sticking out left & right
    d.ellipse([0, y0 + 5, 4, y0 + 9], fill=pal[3], outline=pal[4])
    d.ellipse([0, y0 + 8, 4, y0 + 12], fill=pal[13], outline=pal[4])
    d.ellipse([11, y0 + 5, 15, y0 + 9], fill=pal[3], outline=pal[4])
    d.ellipse([11, y0 + 8, 15, y0 + 12], fill=pal[13], outline=pal[4])
    # Roasted meat center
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

    # Frame 27: Bold Red/Yellow Alert "!"
    y0 = box(27)
    d.rounded_rectangle([2, y0 + 1, 13, y0 + 14], radius=2, fill=pal[5], outline=pal[6])
    d.rectangle([6, y0 + 3, 9, y0 + 9], fill=pal[6], outline=pal[4])
    d.rectangle([6, y0 + 11, 9, y0 + 13], fill=pal[6], outline=pal[4])

    # Map RGB pixels directly to exact palette indices
    color_to_idx = {c: i for i, c in enumerate(pal)}
    w, h = img.size
    px = img.load()
    indices = [0] * (w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            indices[row + x] = color_to_idx[px[x, y]]

    bmp_path = os.path.join(OUT_DIR, "ui_fx.bmp")
    json_path = os.path.join(OUT_DIR, "ui_fx.json")
    write_bmp_4bpp(bmp_path, indices, w, h, pal)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 16, "bpp_mode": "bpp_4"}, jf, indent=4)
    print(f"[OK]   Generated UI/FX sprite sheet {bmp_path} (16x{h}, {num_frames} frames)")


def save_bg_4bpp(name, rgb_img, palette_rgb):
    """Save 256x256 4bpp regular_bg with index 0 STRICTLY RESERVED as transparent key."""
    assert palette_rgb[0] == TRANS_KEY, "BG palette index 0 must be TRANS_KEY!"
    w, h = rgb_img.size
    px = rgb_img.load()
    # Map visible pixels ONLY to indices 1..15 (never 0!)
    color_to_idx = {c: i for i, c in enumerate(palette_rgb) if i > 0}
    indices = [1] * (w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            c = px[x, y]
            idx = color_to_idx.get(c)
            if idx is None:
                best_i = 1
                best_d = 999999
                for pi in range(1, len(palette_rgb)):
                    pc = palette_rgb[pi]
                    d = abs(c[0] - pc[0]) + abs(c[1] - pc[1]) + abs(c[2] - pc[2])
                    if d < best_d:
                        best_d = d
                        best_i = pi
                idx = best_i
            indices[row + x] = idx

    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_4bpp(bmp_path, indices, w, h, palette_rgb)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_4_manual"}, jf, indent=4)
    print(f"[OK]   Generated background {bmp_path} ({w}x{h}, index-0 safe)")


def generate_backgrounds():
    # ================================================================
    # 1. FOOSHA VILLAGE PORT (256x256, 15 visible colors + index 0 key)
    # ================================================================
    pal_foosha = [
        TRANS_KEY,       # 0 transparent (UNUSED in pixels!)
        (24, 72, 160),   # 1 deep sea
        (40, 112, 200),  # 2 ocean mid
        (112, 192, 240), # 3 wave foam / shoreline
        (240, 212, 144), # 4 warm beach sand
        (212, 180, 108), # 5 sand shade / path
        (168, 112, 64),  # 6 pier plank light
        (120, 74, 38),   # 7 pier plank dark
        (76, 44, 24),    # 8 wood outline / pilings
        (84, 176, 76),   # 9 grass light
        (56, 136, 52),   # 10 grass dark
        (192, 64, 48),   # 11 Partys Bar red roof
        (140, 40, 32),   # 12 roof shade
        (244, 232, 204), # 13 cream wall / sails
        (248, 248, 248), # 14 pure white highlight
        (32, 28, 36),    # 15 dark outline
    ]
    img = Image.new("RGB", (256, 256), pal_foosha[2])
    d = ImageDraw.Draw(img)

    # Ocean texture & sparkles
    for y in range(0, 256, 12):
        for x in range((y // 12 % 2) * 16, 256, 32):
            d.line([(x, y), (x + 12, y)], fill=pal_foosha[1], width=2)
            d.line([(x + 4, y + 3), (x + 11, y + 3)], fill=pal_foosha[3], width=1)
            if (x + y) % 64 == 0:
                d.point([(x + 6, y + 3), (x + 7, y + 3)], fill=pal_foosha[14])

    # Shoreline foam & sandy beach (ix >= 104, iy <= 204)
    d.rectangle([94, 96, 255, 212], fill=pal_foosha[3])
    d.rectangle([98, 100, 255, 206], fill=pal_foosha[5])
    d.rectangle([104, 104, 255, 200], fill=pal_foosha[4])
    # Dithered sand pebbles
    for y in range(112, 196, 14):
        for x in range(112, 248, 22):
            off = (y // 14 % 2) * 9
            d.rectangle([x + off, y, x + off + 2, y + 1], fill=pal_foosha[5])

    # Village green hillside (top right: ix >= 104, iy <= 108)
    d.rectangle([104, 0, 255, 108], fill=pal_foosha[9])
    d.rectangle([104, 104, 255, 109], fill=pal_foosha[10])
    for y in range(10, 100, 14):
        for x in range(110, 248, 18):
            off = (y // 14 % 2) * 8
            d.line([(x + off, y), (x + off + 3, y - 2)], fill=pal_foosha[10])
            d.line([(x + off + 3, y), (x + off + 5, y - 2)], fill=pal_foosha[10])

    # Dirt path leading from Partys Bar down to the Pier
    d.rectangle([144, 80, 192, 152], fill=pal_foosha[5])
    d.rectangle([148, 84, 188, 148], fill=pal_foosha[4])

    # Foosha Windmill Landmark (upper center-left of village)
    d.rectangle([118, 22, 148, 86], fill=pal_foosha[13], outline=pal_foosha[15])
    d.polygon([(114, 24), (133, 4), (152, 24)], fill=pal_foosha[11], outline=pal_foosha[15])
    d.rectangle([129, 64, 138, 86], fill=pal_foosha[8])
    # Windmill blades
    d.line([(108, 12), (158, 56)], fill=pal_foosha[7], width=4)
    d.line([(158, 12), (108, 56)], fill=pal_foosha[7], width=4)
    d.line([(110, 14), (156, 54)], fill=pal_foosha[6], width=2)
    d.line([(156, 14), (110, 54)], fill=pal_foosha[6], width=2)
    d.ellipse([129, 30, 137, 38], fill=pal_foosha[8], outline=pal_foosha[15])

    # Partys Bar (upper right landmark)
    d.rectangle([172, 16, 248, 52], fill=pal_foosha[11], outline=pal_foosha[15])
    for ry in range(24, 52, 8):
        d.line([(173, ry), (247, ry)], fill=pal_foosha[12])
    d.rectangle([178, 52, 242, 86], fill=pal_foosha[13], outline=pal_foosha[8])
    d.rectangle([202, 62, 218, 86], fill=pal_foosha[8], outline=pal_foosha[15])
    d.rectangle([184, 60, 196, 72], fill=pal_foosha[2], outline=pal_foosha[8])
    d.rectangle([224, 60, 236, 72], fill=pal_foosha[2], outline=pal_foosha[8])
    # Partys Bar red-and-white awning strip
    for ax in range(178, 242, 8):
        col = pal_foosha[11] if ((ax // 8) % 2 == 0) else pal_foosha[14]
        d.rectangle([ax, 52, ax + 7, 57], fill=col)

    # Wooden Pier jutting left into ocean (ix=24..148, iy=130..172)
    # Water shadow beneath pier
    d.rectangle([24, 173, 148, 182], fill=pal_foosha[1])
    d.rectangle([24, 130, 148, 172], fill=pal_foosha[6], outline=pal_foosha[8])
    for px_x in range(32, 148, 8):
        d.line([(px_x, 131), (px_x, 171)], fill=pal_foosha[7])
    d.line([(25, 133), (147, 133)], fill=pal_foosha[4])
    d.line([(25, 169), (147, 169)], fill=pal_foosha[7])
    # Pier bollards / mooring posts
    for bx in (28, 68, 108):
        d.rectangle([bx, 126, bx + 7, 134], fill=pal_foosha[7], outline=pal_foosha[15])
        d.rectangle([bx + 1, 127, bx + 5, 129], fill=pal_foosha[4])
        d.rectangle([bx, 168, bx + 7, 176], fill=pal_foosha[7], outline=pal_foosha[15])
        d.rectangle([bx + 1, 169, bx + 5, 171], fill=pal_foosha[4])

    save_bg_4bpp("bg_foosha", img, pal_foosha)

    # ================================================================
    # 2. SEA KING OCEAN MINIGAME BACKDROP (256x256, index-0 safe!)
    # ================================================================
    pal_ocean = [
        TRANS_KEY,       # 0 transparent (UNUSED!)
        (68, 152, 236),  # 1 sky zenith blue
        (104, 184, 248), # 2 sky mid blue
        (156, 216, 252), # 3 sky horizon light
        (248, 248, 252), # 4 cloud bright white
        (204, 224, 244), # 5 cloud soft shadow
        (248, 224, 112), # 6 warm sun glow
        (48, 128, 160),  # 7 distant island silhouette
        (32, 104, 200),  # 8 ocean horizon
        (24, 80, 176),   # 9 ocean mid
        (16, 56, 140),   # 10 ocean deep
        (12, 36, 104),   # 11 ocean abyss
        (64, 152, 232),  # 12 wave highlight
        (144, 216, 248), # 13 foam crest
        (24, 36, 72),    # 14 dark wave trough
        (240, 244, 252), # 15 glint white
    ]
    img = Image.new("RGB", (256, 256), pal_ocean[1])
    d = ImageDraw.Draw(img)

    # Sky bands with pixel dithering transitions
    d.rectangle([0, 0, 255, 76], fill=pal_ocean[1])
    d.rectangle([0, 76, 255, 108], fill=pal_ocean[2])
    d.rectangle([0, 108, 255, 132], fill=pal_ocean[3])
    for x in range(0, 256, 2):
        d.point([(x, 75), (x + 1, 77)], fill=pal_ocean[2])
        d.point([(x, 107), (x + 1, 109)], fill=pal_ocean[3])

    # Warm sun & distant Dawn Island silhouette on horizon
    d.ellipse([186, 60, 212, 86], fill=pal_ocean[6])
    d.polygon([(12, 132), (38, 118), (74, 122), (96, 132)], fill=pal_ocean[7])

    # Fluffy shaded clouds (kept below HUD strip y=56..72 so text stays crisp)
    for cx, cy in ((50, 88), (138, 82), (222, 96)):
        d.ellipse([cx - 26, cy - 8, cx + 26, cy + 10], fill=pal_ocean[5])
        d.ellipse([cx - 24, cy - 11, cx + 24, cy + 6], fill=pal_ocean[4])
        d.ellipse([cx - 14, cy - 16, cx + 14, cy + 4], fill=pal_ocean[4])

    # Layered ocean swells
    d.rectangle([0, 132, 255, 156], fill=pal_ocean[8])
    d.rectangle([0, 156, 255, 188], fill=pal_ocean[9])
    d.rectangle([0, 188, 255, 224], fill=pal_ocean[10])
    d.rectangle([0, 224, 255, 255], fill=pal_ocean[11])
    d.line([(0, 132), (255, 132)], fill=pal_ocean[13])

    for y in range(138, 248, 12):
        for x in range((y % 24), 256, 32):
            d.line([(x, y), (x + 18, y)], fill=pal_ocean[12], width=2)
            d.line([(x + 3, y - 2), (x + 12, y - 2)], fill=pal_ocean[13], width=1)
            d.line([(x + 5, y + 3), (x + 16, y + 3)], fill=pal_ocean[14], width=1)

    save_bg_4bpp("bg_ocean", img, pal_ocean)

    # ================================================================
    # 3. EAST BLUE OPEN-SEA SAILING MAP (256x256, index-0 safe!)
    # ================================================================
    pal_sea = [
        TRANS_KEY,       # 0 transparent (UNUSED!)
        (24, 80, 180),   # 1 deep ocean base
        (36, 108, 208),  # 2 ocean wave mid
        (76, 160, 232),  # 3 shallow reef water
        (168, 224, 252), # 4 crashing surf foam
        (240, 212, 140), # 5 island sand
        (76, 172, 72),   # 6 island grass light
        (48, 128, 48),   # 7 island forest dark
        (188, 60, 48),   # 8 Foosha red roof
        (236, 240, 248), # 9 Marine HQ white
        (40, 88, 176),   # 10 Marine HQ blue roof
        (152, 100, 52),  # 11 wooden dock
        (116, 120, 132), # 12 sea rock light
        (72, 76, 88),    # 13 sea rock shadow
        (248, 216, 84),  # 14 golden dock beacon
        (24, 24, 36),    # 15 dark outline
    ]
    img = Image.new("RGB", (256, 256), pal_sea[1])
    d = ImageDraw.Draw(img)

    # Animated-look ocean grid waves
    for y in range(8, 256, 14):
        for x in range((y // 14 % 2) * 16, 256, 32):
            d.line([(x, y), (x + 12, y)], fill=pal_sea[2], width=2)
            if (x + y) % 48 == 0:
                d.line([(x + 3, y - 2), (x + 9, y - 2)], fill=pal_sea[3], width=1)

    # Dawn Island (SW: center ix=48, iy=188, r=32)
    d.ellipse([10, 150, 86, 226], fill=pal_sea[3])
    d.ellipse([14, 154, 82, 222], fill=pal_sea[4])
    d.ellipse([18, 158, 78, 218], fill=pal_sea[5])
    d.ellipse([24, 164, 72, 210], fill=pal_sea[6])
    d.ellipse([28, 168, 52, 192], fill=pal_sea[7])
    # Foosha houses + pier
    d.rectangle([44, 178, 58, 190], fill=pal_sea[8], outline=pal_sea[15])
    d.rectangle([72, 180, 92, 190], fill=pal_sea[11], outline=pal_sea[15])

    # Three solid Sea Rocks with surf foam (matching main.cpp collisions!)
    rocks = [(120, 132, 15), (146, 176, 13), (84, 84, 13)]
    for rx, ry, rr in rocks:
        d.ellipse([rx - rr - 3, ry - rr - 3, rx + rr + 3, ry + rr + 3], fill=pal_sea[3])
        d.ellipse([rx - rr - 1, ry - rr - 1, rx + rr + 1, ry + rr + 1], fill=pal_sea[4])
        d.ellipse([rx - rr + 2, ry - rr + 2, rx + rr - 2, ry + rr - 2], fill=pal_sea[13], outline=pal_sea[15])
        d.ellipse([rx - rr + 4, ry - rr + 3, rx + rr - 5, ry + rr - 6], fill=pal_sea[12])

    # Shells Town Island (NE: center ix=202, iy=78, r=34)
    d.ellipse([162, 38, 242, 118], fill=pal_sea[3])
    d.ellipse([166, 42, 238, 114], fill=pal_sea[4])
    d.ellipse([170, 46, 234, 110], fill=pal_sea[5])
    d.ellipse([176, 52, 228, 104], fill=pal_sea[6])
    # 153rd Marine Base Fortress
    d.rectangle([186, 56, 218, 84], fill=pal_sea[9], outline=pal_sea[15])
    d.rectangle([186, 56, 218, 65], fill=pal_sea[10], outline=pal_sea[15])
    d.rectangle([198, 72, 206, 84], fill=pal_sea[15])
    # Shells Town Harbor Dock jutting west (target landing zone!)
    d.rectangle([148, 76, 172, 90], fill=pal_sea[11], outline=pal_sea[15])
    d.rectangle([152, 79, 160, 87], fill=pal_sea[14], outline=pal_sea[15])

    save_bg_4bpp("bg_overworld", img, pal_sea)

    # ================================================================
    # 4. SHELLS TOWN 153RD MARINE BASE COURTYARD (256x256, index-0 safe!)
    # ================================================================
    pal_shells = [
        TRANS_KEY,       # 0 transparent (UNUSED! Fixes black checkerboard!)
        (228, 200, 148), # 1 warm sand flagstone light
        (212, 180, 128), # 2 warm sand flagstone mid
        (184, 152, 104), # 3 tile grout / weathered cracks
        (152, 120, 80),  # 4 dark sand shadow
        (236, 240, 244), # 5 Marine HQ white wall
        (188, 196, 208), # 6 wall shadow / stone trim
        (36, 88, 176),   # 7 Marine banner blue
        (24, 56, 120),   # 8 Marine banner dark
        (132, 136, 148), # 9 chain-link fence metal
        (76, 80, 92),    # 10 fence post dark
        (132, 84, 44),   # 11 execution post wood
        (88, 52, 28),    # 12 wood shade
        (248, 216, 84),  # 13 gold Marine emblem
        (96, 152, 72),   # 14 courtyard grass tuft
        (28, 24, 32),    # 15 crisp dark outline
    ]
    img = Image.new("RGB", (256, 256), pal_shells[1])
    d = ImageDraw.Draw(img)

    # Sun-baked sandy courtyard flagstones (NO index 0!)
    for y in range(60, 256, 16):
        for x in range(0, 256, 16):
            fill = pal_shells[1] if ((x // 16 + y // 16) % 2 == 0) else pal_shells[2]
            d.rectangle([x, y, x + 15, y + 15], fill=fill)
            d.line([(x, y), (x + 15, y)], fill=pal_shells[3])
            d.line([(x, y), (x, y + 15)], fill=pal_shells[3])
            if (x * 3 + y * 5) % 48 == 0:
                d.line([(x + 4, y + 6), (x + 9, y + 10)], fill=pal_shells[4])

    # Top Marine HQ plaster wall (iy=0..68)
    d.rectangle([0, 0, 255, 68], fill=pal_shells[5])
    d.rectangle([0, 56, 255, 68], fill=pal_shells[6])
    d.line([(0, 68), (255, 68)], fill=pal_shells[15])
    # Wall cast shadow on ground
    d.rectangle([0, 69, 255, 76], fill=pal_shells[4])

    # Marine HQ central gate arch
    d.rectangle([112, 34, 144, 68], fill=pal_shells[10], outline=pal_shells[15])
    d.rectangle([116, 38, 140, 68], fill=pal_shells[8])

    # Blue & Gold Marine Banners flanking gate
    for bx in (44, 184):
        d.rectangle([bx, 18, bx + 28, 52], fill=pal_shells[7], outline=pal_shells[8])
        d.polygon([(bx, 52), (bx + 14, 60), (bx + 28, 52)], fill=pal_shells[7], outline=pal_shells[8])
        d.ellipse([bx + 8, 28, bx + 20, 40], fill=pal_shells[13], outline=pal_shells[8])

    # Chain-link perimeter border around courtyard
    d.rectangle([10, 72, 245, 224], outline=pal_shells[10], width=2)
    for x in range(18, 240, 16):
        d.line([(x, 72), (x, 80)], fill=pal_shells[9], width=1)
        d.rectangle([x - 1, 70, x + 1, 74], fill=pal_shells[10])

    # Iconic Wooden Execution Cross-Post (Zoro's post) near upper-left
    d.ellipse([34, 114, 58, 124], fill=pal_shells[4])
    d.rectangle([43, 86, 49, 120], fill=pal_shells[11], outline=pal_shells[15])
    d.rectangle([31, 94, 61, 100], fill=pal_shells[11], outline=pal_shells[15])
    d.line([(44, 88), (44, 118)], fill=pal_shells[12])

    # Small grass tufts by the fence corners
    for gx, gy in ((22, 84), (226, 86), (24, 212), (224, 210)):
        d.rectangle([gx, gy, gx + 6, gy + 4], fill=pal_shells[14])

    save_bg_4bpp("bg_shells", img, pal_shells)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    # 1. Core 7 Character & Prop Sprite Sheets
    process_sprite_sheet(
        "luffy_walk", 32, 32, [0, 1, 2],
        ["luffy_walk", "walk", "1797044224642"], (220, 48, 48), clean_sparkle=False
    )
    process_sprite_sheet(
        "luffy_combat_side", 32, 32, [0, 1, 2, 3],
        ["luffy_combat_side", "combat_side", "wa0000", "side"], (220, 64, 48), clean_sparkle=True
    )
    process_sprite_sheet(
        "luffy_combat_ud", 32, 32, [0, 1, 2, 3],
        ["luffy_combat_ud", "combat_ud", "4dir", "up_down", "ud"], (240, 120, 48), clean_sparkle=True
    )
    process_sprite_sheet(
        "morgan_boss", 64, 64, [0, 1, 2, 3],
        ["morgan_boss", "morgan", "1797044286847"], (232, 232, 240), clean_sparkle=True
    )
    process_sprite_sheet(
        "foosha_npcs", 32, 32, [0, 1, 2, 3],
        ["foosha_npcs", "foosha", "npc", "makino"], (80, 180, 96), clean_sparkle=False
    )
    process_sprite_sheet(
        "boat_props", 32, 32, [0, 1, 2, 3],
        ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=True
    )
    # 2. Dedicated 64x32 Side-View Battle Boat (extracted from Row 1 of boat_props!)
    process_sprite_sheet(
        "boat_battle", 64, 32, [1],
        ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=False, tight_fit=True
    )
    process_sprite_sheet(
        "sea_king", 64, 64, [0, 1, 2, 3],
        ["sea_king", "seaking", "lord", "monster"], (208, 64, 72), clean_sparkle=True
    )

    # 3. Procedural UI, HUD Bars, Rubber Arm, Earth Fissure & Meat Sheet
    generate_ui_fx_sheet()

    # 4. All 4 Index-0-Safe Pixel-Art Backgrounds
    generate_backgrounds()
    print("[DONE] Patch 1 GBA assets generated cleanly in graphics/.")


if __name__ == "__main__":
    main()
