import json
import os
import struct
from collections import deque
from PIL import Image, ImageDraw

RAW_DIR = "raw_png"
OUT_DIR = "graphics"
SRC_DIR = "src"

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

    # Frame 1: Solid Navy Panel Fill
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

    # Frame 17: Rubber Arm Horizontal
    y0 = box(17)
    d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[8])
    d.line([(0, y0 + 9), (15, y0 + 9)], fill=pal[9])

    # Frame 18: Rubber Arm Vertical
    y0 = box(18)
    d.rectangle([5, y0, 10, y0 + 15], fill=pal[4])
    d.rectangle([6, y0, 9, y0 + 15], fill=pal[8])
    d.line([(9, y0), (9, y0 + 15)], fill=pal[9])

    # Frame 19: Rubber Fist Right
    y0 = box(19)
    d.rectangle([0, y0 + 5, 4, y0 + 10], fill=pal[4])
    d.rectangle([0, y0 + 6, 4, y0 + 9], fill=pal[8])
    d.rounded_rectangle([3, y0 + 2, 14, y0 + 13], radius=3, fill=pal[8], outline=pal[4])
    d.rectangle([5, y0 + 9, 13, y0 + 12], fill=pal[9])
    d.line([(10, y0 + 3), (10, y0 + 11)], fill=pal[4])
    d.line([(12, y0 + 6), (14, y0 + 6)], fill=pal[4])
    d.line([(12, y0 + 9), (14, y0 + 9)], fill=pal[4])
    d.point([(15, y0 + 4), (15, y0 + 8), (15, y0 + 11)], fill=pal[3])

    # Frame 20: Rubber Fist Down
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

    # Frame 23: Iconic Bone-In Meat Pickup
    y0 = box(23)
    d.ellipse([0, y0 + 5, 4, y0 + 9], fill=pal[3], outline=pal[4])
    d.ellipse([0, y0 + 8, 4, y0 + 12], fill=pal[13], outline=pal[4])
    d.ellipse([11, y0 + 5, 15, y0 + 9], fill=pal[3], outline=pal[4])
    d.ellipse([11, y0 + 8, 15, y0 + 12], fill=pal[13], outline=pal[4])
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
    """Save 256x256 or 512x512 4bpp regular_bg with index 0 STRICTLY RESERVED as transparent key."""
    assert palette_rgb[0] == TRANS_KEY, "BG palette index 0 must be TRANS_KEY!"
    w, h = rgb_img.size
    px = rgb_img.load()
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

    # Verify GBA 8x8 tile budget (< 1024 unique tiles)
    unique_tiles = set()
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            tile = tuple(indices[(ty + dy) * w + (tx + dx)] for dy in range(8) for dx in range(8))
            unique_tiles.add(tile)
    assert len(unique_tiles) < 900, f"{name} has {len(unique_tiles)} unique 8x8 tiles (limit 1024)!"

    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_4bpp(bmp_path, indices, w, h, palette_rgb)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_4_manual"}, jf, indent=4)
    print(f"[OK]   Generated {bmp_path} ({w}x{h}, {len(unique_tiles)} unique 8x8 tiles, index-0 safe)")


def render_tilemap_512(grid_32x32, tile_dict, fallback_tile):
    """Assemble a crisp 512x512 RGB image from a 32x32 grid of 16x16 pixel-art metatiles."""
    assert len(grid_32x32) == 32
    img = Image.new("RGB", (512, 512))
    for gy, row in enumerate(grid_32x32):
        assert len(row) == 32, f"Row {gy} has length {len(row)} (expected 32)"
        for gx, ch in enumerate(row):
            tile = tile_dict.get(ch, fallback_tile)
            img.paste(tile, (gx * 16, gy * 16))
    return img


def make_tile(pal, bg_idx, fn):
    t = Image.new("RGB", (16, 16), pal[bg_idx])
    d = ImageDraw.Draw(t)
    fn(d, pal)
    return t


