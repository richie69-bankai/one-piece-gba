import json
import os
import struct
from collections import deque
from PIL import Image, ImageDraw

RAW_DIR = "raw_png"
OUT_DIR = "graphics"

# Transparent key color at palette index 0 (classic magenta)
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

    # Sample background color from corners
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
        # Also catch JPEG edge halos around dark royal blue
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

    # Collect opaque pixels on a tiny temp RGB image for median-cut quantization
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

    # Build RGB palette image for fast nearest-color mapping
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

    # 1. Exact stem match
    for f in candidates:
        stem = os.path.splitext(f)[0].lower().replace(" ", "_").replace("-", "_")
        if stem == expected_stem:
            return os.path.join(RAW_DIR, f)

    # 2. Keyword match
    for kw in keywords:
        for f in candidates:
            low = f.lower()
            if kw in low:
                return os.path.join(RAW_DIR, f)

    return None


def make_placeholder_sheet(cell_w, cell_h, num_frames, accent_rgb):
    img = Image.new("RGBA", (cell_w, cell_h * num_frames), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for i in range(num_frames):
        y0 = i * cell_h
        pad = max(4, cell_w // 8)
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


def process_sprite_sheet(name, cell_w, cell_h, rows_to_keep, keywords, accent_rgb, clean_sparkle=False):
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

                # Optional cleanup of AI sparkle in bottom-right cell (row 3, col 3)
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


def save_bg_4bpp(name, rgb_img, palette_rgb):
    w, h = rgb_img.size
    px = rgb_img.load()
    color_to_idx = {c: i for i, c in enumerate(palette_rgb)}
    indices = [0] * (w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            c = px[x, y]
            idx = color_to_idx.get(c)
            if idx is None:
                best_i = 0
                best_d = 999999
                for pi, pc in enumerate(palette_rgb):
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
    print(f"[OK]   Generated background {bmp_path} ({w}x{h})")


def generate_backgrounds():
    # 1. Foosha Village Port (256x256)
    pal_foosha = [
        (16, 48, 128),   # 0 deep sea
        (32, 92, 184),   # 1 ocean mid
        (88, 168, 232),  # 2 foam/wave
        (236, 208, 136), # 3 beach sand
        (208, 176, 104), # 4 sand shade
        (152, 100, 56),  # 5 pier plank light
        (112, 68, 36),   # 6 pier plank dark
        (76, 44, 24),    # 7 pier outline
        (80, 168, 72),   # 8 grass light
        (56, 132, 52),   # 9 grass dark
        (184, 64, 48),   # 10 roof red
        (240, 224, 192), # 11 wall cream
        (64, 48, 40),    # 12 wood dark
        (248, 248, 248), # 13 white highlight
        (40, 108, 48),   # 14 bush green
        (24, 24, 32),    # 15 dark line
    ]
    img = Image.new("RGB", (256, 256), pal_foosha[1])
    d = ImageDraw.Draw(img)
    # Sea waves across left & bottom
    for y in range(0, 256, 16):
        for x in range((y // 16 % 2) * 16, 256, 32):
            d.line([(x, y), (x + 10, y)], fill=pal_foosha[2], width=1)
            d.line([(x + 4, y + 6), (x + 12, y + 6)], fill=pal_foosha[0], width=1)
    # Grass village top-right
    d.rectangle([104, 0, 255, 112], fill=pal_foosha[8])
    for y in range(8, 104, 16):
        for x in range(112, 248, 24):
            d.rectangle([x, y, x + 4, y + 3], fill=pal_foosha[9])
    # Partys Bar roof & front wall (top-right landmark)
    d.rectangle([176, 8, 248, 48], fill=pal_foosha[10], outline=pal_foosha[15])
    d.rectangle([182, 48, 242, 74], fill=pal_foosha[11], outline=pal_foosha[12])
    d.rectangle([204, 56, 220, 74], fill=pal_foosha[12])
    # Sandy shore transition
    d.rectangle([96, 112, 255, 212], fill=pal_foosha[3])
    d.rectangle([88, 120, 104, 204], fill=pal_foosha[4])
    # Wooden pier jutting left into ocean (centered around Y=128..172)
    d.rectangle([16, 124, 148, 176], fill=pal_foosha[5], outline=pal_foosha[7])
    for x in range(24, 148, 12):
        d.line([(x, 125), (x, 175)], fill=pal_foosha[6], width=1)
    # Pier posts
    for px_x in (20, 64, 108):
        d.rectangle([px_x, 120, px_x + 6, 127], fill=pal_foosha[12])
        d.rectangle([px_x, 173, px_x + 6, 180], fill=pal_foosha[12])
    save_bg_4bpp("bg_foosha", img, pal_foosha)

    # 2. Sea King Ocean Minigame Backdrop (256x256)
    pal_ocean = [
        (88, 180, 248),  # 0 sky top
        (136, 208, 252), # 1 sky mid
        (192, 232, 252), # 2 sky horizon
        (248, 248, 252), # 3 cloud white
        (216, 228, 244), # 4 cloud shade
        (24, 84, 184),   # 5 sea far
        (16, 64, 152),   # 6 sea mid
        (12, 44, 116),   # 7 sea deep
        (64, 144, 224),  # 8 wave highlight
        (144, 212, 248), # 9 wave crest
        (248, 236, 152), # 10 sun glow
        (248, 212, 96),  # 11 sun core
        (48, 112, 196),  # 12 swell
        (24, 32, 64),    # 13 dark accent
        (8, 24, 72),     # 14 abyss
        (0, 0, 0),       # 15 black
    ]
    img = Image.new("RGB", (256, 256), pal_ocean[0])
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 255, 72], fill=pal_ocean[0])
    d.rectangle([0, 72, 255, 104], fill=pal_ocean[1])
    d.rectangle([0, 104, 255, 124], fill=pal_ocean[2])
    # Clouds
    for cx, cy in ((44, 62), (140, 56), (212, 70)):
        d.ellipse([cx - 24, cy - 10, cx + 24, cy + 10], fill=pal_ocean[3])
        d.ellipse([cx - 14, cy - 16, cx + 14, cy + 6], fill=pal_ocean[3])
        d.rectangle([cx - 20, cy + 4, cx + 20, cy + 9], fill=pal_ocean[4])
    # Ocean layers
    d.rectangle([0, 124, 255, 152], fill=pal_ocean[5])
    d.rectangle([0, 152, 255, 196], fill=pal_ocean[6])
    d.rectangle([0, 196, 255, 255], fill=pal_ocean[7])
    for y in range(132, 248, 14):
        for x in range((y % 28), 256, 36):
            d.line([(x, y), (x + 18, y)], fill=pal_ocean[8], width=2)
            d.line([(x + 4, y - 2), (x + 12, y - 2)], fill=pal_ocean[9], width=1)
    save_bg_4bpp("bg_ocean", img, pal_ocean)

    # 3. East Blue Open-Sea Sailing Map (256x256)
    pal_sea = [
        (20, 72, 168),   # 0 ocean base
        (28, 92, 192),   # 1 ocean wave
        (72, 148, 224),  # 2 shallow water
        (144, 212, 248), # 3 surf foam
        (236, 208, 136), # 4 island sand
        (72, 164, 68),   # 5 island grass
        (48, 124, 48),   # 6 forest dark
        (176, 64, 48),   # 7 foosha red roof
        (232, 232, 240), # 8 marine base white
        (48, 88, 168),   # 9 marine blue roof
        (144, 96, 52),   # 10 dock wood
        (104, 108, 116), # 11 rock grey
        (72, 76, 84),    # 12 rock dark
        (248, 224, 112), # 13 beacon gold
        (248, 248, 248), # 14 white
        (24, 24, 32),    # 15 outline
    ]
    img = Image.new("RGB", (256, 256), pal_sea[0])
    d = ImageDraw.Draw(img)
    for y in range(8, 256, 16):
        for x in range((y // 16 % 2) * 16, 256, 32):
            d.line([(x, y), (x + 10, y)], fill=pal_sea[1], width=1)
    # Dawn Island (Foosha Village) in bottom-left
    d.ellipse([12, 148, 92, 220], fill=pal_sea[2])
    d.ellipse([18, 154, 86, 214], fill=pal_sea[4])
    d.ellipse([24, 160, 80, 206], fill=pal_sea[5])
    d.rectangle([42, 174, 58, 186], fill=pal_sea[7], outline=pal_sea[15])
    d.rectangle([76, 178, 98, 188], fill=pal_sea[10], outline=pal_sea[15])
    # Small sea rocks / islands in center
    d.ellipse([112, 124, 136, 144], fill=pal_sea[11], outline=pal_sea[12])
    d.ellipse([136, 168, 156, 184], fill=pal_sea[11], outline=pal_sea[12])
    # Shells Town Marine Base Island in top-right
    d.ellipse([156, 36, 244, 116], fill=pal_sea[2])
    d.ellipse([164, 42, 236, 110], fill=pal_sea[4])
    d.ellipse([172, 48, 228, 102], fill=pal_sea[5])
    # Marine HQ building
    d.rectangle([186, 56, 216, 80], fill=pal_sea[8], outline=pal_sea[15])
    d.rectangle([186, 56, 216, 64], fill=pal_sea[9], outline=pal_sea[15])
    # Shells Town Dock on west side of island (target landing zone)
    d.rectangle([148, 74, 172, 86], fill=pal_sea[10], outline=pal_sea[15])
    d.rectangle([152, 77, 158, 83], fill=pal_sea[13])
    save_bg_4bpp("bg_overworld", img, pal_sea)

    # 4. Shells Town 153rd Marine Base Courtyard (256x256)
    pal_shells = [
        (224, 196, 148), # 0 sandy tile light
        (208, 178, 128), # 1 sandy tile mid
        (184, 152, 104), # 2 tile crack/grout
        (152, 124, 84),  # 3 sand border
        (232, 236, 240), # 4 marine wall white
        (184, 192, 204), # 5 wall shadow
        (36, 84, 168),   # 6 marine banner blue
        (24, 56, 120),   # 7 marine banner dark
        (128, 132, 140), # 8 fence metal
        (72, 76, 88),    # 9 fence dark
        (128, 84, 48),   # 10 wood post
        (88, 56, 32),    # 11 wood shade
        (248, 216, 88),  # 12 gold emblem
        (192, 64, 52),   # 13 accent red
        (96, 148, 72),   # 14 grass tuft
        (24, 24, 32),    # 15 dark outline
    ]
    img = Image.new("RGB", (256, 256), pal_shells[0])
    d = ImageDraw.Draw(img)
    # Courtyard flagstone grid
    for y in range(48, 256, 16):
        for x in range(0, 256, 16):
            fill = pal_shells[0] if ((x // 16 + y // 16) % 2 == 0) else pal_shells[1]
            d.rectangle([x, y, x + 15, y + 15], fill=fill)
            d.line([(x, y), (x + 15, y)], fill=pal_shells[2])
            d.line([(x, y), (x, y + 15)], fill=pal_shells[2])
    # Top Marine Base wall
    d.rectangle([0, 0, 255, 56], fill=pal_shells[4])
    d.rectangle([0, 48, 255, 56], fill=pal_shells[5])
    # Marine blue banners
    for bx in (40, 116, 192):
        d.rectangle([bx, 12, bx + 24, 44], fill=pal_shells[6], outline=pal_shells[7])
        d.ellipse([bx + 8, 22, bx + 16, 30], fill=pal_shells[12])
    # Chain-link perimeter border
    d.rectangle([8, 56, 247, 244], outline=pal_shells[9], width=2)
    for x in range(16, 244, 16):
        d.line([(x, 56), (x, 66)], fill=pal_shells[8], width=1)
    # Iconic execution cross-post prop near upper-left
    d.rectangle([42, 74, 48, 108], fill=pal_shells[10], outline=pal_shells[11])
    d.rectangle([30, 82, 60, 88], fill=pal_shells[10], outline=pal_shells[11])
    save_bg_4bpp("bg_shells", img, pal_shells)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # Remove stale bmp/json files from previous broken runs
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    # Process all 7 sprite sheets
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
        "sea_king", 64, 64, [0, 1, 2, 3],
        ["sea_king", "seaking", "lord", "monster"], (208, 64, 72), clean_sparkle=True
    )

    generate_backgrounds()
    print("[DONE] All GBA 4bpp sprites and backgrounds generated cleanly in graphics/.")


if __name__ == "__main__":
    main()