# ==============================================================================
# MAP 1: FOOSHA VILLAGE & PORT (512x512, 32x32 Metatiles)
# ==============================================================================
def build_foosha_512():
    pal = [
        TRANS_KEY,       # 0 transparent (UNUSED)
        (24, 72, 164),   # 1 deep sea
        (40, 116, 208),  # 2 ocean mid
        (120, 200, 244), # 3 wave foam / shoreline
        (240, 212, 144), # 4 warm beach sand / path light
        (212, 176, 104), # 5 sand shade / dirt path
        (168, 112, 60),  # 6 wood pier light
        (116, 72, 36),   # 7 wood pier dark / trunks
        (72, 42, 22),    # 8 dark wood / doors
        (88, 180, 76),   # 9 lush grass light
        (56, 136, 52),   # 10 grass dark / canopy
        (36, 96, 44),    # 11 deep tree shadow
        (192, 64, 48),   # 12 Partys Bar / cottage red roof
        (140, 38, 32),   # 13 roof shadow
        (244, 234, 208), # 14 cream walls / flowers / sails
        (28, 24, 34),    # 15 dark outline
    ]

    tiles = {}
    # '.' Grass
    tiles["."] = make_tile(pal, 9, lambda d, p: (
        d.line([(2, 4), (4, 2)], fill=p[10]), d.line([(4, 4), (6, 2)], fill=p[10]),
        d.line([(10, 12), (12, 10)], fill=p[10]), d.point([(12, 4), (4, 13)], fill=p[10])
    ))
    # ',' Flower grass (walkable)
    tiles[","] = make_tile(pal, 9, lambda d, p: (
        d.rectangle([3, 3, 5, 5], fill=p[14]), d.point([(4, 4)], fill=p[12]),
        d.rectangle([10, 10, 12, 12], fill=p[4]), d.point([(11, 11)], fill=p[12]),
        d.line([(2, 13), (4, 11)], fill=p[10])
    ))
    # 'p' Dirt Village Path (walkable)
    tiles["p"] = make_tile(pal, 5, lambda d, p: (
        d.rectangle([1, 1, 14, 14], fill=p[4]),
        d.rectangle([3, 4, 5, 5], fill=p[5]), d.rectangle([10, 11, 12, 12], fill=p[5]),
        d.point([(12, 3), (4, 12)], fill=p[6])
    ))
    # 's' Beach Sand (walkable)
    tiles["s"] = make_tile(pal, 4, lambda d, p: (
        d.line([(2, 5), (6, 5)], fill=p[5]), d.line([(9, 12), (13, 12)], fill=p[5]),
        d.point([(12, 3), (4, 13)], fill=p[14])
    ))
    # 'f' Beach Shoreline Foam (walkable edge)
    tiles["f"] = make_tile(pal, 2, lambda d, p: (
        d.rectangle([0, 0, 15, 7], fill=p[4]),
        d.rectangle([0, 6, 15, 10], fill=p[3]),
        d.line([(2, 8), (6, 8)], fill=p[14]), d.line([(10, 9), (14, 9)], fill=p[14])
    ))
    # '~' Deep Ocean (solid)
    tiles["~"] = make_tile(pal, 2, lambda d, p: (
        d.line([(2, 4), (10, 4)], fill=p[1], width=2),
        d.line([(4, 6), (9, 6)], fill=p[3]),
        d.line([(6, 12), (14, 12)], fill=p[1], width=2),
        d.line([(8, 14), (13, 14)], fill=p[3])
    ))
    # 'W' Wooden Pier Plank (walkable)
    tiles["W"] = make_tile(pal, 6, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[6]),
        d.line([(0, 0), (15, 0)], fill=p[8]),
        d.line([(0, 15), (15, 15)], fill=p[8]),
        d.line([(0, 2), (15, 2)], fill=p[4]),
        d.line([(5, 1), (5, 14)], fill=p[7]),
        d.line([(11, 1), (11, 14)], fill=p[7])
    ))
    # 'B' Pier Bollard / Crate (solid)
    tiles["B"] = make_tile(pal, 6, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[6], outline=p[8]),
        d.rectangle([3, 3, 12, 12], fill=p[7], outline=p[15]),
        d.line([(4, 4), (11, 11)], fill=p[8]), d.line([(11, 4), (4, 11)], fill=p[8]),
        d.rectangle([4, 4, 11, 5], fill=p[4])
    ))
    # 'T' Lush Tree (solid)
    tiles["T"] = make_tile(pal, 9, lambda d, p: (
        d.ellipse([2, 10, 13, 15], fill=p[11]),
        d.rectangle([6, 9, 9, 14], fill=p[7], outline=p[8]),
        d.ellipse([1, 1, 14, 11], fill=p[10], outline=p[11]),
        d.ellipse([3, 2, 11, 8], fill=p[9]),
        d.point([(5, 4), (8, 3), (10, 5)], fill=p[4])
    ))
    # 'R' Red Roof (solid)
    tiles["R"] = make_tile(pal, 12, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[12]),
        d.line([(0, 4), (15, 4)], fill=p[13]), d.line([(0, 8), (15, 8)], fill=p[13]),
        d.line([(0, 12), (15, 12)], fill=p[13]), d.line([(0, 15), (15, 15)], fill=p[15])
    ))
    # 'A' Partys Bar Awning Roof Edge (solid)
    tiles["A"] = make_tile(pal, 14, lambda d, p: (
        d.rectangle([0, 0, 15, 8], fill=p[12]),
        d.rectangle([0, 8, 3, 15], fill=p[12]), d.rectangle([4, 8, 7, 15], fill=p[14]),
        d.rectangle([8, 8, 11, 15], fill=p[12]), d.rectangle([12, 8, 15, 15], fill=p[14]),
        d.line([(0, 15), (15, 15)], fill=p[15])
    ))
    # 'H' House Cream Wall + Window (solid)
    tiles["H"] = make_tile(pal, 14, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[14], outline=p[7]),
        d.rectangle([4, 4, 11, 11], fill=p[2], outline=p[8]),
        d.line([(7, 4), (7, 11)], fill=p[14]), d.line([(4, 7), (11, 7)], fill=p[14])
    ))
    # 'D' House Door (solid)
    tiles["D"] = make_tile(pal, 14, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[14], outline=p[7]),
        d.rectangle([3, 2, 12, 15], fill=p[7], outline=p[15]),
        d.rectangle([5, 4, 10, 8], fill=p[8]),
        d.point([(10, 10)], fill=p[4])
    ))
    # 'M' Windmill Tower & Sails (solid)
    tiles["M"] = make_tile(pal, 9, lambda d, p: (
        d.rectangle([2, 0, 13, 15], fill=p[14], outline=p[15]),
        d.line([(0, 0), (15, 15)], fill=p[7], width=3),
        d.line([(15, 0), (0, 15)], fill=p[7], width=3),
        d.line([(1, 1), (14, 14)], fill=p[4], width=1),
        d.line([(14, 1), (1, 14)], fill=p[4], width=1),
        d.ellipse([6, 6, 9, 9], fill=p[12], outline=p[15])
    ))
    # 'F' Wooden Fence (solid)
    tiles["F"] = make_tile(pal, 9, lambda d, p: (
        d.rectangle([1, 4, 4, 14], fill=p[6], outline=p[8]),
        d.rectangle([11, 4, 14, 14], fill=p[6], outline=p[8]),
        d.rectangle([0, 6, 15, 8], fill=p[6], outline=p[8]),
        d.rectangle([0, 10, 15, 12], fill=p[6], outline=p[8])
    ))

    # 32x32 Foosha Village & Port layout (512x512 px)
    grid = [
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT", # 0
        "TTT...RRRR.....RRRRRR...TTTT..TT", # 1  Windmill + Partys Bar roofs
        "TT....RMMR.....AAAAAA....TT...TT", # 2
        "TT....HHDH.....HHDHHH.........TT", # 3  Partys Bar entrance (col 17, row 4!)
        "TT.,..pppp.....pppppp.,......,TT", # 4  Village Square
        "T..,,.ppppppppppppppp....RRR..TT", # 5  Cottage East
        "T.,...ppppppppppppppp....HDH..TT", # 6
        "T..FF.ppp...,,,...ppp....ppp.,TT", # 7
        "T.....ppp..,...,..ppp....ppp..TT", # 8
        "T..T..ppp.........pppppppppp..TT", # 9
        "T.....ppp...FFF...ppp.......,..T", # 10
        "T.,...ppppppppppppppp.........,T", # 11 Main avenue south to beach
        "T.....ppppppppppppppp....T.....T", # 12
        "TT....,.....ppp.....,........,TT", # 13
        "TT..........ppp.............,.TT", # 14
        "TT..ssss....ppp....ssssssss...TT", # 15 Sandy shoreline begins
        "TT.ssssssssspppssssssssssssss.TT", # 16
        "TT.ssssssssspppssssssssssssss.TT", # 17
        "~~.ssssssssspppssssssssssssss.~~", # 18
        "~~~ffssssssspppssssssssssssff~~~", # 19
        "~~~~~~ffffffpppffffffffffff~~~~~", # 20
        "~~~~~~~~~~~~WWW~~~~~~~~~~~~~~~~~", # 21 Pier north junction
        "~~~~~~~~~~~~WWW~~~~~~~~~~~~~~~~~", # 22
        "~~~~~~~BWWWWWWWB~~~~~~~~~~~~~~~~", # 23 Broad harbor pier (west-east)
        "~~~~~~~WWWWWWWWW~~~~~~~~~~~~~~~~", # 24 Boat moored west at col 5..6, row 24!
        "~~~~~~~WWWWWWWWW~~~~~~~~~~~~~~~~", # 25
        "~~~~~~~BWWWWWWWB~~~~~~~~~~~~~~~~", # 26
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 27
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 28
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 29
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 30
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 31
    ]

    walkable_chars = {".", ",", "p", "s", "f", "W"}
    coll = [[0 if ch in walkable_chars else 1 for ch in row] for row in grid]
    img = render_tilemap_512(grid, tiles, tiles["."])
    save_bg_4bpp("bg_foosha", img, pal)
    return coll


# ==============================================================================
# MAP 2: EAST BLUE OPEN-SEA OVERWORLD (512x512, 32x32 Metatiles)
# ==============================================================================
def build_overworld_512():
    pal = [
        TRANS_KEY,       # 0 transparent (UNUSED)
        (20, 68, 168),   # 1 deep ocean base
        (32, 96, 196),   # 2 ocean mid wave
        (68, 152, 228),  # 3 shallow reef
        (168, 228, 252), # 4 wave crest / surf foam
        (240, 212, 140), # 5 island beach sand
        (76, 172, 72),   # 6 island grass light
        (44, 124, 48),   # 7 island forest dark
        (192, 56, 48),   # 8 red roof / Buggy tent red
        (240, 244, 248), # 9 white Marine HQ / tent stripe
        (36, 84, 176),   # 10 Marine HQ blue roof
        (152, 100, 52),  # 11 wooden harbor dock
        (120, 124, 136), # 12 sea rock light
        (72, 76, 88),    # 13 sea rock shadow
        (248, 216, 76),  # 14 golden harbor beacon
        (24, 24, 34),    # 15 dark outline
    ]

    tiles = {}
    # '~' Deep Sailable Sea
    tiles["~"] = make_tile(pal, 1, lambda d, p: (
        d.line([(2, 5), (10, 5)], fill=p[2], width=2),
        d.line([(4, 12), (13, 12)], fill=p[2], width=2),
        d.point([(6, 4), (10, 11)], fill=p[3])
    ))
    # 'w' Sparkling Shallow Wave (sailable)
    tiles["w"] = make_tile(pal, 2, lambda d, p: (
        d.line([(1, 4), (9, 4)], fill=p[3], width=2),
        d.line([(6, 11), (14, 11)], fill=p[3], width=2),
        d.line([(3, 3), (7, 3)], fill=p[4]), d.line([(8, 10), (12, 10)], fill=p[4])
    ))
    # 'O' Solid Sea Rock / Reef (solid)
    tiles["O"] = make_tile(pal, 1, lambda d, p: (
        d.ellipse([1, 2, 14, 14], fill=p[3]),
        d.ellipse([2, 3, 13, 13], fill=p[4]),
        d.polygon([(3, 12), (5, 4), (10, 3), (13, 11), (9, 13)], fill=p[13], outline=p[15]),
        d.polygon([(5, 10), (6, 5), (10, 5), (11, 9)], fill=p[12])
    ))
    # 'S' Island Sand Coast (solid)
    tiles["S"] = make_tile(pal, 3, lambda d, p: (
        d.rectangle([1, 1, 14, 14], fill=p[4]),
        d.rectangle([2, 2, 13, 13], fill=p[5]),
        d.point([(5, 5), (10, 10), (11, 4)], fill=p[11])
    ))
    # 'G' Island Forest Grass (solid)
    tiles["G"] = make_tile(pal, 6, lambda d, p: (
        d.ellipse([2, 2, 10, 10], fill=p[7]),
        d.ellipse([6, 6, 14, 14], fill=p[7]),
        d.ellipse([4, 3, 9, 8], fill=p[6])
    ))
    # 'V' Foosha Village Red Roof (solid)
    tiles["V"] = make_tile(pal, 6, lambda d, p: (
        d.rectangle([2, 3, 13, 9], fill=p[8], outline=p[15]),
        d.rectangle([3, 9, 12, 14], fill=p[9], outline=p[15]),
        d.rectangle([6, 11, 9, 14], fill=p[11])
    ))
    # 'M' Marine Base HQ Fortress (solid)
    tiles["M"] = make_tile(pal, 5, lambda d, p: (
        d.rectangle([1, 2, 14, 14], fill=p[9], outline=p[15]),
        d.rectangle([1, 2, 14, 6], fill=p[10], outline=p[15]),
        d.rectangle([6, 9, 9, 14], fill=p[15]),
        d.rectangle([3, 8, 5, 10], fill=p[10]), d.rectangle([10, 8, 12, 10], fill=p[10])
    ))
    # 'C' Orange Town Buggy Circus Tent (solid teaser!)
    tiles["C"] = make_tile(pal, 5, lambda d, p: (
        d.polygon([(1, 13), (8, 2), (14, 13)], fill=p[8], outline=p[15]),
        d.polygon([(5, 13), (8, 2), (10, 13)], fill=p[9]),
        d.rectangle([6, 10, 9, 13], fill=p[15])
    ))
    # 'D' Wooden Harbor Dock (sailable landing tile!)
    tiles["D"] = make_tile(pal, 2, lambda d, p: (
        d.rectangle([2, 4, 13, 12], fill=p[11], outline=p[15]),
        d.line([(6, 4), (6, 12)], fill=p[15]), d.line([(10, 4), (10, 12)], fill=p[15]),
        d.rectangle([6, 6, 9, 9], fill=p[14], outline=p[15])
    ))

    # 32x32 East Blue Archipelago (512x512 px)
    # SW = Dawn Island (Foosha), NE = Shells Town (Marine Base), SE = Orange Town (Buggy Teaser), NW = Syrup Village (Teaser)
    grid = [
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 0
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 1
        "~~~wSSSSw~~~~~~~~~~~~wSSSSSSw~~~", # 2  NW: Syrup Village | NE: Shells Town
        "~~wSGGGGSw~~~~~~~~~~wSGGMMGGSw~~", # 3
        "~~wSGVVGSw~~~~O~~~~~wSGGMMGGSw~~", # 4  Marine Base HQ at cols 24-25, rows 3-4
        "~~~wSSDSw~~~~~~~~~~~wDSGGGGSSw~~", # 5  Shells Town Dock at col 21, row 5!
        "~~~~wwww~~~~~~~~~~~~~wSSSSSSw~~~", # 6
        "~~~~~~~~~~~~~~~~~~~~~~wwwwww~~~~", # 7
        "~~~~~~~~~~~wO~~~~~~~~~~~~~~~~~~~", # 8
        "~~~~~~~~~~~~~~w~~~~~~~~~~~~~~~~~", # 9
        "~~~~~~O~~~~~~~~~~~~~~~~~~~~~~~~~", # 10
        "~~~~~~~~~~~~~~~~~~O~~~~~~~~~~~~~", # 11
        "~~~~~~~~~~~~~~~~~~~~~~~~~w~~~~~~", # 12
        "~~~~~~~~~~~~~wOOw~~~~~~~~~~~~~~~", # 13 Central East Blue Reefs
        "~~~~~~~~~~~~~wOOw~~~~~~~~~~~~~~~", # 14
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 15
        "~~~~~~~~w~~~~~~~~~~~~~~~~~~~~~~~", # 16
        "~~~~~~~~~~~~~~~~~~~~~O~~~~~~~~~~", # 17
        "~~~~~~~O~~~~~~~~~~~~~~~~~~~~~~~~", # 18
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 19
        "~~~~~~~~~~~~~~~~~w~~~~~~wSSSSw~~", # 20 SE: Orange Town (Buggy Teaser!)
        "~~wSSSSSSw~~~~~~~~~~~~~wSGGCGSw~", # 21 SW: Dawn Island (Foosha Village)
        "~wSGGGGGGSw~~~~O~~~~~~~wDSGCGSw~", # 22 Orange Town Dock at col 24, row 22
        "~wSGVVVVGSDw~~~~~~~~~~~~wSSSSw~~", # 23 Foosha Harbor Dock at col 10, row 23!
        "~wSGGGGGGSw~~~~~~~~~~~~~~wwww~~~", # 24
        "~~wSSSSSSw~~~~~~~~~~~~~~~~~~~~~~", # 25
        "~~~wwwwww~~~~~~~~~~~~~~~~~~~~~~~", # 26
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 27
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 28
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 29
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 30
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 31
    ]

    sailable_chars = {"~", "w", "D"}
    coll = [[0 if ch in sailable_chars else 1 for ch in row] for row in grid]
    img = render_tilemap_512(grid, tiles, tiles["~"])
    save_bg_4bpp("bg_overworld", img, pal)
    return coll


# ==============================================================================
# MAP 3: SHELLS TOWN HARBOR -> TOWN AVENUE -> 153RD MARINE BASE GATE (512x512)
# ==============================================================================
def build_shells_town_512():
    pal = [
        TRANS_KEY,       # 0 transparent (UNUSED)
        (24, 80, 176),   # 1 harbor sea deep
        (48, 128, 212),  # 2 harbor sea mid
        (136, 208, 248), # 3 sea foam
        (228, 212, 176), # 4 cobblestone plaza light
        (196, 178, 144), # 5 cobblestone shade
        (156, 140, 112), # 6 stone grout / stairs
        (240, 244, 248), # 7 plaster town / Marine HQ white
        (192, 200, 212), # 8 plaster shadow
        (44, 96, 184),   # 9 Marine blue roof / banner
        (28, 60, 128),   # 10 Marine roof dark
        (164, 108, 60),  # 11 wooden dock / crates
        (108, 68, 36),   # 12 dark wood / doors
        (72, 160, 72),   # 13 town tree / hedges
        (248, 212, 76),  # 14 gold emblem / lamp
        (28, 24, 34),    # 15 dark outline
    ]

    tiles = {}
    # '.' Cobblestone Town Street (walkable)
    tiles["."] = make_tile(pal, 4, lambda d, p: (
        d.rectangle([0, 0, 7, 7], fill=p[4], outline=p[5]),
        d.rectangle([8, 0, 15, 7], fill=p[5], outline=p[6]),
        d.rectangle([0, 8, 7, 15], fill=p[5], outline=p[6]),
        d.rectangle([8, 8, 15, 15], fill=p[4], outline=p[5])
    ))
    # 'p' Grand Marine Boulevard Stone (walkable)
    tiles["p"] = make_tile(pal, 7, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[4], outline=p[6]),
        d.rectangle([2, 2, 13, 13], fill=p[4]),
        d.line([(2, 2), (13, 2)], fill=p[7])
    ))
    # '^' Stone Steps leading up to Marine Base (walkable)
    tiles["^"] = make_tile(pal, 5, lambda d, p: (
        d.rectangle([0, 0, 15, 3], fill=p[7]), d.line([(0, 3), (15, 3)], fill=p[6]),
        d.rectangle([0, 4, 15, 7], fill=p[4]), d.line([(0, 7), (15, 7)], fill=p[6]),
        d.rectangle([0, 8, 15, 11], fill=p[7]), d.line([(0, 11), (15, 11)], fill=p[6]),
        d.rectangle([0, 12, 15, 15], fill=p[4]), d.line([(0, 15), (15, 15)], fill=p[6])
    ))
    # 'W' Harbor Wooden Pier (walkable)
    tiles["W"] = make_tile(pal, 11, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[11]),
        d.line([(0, 0), (15, 0)], fill=p[12]), d.line([(0, 15), (15, 15)], fill=p[12]),
        d.line([(5, 1), (5, 14)], fill=p[12]), d.line([(11, 1), (11, 14)], fill=p[12])
    ))
    # '~' Harbor Sea (solid)
    tiles["~"] = make_tile(pal, 2, lambda d, p: (
        d.line([(2, 5), (10, 5)], fill=p[1], width=2),
        d.line([(4, 7), (9, 7)], fill=p[3]),
        d.line([(6, 12), (14, 12)], fill=p[1], width=2)
    ))
    # 'Q' Quay Stone Sea Wall (solid)
    tiles["Q"] = make_tile(pal, 8, lambda d, p: (
        d.rectangle([0, 0, 15, 9], fill=p[7], outline=p[6]),
        d.rectangle([0, 10, 15, 15], fill=p[2]),
        d.line([(0, 10), (15, 10)], fill=p[3])
    ))
    # 'R' Blue Marine/Town Roof (solid)
    tiles["R"] = make_tile(pal, 9, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[9]),
        d.line([(0, 4), (15, 4)], fill=p[10]), d.line([(0, 8), (15, 8)], fill=p[10]),
        d.line([(0, 12), (15, 12)], fill=p[10]), d.line([(0, 15), (15, 15)], fill=p[15])
    ))
    # 'H' White Plaster Town Wall + Window (solid)
    tiles["H"] = make_tile(pal, 7, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[7], outline=p[8]),
        d.rectangle([4, 4, 11, 10], fill=p[9], outline=p[15]),
        d.line([(7, 4), (7, 10)], fill=p[7])
    ))
    # 'D' Town Door / Tavern Entrance (solid)
    tiles["D"] = make_tile(pal, 7, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[7], outline=p[8]),
        d.rectangle([3, 3, 12, 15], fill=p[11], outline=p[15]),
        d.point([(10, 10)], fill=p[14])
    ))
    # 'M' Marine Fortress Tall Wall + Banner (solid)
    tiles["M"] = make_tile(pal, 7, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[7], outline=p[8]),
        d.rectangle([3, 1, 12, 12], fill=p[9], outline=p[10]),
        d.ellipse([6, 4, 9, 8], fill=p[14])
    ))
    # 'G' 153rd Marine Base Iron Gate (walkable boss trigger!)
    tiles["G"] = make_tile(pal, 10, lambda d, p: (
        d.rectangle([0, 0, 15, 15], fill=p[10], outline=p[15]),
        d.line([(4, 0), (4, 15)], fill=p[8]), d.line([(8, 0), (8, 15)], fill=p[8]),
        d.line([(12, 0), (12, 15)], fill=p[8]), d.rectangle([2, 2, 13, 4], fill=p[14])
    ))
    # 'T' Town Hedge / Tree (solid)
    tiles["T"] = make_tile(pal, 4, lambda d, p: (
        d.ellipse([1, 2, 14, 14], fill=p[13], outline=p[15]),
        d.ellipse([3, 3, 10, 9], fill=p[13]), d.point([(6, 5), (10, 7)], fill=p[14])
    ))
    # 'B' Harbor Crates / Market Stall (solid)
    tiles["B"] = make_tile(pal, 4, lambda d, p: (
        d.rectangle([2, 2, 13, 13], fill=p[11], outline=p[15]),
        d.line([(3, 3), (12, 12)], fill=p[12]), d.line([(12, 3), (3, 12)], fill=p[12])
    ))

    # 32x32 Shells Town: South Harbor -> Town Square -> North 153rd Marine Base Gate
    grid = [
        "RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR", # 0  153rd Marine Base Fortress Top
        "MMMMMMMMMMMMMMGGGGMMMMMMMMMMMMMM", # 1  Gate arch (cols 14..17, row 1-2)
        "MMMMMMMMMMMMMMGGGGMMMMMMMMMMMMMM", # 2
        "TTTTTT........pppp........TTTTTT", # 3  Morgan stands right in front of gate!
        "TT....B.......pppp.......B....TT", # 4
        "TT............pppp............TT", # 5
        "TT..RRRRR.....^^^^.....RRRRR..TT", # 6  Grand Stone Stairs up to Base
        "TT..RRRRR.....^^^^.....RRRRR..TT", # 7
        "TT..HHDHH.....pppp.....HHDHH..TT", # 8  Upper Town District
        "TT............pppp............TT", # 9
        "TT..T.........pppp.........T..TT", # 10
        "TT.......pppppppppppppp.......TT", # 11 Shells Town Central Plaza
        "TT..RRR..pppppppppppppp..RRR..TT", # 12 Rika's House & Town Shops
        "TT..HDH..pppp..TT..pppp..HDH..TT", # 13
        "TT.......pppp..TT..pppp.......TT", # 14
        "TT..B....pppppppppppppp....B..TT", # 15
        "TT.......pppppppppppppp.......TT", # 16
        "TT............pppp............TT", # 17
        "TT..RRRR......pppp......RRRR..TT", # 18 Lower Town / Harborfront Inns
        "TT..HHDH......pppp......HHDH..TT", # 19
        "TT............pppp............TT", # 20
        "TT..B..T......pppp......T..B..TT", # 21
        "TT............pppp............TT", # 22
        "QQQQQQQQQQQQQQWWWWQQQQQQQQQQQQQQ", # 23 Stone Quay Wall + Pier Entry
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 24 Shells Town Harbor Pier
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 25
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 26 Luffy spawns here; walk south to sail!
        "~~~~~~~~~~~~~~WWWW~~~~~~~~~~~~~~", # 27
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 28
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 29
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 30
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", # 31
    ]

    walkable_chars = {".", "p", "^", "W", "G"}
    coll = [[0 if ch in walkable_chars else 1 for ch in row] for row in grid]
    img = render_tilemap_512(grid, tiles, tiles["."])
    save_bg_4bpp("bg_shells_town", img, pal)
    return coll


# ==============================================================================
# MAP 4 & 5: OCEAN MINIGAME & SHELLS COURTYARD ARENA (256x256, index-0 safe!)
# ==============================================================================
def build_static_arenas_256():
    # Sea King Ocean Backdrop (256x256)
    pal_ocean = [
        TRANS_KEY,       # 0 transparent (UNUSED)
        (68, 152, 236),  # 1 sky zenith
        (104, 184, 248), # 2 sky mid
        (156, 216, 252), # 3 sky horizon
        (248, 248, 252), # 4 cloud white
        (204, 224, 244), # 5 cloud shade
        (248, 224, 112), # 6 sun glow
        (48, 128, 160),  # 7 distant island
        (32, 104, 200),  # 8 ocean horizon
        (24, 80, 176),   # 9 ocean mid
        (16, 56, 140),   # 10 ocean deep
        (12, 36, 104),   # 11 ocean abyss
        (64, 152, 232),  # 12 wave highlight
        (144, 216, 248), # 13 foam crest
        (24, 36, 72),    # 14 wave trough
        (240, 244, 252), # 15 glint white
    ]
    img = Image.new("RGB", (256, 256), pal_ocean[1])
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 255, 76], fill=pal_ocean[1])
    d.rectangle([0, 76, 255, 108], fill=pal_ocean[2])
    d.rectangle([0, 108, 255, 132], fill=pal_ocean[3])
    d.ellipse([186, 60, 212, 86], fill=pal_ocean[6])
    d.polygon([(12, 132), (38, 118), (74, 122), (96, 132)], fill=pal_ocean[7])
    for cx, cy in ((50, 88), (138, 82), (222, 96)):
        d.ellipse([cx - 26, cy - 8, cx + 26, cy + 10], fill=pal_ocean[5])
        d.ellipse([cx - 24, cy - 11, cx + 24, cy + 6], fill=pal_ocean[4])
        d.ellipse([cx - 14, cy - 16, cx + 14, cy + 4], fill=pal_ocean[4])
    d.rectangle([0, 132, 255, 156], fill=pal_ocean[8])
    d.rectangle([0, 156, 255, 188], fill=pal_ocean[9])
    d.rectangle([0, 188, 255, 224], fill=pal_ocean[10])
    d.rectangle([0, 224, 255, 255], fill=pal_ocean[11])
    d.line([(0, 132), (255, 132)], fill=pal_ocean[13])
    for y in range(138, 248, 12):
        for x in range((y % 24), 256, 32):
            d.line([(x, y), (x + 18, y)], fill=pal_ocean[12], width=2)
            d.line([(x + 3, y - 2), (x + 12, y - 2)], fill=pal_ocean[13], width=1)
    save_bg_4bpp("bg_ocean", img, pal_ocean)

    # Shells Town 153rd Marine Base Courtyard Boss Arena (256x256)
    pal_shells = [
        TRANS_KEY,       # 0 transparent (UNUSED)
        (228, 200, 148), # 1 sand flagstone light
        (212, 180, 128), # 2 sand flagstone mid
        (184, 152, 104), # 3 tile grout
        (152, 120, 80),  # 4 dark sand shadow
        (236, 240, 244), # 5 Marine HQ wall
        (188, 196, 208), # 6 wall shadow
        (36, 88, 176),   # 7 Marine banner blue
        (24, 56, 120),   # 8 Marine banner dark
        (132, 136, 148), # 9 chain-link fence
        (76, 80, 92),    # 10 fence dark
        (132, 84, 44),   # 11 execution post wood
        (88, 52, 28),    # 12 wood shade
        (248, 216, 84),  # 13 gold Marine emblem
        (96, 152, 72),   # 14 grass tuft
        (28, 24, 32),    # 15 dark outline
    ]
    img = Image.new("RGB", (256, 256), pal_shells[1])
    d = ImageDraw.Draw(img)
    for y in range(60, 256, 16):
        for x in range(0, 256, 16):
            fill = pal_shells[1] if ((x // 16 + y // 16) % 2 == 0) else pal_shells[2]
            d.rectangle([x, y, x + 15, y + 15], fill=fill)
            d.line([(x, y), (x + 15, y)], fill=pal_shells[3])
            d.line([(x, y), (x, y + 15)], fill=pal_shells[3])
    d.rectangle([0, 0, 255, 68], fill=pal_shells[5])
    d.rectangle([0, 56, 255, 68], fill=pal_shells[6])
    d.line([(0, 68), (255, 68)], fill=pal_shells[15])
    d.rectangle([0, 69, 255, 76], fill=pal_shells[4])
    d.rectangle([112, 34, 144, 68], fill=pal_shells[10], outline=pal_shells[15])
    d.rectangle([116, 38, 140, 68], fill=pal_shells[8])
    for bx in (44, 184):
        d.rectangle([bx, 18, bx + 28, 52], fill=pal_shells[7], outline=pal_shells[8])
        d.polygon([(bx, 52), (bx + 14, 60), (bx + 28, 52)], fill=pal_shells[7], outline=pal_shells[8])
        d.ellipse([bx + 8, 28, bx + 20, 40], fill=pal_shells[13], outline=pal_shells[8])
    d.rectangle([10, 72, 245, 224], outline=pal_shells[10], width=2)
    for x in range(18, 240, 16):
        d.line([(x, 72), (x, 80)], fill=pal_shells[9], width=1)
    d.ellipse([34, 114, 58, 124], fill=pal_shells[4])
    d.rectangle([43, 86, 49, 120], fill=pal_shells[11], outline=pal_shells[15])
    d.rectangle([31, 94, 61, 100], fill=pal_shells[11], outline=pal_shells[15])
    save_bg_4bpp("bg_shells", img, pal_shells)


def write_collision_header(foosha_coll, overworld_coll, shells_town_coll):
    """Export exact 32x32 bit-packed collision grids to src/world_maps.h for 100% pixel-aligned collisions."""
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
        "// Auto-generated by tools/gen_assets.py (32x32 grid of 16x16 metatiles = 512x512 world)",
        "// Bit x of row y is 1 if tile (x, y) is SOLID, 0 if WALKABLE / SAILABLE.",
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
    print(f"[OK]   Generated {path} (exact 32x32 bit-packed collision grids)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    # 1. Core 8 Character & Prop Sprite Sheets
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
    process_sprite_sheet(
        "boat_battle", 64, 32, [1],
        ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=False, tight_fit=True
    )
    process_sprite_sheet(
        "sea_king", 64, 64, [0, 1, 2, 3],
        ["sea_king", "seaking", "lord", "monster"], (208, 64, 72), clean_sparkle=True
    )

    # 2. Procedural UI, HUD Bars, Rubber Arm, Earth Fissure & Meat Sheet
    generate_ui_fx_sheet()

    # 3. Three 512x512 Scrolling Open-World Tilemaps + Exact Collision Header
    foosha_coll = build_foosha_512()
    overworld_coll = build_overworld_512()
    shells_town_coll = build_shells_town_512()
    write_collision_header(foosha_coll, overworld_coll, shells_town_coll)

    # 4. Two 256x256 Arena Backdrops (Sea King Ocean + Marine Courtyard)
    build_static_arenas_256()
    print("[DONE] Patch 2 scrolling open-world assets & collisions generated cleanly!")


if __name__ == "__main__":
    main()
