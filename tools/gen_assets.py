import json
import math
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
# SWORD OF MANA CEL-SHADED 4BPP SPRITE PIPELINE (Crisp Ink Selout + 15-bit GBA Snap)
# ==============================================================================
MANA_INK_RGB = (32, 24, 48)


def snap_gba_rgb(r, g, b):
    """Snap 8-bit RGB channels to exact 5-bit GBA hardware precision (multiples of 8)."""
    c = (r & 0xF8, g & 0xF8, b & 0xF8)
    return (248, 0, 248) if c == TRANS_KEY else c


def clean_cell_hq(rgba_img, strip_floor_shadow=True, tol=62, sheet_bg_rgb=None):
    img = rgba_img.copy()
    w, h = img.size
    px = img.load()

    if sheet_bg_rgb is not None:
        bg_r, bg_g, bg_b = sheet_bg_rgb
    else:
        corners = [px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3]]
        bg_r = sorted(c[0] for c in corners)[1]
        bg_g = sorted(c[1] for c in corners)[1]
        bg_b = sorted(c[2] for c in corners)[1]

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

    # Strip stray isolated 1px speckles left by AI sheet backgrounds
    specks = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if px[x, y][3] >= 128:
                if (px[x - 1, y][3] == 0 and px[x + 1, y][3] == 0 and
                    px[x, y - 1][3] == 0 and px[x, y + 1][3] == 0):
                    specks.append((x, y))
    for x, y in specks:
        px[x, y] = (0, 0, 0, 0)

    return img


def apply_mana_sprite_style(rgba_img, outline_mode="mana"):
    """Sword of Mana GBA Cel-Shading & Colored-Ink Silhouette Pass:
    - Boosts color richness & crisp cel contrast so sprites pop over 4bpp painterly worlds
    - Subtle warm-highlight / cool-plum shadow hue-shift matching the Mana island palettes
    - Crisp 1px colored-ink selout (65% plum-indigo ink + 35% darkened local color) on character borders
    """
    w, h = rgba_img.size
    rgb = rgba_img.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(1.16)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.12)

    out = rgba_img.copy()
    sp = rgba_img.load()
    rp = rgb.load()
    op = out.load()

    # Pass 1: Hue-shifted cel warmth/coolness on all opaque pixels
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] >= 128:
                r, g, b = rp[x, y]
                lum = (r * 3 + g * 6 + b) // 10
                if lum < 72:
                    # Shift deep shadows gently toward Sword of Mana cool plum-indigo
                    r = min(255, int(r * 0.88 + 10))
                    g = min(255, int(g * 0.84 + 6))
                    b = min(255, int(b * 0.96 + 16))
                elif lum > 196:
                    # Warm golden-ivory sunlight lift on bright highlights
                    r = min(255, r + 6)
                    g = min(255, g + 4)
                    b = max(0, b - 4)
                op[x, y] = (r, g, b, 255)
            else:
                op[x, y] = (0, 0, 0, 0)

    # Pass 2: Crisp 1px Sword of Mana Colored-Ink Silhouette (selout) on outer opaque perimeter
    if outline_mode == "mana":
        ink_r, ink_g, ink_b = MANA_INK_RGB
        border_px = []
        for y in range(h):
            for x in range(w):
                if op[x, y][3] >= 128:
                    is_edge = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if nx < 0 or nx >= w or ny < 0 or ny >= h or op[nx, ny][3] < 128:
                            is_edge = True
                            break
                    if is_edge:
                        r, g, b, _ = op[x, y]
                        lum = (r * 3 + g * 6 + b) // 10
                        # Keep dark pixels pure Mana ink; blend brighter rim pixels into rich selout ink
                        if lum < 96:
                            nr, ng, nb = ink_r, ink_g, ink_b
                        else:
                            nr = (ink_r * 65 + (r // 2) * 35) // 100
                            ng = (ink_g * 65 + (g // 2) * 35) // 100
                            nb = (ink_b * 65 + (b // 2) * 35) // 100
                        border_px.append((x, y, nr, ng, nb))
        for x, y, nr, ng, nb in border_px:
            op[x, y] = (nr, ng, nb, 255)

    return out


def strip_edge_fragments(rgba_img):
    """Remove tiny disconnected neighbor fragments touching only the left/right 2px border."""
    w, h = rgba_img.size
    px = rgba_img.load()
    visited = bytearray(w * h)
    comps = []
    total_px = 0
    for y in range(h):
        for x in range(w):
            idx = y * w + x
            if not visited[idx] and px[x, y][3] >= 128:
                q = deque([(x, y)])
                visited[idx] = 1
                pts = []
                touches_lr = False
                touches_mid = False
                while q:
                    cx, cy = q.popleft()
                    pts.append((cx, cy))
                    if cx <= 2 or cx >= w - 3:
                        touches_lr = True
                    if w * 0.28 <= cx <= w * 0.72:
                        touches_mid = True
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not visited[nidx] and px[nx, ny][3] >= 128:
                                visited[nidx] = 1
                                q.append((nx, ny))
                total_px += len(pts)
                comps.append((pts, touches_lr, touches_mid))
    if total_px > 0 and len(comps) > 1:
        for pts, touches_lr, touches_mid in comps:
            xs = [p[0] for p in pts]
            comp_w = (max(xs) - min(xs) + 1) if xs else 0
            if touches_lr and not touches_mid and comp_w <= 6 and len(pts) < total_px * 0.16:
                for cx, cy in pts:
                    px[cx, cy] = (0, 0, 0, 0)
    return rgba_img


def downscale_cell_hq(cell_rgba, target_w, target_h, fixed_scale=None, anchor_bottom=True, outline_mode="mana", max_h_px=None):
    bbox = cell_rgba.getbbox()
    if not bbox:
        return Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))

    cropped = cell_rgba.crop(bbox)
    cw, ch = cropped.size
    eff_h = min(target_h - 2, max_h_px) if max_h_px is not None else (target_h - 2)
    scale = fixed_scale if fixed_scale is not None else min((target_w - 2) / max(1, cw), eff_h / max(1, ch))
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

    clean = apply_mana_sprite_style(clean, outline_mode=outline_mode)

    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    ox = (target_w - nw) // 2
    oy = (target_h - nh - 1) if anchor_bottom else ((target_h - nh) // 2)
    canvas.paste(clean, (max(0, ox), max(0, oy)))
    return canvas


def quantize_rgba_to_4bpp_hq(rgba_img, reserve_ink=True):
    """Quantize RGBA sprite sheet to 15-color GBA 4bpp with reserved Mana ink + 5-bit RGB snapping."""
    w, h = rgba_img.size
    px = rgba_img.load()

    opaque_rgb = []
    non_ink_rgb = []
    mask = bytearray(w * h)
    ir, ig, ib = MANA_INK_RGB
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= 128:
                mask[y * w + x] = 1
                opaque_rgb.append((r, g, b))
                if abs(r - ir) + abs(g - ig) + abs(b - ib) > 36:
                    non_ink_rgb.append((r, g, b))

    if not opaque_rgb:
        palette = [TRANS_KEY, MANA_INK_RGB] + [(200, 200, 200)] * 14
        return [0] * (w * h), palette

    palette = [TRANS_KEY]
    seen = {TRANS_KEY}
    if reserve_ink:
        palette.append(MANA_INK_RGB)
        seen.add(MANA_INK_RGB)
        src_pool = non_ink_rgb if non_ink_rgb else opaque_rgb
        n_q = 14
    else:
        src_pool = opaque_rgb
        n_q = 15

    sample = Image.new("RGB", (len(src_pool), 1))
    sample.putdata(src_pool)
    quant = sample.quantize(colors=n_q, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_pal = quant.getpalette() or []

    for i in range(n_q):
        if i * 3 + 2 < len(raw_pal):
            c = snap_gba_rgb(raw_pal[i * 3], raw_pal[i * 3 + 1], raw_pal[i * 3 + 2])
            if c in seen:
                # Gently nudge duplicate snapped color so we don't waste a 4bpp slot
                c = snap_gba_rgb(min(248, c[0] + 8), c[1], c[2])
            seen.add(c)
            palette.append(c)
        else:
            palette.append((0, 0, 0))
    while len(palette) < 16:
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
            outline=MANA_INK_RGB + (255,),
            width=2,
        )
        draw.ellipse(
            [cell_w // 2 - 4, y0 + cell_h // 2 - 4, cell_w // 2 + 4, y0 + cell_h // 2 + 4],
            fill=(248, 224, 104, 255),
        )
    return img


def process_sprite_cells(name, cell_w, cell_h, cells_rc, keywords, accent_rgb,
                         clean_sparkle=False, strip_floor_shadow=True,
                         anchor_bottom=True, uniform_scale=True, outline_mode="mana", max_h_px=None):
    src_path = find_raw_file(name, keywords)
    num_frames = len(cells_rc)

    if src_path is None:
        print(f"[WARN] Missing raw image for '{name}' in {RAW_DIR}/ -> placeholder.")
        stacked = make_placeholder_sheet(cell_w, cell_h, num_frames, accent_rgb)
    else:
        print(f"[OK]   Mana Cel-Shade {src_path} -> {OUT_DIR}/{name}.bmp ({cell_w}x{cell_h} x {num_frames}f)")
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

        eff_h = min(cell_h - 2, max_h_px) if max_h_px is not None else (cell_h - 2)
        shared_scale = min((cell_w - 2) / max_cw, eff_h / max_ch) if uniform_scale else None
        stacked = Image.new("RGBA", (cell_w, cell_h * num_frames), (0, 0, 0, 0))
        for idx, cell in enumerate(cleaned):
            framed = downscale_cell_hq(
                cell, cell_w, cell_h, fixed_scale=shared_scale,
                anchor_bottom=anchor_bottom, outline_mode=outline_mode, max_h_px=max_h_px
            )
            stacked.paste(framed, (0, idx * cell_h))

    indices, palette = quantize_rgba_to_4bpp_hq(stacked, reserve_ink=(outline_mode == "mana"))
    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_4bpp(bmp_path, indices, cell_w, cell_h * num_frames, palette)

    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": cell_h, "bpp_mode": "bpp_4"}, jf, indent=4)




def _detect_sprite_bands(raw_rgba, expected_count, axis=0, tol=42):
    """Detect exact non-background row (axis=0) or column (axis=1) bands in a sprite sheet.
    - Drops stray watermark bands on rows (fixes horizontal slicing on Chew/Cabaji/Hatchan!)
    - Merges detached smoke/droplet/weapon fragments onto nearest sprite (fixes Smoker!)
    - Splits merged wide clusters at lowest-density valleys instead of blind even-slicing (fixes Mohji/Richie snout!)"""
    w, h = raw_rgba.size
    px = raw_rgba.load()
    corners = [px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3]]
    bg_r = sorted(c[0] for c in corners)[1]
    bg_g = sorted(c[1] for c in corners)[1]
    bg_b = sorted(c[2] for c in corners)[1]

    length = h if axis == 0 else w
    other = w if axis == 0 else h
    step = max(1, other // 256)
    counts = [0] * length
    for i in range(length):
        cnt = 0
        for j in range(0, other, step):
            r, g, b, a = px[j, i] if axis == 0 else px[i, j]
            if a >= 128 and (abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)) > tol:
                cnt += 1
        counts[i] = cnt

    min_len = max(10, length // 80) if axis == 0 else 6
    segs = []
    in_seg = False
    s0 = 0
    for i, c in enumerate(counts):
        if c >= 2 and not in_seg:
            s0 = i; in_seg = True
        elif c < 2 and in_seg:
            if (i - s0) >= min_len:
                segs.append([s0, i])
            in_seg = False
    if in_seg and (length - s0) >= min_len:
        segs.append([s0, length])

    if not segs:
        span = length / float(expected_count)
        return [(int(round(k * span)), int(round((k + 1) * span))) for k in range(expected_count)]

    if axis == 0:
        if len(segs) > expected_count:
            segs = sorted(sorted(segs, key=lambda s: s[1] - s[0], reverse=True)[:expected_count], key=lambda s: s[0])
        while len(segs) < expected_count:
            idx = max(range(len(segs)), key=lambda k: segs[k][1] - segs[k][0])
            a, b = segs[idx]
            lo, hi = a + (b - a) // 3, b - (b - a) // 3
            cut = min(range(lo, hi + 1), key=lambda x: counts[x])
            segs[idx:idx+1] = [[a, cut], [cut, b]]
    else:
        exp_w = length / float(max(1, expected_count))
        tiny_thresh = int(exp_w * 0.30)
        changed = True
        while changed and len(segs) > 1:
            changed = False
            for k in range(len(segs)):
                if (segs[k][1] - segs[k][0]) < tiny_thresh:
                    left_gap = (segs[k][0] - segs[k-1][1]) if k > 0 else 10**9
                    right_gap = (segs[k+1][0] - segs[k][1]) if k < len(segs) - 1 else 10**9
                    if left_gap <= right_gap and k > 0:
                        segs[k-1][1] = segs[k][1]
                        segs.pop(k)
                    elif k < len(segs) - 1:
                        segs[k+1][0] = segs[k][0]
                        segs.pop(k)
                    changed = True
                    break
        while len(segs) > expected_count:
            best_i = min(range(len(segs) - 1), key=lambda k: segs[k+1][0] - segs[k][1])
            segs[best_i:best_i+2] = [[segs[best_i][0], segs[best_i+1][1]]]
        while len(segs) < expected_count:
            idx = max(range(len(segs)), key=lambda k: segs[k][1] - segs[k][0])
            a, b = segs[idx]
            if b - a < 16:
                break
            lo, hi = a + (b - a) // 3, b - (b - a) // 3
            cut = min(range(lo, hi + 1), key=lambda x: counts[x])
            segs[idx:idx+1] = [[a, cut], [cut, b]]

    return [(s[0], s[1]) for s in segs]


def process_sprite_grid_custom(name, cell_w, cell_h, n_rows, n_cols, cells_rc, keywords, accent_rgb,
                               clean_sparkle=True, strip_floor_shadow=False,
                               anchor_bottom=True, uniform_scale=True, outline_mode="mana", max_h_px=None):
    """Slice an arbitrary (n_rows x n_cols) sprite sheet using automatic row/column band detection."""
    src_path = find_raw_file(name, keywords)
    num_frames = len(cells_rc)

    if src_path is None:
        print(f"[WARN] Missing raw image for '{name}' in {RAW_DIR}/ -> placeholder.")
        stacked = make_placeholder_sheet(cell_w, cell_h, num_frames, accent_rgb)
    else:
        print(f"[OK]   Mana Cel-Shade {src_path} ({n_rows}x{n_cols} auto-band) -> {OUT_DIR}/{name}.bmp ({cell_w}x{cell_h} x {num_frames}f)")
        raw = Image.open(src_path).convert("RGBA")
        # Clear bottom-right watermark corner before band detection
        if clean_sparkle:
            rw, rh = raw.size
            rpx = raw.load()
            bg_c = rpx[2, 2]
            for yy in range(int(rh * 0.88), rh):
                for xx in range(int(rw * 0.90), rw):
                    rpx[xx, yy] = bg_c

        row_bands = _detect_sprite_bands(raw, n_rows, axis=0)
        col_bands = _detect_sprite_bands(raw, n_cols, axis=1)

        rpx = raw.load()
        rw, rh = raw.size
        s_corners = [rpx[2, 2], rpx[rw - 3, 2], rpx[2, rh - 3], rpx[rw - 3, rh - 3]]
        sheet_bg = (
            sorted(c[0] for c in s_corners)[1],
            sorted(c[1] for c in s_corners)[1],
            sorted(c[2] for c in s_corners)[1],
        )

        cleaned = []
        max_cw = 1
        max_ch = 1
        for r, c in cells_rc:
            y0, y1 = row_bands[min(r, len(row_bands) - 1)]
            x0, x1 = col_bands[min(c, len(col_bands) - 1)]
            # Pad 2px safely inside image bounds so outlines are never clipped
            x0 = max(0, x0 - 2); y0 = max(0, y0 - 2)
            x1 = min(raw.size[0], x1 + 2); y1 = min(raw.size[1], y1 + 2)
            cell = raw.crop((x0, y0, x1, y1))

            cell = clean_cell_hq(cell, strip_floor_shadow=strip_floor_shadow, tol=58, sheet_bg_rgb=sheet_bg)
            bbox = cell.getbbox()
            if bbox:
                max_cw = max(max_cw, bbox[2] - bbox[0])
                max_ch = max(max_ch, bbox[3] - bbox[1])
            cleaned.append(cell)

        eff_h = min(cell_h - 2, max_h_px) if max_h_px is not None else (cell_h - 2)
        shared_scale = min((cell_w - 2) / max_cw, eff_h / max_ch) if uniform_scale else None
        stacked = Image.new("RGBA", (cell_w, cell_h * num_frames), (0, 0, 0, 0))
        for idx, cell in enumerate(cleaned):
            framed = downscale_cell_hq(
                cell, cell_w, cell_h, fixed_scale=shared_scale,
                anchor_bottom=anchor_bottom, outline_mode=outline_mode, max_h_px=max_h_px
            )
            stacked.paste(framed, (0, idx * cell_h))

    indices, palette = quantize_rgba_to_4bpp_hq(stacked, reserve_ink=(outline_mode == "mana"))
    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_4bpp(bmp_path, indices, cell_w, cell_h * num_frames, palette)

    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": cell_h, "bpp_mode": "bpp_4"}, jf, indent=4)




def process_sprite_ragged_rows(name, cell_w, cell_h, row_col_counts, cells_rc, keywords, accent_rgb,
                               clean_sparkle=True, strip_floor_shadow=False,
                               anchor_bottom=True, uniform_scale=True, outline_mode="mana", bg_tol=32,
                               max_h_px=None, strip_edge_bleed=False):
    """Slice a non-uniform sprite sheet where each row has a different column count (e.g. Zoro, Marine Grunt)."""
    src_path = find_raw_file(name, keywords)
    num_frames = len(cells_rc)

    if src_path is None:
        print(f"[WARN] Missing raw image for '{name}' in {RAW_DIR}/ -> placeholder.")
        stacked = make_placeholder_sheet(cell_w, cell_h, num_frames, accent_rgb)
    else:
        print(f"[OK]   Mana Cel-Shade {src_path} (ragged {row_col_counts}) -> {OUT_DIR}/{name}.bmp ({cell_w}x{cell_h} x {num_frames}f)")
        raw = Image.open(src_path).convert("RGBA")
        rw, rh = raw.size
        rpx = raw.load()
        if clean_sparkle:
            bg_c = rpx[2, 2]
            for yy in range(int(rh * 0.88), rh):
                for xx in range(int(rw * 0.90), rw):
                    rpx[xx, yy] = bg_c

        s_corners = [rpx[2, 2], rpx[rw - 3, 2], rpx[2, rh - 3], rpx[rw - 3, rh - 3]]
        sheet_bg = (
            sorted(c[0] for c in s_corners)[1],
            sorted(c[1] for c in s_corners)[1],
            sorted(c[2] for c in s_corners)[1],
        )

        row_bands = _detect_sprite_bands(raw, len(row_col_counts), axis=0, tol=bg_tol)
        per_row_cols = []
        for r_idx, n_cols in enumerate(row_col_counts):
            y0, y1 = row_bands[min(r_idx, len(row_bands) - 1)]
            row_strip = raw.crop((0, max(0, y0 - 2), rw, min(rh, y1 + 2)))
            per_row_cols.append(_detect_sprite_bands(row_strip, n_cols, axis=1, tol=bg_tol))

        cleaned = []
        max_cw = 1
        max_ch = 1
        for r, c in cells_rc:
            y0, y1 = row_bands[min(r, len(row_bands) - 1)]
            cols = per_row_cols[min(r, len(per_row_cols) - 1)]
            x0, x1 = cols[min(c, len(cols) - 1)]
            x0 = max(0, x0 - 2); y0 = max(0, y0 - 2)
            x1 = min(rw, x1 + 2); y1 = min(rh, y1 + 2)
            cell = raw.crop((x0, y0, x1, y1))

            cell = clean_cell_hq(cell, strip_floor_shadow=strip_floor_shadow, tol=bg_tol, sheet_bg_rgb=sheet_bg)
            if strip_edge_bleed:
                cell = strip_edge_fragments(cell)
            bbox = cell.getbbox()
            if bbox:
                max_cw = max(max_cw, bbox[2] - bbox[0])
                max_ch = max(max_ch, bbox[3] - bbox[1])
            cleaned.append(cell)

        eff_h = min(cell_h - 2, max_h_px) if max_h_px is not None else (cell_h - 2)
        shared_scale = min((cell_w - 2) / max_cw, eff_h / max_ch) if uniform_scale else None
        stacked = Image.new("RGBA", (cell_w, cell_h * num_frames), (0, 0, 0, 0))
        for idx, cell in enumerate(cleaned):
            framed = downscale_cell_hq(
                cell, cell_w, cell_h, fixed_scale=shared_scale,
                anchor_bottom=anchor_bottom, outline_mode=outline_mode, max_h_px=max_h_px
            )
            stacked.paste(framed, (0, idx * cell_h))

    indices, palette = quantize_rgba_to_4bpp_hq(stacked, reserve_ink=(outline_mode == "mana"))
    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_4bpp(bmp_path, indices, cell_w, cell_h * num_frames, palette)

    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": cell_h, "bpp_mode": "bpp_4"}, jf, indent=4)


# ==============================================================================
# 1. HARDWARE BG UI LAYERS (0 SPRITES! 100% READABLE WHITE FONT!)
# ==============================================================================

def process_firebird_proj(keywords):
    """Extract Usopp's blazing Firebird Phoenix (frame 0) and Lead Star Spark (frame 1) cleanly from usopp.png."""
    src_path = find_raw_file("usopp", keywords)
    if src_path is None:
        stacked = make_placeholder_sheet(32, 32, 2, (248, 128, 32))
    else:
        raw = Image.open(src_path).convert("RGBA")
        rw, rh = raw.size
        rpx = raw.load()
        sheet_bg = (rpx[2, 2][0], rpx[2, 2][1], rpx[2, 2][2])
        # Exact proportional crop on usopp.png Row 0 right side:
        #   Phoenix bird: x in [0.71..0.82], y in [0.16..0.26]
        #   Lead Star impact burst: x in [0.85..0.91], y in [0.09..0.16]
        phx = raw.crop((int(rw * 0.71), int(rh * 0.16), int(rw * 0.82), int(rh * 0.26)))
        phx = clean_cell_hq(phx, strip_floor_shadow=False, tol=36, sheet_bg_rgb=sheet_bg)
        star = raw.crop((int(rw * 0.85), int(rh * 0.09), int(rw * 0.91), int(rh * 0.16)))
        star = clean_cell_hq(star, strip_floor_shadow=False, tol=36, sheet_bg_rgb=sheet_bg)
        stacked = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
        stacked.paste(downscale_cell_hq(phx, 32, 32, anchor_bottom=False, max_h_px=26), (0, 0))
        stacked.paste(downscale_cell_hq(star, 32, 32, anchor_bottom=False, max_h_px=20), (0, 32))
    indices, palette = quantize_rgba_to_4bpp_hq(stacked, reserve_ink=True)
    write_bmp_4bpp(os.path.join(OUT_DIR, "firebird_proj.bmp"), indices, 32, 64, palette)
    with open(os.path.join(OUT_DIR, "firebird_proj.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 32, "bpp_mode": "bpp_4"}, jf, indent=4)
    print("[OK]   Mana Cel-Shade firebird_proj.bmp (32x32 x 2f: Firebird Phoenix + Lead Star)")


def process_giant_sea_king_128(keywords):
    """Build a colossal 128x128 anime-scale Lord of the Coast sliced into 4 seamless 64x64 quadrants."""
    src_path = find_raw_file("sea_king", keywords)
    cells_rc = [(r, c) for r in range(4) for c in range(4)]
    num_frames = 16

    if src_path is None:
        print(f"[WARN] Missing raw image for 'sea_king' in {RAW_DIR}/ -> 128x128 placeholder.")
        full_strip = make_placeholder_sheet(128, 128, num_frames, (208, 64, 72))
    else:
        print(f"[OK]   Mana Cel-Shade 128x128 {src_path} -> 4x 64x64 seamless quadrants (16f)")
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
            framed = downscale_cell_hq(cell, 128, 128, fixed_scale=shared_scale, anchor_bottom=True, outline_mode="mana")
            full_strip.paste(framed, (0, idx * 128))

    # Quantize ALL 4 quadrants together into ONE unified 15-color Mana palette -> ZERO seams!
    full_indices, palette = quantize_rgba_to_4bpp_hq(full_strip, reserve_ink=True)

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
    """Sword of Mana GBA Carved-Oak & Antique-Brass RPG UI (4bpp, 16 colors, high-contrast white text)."""
    pal = [
        TRANS_KEY,       # 0  transparent
        (24, 16, 24),    # 1  deep espresso-violet ink
        (24, 32, 48),    # 2  twilight-slate inner panel fill (crisp white-text contrast)
        (32, 48, 72),    # 3  soft inner top/left bevel highlight
        (16, 24, 32),    # 4  dark recessed portrait socket / inner shadow
        (72, 40, 24),    # 5  dark carved walnut frame shadow
        (112, 64, 32),   # 6  mid oak carved wood border
        (152, 96, 48),   # 7  sunlit warm carved oak bevel
        (192, 136, 72),  # 8  honey-oak top rim highlight
        (144, 96, 32),   # 9  antique bronze bracket shade
        (208, 160, 56),  # 10 polished antique brass filigree
        (248, 216, 96),  # 11 sunlit gold filigree highlight
        (248, 248, 216), # 12 ivory specular rivet gleam
        (56, 104, 64),   # 13 Mana sage-emerald leaf shade
        (104, 168, 88),  # 14 Mana sunlit leaf highlight
        (184, 64, 56),   # 15 warm ruby crest jewel
    ]

    def draw_mana_frame(d, x0, y0, x1, y1, ornate_crest=False):
        # Crisp outer espresso ink border (rounded 1px corners)
        d.rectangle([x0 + 1, y0, x1 - 1, y1], fill=pal[1])
        d.rectangle([x0, y0 + 1, x1, y1 - 1], fill=pal[1])
        # Carved oak outer bevel (warm top-left sunlit, dark bottom-right walnut)
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=pal[6])
        d.line([(x0 + 2, y0 + 1), (x1 - 2, y0 + 1)], fill=pal[8])
        d.line([(x0 + 1, y0 + 2), (x0 + 1, y1 - 2)], fill=pal[7])
        d.line([(x0 + 2, y1 - 1), (x1 - 2, y1 - 1)], fill=pal[5])
        d.line([(x1 - 1, y0 + 2), (x1 - 1, y1 - 2)], fill=pal[5])
        # Subtle wood grain ticks along long horizontal moldings
        for gx in range(x0 + 12, x1 - 10, 14):
            d.line([(gx, y0 + 2), (gx + 5, y0 + 2)], fill=pal[7])
            d.line([(gx + 3, y1 - 2), (gx + 8, y1 - 2)], fill=pal[5])
        # Inner antique-brass trim fillet
        d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=pal[10])
        d.line([(x0 + 3, y0 + 3), (x1 - 3, y0 + 3)], fill=pal[11])
        d.line([(x0 + 3, y1 - 3), (x1 - 3, y1 - 3)], fill=pal[9])
        # Deep twilight-slate panel interior with recessed drop-shadow & inner gleam
        d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=pal[2])
        d.line([(x0 + 4, y0 + 4), (x1 - 4, y0 + 4)], fill=pal[4])
        d.line([(x0 + 4, y0 + 4), (x0 + 4, y1 - 4)], fill=pal[4])
        d.line([(x0 + 5, y0 + 5), (x1 - 5, y0 + 5)], fill=pal[3])
        d.line([(x0 + 5, y1 - 4), (x1 - 4, y1 - 4)], fill=pal[4])
        # Ornate antique-brass corner brackets + specular pins
        corners = [
            (x0, y0, 1, 1),
            (x1, y0, -1, 1),
            (x0, y1, 1, -1),
            (x1, y1, -1, -1),
        ]
        for cx, cy, sx, sy in corners:
            for dx, dy, ci in [
                (1, 1, 10), (2, 1, 11), (3, 1, 10), (4, 1, 9),
                (1, 2, 11), (2, 2, 12), (3, 2, 10),
                (1, 3, 10), (2, 3, 10),
                (1, 4, 9),
            ]:
                d.point([(cx + dx * sx, cy + dy * sy)], fill=pal[ci])
        # Optional Sword of Mana twin-leaf & ruby crest centered on top bar
        if ornate_crest and (x1 - x0) >= 120:
            mx = (x0 + x1) // 2
            # Emerald twin leaves flanking a tiny ruby-and-brass clasp
            d.rectangle([mx - 9, y0, mx + 9, y0 + 3], fill=pal[1])
            d.line([(mx - 8, y0 + 1), (mx - 4, y0 + 1)], fill=pal[14])
            d.line([(mx - 7, y0 + 2), (mx - 4, y0 + 2)], fill=pal[13])
            d.line([(mx + 4, y0 + 1), (mx + 8, y0 + 1)], fill=pal[14])
            d.line([(mx + 4, y0 + 2), (mx + 7, y0 + 2)], fill=pal[13])
            d.rectangle([mx - 3, y0, mx + 3, y0 + 3], fill=pal[10])
            d.rectangle([mx - 1, y0 + 1, mx + 1, y0 + 2], fill=pal[15])
            d.point([(mx - 1, y0 + 1)], fill=pal[12])

    # 1. RPG Dialogue Box (bottom: by=164..205)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    draw_mana_frame(ImageDraw.Draw(img), 10, 164, 245, 205, ornate_crest=True)
    save_bg_4bpp_ui("bg_ui_dialog", img, pal)

    # 2. Top + Bottom HUD Strips (Sailing & Sea King)
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_mana_frame(d, 10, 49, 245, 69, ornate_crest=False)
    draw_mana_frame(d, 10, 186, 245, 206, ornate_crest=False)
    save_bg_4bpp_ui("bg_ui_bars", img, pal)

    # 3. Boss Fight HUD: Top-left Luffy HP Plate + Top-right Boss HP/Poise Plate + Bottom Strip
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_mana_frame(d, 10, 50, 104, 72, ornate_crest=False)   # Luffy HP plate
    draw_mana_frame(d, 122, 50, 245, 76, ornate_crest=False)  # Morgan HP + Poise plate
    draw_mana_frame(d, 10, 186, 245, 206, ornate_crest=False) # Bottom move banner
    save_bg_4bpp_ui("bg_ui_boss", img, pal)

    # 4. Victory & Bounty Plaque
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)
    draw_mana_frame(d, 24, 74, 231, 182, ornate_crest=True)
    # Recessed portrait plaque with antique-brass border
    d.rectangle([33, 101, 75, 143], fill=pal[1])
    d.rectangle([34, 102, 74, 142], fill=pal[4], outline=pal[10])
    d.line([(35, 103), (73, 103)], fill=pal[11])
    save_bg_4bpp_ui("bg_ui_victory", img, pal)


# ==============================================================================
# 2. SWORD OF MANA COMBAT VFX, BARS, RUBBER ARM, SHADOWS & AMBIENT MOTES (40f)
# ==============================================================================
def generate_ui_fx_sheet():
    """40-Frame 16x16 4bpp Sword of Mana VFX & HUD Sheet (exact 15-bit GBA RGB precision)."""
    pal = [
        TRANS_KEY,       # 0  transparent
        (32, 24, 48),    # 1  Sword of Mana deep plum-indigo ink
        (248, 248, 240), # 2  ivory-white specular / foam / bone / flash core
        (152, 224, 240), # 3  sparkling aqua spray / cool bone shade / cyan pin highlight
        (56, 152, 216),  # 4  cerulean wake / cyan jewel mid
        (56, 72, 104),   # 5  recessed twilight-slate track / feathered shadow edge
        (40, 168, 72),   # 6  emerald HP fill / leaf mote mid
        (128, 224, 96),  # 7  sunlit chartreuse HP sheen / leaf highlight
        (216, 48, 56),   # 8  ruby crimson boss HP / danger ring / red pin
        (136, 24, 48),   # 9  deep burgundy underside / danger border
        (240, 128, 40),  # 10 fiery amber-orange glow / meat glaze / star flare
        (248, 200, 56),  # 11 polished antique-brass gold / poise / parry / star
        (248, 240, 152), # 12 warm sunlit cream-gold / dust crown / blossom spark
        (248, 192, 144), # 13 Luffy warm skin peach / coral petal blush
        (200, 128, 88),  # 14 terracotta skin shade / dust underside / seared meat
        (120, 72, 48),   # 15 deep umber fissure / seared meat shadow / bronze bevel
    ]

    num_frames = 40
    img = Image.new("RGB", (16, 16 * num_frames), TRANS_KEY)
    d = ImageDraw.Draw(img)

    def box(frame):
        return frame * 16

    # Frames 0..4: Beveled Emerald-Crystal Luffy HP Bar Segments (harmonizes with bg_ui_boss!)
    for step in range(5):
        y0 = box(step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[1])
        d.line([(0, y0 + 3), (15, y0 + 3)], fill=pal[15])  # Warm bronze top frame edge
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[5])
        d.line([(0, y0 + 4), (15, y0 + 4)], fill=pal[1])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[6])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[7])
            d.line([(0, y0 + 4), (fw, y0 + 4)], fill=pal[12])
            d.point([(min(fw, 2), y0 + 5), (min(fw, 10), y0 + 5)], fill=pal[2])
            d.line([(0, y0 + 11), (fw, y0 + 11)], fill=pal[1])
            # Crisp 4px crystal segment bevel ticks
            for gx in range(3, fw, 4):
                d.line([(gx, y0 + 6), (gx, y0 + 10)], fill=pal[5])

    # Frames 5..9: Ruby-Crimson Boss HP Bar Segments
    for step in range(5):
        y0 = box(5 + step)
        d.rectangle([0, y0 + 3, 15, y0 + 12], fill=pal[1])
        d.line([(0, y0 + 3), (15, y0 + 3)], fill=pal[15])
        d.rectangle([0, y0 + 4, 15, y0 + 11], fill=pal[5])
        d.line([(0, y0 + 4), (15, y0 + 4)], fill=pal[1])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 4, fw, y0 + 11], fill=pal[8])
            d.line([(0, y0 + 4), (fw, y0 + 4)], fill=pal[10])
            d.line([(0, y0 + 5), (fw, y0 + 5)], fill=pal[12])
            d.line([(0, y0 + 10), (fw, y0 + 11)], fill=pal[9])
            for gx in range(3, fw, 4):
                d.line([(gx, y0 + 6), (gx, y0 + 10)], fill=pal[9])

    # Frames 10..14: Polished Antique-Gold Boss Poise / Stagger Gauge
    for step in range(5):
        y0 = box(10 + step)
        d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[1])
        d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[5])
        if step > 0:
            fw = step * 4 - 1
            d.rectangle([0, y0 + 6, fw, y0 + 9], fill=pal[11])
            d.line([(0, y0 + 6), (fw, y0 + 6)], fill=pal[12])
            d.line([(0, y0 + 9), (fw, y0 + 9)], fill=pal[10])
            d.point([(min(fw, 1), y0 + 6), (min(fw, 9), y0 + 6)], fill=pal[2])

    # Frame 15: Cel-Shaded Horizontal Gomu Gomu Stretch Arm (with sunlit top sheen!)
    y0 = box(15)
    d.rectangle([0, y0 + 5, 15, y0 + 10], fill=pal[1])
    d.rectangle([0, y0 + 6, 15, y0 + 9], fill=pal[13])
    d.line([(0, y0 + 6), (15, y0 + 6)], fill=pal[12])
    d.line([(0, y0 + 9), (15, y0 + 9)], fill=pal[14])

    # Frame 16: Cel-Shaded Vertical Gomu Gomu Stretch Arm
    y0 = box(16)
    d.rectangle([5, y0, 10, y0 + 15], fill=pal[1])
    d.rectangle([6, y0, 9, y0 + 15], fill=pal[13])
    d.line([(6, y0), (6, y0 + 15)], fill=pal[12])
    d.line([(9, y0), (9, y0 + 15)], fill=pal[14])

    # Frame 17: Cel-Shaded Horizontal Gomu Gomu Clenched Fist
    y0 = box(17)
    d.rectangle([0, y0 + 5, 4, y0 + 10], fill=pal[1])
    d.rectangle([0, y0 + 6, 4, y0 + 9], fill=pal[13])
    d.line([(0, y0 + 6), (4, y0 + 6)], fill=pal[12])
    d.rounded_rectangle([3, y0 + 2, 14, y0 + 13], radius=3, fill=pal[13], outline=pal[1])
    d.line([(5, y0 + 3), (12, y0 + 3)], fill=pal[12])
    d.point([(6, y0 + 4), (10, y0 + 4)], fill=pal[2])
    d.rectangle([4, y0 + 9, 13, y0 + 12], fill=pal[14])
    d.line([(5, y0 + 12), (12, y0 + 12)], fill=pal[15])
    d.line([(10, y0 + 3), (10, y0 + 11)], fill=pal[1])
    d.line([(12, y0 + 6), (14, y0 + 6)], fill=pal[1])
    d.line([(12, y0 + 9), (14, y0 + 9)], fill=pal[1])

    # Frame 18: Cel-Shaded Vertical Gomu Gomu Clenched Fist
    y0 = box(18)
    d.rectangle([5, y0, 10, y0 + 4], fill=pal[1])
    d.rectangle([6, y0, 9, y0 + 4], fill=pal[13])
    d.line([(6, y0), (6, y0 + 4)], fill=pal[12])
    d.rounded_rectangle([2, y0 + 3, 13, y0 + 14], radius=3, fill=pal[13], outline=pal[1])
    d.line([(4, y0 + 4), (11, y0 + 4)], fill=pal[12])
    d.point([(5, y0 + 5), (9, y0 + 5)], fill=pal[2])
    d.rectangle([3, y0 + 10, 12, y0 + 13], fill=pal[14])
    d.line([(4, y0 + 13), (11, y0 + 13)], fill=pal[15])
    d.line([(5, y0 + 9), (5, y0 + 13)], fill=pal[1])
    d.line([(8, y0 + 9), (8, y0 + 13)], fill=pal[1])
    d.line([(11, y0 + 9), (11, y0 + 13)], fill=pal[1])

    # Frame 19: Heavy Earth-Shattering Ground-Splitter Fissure & Flying Rubble!
    y0 = box(19)
    # Sunlit cracked rim dust halo
    d.polygon([(0, y0 + 11), (5, y0 + 5), (10, y0 + 7), (15, y0 + 4), (14, y0 + 13), (8, y0 + 15), (2, y0 + 14)], fill=pal[14])
    # Deep umber crater & obsidian-plum fault line
    d.polygon([(1, y0 + 11), (5, y0 + 6), (9, y0 + 8), (14, y0 + 5), (13, y0 + 12), (8, y0 + 14), (3, y0 + 13)], fill=pal[15], outline=pal[1])
    d.line([(2, y0 + 10), (6, y0 + 8), (10, y0 + 10), (13, y0 + 7)], fill=pal[1], width=2)
    # Uplifted sandstone rubble chips + hot friction glint
    d.rectangle([2, y0 + 2, 5, y0 + 5], fill=pal[12], outline=pal[1])
    d.point([(3, y0 + 3)], fill=pal[2])
    d.rectangle([10, y0 + 1, 13, y0 + 3], fill=pal[14], outline=pal[1])
    d.point([(6, y0 + 9), (10, y0 + 9)], fill=pal[10])

    # Frame 20: High-Contrast Crimson-Gold Axe Telegraph Target Ring!
    y0 = box(20)
    d.ellipse([0, y0 + 2, 15, y0 + 14], outline=pal[9], width=2)
    d.ellipse([1, y0 + 3, 14, y0 + 13], outline=pal[8], width=2)
    d.line([(4, y0 + 5), (11, y0 + 11)], fill=pal[10], width=2)
    d.line([(11, y0 + 5), (4, y0 + 11)], fill=pal[10], width=2)
    d.rectangle([7, y0 + 7, 8, y0 + 9], fill=pal[12])
    d.point([(7, y0 + 3), (8, y0 + 3), (2, y0 + 8), (13, y0 + 8)], fill=pal[11])

    # Frame 21: Juicy Anime Bone-In Meat Pickup (Sword of Mana shading!)
    y0 = box(21)
    d.ellipse([0, y0 + 4, 4, y0 + 8], fill=pal[2], outline=pal[1])
    d.ellipse([0, y0 + 8, 4, y0 + 12], fill=pal[3], outline=pal[1])
    d.ellipse([11, y0 + 4, 15, y0 + 8], fill=pal[2], outline=pal[1])
    d.ellipse([11, y0 + 8, 15, y0 + 12], fill=pal[3], outline=pal[1])
    d.ellipse([3, y0 + 2, 12, y0 + 13], fill=pal[15], outline=pal[1])
    d.ellipse([3, y0 + 2, 12, y0 + 11], fill=pal[14])
    d.ellipse([4, y0 + 3, 11, y0 + 9], fill=pal[10])
    d.line([(5, y0 + 4), (9, y0 + 4)], fill=pal[12])
    d.point([(6, y0 + 4), (7, y0 + 4)], fill=pal[2])
    d.line([(5, y0 + 11), (10, y0 + 11)], fill=pal[9])

    # Frame 22: Explosive Anime / Mana Hit Impact Star Burst!
    y0 = box(22)
    outer = [(8, y0), (10, y0 + 5), (15, y0 + 3), (11, y0 + 8), (15, y0 + 13), (9, y0 + 11),
             (7, y0 + 15), (6, y0 + 10), (0, y0 + 11), (4, y0 + 7), (1, y0 + 2), (7, y0 + 5)]
    d.polygon(outer, fill=pal[10], outline=pal[8])
    inner = [(8, y0 + 2), (10, y0 + 6), (13, y0 + 5), (10, y0 + 8), (12, y0 + 12), (8, y0 + 10),
             (7, y0 + 13), (6, y0 + 9), (2, y0 + 10), (5, y0 + 7), (3, y0 + 4), (7, y0 + 6)]
    d.polygon(inner, fill=pal[11])
    d.ellipse([5, y0 + 5, 10, y0 + 10], fill=pal[12])
    d.ellipse([6, y0 + 6, 9, y0 + 9], fill=pal[2])

    # Frame 23: Radiant Gold Perfect Parry Shock Ring with 4-Point Glints!
    y0 = box(23)
    d.ellipse([1, y0 + 1, 14, y0 + 14], outline=pal[10], width=2)
    d.ellipse([2, y0 + 2, 13, y0 + 13], outline=pal[11], width=2)
    d.ellipse([3, y0 + 3, 12, y0 + 12], outline=pal[12], width=1)
    # 4 sparkling diamond flares on cardinal points
    for fx, fy in ((7, y0 + 1), (8, y0 + 1), (7, y0 + 14), (8, y0 + 14), (1, y0 + 7), (1, y0 + 8), (14, y0 + 7), (14, y0 + 8)):
        d.point([(fx, fy)], fill=pal[2])

    # Frame 24: Beveled Antique-Gold Bounty Star Emblem
    y0 = box(24)
    star = [(8, y0 + 1), (10, y0 + 6), (15, y0 + 6), (11, y0 + 9), (12, y0 + 14),
            (8, y0 + 11), (4, y0 + 14), (5, y0 + 9), (1, y0 + 6), (6, y0 + 6)]
    d.polygon(star, fill=pal[11], outline=pal[1])
    d.polygon([(8, y0 + 2), (9, y0 + 6), (6, y0 + 7), (3, y0 + 7), (7, y0 + 6)], fill=pal[12])
    d.point([(8, y0 + 3), (7, y0 + 5)], fill=pal[2])
    d.line([(5, y0 + 13), (8, y0 + 10), (11, y0 + 13)], fill=pal[10])

    # Frame 25: Ornate Floating Golden RPG Alert "!" Badge
    y0 = box(25)
    d.rounded_rectangle([2, y0 + 1, 13, y0 + 14], radius=3, fill=pal[11], outline=pal[1])
    d.line([(4, y0 + 2), (11, y0 + 2)], fill=pal[12])
    d.line([(4, y0 + 13), (11, y0 + 13)], fill=pal[10])
    d.rectangle([6, y0 + 3, 9, y0 + 9], fill=pal[8], outline=pal[1])
    d.line([(7, y0 + 4), (7, y0 + 8)], fill=pal[2])
    d.rectangle([6, y0 + 11, 9, y0 + 13], fill=pal[8], outline=pal[1])
    d.point([(7, y0 + 12)], fill=pal[2])

    # Frame 26: Grounded Sword of Mana 2.5D Oval Shadow (plum-indigo core + feathered slate rim!)
    y0 = box(26)
    for dy in range(4, 13):
        for dx in range(1, 15):
            nx = (dx - 7.5) / 6.8
            ny = (dy - 8.5) / 3.6
            r2 = nx * nx + ny * ny
            if r2 <= 0.48:
                # Solid grounded contact core right beneath the character's boots
                if ((dx + dy) & 1) == 0 or r2 <= 0.24:
                    d.point([(dx, y0 + dy)], fill=pal[1])
            elif r2 <= 1.0 and ((dx + dy) & 1) == 0:
                # Soft cool-slate outer penumbra
                d.point([(dx, y0 + dy)], fill=pal[5])

    # Frame 27..28: Painterly Warm Cream-and-Ochre Running Foot Dust Clouds
    y0 = box(27)
    d.ellipse([4, y0 + 6, 12, y0 + 13], fill=pal[14])
    d.ellipse([4, y0 + 5, 11, y0 + 11], fill=pal[12])
    d.ellipse([6, y0 + 5, 10, y0 + 9], fill=pal[2])
    y0 = box(28)
    d.ellipse([2, y0 + 6, 9, y0 + 13], fill=pal[14])
    d.ellipse([7, y0 + 6, 14, y0 + 13], fill=pal[14])
    d.ellipse([2, y0 + 4, 9, y0 + 11], fill=pal[12])
    d.ellipse([7, y0 + 5, 13, y0 + 11], fill=pal[12])
    d.ellipse([5, y0 + 3, 11, y0 + 9], fill=pal[2])

    # Frame 29..30: Sparkling Turquoise-to-Ivory Sea Wave Crest & V-Shaped Stern Wake
    y0 = box(29)
    d.line([(1, y0 + 9), (14, y0 + 9)], fill=pal[4], width=2)
    d.line([(2, y0 + 7), (13, y0 + 7)], fill=pal[3], width=2)
    d.line([(4, y0 + 6), (11, y0 + 6)], fill=pal[2], width=1)
    d.point([(7, y0 + 5), (8, y0 + 5)], fill=pal[2])
    y0 = box(30)
    d.polygon([(7, y0 + 2), (1, y0 + 14), (5, y0 + 14), (8, y0 + 7), (11, y0 + 14), (15, y0 + 14)], fill=pal[4])
    d.polygon([(7, y0 + 2), (2, y0 + 13), (5, y0 + 13), (8, y0 + 6), (11, y0 + 13), (14, y0 + 13)], fill=pal[3])
    d.line([(7, y0 + 3), (3, y0 + 12)], fill=pal[2])
    d.line([(8, y0 + 3), (12, y0 + 12)], fill=pal[2])

    # Frame 31: Painterly Sea Rock / Reef with Turquoise Surf Collar
    y0 = box(31)
    d.ellipse([0, y0 + 8, 15, y0 + 14], fill=pal[3])
    d.polygon([(2, y0 + 12), (5, y0 + 3), (10, y0 + 2), (14, y0 + 12)], fill=pal[5], outline=pal[1])
    d.polygon([(5, y0 + 9), (6, y0 + 4), (9, y0 + 4), (10, y0 + 8)], fill=pal[12])
    d.line([(1, y0 + 12), (14, y0 + 12)], fill=pal[2])

    # Frame 32: Ornate Antique-Brass World Sea Chart Cursor Reticle
    y0 = box(32)
    d.rectangle([2, y0 + 2, 13, y0 + 13], outline=pal[1])
    d.rectangle([3, y0 + 3, 12, y0 + 12], outline=pal[11])
    d.point([(3, y0 + 3), (12, y0 + 3), (3, y0 + 12), (12, y0 + 12)], fill=pal[2])
    d.line([(7, y0 + 0), (8, y0 + 0)], fill=pal[12]); d.line([(7, y0 + 15), (8, y0 + 15)], fill=pal[12])
    d.line([(0, y0 + 7), (0, y0 + 8)], fill=pal[12]); d.line([(15, y0 + 7), (15, y0 + 8)], fill=pal[12])

    # Frame 33: Sea Chart Pin - Faceted Gold (LIVE Isometric Town!)
    y0 = box(33)
    d.ellipse([4, y0 + 4, 11, y0 + 11], fill=pal[11], outline=pal[1])
    d.arc([5, y0 + 5, 10, y0 + 10], start=20, end=150, fill=pal[10])
    d.point([(6, y0 + 6), (7, y0 + 6)], fill=pal[2])

    # Frame 34: Sea Chart Pin - Faceted Aqua-Cyan (Passage Gate / Charted Island)
    y0 = box(34)
    d.polygon([(8, y0 + 3), (12, y0 + 8), (8, y0 + 13), (4, y0 + 8)], fill=pal[4], outline=pal[1])
    d.polygon([(8, y0 + 4), (10, y0 + 8), (8, y0 + 9), (6, y0 + 8)], fill=pal[3])
    d.point([(7, y0 + 6), (8, y0 + 6)], fill=pal[2])

    # Frame 35: Sea Chart Pin - Faceted Ruby Crimson (Player Boat / Major Boss / Wano!)
    y0 = box(35)
    d.ellipse([4, y0 + 4, 11, y0 + 11], fill=pal[8], outline=pal[1])
    d.arc([5, y0 + 5, 10, y0 + 10], start=20, end=150, fill=pal[9])
    d.point([(6, y0 + 6), (7, y0 + 6)], fill=pal[2])

    # NEW Frame 36: Drifting Sunlit Blossom Petal / Sea-Breeze Glint (Sword of Mana Ambient!)
    y0 = box(36)
    d.ellipse([5, y0 + 5, 10, y0 + 10], fill=pal[13])
    d.ellipse([6, y0 + 5, 9, y0 + 8], fill=pal[12])
    d.point([(7, y0 + 6)], fill=pal[2])
    d.point([(11, y0 + 11)], fill=pal[12])

    # NEW Frame 37: Drifting Emerald-Gold Sunlit Leaf Mote (Sword of Mana Ambient!)
    y0 = box(37)
    d.polygon([(5, y0 + 9), (8, y0 + 5), (11, y0 + 7), (8, y0 + 11)], fill=pal[6])
    d.line([(6, y0 + 8), (9, y0 + 6)], fill=pal[7])
    d.point([(8, y0 + 6)], fill=pal[12])

    # NEW Frame 38: Sharp 4-Point Anime Parry Clash Cross Flash!
    y0 = box(38)
    d.polygon([(8, y0), (9, y0 + 6), (15, y0 + 8), (9, y0 + 9), (8, y0 + 15), (6, y0 + 9), (0, y0 + 8), (6, y0 + 6)],
              fill=pal[11], outline=pal[10])
    d.line([(8, y0 + 1), (8, y0 + 14)], fill=pal[12], width=1)
    d.line([(1, y0 + 8), (14, y0 + 8)], fill=pal[12], width=1)
    d.rectangle([6, y0 + 6, 9, y0 + 9], fill=pal[2])

    # NEW Frame 39: Expanding White-Gold-Aqua Combat Shockwave Ring!
    y0 = box(39)
    d.ellipse([1, y0 + 1, 14, y0 + 14], outline=pal[3], width=1)
    d.ellipse([2, y0 + 2, 13, y0 + 13], outline=pal[12], width=2)
    d.ellipse([3, y0 + 3, 12, y0 + 12], outline=pal[2], width=1)

    c2i = {c: i for i, c in enumerate(pal)}
    w, h = img.size
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(h) for x in range(w)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "ui_fx.bmp"), indices, w, h, pal)
    with open(os.path.join(OUT_DIR, "ui_fx.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 16, "bpp_mode": "bpp_4"}, jf, indent=4)
    print(f"[OK]   Mana Combat & World VFX {OUT_DIR}/ui_fx.bmp (16x{h}, {num_frames}f)")


# ==============================================================================
# 3. 3RD-PERSON APPROACHING ISLAND PORT & MARINE BASE GATE (64x64 x 3 Frames)
# ==============================================================================
def generate_port_landmarks():
    pal = [
        TRANS_KEY,       # 0  transparent
        (248, 248, 240), # 1  sunlit warm ivory limestone / surf peak
        (216, 216, 208), # 2  mid sunlit plaster
        (168, 176, 192), # 3  cool shaded stone
        (112, 120, 144), # 4  deep stone crevice / slate shadow
        (72, 136, 200),  # 5  vibrant Marine cerulean / waterfall
        (40, 72, 136),   # 6  deep Marine indigo shade
        (248, 208, 72),  # 7  antique gold finial / sunlit beacon
        (200, 144, 88),  # 8  sunlit warm oak pier / sand slope
        (144, 96, 56),   # 9  mid weathered cedar wood
        (96, 56, 40),    # 10 deep timber / cliff shade
        (208, 72, 56),   # 11 painterly Red Line crimson / Foosha roof / Wano Torii
        (104, 176, 72),  # 12 sunlit Mana emerald hill
        (48, 112, 56),   # 13 cool shaded forest slope
        (152, 224, 240), # 14 sparkling turquoise surf collar (matches bg_tps_ocean!)
        (32, 24, 48),    # 15 Sword of Mana plum-indigo ink outline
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
        (32, 24, 48),    # 15 crisp pixel-art outline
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


def _save_sea_pano_pair(prefix, img, pal):
    c2i = {c: i for i, c in enumerate(pal)}
    px = img.load()
    for suffix, x_off in (("_l", 0), ("_r", 64)):
        qname = f"{prefix}{suffix}"
        indices = [c2i[px[x_off + x, y]] for y in range(64) for x in range(64)]
        write_bmp_4bpp(os.path.join(OUT_DIR, f"{qname}.bmp"), indices, 64, 64, pal)
        with open(os.path.join(OUT_DIR, f"{qname}.json"), "w", encoding="utf-8") as jf:
            json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)


def generate_east_blue_sea_panos_128():
    """Generate 128x64 Panoramic Anime Sea Silhouettes for Baratie, Orange Town, Syrup Village & Arlong Park!"""

    # --- 0. FOOSHA VILLAGE 128x64 PANORAMIC SEA VIEW (Mt. Colubo + Windmill + Partys Bar + Pier!) ---
    f_pal = [
        TRANS_KEY,       # 0 transparent
        (246, 246, 242), # 1 sunlit white windmill walls & foam
        (206, 206, 198), # 2 shaded plaster wall
        (208, 66, 52),   # 3 crimson windmill roof
        (146, 42, 38),   # 4 dark crimson roof shade
        (56, 128, 68),   # 5 Partys Bar green roof
        (114, 182, 82),  # 6 sunlit Dawn Island grass hill
        (68, 136, 58),   # 7 mid Mt. Colubo forest slope
        (38, 92, 46),    # 8 deep Mt. Colubo cliff shadow
        (178, 132, 76),  # 9 windmill blades & pier wood
        (118, 76, 40),   # 10 dark pier pilings
        (232, 202, 138), # 11 sandy shore
        (248, 212, 76),  # 12 warm lit windows
        (168, 228, 248), # 13 waterline surf foam
        (124, 146, 174), # 14 distant Mt. Colubo rocky peak
        (32, 24, 48),    # 15 ink outline
    ]
    f_img = Image.new("RGB", (128, 64), TRANS_KEY)
    df = ImageDraw.Draw(f_img)
    # Towering Mt. Colubo backdrop behind Dawn Island
    df.polygon([(6, 57), (26, 22), (48, 14), (72, 26), (96, 20), (122, 57)], fill=f_pal[7], outline=f_pal[15])
    df.polygon([(48, 14), (72, 26), (96, 20), (118, 57), (56, 57)], fill=f_pal[8])
    df.polygon([(14, 56), (34, 30), (62, 28), (94, 32), (116, 56)], fill=f_pal[6])
    # Hero Windmill Tower with 4 Diagonal Lattice Blades!
    df.rectangle([34, 26, 50, 50], fill=f_pal[1], outline=f_pal[15])
    df.rectangle([43, 27, 49, 49], fill=f_pal[2])
    df.polygon([(31, 27), (42, 16), (53, 27)], fill=f_pal[3], outline=f_pal[15])
    df.polygon([(42, 16), (53, 27), (43, 27)], fill=f_pal[4])
    for bdx, bdy in [(-14, -12), (14, 12), (14, -12), (-14, 12)]:
        df.line([(42, 31), (42 + bdx, 31 + bdy)], fill=f_pal[15], width=3)
        df.line([(42, 31), (42 + bdx, 31 + bdy)], fill=f_pal[9], width=1)
    df.ellipse([39, 28, 45, 34], fill=f_pal[3], outline=f_pal[15])
    # Partys Bar Tavern & Village Cottages
    df.rectangle([60, 38, 82, 50], fill=f_pal[1], outline=f_pal[15])
    df.polygon([(58, 39), (63, 32), (79, 32), (84, 39)], fill=f_pal[5], outline=f_pal[15])
    df.rectangle([62, 41, 80, 43], fill=f_pal[3])
    for wx in (64, 70, 76):
        df.rectangle([wx, 45, wx + 2, 48], fill=f_pal[12])
    for hx, hy in [(20, 44), (88, 43), (100, 45)]:
        df.rectangle([hx, hy, hx + 9, hy + 7], fill=f_pal[1], outline=f_pal[15])
        df.polygon([(hx - 1, hy + 1), (hx + 4, hy - 3), (hx + 10, hy + 1)], fill=f_pal[3], outline=f_pal[15])
    # Sandy shore + Wooden Pier + Surf Foam
    df.rectangle([6, 54, 121, 58], fill=f_pal[11], outline=f_pal[15])
    df.rectangle([48, 53, 72, 59], fill=f_pal[9], outline=f_pal[15])
    df.line([(50, 56), (70, 56)], fill=f_pal[10])
    df.rectangle([2, 59, 125, 62], fill=f_pal[13])
    df.line([(6, 59), (120, 59)], fill=f_pal[1])
    _save_sea_pano_pair("foosha_sea", f_img, f_pal)

    # --- 1. BARATIE SEA-GOING RESTAURANT SHIP (Exact Anime Ref: White Fish Head + Sage-Green Multi-Tier + Twin Masts & Striped Sails!) ---
    b_pal = [
        TRANS_KEY,       # 0 transparent
        (248, 248, 248), # 1 bright white (fish head, sail stripes, BARATIE fascia, BT letters)
        (204, 214, 224), # 2 silver-white shade
        (248, 196, 48),  # 3 bright golden yellow (fish lips, yellow sail stripes, arch door, stern)
        (216, 132, 32),  # 4 deep golden orange (fish lip shade, gill collar)
        (212, 84, 52),   # 5 terracotta red-orange (left sloped roof, attic door)
        (132, 54, 36),   # 6 mahogany hull brown
        (116, 178, 152), # 7 sunlit sage-teal green (Baratie main walls & gable!)
        (72, 134, 114),  # 8 mid sea-green (shaded walls & twin tall green masts!)
        (42, 86, 78),    # 9 deep pine-teal
        (128, 188, 226), # 10 arched sky-blue windows
        (58, 62, 86),    # 11 dark iron railings & rigging shrouds
        (188, 146, 94),  # 12 warm spar / deck wood
        (168, 228, 248), # 13 waterline surf foam
        (158, 44, 46),   # 14 crimson-brown BT flags
        (32, 24, 48),    # 15 ink outline
    ]
    b_img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(b_img)

    # Right curved golden & wood stern
    d.polygon([(102, 59), (102, 46), (118, 42), (122, 40), (123, 58)], fill=b_pal[6], outline=b_pal[15])
    d.polygon([(102, 46), (116, 42), (122, 39), (123, 43), (116, 46), (102, 49)], fill=b_pal[3], outline=b_pal[15])
    d.line([(104, 48), (119, 43)], fill=b_pal[4])
    for sx in (110, 114, 118):
        d.line([(sx, 45), (sx, 57)], fill=b_pal[4])

    # Central multi-tier sage-green restaurant
    d.rectangle([74, 22, 82, 28], fill=b_pal[8], outline=b_pal[15])
    d.rectangle([75, 23, 81, 25], fill=b_pal[7])
    d.polygon([(38, 40), (50, 27), (66, 26), (57, 40)], fill=b_pal[5], outline=b_pal[15])
    for ry in (30, 34, 37):
        d.line([(47 - (ry - 27), ry), (63 - (ry - 27) // 2, ry)], fill=b_pal[6])
    d.polygon([(57, 39), (66, 26), (86, 26), (96, 39)], fill=b_pal[7], outline=b_pal[15])
    d.line([(66, 27), (85, 27)], fill=b_pal[3], width=2)
    d.line([(67, 30), (84, 30)], fill=b_pal[9], width=1)
    d.rectangle([72, 32, 79, 39], fill=b_pal[5], outline=b_pal[15])
    d.line([(72, 32), (79, 32)], fill=b_pal[3])
    for wx in (63, 85):
        d.rectangle([wx, 34, wx + 4, 39], fill=b_pal[10], outline=b_pal[15])
    d.line([(57, 39), (66, 26), (86, 26), (96, 39)], fill=b_pal[6], width=2)

    d.rectangle([38, 39, 100, 42], fill=b_pal[1], outline=b_pal[15])
    for bx in range(44, 96, 4):
        d.point([(bx, 40)], fill=b_pal[11])
    d.rectangle([37, 42, 102, 50], fill=b_pal[7], outline=b_pal[15])
    d.rectangle([38, 42, 60, 49], fill=b_pal[8])
    for wx in (44, 54, 65, 76, 87, 95):
        d.rectangle([wx, 44, wx + 4, 49], fill=b_pal[10], outline=b_pal[15])
        d.point([(wx + 1, 45)], fill=b_pal[1])

    d.rectangle([35, 50, 104, 59], fill=b_pal[7], outline=b_pal[15])
    d.rectangle([36, 51, 56, 58], fill=b_pal[8])
    for wx in (42, 52, 62, 92, 99):
        d.rectangle([wx, 52, wx + 4, 57], fill=b_pal[10], outline=b_pal[15])
        d.point([(wx + 1, 53)], fill=b_pal[1])

    for ry in (49, 56):
        d.line([(36, ry), (120, ry)], fill=b_pal[11], width=1)
        d.line([(36, ry + 2), (120, ry + 2)], fill=b_pal[15], width=1)
        for rx in range(38, 120, 4):
            d.line([(rx, ry), (rx, ry + 2)], fill=b_pal[11])

    d.rectangle([76, 51, 86, 59], fill=b_pal[3], outline=b_pal[15])
    d.rectangle([78, 53, 84, 59], fill=b_pal[6], outline=b_pal[15])
    d.line([(81, 53), (81, 59)], fill=b_pal[15])
    d.rectangle([75, 59, 88, 61], fill=b_pal[15])

    d.polygon([(34, 58), (122, 58), (118, 61), (38, 61)], fill=b_pal[6], outline=b_pal[15])
    d.line([(36, 59), (120, 59)], fill=b_pal[5])

    # Giant Left-Facing White Fish Head Prow (Sabagashira)
    d.polygon([(12, 46), (26, 44), (34, 48), (36, 59), (14, 59)], fill=b_pal[1], outline=b_pal[15])
    d.polygon([(15, 53), (33, 53), (35, 59), (15, 59)], fill=b_pal[2])
    d.polygon([(27, 45), (31, 45), (36, 59), (32, 59)], fill=b_pal[3], outline=b_pal[15])
    d.line([(30, 46), (34, 58)], fill=b_pal[4])
    d.polygon([(4, 46), (12, 44), (19, 51), (20, 59), (4, 59), (2, 55)], fill=b_pal[3], outline=b_pal[15])
    d.polygon([(5, 48), (13, 47), (18, 54), (17, 59), (6, 59)], fill=b_pal[4])
    d.polygon([(5, 48), (12, 49), (16, 56), (14, 59), (7, 59), (4, 53)], fill=b_pal[15])
    d.polygon([(6, 54), (12, 55), (14, 59), (7, 59)], fill=b_pal[6])
    d.polygon([(2, 55), (10, 56), (13, 59), (4, 59)], fill=b_pal[3], outline=b_pal[15])
    d.ellipse([18, 47, 24, 53], fill=b_pal[1], outline=b_pal[15])
    d.ellipse([20, 49, 22, 51], fill=b_pal[15])

    def draw_striped_furled_sail(x0, y0, x1, y1):
        for s_i in range(3):
            t0 = 0.06 + s_i * 0.30; t1 = t0 + 0.28
            ax = int(x0 + (x1 - x0) * t0); ay = int(y0 + (y1 - y0) * t0)
            bx = int(x0 + (x1 - x0) * t1); by = int(y0 + (y1 - y0) * t1)
            mx = (ax + bx) // 2; my = (ay + by) // 2 + 6
            d.polygon([(ax, ay + 1), (bx, by + 1), (bx - 1, by + 5), (mx, my + 2), (ax + 1, ay + 5)],
                      fill=b_pal[1], outline=b_pal[15])
            for sx in range(ax + 2, bx - 1, 4):
                st = (sx - ax) / max(1, (bx - ax))
                top_y = int(ay + (by - ay) * st) + 1
                bot_y = top_y + (5 if 0.2 < st < 0.8 else 3)
                d.rectangle([sx, top_y, min(bx - 1, sx + 1), bot_y], fill=b_pal[3])
            d.line([(ax + 1, ay + 5), (mx, my + 2), (bx - 1, by + 5)], fill=b_pal[15])
        d.line([(x0, y0), (x1, y1)], fill=b_pal[15], width=2)
        d.line([(x0, y0), (x1, y1)], fill=b_pal[12], width=1)

    d.line([(34, 24), (27, 46)], fill=b_pal[11], width=1)
    d.line([(36, 24), (48, 52)], fill=b_pal[11], width=1)
    for ry in range(28, 46, 4):
        d.line([(31, ry), (39 + (ry - 28) // 3, ry)], fill=b_pal[11])
    d.line([(101, 26), (95, 42)], fill=b_pal[11], width=1)
    d.line([(104, 26), (114, 44)], fill=b_pal[11], width=1)
    d.line([(105, 16), (116, 43)], fill=b_pal[14], width=2)
    for ry in range(18, 42, 4):
        rx_l = 105 + ((ry - 16) * 11) // 27
        d.point([(rx_l, ry)], fill=b_pal[1])

    # Fore Mast + Yellow/White Striped Sails + "BT" Flag
    d.rectangle([34, 7, 36, 51], fill=b_pal[8], outline=b_pal[15])
    d.line([(35, 8), (35, 50)], fill=b_pal[7])
    draw_striped_furled_sail(13, 28, 58, 18)
    draw_striped_furled_sail(20, 14, 52, 6)
    d.ellipse([31, 21, 39, 25], fill=b_pal[6], outline=b_pal[15])
    d.ellipse([32, 8, 38, 12], fill=b_pal[6], outline=b_pal[15])
    d.line([(35, 1), (35, 8)], fill=b_pal[15])
    d.polygon([(35, 1), (46, 2), (45, 7), (35, 7)], fill=b_pal[14], outline=b_pal[15])
    d.line([(38, 3), (38, 5)], fill=b_pal[1]); d.line([(41, 3), (43, 3)], fill=b_pal[1]); d.line([(42, 3), (42, 5)], fill=b_pal[1])

    # Aft Mast + Yellow/White Striped Sails + "BT" Flag
    d.rectangle([101, 14, 103, 50], fill=b_pal[8], outline=b_pal[15])
    d.line([(102, 15), (102, 49)], fill=b_pal[7])
    draw_striped_furled_sail(87, 32, 123, 24)
    draw_striped_furled_sail(85, 21, 121, 13)
    d.ellipse([99, 27, 105, 30], fill=b_pal[6], outline=b_pal[15])
    d.ellipse([99, 15, 105, 19], fill=b_pal[6], outline=b_pal[15])
    d.line([(102, 9), (102, 15)], fill=b_pal[15])
    d.polygon([(102, 9), (112, 10), (111, 14), (102, 14)], fill=b_pal[14], outline=b_pal[15])
    d.line([(105, 11), (105, 12)], fill=b_pal[1]); d.line([(108, 11), (109, 11)], fill=b_pal[1])

    d.rectangle([2, 60, 125, 62], fill=b_pal[13])
    d.line([(6, 60), (121, 60)], fill=b_pal[1])
    _save_sea_pano_pair("baratie_sea", b_img, b_pal)

    # --- 2. ORANGE TOWN 128x64 PANORAMIC SEA VIEW ---
    o_pal = [
        TRANS_KEY, (246, 242, 232), (212, 202, 186), (220, 74, 52), (236, 134, 54),
        (164, 50, 38), (46, 156, 156), (248, 208, 68), (106, 174, 78), (58, 124, 54),
        (228, 196, 132), (168, 118, 68), (104, 68, 38), (168, 228, 248), (88, 100, 124), (32, 24, 48),
    ]
    o_img = Image.new("RGB", (128, 64), TRANS_KEY)
    do = ImageDraw.Draw(o_img)
    do.polygon([(4, 58), (22, 34), (48, 26), (78, 28), (108, 38), (124, 58)], fill=o_pal[9], outline=o_pal[15])
    do.polygon([(8, 56), (26, 36), (50, 29), (76, 31), (104, 40), (118, 56)], fill=o_pal[8])
    do.rectangle([28, 34, 54, 52], fill=o_pal[1], outline=o_pal[15])
    do.rectangle([42, 35, 53, 51], fill=o_pal[2])
    do.rectangle([26, 30, 56, 35], fill=o_pal[6], outline=o_pal[15])
    do.rectangle([35, 22, 47, 30], fill=o_pal[1], outline=o_pal[15])
    do.ellipse([34, 17, 48, 25], fill=o_pal[1], outline=o_pal[15])
    do.ellipse([38, 14, 44, 19], fill=o_pal[7], outline=o_pal[15])
    for wx in (31, 37, 44, 49):
        do.rectangle([wx, 38, wx + 2, 42], fill=o_pal[14])
        do.rectangle([wx, 45, wx + 2, 49], fill=o_pal[14])
    for hx, hy, hw, hh, rc in [(16, 46, 10, 8, 4), (56, 38, 11, 12, 3), (68, 40, 12, 10, 4),
                               (80, 44, 10, 10, 3), (46, 46, 12, 10, 4), (60, 48, 11, 9, 3),
                               (72, 49, 10, 8, 4), (26, 49, 11, 8, 3)]:
        do.rectangle([hx, hy, hx + hw, hy + hh], fill=o_pal[1], outline=o_pal[15])
        do.polygon([(hx - 2, hy + 1), (hx + hw // 2, hy - 5), (hx + hw + 2, hy + 1)], fill=o_pal[rc], outline=o_pal[15])
        do.point([(hx + 3, hy + 3), (hx + hw - 4, hy + 3)], fill=o_pal[14])
    do.polygon([(88, 58), (91, 51), (120, 51), (122, 58)], fill=o_pal[12], outline=o_pal[15])
    do.line([(92, 53), (119, 53)], fill=o_pal[11])
    do.polygon([(92, 51), (105, 24), (118, 51)], fill=o_pal[3], outline=o_pal[15])
    do.polygon([(98, 51), (105, 25), (104, 51)], fill=o_pal[1])
    do.polygon([(108, 51), (105, 25), (113, 51)], fill=o_pal[1])
    do.line([(105, 16), (105, 24)], fill=o_pal[15], width=1)
    do.polygon([(105, 16), (115, 18), (105, 21)], fill=o_pal[7], outline=o_pal[15])
    do.rectangle([6, 56, 36, 59], fill=o_pal[10], outline=o_pal[15])
    do.rectangle([36, 55, 90, 59], fill=o_pal[11], outline=o_pal[15])
    do.rectangle([2, 59, 125, 62], fill=o_pal[13])
    do.line([(6, 59), (120, 59)], fill=o_pal[1])
    _save_sea_pano_pair("orange_sea", o_img, o_pal)

    # --- 3. SYRUP VILLAGE 128x64 PANORAMIC SEA VIEW (Steep Battle Slope + Kaya's Twin-Turret Mansion!) ---
    s_pal = [
        TRANS_KEY, (246, 248, 250), (206, 214, 224), (56, 98, 152), (34, 62, 108),
        (114, 182, 82), (70, 138, 62), (40, 92, 48), (178, 132, 82), (134, 88, 52),
        (86, 54, 34), (232, 202, 140), (248, 210, 78), (168, 228, 248), (112, 124, 144), (32, 24, 48),
    ]
    s_img = Image.new("RGB", (128, 64), TRANS_KEY)
    ds = ImageDraw.Draw(s_img)
    ds.polygon([(4, 58), (14, 30), (38, 20), (64, 16), (92, 20), (114, 30), (124, 58)], fill=s_pal[6], outline=s_pal[15])
    ds.polygon([(16, 32), (40, 22), (64, 18), (88, 22), (108, 32), (104, 44), (20, 44)], fill=s_pal[5])
    ds.rectangle([42, 18, 86, 31], fill=s_pal[1], outline=s_pal[15])
    ds.rectangle([68, 19, 85, 30], fill=s_pal[2])
    ds.polygon([(39, 19), (48, 11), (80, 11), (89, 19)], fill=s_pal[3], outline=s_pal[15])
    ds.polygon([(64, 11), (80, 11), (89, 19), (66, 19)], fill=s_pal[4])
    for tx in (42, 86):
        ds.rectangle([tx - 4, 13, tx + 4, 29], fill=s_pal[1], outline=s_pal[15])
        ds.polygon([(tx - 6, 14), (tx, 4), (tx + 6, 14)], fill=s_pal[3], outline=s_pal[15])
        ds.point([(tx, 3)], fill=s_pal[12])
    for wx in (49, 56, 63, 70, 77):
        ds.rectangle([wx, 22, wx + 3, 27], fill=s_pal[4])
        ds.point([(wx + 1, 24)], fill=s_pal[12])
    for hx, hy in [(18, 34), (28, 37), (94, 35), (104, 38)]:
        ds.rectangle([hx, hy, hx + 9, hy + 7], fill=s_pal[1], outline=s_pal[15])
        ds.polygon([(hx - 1, hy + 1), (hx + 4, hy - 4), (hx + 10, hy + 1)], fill=s_pal[3], outline=s_pal[15])
    ds.polygon([(6, 58), (12, 40), (48, 40), (54, 58)], fill=s_pal[9], outline=s_pal[15])
    ds.polygon([(12, 40), (48, 40), (46, 44), (10, 44)], fill=s_pal[5], outline=s_pal[15])
    for cx_l in (18, 30, 42):
        ds.line([(cx_l, 45), (cx_l - 2, 57)], fill=s_pal[10], width=2)
    ds.polygon([(74, 58), (80, 40), (116, 40), (122, 58)], fill=s_pal[9], outline=s_pal[15])
    ds.polygon([(80, 40), (116, 40), (118, 44), (82, 44)], fill=s_pal[5], outline=s_pal[15])
    for cx_r in (86, 98, 110):
        ds.line([(cx_r, 45), (cx_r + 2, 57)], fill=s_pal[10], width=2)
    ds.polygon([(52, 58), (58, 32), (70, 32), (76, 58)], fill=s_pal[8], outline=s_pal[15])
    for sy in (37, 42, 47, 52):
        hw = 6 + (sy - 32) // 4
        ds.line([(64 - hw, sy), (64 + hw, sy)], fill=s_pal[10])
    ds.polygon([(40, 59), (48, 55), (80, 55), (88, 59)], fill=s_pal[11], outline=s_pal[15])
    ds.ellipse([44, 53, 51, 58], fill=s_pal[14], outline=s_pal[15])
    ds.ellipse([77, 53, 84, 58], fill=s_pal[14], outline=s_pal[15])
    ds.rectangle([2, 59, 125, 62], fill=s_pal[13])
    ds.line([(6, 59), (120, 59)], fill=s_pal[1])
    _save_sea_pano_pair("syrup_sea", s_img, s_pal)

    # --- 4. ARLONG PARK 128x64 PANORAMIC SEA VIEW (5-Tier Teal Pagoda + Unobstructed Shark-Tooth Gate!) ---
    a_pal = [
        TRANS_KEY, (246, 248, 250), (194, 204, 216), (48, 156, 152), (24, 108, 118),
        (112, 212, 194), (208, 62, 56), (248, 208, 72), (106, 176, 74), (56, 122, 52),
        (240, 124, 34), (176, 126, 74), (92, 110, 134), (168, 228, 248), (228, 198, 136), (32, 24, 48),
    ]
    a_img = Image.new("RGB", (128, 64), TRANS_KEY)
    da = ImageDraw.Draw(a_img)
    da.polygon([(4, 58), (18, 42), (48, 38), (112, 38), (124, 58)], fill=a_pal[8], outline=a_pal[15])
    for tx, ty in [(12, 46), (22, 43), (32, 45), (114, 45)]:
        da.ellipse([tx - 6, ty - 5, tx + 6, ty + 4], fill=a_pal[9], outline=a_pal[15])
        da.ellipse([tx - 4, ty - 4, tx + 3, ty + 1], fill=a_pal[8])
        da.point([(tx - 2, ty - 1), (tx + 2, ty - 2), (tx, ty + 1)], fill=a_pal[10])
    for hx, hy in [(12, 51), (24, 50)]:
        da.rectangle([hx, hy, hx + 8, hy + 6], fill=a_pal[11], outline=a_pal[15])
        da.polygon([(hx - 1, hy + 1), (hx + 4, hy - 3), (hx + 9, hy + 1)], fill=a_pal[7], outline=a_pal[15])

    # Monumental 5-Tier Sea-Teal Pagoda rising cleanly behind right courtyard (x=92)
    px_c = 92
    for hw, ty in [(24, 42), (20, 35), (16, 28), (13, 21), (9, 14)]:
        da.rectangle([px_c - hw + 4, ty, px_c + hw - 4, ty + 6], fill=a_pal[1], outline=a_pal[15])
        da.rectangle([px_c + 2, ty + 1, px_c + hw - 5, ty + 5], fill=a_pal[2])
        for wx in range(px_c - hw + 6, px_c + hw - 6, 5):
            da.point([(wx, ty + 3), (wx + 1, ty + 3)], fill=a_pal[7])
            da.line([(wx - 1, ty + 1), (wx - 1, ty + 5)], fill=a_pal[6])
        da.polygon([(px_c - hw - 3, ty + 1), (px_c - hw + 3, ty - 2), (px_c + hw - 3, ty - 2),
                    (px_c + hw + 3, ty + 1), (px_c + hw - 1, ty + 3), (px_c - hw + 1, ty + 3)], fill=a_pal[3], outline=a_pal[15])
        da.line([(px_c - hw + 2, ty - 1), (px_c + hw - 2, ty - 1)], fill=a_pal[5])
        da.line([(px_c, ty - 1), (px_c + hw, ty + 2)], fill=a_pal[4])
    da.polygon([(px_c - 9, 14), (px_c, 6), (px_c + 9, 14)], fill=a_pal[3], outline=a_pal[15])
    da.rectangle([px_c - 1, 4, px_c + 1, 7], fill=a_pal[7], outline=a_pal[15])
    da.line([(px_c, 0), (px_c, 5)], fill=a_pal[15])
    da.polygon([(px_c, 0), (px_c + 11, 2), (px_c + 9, 5), (px_c, 5)], fill=a_pal[6], outline=a_pal[15])
    da.point([(px_c + 4, 2), (px_c + 5, 3)], fill=a_pal[1])

    # White Perimeter Fortress Wall + Unobstructed Iconic Shark-Tooth Gate in foreground (x=46..68)!
    da.rectangle([38, 47, 120, 57], fill=a_pal[1], outline=a_pal[15])
    da.rectangle([39, 52, 119, 56], fill=a_pal[2])
    for ex in (43, 82, 100, 114):
        da.ellipse([ex - 2, 50, ex + 2, 54], fill=a_pal[6], outline=a_pal[15])
    da.rectangle([48, 44, 70, 57], fill=a_pal[1], outline=a_pal[15])
    da.rectangle([52, 48, 66, 57], fill=a_pal[15])
    da.polygon([(47, 46), (59, 40), (71, 46), (69, 49), (59, 45), (49, 49)], fill=a_pal[12], outline=a_pal[15])
    da.polygon([(56, 41), (59, 34), (62, 41)], fill=a_pal[12], outline=a_pal[15])
    da.rectangle([53, 43, 65, 46], fill=a_pal[6], outline=a_pal[15])
    for tx in (53, 57, 61, 64):
        da.polygon([(tx, 47), (tx + 2, 47), (tx + 1, 50)], fill=a_pal[1])
    da.rectangle([4, 57, 123, 59], fill=a_pal[14], outline=a_pal[15])
    da.rectangle([2, 59, 125, 62], fill=a_pal[13])
    da.line([(6, 59), (120, 59)], fill=a_pal[1])
    _save_sea_pano_pair("arlong_sea", a_img, a_pal)

    # --- 5. LOGUETOWN 128x64 PANORAMIC SEA VIEW (Northern Cliffs + Domed Cathedral + Town Hall + Execution Scaffold + Harbor!) ---
    l_pal = [
        TRANS_KEY, (246, 246, 242), (206, 210, 218), (56, 102, 162), (34, 66, 114),
        (212, 82, 52), (154, 46, 38), (248, 208, 72), (104, 174, 78), (58, 122, 56),
        (168, 134, 92), (124, 88, 56), (176, 128, 76), (168, 228, 248), (88, 100, 122), (32, 24, 48),
    ]
    l_img = Image.new("RGB", (128, 64), TRANS_KEY)
    dl = ImageDraw.Draw(l_img)
    # Northern wooded Polestar Island cliff ridge
    dl.polygon([(6, 56), (18, 24), (42, 16), (86, 16), (112, 26), (122, 56)], fill=l_pal[10], outline=l_pal[15])
    dl.polygon([(18, 24), (42, 16), (86, 16), (106, 26), (98, 32), (24, 32)], fill=l_pal[9])
    dl.polygon([(26, 22), (46, 17), (80, 17), (96, 24), (88, 28), (32, 28)], fill=l_pal[8])
    # Grand Blue-Roofed Town / Marine Hall (left-center)
    dl.rectangle([26, 31, 56, 46], fill=l_pal[1], outline=l_pal[15])
    dl.rectangle([42, 32, 55, 45], fill=l_pal[2])
    dl.polygon([(24, 32), (30, 24), (52, 24), (58, 32)], fill=l_pal[3], outline=l_pal[15])
    dl.polygon([(42, 24), (52, 24), (58, 32), (43, 32)], fill=l_pal[4])
    for wx in (30, 36, 44, 50):
        dl.rectangle([wx, 35, wx + 2, 39], fill=l_pal[14])
    # Iconic Terracotta-Domed Cathedral (right-center)
    dl.rectangle([76, 30, 98, 46], fill=l_pal[1], outline=l_pal[15])
    dl.ellipse([78, 16, 96, 34], fill=l_pal[5], outline=l_pal[15])
    dl.arc([82, 17, 94, 32], start=280, end=80, fill=l_pal[6], width=2)
    dl.ellipse([85, 12, 89, 17], fill=l_pal[7], outline=l_pal[15])
    # Gold Roger's Tall Execution Scaffold silhouetted in central plaza!
    dl.rectangle([60, 26, 68, 47], fill=l_pal[11], outline=l_pal[15])
    dl.rectangle([58, 25, 70, 28], fill=l_pal[7], outline=l_pal[15])
    dl.line([(61, 29), (67, 45)], fill=l_pal[15]); dl.line([(67, 29), (61, 45)], fill=l_pal[15])
    # Dense European town houses & harbor warehouses
    for hx, hy, hw, hh, rc in [(14, 44, 11, 10, 3), (26, 45, 11, 9, 5), (38, 46, 12, 9, 3),
                               (52, 47, 10, 8, 5), (68, 46, 12, 9, 3), (82, 45, 11, 10, 5),
                               (95, 44, 12, 10, 3), (107, 46, 10, 8, 5)]:
        dl.rectangle([hx, hy, hx + hw, hy + hh], fill=l_pal[1], outline=l_pal[15])
        dl.polygon([(hx - 1, hy + 1), (hx + hw // 2, hy - 4), (hx + hw + 1, hy + 1)], fill=l_pal[rc], outline=l_pal[15])
        dl.point([(hx + 3, hy + 4), (hx + hw - 4, hy + 4)], fill=l_pal[14])
    # Harbor stone quay + wooden piers + surf foam
    dl.rectangle([8, 54, 120, 58], fill=l_pal[2], outline=l_pal[15])
    dl.rectangle([54, 55, 74, 59], fill=l_pal[12], outline=l_pal[15])
    dl.rectangle([2, 59, 125, 62], fill=l_pal[13])
    dl.line([(6, 59), (120, 59)], fill=l_pal[1])
    _save_sea_pano_pair("loguetown_sea", l_img, l_pal)
    print("[OK]   Generated 5x 128x64 Panoramic Anime Sea Views (baratie/orange/syrup/arlong/loguetown_sea_l + _r)")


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
# SWORD OF MANA GBA 4BPP MULTI-PALETTE ENGINE (8 Banks x 16 Colors = 128 Colors)
# ==============================================================================
def make_mana_foosha_palette():
    """8-bank (128-color) 15-bit GBA-snapped Sword of Mana palette for Foosha Village.
    All RGB channels are multiples of 8 (exact 5-bit GBA hardware precision).
    Bank 0 (  0.. 15): Sunlit meadow grass, clover, mossy boulders & wildflowers
    Bank 1 ( 16.. 31): Animated turquoise ocean (17..22), surf foam (23..24) & wet shore
    Bank 2 ( 32.. 47): Golden beach sand & hand-laid mossy cobblestone plaza
    Bank 3 ( 48.. 63): Weathered oak pier, timber decks & Partys Bar moss-green roof
    Bank 4 ( 64.. 79): Windmill cream stucco, half-timber & terracotta shingle roof
    Bank 5 ( 80.. 95): Stone plinths, iron streetlamps & animated emissive glow (91..94)
    Bank 6 ( 96..111): Painterly layered tree canopies, gnarled bark & foliage shadows
    Bank 7 (112..127): Striped crimson/cream awnings, brass signboard, flowerboxes & crates
    """
    pal = [
        # --- Bank 0 (0..15): Sunlit Meadow Grass, Wildflowers & Wooden Fences ---
        TRANS_KEY,
        (40, 32, 56),    #  1 cool violet-indigo ink
        (48, 88, 64),    #  2 deep pine grass shadow / AO
        (64, 128, 72),   #  3 shaded meadow turf
        (96, 168, 72),   #  4 lush sunlit grass midtone
        (136, 192, 80),  #  5 bright spring grass blade
        (184, 216, 104), #  6 golden-chartreuse sunlit tip
        (72, 112, 88),   #  7 cool cast ground shadow on grass
        (208, 176, 120), #  8 warm dirt/sand edge blend
        (168, 136, 88),  #  9 shaded earth edge blend
        (248, 240, 208), # 10 daisy white petal
        (248, 208, 80),  # 11 buttercup yellow center
        (232, 112, 96),  # 12 coral meadow poppy
        (144, 176, 232), # 13 periwinkle bluebell
        (120, 80, 48),   # 14 fence/post oak shadow
        (176, 128, 72),  # 15 sunlit fence oak top

        # --- Bank 1 (16..31): Animated Turquoise Coast & Wet Beach Edge ---
        TRANS_KEY,
        (24, 72, 136),   # 17 ANIM deep ocean swell
        (32, 104, 168),  # 18 ANIM mid-deep azure
        (40, 136, 192),  # 19 ANIM sunlit sea body
        (64, 176, 216),  # 20 ANIM coastal turquoise wave
        (128, 216, 232), # 21 ANIM shallow aquamarine glint
        (224, 248, 248), # 22 ANIM bright wave sparkle
        (168, 232, 240), # 23 ANIM wet surf foam recess
        (248, 248, 240), # 24 ANIM crisp breaker foam white
        (40, 32, 56),    # 25 deep indigo-violet ink
        (232, 208, 152), # 26 sunlit golden beach sand (exact Bank 2 match!)
        (208, 176, 120), # 27 warm mid beach sand (exact Bank 2 match!)
        (168, 136, 88),  # 28 wet tide-line sand
        (128, 96, 64),   # 29 wet shore shadow / rock base
        (120, 72, 48),   # 30 wet pier piling wood dark
        (160, 104, 64),  # 31 pier wood sunlit side

        # --- Bank 2 (32..47): Golden Beach Sand & Mossy Cobblestone Plaza ---
        TRANS_KEY,
        (40, 32, 56),    # 33 violet-indigo ink
        (96, 88, 104),   # 34 cool lavender-slate mortar & shadow
        (144, 136, 136), # 35 shaded cobblestone
        (184, 176, 160), # 36 mid warm cobblestone
        (216, 208, 184), # 37 sunlit limestone cobble
        (240, 232, 208), # 38 bright cobble top-left bevel
        (96, 168, 72),   # 39 mossy crevice / exact Bank 0 meadow grass
        (136, 192, 80),  # 40 sunlit grass edge blend
        (64, 128, 72),   # 41 shaded grass edge blend
        (168, 128, 80),  # 42 warm shaded beach sand / dirt edge
        (208, 176, 120), # 43 mid beach sand
        (232, 208, 152), # 44 sunlit golden beach sand
        (248, 232, 184), # 45 bright sand dune highlight
        (112, 104, 136), # 46 cool violet cast shadow on cobble
        (248, 208, 80),  # 47 warm stone fleck / fallen petal

        # --- Bank 3 (48..63): Weathered Oak Pier & Partys Bar Moss-Green Roof ---
        TRANS_KEY,
        (40, 32, 56),    # 49 violet-indigo ink
        (80, 48, 40),    # 50 deep oak plank crevice / shadow
        (120, 72, 48),   # 51 weathered pier piling wood
        (160, 104, 64),  # 52 mid honey-oak timber
        (200, 144, 88),  # 53 sunlit warm oak plank
        (232, 184, 120), # 54 bright plank bevel highlight
        (32, 72, 64),    # 55 Partys Bar roof deep pine-teal shadow
        (48, 112, 72),   # 56 Partys Bar shaded forest shingle
        (80, 152, 80),   # 57 Partys Bar sunlit moss-green shingle
        (136, 192, 88),  # 58 Partys Bar warm chartreuse roof rim
        (232, 208, 152), # 59 exact golden beach sand seam match!
        (184, 176, 160), # 60 exact cobblestone seam match!
        (64, 176, 216),  # 61 coastal turquoise water under pier
        (40, 136, 192),  # 62 deeper azure water under pier
        (248, 208, 112), # 63 brass bolt / rope accent

        # --- Bank 4 (64..79): Windmill Cream Stucco, Half-Timber & Terracotta Roof ---
        TRANS_KEY,
        (40, 32, 56),    # 65 violet-indigo ink
        (104, 96, 112),  # 66 cool lilac-grey stucco shadow / AO
        (168, 160, 152), # 67 shaded cream stucco wall
        (216, 208, 184), # 68 sunlit warm cream stucco
        (248, 240, 216), # 69 bright sunlit plaster rim
        (96, 56, 48),    # 70 dark walnut half-timber beam
        (144, 88, 56),   # 71 sunlit timber beam / windmill spar
        (208, 160, 104), # 72 windmill sailcloth / lattice wood light
        (104, 32, 48),   # 73 deep burgundy terracotta shadow
        (160, 56, 56),   # 74 shaded terracotta roof tile
        (208, 88, 64),   # 75 sunlit vermilion-terracotta shingle
        (240, 144, 96),  # 76 warm peach-orange roof ridge rim
        (96, 168, 72),   # 77 exact meadow grass blend at wall base
        (184, 176, 160), # 78 exact cobble ground blend at wall base
        (248, 216, 112), # 79 brass hub / warm door trim

        # --- Bank 5 (80..95): Stone Plinths, Streetlamps & Animated Emissive Glow ---
        TRANS_KEY,
        (40, 32, 56),    # 81 violet-indigo ink & iron lamp post
        (72, 64, 96),    # 82 cool indigo cast shadow / iron mid
        (120, 112, 128), # 83 shaded stone plinth
        (168, 160, 152), # 84 mid stone / shaded stucco
        (216, 208, 184), # 85 sunlit cream stucco / cobble
        (240, 232, 208), # 86 bright limestone highlight
        (96, 56, 48),    # 87 timber window frame dark
        (144, 96, 56),   # 88 timber window frame lit
        (96, 168, 72),   # 89 exact meadow grass base around lamp post
        (184, 176, 160), # 90 exact cobble base around lamp post
        (232, 152, 40),  # 91 ANIM lantern amber halo A
        (248, 192, 64),  # 92 ANIM lantern gold glow B
        (248, 224, 112), # 93 ANIM warm lit window A
        (248, 248, 192), # 94 ANIM bright lantern core B
        (160, 56, 56),   # 95 warm terracotta trim

        # --- Bank 6 (96..111): Sword of Mana Sunlit Yellow-Green Meadow Oaks & Gnarled Bark ---
        TRANS_KEY,
        (16, 56, 72),    #  97 #103848 deep forest-teal outer outline & canopy void
        (24, 104, 88),   #  98 #186858 cool forest-teal shadow crevices
        (56, 160, 80),   #  99 #38A050 shaded emerald leaf body
        (104, 200, 80),  # 100 #68C850 vibrant spring/emerald midtone
        (184, 232, 88),  # 101 #B8E858 warm sunlit yellow-green leaf cluster
        (232, 248, 104), # 102 #E8F868 warm lemon-lime crown highlight dabs
        (48, 24, 32),    # 103 #301820 deep plum-brown bark outline & root fissures
        (80, 40, 48),    # 104 #502830 deep plum-brown bark shadow
        (168, 96, 88),   # 105 #A86058 warm chestnut bark midtone
        (232, 184, 136), # 106 #E8B888 warm ochre sunlit bark ridges & root tops
        (32, 72, 80),    # 107 cool dark-teal/indigo ground AO shadow core
        (56, 112, 80),   # 108 feathered cool ground shadow on meadow grass
        (96, 168, 72),   # 109 exact Foosha meadow grass match (zero halo!)
        (136, 192, 80),  # 110 exact Foosha sunlit grass blade match
        (248, 136, 120), # 111 warm coral meadow blossom accent

        # --- Bank 7 (112..127): Tavern Awnings, Signboards, Flowerboxes & Crates ---
        TRANS_KEY,
        (40, 32, 56),    # 113 violet-indigo ink
        (120, 32, 48),   # 114 crimson awning shadow
        (184, 48, 56),   # 115 crimson awning mid
        (232, 88, 72),   # 116 sunlit crimson awning highlight
        (232, 208, 152), # 117 exact golden sand ground blend!
        (240, 232, 208), # 118 sunlit cream awning stripe
        (120, 72, 40),   # 119 crate / signboard mahogany dark
        (176, 120, 64),  # 120 crate / signboard warm oak
        (232, 184, 80),  # 121 antique brass tavern emblem / rope
        (248, 232, 136), # 122 brass gleam highlight
        (72, 112, 88),   # 123 exact cool ground shadow on grass!
        (96, 168, 72),   # 124 exact meadow grass ground blend!
        (248, 128, 136), # 125 rose-pink flowerbox petals
        (248, 208, 72),  # 126 marigold flowerbox petals
        (184, 176, 160), # 127 exact cobble ground blend!

        # --- Bank 8 (128..143): Foosha Sunlit Golden-Olive Cliffside Oak Sub-Palette (0 Extra Tiles!) ---
        TRANS_KEY,
        (24, 56, 64),    # 129 deep olive-teal outline
        (40, 96, 72),    # 130 shaded olive-teal crevice
        (80, 144, 64),   # 131 rich warm meadow-olive shade
        (128, 192, 64),  # 132 sunlit golden-spring midtone
        (200, 232, 80),  # 133 bright warm chartreuse cluster
        (248, 248, 120), # 134 dazzling warm sunlight crown dab
        (48, 24, 32),    # 135 #301820 deep plum-brown bark outline
        (80, 40, 48),    # 136 #502830 deep plum-brown bark shadow
        (168, 96, 88),   # 137 #A86058 warm chestnut bark mid
        (232, 184, 136), # 138 #E8B888 warm ochre sunlit bark ridge
        (32, 72, 80),    # 139 cool dark-teal ground AO core
        (56, 112, 80),   # 140 feathered cool ground shadow
        (96, 168, 72),   # 141 exact Foosha meadow grass match
        (136, 192, 80),  # 142 exact Foosha sunlit grass match
        (248, 216, 96),  # 143 warm golden blossom accent
    ]
    assert len(pal) == 144
    return pal


def _all_4bpp_flips(tile_4bit):
    """Return all 4 H/V flip variants of an 8x8 4-bit tile."""
    t0 = bytes(tile_4bit)
    th = bytes(tile_4bit[r * 8 + (7 - c)] for r in range(8) for c in range(8))
    tv = bytes(tile_4bit[(7 - r) * 8 + c] for r in range(8) for c in range(8))
    thv = bytes(tile_4bit[(7 - r) * 8 + (7 - c)] for r in range(8) for c in range(8))
    return (t0, th, tv, thv)


def _canonical_4bpp_tile_key(tile_4bit):
    """Canonicalize an 8x8 4-bit tile under H/V flips (mirrors grit -mR4 tile reduction)."""
    return min(_all_4bpp_flips(tile_4bit))


def save_bg_4bpp_multibank(name, rgb_img, palette_rgb, bank_lock_img=None, allow_transparent=False, max_tiles=650):
    """Encode an RGB canvas into a strictly valid GBA 4bpp multi-palette regular_bg (bpp_4_manual).
    - Every non-empty 8x8 tile is strictly encoded into ONE 16-color bank b:
      opaque pixels -> b*16 + local_idx (1..15), transparent pixels -> b*16 (high nibble == b!).
    - Completely empty transparent tiles -> all 0s (bank 0, index 0).
    - Uses exact 8x8 tile memoization so 1536x1536 dual-layer maps encode in <1s.
    """
    num_colors = len(palette_rgb)
    assert num_colors % 16 == 0 and 16 <= num_colors <= 256
    num_banks = num_colors // 16
    for b in range(num_banks):
        assert palette_rgb[b * 16] == TRANS_KEY, f"Bank {b} index 0 must be TRANS_KEY!"

    w, h = rgb_img.size
    assert (w % 8 == 0) and (h % 8 == 0)
    raw_rgb = rgb_img.tobytes()
    raw_lock = bank_lock_img.tobytes() if bank_lock_img is not None else None

    trans_bytes_8 = bytes(TRANS_KEY) * 8
    trans_tile_bytes = trans_bytes_8 * 8
    zero_lock_tile = bytes(64)

    bank_pal = [palette_rgb[b * 16 + 1 : b * 16 + 16] for b in range(num_banks)]
    bank_caches = [{} for _ in range(num_banks)]
    # Exact RGB -> (bank, local_idx) fast hits
    for b in range(num_banks):
        bc = bank_caches[b]
        for k, col in enumerate(bank_pal[b], start=1):
            if col not in bc:
                bc[col] = (k, 0)

    def match_in_bank(b, rgb):
        cache = bank_caches[b]
        res = cache.get(rgb)
        if res is not None:
            return res
        r, g, bl = rgb
        best_k = 1
        best_d = 1 << 30
        for k, (pr, pg, pb) in enumerate(bank_pal[b], start=1):
            dr = r - pr
            dg = g - pg
            db = bl - pb
            d = 2 * dr * dr + 4 * dg * dg + 3 * db * db
            if d < best_d:
                best_d = d
                best_k = k
                if d == 0:
                    break
        res = (best_k, best_d)
        cache[rgb] = res
        return res

    indices = bytearray(w * h)
    unique_4bit = {bytes(64)}
    tile_cache = {}
    row_stride_rgb = w * 3

    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            # Slice 8x8 RGB tile (192 bytes)
            rgb_chunks = []
            off_r = ty * row_stride_rgb + tx * 3
            for _ in range(8):
                rgb_chunks.append(raw_rgb[off_r : off_r + 24])
                off_r += row_stride_rgb
            t_rgb = b"".join(rgb_chunks)

            if allow_transparent and t_rgb == trans_tile_bytes:
                continue

            if raw_lock is not None:
                l_chunks = []
                off_l = ty * w + tx
                for _ in range(8):
                    l_chunks.append(raw_lock[off_l : off_l + 8])
                    off_l += w
                t_lock = b"".join(l_chunks)
            else:
                t_lock = zero_lock_tile

            key = (t_rgb, t_lock)
            cached = tile_cache.get(key)
            if cached is None:
                opaque_pixels = []
                lock_counts = {}
                for i in range(64):
                    p3 = i * 3
                    c = (t_rgb[p3], t_rgb[p3 + 1], t_rgb[p3 + 2])
                    if c != TRANS_KEY:
                        opaque_pixels.append(c)
                    lv = t_lock[i]
                    if lv > 0:
                        lb = lv - 1
                        lock_counts[lb] = lock_counts.get(lb, 0) + 1

                if not opaque_pixels:
                    best_bank = 0
                elif lock_counts:
                    max_lc = max(lock_counts.values())
                    cand_banks = [b for b, cnt in lock_counts.items() if cnt == max_lc]
                    best_bank = cand_banks[0]
                    if len(cand_banks) > 1:
                        best_err = 1 << 60
                        for b in cand_banks:
                            err = sum(match_in_bank(b, c)[1] for c in opaque_pixels)
                            if err < best_err:
                                best_err = err
                                best_bank = b
                else:
                    best_bank = 0
                    best_err = 1 << 60
                    for b in range(num_banks):
                        err = 0
                        for c in opaque_pixels:
                            err += match_in_bank(b, c)[1]
                            if err >= best_err:
                                break
                        if err < best_err:
                            best_err = err
                            best_bank = b
                            if err == 0:
                                break

                base_idx = best_bank * 16
                tile_8 = bytearray(64)
                tile_4 = bytearray(64)
                for i in range(64):
                    p3 = i * 3
                    c = (t_rgb[p3], t_rgb[p3 + 1], t_rgb[p3 + 2])
                    if c == TRANS_KEY:
                        loc = 0 if allow_transparent else 1
                    else:
                        loc = match_in_bank(best_bank, c)[0]
                    tile_8[i] = base_idx + loc
                    tile_4[i] = loc
                cached = bytes(tile_8)
                tile_cache[key] = cached
                unique_4bit.add(_canonical_4bpp_tile_key(tile_4))

            # Blit cached 8x8 tile indices into output buffer
            dst_off = ty * w + tx
            for dy in range(8):
                src_off = dy * 8
                indices[dst_off : dst_off + 8] = cached[src_off : src_off + 8]
                dst_off += w

    # Strict hardware check: verify every 8x8 tile has uniform high nibble (single 4bpp bank)
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            b0 = indices[ty * w + tx] >> 4
            off = ty * w + tx
            for _ in range(8):
                for dx in range(8):
                    assert (indices[off + dx] >> 4) == b0, f"{name}: mixed 4bpp banks at tile ({tx//8},{ty//8})!"
                off += w

    raw_count = len(unique_4bit)
    count = raw_count
    if count > max_tiles:
        # Group tiles strictly by (palette_bank, canonical_shape) so colors NEVER cross banks
        # and H/V flip orientation is preserved 100% intact!
        freq = {}
        sample_4bit = {}
        for ty in range(0, h, 8):
            for tx in range(0, w, 8):
                b0 = indices[ty * w + tx] >> 4
                t4 = bytes(indices[(ty + dy) * w + (tx + dx)] & 0x0F for dy in range(8) for dx in range(8))
                ck = _canonical_4bpp_tile_key(t4)
                bk = (b0, ck)
                freq[bk] = freq.get(bk, 0) + 1
                if bk not in sample_4bit:
                    sample_4bit[bk] = t4

        def tile_score(bk):
            b0, tk = bk
            if tk == bytes(64):
                return 1 << 60
            edges = 0
            for r in range(8):
                for c in range(7):
                    if tk[r * 8 + c] != tk[r * 8 + c + 1]:
                        edges += 1
            for r in range(7):
                for c in range(8):
                    if tk[r * 8 + c] != tk[(r + 1) * 8 + c]:
                        edges += 1
            return freq.get(bk, 1) * (16 + edges * 4)

        all_bks = sorted(freq.keys(), key=tile_score, reverse=True)
        kept_bks = []
        kept_shapes = set()
        for bk in all_bks:
            if bk[1] in kept_shapes or len(kept_shapes) < max_tiles:
                kept_bks.append(bk)
                kept_shapes.add(bk[1])

        kept_by_bank = {}
        for bk in kept_bks:
            b0, ck = bk
            base_c = b0 * 16
            variants = []
            for var in _all_4bpp_flips(sample_4bit[bk]):
                rgb64 = [palette_rgb[base_c + (var[i] & 0x0F)] for i in range(64)]
                variants.append((var, rgb64))
            kept_by_bank.setdefault(b0, []).append(variants)

        remap = {}
        for bk in all_bks:
            b0, ck = bk
            if ck in kept_shapes:
                continue
            base_c = b0 * 16
            t_raw = sample_4bit[bk]
            t_rgb64 = [palette_rgb[base_c + (t_raw[i] & 0x0F)] for i in range(64)]
            candidates = kept_by_bank.get(b0)
            if not candidates:
                continue
            best_var = candidates[0][0][0]
            best_d = 1 << 60
            for variants in candidates:
                for var, kr in variants:
                    dist = 0
                    for i in range(64):
                        c1 = t_rgb64[i]; c2 = kr[i]
                        if c1 == c2:
                            continue
                        if (c1 == TRANS_KEY) != (c2 == TRANS_KEY):
                            dist += 1 << 24
                            continue
                        dr = c1[0] - c2[0]; dg = c1[1] - c2[1]; db = c1[2] - c2[2]
                        dist += 2 * dr * dr + 4 * dg * dg + 3 * db * db
                        if dist >= best_d:
                            break
                    if dist < best_d:
                        best_d = dist
                        best_var = var
                        if dist == 0:
                            break
            remap[bk] = best_var

        if remap:
            for ty in range(0, h, 8):
                for tx in range(0, w, 8):
                    b0 = indices[ty * w + tx] >> 4
                    t4 = bytes(indices[(ty + dy) * w + (tx + dx)] & 0x0F for dy in range(8) for dx in range(8))
                    bk = (b0, _canonical_4bpp_tile_key(t4))
                    if bk in remap:
                        mv = remap[bk]
                        for dy in range(8):
                            for dx in range(8):
                                indices[(ty + dy) * w + (tx + dx)] = (b0 << 4) | (mv[dy * 8 + dx] & 0x0F)
        count = len(kept_shapes)

    bmp_path = os.path.join(OUT_DIR, f"{name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{name}.json")
    write_bmp_8bpp(bmp_path, indices, w, h, palette_rgb)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_4_manual", "colors_count": num_colors}, jf, indent=4)
    print(f"[OK]   bpp_4_manual BG {bmp_path:28s} ({w}x{h}, raw={raw_count:3d} -> {count:3d}/{max_tiles} tiles, {num_colors}c/{num_banks}b)")
    return count


# ==============================================================================
# ISLAND 1: SWORD OF MANA 2.5D FOOSHA VILLAGE (Dual-Layer 4bpp: Ground + Walk-Behind Overhangs!)
# ==============================================================================
def build_iso_foosha(_legacy_iso_pal=None):
    """Build Foosha Village in full Sword of Mana GBA 2.5D multi-palette 4bpp style:
      - bg_foosha.bmp    (Prio 3): Painterly meadow, animated turquoise coast, mossy cobble,
                                   oak pier, building foundations/lower walls, trunks, shadows
      - bg_foosha_fg.bmp (Prio 1): Transparent walk-behind layer (tree canopies, windmill roof &
                                   giant 4-blade vanes, Partys Bar moss roof, awning & signboard,
                                   east fisherman cottage roof & upper glowing lantern heads)
    """
    pal = make_mana_foosha_palette()
    W, H = 512, 512
    ox, oy = 256, 48

    img = Image.new("RGB", (W, H), pal[4])
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 0)
    lock_fg = Image.new("L", (W, H), 0)

    # Hand-crafted 16x16 Sword of Mana Meadow Grass Tile (Bank 0)
    grass_16 = Image.new("RGB", (16, 16), pal[4])
    gp = grass_16.load()
    for x, y in [(1, 2), (2, 1), (9, 10), (10, 9), (13, 3), (5, 13)]:
        gp[x, y] = pal[5]
    for x, y in [(2, 2), (10, 10), (14, 4), (6, 14)]:
        gp[x, y] = pal[3]
    for x, y in [(3, 2), (11, 10)]:
        gp[x, y] = pal[2]
    for x, y in [(0, 1), (8, 9), (12, 2), (4, 12), (7, 5), (15, 12)]:
        gp[x, y] = pal[6]
    for x, y in [(6, 6), (7, 6), (6, 7), (14, 13), (15, 13)]:
        gp[x, y] = pal[3]
    for y in range(0, H, 16):
        for x in range(0, W, 16):
            img.paste(grass_16, (x, y))

    d = ImageDraw.Draw(img)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    coll = Image.new("L", (64, 64), 255)

    # 2. Animated Turquoise Coastline & Sunlit Golden Beach (sweeps seamlessly edge-to-edge u=-10..36!)
    sea_pat = Image.new("RGB", (16, 8), pal[19])
    sp = sea_pat.load()
    for x in range(16):
        sp[x, 0] = pal[18]
        sp[x, 7] = pal[18]
    for x in range(2, 9):
        sp[x, 3] = pal[20]
    for x in range(3, 8):
        sp[x, 2] = pal[21]
    sp[5, 2] = pal[22]
    for x in range(10, 15):
        sp[x, 6] = pal[20]
    sp[12, 5] = pal[21]

    p0 = iso_to_px(-10, 15, ox, oy)
    p1 = iso_to_px(36, 15, ox, oy)
    sea_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sea_mask).polygon([p0, p1, (512, 512), (0, 512), (0, p0[1])], fill=255)

    sm_px = sea_mask.load()
    img_px = img.load()
    lb_px = lock_bg.load()
    sea_px = sea_pat.load()
    for y in range(H):
        for x in range(W):
            if sm_px[x, y]:
                shore_y = p0[1] + ((x - p0[0]) >> 1)
                # Subtle gentle organic wave modulation along surf line (+-1 px)
                wob = ((x >> 4) & 1)
                dist = y - (shore_y + wob)
                if dist < 2:
                    img_px[x, y] = pal[24]
                elif dist < 5:
                    img_px[x, y] = pal[23] if ((x + y) & 1) else pal[24]
                elif dist < 13:
                    img_px[x, y] = pal[21] if (((x >> 2) + y) & 3) == 0 else pal[20]
                elif dist < 26:
                    img_px[x, y] = sea_px[x & 15, y & 7]
                else:
                    c = sea_px[x & 15, y & 7]
                    if c == pal[19]: c = pal[18]
                    elif c == pal[18]: c = pal[17]
                    img_px[x, y] = c
                lb_px[x, y] = 2  # Lock animated water strictly to Bank 1

    # Sunlit Golden Beach Strip spanning full map width (u=-10..36, v=13..15)
    b0 = iso_to_px(-10, 13, ox, oy); b1 = iso_to_px(36, 13, ox, oy)
    b2 = iso_to_px(36, 15, ox, oy);  b3 = iso_to_px(-10, 15, ox, oy)
    beach_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(beach_mask).polygon([b0, b1, b2, b3], fill=255)
    bm_px = beach_mask.load()
    sand_sw = [[pal[44] for _ in range(8)] for _ in range(8)]
    sand_sw[1][2] = pal[45]; sand_sw[1][3] = pal[45]; sand_sw[5][6] = pal[45]
    sand_sw[2][2] = pal[43]; sand_sw[2][3] = pal[43]; sand_sw[6][5] = pal[43]; sand_sw[6][6] = pal[43]
    for y in range(H):
        for x in range(W):
            if bm_px[x, y]:
                shore_y = p0[1] + ((x - p0[0]) >> 1)
                dist_up = shore_y - y
                if dist_up <= 4:
                    img_px[x, y] = pal[28] if dist_up <= 2 else pal[27]
                    lb_px[x, y] = 2
                else:
                    img_px[x, y] = sand_sw[y & 7][x & 7]
    d.line([b0, b1], fill=pal[39], width=3)
    d.line([(b0[0], b0[1] + 2), (b1[0], b1[1] + 2)], fill=pal[42], width=1)

    # 3. Hand-Laid Warm Buff/Ivory Uneven Flagstones + Creeping Moss Tufts (Bank 2 — Zero Graph-Paper Grid!)
    cob_16 = Image.new("RGB", (16, 16), pal[37])
    cp = cob_16.load()
    for x in (1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14):
        cp[x, 0] = pal[34]
    for x in (0, 1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 13, 15):
        cp[x, 8] = pal[34]
    for y in range(1, 8):
        cp[7, y] = pal[34]; cp[15, y] = pal[34]
    for y in range(9, 16):
        cp[3, y] = pal[34]; cp[11, y] = pal[34]
    for rx0, ry0, rx1, ry1, hi in [(0, 1, 6, 7, 38), (8, 1, 14, 7, 37), (4, 9, 10, 15, 38), (12, 9, 15, 15, 37), (0, 9, 2, 15, 37)]:
        for yy in range(ry0, ry1 + 1):
            for xx in range(rx0, rx1 + 1):
                cp[xx, yy] = pal[37 if hi == 38 else 36]
        for xx in range(rx0, rx1):
            cp[xx, ry0] = pal[hi]
        if ry0 + 1 <= ry1:
            cp[rx0, ry0 + 1] = pal[hi]
        for xx in range(rx0 + 1, rx1 + 1):
            cp[xx, ry1] = pal[35]
    cp[7, 0] = pal[39]; cp[8, 0] = pal[40]; cp[3, 8] = pal[39]; cp[11, 8] = pal[41]
    cp[4, 4] = pal[35]; cp[12, 12] = pal[35]
    cob_px = cob_16.load()

    plaza_mask = Image.new("L", (W, H), 0)
    pmd = ImageDraw.Draw(plaza_mask)
    for u in range(2, 15):
        for v in range(4, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v <= 12:
                in_plaza = (5 <= u <= 11 and 5 <= v <= 11) or (7 <= u <= 9 and 11 <= v <= 14)
                if in_plaza:
                    draw_iso_diamond(pmd, cx, cy, 255)
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    pm_px = plaza_mask.load()
    for y in range(H):
        for x in range(W):
            if pm_px[x, y]:
                img_px[x, y] = cob_px[x & 15, y & 15]
                lb_px[x, y] = 3  # Lock plaza stones cleanly to Bank 2

    # Scattered Sword of Mana meadow wildflowers (Bank 0) & mossy stepping stones around outer lawn
    for u in range(0, 18):
        for v in range(1, 13):
            in_plaza = (5 <= u <= 11 and 5 <= v <= 11) or (7 <= u <= 9 and 11 <= v <= 14)
            if not in_plaza:
                cx, cy = iso_to_px(u, v, ox, oy)
                hsh = (u * 13 + v * 7) % 11
                if hsh == 0:
                    d.point([(cx - 3, cy - 1), (cx - 1, cy - 1), (cx - 2, cy - 2), (cx - 2, cy)], fill=pal[10])
                    d.point([(cx - 2, cy - 1)], fill=pal[11])
                    d.point([(cx + 4, cy + 2), (cx + 6, cy + 2), (cx + 5, cy + 1), (cx + 5, cy + 3)], fill=pal[10])
                    d.point([(cx + 5, cy + 2)], fill=pal[11])
                elif hsh == 3:
                    d.rectangle([cx - 2, cy - 1, cx - 1, cy], fill=pal[12])
                    d.point([(cx - 2, cy - 1)], fill=pal[10])
                    d.rectangle([cx + 3, cy + 1, cx + 4, cy + 2], fill=pal[13])
                elif hsh == 6:
                    d.point([(cx, cy), (cx + 2, cy - 1), (cx - 2, cy + 1)], fill=pal[11])

    # Rustic Wooden Pasture Fence along the NW hillside meadow (Bank 0, purely decorative northern edge)
    for fu in range(1, 7):
        fx0, fy0 = iso_to_px(fu, 0.5, ox, oy)
        fx1, fy1 = iso_to_px(fu + 1, 0.5, ox, oy)
        d.line([(fx0, fy0 - 4), (fx1, fy1 - 4)], fill=pal[15], width=2)
        d.line([(fx0, fy0 - 1), (fx1, fy1 - 1)], fill=pal[14], width=2)
        d.rectangle([fx0 - 1, fy0 - 7, fx0 + 1, fy0 + 1], fill=pal[14], outline=pal[1])
        d.point([(fx0, fy0 - 6)], fill=pal[15])

    # 4. Weathered Oak Wooden Harbor Pier (v=14..21, u=7..10 — Bank 3!)
    plank_8 = Image.new("RGB", (8, 8), pal[53])
    pp = plank_8.load()
    for x in range(8):
        pp[x, 0] = pal[50]; pp[x, 4] = pal[50]
        pp[x, 1] = pal[54]; pp[x, 5] = pal[54]
        pp[x, 3] = pal[52]; pp[x, 7] = pal[52]
    pp[1, 2] = pal[50]; pp[5, 6] = pal[50]
    pp[2, 2] = pal[63]; pp[6, 6] = pal[63]
    plk_px = plank_8.load()

    pier_mask = Image.new("L", (W, H), 0)
    pimd = ImageDraw.Draw(pier_mask)
    for v in range(14, 21):
        for u in range(7, 10):
            cx, cy = iso_to_px(u, v, ox, oy)
            if v >= 16:
                for px_off in (-12, 10):
                    d.rectangle([cx + px_off, cy + 2, cx + px_off + 3, cy + 14], fill=pal[51], outline=pal[49])
                    d.line([(cx + px_off + 1, cy + 3), (cx + px_off + 1, cy + 13)], fill=pal[52])
                    d.line([(cx + px_off - 1, cy + 14), (cx + px_off + 4, cy + 14)], fill=pal[61])
                    dl_bg.rectangle([cx + px_off, cy + 2, cx + px_off + 3, cy + 14], fill=4)
            draw_iso_diamond(pimd, cx, cy, 255)
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    pim_px = pier_mask.load()
    for y in range(H):
        for x in range(W):
            if pim_px[x, y]:
                img_px[x, y] = plk_px[x & 7, y & 7]
                lb_px[x, y] = 4  # Lock pier deck strictly to Bank 3 (exact sand/cobble seam colors in slots 59/60!)

    p_w = iso_to_px(7, 21, ox, oy); p_s = iso_to_px(10, 21, ox, oy); p_e = iso_to_px(10, 15, ox, oy)
    d.polygon([p_w, p_s, (p_s[0], p_s[1] + 7), (p_w[0], p_w[1] + 7)], fill=pal[52], outline=pal[49])
    d.polygon([p_s, p_e, (p_e[0], p_e[1] + 7), (p_s[0], p_s[1] + 7)], fill=pal[51], outline=pal[49])
    dl_bg.polygon([p_w, p_s, (p_s[0], p_s[1] + 7), (p_w[0], p_w[1] + 7)], fill=4)
    dl_bg.polygon([p_s, p_e, (p_e[0], p_e[1] + 7), (p_s[0], p_s[1] + 7)], fill=4)
    for bu, bv in [(7, 17), (7, 20), (10, 17), (10, 20)]:
        bx, by = iso_to_px(bu, bv, ox, oy)
        d.rectangle([bx - 3, by - 7, bx + 2, by + 1], fill=pal[52], outline=pal[49])
        d.rectangle([bx - 2, by - 7, bx + 1, by - 5], fill=pal[54])
        d.line([(bx - 2, by - 3), (bx + 1, by - 3)], fill=pal[63])

    f_sil = Image.new("L", (W, H), 0)
    fsd = ImageDraw.Draw(f_sil)

    def draw_mana_window(wx, wy, sx, sy, count, y_off=8):
        for i in range(count):
            t0 = (i + 0.22) / count; t1 = (i + 0.72) / count
            x0 = int(wx + (sx - wx) * t0); y0 = int(wy + (sy - wy) * t0)
            x1 = int(wx + (sx - wx) * t1); y1 = int(wy + (sy - wy) * t1)
            poly = [(x0, y0 - y_off), (x1, y1 - y_off), (x1, y1 - y_off - 9), (x0, y0 - y_off - 9)]
            d.polygon(poly, fill=pal[93], outline=pal[81])
            d.line([(x0 + 2, y0 - y_off - 7), (x1 - 2, y1 - y_off - 7)], fill=pal[94])
            d.line([(x0 + 1, y0 - y_off - 2), (x1 - 1, y1 - y_off - 2)], fill=pal[92])
            mx_w = (x0 + x1) // 2; my_w = (y0 + y1) // 2 - y_off
            d.line([(mx_w, my_w), (mx_w, my_w - 9)], fill=pal[87])
            d.line([(x0 - 1, y0 - y_off + 1), (x1 + 1, y1 - y_off + 1)], fill=pal[88], width=2)
            dl_bg.polygon(poly, fill=6)  # Lock glowing window to Bank 5

    # --------------------------------------------------------------------------
    # 5. HERO LANDMARK 1: FOOSHA WINDMILL TOWER (Base Prio 3, Roof & Giant Vanes Prio 1!)
    # --------------------------------------------------------------------------
    u0, v0, du, dv, h_wall, pitch = 3, 3, 3, 2, 42, 18
    nx, ny = iso_to_px(u0, v0, ox, oy)
    ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
    wx, wy = iso_to_px(u0, v0 + dv, ox, oy)

    d.polygon([(ex, ey), (ex + 20, ey + 10), (sx + 20, sy + 10), (sx, sy)], fill=pal[46])
    d.polygon([(wx, wy), (sx, sy), (sx, sy - h_wall), (wx, wy - h_wall)], fill=pal[68], outline=pal[65])
    d.polygon([(sx, sy), (ex, ey), (ex, ey - h_wall), (sx, sy - h_wall)], fill=pal[67], outline=pal[65])
    d.polygon([(wx, wy), (sx, sy), (sx, sy - 5), (wx, wy - 5)], fill=pal[66], outline=pal[65])
    d.polygon([(sx, sy), (ex, ey), (ex, ey - 5), (sx, sy - 5)], fill=pal[66], outline=pal[65])
    for bx0, by0 in [(wx + 1, wy), (sx, sy), (ex - 1, ey)]:
        d.line([(bx0, by0 - 5), (bx0, by0 - h_wall + 1)], fill=pal[70], width=2)
    d.line([(wx + 1, wy - 16), (sx - 1, sy - 16)], fill=pal[70], width=2)
    d.line([(sx + 1, sy - 16), (ex - 1, ey - 16)], fill=pal[70], width=2)
    d.line([(wx + 3, wy - 6), (wx + 3, wy - h_wall + 2)], fill=pal[69])
    dmx, dmy = (sx + ex) // 2, (sy + ey) // 2
    d.polygon([(dmx - 5, dmy + 1), (dmx + 5, dmy - 4), (dmx + 5, dmy - 17), (dmx - 5, dmy - 12)], fill=pal[71], outline=pal[65])
    d.point([(dmx + 2, dmy - 8)], fill=pal[79])
    draw_mana_window(wx, wy, sx, sy, 2, y_off=8)

    mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_wall - pitch
    mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_wall - pitch
    dfg.polygon([(nx, ny - h_wall - 1), (ex + 2, ey - h_wall), (mx1, my1), (mx0, my0)], fill=pal[75], outline=pal[65])
    dfg.polygon([(wx - 2, wy - h_wall + 2), (sx, sy - h_wall + 2), (mx1, my1), (mx0, my0)], fill=pal[74], outline=pal[65])
    dfg.polygon([(sx, sy - h_wall + 2), (ex + 2, ey - h_wall), (mx1, my1)], fill=pal[73], outline=pal[65])
    dfg.line([(mx0, my0 + 1), (mx1, my1 + 1)], fill=pal[76], width=2)
    dfg.line([(nx, ny - h_wall), (mx0, my0)], fill=pal[76], width=1)
    for frac in (0.30, 0.58, 0.82):
        p0x = int(mx0 + (wx - mx0) * frac); p0y = int(my0 + (wy - h_wall - my0) * frac)
        p1x = int(mx1 + (sx - mx1) * frac); p1y = int(my1 + (sy - h_wall - my1) * frac)
        dfg.line([(p0x, p0y), (p1x, p1y)], fill=pal[73], width=1)
        b0x = int(mx0 + (nx - mx0) * frac); b0y = int(my0 + (ny - h_wall - my0) * frac)
        b1x = int(mx1 + (ex - mx1) * frac); b1y = int(my1 + (ey - h_wall - my1) * frac)
        dfg.line([(b0x, b0y), (b1x, b1y)], fill=pal[74], width=1)
    chx = (mx0 + mx1) // 2 + 6; chy = (my0 + my1) // 2 + 2
    dfg.rectangle([chx - 4, chy - 10, chx + 3, chy + 1], fill=pal[74], outline=pal[65])
    dfg.rectangle([chx - 5, chy - 12, chx + 4, chy - 9], fill=pal[75], outline=pal[65])
    wcx, wcy = (wx + sx) // 2 - 4, (wy + sy) // 2 - 28
    for rdx, rdy in [(-22, -16), (22, 16), (18, -18), (-18, 18)]:
        px_n = -rdy // 5; py_n = rdx // 5
        s0 = (wcx + rdx // 4, wcy + rdy // 4)
        s1 = (wcx + rdx, wcy + rdy)
        s2 = (s1[0] + px_n, s1[1] + py_n)
        s3 = (s0[0] + px_n, s0[1] + py_n)
        dfg.polygon([s0, s1, s2, s3], fill=pal[72], outline=pal[65])
        dfg.line([s0, s3], fill=pal[69])
        dfg.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[65], width=4)
        dfg.line([(wcx, wcy), (wcx + rdx, wcy + rdy)], fill=pal[71], width=2)
    dfg.ellipse([wcx - 5, wcy - 5, wcx + 5, wcy + 5], fill=pal[75], outline=pal[65])
    dfg.ellipse([wcx - 2, wcy - 2, wcx + 2, wcy + 2], fill=pal[79])
    dl_fg.rectangle([nx - 42, my0 - 24, ex + 26, sy - 6], fill=5)
    mark_iso_prism_solid_px(fsd, u0, v0, du, dv, 10, ox, oy, roof_pitch=0, top_margin=0)

    # --------------------------------------------------------------------------
    # 6. HERO LANDMARK 2: PARTYS BAR (Makino's Tavern — Base Prio 3, Moss Roof + Awning Prio 1!)
    # --------------------------------------------------------------------------
    pu0, pv0, pdu, pdv, ph_w, p_pitch = 8, 2, 3, 2, 36, 18
    pnx, pny = iso_to_px(pu0, pv0, ox, oy)
    pex, pey = iso_to_px(pu0 + pdu, pv0, ox, oy)
    psx, psy = iso_to_px(pu0 + pdu, pv0 + pdv, ox, oy)
    pwx, pwy = iso_to_px(pu0, pv0 + pdv, ox, oy)

    d.polygon([(pex, pey), (pex + 18, pey + 9), (psx + 18, psy + 9), (psx, psy)], fill=pal[46])
    d.polygon([(pwx, pwy), (psx, psy), (psx, psy - ph_w), (pwx, pwy - ph_w)], fill=pal[68], outline=pal[65])
    d.polygon([(psx, psy), (pex, pey), (pex, pey - ph_w), (psx, psy - ph_w)], fill=pal[67], outline=pal[65])
    d.polygon([(pwx, pwy), (psx, psy), (psx, psy - 4), (pwx, pwy - 4)], fill=pal[66], outline=pal[65])
    d.polygon([(psx, psy), (pex, pey), (pex, pey - 4), (psx, psy - 4)], fill=pal[66], outline=pal[65])
    for bx0, by0 in [(pwx + 1, pwy), (psx, psy), (pex - 1, pey)]:
        d.line([(bx0, by0 - 4), (bx0, by0 - ph_w + 1)], fill=pal[70], width=2)
    tmx, tmy = (pwx + psx) // 2, (pwy + psy) // 2
    d.polygon([(tmx - 8, tmy - 4), (tmx + 6, tmy + 3), (tmx + 6, tmy - 11), (tmx - 8, tmy - 18)], fill=pal[71], outline=pal[65])
    d.line([(tmx - 1, tmy - 1), (tmx - 1, tmy - 14)], fill=pal[65], width=1)
    d.point([(tmx - 3, tmy - 7), (tmx + 1, tmy - 5)], fill=pal[79])
    draw_mana_window(psx, psy, pex, pey, 2, y_off=7)
    d.rectangle([pwx + 5, pwy - 5, pwx + 14, pwy - 1], fill=pal[119], outline=pal[113])
    d.rectangle([pwx + 6, pwy - 8, pwx + 13, pwy - 5], fill=pal[124])
    d.point([(pwx + 7, pwy - 7), (pwx + 11, pwy - 7)], fill=pal[125])
    d.point([(pwx + 9, pwy - 6)], fill=pal[126])

    pmx0, pmy0 = (pnx + pwx) // 2, (pny + pwy) // 2 - ph_w - p_pitch
    pmx1, pmy1 = (pex + psx) // 2, (pey + psy) // 2 - ph_w - p_pitch
    dfg.polygon([(pnx, pny - ph_w - 1), (pex + 2, pey - ph_w), (pmx1, pmy1), (pmx0, pmy0)], fill=pal[57], outline=pal[49])
    dfg.polygon([(pwx - 2, pwy - ph_w + 2), (psx, psy - ph_w + 2), (pmx1, pmy1), (pmx0, pmy0)], fill=pal[56], outline=pal[49])
    dfg.polygon([(psx, psy - ph_w + 2), (pex + 2, pey - ph_w), (pmx1, pmy1)], fill=pal[55], outline=pal[49])
    dfg.line([(pmx0, pmy0 + 1), (pmx1, pmy1 + 1)], fill=pal[58], width=2)
    dfg.line([(pnx, pny - ph_w), (pmx0, pmy0)], fill=pal[58], width=1)
    for frac in (0.30, 0.58, 0.82):
        a0x = int(pmx0 + (pwx - pmx0) * frac); a0y = int(pmy0 + (pwy - ph_w - pmy0) * frac)
        a1x = int(pmx1 + (psx - pmx1) * frac); a1y = int(pmy1 + (psy - ph_w - pmy1) * frac)
        dfg.line([(a0x, a0y), (a1x, a1y)], fill=pal[55], width=1)
    dl_fg.polygon([(pnx - 4, pmy0 - 4), (pex + 6, pey - ph_w + 4), (psx + 2, psy - ph_w + 4), (pwx - 6, pwy - ph_w + 4)], fill=4)

    for i in range(6):
        t0 = i / 6.0; t1 = (i + 1) / 6.0
        ax0 = int(pwx + (psx - pwx) * t0); ay0 = int(pwy + (psy - pwy) * t0) - 16
        ax1 = int(pwx + (psx - pwx) * t1); ay1 = int(pwy + (psy - pwy) * t1) - 16
        poly = [(ax0, ay0), (ax1, ay1), (ax1 - 5, ay1 + 7), (ax0 - 5, ay0 + 7)]
        dfg.polygon(poly, fill=pal[115] if (i % 2 == 0) else pal[118], outline=pal[113])
        if i % 2 == 0:
            dfg.line([(ax0 + 1, ay0 + 1), (ax1 - 1, ay1 + 1)], fill=pal[116])
        dl_fg.polygon(poly, fill=8)
    dfg.line([(psx, psy - 20), (psx + 10, psy - 24)], fill=pal[113], width=2)
    dfg.rectangle([psx + 3, psy - 22, psx + 12, psy - 13], fill=pal[119], outline=pal[113])
    dfg.rectangle([psx + 5, psy - 20, psx + 10, psy - 15], fill=pal[121])
    dfg.point([(psx + 6, psy - 19)], fill=pal[122])
    dl_fg.rectangle([psx, psy - 25, psx + 13, psy - 12], fill=8)
    mark_iso_prism_solid_px(fsd, pu0, pv0, pdu, pdv, 10, ox, oy, roof_pitch=0, top_margin=0)

    # --------------------------------------------------------------------------
    # 7. COZY EAST VILLAGE FISHERMAN'S COTTAGE (u=12..14, v=6..8 — Walk-Behind Roof!)
    # --------------------------------------------------------------------------
    cu0, cv0, cdu, cdv, ch_w, c_pitch = 12, 6, 2, 2, 34, 16
    cnx, cny = iso_to_px(cu0, cv0, ox, oy)
    cex, cey = iso_to_px(cu0 + cdu, cv0, ox, oy)
    csx, csy = iso_to_px(cu0 + cdu, cv0 + cdv, ox, oy)
    cwx, cwy = iso_to_px(cu0, cv0 + cdv, ox, oy)
    d.polygon([(cex, cey), (cex + 16, cey + 8), (csx + 16, csy + 8), (csx, csy)], fill=pal[7])
    d.polygon([(cwx, cwy), (csx, csy), (csx, csy - ch_w), (cwx, cwy - ch_w)], fill=pal[68], outline=pal[65])
    d.polygon([(csx, csy), (cex, cey), (cex, cey - ch_w), (csx, csy - ch_w)], fill=pal[67], outline=pal[65])
    d.polygon([(cwx, cwy), (csx, csy), (csx, csy - 4), (cwx, cwy - 4)], fill=pal[66], outline=pal[65])
    d.polygon([(csx, csy), (cex, cey), (cex, cey - 4), (csx, csy - 4)], fill=pal[66], outline=pal[65])
    for bx0, by0 in [(cwx + 1, cwy), (csx, csy), (cex - 1, cey)]:
        d.line([(bx0, by0 - 4), (bx0, by0 - ch_w + 1)], fill=pal[70], width=2)
    cmx_d, cmy_d = (cwx + csx) // 2, (cwy + csy) // 2
    d.polygon([(cmx_d - 5, cmy_d - 2), (cmx_d + 4, cmy_d + 2), (cmx_d + 4, cmy_d - 11), (cmx_d - 5, cmy_d - 15)], fill=pal[71], outline=pal[65])
    draw_mana_window(csx, csy, cex, cey, 1, y_off=6)
    # Cross-gabled NE-SW terracotta roof + stone chimney + flowerbox + ivy + firewood so every house is distinct!
    # Timber gable trim & warm sunlit eaves on front-left & right walls
    d.line([(cwx + 1, cwy - 4), (cwx + 1, cwy - ch_w + 1)], fill=pal[70], width=2)
    d.line([(csx, csy - 4), (csx, csy - ch_w + 1)], fill=pal[70], width=2)
    d.line([(cex - 1, cey - 4), (cex - 1, cey - ch_w + 1)], fill=pal[70], width=2)
    cmx0, cmy0, cmx1, cmy1 = _mana_draw_scalloped_roof_fg(
        dfg, dl_fg, cnx, cny, cex, cey, csx, csy, cwx, cwy, ch_w, c_pitch, pal,
        roof_bank=4, ridge_dir="ne_sw", roof_style="shingle"
    )
    _mana_attach_exterior_props(
        d, dfg, dl_bg, dl_fg, cwx, cwy, csx, csy, cex, cey, cmx0, cmy0, cmx1, cmy1, pal,
        extras=("chimney", "smoke", "flowerbox", "ivy", "firewood")
    )
    mark_iso_prism_solid_px(fsd, cu0, cv0, cdu, cdv, 8, ox, oy, roof_pitch=0, top_margin=0)

    # --------------------------------------------------------------------------
    # 8. DOCKSIDE CRATES, BARRELS & ANIMATED IRON STREETLAMPS (Zero Halo!)
    # --------------------------------------------------------------------------
    def draw_mana_crates(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 6, cy - 1, cx + 14, cy + 6], fill=pal[123])
        d.rectangle([cx - 9, cy - 10, cx, cy + 2], fill=pal[120], outline=pal[113])
        d.line([(cx - 8, cy - 9), (cx - 1, cy - 9)], fill=pal[121])
        d.line([(cx - 9, cy - 10), (cx, cy + 2)], fill=pal[119])
        d.ellipse([cx, cy - 8, cx + 9, cy + 3], fill=pal[119], outline=pal[113])
        d.ellipse([cx + 1, cy - 8, cx + 8, cy - 4], fill=pal[120], outline=pal[113])
        d.line([(cx + 1, cy - 2), (cx + 8, cy - 2)], fill=pal[121])
        # Do NOT force dl_bg box lock: Bank 7 already has exact grass(124), sand(117), cobble(127), shadow(123)!
        fsd.rectangle([cx - 9, cy - 8, cx + 9, cy + 4], fill=255)

    def draw_mana_lamp(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 4, cy - 1, cx + 8, cy + 4], fill=pal[82])
        d.rectangle([cx - 2, cy - 12, cx + 2, cy + 1], fill=pal[81])
        d.line([(cx - 1, cy - 11), (cx - 1, cy)], fill=pal[82])
        dfg.rectangle([cx - 1, cy - 22, cx + 1, cy - 11], fill=pal[81])
        dfg.polygon([(cx - 5, cy - 25), (cx, cy - 29), (cx + 5, cy - 25)], fill=pal[81])
        dfg.rectangle([cx - 4, cy - 25, cx + 4, cy - 18], fill=pal[92], outline=pal[81])
        dfg.rectangle([cx - 2, cy - 24, cx + 2, cy - 20], fill=pal[94])
        dfg.point([(cx - 3, cy - 20), (cx + 3, cy - 20)], fill=pal[91])
        dl_fg.rectangle([cx - 6, cy - 30, cx + 6, cy - 11], fill=6)
        fsd.rectangle([cx - 4, cy - 3, cx + 4, cy + 3], fill=255)

    draw_mana_crates(12, 9)
    draw_mana_crates(5, 13)
    draw_mana_lamp(6, 11)
    draw_mana_lamp(10, 11)

    # --------------------------------------------------------------------------
    # 9. SWORD OF MANA MODULAR MEADOW OAKS, HERO CLIFFSIDE OAKS & LEAFY SHRUBS!
    #    16x16 meadow-phase aligned -> massive 4bpp tile deduplication + H-flip reuse!
    # --------------------------------------------------------------------------
    # (u, v, kind, bank_idx, flip_x, blossoms)
    foosha_trees = [
        (0,  3, "hero_oak", 6, False, False),  # NW ancient meadow hero oak
        (7,  0, "oak",      8, True,  False),  # Northern sunlit golden-olive oak
        (13, 2, "hero_oak", 8, True,  False),  # NE cliffside gnarled hero oak
        (1,  6, "oak",      6, False, False),  # West lane oak
        (15, 4, "oak",      6, True,  False),  # East ridge oak
        (1,  9, "oak",      8, True,  False),  # SW cliffside golden-olive oak
        (16, 8, "oak",      6, False, False),  # Far-east hillside oak
        (1, 12, "oak",      6, False, False),  # Beachfront bluff oak
        (15,11, "oak",      8, True,  False),  # SE cliffside golden-olive oak
        (12,12, "oak",      6, True,  False),  # East beach edge oak
    ]
    for tu, tv, kind, b_idx, flp, bl in sorted(foosha_trees, key=lambda t: (t[0] + t[1], t[0])):
        stamp_mana_foliage(
            img, fg, lock_bg, lock_fg, fsd, tu, tv, pal, ox, oy,
            kind=kind, bank_idx=b_idx, flip_x=flp, fruit=bl, snap_x=16, snap_y=16
        )

    for idx_b, (bu, bv) in enumerate([(2, 7), (12, 4), (4, 12), (11, 12)]):
        mana_bush(img, lock_bg, fsd, bu, bv, pal, ox, oy, bank_idx=(6 if idx_b % 2 == 0 else 8),
                  flip_x=(idx_b % 2 == 1), blossoms=True, snap_x=16, snap_y=16)

    sil_64 = downsample_solid_mask(f_sil, 64, 64, threshold=12)
    cpx = coll.load(); spx = sil_64.load()
    for yy in range(64):
        for xx in range(64):
            if spx[xx, yy] > 0:
                cpx[xx, yy] = 255

    save_bg_4bpp_multibank("bg_foosha", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=490)
    save_bg_4bpp_multibank("bg_foosha_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=490)

    rows = pack_coll_64(coll)
    verify_bfs_walkability("Foosha Village", rows, 64, -16, -78, [
        ("Makino", 48, -78), ("Woop Slap", -32, -102), ("Dadan", 0, -38), ("Harbor Pier", -150, 2)
    ])
    return rows


# ==============================================================================
# SWORD OF MANA DUAL-LAYER 4BPP ISLAND LIBRARY (Used by Shells, Orange, Syrup, Baratie, Arlong!)
#   Unified Animated Slots across ALL 6 Islands (shared with animate_mana_island_palette):
#     Bank 1 (17..22): Animated Turquoise Ocean / Pool Wave Shimmer
#     Bank 1 (23..24): Animated Shoreline Surf Foam Toggle
#     Bank 5 (91..94): Animated Emissive Lantern & Lit Window Glow
# ==============================================================================
def make_mana_island_palette(theme):
    """Build a tailored 9-bank (144-color) 15-bit GBA-snapped Sword of Mana palette per island."""
    if theme == "whisky":
        # Dedicated Whisky Peak Desert Canyon + Cactus Mountain 9-Bank Palette (144 colors)
        bank0 = [
            TRANS_KEY,
            (40, 32, 48),    #  1 deep plum-umber ink
            (120, 88, 56),   #  2 shaded canyon ochre
            (160, 120, 72),  #  3 warm desert earth
            (200, 160, 104), #  4 sunlit desert sand-scrub mid
            (224, 192, 136), #  5 pale sunlit desert sand
            (248, 224, 168), #  6 bright sand highlight
            (128, 104, 88),  #  7 cool desert cast shadow
            (184, 144, 88),  #  8 sandstone rim
            (136, 96, 56),   #  9 dark sandstone ledge
            (88, 128, 64),   # 10 desert scrub tuft mid
            (128, 168, 80),  # 11 desert scrub tuft lit
            (216, 104, 64),  # 12 desert terracotta pot
            (248, 208, 96),  # 13 warm lantern reflection
            (112, 72, 48),   # 14 timber post dark
            (168, 120, 72),  # 15 timber post lit
        ]
        bank1 = [
            TRANS_KEY,
            (24, 72, 136),   # 17 ANIM deep Grand Line sea
            (32, 104, 168),  # 18 ANIM mid-deep azure
            (40, 136, 192),  # 19 ANIM sunlit canal body
            (64, 176, 216),  # 20 ANIM coastal turquoise wave
            (128, 216, 232), # 21 ANIM shallow aquamarine glint
            (224, 248, 248), # 22 ANIM bright wave sparkle
            (168, 232, 240), # 23 ANIM wet surf foam recess
            (248, 248, 240), # 24 ANIM crisp breaker foam white
            (40, 32, 48),    # 25 ink outline
            (232, 192, 128), # 26 sunlit sandstone cliff highlight
            (192, 144, 88),  # 27 warm sandstone cliff face
            (152, 104, 64),  # 28 shaded canyon cliff face
            (104, 64, 48),   # 29 deep sandstone cliff crevice
            (144, 96, 56),   # 30 wooden jetty piling
            (240, 224, 192), # 31 pale adobe quay stone
        ]
        bank2 = [
            TRANS_KEY,
            (40, 32, 48),    # 33 ink
            (128, 104, 88),  # 34 sandstone paver mortar
            (168, 144, 112), # 35 shaded desert paver
            (208, 184, 144), # 36 mid sunlit desert plaza stone
            (232, 208, 168), # 37 bright sandstone flagstone
            (248, 232, 200), # 38 top-left sunlit stone bevel
            (160, 120, 72),  # 39 warm earth blend
            (200, 160, 104), # 40 sunlit dirt blend
            (120, 88, 56),   # 41 shaded earth blend
            (168, 120, 72),  # 42 warm desert sand shade
            (208, 168, 112), # 43 mid warm desert sand
            (232, 200, 144), # 44 sunlit golden beach sand
            (248, 224, 176), # 45 bright sand highlight
            (120, 104, 112), # 46 cool desert cast shadow
            (240, 232, 216), # 47 adobe plaster blend
        ]
        bank3 = [
            TRANS_KEY,
            (40, 32, 48),    # 49 ink
            (72, 48, 40),    # 50 deep plank seam
            (112, 72, 48),   # 51 weathered dock piling / bridge dark
            (152, 104, 64),  # 52 mid weathered canyon timber
            (192, 144, 88),  # 53 sunlit bridge / jetty plank
            (224, 184, 120), # 54 bright plank highlight
            (32, 88, 96),    # 55 desert teal accent shadow (BW Hideout)
            (48, 128, 136),  # 56 desert teal accent mid
            (80, 168, 168),  # 57 sunlit teal fabric / parapet trim
            (136, 208, 200), # 58 pale aqua trim highlight
            (232, 200, 144), # 59 exact beach sand seam
            (208, 184, 144), # 60 exact plaza stone seam
            (64, 176, 216),  # 61 canal turquoise under jetty
            (232, 224, 208), # 62 sun-bleached stucco trim
            (248, 208, 96),  # 63 brass bolt / rope highlight
        ]
        bank4 = [
            TRANS_KEY,
            (40, 32, 48),    # 65 ink
            (128, 112, 104), # 66 shaded adobe plinth / AO
            (192, 176, 152), # 67 shaded warm tan adobe wall
            (232, 216, 192), # 68 sunlit cream adobe wall
            (248, 240, 224), # 69 bright sun-bleached adobe rim
            (112, 72, 48),   # 70 wooden ladder / beam dark
            (160, 104, 64),  # 71 warm wooden door / pergola beam
            (208, 160, 104), # 72 sunlit sandstone terrace
            (128, 56, 48),   # 73 terracotta desert roof shadow
            (176, 88, 56),   # 74 terracotta mid
            (216, 128, 72),  # 75 sunlit ochre-terracotta terrace
            (240, 176, 112), # 76 warm terracotta rim
            (208, 168, 112), # 77 exact desert sand base blend
            (208, 184, 144), # 78 exact plaza stone blend
            (248, 208, 96),  # 79 brass lantern / door trim
        ]
        bank5 = [
            TRANS_KEY,
            (40, 32, 48),    # 81 ink & iron lamp post
            (88, 72, 88),    # 82 cool cast shadow / iron mid
            (144, 128, 112), # 83 stone plinth
            (192, 176, 152), # 84 exact shaded adobe wall
            (232, 216, 192), # 85 exact sunlit adobe wall
            (248, 240, 224), # 86 bright adobe highlight
            (104, 64, 48),   # 87 timber window frame dark
            (152, 104, 64),  # 88 timber window frame lit
            (208, 168, 112), # 89 exact sand base around lamp
            (208, 184, 144), # 90 exact plaza base around lamp
            (232, 152, 40),  # 91 ANIM lantern amber halo A
            (248, 192, 64),  # 92 ANIM lantern gold glow B
            (248, 224, 112), # 93 ANIM warm lit window A
            (248, 248, 192), # 94 ANIM bright lantern core B
            (184, 72, 56),   # 95 terracotta accent
        ]
        # Bank 6 (96..111): Authentic Whisky Peak Ribbed Cactus Rock Mountains + Gravestone Needles!
        bank6 = [
            TRANS_KEY,
            (24, 48, 40),    #  97 deep cactus rib crevice & ink outline
            (40, 88, 56),    #  98 shaded olive-forest cactus lower slope
            (64, 120, 72),   #  99 mid muted dusty cactus green
            (96, 152, 88),   # 100 sunlit sage cactus rock dome
            (136, 184, 104), # 101 warm upper-left sunlit cactus rib
            (176, 208, 128), # 102 pale misty crown highlight
            (120, 112, 104), # 103 gravestone dark shadow / rocky base
            (176, 168, 152), # 104 gravestone mid stone
            (224, 216, 200), # 105 gravestone sunlit face
            (248, 248, 240), # 106 gravestone bright rim / canyon mist highlight
            (88, 80, 72),    # 107 deep mountain ground shadow core
            (144, 120, 88),  # 108 feathered shadow on desert sand
            (208, 168, 112), # 109 exact desert sand base match
            (192, 144, 88),  # 110 exact sandstone cliff base match
            (216, 232, 224), # 111 soft canyon mist haze
        ]
        # Bank 7 (112..127): Desert Market Awnings, Crates, Barrels, Rowboats & Watchtowers
        bank7 = [
            TRANS_KEY,
            (40, 32, 48),    # 113 ink
            (128, 40, 48),   # 114 crimson awning shade
            (184, 64, 56),   # 115 crimson awning mid
            (232, 104, 72),  # 116 sunlit terracotta-crimson awning
            (176, 168, 152), # 117 shaded cream fabric
            (248, 240, 224), # 118 sunlit cream awning stripe
            (112, 64, 40),   # 119 barrel / boat dark oak
            (168, 112, 64),  # 120 barrel / boat warm oak
            (224, 176, 72),  # 121 golden ochre awning / rope
            (248, 224, 128), # 122 bright gold highlight
            (128, 104, 88),  # 123 desert ground shadow
            (208, 168, 112), # 124 exact desert sand blend
            (128, 72, 120),  # 125 Baroque Works dusty violet awning!
            (176, 112, 160), # 126 Baroque Works sunlit violet trim
            (208, 184, 144), # 127 exact plaza stone blend
        ]
        # Bank 8 (128..143): Desert Coastal Palms & Saguaro Cacti (exact foliage slot map!)
        bank8 = [
            TRANS_KEY,
            (24, 48, 40),    # 129 deep cactus/palm outline
            (40, 88, 56),    # 130 shaded palm frond
            (64, 128, 72),   # 131 mid desert palm green
            (96, 160, 80),   # 132 sunlit palm green
            (144, 192, 96),  # 133 bright frond spine
            (192, 216, 120), # 134 sunlit frond tip
            (48, 32, 32),    # 135 palm trunk outline
            (96, 64, 48),    # 136 palm trunk shade
            (152, 104, 64),  # 137 palm trunk mid
            (200, 152, 96),  # 138 palm trunk lit
            (120, 96, 72),   # 139 desert palm shadow core
            (168, 136, 96),  # 140 feathered sand shadow
            (232, 200, 144), # 141 exact golden beach sand match
            (208, 168, 112), # 142 exact desert sand match
            (248, 208, 88),  # 143 desert blossom
        ]
        pal = bank0 + bank1 + bank2 + bank3 + bank4 + bank5 + bank6 + bank7 + bank8
        assert len(pal) == 144
        return pal

    if theme == "alabasta":
        # Dedicated Alabasta Kingdom Desert 9-Bank Palette (144 colors)
        bank0 = [
            TRANS_KEY,
            (48, 32, 48),    (160, 104, 56),  (200, 144, 80),  (224, 176, 104),
            (240, 208, 136), (248, 232, 176), (152, 112, 88),  (184, 128, 72),
            (128, 80, 48),   (64, 128, 64),   (104, 168, 80),  (208, 64, 56),
            (248, 200, 72),  (112, 72, 48),   (168, 120, 72),
        ]
        bank1 = [
            TRANS_KEY,
            (24, 72, 136),   (32, 104, 168),  (40, 136, 192),  (56, 176, 216),
            (120, 216, 232), (224, 248, 248), (168, 232, 240), (248, 248, 240),
            (48, 32, 48),    (232, 192, 128), (192, 136, 80),  (144, 96, 56),
            (96, 56, 40),    (128, 80, 48),   (240, 224, 192),
        ]
        bank2 = [
            TRANS_KEY,
            (48, 32, 48),    (136, 112, 96),  (184, 152, 120), (216, 192, 152),
            (240, 216, 176), (248, 240, 208), (224, 176, 104), (240, 208, 136),
            (160, 104, 56),  (40, 144, 184),  (80, 192, 224),  (160, 224, 240),
            (248, 248, 240), (136, 104, 96),  (200, 152, 96),
        ]
        bank3 = [
            TRANS_KEY,
            (48, 32, 48),    (72, 48, 40),    (112, 72, 48),   (152, 104, 64),
            (192, 144, 88),  (232, 192, 128), (24, 72, 120),   (40, 112, 168),
            (64, 160, 208),  (144, 216, 240), (224, 176, 104), (216, 192, 152),
            (56, 176, 216),  (248, 240, 224), (248, 200, 64),
        ]
        bank4 = [
            TRANS_KEY,
            (48, 32, 48),    (144, 120, 104), (200, 176, 144), (232, 216, 184),
            (248, 240, 216), (104, 64, 48),   (152, 96, 56),   (208, 168, 112),
            (128, 48, 40),   (184, 80, 48),   (224, 120, 64),  (248, 176, 104),
            (224, 176, 104), (216, 192, 152), (248, 208, 72),
        ]
        bank5 = [
            TRANS_KEY,
            (48, 32, 48),    (96, 80, 88),    (152, 128, 112), (200, 176, 144),
            (232, 216, 184), (248, 240, 216), (104, 64, 48),   (152, 104, 64),
            (224, 176, 104), (216, 192, 152), (232, 144, 32),  (248, 192, 56),
            (248, 224, 112), (248, 248, 192), (192, 48, 48),
        ]
        bank6 = [
            TRANS_KEY,
            (48, 32, 48),    (120, 80, 32),   (176, 120, 40),  (224, 168, 48),
            (248, 216, 88),  (248, 248, 176), (168, 144, 120), (216, 200, 176),
            (240, 232, 216), (248, 248, 240), (144, 104, 72),  (184, 136, 88),
            (224, 176, 104), (40, 136, 176),  (192, 48, 56),
        ]
        bank7 = [
            TRANS_KEY,
            (48, 32, 48),    (128, 32, 48),   (192, 48, 56),   (232, 96, 72),
            (184, 168, 144), (248, 240, 224), (112, 64, 40),   (168, 112, 64),
            (232, 184, 56),  (248, 224, 128), (152, 112, 88),  (224, 176, 104),
            (104, 48, 136),  (160, 88, 184),  (216, 192, 152),
        ]
        bank8 = [
            TRANS_KEY,
            (24, 48, 40),    (32, 88, 56),    (56, 136, 64),   (96, 176, 72),
            (152, 208, 88),  (208, 232, 112), (56, 32, 32),    (104, 64, 48),
            (152, 104, 64),  (200, 152, 96),  (144, 104, 72),  (184, 144, 96),
            (224, 176, 104), (216, 192, 152), (232, 144, 48),
        ]
        pal = bank0 + bank1 + bank2 + bank3 + bank4 + bank5 + bank6 + bank7 + bank8
        assert len(pal) == 144
        return pal

    if theme == "drum":
        # Dedicated Drum Island Winter 9-Bank Palette (144 colors)
        bank0 = [
            TRANS_KEY,
            (32, 40, 72),    (112, 152, 200), (152, 192, 232), (192, 224, 248),
            (224, 240, 248), (248, 248, 248), (128, 160, 208), (136, 176, 216),
            (96, 128, 168),  (248, 168, 200), (248, 216, 232), (40, 96, 88),
            (72, 136, 112),  (96, 64, 48),    (144, 104, 72),
        ]
        bank1 = [
            TRANS_KEY,
            (16, 48, 104),   (24, 80, 144),   (40, 112, 176),  (64, 152, 208),
            (136, 208, 240), (232, 248, 248), (168, 224, 248), (248, 248, 248),
            (32, 40, 72),    (200, 224, 240), (136, 168, 200), (88, 120, 160),
            (56, 80, 120),   (104, 72, 48),   (232, 240, 248),
        ]
        bank2 = [
            TRANS_KEY,
            (32, 40, 72),    (96, 120, 152),  (136, 160, 192), (176, 192, 216),
            (216, 224, 240), (248, 248, 248), (192, 224, 248), (224, 240, 248),
            (152, 192, 232), (112, 168, 216), (144, 200, 232), (184, 224, 248),
            (232, 248, 248), (112, 136, 184), (160, 216, 240),
        ]
        bank3 = [
            TRANS_KEY,
            (32, 40, 72),    (64, 48, 48),    (104, 72, 56),   (144, 104, 72),
            (184, 144, 104), (232, 240, 248), (32, 80, 104),   (48, 120, 144),
            (80, 160, 176),  (240, 248, 248), (192, 224, 248), (176, 192, 216),
            (64, 152, 208),  (248, 248, 248), (240, 192, 72),
        ]
        bank4 = [
            TRANS_KEY,
            (32, 40, 72),    (112, 120, 152), (184, 184, 192), (232, 232, 232),
            (248, 248, 248), (96, 56, 48),    (144, 88, 56),   (192, 152, 112),
            (112, 32, 48),   (168, 48, 56),   (216, 72, 64),   (240, 248, 248),
            (192, 224, 248), (176, 192, 216), (248, 208, 88),
        ]
        bank5 = [
            TRANS_KEY,
            (32, 40, 72),    (88, 104, 136),  (136, 144, 176), (184, 184, 192),
            (232, 232, 232), (248, 248, 248), (96, 56, 48),    (144, 96, 56),
            (192, 224, 248), (176, 192, 216), (232, 144, 40),  (248, 192, 64),
            (248, 224, 112), (248, 248, 192), (184, 56, 56),
        ]
        bank6 = [
            TRANS_KEY,
            (32, 40, 72),    (72, 96, 136),   (112, 136, 176), (152, 176, 208),
            (192, 216, 232), (224, 240, 248), (248, 248, 248), (168, 48, 56),
            (72, 120, 168),  (248, 160, 192), (96, 120, 160),  (144, 176, 216),
            (192, 224, 248), (152, 192, 232), (248, 216, 104),
        ]
        bank7 = [
            TRANS_KEY,
            (32, 40, 72),    (120, 32, 48),   (184, 48, 56),   (232, 88, 72),
            (176, 200, 224), (248, 248, 248), (104, 64, 40),   (160, 104, 64),
            (224, 176, 56),  (248, 224, 128), (128, 160, 208), (192, 224, 248),
            (248, 152, 184), (248, 208, 224), (176, 192, 216),
        ]
        bank8 = [
            TRANS_KEY,
            (24, 40, 64),    (24, 72, 72),    (40, 104, 88),   (64, 144, 104),
            (160, 208, 232), (248, 248, 248), (48, 32, 32),    (80, 48, 40),
            (128, 80, 56),   (168, 120, 88),  (112, 144, 192), (152, 184, 224),
            (192, 224, 248), (152, 192, 232), (248, 168, 192),
        ]
        pal = bank0 + bank1 + bank2 + bank3 + bank4 + bank5 + bank6 + bank7 + bank8
        assert len(pal) == 144
        return pal

    if theme == "little_garden":
        # Dedicated Little Garden Prehistoric Jungle + Twin Dino Skeletons + Twin Volcanoes 9-Bank Palette
        bank0 = [
            TRANS_KEY,
            (24, 32, 48),    #  1 deep jungle-indigo ink
            (32, 72, 48),    #  2 deep mossy jungle turf shadow
            (48, 112, 56),   #  3 shaded prehistoric fern turf
            (72, 152, 64),   #  4 lush sunlit jungle grass midtone
            (112, 184, 72),  #  5 bright spring-fern blade
            (168, 216, 88),  #  6 warm sunlit leaf-tip highlight
            (48, 88, 72),    #  7 cool cast ground shadow on jungle grass
            (168, 128, 80),  #  8 warm mud/soil edge blend
            (120, 88, 56),   #  9 shaded mud edge blend
            (248, 232, 192), # 10 tropical white orchid petal
            (248, 192, 64),  # 11 golden jungle blossom
            (232, 88, 72),   # 12 crimson prehistoric hibiscus
            (136, 176, 232), # 13 blue jungle bellflower
            (112, 72, 40),   # 14 fallen log dark bark
            (168, 112, 64),  # 15 fallen log sunlit bark
        ]
        bank1 = [
            TRANS_KEY,
            (24, 72, 136),   # 17 ANIM deep Grand Line sea
            (32, 104, 168),  # 18 ANIM mid-deep azure
            (40, 136, 192),  # 19 ANIM sunlit river / bay body
            (64, 176, 216),  # 20 ANIM coastal turquoise wave
            (128, 216, 232), # 21 ANIM shallow aquamarine glint
            (224, 248, 248), # 22 ANIM bright wave sparkle
            (168, 232, 240), # 23 ANIM wet surf foam recess
            (248, 248, 240), # 24 ANIM crisp breaker foam white
            (32, 24, 48),    # 25 ink outline
            (192, 152, 104), # 26 sunlit coastal sandstone cliff
            (152, 112, 72),  # 27 warm coastal cliff face
            (112, 80, 56),   # 28 shaded cliff face
            (72, 48, 40),    # 29 deep cliff crevice
            (136, 88, 48),   # 30 wooden dock piling
            (224, 216, 192), # 31 pale river stone
        ]
        bank2 = [
            TRANS_KEY,
            (32, 24, 48),    # 33 ink
            (88, 72, 64),    # 34 volcanic basalt crack / duel ground scar
            (120, 96, 80),   # 35 shaded volcanic earth / duel arena
            (152, 120, 88),  # 36 mid beaten jungle trail
            (184, 144, 96),  # 37 sunlit packed earth trail
            (216, 176, 120), # 38 warm pebble / trail highlight
            (72, 152, 64),   # 39 exact jungle grass blend
            (112, 184, 72),  # 40 sunlit grass edge blend
            (48, 112, 56),   # 41 shaded grass edge blend
            (168, 136, 88),  # 42 warm beach sand shade
            (208, 176, 120), # 43 mid beach sand
            (232, 208, 152), # 44 sunlit golden beach sand
            (248, 232, 184), # 45 bright sand highlight
            (72, 64, 88),    # 46 cool cast shadow on earth/sand
            (208, 200, 184), # 47 ancient stone ruin blend
        ]
        bank3 = [
            TRANS_KEY,
            (32, 24, 48),    # 49 ink
            (72, 48, 40),    # 50 deep plank / timber seam
            (112, 72, 48),   # 51 weathered bridge / raft timber dark
            (152, 104, 64),  # 52 mid bridge / dock timber
            (192, 144, 88),  # 53 sunlit bridge / jetty plank
            (224, 184, 120), # 54 bright plank highlight
            (64, 56, 72),    # 55 volcanic basalt rock shadow (Twin Volcanoes!)
            (96, 80, 96),    # 56 volcanic basalt rock mid
            (136, 112, 120), # 57 sunlit volcanic ridge
            (232, 96, 48),   # 58 glowing volcanic magma / lava vent!
            (232, 208, 152), # 59 exact beach sand seam
            (184, 144, 96),  # 60 exact dirt trail seam
            (64, 176, 216),  # 61 turquoise river water under bridge
            (216, 208, 192), # 62 bone / stone accent
            (248, 200, 72),  # 63 golden magma spark / brass trim
        ]
        # Bank 4 (64..79): Colossal Prehistoric Dinosaur Skeletons & Ancient Stone Ruins!
        bank4 = [
            TRANS_KEY,
            (32, 24, 48),    # 65 ink outline
            (120, 112, 112), # 66 deep bone socket / moss-stone shadow
            (168, 160, 152), # 67 shaded fossil bone / ruin stone
            (216, 208, 192), # 68 sunlit fossil ivory bone
            (248, 248, 232), # 69 bright sun-bleached skull/rib highlight
            (96, 64, 48),    # 70 timber ruin beam dark
            (144, 96, 64),   # 71 timber ruin beam lit
            (192, 168, 136), # 72 warm fossil patina
            (56, 112, 64),   # 73 creeping ruin vine shadow
            (88, 152, 72),   # 74 creeping ruin vine mid
            (136, 192, 88),  # 75 creeping ruin vine sunlit
            (184, 224, 112), # 76 vine highlight
            (72, 152, 64),   # 77 exact jungle grass blend
            (184, 144, 96),  # 78 exact earth trail blend
            (248, 208, 88),  # 79 ancient golden idol / relic glint
        ]
        # Bank 5 (80..95): Giant Campfires, Torches & Emissive Fire Glow (Animated 91..94!)
        bank5 = [
            TRANS_KEY,
            (32, 24, 48),    # 81 ink
            (64, 56, 72),    # 82 charred firepit stone / ash
            (112, 104, 112), # 83 fire-ring stone mid
            (168, 160, 152), # 84 fire-ring stone lit
            (216, 208, 192), # 85 bone/stone highlight
            (248, 240, 224), # 86 bright highlight
            (96, 48, 32),    # 87 campfire log dark
            (152, 80, 48),   # 88 campfire log ember-lit
            (72, 152, 64),   # 89 exact jungle grass blend
            (184, 144, 96),  # 90 exact earth trail blend
            (224, 96, 40),   # 91 ANIM campfire crimson-orange flame A
            (248, 168, 48),  # 92 ANIM campfire golden flame B
            (248, 216, 96),  # 93 ANIM warm firelight core A
            (248, 248, 184), # 94 ANIM bright flame tip B
            (184, 48, 48),   # 95 deep ember red
        ]
        # Bank 6 (96..111): Deep Prehistoric Jungle Canopy Oaks & Giant Fern Palms (exact foliage slot map!)
        bank6 = [
            TRANS_KEY,
            (16, 40, 56),    #  97 deep jungle-indigo outer outline
            (24, 80, 64),    #  98 cool deep jungle-teal shadow pocket
            (40, 128, 64),   #  99 shaded prehistoric emerald leaf body
            (72, 168, 64),   # 100 rich jungle midtone
            (136, 208, 72),  # 101 warm sunlit upper-left jungle cluster
            (200, 240, 96),  # 102 bright sunlit crown dab
            (48, 24, 32),    # 103 deep plum-brown bark outline
            (80, 40, 48),    # 104 deep plum-brown bark shadow
            (152, 88, 72),   # 105 warm mahogany bark mid
            (216, 160, 112), # 106 sunlit bark ridge
            (24, 56, 64),    # 107 cool dark-teal ground AO core
            (48, 96, 64),    # 108 feathered cool ground shadow on jungle grass
            (72, 152, 64),   # 109 exact Little Garden jungle grass match
            (184, 144, 96),  # 110 exact Little Garden earth trail match
            (240, 96, 72),   # 111 exotic jungle fruit / blossom
        ]
        # Bank 7 (112..127): Giants' Weapons (Elbaf Broadsword & Battle Axe), Mr. 3 Wax Shelter & Dino Meat!
        bank7 = [
            TRANS_KEY,
            (32, 24, 48),    # 113 ink
            (96, 104, 128),  # 114 tempered giant steel blade shadow
            (152, 168, 192), # 115 tempered giant steel blade mid
            (216, 224, 240), # 116 sunlit steel edge gleam
            (216, 208, 192), # 117 Mr. 3 candle-wax wall shade
            (248, 248, 232), # 118 Mr. 3 candle-wax sunlit dome
            (112, 64, 40),   # 119 giant weapon haft / timber dark
            (168, 112, 64),  # 120 giant weapon haft / timber lit
            (216, 168, 56),  # 121 antique brass crossguard / shield boss
            (248, 224, 112), # 122 bright gold gleam
            (56, 88, 72),    # 123 cool ground shadow
            (72, 152, 64),   # 124 exact jungle grass blend
            (192, 64, 56),   # 125 giant roasted Sea King / dino meat & Viking shield
            (240, 128, 64),  # 126 seared meat highlight
            (184, 144, 96),  # 127 exact earth trail blend
        ]
        # Bank 8 (128..143): Tropical Coastal Palms & Sunlit Lime Jungle Trees (exact foliage slot map!)
        bank8 = [
            TRANS_KEY,
            (16, 48, 56),    # 129 deep jungle-teal outline
            (24, 96, 72),    # 130 shaded palm frond
            (56, 152, 72),   # 131 mid tropical palm green
            (96, 192, 72),   # 132 sunlit tropical palm green
            (160, 224, 80),  # 133 bright frond spine
            (216, 248, 104), # 134 sunlit frond tip
            (48, 32, 32),    # 135 palm trunk outline
            (96, 64, 48),    # 136 palm trunk shade
            (152, 104, 64),  # 137 palm trunk mid
            (200, 152, 96),  # 138 palm trunk lit
            (32, 64, 64),    # 139 jungle palm shadow core
            (56, 104, 64),   # 140 feathered grass shadow
            (72, 152, 64),   # 141 exact jungle grass match
            (232, 208, 152), # 142 exact golden beach sand match
            (248, 208, 72),  # 143 golden tropical flower
        ]
        pal = bank0 + bank1 + bank2 + bank3 + bank4 + bank5 + bank6 + bank7 + bank8
        assert len(pal) == 144
        return pal

    # Bank 0 (0..15): Lush Meadow / Tropical Island Grass & Wildflowers
    if theme == "arlong":
        bank0 = [
            TRANS_KEY,
            (32, 32, 48),    #  1 violet-indigo ink
            (40, 88, 56),    #  2 deep tropical grass shadow
            (56, 128, 64),   #  3 shaded tropical turf
            (88, 168, 64),   #  4 sunlit tropical grass mid
            (128, 192, 72),  #  5 bright spring blade
            (184, 216, 96),  #  6 golden-chartreuse tip
            (64, 112, 80),   #  7 cool ground shadow on grass
            (208, 168, 112), #  8 warm dirt edge blend
            (168, 128, 80),  #  9 shaded dirt edge blend
            (248, 240, 208), # 10 white blossom
            (248, 176, 48),  # 11 citrus gold accent
            (240, 112, 32),  # 12 fallen tangerine accent
            (144, 184, 232), # 13 periwinkle flower
            (120, 80, 48),   # 14 wood fence dark
            (176, 128, 72),  # 15 wood fence lit
        ]
    else:
        bank0 = [
            TRANS_KEY,
            (40, 32, 56),    #  1 cool violet-indigo ink
            (48, 88, 64),    #  2 deep pine grass shadow / AO
            (64, 128, 72),   #  3 shaded meadow turf
            (96, 168, 72),   #  4 lush sunlit grass midtone
            (136, 192, 80),  #  5 bright spring grass blade
            (184, 216, 104), #  6 golden-chartreuse sunlit tip
            (72, 112, 88),   #  7 cool cast ground shadow on grass
            (208, 176, 120), #  8 warm dirt/sand edge blend
            (168, 136, 88),  #  9 shaded earth edge blend
            (248, 240, 208), # 10 daisy white petal
            (248, 208, 80),  # 11 buttercup yellow
            (232, 112, 96),  # 12 coral poppy
            (144, 176, 232), # 13 periwinkle bluebell
            (120, 80, 48),   # 14 oak fence dark
            (176, 128, 72),  # 15 oak fence sunlit
        ]

    # Bank 1 (16..31): IDENTICAL Animated Ocean (17..22) + Foam (23..24) + Coastal Cliff/Sand/Pilings
    bank1 = [
        TRANS_KEY,
        (24, 72, 136),   # 17 ANIM deep ocean swell
        (32, 104, 168),  # 18 ANIM mid-deep azure
        (40, 136, 192),  # 19 ANIM sunlit sea body
        (64, 176, 216),  # 20 ANIM coastal turquoise wave / pool water
        (128, 216, 232), # 21 ANIM shallow aquamarine glint
        (224, 248, 248), # 22 ANIM bright wave sparkle
        (168, 232, 240), # 23 ANIM wet surf foam recess
        (248, 248, 240), # 24 ANIM crisp breaker foam white
        (40, 32, 56),    # 25 ink outline
        (184, 48, 56) if theme == "baratie" else (232, 208, 152), # 26 Baratie crimson hull stripe / golden sand
        (208, 176, 120), # 27 warm mid sand / cliff face
        (168, 136, 88),  # 28 shaded earth cliff / wet sand
        (120, 80, 56),   # 29 deep coastal cliff shadow / piling dark
        (160, 104, 64),  # 30 oak piling / hull timber
        (216, 224, 232), # 31 marble pool coping / Baratie white hull stripe
    ]

    # Bank 2 (32..47): Secondary Ground (Cobble/Sand/Dirt/Slate)
    if theme == "arlong":
        bank2 = [
            TRANS_KEY,
            (32, 32, 48),    # 33 ink
            (56, 64, 88),    # 34 wet slate deep seam
            (88, 104, 128),  # 35 shaded Arlong wet slate
            (120, 136, 160), # 36 mid Arlong wet slate
            (152, 168, 192), # 37 sunlit slate highlight
            (192, 208, 224), # 38 bright slate top bevel
            (88, 168, 64),   # 39 exact tropical grass blend
            (128, 192, 72),  # 40 sunlit grass edge
            (56, 128, 64),   # 41 shaded grass edge
            (152, 112, 72),  # 42 Cocoyashi dirt road shade
            (192, 152, 96),  # 43 Cocoyashi packed earth road
            (232, 208, 152), # 44 sunlit golden beach sand
            (248, 232, 184), # 45 bright sand highlight
            (64, 72, 104),   # 46 cool cast shadow on slate
            (216, 224, 232), # 47 white marble coping blend
        ]
    elif theme == "baratie":
        bank2 = [
            TRANS_KEY,
            (40, 32, 56),    # 33 ink
            (120, 128, 152), # 34 marble mortar / cool shadow
            (168, 184, 200), # 35 shaded dining marble
            (208, 216, 224), # 36 mid dining marble
            (232, 240, 240), # 37 sunlit pearl marble
            (248, 248, 240), # 38 bright marble sheen
            (160, 104, 64),  # 39 exact teak plank blend
            (200, 144, 88),  # 40 sunlit teak plank blend
            (120, 72, 48),   # 41 shaded teak plank blend
            (128, 48, 48),   # 42 crimson hull stripe shade
            (208, 72, 64),   # 43 crimson hull stripe lit
            (224, 176, 48),  # 44 polished brass deck inlay
            (248, 232, 120), # 45 bright brass gleam
            (96, 104, 136),  # 46 cool cast shadow on marble
            (64, 176, 216),  # 47 coastal water rim blend
        ]
    else:
        # Shells Town, Orange Town, Syrup Village: Mossy Cobble + Golden Sand + Packed Dirt
        bank2 = [
            TRANS_KEY,
            (40, 32, 56),    # 33 violet-indigo ink
            (96, 88, 104),   # 34 cool lavender-slate mortar
            (144, 136, 136), # 35 shaded cobblestone
            (184, 176, 160), # 36 mid warm cobblestone
            (216, 208, 184), # 37 sunlit limestone cobble
            (240, 232, 208), # 38 bright cobble top-left bevel
            (96, 168, 72),   # 39 exact meadow grass / moss fleck
            (136, 192, 80),  # 40 sunlit grass edge blend
            (64, 128, 72),   # 41 shaded grass edge blend
            (160, 120, 72),  # 42 warm earth / dirt road shade
            (200, 160, 104), # 43 mid packed dirt / sand
            (232, 208, 152), # 44 sunlit golden beach sand
            (248, 232, 184), # 45 bright sand highlight
            (104, 96, 136),  # 46 cool violet cast shadow on cobble/sand
            (216, 224, 232), # 47 limestone marble edge blend
        ]

    # Bank 3 (48..63): Weathered Oak Deck/Pier + Biome Accent Roof/Architecture A (Blue/Teal!)
    if theme in ("shells", "syrup", "loguetown"):
        roof_a = [(32, 56, 104), (56, 96, 152), (88, 144, 200), (144, 200, 232)]  # Marine / Manor Slate-Blue!
    else:
        roof_a = [(16, 64, 80), (32, 112, 128), (56, 160, 160), (120, 216, 200)]  # Sea-Teal (Orange Hall, Baratie, Arlong Pagoda)!
    seam_3_a = (208, 216, 224) if theme == "baratie" else (232, 208, 152)
    seam_3_b = (120, 136, 160) if theme == "arlong" else (184, 176, 160)
    bank3 = [
        TRANS_KEY,
        (40, 32, 56),    # 49 ink
        (80, 48, 40),    # 50 deep oak plank crevice / dark hull
        (120, 72, 48),   # 51 weathered piling / dark oak
        (160, 104, 64),  # 52 mid honey-oak timber
        (200, 144, 88),  # 53 sunlit oak plank
        (232, 184, 120), # 54 bright plank bevel
        roof_a[0],       # 55 Accent Roof/Tower A shadow
        roof_a[1],       # 56 Accent Roof/Tower A mid
        roof_a[2],       # 57 Accent Roof/Tower A sunlit
        roof_a[3],       # 58 Accent Roof/Tower A rim highlight
        seam_3_a,        # 59 exact sand/marble seam
        seam_3_b,        # 60 exact cobble/slate seam
        (64, 176, 216),  # 61 coastal turquoise water under pier
        (216, 224, 232), # 62 white limestone/marble trim (Shells Towers / Arlong Pagoda!)
        (248, 208, 96),  # 63 brass bolt / gold finial
    ]

    # Bank 4 (64..79): Cream Stucco / White Marble / Brick Walls + Primary Roof B
    if theme == "orange":
        roof_b = [(104, 40, 40), (176, 72, 40), (224, 112, 48), (248, 168, 80)]   # Terracotta Orange Shingles!
        wall_lit, wall_mid, wall_rim = (216, 184, 152), (168, 128, 104), (240, 224, 200)  # Warm Mediterranean Brick/Stucco
    elif theme == "syrup":
        roof_b = [(32, 56, 96), (56, 96, 144), (88, 136, 184), (144, 192, 224)]   # European Slate-Blue Roof!
        wall_lit, wall_mid, wall_rim = (224, 232, 240), (176, 184, 200), (248, 248, 240)  # Crisp White Manor Limestone
    elif theme == "arlong":
        roof_b = [(104, 72, 48), (152, 112, 64), (200, 160, 80), (240, 216, 128)] # Cocoyashi Golden Straw Thatch!
        wall_lit, wall_mid, wall_rim = (216, 224, 232), (168, 184, 200), (248, 248, 240)  # Arlong Fortress White Stone
    else:
        # Shells Town & Baratie: Crimson Shingles + Crisp Cream/White Limestone
        roof_b = [(96, 24, 48), (160, 48, 56), (216, 72, 64), (248, 136, 96)]
        wall_lit, wall_mid, wall_rim = (224, 224, 216), (176, 184, 192), (248, 248, 240)

    seam_4_a = (88, 168, 64) if theme == "arlong" else (96, 168, 72)
    seam_4_b = (120, 136, 160) if theme == "arlong" else (184, 176, 160)
    bank4 = [
        TRANS_KEY,
        (40, 32, 56),    # 65 ink
        (112, 112, 136), # 66 cool plinth / stucco AO shadow
        wall_mid,        # 67 shaded wall / marble
        wall_lit,        # 68 sunlit wall / marble
        wall_rim,        # 69 bright sunlit wall rim
        (96, 56, 48),    # 70 dark timber framing / door shadow
        (144, 88, 56),   # 71 sunlit timber / oak door
        (192, 144, 88),  # 72 light timber / sandstone accent
        roof_b[0],       # 73 Primary Roof B shadow
        roof_b[1],       # 74 Primary Roof B mid
        roof_b[2],       # 75 Primary Roof B sunlit
        roof_b[3],       # 76 Primary Roof B ridge rim
        seam_4_a,        # 77 exact grass blend
        seam_4_b,        # 78 exact cobble/slate blend
        (248, 208, 88),  # 79 brass doorknob / gold trim
    ]

    # Bank 5 (80..95): Stone Plinths, Iron Streetlamps & IDENTICAL Animated Emissive Glow (91..94)
    seam_5_a = (88, 168, 64) if theme == "arlong" else ((160, 104, 64) if theme == "baratie" else (96, 168, 72))
    seam_5_b = (120, 136, 160) if theme == "arlong" else ((208, 216, 224) if theme == "baratie" else (184, 176, 160))
    b5_wmid = (32, 112, 128) if theme == "baratie" else wall_mid
    b5_wlit = (56, 160, 160) if theme == "baratie" else wall_lit
    bank5 = [
        TRANS_KEY,
        (40, 32, 56),    # 81 ink & iron lamp post
        (72, 64, 96),    # 82 cool indigo cast shadow / iron mid
        (120, 120, 136), # 83 shaded stone plinth
        b5_wmid,         # 84 exact theme shaded wall (zero halo around glowing windows!)
        b5_wlit,         # 85 exact theme sunlit wall (zero halo around glowing windows!)
        (248, 240, 224), # 86 bright limestone highlight
        (96, 56, 48),    # 87 timber window frame dark
        (144, 96, 56),   # 88 timber window frame lit
        seam_5_a,        # 89 exact grass/plank base around lamp
        seam_5_b,        # 90 exact cobble/slate/marble base around lamp
        (232, 152, 40),  # 91 ANIM lantern amber halo A
        (248, 192, 64),  # 92 ANIM lantern gold glow B
        (248, 224, 112), # 93 ANIM warm lit window A
        (248, 248, 192), # 94 ANIM bright lantern core B
        (184, 56, 56),   # 95 crimson accent (lacquer / Marine / Baratie trim)
    ]

    # Bank 6 (96..111): Primary Sword of Mana Hue-Shifted Foliage + Gnarled Bark + Ground AO Shadow
    # Shared exact slot map (1..6=Foliage, 7..10=Bark/Planter, 11..12=Ground AO, 13..14=Terrain Blend, 15=Accent)
    if theme == "arlong":
        # High-contrast Twilight Emerald & Deep Teal Tropical Broadleaf/Palms
        bank6 = [
            TRANS_KEY,
            (16, 40, 64),    #  97 deep twilight indigo-teal outline
            (16, 80, 88),    #  98 deep tropical teal shadow pocket
            (32, 136, 96),   #  99 twilight emerald-teal shaded leaf
            (64, 184, 96),   # 100 vibrant tropical emerald midtone
            (144, 224, 96),  # 101 bright sunlit lime-emerald cluster
            (224, 248, 112), # 102 warm lemon-lime crown highlight dab
            (48, 24, 32),    # 103 #301820 deep plum-brown bark outline
            (80, 40, 48),    # 104 #502830 deep plum-brown bark shadow
            (168, 96, 88),   # 105 #A86058 warm chestnut bark mid
            (232, 184, 136), # 106 #E8B888 warm ochre sunlit bark ridge
            (24, 64, 72),    # 107 cool dark-teal ground AO core
            (48, 104, 72),   # 108 feathered cool ground shadow
            (88, 168, 64),   # 109 exact Arlong tropical grass match
            (232, 208, 152), # 110 exact Arlong golden sand match (beach palms!)
            (240, 112, 24),  # 111 glowing Cocoyashi citrus tangerine!
        ]
    elif theme == "baratie":
        # Lush Tropical Potted Deck Palms (Terracotta & Antique-Brass Planter on Teak Deck!)
        bank6 = [
            TRANS_KEY,
            (16, 56, 72),    #  97 #103848 deep forest-teal outline
            (24, 104, 88),   #  98 #186858 deep teal frond shadow
            (56, 160, 80),   #  99 #38A050 shaded emerald palm blade
            (104, 200, 80),  # 100 #68C850 vibrant emerald palm mid
            (184, 232, 88),  # 101 #B8E858 sunlit spring-lime spine
            (232, 248, 104), # 102 #E8F868 warm lemon-lime frond highlight
            (48, 24, 32),    # 103 #301820 planter dark outline & soil
            (104, 48, 48),   # 104 terracotta planter shaded side
            (176, 88, 64),   # 105 terracotta planter sunlit side
            (232, 184, 112), # 106 antique-brass / sunlit oak planter rim
            (72, 48, 64),    # 107 cool plum-indigo deck shadow core
            (120, 80, 64),   # 108 feathered shadow on teak planks
            (200, 144, 88),  # 109 exact Baratie teak plank match!
            (160, 104, 64),  # 110 exact Baratie shaded plank seam
            (248, 232, 128), # 111 brass gleam accent
        ]
    else:
        # Shells Town, Orange Town, Syrup Village: Core Sword of Mana Hue-Shifted Lush Foliage Ramp!
        seam_14 = (232, 208, 152) if theme == "orange" else ((200, 160, 104) if theme == "syrup" else (184, 176, 160))
        bank6 = [
            TRANS_KEY,
            (16, 56, 72),    #  97 #103848 deep forest-teal outer outline
            (24, 104, 88),   #  98 #186858 cool forest-teal shadow pocket
            (56, 160, 80),   #  99 #38A050 shaded emerald leaf body
            (104, 200, 80),  # 100 #68C850 vibrant spring/emerald midtone
            (184, 232, 88),  # 101 #B8E858 warm sunlit leaf cluster
            (232, 248, 104), # 102 #E8F868 warm lemon-lime crown highlight dab
            (48, 24, 32),    # 103 #301820 deep plum-brown bark outline
            (80, 40, 48),    # 104 #502830 deep plum-brown bark crevice
            (168, 96, 88),   # 105 #A86058 warm chestnut bark mid
            (232, 184, 136), # 106 #E8B888 warm ochre sunlit bark ridge
            (32, 72, 80),    # 107 cool dark-teal/indigo ground AO core
            (56, 112, 80),   # 108 feathered cool ground shadow on grass
            (96, 168, 72),   # 109 exact meadow grass match (zero halo!)
            seam_14,         # 110 exact secondary terrain match (sand / dirt / cobble)
            (248, 144, 112), # 111 warm blossom/fruit accent
        ]

    # Bank 7 (112..127): Hero Accents (Crimson/Cream Awnings, Circus Tent, Brass Dome, Fish Prow, Pagoda Lacquer!)
    seam_7_a = (88, 168, 64) if theme == "arlong" else ((56, 160, 160) if theme == "baratie" else (96, 168, 72))
    seam_7_b = (120, 136, 160) if theme == "arlong" else ((208, 216, 224) if theme == "baratie" else (184, 176, 160))
    bank7 = [
        TRANS_KEY,
        (40, 32, 56),    # 113 ink
        (120, 32, 48),   # 114 crimson shade (awnings / Big Top / Arlong lacquer / Baratie dorsal)
        (184, 48, 56),   # 115 crimson mid
        (232, 88, 72),   # 116 sunlit crimson highlight
        (168, 176, 192), # 117 silver-white shade (fish head / tent / umbrella)
        (248, 248, 240), # 118 bright cream/white stripe
        (120, 72, 40),   # 119 mahogany / crate / signboard dark
        (176, 120, 64),  # 120 warm oak / signboard lit
        (224, 176, 48),  # 121 polished antique brass / gold sails / fish lips / Usopp flag
        (248, 232, 128), # 122 bright gold gleam
        (72, 112, 88),   # 123 cool ground shadow on grass
        seam_7_a,        # 124 exact grass or coastal water blend
        (64, 136, 200),  # 125 azure fish-head crest / Marine flag detail
        (128, 200, 232), # 126 sunlit fish-head glint / aqua highlight
        seam_7_b,        # 127 exact cobble/slate/marble blend
    ]

    # Bank 8 (128..143): Island-Specific Secondary Foliage Sub-Palette (EXACT Slot Map -> ZERO Extra Tiles!)
    if theme == "orange":
        # Warm Autumn-Gold & Burnt-Orange Accent Trees!
        bank8 = [
            TRANS_KEY,
            (56, 24, 48),    # 129 deep plum-burgundy autumn outline
            (112, 40, 48),   # 130 deep burnt-crimson shadow pocket
            (176, 72, 40),   # 131 rich burnt-orange leaf shade
            (224, 120, 40),  # 132 vibrant autumn orange midtone
            (248, 184, 56),  # 133 warm sunlit autumn-gold cluster
            (248, 232, 120), # 134 bright golden-amber crown dab
            (48, 24, 32),    # 135 #301820 deep plum-brown bark outline
            (80, 40, 48),    # 136 #502830 deep plum-brown bark shadow
            (168, 96, 88),   # 137 #A86058 warm chestnut bark mid
            (232, 184, 136), # 138 #E8B888 warm ochre sunlit bark ridge
            (32, 72, 80),    # 139 cool dark-teal ground AO core
            (56, 112, 80),   # 140 feathered cool ground shadow
            (96, 168, 72),   # 141 exact Orange Town grass match
            (232, 208, 152), # 142 exact Orange Town golden sand match
            (248, 240, 176), # 143 warm sunlight petal glint
        ]
    elif theme == "syrup":
        # Deep Shaded Woodland Forest-Teal Canopy Tier (for dense multi-tier forest overlap!)
        bank8 = [
            TRANS_KEY,
            (16, 40, 64),    # 129 deep forest-indigo outline
            (24, 80, 80),    # 130 deep pine-teal shadow pocket
            (40, 128, 72),   # 131 dense woodland emerald shadow
            (72, 176, 72),   # 132 rich forest midtone
            (144, 216, 80),  # 133 sunlit upper forest cluster
            (208, 240, 96),  # 134 warm chartreuse leaf highlight
            (48, 24, 32),    # 135 #301820 deep plum-brown bark outline
            (80, 40, 48),    # 136 #502830 deep plum-brown bark shadow
            (168, 96, 88),   # 137 #A86058 warm chestnut bark mid
            (232, 184, 136), # 138 #E8B888 warm ochre sunlit bark ridge
            (32, 72, 80),    # 139 cool dark-teal ground AO core
            (56, 112, 80),   # 140 feathered cool ground shadow
            (96, 168, 72),   # 141 exact Syrup grass match
            (200, 160, 104), # 142 exact Syrup dirt match
            (248, 208, 88),  # 143 golden forest blossom
        ]
    elif theme == "shells":
        # Crisp Marine Courtyard Greenery (Trimmed Cypress Hedges & Limestone Courtyard Seam!)
        bank8 = [
            TRANS_KEY,
            (16, 48, 64),    # 129 crisp marine-pine outline
            (24, 96, 80),    # 130 deep pine-teal shadow
            (48, 144, 72),   # 131 sculpted cypress emerald shade
            (88, 184, 72),   # 132 sunlit courtyard boxwood mid
            (160, 224, 80),  # 133 bright sunlit trimmed crest
            (224, 248, 104), # 134 lemon-lime crown highlight
            (48, 24, 32),    # 135 #301820 planter/bark outline
            (80, 40, 48),    # 136 #502830 shaded wood planter
            (168, 96, 88),   # 137 #A86058 warm cedar planter
            (232, 184, 136), # 138 #E8B888 sunlit planter rim
            (96, 96, 128),   # 139 cool indigo-slate shadow on marble/cobble!
            (144, 144, 160), # 140 feathered shadow on stone courtyard
            (216, 224, 232), # 141 exact Marine marble plaza match!
            (184, 176, 160), # 142 exact Shells Town cobblestone match!
            (248, 208, 88),  # 143 golden Marine trim accent
        ]
    elif theme == "baratie":
        # Baratie Dining-Terrace Potted Palms (Exact Marble Terrace Ground Blend!)
        bank8 = [
            TRANS_KEY,
            (16, 56, 72),    # 129 #103848 deep forest-teal outline
            (24, 104, 88),   # 130 #186858 deep teal frond shadow
            (56, 160, 80),   # 131 #38A050 shaded emerald palm blade
            (104, 200, 80),  # 132 #68C850 vibrant emerald palm mid
            (184, 232, 88),  # 133 #B8E858 sunlit spring-lime spine
            (232, 248, 104), # 134 #E8F868 warm lemon-lime frond highlight
            (48, 24, 32),    # 135 planter outline
            (104, 48, 48),   # 136 terracotta shade
            (176, 88, 64),   # 137 terracotta lit
            (232, 184, 112), # 138 brass planter rim
            (96, 104, 136),  # 139 cool indigo shadow on marble!
            (168, 184, 200), # 140 feathered marble shadow
            (232, 240, 240), # 141 exact sunlit Baratie marble match!
            (208, 216, 224), # 142 exact mid Baratie marble match!
            (248, 232, 128), # 143 brass gleam
        ]
    else:
        # Arlong Park Bank 8: Cocoyashi Tangerine Orchard Trees (Vibrant Twilight-Emerald + Glowing Citrus!)
        bank8 = [
            TRANS_KEY,
            (16, 48, 64),    # 129 deep orchard-teal outline
            (24, 96, 80),    # 130 deep orchard shadow pocket
            (48, 152, 80),   # 131 rich citrus-leaf shaded emerald
            (96, 192, 80),   # 132 sunlit tropical orchard green
            (176, 232, 88),  # 133 bright warm leaf cluster
            (232, 248, 104), # 134 lemon-lime sunlit leaf dab
            (48, 24, 32),    # 135 #301820 deep plum-brown bark outline
            (80, 40, 48),    # 136 #502830 deep plum-brown bark shadow
            (168, 96, 88),   # 137 #A86058 warm chestnut bark mid
            (232, 184, 136), # 138 #E8B888 warm ochre sunlit bark ridge
            (24, 64, 72),    # 139 cool dark-teal ground AO core
            (48, 104, 72),   # 140 feathered cool ground shadow
            (88, 168, 64),   # 141 exact Arlong grass match
            (232, 208, 152), # 142 exact Arlong sand match
            (248, 128, 24),  # 143 glowing Bell-mere tangerine fruit!
        ]

    pal = bank0 + bank1 + bank2 + bank3 + bank4 + bank5 + bank6 + bank7 + bank8
    assert len(pal) == 144
    return pal


def fill_mana_ocean_bg(W, H, pal):
    """Fill canvas with a 16x8 phase-invariant Sword of Mana shimmering turquoise ocean (Bank 1, 2 unique tiles!)."""
    sea_pat = Image.new("RGB", (16, 8), pal[19])
    sp = sea_pat.load()
    for x in range(16):
        sp[x, 0] = pal[18]
        sp[x, 7] = pal[18]
    for x in range(2, 9):
        sp[x, 3] = pal[20]
    for x in range(3, 8):
        sp[x, 2] = pal[21]
    sp[5, 2] = pal[22]
    for x in range(10, 15):
        sp[x, 6] = pal[20]
    sp[12, 5] = pal[21]

    img = Image.new("RGB", (W, H), pal[19])
    for y in range(0, H, 8):
        for x in range(0, W, 16):
            img.paste(sea_pat, (x, y))
    return img


def _make_mana_terrain_16x8(kind, pal, theme):
    """Build a 16x8 phase-invariant FFTA x Sword of Mana terrain swatch (2 tiles/surface, zero graph-paper grids!)."""
    sw = Image.new("RGB", (16, 8), pal[4])
    p = sw.load()
    if kind == "grass":
        if theme == "little_garden":
            # Dense prehistoric jungle fern & moss floor (16x8 seamless, Bank 0)
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[5] if ((x >> 2) + (y >> 1)) % 3 == 0 else pal[4]
            for bx, by in [(2, 2), (10, 6), (6, 3), (14, 7)]:
                p[bx, by] = pal[2]; p[(bx - 1) & 15, by] = pal[3]; p[(bx + 1) & 15, by] = pal[3]
                p[bx, (by - 1) & 7] = pal[3]; p[(bx + 1) & 15, (by - 1) & 7] = pal[6]
            p[0, 1] = pal[6]; p[8, 5] = pal[6]; p[4, 6] = pal[2]; p[12, 2] = pal[2]
            return sw, 1  # Bank 0
        # Warm sunlit yellow-green mottled meadow + 3-5px dark-emerald grass tuft clusters
        for y in range(8):
            for x in range(16):
                p[x, y] = pal[5] if ((x >> 2) + (y >> 1)) % 3 == 0 else pal[4]
        # Clustered 3-5px emerald grass blades & golden tips
        for bx, by in [(2, 2), (10, 6)]:
            p[bx, by] = pal[2]; p[bx - 1, by] = pal[3]; p[bx + 1, by] = pal[3]
            p[bx, by - 1] = pal[3]; p[bx + 1, by - 1] = pal[6]
        for bx, by in [(6, 5), (14, 2)]:
            p[bx, by] = pal[3]; p[bx + 1, by] = pal[3]; p[bx, by - 1] = pal[6]
        p[0, 0] = pal[6]; p[8, 4] = pal[6]
        return sw, 1  # Bank 0 -> lock value 1
    elif kind == "cobble":
        if theme == "little_garden":
            # Scorched volcanic basalt & cracked duel-ground earth (Dorry & Brogy's Arena, Bank 2!)
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[36]
            for x, y in [(1, 1), (2, 1), (3, 2), (9, 5), (10, 5), (11, 6), (6, 4), (14, 2)]:
                p[x, y] = pal[34]
            for x, y in [(4, 2), (5, 2), (12, 6), (13, 6), (2, 5), (10, 1)]:
                p[x, y] = pal[35]
            for x, y in [(6, 1), (7, 1), (14, 5), (15, 5), (3, 6), (11, 2)]:
                p[x, y] = pal[37]
            p[7, 0] = pal[38]; p[15, 4] = pal[38]
            return sw, 3  # Bank 2
        # Uneven hand-laid warm ivory/buff flagstones (NO sterile graph-paper grid!)
        for y in range(8):
            for x in range(16):
                p[x, y] = pal[37]
        # Staggered broken mortar joints (never full 16px straight lines)
        for x in (1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14):
            p[x, 0] = pal[34]
        for x in (0, 1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 13, 15):
            p[x, 4] = pal[34]
        for y in (1, 2, 3):
            p[7, y] = pal[34]; p[15, y] = pal[34]
        for y in (5, 6, 7):
            p[3, y] = pal[34]; p[11, y] = pal[34]
        # Per-stone tonal variation + warm sunlit top-left bevels + shaded bottom-right edges
        stones = [
            (0, 1, 6, 3, 38, 37, 35),
            (8, 1, 14, 3, 37, 36, 35),
            (4, 5, 10, 7, 38, 37, 36),
            (12, 5, 15, 7, 37, 36, 35),
            (0, 5, 2, 7, 37, 36, 35),
        ]
        for x0, y0, x1, y1, c_hi, c_mid, c_sh in stones:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    p[xx, yy] = pal[c_mid]
            for xx in range(x0, x1):
                p[xx, y0] = pal[c_hi]
            for xx in range(x0 + 1, x1 + 1):
                p[xx, y1] = pal[c_sh]
        # Creeping moss/grass tufts & tiny stone cracks
        p[7, 0] = pal[39]; p[8, 0] = pal[40]; p[3, 4] = pal[39]; p[11, 4] = pal[41]
        p[5, 2] = pal[35]; p[13, 6] = pal[35]
        return sw, 3  # Bank 2
    elif kind == "sand":
        if theme == "whisky":
            # Sculpted wind-rippled desert sand dunes with warm sunlit crests & ochre troughs!
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[44]
            # Sweeping diagonal wind-ripple waves (16x8 seamless)
            for x in range(16):
                ry1 = (1 + (1 if 4 <= x <= 11 else 0)) & 7
                ry2 = (5 + (1 if (x >= 12 or x <= 3) else 0)) & 7
                p[x, ry1] = pal[45]
                p[x, (ry1 + 1) & 7] = pal[43]
                p[x, ry2] = pal[45]
                p[x, (ry2 + 1) & 7] = pal[43]
            p[6, 3] = pal[42]; p[7, 3] = pal[42]; p[14, 7] = pal[42]; p[15, 7] = pal[42]
            p[2, 0] = pal[43]; p[10, 4] = pal[43]
            return sw, 3  # Bank 2
        for y in range(8):
            for x in range(16):
                p[x, y] = pal[44]
        for x, y in [(2, 1), (3, 1), (4, 1), (10, 5), (11, 5), (12, 5), (14, 2)]:
            p[x, y] = pal[45]
        for x, y in [(2, 2), (3, 2), (4, 2), (10, 6), (11, 6), (12, 6), (6, 4)]:
            p[x, y] = pal[43]
        p[6, 5] = pal[42]; p[14, 3] = pal[42]
        return sw, 3  # Bank 2
    elif kind == "dirt":
        if theme == "whisky":
            # Sun-baked canyon trail with sandstone pebbles, cracks & warm ochre bevels
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[43]
            for x, y in [(0, 1), (1, 1), (2, 2), (3, 2), (8, 5), (9, 5), (10, 6), (11, 6)]:
                p[x, y] = pal[42]
            for x, y in [(5, 1), (6, 1), (13, 5), (14, 5)]:
                p[x, y] = pal[45]
            for x, y in [(5, 2), (6, 2), (13, 6), (14, 6), (2, 5), (11, 2)]:
                p[x, y] = pal[41]
            p[4, 4] = pal[44]; p[12, 0] = pal[44]; p[7, 6] = pal[44]
            return sw, 3  # Bank 2
        # Warm beaten earth trail with pebbles & grass-edge flecks
        for y in range(8):
            for x in range(16):
                p[x, y] = pal[43]
        for x, y in [(1, 2), (2, 2), (3, 2), (9, 6), (10, 6), (13, 3), (5, 5)]:
            p[x, y] = pal[42]
        for x, y in [(3, 1), (4, 1), (11, 5), (12, 5), (7, 3), (14, 6)]:
            p[x, y] = pal[44]
        p[0, 6] = pal[39]; p[8, 2] = pal[39]; p[1, 6] = pal[40]
        return sw, 3  # Bank 2
    elif kind == "plank":
        # Weathered sunlit timber planking with staggered butt joints & nail heads
        for y in range(8):
            for x in range(16):
                p[x, y] = pal[53]
        for x in range(16):
            p[x, 0] = pal[50]; p[x, 4] = pal[50]
            p[x, 1] = pal[54]; p[x, 5] = pal[54]
            p[x, 3] = pal[52]; p[x, 7] = pal[52]
        p[3, 1] = pal[50]; p[3, 2] = pal[50]; p[3, 3] = pal[50]
        p[11, 5] = pal[50]; p[11, 6] = pal[50]; p[11, 7] = pal[50]
        p[4, 2] = pal[63]; p[12, 6] = pal[63]; p[2, 2] = pal[51]; p[10, 6] = pal[51]
        return sw, 4  # Bank 3
    elif kind == "marble":
        # Hand-dressed warm ivory limestone flags (broken joints, tonal variation — NO graph paper!)
        if theme == "baratie":
            c_sh, c_mid, c_lit, c_hi, lk = pal[34], pal[36], pal[37], pal[38], 3  # Bank 2
        else:
            c_sh, c_mid, c_lit, c_hi, lk = pal[66], pal[67], pal[68], pal[69], 5  # Bank 4
        for y in range(8):
            for x in range(16):
                p[x, y] = c_lit
        for x in (1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14):
            p[x, 0] = c_sh
        for x in (0, 1, 2, 5, 6, 7, 8, 9, 10, 13, 14, 15):
            p[x, 4] = c_sh
        for y in (1, 2, 3):
            p[7, y] = c_sh; p[15, y] = c_sh
        for y in (5, 6, 7):
            p[3, y] = c_sh; p[11, y] = c_sh
        for x in range(1, 7):
            p[x, 1] = c_hi
        for x in range(5, 11):
            p[x, 5] = c_hi
        for x in range(9, 15):
            p[x, 3] = c_mid
        for x in range(12, 16):
            p[x, 7] = c_mid
        return sw, lk
    elif kind == "slate":
        # Chiseled violet-slate temple flagstones (Arlong Park courtyard)
        for y in range(8):
            for x in range(16):
                p[x, y] = pal[36]
        for x in (1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14):
            p[x, 0] = pal[34]
        for x in (0, 1, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 15):
            p[x, 4] = pal[34]
        for y in range(1, 4):
            p[6, y] = pal[34]; p[15, y] = pal[34]
        for y in range(5, 8):
            p[2, y] = pal[34]; p[10, y] = pal[34]
        for rx0, ry0, rx1, ry1, hi in [(0, 1, 5, 3, 38), (7, 1, 14, 3, 37), (3, 5, 9, 7, 38), (11, 5, 15, 7, 37)]:
            for xx in range(rx0, rx1):
                p[xx, ry0] = pal[hi]
            for xx in range(rx0 + 1, rx1 + 1):
                p[xx, ry1] = pal[35]
        p[12, 2] = pal[35]; p[5, 6] = pal[35]
        return sw, 3  # Bank 2
    elif kind == "pool":
        for y in range(8):
            for x in range(16):
                p[x, y] = pal[20]
        for x in range(2, 7):
            p[x, 2] = pal[21]
        p[4, 2] = pal[22]
        for x in range(10, 15):
            p[x, 6] = pal[21]
        p[12, 6] = pal[22]
        for x in range(1, 6):
            p[x, 0] = pal[19]
        return sw, 2  # Bank 1 (ANIMATED pool water!)
    return sw, 0


def paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, theme):
    """Paint all isometric ground cells with 16x8 phase-invariant Sword of Mana swatches + bank locks!"""
    W, H = img.size
    px = img.load()
    lpx = lock_bg.load()

    swatches = {}
    lock_ids = {}
    for k in set(cell_kinds.values()):
        sw, lk = _make_mana_terrain_16x8(k, pal, theme)
        sp = sw.load()
        swatches[k] = [[sp[x, y] for x in range(16)] for y in range(8)]
        lock_ids[k] = lk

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
    lks = [0] + [lock_ids[k] for k in kind_list]
    grass_id = k2id.get("grass", -1)
    for y in range(H):
        ym = y & 7
        for x in range(W):
            kid = mpx[x, y]
            if kid:
                px[x, y] = tables[kid][ym][x & 15]
                lpx[x, y] = lks[kid]

    # Scalloped overhanging turf lips where meadow grass meets diagonal 2:1 dirt/cobble/sand/slate paths!
    if grass_id > 0:
        for y in range(1, H - 2):
            for x in range(1, W - 1):
                if mpx[x, y] == grass_id:
                    below = mpx[x, y + 1]
                    if below != 0 and below != grass_id:
                        # Organic scalloped grass blade overhang + 1px dark-emerald turf shadow
                        scallop = ((x >> 1) + (y >> 1)) % 3
                        px[x, y] = pal[6] if scallop == 0 else pal[5]
                        if scallop != 2:
                            px[x, y + 1] = pal[3]
                            lpx[x, y + 1] = 1
                            if scallop == 0 and y + 2 < H:
                                px[x, y + 2] = pal[2]
                                lpx[x, y + 2] = 1


# ==============================================================================
# FFTA x SWORD OF MANA PAINTERLY ARCHITECTURE, LANDMARKS, TERRAIN, CLIFFS & PROPS
#   - 100% 8x8 tile-grid aligned for massive 4bpp VRAM deduplication (< 490 tiles/island)
#   - Zero pure #000000 outlines: colored-ink selout (#301820 / #502830 / #103848)
#   - Consistent upper-left warm sunlight across every roof, wall, cliff, water & prop
#   - Non-copy-paste houses: 4 silhouettes x 2 ridge orientations x 4 roof materials x snap-on props
# ==============================================================================

def draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=20):
    """Step 3 Coastal Cliff & Shoreline Depth:
    - Striated 2:1 sandstone/terracotta cliffs with vertical rock fissures & tonal strata
    - Overhanging sunlit meadow grass lip casting a deep AO shadow band beneath
    - Layered aqua-to-ivory surf foam along the waterline
    """
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in land:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 8 + drop_h), (cx - 16, cy + drop_h)],
                      fill=pal[27], outline=pal[25])
            d.line([(cx - 15, cy + 1), (cx - 1, cy + 8)], fill=pal[6], width=2)
            d.line([(cx - 15, cy + 3), (cx - 1, cy + 10)], fill=pal[29], width=2)
            # Vertical rock fault tick + horizontal sandstone strata
            d.line([(cx - 8, cy + 5), (cx - 8, cy + 10)], fill=pal[28], width=1)
            for sy_off in range(7, drop_h - 2, 5):
                d.line([(cx - 14, cy + sy_off), (cx - 2, cy + sy_off + 6)], fill=pal[28], width=1)
                d.point([(cx - 12, cy + sy_off - 1), (cx - 5, cy + sy_off + 2)], fill=pal[26])
            d.line([(cx - 16, cy + drop_h), (cx, cy + 8 + drop_h)], fill=pal[24], width=2)
            d.line([(cx - 15, cy + drop_h + 2), (cx - 1, cy + 10 + drop_h)], fill=pal[23], width=1)
            d.point([(cx - 10, cy + drop_h + 3), (cx - 4, cy + drop_h + 6)], fill=pal[21])
        if (u + 1, v) not in land:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + drop_h), (cx, cy + 8 + drop_h)],
                      fill=pal[28], outline=pal[25])
            d.line([(cx + 1, cy + 8), (cx + 15, cy + 1)], fill=pal[5], width=2)
            d.line([(cx + 1, cy + 10), (cx + 15, cy + 3)], fill=pal[29], width=2)
            for sy_off in range(7, drop_h - 2, 5):
                d.line([(cx + 2, cy + sy_off + 6), (cx + 14, cy + sy_off)], fill=pal[29], width=1)
            d.line([(cx, cy + 8 + drop_h), (cx + 16, cy + drop_h)], fill=pal[23], width=2)
            d.line([(cx + 1, cy + 9 + drop_h), (cx + 15, cy + 1 + drop_h)], fill=pal[20], width=1)


def _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, count, pal, y_off=8, glowing=True):
    for i in range(count):
        t0 = (i + 0.22) / count; t1 = (i + 0.72) / count
        x0 = int(wx + (sx - wx) * t0); y0 = int(wy + (sy - wy) * t0)
        x1 = int(wx + (sx - wx) * t1); y1 = int(wy + (sy - wy) * t1)
        poly = [(x0, y0 - y_off), (x1, y1 - y_off), (x1, y1 - y_off - 8), (x0, y0 - y_off - 8)]
        if glowing:
            # Side wooden shutters + stone sill + warm mullioned pane
            d.line([(x0 - 1, y0 - y_off), (x0 - 1, y0 - y_off - 8)], fill=pal[87], width=1)
            d.line([(x1 + 1, y1 - y_off), (x1 + 1, y1 - y_off - 8)], fill=pal[87], width=1)
            d.polygon(poly, fill=pal[93], outline=pal[81])
            d.line([(x0 + 2, y0 - y_off - 6), (x1 - 2, y1 - y_off - 6)], fill=pal[94])
            d.line([(x0 + 1, y0 - y_off - 2), (x1 - 1, y1 - y_off - 2)], fill=pal[92])
            mx_w = (x0 + x1) // 2; my_w = (y0 + y1) // 2 - y_off
            d.line([(mx_w, my_w), (mx_w, my_w - 8)], fill=pal[87])
            d.line([(x0 - 1, y0 - y_off + 1), (x1 + 1, y1 - y_off + 1)], fill=pal[86], width=1)
            dl_bg.polygon([(x0 - 1, y0 - y_off + 1), (x1 + 1, y1 - y_off + 1), (x1 + 1, y1 - y_off - 8), (x0 - 1, y0 - y_off - 8)], fill=6)
        else:
            d.polygon(poly, fill=pal[56], outline=pal[49])
            d.line([(x0 + 2, y0 - y_off - 6), (x1 - 2, y1 - y_off - 6)], fill=pal[58])


def _mana_draw_scalloped_roof_fg(dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
                                 roof_bank=4, ridge_dir="nw_se", roof_style="shingle"):
    """Step 1 Storybook FFTA x Sword of Mana Pitched Roof (Priority 1 FG layer):
    - Gentle eave overhang & curved storybook ridge-end flare (no rigid prism slabs)
    - Layered staggered terracotta/slate shingle scallops or mossy thatch tiers
    - Timber bargeboard gable trim + warm upper-left sunlit ridge cap & eave rim
    """
    if roof_bank == 3:
        c_ink, c_sh, c_mid, c_lit, c_rim, lk = pal[49], pal[55], pal[56], pal[57], pal[58], 4
        c_gable, c_beam_hi, c_beam_lo = pal[62], pal[52], pal[50]
    else:
        c_ink, c_sh, c_mid, c_lit, c_rim, lk = pal[65], pal[73], pal[74], pal[75], pal[76], 5
        c_gable, c_beam_hi, c_beam_lo = pal[68], pal[71], pal[70]

    if ridge_dir == "ne_sw":
        # Ridge runs NE-SW with gentle storybook sway & generous eave overhang
        mx0, my0 = (nx + ex) // 2, (ny + ey) // 2 - h_px - pitch
        mx1, my1 = (wx + sx) // 2, (wy + sy) // 2 - h_px - pitch
        ov_nx, ov_ny = nx - 2, ny - h_px
        ov_wx, ov_wy = wx - 4, wy - h_px + 2
        ov_ex, ov_ey = ex + 4, ey - h_px + 1
        ov_sx, ov_sy = sx + 3, sy - h_px + 3

        # Main slopes + recessed timber bargeboard gable
        dfg.polygon([(ov_nx, ov_ny), (ov_wx, ov_wy), (mx1, my1), (mx0, my0)], fill=c_lit, outline=c_ink)
        dfg.polygon([(ov_ex, ov_ey), (ov_sx, ov_sy), (mx1, my1), (mx0, my0)], fill=c_sh, outline=c_ink)
        dfg.polygon([(ov_wx + 1, ov_wy), (ov_sx - 1, ov_sy), (mx1, my1 + 1)], fill=c_gable, outline=c_ink)
        # Timber gable king-post & collar beam inside the front gable
        gmx = (ov_wx + ov_sx) // 2; gmy = (ov_wy + ov_sy) // 2
        dfg.line([(mx1, my1 + 2), (gmx, gmy - 1)], fill=c_beam_lo, width=1)
        dfg.line([(gmx - 5, gmy - 4), (gmx + 5, gmy - 4)], fill=c_beam_lo, width=1)
        # Bargeboard rafters framing the gable edge
        dfg.line([(ov_wx, ov_wy), (mx1, my1)], fill=c_beam_hi, width=2)
        dfg.line([(mx1, my1), (ov_sx, ov_sy)], fill=c_beam_lo, width=1)

        # Warm upper-left sunlit ridge cap + tile course lines + scalloped edge dabs
        dfg.line([(mx0, my0 + 1), (mx1, my1 + 1)], fill=c_rim, width=2)
        dfg.line([(ov_nx, ov_ny), (mx0, my0)], fill=c_rim, width=1)
        for idx_c, frac in enumerate((0.26, 0.50, 0.74, 0.92)):
            l0x = int(mx0 + (ov_nx - mx0) * frac); l0y = int(my0 + (ov_ny - my0) * frac)
            l1x = int(mx1 + (ov_wx - mx1) * frac); l1y = int(my1 + (ov_wy - my1) * frac)
            dfg.line([(l0x, l0y), (l1x, l1y)], fill=c_mid, width=1)
            r0x = int(mx0 + (ov_ex - mx0) * frac); r0y = int(my0 + (ov_ey - my0) * frac)
            r1x = int(mx1 + (ov_sx - mx1) * frac); r1y = int(my1 + (ov_sy - my1) * frac)
            dfg.line([(r0x, r0y), (r1x, r1y)], fill=c_ink if roof_style == "shingle" else c_mid, width=1)
            n_tabs = 6
            for st_k in range(1, n_tabs):
                tf = (st_k + (0.35 if (idx_c & 1) else 0.0)) / float(n_tabs)
                if tf >= 0.96:
                    continue
                scx = int(l0x + (l1x - l0x) * tf); scy = int(l0y + (l1y - l0y) * tf)
                if roof_style == "shingle":
                    dfg.point([(scx, scy + 1)], fill=c_rim)
                    dfg.point([(scx + 1, scy)], fill=c_sh)
                else:
                    # Mossy golden thatch tufts & organic fringe
                    dfg.line([(scx, scy), (scx - 1, scy + 2)], fill=c_rim if (st_k & 1) else pal[100], width=1)
        dl_fg.polygon([(ov_nx - 3, my0 - 4), (ov_ex + 3, ov_ey + 4), (ov_sx + 2, ov_sy + 4), (ov_wx - 3, ov_wy + 4)], fill=lk)
        return mx0, my0, mx1, my1
    else:
        # Standard NW-SE ridge with storybook eave overhang & layered tile/thatch courses
        mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - pitch
        mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - pitch
        ov_nx, ov_ny = nx, ny - h_px - 2
        ov_ex, ov_ey = ex + 4, ey - h_px + 1
        ov_sx, ov_sy = sx + 1, sy - h_px + 4
        ov_wx, ov_wy = wx - 4, wy - h_px + 3

        dfg.polygon([(ov_nx, ov_ny), (ov_ex, ov_ey), (mx1, my1), (mx0, my0)], fill=c_lit, outline=c_ink)
        dfg.polygon([(ov_wx, ov_wy), (ov_sx, ov_sy), (mx1, my1), (mx0, my0)], fill=c_mid, outline=c_ink)
        # Right gable end with timber bargeboard & warm plaster infill
        dfg.polygon([(ov_sx, ov_sy - 1), (ov_ex - 1, ov_ey), (mx1, my1 + 1)], fill=c_sh, outline=c_ink)
        dfg.line([(mx1, my1), (ov_sx, ov_sy)], fill=c_beam_lo, width=1)
        # Warm upper-left sunlit ridge cap & eave highlight
        dfg.line([(mx0, my0 + 1), (mx1, my1 + 1)], fill=c_rim, width=2)
        dfg.line([(ov_nx, ov_ny), (mx0, my0)], fill=c_rim, width=1)

        for idx_c, frac in enumerate((0.26, 0.50, 0.74, 0.92)):
            p0x = int(mx0 + (ov_wx - mx0) * frac); p0y = int(my0 + (ov_wy - my0) * frac)
            p1x = int(mx1 + (ov_sx - mx1) * frac); p1y = int(my1 + (ov_sy - my1) * frac)
            dfg.line([(p0x, p0y), (p1x, p1y)], fill=c_sh, width=1)
            b0x = int(mx0 + (ov_nx - mx0) * frac); b0y = int(my0 + (ov_ny - my0) * frac)
            b1x = int(mx1 + (ov_ex - mx1) * frac); b1y = int(my1 + (ov_ey - my1) * frac)
            dfg.line([(b0x, b0y), (b1x, b1y)], fill=c_lit, width=1)
            n_tabs = 7
            for st_k in range(1, n_tabs):
                tf = (st_k + (0.4 if (idx_c & 1) else 0.0)) / float(n_tabs)
                if tf >= 0.96:
                    continue
                scx = int(p0x + (p1x - p0x) * tf); scy = int(p0y + (p1y - p0y) * tf)
                bx = int(b0x + (b1x - b0x) * tf); by = int(b0y + (b1y - b0y) * tf)
                if roof_style == "shingle":
                    dfg.point([(scx, scy - 1)], fill=c_lit)
                    dfg.point([(bx, by + 1)], fill=c_rim)
                else:
                    # Golden-moss thatch bundles & irregular overhanging thatch fringe
                    dfg.line([(scx, scy), (scx, scy + 2)], fill=c_rim if (st_k & 1) else pal[100], width=1)
                    dfg.point([(bx, by + 1)], fill=c_rim)
        dl_fg.polygon([(ov_nx - 3, my0 - 4), (ov_ex + 3, ov_ey + 4), (ov_sx + 2, ov_sy + 4), (ov_wx - 3, ov_wy + 4)], fill=lk)
        return mx0, my0, mx1, my1


def _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="plaster"):
    """Step 1 Storybook FFTA x Sword of Mana Wall Joinery & Masonry:
    - Stepped ashlar stone plinth with individual stone joints & sunlit top bevel
    - Deep under-eave AO shadow + diagonal/vertical half-timber framing or weathered wood planks
    - Tactile plaster/masonry mottling & corner quoins so zero walls look like flat prism slabs
    """
    if wall_style == "wood":
        c_l, c_r, c_pl, c_ink = pal[53], pal[52], pal[51], pal[49]
    elif wall_style == "stone":
        c_l, c_r, c_pl, c_ink = pal[69], pal[68], pal[66], pal[65]
    else:
        c_l, c_r, c_pl, c_ink = pal[68], pal[67], pal[66], pal[65]

    d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=c_l, outline=c_ink)
    d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=c_r, outline=c_ink)
    # Dressed stone foundation plinth (4px) + sunlit top bevel + mortar ticks
    d.polygon([(wx, wy), (sx, sy), (sx, sy - 4), (wx, wy - 4)], fill=c_pl, outline=c_ink)
    d.polygon([(sx, sy), (ex, ey), (ex, ey - 4), (sx, sy - 4)], fill=c_pl, outline=c_ink)
    d.line([(wx + 1, wy - 4), (sx - 1, sy - 4)], fill=pal[68], width=1)
    for frac in (0.25, 0.50, 0.75):
        px_l = int(wx + (sx - wx) * frac); py_l = int(wy + (sy - wy) * frac)
        d.line([(px_l, py_l - 3), (px_l, py_l - 1)], fill=c_ink, width=1)
        px_r = int(sx + (ex - sx) * frac); py_r = int(sy + (ey - sy) * frac)
        d.line([(px_r, py_r - 3), (px_r, py_r - 1)], fill=c_ink, width=1)

    # Deep under-eave AO shadow band directly below roof overhang
    d.line([(wx + 1, wy - h_px + 1), (sx - 1, sy - h_px + 1)], fill=c_ink, width=2)
    d.line([(sx + 1, sy - h_px + 1), (ex - 1, ey - h_px + 1)], fill=c_ink, width=2)
    # Warm sunlit upper-left corner rim highlight
    d.line([(wx + 2, wy - 5), (wx + 2, wy - h_px + 2)], fill=pal[69], width=1)

    if wall_style == "wood":
        for idx_p, dy in enumerate(range(7, h_px - 2, 4)):
            d.line([(wx + 1, wy - dy), (sx - 1, sy - dy)], fill=pal[50], width=1)
            d.line([(sx + 1, sy - dy), (ex - 1, ey - dy)], fill=pal[49], width=1)
            # Staggered vertical plank butt-joint notches
            t_b = 0.35 if (idx_p & 1) else 0.68
            bx = int(wx + (sx - wx) * t_b); by = int(wy + (sy - wy) * t_b) - dy
            d.line([(bx, by), (bx, by - 3)], fill=pal[50], width=1)
        for bx0, by0 in [(wx + 1, wy), (sx, sy), (ex - 1, ey)]:
            d.line([(bx0, by0 - 4), (bx0, by0 - h_px + 1)], fill=pal[49], width=2)
    elif wall_style == "stone":
        for idx_s, dy in enumerate(range(8, h_px - 3, 5)):
            d.line([(wx + 1, wy - dy), (sx - 1, sy - dy)], fill=pal[66], width=1)
            d.line([(sx + 1, sy - dy), (ex - 1, ey - dy)], fill=pal[66], width=1)
            t_s = 0.30 if (idx_s & 1) else 0.65
            qx = int(wx + (sx - wx) * t_s); qy = int(wy + (sy - wy) * t_s) - dy
            d.line([(qx, qy), (qx, qy - 4)], fill=pal[66], width=1)
        # Alternating corner stone quoins on center & left edges
        for dy_q in range(5, h_px - 3, 6):
            d.rectangle([sx - 2, sy - dy_q - 2, sx + 1, sy - dy_q], fill=pal[69], outline=c_ink)
    else:
        # Weathered walnut half-timber corner posts, belt rail & diagonal timber knee-braces!
        for bx0, by0 in [(wx + 1, wy), (sx, sy), (ex - 1, ey)]:
            d.line([(bx0, by0 - 4), (bx0, by0 - h_px + 1)], fill=pal[70], width=2)
        d.line([(wx + 1, wy - 13), (sx - 1, sy - 13)], fill=pal[70], width=1)
        d.line([(sx + 1, sy - 13), (ex - 1, ey - 13)], fill=pal[70], width=1)
        # Diagonal half-timber knee braces near upper corners
        d.line([(wx + 2, wy - h_px + 6), (wx + 6, wy - h_px + 2)], fill=pal[70], width=1)
        d.line([(sx - 2, sy - h_px + 6), (sx - 6, sy - h_px + 2)], fill=pal[70], width=1)
        d.line([(ex - 2, ey - h_px + 6), (ex - 6, ey - h_px + 2)], fill=pal[70], width=1)
        # Subtle warm/cool plaster mottling clusters
        mx_l, my_l = (wx + sx) // 2, (wy + sy) // 2 - 15
        d.point([(mx_l - 7, my_l), (mx_l - 6, my_l), (mx_l - 6, my_l + 1), (mx_l + 7, my_l + 3)], fill=pal[67])
        mx_r, my_r = (sx + ex) // 2, (sy + ey) // 2 - 15
        d.point([(mx_r - 5, my_r + 2), (mx_r - 4, my_r + 2), (mx_r + 5, my_r - 2)], fill=pal[66])


def _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=False):
    """Recessed shadowed wooden doorway with stone stoop, plank battens, lintel hood & brass handle."""
    mx, my = (wx + sx) // 2, (wy + sy) // 2
    # Two-tier stone threshold stoop with sunlit top edge
    d.polygon([(mx - 8, my - 2), (mx + 6, my + 5), (mx + 4, my + 7), (mx - 10, my)], fill=pal[67], outline=pal[65])
    d.line([(mx - 7, my - 2), (mx + 5, my + 4)], fill=pal[69], width=1)
    # Recessed dark frame + warm oak door leaf with vertical plank seams
    d.polygon([(mx - 5, my - 3), (mx + 4, my + 2), (mx + 4, my - 12), (mx - 5, my - 17)], fill=pal[71], outline=pal[65])
    d.line([(mx - 4, my - 15), (mx + 3, my - 11)], fill=pal[70], width=2)
    d.line([(mx - 1, my - 2), (mx - 1, my - 14)], fill=pal[70], width=1)
    if arched:
        d.line([(mx - 3, my - 16), (mx + 2, my - 13)], fill=pal[72], width=1)
        # Small upper door vision pane
        d.rectangle([mx - 3, my - 12, mx - 1, my - 10], fill=pal[93], outline=pal[65])
    d.line([(mx - 4, my - 4), (mx - 4, my - 15)], fill=pal[72], width=1)
    d.point([(mx + 1, my - 7)], fill=pal[79])


def _mana_attach_exterior_props(d, dfg, dl_bg, dl_fg, wx, wy, sx, sy, ex, ey, mx0, my0, mx1, my1, pal, extras=()):
    """Snap-on exterior details so NO two houses in a town look copy-pasted!
    Supported extras: "chimney", "smoke", "awning_red", "awning_blue", "sign",
                      "flowerbox", "ivy", "barrels", "firewood", "shutters"
    """
    if "chimney" in extras:
        chx = (mx0 + mx1) // 2 + 4; chy = (my0 + my1) // 2 + 2
        dfg.rectangle([chx - 3, chy - 9, chx + 3, chy + 1], fill=pal[74], outline=pal[65])
        dfg.line([(chx - 2, chy - 8), (chx - 2, chy)], fill=pal[75], width=1)
        dfg.line([(chx - 2, chy - 5), (chx + 2, chy - 5)], fill=pal[73], width=1)
        dfg.rectangle([chx - 4, chy - 11, chx + 4, chy - 9], fill=pal[75], outline=pal[65])
        if "smoke" in extras:
            dfg.point([(chx + 1, chy - 14), (chx + 2, chy - 15), (chx + 3, chy - 17), (chx + 5, chy - 19)], fill=pal[69])
            dl_fg.rectangle([chx - 5, chy - 20, chx + 6, chy + 2], fill=5)

    if "awning_red" in extras or "awning_blue" in extras:
        c_a = pal[115] if "awning_red" in extras else pal[57]
        c_b = pal[118] if "awning_red" in extras else pal[69]
        c_o = pal[113] if "awning_red" in extras else pal[49]
        lk = 8 if "awning_red" in extras else 4
        for i in range(4):
            t0 = (i + 0.3) / 4.8; t1 = (i + 1.3) / 4.8
            ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 14
            ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 14
            poly = [(ax0, ay0), (ax1, ay1), (ax1 - 4, ay1 + 6), (ax0 - 4, ay0 + 6)]
            dfg.polygon(poly, fill=c_a if (i % 2 == 0) else c_b, outline=c_o)
            # Scalloped valance fringe along lower awning edge
            dfg.point([(ax0 - 4, ay0 + 7), (ax1 - 4, ay1 + 7)], fill=c_o)
            dl_fg.polygon(poly, fill=lk)

    if "sign" in extras:
        dfg.line([(sx, sy - 18), (sx + 9, sy - 22)], fill=pal[113], width=2)
        dfg.rectangle([sx + 2, sy - 20, sx + 10, sy - 13], fill=pal[121], outline=pal[113])
        dfg.rectangle([sx + 4, sy - 18, sx + 8, sy - 15], fill=pal[115])
        dfg.point([(sx + 5, sy - 17)], fill=pal[122])
        dl_fg.rectangle([sx, sy - 23, sx + 11, sy - 12], fill=8)

    if "flowerbox" in extras:
        fx = (sx + ex) // 2 - 4; fy = (sy + ey) // 2 - 5
        d.rectangle([fx - 4, fy, fx + 4, fy + 3], fill=pal[119], outline=pal[113])
        d.point([(fx - 3, fy - 1), (fx, fy - 1), (fx + 3, fy - 1)], fill=pal[121])
        d.point([(fx - 2, fy - 1), (fx + 2, fy - 1)], fill=pal[116])

    if "ivy" in extras:
        # Climbing lush emerald vine cluster hugging the sunlit wall corner
        ix, iy = wx + 4, wy - 6
        for dx_i, dy_i, ci in [(0, 0, 98), (1, -2, 99), (2, -4, 100), (0, -5, 101), (3, -7, 100), (1, -9, 101)]:
            d.rectangle([ix + dx_i, iy + dy_i, ix + dx_i + 1, iy + dy_i + 1], fill=pal[ci])

    if "barrels" in extras:
        bx, by = ex + 4, ey + 2
        d.ellipse([bx - 3, by - 6, bx + 3, by + 2], fill=pal[120], outline=pal[113])
        d.line([(bx - 2, by - 3), (bx + 2, by - 3)], fill=pal[113])
        d.point([(bx - 1, by - 5)], fill=pal[121])

    if "firewood" in extras:
        fx, fy = wx - 5, wy - 1
        d.rectangle([fx - 3, fy - 4, fx + 3, fy + 1], fill=pal[70], outline=pal[65])
        for lx in (fx - 2, fx, fx + 2):
            d.point([(lx, fy - 3), (lx, fy - 1)], fill=pal[72])


def mana_cottage(d, dfg, dl_bg, dl_fg, cd, u0, v0, pal, ox, oy, roof_bank=4, wall_style="plaster",
                 chimney=True, ridge_dir="nw_se", roof_style="shingle", extras=None):
    """Dual-Layer Sword of Mana Village Cottage with variable ridge orientation & snap-on props."""
    if extras is None:
        extras = ("chimney",) if chimney else ()
    elif chimney and "chimney" not in extras:
        extras = tuple(extras) + ("chimney",)

    du, dv, h_px, pitch = 2, 2, 34, 16
    nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
    d.polygon([(ex, ey), (ex + 16, ey + 8), (sx + 16, sy + 8), (sx, sy)], fill=pal[46])
    _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style=wall_style)
    _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=("arched" in extras))
    _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=7, glowing=True)

    mx0, my0, mx1, my1 = _mana_draw_scalloped_roof_fg(
        dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
        roof_bank=roof_bank, ridge_dir=ridge_dir, roof_style=roof_style
    )
    _mana_attach_exterior_props(d, dfg, dl_bg, dl_fg, wx, wy, sx, sy, ex, ey, mx0, my0, mx1, my1, pal, extras=extras)
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, 10, ox, oy, roof_pitch=0, top_margin=0)


def mana_shop(d, dfg, dl_bg, dl_fg, cd, u0, v0, pal, ox, oy, roof_bank=4,
              ridge_dir="nw_se", awning_color="red", extras=("sign", "barrels")):
    """Dual-Layer Sword of Mana Tavern/Shop (3x2, striped awning, hanging signboard, glowing storefront)."""
    du, dv, h_px, pitch = 3, 2, 36, 18
    nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
    d.polygon([(ex, ey), (ex + 18, ey + 9), (sx + 18, sy + 9), (sx, sy)], fill=pal[46])
    _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="plaster")
    mx, my = (wx + sx) // 2, (wy + sy) // 2
    d.polygon([(mx - 7, my - 3), (mx + 5, my + 3), (mx + 5, my - 10), (mx - 7, my - 16)], fill=pal[71], outline=pal[65])
    d.line([(mx - 1, my), (mx - 1, my - 13)], fill=pal[65], width=1)
    _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=7, glowing=True)

    mx0, my0, mx1, my1 = _mana_draw_scalloped_roof_fg(
        dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
        roof_bank=roof_bank, ridge_dir=ridge_dir, roof_style="shingle"
    )
    c_a = pal[115] if awning_color == "red" else pal[57]
    c_b = pal[118] if awning_color == "red" else pal[69]
    c_o = pal[113] if awning_color == "red" else pal[49]
    lk = 8 if awning_color == "red" else 4
    for i in range(6):
        t0 = i / 6.0; t1 = (i + 1) / 6.0
        ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 16
        ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 16
        poly = [(ax0, ay0), (ax1, ay1), (ax1 - 5, ay1 + 7), (ax0 - 5, ay0 + 7)]
        dfg.polygon(poly, fill=c_a if (i % 2 == 0) else c_b, outline=c_o)
        dl_fg.polygon(poly, fill=lk)
    _mana_attach_exterior_props(d, dfg, dl_bg, dl_fg, wx, wy, sx, sy, ex, ey, mx0, my0, mx1, my1, pal, extras=extras)
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, 10, ox, oy, roof_pitch=0, top_margin=0)


def mana_townhouse(d, dfg, dl_bg, dl_fg, cd, u0, v0, pal, ox, oy, roof_bank=4,
                   wall_style="plaster", ridge_dir="nw_se", extras=("chimney", "flowerbox")):
    """Dual-Layer 2-Story Townhouse with upper timber balcony, dormer/chimney & cross-gable variety."""
    du, dv, h_px, pitch = 2, 2, 46, 16
    nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
    d.polygon([(ex, ey), (ex + 20, ey + 10), (sx + 20, sy + 10), (sx, sy)], fill=pal[46])
    _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, 20, pal, wall_style=wall_style)
    _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=True)
    _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=7, glowing=True)

    c_l = pal[69] if wall_style == "stone" else pal[68]
    c_r = pal[68] if wall_style == "stone" else pal[67]
    dfg.polygon([(wx, wy - 20), (sx, sy - 20), (sx, sy - h_px), (wx, wy - h_px)], fill=c_l, outline=pal[65])
    dfg.polygon([(sx, sy - 20), (ex, ey - 20), (ex, ey - h_px), (sx, sy - h_px)], fill=c_r, outline=pal[65])
    dfg.line([(wx, wy - 20), (sx, sy - 20)], fill=pal[70], width=3)
    dfg.line([(sx, sy - 20), (ex, ey - 20)], fill=pal[65], width=3)
    dfg.line([(wx + 2, wy - 25), (sx - 2, sy - 25)], fill=pal[71], width=2)
    _mana_draw_window_bg(dfg, dl_fg, wx, wy, sx, sy, 2, pal, y_off=25, glowing=True)
    _mana_draw_window_bg(dfg, dl_fg, sx, sy, ex, ey, 2, pal, y_off=25, glowing=True)
    mx0, my0, mx1, my1 = _mana_draw_scalloped_roof_fg(
        dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
        roof_bank=roof_bank, ridge_dir=ridge_dir, roof_style="shingle"
    )
    _mana_attach_exterior_props(d, dfg, dl_bg, dl_fg, wx, wy, sx, sy, ex, ey, mx0, my0, mx1, my1, pal, extras=extras)
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, 10, ox, oy, roof_pitch=0, top_margin=0)


def mana_warehouse(d, dfg, dl_bg, dl_fg, cd, u0, v0, pal, ox, oy, roof_bank=4, extras=("barrels",)):
    """Dual-Layer Weathered Timber Dock Warehouse / Barn (walls Prio 3, batten roof Prio 1!)."""
    du, dv, h_px = 2, 2, 34
    nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
    sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
    d.polygon([(ex, ey), (ex + 16, ey + 8), (sx + 16, sy + 8), (sx, sy)], fill=pal[46])
    _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="wood")
    mx, my = (wx + sx) // 2, (wy + sy) // 2
    d.polygon([(mx - 9, my - 5), (mx + 7, my + 3), (mx + 7, my - 12), (mx - 9, my - 20)], fill=pal[51], outline=pal[49])
    d.line([(mx - 9, my - 5), (mx + 7, my - 12)], fill=pal[53], width=1)
    d.line([(mx - 9, my - 20), (mx + 7, my + 3)], fill=pal[53], width=1)
    c_top, c_rim, c_sh, c_ink, lk = (pal[75], pal[76], pal[73], pal[65], 5) if roof_bank == 4 else (pal[57], pal[58], pal[55], pal[49], 4)
    dfg.polygon([(nx, ny - h_px), (ex + 1, ey - h_px), (sx, sy - h_px + 1), (wx - 1, wy - h_px)], fill=c_top, outline=c_ink)
    dfg.line([(nx, ny - h_px + 1), (ex, ey - h_px + 1)], fill=c_rim, width=1)
    dfg.line([(nx, ny - h_px + 1), (wx, wy - h_px + 1)], fill=c_rim, width=1)
    for frac in (0.33, 0.66):
        p0x = int(nx + (ex - nx) * frac); p0y = int(ny + (ey - ny) * frac) - h_px
        p1x = int(wx + (sx - wx) * frac); p1y = int(wy + (sy - wy) * frac) - h_px
        dfg.line([(p0x, p0y), (p1x, p1y)], fill=c_sh, width=1)
    dl_fg.polygon([(nx - 2, ny - h_px - 2), (ex + 2, ey - h_px + 2), (sx + 2, sy - h_px + 2), (wx - 2, wy - h_px + 2)], fill=lk)
    _mana_attach_exterior_props(d, dfg, dl_bg, dl_fg, wx, wy, sx, sy, ex, ey, nx, ny - h_px, sx, sy - h_px, pal, extras=extras)
    mark_iso_prism_solid_px(cd, u0, v0, du, dv, 10, ox, oy, roof_pitch=0, top_margin=0)


def draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, u, v, pal, ox, oy, color="red"):
    """Painterly 2.5D Open-Air Market Stall with striped canopy, wooden counter & goods (16x8 phase snapped)."""
    raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
    cx = (raw_cx // 16) * 16
    cy = (raw_cy // 8) * 8
    d.ellipse([cx - 8, cy - 1, cx + 16, cy + 7], fill=pal[46])
    # Wooden counter base on BG
    d.polygon([(cx - 12, cy - 2), (cx, cy + 4), (cx + 12, cy - 2), (cx, cy - 8)], fill=pal[120], outline=pal[113])
    d.polygon([(cx - 12, cy - 2), (cx, cy + 4), (cx, cy + 9), (cx - 12, cy + 3)], fill=pal[119], outline=pal[113])
    d.polygon([(cx, cy + 4), (cx + 12, cy - 2), (cx + 12, cy + 3), (cx, cy + 9)], fill=pal[119], outline=pal[113])
    # Colorful fruit/goods dabs on counter
    for gx, gy, gc in [(-5, -2, 121), (-1, 0, 116), (3, -2, 122), (0, -4, 115)]:
        d.rectangle([cx + gx, cy + gy, cx + gx + 2, cy + gy + 1], fill=pal[gc])
    # Support poles & walk-behind striped canopy on FG
    dfg.line([(cx - 10, cy - 2), (cx - 10, cy - 16)], fill=pal[113], width=2)
    dfg.line([(cx + 10, cy - 2), (cx + 10, cy - 16)], fill=pal[113], width=2)
    c_a = pal[115] if color == "red" else pal[57]
    c_b = pal[118] if color == "red" else pal[69]
    c_o = pal[113] if color == "red" else pal[49]
    lk = 8 if color == "red" else 4
    dfg.polygon([(cx - 14, cy - 14), (cx, cy - 21), (cx + 14, cy - 14), (cx, cy - 7)], fill=c_a, outline=c_o)
    dfg.line([(cx - 7, cy - 17), (cx + 7, cy - 10)], fill=c_b, width=3)
    dfg.line([(cx - 2, cy - 20), (cx + 11, cy - 13)], fill=c_b, width=2)
    dl_fg.rectangle([cx - 15, cy - 22, cx + 15, cy - 6], fill=lk)
    cd.rectangle([cx - 11, cy - 5, cx + 11, cy + 6], fill=255)


# ==============================================================================
# SWORD OF MANA / MAGICAL VACATION MODULAR 8x8-ALIGNED FOLIAGE STAMP ENGINE
#   - Zero plain circles or per-pixel noise: sculpted 3D scalloped leaf mounds
#   - Consistent upper-left warm key lighting on EVERY individual leaf mound
#   - Gnarled curved trunks, vertical bark ridges, chunky flaring roots & AO pools
#   - Strict 8x8 tile-grid alignment + 16x8/16x16 grass-phase lock + H-flip reuse
#   - Bank 6 & Bank 8 share identical local slots (0..15) -> ZERO VRAM tile bloat!
# ==============================================================================
_MANA_FOLIAGE_STAMPS_CACHE = None


def _sculpt_leaf_mound(grid, w, h, mx, my, rx, ry, lobes, phase, light_boost=0.0, droop=0.14):
    """Paint one organic, scalloped 3D leaf mound with per-mound upper-left warm key lighting
    and painterly 2-3px leaf dabs (NO smooth circles, NO random speckle dithering)."""
    import math
    # 1. Cast deep forest-teal shadow pocket onto already-painted mounds directly below/right
    for y in range(max(0, int(my - ry - 2)), min(h, int(my + ry + 5))):
        for x in range(max(0, int(mx - rx - 2)), min(w, int(mx + rx + 4))):
            dx = (x - (mx + 1.0)) / (rx * 1.02)
            dy = (y - (my + 2.2)) / (ry * 0.98)
            ang = math.atan2(dy, dx)
            scallop = 1.0 + 0.13 * math.cos(lobes * ang + phase) + 0.06 * math.sin((lobes + 2) * ang - phase)
            if dx * dx + dy * dy <= scallop * scallop:
                if grid[y][x] in (3, 4, 5, 6):
                    grid[y][x] = 2
                elif grid[y][x] == 2 and dy > 0.35:
                    grid[y][x] = 1

    # 2. Paint sculpted scalloped mound with oriented 2-3px sunlit leaf-cluster dabs
    for y in range(max(0, int(my - ry - 3)), min(h, int(my + ry + 4))):
        for x in range(max(0, int(mx - rx - 3)), min(w, int(mx + rx + 3))):
            dx = (x - mx) / rx
            dy = (y - my) / ry
            ang = math.atan2(dy, dx)
            scallop = 1.0 + 0.15 * math.cos(lobes * ang + phase) + 0.07 * math.sin((lobes * 2 - 1) * ang + 0.5)
            if dy > 0.2:
                scallop += droop * max(0.0, math.cos(ang * (lobes + 2) + phase))
            r2 = (dx * dx + dy * dy) / (scallop * scallop)
            if r2 > 1.0:
                continue

            lit = (-0.64 * dx - 0.77 * dy) + light_boost
            gx = (x + (y >> 1)) % 4
            gy = (y + (x >> 2)) % 4
            dab_hi = (gx in (0, 1) and gy in (0, 1)) or (gx == 2 and gy == 1)
            dab_sh = (gx == 3 and gy in (2, 3)) or (gx == 2 and gy == 3)
            if dab_hi:
                lit += 0.24
            elif dab_sh:
                lit -= 0.22

            if dy > 0.58 and r2 > 0.55:
                val = 2
            elif lit > 0.62 and r2 < 0.88:
                val = 6
            elif lit > 0.28:
                val = 5
            elif lit > -0.10:
                val = 4
            elif lit > -0.45:
                val = 3
            else:
                val = 2
            grid[y][x] = val


def _apply_foliage_selout(grid, w, h):
    """Apply hue-shifted soft outer outline (cool forest-teal underside/right, emerald top-left)."""
    edges = []
    for y in range(h):
        for x in range(w):
            v = grid[y][x]
            if v in (1, 2, 3, 4, 5, 6):
                empty_u = (y == 0 or grid[y - 1][x] == 0)
                empty_d = (y == h - 1 or grid[y + 1][x] == 0)
                empty_l = (x == 0 or grid[y][x - 1] == 0)
                empty_r = (x == w - 1 or grid[y][x + 1] == 0)
                if empty_u or empty_d or empty_l or empty_r:
                    if empty_d or empty_r:
                        edges.append((x, y, 1))
                    elif v in (5, 6):
                        edges.append((x, y, 3))
                    else:
                        edges.append((x, y, 2))
    for x, y, nv in edges:
        grid[y][x] = nv


def _sculpt_gnarled_trunk(bg_grid, fg_grid, w, bg_h, fg_h, cx, trunk_w, bend_dir=1, hero=False):
    """Sculpt a thick, curved, gnarled trunk with vertical sunlit bark ridges, plum-brown fissures,
    chunky flaring roots, lower-crown peeking branches & a scalloped cool-teal AO ground shadow pool."""
    import math
    sh_cx = cx + (3 if hero else 2)
    sh_cy = bg_h - (7 if hero else 6)
    sh_rx = (19 if hero else 13)
    sh_ry = (6.5 if hero else 5.2)
    for y in range(max(0, int(sh_cy - sh_ry - 2)), bg_h):
        for x in range(max(0, int(sh_cx - sh_rx - 2)), min(w, int(sh_cx + sh_rx + 2))):
            dx = (x - sh_cx) / sh_rx
            dy = (y - sh_cy) / sh_ry
            ang = math.atan2(dy, dx)
            sc = 1.0 + 0.12 * math.cos(7 * ang + 0.4)
            r2 = (dx * dx + dy * dy) / (sc * sc)
            if r2 <= 0.62:
                bg_grid[y][x] = 11
            elif r2 <= 1.0:
                bg_grid[y][x] = 12

    root_y = bg_h - (8 if hero else 7)
    for y in range(0, root_y + 5):
        t = y / max(1.0, float(root_y))
        curve = bend_dir * math.sin(t * math.pi * 1.15) * (2.4 if hero else 1.5)
        flare = (t * t * t) * (5.2 if hero else 3.4) + max(0.0, (0.25 - t)) * (4.0 if hero else 2.5)
        hw = trunk_w * 0.5 + flare
        xc = cx + curve
        x0 = max(1, int(round(xc - hw)))
        x1 = min(w - 2, int(round(xc + hw)))
        for x in range(x0, x1 + 1):
            u = (x - xc) / max(1.0, hw)
            if y > root_y + 1 and abs(u) < 0.22:
                continue
            if x == x0 or x == x1:
                v = 7
            else:
                ridge_phase = int(round((x - curve * 0.7) + (y * 0.12))) % 3
                if u < -0.35:
                    v = 10 if ridge_phase != 2 else 9
                elif u < 0.12:
                    v = 9 if ridge_phase != 0 else 8
                elif u < 0.58:
                    v = 8 if ridge_phase != 1 else 9
                else:
                    v = 8 if u < 0.82 else 7
                if y < 3 and v in (9, 10):
                    v = 8
            bg_grid[y][x] = v

    root_specs = (
        [(-1, 13, 3), (-0.45, 7, 4), (0.35, 8, 4), (1, 13, 3)] if hero
        else [(-1, 9, 3), (0.0, 5, 4), (1, 9, 3)]
    )
    for r_dir, r_len, r_drop in root_specs:
        for step in range(r_len):
            frac = step / max(1.0, float(r_len - 1))
            rx = int(round(cx + r_dir * (trunk_w * 0.35 + step * 0.92)))
            ry = int(round(root_y + frac * r_drop + math.sin(frac * math.pi) * 0.8))
            thick = 2 if frac < 0.65 else 1
            for dy in range(-1, thick + 1):
                yy = ry + dy
                if 0 <= yy < bg_h and 0 <= rx < w:
                    if dy == -1:
                        bg_grid[yy][rx] = 10 if r_dir <= 0 else 9
                    elif dy == 0:
                        bg_grid[yy][rx] = 9 if r_dir <= 0 else 8
                    elif dy == 1:
                        bg_grid[yy][rx] = 8
                    else:
                        bg_grid[yy][rx] = 7

    # Warm chestnut forked bough glimpses tucked under the lower FG canopy
    bough_base_y = fg_h - 1
    boughs = [(-1, 9, 7), (1, 9, 6)] if hero else [(-1, 6, 4), (1, 6, 4)]
    for b_dir, b_len, b_rise in boughs:
        for step in range(b_len):
            frac = step / max(1.0, float(b_len - 1))
            bx = int(round(cx + b_dir * (2 + step * 0.9)))
            by = int(round(bough_base_y - 3 - frac * b_rise))
            if 0 <= by < fg_h and 0 <= bx < w:
                if fg_grid[by][bx] in (0, 1, 2):
                    fg_grid[by][bx] = 9 if b_dir < 0 else 8
                    if by + 1 < fg_h and fg_grid[by + 1][bx] in (0, 1, 2):
                        fg_grid[by + 1][bx] = 7
                    if by - 1 >= 0 and b_dir < 0 and frac < 0.55 and fg_grid[by - 1][bx] in (0, 1, 2):
                        fg_grid[by - 1][bx] = 10


def _sculpt_palm_frond_blade(grid, w, h, hx, hy, dx_end, dy_end, lift, max_thick, lit_bias):
    """Paint a lush, solid, arching tropical palm frond with serrated drooping leaflets & sunlit yellow-lime spine."""
    import math
    steps = 32
    for s in range(steps + 1):
        t = s / float(steps)
        sx = hx + dx_end * t
        sy = hy + dy_end * t - math.sin(t * math.pi) * lift
        env = math.sin(t * math.pi)
        serrate = 0.74 + 0.36 * abs(math.sin(t * math.pi * 6.5))
        thick = max(1, int(round(max_thick * (0.28 + 0.85 * env) * serrate)))
        ix = int(round(sx))
        iy = int(round(sy))
        for dy in range(0, thick + 1):
            yy = iy + dy
            if 0 <= ix < w and 0 <= yy < h:
                if dy == 0:
                    v = 6 if (lit_bias > 0.05 and t < 0.80) else (5 if lit_bias >= -0.10 else 4)
                elif dy == 1:
                    v = 6 if (lit_bias > 0.24 and 0.15 < t < 0.65) else (5 if (lit_bias > 0.0 and t < 0.84) else 4)
                elif dy < thick:
                    v = 4 if lit_bias > -0.05 else 3
                else:
                    v = 2
                grid[yy][ix] = v


def _get_mana_foliage_stamps():
    """Build and cache all 6 deterministic 8x8-tile-aligned Sword of Mana foliage stamps once."""
    global _MANA_FOLIAGE_STAMPS_CACHE
    if _MANA_FOLIAGE_STAMPS_CACHE is not None:
        return _MANA_FOLIAGE_STAMPS_CACHE
    import math

    stamps = {}

    # 1. Standard Oak (32x48 = 4x6 tiles; FG=32x32 top 4 rows, BG=32x24 bottom 3 rows, 8px overlap)
    w, fg_h, bg_h = 32, 32, 24
    fg = [[0] * w for _ in range(fg_h)]
    bg = [[0] * w for _ in range(bg_h)]
    _sculpt_leaf_mound(fg, w, fg_h, 16.0, 23.0, 12.5, 6.2, lobes=7, phase=0.2, light_boost=-0.22, droop=0.18)
    _sculpt_leaf_mound(fg, w, fg_h,  8.5, 17.5,  7.6, 6.6, lobes=6, phase=1.1, light_boost=0.05,  droop=0.14)
    _sculpt_leaf_mound(fg, w, fg_h, 23.5, 18.0,  7.4, 6.4, lobes=6, phase=2.3, light_boost=-0.12, droop=0.14)
    _sculpt_leaf_mound(fg, w, fg_h, 20.5, 10.5,  8.2, 6.5, lobes=7, phase=0.7, light_boost=-0.04, droop=0.10)
    _sculpt_leaf_mound(fg, w, fg_h, 12.5,  9.5,  8.6, 6.8, lobes=7, phase=1.9, light_boost=0.16,  droop=0.10)
    _sculpt_leaf_mound(fg, w, fg_h, 16.0, 16.5,  8.5, 6.0, lobes=6, phase=2.8, light_boost=0.06,  droop=0.16)
    _apply_foliage_selout(fg, w, fg_h)
    _sculpt_gnarled_trunk(bg, fg, w, bg_h, fg_h, cx=15.5, trunk_w=7.5, bend_dir=1, hero=False)
    stamps["oak"] = {
        "w": 32, "h": 48, "fg": fg, "bg": bg, "fg_dy": 0, "bg_dy": 24,
        "trunk_cx": 16, "trunk_cy": 41, "coll_rx": 5, "coll_ry": 4,
        "fruit_pts": [(9, 13), (20, 12), (14, 21), (22, 20), (8, 22)],
    }

    # 2. Hero Gnarled / Cliffside Oak (48x64 = 6x8 tiles; FG=48x48, BG=48x24, 8px overlap)
    w, fg_h, bg_h = 48, 48, 24
    fg = [[0] * w for _ in range(fg_h)]
    bg = [[0] * w for _ in range(bg_h)]
    _sculpt_leaf_mound(fg, w, fg_h, 24.0, 35.5, 19.0, 8.2, lobes=9, phase=0.3, light_boost=-0.24, droop=0.22)
    _sculpt_leaf_mound(fg, w, fg_h, 11.5, 27.5, 10.8, 8.8, lobes=7, phase=1.2, light_boost=0.04,  droop=0.16)
    _sculpt_leaf_mound(fg, w, fg_h, 36.5, 28.0, 10.5, 8.6, lobes=7, phase=2.4, light_boost=-0.14, droop=0.16)
    _sculpt_leaf_mound(fg, w, fg_h, 31.0, 16.5, 12.0, 9.2, lobes=8, phase=0.8, light_boost=-0.04, droop=0.12)
    _sculpt_leaf_mound(fg, w, fg_h, 17.5, 14.0, 12.6, 9.8, lobes=8, phase=2.0, light_boost=0.18,  droop=0.10)
    _sculpt_leaf_mound(fg, w, fg_h, 23.5, 25.0, 12.8, 8.6, lobes=7, phase=2.9, light_boost=0.08,  droop=0.18)
    _apply_foliage_selout(fg, w, fg_h)
    _sculpt_gnarled_trunk(bg, fg, w, bg_h, fg_h, cx=23.5, trunk_w=10.0, bend_dir=-1, hero=True)
    stamps["hero_oak"] = {
        "w": 48, "h": 64, "fg": fg, "bg": bg, "fg_dy": 0, "bg_dy": 40,
        "trunk_cx": 24, "trunk_cy": 56, "coll_rx": 7, "coll_ry": 5,
        "fruit_pts": [(14, 17), (31, 18), (11, 29), (24, 28), (35, 30), (19, 36)],
    }

    # 3. Tropical Coastal Palm (32x48 = 4x6 tiles; FG=32x32, BG=32x24, seamless trunk continuity!)
    w, fg_h, bg_h = 32, 32, 24
    fg = [[0] * w for _ in range(fg_h)]
    bg = [[0] * w for _ in range(bg_h)]
    sh_cx, sh_cy = 18.0, 18.5
    for y in range(13, 24):
        for x in range(3, 31):
            dx = (x - sh_cx) / 12.5
            dy = (y - sh_cy) / 4.6
            ang = math.atan2(dy, dx)
            star = 0.82 + 0.24 * math.cos(5 * ang + 0.4)
            r2 = (dx * dx + dy * dy) / (star * star)
            if r2 <= 0.55:
                bg[y][x] = 11
            elif r2 <= 1.0:
                bg[y][x] = 12

    def _draw_palm_trunk(grid, y0, y1, g_off):
        # Smooth cubic Bezier / cosine arc with zero mid-trunk kink & seamless BG/FG join
        for y in range(y0, y1):
            gy = g_off + y  # Global y in 14..43 across full 32x48 stamp!
            t = max(0.0, min(1.0, (gy - 14.0) / 29.0))
            smooth_arc = 0.5 - 0.5 * math.cos(t * math.pi)
            xc = 15.5 + 0.5 * t + 2.85 * (smooth_arc ** 0.92)
            hw = 1.55 + 1.05 * (t ** 1.25) + 2.25 * (t ** 3.2)
            rb = (gy + int(round(t * 1.5))) % 3
            x0 = max(1, int(round(xc - hw)))
            x1 = min(w - 2, int(round(xc + hw)))
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    v = 7
                elif rb == 0:
                    v = 8 if x > xc - 0.3 else 9
                elif x < xc - 0.15:
                    v = 10 if rb == 1 else 9
                else:
                    v = 9 if rb == 1 else 8
                grid[y][x] = v

    # FG covers global y=0..31; BG covers global y=24..47 -> exact seamless overlap on y=24..31!
    _draw_palm_trunk(bg, 0, 20, 24)
    _draw_palm_trunk(fg, 14, 32, 0)
    hx, hy = 15.5, 13.0
    # Upper fronds get rich sunlit yellow-lime highlights (slots 5 & 6) along upper spines!
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy, -13.0, -5.8, 6.6, 4.2,  0.44)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy,  12.5, -5.2, 6.0, 4.0,  0.30)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy, -14.0,  6.2, 7.8, 4.4,  0.24)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy,  14.0,  6.2, 7.2, 4.4,  0.04)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy,  -8.5, 11.5, 5.2, 4.2,  0.14)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy,   9.0, 11.5, 4.8, 4.2, -0.06)
    _apply_foliage_selout(fg, w, fg_h)
    for cx_c, cy_c in ((13, 15), (17, 15), (15, 16)):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    fg[cy_c + dy][cx_c + dx] = 10 if (dx < 0 or dy < 0) else (9 if dx == 0 and dy == 0 else 7)
    stamps["palm"] = {
        "w": 32, "h": 48, "fg": fg, "bg": bg, "fg_dy": 0, "bg_dy": 24,
        "trunk_cx": 16, "trunk_cy": 41, "coll_rx": 5, "coll_ry": 4,
        "fruit_pts": [],
    }

    # 4. Potted Deck Palm (24x32 = 3x4 tiles; FG=24x16 fanned fronds, BG=24x16 terracotta/brass planter)
    w, fg_h, bg_h = 24, 16, 16
    fg = [[0] * w for _ in range(fg_h)]
    bg = [[0] * w for _ in range(bg_h)]
    for y in range(10, 16):
        for x in range(4, 22):
            dx = (x - 13.0) / 8.5
            dy = (y - 12.6) / 3.0
            if dx * dx + dy * dy <= 1.0:
                bg[y][x] = 11 if dx * dx + dy * dy <= 0.52 else 12
    for y in range(2, 14):
        t = (y - 2) / 11.0
        hw = 5.6 - t * 1.6
        x0 = int(round(11.5 - hw))
        x1 = int(round(11.5 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 13:
                bg[y][x] = 7
            elif y in (2, 3):
                bg[y][x] = 10 if x < 13 else 9
            elif y == 4:
                bg[y][x] = 7
            else:
                bg[y][x] = 10 if x < x0 + 3 else (9 if x < 13 else 8)
    for x in range(7, 16):
        bg[1][x] = 7
    bg[0][10] = 3; bg[0][11] = 4; bg[0][12] = 3; bg[0][13] = 2
    hx, hy = 11.5, 13.5
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy, -9.5, -2.0, 5.2, 3.2,  0.20)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy,  9.5, -2.0, 5.0, 3.2, -0.10)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy, -7.5, -8.5, 4.2, 3.2,  0.24)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy,  7.5, -8.0, 4.0, 3.0,  0.00)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy, -2.5, -9.5, 2.2, 2.8,  0.26)
    _sculpt_palm_frond_blade(fg, w, fg_h, hx, hy,  3.0, -9.0, 2.0, 2.6,  0.05)
    _apply_foliage_selout(fg, w, fg_h)
    stamps["potted_palm"] = {
        "w": 24, "h": 32, "fg": fg, "bg": bg, "fg_dy": 0, "bg_dy": 16,
        "trunk_cx": 12, "trunk_cy": 26, "coll_rx": 5, "coll_ry": 4,
        "fruit_pts": [],
    }

    # 5. Trimmed Courtyard Cypress / Greenery (16x24 = 2x3 tiles; FG=16x16, BG=16x16, 8px overlap)
    w, fg_h, bg_h = 16, 16, 16
    fg = [[0] * w for _ in range(fg_h)]
    bg = [[0] * w for _ in range(bg_h)]
    for y in range(10, 16):
        for x in range(1, 16):
            dx = (x - 8.5) / 7.2
            dy = (y - 12.6) / 2.8
            if dx * dx + dy * dy <= 1.0:
                bg[y][x] = 11 if dx * dx + dy * dy <= 0.55 else 12
    for y in range(7, 13):
        for x in range(5, 11):
            bg[y][x] = 7 if (x in (5, 10) or y == 12) else (10 if x == 6 else (9 if x < 9 else 8))
    _sculpt_leaf_mound(fg, w, fg_h, 8.0, 11.2, 6.2, 4.2, lobes=6, phase=0.5, light_boost=-0.08, droop=0.12)
    _sculpt_leaf_mound(fg, w, fg_h, 7.6,  6.8, 5.2, 4.4, lobes=6, phase=1.7, light_boost=0.14,  droop=0.10)
    _sculpt_leaf_mound(fg, w, fg_h, 7.2,  3.6, 3.4, 3.0, lobes=5, phase=0.9, light_boost=0.22,  droop=0.08)
    _apply_foliage_selout(fg, w, fg_h)
    stamps["hedge"] = {
        "w": 16, "h": 24, "fg": fg, "bg": bg, "fg_dy": 0, "bg_dy": 8,
        "trunk_cx": 8, "trunk_cy": 19, "coll_rx": 5, "coll_ry": 4,
        "fruit_pts": [],
    }

    # 6. Scalloped Leafy Meadow Shrub (24x16 = 3x2 tiles; BG only)
    w, h = 24, 16
    bg = [[0] * w for _ in range(h)]
    for y in range(10, 16):
        for x in range(3, 23):
            dx = (x - 13.0) / 9.5
            dy = (y - 12.8) / 2.8
            if dx * dx + dy * dy <= 1.0:
                bg[y][x] = 11 if dx * dx + dy * dy <= 0.55 else 12
    _sculpt_leaf_mound(bg, w, h,  7.5, 8.5, 5.8, 4.6, lobes=6, phase=0.8, light_boost=0.06, droop=0.10)
    _sculpt_leaf_mound(bg, w, h, 16.0, 8.8, 5.6, 4.4, lobes=6, phase=2.0, light_boost=-0.10, droop=0.10)
    _sculpt_leaf_mound(bg, w, h, 11.5, 6.2, 6.4, 4.8, lobes=6, phase=1.4, light_boost=0.16, droop=0.12)
    _apply_foliage_selout(bg, w, h)
    stamps["shrub"] = {
        "w": 24, "h": 16, "fg": None, "bg": bg, "fg_dy": 0, "bg_dy": 0,
        "trunk_cx": 12, "trunk_cy": 11, "coll_rx": 6, "coll_ry": 4,
        "fruit_pts": [(7, 6), (14, 5), (11, 9)],
    }

    _MANA_FOLIAGE_STAMPS_CACHE = stamps
    return stamps


def stamp_mana_foliage(img, fg_img, lock_bg, lock_fg, cd, u, v, pal, ox, oy,
                       kind="oak", bank_idx=6, flip_x=False, fruit=False,
                       snap_x=16, snap_y=8, lock_bg_tiles=True):
    """Stamp an 8x8 tile-grid-aligned Sword of Mana foliage asset onto BG (trunk/roots/AO)
    and FG (walk-behind overhanging canopy) with strict narrow trunk-base collision only!"""
    st = _get_mana_foliage_stamps()[kind]
    W, H = img.size
    cx, cy = iso_to_px(u, v, ox, oy)
    sw, sh = st["w"], st["h"]

    # Snap top-left corner cleanly to the GBA 8x8 tile grid (and 16x8 / 16x16 terrain phase!)
    raw_x0 = cx - st["trunk_cx"]
    raw_y0 = cy - st["trunk_cy"]
    x0 = int(round(raw_x0 / float(snap_x))) * snap_x
    y0 = int(round(raw_y0 / float(snap_y))) * snap_y

    base_col = bank_idx * 16
    lock_val = bank_idx + 1
    bg_px = img.load()
    lb_px = lock_bg.load()

    def blit_matrix(mat, dst_px, dst_lock_px, off_y, do_lock, fruit_pts, do_flip):
        mh = len(mat)
        mw = len(mat[0])
        touched_tiles = set()
        for ry in range(mh):
            yy = y0 + off_y + ry
            if yy < 0 or yy >= H:
                continue
            row = mat[ry]
            for rx in range(mw):
                val = row[mw - 1 - rx] if do_flip else row[rx]
                if val == 0:
                    continue
                xx = x0 + rx
                if xx < 0 or xx >= W:
                    continue
                dst_px[xx, yy] = pal[base_col + val]
                touched_tiles.add((xx >> 3, yy >> 3))
        if fruit and fruit_pts:
            for fx, fy in fruit_pts:
                px_x = (mw - 1 - fx) if do_flip else fx
                xx = x0 + px_x
                yy = y0 + off_y + fy
                if 1 <= xx < W - 1 and 1 <= yy < H - 1:
                    dst_px[xx, yy] = pal[base_col + 15]
                    dst_px[xx + 1, yy] = pal[base_col + 15]
                    dst_px[xx, yy + 1] = pal[base_col + 15]
                    dst_px[xx + 1, yy + 1] = pal[base_col + 15]
                    dst_px[xx, yy] = pal[base_col + 6]
        if do_lock and dst_lock_px is not None:
            for tx, ty in touched_tiles:
                tx0, ty0 = tx << 3, ty << 3
                for dy in range(8):
                    for dx in range(8):
                        dst_lock_px[tx0 + dx, ty0 + dy] = lock_val

    # 1. Grounded BG layer: unflipped gnarled trunk/roots/AO -> 100% 16x8 grass-phase tile reuse!
    blit_matrix(st["bg"], bg_px, lb_px, st["bg_dy"], lock_bg_tiles,
                st["fruit_pts"] if st["fg"] is None else [], False)

    # 2. Walk-behind FG overhang layer: H-flipped lush multi-mound canopy / arching palm fronds!
    if st["fg"] is not None and fg_img is not None:
        blit_matrix(st["fg"], fg_img.load(), lock_fg.load(), st["fg_dy"], True, st["fruit_pts"], flip_x)

    # 3. Narrow trunk-base collision ONLY (100% walk-behind treetop overhang, zero BFS disruption!)
    tcx = x0 + st["trunk_cx"]
    tcy = y0 + st["trunk_cy"]
    cd.ellipse([tcx - st["coll_rx"], tcy - st["coll_ry"], tcx + st["coll_rx"], tcy + st["coll_ry"]], fill=255)


def mana_tree(d, dfg, dl_bg, dl_fg, cd, u, v, pal, ox, oy, fruit=False,
              img=None, fg_img=None, lock_bg=None, lock_fg=None,
              kind="oak", bank_idx=6, flip_x=False, snap_x=16, snap_y=8):
    """Painterly Sword of Mana Modular Tree (strictly 8x8 tile-aligned, walk-behind FG canopy)."""
    stamp_mana_foliage(
        img, fg_img, lock_bg, lock_fg, cd, u, v, pal, ox, oy,
        kind=kind, bank_idx=bank_idx, flip_x=flip_x, fruit=fruit,
        snap_x=snap_x, snap_y=snap_y, lock_bg_tiles=True
    )


def mana_palm(d, dfg, dl_bg, dl_fg, cd, u, v, pal, ox, oy,
              img=None, fg_img=None, lock_bg=None, lock_fg=None,
              bank_idx=6, flip_x=False, snap_x=16, snap_y=8):
    """Magical Vacation / Sword of Mana Tropical Coastal Palm (8x8 tile-aligned, walk-behind fronds)."""
    stamp_mana_foliage(
        img, fg_img, lock_bg, lock_fg, cd, u, v, pal, ox, oy,
        kind="palm", bank_idx=bank_idx, flip_x=flip_x, fruit=False,
        snap_x=snap_x, snap_y=snap_y, lock_bg_tiles=True
    )


def mana_lamp(d, dfg, dl_bg, dl_fg, cd, u, v, pal, ox, oy):
    """8x8-snapped Iron Streetlamp (post Prio 3, animated Bank 5 glowing lantern head Prio 1 -> 100% tile reuse!)."""
    raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
    cx = ((raw_cx + 4) // 16) * 16 + 8
    cy = ((raw_cy + 4) // 8) * 8 + 4
    d.ellipse([cx - 3, cy - 1, cx + 7, cy + 3], fill=pal[82])
    d.rectangle([cx - 2, cy - 12, cx + 2, cy + 1], fill=pal[81])
    dfg.rectangle([cx - 1, cy - 22, cx + 1, cy - 12], fill=pal[81])
    dfg.polygon([(cx - 5, cy - 25), (cx, cy - 29), (cx + 5, cy - 25)], fill=pal[81])
    dfg.rectangle([cx - 4, cy - 25, cx + 4, cy - 18], fill=pal[92], outline=pal[81])
    dfg.rectangle([cx - 2, cy - 24, cx + 2, cy - 20], fill=pal[94])
    dfg.point([(cx - 3, cy - 20), (cx + 3, cy - 20)], fill=pal[91])
    dl_fg.rectangle([cx - 8, cy - 32, cx + 7, cy - 13], fill=6)
    cd.rectangle([cx - 4, cy - 3, cx + 4, cy + 3], fill=255)


def scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=19):
    """Scatter 16x8-phase-locked Sword of Mana meadow daisies & poppies (100% tile reuse, zero tile bloat)."""
    for (u, v), k in cell_kinds.items():
        if k != "grass":
            continue
        if (u & 1) != (v & 1):
            continue
        h = (u * 17 + v * 11) % mod_step
        if h == 0:
            cx, cy = iso_to_px(u, v, ox, oy)
            sx = (cx // 16) * 16 + 1
            sy = (cy // 8) * 8 + 1
            d.point([(sx + 1, sy + 1), (sx + 3, sy + 1), (sx + 2, sy), (sx + 2, sy + 2)], fill=pal[10])
            d.point([(sx + 2, sy + 1)], fill=pal[11])
        elif h == 5:
            cx, cy = iso_to_px(u, v, ox, oy)
            sx = (cx // 16) * 16 + 9
            sy = (cy // 8) * 8 + 1
            d.rectangle([sx + 1, sy + 1, sx + 2, sy + 2], fill=pal[12])
            d.point([(sx + 1, sy + 1)], fill=pal[10])


def mana_bush(img, lock_bg, cd, u, v, pal, ox, oy, bank_idx=6, flip_x=False, blossoms=True, snap_x=16, snap_y=8):
    stamp_mana_foliage(
        img, None, lock_bg, None, cd, u, v, pal, ox, oy,
        kind="shrub", bank_idx=bank_idx, flip_x=flip_x, fruit=blossoms,
        snap_x=snap_x, snap_y=snap_y, lock_bg_tiles=True
    )


# ==============================================================================
# ISLAND 2: SHELLS TOWN (1024x1024 — Sword of Mana Dual-Layer 4bpp + Spiral Shell Towers!)
# ==============================================================================
def build_iso_shells_town(_legacy_pal=None):
    """Enlarged 1536x1536 Shells Town (same character scale, grander town & 153rd Marine Base!)."""
    pal = make_mana_island_palette("shells")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    # Grand 1536x1536 Shells Town Island Footprint (u in 14..64, v in 14..66)
    land = set()
    for u in range(14, 65):
        for v in range(14, 67):
            s = u + v; diff = u - v
            if 36 <= s <= 122 and -32 <= diff <= 32:
                if u >= 59 and v >= 48:
                    continue
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=16)

    def is_upper_plateau(u, v): return (18 <= u <= 48) and (16 <= v <= 36)
    def is_exec_yard(u, v): return (22 <= u <= 36) and (40 <= v <= 54)
    def is_town_road(u, v):
        return (40 <= u <= 43 and 36 <= v <= 60) or (49 <= v <= 51 and 40 <= u <= 59) or (45 <= v <= 48 and 36 <= u <= 40)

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
    # SE Harbor Wooden Pier (u=59..66, v=49..52)
    for u in range(59, 67):
        for v in range(49, 52):
            cell_kinds[(u, v)] = "plank"
    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "shells")
    scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=15)

    p_n = iso_to_px(66.5, 48.5, ox, oy); p_e = iso_to_px(66.5, 51.5, ox, oy); p_w = iso_to_px(58.5, 51.5, ox, oy)
    d.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=pal[52], outline=pal[49])
    d.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=pal[51], outline=pal[49])
    dl_bg.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=4)
    dl_bg.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=4)
    mark_ground_px(57, 49, 10, 3, 0)

    def draw_mana_hq_barracks(u0, v0):
        du, dv, h_px = 4, 3, 36
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 22, ey + 11), (sx + 22, sy + 11), (sx, sy)], fill=pal[66])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[68], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[67], outline=pal[65])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 5), (wx, wy - 5)], fill=pal[66], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 5), (sx, sy - 5)], fill=pal[66], outline=pal[65])
        _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, 3, pal, y_off=8, glowing=False)
        _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, 3, pal, y_off=21, glowing=False)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=8, glowing=False)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=21, glowing=False)
        dfg.polygon([(nx, ny - h_px), (ex + 1, ey - h_px), (sx, sy - h_px + 1), (wx - 1, wy - h_px)], fill=pal[57], outline=pal[49])
        dfg.line([(nx, ny - h_px + 1), (ex, ey - h_px + 1)], fill=pal[58], width=2)
        dfg.line([(nx, ny - h_px + 1), (wx, wy - h_px + 1)], fill=pal[58], width=1)
        dl_fg.polygon([(nx - 2, ny - h_px - 2), (ex + 2, ey - h_px + 2), (sx + 2, sy - h_px + 2), (wx - 2, wy - h_px + 2)], fill=4)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 14, ox, oy, roof_pitch=0, top_margin=0)

    def draw_colossal_shell_tower_mana(u, v, n_bands, with_flag=False):
        cx, cy = iso_to_px(u, v, ox, oy)
        total_h = n_bands * 30
        r_top = 4
        r_bot = 16 + n_bands * 6
        top_y = cy - 6 - total_h
        base_y = cy - 6

        hb = r_bot; qb = max(6, r_bot - 12)
        d.polygon([(cx - hb, base_y), (cx - qb, base_y + 7), (cx - qb, base_y + 13), (cx - hb, base_y + 6)], fill=pal[69], outline=pal[65])
        d.rectangle([cx - qb, base_y + 7, cx + qb - 1, base_y + 13], fill=pal[68], outline=pal[65])
        d.polygon([(cx + qb, base_y + 7), (cx + hb - 1, base_y), (cx + hb - 1, base_y + 6), (cx + qb, base_y + 13)], fill=pal[67], outline=pal[65])

        bg_px = img.load()
        fg_px = fg.load()
        split_y = base_y - 24
        cone_poly = [
            (cx - r_top, top_y), (cx + r_top, top_y),
            (cx + r_bot, base_y), (cx + qb, base_y + 7),
            (cx - qb, base_y + 7), (cx - r_bot, base_y)
        ]

        for y in range(top_y, base_y + 8):
            dy = y - top_y
            t = dy / max(1, total_h)
            hw = int(round(r_top + (r_bot - r_top) * t))
            qw = max(2, hw - 12)
            x0 = cx - hw; x1 = cx + hw - 1
            for x in range(x0, x1 + 1):
                dx = x - cx; adx = -dx if dx < 0 else dx
                y_bot = (base_y + 7) if adx <= qw else (base_y + 7 - ((adx - qw) >> 1))
                if y > y_bot:
                    continue
                if x <= x0 + 1 or x >= x1 - 1 or y >= y_bot - 1 or y <= top_y + 1:
                    c = pal[49]
                else:
                    if x < x0 + max(3, hw // 3): c = pal[58]
                    elif x < cx + 2: c = pal[57]
                    elif x < x1 - max(3, hw // 3): c = pal[56]
                    else: c = pal[55]
                    ph = (y + (x >> 1)) & 15
                    if ph in (0, 1): c = pal[49]
                    elif ph == 2: c = pal[55]
                    elif ph in (14, 15): c = pal[58]
                bg_px[x, y] = c
                if y < split_y:
                    fg_px[x, y] = c

        dl_bg.polygon(cone_poly, fill=4)
        dl_fg.polygon([(cx - r_top - 2, top_y - 2), (cx + r_top + 2, top_y - 2),
                       (cx + r_bot, split_y), (cx - r_bot, split_y)], fill=4)

        dfg.polygon([(cx - 5, top_y + 1), (cx, top_y - 7), (cx + 5, top_y + 1)], fill=pal[63], outline=pal[49])
        if with_flag:
            fx, fy = cx, top_y - 7
            dfg.line([(fx, fy), (fx, fy - 20)], fill=pal[49], width=2)
            dfg.polygon([(fx, fy - 20), (fx + 20, fy - 16), (fx + 17, fy - 10), (fx, fy - 10)], fill=pal[62], outline=pal[49])
            dfg.line([(fx + 3, fy - 15), (fx + 8, fy - 13), (fx + 13, fy - 15)], fill=pal[56], width=2)
            dl_fg.rectangle([fx - 3, fy - 22, fx + 22, top_y + 2], fill=4)
            # Grand arched Marine Tower Entrance Gate at the front plinth!
            d.rectangle([cx - 10, base_y - 8, cx + 10, base_y + 13], fill=pal[68], outline=pal[65])
            d.rectangle([cx - 7, base_y - 5, cx + 7, base_y + 13], fill=pal[49], outline=pal[65])
            d.rectangle([cx - 5, base_y - 3, cx + 5, base_y + 12], fill=pal[51], outline=pal[49])
            d.line([(cx, base_y - 3), (cx, base_y + 12)], fill=pal[49], width=1)
            d.point([(cx - 2, base_y + 5), (cx + 2, base_y + 5)], fill=pal[63])
            d.rectangle([cx - 11, base_y - 10, cx + 11, base_y - 7], fill=pal[63], outline=pal[49])
            dl_bg.rectangle([cx - 12, base_y - 11, cx + 12, base_y + 14], fill=4)
        else:
            dl_fg.rectangle([cx - 6, top_y - 9, cx + 6, top_y + 2], fill=4)

        cd.rectangle([cx - r_bot + 4, base_y - 10, cx + r_bot - 4, base_y + 11], fill=255)

    def draw_iso_wall(u0, v0, du, dv, h_px=18):
        draw_iso_prism(d, u0, v0, du, dv, h_px, pal[69], pal[68], pal[67], pal[65], ox, oy)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=0, top_margin=1)

    objs = []
    # Grand Upper 153rd Marine Base Barracks & 3 Spiral Shell Towers
    objs.append((38, lambda: draw_mana_hq_barracks(20, 21)))
    objs.append((46, lambda: draw_mana_hq_barracks(20, 29)))
    objs.append((51, lambda: draw_mana_hq_barracks(26, 29)))
    objs.append((54, lambda: draw_colossal_shell_tower_mana(32, 26, 4, with_flag=True)))
    objs.append((64, lambda: draw_colossal_shell_tower_mana(42, 27, 3, with_flag=False)))
    objs.append((69, lambda: draw_colossal_shell_tower_mana(39, 33, 2, with_flag=False)))

    # Marine Base Perimeter Wall & Grand Stairway Opening
    objs.append((58, lambda: draw_iso_wall(19, 36, 20, 2, 18)))
    objs.append((60, lambda: mark_ground_px(40, 34, 4, 6, 0)))

    # Expanded Execution Yard Walls & Raised Wooden Dais (NO duplicate cross!)
    objs.append((66, lambda: draw_iso_wall(20, 39, 2, 16, 18)))
    def draw_zoro_platform():
        draw_iso_prism(d, 28, 46, 3, 3, 8, pal[53], pal[52], pal[51], pal[49], ox, oy)
        mark_iso_prism_solid_px(cd, 28, 46, 3, 3, 8, ox, oy, roof_pitch=0, top_margin=1)
    objs.append((74, draw_zoro_platform))
    objs.append((80, lambda: draw_iso_wall(22, 54, 14, 2, 18)))

    # Expanded Lower Shells Town Market District & Food Foo Tavern!
    objs.append((86, lambda: mana_townhouse(d, dfg, dl_bg, dl_fg, cd, 46, 39, pal, ox, oy, 3, "stone", "nw_se", ("chimney", "flowerbox"))))
    objs.append((91, lambda: mana_townhouse(d, dfg, dl_bg, dl_fg, cd, 52, 39, pal, ox, oy, 4, "plaster", "ne_sw", ("chimney", "smoke", "ivy"))))
    objs.append((94, lambda: mana_shop(d, dfg, dl_bg, dl_fg, cd, 46, 45, pal, ox, oy, 4, "nw_se", "red", ("sign", "barrels"))))  # Food Foo Tavern!
    objs.append((99, lambda: mana_cottage(d, dfg, dl_bg, dl_fg, cd, 53, 45, pal, ox, oy, 3, "stone", False, "ne_sw", "shingle", ("awning_blue", "flowerbox"))))
    objs.append((104, lambda: mana_townhouse(d, dfg, dl_bg, dl_fg, cd, 46, 53, pal, ox, oy, 4, "plaster", "nw_se", ("chimney", "flowerbox"))))
    objs.append((108, lambda: mana_warehouse(d, dfg, dl_bg, dl_fg, cd, 52, 53, pal, ox, oy, 4, ("barrels", "firewood"))))
    objs.append((98, lambda: mana_cottage(d, dfg, dl_bg, dl_fg, cd, 36, 57, pal, ox, oy, 4, "plaster", True, "nw_se", "thatch", ("chimney", "ivy", "arched"))))
    objs.append((101, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 44, 52, pal, ox, oy, "blue")))
    objs.append((103, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 49, 52, pal, ox, oy, "red")))

    for lu, lv in [(41, 47), (41, 53), (45, 50), (54, 50)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    shells_oaks = [
        (51, 26, "hero_oak", 6, False), (55, 31, "oak", 6, True),
        (52, 34, "oak", 6, False),      (29, 58, "hero_oak", 6, True),
        (18, 46, "oak", 6, False),      (50, 58, "oak", 6, True),
        (57, 42, "hero_oak", 6, True),
    ]
    for tu, tv, knd, b_idx, flp in shells_oaks:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv, knd=knd, b_idx=b_idx, flp=flp:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy,
                                            kind=knd, bank_idx=b_idx, flip_x=flp, snap_x=16, snap_y=8)))
    for idx_h, (hu, hv) in enumerate([(38, 35), (45, 35), (38, 39), (45, 39)]):
        objs.append((hu + hv + 1, lambda hu=hu, hv=hv, idx_h=idx_h:
                     stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, hu, hv, pal, ox, oy,
                                        kind="hedge", bank_idx=8, flip_x=(idx_h % 2 == 1), snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(57, 49, 10, 3, 0)

    save_bg_4bpp_multibank("bg_shells_town", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_shells_town_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    # World coords = iso_to_px(u, v, 768, 48) - (768, 768)
    # Harbor Pier (61, 50) -> (176, 168)
    # Food Foo Tavern (47, 48) -> (-16, 40)
    # Execution Yard (33, 47) -> (-224, -80) [Platform at (29.5, 47.5) -> (-288, -104)]
    # Tallest Marine Tower Gate (32, 28) -> (64, -240)
    verify_bfs_walkability("Shells Town 1536", rows, 192, 176, 168, [
        ("Harbor Pier", 176, 168),
        ("Food Foo Tavern", -16, 40),
        ("Exec Yard", -224, -80),
        ("Tower Gate", 64, -240),
    ])
    return rows


# ==============================================================================
# ISLAND 3: ORANGE TOWN (1536x1536 — Sword of Mana Dual-Layer 4bpp + Walk-Behind!)
# ==============================================================================
def build_iso_orange_town_1536(_legacy_pal=None):
    pal = make_mana_island_palette("orange")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    land = set()
    for u in range(18, 66):
        for v in range(18, 66):
            s = u + v; diff = u - v
            if 44 <= s <= 122 and -32 <= diff <= 32:
                if u >= 58 and v >= 42:
                    continue
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=12)

    def is_town_paved(u, v):
        return (25 <= u <= 57 and 24 <= v <= 54) or (29 <= u <= 32 and 53 <= v <= 58) or (48 <= u <= 58 and 48 <= v <= 56)
    def is_sandy_beach(u, v):
        return (v >= 56) or (u >= 59 and v >= 38) or any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))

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
    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "orange")
    scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=17)

    p_n = iso_to_px(67.5, 47.5, ox, oy); p_e = iso_to_px(67.5, 50.5, ox, oy); p_w = iso_to_px(51.5, 50.5, ox, oy)
    d.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=pal[52], outline=pal[49])
    d.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=pal[51], outline=pal[49])
    dl_bg.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=4)
    dl_bg.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=4)
    mark_ground_px(51, 48, 17, 3, 0)

    def draw_buggy_town_hall_mana(u0, v0):
        du, dv, h_px = 4, 3, 32
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 24, ey + 12), (sx + 24, sy + 12), (sx, sy)], fill=pal[46])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[69], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[68], outline=pal[65])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 5), (wx, wy - 5)], fill=pal[66], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 5), (sx, sy - 5)], fill=pal[66], outline=pal[65])
        _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, 3, pal, y_off=7, glowing=True)
        _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, 3, pal, y_off=20, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=7, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=20, glowing=True)
        # Walk-behind Sea-Teal Roof + White Dome Cupola + Gold Finial on Prio 1 (Bank 3)
        dfg.polygon([(nx, ny - h_px), (ex + 2, ey - h_px), (sx, sy - h_px + 2), (wx - 2, wy - h_px)], fill=pal[57], outline=pal[49])
        dfg.line([(nx, ny - h_px + 1), (ex, ey - h_px + 1)], fill=pal[58], width=2)
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
        dfg.rectangle([rcx - 12, rcy - 16, rcx + 12, rcy + 2], fill=pal[62], outline=pal[49])
        dfg.ellipse([rcx - 14, rcy - 26, rcx + 14, rcy - 12], fill=pal[62], outline=pal[49])
        dfg.ellipse([rcx - 6, rcy - 30, rcx + 6, rcy - 22], fill=pal[63], outline=pal[49])
        dl_fg.rectangle([wx - 6, rcy - 32, ex + 6, sy - h_px + 4], fill=4)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 12, ox, oy, roof_pitch=0, top_margin=0)

    def draw_buggy_big_top_ship_mana(u0, v0):
        """Tapered Pirate Galleon Hull + Surf Collar + Buggy's Striped Big Top Tent (no floating brown box!)."""
        bx, by = iso_to_px(u0 + 2, v0 + 1, ox, oy)
        d.ellipse([bx - 54, by - 14, bx + 54, by + 24], fill=pal[24])
        d.ellipse([bx - 50, by - 12, bx + 50, by + 21], fill=pal[23])

        hull_deck = [(bx - 48, by + 4), (bx - 22, by - 14), (bx + 42, by - 16), (bx + 48, by - 2), (bx + 18, by + 14), (bx - 26, by + 14)]
        hull_side = [(bx - 48, by + 4), (bx - 26, by + 14), (bx + 18, by + 14), (bx + 48, by - 2),
                     (bx + 44, by + 10), (bx + 16, by + 22), (bx - 24, by + 22), (bx - 44, by + 12)]
        d.polygon(hull_side, fill=pal[51], outline=pal[49])
        d.line([(bx - 44, by + 9), (bx - 24, by + 18), (bx + 16, by + 18), (bx + 45, by + 5)], fill=pal[52], width=2)
        d.polygon(hull_deck, fill=pal[53], outline=pal[49])
        d.polygon([(bx + 20, by - 15), (bx + 42, by - 16), (bx + 48, by - 4), (bx + 26, by - 3)], fill=pal[54], outline=pal[49])
        dl_bg.rectangle([bx - 52, by - 18, bx + 52, by + 24], fill=4)

        cx, cy = bx + 2, by - 2
        r, hw, hp = 18, 10, 38
        dfg.rectangle([cx - r, cy - hw, cx + r, cy], fill=pal[115], outline=pal[113])
        for off in (-12, -2, 8):
            dfg.rectangle([cx + off, cy - hw, cx + off + 5, cy], fill=pal[118])
        dfg.polygon([(cx - r, cy - hw), (cx, cy - hp), (cx + r, cy - hw)], fill=pal[115], outline=pal[113])
        dfg.polygon([(cx - 9, cy - hw), (cx, cy - hp), (cx - 1, cy - hw)], fill=pal[118], outline=pal[113])
        dfg.polygon([(cx + 4, cy - hw), (cx, cy - hp), (cx + 11, cy - hw)], fill=pal[118], outline=pal[113])
        dfg.line([(cx, cy - hp), (cx, cy - hp - 10)], fill=pal[113], width=2)
        dfg.polygon([(cx, cy - hp - 10), (cx + 12, cy - hp - 7), (cx, cy - hp - 4)], fill=pal[121], outline=pal[113])
        fx, fy = bx - 44, by + 2
        dfg.ellipse([fx - 7, fy - 7, fx + 7, fy + 7], fill=pal[118], outline=pal[113])
        dfg.ellipse([fx - 10, fy - 3, fx - 3, fy + 3], fill=pal[115], outline=pal[113])
        dl_fg.rectangle([fx - 12, cy - hp - 12, cx + r + 6, cy + 6], fill=8)
        cd.ellipse([bx - 46, by - 14, bx + 46, by + 18], fill=255)

    objs = []
    # Vibrant Spring-Emerald Trees (Bank 6) paired with Warm Autumn-Gold/Burnt-Orange Accent Trees (Bank 8 -> 0 Extra Tiles!)
    orange_trees = [
        (27, 22, "oak",      6, False), (32, 21, "hero_oak", 8, False), (37, 21, "oak",      6, True),
        (42, 21, "oak",      8, True),  (47, 21, "hero_oak", 6, True),  (51, 22, "oak",      8, False),
        (21, 28, "oak",      8, False), (21, 35, "hero_oak", 6, False), (21, 42, "oak",      8, True),
        (21, 49, "oak",      6, False), (59, 31, "oak",      8, False), (60, 34, "oak",      6, True),
    ]
    for tu, tv, knd, b_idx, flp in orange_trees:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv, knd=knd, b_idx=b_idx, flp=flp:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy,
                                            kind=knd, bank_idx=b_idx, flip_x=flp, snap_x=16, snap_y=8)))

    # Diverse Mediterranean town buildings: varied roof banks (terracotta Bank 4 vs sea-teal Bank 3),
    # alternating NW-SE & NE-SW ridges, awnings, flowerboxes, signs, chimneys & open-air market stalls!
    orange_buildings = [
        (29, 28, "townhouse", 4, "plaster", "nw_se", ("chimney", "flowerbox")),
        (34, 28, "cottage",   3, "plaster", "ne_sw", ("awning_blue", "flowerbox", "arched")),
        (39, 28, "townhouse", 4, "stone",   "ne_sw", ("chimney", "smoke", "ivy")),
        (44, 28, "shop",      4, "plaster", "nw_se", ("sign", "barrels")),
        (50, 28, "townhouse", 3, "plaster", "nw_se", ("flowerbox",)),
        (28, 33, "cottage",   4, "plaster", "ne_sw", ("chimney", "ivy", "firewood")),
        (28, 39, "townhouse", 4, "stone",   "nw_se", ("chimney", "flowerbox")),
        (44, 35, "townhouse", 3, "plaster", "ne_sw", ("chimney", "smoke")),
        (49, 35, "cottage",   4, "plaster", "nw_se", ("awning_red", "flowerbox")),
        (52, 39, "warehouse", 3, "wood",    "nw_se", ("barrels",)),
        (44, 42, "cottage",   4, "wood",    "ne_sw", ("chimney", "ivy", "arched")),
        (49, 42, "townhouse", 4, "plaster", "nw_se", ("flowerbox", "barrels")),
        (38, 48, "cottage",   3, "plaster", "ne_sw", ("awning_blue", "sign")),
        (43, 47, "warehouse", 4, "wood",    "nw_se", ("barrels", "firewood")),
    ]
    for hu, hv, kind, rb, ws, rdir, exs in orange_buildings:
        if kind == "townhouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, exs=exs:
                         mana_townhouse(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, rdir, exs)))
        elif kind == "cottage":
            objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, exs=exs:
                         mana_cottage(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, ("chimney" in exs), rdir, "shingle", exs)))
        elif kind == "shop":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, rdir=rdir, exs=exs:
                         mana_shop(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, rdir, "red", exs)))
        elif kind == "warehouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, exs=exs:
                         mana_warehouse(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, exs)))

    objs.append((76, lambda: mana_shop(d, dfg, dl_bg, dl_fg, cd, 36, 36, pal, ox, oy, 4, "nw_se", "red", ("sign", "flowerbox", "barrels"))))  # Chouchou Pet Shop!
    objs.append((82, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 40, 41, pal, ox, oy, "red")))
    objs.append((88, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 46, 46, pal, ox, oy, "blue")))
    objs.append((84, lambda: draw_buggy_town_hall_mana(30, 44)))
    objs.append((112, lambda: draw_buggy_big_top_ship_mana(64, 45)))

    for lu, lv in [(35, 42), (41, 44), (37, 44), (48, 45)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))
    for idx_p, (pu, pv) in enumerate([(34, 60), (39, 60), (45, 59)]):
        if (pu, pv) in land:
            objs.append((pu + pv, lambda pu=pu, pv=pv, idx_p=idx_p:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, pu, pv, pal, ox, oy,
                                            kind="palm", bank_idx=6, flip_x=(idx_p % 2 == 1), snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(51, 48, 17, 3, 0)

    save_bg_4bpp_multibank("bg_orange_town", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_orange_town_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Orange Town 1536", rows, 192, 256, 200, [
        ("Harbor Plaza", 64, 128), ("Chouchou Pet Shop", 0, 16), ("Buggy Town Hall", -192, 80), ("North District", -32, -160)
    ])
    return rows


# ==============================================================================
# ISLAND 4: SYRUP VILLAGE (1536x1536 — Sword of Mana Dual-Layer 4bpp + Kaya's Mansion!)
# ==============================================================================
def build_iso_syrup_village_1536(_legacy_pal=None):
    pal = make_mana_island_palette("syrup")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    land = set()
    for u in range(18, 69):
        for v in range(18, 69):
            s = u + v; diff = u - v
            if 46 <= s <= 114 and -26 <= diff <= 26:
                land.add((u, v))
            elif 114 < s <= 132 and -12 <= diff <= 12:
                land.add((u, v))
            elif 34 <= s < 46 and -8 <= diff <= 8:
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=24)

    def is_mansion_estate(u, v): return (27 <= u <= 40) and (25 <= v <= 40)
    def is_battle_slope_road(u, v):
        if abs(u - v) <= 2 and 20 <= u <= 64 and 20 <= v <= 64: return True
        if 46 <= u <= 56 and 44 <= v <= 52: return True
        if 38 <= u <= 52 and 46 <= v <= 50: return True
        if 42 <= u <= 45 and 32 <= v <= 46: return True
        return False
    def is_cove_sand(u, v):
        s = u + v
        return (s >= 122) or (s <= 40)

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_mansion_estate(u, v):      cell_kinds[(u, v)] = "marble"
        elif is_cove_sand(u, v):         cell_kinds[(u, v)] = "sand"
        elif is_battle_slope_road(u, v): cell_kinds[(u, v)] = "dirt"
        else:                            cell_kinds[(u, v)] = "grass"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    for u in range(64, 68):
        for v in range(64, 68):
            cell_kinds[(u, v)] = "plank"
    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "syrup")
    scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=61)
    mark_ground_px(62, 62, 6, 6, 0)

    def draw_ravine_cliff_mana(u0, v0, du, dv, h_px=40):
        # Striated sandstone/terracotta 2:1 cliff mesa with overhanging bright yellow-green grass lip & shadow band!
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_px, pal[5], pal[27], pal[28], pal[25], ox, oy, roof_pitch=0
        )
        # Mottled sunlit meadow cap on top
        d.line([(nx, ny - h_px + 1), (ex - 1, ey - h_px)], fill=pal[6], width=2)
        d.line([(nx, ny - h_px + 1), (wx + 1, wy - h_px)], fill=pal[6], width=2)
        # Overhanging bright yellow-green grass lip casting a dark shadow band underneath
        d.polygon([(wx, wy - h_px), (sx, sy - h_px), (sx, sy - h_px + 5), (wx, wy - h_px + 5)], fill=pal[6], outline=pal[1])
        d.polygon([(sx, sy - h_px), (ex, ey - h_px), (ex, ey - h_px + 5), (sx, sy - h_px + 5)], fill=pal[4], outline=pal[1])
        d.line([(wx + 1, wy - h_px + 6), (sx, sy - h_px + 6), (ex - 1, ey - h_px + 6)], fill=pal[29], width=2)
        # Striated sandstone rock strata & vertical crevices
        for dy in (12, 22, 31):
            d.line([(wx + 2, wy - dy), (sx - 2, sy - dy)], fill=pal[26], width=2)
            d.line([(wx + 2, wy - dy + 2), (sx - 2, sy - dy + 2)], fill=pal[29], width=1)
            d.line([(sx + 2, sy - dy), (ex - 2, ey - dy)], fill=pal[29], width=2)
        dl_bg.polygon([(wx, wy - h_px + 6), (sx, sy - h_px + 6), (sx, sy + 1), (wx, wy + 1)], fill=2)
        dl_bg.polygon([(sx, sy - h_px + 6), (ex, ey - h_px + 6), (ex, ey + 1), (sx, sy + 1)], fill=2)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=0, top_margin=2)

    def draw_slope_steps():
        for k in range(53, 62):
            sx0, sy0 = iso_to_px(k - 1, k + 1, ox, oy); sx1, sy1 = iso_to_px(k + 1, k - 1, ox, oy)
            d.line([(sx0, sy0), (sx1, sy1)], fill=pal[42], width=2)
            d.line([(sx0, sy0 + 2), (sx1, sy1 + 2)], fill=pal[44], width=1)
        for k in range(21, 26):
            sx0, sy0 = iso_to_px(k - 1, k + 1, ox, oy); sx1, sy1 = iso_to_px(k + 1, k - 1, ox, oy)
            d.line([(sx0, sy0), (sx1, sy1)], fill=pal[42], width=2)
            d.line([(sx0, sy0 + 2), (sx1, sy1 + 2)], fill=pal[44], width=1)

    def draw_kaya_grand_mansion_mana(u0, v0):
        du, dv, h_px, pitch = 6, 4, 38, 16
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 28, ey + 14), (sx + 28, sy + 14), (sx, sy)], fill=pal[66])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[68], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[67], outline=pal[65])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 5), (wx, wy - 5)], fill=pal[66], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 5), (sx, sy - 5)], fill=pal[66], outline=pal[65])
        _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, 4, pal, y_off=23, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 3, pal, y_off=23, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 3, pal, y_off=8, glowing=True)
        mx, my = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(mx - 10, my - 5), (mx + 10, my + 5), (mx + 10, my - 15), (mx - 10, my - 25)], fill=pal[73], outline=pal[65])
        # Walk-behind Slate-Blue Gable Roof + Twin Pointed Turrets on Prio 1 (Bank 4)
        _mana_draw_scalloped_roof_fg(dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal, roof_bank=4)
        mx0_k = (nx + wx) // 2; my0_k = (ny + wy) // 2 - h_px - pitch
        mx1_k = (ex + sx) // 2; my1_k = (ey + sy) // 2 - h_px - pitch
        for tx, ty in ((mx0_k, my0_k + 4), (mx1_k, my1_k + 4)):
            dfg.rectangle([tx - 5, ty - 10, tx + 5, ty], fill=pal[68], outline=pal[65])
            dfg.polygon([(tx - 6, ty - 10), (tx, ty - 20), (tx + 6, ty - 10)], fill=pal[75], outline=pal[65])
            dfg.point([(tx, ty - 21)], fill=pal[79])
            dl_fg.rectangle([tx - 7, ty - 22, tx + 7, ty + 1], fill=5)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 14, ox, oy, roof_pitch=0, top_margin=0)

    def draw_usopp_lookout_mana(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.rectangle([cx - 1, cy - 10, cx + 1, cy + 1], fill=pal[113])
        dfg.rectangle([cx - 1, cy - 26, cx + 1, cy - 10], fill=pal[113])
        dfg.rectangle([cx + 1, cy - 26, cx + 15, cy - 17], fill=pal[121], outline=pal[113])
        dfg.rectangle([cx + 6, cy - 23, cx + 10, cy - 19], fill=pal[113])
        dl_fg.rectangle([cx - 2, cy - 27, cx + 16, cy - 9], fill=8)
        cd.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=255)

    def draw_estate_wall(u0, v0, du, dv):
        draw_iso_prism(d, u0, v0, du, dv, 16, pal[69], pal[68], pal[67], pal[65], ox, oy)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 16, ox, oy, roof_pitch=0, top_margin=1)

    objs = []
    objs.append((10, draw_slope_steps))
    objs.append((60, lambda: draw_kaya_grand_mansion_mana(33, 29)))
    objs.append((72, lambda: draw_estate_wall(27, 40, 7, 1)))
    objs.append((76, lambda: draw_estate_wall(37, 40, 2, 1)))
    objs.append((74, lambda: draw_usopp_lookout_mana(43, 35)))

    objs.append((112, lambda: draw_ravine_cliff_mana(49, 55, 4, 4, h_px=40)))
    objs.append((112, lambda: draw_ravine_cliff_mana(55, 49, 4, 4, h_px=40)))
    objs.append((44,  lambda: draw_ravine_cliff_mana(20, 26, 4, 4, h_px=40)))
    objs.append((44,  lambda: draw_ravine_cliff_mana(26, 20, 4, 4, h_px=40)))

    syrup_cottages = [
        (33, 47, 4, "plaster", "nw_se", "shingle", ("chimney", "smoke", "ivy", "flowerbox")),
        (36, 52, 4, "wood",    "ne_sw", "thatch",  ("chimney", "firewood", "arched")),
        (54, 42, 4, "plaster", "ne_sw", "shingle", ("chimney", "flowerbox", "ivy")),
        (58, 42, 4, "stone",   "nw_se", "shingle", ("chimney", "smoke", "barrels")),
        (30, 53, 4, "plaster", "nw_se", "thatch",  ("ivy", "flowerbox", "firewood")),
        (54, 35, 4, "wood",    "ne_sw", "shingle", ("chimney", "arched", "ivy")),
    ]
    for hu, hv, rb, ws, rdir, rstyle, exs in syrup_cottages:
        objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, rstyle=rstyle, exs=exs:
                     mana_cottage(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, ("chimney" in exs), rdir, rstyle, exs)))

    for lu, lv in [(48, 48), (50, 50), (44, 48)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))
    # Dense, Overlapping Multi-Tier Forest Canopies (Bank 6 Sunlit + Bank 8 Deep Woodland Tier + Hero Oaks!)
    # Strictly 16x8 grass-phase aligned -> lush woodland with minimal unique tiles!
    syrup_forest = [
        # Western multi-tier woodland slopes (back-tier deep Bank 8 + front-tier sunlit Bank 6)
        (24, 34, "hero_oak", 8, False), (26, 38, "oak",      6, True),
        (24, 42, "oak",      8, True),  (26, 46, "hero_oak", 6, False),
        (25, 50, "oak",      8, False), (29, 48, "oak",      6, True),
        # Northern cliff-hugging ridge behind Kaya's Estate
        (44, 23, "hero_oak", 6, False), (48, 25, "oak",      8, True),
        (52, 27, "hero_oak", 8, False), (55, 30, "oak",      6, True),
        # Eastern forest hills & cliff edges
        (58, 34, "oak",      8, False), (59, 39, "hero_oak", 6, True),
        (60, 44, "oak",      8, True),  (59, 48, "oak",      6, False),
    ]
    for tu, tv, knd, b_idx, flp in syrup_forest:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv, knd=knd, b_idx=b_idx, flp=flp:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy,
                                            kind=knd, bank_idx=b_idx, flip_x=flp, snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(53, 53, 3, 14, 0)
    mark_ground_px(62, 62, 6, 6, 0)
    mark_ground_px(41, 31, 3, 3, 0)

    save_bg_4bpp_multibank("bg_syrup_village", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_syrup_village_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Syrup Village 1536", rows, 192, 0, 320, [
        ("South Pirate Slope", 0, 224),
        ("Village Square", 48, 48),
        ("Usopp East Hill Lookout", 136, -136),
        ("Kaya's Mansion Gate", -16, -80),
        ("North Cove", 0, -352),
    ])
    return rows


# ==============================================================================
# ISLAND 5: BARATIE FLOATING RESTAURANT SHIP (1536x1536 — Sword of Mana Dual-Layer 4bpp!)
# ==============================================================================
def build_iso_baratie_1536(_legacy_pal=None):
    pal = make_mana_island_palette("baratie")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    hull = set()
    for u in range(33, 57):
        for v in range(38, 53):
            dv_c = abs(v - 45)
            if u <= 35 and dv_c > (u - 31): continue
            if u >= 54 and dv_c > (59 - u): continue
            hull.add((u, v))
    port_fin = {(u, v) for u in range(40, 51) for v in range(56, 63)} | {(u, v) for u in range(43, 48) for v in range(53, 56)}
    stbd_fin = {(u, v) for u in range(40, 51) for v in range(28, 35)} | {(u, v) for u in range(43, 48) for v in range(35, 38)}
    gangplank = {(u, v) for u in range(56, 64) for v in range(44, 47)}
    all_deck = hull | port_fin | stbd_fin | gangplank
    sorted_deck = sorted(all_deck, key=lambda p: (p[0] + p[1], p[0]))

    # Multi-stripe curved hull drop-offs into animated turquoise surf
    for (u, v) in sorted_deck:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_main = (u, v) in hull
        h_drop = 32 if is_main else 16
        if (u, v + 1) not in all_deck:
            if is_main:
                d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 16), (cx - 16, cy + 8)], fill=pal[31], outline=pal[25])
                d.polygon([(cx - 16, cy + 8), (cx, cy + 16), (cx, cy + 24), (cx - 16, cy + 16)], fill=pal[26], outline=pal[25])
                d.polygon([(cx - 16, cy + 16), (cx, cy + 24), (cx, cy + 40), (cx - 16, cy + 32)], fill=pal[30], outline=pal[25])
            else:
                d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 24), (cx - 16, cy + 16)], fill=pal[30], outline=pal[25])
            d.line([(cx - 16, cy + h_drop), (cx, cy + h_drop + 8)], fill=pal[24], width=2)
        if (u + 1, v) not in all_deck:
            if is_main:
                d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 8), (cx, cy + 16)], fill=pal[31], outline=pal[25])
                d.polygon([(cx, cy + 16), (cx + 16, cy + 8), (cx + 16, cy + 16), (cx, cy + 24)], fill=pal[26], outline=pal[25])
                d.polygon([(cx, cy + 24), (cx + 16, cy + 16), (cx + 16, cy + 32), (cx, cy + 40)], fill=pal[29], outline=pal[25])
            else:
                d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 16), (cx, cy + 24)], fill=pal[29], outline=pal[25])
            d.line([(cx, cy + h_drop + 8), (cx + 16, cy + h_drop)], fill=pal[23], width=2)

    cell_kinds = {}
    for (u, v) in sorted_deck:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in all_deck for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        cell_kinds[(u, v)] = "marble" if ((u, v) in hull and 38 <= u <= 52 and 40 <= v <= 50) else "plank"
        if not is_edge or (u, v) in gangplank:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "baratie")
    mark_ground_px(55, 44, 9, 3, 0)
    mark_ground_px(43, 51, 5, 6, 0)
    mark_ground_px(43, 34, 5, 6, 0)

    def draw_sabagashira_prow_mana():
        px_f, py_f = iso_to_px(32, 45, ox, oy)
        d.ellipse([px_f - 48, py_f - 16, px_f + 32, py_f + 24], fill=pal[24])  # Animated surf halo (Bank 1)
        # Sculpted fish head, curved gill arch, dorsal crest & gold fin trim on Prio 1 (Bank 7)
        dfg.ellipse([px_f - 40, py_f - 44, px_f + 36, py_f + 12], fill=pal[118], outline=pal[113])
        dfg.chord([px_f - 40, py_f - 44, px_f + 36, py_f + 12], start=195, end=355, fill=pal[125], outline=pal[113])
        dfg.chord([px_f - 32, py_f - 40, px_f + 24, py_f - 4], start=205, end=335, fill=pal[126])
        # Curved crimson & gold gill arch along cheek
        dfg.arc([px_f + 4, py_f - 32, px_f + 30, py_f + 6], start=280, end=80, fill=pal[115], width=2)
        dfg.arc([px_f + 2, py_f - 30, px_f + 28, py_f + 4], start=285, end=75, fill=pal[121], width=1)
        dfg.polygon([(px_f + 10, py_f - 40), (px_f + 24, py_f - 64), (px_f + 34, py_f - 34)], fill=pal[115], outline=pal[113])
        dfg.line([(px_f + 16, py_f - 42), (px_f + 24, py_f - 58)], fill=pal[121], width=2)
        dfg.ellipse([px_f - 44, py_f - 22, px_f - 4, py_f + 8], fill=pal[121], outline=pal[113])
        dfg.ellipse([px_f - 38, py_f - 16, px_f - 10, py_f + 2], fill=pal[115], outline=pal[113])
        dfg.ellipse([px_f - 32, py_f - 12, px_f - 16, py_f - 2], fill=pal[114])
        dfg.ellipse([px_f - 10, py_f - 34, px_f + 10, py_f - 14], fill=pal[121], outline=pal[113])
        dfg.ellipse([px_f - 7, py_f - 31, px_f + 7, py_f - 17], fill=pal[118], outline=pal[113])
        dfg.ellipse([px_f - 3, py_f - 27, px_f + 3, py_f - 21], fill=pal[113])
        dl_fg.rectangle([px_f - 46, py_f - 66, px_f + 38, py_f + 14], fill=8)
        cd.ellipse([px_f - 40, py_f - 28, px_f + 28, py_f + 12], fill=255)

    def draw_baratie_restaurant_mana():
        u0, v0, du, dv = 41, 42, 7, 6
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 28, ey + 14), (sx + 28, sy + 14), (sx, sy)], fill=pal[46])
        # Lower Sage-Teal Main Dining Hall on Prio 3 (Bank 3 + animated Bank 5 windows!)
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 30), (wx, wy - 30)], fill=pal[57], outline=pal[49])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 30), (sx, sy - 30)], fill=pal[56], outline=pal[49])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 5), (wx, wy - 5)], fill=pal[55], outline=pal[49])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 5), (sx, sy - 5)], fill=pal[55], outline=pal[49])
        _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, 3, pal, y_off=8, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 3, pal, y_off=8, glowing=True)
        # Golden Double Main Entrance Archway facing SE
        emx, emy = (sx + ex) // 2, (sy + ey) // 2
        d.polygon([(emx - 10, emy + 4), (emx + 10, emy - 6), (emx + 10, emy - 24), (emx - 10, emy - 14)], fill=pal[63], outline=pal[49])
        d.polygon([(emx - 7, emy + 2), (emx + 7, emy - 5), (emx + 7, emy - 20), (emx - 7, emy - 13)], fill=pal[51], outline=pal[49])

        # Walk-behind Striped Cafe Awnings + Upper Restaurant Tier + Sea-Teal Roof + Brass Dome on Prio 1!
        dfg.polygon([(nx, ny - 30), (ex, ey - 30), (sx, sy - 30), (wx, wy - 30)], fill=pal[57], outline=pal[49])
        dl_fg.polygon([(nx, ny - 30), (ex, ey - 30), (sx, sy - 30), (wx, wy - 30)], fill=4)
        for i in range(6):
            t0 = i / 6.0; t1 = (i + 1) / 6.0
            ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 22
            ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 22
            poly = [(ax0, ay0), (ax1, ay1), (ax1 - 6, ay1 + 6), (ax0 - 6, ay0 + 6)]
            dfg.polygon(poly, fill=pal[115] if (i % 2 == 0) else pal[118], outline=pal[113])
            dl_fg.polygon(poly, fill=8)

        unx, uny, uex, uey, usx, usy, uwx, uwy = draw_iso_prism(
            dfg, u0 + 1, v0 + 1, du - 2, dv - 2, 22, pal[57], pal[62], pal[60], pal[49],
            ox, oy - 30, roof_pitch=14, c_roof_hi=pal[58], c_roof_sh=pal[55]
        )
        _mana_draw_window_bg(dfg, dl_fg, uwx, uwy, usx, usy, 3, pal, y_off=5, glowing=True)
        _mana_draw_window_bg(dfg, dl_fg, usx, usy, uex, uey, 2, pal, y_off=5, glowing=True)
        # Polished Antique Brass Dome Cupola with 3-tier metallic gold shading, ribs & specular gleam (Bank 7)
        rcx, rcy = (unx + usx) // 2, (uny + usy) // 2 - 34
        dfg.ellipse([rcx - 20, rcy - 18, rcx + 20, rcy + 8], fill=pal[120], outline=pal[113])
        dfg.ellipse([rcx - 18, rcy - 17, rcx + 15, rcy + 5], fill=pal[121])
        dfg.ellipse([rcx - 13, rcy - 14, rcx + 5, rcy - 1], fill=pal[122])
        dfg.point([(rcx - 8, rcy - 10), (rcx - 7, rcy - 10), (rcx - 8, rcy - 9)], fill=pal[118])
        # Golden finial spire atop dome
        dfg.rectangle([rcx - 2, rcy - 23, rcx + 2, rcy - 18], fill=pal[121], outline=pal[113])
        dfg.point([(rcx - 1, rcy - 22)], fill=pal[122])
        dl_fg.ellipse([rcx - 20, rcy - 24, rcx + 20, rcy + 8], fill=8)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 16, ox, oy, roof_pitch=0, top_margin=0)

    def draw_striped_mast_mana(u, v, tall=True):
        mx, my = iso_to_px(u, v, ox, oy)
        mh = 84 if tall else 68
        d.rectangle([mx - 2, my - 12, mx + 2, my], fill=pal[56], outline=pal[49])
        # Towering walk-behind mast + Yellow/White Striped Furled Sails + Crimson BT Flag on Prio 1 (Bank 7)
        dfg.rectangle([mx - 2, my - mh, mx + 2, my - 12], fill=pal[119], outline=pal[113])
        for sy_off, span in ((mh - 20, 32), (mh - 42, 36)):
            sy = my - sy_off
            x0, y0 = mx - span, sy + 8; x1, y1 = mx + span, sy - 8
            for k in range(6):
                t0 = k / 6.0; t1 = (k + 1) / 6.0
                sx0 = int(x0 + (x1 - x0) * t0); sy0 = int(y0 + (y1 - y0) * t0)
                sx1 = int(x0 + (x1 - x0) * t1); sy1 = int(y0 + (y1 - y0) * t1)
                col = pal[121] if (k % 2 == 0) else pal[118]
                dfg.polygon([(sx0, sy0 + 1), (sx1, sy1 + 1), (sx1, sy1 + 11), (sx0, sy0 + 11)], fill=col, outline=pal[113])
            dfg.line([(x0, y0), (x1, y1)], fill=pal[113], width=3)
            dfg.line([(x0, y0), (x1, y1)], fill=pal[120], width=1)
        dfg.ellipse([mx - 7, my - mh + 6, mx + 7, my - mh + 14], fill=pal[119], outline=pal[113])
        dfg.polygon([(mx + 1, my - mh), (mx + 21, my - mh + 4), (mx + 19, my - mh + 12), (mx + 1, my - mh + 12)],
                    fill=pal[115], outline=pal[113])
        dfg.line([(mx + 5, my - mh + 4), (mx + 5, my - mh + 9)], fill=pal[118])
        dfg.line([(mx + 10, my - mh + 4), (mx + 14, my - mh + 4)], fill=pal[118])
        dfg.line([(mx + 12, my - mh + 4), (mx + 12, my - mh + 9)], fill=pal[118])
        dl_fg.rectangle([mx - 38, my - mh - 2, mx + 38, my - 10], fill=8)
        cd.rectangle([mx - 6, my - 6, mx + 6, my + 4], fill=255)

    objs = [
        (76, draw_sabagashira_prow_mana),
        (82, lambda: draw_striped_mast_mana(37, 45, tall=True)),
        (88, draw_baratie_restaurant_mana),
        (97, lambda: draw_striped_mast_mana(52, 45, tall=False)),
    ]
    for lu, lv in [(42, 58), (48, 60), (42, 31), (48, 30)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    # Ornate Potted Tropical Deck Palms framing the Marble Dining Terrace (Bank 8) & Teak Battle Fins (Bank 6)!
    baratie_pots = [
        (39, 41, 8, False), (51, 41, 8, True), (39, 49, 8, True), (51, 49, 8, False),
        (41, 61, 6, False), (49, 61, 6, True), (41, 29, 6, True), (49, 29, 6, False),
    ]
    for pu, pv, b_idx, flp in baratie_pots:
        objs.append((pu + pv + 1, lambda pu=pu, pv=pv, b_idx=b_idx, flp=flp:
                     stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, pu, pv, pal, ox, oy,
                                        kind="potted_palm", bank_idx=b_idx, flip_x=flp, snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(55, 44, 9, 3, 0)

    save_bg_4bpp_multibank("bg_baratie", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_baratie_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Baratie 1536", rows, 192, 272, 126, [
        ("Main Dining Deck", 96, 48),
        ("Port Battle Fin", -224, 112),
        ("Starboard Battle Fin", 224, -112),
        ("Sabagashira Prow", -144, -72),
    ])
    return rows


# ==============================================================================
# ISLAND 6: ARLONG PARK & COCOYASHI VILLAGE (1536x1536 — Sword of Mana Dual-Layer 4bpp!)
#   - Walk RIGHT UNDER the Shark-Tooth Gate Archway (Prio 1)!
#   - Walk behind the 5-Tier Upturned-Eave Teal Pagoda, Arlong's Umbrella & Tangerine Groves!
# ==============================================================================
def build_iso_arlong_park_1536(_legacy_pal=None):
    pal = make_mana_island_palette("arlong")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    land = set()
    for u in range(18, 68):
        for v in range(18, 70):
            s = u + v; diff = u - v
            if 44 <= s <= 126 and -30 <= diff <= 30:
                if u >= 58 and v >= 54:
                    continue
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=12)

    def is_arlong_courtyard(u, v): return (30 <= u <= 58) and (20 <= v <= 42)
    def is_arlong_pool(u, v): return (40 <= u <= 48) and (34 <= v <= 39)
    def is_pool_coping(u, v): return (39 <= u <= 49) and (33 <= v <= 40) and not is_arlong_pool(u, v)
    def is_village_road(u, v):
        return (42 <= u <= 46 and 42 <= v <= 64) or (34 <= u <= 56 and 52 <= v <= 55)
    def is_beach(u, v):
        return (v >= 62) or any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_arlong_pool(u, v):
            cell_kinds[(u, v)] = "pool"
            continue
        elif is_pool_coping(u, v):      cell_kinds[(u, v)] = "marble"
        elif is_arlong_courtyard(u, v): cell_kinds[(u, v)] = "slate"
        elif is_village_road(u, v):     cell_kinds[(u, v)] = "dirt"
        elif is_beach(u, v):            cell_kinds[(u, v)] = "sand"
        else:                           cell_kinds[(u, v)] = "grass"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    for u in range(43, 46):
        for v in range(62, 70):
            cell_kinds[(u, v)] = "plank"
    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "arlong")
    scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=17)
    mark_ground_px(43, 60, 3, 10, 0)

    def draw_arlong_wall_mana(u0, v0, du, dv, with_emblems=False):
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(d, u0, v0, du, dv, 20, pal[69], pal[68], pal[67], pal[65], ox, oy)
        if with_emblems:
            mx, my = (wx + sx) // 2, (wy + sy) // 2 - 10
            d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=pal[115], outline=pal[113])
            d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=pal[121])
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 16, ox, oy, roof_pitch=0, top_margin=1)

    def draw_shark_tooth_gate_mana(u0, v0):
        """Iconic Shark-Tooth Gate: Pillars on Prio 3, Overhead Shark Archway on Prio 1 (WALK UNDER IT!)."""
        p1x, p1y = iso_to_px(u0, v0, ox, oy)
        p2x, p2y = iso_to_px(u0 + 5, v0, ox, oy)
        for px_p, py_p in ((p1x, p1y), (p2x, p2y)):
            d.rectangle([px_p - 12, py_p - 36, px_p + 11, py_p], fill=pal[118], outline=pal[113])
            d.rectangle([px_p + 2, py_p - 36, px_p + 11, py_p], fill=pal[117])
            d.ellipse([px_p - 5, py_p - 22, px_p + 3, py_p - 14], fill=pal[115], outline=pal[113])
            cd.rectangle([px_p - 12, py_p - 14, px_p + 11, py_p + 4], fill=255)
        ax0, ay0 = p1x - 12, p1y - 36
        ax1, ay1 = p2x + 11, p2y - 36
        amx, amy = (ax0 + ax1) // 2, (ay0 + ay1) // 2 - 14
        dfg.polygon([(ax0, ay0 + 8), (ax0, ay0 - 4), (amx, amy - 8), (ax1, ay1 - 4), (ax1, ay1 + 8), (amx, amy + 4)],
                    fill=pal[117], outline=pal[113])
        dfg.line([(ax0 + 4, ay0 - 2), (amx, amy - 6), (ax1 - 4, ay1 - 2)], fill=pal[118], width=2)
        dfg.polygon([(amx - 8, amy - 8), (amx + 2, amy - 26), (amx + 10, amy - 8)], fill=pal[125], outline=pal[113])
        dfg.rectangle([amx - 14, amy - 6, amx + 14, amy + 2], fill=pal[115], outline=pal[113])
        for k in range(6):
            t = (k + 0.5) / 6.0
            tx = int(ax0 + 16 + (ax1 - ax0 - 32) * t)
            ty = int(ay0 + (ay1 - ay0) * t) + 2
            dfg.polygon([(tx - 4, ty - 2), (tx + 4, ty - 2), (tx, ty + 8)], fill=pal[118], outline=pal[113])
            dfg.line([(tx - 2, ty - 1), (tx, ty + 5)], fill=pal[122], width=1)
        dl_fg.rectangle([ax0 - 2, amy - 28, ax1 + 2, max(ay0, ay1) + 12], fill=8)

    def draw_arlong_throne_umbrella_mana(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 10, cy - 2, cx + 18, cy + 8], fill=pal[46])
        d.rectangle([cx - 12, cy - 8, cx + 11, cy + 3], fill=pal[118], outline=pal[113])
        d.rectangle([cx - 6, cy - 22, cx + 6, cy - 6], fill=pal[115], outline=pal[113])
        d.rectangle([cx - 8, cy - 24, cx + 8, cy - 20], fill=pal[121], outline=pal[113])
        ux, uy = cx + 16, cy - 4
        d.line([(ux, uy), (ux, uy - 14)], fill=pal[113], width=2)
        dfg.line([(ux, uy - 14), (ux, uy - 24)], fill=pal[113], width=2)
        dfg.polygon([(ux - 16, uy - 18), (ux, uy - 30), (ux + 16, uy - 18)], fill=pal[115], outline=pal[113])
        dfg.polygon([(ux - 7, uy - 18), (ux, uy - 30), (ux + 7, uy - 18)], fill=pal[118], outline=pal[113])
        dl_fg.rectangle([ux - 18, uy - 32, ux + 18, uy - 12], fill=8)
        cd.rectangle([cx - 12, cy - 12, cx + 18, cy + 4], fill=255)

    def draw_monumental_arlong_pagoda_mana(u, v):
        """5-Tier 2.5D Upturned-Eave Arlong Park Pagoda (Plinth & Tier 1 Prio 3; Tiers 2..5 & Spire Prio 1!)."""
        u0, v0, du, dv = u - 3, v - 3, 6, 6
        ex0, ey0 = iso_to_px(u0 + du, v0, ox, oy); sx0, sy0 = iso_to_px(u0 + du, v0 + dv, ox, oy)
        d.polygon([(ex0, ey0), (ex0 + 20, ey0 + 10), (sx0 + 20, sy0 + 10), (sx0, sy0)], fill=pal[46])
        draw_iso_prism(d, u0, v0, du, dv, 8, pal[68], pal[68], pal[67], pal[65], ox, oy)
        snx, sny = iso_to_px(u - 1, v + 3, ox, oy); sex, sey = iso_to_px(u + 1, v + 3, ox, oy)
        ssx, ssy = iso_to_px(u + 1, v + 4, ox, oy); swx, swy = iso_to_px(u - 1, v + 4, ox, oy)
        d.polygon([(snx, sny - 8), (sex, sey - 8), (ssx, ssy), (swx, swy)], fill=pal[69], outline=pal[65])

        cur_lift = 8
        for t_idx, sz in enumerate((5, 4, 3, 2, 1)):
            th = 16
            tu0 = u - sz * 0.5; tv0 = v - sz * 0.5
            # Tier 0 lower walls on Prio 3; its upturned eave & all upper tiers (1..4) on Prio 1!
            td_wall = d if t_idx == 0 else dfg
            tl_wall = dl_bg if t_idx == 0 else dl_fg
            nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
                td_wall, tu0, tv0, sz, sz, th, pal[57], pal[62], pal[60], pal[49], ox, oy - cur_lift
            )
            td_wall.line([(wx + 1, wy - 1), (wx + 1, wy - th + 1)], fill=pal[95], width=2)
            td_wall.line([(sx, sy - 1), (sx, sy - th + 1)], fill=pal[95], width=2)
            td_wall.line([(ex - 1, ey - 1), (ex - 1, ey - th + 1)], fill=pal[95], width=2)
            for k in range(sz):
                if t_idx == 0 and k == 2:
                    continue
                cx_w, cy_w = iso_to_px(tu0 + k + 0.5, tv0 + sz, ox, oy - cur_lift)
                poly_w = [(cx_w - 4, cy_w - 6), (cx_w + 4, cy_w - 2), (cx_w + 4, cy_w - 10), (cx_w - 4, cy_w - 14)]
                td_wall.polygon(poly_w, fill=pal[93], outline=pal[81])
                tl_wall.polygon(poly_w, fill=6)
            if t_idx == 0:
                mx, my = (wx + sx) // 2, (wy + sy) // 2
                d.polygon([(mx - 8, my - 4), (mx + 8, my + 4), (mx + 8, my - 8), (mx - 8, my - 16)], fill=pal[115], outline=pal[113])
                d.line([(mx, my), (mx, my - 12)], fill=pal[113], width=2)
            for k in range(sz):
                cx_e, cy_e = iso_to_px(tu0 + sz, tv0 + k + 0.5, ox, oy - cur_lift)
                poly_e = [(cx_e - 4, cy_e - 2), (cx_e + 4, cy_e - 6), (cx_e + 4, cy_e - 14), (cx_e - 4, cy_e - 10)]
                td_wall.polygon(poly_e, fill=pal[93], outline=pal[81])
                tl_wall.polygon(poly_e, fill=6)

            # Upturned Sea-Teal Pagoda Eave always on Prio 1 (Bank 3)!
            top_y_n = ny - th; top_y_e = ey - th; top_y_s = sy - th; top_y_w = wy - th
            en = (nx, top_y_n - 8); ee = (ex + 16, top_y_e); es = (sx, top_y_s + 8); ew = (wx - 16, top_y_w)
            center = (nx, top_y_w)
            dfg.polygon([ew, en, ee, es], fill=pal[57], outline=pal[49])
            dfg.polygon([ew, en, center], fill=pal[58], outline=pal[49])
            dfg.polygon([es, ee, center], fill=pal[56], outline=pal[49])
            dfg.line([ew, (ew[0] + 1, ew[1] - 3), (ew[0] + 5, ew[1] - 2)], fill=pal[49], width=2)
            dfg.line([ee, (ee[0] - 1, ee[1] - 3), (ee[0] - 5, ee[1] - 2)], fill=pal[49], width=2)
            dfg.point([(ew[0] + 1, ew[1] - 3), (ee[0] - 1, ee[1] - 3), (es[0], es[1] - 1)], fill=pal[63])
            dl_fg.polygon([ew, en, ee, es], fill=4)
            cur_lift += th

        px_c, py_c = iso_to_px(u, v, ox, oy - cur_lift)
        dfg.polygon([(px_c - 16, py_c), (px_c, py_c - 8), (px_c + 16, py_c), (px_c, py_c + 8)], fill=pal[57], outline=pal[49])
        dfg.polygon([(px_c, py_c - 8), (px_c + 16, py_c), (px_c, py_c + 8)], fill=pal[56], outline=pal[49])
        dfg.rectangle([px_c, py_c - 14, px_c + 3, py_c - 8], fill=pal[63], outline=pal[49])
        dfg.line([(px_c + 1, py_c - 14), (px_c + 1, py_c - 30)], fill=pal[113], width=2)
        dfg.rectangle([px_c, py_c - 30, px_c + 15, py_c - 21], fill=pal[115], outline=pal[113])
        dfg.rectangle([px_c + 5, py_c - 27, px_c + 9, py_c - 24], fill=pal[118])
        dl_fg.rectangle([px_c - 2, py_c - 32, px_c + 16, py_c - 20], fill=8)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 14, ox, oy, roof_pitch=0, top_margin=0)

    objs = [
        (76, lambda: draw_arlong_wall_mana(30, 42, 11, 1, with_emblems=True)),
        (86, lambda: draw_arlong_wall_mana(47, 42, 11, 1, with_emblems=True)),
        (64, lambda: draw_arlong_wall_mana(30, 22, 1, 20, with_emblems=False)),
        (68, lambda: draw_monumental_arlong_pagoda_mana(44, 27)),
        (73, lambda: draw_arlong_throne_umbrella_mana(36, 36)),
        (85, lambda: draw_shark_tooth_gate_mana(41, 42)),
    ]
    cocoyashi_homes = [
        (32, 47, 4, "wood",    "nw_se", "thatch",  ("chimney", "smoke", "barrels")),
        (35, 57, 3, "plaster", "ne_sw", "shingle", ("flowerbox", "ivy", "arched")),
        (50, 47, 4, "wood",    "ne_sw", "thatch",  ("chimney", "firewood", "barrels")),
        (50, 57, 4, "plaster", "nw_se", "thatch",  ("ivy", "flowerbox")),
        (30, 57, 3, "wood",    "nw_se", "shingle", ("chimney", "barrels")),
        (55, 47, 4, "wood",    "ne_sw", "thatch",  ("ivy", "firewood", "arched")),
    ]
    for hu, hv, rb, ws, rdir, rstyle, exs in cocoyashi_homes:
        objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, rstyle=rstyle, exs=exs:
                     mana_cottage(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, ("chimney" in exs), rdir, rstyle, exs)))
    # Bell-mere's Tangerine Orchard (Bank 8 glowing citrus!) + High-Contrast Twilight Emerald/Teal Jungle (Bank 6)!
    # Strictly clear of Arlong Park's Shark-Tooth Gate (u=41..46, v=40..44) & all 5 BFS targets!
    arlong_trees = [
        (24, 44, "hero_oak", 8, False, True),  (24, 48, "oak",      8, True,  True),
        (24, 52, "oak",      8, False, True),  (28, 44, "oak",      8, True,  True),
        (28, 48, "oak",      8, False, True),  (22, 36, "hero_oak", 6, False, False),
        (26, 30, "oak",      6, True,  False), (56, 44, "hero_oak", 6, True,  False),
        (59, 46, "oak",      6, False, False), (58, 50, "oak",      6, True,  False),
    ]
    for tu, tv, knd, b_idx, flp, fr in arlong_trees:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv, knd=knd, b_idx=b_idx, flp=flp, fr=fr:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy,
                                            kind=knd, bank_idx=b_idx, flip_x=flp, fruit=fr, snap_x=16, snap_y=8)))
    # Lush Tropical Twilight-Teal Coastal Palms lining Cocoyashi's Golden Beach!
    for idx_p, (pu, pv) in enumerate([(34, 63), (38, 63), (48, 63), (52, 62)]):
        if (pu, pv) in land:
            objs.append((pu + pv, lambda pu=pu, pv=pv, idx_p=idx_p:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, pu, pv, pal, ox, oy,
                                            kind="palm", bank_idx=6, flip_x=(idx_p % 2 == 1), snap_x=16, snap_y=8)))
    for lu, lv in [(37, 34), (51, 34), (51, 39)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    mark_ground_px(43, 60, 3, 10, 0)
    mark_ground_px(42, 40, 4, 5, 0)
    mark_ground_px(42, 31, 5, 3, 0)

    save_bg_4bpp_multibank("bg_arlong_park", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_arlong_park_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Arlong Park 1536", rows, 192, -336, 152, [
        ("Cocoyashi Square", -144, 56), ("Tangerine Grove", -320, -80), ("Arlong Gate", 32, -32), ("Poolside Arena", 16, -136), ("5-Tier Pagoda Entry", 176, -104)
    ])
    return rows

# ==============================================================================
# ISLAND 7: LOGUETOWN — TOWN OF THE BEGINNING AND THE END (1536x1536 Dual-Layer 4bpp!)
#   Matches approved 2D blueprint 1-to-1:
#   - South Harbor Quay & 3 Wooden Piers (Main Center Pier Spawn) + Blue-Roofed Warehouses
#   - Grand Central Execution Plaza: Gold Roger's Tall Execution Scaffold + Plaza Fountain
#   - North: Grand Marine / Town Hall + Formal Garden Fountain + Terracotta-Domed Cathedral
#   - West: Smoker's Walled Marine Garrison Base + Ipponmatsu's Weapon Shop
#   - East: Walk-Under Red "LOGUETOWN" Market Archway + European Town Blocks
#   - Far North: Elevated Wooded Polestar Cliffs + NE Lookout Tower
# ==============================================================================
def build_iso_loguetown_1536(_legacy_pal=None):
    pal = make_mana_island_palette("loguetown")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    # Polestar Island Land Footprint
    land = set()
    for u in range(18, 62):
        for v in range(18, 62):
            s = u + v; diff = u - v
            if 42 <= s <= 116 and -30 <= diff <= 30:
                # Carve clean South-East harbor bay around the main pier
                if u >= 56 and v >= 52:
                    continue
                land.add((u, v))
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    # Sculpted coastal stone cliffs + surf foam
    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=14)

    def is_exec_plaza(u, v): return (37 <= u <= 48) and (37 <= v <= 48)
    def is_formal_garden(u, v): return (33 <= u <= 37) and (33 <= v <= 37)
    def is_garrison_yard(u, v): return (22 <= u <= 29) and (43 <= v <= 51)
    def is_city_paved(u, v):
        if (26 <= u <= 55) and (26 <= v <= 55):
            return True
        if is_garrison_yard(u, v):
            return True
        return False
    def is_ne_trail(u, v): return (44 <= u <= 50) and (20 <= v <= 26)

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_exec_plaza(u, v):      cell_kinds[(u, v)] = "marble"
        elif is_formal_garden(u, v): cell_kinds[(u, v)] = "grass"
        elif is_city_paved(u, v):    cell_kinds[(u, v)] = "cobble"
        elif is_ne_trail(u, v):      cell_kinds[(u, v)] = "dirt"
        else:                        cell_kinds[(u, v)] = "grass"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    # Main Harbor Wooden Pier (u=55..63, v=53..56) + Flanking Secondary Piers
    for u in range(55, 64):
        for v in range(53, 56):
            cell_kinds[(u, v)] = "plank"
    for u in range(52, 57):
        for v in range(58, 60):
            cell_kinds[(u, v)] = "plank"
    for u in range(58, 63):
        for v in range(47, 49):
            cell_kinds[(u, v)] = "plank"

    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "loguetown")
    scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=19)

    # Pier sides & pilings (Main Pier)
    p_n = iso_to_px(63.5, 52.5, ox, oy); p_e = iso_to_px(63.5, 55.5, ox, oy); p_w = iso_to_px(54.5, 55.5, ox, oy)
    d.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=pal[52], outline=pal[49])
    d.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=pal[51], outline=pal[49])
    dl_bg.polygon([p_w, p_e, (p_e[0], p_e[1] + 8), (p_w[0], p_w[1] + 8)], fill=4)
    dl_bg.polygon([p_e, p_n, (p_n[0], p_n[1] + 8), (p_e[0], p_e[1] + 8)], fill=4)
    mark_ground_px(53, 53, 11, 3, 0)

    # Helper: Northern Wooded Cliff Mesas (striated sandstone + grass cap)
    def draw_polestar_cliff(u0, v0, du, dv, h_px=34):
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_px, pal[5], pal[27], pal[28], pal[25], ox, oy, roof_pitch=0
        )
        d.line([(nx, ny - h_px + 1), (ex - 1, ey - h_px)], fill=pal[6], width=2)
        d.line([(nx, ny - h_px + 1), (wx + 1, wy - h_px)], fill=pal[6], width=2)
        d.polygon([(wx, wy - h_px), (sx, sy - h_px), (sx, sy - h_px + 5), (wx, wy - h_px + 5)], fill=pal[6], outline=pal[1])
        d.polygon([(sx, sy - h_px), (ex, ey - h_px), (ex, ey - h_px + 5), (sx, sy - h_px + 5)], fill=pal[4], outline=pal[1])
        for dy in (10, 20, 28):
            d.line([(wx + 2, wy - dy), (sx - 2, sy - dy)], fill=pal[26], width=2)
            d.line([(sx + 2, sy - dy), (ex - 2, ey - dy)], fill=pal[29], width=2)
        dl_bg.polygon([(nx, ny - h_px - 2), (ex + 2, ey - h_px), (sx, sy + 2), (wx - 2, wy)], fill=2)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, h_px, ox, oy, roof_pitch=0, top_margin=2)

    # Helper: Grand Blue-Roofed Marine / Town Hall (North of Plaza - Ref 1!)
    def draw_logue_town_hall(u0, v0):
        du, dv, h_px, pitch = 6, 3, 34, 14
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 24, ey + 12), (sx + 24, sy + 12), (sx, sy)], fill=pal[46])
        _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="stone")
        # Grand columned portico on SW front face
        mx, my = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(mx - 14, my - 7), (mx + 14, my + 7), (mx + 14, my - 13), (mx - 14, my - 27)], fill=pal[69], outline=pal[65])
        for ox_c in (-10, -3, 4, 10):
            d.line([(mx + ox_c, my + (ox_c // 2) - 2), (mx + ox_c, my + (ox_c // 2) - 20)], fill=pal[66], width=2)
        _mana_draw_window_bg(d, dl_bg, wx, wy, sx, sy, 4, pal, y_off=21, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=8, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=21, glowing=True)
        _mana_draw_scalloped_roof_fg(dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal, roof_bank=3, ridge_dir="nw_se")
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 14, ox, oy, roof_pitch=0, top_margin=0)

    # Helper: Terracotta-Domed Cathedral (NE of Plaza - Ref 1!)
    def draw_logue_cathedral(u0, v0):
        du, dv, h_px = 4, 4, 30
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 22, ey + 11), (sx + 22, sy + 11), (sx, sy)], fill=pal[46])
        _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="stone")
        _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=14, glowing=True)
        # Walk-behind white octagonal drum + monumental terracotta dome + gold cupola (FG, Bank 4)
        dfg.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[68], outline=pal[65])
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
        dfg.rectangle([rcx - 16, rcy - 14, rcx + 16, rcy + 4], fill=pal[69], outline=pal[65])
        dfg.ellipse([rcx - 20, rcy - 36, rcx + 20, rcy - 6], fill=pal[75], outline=pal[65])
        dfg.arc([rcx - 14, rcy - 34, rcx + 14, rcy - 8], start=270, end=90, fill=pal[74], width=2)
        dfg.line([(rcx, rcy - 36), (rcx, rcy - 8)], fill=pal[76], width=2)
        dfg.ellipse([rcx - 5, rcy - 42, rcx + 5, rcy - 33], fill=pal[79], outline=pal[65])
        dl_fg.rectangle([wx - 4, rcy - 44, ex + 4, sy - h_px + 6], fill=5)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 14, ox, oy, roof_pitch=0, top_margin=0)

    # Helper: Gold Roger's Iconic Tall Execution Scaffold (North-Center of Plaza - Ref 1!)
    def draw_execution_scaffold(u0, v0):
        du, dv = 2, 2
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        # Cast shadow
        d.polygon([(ex, ey), (ex + 22, ey + 11), (sx + 22, sy + 11), (sx, sy)], fill=pal[46])
        # Lower timber scaffold legs & cross-bracing on BG (Bank 3)
        for px_c, py_c in ((wx, wy), (sx, sy), (ex, ey), (nx, ny)):
            d.rectangle([px_c - 2, py_c - 18, px_c + 2, py_c], fill=pal[51], outline=pal[49])
        d.line([(wx, wy - 4), (sx, sy - 16)], fill=pal[50], width=2)
        d.line([(sx, sy - 4), (wx, wy - 16)], fill=pal[50], width=2)
        d.line([(sx, sy - 4), (ex, ey - 16)], fill=pal[50], width=2)
        # Keep marble floor beneath open scaffold legs clean (Bank 4 marble)
        pass
        # Upper tall scaffold tower, cross-bracing & golden execution platform deck on FG (Prio 1, Bank 3)
        h_sc = 46
        for px_c, py_c in ((wx, wy), (sx, sy), (ex, ey), (nx, ny)):
            dfg.rectangle([px_c - 2, py_c - h_sc, px_c + 2, py_c - 16], fill=pal[52], outline=pal[49])
        dfg.line([(wx, wy - 18), (sx, sy - 38)], fill=pal[51], width=2)
        dfg.line([(sx, sy - 18), (wx, wy - 38)], fill=pal[51], width=2)
        dfg.line([(sx, sy - 18), (ex, ey - 38)], fill=pal[51], width=2)
        dfg.line([(ex, ey - 18), (sx, sy - 38)], fill=pal[51], width=2)
        # Upper timber platform deck + railing
        dfg.polygon([(nx, ny - h_sc), (ex, ey - h_sc), (sx, sy - h_sc), (wx, wy - h_sc)], fill=pal[54], outline=pal[49])
        dfg.line([(nx, ny - h_sc - 6), (ex, ey - h_sc - 6), (sx, sy - h_sc - 6), (wx, wy - h_sc - 6), (nx, ny - h_sc - 6)], fill=pal[63], width=2)
        for px_c, py_c in ((nx, ny), (ex, ey), (sx, sy), (wx, wy)):
            dfg.line([(px_c, py_c - h_sc), (px_c, py_c - h_sc - 6)], fill=pal[49], width=2)
        dl_fg.rectangle([wx - 6, ny - h_sc - 8, ex + 6, sy - 14], fill=4)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 10, ox, oy, roof_pitch=0, top_margin=0)

    # Helper: Sculpted Stone Plaza Fountain (with animated Bank 1 turquoise water!)
    def draw_plaza_fountain(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 18, cy - 8, cx + 18, cy + 12], fill=pal[31], outline=pal[25])
        d.ellipse([cx - 14, cy - 6, cx + 14, cy + 8], fill=pal[20], outline=pal[25])
        d.ellipse([cx - 9, cy - 4, cx + 9, cy + 4], fill=pal[21])
        d.rectangle([cx - 3, cy - 12, cx + 3, cy + 2], fill=pal[31], outline=pal[25])
        d.ellipse([cx - 6, cy - 14, cx + 6, cy - 9], fill=pal[24], outline=pal[25])
        dl_bg.ellipse([cx - 20, cy - 16, cx + 20, cy + 14], fill=2)  # Bank 1 animated water!
        cd.ellipse([cx - 16, cy - 6, cx + 16, cy + 10], fill=255)

    # Helper: Walk-Under Red "LOGUETOWN" Market Archway (SE Avenue - Ref 1!)
    def draw_red_market_arch(u0, v0):
        p1x, p1y = iso_to_px(u0, v0, ox, oy)
        p2x, p2y = iso_to_px(u0, v0 + 4, ox, oy)
        for px_p, py_p in ((p1x, p1y), (p2x, p2y)):
            d.rectangle([px_p - 6, py_p - 26, px_p + 6, py_p + 2], fill=pal[115], outline=pal[113])
            d.line([(px_p - 4, py_p - 25), (px_p - 4, py_p + 1)], fill=pal[116])
            dl_bg.rectangle([px_p - 8, py_p - 28, px_p + 8, py_p + 4], fill=8)
            cd.rectangle([px_p - 6, py_p - 6, px_p + 6, py_p + 4], fill=255)
        # Overhead walk-under crimson arch banner on FG (Bank 7)
        dfg.polygon([(p1x - 6, p1y - 22), (p2x - 6, p2y - 22), (p2x + 6, p2y - 40), (p1x + 6, p1y - 40)],
                    fill=pal[115], outline=pal[113])
        dfg.line([(p1x, p1y - 31), (p2x, p2y - 31)], fill=pal[121], width=4)
        dfg.line([(p1x + 4, p1y - 37), (p2x + 4, p2y - 37)], fill=pal[118], width=2)
        dl_fg.rectangle([min(p1x, p2x) - 10, min(p1y, p2y) - 38, max(p1x, p2x) + 10, max(p1y, p2y) - 20], fill=8)

    # Helper: Smoker's Marine Garrison Base (West Walled Compound)
    def draw_smoker_garrison(u0, v0):
        # Blue-roofed Marine Garrison HQ
        du, dv, h_px, pitch = 3, 4, 28, 12
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 18, ey + 9), (sx + 18, sy + 9), (sx, sy)], fill=pal[46])
        _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="stone")
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 3, pal, y_off=8, glowing=False)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 3, pal, y_off=18, glowing=False)
        _mana_draw_scalloped_roof_fg(dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal, roof_bank=3, ridge_dir="ne_sw")
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 12, ox, oy, roof_pitch=0, top_margin=0)

    # Helper: NE Cliffside Lookout Tower
    def draw_ne_lookout_tower(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.rectangle([cx - 10, cy - 22, cx + 10, cy + 4], fill=pal[68], outline=pal[65])
        dfg.rectangle([cx - 10, cy - 34, cx + 10, cy - 20], fill=pal[69], outline=pal[65])
        dfg.polygon([(cx - 13, cy - 33), (cx, cy - 48), (cx + 13, cy - 33)], fill=pal[75], outline=pal[65])
        dl_fg.rectangle([cx - 14, cy - 50, cx + 14, cy - 18], fill=5)
        cd.rectangle([cx - 10, cy - 8, cx + 10, cy + 6], fill=255)

    objs = []
    # Northern Wooded Polestar Cliffs
    objs.append((44, lambda: draw_polestar_cliff(22, 20, 6, 4, 32)))
    objs.append((50, lambda: draw_polestar_cliff(29, 20, 6, 4, 34)))
    objs.append((56, lambda: draw_polestar_cliff(36, 20, 6, 4, 32)))
    objs.append((66, lambda: draw_ne_lookout_tower(47, 21)))

    # Key Landmarks
    objs.append((60, lambda: draw_logue_town_hall(30, 29)))
    objs.append((70, lambda: draw_plaza_fountain(35, 35)))  # Formal Garden Fountain
    objs.append((73, lambda: draw_logue_cathedral(42, 28)))
    objs.append((71, lambda: draw_smoker_garrison(23, 45)))
    objs.append((78, lambda: draw_execution_scaffold(39, 39)))
    objs.append((87, lambda: draw_plaza_fountain(45, 42)))  # Central Plaza Fountain
    objs.append((94, lambda: draw_red_market_arch(50, 41)))

    # Ipponmatsu's Weapon Shop (West of Plaza)
    objs.append((82, lambda: mana_shop(d, dfg, dl_bg, dl_fg, cd, 32, 46, pal, ox, oy, 4, "nw_se", "red", ("sign", "barrels"))))

    # Dense European Town Blocks (Blue & Terracotta Roofs, Harbor Warehouses!)
    logue_buildings = [
        # NW district
        (28, 36, "townhouse", 4, "plaster", "nw_se", ("chimney", "flowerbox")),
        (28, 41, "cottage",   3, "stone",   "ne_sw", ("awning_blue", "flowerbox")),
        # SW district
        (33, 51, "townhouse", 4, "plaster", "ne_sw", ("chimney", "smoke")),
        (39, 51, "cottage",   4, "plaster", "nw_se", ("awning_red", "ivy")),
        # South Harbor Blue-Roofed Warehouses (Ref 1!)
        (45, 52, "warehouse", 3, "wood",    "nw_se", ("barrels",)),
        (51, 50, "warehouse", 3, "wood",    "nw_se", ("barrels", "firewood")),
        # East & SE district
        (48, 36, "townhouse", 3, "stone",   "nw_se", ("chimney", "flowerbox")),
        (51, 46, "cottage",   4, "plaster", "ne_sw", ("awning_red", "sign")),
        (45, 48, "shop",      3, "plaster", "nw_se", ("sign", "flowerbox")),
    ]
    for hu, hv, kind, rb, ws, rdir, exs in logue_buildings:
        if kind == "townhouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, exs=exs:
                         mana_townhouse(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, rdir, exs)))
        elif kind == "cottage":
            objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, exs=exs:
                         mana_cottage(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, ("chimney" in exs), rdir, "shingle", exs)))
        elif kind == "shop":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, rdir=rdir, exs=exs:
                         mana_shop(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, rdir, "blue", exs)))
        elif kind == "warehouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, exs=exs:
                         mana_warehouse(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, exs)))

    # Plaza & Avenue Streetlamps
    for lu, lv in [(38, 46), (47, 46), (38, 38), (48, 38)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    # Wooded Northern Hills, Western Trees & Courtyard Hedges
    logue_trees = [
        (24, 24, "hero_oak", 6, False), (32, 24, "oak", 6, True),
        (40, 24, "hero_oak", 6, True),  (22, 32, "hero_oak", 6, False),
        (22, 38, "oak", 6, True),       (54, 32, "oak", 6, False),
        (54, 38, "hero_oak", 6, True),  (32, 56, "oak", 6, False),
    ]
    for tu, tv, knd, b_idx, flp in logue_trees:
        if (tu, tv) in land:
            objs.append((tu + tv, lambda tu=tu, tv=tv, knd=knd, b_idx=b_idx, flp=flp:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy,
                                            kind=knd, bank_idx=b_idx, flip_x=flp, snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    # Keep Main Harbor Pier, East Market Archway, and West Garrison Avenue 100% open!
    mark_ground_px(53, 53, 11, 3, 0)
    mark_ground_px(48, 41, 5, 3, 0)
    mark_ground_px(27, 44, 10, 3, 0)

    save_bg_4bpp_multibank("bg_loguetown", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_loguetown_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Loguetown 1536", rows, 192, 48, 184, [
        ("Execution Scaffold", 0, -64),
        ("Plaza Fountain", 48, -24),
        ("Town Hall Garden", 0, -144),
        ("Domed Cathedral", 160, -96),
        ("Smoker's Base", -256, -112),
        ("Weapon Shop", -176, -56),
        ("Red Market Arch", 128, 16),
    ])
    return rows





# ==============================================================================
# GRAND LINE ISLAND 1: WHISKY PEAK (1536x1536 Dual-Layer 4bpp Isometric 2.5D!)
#   - Uses raw_png/whisky_peak.png if present (snapped into the 9-bank 144-color
#     4bpp Whisky Peak palette within 640/640 GBA VRAM tiles) and/or procedurally
#     builds the dual-layer base (bg_whisky_peak.bmp) + magenta-keyed foreground
#     (bg_whisky_peak_fg.bmp) with walk-behind roofs, cactus domes & bridges.
#   - Collision grid: 192x192 (8px/cell, 1536x1536 px) packed into COLL_WHISKY_PEAK_1536[192][3]
#     with lower harbor spawn (-144, 120) facing north into Whisky Peak.
# ==============================================================================
WHISKY_SPAWN_WX = -144
WHISKY_SPAWN_WY = 120
WHISKY_CAM_MIN_X = -640
WHISKY_CAM_MAX_X = 640
WHISKY_CAM_MIN_Y = -640
WHISKY_CAM_MAX_Y = 640


def generate_whisky_sea_128():
    """128x64 Panoramic Anime Whisky Peak from the Sea (Colossal Multi-Domed Cactus Mountains + Twin Adobe Banks)."""
    pal = [
        TRANS_KEY,       # 0 transparent
        (246, 242, 232), # 1 sunlit white adobe / foam
        (216, 200, 174), # 2 shaded adobe / gravestone light
        (178, 148, 108), # 3 desert cliff sandstone
        (132, 98, 66),   # 4 shaded canyon cliff
        (134, 178, 102), # 5 sunlit sage cactus ridge
        (92, 144, 82),   # 6 mid cactus rock dome
        (56, 98, 62),    # 7 deep cactus vertical rib shadow
        (206, 128, 72),  # 8 terracotta roof / awning
        (146, 86, 134),  # 9 Baroque Works violet awning
        (46, 146, 206),  # 10 central harbor canal water
        (124, 208, 240), # 11 canal shimmer
        (168, 228, 248), # 12 waterline surf foam
        (232, 204, 146), # 13 sandy beach shore
        (224, 236, 232), # 14 canyon mist haze
        (32, 24, 48),    # 15 ink outline
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    def draw_sea_cactus_mountain(cx, by, rx, ry, buds=()):
        for bdx, bdy, br in buds:
            bx, b_y = cx + bdx, by + bdy
            d.ellipse([bx - br, b_y - br, bx + br, b_y + br], fill=pal[6], outline=pal[15])
            d.ellipse([bx - br + 1, b_y - br + 1, bx + br - 2, b_y + br - 2], fill=pal[5])
            d.line([(bx, b_y - br + 1), (bx, b_y + br - 1)], fill=pal[7])
        d.chord([cx - rx, by - ry, cx + rx, by + ry], start=180, end=360, fill=pal[6], outline=pal[15])
        d.chord([cx - rx + 2, by - ry + 2, cx + rx - 6, by + ry - 2], start=185, end=330, fill=pal[5])
        for frac in (-0.58, -0.22, 0.22, 0.58):
            rx_mid = int(cx + frac * rx)
            d.line([(cx + int(frac * rx * 0.2), by - ry + 2), (rx_mid, by)], fill=pal[7], width=1)
        for gi in range(5):
            ang = math.pi + (math.pi * (gi + 1)) / 6.0
            gx = int(cx + math.cos(ang) * (rx - 1))
            gy = int(by + math.sin(ang) * (ry - 1))
            d.rectangle([gx - 1, gy - 3, gx + 1, gy + 1], fill=pal[2], outline=pal[15])

    draw_sea_cactus_mountain(18, 49, 24, 42, buds=[(-14, -34, 6), (16, -28, 5)])
    draw_sea_cactus_mountain(108, 49, 25, 44, buds=[(-18, -32, 6), (-12, -40, 4), (16, -26, 5)])
    draw_sea_cactus_mountain(40, 50, 17, 29, buds=[(12, -20, 5)])
    draw_sea_cactus_mountain(86, 50, 18, 30, buds=[(-12, -22, 5)])
    d.rectangle([8, 44, 120, 47], fill=pal[14])

    d.polygon([(4, 55), (14, 45), (50, 48), (52, 56)], fill=pal[3], outline=pal[15])
    d.polygon([(76, 56), (78, 48), (114, 45), (124, 55)], fill=pal[3], outline=pal[15])
    for hx, hy, hw, hh, rc in [
        (10, 46, 8, 8, 8), (19, 44, 7, 10, 1), (27, 47, 8, 7, 8), (36, 48, 7, 6, 2), (44, 49, 6, 5, 1),
        (78, 49, 6, 5, 1), (85, 48, 7, 6, 9), (93, 47, 8, 7, 1), (102, 44, 7, 10, 9), (110, 46, 8, 8, 8)
    ]:
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=pal[1], outline=pal[15])
        d.rectangle([hx, hy, hx + hw, hy + 2], fill=pal[rc], outline=pal[15])

    d.rectangle([4, 55, 50, 59], fill=pal[13], outline=pal[15])
    d.rectangle([78, 55, 124, 59], fill=pal[13], outline=pal[15])
    d.polygon([(48, 59), (58, 46), (70, 46), (80, 59)], fill=pal[10], outline=pal[15])
    d.line([(60, 49), (68, 49)], fill=pal[11], width=1)
    d.line([(56, 54), (72, 54)], fill=pal[11], width=1)
    d.rectangle([2, 59, 125, 62], fill=pal[12])
    d.line([(6, 59), (120, 59)], fill=pal[1])
    _save_sea_pano_pair("whisky_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Whisky Peak Sea View (whisky_sea_l + whisky_sea_r)")


def build_iso_whisky_peak_1536(_legacy_pal=None):
    """Grand Line Island 1: Whisky Peak (1536x1536 Dual-Layer 4bpp Isometric 2.5D)."""
    pal = make_mana_island_palette("whisky")
    W, H = 1536, 1536
    ox, oy = 768, 64
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def canal_center(s):
        return int(round(1.6 * math.sin((s - 60) * 0.08)))

    def canal_half_width(s):
        if s >= 106:
            return 5
        if s >= 90:
            return 4
        if s >= 68:
            return 3
        return 2

    def is_canal(u, v):
        s = u + v; diff = u - v
        if s < 64 or s > 122:
            return False
        cc = canal_center(s)
        hw = canal_half_width(s)
        return abs(diff - cc) <= hw

    def is_lower_bridge(u, v):
        s = u + v; diff = u - v
        cc = canal_center(s)
        return (98 <= s <= 101) and (abs(diff - cc) <= 5)

    def is_upper_bridge(u, v):
        s = u + v; diff = u - v
        cc = canal_center(s)
        return (64 <= s <= 67) and (abs(diff - cc) <= 4)

    land = set()
    for u in range(14, 68):
        for v in range(14, 68):
            s = u + v; diff = u - v
            ns = (s - 80.0) / 39.0
            nd = diff / 31.0
            cove = 0.09 * math.sin(s * 0.28) + 0.07 * math.cos(diff * 0.34)
            bay_indent = 0.14 if (s > 110 and abs(diff) < 10) else 0.0
            if (ns * ns + nd * nd) <= (1.0 + cove - bay_indent):
                if is_canal(u, v) and not is_lower_bridge(u, v) and not is_upper_bridge(u, v):
                    continue
                land.add((u, v))

    west_jetty = {(u, v) for u in range(47, 51) for v in range(55, 57)}
    east_jetty = {(u, v) for u in range(55, 57) for v in range(47, 51)}
    land |= west_jetty | east_jetty
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=18)

    def is_town_plaza(u, v):
        s = u + v; diff = u - v
        cc = canal_center(s)
        ad = abs(diff - cc)
        if 72 <= s <= 108 and 5 <= ad <= 16:
            return True
        if 52 <= s <= 65 and abs(diff) <= 13:
            return True
        return False

    def is_canyon_trail(u, v):
        s = u + v; diff = u - v
        cc = canal_center(s)
        ad = abs(diff - cc)
        return (56 <= s <= 112) and (15 <= ad <= 22)

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_lower_bridge(u, v) or is_upper_bridge(u, v) or (u, v) in west_jetty or (u, v) in east_jetty:
            cell_kinds[(u, v)] = "plank"
        elif is_town_plaza(u, v):
            cell_kinds[(u, v)] = "cobble"
        elif is_canyon_trail(u, v):
            cell_kinds[(u, v)] = "dirt"
        else:
            cell_kinds[(u, v)] = "sand"
        if not is_edge or is_lower_bridge(u, v) or is_upper_bridge(u, v) or (u, v) in west_jetty or (u, v) in east_jetty:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "whisky")
    # Scatter 16x8-aligned desert scrub tufts & tiny sandstone pebbles on sandy canyon edges
    for (u, v), k in cell_kinds.items():
        if k == "sand" and ((u & 1) == (v & 1)):
            hsh = (u * 19 + v * 13) % 17
            if hsh == 0:
                cx, cy = iso_to_px(u, v, ox, oy)
                sx = (cx // 16) * 16 + 3; sy = (cy // 8) * 8 + 2
                d.line([(sx, sy + 2), (sx + 4, sy + 2)], fill=pal[10])
                d.point([(sx + 1, sy + 1), (sx + 3, sy + 1), (sx + 2, sy)], fill=pal[11])
                dl_bg.rectangle([sx - 1, sy - 1, sx + 5, sy + 3], fill=1)

    def draw_bridge_rails(s_mid, half_w, is_suspension=False):
        cc = canal_center(s_mid)
        for side_s in (s_mid - 1.5, s_mid + 1.8):
            u_l = int(round((side_s + (cc - half_w)) / 2.0))
            v_l = int(round((side_s - (cc - half_w)) / 2.0))
            u_r = int(round((side_s + (cc + half_w)) / 2.0))
            v_r = int(round((side_s - (cc + half_w)) / 2.0))
            p0 = iso_to_px(u_l, v_l, ox, oy)
            p1 = iso_to_px(u_r, v_r, ox, oy)
            for px_p, py_p in (p0, p1):
                dfg.rectangle([px_p - 2, py_p - 12, px_p + 2, py_p + 1], fill=pal[51], outline=pal[49])
                dfg.point([(px_p - 1, py_p - 11)], fill=pal[54])
            mid_x = (p0[0] + p1[0]) // 2
            mid_y = (p0[1] + p1[1]) // 2 + (3 if is_suspension else 0)
            dfg.line([(p0[0], p0[1] - 10), (mid_x, mid_y - 10), (p1[0], p1[1] - 10)], fill=pal[49], width=3)
            dfg.line([(p0[0], p0[1] - 10), (mid_x, mid_y - 10), (p1[0], p1[1] - 10)], fill=pal[63], width=1)
            dl_fg.rectangle([min(p0[0], p1[0]) - 6, min(p0[1], p1[1]) - 15, max(p0[0], p1[0]) + 6, max(p0[1], p1[1]) + 4], fill=4)

    def draw_colossal_cactus_mountain(u, v, rx=64, ry=88, buds=(), n_graves=9):
        cx, cy = iso_to_px(u, v, ox, oy)
        bg_px = img.load()
        fg_px = fg.load()
        lb_px = lock_bg.load()
        lf_px = lock_fg.load()
        split_y = cy - 10

        d.ellipse([cx - rx + 8, cy - 12, cx + rx + 22, cy + 20], fill=pal[108])
        d.ellipse([cx - rx + 2, cy - 8, cx + rx + 12, cy + 16], fill=pal[107])
        dl_bg.ellipse([cx - rx - 2, cy - 14, cx + rx + 24, cy + 22], fill=7)

        def paint_ribbed_dome(dcx, dcy, drx, dry, is_bud=False, num_ribs=7):
            y_top = max(0, int(dcy - dry - 2))
            y_bot = min(H - 1, int(dcy + (dry if is_bud else 14)))
            x_min = max(0, int(dcx - drx - 2))
            x_max = min(W - 1, int(dcx + drx + 2))
            for y in range(y_top, y_bot + 1):
                for x in range(x_min, x_max + 1):
                    nx = (x - dcx) / float(drx)
                    if is_bud:
                        ny = (y - dcy) / float(dry)
                        r2 = nx * nx + ny * ny
                        if r2 > 1.0:
                            continue
                    else:
                        if y <= dcy:
                            ny = (y - dcy) / float(dry)
                            r2 = nx * nx + ny * ny
                            if r2 > 1.0:
                                continue
                        else:
                            ny = (y - dcy) / 14.0
                            r2 = nx * nx + ny * ny
                            if r2 > 1.0:
                                continue
                            ny = 0.0

                    if r2 > 0.91:
                        col = pal[97]
                    else:
                        theta = math.asin(max(-0.99, min(0.99, nx)))
                        rib_val = math.cos(theta * num_ribs)
                        lit = -0.58 * nx - 0.52 * ny + 0.26 * rib_val
                        if rib_val < -0.78:
                            col = pal[97]
                        elif lit > 0.42:
                            col = pal[102]
                        elif lit > 0.16:
                            col = pal[101]
                        elif lit > -0.14:
                            col = pal[100]
                        elif lit > -0.44:
                            col = pal[99]
                        else:
                            col = pal[98]
                        if not is_bud and y > dcy + 4 and col in (pal[98], pal[99]):
                            col = pal[103] if ((x + y) & 1) else pal[98]

                    if y < split_y:
                        fg_px[x, y] = col
                        lf_px[x, y] = 7
                    else:
                        bg_px[x, y] = col
                        lb_px[x, y] = 7

        for bdx, bdy, brx, bry, front in buds:
            if not front:
                paint_ribbed_dome(cx + bdx, cy + bdy, brx, bry, is_bud=True, num_ribs=5)

        paint_ribbed_dome(cx, cy, rx, ry, is_bud=False, num_ribs=9)

        for bdx, bdy, brx, bry, front in buds:
            if front:
                paint_ribbed_dome(cx + bdx, cy + bdy, brx, bry, is_bud=True, num_ribs=5)

        for i in range(n_graves):
            ang = math.pi + (math.pi * (i + 1)) / float(n_graves + 1)
            gx = int(cx + math.cos(ang) * (rx - 3))
            gy = int(cy + math.sin(ang) * (ry - 3))
            dfg.rectangle([gx - 2, gy - 7, gx + 2, gy + 1], fill=pal[105], outline=pal[97])
            dfg.line([(gx - 1, gy - 6), (gx + 1, gy - 6)], fill=pal[106])
            dfg.point([(gx, gy - 4)], fill=pal[103])
            dl_fg.rectangle([gx - 4, gy - 9, gx + 4, gy + 3], fill=7)
        for rib_f in (-0.48, 0.0, 0.48):
            for h_f in (0.38, 0.68):
                gx = int(cx + rib_f * rx * math.sqrt(max(0.1, 1.0 - h_f * h_f)))
                gy = int(cy - h_f * ry)
                dfg.rectangle([gx - 2, gy - 5, gx + 2, gy + 1], fill=pal[104], outline=pal[97])
                dfg.point([(gx - 1, gy - 4)], fill=pal[106])
                dl_fg.rectangle([gx - 3, gy - 6, gx + 3, gy + 2], fill=7)

        cd.ellipse([cx - rx + 8, cy - 10, cx + rx - 8, cy + 12], fill=255)

    def draw_desert_adobe(u0, v0, du=2, dv=2, h_px=20, style="flat", awning=None):
        h_px = max(34, h_px + 12)
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)

        d.polygon([(ex, ey), (ex + 16, ey + 8), (sx + 16, sy + 8), (sx, sy)], fill=pal[46])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[68], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[67], outline=pal[65])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 4), (wx, wy - 4)], fill=pal[66], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 4), (sx, sy - 4)], fill=pal[66], outline=pal[65])
        d.line([(wx + 2, wy - 5), (wx + 2, wy - h_px + 2)], fill=pal[69], width=1)
        for frac in (0.25, 0.50, 0.75):
            vx = int(wx + (sx - wx) * frac); vy = int(wy + (sy - wy) * frac) - h_px + 3
            d.rectangle([vx - 1, vy, vx + 1, vy + 2], fill=pal[70])

        _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, max(1, dv), pal, y_off=7, glowing=True)

        if style in ("stepped", "flat") and du >= 2:
            lx = (sx + ex) // 2 + 4; ly = (sy + ey) // 2 + 1
            d.line([(lx - 2, ly), (lx - 2, ly - h_px + 2)], fill=pal[70], width=1)
            d.line([(lx + 3, ly - 2), (lx + 3, ly - h_px)], fill=pal[70], width=1)
            for ry_l in range(3, h_px - 2, 4):
                d.line([(lx - 2, ly - ry_l), (lx + 3, ly - ry_l - 2)], fill=pal[71], width=1)

        dfg.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[69], outline=pal[65])
        dfg.polygon([(nx, ny - h_px + 3), (ex - 5, ey - h_px + 1), (sx, sy - h_px - 3), (wx + 5, wy - h_px + 1)],
                    fill=pal[72], outline=pal[66])
        dl_fg.polygon([(nx - 3, ny - h_px - 3), (ex + 3, ey - h_px + 3), (sx + 3, sy - h_px + 3), (wx - 3, wy - h_px + 3)], fill=5)

        if style == "fort":
            for frac in (0.15, 0.45, 0.75):
                bx = int(wx + (sx - wx) * frac); by = int(wy + (sy - wy) * frac) - h_px
                dfg.rectangle([bx - 3, by - 5, bx + 3, by + 1], fill=pal[69], outline=pal[65])
                bx2 = int(sx + (ex - sx) * frac); by2 = int(sy + (ey - sy) * frac) - h_px
                dfg.rectangle([bx2 - 3, by2 - 5, bx2 + 3, by2 + 1], fill=pal[68], outline=pal[65])
            rx_c, ry_c = (nx + sx) // 2, (ny + sy) // 2 - h_px
            dfg.rectangle([rx_c - 12, ry_c - 10, rx_c + 12, ry_c - 6], fill=pal[75], outline=pal[65])
            dfg.line([(rx_c - 10, ry_c - 6), (rx_c - 10, ry_c + 2)], fill=pal[70], width=2)
            dfg.line([(rx_c + 10, ry_c - 6), (rx_c + 10, ry_c + 2)], fill=pal[70], width=2)
            dl_fg.rectangle([wx - 4, ny - h_px - 14, ex + 4, sy - h_px + 4], fill=5)
        elif style == "stepped":
            u2, v2, du2, dv2, h2 = u0, v0, max(1, du - 1), max(1, dv - 1), 14
            n2x, n2y = iso_to_px(u2, v2, ox, oy - h_px)
            e2x, e2y = iso_to_px(u2 + du2, v2, ox, oy - h_px)
            s2x, s2y = iso_to_px(u2 + du2, v2 + dv2, ox, oy - h_px)
            w2x, w2y = iso_to_px(u2, v2 + dv2, ox, oy - h_px)
            dfg.polygon([(w2x, w2y), (s2x, s2y), (s2x, s2y - h2), (w2x, w2y - h2)], fill=pal[68], outline=pal[65])
            dfg.polygon([(s2x, s2y), (e2x, e2y), (e2x, e2y - h2), (s2x, s2y - h2)], fill=pal[67], outline=pal[65])
            dfg.polygon([(n2x, n2y - h2), (e2x, e2y - h2), (s2x, s2y - h2), (w2x, w2y - h2)], fill=pal[69], outline=pal[65])
            dfg.polygon([(n2x, n2y - h2 + 2), (e2x - 3, e2y - h2 + 1), (s2x, s2y - h2 - 2), (w2x + 3, w2y - h2 + 1)], fill=pal[75], outline=pal[66])
            dl_fg.rectangle([w2x - 3, n2y - h2 - 3, e2x + 3, s2y + 3], fill=5)
        elif style == "domed":
            rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
            dfg.ellipse([rcx - 16, rcy - 20, rcx + 16, rcy + 4], fill=pal[68], outline=pal[65])
            dfg.ellipse([rcx - 14, rcy - 18, rcx + 8, rcy - 2], fill=pal[69])
            dfg.ellipse([rcx - 3, rcy - 24, rcx + 3, rcy - 18], fill=pal[79], outline=pal[65])
            dl_fg.rectangle([rcx - 18, rcy - 26, rcx + 18, rcy + 6], fill=5)

        if awning:
            if awning == "crimson":
                ca, cb, co, lk = pal[115], pal[118], pal[113], 8
            elif awning == "violet":
                ca, cb, co, lk = pal[125], pal[118], pal[113], 8
            else:
                ca, cb, co, lk = pal[57], pal[62], pal[49], 4
            for i in range(4):
                t0 = (i + 0.2) / 4.4; t1 = (i + 1.2) / 4.4
                ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 13
                ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 13
                poly = [(ax0, ay0), (ax1, ay1), (ax1 - 4, ay1 + 5), (ax0 - 4, ay0 + 5)]
                dfg.polygon(poly, fill=ca if (i % 2 == 0) else cb, outline=co)
                dl_fg.polygon(poly, fill=lk)

        # Clean inset ground-only footprint (zero upward wall inflation -> smooth walk-behind & alley gaps!)
        gcx = (nx + sx) // 2; gcy = (ny + sy) // 2
        inset_pts = [
            (int(nx + (gcx - nx) * 0.22), int(ny + (gcy - ny) * 0.22)),
            (int(ex + (gcx - ex) * 0.22), int(ey + (gcy - ey) * 0.22)),
            (int(sx + (gcx - sx) * 0.22), int(sy + (gcy - sy) * 0.22)),
            (int(wx + (gcx - wx) * 0.22), int(wy + (gcy - wy) * 0.22)),
        ]
        cd.polygon(inset_pts, fill=255)

    def draw_desert_watchtower(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 10, cy - 2, cx + 14, cy + 8], fill=pal[123])
        for lx in (-8, 8):
            d.line([(cx + lx, cy + 2), (cx + lx // 2, cy - 20)], fill=pal[119], width=3)
            dfg.line([(cx + lx // 2, cy - 20), (cx + lx // 2, cy - 34)], fill=pal[119], width=2)
        d.line([(cx - 7, cy - 4), (cx + 7, cy - 14)], fill=pal[120], width=1)
        d.line([(cx + 7, cy - 4), (cx - 7, cy - 14)], fill=pal[120], width=1)
        dfg.rectangle([cx - 12, cy - 36, cx + 12, cy - 26], fill=pal[120], outline=pal[113])
        dfg.line([(cx - 12, cy - 36), (cx + 12, cy - 36)], fill=pal[121], width=2)
        dl_fg.rectangle([cx - 14, cy - 38, cx + 14, cy - 18], fill=8)
        cd.rectangle([cx - 9, cy - 5, cx + 9, cy + 5], fill=255)

    def draw_canal_rowboat(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 15, cy - 5, cx + 15, cy + 8], fill=pal[23])
        d.polygon([(cx - 12, cy + 1), (cx - 4, cy - 5), (cx + 11, cy - 3), (cx + 13, cy + 2), (cx + 3, cy + 6), (cx - 9, cy + 5)],
                  fill=pal[120], outline=pal[113])
        d.line([(cx - 6, cy), (cx + 7, cy + 1)], fill=pal[119], width=2)
        dl_bg.rectangle([cx - 16, cy - 7, cx + 16, cy + 9], fill=8)

    def draw_small_saguaro(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8
        cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 4, cy - 1, cx + 7, cy + 4], fill=pal[139])
        d.rectangle([cx - 2, cy - 16, cx + 2, cy + 1], fill=pal[131], outline=pal[129])
        d.line([(cx - 1, cy - 15), (cx - 1, cy)], fill=pal[133])
        d.rectangle([cx - 6, cy - 12, cx - 2, cy - 9], fill=pal[132], outline=pal[129])
        d.rectangle([cx - 6, cy - 16, cx - 4, cy - 9], fill=pal[132], outline=pal[129])
        d.point([(cx - 5, cy - 15), (cx, cy - 16)], fill=pal[143])  # Desert cactus bloom!
        d.rectangle([cx + 2, cy - 10, cx + 6, cy - 7], fill=pal[131], outline=pal[129])
        d.rectangle([cx + 4, cy - 13, cx + 6, cy - 7], fill=pal[131], outline=pal[129])
        dl_bg.rectangle([cx - 8, cy - 18, cx + 8, cy + 5], fill=9)
        cd.rectangle([cx - 4, cy - 3, cx + 4, cy + 3], fill=255)

    def draw_banquet_table(u, v):
        """Festive Whisky Peak outdoor banquet table with rum barrels & golden ale mugs (16x8 aligned)."""
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8
        cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 14, cy - 2, cx + 16, cy + 8], fill=pal[123])
        # Table legs & apron
        d.rectangle([cx - 12, cy - 1, cx - 9, cy + 5], fill=pal[119], outline=pal[113])
        d.rectangle([cx + 9, cy - 1, cx + 12, cy + 5], fill=pal[119], outline=pal[113])
        # Sunlit oak tabletop with festive crimson runner
        d.rectangle([cx - 14, cy - 7, cx + 14, cy + 1], fill=pal[120], outline=pal[113])
        d.line([(cx - 13, cy - 6), (cx + 13, cy - 6)], fill=pal[121])
        d.rectangle([cx - 10, cy - 5, cx + 10, cy - 2], fill=pal[115])
        # Golden ale tankards & feast platters!
        for mx in (-8, -2, 4, 9):
            d.rectangle([cx + mx, cy - 8, cx + mx + 2, cy - 5], fill=pal[121], outline=pal[113])
            d.point([(cx + mx, cy - 8)], fill=pal[118])  # Frothy foam top
        dl_bg.rectangle([cx - 15, cy - 9, cx + 16, cy + 8], fill=8)
        cd.rectangle([cx - 9, cy - 3, cx + 9, cy + 3], fill=255)

    def draw_whisky_barrels_pots(u, v):
        """Stacked Whisky barrels, cargo crate & terracotta desert amphoras (16x8 aligned)."""
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8
        cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 10, cy - 1, cx + 12, cy + 6], fill=pal[123])
        # Whisky barrel
        d.ellipse([cx - 9, cy - 9, cx - 1, cy + 2], fill=pal[119], outline=pal[113])
        d.ellipse([cx - 8, cy - 9, cx - 2, cy - 5], fill=pal[120], outline=pal[113])
        d.line([(cx - 8, cy - 3), (cx - 2, cy - 3)], fill=pal[121])
        # Terracotta desert amphora jar
        d.ellipse([cx + 1, cy - 7, cx + 8, cy + 2], fill=pal[115], outline=pal[113])
        d.rectangle([cx + 3, cy - 10, cx + 6, cy - 6], fill=pal[116], outline=pal[113])
        d.point([(cx + 3, cy - 5)], fill=pal[118])
        dl_bg.rectangle([cx - 10, cy - 11, cx + 12, cy + 7], fill=8)
        cd.rectangle([cx - 6, cy - 3, cx + 6, cy + 2], fill=255)

    def draw_canyon_boulder_grave(u, v, with_cross=True):
        """Weathered sandstone boulder & Baroque Works bounty-hunter gravestone cross (16x8 aligned)."""
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8
        cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 10, cy - 1, cx + 12, cy + 6], fill=pal[108])
        d.ellipse([cx - 10, cy - 7, cx + 8, cy + 3], fill=pal[103], outline=pal[97])
        d.ellipse([cx - 8, cy - 6, cx + 4, cy], fill=pal[104])
        d.line([(cx - 6, cy - 5), (cx, cy - 5)], fill=pal[105])
        if with_cross:
            d.rectangle([cx + 1, cy - 15, cx + 4, cy - 2], fill=pal[105], outline=pal[97])
            d.rectangle([cx - 2, cy - 12, cx + 7, cy - 9], fill=pal[105], outline=pal[97])
            d.line([(cx + 2, cy - 14), (cx + 2, cy - 3)], fill=pal[106])
        dl_bg.rectangle([cx - 11, cy - 16, cx + 12, cy + 7], fill=7)
        cd.rectangle([cx - 9, cy - 5, cx + 8, cy + 4], fill=255)

    def draw_festive_bunting(s_mid, half_w):
        """Colorful Whisky Peak welcome party pennant banner strung overhead across the canal bridges!"""
        cc = canal_center(s_mid)
        u_l = int(round((s_mid + (cc - half_w)) / 2.0))
        v_l = int(round((s_mid - (cc - half_w)) / 2.0))
        u_r = int(round((s_mid + (cc + half_w)) / 2.0))
        v_r = int(round((s_mid - (cc + half_w)) / 2.0))
        p0 = iso_to_px(u_l, v_l, ox, oy)
        p1 = iso_to_px(u_r, v_r, ox, oy)
        # Tall wooden banner poles on FG
        for px_p, py_p in (p0, p1):
            dfg.rectangle([px_p - 2, py_p - 30, px_p + 1, py_p - 10], fill=pal[119], outline=pal[113])
        # Sagging rope with alternating crimson, gold & Baroque violet triangular pennants
        n_flags = 9
        for k in range(n_flags):
            t0 = k / float(n_flags); t1 = (k + 1) / float(n_flags)
            tm = 0.5 * (t0 + t1)
            sag0 = int(round(6 * math.sin(t0 * math.pi)))
            sag1 = int(round(6 * math.sin(t1 * math.pi)))
            sagm = int(round(6 * math.sin(tm * math.pi)))
            x0 = int(p0[0] + (p1[0] - p0[0]) * t0); y0 = int(p0[1] + (p1[1] - p0[1]) * t0) - 28 + sag0
            x1 = int(p0[0] + (p1[0] - p0[0]) * t1); y1 = int(p0[1] + (p1[1] - p0[1]) * t1) - 28 + sag1
            xm = int(p0[0] + (p1[0] - p0[0]) * tm); ym = int(p0[1] + (p1[1] - p0[1]) * tm) - 21 + sagm
            fc = pal[115] if (k % 3 == 0) else (pal[121] if (k % 3 == 1) else pal[125])
            dfg.polygon([(x0, y0), (x1, y1), (xm, ym)], fill=fc, outline=pal[113])
        dl_fg.rectangle([min(p0[0], p1[0]) - 6, min(p0[1], p1[1]) - 34, max(p0[0], p1[0]) + 6, max(p0[1], p1[1]) - 8], fill=8)

    objs = []
    cactus_mountains = [
        # Towering North-West & North-East Colossal Cactus Rock Peaks (anime-accurate skyline!)
        (19, 28, 96, 142, [(-68, -98, 26, 32, False), (60, -104, 22, 28, False), (-36, -124, 16, 20, False)], 12),
        (29, 18, 102, 148, [(-72, -102, 24, 30, False), (-52, -120, 18, 22, False), (66, -92, 26, 32, False)], 13),
        # Mid-canyon flanking cactus domes
        (24, 38, 62, 92,  [(46, -60, 18, 22, True), (-38, -56, 15, 19, False)], 8),
        (38, 24, 64, 96,  [(-48, -58, 18, 22, True), (40, -54, 16, 20, False)], 8),
        # Outer rim cactus peaks framing the harbor
        (24, 50, 52, 76,  [(-36, -48, 15, 19, False)], 7),
        (33, 60, 48, 68,  [(32, -42, 13, 16, True)], 6),
        (50, 24, 52, 76,  [(36, -48, 15, 19, False)], 7),
        (60, 33, 48, 68,  [(-32, -42, 13, 16, True)], 6),
    ]
    for cu, cv, rx, ry, buds, ng in cactus_mountains:
        objs.append((cu + cv - 12, lambda cu=cu, cv=cv, rx=rx, ry=ry, buds=buds, ng=ng:
                     draw_colossal_cactus_mountain(cu, cv, rx, ry, buds, ng)))

    west_buildings = [
        (38, 49, 4, 3, 26, "fort",    "crimson"),
        (33, 42, 3, 2, 24, "stepped", "teal"),
        (43, 56, 3, 2, 22, "stepped", "crimson"),
        (34, 54, 2, 2, 20, "domed",   "teal"),
        (29, 47, 2, 2, 22, "domed",   None),
        (39, 60, 2, 2, 18, "flat",    "teal"),
        (30, 38, 2, 2, 20, "stepped", "crimson"),
        (33, 48, 2, 2, 18, "flat",    "crimson"),
        (38, 56, 2, 2, 20, "flat",    "violet"),
        (30, 56, 2, 2, 18, "flat",    None),
    ]
    for hu, hv, du, dv, hh, st, aw in west_buildings:
        objs.append((hu + hv + 5, lambda hu=hu, hv=hv, du=du, dv=dv, hh=hh, st=st, aw=aw:
                     draw_desert_adobe(hu, hv, du, dv, hh, st, aw)))

    east_buildings = [
        (49, 38, 4, 3, 26, "domed",   "violet"),
        (42, 33, 3, 2, 24, "stepped", "crimson"),
        (56, 43, 3, 2, 22, "stepped", "violet"),
        (54, 34, 2, 2, 20, "domed",   "crimson"),
        (47, 29, 2, 2, 22, "stepped", "teal"),
        (60, 39, 2, 2, 18, "flat",    "crimson"),
        (38, 30, 2, 2, 20, "flat",    "teal"),
        (48, 33, 2, 2, 18, "flat",    "violet"),
        (56, 38, 2, 2, 20, "flat",    "crimson"),
        (56, 30, 2, 2, 18, "flat",    None),
    ]
    for hu, hv, du, dv, hh, st, aw in east_buildings:
        objs.append((hu + hv + 5, lambda hu=hu, hv=hv, du=du, dv=dv, hh=hh, st=st, aw=aw:
                     draw_desert_adobe(hu, hv, du, dv, hh, st, aw)))

    objs.append((25 + 25 + 4, lambda: draw_desert_adobe(25, 25, 3, 2, 24, "fort", "violet")))
    objs.append((34 + 57, lambda: draw_desert_watchtower(34, 57)))
    objs.append((57 + 34, lambda: draw_desert_watchtower(57, 34)))
    objs.append((44 + 50, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 44, 50, pal, ox, oy, "red")))
    objs.append((50 + 44, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 50, 44, pal, ox, oy, "blue")))

    for ru, rv in [(51, 56), (55, 51), (44, 46)]:
        objs.append((ru + rv, lambda ru=ru, rv=rv: draw_canal_rowboat(ru, rv)))

    objs.append((101, lambda: draw_bridge_rails(99.5, 4.5, is_suspension=False)))
    objs.append((102, lambda: draw_festive_bunting(99.5, 4.6)))
    objs.append((67,  lambda: draw_bridge_rails(65.5, 3.8, is_suspension=True)))
    objs.append((68,  lambda: draw_festive_bunting(65.5, 4.0)))

    # Festive Welcome Banquet Tables in West & East Plazas!
    for bu, bv in [(42, 51), (41, 47), (51, 42), (47, 41)]:
        if (bu, bv) in land:
            objs.append((bu + bv + 1, lambda bu=bu, bv=bv: draw_banquet_table(bu, bv)))

    # Dockside Whisky Barrels & Terracotta Desert Amphoras!
    for ku, kv in [(46, 55), (48, 53), (55, 46), (53, 48), (37, 45), (45, 37)]:
        if (ku, kv) in land:
            objs.append((ku + kv + 1, lambda ku=ku, kv=kv: draw_whisky_barrels_pots(ku, kv)))

    # Northern Canyon Gravestone Crosses & Weathered Sandstone Boulders!
    for gu, gv, wc in [(29, 28, True), (32, 26, True), (26, 32, True), (36, 29, True),
                       (28, 36, False), (23, 44, True), (44, 23, True), (36, 61, False), (61, 36, False)]:
        if (gu, gv) in land:
            objs.append((gu + gv, lambda gu=gu, gv=gv, wc=wc: draw_canyon_boulder_grave(gu, gv, wc)))

    for idx_p, (pu, pv) in enumerate([(44, 65), (49, 64), (65, 44), (64, 49), (26, 56), (56, 26)]):
        if (pu, pv) in land:
            objs.append((pu + pv, lambda pu=pu, pv=pv, idx_p=idx_p:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, pu, pv, pal, ox, oy,
                                            kind="palm", bank_idx=8, flip_x=(idx_p % 2 == 1), snap_x=16, snap_y=8)))

    for su, sv in [(37, 63), (63, 37), (29, 53), (53, 29), (27, 42), (42, 27)]:
        if (su, sv) in land:
            objs.append((su + sv, lambda su=su, sv=sv: draw_small_saguaro(su, sv)))

    for lu, lv in [(45, 53), (42, 46), (53, 45), (46, 42), (33, 33), (38, 57), (57, 38)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    # Procedural tile-aligned Whisky Peak (fits cleanly within GBA 4bpp VRAM without blocky tile compression)

    # Keep bridges, jetties, west/east promenades, upper plateau & spawn walkable
    for (u, v) in sorted_land:
        if is_lower_bridge(u, v) or is_upper_bridge(u, v) or (u, v) in west_jetty or (u, v) in east_jetty:
            cx, cy = iso_to_px(u, v, ox, oy)
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    save_bg_4bpp_multibank("bg_whisky_peak", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_whisky_peak_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=28)
    rows = pack_coll_192(coll_192)

    verify_bfs_walkability("Whisky Peak 1536", rows, 192, WHISKY_SPAWN_WX, WHISKY_SPAWN_WY, [
        ("West Jetty Spawn", WHISKY_SPAWN_WX, WHISKY_SPAWN_WY),
        ("Banquet Hall", -128, 48),
        ("Lower Harbor Bridge", 0, 96),
        ("East BW Hideout", 128, 48),
        ("Upper Suspension Bridge", 0, -176),
        ("North Canyon Plaza", 0, -224),
    ])
    return rows


# ==============================================================================


# ==============================================================================
# GRAND LINE ISLAND 2: LITTLE GARDEN (1536x1536 Dual-Layer 4bpp Isometric 2.5D!)
#   Faithful to the original One Piece Little Garden island layout (Screenshot_20261213_211330):
#   - TWO COLOSSAL Jungle-Overgrown Sea King Ribcage & Skull Mountain Ranges (NW & SE)
#     with dark twilight-indigo cavern hollows between giant ivory ribs and lush green jungle canopies draped on top!
#   - Central Lush Prehistoric Jungle Valley with Northern Crater Lake & Winding River to the South-West Landing Beach!
#   - Ring of Active Smoking Volcanoes around the island perimeter + Dorry & Brogy's Camps + Mr. 3's Wax Hut!
# ==============================================================================
LITTLE_GARDEN_SPAWN_WX = -160
LITTLE_GARDEN_SPAWN_WY = 168
LITTLE_GARDEN_CAM_MIN_X = -640
LITTLE_GARDEN_CAM_MAX_X = 640
LITTLE_GARDEN_CAM_MIN_Y = -640
LITTLE_GARDEN_CAM_MAX_Y = 640


def generate_little_garden_sea_128():
    """128x64 Panoramic Anime Little Garden from the Sea (matches Screenshot_20261213_211330 top-right & top-left!)."""
    pal = [
        TRANS_KEY,       # 0 transparent
        (246, 248, 244), # 1 sunlit ivory skeleton ribs & surf foam
        (206, 212, 224), # 2 shaded fossil bone / volcanic steam
        (36, 28, 64),    # 3 deep purple-indigo cavern shadow inside giant ribs
        (68, 56, 104),   # 4 mid violet cavern interior
        (136, 200, 72),  # 5 bright sunlit jungle canopy draped over ribs
        (78, 156, 56),   # 6 mid lush prehistoric jungle slope
        (38, 96, 48),    # 7 deep jungle shadow
        (120, 78, 48),   # 8 perimeter volcano cone shade
        (168, 112, 64),  # 9 perimeter volcano sunlit ridge
        (240, 108, 40),  # 10 glowing crater magma
        (232, 204, 146), # 11 golden landing beach
        (56, 160, 216),  # 12 lagoon / river mouth water
        (168, 228, 248), # 13 waterline surf foam
        (248, 208, 72),  # 14 magma spark
        (24, 24, 48),    # 15 ink outline
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Lush green island base mound
    d.polygon([(4, 56), (14, 40), (114, 40), (124, 56)], fill=pal[7], outline=pal[15])
    d.polygon([(10, 54), (20, 41), (108, 41), (118, 54)], fill=pal[6])

    def draw_sea_colossal_rib_ridge(x0, y0, x1, y1, h_ridge, flip=False):
        # Dark purple-indigo cavern body under giant white ribs
        pts = [(x0, y0), (x0 + 10, y0 - h_ridge), (x1 - 10, y1 - h_ridge), (x1, y1)]
        d.polygon(pts, fill=pal[3], outline=pal[15])
        d.polygon([(x0 + 6, y0 - 2), (x0 + 12, y0 - h_ridge + 3), (x1 - 12, y1 - h_ridge + 3), (x1 - 6, y1 - 2)], fill=pal[4])
        # Massive curved ivory rib arches
        n_r = 6
        for k in range(n_r):
            t = (k + 0.5) / float(n_r)
            rx = int(x0 + (x1 - x0) * t)
            ry = int(y0 + (y1 - y0) * t)
            d.line([(rx - 2, ry), (rx - 4, ry - h_ridge + 2)], fill=pal[2], width=3)
            d.line([(rx - 3, ry), (rx - 5, ry - h_ridge + 2)], fill=pal[1], width=2)
        # Giant skull at one end
        sx = x1 - 4 if not flip else x0 + 4
        sy = y1 - 6 if not flip else y0 - 6
        d.ellipse([sx - 8, sy - 8, sx + 8, sy + 5], fill=pal[1], outline=pal[15])
        d.ellipse([sx - 3, sy - 4, sx + 2, sy + 1], fill=pal[3])
        # Thick bright-green jungle canopy draped across the top spine of the ribs!
        for k in range(7):
            t = k / 6.0
            cx = int(x0 + 6 + (x1 - x0 - 12) * t)
            cy = int(y0 + (y1 - y0) * t) - h_ridge + 2
            d.ellipse([cx - 7, cy - 5, cx + 7, cy + 4], fill=pal[6], outline=pal[15])
            d.ellipse([cx - 5, cy - 4, cx + 4, cy + 1], fill=pal[5])

    # Left & Right Colossal Jungle-Draped Sea King Skeleton Ridges (matching Screenshot top-right!)
    draw_sea_colossal_rib_ridge(12, 46, 56, 42, 22, flip=False)
    draw_sea_colossal_rib_ridge(68, 43, 114, 48, 21, flip=True)

    # Ring of smaller perimeter volcanoes with glowing magma craters & smoke puffs
    for vx, vy, vw, vh in [(24, 52, 9, 12), (56, 49, 10, 14), (82, 51, 9, 12), (108, 53, 8, 11)]:
        d.polygon([(vx - vw, vy), (vx - 2, vy - vh), (vx + 2, vy - vh), (vx + vw, vy)], fill=pal[8], outline=pal[15])
        d.polygon([(vx - vw + 1, vy), (vx - 2, vy - vh + 1), (vx, vy - vh + 1), (vx - 2, vy)], fill=pal[9])
        d.rectangle([vx - 2, vy - vh, vx + 2, vy - vh + 2], fill=pal[10])
        d.ellipse([vx - 3, vy - vh - 5, vx + 4, vy - vh - 1], fill=pal[2])

    # Golden landing beach, central river mouth & surf foam
    d.rectangle([6, 54, 122, 59], fill=pal[11], outline=pal[15])
    d.polygon([(58, 59), (61, 51), (67, 51), (70, 59)], fill=pal[12], outline=pal[15])
    d.rectangle([2, 59, 125, 62], fill=pal[13])
    d.line([(6, 59), (120, 59)], fill=pal[1])
    _save_sea_pano_pair("little_garden_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Little Garden Sea View (little_garden_sea_l + little_garden_sea_r)")


def build_iso_little_garden_1536(_legacy_pal=None):
    """Grand Line Island 2: Little Garden (1536x1536 Dual-Layer 4bpp) — GIANT-SCALE EDITION!
    - GBA-screen-filling Twin Active Volcanoes (~200px wide, 184px tall!)
    - GBA-screen-filling Colossal Dinosaur Skeletons & T-Rex Skulls (~240px long, 108px tall!)
    - Colossal 136-152px tall Prehistoric Jungle Trees (Straw Hats look like ants beneath them!)
    - Single winding jungle river + natural timber crossing + SE Landing Dock + Mr. 3 Wax House!
    """
    pal = make_mana_island_palette("little_garden")
    W, H = 1536, 1536
    ox, oy = 768, 64
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def is_jungle_river(u, v):
        if u < 41 or v < 35 or (u + v) > 122:
            return False
        s = u + v
        target_diff = 5.0 - 0.08 * (s - 76) + 2.2 * math.sin((s - 76) * 0.14)
        hw = 2.6 if s >= 106 else 1.7
        return abs((u - v) - target_diff) <= hw

    def is_fallen_log_crossing(u, v):
        s = u + v
        return (92 <= s <= 95) and (44 <= u <= 51) and (43 <= v <= 50)

    land = set()
    for u in range(12, 70):
        for v in range(12, 70):
            s = u + v; diff = u - v
            ns = (s - 80.0) / 41.0
            nd = diff / 36.0
            wobble = 0.10 * math.sin(s * 0.22 + 0.5) + 0.08 * math.cos(diff * 0.27 - 0.3)
            cove = 0.12 if (s > 110 and -2 <= diff <= 10) else 0.0
            if (ns * ns + nd * nd) <= (1.0 + wobble - cove):
                if is_jungle_river(u, v) and not is_fallen_log_crossing(u, v):
                    continue
                land.add((u, v))

    landing_dock = {(u, v) for u in range(53, 57) for v in range(56, 59)}
    land |= landing_dock
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))
    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=16)

    def is_duel_arena(u, v):
        du = (u - 36.0) / 9.0; dv = (v - 38.0) / 8.0
        return (du * du + dv * dv) <= 1.0

    def is_jungle_trail(u, v):
        if (44 <= u <= 55) and (48 <= v <= 56): return True
        if (36 <= u <= 46) and (40 <= v <= 46): return True
        if (24 <= u <= 36) and (40 <= v <= 46): return True
        if (42 <= u <= 56) and (32 <= v <= 38): return True
        return False

    def is_sandy_shore(u, v):
        if (u + v) >= 110: return True
        return any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1))) and not is_jungle_river(u, v)

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_fallen_log_crossing(u, v) or (u, v) in landing_dock:
            cell_kinds[(u, v)] = "plank"
        elif is_duel_arena(u, v):
            cell_kinds[(u, v)] = "cobble"
        elif is_jungle_trail(u, v):
            cell_kinds[(u, v)] = "dirt"
        elif is_sandy_shore(u, v):
            cell_kinds[(u, v)] = "sand"
        else:
            cell_kinds[(u, v)] = "grass"
        if not is_edge or is_fallen_log_crossing(u, v) or (u, v) in landing_dock:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "little_garden")

    # 1. GBA-SCREEN-FILLING COLOSSAL ACTIVE VOLCANOES (~200px wide, 184px tall!)
    def draw_giant_volcano(u, v, rx=96, h_px=184):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - rx - 12, cy - 14, cx + rx + 22, cy + 22], fill=pal[123])
        d.polygon([(cx - rx, cy + 8), (cx - rx + 18, cy - 26), (cx + rx - 18, cy - 26), (cx + rx, cy + 8)],
                  fill=pal[56], outline=pal[49])
        d.polygon([(cx - rx + 3, cy + 7), (cx - rx + 20, cy - 25), (cx - 6, cy - 25), (cx - 6, cy + 8)], fill=pal[57])
        d.polygon([(cx + 8, cy - 25), (cx + rx - 20, cy - 25), (cx + rx - 3, cy + 7), (cx + 8, cy + 8)], fill=pal[55])
        dl_bg.ellipse([cx - rx - 14, cy - 28, cx + rx + 24, cy + 24], fill=4)

        top_y = cy - h_px
        dfg.polygon([(cx - rx + 16, cy - 24), (cx - 24, top_y), (cx + 24, top_y), (cx + rx - 16, cy - 24)],
                    fill=pal[56], outline=pal[49])
        dfg.polygon([(cx - rx + 18, cy - 24), (cx - 22, top_y + 2), (cx - 4, top_y + 2), (cx - 4, cy - 24)], fill=pal[57])
        dfg.polygon([(cx + 6, top_y + 2), (cx + 22, top_y + 2), (cx + rx - 18, cy - 24), (cx + 6, cy - 24)], fill=pal[55])
        dfg.ellipse([cx - 24, top_y - 7, cx + 24, top_y + 8], fill=pal[58], outline=pal[49])
        dfg.ellipse([cx - 15, top_y - 4, cx + 15, top_y + 4], fill=pal[63])
        dfg.line([(cx - 6, top_y + 5), (cx - 22, top_y + 54), (cx - 14, top_y + 94)], fill=pal[58], width=5)
        dfg.line([(cx - 6, top_y + 5), (cx - 22, top_y + 54)], fill=pal[63], width=2)
        dfg.line([(cx + 9, top_y + 5), (cx + 26, top_y + 46), (cx + 18, top_y + 78)], fill=pal[58], width=3)
        for sdx, sdy, sr in [(-10, -18, 11), (6, -30, 14), (-4, -44, 12)]:
            dfg.ellipse([cx + sdx - sr, top_y + sdy - sr // 2, cx + sdx + sr, top_y + sdy + sr // 2],
                        fill=pal[62], outline=pal[49])
        dl_fg.rectangle([cx - rx, top_y - 54, cx + rx, cy - 22], fill=4)
        cd.ellipse([cx - rx + 12, cy - 12, cx + rx - 12, cy + 14], fill=255)

    # 2. GBA-SCREEN-FILLING COLOSSAL DINOSAUR SKELETON & GIANT T-REX SKULL (~240px long, 108px tall!)
    def draw_giant_dino_skeleton(u, v, face_right=True):
        cx, cy = iso_to_px(u, v, ox, oy)
        sgn = 1 if face_right else -1
        d.ellipse([cx - 96, cy - 10, cx + 96, cy + 20], fill=pal[66])
        for k in range(6):
            rx_k = cx + sgn * (-72 + k * 24)
            d.rectangle([rx_k - 5, cy - 14, rx_k + 5, cy + 6], fill=pal[68], outline=pal[65])
        dl_bg.ellipse([cx - 98, cy - 16, cx + 98, cy + 22], fill=5)

        for k in range(6):
            rx_k = cx + sgn * (-72 + k * 24)
            rh = 76 + int((5 - abs(k - 2.5)) * 6)
            dfg.arc([rx_k - 24, cy - rh, rx_k + 24, cy + 8], start=180, end=360, fill=pal[65], width=9)
            dfg.arc([rx_k - 22, cy - rh + 2, rx_k + 22, cy + 6], start=180, end=360, fill=pal[68], width=6)
            dfg.arc([rx_k - 20, cy - rh + 3, rx_k + 20, cy + 5], start=180, end=360, fill=pal[69], width=2)
        dfg.line([(cx - 80, cy - 78), (cx + 80, cy - 78)], fill=pal[65], width=10)
        dfg.line([(cx - 78, cy - 78), (cx + 78, cy - 78)], fill=pal[69], width=5)

        skx = cx + sgn * 84; sky = cy - 46
        dfg.ellipse([skx - 36, sky - 30, skx + 36, sky + 24], fill=pal[68], outline=pal[65])
        dfg.ellipse([skx - 30, sky - 26, skx + 18, sky + 8], fill=pal[69])
        dfg.ellipse([skx + sgn * 8 - 10, sky - 14, skx + sgn * 8 + 10, sky + 2], fill=pal[65])
        dfg.ellipse([skx + sgn * 24 - 4, sky - 4, skx + sgn * 24 + 4, sky + 2], fill=pal[65])
        for tx in range(-22, 23, 9):
            dfg.polygon([(skx + tx - 4, sky + 18), (skx + tx + 4, sky + 18), (skx + tx, sky + 32)],
                        fill=pal[69], outline=pal[65])
        dl_fg.rectangle([cx - 124, cy - 108, cx + 124, cy - 10], fill=5)
        cd.ellipse([skx - 24, cy - 10, skx + 24, cy + 12], fill=255)

    def draw_giant_campfire(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8; cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 14, cy - 5, cx + 14, cy + 7], fill=pal[82], outline=pal[81])
        d.ellipse([cx - 10, cy - 3, cx + 10, cy + 5], fill=pal[87], outline=pal[81])
        d.polygon([(cx - 8, cy + 1), (cx - 2, cy - 14), (cx + 4, cy - 10), (cx + 8, cy + 1)], fill=pal[91], outline=pal[81])
        d.polygon([(cx - 5, cy + 1), (cx, cy - 11), (cx + 5, cy + 1)], fill=pal[92])
        d.ellipse([cx - 3, cy - 5, cx + 3, cy + 2], fill=pal[94])
        dl_bg.rectangle([cx - 16, cy - 16, cx + 16, cy + 8], fill=6)
        cd.ellipse([cx - 10, cy - 4, cx + 10, cy + 5], fill=255)

    def draw_mr3_wax_house(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 26, cy - 6, cx + 30, cy + 12], fill=pal[123])
        d.rectangle([cx - 22, cy - 20, cx + 22, cy + 6], fill=pal[118], outline=pal[113])
        d.rectangle([cx + 4, cy - 19, cx + 21, cy + 5], fill=pal[117])
        d.rectangle([cx - 7, cy - 12, cx + 7, cy + 6], fill=pal[119], outline=pal[113])
        dl_bg.rectangle([cx - 28, cy - 22, cx + 32, cy + 14], fill=8)
        dfg.ellipse([cx - 24, cy - 42, cx + 24, cy - 12], fill=pal[118], outline=pal[113])
        dfg.rectangle([cx - 5, cy - 56, cx + 5, cy - 38], fill=pal[118], outline=pal[113])
        dfg.polygon([(cx - 4, cy - 56), (cx, cy - 66), (cx + 4, cy - 56)], fill=pal[122], outline=pal[113])
        dl_fg.rectangle([cx - 26, cy - 68, cx + 26, cy - 10], fill=8)
        cd.rectangle([cx - 20, cy - 6, cx + 20, cy + 6], fill=255)

    def draw_giants_weapons(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 18, cy - 4, cx + 20, cy + 8], fill=pal[123])
        dfg.line([(cx - 14, cy + 2), (cx + 16, cy - 46)], fill=pal[113], width=7)
        dfg.line([(cx - 14, cy + 2), (cx + 16, cy - 46)], fill=pal[115], width=4)
        dfg.line([(cx + 6, cy - 34), (cx + 22, cy - 24)], fill=pal[121], width=4)
        dfg.line([(cx + 14, cy + 2), (cx - 12, cy - 44)], fill=pal[119], width=5)
        dfg.polygon([(cx - 22, cy - 34), (cx - 4, cy - 46), (cx - 2, cy - 24), (cx - 20, cy - 20)],
                    fill=pal[115], outline=pal[113])
        dl_fg.rectangle([cx - 26, cy - 50, cx + 26, cy + 4], fill=8)
        cd.rectangle([cx - 12, cy - 4, cx + 12, cy + 5], fill=255)

    # 3. COLOSSAL PREHISTORIC GIANT-ISLAND JUNGLE TREES (~136-152px tall!)
    def draw_colossal_giant_tree(u, v, bank_idx=6, tall=True):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8
        cy = (raw_cy // 8) * 8 + 4
        b = bank_idx * 16; lk = bank_idx + 1
        trunk_h = 92 if tall else 76
        can_rx = 54 if tall else 46
        can_ry = 32 if tall else 26

        d.ellipse([cx - can_rx + 8, cy - 12, cx + can_rx + 14, cy + 16], fill=pal[b + 12])
        d.ellipse([cx - 28, cy - 8, cx + 28, cy + 12], fill=pal[b + 11])
        d.polygon([
            (cx - 24, cy + 8), (cx - 14, cy - 22), (cx + 14, cy - 22), (cx + 24, cy + 8),
            (cx + 10, cy + 5), (cx + 4, cy + 10), (cx - 4, cy + 10), (cx - 10, cy + 5)
        ], fill=pal[b + 8], outline=pal[b + 7])
        d.polygon([(cx - 18, cy + 6), (cx - 11, cy - 21), (cx - 2, cy - 21), (cx - 4, cy + 8)], fill=pal[b + 9])
        d.line([(cx - 15, cy + 4), (cx - 8, cy - 20)], fill=pal[b + 10], width=3)
        dl_bg.ellipse([cx - can_rx + 6, cy - 24, cx + can_rx + 16, cy + 18], fill=lk)

        dfg.polygon([
            (cx - 14, cy - 20), (cx - 10, cy - trunk_h), (cx + 10, cy - trunk_h), (cx + 14, cy - 20)
        ], fill=pal[b + 8], outline=pal[b + 7])
        dfg.polygon([(cx - 11, cy - 20), (cx - 8, cy - trunk_h), (cx - 2, cy - trunk_h), (cx - 2, cy - 20)], fill=pal[b + 9])
        dfg.line([(cx - 8, cy - 21), (cx - 6, cy - trunk_h + 2)], fill=pal[b + 10], width=2)
        dfg.line([(cx - 6, cy - trunk_h + 8), (cx - 32, cy - trunk_h - 10)], fill=pal[b + 7], width=5)
        dfg.line([(cx + 6, cy - trunk_h + 8), (cx + 32, cy - trunk_h - 10)], fill=pal[b + 7], width=5)

        top_y = cy - trunk_h - 14
        lobes = [
            (0,   8,  can_rx,          can_ry - 4, 2),
            (-28, 0,  can_rx // 2 + 6, can_ry - 8, 3),
            (28,  2,  can_rx // 2 + 6, can_ry - 8, 2),
            (-18, -14, can_rx // 2 + 8, can_ry - 8, 4),
            (18,  -12, can_rx // 2 + 6, can_ry - 9, 3),
            (0,   -18, can_rx // 2 + 10, can_ry - 8, 4),
        ]
        for ldx, ldy, lrx, lry, c_i in lobes:
            dfg.ellipse([cx + ldx - lrx, top_y + ldy - lry, cx + ldx + lrx, top_y + ldy + lry],
                        fill=pal[b + c_i], outline=pal[b + 1])
        for hdx, hdy, hrx, hry in [(-22, -16, 22, 13), (4, -22, 24, 13), (-30, -2, 16, 10), (16, -14, 16, 10)]:
            dfg.ellipse([cx + hdx - hrx, top_y + hdy - hry, cx + hdx + hrx, top_y + hdy + hry], fill=pal[b + 5])
            dfg.ellipse([cx + hdx - hrx + 4, top_y + hdy - hry + 3, cx + hdx + 3, top_y + hdy], fill=pal[b + 6])
        dl_fg.rectangle([cx - can_rx - 4, top_y - can_ry - 20, cx + can_rx + 4, cy - 18], fill=lk)
        cd.ellipse([cx - 12, cy - 5, cx + 12, cy + 6], fill=255)

    objs = []
    objs.append((44, lambda: draw_giant_volcano(24, 24, rx=96, h_px=184)))
    objs.append((46, lambda: draw_giant_volcano(40, 22, rx=86, h_px=164)))
    objs.append((66, lambda: draw_giant_dino_skeleton(25, 42, face_right=True)))
    objs.append((68, lambda: draw_giant_campfire(30, 46)))
    objs.append((78, lambda: draw_giant_dino_skeleton(49, 32, face_right=False)))
    objs.append((80, lambda: draw_giant_campfire(46, 36)))
    objs.append((74, lambda: draw_giants_weapons(36, 37)))
    objs.append((88, lambda: draw_mr3_wax_house(57, 37)))

    colossal_trees = [
        (18, 36, 6, True),  (18, 49, 8, False), (24, 55, 6, True),
        (33, 57, 8, True),  (41, 59, 6, True),  (48, 61, 8, False),
        (50, 22, 6, True),  (58, 28, 8, True),  (63, 38, 6, True),
        (60, 48, 8, False), (34, 50, 6, False),
    ]
    for tu, tv, b_idx, t_tall in colossal_trees:
        if (tu, tv) in land and not is_jungle_river(tu, tv):
            objs.append((tu + tv, lambda tu=tu, tv=tv, b_idx=b_idx, t_tall=t_tall:
                         draw_colossal_giant_tree(tu, tv, bank_idx=b_idx, tall=t_tall)))

    for idx_p, (pu, pv) in enumerate([(34, 62), (42, 62), (50, 61), (61, 51), (26, 58)]):
        if (pu, pv) in land and not is_jungle_river(pu, pv):
            objs.append((pu + pv, lambda pu=pu, pv=pv, idx_p=idx_p:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, pu, pv, pal, ox, oy,
                                            kind="palm", bank_idx=8, flip_x=(idx_p % 2 == 1), snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    for (u, v) in sorted_land:
        if is_fallen_log_crossing(u, v) or (u, v) in landing_dock:
            cx, cy = iso_to_px(u, v, ox, oy)
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    save_bg_4bpp_multibank("bg_little_garden", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_little_garden_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=24)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Little Garden 1536", rows, 192, -48, 184, [
        ("SE Landing Dock", -48, 184),
        ("Fallen Log Crossing", 16, 40),
        ("Giants Duel Valley", -32, -112),
        ("Dorry West Camp", -224, -160),
        ("Brogy East Camp", 224, -48),
        ("Mr. 3 Wax House", 320, 48),
    ])
    return rows


# ==============================================================================
# GRAND LINE ISLAND 3: DRUM ISLAND (1536x1536 Dual-Layer 4bpp — BIG-SCALE ALPINE!)
#   - Taller Alpine Cottages (~54px tall -> Straw Hats look shorter than every house!)
#   - 5 Cylindrical Drum Rockies + 5-Spired Drum Castle + Ropeway Cable & Gondola
#   - Floating Arctic Sea-Ice Floes + Frozen Glacial Pond + 29 Snow-Laden Pines
# ==============================================================================
def generate_drum_sea_128():
    pal = [
        TRANS_KEY,       (248, 248, 248), (216, 232, 248), (168, 196, 224),
        (120, 148, 184), (76, 100, 136),  (48, 68, 104),   (196, 56, 56),
        (248, 168, 192), (40, 96, 88),    (144, 96, 64),   (248, 216, 96),
        (168, 224, 248), (96, 120, 152),  (192, 208, 224), (32, 40, 64),
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)
    def draw_sea_rocky(cx, top_y, bot_y, hw, has_castle=False):
        d.rectangle([cx - hw, top_y, cx + hw, bot_y], fill=pal[4], outline=pal[15])
        d.rectangle([cx + 1, top_y + 1, cx + hw - 1, bot_y - 1], fill=pal[5])
        d.line([(cx - hw + 2, top_y + 2), (cx - hw + 2, bot_y - 2)], fill=pal[3])
        d.rectangle([cx - hw - 1, top_y - 2, cx + hw + 1, top_y + 4], fill=pal[1], outline=pal[15])
        if has_castle:
            d.rectangle([cx - 8, top_y - 10, cx + 8, top_y - 2], fill=pal[14], outline=pal[15])
            for tx in (cx - 7, cx, cx + 7):
                d.rectangle([tx - 2, top_y - 14, tx + 2, top_y - 2], fill=pal[14], outline=pal[15])
                d.polygon([(tx - 3, top_y - 14), (tx, top_y - 19), (tx + 3, top_y - 14)], fill=pal[7], outline=pal[15])
            d.line([(cx, top_y - 19), (cx, top_y - 23)], fill=pal[15])
            d.rectangle([cx, top_y - 23, cx + 5, top_y - 20], fill=pal[8], outline=pal[15])
    draw_sea_rocky(18, 30, 52, 7, False)
    draw_sea_rocky(38, 22, 52, 9, False)
    draw_sea_rocky(110, 32, 52, 7, False)
    draw_sea_rocky(90, 24, 52, 9, False)
    draw_sea_rocky(64, 24, 54, 12, True)
    d.polygon([(4, 57), (16, 44), (36, 48), (64, 42), (92, 48), (112, 44), (124, 57)], fill=pal[2], outline=pal[15])
    d.polygon([(10, 56), (26, 47), (52, 49), (78, 45), (104, 49), (120, 56)], fill=pal[1])
    for hx in (34, 43, 52, 72, 81, 90):
        d.rectangle([hx, 51, hx + 6, 56], fill=pal[14], outline=pal[15])
        d.polygon([(hx - 1, 51), (hx + 3, 47), (hx + 7, 51)], fill=pal[7], outline=pal[15])
        d.point([(hx + 2, 53)], fill=pal[11])
    d.rectangle([58, 55, 70, 59], fill=pal[10], outline=pal[15])
    d.rectangle([2, 59, 125, 62], fill=pal[12])
    d.line([(6, 59), (120, 59)], fill=pal[1])
    _save_sea_pano_pair("drum_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Drum Island Sea View (drum_sea_l + drum_sea_r)")


def build_iso_drum_island_1536(_legacy_pal=None):
    pal = make_mana_island_palette("drum")
    W, H = 1536, 1536
    ox, oy = 768, 64
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    land = set()
    for u in range(12, 70):
        for v in range(12, 70):
            s = u + v; diff = u - v
            ns = (s - 80.0) / 41.0; nd = (diff - 2.0) / 35.0
            wobble = 0.10 * math.sin(s * 0.24 + 0.6) + 0.09 * math.cos(diff * 0.28 - 0.4)
            se_harbor = 0.16 if (s > 106 and 6 <= diff <= 20) else 0.0
            nw_cape = 0.10 if (s < 58 and -16 <= diff <= -2) else 0.0
            if (ns * ns + nd * nd) <= (1.0 + wobble + nw_cape - se_harbor):
                land.add((u, v))

    bighorn_pier = {(u, v) for u in range(60, 66) for v in range(48, 51)}
    land |= bighorn_pier
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    for fu, fv, rx, ry in [(16, 62, 18, 8), (28, 66, 24, 10), (44, 68, 20, 9), (66, 58, 22, 10),
                           (68, 36, 18, 8), (62, 22, 22, 9),  (20, 18, 20, 9), (12, 36, 18, 8)]:
        if (fu, fv) not in land:
            fx, fy = iso_to_px(fu, fv, ox, oy)
            d.ellipse([fx - rx, fy - ry + 3, fx + rx, fy + ry + 3], fill=pal[23], outline=pal[25])
            d.ellipse([fx - rx, fy - ry, fx + rx, fy + ry], fill=pal[24], outline=pal[25])
            dl_bg.ellipse([fx - rx - 2, fy - ry - 2, fx + rx + 2, fy + ry + 5], fill=2)

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=16)

    def is_frozen_pond(u, v):
        du = (u - 44.5) / 3.2; dv = (v - 55.0) / 2.5
        return (du * du + dv * dv) <= 1.0

    def is_village_plaza(u, v):
        if (49 <= u <= 59) and (45 <= v <= 55): return True
        if (51 <= u <= 60) and (30 <= v <= 40): return True
        if (36 <= u <= 44) and (38 <= v <= 45): return True
        return False

    def is_snow_road(u, v):
        if (43 <= u <= 52) and (43 <= v <= 48): return True
        if (44 <= u <= 52) and (36 <= v <= 40): return True
        if (53 <= u <= 56) and (39 <= v <= 46): return True
        if (34 <= u <= 38) and (34 <= v <= 42): return True
        if (38 <= u <= 49) and (49 <= v <= 52): return True
        return False

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if (u, v) in bighorn_pier: cell_kinds[(u, v)] = "plank"
        elif is_frozen_pond(u, v): cell_kinds[(u, v)] = "ice"
        elif is_village_plaza(u, v): cell_kinds[(u, v)] = "cobble"
        elif is_snow_road(u, v): cell_kinds[(u, v)] = "snow_path"
        else: cell_kinds[(u, v)] = "snow"
        if not is_edge or (u, v) in bighorn_pier:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    def make_drum_swatch(kind):
        sw = Image.new("RGB", (16, 8), pal[4])
        p = sw.load()
        if kind == "snow":
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[5] if ((x >> 2) + (y >> 1)) % 3 == 0 else pal[4]
            for x in range(2, 7): p[x, 2] = pal[6]; p[x, 3] = pal[3]
            for x in range(10, 15): p[x, 6] = pal[6]; p[x, 7] = pal[3]
            return sw, 1
        elif kind == "snow_path":
            for y in range(8):
                for x in range(16): p[x, y] = pal[44]
            for x, y in [(2, 1), (3, 1), (4, 2), (10, 5), (11, 5), (12, 6)]: p[x, y] = pal[45]
            for x, y in [(1, 3), (2, 3), (9, 7), (10, 7)]: p[x, y] = pal[41]
            return sw, 3
        elif kind == "ice":
            for y in range(8):
                for x in range(16): p[x, y] = pal[43]
            for i in range(4): p[2 + i, 1 + i] = pal[45]; p[10 + i, 3 + i] = pal[45]
            return sw, 3
        elif kind == "cobble":
            for y in range(8):
                for x in range(16): p[x, y] = pal[37]
            for x in (1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14): p[x, 0] = pal[34]
            for x in (0, 1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 13, 15): p[x, 4] = pal[34]
            for y in (1, 2, 3): p[7, y] = pal[34]; p[15, y] = pal[34]
            for y in (5, 6, 7): p[3, y] = pal[34]; p[11, y] = pal[34]
            for x in range(1, 6): p[x, 1] = pal[38]
            for x in range(5, 10): p[x, 5] = pal[38]
            return sw, 3
        else:
            for y in range(8):
                for x in range(16): p[x, y] = pal[53]
            for x in range(16):
                p[x, 0] = pal[50]; p[x, 4] = pal[50]
                p[x, 1] = pal[54]; p[x, 5] = pal[54]
            return sw, 4

    swatches, lock_ids = {}, {}
    for k in set(cell_kinds.values()):
        sw, lk = make_drum_swatch(k)
        sp = sw.load()
        swatches[k] = [[sp[x, y] for x in range(16)] for y in range(8)]
        lock_ids[k] = lk
    kind_list = list(swatches.keys()); k2id = {k: i + 1 for i, k in enumerate(kind_list)}
    mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
    for (u, v), k in sorted(cell_kinds.items(), key=lambda item: (item[0][0] + item[0][1], item[0][0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        md.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=k2id[k])
    mpx = mask.load(); img_px = img.load(); lb_px = lock_bg.load()
    tables = [None] + [swatches[k] for k in kind_list]; lks = [0] + [lock_ids[k] for k in kind_list]
    for y in range(H):
        ym = y & 7
        for x in range(W):
            kid = mpx[x, y]
            if kid:
                img_px[x, y] = tables[kid][ym][x & 15]; lb_px[x, y] = lks[kid]

    def draw_drum_rocky_v2(u, v, rx=48, h_px=130, with_castle=False):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - rx - 16, cy - 12, cx + rx + 26, cy + 20], fill=pal[108])
        d.polygon([(cx - rx - 8, cy + 6), (cx - rx, cy - 22), (cx + rx, cy - 22), (cx + rx + 8, cy + 6),
                   (cx + rx // 2, cy + 14), (cx - rx // 2, cy + 14)], fill=pal[100], outline=pal[97])
        d.line([(cx - rx - 4, cy - 4), (cx + rx + 2, cy - 4)], fill=pal[103], width=3)
        dl_bg.ellipse([cx - rx - 18, cy - 26, cx + rx + 28, cy + 22], fill=7)

        top_y = cy - h_px; r_top = rx - 4
        dfg.polygon([(cx - rx, cy - 20), (cx - r_top, top_y), (cx + r_top, top_y), (cx + rx, cy - 20)],
                    fill=pal[100], outline=pal[97])
        dfg.polygon([(cx - rx + 2, cy - 20), (cx - r_top + 2, top_y + 2), (cx - 6, top_y + 2), (cx - 6, cy - 20)], fill=pal[101])
        dfg.polygon([(cx + 10, top_y + 2), (cx + r_top - 2, top_y + 2), (cx + rx - 2, cy - 20), (cx + 10, cy - 20)], fill=pal[98])
        for ly in range(top_y + 18, cy - 24, 14):
            t = (ly - top_y) / max(1.0, float(cy - 20 - top_y))
            hw = int(r_top + (rx - r_top) * t) - 2
            dfg.line([(cx - hw, ly), (cx + hw, ly)], fill=pal[97], width=2)
            dfg.line([(cx - hw, ly - 2), (cx + hw - 4, ly - 2)], fill=pal[103], width=2)
        dfg.ellipse([cx - r_top - 6, top_y - 14, cx + r_top + 6, top_y + 14], fill=pal[102], outline=pal[97])
        dfg.ellipse([cx - r_top - 4, top_y - 12, cx + r_top - 2, top_y + 8], fill=pal[103])
        for ix in range(-r_top + 2, r_top - 2, 9):
            ic_h = 10 + ((ix * 5) & 7)
            dfg.polygon([(cx + ix - 4, top_y + 6), (cx + ix + 4, top_y + 6), (cx + ix, top_y + 6 + ic_h)],
                        fill=pal[103], outline=pal[97])
        if with_castle:
            cy_c = top_y - 6
            dfg.rectangle([cx - 32, cy_c - 22, cx + 32, cy_c + 2], fill=pal[101], outline=pal[97])
            for tx, th, tw, rc in [(-28, 30, 7, 105), (-14, 38, 8, 104), (0, 50, 11, 104), (14, 38, 8, 104), (28, 30, 7, 105)]:
                dfg.rectangle([cx + tx - tw, cy_c - th, cx + tx + tw, cy_c + 2], fill=pal[102], outline=pal[97])
                dfg.polygon([(cx + tx - tw - 3, cy_c - th), (cx + tx, cy_c - th - 16), (cx + tx + tw + 3, cy_c - th)],
                            fill=pal[rc], outline=pal[97])
            for wx in (-16, -4, 4, 14):
                dfg.rectangle([cx + wx, cy_c - 14, cx + wx + 3, cy_c - 9], fill=pal[111], outline=pal[97])
            dfg.line([(cx, cy_c - 66), (cx, cy_c - 82)], fill=pal[97], width=2)
            dfg.polygon([(cx, cy_c - 82), (cx + 18, cy_c - 79), (cx + 16, cy_c - 71), (cx, cy_c - 71)],
                        fill=pal[106], outline=pal[97])
            dl_fg.rectangle([cx - rx - 8, cy_c - 84, cx + rx + 8, cy - 18], fill=7)
        else:
            dl_fg.rectangle([cx - rx - 8, top_y - 16, cx + rx + 8, cy - 18], fill=7)
        cd.ellipse([cx - rx + 4, cy - 8, cx + rx - 4, cy + 10], fill=255)

    def draw_ropeway_system():
        p_top = iso_to_px(25, 30, ox, oy); p_bot = iso_to_px(37, 40, ox, oy)
        x0, y0 = p_top[0] + 44, p_top[1] - 118; x1, y1 = p_bot[0], p_bot[1] - 26
        sx, sy = p_bot
        d.ellipse([sx - 18, sy - 4, sx + 22, sy + 12], fill=pal[46])
        d.rectangle([sx - 16, sy - 22, sx + 16, sy + 4], fill=pal[52], outline=pal[49])
        d.rectangle([sx - 6, sy - 14, sx + 6, sy + 4], fill=pal[50], outline=pal[49])
        dfg.polygon([(sx - 20, sy - 22), (sx, sy - 36), (sx + 20, sy - 22)], fill=pal[56], outline=pal[49])
        dfg.line([(sx - 18, sy - 23), (sx, sy - 35), (sx + 18, sy - 23)], fill=pal[58], width=3)
        dfg.ellipse([sx - 5, sy - 28, sx + 5, sy - 20], fill=pal[63], outline=pal[49])
        dl_fg.rectangle([sx - 22, sy - 38, sx + 22, sy - 18], fill=4)
        cd.rectangle([sx - 15, sy - 6, sx + 15, sy + 5], fill=255)
        dfg.line([(x0, y0), (x1, y1)], fill=pal[49], width=2)
        gx = (x0 + x1) // 2; gy = (y0 + y1) // 2 + 4
        dfg.line([(gx, gy - 4), (gx, gy + 5)], fill=pal[113], width=2)
        dfg.rectangle([gx - 10, gy + 4, gx + 10, gy + 18], fill=pal[115], outline=pal[113])
        dfg.rectangle([gx - 7, gy + 6, gx + 7, gy + 12], fill=pal[121], outline=pal[113])
        dl_fg.rectangle([gx - 12, gy - 5, gx + 12, gy + 20], fill=8)

    # TALLER ALPINE COTTAGES (h_px=28..34 + pitch=18 -> ~54px tall, >2x character height so player feels small!)
    def draw_snow_cottage(u0, v0, du=3, dv=2, h_px=30, roof_bank=4, ridge_dir="nw_se"):
        h_px = 38
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 16, ey + 8), (sx + 16, sy + 8), (sx, sy)], fill=pal[46])
        _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="plaster")
        _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, max(1, dv), pal, y_off=9, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, max(1, dv), pal, y_off=20, glowing=True)
        pitch = 18
        mx0, my0, mx1, my1 = _mana_draw_scalloped_roof_fg(
            dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
            roof_bank=roof_bank, ridge_dir=ridge_dir, roof_style="shingle"
        )
        snow_c = pal[76] if roof_bank == 4 else pal[58]
        dfg.line([(mx0, my0), (mx1, my1)], fill=snow_c, width=4)
        dfg.line([(wx - 2, wy - h_px + 2), (sx, sy - h_px + 3)], fill=snow_c, width=2)
        chx = (mx0 + mx1) // 2 + 4; chy = (my0 + my1) // 2 + 1
        dfg.rectangle([chx - 3, chy - 10, chx + 3, chy], fill=pal[66], outline=pal[65])
        dfg.rectangle([chx - 4, chy - 12, chx + 4, chy - 10], fill=pal[69], outline=pal[65])
        gcx = (nx + sx) // 2; gcy = (ny + sy) // 2
        cd.polygon([
            (int(nx + (gcx - nx) * 0.24), int(ny + (gcy - ny) * 0.24)),
            (int(ex + (gcx - ex) * 0.24), int(ey + (gcy - ey) * 0.24)),
            (int(sx + (gcx - sx) * 0.24), int(sy + (gcy - sy) * 0.24)),
            (int(wx + (gcx - wx) * 0.24), int(wy + (gcy - wy) * 0.24)),
        ], fill=255)

    # Pre-sculpted 32x56 Dynamic Sword-of-Mana Snow-Laden Evergreen Pine (8x8 tile-aligned, H-flip reused!)
    def _build_dynamic_snow_pine_stamp():
        sw, fg_h, bg_h = 32, 40, 24
        fg_m = [[0] * sw for _ in range(fg_h)]
        bg_m = [[0] * sw for _ in range(bg_h)]
        # Cool blue-indigo cast snow shadow + snow-banked gnarled bark trunk on BG
        for y in range(12, 23):
            for x in range(4, 30):
                dx = (x - 17.0) / 11.5; dy = (y - 17.5) / 4.8
                if dx * dx + dy * dy <= 1.0:
                    bg_m[y][x] = 11 if (dx * dx + dy * dy) <= 0.55 else 12
        for y in range(0, 19):
            t = y / 18.0
            xc = 15.5 + math.sin(t * 2.2) * 0.9
            hw = 2.6 + (t * t) * 1.8
            x0, x1 = int(xc - hw), int(xc + hw)
            for x in range(max(1, x0), min(sw - 1, x1 + 1)):
                if x == x0 or x == x1: bg_m[y][x] = 7
                elif x < xc - 0.3: bg_m[y][x] = 10 if (y % 3 != 0) else 9
                elif x < xc + 0.8: bg_m[y][x] = 9
                else: bg_m[y][x] = 8
        # Snow-banked mound hugging the roots
        for y in range(15, 20):
            for x in range(11, 21):
                dx = (x - 15.5) / 4.8; dy = (y - 17.8) / 2.2
                if dx * dx + dy * dy <= 1.0:
                    bg_m[y][x] = 6 if dy < -0.1 else 5

        # 4 organic, wind-swept drooping evergreen bough tiers with thick sculpted snow pillows!
        boughs = [
            # (cy, rx, ry, lean_x, lobes)
            (33.0, 14.5, 6.2,  0.8, 7),
            (24.5, 12.2, 5.8, -0.6, 6),
            (16.5,  9.5, 5.2,  0.5, 5),
            ( 9.0,  6.2, 5.2, -0.3, 4),
        ]
        for bcy, brx, bry, lean, lobes in boughs:
            bcx = 15.5 + lean
            for y in range(max(1, int(bcy - bry - 2)), min(fg_h - 1, int(bcy + bry + 3))):
                for x in range(max(1, int(bcx - brx - 2)), min(sw - 1, int(bcx + brx + 2))):
                    dx = (x - bcx) / brx
                    dy = (y - bcy) / bry
                    # Taper upper half into a natural alpine cone, flare lower boughs into drooping scalloped tufts
                    taper = (1.0 - 0.48 * max(0.0, -dy))
                    if taper <= 0.15: continue
                    nx = dx / taper
                    ang = math.atan2(dy, nx)
                    scallop = 1.0 + 0.16 * math.cos(lobes * ang + 0.6) + (0.20 * max(0.0, dy) * math.cos((lobes + 2) * ang))
                    r2 = (nx * nx + dy * dy) / (scallop * scallop)
                    if r2 > 1.0: continue
                    # Thick scalloped snow blanket draped over upper-left sunlit branches!
                    snow_line = -0.05 + 0.22 * math.sin(nx * 4.2 + lean) + 0.14 * nx
                    if dy < snow_line:
                        if dy < snow_line - 0.28:
                            fg_m[y][x] = 6  # Crisp bright white snow crown
                        else:
                            fg_m[y][x] = 5  # Pale icy-blue snow pillow underside
                    else:
                        # Rich layered spruce needles (deep pine-teal -> sunlit evergreen)
                        lit = -0.55 * nx - 0.35 * dy
                        if dy > 0.55: fg_m[y][x] = 2
                        elif lit > 0.15: fg_m[y][x] = 4
                        elif lit > -0.25: fg_m[y][x] = 3
                        else: fg_m[y][x] = 2
        # Crisp colored-ink selout around outer silhouette
        edges = []
        for y in range(fg_h):
            for x in range(sw):
                if fg_m[y][x] > 0:
                    if any(0 > x+dx or x+dx >= sw or 0 > y+dy or y+dy >= fg_h or fg_m[y+dy][x+dx] == 0
                           for dx, dy in ((-1,0),(1,0),(0,-1),(0,1))):
                        edges.append((x, y, 1 if fg_m[y][x] in (2, 3, 4) else 5))
        for x, y, nv in edges:
            fg_m[y][x] = nv
        return fg_m, bg_m

    _pine_fg_m, _pine_bg_m = _build_dynamic_snow_pine_stamp()

    def draw_alpine_pine(u, v, tall=True):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        x0 = int(round((raw_cx - 16) / 16.0)) * 16
        y0 = int(round((raw_cy - 50) / 8.0)) * 8
        bg_px = img.load(); fg_px = fg.load()
        lb_px = lock_bg.load(); lf_px = lock_fg.load()
        base_c = 128  # Bank 8
        do_flip = not tall
        # Blit BG trunk & snow shadow (unflipped for 100% 16x8 snow-phase tile reuse!)
        for ry in range(24):
            yy = y0 + 32 + ry
            if 0 <= yy < H:
                row = _pine_bg_m[ry]
                for rx in range(32):
                    val = row[rx]
                    if val:
                        xx = x0 + rx
                        if 0 <= xx < W:
                            bg_px[xx, yy] = pal[base_c + val]
                            lb_px[xx, yy] = 9
        # Blit FG dynamic snow-laden boughs (H-flipped on alternating trees for natural forest variety!)
        for ry in range(40):
            yy = y0 + ry
            if 0 <= yy < H:
                row = _pine_fg_m[ry]
                for rx in range(32):
                    val = row[31 - rx] if do_flip else row[rx]
                    if val:
                        xx = x0 + rx
                        if 0 <= xx < W:
                            fg_px[xx, yy] = pal[base_c + val]
                            lf_px[xx, yy] = 9
        cd.ellipse([x0 + 11, y0 + 46, x0 + 21, y0 + 54], fill=255)

    def draw_snowman(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8; cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 7, cy - 1, cx + 9, cy + 5], fill=pal[123])
        d.ellipse([cx - 6, cy - 9, cx + 6, cy + 2], fill=pal[118], outline=pal[113])
        d.ellipse([cx - 4, cy - 16, cx + 4, cy - 8], fill=pal[118], outline=pal[113])
        d.line([(cx - 4, cy - 9), (cx + 4, cy - 9)], fill=pal[115], width=2)
        dl_bg.rectangle([cx - 8, cy - 17, cx + 10, cy + 6], fill=8)
        cd.rectangle([cx - 5, cy - 3, cx + 5, cy + 3], fill=255)

    objs = []
    objs.append((54, lambda: draw_drum_rocky_v2(24, 30, rx=56, h_px=152, with_castle=True)))
    objs.append((44, lambda: draw_drum_rocky_v2(22, 22, rx=40, h_px=112, with_castle=False)))
    objs.append((50, lambda: draw_drum_rocky_v2(31, 19, rx=38, h_px=104, with_castle=False)))
    objs.append((64, lambda: draw_drum_rocky_v2(19, 43, rx=36, h_px=96,  with_castle=False)))
    objs.append((60, lambda: draw_drum_rocky_v2(41, 19, rx=32, h_px=84,  with_castle=False)))
    objs.append((78, draw_ropeway_system))

    for hu, hv, du, dv, hh, rb, rd in [
        (53, 46, 3, 2, 34, 4, "nw_se"), (48, 49, 2, 2, 30, 3, "ne_sw"), (56, 51, 2, 2, 30, 4, "nw_se"),
        (51, 54, 2, 2, 28, 4, "ne_sw"), (47, 43, 2, 2, 28, 3, "nw_se"), (57, 45, 2, 2, 28, 4, "ne_sw"),
        (54, 33, 3, 2, 34, 4, "ne_sw"), (50, 29, 2, 2, 30, 3, "nw_se"), (57, 37, 2, 2, 30, 4, "nw_se"),
        (50, 37, 2, 2, 28, 4, "ne_sw"), (58, 31, 2, 2, 28, 3, "nw_se"),
        (39, 36, 2, 2, 30, 4, "nw_se"), (33, 43, 2, 2, 28, 3, "ne_sw"),
    ]:
        objs.append((hu + hv + 4, lambda hu=hu, hv=hv, du=du, dv=dv, hh=hh, rb=rb, rd=rd:
                     draw_snow_cottage(hu, hv, du, dv, hh, rb, rd)))

    objs.append((54 + 50, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 54, 50, pal, ox, oy, "red")))
    objs.append((55 + 36, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 55, 36, pal, ox, oy, "blue")))
    for su, sv in [(52, 51), (42, 42), (53, 36), (41, 52)]:
        objs.append((su + sv, lambda su=su, sv=sv: draw_snowman(su, sv)))
    for lu, lv in [(57, 49), (51, 48), (47, 45), (41, 40), (54, 38), (48, 52)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    pines = [
        (24, 48, True), (27, 51, False), (23, 53, True), (30, 55, True), (34, 58, False),
        (28, 44, True), (31, 48, False), (35, 52, True), (38, 60, True), (44, 61, False),
        (49, 60, True), (54, 58, False), (37, 47, False), (33, 54, True),
        (35, 28, True), (38, 25, False), (44, 26, True), (47, 24, False), (50, 26, True),
        (43, 31, True), (46, 33, False), (48, 29, True), (55, 26, False), (60, 28, True),
        (62, 34, True), (63, 39, False), (61, 43, True), (48, 41, False), (58, 54, True),
    ]
    for pu, pv, t_tall in pines:
        if (pu, pv) in land and not is_frozen_pond(pu, pv):
            objs.append((pu + pv, lambda pu=pu, pv=pv, t_tall=t_tall: draw_alpine_pine(pu, pv, tall=t_tall)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    for (u, v) in bighorn_pier:
        cx, cy = iso_to_px(u, v, ox, oy)
        draw_iso_diamond(cd, cx, cy, 0, edge=None)

    for (u, v) in bighorn_pier:
        cx, cy = iso_to_px(u, v, ox, oy)
        draw_iso_diamond(cd, cx, cy, 0, edge=None)
        cd.ellipse([cx - 14, cy - 7, cx + 14, cy + 7], fill=0)

    save_bg_4bpp_multibank("bg_drum_island", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=576)
    save_bg_4bpp_multibank("bg_drum_island_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=512)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=16)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Drum Island 1536", rows, 192, 192, 176, [
        ("Bighorn Harbor Pier", 192, 176),
        ("Bighorn Village Square", 48, 128),
        ("Frozen Glacial Pond", -160, 88),
        ("Gyasta Ropeway Station", -16, -56),
        ("Cocoa Weed Village", 272, -16),
        ("Drum Castle Trailhead", -128, -160),
    ])
    return rows



# ==============================================================================
# GRAND LINE ISLAND 4: ALABASTA KINGDOM (1536x1536 Dual-Layer 4bpp — TRUE 2.5D!)
# ==============================================================================
def generate_alabasta_sea_128():
    pal = [
        TRANS_KEY,       (248, 248, 240), (232, 216, 184), (240, 200, 128),
        (200, 144, 80),  (160, 104, 56),  (248, 200, 64),  (192, 128, 40),
        (48, 128, 184),  (192, 56, 56),   (56, 144, 64),   (152, 104, 64),
        (168, 228, 248), (40, 160, 208),  (120, 64, 136),  (48, 32, 48),
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)
    d.polygon([(4, 57), (20, 38), (48, 42), (76, 30), (104, 36), (124, 57)], fill=pal[3], outline=pal[15])
    d.polygon([(56, 56), (76, 30), (104, 36), (122, 56)], fill=pal[4])
    d.polygon([(14, 48), (28, 24), (42, 48)], fill=pal[6], outline=pal[15])
    d.polygon([(28, 24), (42, 48), (30, 48)], fill=pal[7])
    d.rectangle([24, 21, 33, 24], fill=pal[6], outline=pal[15])
    d.rectangle([62, 26, 98, 46], fill=pal[1], outline=pal[15])
    d.rectangle([80, 27, 97, 45], fill=pal[2])
    d.ellipse([71, 12, 89, 28], fill=pal[6], outline=pal[15])
    d.ellipse([60, 18, 72, 28], fill=pal[8], outline=pal[15])
    d.ellipse([88, 18, 100, 28], fill=pal[8], outline=pal[15])
    d.line([(80, 6), (80, 12)], fill=pal[6], width=2)
    for mx in (56, 102):
        d.rectangle([mx, 18, mx + 4, 46], fill=pal[1], outline=pal[15])
        d.polygon([(mx - 1, 18), (mx + 2, 12), (mx + 5, 18)], fill=pal[8], outline=pal[15])
    for hx, ac in [(24, 9), (34, 14), (44, 9), (74, 9), (84, 14), (94, 9)]:
        d.rectangle([hx, 49, hx + 8, 56], fill=pal[2], outline=pal[15])
        d.rectangle([hx, 49, hx + 8, 51], fill=pal[ac], outline=pal[15])
    for px_t in (14, 52, 108):
        d.line([(px_t, 55), (px_t, 48)], fill=pal[11], width=2)
        d.ellipse([px_t - 4, 45, px_t + 4, 50], fill=pal[10], outline=pal[15])
    d.rectangle([58, 54, 70, 59], fill=pal[11], outline=pal[15])
    d.rectangle([2, 59, 125, 62], fill=pal[12])
    d.line([(6, 59), (120, 59)], fill=pal[1])
    _save_sea_pano_pair("alabasta_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Alabasta Sea View (alabasta_sea_l + alabasta_sea_r)")


def build_iso_alabasta_1536(_legacy_pal=None):
    pal = make_mana_island_palette("alabasta")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def is_sandora_river(u, v):
        if u < 52 or v < 38 or v > 58: return False
        target_v = 47.0 + 2.4 * math.sin((u - 52) * 0.22)
        return abs(v - target_v) <= 1.8

    def is_sandora_stone_bridge(u, v):
        return (58 <= u <= 61) and (44 <= v <= 52)

    land = set()
    for u in range(7, 79):
        for v in range(7, 79):
            s = u + v; diff = u - v
            ns = (s - 84.0) / 50.0; nd = diff / 42.0
            wobble = 0.08 * math.sin(s * 0.20 + 0.5) + 0.07 * math.cos(diff * 0.24 - 0.4)
            south_bay = 0.12 if (s > 122 and -8 <= diff <= 8) else 0.0
            if (ns * ns + nd * nd) <= (1.0 + wobble - south_bay):
                if is_sandora_river(u, v) and not is_sandora_stone_bridge(u, v): continue
                land.add((u, v))

    nanohana_pier = {(u, v) for u in range(57, 61) for v in range(62, 66)}
    land |= nanohana_pier
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))
    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=16)

    def is_yuba_oasis(u, v):
        du = (u - 21.0) / 3.2; dv = (v - 55.0) / 2.8
        return (du * du + dv * dv) <= 1.0

    def is_rainbase_lake(u, v):
        du = (u - 25.0) / 4.5; dv = (v - 29.0) / 3.6
        return (du * du + dv * dv) <= 1.0

    def is_city_plaza(u, v):
        if (42 <= u <= 62) and (16 <= v <= 37): return True
        if (46 <= u <= 61) and (51 <= v <= 62): return True
        if (17 <= u <= 35) and (21 <= v <= 37): return True
        if (34 <= u <= 42) and (40 <= v <= 48): return True
        return False

    def is_caravan_road(u, v):
        if (24 <= u <= 48) and (53 <= v <= 56): return True
        if (23 <= u <= 27) and (36 <= v <= 54): return True
        if (34 <= u <= 44) and (27 <= v <= 32): return True
        if (46 <= u <= 50) and (36 <= v <= 52): return True
        if (37 <= u <= 46) and (43 <= v <= 46): return True
        return False

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if (u, v) in nanohana_pier or is_sandora_stone_bridge(u, v): cell_kinds[(u, v)] = "plank"
        elif is_yuba_oasis(u, v) or is_rainbase_lake(u, v): cell_kinds[(u, v)] = "oasis"; continue
        elif is_city_plaza(u, v): cell_kinds[(u, v)] = "cobble"
        elif is_caravan_road(u, v): cell_kinds[(u, v)] = "trail"
        else: cell_kinds[(u, v)] = "dune"
        if not is_edge or (u, v) in nanohana_pier or is_sandora_stone_bridge(u, v):
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    def make_alabasta_swatch(kind):
        sw = Image.new("RGB", (16, 8), pal[4])
        p = sw.load()
        if kind == "dune":
            for y in range(8):
                for x in range(16): p[x, y] = pal[4]
            for x in range(16):
                r1 = (1 + (1 if 4 <= x <= 11 else 0)) & 7
                r2 = (5 + (1 if (x >= 12 or x <= 3) else 0)) & 7
                p[x, r1] = pal[5]; p[x, (r1 + 1) & 7] = pal[3]
                p[x, r2] = pal[6]; p[x, (r2 + 1) & 7] = pal[3]
            p[6, 3] = pal[2]; p[14, 7] = pal[2]
            return sw, 1
        elif kind == "cobble":
            for y in range(8):
                for x in range(16): p[x, y] = pal[36]
            for x in (1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14): p[x, 0] = pal[34]
            for x in (0, 1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 13, 15): p[x, 4] = pal[34]
            for y in (1, 2, 3): p[7, y] = pal[34]; p[15, y] = pal[34]
            for y in (5, 6, 7): p[3, y] = pal[34]; p[11, y] = pal[34]
            for x in range(1, 6): p[x, 1] = pal[38]
            for x in range(5, 10): p[x, 5] = pal[37]
            return sw, 3
        elif kind == "trail":
            for y in range(8):
                for x in range(16): p[x, y] = pal[47]
            for x, y in [(2, 1), (3, 1), (10, 5), (11, 5)]: p[x, y] = pal[37]
            for x, y in [(5, 3), (6, 3), (13, 7), (14, 7)]: p[x, y] = pal[41]
            return sw, 3
        elif kind == "oasis":
            for y in range(8):
                for x in range(16): p[x, y] = pal[43]
            for x in range(2, 7): p[x, 2] = pal[44]
            p[4, 2] = pal[45]
            for x in range(10, 15): p[x, 6] = pal[44]
            p[12, 6] = pal[45]
            return sw, 3
        else:
            for y in range(8):
                for x in range(16): p[x, y] = pal[53]
            for x in range(16):
                p[x, 0] = pal[50]; p[x, 4] = pal[50]
                p[x, 1] = pal[54]; p[x, 5] = pal[54]
            return sw, 4

    swatches, lock_ids = {}, {}
    for k in set(cell_kinds.values()):
        sw, lk = make_alabasta_swatch(k)
        sp = sw.load()
        swatches[k] = [[sp[x, y] for x in range(16)] for y in range(8)]
        lock_ids[k] = lk
    kind_list = list(swatches.keys()); k2id = {k: i + 1 for i, k in enumerate(kind_list)}
    mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
    for (u, v), k in sorted(cell_kinds.items(), key=lambda item: (item[0][0] + item[0][1], item[0][0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        md.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=k2id[k])
    mpx = mask.load(); img_px = img.load(); lb_px = lock_bg.load()
    tables = [None] + [swatches[k] for k in kind_list]; lks = [0] + [lock_ids[k] for k in kind_list]
    for y in range(H):
        ym = y & 7
        for x in range(W):
            kid = mpx[x, y]
            if kid:
                img_px[x, y] = tables[kid][ym][x & 15]; lb_px[x, y] = lks[kid]

    def draw_iso_alubarna_palace(u0, v0):
        du, dv, h_base, h_top = 6, 5, 24, 64
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 32, ey + 16), (sx + 32, sy + 16), (sx, sy)], fill=pal[108])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_base), (wx, wy - h_base)], fill=pal[105], outline=pal[97])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_base), (sx, sy - h_base)], fill=pal[103], outline=pal[97])
        gmx, gmy = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(gmx - 14, gmy - 7), (gmx + 14, gmy + 7), (gmx + 14, gmy - 14), (gmx - 14, gmy - 28)], fill=pal[100], outline=pal[97])
        d.polygon([(gmx - 9, gmy - 4), (gmx + 9, gmy + 5), (gmx + 9, gmy - 10), (gmx - 9, gmy - 19)], fill=pal[97])
        dl_bg.polygon([(wx - 4, wy - h_base - 4), (ex + 34, ey + 18), (sx + 34, sy + 18), (wx - 4, wy + 4)], fill=7)

        dfg.polygon([(wx, wy - h_base), (sx, sy - h_base), (sx, sy - h_top), (wx, wy - h_top)], fill=pal[105], outline=pal[97])
        dfg.polygon([(sx, sy - h_base), (ex, ey - h_base), (ex, ey - h_top), (sx, sy - h_top)], fill=pal[103], outline=pal[97])
        dfg.polygon([(nx, ny - h_top), (ex, ey - h_top), (sx, sy - h_top), (wx, wy - h_top)], fill=pal[106], outline=pal[97])
        dfg.line([(wx, wy - h_top + 2), (sx, sy - h_top + 2)], fill=pal[100], width=3)
        dfg.line([(sx, sy - h_top + 2), (ex, ey - h_top + 2)], fill=pal[99], width=3)
        for k in range(4):
            t = (k + 0.5) / 4.0
            ax = int(wx + (sx - wx) * t); ay = int(wy + (sy - wy) * t) - 36
            dfg.polygon([(ax - 4, ay - 2), (ax + 4, ay + 2), (ax + 4, ay - 12), (ax - 4, ay - 16)], fill=pal[110], outline=pal[97])
        for k in range(3):
            t = (k + 0.5) / 3.0
            ax = int(sx + (ex - sx) * t); ay = int(sy + (ey - sy) * t) - 36
            dfg.polygon([(ax - 4, ay + 2), (ax + 4, ay - 2), (ax + 4, ay - 16), (ax - 4, ay - 12)], fill=pal[98], outline=pal[97])
        for mx, my, mh in [(nx, ny, 96), (ex, ey, 96), (wx, wy, 96), (sx, sy, 96)]:
            dfg.rectangle([mx - 7, my - mh, mx + 7, my - h_base], fill=pal[105], outline=pal[97])
            dfg.rectangle([mx + 1, my - mh + 1, mx + 6, my - h_base - 1], fill=pal[103])
            dfg.polygon([(mx - 9, my - mh), (mx, my - mh - 20), (mx + 9, my - mh)], fill=pal[100], outline=pal[97])
            dfg.rectangle([mx - 9, my - mh + 16, mx + 9, my - mh + 19], fill=pal[100], outline=pal[97])
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_top
        for dx_d, dy_d in [(-34, -6), (34, -6)]:
            dfg.ellipse([rcx + dx_d - 18, rcy + dy_d - 32, rcx + dx_d + 18, rcy + dy_d + 6], fill=pal[110], outline=pal[97])
            dfg.ellipse([rcx + dx_d - 13, rcy + dy_d - 28, rcx + dx_d + 5, rcy + dy_d - 8], fill=pal[106])
            dfg.line([(rcx + dx_d, rcy + dy_d - 32), (rcx + dx_d, rcy + dy_d - 46)], fill=pal[101], width=2)
        dfg.ellipse([rcx - 32, rcy - 54, rcx + 32, rcy + 10], fill=pal[100], outline=pal[97])
        dfg.ellipse([rcx - 26, rcy - 50, rcx + 14, rcy - 4], fill=pal[101])
        dfg.ellipse([rcx - 16, rcy - 44, rcx, rcy - 22], fill=pal[102])
        dfg.polygon([(rcx - 4, rcy - 54), (rcx, rcy - 82), (rcx + 4, rcy - 54)], fill=pal[101], outline=pal[97])
        dl_fg.rectangle([wx - 12, ny - 122, ex + 12, sy - h_base + 4], fill=7)
        gcx, gcy = (nx + sx) // 2, (ny + sy) // 2
        cd.polygon([
            (int(nx + (gcx - nx) * 0.14), int(ny + (gcy - ny) * 0.14)),
            (int(ex + (gcx - ex) * 0.14), int(ey + (gcy - ey) * 0.14)),
            (int(sx + (gcx - sx) * 0.14), int(sy + (gcy - sy) * 0.14)),
            (int(wx + (gcx - wx) * 0.14), int(wy + (gcy - wy) * 0.14)),
        ], fill=255)

    def draw_iso_rain_dinners_pyramid(u0, v0):
        du, dv = 5, 5
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        acx, acy = (nx + sx) // 2, (ny + sy) // 2 - 118
        d.polygon([(ex, ey), (ex + 36, ey + 18), (sx + 28, sy + 14), (sx, sy)], fill=pal[108])
        def lerp(p0, p1, t): return (int(p0[0] + (p1[0] - p0[0]) * t), int(p0[1] + (p1[1] - p0[1]) * t))
        w_c = lerp((wx, wy), (acx, acy), 0.22); s_c = lerp((sx, sy), (acx, acy), 0.22); e_c = lerp((ex, ey), (acx, acy), 0.22)
        d.polygon([(wx, wy), (sx, sy), s_c, w_c], fill=pal[100], outline=pal[97])
        d.polygon([(sx, sy), (ex, ey), e_c, s_c], fill=pal[98], outline=pal[97])
        emx, emy = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(emx - 10, emy - 5), (emx + 10, emy + 5), (emx + 10, emy - 11), (emx - 10, emy - 21)], fill=pal[111], outline=pal[97])
        dl_bg.polygon([(wx - 4, wy - 28), (ex + 38, ey + 20), (sx + 30, sy + 16), (wx - 4, wy + 4)], fill=7)

        dfg.polygon([w_c, s_c, (acx, acy)], fill=pal[100], outline=pal[97])
        dfg.polygon([s_c, e_c, (acx, acy)], fill=pal[98], outline=pal[97])
        dfg.line([w_c, (acx, acy)], fill=pal[102], width=2); dfg.line([s_c, (acx, acy)], fill=pal[101], width=2)
        for frac in (0.38, 0.54, 0.70, 0.85):
            pw = lerp((wx, wy), (acx, acy), frac); ps = lerp((sx, sy), (acx, acy), frac); pe = lerp((ex, ey), (acx, acy), frac)
            dfg.line([pw, ps], fill=pal[99], width=1); dfg.line([ps, pe], fill=pal[97], width=1)
        dfg.ellipse([acx - 24, acy - 14, acx + 26, acy + 4], fill=pal[100], outline=pal[97])
        dfg.ellipse([acx - 18, acy - 12, acx + 10, acy - 2], fill=pal[101])
        dfg.polygon([(acx - 14, acy - 12), (acx - 4, acy - 28), (acx + 8, acy - 22), (acx - 2, acy - 12)], fill=pal[102], outline=pal[97])
        dfg.point([(acx - 14, acy - 8)], fill=pal[111])
        dl_fg.rectangle([wx - 6, acy - 32, ex + 6, sy - 10], fill=7)
        gcx, gcy = (nx + sx) // 2, (ny + sy) // 2
        cd.polygon([
            (int(nx + (gcx - nx) * 0.16), int(ny + (gcy - ny) * 0.16)),
            (int(ex + (gcx - ex) * 0.16), int(ey + (gcy - ey) * 0.16)),
            (int(sx + (gcx - sx) * 0.16), int(sy + (gcy - sy) * 0.16)),
            (int(wx + (gcx - wx) * 0.16), int(wy + (gcy - wy) * 0.16)),
        ], fill=255)

    def draw_iso_clock_tower(u0, v0):
        du, dv, h_base, h_top = 2, 2, 22, 86
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 22, ey + 11), (sx + 22, sy + 11), (sx, sy)], fill=pal[123])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_base), (wx, wy - h_base)], fill=pal[118], outline=pal[113])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_base), (sx, sy - h_base)], fill=pal[117], outline=pal[113])
        dl_bg.polygon([(wx - 2, wy - h_base - 2), (ex + 24, ey + 12), (sx + 24, sy + 12), (wx - 2, wy + 2)], fill=8)
        dfg.polygon([(wx, wy - h_base), (sx, sy - h_base), (sx, sy - h_top), (wx, wy - h_top)], fill=pal[118], outline=pal[113])
        dfg.polygon([(sx, sy - h_base), (ex, ey - h_base), (ex, ey - h_top), (sx, sy - h_top)], fill=pal[117], outline=pal[113])
        cfx, cfy = (wx + sx) // 2, (wy + sy) // 2 - 64
        dfg.ellipse([cfx - 9, cfy - 10, cfx + 9, cfy + 10], fill=pal[118], outline=pal[113])
        dfg.line([(cfx, cfy), (cfx, cfy - 7)], fill=pal[113], width=2); dfg.line([(cfx, cfy), (cfx + 5, cfy + 2)], fill=pal[115], width=2)
        apx, apy = (nx + sx) // 2, (ny + sy) // 2 - h_top - 30
        dfg.polygon([(wx, wy - h_top), (sx, sy - h_top), (apx, apy)], fill=pal[121], outline=pal[113])
        dfg.polygon([(sx, sy - h_top), (ex, ey - h_top), (apx, apy)], fill=pal[120], outline=pal[113])
        dl_fg.rectangle([wx - 4, apy - 4, ex + 4, sy - h_base + 4], fill=8)
        gcx, gcy = (nx + sx) // 2, (ny + sy) // 2
        cd.rectangle([gcx - 14, gcy - 8, gcx + 14, gcy + 8], fill=255)

    def draw_desert_mesa(u0, v0, du=4, dv=3, h_px=34):
        nx, ny, ex, ey, sx, sy, wx, wy = draw_iso_prism(
            d, u0, v0, du, dv, h_px, pal[26], pal[27], pal[28], pal[25], ox, oy, roof_pitch=0
        )
        for dy in (10, 20, 28):
            d.line([(wx + 2, wy - dy), (sx - 2, sy - dy)], fill=pal[26], width=2)
            d.line([(sx + 2, sy - dy), (ex - 2, ey - dy)], fill=pal[29], width=2)
        dl_bg.polygon([(nx - 2, ny - h_px - 2), (ex + 2, ey - h_px), (sx, sy + 2), (wx - 2, wy)], fill=2)
        gcx, gcy = (nx + sx) // 2, (ny + sy) // 2
        cd.polygon([
            (int(nx + (gcx - nx) * 0.18), int(ny + (gcy - ny) * 0.18)),
            (int(ex + (gcx - ex) * 0.18), int(ey + (gcy - ey) * 0.18)),
            (int(sx + (gcx - sx) * 0.18), int(sy + (gcy - sy) * 0.18)),
            (int(wx + (gcx - wx) * 0.18), int(wy + (gcy - wy) * 0.18)),
        ], fill=255)

    def draw_tomb_of_kings(u0, v0):
        du, dv, h_px = 3, 3, 28
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 18, ey + 9), (sx + 18, sy + 9), (sx, sy)], fill=pal[108])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[104], outline=pal[97])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[103], outline=pal[97])
        gmx, gmy = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(gmx - 9, gmy - 4), (gmx + 9, gmy + 5), (gmx + 9, gmy - 11), (gmx - 9, gmy - 20)], fill=pal[97])
        dfg.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[105], outline=pal[97])
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
        dfg.ellipse([rcx - 10, rcy - 5, rcx + 10, rcy + 5], fill=pal[100], outline=pal[97])
        dl_bg.polygon([(wx - 2, wy - h_px - 2), (ex + 20, ey + 10), (sx + 20, sy + 10), (wx - 2, wy + 2)], fill=7)
        dl_fg.polygon([(nx - 2, ny - h_px - 2), (ex + 2, ey - h_px + 2), (sx + 2, sy - h_px + 2), (wx - 2, wy - h_px + 2)], fill=7)
        gcx, gcy = (nx + sx) // 2, (ny + sy) // 2
        cd.polygon([
            (int(nx + (gcx - nx) * 0.22), int(ny + (gcy - ny) * 0.22)),
            (int(ex + (gcx - ex) * 0.22), int(ey + (gcy - ey) * 0.22)),
            (int(sx + (gcx - sx) * 0.22), int(sy + (gcy - sy) * 0.22)),
            (int(wx + (gcx - wx) * 0.22), int(wy + (gcy - wy) * 0.22)),
        ], fill=255)

    def draw_alabasta_house(u0, v0, du=3, dv=2, h_px=30, dome_bank=4, awning=None):
        h_px = 38
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 16, ey + 8), (sx + 16, sy + 8), (sx, sy)], fill=pal[46])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[68], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[67], outline=pal[65])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 4), (wx, wy - 4)], fill=pal[66], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 4), (sx, sy - 4)], fill=pal[66], outline=pal[65])
        _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, max(1, dv), pal, y_off=9, glowing=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, max(1, dv), pal, y_off=20, glowing=True)
        dfg.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[69], outline=pal[65])
        dfg.polygon([(nx, ny - h_px + 3), (ex - 5, ey - h_px + 1), (sx, sy - h_px - 3), (wx + 5, wy - h_px + 1)], fill=pal[72], outline=pal[66])
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
        if dome_bank == 3:
            dfg.ellipse([rcx - 16, rcy - 22, rcx + 16, rcy + 4], fill=pal[56], outline=pal[49])
            dfg.ellipse([rcx - 12, rcy - 20, rcx + 6, rcy - 4], fill=pal[57])
            dfg.line([(rcx, rcy - 22), (rcx, rcy - 30)], fill=pal[63], width=2)
            dl_fg.rectangle([wx - 4, rcy - 32, ex + 4, sy - h_px + 4], fill=4)
        else:
            dfg.ellipse([rcx - 16, rcy - 22, rcx + 16, rcy + 4], fill=pal[74], outline=pal[65])
            dfg.ellipse([rcx - 12, rcy - 20, rcx + 6, rcy - 4], fill=pal[75])
            dfg.line([(rcx, rcy - 22), (rcx, rcy - 30)], fill=pal[79], width=2)
            dl_fg.rectangle([wx - 4, rcy - 32, ex + 4, sy - h_px + 4], fill=5)
        if awning:
            ca = pal[115] if awning == "crimson" else pal[125]
            for i in range(4):
                t0 = (i + 0.2) / 4.4; t1 = (i + 1.2) / 4.4
                ax0 = int(wx + (sx - wx) * t0); ay0 = int(wy + (sy - wy) * t0) - 14
                ax1 = int(wx + (sx - wx) * t1); ay1 = int(wy + (sy - wy) * t1) - 14
                dfg.polygon([(ax0, ay0), (ax1, ay1), (ax1 - 4, ay1 + 5), (ax0 - 4, ay0 + 5)],
                            fill=ca if (i % 2 == 0) else pal[118], outline=pal[113])
                dl_fg.rectangle([ax0 - 6, ay0 - 2, ax1 + 2, ay1 + 7], fill=8)
        gcx = (nx + sx) // 2; gcy = (ny + sy) // 2
        cd.polygon([
            (int(nx + (gcx - nx) * 0.24), int(ny + (gcy - ny) * 0.24)),
            (int(ex + (gcx - ex) * 0.24), int(ey + (gcy - ey) * 0.24)),
            (int(sx + (gcx - sx) * 0.24), int(sy + (gcy - sy) * 0.24)),
            (int(wx + (gcx - wx) * 0.24), int(wy + (gcy - wy) * 0.24)),
        ], fill=255)

    def draw_desert_obelisk(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8; cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 10, cy - 2, cx + 14, cy + 6], fill=pal[108])
        d.rectangle([cx - 6, cy - 14, cx + 6, cy + 3], fill=pal[104], outline=pal[97])
        dl_bg.rectangle([cx - 12, cy - 16, cx + 16, cy + 8], fill=7)
        dfg.polygon([(cx - 6, cy - 12), (cx - 4, cy - 42), (cx, cy - 50), (cx + 4, cy - 42), (cx + 6, cy - 12)], fill=pal[105], outline=pal[97])
        dfg.polygon([(cx, cy - 50), (cx + 4, cy - 42), (cx + 6, cy - 12), (cx + 1, cy - 12)], fill=pal[103])
        dl_fg.rectangle([cx - 8, cy - 52, cx + 8, cy - 10], fill=7)
        cd.rectangle([cx - 6, cy - 4, cx + 6, cy + 4], fill=255)

    objs = []
    objs.append((54, lambda: draw_iso_alubarna_palace(49, 17)))
    objs.append((74, lambda: draw_iso_clock_tower(51, 29)))
    objs.append((44, lambda: draw_iso_rain_dinners_pyramid(21, 19)))
    objs.append((76, lambda: draw_tomb_of_kings(36, 42)))
    objs.append((46, lambda: draw_desert_mesa(36, 15, 4, 3, 36)))
    objs.append((66, lambda: draw_desert_mesa(12, 38, 4, 3, 34)))
    objs.append((96, lambda: draw_desert_mesa(34, 62, 4, 3, 30)))
    objs.append((84, lambda: draw_desert_mesa(66, 28, 4, 3, 34)))

    for hu, hv, du, dv, hh, db, aw in [
        (43, 24, 2, 2, 30, 3, None), (56, 26, 3, 2, 32, 3, "purple"),
        (43, 32, 2, 2, 28, 4, "crimson"), (55, 33, 2, 2, 30, 3, None),
        (48, 35, 2, 2, 28, 4, "purple"), (17, 29, 2, 2, 28, 3, "purple"),
        (31, 24, 2, 2, 28, 4, "crimson"), (47, 52, 3, 2, 32, 4, "crimson"),
        (54, 52, 2, 2, 30, 3, "purple"), (46, 58, 2, 2, 28, 4, "crimson"),
        (59, 54, 2, 2, 30, 4, "purple"), (52, 58, 2, 2, 28, 3, None),
        (16, 50, 2, 2, 24, 4, None), (24, 59, 2, 2, 24, 4, "crimson"),
    ]:
        objs.append((hu + hv + 4, lambda hu=hu, hv=hv, du=du, dv=dv, hh=hh, db=db, aw=aw:
                     draw_alabasta_house(hu, hv, du, dv, hh, db, aw)))

    objs.append((51 + 56, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 51, 56, pal, ox, oy, "red")))
    objs.append((48 + 31, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 48, 31, pal, ox, oy, "blue")))
    objs.append((28 + 34, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 28, 34, pal, ox, oy, "red")))
    for ou, ov in [(34, 40), (41, 40), (34, 47), (41, 47), (35, 23), (62, 33)]:
        objs.append((ou + ov, lambda ou=ou, ov=ov: draw_desert_obelisk(ou, ov)))
    for lu, lv in [(55, 57), (50, 55), (49, 34), (49, 27), (30, 33), (26, 52)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    palms = [
        (17, 56), (20, 60), (26, 55), (20, 50),
        (20, 33), (31, 30), (26, 35), (30, 22),
        (62, 60), (44, 61), (39, 57), (62, 48),
        (61, 37), (43, 19), (60, 21), (31, 45),
    ]
    for idx_p, (pu, pv) in enumerate(palms):
        if (pu, pv) in land and not is_yuba_oasis(pu, pv) and not is_rainbase_lake(pu, pv):
            objs.append((pu + pv, lambda pu=pu, pv=pv, idx_p=idx_p:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, pu, pv, pal, ox, oy,
                                            kind="palm", bank_idx=8, flip_x=(idx_p % 2 == 1), snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    for (u, v) in sorted_land:
        if (u, v) in nanohana_pier or is_sandora_stone_bridge(u, v):
            cx, cy = iso_to_px(u, v, ox, oy)
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    for (u, v) in nanohana_pier:
        cx, cy = iso_to_px(u, v, ox, oy)
        draw_iso_diamond(cd, cx, cy, 0, edge=None)
        cd.ellipse([cx - 14, cy - 7, cx + 14, cy + 7], fill=0)

    save_bg_4bpp_multibank("bg_alabasta", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=640)
    save_bg_4bpp_multibank("bg_alabasta_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=576)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=16)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Alabasta 1536", rows, 192, -80, 248, [
        ("Nanohana Harbor Pier", -80, 248),
        ("Nanohana Spice Bazaar", -80, 144),
        ("Yuba Oasis Shore", -464, -80),
        ("Tomb of the Kings", -64, -48),
        ("Rainbase Casino Plaza", -160, -232),
        ("Alubarna Clock Tower", 288, -64),
        ("Alubarna Royal Palace", 400, -144),
    ])
    return rows




# ==============================================================================
# GRAND LINE ISLAND 5: JAYA ISLAND (1536x1536 Dual-Layer 4bpp — CANON SKULL JAW!)
# ==============================================================================
def generate_jaya_sea_128():
    """128x64 Panoramic Anime Jaya Island from the Sea:
    - Broad low-lying skull-jaw / South Grave jungle island (wide horizontal profile, not a steep peak!)
    - Mock Town waterfront houses & wooden pier on the west/left shore
    - Mont Blanc Cricket's half-cut house + flat plywood castle facade on the east/right shore
    """
    pal = [
        TRANS_KEY,
        (248, 240, 224), #  1 cream plaster / plywood castle front
        (208, 176, 128), #  2 warm timber / wall shade
        (152, 104, 64),  #  3 weathered oak pier / trim
        (104, 64, 40),   #  4 dark timber / piling
        (176, 64, 48),   #  5 terracotta / crimson roof
        (120, 32, 40),   #  6 deep roof shadow
        (104, 176, 72),  #  7 sunlit South Grave jungle canopy
        (56, 128, 56),   #  8 mid forest green
        (32, 80, 48),    #  9 deep forest shadow
        (232, 192, 120), # 10 golden beach sand
        (248, 208, 72),  # 11 warm lit window / brass accent
        (168, 228, 248), # 12 sea surf foam
        (88, 112, 136),  # 13 castle turret blue / slate shade
        (128, 88, 64),   # 14 earth / ridge accent
        (40, 32, 48),    # 15 ink outline
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Wide low-lying skull-jaw / South Grave jungle ridge (y=30..56, spanning x=6..122)
    d.polygon([(6, 56), (16, 40), (38, 33), (64, 30), (92, 33), (114, 41), (122, 56)], fill=pal[8], outline=pal[15])
    d.polygon([(14, 55), (34, 38), (64, 34), (96, 38), (116, 55)], fill=pal[7])
    d.polygon([(46, 55), (64, 37), (84, 55)], fill=pal[9])

    # Lush rounded jungle tree crowns along the South Grave ridge
    for tx, ty, tr in [(18, 42, 7), (32, 38, 8), (48, 36, 9), (64, 35, 9), (80, 37, 8), (94, 40, 7)]:
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr - 2], fill=pal[8], outline=pal[15])
        d.ellipse([tx - tr + 1, ty - tr + 1, tx + tr - 3, ty + tr - 4], fill=pal[7])

    # Mock Town waterfront buildings on the left/west arm (x=14..52)
    for hx, hy, hw, hh, rc in [(14, 45, 9, 9, 5), (25, 43, 10, 11, 3), (37, 45, 9, 9, 5)]:
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=pal[1], outline=pal[15])
        d.polygon([(hx - 1, hy + 1), (hx + hw // 2, hy - 4), (hx + hw + 1, hy + 1)], fill=pal[rc], outline=pal[15])
        d.point([(hx + 2, hy + 4), (hx + hw - 3, hy + 4)], fill=pal[11])

    # Cricket's half-cut house + flat plywood castle facade on the right/east arm (x=94..114)
    d.rectangle([94, 42, 105, 53], fill=pal[1], outline=pal[15])
    d.polygon([(93, 43), (99, 36), (106, 43)], fill=pal[5], outline=pal[15])
    # Flat plywood castle facade with crenellations & tiny blue turret spires
    d.rectangle([105, 38, 114, 53], fill=pal[1], outline=pal[15])
    d.polygon([(105, 38), (107, 32), (109, 38)], fill=pal[13], outline=pal[15])
    d.polygon([(111, 38), (113, 32), (115, 38)], fill=pal[13], outline=pal[15])
    d.point([(108, 44), (111, 44)], fill=pal[13])

    # Sandy beach shore + Mock Town wooden pier + sea surf foam
    d.rectangle([6, 54, 121, 58], fill=pal[10], outline=pal[15])
    d.rectangle([22, 54, 38, 59], fill=pal[3], outline=pal[15])
    d.line([(24, 56), (36, 56)], fill=pal[4])
    d.rectangle([2, 59, 125, 62], fill=pal[12])
    d.line([(6, 59), (120, 59)], fill=pal[1])
    _save_sea_pano_pair("jaya_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Jaya Sea View (jaya_sea_l + jaya_sea_r)")


def build_iso_jaya_1536(_legacy_pal=None):
    """Canon Jaya Island (1536x1536 Dual-Layer 4bpp):
    - Open jagged 'U' Skull-Jaw silhouette with Mouth Bay open to the North
    - NW Eye Pond, Mock Town pirate port (west arm), dense South Grave forest (31 trees + shrubs/boulders),
      and Mont Blanc Cricket's half-cut house + plywood castle facade + Saruyama Diving Pier (east arm)
    """
    pal = make_mana_island_palette("orange")
    W, H = 1536, 1536
    ox, oy = 768, 48
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    land = set()
    for u in range(8, 78):
        for v in range(8, 78):
            gx = u - v
            gy = u + v
            if gy < 38 or gy > 128:
                continue
            nx = gx / 34.0
            ny = (gy - 84.0) / 46.0
            outer_wobble = 0.06 * math.sin(gy * 0.25) + 0.05 * math.cos(gx * 0.3)
            if (nx * nx + ny * ny) > (1.0 + outer_wobble):
                continue
            if gy < 106:
                teeth = 3.2 * math.sin((gy - 42) * 0.42)
                bay_half_w = 10.5 + teeth + (4.0 if gy < 52 else 0.0)
                if abs(gx) < bay_half_w:
                    continue
            if gy < 46 and abs(gx) > 22:
                continue
            land.add((u, v))

    w_pts = sorted([u for (u, v) in land if v == 50])
    e_pts = sorted([u for (u, v) in land if v == 20])
    sg_pts = sorted([(u, v) for (u, v) in land if 16 <= u - v <= 24 and 85 <= u + v <= 95])

    mock_pier = {(u, v) for u in range(w_pts[0] - 3, w_pts[0] + 2) for v in range(48, 52)}
    diving_pier = {(u, v) for u in range(e_pts[-1] - 1, e_pts[-1] + 5) for v in range(18, 21)}
    land |= mock_pier | diving_pier
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=16)

    def is_eye_pond(u, v):
        du = (u - 19.5) / 1.8; dv = (v - 33.5) / 1.8
        return (du * du + dv * dv) <= 1.0

    def is_mock_town(u, v):
        return (20 <= u <= 31) and (43 <= v <= 56)

    def is_cricket_bluff(u, v):
        return (e_pts[0] + 1 <= u <= e_pts[-1]) and (17 <= v <= 26)

    def is_trail(u, v):
        gx, gy = u - v, u + v
        if (21 <= u <= 25) and (35 <= v <= 44): return True
        if (108 <= gy <= 113) and (-25 <= gx <= 24): return True
        if (18 <= gx <= 22) and (60 <= gy <= 111): return True
        return False

    def is_beach(u, v):
        return any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = is_beach(u, v)
        if (u, v) in mock_pier or (u, v) in diving_pier:
            cell_kinds[(u, v)] = "plank"
        elif is_eye_pond(u, v):
            cell_kinds[(u, v)] = "pool"
            continue
        elif is_mock_town(u, v):
            cell_kinds[(u, v)] = "cobble"
        elif is_cricket_bluff(u, v) or is_trail(u, v):
            cell_kinds[(u, v)] = "dirt"
        elif is_edge:
            cell_kinds[(u, v)] = "sand"
        else:
            cell_kinds[(u, v)] = "grass"
        if not is_edge or (u, v) in mock_pier or (u, v) in diving_pier:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "orange")
    scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=13)

    def draw_jaya_crates(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8; cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 6, cy - 1, cx + 12, cy + 5], fill=pal[123])
        d.rectangle([cx - 8, cy - 9, cx, cy + 2], fill=pal[120], outline=pal[113])
        d.line([(cx - 8, cy - 9), (cx, cy + 2)], fill=pal[119])
        d.ellipse([cx, cy - 7, cx + 8, cy + 3], fill=pal[119], outline=pal[113])
        d.line([(cx + 1, cy - 2), (cx + 7, cy - 2)], fill=pal[121])
        cd.rectangle([cx - 8, cy - 6, cx + 8, cy + 4], fill=255)

    def draw_jaya_boulder(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8; cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 8, cy - 1, cx + 14, cy + 6], fill=pal[46])
        d.ellipse([cx - 12, cy - 10, cx + 12, cy + 5], fill=pal[35], outline=pal[33])
        d.ellipse([cx - 9, cy - 9, cx + 5, cy - 1], fill=pal[36])
        d.ellipse([cx - 6, cy - 8, cx + 1, cy - 4], fill=pal[38])
        cd.ellipse([cx - 10, cy - 6, cx + 10, cy + 5], fill=255)

    def draw_jaya_campfire(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8; cy = (raw_cy // 8) * 8 + 4
        d.ellipse([cx - 9, cy - 4, cx + 9, cy + 5], fill=pal[83], outline=pal[81])
        d.line([(cx - 6, cy - 2), (cx + 6, cy + 2)], fill=pal[87], width=2)
        d.line([(cx - 6, cy + 2), (cx + 6, cy - 2)], fill=pal[88], width=2)
        d.polygon([(cx - 5, cy), (cx, cy - 12), (cx + 5, cy)], fill=pal[91], outline=pal[81])
        d.polygon([(cx - 3, cy), (cx, cy - 8), (cx + 3, cy)], fill=pal[93])
        d.point([(cx, cy - 4)], fill=pal[94])
        dl_bg.rectangle([cx - 10, cy - 13, cx + 10, cy + 6], fill=6)
        cd.ellipse([cx - 7, cy - 4, cx + 7, cy + 4], fill=255)

    def draw_pirate_flag(u, v):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        cx = (raw_cx // 16) * 16 + 8; cy = (raw_cy // 8) * 8 + 4
        d.rectangle([cx - 1, cy - 10, cx + 1, cy + 1], fill=pal[113])
        dfg.rectangle([cx - 1, cy - 30, cx + 1, cy - 10], fill=pal[113])
        dfg.rectangle([cx + 1, cy - 30, cx + 17, cy - 19], fill=pal[113], outline=pal[113])
        dfg.ellipse([cx + 6, cy - 28, cx + 12, cy - 22], fill=pal[118])
        dfg.line([(cx + 4, cy - 21), (cx + 14, cy - 28)], fill=pal[118], width=1)
        dfg.line([(cx + 4, cy - 28), (cx + 14, cy - 21)], fill=pal[118], width=1)
        dl_fg.rectangle([cx - 2, cy - 32, cx + 18, cy - 9], fill=8)
        cd.rectangle([cx - 4, cy - 3, cx + 4, cy + 3], fill=255)

    def draw_cricket_plywood_castle(u0, v0):
        du, dv, h_px, pitch = 3, 2, 36, 16
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 18, ey + 9), (sx + 18, sy + 9), (sx, sy)], fill=pal[46])
        _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="plaster")
        _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=True)
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[51], outline=pal[49])
        for dy in (10, 22, 30):
            d.line([(sx + 2, sy - dy), (ex - 2, ey - dy)], fill=pal[53], width=2)
        _mana_draw_scalloped_roof_fg(dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal, roof_bank=4, ridge_dir="nw_se")

        fx0, fy0 = sx + 2, sy - 6
        fx1, fy1 = ex + 4, ey - 6
        fh = 56
        dfg.polygon([(fx0, fy0), (fx1, fy1), (fx1, fy1 - fh), (fx0, fy0 - fh)], fill=pal[69], outline=pal[65])
        for k in range(4):
            t0 = k / 4.0; t1 = (k + 0.6) / 4.0
            mx0 = int(fx0 + (fx1 - fx0) * t0); my0 = int(fy0 + (fy1 - fy0) * t0) - fh
            mx1 = int(fx0 + (fx1 - fx0) * t1); my1 = int(fy0 + (fy1 - fy0) * t1) - fh
            dfg.polygon([(mx0, my0), (mx1, my1), (mx1, my1 - 7), (mx0, my0 - 7)], fill=pal[69], outline=pal[65])
        for tx, ty in [(fx0 + 4, fy0 - fh - 4), (fx1 - 4, fy1 - fh - 4)]:
            dfg.polygon([(tx - 6, ty), (tx, ty - 16), (tx + 6, ty)], fill=pal[57], outline=pal[49])
        for k in (0.28, 0.72):
            wx_c = int(fx0 + (fx1 - fx0) * k); wy_c = int(fy0 + (fy1 - fy0) * k) - 34
            dfg.rectangle([wx_c - 3, wy_c - 5, wx_c + 3, wy_c + 3], fill=pal[56], outline=pal[49])
        dl_fg.rectangle([fx0 - 8, min(fy0, fy1) - fh - 22, fx1 + 8, max(fy0, fy1) + 4], fill=5)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 10, ox, oy, roof_pitch=0, top_margin=0)

    objs = []
    mock_buildings = [
        (21, 44, "townhouse", 4, "plaster", "nw_se", ("chimney", "flowerbox")),
        (26, 44, "shop",      4, "plaster", "nw_se", ("sign", "barrels")),
        (21, 51, "warehouse", 3, "wood",    "nw_se", ("barrels", "firewood")),
        (28, 49, "townhouse", 3, "stone",   "ne_sw", ("chimney", "smoke")),
        (26, 54, "shop",      3, "plaster", "ne_sw", ("sign", "barrels")),
        (22, 55, "cottage",   4, "wood",    "nw_se", ("chimney", "barrels")),
    ]
    for hu, hv, kind, rb, ws, rdir, exs in mock_buildings:
        if kind == "townhouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, exs=exs:
                         mana_townhouse(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, rdir, exs)))
        elif kind == "cottage":
            objs.append((hu + hv + 4, lambda hu=hu, hv=hv, rb=rb, ws=ws, rdir=rdir, exs=exs:
                         mana_cottage(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, True, rdir, "shingle", exs)))
        elif kind == "shop":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, rdir=rdir, exs=exs:
                         mana_shop(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, rdir, "red", exs)))
        elif kind == "warehouse":
            objs.append((hu + hv + 5, lambda hu=hu, hv=hv, rb=rb, exs=exs:
                         mana_warehouse(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, exs)))

    objs.append((25 + 50, lambda: draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, 25, 50, pal, ox, oy, "red")))
    objs.append((24 + 48, lambda: draw_pirate_flag(24, 48)))
    for cru, crv in [(20, 48), (29, 53), (45, 22), (47, 19)]:
        if (cru, crv) in land:
            objs.append((cru + crv, lambda cru=cru, crv=crv: draw_jaya_crates(cru, crv)))

    cu_c = e_pts[-1] - 5
    objs.append((cu_c + 19 + 5, lambda: draw_cricket_plywood_castle(cu_c, 19)))
    objs.append((cu_c + 24, lambda: draw_jaya_campfire(cu_c - 2, 23)))
    objs.append((cu_c + 17, lambda: draw_pirate_flag(cu_c - 3, 18)))

    for lu, lv in [(23, 50), (27, 48), (25, 53), (cu_c + 1, 23), (cu_c + 4, 20), (35, 76), (55, 55)]:
        if (lu, lv) in land:
            objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    placed_trees = []
    def can_place_tree(tu, tv):
        if (tu, tv) not in land: return False
        if cell_kinds.get((tu, tv)) != "grass": return False
        if is_beach(tu, tv) or is_eye_pond(tu, tv) or is_mock_town(tu, tv) or is_cricket_bluff(tu, tv): return False
        for du in (-1, 0, 1):
            for dv in (-1, 0, 1):
                if is_trail(tu + du, tv + dv) or is_beach(tu + du, tv + dv):
                    return False
        for pu, pv in placed_trees:
            if (tu - pu) ** 2 + (tv - pv) ** 2 < 11:
                return False
        return True

    cand_cells = []
    for u in range(12, 74):
        for v in range(12, 74):
            h = (u * 73856093 ^ v * 19349663) & 0xFFFF
            cand_cells.append((h, u, v))
    cand_cells.sort()

    for h, u, v in cand_cells:
        gx, gy = u - v, u + v
        in_south_grave = (gx >= 8 and gy >= 64) or (gy >= 106)
        in_west_woods = (gx <= -10 and (gy <= 68 or gy >= 92))
        if not (in_south_grave or in_west_woods):
            continue
        if not can_place_tree(u, v):
            continue
        if in_west_woods and (h % 3 != 0):
            continue
        placed_trees.append((u, v))
        knd = "hero_oak" if ((h % 3) != 0) else "oak"
        b_idx = 8 if ((h % 5) == 0) else 6
        flp = ((h >> 3) & 1) == 1
        objs.append((u + v, lambda tu=u, tv=v, knd=knd, b_idx=b_idx, flp=flp:
                     stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy,
                                        kind=knd, bank_idx=b_idx, flip_x=flp, snap_x=16, snap_y=8)))

    boulder_cnt = 0; bush_cnt = 0
    for h, u, v in cand_cells:
        if (u, v) not in land or cell_kinds.get((u, v)) != "grass" or is_beach(u, v) or is_trail(u, v):
            continue
        if any(abs(u - pu) + abs(v - pv) < 3 for pu, pv in placed_trees):
            continue
        if (h % 29 == 0) and boulder_cnt < 9:
            boulder_cnt += 1
            objs.append((u + v, lambda u=u, v=v: draw_jaya_boulder(u, v)))
        elif (h % 19 == 0) and bush_cnt < 14:
            bush_cnt += 1
            objs.append((u + v, lambda u=u, v=v, h=h: mana_bush(img, lock_bg, cd, u, v, pal, ox, oy, bank_idx=6, flip_x=((h & 1)==1))))

    for idx_p, (pu, pv) in enumerate([(20, 56), (cu_c + 4, 24), (cu_c + 3, 16), (26, 37)]):
        if (pu, pv) in land:
            objs.append((pu + pv, lambda pu=pu, pv=pv, idx_p=idx_p:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, pu, pv, pal, ox, oy,
                                            kind="palm", bank_idx=6, flip_x=(idx_p % 2 == 1), snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()
    for (u, v) in (mock_pier | diving_pier):
        cx, cy = iso_to_px(u, v, ox, oy)
        draw_iso_diamond(cd, cx, cy, 0, edge=None)

    save_bg_4bpp_multibank("bg_jaya", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=640)
    save_bg_4bpp_multibank("bg_jaya_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=576)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=24)
    rows = pack_coll_192(coll_192)

    # Ensure piers & harbor landing approach stay walkable while shore/cliffs stay solid
    for (u, v) in (mock_pier | diving_pier):
        cx, cy = iso_to_px(u, v, ox, oy)
        cd.ellipse([cx - 12, cy - 5, cx + 12, cy + 5], fill=0)

    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=16)
    rows = pack_coll_192(coll_192)

    def uv_w(u, v): return ((u - v) * 16, (u + v) * 8 - 720)
    sp_u, sp_v = w_pts[0] - 1, 50
    sp_wx, sp_wy = uv_w(sp_u, sp_v)
    sg_u, sg_v = sg_pts[len(sg_pts)//2]
    verify_bfs_walkability("Jaya Canon 1536", rows, 192, sp_wx, sp_wy, [
        ("Mock Town Pier", *uv_w(sp_u, sp_v)),
        ("Mock Town Brawl Plaza", *uv_w(25, 48)),
        ("NW Eye Pond", *uv_w(22, 36)),
        ("South Grave Forest", *uv_w(sg_u, sg_v)),
        ("Cricket's Plywood Castle", *uv_w(cu_c + 1, 23)),
        ("Saruyama Diving Pier", *uv_w(e_pts[-1] + 2, 19)),
    ])
    return rows


# ==============================================================================
# GRAND LINE SKY ISLAND 6: SKYPIEA (1536x1536 Dual-Layer 4bpp — CANONICAL!)
# ==============================================================================
def make_skypiea_palette():
    """9-Bank (144-color) 15-bit GBA-snapped Skypiea 2.5D Palette."""
    bank0 = [
        TRANS_KEY,
        (24, 32, 48),    (24, 64, 48),    (40, 104, 52),   (64, 148, 60),
        (104, 184, 68),  (164, 224, 96),  (40, 80, 76),    (184, 212, 236),
        (144, 176, 212), (248, 248, 232), (248, 200, 64),  (224, 96, 112),
        (120, 192, 240), (112, 72, 40),   (168, 112, 64),
    ]
    bank1 = [
        TRANS_KEY,
        (96, 152, 212),  (128, 180, 224), (164, 208, 236), (200, 228, 248),
        (228, 240, 248), (248, 248, 248), (192, 220, 244), (248, 248, 248),
        (40, 48, 88),    (232, 244, 248), (184, 212, 236), (136, 168, 208),
        (88, 120, 168),  (128, 88, 56),   (248, 248, 248),
    ]
    bank2 = [
        TRANS_KEY,
        (40, 48, 88),    (128, 152, 188), (176, 204, 232), (216, 236, 248),
        (236, 246, 248), (248, 248, 248), (64, 148, 60),   (104, 184, 68),
        (40, 104, 52),   (120, 96, 64),   (164, 136, 96),  (208, 176, 128),
        (244, 220, 172), (112, 136, 176), (96, 188, 224),
    ]
    bank3 = [
        TRANS_KEY,
        (40, 32, 56),    (72, 48, 40),    (112, 72, 48),   (152, 104, 64),
        (192, 144, 88),  (228, 184, 120), (32, 104, 152),  (56, 152, 196),
        (104, 196, 232), (192, 236, 248), (216, 236, 248), (164, 136, 96),
        (164, 208, 236), (248, 248, 248), (248, 200, 64),
    ]
    bank4 = [
        TRANS_KEY,
        (40, 32, 56),    (136, 156, 188), (192, 212, 232), (228, 240, 248),
        (248, 248, 248), (104, 64, 40),   (152, 96, 56),   (208, 168, 112),
        (152, 64, 104),  (208, 96, 132),  (240, 144, 168), (248, 196, 212),
        (216, 236, 248), (164, 136, 96),  (248, 208, 72),
    ]
    bank5 = [
        TRANS_KEY,
        (40, 32, 56),    (96, 112, 152),  (152, 168, 196), (192, 212, 232),
        (228, 240, 248), (248, 248, 248), (96, 56, 40),    (144, 96, 56),
        (216, 236, 248), (64, 148, 60),   (232, 144, 32),  (248, 188, 56),
        (248, 224, 104), (248, 248, 184), (192, 56, 64),
    ]
    bank6 = [
        TRANS_KEY,
        (32, 24, 48),    (104, 68, 20),   (160, 112, 28),  (216, 168, 40),
        (248, 220, 80),  (248, 248, 176), (104, 88, 64),   (152, 128, 92),
        (196, 168, 124), (232, 208, 164), (40, 80, 56),    (64, 112, 64),
        (64, 148, 60),   (40, 132, 68),   (192, 48, 56),
    ]
    bank7 = [
        TRANS_KEY,
        (24, 40, 36),    (28, 84, 48),    (48, 132, 56),   (92, 180, 64),
        (152, 216, 88),  (248, 248, 248), (104, 64, 40),   (156, 104, 56),
        (224, 176, 48),  (248, 224, 120), (40, 80, 56),    (64, 148, 60),
        (56, 156, 204),  (216, 92, 124),  (216, 236, 248),
    ]
    bank8 = [
        TRANS_KEY,
        (16, 40, 48),    (24, 76, 56),    (36, 124, 56),   (72, 172, 64),
        (132, 208, 80),  (196, 236, 104), (48, 24, 32),    (80, 40, 44),
        (144, 88, 64),   (208, 152, 104), (28, 64, 56),    (48, 104, 64),
        (64, 148, 60),   (216, 236, 248), (248, 192, 64),
    ]
    return bank0 + bank1 + bank2 + bank3 + bank4 + bank5 + bank6 + bank7 + bank8


def build_iso_skypiea_1536(_legacy_pal=None):
    """Canonical Skypiea Map (1536x1536 Dual-Layer 4bpp):
    - Upper Yard crescent/horseshoe lush jungle island with southern crescent bay & 74 trees
    - Northern cloud patch crowned by the 3-tier Shandorian stepped pyramid + central staircase
      + open golden belfry & flared Shandorian Golden Bell
    - Branching Milky stream/river, west spire, east ruin tower, Giant Jack vine, crags,
      and SE Angel Island cloud dome house (Conis's house)
    """
    pal = make_skypiea_palette()
    W, H = 1536, 1536
    ox, oy = 768, 44
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    upper_yard, angel_island, north_cloud_ring = set(), set(), set()

    for u in range(8, 76):
        for v in range(8, 76):
            gx, gy = u - v, u + v
            nx_u = (gx + 2.0) / 36.5
            ny_u = (gy - 72.0) / 30.0
            wob = 0.06 * math.sin(gx * 0.25) + 0.05 * math.cos(gy * 0.30)
            if (nx_u * nx_u + ny_u * ny_u) <= (1.0 + wob):
                dx_b = gx / 12.2
                dy_b = (gy - 98.0) / 12.2
                if (dx_b * dx_b + dy_b * dy_b) < 1.0:
                    continue
                if gy < 40:
                    continue
                upper_yard.add((u, v))

                du_c = (u - 36.0) / 5.6
                dv_c = (v - 20.0) / 4.5
                if (du_c * du_c + dv_c * dv_c) <= 1.0:
                    north_cloud_ring.add((u, v))

            du_a = (u - 57.0) / 4.5
            dv_a = (v - 51.5) / 3.7
            if (du_a * du_a + dv_a * dv_a) <= 1.0:
                angel_island.add((u, v))

    land = upper_yard | angel_island
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    draw_sculpted_mana_cliff_edge(d, land, sorted_land, pal, ox, oy, drop_h=18)

    def is_trail_or_river(u, v):
        if (39 <= u <= 55) and (22 <= v <= 49):
            if abs((u - 39) * 1.55 - (v - 22)) <= 1.9:
                return True
        if (29 <= u <= 43) and (28 <= v <= 40):
            if abs((v - 28) * 1.0 - (42 - u) * 0.85) <= 1.7:
                return True
        return False

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if (u, v) in angel_island or (u, v) in north_cloud_ring:
            cell_kinds[(u, v)] = "cloud_land"
        elif is_trail_or_river(u, v):
            cell_kinds[(u, v)] = "milky"
        else:
            cell_kinds[(u, v)] = "jungle"
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    def make_sky_swatch(kind):
        sw = Image.new("RGB", (16, 8), pal[4])
        p = sw.load()
        if kind == "jungle":
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[5] if ((x >> 2) + (y >> 1)) % 3 == 0 else pal[4]
            for bx, by in [(2, 2), (10, 6), (6, 4), (14, 2)]:
                p[bx, by] = pal[2]
                p[(bx - 1) & 15, by] = pal[3]
                p[(bx + 1) & 15, by] = pal[3]
                p[bx, (by - 1) & 7] = pal[6]
                p[(bx + 1) & 15, (by - 1) & 7] = pal[5]
            p[0, 1] = pal[6]; p[8, 5] = pal[6]; p[4, 6] = pal[2]; p[12, 1] = pal[6]; p[15, 5] = pal[3]
            return sw, 1
        elif kind == "cloud_land":
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[36]
            for x in range(1, 7):
                p[x, 1] = pal[38]; p[x, 2] = pal[37]
            p[0, 3] = pal[35]; p[7, 3] = pal[35]; p[1, 3] = pal[35]
            for x in range(9, 15):
                p[x, 5] = pal[38]; p[x, 6] = pal[37]
            p[8, 7] = pal[35]; p[15, 7] = pal[35]; p[10, 7] = pal[35]
            for x in range(2, 6):
                p[x, 4] = pal[35]
            for x in range(10, 14):
                p[x, 0] = pal[35]
            return sw, 3
        else:
            for y in range(8):
                for x in range(16):
                    p[x, y] = pal[47]
            for x in range(16):
                p[x, 0] = pal[37]
                p[x, 4] = pal[38]
            for x in range(2, 7):
                p[x, 2] = pal[38]
            for x in range(9, 14):
                p[x, 6] = pal[38]
            p[4, 1] = pal[36]; p[5, 1] = pal[36]; p[11, 5] = pal[36]; p[12, 5] = pal[36]
            return sw, 3

    swatches, lock_ids = {}, {}
    for k in set(cell_kinds.values()):
        sw, lk = make_sky_swatch(k)
        sp = sw.load()
        swatches[k] = [[sp[x, y] for x in range(16)] for y in range(8)]
        lock_ids[k] = lk
    kind_list = list(swatches.keys()); k2id = {k: i + 1 for i, k in enumerate(kind_list)}
    mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
    for (u, v), k in sorted(cell_kinds.items(), key=lambda item: (item[0][0] + item[0][1], item[0][0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        md.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=k2id[k])
    mpx = mask.load(); img_px = img.load(); lb_px = lock_bg.load()
    tables = [None] + [swatches[k] for k in kind_list]; lks = [0] + [lock_ids[k] for k in kind_list]
    for y in range(H):
        ym = y & 7
        for x in range(W):
            kid = mpx[x, y]
            if kid:
                img_px[x, y] = tables[kid][ym][x & 15]; lb_px[x, y] = lks[kid]

    def draw_shandora_pyramid_bell_25d(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 38, cy - 8, cx + 44, cy + 18], fill=pal[46])

        t1_bot = cy + 12
        t1_top = cy - 4
        d.polygon([(cx - 34, t1_bot), (cx - 26, t1_top), (cx, t1_top - 4), (cx, t1_bot + 4)],
                  fill=pal[105], outline=pal[97])
        d.polygon([(cx, t1_bot + 4), (cx, t1_top - 4), (cx + 26, t1_top), (cx + 34, t1_bot)],
                  fill=pal[103], outline=pal[97])
        d.line([(cx - 30, t1_bot - 7), (cx, t1_bot - 3)], fill=pal[106], width=1)
        d.line([(cx, t1_bot - 3), (cx + 30, t1_bot - 7)], fill=pal[100], width=1)
        dl_bg.ellipse([cx - 40, cy - 12, cx + 46, cy + 20], fill=7)

        t2_bot = t1_top
        t2_top = cy - 18
        dfg.polygon([(cx - 26, t2_bot), (cx - 19, t2_top), (cx, t2_top - 3), (cx, t2_bot + 3)],
                    fill=pal[105], outline=pal[97])
        dfg.polygon([(cx, t2_bot + 3), (cx, t2_top - 3), (cx + 19, t2_top), (cx + 26, t2_bot)],
                    fill=pal[104], outline=pal[97])
        dfg.line([(cx - 22, t2_bot - 6), (cx, t2_bot - 3), (cx + 22, t2_bot - 6)], fill=pal[100], width=2)

        t3_bot = t2_top
        t3_top = cy - 30
        dfg.polygon([(cx - 19, t3_bot), (cx - 14, t3_top), (cx + 14, t3_top), (cx + 19, t3_bot)],
                    fill=pal[105], outline=pal[97])
        dfg.polygon([(cx, t3_bot + 2), (cx, t3_top), (cx + 14, t3_top), (cx + 19, t3_bot)],
                    fill=pal[103])
        dfg.polygon([(cx - 15, t3_top), (cx, t3_top - 4), (cx + 15, t3_top), (cx, t3_top + 4)],
                    fill=pal[106], outline=pal[97])

        dfg.polygon([(cx - 6, t1_bot + 2), (cx - 4, t3_top + 2), (cx + 4, t3_top + 2), (cx + 6, t1_bot + 2)],
                    fill=pal[106], outline=pal[97])
        for sy in range(t3_top + 5, t1_bot + 1, 4):
            dfg.line([(cx - 4, sy), (cx + 4, sy)], fill=pal[100], width=1)

        plat_y = t3_top - 1
        left_px = cx - 13
        right_px = cx + 13
        top_beam_y = plat_y - 34

        dfg.rectangle([left_px - 2, top_beam_y, left_px + 2, plat_y], fill=pal[100], outline=pal[97])
        dfg.rectangle([right_px - 2, top_beam_y, right_px + 2, plat_y], fill=pal[99], outline=pal[97])
        dfg.rectangle([left_px - 3, top_beam_y - 2, right_px + 3, top_beam_y + 2], fill=pal[100], outline=pal[97])
        dfg.line([(left_px - 2, top_beam_y - 1), (right_px + 2, top_beam_y - 1)], fill=pal[101], width=1)

        dfg.ellipse([cx - 3, top_beam_y + 1, cx + 3, top_beam_y + 5], fill=pal[101], outline=pal[97])
        dfg.line([(cx, top_beam_y + 5), (cx, top_beam_y + 8)], fill=pal[97], width=2)

        bell_poly = [
            (cx - 5, top_beam_y + 8),
            (cx + 5, top_beam_y + 8),
            (cx + 8, top_beam_y + 16),
            (cx + 12, top_beam_y + 25),
            (cx + 13, top_beam_y + 27),
            (cx - 13, top_beam_y + 27),
            (cx - 12, top_beam_y + 25),
            (cx - 8, top_beam_y + 16),
        ]
        dfg.polygon(bell_poly, fill=pal[100], outline=pal[97])
        dfg.polygon([
            (cx + 2, top_beam_y + 8),
            (cx + 5, top_beam_y + 8),
            (cx + 8, top_beam_y + 16),
            (cx + 12, top_beam_y + 25),
            (cx + 13, top_beam_y + 27),
            (cx + 3, top_beam_y + 27),
        ], fill=pal[99])
        dfg.line([(cx - 4, top_beam_y + 10), (cx - 9, top_beam_y + 25)], fill=pal[101], width=2)
        dfg.line([(cx - 3, top_beam_y + 11), (cx - 7, top_beam_y + 24)], fill=pal[102], width=1)
        dfg.line([(cx - 9, top_beam_y + 20), (cx + 9, top_beam_y + 20)], fill=pal[102], width=1)
        dfg.line([(cx - 12, top_beam_y + 26), (cx + 12, top_beam_y + 26)], fill=pal[98], width=1)
        dfg.ellipse([cx - 2, top_beam_y + 27, cx + 2, top_beam_y + 31], fill=pal[101], outline=pal[97])

        dl_fg.rectangle([cx - 30, top_beam_y - 4, cx + 30, t1_top + 2], fill=7)
        cd.ellipse([cx - 22, cy - 6, cx + 22, cy + 12], fill=255)

    def draw_east_ruin_tower(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 18, cy - 6, cx + 22, cy + 11], fill=pal[107])
        d.polygon([(cx - 15, cy + 5), (cx - 12, cy - 12), (cx + 12, cy - 12), (cx + 15, cy + 5)],
                  fill=pal[104], outline=pal[97])
        dl_bg.rectangle([cx - 18, cy - 15, cx + 24, cy + 13], fill=7)
        dfg.polygon([(cx - 12, cy - 12), (cx - 9, cy - 28), (cx + 9, cy - 28), (cx + 12, cy - 12)],
                    fill=pal[105], outline=pal[97])
        dfg.polygon([(cx - 9, cy - 28), (cx - 6, cy - 42), (cx + 6, cy - 42), (cx + 9, cy - 28)],
                    fill=pal[106], outline=pal[97])
        dfg.line([(cx - 10, cy - 20), (cx + 10, cy - 20)], fill=pal[100], width=2)
        dfg.line([(cx - 7, cy - 34), (cx + 7, cy - 34)], fill=pal[101], width=2)
        dl_fg.rectangle([cx - 14, cy - 44, cx + 14, cy - 10], fill=7)
        cd.ellipse([cx - 13, cy - 5, cx + 13, cy + 7], fill=255)

    def draw_west_rock_spire(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 16, cy - 5, cx + 20, cy + 10], fill=pal[107])
        d.polygon([(cx - 13, cy + 4), (cx - 9, cy - 10), (cx + 9, cy - 10), (cx + 13, cy + 4)],
                  fill=pal[103], outline=pal[97])
        dl_bg.rectangle([cx - 16, cy - 13, cx + 22, cy + 11], fill=7)
        dfg.polygon([(cx - 9, cy - 10), (cx - 4, cy - 38), (cx + 4, cy - 38), (cx + 9, cy - 10)],
                    fill=pal[105], outline=pal[97])
        dfg.line([(cx - 5, cy - 36), (cx - 2, cy - 12)], fill=pal[106], width=2)
        dfg.polygon([(cx - 5, cy - 38), (cx, cy - 50), (cx + 5, cy - 38)], fill=pal[100], outline=pal[97])
        dl_fg.rectangle([cx - 11, cy - 52, cx + 11, cy - 8], fill=7)
        cd.ellipse([cx - 11, cy - 4, cx + 11, cy + 6], fill=255)

    def draw_giant_jack_sky(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 16, cy - 5, cx + 20, cy + 9], fill=pal[123])
        d.polygon([(cx - 11, cy + 4), (cx - 8, cy - 12), (cx + 8, cy - 12), (cx + 11, cy + 4)],
                  fill=pal[115], outline=pal[113])
        dl_bg.rectangle([cx - 18, cy - 14, cx + 22, cy + 11], fill=8)
        for i in range(11):
            y0 = cy - 10 - i * 6; y1 = y0 - 8
            s0 = int(7 * math.sin(i * 0.65)); s1 = int(7 * math.sin((i + 1) * 0.65))
            dfg.polygon([(cx + s0 - 7, y0), (cx + s0 + 7, y0), (cx + s1 + 7, y1), (cx + s1 - 7, y1)],
                        fill=pal[115], outline=pal[113])
            dfg.line([(cx + s0 - 4, y0), (cx + s1 - 4, y1)], fill=pal[117], width=2)
            if i % 3 == 1:
                side = -1 if (i // 3) % 2 == 0 else 1
                dfg.polygon([(cx + s0 + side * 6, y0 - 2), (cx + s0 + side * 16, y0 - 8), (cx + s0 + side * 12, y0 + 2)],
                            fill=pal[116], outline=pal[113])
        dl_fg.rectangle([cx - 22, cy - 96, cx + 22, cy - 8], fill=8)
        cd.ellipse([cx - 10, cy - 4, cx + 10, cy + 6], fill=255)

    def draw_rock_crag(u, v):
        cx, cy = iso_to_px(u, v, ox, oy)
        d.ellipse([cx - 12, cy - 4, cx + 15, cy + 7], fill=pal[107])
        d.polygon([(cx - 11, cy + 3), (cx - 7, cy - 10), (cx + 2, cy - 14), (cx + 10, cy - 6), (cx + 11, cy + 3)],
                  fill=pal[104], outline=pal[97])
        d.polygon([(cx - 10, cy + 2), (cx - 6, cy - 9), (cx + 2, cy - 13), (cx - 1, cy + 2)],
                  fill=pal[105])
        d.point([(cx - 4, cy - 10), (cx - 1, cy - 11)], fill=pal[106])
        dl_bg.rectangle([cx - 13, cy - 16, cx + 17, cy + 9], fill=7)
        cd.ellipse([cx - 9, cy - 3, cx + 9, cy + 5], fill=255)

    def draw_angel_house_bp(u0, v0):
        du, dv, h_px = 2, 2, 32
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 14, ey + 7), (sx + 14, sy + 7), (sx, sy)], fill=pal[46])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[68], outline=pal[65])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[67], outline=pal[65])
        _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=True)
        _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=9, glowing=True)
        rcx, rcy = (nx + sx) // 2, (ny + sy) // 2 - h_px
        dfg.ellipse([rcx - 20, rcy - 22, rcx + 20, rcy + 6], fill=pal[74], outline=pal[65])
        dfg.ellipse([rcx - 15, rcy - 19, rcx + 8, rcy - 2], fill=pal[75])
        dfg.ellipse([rcx - 8, rcy - 16, rcx + 2, rcy - 7], fill=pal[76])
        dfg.line([(rcx, rcy - 22), (rcx, rcy - 30)], fill=pal[79], width=2)
        dl_fg.rectangle([rcx - 22, rcy - 32, rcx + 22, rcy + 8], fill=5)
        gcx, gcy = (nx + sx) // 2, (ny + sy) // 2
        cd.polygon([
            (int(nx + (gcx - nx) * 0.25), int(ny + (gcy - ny) * 0.25)),
            (int(ex + (gcx - ex) * 0.25), int(ey + (gcy - ey) * 0.25)),
            (int(sx + (gcx - sx) * 0.25), int(sy + (gcy - sy) * 0.25)),
            (int(wx + (gcx - wx) * 0.25), int(wy + (gcy - wy) * 0.25)),
        ], fill=255)

    objs = [
        (55, lambda: draw_shandora_pyramid_bell_25d(35, 20)),
        (67, lambda: draw_east_ruin_tower(45, 22)),
        (50, lambda: draw_west_rock_spire(26, 24)),
        (60, lambda: draw_giant_jack_sky(31, 29)),
        (106, lambda: draw_angel_house_bp(55, 51)),
    ]

    for ru, rv in [(22, 32), (29, 44), (48, 32), (50, 40)]:
        if (ru, rv) in upper_yard:
            objs.append((ru + rv, lambda ru=ru, rv=rv: draw_rock_crag(ru, rv)))

    for lu, lv in [(54, 52), (58, 52), (45, 34)]:
        if (lu, lv) in land:
            objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    placed = []
    cand = []
    for u in range(10, 72):
        for v in range(10, 72):
            h = (u * 73856093 ^ v * 19349663) & 0xFFFF
            cand.append((h, u, v))
    cand.sort()

    for h, u, v in cand:
        if (u, v) not in upper_yard or cell_kinds.get((u, v)) != "jungle":
            continue
        if any((u + du, v + dv) not in upper_yard for du, dv in ((1,0),(-1,0),(0,1),(0,-1))):
            continue
        if is_trail_or_river(u, v) or is_trail_or_river(u + 1, v) or is_trail_or_river(u, v + 1):
            continue
        if any((u - pu)**2 + (v - pv)**2 < 12 for pu, pv in placed):
            continue
        placed.append((u, v))
        knd = "hero_oak" if (h % 2 == 0) else "oak"
        flp = ((h >> 2) & 1) == 1
        objs.append((u + v, lambda tu=u, tv=v, knd=knd, flp=flp:
                     stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy,
                                        kind=knd, bank_idx=8, flip_x=flp, snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    for step in range(30):
        su = int(round(56.0 - step * 0.65))
        sv = int(round(51.5 - step * 1.10))
        for du in (-1, 0, 1):
            for dv in (-1, 0, 1):
                cx, cy = iso_to_px(su + du, sv + dv, ox, oy)
                draw_iso_diamond(cd, cx, cy, 0, edge=None)

    save_bg_4bpp_multibank("bg_skypiea", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=640)
    save_bg_4bpp_multibank("bg_skypiea_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=576)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=16)
    rows = pack_coll_192(coll_192)

    def uv_w(u, v): return ((u - v) * 16, (u + v) * 8 - 720)
    sp_wx, sp_wy = uv_w(56, 52)
    verify_bfs_walkability("Skypiea Canon 1536", rows, 192, sp_wx, sp_wy, [
        ("Angel Island House", *uv_w(56, 52)),
        ("Shandora Pyramid Bell", *uv_w(35, 22)),
    ])
    return rows


def _paint_ortho_planks(img, lock_bg, x0, y0, x1, y1, pal, dark_mode=False):
    """Fill an orthogonal rectangle with crisp horizontal Sword of Mana oak/teak ship planks (Bank 3)."""
    px = img.load()
    lpx = lock_bg.load()
    c_seam = pal[49] if dark_mode else pal[50]
    c_dark = pal[50] if dark_mode else pal[51]
    c_mid  = pal[51] if dark_mode else pal[52]
    c_lit  = pal[52] if dark_mode else pal[53]
    c_hi   = pal[53] if dark_mode else pal[54]
    for y in range(y0, y1):
        row_m = y & 7
        plank_row = y >> 3
        joint_x = (plank_row * 24) & 31
        for x in range(x0, x1):
            if row_m == 0:
                c = c_seam
            elif row_m == 1:
                c = c_hi
            elif row_m == 7:
                c = c_dark
            else:
                c = c_lit if ((x + plank_row * 7) & 15) < 11 else c_mid
            if ((x - joint_x) & 31) == 0 and row_m > 0:
                c = c_seam
            elif ((x - joint_x) & 31) == 1 and row_m in (2, 5):
                c = pal[63] if not dark_mode else c_dark  # Brass plank nail
            px[x, y] = c
            lpx[x, y] = 4  # Bank 3


def _mark_ortho_coll(coll_img, x0, y0, x1, y1, val):
    """Mark an orthogonal pixel rectangle on the 64x64 (8px/tile) collision grid."""
    cd = ImageDraw.Draw(coll_img)
    cd.rectangle([max(0, x0 // 8), max(0, y0 // 8), min(63, (x1 - 1) // 8), min(63, (y1 - 1) // 8)], fill=val)


def _draw_ortho_barrel_crate(d, dl_bg, coll, x, y, pal, with_crate=True):
    """Crisp orthogonal 3/4 overhead rum barrel (+ optional cargo crate)."""
    # Grounded shadow
    d.ellipse([x - 10, y + 6, x + 12, y + 14], fill=pal[113])
    # Wooden barrel
    d.ellipse([x - 9, y - 10, x + 7, y + 10], fill=pal[119], outline=pal[113])
    d.ellipse([x - 8, y - 10, x + 6, y - 3], fill=pal[120], outline=pal[113])
    d.line([(x - 8, y), (x + 6, y)], fill=pal[121], width=2)
    d.line([(x - 8, y + 5), (x + 6, y + 5)], fill=pal[121], width=1)
    if with_crate:
        d.rectangle([x + 6, y - 8, x + 22, y + 10], fill=pal[120], outline=pal[113])
        d.rectangle([x + 6, y - 8, x + 22, y - 2], fill=pal[121], outline=pal[113])
        d.line([(x + 7, y - 1), (x + 21, y + 9)], fill=pal[119], width=1)
        d.line([(x + 21, y - 1), (x + 7, y + 9)], fill=pal[119], width=1)
        dl_bg.rectangle([x - 11, y - 12, x + 24, y + 15], fill=8)
        _mark_ortho_coll(coll, x - 8, y - 6, x + 22, y + 10, 255)
    else:
        dl_bg.rectangle([x - 11, y - 12, x + 10, y + 15], fill=8)
        _mark_ortho_coll(coll, x - 8, y - 6, x + 8, y + 10, 255)


def _draw_ortho_lantern(d, dl_bg, x, y, pal):
    """Warm glowing wall lantern (animated Bank 5 slots 91..94)."""
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=pal[91])
    d.rectangle([x - 5, y - 6, x + 5, y + 6], fill=pal[92], outline=pal[81])
    d.rectangle([x - 3, y - 4, x + 3, y + 4], fill=pal[94])
    d.rectangle([x - 6, y - 8, x + 6, y - 6], fill=pal[81])
    dl_bg.rectangle([x - 10, y - 10, x + 10, y + 10], fill=6)


def _draw_ortho_stairs(d, dl_bg, x, y, pal, going_up=True):
    """Crisp orthogonal wooden ship staircase with handrails."""
    d.rectangle([x, y, x + 32, y + 32], fill=pal[50], outline=pal[49])
    for s in range(5):
        sy = y + s * 6
        c_step = pal[53] if (s % 2 == 0) else pal[52]
        d.rectangle([x + 3, sy + 1, x + 29, sy + 6], fill=c_step, outline=pal[49])
        d.line([(x + 4, sy + 2), (x + 28, sy + 2)], fill=pal[54])
    # Side timber rails
    d.rectangle([x, y, x + 3, y + 32], fill=pal[54], outline=pal[49])
    d.rectangle([x + 29, y, x + 32, y + 32], fill=pal[54], outline=pal[49])
    if going_up:
        # Bright sunlit hatch glow at top of stairs
        d.rectangle([x + 4, y + 1, x + 28, y + 5], fill=pal[63])
    dl_bg.rectangle([x, y, x + 32, y + 32], fill=4)


def build_iso_alvida_hold(_legacy_pal=None):
    """Room 1: Orthogonal 2.5D Cargo Hold Basement (512x512, 4bpp, ZERO water)."""
    pal = make_mana_island_palette("baratie")
    W, H = 512, 512
    img = Image.new("RGB", (W, H), pal[49])
    lock_bg = Image.new("L", (W, H), 4)
    d = ImageDraw.Draw(img)
    dl_bg = ImageDraw.Draw(lock_bg)
    coll = Image.new("L", (64, 64), 255)

    # Room bounds: x=112..400, y=136..368 (world coords: x=-144..144, y=-120..112)
    rx0, ry0, rx1, ry1 = 112, 136, 400, 368
    # North bulkhead timber wall (3/4 overhead height = 40px: y=136..176)
    d.rectangle([rx0 - 12, ry0 - 12, rx1 + 12, ry1 + 12], fill=pal[50], outline=pal[49])
    d.rectangle([rx0, ry0, rx1, ry0 + 40], fill=pal[51], outline=pal[49])
    for wy in range(ry0 + 8, ry0 + 40, 8):
        d.line([(rx0, wy), (rx1, wy)], fill=pal[49], width=1)
    # Structural vertical ship hull ribs along north wall
    for bx in range(rx0 + 24, rx1 - 16, 48):
        d.rectangle([bx - 5, ry0, bx + 5, ry0 + 40], fill=pal[52], outline=pal[49])
        d.line([(bx - 3, ry0 + 1), (bx - 3, ry0 + 39)], fill=pal[53])
    # Top wainscoting trim
    d.rectangle([rx0 - 8, ry0 - 8, rx1 + 8, ry0 + 4], fill=pal[53], outline=pal[49])

    # Walkable oak cargo hold floor
    _paint_ortho_planks(img, lock_bg, rx0, ry0 + 40, rx1, ry1, pal, dark_mode=True)
    # Subtle wall drop shadow onto floor
    d.rectangle([rx0, ry0 + 40, rx1, ry0 + 46], fill=pal[49])
    _mark_ortho_coll(coll, rx0 + 8, ry0 + 48, rx1 - 8, ry1 - 8, 0)

    # Stairs UP to Crew Quarters (NE corner: x=352..384, y=176..208 -> world x=96..128, y=-80..-48)
    _draw_ortho_stairs(d, dl_bg, 352, 176, pal, going_up=True)

    # Stacked Cargo Barrels & Crates (Luffy pops out of the NW barrel cluster!)
    _draw_ortho_barrel_crate(d, dl_bg, coll, 136, 198, pal, with_crate=True)
    _draw_ortho_barrel_crate(d, dl_bg, coll, 136, 336, pal, with_crate=True)
    _draw_ortho_barrel_crate(d, dl_bg, coll, 360, 336, pal, with_crate=True)
    _draw_ortho_barrel_crate(d, dl_bg, coll, 248, 194, pal, with_crate=False)

    # Warm Hanging Basement Lanterns
    _draw_ortho_lantern(d, dl_bg, 184, 156, pal)
    _draw_ortho_lantern(d, dl_bg, 280, 156, pal)
    _draw_ortho_lantern(d, dl_bg, 368, 156, pal)

    save_bg_4bpp_multibank("bg_alvida_hold", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=490)
    rows = pack_coll_64(coll)
    verify_bfs_walkability("Alvida Hold", rows, 64, -72, 0, [
        ("Barrel Spawn", -72, 0),
        ("Hold Center", 0, 16),
        ("Stairs Up", 104, -56),
    ])
    return rows


def build_iso_alvida_galley(_legacy_pal=None):
    """Room 2: Orthogonal 2.5D Crew Quarters & Galley Mid-Deck (512x512, 4bpp, ZERO water)."""
    pal = make_mana_island_palette("baratie")
    W, H = 512, 512
    img = Image.new("RGB", (W, H), pal[49])
    lock_bg = Image.new("L", (W, H), 4)
    d = ImageDraw.Draw(img)
    dl_bg = ImageDraw.Draw(lock_bg)
    coll = Image.new("L", (64, 64), 255)

    # Larger mid-deck cabin: x=64..448, y=112..392 (world coords: x=-192..192, y=-144..136)
    rx0, ry0, rx1, ry1 = 64, 112, 448, 392
    d.rectangle([rx0 - 12, ry0 - 12, rx1 + 12, ry1 + 12], fill=pal[50], outline=pal[49])
    d.rectangle([rx0, ry0, rx1, ry0 + 40], fill=pal[51], outline=pal[49])
    for wy in range(ry0 + 8, ry0 + 40, 8):
        d.line([(rx0, wy), (rx1, wy)], fill=pal[49], width=1)
    for bx in range(rx0 + 32, rx1 - 16, 64):
        d.rectangle([bx - 5, ry0, bx + 5, ry0 + 40], fill=pal[52], outline=pal[49])
    d.rectangle([rx0 - 8, ry0 - 8, rx1 + 8, ry0 + 4], fill=pal[53], outline=pal[49])

    # Brass porthole windows on north bulkhead wall
    for px_w in (160, 256, 352):
        d.ellipse([px_w - 10, ry0 + 10, px_w + 10, ry0 + 30], fill=pal[63], outline=pal[49])
        d.ellipse([px_w - 7, ry0 + 13, px_w + 7, ry0 + 27], fill=pal[56], outline=pal[49])
        d.point([(px_w - 3, ry0 + 17), (px_w - 2, ry0 + 17)], fill=pal[62])

    _paint_ortho_planks(img, lock_bg, rx0, ry0 + 40, rx1, ry1, pal, dark_mode=False)
    d.rectangle([rx0, ry0 + 40, rx1, ry0 + 46], fill=pal[50])
    _mark_ortho_coll(coll, rx0 + 8, ry0 + 48, rx1 - 8, ry1 - 8, 0)

    # Ornate Crimson & Gold Pirate Carpet Runner down the central hallway!
    d.rectangle([104, 248, 408, 296], fill=pal[115], outline=pal[113])
    d.rectangle([108, 252, 404, 292], fill=pal[114], outline=pal[121])
    d.line([(112, 272), (400, 272)], fill=pal[121], width=2)
    dl_bg.rectangle([104, 248, 408, 296], fill=8)

    # Wooden Crew Mess Tables (left-top & right-bottom)
    for (tx, ty) in [(168, 192), (312, 320)]:
        d.rectangle([tx, ty + 16, tx + 48, ty + 24], fill=pal[50])  # Table shadow
        d.rectangle([tx, ty, tx + 48, ty + 20], fill=pal[53], outline=pal[49])
        d.rectangle([tx + 2, ty + 2, tx + 46, ty + 14], fill=pal[54])
        # Mugs on table
        d.rectangle([tx + 10, ty + 5, tx + 15, ty + 11], fill=pal[63], outline=pal[49])
        d.rectangle([tx + 34, ty + 6, tx + 39, ty + 12], fill=pal[63], outline=pal[49])
        _mark_ortho_coll(coll, tx, ty, tx + 48, ty + 20, 255)

    # Supply Barrels & Crates
    _draw_ortho_barrel_crate(d, dl_bg, coll, 92, 184, pal, with_crate=True)
    _draw_ortho_barrel_crate(d, dl_bg, coll, 396, 184, pal, with_crate=False)
    _draw_ortho_barrel_crate(d, dl_bg, coll, 168, 352, pal, with_crate=True)

    # Stairs DOWN to Hold (SW: x=80..112, y=344..376) & Stairs UP to Main Deck (NE: x=400..432, y=156..188)
    _draw_ortho_stairs(d, dl_bg, 80, 344, pal, going_up=False)
    _draw_ortho_stairs(d, dl_bg, 400, 156, pal, going_up=True)

    # Wall Lanterns
    _draw_ortho_lantern(d, dl_bg, 120, 132, pal)
    _draw_ortho_lantern(d, dl_bg, 256, 132, pal)
    _draw_ortho_lantern(d, dl_bg, 392, 132, pal)

    save_bg_4bpp_multibank("bg_alvida_galley", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=490)
    rows = pack_coll_64(coll)
    verify_bfs_walkability("Alvida Galley", rows, 64, -144, 96, [
        ("Hold Stairs", -144, 96),
        ("Galley Center", 0, 16),
        ("Deck Stairs", 152, -72),
    ])
    return rows


def build_iso_alvida_deck(_legacy_pal=None):
    """Room 3: Outdoor ISOMETRIC 2.5D Upper Pirate Ship Deck (512x512 Dual-Layer 4bpp!).
    Matches outdoor islands & Baratie: animated turquoise ocean around the hull, angled
    teak deck planking, mahogany & crimson pirate hull trim, iron cannons, hatch & mast."""
    pal = make_mana_island_palette("baratie")
    W, H = 512, 512
    ox, oy = 256, 88
    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)   # Default ocean = Bank 1 (animated!)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    # Isometric ship hull footprint: u in 4..16 (bow-to-stern), v in 5..13 (port-to-starboard)
    deck = set()
    for u in range(4, 17):
        for v in range(5, 14):
            # Taper bow (u=4) & stern (u=16) cleanly like a pirate galleon
            if u == 4 and v in (5, 13): continue
            if u == 16 and v in (5, 13): continue
            deck.add((u, v))
    sorted_deck = sorted(deck, key=lambda p: (p[0] + p[1], p[0]))

    # Multi-stripe mahogany & crimson pirate hull sides dropping into animated turquoise surf!
    for (u, v) in sorted_deck:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in deck:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 16), (cx - 16, cy + 8)], fill=pal[31], outline=pal[25])
            d.polygon([(cx - 16, cy + 8), (cx, cy + 16), (cx, cy + 24), (cx - 16, cy + 16)], fill=pal[26], outline=pal[25])
            d.polygon([(cx - 16, cy + 16), (cx, cy + 24), (cx, cy + 34), (cx - 16, cy + 26)], fill=pal[30], outline=pal[25])
            d.line([(cx - 16, cy + 26), (cx, cy + 34)], fill=pal[24], width=2)
        if (u + 1, v) not in deck:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 8), (cx, cy + 16)], fill=pal[31], outline=pal[25])
            d.polygon([(cx, cy + 16), (cx + 16, cy + 8), (cx + 16, cy + 16), (cx, cy + 24)], fill=pal[26], outline=pal[25])
            d.polygon([(cx, cy + 24), (cx + 16, cy + 16), (cx + 16, cy + 26), (cx, cy + 34)], fill=pal[29], outline=pal[25])
            d.line([(cx, cy + 34), (cx + 16, cy + 26)], fill=pal[23], width=2)

    # Paint sunlit isometric teak deck planking (Bank 3)
    cell_kinds = {}
    for (u, v) in sorted_deck:
        cx, cy = iso_to_px(u, v, ox, oy)
        cell_kinds[(u, v)] = "plank"
        is_edge = any((u + du, v + dv) not in deck for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if not is_edge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "baratie")

    # Carved wooden gunwale rail posts along NW & NE deck edges (visual depth)
    for u in range(5, 16, 2):
        rx, ry = iso_to_px(u, 5, ox, oy)
        d.rectangle([rx - 2, ry - 12, rx + 2, ry - 2], fill=pal[51], outline=pal[49])
        d.rectangle([rx - 1, ry - 12, rx + 1, ry - 10], fill=pal[54])
    for v in range(6, 13, 2):
        rx, ry = iso_to_px(4, v, ox, oy)
        d.rectangle([rx - 2, ry - 12, rx + 2, ry - 2], fill=pal[51], outline=pal[49])

    # Central Recessed Isometric Cargo Hatch Grate (walkable visual centerpiece at u=9..11, v=8..10!)
    hn = iso_to_px(9, 8, ox, oy); he = iso_to_px(11, 8, ox, oy)
    hs = iso_to_px(11, 10, ox, oy); hw = iso_to_px(9, 10, ox, oy)
    d.polygon([hn, he, hs, hw], fill=pal[50], outline=pal[49])
    for k in range(1, 4):
        t = k / 4.0
        p0 = (int(hn[0] + (he[0] - hn[0]) * t), int(hn[1] + (he[1] - hn[1]) * t))
        p1 = (int(hw[0] + (hs[0] - hw[0]) * t), int(hw[1] + (hs[1] - hw[1]) * t))
        d.line([p0, p1], fill=pal[52], width=1)
        q0 = (int(hn[0] + (hw[0] - hn[0]) * t), int(hn[1] + (hw[1] - hn[1]) * t))
        q1 = (int(he[0] + (hs[0] - he[0]) * t), int(he[1] + (hs[1] - he[1]) * t))
        d.line([q0, q1], fill=pal[51], width=1)

    # Coiled deck ropes & warm rail lanterns
    for (ru, rv) in [(7, 7), (13, 7), (7, 11), (13, 11)]:
        rx, ry = iso_to_px(ru, rv, ox, oy)
        d.ellipse([rx - 7, ry - 4, rx + 7, ry + 4], fill=pal[121], outline=pal[113])
        d.ellipse([rx - 4, ry - 2, rx + 4, ry + 2], fill=pal[120], outline=pal[113])
        dl_bg.ellipse([rx - 8, ry - 5, rx + 8, ry + 5], fill=8)

    # Northern Main Mast at (u=10, v=5.5) -> keeps central battle arena 100% open!
    mx, my = iso_to_px(10, 5.5, ox, oy)
    d.ellipse([mx - 10, my - 3, mx + 10, my + 6], fill=pal[50])
    d.rectangle([mx - 6, my - 12, mx + 6, my + 3], fill=pal[51], outline=pal[49])
    cd.rectangle([mx - 8, my - 8, mx + 8, my + 4], fill=255)
    # Walk-behind Mast & Alvida Pirate Heart-Skull Sail on Priority 1 FG layer
    dfg.rectangle([mx - 6, my - 72, mx + 6, my - 10], fill=pal[52], outline=pal[49])
    dfg.polygon([(mx - 42, my - 56), (mx + 42, my - 40), (mx + 42, my - 14), (mx - 42, my - 30)],
                fill=pal[118], outline=pal[113])
    dfg.line([(mx - 10, my - 42), (mx + 10, my - 26)], fill=pal[113], width=2)
    dfg.line([(mx + 10, my - 42), (mx - 10, my - 26)], fill=pal[113], width=2)
    dfg.ellipse([mx - 6, my - 40, mx + 6, my - 28], fill=pal[118], outline=pal[113])
    dfg.rectangle([mx - 2, my - 41, mx + 2, my - 37], fill=pal[115])
    dl_fg.rectangle([mx - 44, my - 74, mx + 44, my - 8], fill=8)

    save_bg_4bpp_multibank("bg_alvida_deck", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=490)
    save_bg_4bpp_multibank("bg_alvida_deck_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=260)
    coll_64 = downsample_solid_mask(solid_px, 64, 64, threshold=10)
    rows = pack_coll_64(coll_64)
    verify_bfs_walkability("Alvida Deck ISO", rows, 64, -48, -12, [
        ("Luffy Start", -48, -12),
        ("Coby Spot", 16, -24),
        ("Alvida Spot", 56, -24),
        ("Center Deck", 16, -8),
    ])
    return rows




def _paint_ortho_marine_tiles(img, lock_bg, x0, y0, x1, y1, pal):
    """Fill an orthogonal rectangle with crisp Marine marble/limestone floor tiles (Bank 4)."""
    px = img.load()
    lpx = lock_bg.load()
    for y in range(y0, y1):
        rm = y & 15
        for x in range(x0, x1):
            cm = x & 15
            if rm == 0 or cm == 0:
                c = pal[66]
            elif rm == 1 or cm == 1:
                c = pal[69]
            elif rm == 15 or cm == 15:
                c = pal[67]
            else:
                c = pal[68]
            px[x, y] = c
            lpx[x, y] = 5  # Bank 4


def build_iso_marine_floor(_legacy_pal=None):
    """Marine Tower Floors 1 & 2: Orthogonal 2.5D Barracks / Armory (512x512, 4bpp)."""
    pal = make_mana_island_palette("shells")
    W, H = 512, 512
    img = Image.new("RGB", (W, H), pal[49])
    lock_bg = Image.new("L", (W, H), 4)
    d = ImageDraw.Draw(img)
    dl_bg = ImageDraw.Draw(lock_bg)
    coll = Image.new("L", (64, 64), 255)

    rx0, ry0, rx1, ry1 = 96, 128, 416, 376
    d.rectangle([rx0 - 12, ry0 - 12, rx1 + 12, ry1 + 12], fill=pal[55], outline=pal[49])
    d.rectangle([rx0, ry0, rx1, ry0 + 40], fill=pal[67], outline=pal[65])
    # Iconic Marine blue stripe along upper limestone wall
    d.rectangle([rx0, ry0 + 10, rx1, ry0 + 18], fill=pal[56], outline=pal[49])
    for bx in range(rx0 + 32, rx1 - 16, 64):
        d.rectangle([bx - 5, ry0, bx + 5, ry0 + 40], fill=pal[68], outline=pal[65])
    d.rectangle([rx0 - 8, ry0 - 8, rx1 + 8, ry0 + 4], fill=pal[57], outline=pal[49])

    _paint_ortho_marine_tiles(img, lock_bg, rx0, ry0 + 40, rx1, ry1, pal)
    d.rectangle([rx0, ry0 + 40, rx1, ry0 + 46], fill=pal[66])
    _mark_ortho_coll(coll, rx0 + 8, ry0 + 48, rx1 - 8, ry1 - 8, 0)

    # Marine Blue & Gold Carpet Runner
    d.rectangle([128, 248, 384, 296], fill=pal[56], outline=pal[49])
    d.rectangle([132, 252, 380, 292], fill=pal[57], outline=pal[63])
    dl_bg.rectangle([128, 248, 384, 296], fill=4)

    # Supply crates & weapon racks
    _draw_ortho_barrel_crate(d, dl_bg, coll, 124, 192, pal, with_crate=True)
    _draw_ortho_barrel_crate(d, dl_bg, coll, 368, 336, pal, with_crate=True)

    # Stairs UP (NE: x=368..400, y=172..204)
    _draw_ortho_stairs(d, dl_bg, 368, 172, pal, going_up=True)

    # Wall Lanterns
    _draw_ortho_lantern(d, dl_bg, 160, 148, pal)
    _draw_ortho_lantern(d, dl_bg, 256, 148, pal)
    _draw_ortho_lantern(d, dl_bg, 352, 148, pal)

    save_bg_4bpp_multibank("bg_marine_floor", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=490)
    rows = pack_coll_64(coll)
    verify_bfs_walkability("Marine Floor", rows, 64, -104, 80, [
        ("Start", -104, 80),
        ("Center", 0, 16),
        ("Stairs Up", 120, -64),
    ])
    return rows


def build_iso_morgan_chamber(_legacy_pal=None):
    """Marine Tower Floor 3: Captain Morgan's Peak Chamber (512x512, 4bpp)."""
    pal = make_mana_island_palette("shells")
    W, H = 512, 512
    img = Image.new("RGB", (W, H), pal[49])
    lock_bg = Image.new("L", (W, H), 4)
    d = ImageDraw.Draw(img)
    dl_bg = ImageDraw.Draw(lock_bg)
    coll = Image.new("L", (64, 64), 255)

    rx0, ry0, rx1, ry1 = 104, 128, 408, 376
    d.rectangle([rx0 - 12, ry0 - 12, rx1 + 12, ry1 + 12], fill=pal[55], outline=pal[49])
    d.rectangle([rx0, ry0, rx1, ry0 + 44], fill=pal[68], outline=pal[65])
    d.rectangle([rx0, ry0 + 10, rx1, ry0 + 18], fill=pal[56], outline=pal[49])
    # Tall arched tower-peak balcony window on North wall (looking out to East Blue sky!)
    d.rectangle([216, ry0 + 4, 296, ry0 + 40], fill=pal[20], outline=pal[49])
    d.rectangle([222, ry0 + 8, 290, ry0 + 36], fill=pal[21])
    d.line([(256, ry0 + 4), (256, ry0 + 40)], fill=pal[49], width=2)
    dl_bg.rectangle([214, ry0 + 2, 298, ry0 + 42], fill=2)

    _paint_ortho_marine_tiles(img, lock_bg, rx0, ry0 + 44, rx1, ry1, pal)
    d.rectangle([rx0, ry0 + 44, rx1, ry0 + 50], fill=pal[66])
    _mark_ortho_coll(coll, rx0 + 8, ry0 + 52, rx1 - 8, ry1 - 8, 0)

    # Grand Crimson & Gold Captain's Carpet
    d.rectangle([168, 200, 344, 340], fill=pal[115], outline=pal[113])
    d.rectangle([174, 206, 338, 334], fill=pal[114], outline=pal[121])
    dl_bg.rectangle([168, 200, 344, 340], fill=8)

    # Morgan's Heavy Oak Desk (North-Center)
    d.rectangle([216, 184, 296, 208], fill=pal[51], outline=pal[49])
    d.rectangle([220, 186, 292, 202], fill=pal[53], outline=pal[49])
    _mark_ortho_coll(coll, 216, 184, 296, 208, 255)

    # Wall Lanterns
    _draw_ortho_lantern(d, dl_bg, 148, 148, pal)
    _draw_ortho_lantern(d, dl_bg, 364, 148, pal)

    save_bg_4bpp_multibank("bg_morgan_chamber", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=490)
    rows = pack_coll_64(coll)
    verify_bfs_walkability("Morgan Chamber", rows, 64, 0, 88, [
        ("Entry", 0, 88),
        ("Center", 0, 16),
    ])
    return rows




def process_laboon_whale():
    """64x64 x 2f Laboon the Island Whale:
    - If raw_png/laboon.png exists (5x6 sheet), slices Row 0 Col 0 (front-facing scarred Laboon)
      for Frame 0, and overlays Luffy's Straw Hat Jolly Roger onto Laboon's forehead for Frame 1!
    - Otherwise draws a crisp cel-shaded 64x64 fallback Laboon."""
    src_path = find_raw_file("laboon_whale", ["laboon", "whale"])
    if src_path is not None:
        raw = Image.open(src_path).convert("RGBA")
        rw, rh = raw.size
        rpx = raw.load()
        s_corners = [rpx[2, 2], rpx[rw - 3, 2], rpx[2, rh - 3], rpx[rw - 3, rh - 3]]
        sheet_bg = (
            sorted(c[0] for c in s_corners)[1],
            sorted(c[1] for c in s_corners)[1],
            sorted(c[2] for c in s_corners)[1],
        )

        # Slice Row 0 Col 0 from the 5x6 custom Laboon sheet (front-facing iconic scarred head!)
        row_bands = _detect_sprite_bands(raw, 5, axis=0, tol=36)
        col_bands = _detect_sprite_bands(raw, 6, axis=1, tol=36)
        y0, y1 = row_bands[0]
        x0, x1 = col_bands[0]
        x0 = max(0, x0 - 2); y0 = max(0, y0 - 2)
        x1 = min(rw, x1 + 2); y1 = min(rh, y1 + 2)
        cell0 = clean_cell_hq(raw.crop((x0, y0, x1, y1)), strip_floor_shadow=False, tol=36, sheet_bg_rgb=sheet_bg)

        f0 = downscale_cell_hq(cell0, 64, 64, anchor_bottom=True, max_h_px=58)
        f1 = f0.copy()

        # Paint Luffy's iconic Straw Hat Jolly Roger onto Laboon's forehead on Frame 1!
        d1 = ImageDraw.Draw(f1)
        ink = (32, 24, 48, 255)
        wht = (248, 248, 240, 255)
        hat_y = (248, 208, 64, 255)
        hat_r = (216, 48, 56, 255)
        # Crossbones
        d1.line([(21, 20), (43, 34)], fill=wht, width=3)
        d1.line([(43, 20), (21, 34)], fill=wht, width=3)
        # Skull
        d1.ellipse([26, 21, 38, 33], fill=wht, outline=ink)
        d1.ellipse([28, 25, 30, 27], fill=ink)
        d1.ellipse([34, 25, 36, 27], fill=ink)
        d1.line([(29, 30), (35, 30)], fill=ink, width=1)
        # Straw Hat + Red Ribbon
        d1.ellipse([25, 16, 39, 24], fill=hat_y, outline=ink)
        d1.line([(23, 22), (41, 22)], fill=hat_y, width=2)
        d1.line([(26, 21), (38, 21)], fill=hat_r, width=2)

        stacked = Image.new("RGBA", (64, 128), (0, 0, 0, 0))
        stacked.paste(f0, (0, 0))
        stacked.paste(f1, (0, 64))
        indices, palette = quantize_rgba_to_4bpp_hq(stacked, reserve_ink=True)
        write_bmp_4bpp(os.path.join(OUT_DIR, "laboon_whale.bmp"), indices, 64, 128, palette)
        with open(os.path.join(OUT_DIR, "laboon_whale.json"), "w", encoding="utf-8") as jf:
            json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)
        print(f"[OK]   Custom 5x6 Laboon {src_path} -> graphics/laboon_whale.bmp (64x64 x 2f)")
        return

    # Fallback placeholder if raw_png/laboon.png is missing
    stacked = make_placeholder_sheet(64, 64, 2, (80, 104, 136))
    indices, palette = quantize_rgba_to_4bpp_hq(stacked, reserve_ink=True)
    write_bmp_4bpp(os.path.join(OUT_DIR, "laboon_whale.bmp"), indices, 64, 128, palette)
    with open(os.path.join(OUT_DIR, "laboon_whale.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, jf, indent=4)
    print("[WARN] Missing raw_png/laboon.png -> placeholder graphics/laboon_whale.bmp")


def build_reverse_mountain_canal():
    """Vertical-scrolling 256x512 4bpp Reverse Mountain Canal BG:
    - Towering crimson Red Line cliff walls on left (x=0..48) & right (x=208..255)
    - Rushing bright azure-to-foam current down the center (x=48..208)
    - Seamlessly tileable vertically (64px repeat period) for blazing 60fps uphill/downhill scroll!"""
    pal = [
        TRANS_KEY,       # 0  transparent
        (48, 24, 32),    # 1  deep Red Line crevice ink
        (112, 40, 40),   # 2  Red Line shaded cliff base
        (160, 56, 48),   # 3  Red Line crimson rock mid
        (200, 80, 56),   # 4  Red Line sunlit terracotta ridge
        (232, 128, 88),  # 5  Red Line warm highlight ledge
        (16, 64, 136),   # 6  deep canal current trough
        (24, 96, 176),   # 7  mid canal rushing blue
        (40, 136, 208),  # 8  bright azure current body
        (72, 176, 232),  # 9  fast turquoise flow streak
        (144, 216, 248), # 10 frothy aqua spray streak
        (224, 248, 248), # 11 whitewater foam rib
        (248, 248, 240), # 12 crisp white crest highlight
        (80, 48, 56),    # 13 cliffside wet shadow edge
        (56, 112, 168),  # 14 shaded canal wall edge
        (248, 216, 128), # 15 warm sunlight rock glint
    ]
    W, H = 256, 512
    img = Image.new("RGB", (W, H), pal[8])
    d = ImageDraw.Draw(img)

    # 1. Rushing Center Canal Current (x=44..212, 64px vertical repeat period)
    d.rectangle([44, 0, 212, H - 1], fill=pal[8])
    # Deeper edges next to the Red Line walls
    d.rectangle([44, 0, 58, H - 1], fill=pal[7])
    d.rectangle([198, 0, 212, H - 1], fill=pal[7])
    d.rectangle([44, 0, 50, H - 1], fill=pal[6])
    d.rectangle([206, 0, 212, H - 1], fill=pal[6])

    for y0 in range(0, H, 64):
        # Vertical rushing current bands & whitewater foam ribbons
        for sx, sw, y_off, sh, c_i in [
            (66,  6,  4, 26, 9),  (84,  4, 20, 30, 10), (104, 8,  8, 34, 9),
            (124, 8,  0, 28, 11), (126, 4,  4, 20, 12), (146, 6, 24, 30, 9),
            (166, 5, 10, 28, 10), (184, 6, 32, 24, 9),
            (74,  4, 38, 20, 7),  (112, 5, 42, 18, 7),  (156, 5,  4, 18, 7),
            (136, 4, 36, 22, 10), (96,  4, 46, 16, 11), (172, 4, 42, 18, 11),
        ]:
            yy0 = y0 + y_off
            yy1 = min(H - 1, yy0 + sh)
            d.rectangle([sx, yy0, sx + sw, yy1], fill=pal[c_i])
        # Wall-side churning whitewater surf foam
        for sy in range(0, 64, 8):
            wob = 3 if ((sy // 8) & 1) else 0
            d.rectangle([48, y0 + sy, 54 + wob, y0 + sy + 5], fill=pal[11])
            d.rectangle([49, y0 + sy + 1, 52 + wob, y0 + sy + 3], fill=pal[12])
            d.rectangle([202 - wob, y0 + sy, 208, y0 + sy + 5], fill=pal[11])
            d.rectangle([204 - wob, y0 + sy + 1, 207, y0 + sy + 3], fill=pal[12])

    # 2. Towering Crimson Red Line Cliff Walls (Left x=0..48, Right x=208..255, 64px vertical repeat)
    d.rectangle([0, 0, 48, H - 1], fill=pal[3])
    d.rectangle([208, 0, 255, H - 1], fill=pal[3])
    d.rectangle([0, 0, 22, H - 1], fill=pal[4])
    d.rectangle([234, 0, 255, H - 1], fill=pal[2])
    for y0 in range(0, H, 64):
        # Craggy stratified Red Line ledges (left wall)
        d.polygon([(36, y0), (48, y0 + 12), (44, y0 + 32), (49, y0 + 48), (42, y0 + 63), (30, y0 + 63)], fill=pal[2], outline=pal[1])
        d.line([(48, y0 + 12), (44, y0 + 32), (49, y0 + 48)], fill=pal[1], width=2)
        d.line([(20, y0 + 8), (38, y0 + 14)], fill=pal[5], width=2)
        d.line([(10, y0 + 34), (36, y0 + 40)], fill=pal[5], width=2)
        d.line([(4, y0 + 20), (26, y0 + 24)], fill=pal[2], width=2)
        d.line([(6, y0 + 50), (32, y0 + 54)], fill=pal[1], width=2)
        d.point([(24, y0 + 8), (18, y0 + 34)], fill=pal[15])
        # Craggy stratified Red Line ledges (right wall)
        d.polygon([(220, y0), (208, y0 + 16), (212, y0 + 36), (207, y0 + 52), (214, y0 + 63), (226, y0 + 63)], fill=pal[4], outline=pal[1])
        d.line([(208, y0 + 16), (212, y0 + 36), (207, y0 + 52)], fill=pal[1], width=2)
        d.line([(216, y0 + 12), (238, y0 + 6)], fill=pal[5], width=2)
        d.line([(218, y0 + 42), (244, y0 + 36)], fill=pal[5], width=2)
        d.line([(226, y0 + 24), (252, y0 + 20)], fill=pal[1], width=2)
        d.line([(224, y0 + 54), (250, y0 + 50)], fill=pal[1], width=2)

    save_bg_4bpp_ui("bg_reverse_canal", img, pal)


def build_alvida_deck_2d():
    """Dedicated 2D Side-View Miss Love Duck Ship Deck Overlay (256x256, 4bpp transparent!).
    Renders on BG1 over bg_sailing_sky (BG3) + bg_sailing_sea (BG2) so Luffy, Coby, and
    Alvida stand SOLIDLY on the wooden ship deck during the Phase 2 2D Showdown & Finisher!"""
    pal = [
        TRANS_KEY,       # 0 transparent (sky & ocean show through above the railing!)
        (40, 24, 32),    # 1 deep mahogany ink outline
        (80, 48, 32),    # 2 dark timber shadow / rail underside
        (120, 72, 40),   # 3 weathered mahogany railing / shaded deck
        (160, 104, 56),  # 4 mid warm oak deck plank
        (200, 144, 80),  # 5 sunlit teak deck plank
        (232, 184, 112), # 6 bright sunlit plank rim / rail top
        (144, 40, 56),   # 7 Alvida crimson/magenta trim dark
        (208, 72, 96),   # 8 Alvida pink-crimson hull trim
        (248, 168, 184), # 9 Alvida soft pink accent
        (216, 176, 64),  # 10 brass nail / rope gold
        (248, 232, 144), # 11 brass specular gleam
        (240, 232, 216), # 12 furled sailcloth cream
        (168, 160, 152), # 13 sailcloth shadow
        (56, 48, 64),    # 14 iron rigging / cannon barrel
        (96, 88, 104),   # 15 iron highlight
    ]
    img = Image.new("RGB", (256, 256), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Background mast & rigging on right-center (y=48..146)
    d.rectangle([160, 48, 172, 148], fill=pal[3], outline=pal[1])
    d.line([(163, 49), (163, 147)], fill=pal[5], width=2)
    # Rigging shrouds angling down to gunwale
    d.line([(160, 62), (124, 138)], fill=pal[14], width=1)
    d.line([(172, 62), (208, 138)], fill=pal[14], width=1)
    for ry in range(74, 136, 10):
        lx_r = 160 - int((ry - 62) * 36 / 76)
        rx_r = 172 + int((ry - 62) * 36 / 76)
        d.line([(lx_r, ry), (160, ry)], fill=pal[14])
        d.line([(172, ry), (rx_r, ry)], fill=pal[14])

    # Carved Mahogany & Pink-Crimson Gunwale Railing across full width (y=134..152)
    d.rectangle([0, 134, 255, 139], fill=pal[5], outline=pal[1])
    d.line([(0, 135), (255, 135)], fill=pal[6])
    d.rectangle([0, 139, 255, 151], fill=pal[3], outline=pal[1])
    d.rectangle([0, 142, 255, 147], fill=pal[8], outline=pal[7])
    for px_p in range(12, 256, 32):
        d.rectangle([px_p, 136, px_p + 6, 152], fill=pal[4], outline=pal[1])
        d.line([(px_p + 1, 137), (px_p + 1, 151)], fill=pal[6])
        d.point([(px_p + 3, 144)], fill=pal[10])

    # Solid Sunlit Perspective Wooden Ship Deck Floor (y=152..207 -> characters stand solidly here!)
    d.rectangle([0, 152, 255, 224], fill=pal[5])
    d.rectangle([0, 152, 255, 155], fill=pal[2])  # Subtle rail drop shadow onto deck
    for py_d in range(156, 224, 8):
        d.line([(0, py_d), (255, py_d)], fill=pal[2], width=1)
        d.line([(0, py_d + 1), (255, py_d + 1)], fill=pal[6], width=1)
        d.line([(0, py_d + 7), (255, py_d + 7)], fill=pal[4], width=1)
        # Staggered vertical plank seams & brass nails
        off = ((py_d // 8) * 18) & 31
        for px_d in range(off, 256, 32):
            d.line([(px_d, py_d + 1), (px_d, py_d + 7)], fill=pal[2])
            d.point([(px_d + 2, py_d + 3), (px_d + 2, py_d + 5)], fill=pal[10])

    # Coiled rope near far-left edge
    d.ellipse([14, 154, 34, 162], fill=pal[10], outline=pal[1])
    d.ellipse([18, 156, 30, 160], fill=pal[11], outline=pal[1])

    save_bg_4bpp_ui("bg_alvida_deck_2d", img, pal)


def generate_barrel_prop_sheet():
    """Crisp Cel-Shaded 32x32 4bpp Wooden Pirate Barrel Sprite (2 frames: Intact & Bursting Shards!)."""
    pal = [
        TRANS_KEY,       # 0 transparent
        (32, 24, 48),    # 1 Sword of Mana deep plum-indigo ink
        (80, 40, 32),    # 2 dark oak stave shadow
        (120, 64, 40),   # 3 shaded chestnut oak
        (168, 104, 56),  # 4 mid warm oak stave
        (208, 144, 80),  # 5 sunlit honey oak stave
        (240, 192, 120), # 6 bright top-rim oak highlight
        (56, 64, 88),    # 7 iron hoop shadow
        (96, 112, 136),  # 8 iron hoop mid
        (160, 176, 200), # 9 iron hoop sunlit glint
        (232, 240, 248), # 10 iron rivet / specular gleam
        (248, 208, 72),  # 11 burst impact spark gold
        (248, 128, 48),  # 12 burst spark orange
        (248, 248, 224), # 13 burst flash white
        (64, 176, 216),  # 14 water splash tint (unused/safe)
        (168, 232, 240), # 15 foam highlight
    ]
    img = Image.new("RGB", (32, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Frame 0 (y=0..31): Round Cel-Shaded Wooden Pirate Rum Barrel!
    d.ellipse([5, 3, 26, 29], fill=pal[4], outline=pal[1], width=1)
    # Shaded right half & sunlit left half
    d.chord([5, 3, 26, 29], start=295, end=75, fill=pal[3])
    d.chord([6, 4, 24, 28], start=110, end=250, fill=pal[5])
    # Top oval lid
    d.ellipse([7, 3, 24, 10], fill=pal[5], outline=pal[1])
    d.arc([8, 4, 23, 9], start=180, end=360, fill=pal[6])
    # Vertical oak stave seams
    for sx in (11, 16, 21):
        d.line([(sx, 10), (sx, 28)], fill=pal[2], width=1)
    d.line([(12, 10), (12, 27)], fill=pal[6], width=1)
    # Twin riveted iron hoops
    for hy in (12, 22):
        d.rectangle([5, hy, 26, hy + 3], fill=pal[8], outline=pal[1])
        d.line([(6, hy + 1), (15, hy + 1)], fill=pal[9])
        d.line([(18, hy + 2), (25, hy + 2)], fill=pal[7])
        d.point([(8, hy + 1), (16, hy + 1), (23, hy + 1)], fill=pal[10])

    # Frame 1 (y=32..63): Bursting Wooden Staves & Impact Sparks!
    yo = 32
    d.ellipse([8, yo + 8, 24, yo + 24], fill=pal[11], outline=pal[12])
    d.ellipse([11, yo + 11, 21, yo + 21], fill=pal[13])
    # Flying broken oak planks + iron hoop fragments
    planks = [
        [(3, yo + 4), (10, yo + 6), (8, yo + 13), (2, yo + 10)],
        [(22, yo + 3), (29, yo + 7), (26, yo + 13), (20, yo + 9)],
        [(2, yo + 20), (10, yo + 18), (11, yo + 26), (4, yo + 28)],
        [(21, yo + 19), (29, yo + 21), (27, yo + 28), (19, yo + 25)],
    ]
    for poly in planks:
        d.polygon(poly, fill=pal[5], outline=pal[1])
    d.line([(12, yo + 2), (20, yo + 4)], fill=pal[8], width=2)
    d.line([(11, yo + 28), (21, yo + 29)], fill=pal[8], width=2)

    c2i = {c: i for i, c in enumerate(pal)}
    px = img.load()
    indices = [c2i[px[x, y]] for y in range(64) for x in range(32)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "barrel_prop.bmp"), indices, 32, 64, pal)
    with open(os.path.join(OUT_DIR, "barrel_prop.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 32, "bpp_mode": "bpp_4"}, jf, indent=4)
    print("[OK]   Mana Barrel Prop graphics/barrel_prop.bmp (32x64, 2f)")


def make_mana_boss_arena_palette():
    """8-Bank (128-color) Sword of Mana 4bpp Palette for Captain Morgan's 153rd Marine Base Arena.
    Shared bit-for-bit by bg_shells (Prio 3) and bg_shells_fg (Prio 1) -> 8 BG palette banks.
    Bank 0 (0..15):   Sunlit compacted Marine sandstone courtyard, perimeter flags & cool violet shadows
    Bank 1 (16..31):  Outer fortress flagstones, manicured grass verge & wildflowers
    Bank 2 (32..47):  Sculpted Marine white limestone fortress walls, arches & lavender-slate shading
    Bank 3 (48..63):  Marine cerulean watchtower roof tiles, seagull banners & golden trim
    Bank 4 (64..79):  Weathered oak execution cross, timber dais, supply crates & iron bands
    Bank 5 (80..95):  Iron fortress wall braziers / lanterns (slots 91..94 = live animated embers!)
    Bank 6 (96..111): Shimmering East Blue harbor sea beyond the SE fortress balustrade
    Bank 7 (112..127): Trimmed Marine courtyard cypress hedges & sunlit dark-teal foliage
    """
    pal = []
    # Bank 0: Sandstone Courtyard & Violet-Ochre Cast Shadows
    pal.extend([
        TRANS_KEY,
        (72, 54, 72),    # 1 deep violet-slate shadow outline
        (114, 92, 98),   # 2 cool cast shadow dark (wall / cross shadow)
        (146, 124, 114), # 3 cool cast shadow mid
        (178, 156, 126), # 4 warm shaded sandstone
        (202, 178, 134), # 5 mid courtyard compacted sand
        (220, 196, 146), # 6 sunlit golden sandstone base
        (236, 214, 162), # 7 bright sunlit sand highlight
        (246, 230, 184), # 8 crisp sun-bleached grain
        (134, 126, 128), # 9 arena ring flagstone shadow
        (166, 158, 152), # 10 arena ring flagstone mid
        (198, 190, 178), # 11 arena ring flagstone sunlit
        (226, 218, 204), # 12 arena ring bevel rim
        (82, 118, 66),   # 13 moss tuft dark
        (124, 166, 78),  # 14 moss tuft sunlit
        (164, 132, 92),  # 15 warm ochre pebble speckle
    ])
    # Bank 1: Outer Fortress Stone & Manicured Grass Verge
    pal.extend([
        TRANS_KEY,
        (26, 48, 44),    # 17 deep teal-green outline
        (36, 76, 54),    # 18 shadowed turf
        (56, 112, 62),   # 19 lush mid meadow grass
        (86, 148, 68),   # 20 sunlit grass blade
        (128, 182, 74),  # 21 bright lime grass tip
        (174, 208, 92),  # 22 golden-green sunlit accent
        (68, 66, 86),    # 23 outer flagstone groove
        (104, 102, 120), # 24 outer stone shadow
        (140, 138, 150), # 25 outer stone mid
        (178, 176, 182), # 26 outer stone light
        (214, 210, 208), # 27 outer stone sunlit bevel
        (238, 188, 72),  # 28 wildflower marigold
        (248, 240, 218), # 29 wildflower daisy white
        (214, 92, 96),   # 30 wildflower rose
        (164, 142, 110), # 31 soil verge blend
    ])
    # Bank 2: Marine White Limestone Fortress Walls & Battlements
    pal.extend([
        TRANS_KEY,
        (54, 52, 76),    # 33 crisp plum-indigo architectural outline
        (84, 86, 112),   # 34 deep recessed alcove / base AO
        (116, 120, 146), # 35 shadowed limestone dark
        (148, 152, 174), # 36 shadowed limestone mid (east/south face)
        (178, 182, 198), # 37 cool neutral wall stone
        (206, 208, 216), # 38 sunlit limestone base
        (228, 228, 232), # 39 bright white Marine plaster
        (246, 244, 238), # 40 warm ivory sunlit coping
        (254, 252, 244), # 41 specular coping highlight
        (96, 104, 136),  # 42 mortar line cool slate
        (194, 176, 138), # 43 sandstone base plinth blend
        (218, 198, 150), # 44 courtyard sand seam
        (46, 84, 136),   # 45 Marine navy stripe accent
        (78, 132, 186),  # 46 Marine cerulean trim
        (224, 184, 86),  # 47 brass wall emblem rivet
    ])
    # Bank 3: Marine Cerulean Roofs, Seagull Banners & Gold Trim
    pal.extend([
        TRANS_KEY,
        (24, 34, 62),    # 49 deep marine indigo outline
        (32, 54, 98),    # 50 shadowed roof tile dark
        (44, 78, 134),   # 51 deep marine cobalt
        (58, 108, 172),  # 52 rich Marine cerulean body
        (84, 144, 206),  # 53 sunlit cerulean tile
        (124, 180, 228), # 54 bright roof ridge highlight
        (176, 214, 242), # 55 crisp specular tile glaze
        (232, 236, 242), # 56 Marine seagull emblem white
        (252, 252, 250), # 57 crisp emblem highlight
        (128, 92, 34),   # 58 antique brass shadow
        (178, 134, 48),  # 59 golden banner trim mid
        (228, 186, 76),  # 60 bright gold fringe / finial
        (252, 228, 132), # 61 specular gold glint
        (146, 150, 172), # 62 limestone wall behind banner
        (206, 208, 216), # 63 sunlit wall behind banner
    ])
    # Bank 4: Weathered Oak Execution Cross, Dais & Crates
    pal.extend([
        TRANS_KEY,
        (48, 30, 28),    # 65 deep umber wood outline
        (78, 48, 36),    # 66 dark weathered oak shadow
        (110, 70, 44),   # 67 mid walnut plank
        (144, 96, 56),   # 68 warm cedar woodgrain
        (178, 126, 74),  # 69 sunlit oak highlight
        (210, 160, 102), # 70 bright bevel edge
        (72, 74, 88),    # 71 iron strap / lashing dark
        (118, 122, 138), # 72 iron strap mid
        (168, 172, 186), # 73 iron bolt highlight
        (194, 174, 136), # 74 rope lashing warm tan
        (228, 210, 168), # 75 rope highlight
        (114, 92, 98),   # 76 cast cross shadow on sand
        (202, 178, 134), # 77 courtyard sand around base
        (220, 196, 146), # 78 sunlit sand around base
        (146, 136, 126), # 79 stone plinth base
    ])
    # Bank 5: Iron Wall Braziers & Live Animated Torches (91..94 = emissive pulse!)
    pal.extend([
        TRANS_KEY,
        (42, 36, 50),    # 81 wrought-iron dark outline
        (68, 66, 82),    # 82 iron bowl shadow
        (102, 102, 118), # 83 iron bowl mid
        (146, 148, 162), # 84 iron highlight
        (148, 152, 174), # 85 limestone wall shadow behind torch
        (206, 208, 216), # 86 limestone wall lit behind torch
        (182, 116, 62),  # 87 warm wall torchlight glow outer
        (224, 158, 86),  # 88 warm wall torchlight glow inner
        (132, 46, 24),   # 89 deep coal ember base
        (184, 72, 26),   # 90 hot ember ring
        (226, 118, 34),  # 91 ANIMATED flame outer orange
        (248, 168, 48),  # 92 ANIMATED flame mid amber
        (255, 216, 98),  # 93 ANIMATED flame inner gold
        (255, 248, 198), # 94 ANIMATED flame core ivory
        (220, 196, 146), # 95 sand blend
    ])
    # Bank 6: Shimmering East Blue Harbor Sea (SE perimeter glimpse)
    pal.extend([
        TRANS_KEY,
        (16, 52, 108),   # 97 deep sea shadow
        (24, 78, 146),   # 98 rich cobalt sea
        (36, 112, 180),  # 99 mid cerulean water
        (56, 148, 206),  # 100 sunlit turquoise sea
        (94, 186, 224),  # 101 shallow coastal aqua
        (148, 216, 238), # 102 sparkling foam glint
        (228, 244, 248), # 103 crisp whitecap
        (18, 64, 126),   # 104 wave trough
        (46, 130, 194),  # 105 wave swell
        (78, 168, 216),  # 106 wave crest
        (124, 202, 232), # 107 sunlit ripple
        (114, 118, 142), # 108 seawall stone shadow
        (166, 168, 182), # 109 seawall stone mid
        (210, 210, 214), # 110 seawall stone light
        (68, 56, 48),    # 111 seawall base moss/wood
    ])
    # Bank 7: Trimmed Marine Courtyard Cypress Hedges & Foliage
    pal.extend([
        TRANS_KEY,
        (18, 44, 48),    # 113 deep pine-teal outline
        (26, 68, 58),    # 114 shadowed foliage deep
        (40, 102, 66),   # 115 rich cypress mid-dark
        (64, 136, 70),   # 116 mid emerald leaf cluster
        (96, 170, 74),   # 117 sunlit leaf cluster
        (140, 198, 84),  # 118 bright sunlit leaf crown
        (188, 222, 108), # 119 top golden-lime rim
        (78, 54, 40),    # 120 hedge trunk / planter soil
        (118, 86, 56),   # 121 planter rim dark
        (158, 126, 86),  # 122 planter rim light
        (148, 152, 174), # 123 wall stone behind foliage
        (206, 208, 216), # 124 lit wall behind foliage
        (114, 92, 98),   # 125 ground shadow
        (202, 178, 134), # 126 courtyard sand
        (244, 196, 86),  # 127 golden hedge blossom accent
    ])
    assert len(pal) == 128
    return pal


def build_iso_boss_arena(pal=None):
    """Sword of Mana Dual-Layer 4bpp Captain Morgan 153rd Marine Base Boss Arena (512x512).
    Exports bg_shells (Prio 3 ground/walls/lower cross) + bg_shells_fg (Prio 1 walk-behind tower roof,
    upper battlements, banners, glowing torches & upper execution crossbar) sharing one 8-bank palette.
    Preserves exact COLL_SHELLS_ARENA playable courtyard (u in 3..14, v in 3..14)!
    """
    mpal = make_mana_boss_arena_palette()
    W, H = 512, 512
    img = Image.new("RGB", (W, H), mpal[20])       # Lush outer grass base
    fg = Image.new("RGB", (W, H), TRANS_KEY)       # Transparent walk-behind overhang layer
    lock_bg = Image.new("L", (W, H), 0)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)

    coll = Image.new("L", (64, 64), 255)
    ox, oy = 256, 64

    # 1. Painterly Outer Grass & Harbor Sea Backdrop (fills entire 512x512 canvas)
    # Lush stippled Sword of Mana grass tile (16x16 repeating -> low tile count!)
    grass_tile = Image.new("RGB", (16, 16), mpal[19])
    gd = ImageDraw.Draw(grass_tile)
    for px, py, ci in [
        (2, 2, 20), (3, 1, 21), (10, 3, 18), (11, 4, 18),
        (5, 7, 20), (6, 6, 21), (13, 8, 20), (14, 7, 22),
        (1, 11, 18), (8, 12, 20), (9, 11, 21), (12, 14, 18),
        (4, 14, 20), (7, 3, 22),
    ]:
        gd.point([(px, py)], fill=mpal[ci])
    for y in range(0, H, 16):
        for x in range(0, W, 16):
            img.paste(grass_tile, (x, y))
    dl_bg.rectangle([0, 0, W - 1, H - 1], fill=2)  # Bank 1

    # Glimpse of shimmering East Blue harbor sea in the far SE corner (u+v >= 28)
    sea_tile = Image.new("RGB", (16, 16), mpal[99])
    sd = ImageDraw.Draw(sea_tile)
    sd.line([(1, 3), (6, 3)], fill=mpal[101])
    sd.point([(3, 2)], fill=mpal[102])
    sd.line([(8, 10), (14, 10)], fill=mpal[100])
    sd.line([(10, 11), (13, 11)], fill=mpal[98])
    sd.line([(2, 14), (7, 14)], fill=mpal[98])
    for u in range(0, 28):
        for v in range(0, 28):
            if u >= 17 or v >= 17:
                cx, cy = iso_to_px(u, v, ox, oy)
                if -24 <= cx <= W + 24 and -16 <= cy <= H + 16:
                    pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
                    is_seawall = (u == 17 and v <= 17) or (v == 17 and u <= 17)
                    if is_seawall:
                        d.polygon(pts, fill=mpal[109], outline=mpal[108])
                        d.line([(cx - 12, cy), (cx, cy - 6), (cx + 12, cy)], fill=mpal[110])
                    else:
                        # Smooth coastal-to-deep East Blue harbor water (no checkerboard!)
                        sea_depth = max(u - 17, v - 17)
                        base_sea = mpal[100] if sea_depth <= 2 else (mpal[99] if sea_depth <= 5 else mpal[98])
                        d.polygon(pts, fill=base_sea)
                        if sea_depth == 1:
                            # Crisp coastal foam hugging the fortress seawall
                            d.line([(cx - 8, cy - 2), (cx + 8, cy - 2)], fill=mpal[102])
                            d.point([(cx - 2, cy - 3), (cx + 3, cy - 3)], fill=mpal[103])
                        elif ((u * 3 + v * 5) % 3) == 0:
                            d.line([(cx - 6, cy), (cx + 5, cy)], fill=mpal[101])
                            d.point([(cx - 1, cy - 1)], fill=mpal[102])
                        elif ((u * 3 + v * 5) % 3) == 1:
                            d.line([(cx - 5, cy + 2), (cx + 4, cy + 2)], fill=mpal[97])
                    dl_bg.polygon(pts, fill=7)  # Bank 6

    # Outer Marine Courtyard Stone Walkway bordering the fortress (u in 0..16, v in 0..16)
    for u in range(0, 17):
        for v in range(0, 17):
            if 3 <= u <= 14 and 3 <= v <= 14:
                continue
            cx, cy = iso_to_px(u, v, ox, oy)
            pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
            is_outer_ring = (u in (0, 15, 16) or v in (0, 15, 16))
            if is_outer_ring:
                col_f = mpal[25] if ((u + v) & 1) == 0 else mpal[26]
                d.polygon(pts, fill=col_f, outline=mpal[24])
                d.line([(cx - 11, cy - 1), (cx, cy - 6), (cx + 11, cy - 1)], fill=mpal[27])
                dl_bg.polygon(pts, fill=2)  # Bank 1

    # 2. Inner Playable Marine Execution Courtyard (u in 3..14, v in 3..14 — EXACT collision preserved!)
    for u in range(3, 15):
        for v in range(3, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
            is_ring = (u == 3 or u == 14 or v == 3 or v == 14)
            is_center_medallion = (7 <= u <= 10 and 7 <= v <= 10)
            if is_ring:
                # Sculpted Marine perimeter flagstones framing the battle ring
                base_c = mpal[11] if ((u + v) & 1) == 0 else mpal[10]
                d.polygon(pts, fill=base_c, outline=mpal[9])
                d.line([(cx - 12, cy - 1), (cx, cy - 7), (cx + 12, cy - 1)], fill=mpal[12])
                if ((u * 7 + v * 3) % 5) == 0:
                    d.point([(cx - 5, cy + 2), (cx - 4, cy + 2)], fill=mpal[13])
                    d.point([(cx - 4, cy + 1)], fill=mpal[14])
            else:
                # Sunlit Sword of Mana golden-sandstone arena floor with organic pebbles & subtle grain
                h_seed = (u * 37 + v * 17) & 7
                base_c = mpal[6] if (h_seed < 5) else mpal[5]
                d.polygon(pts, fill=base_c)
                if is_center_medallion and (u in (7, 10) or v in (7, 10)):
                    # Subtle ceremonial inlaid stone border in the center of the arena
                    d.line([(cx - 10, cy), (cx, cy - 5), (cx + 10, cy)], fill=mpal[7])
                if h_seed in (0, 3):
                    d.point([(cx - 4, cy - 1), (cx + 5, cy + 2)], fill=mpal[7])
                    d.point([(cx - 3, cy + 2), (cx + 3, cy - 2)], fill=mpal[15])
                elif h_seed in (2, 6):
                    d.line([(cx - 6, cy + 1), (cx - 4, cy + 1)], fill=mpal[4])
                    d.point([(cx + 6, cy - 1)], fill=mpal[8])
                elif h_seed == 5:
                    d.point([(cx, cy + 3), (cx + 1, cy + 3)], fill=mpal[15])
            dl_bg.polygon(pts, fill=1)  # Bank 0
            mark_iso_coll(coll, u, v, 1, 1, 0, ox, oy)

    # Cool violet-ochre cast shadows falling SE from the NW & NE Marine fortress walls onto the courtyard!
    for u in range(3, 15):
        cx, cy = iso_to_px(u, 3, ox, oy)
        sh_pts = [(cx, cy - 8), (cx + 16, cy), (cx + 10, cy + 5), (cx - 10, cy - 3)]
        d.polygon(sh_pts, fill=mpal[3])
        d.line([(cx - 14, cy - 1), (cx, cy - 8), (cx + 14, cy - 1)], fill=mpal[2])
    for v in range(3, 15):
        cx, cy = iso_to_px(3, v, ox, oy)
        sh_pts = [(cx - 16, cy), (cx, cy - 8), (cx + 4, cy - 5), (cx - 12, cy + 3)]
        d.polygon(sh_pts, fill=mpal[3])

    # Helper: Draw sculpted Sword of Mana Marine Limestone Wall Prism (lower on BG, parapet on FG!)
    def draw_marine_wall(u0, v0, du, dv, h_px, fg_split_y=14):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        # Draw full base masonry onto BG (Bank 2)
        top_poly = [(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)]
        left_poly = [(wx, wy - h_px), (sx, sy - h_px), (sx, sy), (wx, wy)]
        right_poly = [(sx, sy - h_px), (ex, ey - h_px), (ex, ey), (sx, sy)]
        d.polygon(left_poly, fill=mpal[38], outline=mpal[33])
        d.polygon(right_poly, fill=mpal[36], outline=mpal[33])
        d.polygon(top_poly, fill=mpal[40], outline=mpal[33])
        # Sunlit top bevel & cool mortar courses
        d.line([(wx + 1, wy - h_px), (sx, sy - h_px - 1), (ex - 1, ey - h_px)], fill=mpal[41])
        # Base AO shadow band + Marine navy-blue trim stripe
        for k in range(1, h_px // 7):
            yy = k * 7
            d.line([(wx + 1, wy - yy), (sx - 1, sy - yy)], fill=mpal[37])
            d.line([(sx + 1, sy - yy), (ex - 1, ey - yy)], fill=mpal[35])
        # Iconic Marine blue stripe along upper third of fortress wall
        st_y = h_px - 6
        d.line([(wx + 1, wy - st_y), (sx - 1, sy - st_y)], fill=mpal[46], width=2)
        d.line([(sx + 1, sy - st_y), (ex - 1, ey - st_y)], fill=mpal[45], width=2)
        # Base AO shadow against floor
        d.line([(wx, wy), (sx, sy), (ex, ey)], fill=mpal[34], width=2)
        # Vertical ashlar joint lines & recessed fortress alcoves on long walls
        if du >= 4:
            for step in range(2, du, 2):
                px_m, py_m = iso_to_px(u0 + step, v0 + dv, ox, oy)
                d.line([(px_m, py_m - h_px + 2), (px_m, py_m - 1)], fill=mpal[42])
            for step in range(2, du, 3):
                ax, ay = iso_to_px(u0 + step, v0 + dv, ox, oy)
                d.polygon([(ax - 4, ay - 2), (ax + 4, ay + 2), (ax + 4, ay - 9), (ax - 4, ay - 13)], fill=mpal[34], outline=mpal[33])
        if dv >= 4:
            for step in range(2, dv, 2):
                px_m, py_m = iso_to_px(u0 + du, v0 + step, ox, oy)
                d.line([(px_m, py_m - h_px + 2), (px_m, py_m - 1)], fill=mpal[34])
            for step in range(2, dv, 3):
                ax, ay = iso_to_px(u0 + du, v0 + step, ox, oy)
                d.polygon([(ax - 4, ay + 2), (ax + 4, ay - 2), (ax + 4, ay - 13), (ax - 4, ay - 9)], fill=mpal[34], outline=mpal[33])
        # Crenellation merlons along top parapet (painted on BOTH BG and FG upper cap for depth)
        dl_bg.polygon(left_poly, fill=3)
        dl_bg.polygon(right_poly, fill=3)
        dl_bg.polygon(top_poly, fill=3)

        # Put upper battlement parapet cap on FG layer so characters walking right against wall feel depth
        if fg_split_y > 0:
            fg_top = [(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)]
            fg_l = [(wx, wy - h_px), (sx, sy - h_px), (sx, sy - h_px + fg_split_y), (wx, wy - h_px + fg_split_y)]
            fg_r = [(sx, sy - h_px), (ex, ey - h_px), (ex, ey - h_px + fg_split_y), (sx, sy - h_px + fg_split_y)]
            dfg.polygon(fg_l, fill=mpal[38], outline=mpal[33])
            dfg.polygon(fg_r, fill=mpal[36], outline=mpal[33])
            dfg.polygon(fg_top, fill=mpal[40], outline=mpal[33])
            dfg.line([(wx + 1, wy - h_px), (sx, sy - h_px - 1), (ex - 1, ey - h_px)], fill=mpal[41])
            dfg.line([(wx + 1, wy - h_px + 6), (sx - 1, sy - h_px + 6)], fill=mpal[46], width=2)
            dfg.line([(sx + 1, sy - h_px + 6), (ex - 1, ey - h_px + 6)], fill=mpal[45], width=2)
            dl_fg.polygon(fg_l, fill=3)
            dl_fg.polygon(fg_r, fill=3)
            dl_fg.polygon(fg_top, fill=3)

    # 3. Sculpted 153rd Marine Base Fortress Walls + Corner Watchtower
    # NE Wing Wall (u=3..15, v=1..3) and NW Wing Wall (u=1..3, v=3..15)
    draw_marine_wall(3, 1, 12, 2, 30, fg_split_y=10)
    draw_marine_wall(1, 3, 2, 12, 30, fg_split_y=10)

    # Towering North Corner Marine Watchtower (u=1..3, v=1..3, height=44) with Cerulean Pagoda Roof on FG!
    draw_marine_wall(1, 1, 2, 2, 42, fg_split_y=0)
    tnx, tny = iso_to_px(1, 1, ox, oy)
    tex, tey = iso_to_px(3, 1, ox, oy)
    tsx, tsy = iso_to_px(3, 3, ox, oy)
    twx, twy = iso_to_px(1, 3, ox, oy)
    peak_x, peak_y = tsx, (tny + tsy) // 2 - 64
    # Cerulean Watchtower Roof (Bank 3) on FG layer!
    roof_l = [(twx - 4, twy - 40), (tsx, tsy - 40), (peak_x, peak_y)]
    roof_r = [(tsx, tsy - 40), (tex + 4, tey - 40), (peak_x, peak_y)]
    roof_n = [(tnx, tny - 42), (tex + 4, tey - 40), (peak_x, peak_y), (twx - 4, twy - 40)]
    dfg.polygon(roof_n, fill=mpal[52], outline=mpal[49])
    dfg.polygon(roof_l, fill=mpal[53], outline=mpal[49])
    dfg.polygon(roof_r, fill=mpal[51], outline=mpal[49])
    # Shingle tile ribs & sunlit ridge gleam
    for t in (0.25, 0.5, 0.75):
        lx_t = int(twx - 4 + (peak_x - (twx - 4)) * t)
        ly_t = int(twy - 40 + (peak_y - (twy - 40)) * t)
        sx_t = int(tsx + (peak_x - tsx) * t)
        sy_t = int(tsy - 40 + (peak_y - (tsy - 40)) * t)
        rx_t = int(tex + 4 + (peak_x - (tex + 4)) * t)
        ry_t = int(tey - 40 + (peak_y - (tey - 40)) * t)
        dfg.line([(lx_t, ly_t), (sx_t, sy_t)], fill=mpal[54])
        dfg.line([(sx_t, sy_t), (rx_t, ry_t)], fill=mpal[50])
    dfg.line([(tsx, tsy - 40), (peak_x, peak_y)], fill=mpal[55])
    # Golden Marine Finial & Fluttering Pennant at Watchtower Peak
    dfg.line([(peak_x, peak_y), (peak_x, peak_y - 14)], fill=mpal[59], width=2)
    dfg.ellipse([peak_x - 2, peak_y - 16, peak_x + 2, peak_y - 12], fill=mpal[61], outline=mpal[58])
    dfg.polygon([(peak_x + 1, peak_y - 13), (peak_x + 16, peak_y - 10), (peak_x + 12, peak_y - 6), (peak_x + 1, peak_y - 7)], fill=mpal[56], outline=mpal[49])
    dfg.line([(peak_x + 3, peak_y - 10), (peak_x + 11, peak_y - 9)], fill=mpal[52])
    dl_fg.polygon(roof_n, fill=4)
    dl_fg.polygon(roof_l, fill=4)
    dl_fg.polygon(roof_r, fill=4)
    dl_fg.rectangle([peak_x - 3, peak_y - 18, peak_x + 18, peak_y + 2], fill=4)  # Bank 3

    # 4. Hanging Marine Seagull Banners (Bank 3) along NE & NW Fortress Walls
    for bu in (6, 11):
        bx, by = iso_to_px(bu, 3, ox, oy)
        b_pts = [(bx - 9, by - 26), (bx + 9, by - 17), (bx + 9, by - 2), (bx, by - 4), (bx - 9, by - 11)]
        d.polygon(b_pts, fill=mpal[52], outline=mpal[49])
        d.line([(bx - 8, by - 25), (bx + 8, by - 17)], fill=mpal[60], width=2)
        d.line([(bx - 8, by - 12), (bx, by - 5), (bx + 8, by - 3)], fill=mpal[60])
        # Crisp white Marine seagull emblem
        d.line([(bx - 4, by - 16), (bx, by - 14), (bx + 4, by - 12)], fill=mpal[57], width=2)
        d.ellipse([bx - 2, by - 17, bx + 2, by - 13], fill=mpal[56])
        dl_bg.polygon([(bx - 10, by - 28), (bx + 10, by - 18), (bx + 10, by), (bx - 10, by - 10)], fill=4)  # Bank 3
    for bv in (6, 11):
        bx, by = iso_to_px(3, bv, ox, oy)
        b_pts = [(bx - 9, by - 17), (bx + 9, by - 26), (bx + 9, by - 11), (bx, by - 4), (bx - 9, by - 2)]
        d.polygon(b_pts, fill=mpal[51], outline=mpal[49])
        d.line([(bx - 8, by - 17), (bx + 8, by - 25)], fill=mpal[59], width=2)
        d.line([(bx - 4, by - 14), (bx, by - 12), (bx + 4, by - 16)], fill=mpal[57], width=2)
        d.ellipse([bx - 2, by - 16, bx + 2, by - 12], fill=mpal[56])
        dl_bg.polygon([(bx - 10, by - 18), (bx + 10, by - 28), (bx + 10, by - 10), (bx - 10, by)], fill=4)  # Bank 3

    # 5. Live Animated Iron Wall Braziers (Bank 5, slots 91..94 animate in VBlank!)
    for tx_u, tx_v in ((4, 3), (8, 3), (13, 3), (3, 8), (3, 13)):
        fx, fy = iso_to_px(tx_u, tx_v, ox, oy)
        # Warm glow halo on wall (BG)
        d.ellipse([fx - 7, fy - 24, fx + 7, fy - 12], fill=mpal[87])
        d.ellipse([fx - 4, fy - 22, fx + 4, fy - 14], fill=mpal[88])
        # Wrought-iron brazier bracket & bowl
        d.rectangle([fx - 3, fy - 15, fx + 3, fy - 10], fill=mpal[82], outline=mpal[81])
        d.line([(fx - 2, fy - 14), (fx + 2, fy - 14)], fill=mpal[84])
        # Layered animated flame on BG + upper tip on FG
        d.polygon([(fx - 3, fy - 15), (fx + 3, fy - 15), (fx + 1, fy - 22), (fx - 1, fy - 21)], fill=mpal[91])
        d.polygon([(fx - 2, fy - 15), (fx + 2, fy - 15), (fx, fy - 20)], fill=mpal[92])
        d.point([(fx, fy - 17), (fx, fy - 16)], fill=mpal[94])
        d.point([(fx - 1, fy - 16), (fx + 1, fy - 16)], fill=mpal[93])
        dl_bg.rectangle([fx - 8, fy - 25, fx + 8, fy - 9], fill=6)  # Bank 5

    # 6. Zoro's Iconic Weathered Oak Execution Cross at (u=5, v=5) — Lower Post BG + Upper Crossbar FG!
    px, py = iso_to_px(5, 5, ox, oy)
    # Cast shadow on sunlit sand (Bank 4 includes matching shadow & sand blends!)
    d.polygon([(px - 2, py + 5), (px + 28, py + 14), (px + 33, py + 10), (px + 4, py + 1)], fill=mpal[76])
    d.polygon([(px + 12, py + 2), (px + 26, py + 7), (px + 22, py + 11), (px + 8, py + 6)], fill=mpal[76])
    # Raised stone-and-timber dais base + lower vertical post (BG, Bank 4)
    d.polygon([(px, py - 2), (px + 10, py + 3), (px, py + 8), (px - 10, py + 3)], fill=mpal[79], outline=mpal[65])
    d.rectangle([px - 4, py - 14, px + 4, py + 4], fill=mpal[68], outline=mpal[65])
    d.line([(px - 3, py - 13), (px - 3, py + 3)], fill=mpal[69])
    d.line([(px + 3, py - 13), (px + 3, py + 3)], fill=mpal[66])
    # Rope coils around lower post
    for ry in (py - 8, py - 6, py - 4):
        d.line([(px - 4, ry), (px + 4, ry)], fill=mpal[74])
        d.point([(px - 2, ry), (px, ry)], fill=mpal[75])
    dl_bg.rectangle([px - 12, py - 16, px + 34, py + 16], fill=5)  # Bank 4

    # Upper Execution Post & Crossbeam on FG (Prio 1) -> Luffy & Morgan walk behind the top crossbar!
    dfg.rectangle([px - 4, py - 30, px + 4, py - 12], fill=mpal[68], outline=mpal[65])
    dfg.line([(px - 3, py - 29), (px - 3, py - 13)], fill=mpal[70])
    dfg.line([(px + 3, py - 29), (px + 3, py - 13)], fill=mpal[66])
    dfg.rectangle([px - 16, py - 23, px + 16, py - 16], fill=mpal[68], outline=mpal[65])
    dfg.line([(px - 15, py - 22), (px + 15, py - 22)], fill=mpal[70])
    dfg.line([(px - 15, py - 17), (px + 15, py - 17)], fill=mpal[66])
    # Rope lashings at the cross intersection & iron bolts at arm tips
    dfg.line([(px - 4, py - 23), (px + 4, py - 16)], fill=mpal[74], width=2)
    dfg.line([(px + 4, py - 23), (px - 4, py - 16)], fill=mpal[75], width=1)
    for bx_r in (px - 13, px + 13):
        dfg.line([(bx_r, py - 23), (bx_r, py - 16)], fill=mpal[71], width=2)
        dfg.point([(bx_r, py - 21)], fill=mpal[73])
    dl_fg.rectangle([px - 18, py - 32, px + 18, py - 11], fill=5)  # Bank 4

    # 7. Decorative Courtyard Cypress Hedges & Supply Crates OUTSIDE Walkable Arena (u/v == 15..16)
    for hu, hv in ((4, 15), (9, 15), (14, 15), (15, 4), (15, 9), (15, 14)):
        hx, hy = iso_to_px(hu, hv, ox, oy)
        # Cast shadow + base foliage on BG (Bank 7)
        d.ellipse([hx - 10, hy - 2, hx + 12, hy + 7], fill=mpal[125])
        d.ellipse([hx - 10, hy - 12, hx + 10, hy + 2], fill=mpal[115], outline=mpal[113])
        d.ellipse([hx - 8, hy - 14, hx + 7, hy - 2], fill=mpal[116])
        d.ellipse([hx - 6, hy - 15, hx + 4, hy - 6], fill=mpal[117])
        d.point([(hx - 3, hy - 12), (hx + 1, hy - 11), (hx - 1, hy - 14)], fill=mpal[118])
        dl_bg.ellipse([hx - 10, hy - 15, hx + 10, hy + 6], fill=8)  # Bank 7
        # Sunlit top foliage crown on FG (Prio 1 walk-behind overhang along SE perimeter!)
        dfg.ellipse([hx - 8, hy - 17, hx + 8, hy - 6], fill=mpal[116], outline=mpal[113])
        dfg.ellipse([hx - 6, hy - 18, hx + 5, hy - 9], fill=mpal[117])
        dfg.ellipse([hx - 4, hy - 18, hx + 2, hy - 13], fill=mpal[118])
        dfg.point([(hx - 2, hy - 16), (hx + 2, hy - 13)], fill=mpal[127])
        dl_fg.rectangle([hx - 10, hy - 20, hx + 10, hy - 4], fill=8)  # Bank 7

    # Decorative Marine Supply Crates tucked outside the SE courtyard corners (u=6,v=15 and u=15,v=6)
    for cu, cv in ((6, 15), (15, 6)):
        cx, cy = iso_to_px(cu, cv, ox, oy)
        d.polygon([(cx - 8, cy - 10), (cx, cy - 6), (cx, cy + 4), (cx - 8, cy)], fill=mpal[68], outline=mpal[65])
        d.polygon([(cx, cy - 6), (cx + 8, cy - 10), (cx + 8, cy), (cx, cy + 4)], fill=mpal[66], outline=mpal[65])
        d.polygon([(cx, cy - 14), (cx + 8, cy - 10), (cx, cy - 6), (cx - 8, cy - 10)], fill=mpal[69], outline=mpal[65])
        d.line([(cx - 7, cy - 1), (cx - 1, cy - 5)], fill=mpal[71])
        d.line([(cx + 1, cy - 5), (cx + 7, cy - 1)], fill=mpal[71])
        dl_bg.rectangle([cx - 10, cy - 16, cx + 10, cy + 6], fill=5)  # Bank 4

    save_bg_4bpp_multibank("bg_shells", img, mpal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=600)
    save_bg_4bpp_multibank("bg_shells_fg", fg, mpal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=260)
    return pack_coll_64(coll)


def make_mana_sailing_palette():
    """Shared 4-Bank (64-color) Sword of Mana 4bpp Palette for ALL Sailing & Sea King layers:
    bg_sailing_sky (Prio 3), bg_red_line (Prio 2), bg_tps_ocean (Prio 1), bg_sailing_sea (Prio 2).
    Because all 4 share this exact 64-color palette, Butano merges them into ONE 4-bank VRAM palette!
    - Bank 0 (0..15):  Painterly Azure Sky, Golden Sun Halo & Sword of Mana Cumulonimbus Clouds
    - Bank 1 (16..31): Animated Grand Line Ocean (indices 17..22 = 6-step rolling wave-crest cycle!)
    - Bank 2 (32..47): Towering Painterly Red Line Crimson Sandstone Cliffs & Mid-Cliff Mist
    - Bank 3 (48..63): Dramatic Storm/Sunlit Horizon Accents & Golden Sea-Spray Highlights
    """
    pal = []
    # Bank 0: Azure Sky, Golden Sun & Cumulonimbus Clouds
    pal.extend([
        TRANS_KEY,
        (30, 74, 154),   # 1 deep zenith cobalt
        (46, 108, 194),  # 2 rich cerulean mid-sky
        (72, 144, 218),  # 3 vibrant tropical azure
        (114, 180, 234), # 4 lower azure sky
        (164, 214, 244), # 5 horizon sea-mist blue
        (216, 240, 250), # 6 horizon pearl mist
        (106, 130, 176), # 7 cloud cool lavender-slate underbelly shadow
        (146, 168, 206), # 8 cloud mid cool shadow
        (194, 208, 232), # 9 cloud soft grey-blue body
        (234, 238, 246), # 10 cloud sunlit ivory
        (254, 248, 224), # 11 cloud warm cream sunlit rim
        (254, 232, 158), # 12 sun outer golden halo
        (255, 248, 200), # 13 sun inner warm glow
        (255, 255, 246), # 14 sun core dazzling white-gold
        (46, 56, 84),    # 15 soaring seagull silhouette slate
    ])
    # Bank 1: Animated Turquoise-to-Abyssal Grand Line Ocean (17..22 = LIVE 6-STEP ROLLING CREST!)
    pal.extend([
        TRANS_KEY,
        (14, 58, 128),   # 17 ANIM wave slot 0 (deep foreground trough)
        (22, 86, 162),   # 18 ANIM wave slot 1 (rolling dark swell)
        (34, 122, 194),  # 19 ANIM wave slot 2 (mid-ocean body)
        (56, 160, 216),  # 20 ANIM wave slot 3 (sunlit turquoise crest)
        (124, 214, 236), # 21 ANIM wave slot 4 (sparkling aqua foam edge)
        (246, 252, 255), # 22 ANIM wave slot 5 (blinding sunlit whitecap)
        (10, 40, 96),    # 23 abyssal foreground base
        (18, 70, 142),   # 24 deep indigo swell base
        (28, 104, 178),  # 25 mid cerulean swell base
        (44, 142, 206),  # 26 sunlit turquoise mid-far base
        (84, 186, 226),  # 27 far shimmering aqua
        (216, 240, 250), # 28 horizon pearl mist (seamless match to Bank 0 slot 6!)
        (238, 248, 252), # 29 crisp sunlit wave foam
        (14, 48, 108),   # 30 deep trough underline
        (252, 236, 178), # 31 warm golden sunpath horizon sparkle!
    ])
    # Bank 2: Towering Painterly Red Line Continent Cliffs & Cloud Ribbons
    pal.extend([
        TRANS_KEY,
        (58, 22, 34),    # 33 deep canyon fissure plum outline
        (92, 34, 42),    # 34 dark burgundy-crimson shadowed face
        (128, 48, 44),   # 35 deep terracotta cliff body
        (164, 68, 50),   # 36 rich Red Line crimson sandstone
        (196, 94, 62),   # 37 sunlit burnt-sienna mesa ridge
        (226, 126, 80),  # 38 warm ochre-peach cliff highlight
        (246, 168, 110), # 39 sun-kissed mesa rim highlight
        (110, 44, 58),   # 40 cool purple-red vertical cliff shadow
        (144, 60, 58),   # 41 stratified sandstone band dark
        (184, 86, 66),   # 42 stratified sandstone band mid
        (214, 120, 86),  # 43 stratified sandstone band light
        (168, 184, 214), # 44 mid-cliff drifting mist shadow
        (218, 228, 242), # 45 mid-cliff cloud ribbon mid
        (248, 250, 254), # 46 mid-cliff sunlit cloud edge
        (96, 82, 112),   # 47 far atmospheric haze cliff base
    ])
    # Bank 3: Sunlit Horizon Accents & Dramatic Sea-Spray Highlights
    pal.extend([
        TRANS_KEY,
        (16, 54, 112),   # 49 deep ocean shadow
        (26, 84, 154),   # 50 mid ocean swell
        (42, 124, 192),  # 51 bright cerulean wave
        (68, 166, 218),  # 52 sunlit turquoise crest
        (116, 206, 234), # 53 sparkling aqua foam
        (182, 232, 246), # 54 sea spray light
        (242, 250, 254), # 55 whitecap foam
        (184, 198, 224), # 56 soft horizon cloud
        (224, 232, 244), # 57 sunlit horizon cloud
        (252, 240, 194), # 58 warm sunbeam haze
        (254, 222, 134), # 59 warm golden sunbeam
        (248, 186, 88),  # 60 rich golden glint
        (10, 38, 86),    # 61 abyssal wave trough
        (54, 98, 152),   # 62 cool slate reflection
        (255, 255, 248), # 63 specular highlight
    ])
    assert len(pal) == 64
    return pal


def build_tps_sailing_bgs(pal=None):
    """Build all 4 Sword of Mana 4bpp Multi-Palette Sailing & Sea King Backgrounds:
    bg_sailing_sky (256x256), bg_tps_ocean (256x256), bg_red_line (256x256), bg_sailing_sea (512x256).
    All 4 share make_mana_sailing_palette() -> ONE 4-bank VRAM palette!
    """
    spal = make_mana_sailing_palette()

    # -------------------------------------------------------------------------
    # 1. SWORD OF MANA CUMULONIMBUS SKY PANORAMA (256x256, 4bpp, <= 240 tiles)
    # -------------------------------------------------------------------------
    sky = Image.new("RGB", (256, 256), spal[1])
    lock_sky = Image.new("L", (256, 256), 1)  # Bank 0 for y=0..127
    d = ImageDraw.Draw(sky)
    dl_sky = ImageDraw.Draw(lock_sky)

    # Smooth Bayer-dithered atmospheric zenith-to-horizon sky gradient (y=0..127)
    sky_bands = [
        (0, 44, 1),
        (44, 52, (1, 2)),
        (52, 74, 2),
        (74, 82, (2, 3)),
        (82, 100, 3),
        (100, 108, (3, 4)),
        (108, 118, 4),
        (118, 124, (4, 5)),
        (124, 128, 5),
    ]
    for y0, y1, spec in sky_bands:
        if isinstance(spec, int):
            d.rectangle([0, y0, 255, y1 - 1], fill=spal[spec])
        else:
            c0, c1 = spec
            for y in range(y0, y1):
                for x in range(256):
                    # Smooth 2x2 ordered dither transition
                    phase = (y - y0) / max(1, (y1 - y0))
                    bayer = ((((x & 1) ^ (y & 1)) * 2) + (y & 1)) / 4.0
                    d.point([(x, y)], fill=spal[c1 if phase > bayer else c0])

    # Radiant Grand Line Sun with Warm Golden Concentric Halo (x=134, y=68)
    sx, sy = 134, 68
    d.ellipse([sx - 26, sy - 26, sx + 26, sy + 26], fill=spal[3])
    d.ellipse([sx - 20, sy - 20, sx + 20, sy + 20], fill=spal[4])
    d.ellipse([sx - 15, sy - 15, sx + 15, sy + 15], fill=spal[5])
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=spal[12])
    d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=spal[13])
    d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=spal[14])

    # Painterly Sword of Mana Cumulonimbus Cloud Banks (cool lavender underbelly -> warm cream crown!)
    def draw_cumulonimbus(puffs_deep, puffs_sh, puffs_mid, puffs_lit, puffs_rim):
        for cx, cy, rx, ry in puffs_deep:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=spal[7])
        for cx, cy, rx, ry in puffs_sh:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=spal[8])
        for cx, cy, rx, ry in puffs_mid:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=spal[9])
        for cx, cy, rx, ry in puffs_lit:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=spal[10])
        for cx, cy, rx, ry in puffs_rim:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=spal[11])

    # Towering Cloud Pillar 1 (West/NW, x=54)
    draw_cumulonimbus(
        [(26, 118, 22, 8), (54, 116, 28, 10), (82, 118, 20, 8)],
        [(25, 114, 21, 9), (54, 111, 27, 11), (81, 114, 19, 8), (52, 95, 22, 13)],
        [(24, 110, 19, 8), (53, 106, 25, 10), (80, 111, 17, 7), (52, 88, 20, 13), (42, 73, 14, 11), (63, 75, 13, 10)],
        [(23, 107, 16, 6), (52, 102, 21, 8),  (78, 108, 14, 5), (52, 83, 17, 10), (42, 69, 12, 9),  (62, 71, 11, 8), (52, 59, 11, 8)],
        [(54, 56, 8, 5),   (64, 68, 7, 5),    (56, 79, 10, 6),  (44, 65, 6, 4)]
    )

    # Towering Cloud Pillar 2 (East/SE, x=204)
    draw_cumulonimbus(
        [(174, 118, 20, 8), (204, 116, 26, 10), (230, 119, 18, 7)],
        [(174, 114, 19, 8), (204, 111, 25, 10), (230, 115, 17, 7), (206, 95, 20, 12)],
        [(174, 110, 17, 7), (204, 106, 23, 9),  (230, 112, 15, 6), (206, 89, 18, 11), (197, 75, 13, 10), (215, 77, 12, 9)],
        [(175, 107, 14, 5), (204, 102, 19, 7),  (229, 109, 12, 5), (206, 84, 15, 9),  (197, 71, 11, 8),  (214, 73, 10, 7), (205, 62, 10, 7)],
        [(202, 59, 7, 4),   (194, 69, 6, 4),    (200, 80, 9, 5)]
    )

    # Low Distant Horizon Cloud Shelf (y=118..126) tying the 360-deg panorama seamlessly!
    for hx in (4, 112, 152, 248):
        d.ellipse([hx - 14, 117, hx + 14, 125], fill=spal[9])
        d.ellipse([hx - 11, 115, hx + 11, 122], fill=spal[10])
        d.ellipse([hx - 7, 114, hx + 7, 119], fill=spal[11])

    # Crisp Distant Soaring Seagull / News Coo Silhouettes
    for bx, by in [(98, 60), (108, 55), (117, 62), (164, 56), (173, 61)]:
        d.line([(bx - 4, by + 1), (bx - 1, by - 1), (bx, by)], fill=spal[15], width=1)
        d.line([(bx, by), (bx + 1, by - 1), (bx + 4, by + 1)], fill=spal[15], width=1)

    # Seamlessly transition tile row y=128..255 into Bank 1 (y=128..129 = horizon pearl mist spal[28], y=130..255 = ocean!)
    dl_sky.rectangle([0, 128, 255, 255], fill=2)  # Bank 1 cleanly from exact tile boundary y=128!
    d.rectangle([0, 128, 255, 129], fill=spal[28])
    for y0, y1, ci in [(130, 144, 27), (144, 162, 26), (162, 186, 25), (186, 216, 24), (216, 255, 23)]:
        d.rectangle([0, y0, 255, y1], fill=spal[ci])
    d.line([(0, 130), (255, 130)], fill=spal[29])
    # Warm golden sunpath reflection shimmering on the horizon right beneath the sun (x=134)!
    for sy_g, half_w in ((131, 16), (133, 13), (135, 10), (137, 7)):
        d.line([(sx - half_w, sy_g), (sx + half_w, sy_g)], fill=spal[31])
        d.line([(sx - half_w // 2, sy_g), (sx + half_w // 2, sy_g)], fill=spal[29])

    save_bg_4bpp_multibank("bg_sailing_sky", sky, spal, bank_lock_img=lock_sky, allow_transparent=False, max_tiles=240)

    # -------------------------------------------------------------------------
    # 2. ANIMATED PERSPECTIVE GRAND LINE OCEAN (256x256, 4bpp Bank 1, <= 96 tiles!)
    # Uses LIVE animated palette slots 17..22 so the whole ocean shimmers & rolls!
    # -------------------------------------------------------------------------
    ocean = Image.new("RGB", (256, 256), TRANS_KEY)
    lock_oc = Image.new("L", (256, 256), 2)  # Pure Bank 1!
    do = ImageDraw.Draw(ocean)

    # Sparkling sunlit horizon rim (y=130..132, 100% opaque -> zero magenta pinholes!)
    do.rectangle([0, 130, 255, 132], fill=spal[20])
    do.line([(0, 130), (255, 130)], fill=spal[22])
    do.line([(0, 131), (255, 131)], fill=spal[21])
    for x in range(0, 256, 8):
        do.line([(x + 1, 132), (x + 5, 132)], fill=spal[21])

    # Band 1: Far Sunlit Turquoise Horizon Shimmer (y=133..145)
    do.rectangle([0, 133, 255, 145], fill=spal[20])
    for y in range(134, 145, 4):
        for x in range(0, 256, 8):
            ox_w = (x + ((y >> 2) & 1) * 4) & 255
            do.line([(ox_w + 1, y), (ox_w + 5, y)], fill=spal[21])
            do.point([(ox_w + 3, y)], fill=spal[22])
            do.line([(ox_w, y + 2), (ox_w + 6, y + 2)], fill=spal[19])

    # Band 2: Mid-Far Sparkling Azure Swells (y=146..165)
    do.rectangle([0, 146, 255, 165], fill=spal[19])
    for y in range(147, 165, 4):
        for x in range(0, 256, 16):
            ox_w = (x + ((y >> 2) & 1) * 8) & 255
            do.line([(ox_w + 2, y), (ox_w + 12, y)], fill=spal[20])
            do.line([(ox_w + 4, y - 1), (ox_w + 9, y - 1)], fill=spal[21])
            do.point([(ox_w + 6, y - 1)], fill=spal[22])
            do.line([(ox_w + 1, y + 2), (ox_w + 13, y + 2)], fill=spal[18])

    # Band 3: Mid Ocean Rolling Sword of Mana Waves (y=166..193)
    do.rectangle([0, 166, 255, 193], fill=spal[25])
    for y in range(168, 193, 8):
        for x in range(0, 256, 32):
            ox_w = (x + ((y >> 3) & 1) * 16) & 255
            do.line([(ox_w + 2, y), (ox_w + 26, y)], fill=spal[19], width=2)
            do.line([(ox_w + 5, y - 1), (ox_w + 21, y - 1)], fill=spal[20], width=1)
            do.line([(ox_w + 9, y - 2), (ox_w + 16, y - 2)], fill=spal[21], width=1)
            do.point([(ox_w + 12, y - 2)], fill=spal[22])
            do.line([(ox_w + 1, y + 3), (ox_w + 28, y + 3)], fill=spal[18], width=1)
            do.line([(ox_w + 4, y + 4), (ox_w + 22, y + 4)], fill=spal[30], width=1)

    # Band 4: Foreground Deep Grand Line Swells (y=194..255)
    do.rectangle([0, 194, 255, 255], fill=spal[24])
    for y in range(197, 255, 8):
        for x in range(0, 256, 32):
            ox_w = (x + ((y >> 3) & 1) * 16) & 255
            do.line([(ox_w + 2, y), (ox_w + 28, y)], fill=spal[25], width=2)
            do.line([(ox_w + 5, y - 1), (ox_w + 23, y - 1)], fill=spal[19], width=1)
            do.line([(ox_w + 9, y - 2), (ox_w + 17, y - 2)], fill=spal[20], width=1)
            do.line([(ox_w + 11, y - 3), (ox_w + 15, y - 3)], fill=spal[21], width=1)
            do.line([(ox_w + 1, y + 3), (ox_w + 29, y + 3)], fill=spal[17], width=1)
            do.line([(ox_w + 3, y + 4), (ox_w + 25, y + 4)], fill=spal[23], width=1)

    save_bg_4bpp_multibank("bg_tps_ocean", ocean, spal, bank_lock_img=lock_oc, allow_transparent=True, max_tiles=96)

    # -------------------------------------------------------------------------
    # 3. TOWERING PAINTERLY RED LINE CONTINENT CLIFF WALL (256x256, 4bpp Bank 2)
    # -------------------------------------------------------------------------
    rl_half = Image.new("RGB", (128, 256), TRANS_KEY)
    dr = ImageDraw.Draw(rl_half)
    # Dramatic jagged Red Line skyline silhouette
    ridge = [
        (0, 78), (12, 68), (24, 72), (38, 62), (52, 66), (66, 58),
        (82, 68), (96, 62), (112, 70), (127, 78), (127, 255), (0, 255)
    ]
    dr.polygon(ridge, fill=spal[36])
    # Sunlit mesa top-rim highlight & dark canyon silhouette line
    dr.line(ridge[:10], fill=spal[33], width=2)
    dr.line([(x, y + 2) for x, y in ridge[:10]], fill=spal[39], width=2)
    dr.line([(x, y + 4) for x, y in ridge[:10]], fill=spal[38], width=1)

    # Sculpted Vertical Cliff Buttresses (sunlit burnt-sienna left face + cool purple-crimson shadowed right face!)
    buttresses = [
        (8, 18, 68, 37, 34),
        (34, 20, 62, 38, 40),
        (60, 22, 58, 37, 34),
        (90, 18, 62, 38, 40),
        (110, 14, 70, 37, 34),
    ]
    for bx, bw, by, lit_c, sh_c in buttresses:
        mid_x = bx + (bw * 3) // 5
        dr.polygon([(bx, by + 4), (mid_x, by + 1), (mid_x, 255), (bx, 255)], fill=spal[lit_c])
        dr.polygon([(mid_x, by + 1), (bx + bw, by + 6), (bx + bw, 255), (mid_x, 255)], fill=spal[sh_c])
        dr.line([(bx, by + 4), (bx, 255)], fill=spal[39])
        dr.line([(mid_x, by + 1), (mid_x, 255)], fill=spal[33])

    # Stratified Grand Line Geological Sandstone Bands across the sheer cliff face
    for ty, c_hi, c_lo in [(92, 43, 41), (110, 42, 35), (128, 43, 41), (148, 42, 34), (172, 41, 33)]:
        dr.line([(0, ty), (127, ty)], fill=spal[c_hi], width=2)
        dr.line([(0, ty + 2), (127, ty + 2)], fill=spal[c_lo], width=1)

    # Atmospheric mist band hugging the base of the Red Line & drifting mid-cliff cloud ribbons!
    for cx, cy, rx in ((28, 88, 22), (94, 84, 20), (62, 118, 24)):
        dr.ellipse([cx - rx, cy - 3, cx + rx, cy + 5], fill=spal[44])
        dr.ellipse([cx - rx + 3, cy - 4, cx + rx - 3, cy + 3], fill=spal[45])
        dr.ellipse([cx - rx + 7, cy - 5, cx + rx - 7, cy + 1], fill=spal[46])

    rl = Image.new("RGB", (256, 256), TRANS_KEY)
    rl.paste(rl_half, (0, 0))
    rl.paste(rl_half, (128, 0))
    lock_rl = Image.new("L", (256, 256), 3)  # Pure Bank 2!
    save_bg_4bpp_multibank("bg_red_line", rl, spal, bank_lock_img=lock_rl, allow_transparent=True, max_tiles=180)

    # -------------------------------------------------------------------------
    # 4. LORD OF THE COAST BATTLE SEA LAYER (512x256, 4bpp Bank 1 -> LIVE ANIMATED!)
    # -------------------------------------------------------------------------
    sea = Image.new("RGB", (512, 256), TRANS_KEY)
    lock_sea = Image.new("L", (512, 256), 2)  # Pure Bank 1!
    ds = ImageDraw.Draw(sea)

    for y0, y1, ci in [(132, 146, 20), (146, 166, 26), (166, 192, 25), (192, 224, 24), (224, 255, 23)]:
        ds.rectangle([0, y0, 511, y1], fill=spal[ci])
    ds.line([(0, 132), (511, 132)], fill=spal[22])
    ds.line([(0, 133), (511, 133)], fill=spal[21])

    # Layered rolling wave crests using animated slots 17..22 so Sea King battle ocean shimmers!
    for y, wlen, step in [(138, 12, 32), (154, 16, 32), (174, 22, 64), (198, 30, 64), (226, 38, 64)]:
        for x in range(0, 512, step):
            ox_w = (x + ((y // 8) % 2) * (step // 2)) % 512
            if ox_w + wlen < 512:
                ds.line([(ox_w, y), (ox_w + wlen, y)], fill=spal[20], width=2)
                ds.line([(ox_w + 3, y - 1), (ox_w + wlen - 4, y - 1)], fill=spal[21], width=1)
                ds.line([(ox_w + 6, y - 2), (ox_w + wlen - 8, y - 2)], fill=spal[22], width=1)
                ds.line([(ox_w + 2, y + 3), (ox_w + wlen + 1, y + 3)], fill=spal[18], width=1)
                ds.line([(ox_w + 4, y + 4), (ox_w + wlen - 2, y + 4)], fill=spal[30], width=1)

    save_bg_4bpp_multibank("bg_sailing_sea", sea, spal, bank_lock_img=lock_sea, allow_transparent=True, max_tiles=160)


def generate_water_7_sea_128():
    """128x64 Panoramic Anime Water 7 (City of Water) from the Sea:
    - Elevated stepped limestone/marble terraces & cascading waterfalls pouring down to the sea
    - Galley-La HQ domed palace, Dock 1 drydock arch & slipway cranes
    - South harbor pier & sparkling turquoise surf foam
    """
    pal = [
        TRANS_KEY,       # 0 transparent
        (248, 248, 244), # 1 sunlit white marble / foam crest
        (216, 212, 198), # 2 sunlit travertine / terrace wall
        (172, 174, 186), # 3 shaded limestone / pier timber
        (112, 116, 140), # 4 deep masonry shadow / timber dark
        (56, 152, 216),  # 5 cerulean roof / arch / canal mid
        (32, 96, 168),   # 6 deep royal-blue roof / canal shade
        (136, 216, 240), # 7 bright aquamarine cascade / foam
        (208, 104, 64),  # 8 terracotta roof accent
        (144, 88, 48),   # 9 warm oak pier / crane timber
        (248, 208, 72),  # 10 antique brass dome finial / lamp gold
        (88, 168, 76),   # 11 terrace meadow / cypress mid
        (48, 112, 64),   # 12 terrace greenery shade
        (168, 232, 248), # 13 waterline surf collar
        (192, 224, 244), # 14 distant mist / stone highlight
        (32, 24, 48),    # 15 crisp plum-indigo ink outline
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Tier 3 / Summit Crown: Galley-La HQ Dome & Stepped Terraces
    d.polygon([(24, 48), (44, 24), (84, 24), (104, 48)], fill=pal[2], outline=pal[15])
    d.rectangle([52, 18, 76, 30], fill=pal[1], outline=pal[15])
    d.ellipse([50, 8, 78, 22], fill=pal[5], outline=pal[15])
    d.arc([54, 9, 74, 20], start=275, end=85, fill=pal[6], width=2)
    d.ellipse([61, 4, 67, 10], fill=pal[10], outline=pal[15])

    # Dock 1 Arched Hangar & Slipway Cranes (right side)
    d.rectangle([86, 26, 110, 46], fill=pal[2], outline=pal[15])
    d.polygon([(84, 27), (98, 18), (112, 27)], fill=pal[5], outline=pal[15])
    d.line([(114, 12), (114, 46)], fill=pal[9], width=2)
    d.line([(114, 15), (96, 22)], fill=pal[10], width=2)

    # Terracotta & Blue Venetian City Buildings along Mid Tier
    for hx, hy, hw, hh, rc in [
        (18, 36, 10, 12, 8), (28, 34, 10, 14, 5), (38, 36, 10, 12, 8),
        (78, 36, 10, 12, 5), (88, 34, 10, 14, 8), (98, 37, 9, 11, 5)
    ]:
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=pal[1], outline=pal[15])
        d.polygon([(hx - 1, hy + 1), (hx + hw // 2, hy - 5), (hx + hw + 1, hy + 1)], fill=pal[rc], outline=pal[15])
        d.point([(hx + 2, hy + 4), (hx + hw - 3, hy + 4)], fill=pal[10])

    # Stepped Lower Seawall & Downward Fountain Cascades pouring into the Sea
    d.polygon([(6, 56), (16, 42), (112, 42), (122, 56)], fill=pal[3], outline=pal[15])
    d.rectangle([12, 46, 116, 54], fill=pal[2], outline=pal[15])
    for wx in (44, 62, 80):
        d.polygon([(wx - 4, 34), (wx + 4, 34), (wx + 7, 58), (wx - 7, 58)], fill=pal[5], outline=pal[15])
        d.line([(wx, 35), (wx, 57)], fill=pal[7], width=2)
        d.line([(wx - 2, 38), (wx - 2, 56)], fill=pal[1], width=1)

    # South Arrival Wooden Pier + Surf Foam
    d.rectangle([56, 54, 72, 59], fill=pal[9], outline=pal[15])
    d.rectangle([4, 58, 124, 62], fill=pal[13])
    d.line([(8, 58), (120, 58)], fill=pal[1])

    _save_sea_pano_pair("water_7_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Water 7 Sea View (water_7_sea_l + water_7_sea_r)")

def build_iso_water_7_1536(_legacy_pal=None):
    """Water 7 (City of Water) — 1536x1536 Dual-Layer 4bpp Isometric 2.5D:
    - Exact 8x8 tile-grid-aligned stepped terraces (z = 8, 24, 40, 56) for zero tile-reduction artifacts
    - Towering ~108px (4-tier) carved white marble & turquoise Summit Fountain monument
    - Bank-pure Venetian houses (cerulean-roof ivory villas & terracotta-roof stucco houses)
    - Continuous marble-curbed canals, foaming waterfalls, wide arched bridges & wide marble staircases
    - 100% 11x9 player-hitbox verified free-roam connectivity across every tier, bridge, stair & plaza.
    """
    WATER_7_SPAWN_WX = -48
    WATER_7_SPAWN_WY = 280
    pal = make_mana_island_palette("shells")
    W, H = 1536, 1536
    ox, oy = 768, 120
    uc, vc = 44, 44

    def iso_w7(u, v, z_elev=0):
        return (ox + (u - v) * 16, oy + (u + v) * 8 - z_elev)

    def rad_r(u, v):
        return math.hypot(u - uc, v - vc)

    def tier_lv(u, v):
        r = rad_r(u, v)
        if r <= 6.5:
            return 4
        if r <= 13.2:
            return 3
        if r <= 19.6:
            return 2
        if r <= 25.6:
            return 1
        return 0

    def tier_z(t):
        # Exact multiples of 8 -> 100% phase-locked to GBA 8x8 tiles!
        return {0: 0, 1: 8, 2: 24, 3: 40, 4: 56}.get(t, 0)

    def is_stream(u, v):
        """Continuous gap-free diagonal canal channels along u-v=0 and u+v=88."""
        r = rad_r(u, v)
        if r < 3.0 or r > 26.0:
            return False
        du = u - uc
        dv = v - vc
        return abs(du - dv) <= 1 or abs(du + dv) <= 1

    def is_stair(u, v):
        """Wide 3-tile (48px) cardinal marble staircases connecting all 4 terraces."""
        r = rad_r(u, v)
        du = abs(u - uc)
        dv = abs(v - vc)
        on_ax = (du <= 1 and dv <= 25) or (dv <= 1 and du <= 25)
        if not on_ax:
            return False
        return (4.5 <= r <= 8.6) or (11.0 <= r <= 15.1) or (17.5 <= r <= 21.6)

    def is_bridge_span(u, v):
        """Wide 3.5-tile arched Venetian footbridges spanning all 4 radial canals on Tiers 1, 2 & 3."""
        if not is_stream(u, v):
            return False
        r = rad_r(u, v)
        return (7.4 <= r <= 12.2) or (13.8 <= r <= 18.6) or (19.8 <= r <= 24.8)

    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    south_pier = {(u, v) for u in range(55, 60) for v in range(59, 68)}
    dock1_slip = {(u, v) for u in range(59, 64) for v in range(30, 34)}
    land = set()
    for u in range(15, 70):
        for v in range(15, 70):
            if rad_r(u, v) <= 25.6:
                land.add((u, v))
    land |= south_pier | dock1_slip
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    def eff_tier(u, v):
        if (u, v) in south_pier or (u, v) in dock1_slip:
            return 1
        return tier_lv(u, v)

    # Handcrafted 16x8 phase-invariant stone & water swatches
    sw_travertine, _ = _make_mana_terrain_16x8("cobble", pal, "shells")
    sw_marble, _     = _make_mana_terrain_16x8("marble", pal, "shells")
    sw_plank, _      = _make_mana_terrain_16x8("plank",  pal, "shells")
    sw_canal, _      = _make_mana_terrain_16x8("pool",   pal, "shells")
    sw_grass, _      = _make_mana_terrain_16x8("grass",  pal, "shells")

    # 1. Stepped Limestone Terrace Risers, Buttresses & Foaming Waterfall Cascades (Base BG)
    for (u, v) in sorted_land:
        t_here = eff_tier(u, v)
        z_here = tier_z(t_here)
        cx, cy = iso_w7(u, v, z_here)

        # South-West face (u, v + 1)
        t_v = eff_tier(u, v + 1)
        z_v = tier_z(t_v)
        if (u, v + 1) not in land or z_here > z_v:
            riser_h = (z_here - z_v) + (16 if (u, v + 1) not in land else 0)
            w_drop = is_stream(u, v) and (is_stream(u, v + 1) or (u, v + 1) not in land)
            f_col = pal[20] if w_drop else pal[68]
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 8 + riser_h), (cx - 16, cy + riser_h)],
                      fill=f_col, outline=pal[65] if not w_drop else pal[25])
            dl_bg.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 8 + riser_h), (cx - 16, cy + riser_h)],
                          fill=2 if w_drop else 5)
            if w_drop:
                d.line([(cx - 12, cy + 2), (cx - 12, cy + 2 + riser_h)], fill=pal[24], width=2)
                d.line([(cx - 7, cy + 5), (cx - 7, cy + 5 + riser_h)], fill=pal[22], width=2)
                d.line([(cx - 3, cy + 7), (cx - 3, cy + 7 + riser_h)], fill=pal[24], width=1)
                by_s = cy + 8 + riser_h
                d.ellipse([cx - 18, by_s - 4, cx + 4, by_s + 5], fill=pal[23])
                d.ellipse([cx - 14, by_s - 2, cx, by_s + 3], fill=pal[24])
            else:
                d.line([(cx - 15, cy + 1), (cx - 1, cy + 8)], fill=pal[69], width=2)
                for by in range(8, riser_h, 8):
                    d.line([(cx - 15, cy + by), (cx - 1, cy + 8 + by)], fill=pal[66], width=1)
                d.line([(cx - 8, cy + 5), (cx - 8, cy + 4 + riser_h)], fill=pal[67], width=2)
            if (u, v + 1) not in land:
                d.line([(cx - 16, cy + riser_h), (cx, cy + 8 + riser_h)], fill=pal[24], width=2)
                d.line([(cx - 15, cy + riser_h + 2), (cx - 1, cy + 10 + riser_h)], fill=pal[23], width=1)

        # South-East face (u + 1, v)
        t_u = eff_tier(u + 1, v)
        z_u = tier_z(t_u)
        if (u + 1, v) not in land or z_here > z_u:
            riser_h = (z_here - z_u) + (16 if (u + 1, v) not in land else 0)
            w_drop = is_stream(u, v) and (is_stream(u + 1, v) or (u + 1, v) not in land)
            f_col = pal[19] if w_drop else pal[67]
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + riser_h), (cx, cy + 8 + riser_h)],
                      fill=f_col, outline=pal[65] if not w_drop else pal[25])
            dl_bg.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + riser_h), (cx, cy + 8 + riser_h)],
                          fill=2 if w_drop else 5)
            if w_drop:
                d.line([(cx + 4, cy + 6), (cx + 4, cy + 6 + riser_h)], fill=pal[24], width=2)
                d.line([(cx + 9, cy + 4), (cx + 9, cy + 4 + riser_h)], fill=pal[22], width=2)
                d.line([(cx + 13, cy + 2), (cx + 13, cy + 2 + riser_h)], fill=pal[23], width=1)
                by_s = cy + 8 + riser_h
                d.ellipse([cx - 4, by_s - 4, cx + 18, by_s + 5], fill=pal[23])
                d.ellipse([cx, by_s - 2, cx + 14, by_s + 3], fill=pal[24])
            else:
                d.line([(cx + 1, cy + 8), (cx + 15, cy + 1)], fill=pal[68], width=2)
                for by in range(8, riser_h, 8):
                    d.line([(cx + 1, cy + 8 + by), (cx + 15, cy + by)], fill=pal[66], width=1)
                d.line([(cx + 8, cy + 5), (cx + 8, cy + 4 + riser_h)], fill=pal[66], width=2)
            if (u + 1, v) not in land:
                d.line([(cx, cy + 8 + riser_h), (cx + 16, cy + riser_h)], fill=pal[23], width=2)
                d.line([(cx + 1, cy + 9 + riser_h), (cx + 15, cy + 1 + riser_h)], fill=pal[21], width=1)

    # 2. Handcrafted Terrace Flagstone Surfaces, Continuous Marble-Curbed Canals, Stairs & Bridges
    bg_px = img.load()
    lb_px = lock_bg.load()

    def blit_textured_diamond(cx, cy, sw_img, lock_val, border_col=None):
        sp = sw_img.load()
        for dy in range(-8, 9):
            hw = 16 - abs(dy) * 2
            yy = cy + dy
            if yy < 0 or yy >= H:
                continue
            ym = yy & 7
            for dx in range(-hw, hw + 1):
                xx = cx + dx
                if 0 <= xx < W:
                    if border_col is not None and (abs(dx) >= hw - 1):
                        bg_px[xx, yy] = border_col
                    else:
                        bg_px[xx, yy] = sp[xx & 15, ym]
                    lb_px[xx, yy] = lock_val

    for (u, v) in sorted_land:
        t_here = eff_tier(u, v)
        z_here = tier_z(t_here)
        cx, cy = iso_w7(u, v, z_here)

        if (u, v) in south_pier or (u, v) in dock1_slip:
            blit_textured_diamond(cx, cy, sw_plank, 4)
            if (u, v + 1) not in south_pier and (u, v + 1) not in dock1_slip:
                d.line([(cx - 16, cy), (cx, cy + 8)], fill=pal[50], width=2)
            if (u + 1, v) not in south_pier and (u + 1, v) not in dock1_slip:
                d.line([(cx, cy + 8), (cx + 16, cy)], fill=pal[50], width=2)
            cd.polygon([(cx, cy - 9), (cx + 17, cy), (cx, cy + 9), (cx - 17, cy)], fill=0)
        elif is_stream(u, v):
            if is_bridge_span(u, v):
                # Continuous arched Venetian timber-and-marble canal footbridge (Bank 3, 100% tile-clean!)
                blit_textured_diamond(cx, cy, sw_plank, 4)
                if not is_bridge_span(u, v + 1):
                    d.line([(cx - 16, cy), (cx, cy + 8)], fill=pal[62], width=2)
                if not is_bridge_span(u, v - 1):
                    d.line([(cx, cy - 8), (cx + 16, cy)], fill=pal[62], width=2)
                if not is_bridge_span(u + 1, v):
                    d.line([(cx, cy + 8), (cx + 16, cy)], fill=pal[62], width=2)
                if not is_bridge_span(u - 1, v):
                    d.line([(cx - 16, cy), (cx, cy - 8)], fill=pal[62], width=2)
                cd.polygon([(cx, cy - 9), (cx + 17, cy), (cx, cy + 9), (cx - 17, cy)], fill=0)
            else:
                # Continuous shimmering canal water with whitewater ripples & foam sparkles
                blit_textured_diamond(cx, cy, sw_canal, 2)
                d.line([(cx - 8, cy - 2), (cx + 6, cy + 2)], fill=pal[24], width=2)
                d.line([(cx - 4, cy + 3), (cx + 6, cy - 2)], fill=pal[21], width=1)
                if ((u + v) & 1) == 0:
                    d.point([(cx - 2, cy - 3), (cx + 4, cy + 1)], fill=pal[22])
                # Carved white limestone canal curbs along bank edges
                if not is_stream(u, v + 1) and (u, v + 1) in land:
                    d.line([(cx - 16, cy), (cx, cy + 8)], fill=pal[31], width=2)
                if not is_stream(u + 1, v) and (u + 1, v) in land:
                    d.line([(cx, cy + 8), (cx + 16, cy)], fill=pal[31], width=2)
                if not is_stream(u, v - 1) and (u, v - 1) in land:
                    d.line([(cx, cy - 8), (cx + 16, cy)], fill=pal[31], width=2)
                if not is_stream(u - 1, v) and (u - 1, v) in land:
                    d.line([(cx - 16, cy), (cx, cy - 8)], fill=pal[31], width=2)
        elif is_stair(u, v):
            blit_textured_diamond(cx, cy, sw_marble, 5)
            for si in (-4, 0, 4):
                d.line([(cx - 11, cy + si - 3), (cx + 11, cy + si + 3)], fill=pal[66], width=1)
                d.line([(cx - 11, cy + si - 4), (cx + 11, cy + si + 2)], fill=pal[69], width=1)
            # Carve generous vertical overlap so 16px tier step transitions smoothly with 0 collision gap!
            cd.polygon([(cx, cy - 12), (cx + 18, cy + 4), (cx, cy + 18), (cx - 18, cy + 4)], fill=0)
        else:
            r_here = rad_r(u, v)
            if t_here in (3, 4):
                blit_textured_diamond(cx, cy, sw_marble, 5)
            elif t_here == 2 and r_here >= 17.8 and ((u + v) % 2 == 0):
                blit_textured_diamond(cx, cy, sw_grass, 1)
            else:
                blit_textured_diamond(cx, cy, sw_travertine, 3)

            # Crisp white marble harbor seawall rim along outer island perimeter
            if (u, v + 1) not in land:
                d.line([(cx - 16, cy), (cx, cy + 8)], fill=pal[69], width=2)
                dl_bg.line([(cx - 16, cy), (cx, cy + 8)], fill=5, width=2)
            if (u + 1, v) not in land:
                d.line([(cx, cy + 8), (cx + 16, cy)], fill=pal[68], width=2)
                dl_bg.line([(cx, cy + 8), (cx + 16, cy)], fill=5, width=2)

            # Keep only outermost 1-tile seawall edge solid; interior promenade is 100% smooth & snag-free!
            if r_here <= 25.1:
                cd.polygon([(cx, cy - 9), (cx + 17, cy), (cx, cy + 9), (cx - 17, cy)], fill=0)

        # Carved White Marble Terrace Balustrades along inner terrace ledges (non-stair, non-canal)
        if not is_stream(u, v) and not is_stair(u, v) and (u, v) not in south_pier and (u, v) not in dock1_slip:
            if t_here > t_v and (u, v + 1) in land and not is_stair(u, v + 1):
                d.line([(cx - 15, cy - 3), (cx - 1, cy + 4)], fill=pal[69], width=2)
                d.line([(cx - 15, cy - 1), (cx - 1, cy + 6)], fill=pal[66], width=1)
                dl_bg.rectangle([cx - 16, cy - 5, cx + 1, cy + 8], fill=5)
            if t_here > t_u and (u + 1, v) in land and not is_stair(u + 1, v):
                d.line([(cx + 1, cy + 4), (cx + 15, cy - 3)], fill=pal[68], width=2)
                d.line([(cx + 1, cy + 6), (cx + 15, cy - 1)], fill=pal[66], width=1)
                dl_bg.rectangle([cx, cy - 5, cx + 16, cy + 8], fill=5)

    # 3. Unified Depth-Sorted 3D Structures
    objs = []

    # A. Towering ~108px (~2cm) 4-Tier Aqua-Laguna Summit Fountain at Center of Tier 4 (u=44, v=44)
    def draw_summit_fountain():
        z_top = tier_z(4)
        fcx, fcy = iso_w7(uc, vc, z_top)  # Exact (768, 768) -> 8x8 tile-aligned!
        # Grounded carved white marble pool rim (Bank 4) + turquoise water pool (Bank 1) on BG
        d.ellipse([fcx - 42, fcy - 20, fcx + 42, fcy + 20], fill=pal[69], outline=pal[65])
        d.ellipse([fcx - 38, fcy - 18, fcx + 38, fcy + 18], fill=pal[67], outline=pal[65])
        d.ellipse([fcx - 33, fcy - 15, fcx + 33, fcy + 15], fill=pal[20], outline=pal[25])
        d.ellipse([fcx - 23, fcy - 10, fcx + 23, fcy + 10], fill=pal[21], outline=pal[24])
        d.ellipse([fcx - 12, fcy - 5, fcx + 12, fcy + 5], fill=pal[24])
        dl_bg.ellipse([fcx - 34, fcy - 16, fcx + 34, fcy + 16], fill=2)

        # Towering 4-tier sculpted marble & turquoise water spire on FG (100% Bank 3 lk=4, zero corruption!)
        # Bank 3 colors: 49=ink, 62=sunlit white marble, 60=shaded marble, 55..58=cerulean/aqua, 61=turquoise, 63=gold
        tiers = [
            # (bowl_y, rx, ry, col_w, col_top_y, col_bot_y, drop_y)
            (fcy - 28, 26, 11, 8, fcy - 26, fcy + 4,  fcy + 2),
            (fcy - 54, 20,  9, 6, fcy - 52, fcy - 28, fcy - 28),
            (fcy - 78, 14,  6, 5, fcy - 76, fcy - 54, fcy - 54),
        ]
        for by, rx, ry, cw, cty, cby, drop_y in tiers:
            # Sculpted marble pedestal column (lit left half, shaded right half)
            dfg.rectangle([fcx - cw, cty, fcx + cw, cby], fill=pal[62], outline=pal[49])
            dfg.rectangle([fcx + 1, cty + 1, fcx + cw - 1, cby - 1], fill=pal[60])
            # Carved marble bowl underside & rim
            dfg.ellipse([fcx - rx, by - ry + 3, fcx + rx, by + ry + 4], fill=pal[60], outline=pal[49])
            dfg.ellipse([fcx - rx, by - ry, fcx + rx, by + ry], fill=pal[62], outline=pal[49])
            # Inner shimmering turquoise water basin
            dfg.ellipse([fcx - rx + 3, by - ry + 2, fcx + rx - 3, by + ry - 2], fill=pal[61], outline=pal[56])
            dfg.ellipse([fcx - rx + 7, by - ry + 4, fcx + rx - 7, by + ry - 4], fill=pal[58])
            # Cascading turquoise & white-foam water curtains pouring down to the tier below
            for sx_off, w_col in [(-rx + 5, pal[58]), (-cw - 3, pal[61]), (0, pal[62]), (cw + 2, pal[61]), (rx - 6, pal[57])]:
                dfg.line([(fcx + sx_off, by + ry - 1), (fcx + sx_off, drop_y)], fill=w_col, width=2)
                dfg.point([(fcx + sx_off, drop_y)], fill=pal[62])

        # Top Crown Urn + High Jet Plume + Golden Aqua-Laguna Sun Emblem (reaches fcy - 110 -> ~110px tall!)
        dfg.rectangle([fcx - 4, fcy - 92, fcx + 4, fcy - 78], fill=pal[62], outline=pal[49])
        dfg.rectangle([fcx + 1, fcy - 91, fcx + 3, fcy - 79], fill=pal[60])
        dfg.ellipse([fcx - 8, fcy - 95, fcx + 8, fcy - 89], fill=pal[62], outline=pal[49])
        # High vertical turquoise & white water geyser plume
        dfg.polygon([(fcx - 7, fcy - 92), (fcx, fcy - 110), (fcx + 7, fcy - 92)], fill=pal[61], outline=pal[49])
        dfg.line([(fcx - 3, fcy - 93), (fcx - 1, fcy - 106)], fill=pal[58], width=2)
        dfg.line([(fcx + 2, fcy - 93), (fcx + 1, fcy - 105)], fill=pal[62], width=1)
        # Golden Aqua-Laguna Sun Finial at apex
        dfg.ellipse([fcx - 4, fcy - 114, fcx + 4, fcy - 106], fill=pal[63], outline=pal[49])
        dfg.point([(fcx - 1, fcy - 111)], fill=pal[62])

        dl_fg.rectangle([fcx - 30, fcy - 116, fcx + 30, fcy + 14], fill=4)
        cd.ellipse([fcx - 38, fcy - 18, fcx + 38, fcy + 18], fill=255)

    objs.append(((uc + vc) * 8 - tier_z(4), draw_summit_fountain))

    # B. Bank-Pure Venetian House Builder (Bank 3 for Blue Roofs, Bank 4 for Terracotta Roofs)
    def draw_w7_house(hu, hv, du, dv, h_px, z_off, rb, ws, rdir, extras=()):
        nx, ny = iso_w7(hu, hv, z_off)
        ex, ey = iso_w7(hu + du, hv, z_off)
        sx, sy = iso_w7(hu + du, hv + dv, z_off)
        wx, wy = iso_w7(hu, hv + dv, z_off)
        d.polygon([(ex, ey), (ex + 16, ey + 8), (sx + 16, sy + 8), (sx, sy)], fill=pal[46])

        if rb == 3:
            # 100% Bank 3 (48..63) Venetian Ivory-Marble & Cerulean House
            c_l, c_r, c_pl, c_ink = pal[62], pal[60], pal[51], pal[49]
            d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=c_l, outline=c_ink)
            d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=c_r, outline=c_ink)
            d.polygon([(wx, wy), (sx, sy), (sx, sy - 4), (wx, wy - 4)], fill=c_pl, outline=c_ink)
            d.polygon([(sx, sy), (ex, ey), (ex, ey - 4), (sx, sy - 4)], fill=c_pl, outline=c_ink)
            d.line([(wx + 1, wy - h_px + 1), (sx - 1, sy - h_px + 1)], fill=c_ink, width=2)
            d.line([(sx + 1, sy - h_px + 1), (ex - 1, ey - h_px + 1)], fill=c_ink, width=2)
            for dy_s in range(8, h_px - 3, 8):
                d.line([(wx + 1, wy - dy_s), (sx - 1, sy - dy_s)], fill=pal[60], width=1)
                d.line([(sx + 1, sy - dy_s), (ex - 1, ey - dy_s)], fill=pal[51], width=1)
            mx, my = (wx + sx) // 2, (wy + sy) // 2
            d.polygon([(mx - 5, my - 3), (mx + 4, my + 2), (mx + 4, my - 12), (mx - 5, my - 17)], fill=pal[52], outline=c_ink)
            d.point([(mx + 1, my - 7)], fill=pal[63])
            dl_bg.polygon([(wx - 1, wy - h_px), (sx, sy - h_px), (ex + 1, ey - h_px), (ex + 1, ey), (sx, sy), (wx - 1, wy)], fill=4)
            _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=8, glowing=True)
        else:
            # 100% Bank 4 (64..79) Warm Cream Stucco & Terracotta Roof House
            _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style=ws)
            _mana_draw_doorway(d, wx, wy, sx, sy, pal, arched=(h_px >= 38))
            dl_bg.polygon([(wx - 1, wy - h_px), (sx, sy - h_px), (ex + 1, ey - h_px), (ex + 1, ey), (sx, sy), (wx - 1, wy)], fill=5)
            _mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=8, glowing=True)

        mx0, my0, mx1, my1 = _mana_draw_scalloped_roof_fg(
            dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, 16, pal, roof_bank=rb, ridge_dir=rdir
        )
        _mana_attach_exterior_props(d, dfg, dl_bg, dl_fg, wx, wy, sx, sy, ex, ey, mx0, my0, mx1, my1, pal, extras=extras)
        mark_iso_prism_solid_px(cd, hu, hv, du, dv, 10, ox, oy - z_off, roof_pitch=0, top_margin=0)

    w7_houses = [
        # Tier 3 Upper Terrace (Galley-La HQ & Noble Venetian Villas)
        (34, 39, 2, 2, 40, tier_z(3), 3, "stone",   "ne_sw", ("chimney",)),
        (39, 34, 2, 2, 40, tier_z(3), 4, "stone",   "nw_se", ("chimney", "smoke")),
        (34, 47, 2, 2, 40, tier_z(3), 4, "plaster", "ne_sw", ("chimney", "flowerbox")),
        (47, 34, 2, 2, 40, tier_z(3), 3, "stone",   "nw_se", ("chimney",)),
        (47, 52, 2, 2, 40, tier_z(3), 3, "stone",   "ne_sw", ("chimney",)),
        (52, 47, 2, 2, 40, tier_z(3), 4, "plaster", "nw_se", ("chimney", "flowerbox")),
        # Tier 2 Mid Terrace (Venetian Market Plaza, Canal-side Cafes & Shops)
        (28, 38, 2, 2, 32, tier_z(2), 3, "stone",   "ne_sw", ("awning_blue",)),
        (38, 28, 2, 2, 32, tier_z(2), 4, "plaster", "nw_se", ("chimney", "ivy")),
        (28, 48, 2, 2, 32, tier_z(2), 4, "plaster", "ne_sw", ("awning_red", "flowerbox")),
        (48, 28, 2, 2, 32, tier_z(2), 3, "stone",   "nw_se", ("chimney",)),
        (38, 57, 3, 2, 32, tier_z(2), 4, "plaster", "nw_se", ("awning_red", "sign")),
        (57, 38, 2, 3, 32, tier_z(2), 3, "stone",   "ne_sw", ("awning_blue",)),
        (48, 57, 2, 2, 32, tier_z(2), 3, "stone",   "ne_sw", ("chimney",)),
        (57, 48, 2, 2, 32, tier_z(2), 4, "plaster", "nw_se", ("awning_red", "barrels")),
        # Tier 1 Lower Harbor (Franky Family House, Blue Station & Dockyard Workshops)
        (21, 46, 3, 2, 32, tier_z(1), 3, "stone",   "ne_sw", ("awning_blue",)),       # Blue Station!
        (46, 21, 2, 3, 32, tier_z(1), 4, "wood",    "nw_se", ("chimney", "barrels")),
        (31, 62, 3, 2, 32, tier_z(1), 4, "wood",    "nw_se", ("awning_red", "barrels")),
        (62, 31, 2, 3, 32, tier_z(1), 3, "stone",   "ne_sw", ("barrels",)),            # Galley-La Dock 1 Workshop!
        (49, 64, 2, 2, 32, tier_z(1), 4, "wood",    "nw_se", ("awning_red", "sign")),    # Franky Family House!
        (64, 49, 2, 2, 32, tier_z(1), 3, "stone",   "ne_sw", ("awning_blue",)),
    ]
    for hu, hv, du, dv, hh, zf, rb, ws, rdir, exs in w7_houses:
        for uu in range(hu, hu + du + 1):
            for vv in range(hv, hv + dv + 1):
                assert eff_tier(uu, vv) == eff_tier(hu, hv), f"House ({hu},{hv}) straddles tier cliff at ({uu},{vv})!"
                assert not is_stream(uu, vv) and not is_stair(uu, vv), f"House ({hu},{hv}) overlaps stream/stair at ({uu},{vv})!"
        depth_key = ((hu + du * 0.5) + (hv + dv * 0.5)) * 8 - zf
        objs.append((depth_key, lambda hu=hu, hv=hv, du=du, dv=dv, hh=hh, zf=zf, rb=rb, ws=ws, rdir=rdir, exs=exs:
                     draw_w7_house(hu, hv, du, dv, hh, zf, rb, ws, rdir, exs)))

    # C. Moored Venetian Yagara Gondolas in Canals & Harbor (on non-bridge canal tiles only!)
    def draw_yagara_gondola(gu, gv, z_off=0):
        gx, gy = iso_w7(gu, gv, z_off)
        d.ellipse([gx - 18, gy - 6, gx + 18, gy + 8], fill=pal[24])
        d.ellipse([gx - 15, gy - 4, gx + 15, gy + 6], fill=pal[23])
        d.polygon([(gx - 14, gy), (gx - 6, gy - 5), (gx + 10, gy - 5), (gx + 14, gy), (gx + 6, gy + 5), (gx - 8, gy + 5)],
                  fill=pal[120], outline=pal[113])
        d.line([(gx - 12, gy), (gx + 12, gy)], fill=pal[115], width=2)
        d.line([(gx - 14, gy), (gx - 16, gy - 6)], fill=pal[121], width=2)
        d.line([(gx + 14, gy), (gx + 16, gy - 6)], fill=pal[121], width=2)
        dl_bg.ellipse([gx - 19, gy - 8, gx + 19, gy + 9], fill=8)
        cd.ellipse([gx - 14, gy - 5, gx + 14, gy + 5], fill=255)

    for gu, gv, gz in [(53, 53, tier_z(2)), (35, 35, tier_z(2)), (65, 58, 0), (52, 68, 0)]:
        objs.append(((gu + gv) * 8 - gz, lambda gu=gu, gv=gv, gz=gz: draw_yagara_gondola(gu, gv, gz)))

    # D. Galley-La Dock 1 Timber Drydock Crane
    def draw_galley_la_crane(cu, cv, z_off):
        cx, cy = iso_w7(cu, cv, z_off)
        d.rectangle([cx - 5, cy - 16, cx + 5, cy + 2], fill=pal[51], outline=pal[49])
        dfg.rectangle([cx - 3, cy - 42, cx + 3, cy - 14], fill=pal[52], outline=pal[49])
        dfg.line([(cx - 18, cy - 34), (cx + 18, cy - 46)], fill=pal[53], width=3)
        dfg.line([(cx + 16, cy - 45), (cx + 16, cy - 26)], fill=pal[63], width=1)
        dl_fg.rectangle([cx - 20, cy - 48, cx + 20, cy - 12], fill=4)
        cd.rectangle([cx - 5, cy - 4, cx + 5, cy + 4], fill=255)

    objs.append(((60 + 31) * 8 - tier_z(1), lambda: draw_galley_la_crane(60, 31, tier_z(1))))

    # E. Open-Air Venetian Market Stalls, Streetlamps & Lush Foliage
    for mu, mv, mcol in [(47, 50, "red"), (50, 47, "blue"), (37, 49, "red"), (49, 37, "blue")]:
        if (mu, mv) in land and not is_stream(mu, mv) and not is_stair(mu, mv):
            zf = tier_z(eff_tier(mu, mv))
            objs.append(((mu + mv) * 8 - zf, lambda mu=mu, mv=mv, zf=zf, mcol=mcol:
                         draw_mana_market_stall(d, dfg, dl_bg, dl_fg, cd, mu, mv, pal, ox, oy - zf, mcol)))

    for lu, lv in [(54, 56), (48, 51), (42, 47), (37, 47), (47, 37), (35, 55), (55, 35)]:
        if (lu, lv) in land and not is_stream(lu, lv) and not is_stair(lu, lv):
            zf = tier_z(eff_tier(lu, lv))
            objs.append(((lu + lv) * 8 - zf, lambda lu=lu, lv=lv, zf=zf:
                         mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy - zf)))

    for tu, tv, knd, b_idx, flp in [
        (54, 60, "palm", 6, False), (60, 54, "palm", 6, True),
        (26, 51, "palm", 6, False), (51, 26, "palm", 6, True),
        (41, 41, "hedge", 8, False), (47, 47, "hedge", 8, True),
        (41, 47, "hedge", 8, False), (47, 41, "hedge", 8, True),
    ]:
        if (tu, tv) in land and not is_stream(tu, tv) and not is_stair(tu, tv):
            zf = tier_z(eff_tier(tu, tv))
            objs.append(((tu + tv) * 8 - zf, lambda tu=tu, tv=tv, knd=knd, b_idx=b_idx, flp=flp, zf=zf:
                         stamp_mana_foliage(img, fg, lock_bg, lock_fg, cd, tu, tv, pal, ox, oy - zf,
                                            kind=knd, bank_idx=b_idx, flip_x=flp, snap_x=16, snap_y=8)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    # 4. Carve Wide Walkable South Harbor Pier, Staircases & Canal Bridges so Movement Never Snags!
    for (u, v) in sorted_land:
        du, dv = u - uc, v - vc
        r_here = rad_r(u, v)
        on_bridge_corridor = (
            (abs(du - dv) <= 2 or abs(du + dv) <= 2)
            and ((7.4 <= r_here <= 12.2) or (13.8 <= r_here <= 18.6) or (19.3 <= r_here <= 24.7))
        )
        if ((u, v) in south_pier or is_stair(u, v) or on_bridge_corridor
                or (abs(du) <= 1 and abs(dv) <= 25)
                or (abs(dv) <= 1 and abs(du) <= 25)):
            if (u, v) != (uc, vc):
                scx, scy = iso_w7(u, v, tier_z(eff_tier(u, v)))
                if is_stair(u, v):
                    cd.polygon([(scx, scy - 22), (scx + 24, scy + 4), (scx, scy + 28), (scx - 24, scy + 4)], fill=0)
                elif on_bridge_corridor:
                    cd.polygon([(scx, scy - 14), (scx + 24, scy), (scx, scy + 14), (scx - 24, scy)], fill=0)
                else:
                    cd.polygon([(scx, scy - 12), (scx + 21, scy), (scx, scy + 12), (scx - 21, scy)], fill=0)

    save_bg_4bpp_multibank("bg_water_7", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    save_bg_4bpp_multibank("bg_water_7_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)
    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Water 7 1536", rows, 192, WATER_7_SPAWN_WX, WATER_7_SPAWN_WY, [
        ("South Harbor Pier", -28, 248),
        ("Lower Harbor Quay", 48, 264),
        ("Franky Family House", -192, 272),
        ("Venetian Market Plaza", -32, 92),
        ("Blue Station & Alley", -352, -64),
        ("Galley-La Dock 1 Slips", 432, 72),
        ("Galley-La HQ Terrace", -32, -96),
        ("Summit Fountain Plaza", -48, 24),
    ])
    return rows



def generate_enies_lobby_sea_128():
    """128x64 Panoramic Anime Enies Lobby from the Sea:
    - Towering white-and-emerald Judicial Island & Courthouse spires
    - Twin stone viaduct bridges spanning the circular sunlit waterfall abyss
    - Giant Front Gate & sparkling surf foam
    """
    pal = [
        TRANS_KEY,       # 0 transparent
        (248, 248, 244), # 1 sunlit white marble / foam crest
        (216, 216, 208), # 2 shaded stone wall
        (168, 176, 192), # 3 cool fortress shadow
        (112, 120, 144), # 4 deep slate window / shadow
        (52, 148, 96),   # 5 emerald parapet / spire roof
        (28, 96, 68),    # 6 dark emerald roof shade
        (88, 192, 128),  # 7 sunlit emerald highlight
        (208, 72, 64),   # 8 judicial town terracotta roof
        (144, 48, 48),   # 9 dark terracotta shade
        (64, 176, 216),  # 10 waterfall abyss turquoise
        (128, 216, 232), # 11 waterfall spray light
        (168, 232, 240), # 12 surf foam recess
        (248, 208, 80),  # 13 golden gate emblem / finial
        (104, 168, 72),  # 14 island cliff grass
        (20, 32, 48),    # 15 ink outline
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Waterfall abyss ring backdrop
    d.polygon([(4, 59), (16, 46), (112, 46), (124, 59)], fill=pal[10], outline=pal[15])
    for wx in range(12, 118, 6):
        d.line([(wx, 48), (wx, 58)], fill=pal[11], width=1)
    # Main Judicial Island cliffs
    d.polygon([(14, 56), (22, 36), (106, 36), (114, 56)], fill=pal[2], outline=pal[15])
    d.polygon([(18, 40), (24, 34), (104, 34), (110, 40)], fill=pal[14], outline=pal[15])
    # Tower of Law / Marine HQ Castle rising in center-north
    d.rectangle([50, 16, 78, 36], fill=pal[1], outline=pal[15])
    d.rectangle([66, 17, 77, 35], fill=pal[2])
    d.polygon([(48, 17), (64, 4), (80, 17)], fill=pal[5], outline=pal[15])
    d.polygon([(64, 4), (80, 17), (66, 17)], fill=pal[6])
    d.line([(50, 16), (64, 5)], fill=pal[7], width=1)
    d.point([(64, 3)], fill=pal[13])
    # Flanking emerald-roofed towers
    for tx in (38, 82):
        d.rectangle([tx, 24, tx + 8, 36], fill=pal[1], outline=pal[15])
        d.polygon([(tx - 2, 24), (tx + 4, 15), (tx + 10, 24)], fill=pal[5], outline=pal[15])
    # Judicial town houses flanking plaza
    for hx, hy, rc in [(24, 38, 8), (33, 37, 8), (42, 39, 5), (78, 39, 5), (87, 37, 8), (96, 38, 8)]:
        d.rectangle([hx, hy + 2, hx + 7, hy + 8], fill=pal[1], outline=pal[15])
        d.polygon([(hx - 1, hy + 3), (hx + 3, hy - 1), (hx + 8, hy + 3)], fill=pal[rc], outline=pal[15])
    # Giant Front Gate in foreground center
    d.rectangle([52, 42, 57, 57], fill=pal[1], outline=pal[15])
    d.rectangle([71, 42, 76, 57], fill=pal[1], outline=pal[15])
    d.polygon([(50, 43), (64, 36), (78, 43), (76, 47), (64, 42), (52, 47)], fill=pal[5], outline=pal[15])
    d.ellipse([61, 38, 67, 44], fill=pal[13], outline=pal[15])
    # Surf foam
    d.rectangle([2, 59, 125, 62], fill=pal[12])
    d.line([(6, 59), (120, 59)], fill=pal[1])
    _save_sea_pano_pair("enies_lobby_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Enies Lobby Sea View (enies_lobby_sea_l + enies_lobby_sea_r)")


def build_iso_enies_lobby_1536(_legacy_pal=None):
    """2.5D Isometric Enies Lobby (1536x1536, ox=768, oy=56) with:
    - Towering 3-tier Tower of Law Castle (130+ px tall) + Twin Watchtowers in dedicated Bank 8
    - Continuous stone-and-emerald viaduct bridges connecting all 3 islands
    - Justice Compass Mosaic in the Main Judicial Plaza + Giant Emerald Front Gate
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    W, H = 1536, 1536
    ox, oy = 768, 56
    SPAWN_WX = 0
    SPAWN_WY = -8

    pal = make_mana_island_palette("shells")
    # Dedicated Bank 8 (128..143) for Enies Lobby Judicial Fortress, Spire, Gate & Plaza Crest!
    pal[128:144] = [
        TRANS_KEY,       # 128 transparent
        (24, 32, 48),    # 129 crisp ink outline
        (24, 80, 56),    # 130 deep emerald roof shadow
        (48, 136, 88),   # 131 mid emerald roof / parapet
        (88, 184, 120),  # 132 sunlit emerald roof
        (128, 224, 152), # 133 bright emerald ridge highlight
        (120, 128, 144), # 134 deep stone shadow / mortar
        (168, 176, 192), # 135 shaded limestone wall (right)
        (216, 224, 224), # 136 sunlit white marble wall (left)
        (248, 248, 240), # 137 bright sunlit marble trim
        (48, 64, 96),    # 138 deep arched doorway / window frame
        (248, 216, 88),  # 139 warm gold finial / lit window / emblem
        (200, 144, 48),  # 140 shaded antique gold trim
        (96, 168, 72),   # 141 exact grass seam match
        (184, 176, 160), # 142 exact cobble seam match
        (72, 80, 104),   # 143 cool cast shadow
    ]

    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)

    d = ImageDraw.Draw(img)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    main_isl = set()
    for u in range(24, 55):
        for v in range(24, 55):
            du = (u - 39.0) / 15.2
            dv = (v - 39.0) / 15.2
            if du * du + dv * dv <= 1.04:
                main_isl.add((u, v))

    upper_isl = set()
    for u in range(11, 23):
        for v in range(11, 23):
            du = (u - 16.5) / 5.2
            dv = (v - 16.5) / 5.2
            if du * du + dv * dv <= 1.06:
                upper_isl.add((u, v))

    south_isl = set()
    for u in range(55, 65):
        for v in range(55, 65):
            du = (u - 59.5) / 4.2
            dv = (v - 59.5) / 4.2
            if du * du + dv * dv <= 1.06:
                south_isl.add((u, v))

    upper_bridge = set()
    for k in range(19, 27):
        for off in (-1, 0, 1):
            upper_bridge.add((k + off, k - off))
            upper_bridge.add((k + off + 1, k - off))

    lower_bridge = set()
    for k in range(52, 60):
        for off in (-1, 0, 1):
            lower_bridge.add((k + off, k - off))
            lower_bridge.add((k + off + 1, k - off))

    all_bridges = upper_bridge | lower_bridge
    island_only = main_isl | upper_isl | south_isl
    land = island_only | all_bridges
    sorted_land = sorted(land, key=lambda p: (p[0] + p[1], p[0]))

    abyss_tiles = set()
    for u in range(8, 72):
        for v in range(8, 72):
            if (u, v) in land:
                continue
            r_c = math.hypot((u - 39.0) / 26.0, (v - 39.0) / 26.0)
            if 0.62 <= r_c <= 1.24:
                abyss_tiles.add((u, v))

    for (u, v) in sorted(abyss_tiles, key=lambda p: (p[0] + p[1], p[0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        r_c = math.hypot((u - 39.0) / 26.0, (v - 39.0) / 26.0)
        w_col = pal[24] if r_c > 1.12 else (pal[23] if r_c > 1.02 else (pal[20] if r_c > 0.85 else pal[18]))
        draw_iso_diamond(d, cx, cy, w_col, edge=None)
        dl_bg.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=2)
        if r_c > 1.04 and ((u + v) % 2 == 0):
            d.line([(cx - 4, cy + 2), (cx - 4, cy + 20)], fill=pal[24], width=2)
            d.line([(cx + 4, cy + 2), (cx + 4, cy + 18)], fill=pal[21], width=1)
            dl_bg.rectangle([cx - 6, cy, cx + 6, cy + 22], fill=2)

    draw_sculpted_mana_cliff_edge(
        d, land, sorted(island_only, key=lambda p: (p[0] + p[1], p[0])), pal, ox, oy, drop_h=16
    )

    def is_road_tile(u, v):
        is_lane = (abs(u - v) <= 2 and 16 <= u <= 61)
        is_plaza = (
            (36 <= u <= 42 and 36 <= v <= 42)
            or (15 <= u <= 19 and 15 <= v <= 19)
            or (58 <= u <= 61 and 58 <= v <= 61)
        )
        return is_lane or is_plaza

    cell_kinds = {}
    for (u, v) in sorted_land:
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge = any((u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if (u, v) in all_bridges or is_road_tile(u, v):
            cell_kinds[(u, v)] = "cobble"
        else:
            cell_kinds[(u, v)] = "grass"
        if not is_edge or (u, v) in all_bridges:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "shells")

    # Grand Enies Lobby Central Plaza Mosaic (Justice Compass Star in Bank 8!)
    pcx, pcy = iso_to_px(39, 39, ox, oy)
    d.polygon([(pcx, pcy - 22), (pcx + 44, pcy), (pcx, pcy + 22), (pcx - 44, pcy)], fill=pal[136], outline=pal[129])
    d.polygon([(pcx, pcy - 18), (pcx + 36, pcy), (pcx, pcy + 18), (pcx - 36, pcy)], fill=pal[131], outline=pal[129])
    d.polygon([(pcx, pcy - 12), (pcx + 24, pcy), (pcx, pcy + 12), (pcx - 24, pcy)], fill=pal[137], outline=pal[129])
    d.polygon([(pcx, pcy - 7), (pcx + 14, pcy), (pcx, pcy + 7), (pcx - 14, pcy)], fill=pal[139], outline=pal[129])
    d.line([(pcx - 32, pcy), (pcx + 32, pcy)], fill=pal[140], width=1)
    d.line([(pcx, pcy - 16), (pcx, pcy + 16)], fill=pal[140], width=1)
    dl_bg.polygon([(pcx, pcy - 22), (pcx + 44, pcy), (pcx, pcy + 22), (pcx - 44, pcy)], fill=9)

    def draw_stone_viaduct_bridge(k_start, k_end):
        tl = iso_to_px(k_start - 1.5, k_start + 1.5, ox, oy)
        tr = iso_to_px(k_start + 1.5, k_start - 1.5, ox, oy)
        bl = iso_to_px(k_end - 1.5, k_end + 1.5, ox, oy)
        br = iso_to_px(k_end + 1.5, k_end - 1.5, ox, oy)

        d.polygon([tl, bl, (bl[0], bl[1] + 22), (tl[0], tl[1] + 22)], fill=pal[135], outline=pal[129])
        d.polygon([tr, br, (br[0], br[1] + 22), (tr[0], tr[1] + 22)], fill=pal[134], outline=pal[129])
        d.line([(tl[0], tl[1] + 5), (bl[0], bl[1] + 5)], fill=pal[131], width=3)
        d.line([(tr[0], tr[1] + 5), (br[0], br[1] + 5)], fill=pal[130], width=3)

        d.polygon([tl, tr, br, bl], fill=pal[136], outline=pal[129])
        itl = iso_to_px(k_start - 1.0, k_start + 1.0, ox, oy)
        itr = iso_to_px(k_start + 1.0, k_start - 1.0, ox, oy)
        ibl = iso_to_px(k_end - 1.0, k_end + 1.0, ox, oy)
        ibr = iso_to_px(k_end + 1.0, k_end - 1.0, ox, oy)
        d.polygon([itl, itr, ibr, ibl], fill=pal[137], outline=pal[134])

        steps = int(round((k_end - k_start) * 2))
        for s_i in range(1, steps):
            t = s_i / float(steps)
            lx = int(itl[0] + (ibl[0] - itl[0]) * t)
            ly = int(itl[1] + (ibl[1] - itl[1]) * t)
            rx = int(itr[0] + (ibr[0] - itr[0]) * t)
            ry = int(itr[1] + (ibr[1] - itr[1]) * t)
            d.line([(lx, ly), (rx, ry)], fill=pal[135], width=1)
        d.line([((itl[0] + itr[0]) // 2, (itl[1] + itr[1]) // 2),
                ((ibl[0] + ibr[0]) // 2, (ibl[1] + ibr[1]) // 2)], fill=pal[131], width=2)

        dl_bg.polygon([
            (tl[0] - 4, tl[1] - 4), (tr[0] + 4, tr[1] - 4),
            (br[0] + 4, br[1] + 24), (bl[0] - 4, bl[1] + 24),
        ], fill=9)

        dfg.line([(tl[0] + 2, tl[1] - 5), (bl[0] + 2, bl[1] - 5)], fill=pal[131], width=3)
        dfg.line([(tl[0] + 2, tl[1] - 7), (bl[0] + 2, bl[1] - 7)], fill=pal[132], width=1)
        dfg.line([(tr[0] - 2, tr[1] - 5), (br[0] - 2, br[1] - 5)], fill=pal[130], width=3)
        dfg.line([(tr[0] - 2, tr[1] - 7), (br[0] - 2, br[1] - 7)], fill=pal[131], width=1)

        for p_i in range(0, steps + 1, 2):
            t = p_i / float(steps)
            for bx_e, by_e in (
                (int(tl[0] + 2 + (bl[0] - tl[0]) * t), int(tl[1] + (bl[1] - tl[1]) * t)),
                (int(tr[0] - 2 + (br[0] - tr[0]) * t), int(tr[1] + (br[1] - tr[1]) * t)),
            ):
                dfg.rectangle([bx_e - 2, by_e - 10, bx_e + 2, by_e], fill=pal[137], outline=pal[129])
                dfg.point([(bx_e, by_e - 11)], fill=pal[139])

        dl_fg.rectangle([
            min(tl[0], bl[0]) - 6, min(tl[1], tr[1]) - 14,
            max(tr[0], br[0]) + 6, max(bl[1], br[1]) + 4,
        ], fill=9)

    draw_stone_viaduct_bridge(16.8, 28.8)
    draw_stone_viaduct_bridge(49.8, 61.8)

    objs = []

    def draw_tower_of_law_castle():
        ex_sh, ey_sh = iso_to_px(18, 14, ox, oy)
        sx_sh, sy_sh = iso_to_px(18, 18, ox, oy)
        sh_poly = [(ex_sh, ey_sh), (ex_sh + 24, ey_sh + 12), (sx_sh + 24, sy_sh + 12), (sx_sh, sy_sh)]
        d.polygon(sh_poly, fill=pal[143])
        dl_bg.polygon(sh_poly, fill=9)

        knx, kny, kex, key, ksx, ksy, kwx, kwy = draw_iso_prism(
            d, 14, 14, 4, 4, 42, pal[137], pal[136], pal[135], pal[129], ox, oy
        )
        # Lock ONLY the exact castle prism polygons on dl_bg (zero spill onto blue ocean behind!)
        dl_bg.polygon([(knx, kny - 42), (kex, key - 42), (kex, key), (ksx, ksy), (kwx, kwy), (kwx, kwy - 42)], fill=9)

        d.polygon([(kwx, kwy), (ksx, ksy), (ksx, ksy - 6), (kwx, kwy - 6)], fill=pal[134], outline=pal[129])
        d.polygon([(ksx, ksy), (kex, key), (kex, key - 6), (ksx, ksy - 6)], fill=pal[134], outline=pal[129])
        for my_off in (12, 20, 28, 36):
            d.line([(kwx + 1, kwy - my_off), (ksx - 1, ksy - my_off)], fill=pal[135], width=1)
            d.line([(ksx + 1, ksy - my_off), (kex - 1, key - my_off)], fill=pal[134], width=1)
        d.line([(kwx + 1, kwy - 40), (ksx - 1, ksy - 40)], fill=pal[132], width=3)
        d.line([(ksx + 1, ksy - 40), (kex - 1, key - 40)], fill=pal[131], width=3)

        gmx, gmy = (kwx + ksx) // 2, (kwy + ksy) // 2
        d.polygon([(gmx - 10, gmy - 5), (gmx + 10, gmy + 5), (gmx + 10, gmy - 15), (gmx - 10, gmy - 25)],
                  fill=pal[138], outline=pal[129])
        d.line([(gmx, gmy), (gmx, gmy - 20)], fill=pal[140], width=2)
        d.line([(gmx - 10, gmy - 25), (gmx + 10, gmy - 15)], fill=pal[139], width=2)
        d.ellipse([gmx - 4, gmy - 32, gmx + 4, gmy - 24], fill=pal[139], outline=pal[129])

        for wi in range(3):
            t0 = (wi + 0.18) / 3.0; t1 = (wi + 0.68) / 3.0
            x0 = int(ksx + (kex - ksx) * t0); y0 = int(ksy + (key - ksy) * t0)
            x1 = int(ksx + (kex - ksx) * t1); y1 = int(ksy + (key - ksy) * t1)
            for y_off in (10, 24):
                d.polygon([(x0, y0 - y_off), (x1, y1 - y_off), (x1, y1 - y_off - 9), (x0, y0 - y_off - 9)],
                          fill=pal[139], outline=pal[129])
                d.line([(x0 + 1, y0 - y_off - 8), (x1 - 1, y1 - y_off - 8)], fill=pal[137], width=1)

        for tu, tv, th_w in ((13, 17, 36), (17, 13, 36)):
            tx_n, ty_n, tx_e, ty_e, tx_s, ty_s, tx_w, ty_w = draw_iso_prism(
                d, tu, tv, 1, 1, th_w, pal[137], pal[136], pal[135], pal[129], ox, oy
            )
            dl_bg.polygon([(tx_n, ty_n - th_w), (tx_e, ty_e - th_w), (tx_e, ty_e), (tx_s, ty_s), (tx_w, ty_w), (tx_w, ty_w - th_w)], fill=9)
            for my_off in (12, 24):
                d.line([(tx_w + 1, ty_w - my_off), (tx_s - 1, ty_s - my_off)], fill=pal[135], width=1)
                d.line([(tx_s + 1, ty_s - my_off), (tx_e - 1, ty_e - my_off)], fill=pal[134], width=1)
            d.rectangle([(tx_w + tx_s) // 2 - 2, (ty_w + ty_s) // 2 - 22,
                         (tx_w + tx_s) // 2 + 2, (ty_w + ty_s) // 2 - 14], fill=pal[139], outline=pal[129])

        # Tier 2 Upper Citadel on FG
        u2n, u2ny, u2e, u2ey, u2s, u2sy, u2w, u2wy = draw_iso_prism(
            dfg, 14.5, 14.5, 3, 3, 34, pal[132], pal[136], pal[135], pal[129],
            ox, oy - 42, roof_pitch=14, c_roof_hi=pal[133], c_roof_sh=pal[130]
        )
        for my_off in (10, 20, 30):
            dfg.line([(u2w + 1, u2wy - my_off), (u2s - 1, u2sy - my_off)], fill=pal[135], width=1)
            dfg.line([(u2s + 1, u2sy - my_off), (u2e - 1, u2ey - my_off)], fill=pal[134], width=1)
        dfg.line([(u2w + 1, u2wy - 3), (u2s - 1, u2sy - 3)], fill=pal[131], width=2)
        dfg.line([(u2s + 1, u2sy - 3), (u2e - 1, u2ey - 3)], fill=pal[130], width=2)
        for wi in range(2):
            t0 = (wi + 0.22) / 2.0; t1 = (wi + 0.72) / 2.0
            for (ax, ay, bx, by) in ((u2w, u2wy, u2s, u2sy), (u2s, u2sy, u2e, u2ey)):
                x0 = int(ax + (bx - ax) * t0); y0 = int(ay + (by - ay) * t0)
                x1 = int(ax + (bx - ax) * t1); y1 = int(ay + (by - ay) * t1)
                dfg.polygon([(x0, y0 - 9), (x1, y1 - 9), (x1, y1 - 21), (x0, y0 - 21)],
                            fill=pal[139], outline=pal[129])

        # Tier 3 Towering Central Spire ("TOWER OF LAW")
        tcx = (u2n + u2s) // 2
        tcy = (u2ny + u2sy) // 2 - 38
        dfg.rectangle([tcx - 13, tcy - 36, tcx + 13, tcy + 2], fill=pal[136], outline=pal[129])
        dfg.rectangle([tcx + 2, tcy - 35, tcx + 12, tcy + 1], fill=pal[135])
        for sy_m in (tcy - 26, tcy - 16, tcy - 6):
            dfg.line([(tcx - 12, sy_m), (tcx + 12, sy_m)], fill=pal[134], width=1)
        dfg.rectangle([tcx - 15, tcy - 38, tcx + 15, tcy - 34], fill=pal[131], outline=pal[129])
        dfg.line([(tcx - 14, tcy - 37), (tcx + 14, tcy - 37)], fill=pal[133], width=1)
        dfg.ellipse([tcx - 5, tcy - 24, tcx + 5, tcy - 14], fill=pal[139], outline=pal[129])
        dfg.ellipse([tcx - 2, tcy - 21, tcx + 2, tcy - 17], fill=pal[137])

        dfg.polygon([(tcx - 16, tcy - 38), (tcx, tcy - 66), (tcx + 16, tcy - 38)], fill=pal[131], outline=pal[129])
        dfg.polygon([(tcx - 15, tcy - 38), (tcx, tcy - 65), (tcx - 2, tcy - 38)], fill=pal[132])
        dfg.polygon([(tcx + 2, tcy - 38), (tcx, tcy - 65), (tcx + 15, tcy - 38)], fill=pal[130])
        dfg.line([(tcx - 14, tcy - 38), (tcx, tcy - 64)], fill=pal[133], width=1)
        dfg.line([(tcx, tcy - 66), (tcx, tcy - 80)], fill=pal[129], width=2)
        dfg.line([(tcx, tcy - 66), (tcx, tcy - 78)], fill=pal[139], width=1)
        dfg.polygon([(tcx + 1, tcy - 79), (tcx + 13, tcy - 75), (tcx + 1, tcy - 71)], fill=pal[137], outline=pal[129])
        dfg.point([(tcx + 5, tcy - 75)], fill=pal[131])

        # Flanking Twin Watchtower Spires on FG
        for tu, tv, th_w in ((13, 17, 36), (17, 13, 36)):
            tx, ty = iso_to_px(tu + 0.5, tv + 0.5, ox, oy - th_w)
            dfg.rectangle([tx - 8, ty - 22, tx + 8, ty + 2], fill=pal[136], outline=pal[129])
            dfg.rectangle([tx + 1, ty - 21, tx + 7, ty + 1], fill=pal[135])
            dfg.rectangle([tx - 2, ty - 15, tx + 2, ty - 9], fill=pal[139], outline=pal[129])
            dfg.polygon([(tx - 11, ty - 22), (tx, ty - 40), (tx + 11, ty - 22)], fill=pal[131], outline=pal[129])
            dfg.polygon([(tx - 9, ty - 22), (tx, ty - 39), (tx - 1, ty - 22)], fill=pal[132])
            dfg.line([(tx, ty - 40), (tx, ty - 46)], fill=pal[139], width=2)

        dl_fg.rectangle([kwx - 24, tcy - 84, kex + 24, ksy - 20], fill=9)

        mark_iso_prism_solid_px(cd, 14, 14, 4, 3, 14, ox, oy, roof_pitch=0, top_margin=0)
        mark_iso_prism_solid_px(cd, 13, 17, 1, 1, 12, ox, oy, roof_pitch=0, top_margin=0)
        mark_iso_prism_solid_px(cd, 17, 13, 1, 1, 12, ox, oy, roof_pitch=0, top_margin=0)

    def draw_giant_bottom_gate():
        p_left = iso_to_px(57, 61, ox, oy)
        p_right = iso_to_px(61, 57, ox, oy)

        for gx, gy in (p_left, p_right):
            d.ellipse([gx - 10, gy - 2, gx + 14, gy + 8], fill=pal[143])
            d.rectangle([gx - 11, gy - 38, gx + 11, gy + 2], fill=pal[136], outline=pal[129])
            d.rectangle([gx + 2, gy - 38, gx + 11, gy + 2], fill=pal[135], outline=pal[129])
            for my_g in (gy - 28, gy - 18, gy - 8):
                d.line([(gx - 10, my_g), (gx + 10, my_g)], fill=pal[134], width=1)
            d.rectangle([gx - 13, gy - 42, gx + 13, gy - 37], fill=pal[137], outline=pal[129])
            d.rectangle([gx - 4, gy - 26, gx + 4, gy - 16], fill=pal[139], outline=pal[129])
            dl_bg.rectangle([gx - 14, gy - 43, gx + 14, gy + 9], fill=9)
            cd.rectangle([gx - 11, gy - 10, gx + 11, gy + 6], fill=255)

        ax0, ay0 = p_left[0], p_left[1] - 40
        ax1, ay1 = p_right[0], p_right[1] - 40
        amx, amy = (ax0 + ax1) // 2, (ay0 + ay1) // 2 - 14

        dfg.polygon([
            (ax0 - 12, ay0 + 6), (ax0 - 12, ay0 - 8), (amx, amy - 14),
            (ax1 + 12, ay1 - 8), (ax1 + 12, ay1 + 6), (amx, amy),
        ], fill=pal[131], outline=pal[129])
        dfg.line([(ax0 - 10, ay0 - 7), (amx, amy - 13), (ax1 + 10, ay1 - 7)], fill=pal[133], width=2)
        dfg.ellipse([amx - 8, amy - 11, amx + 8, amy + 5], fill=pal[139], outline=pal[129])
        dfg.ellipse([amx - 4, amy - 7, amx + 4, amy + 1], fill=pal[130], outline=pal[129])
        dl_fg.rectangle([min(ax0, ax1) - 16, amy - 18, max(ax0, ax1) + 16, max(ay0, ay1) + 10], fill=9)

    objs.append((34, draw_tower_of_law_castle))
    objs.append((118, draw_giant_bottom_gate))

    candidates = [
        ("townhouse", 4, "plaster", "nw_se", ("chimney", "flowerbox")),
        ("cottage",   3, "stone",   "ne_sw", ("awning_blue", "flowerbox")),
        ("shop",      4, "plaster", "nw_se", ("sign", "barrels")),
        ("cottage",   4, "plaster", "nw_se", ("chimney", "ivy")),
    ]

    placed_footprints = []
    idx_c = 0
    for u in range(26, 52, 4):
        for v in range(26, 52, 4):
            foot = [(u + du, v + dv) for du in range(3) for dv in range(3)]
            if not all(pt in main_isl for pt in foot):
                continue
            if any(is_road_tile(pt[0], pt[1]) for pt in foot):
                continue
            if any(abs(pt[0] - pt[1]) <= 2 for pt in foot):
                continue
            if any(abs(u - pu) < 4 and abs(v - pv) < 4 for pu, pv in placed_footprints):
                continue

            placed_footprints.append((u, v))
            kind, rb, ws, rdir, exs = candidates[idx_c % len(candidates)]
            idx_c += 1

            if kind == "townhouse":
                objs.append((u + v + 5, lambda hu=u, hv=v, rb=rb, ws=ws, rdir=rdir, exs=exs:
                             mana_townhouse(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, rdir, exs)))
            elif kind == "cottage":
                objs.append((u + v + 4, lambda hu=u, hv=v, rb=rb, ws=ws, rdir=rdir, exs=exs:
                             mana_cottage(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, ws, ("chimney" in exs), rdir, "shingle", exs)))
            elif kind == "shop":
                objs.append((u + v + 5, lambda hu=u, hv=v, rb=rb, rdir=rdir, exs=exs:
                             mana_shop(d, dfg, dl_bg, dl_fg, cd, hu, hv, pal, ox, oy, rb, rdir, "red", exs)))

    for lu, lv in [(37, 39), (41, 41), (37, 37), (41, 39)]:
        if (lu, lv) in main_isl:
            objs.append((lu + lv + 1, lambda lu=lu, lv=lv:
                         mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    for k in range(19, 62):
        mark_ground_px(k - 2, k - 2, 5, 5, 0)
    for (bu, bv) in all_bridges:
        mark_ground_px(bu - 1, bv - 1, 3, 3, 0)
    mark_ground_px(36, 36, 7, 7, 0)
    mark_ground_px(18, 18, 3, 3, 0)
    mark_ground_px(58, 58, 4, 4, 0)

    bg_tiles = save_bg_4bpp_multibank("bg_enies_lobby", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512)
    fg_tiles = save_bg_4bpp_multibank("bg_enies_lobby_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448)

    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)

    def is_pt_walk(wx, wy):
        tx = (wx + 768) >> 3
        ty = (wy + 768) >> 3
        if tx < 0 or tx >= 192 or ty < 0 or ty >= 192:
            return False
        return ((rows[ty][tx >> 6] >> (tx & 63)) & 1) == 0

    def is_box_walk(wx, wy):
        fy = wy + 10
        for dx in (-5, 0, 5):
            for dy in (-4, 0, 4):
                if not is_pt_walk(wx + dx, fy + dy):
                    return False
        return True

    targets = [
        ("South Gate Island", 0, 232),
        ("Lower Bridge", 0, 168),
        ("Main Plaza", 0, -8),
        ("Upper Bridge", 0, -360),
        ("Upper Marine HQ Island", 0, -400),
    ]

    vis = {(SPAWN_WX, SPAWN_WY)}
    q = deque([(SPAWN_WX, SPAWN_WY)])
    step = 4
    while q:
        cx, cy = q.popleft()
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = cx + dx, cy + dy
                if (nx, ny) not in vis and -756 <= nx <= 756 and -756 <= ny <= 756:
                    if dx != 0 and dy != 0:
                        if not (is_box_walk(cx + dx, cy) and is_box_walk(cx, cy + dy)):
                            continue
                    if is_box_walk(nx, ny):
                        vis.add((nx, ny))
                        q.append((nx, ny))

    for label, twx, twy in targets:
        ok = any((twx + ox_t, twy + oy_t) in vis for ox_t in range(-24, 28, 4) for oy_t in range(-24, 28, 4))
        assert ok, f"11x9 BFS failed for {label}"

    print(f"[BFS OK] Enies Lobby 1536  | bg_tiles={bg_tiles}/512 | fg_tiles={fg_tiles}/448 | 11x9 states={len(vis)}")
    return rows



# ==============================================================================
# GRAND LINE ISLAND 9: THRILLER BARK (1536x1536 Dual-Layer 4bpp — Three-Flag Gothic Ghost Ship!)
# ==============================================================================
def _tb_snap8(rgb):
    return (
        min(248, (rgb[0] // 8) * 8),
        min(248, (rgb[1] // 8) * 8),
        min(248, (rgb[2] // 8) * 8),
    )


def generate_thriller_bark_sea_128():
    """128x64 Panoramic Anime Thriller Bark from the Sea (Outer Ghost-Ship Ring, Mouth Gate, Castle & 3 Banners)."""
    pal = [
        TRANS_KEY,          # 0 transparent
        (24, 18, 34),       # 1 deep ink / black banner
        (48, 44, 72),       # 2 dark gothic stone / roof
        (88, 82, 114),      # 3 mid gothic stone / wall
        (146, 136, 174),    # 4 sunlit stone / bat wings
        (232, 232, 224),    # 5 skull / white flanking sails / teeth
        (96, 64, 40),       # 6 dark hull wood / mast
        (144, 104, 64),     # 7 mid hull wood / yardarm
        (192, 144, 88),     # 8 sunlit hull rim
        (176, 40, 128),     # 9 magenta mouth-gate lip
        (224, 88, 168),     # 10 sunlit magenta lip
        (36, 44, 84),       # 11 dark Florian moat
        (64, 80, 128),      # 12 moat ripple
        (152, 176, 208),    # 13 eerie mist / surf
        (248, 208, 88),     # 14 glowing gothic window
        (16, 12, 24),       # 15 outline
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    # Outer timber ghost-ship ring
    d.ellipse([6, 36, 122, 60], fill=pal[6], outline=pal[15])
    d.ellipse([10, 34, 118, 56], fill=pal[7], outline=pal[15])
    d.ellipse([16, 38, 112, 54], fill=pal[11], outline=pal[15])
    d.line([(24, 46), (104, 46)], fill=pal[12])

    # Central haunted island & gothic castle
    d.ellipse([36, 40, 92, 52], fill=pal[2], outline=pal[15])
    d.rectangle([46, 28, 82, 46], fill=pal[3], outline=pal[15])
    d.rectangle([58, 22, 70, 46], fill=pal[4], outline=pal[15])
    d.polygon([(45, 28), (52, 16), (58, 28)], fill=pal[2], outline=pal[15])
    d.polygon([(70, 28), (76, 16), (83, 28)], fill=pal[2], outline=pal[15])
    d.polygon([(56, 22), (64, 10), (72, 22)], fill=pal[2], outline=pal[15])
    for wx in (50, 54, 74, 78):
        d.point([(wx, 34), (wx, 38)], fill=pal[14])

    # Flanking white flag poles & banners
    for px_s in (24, 104):
        d.rectangle([px_s - 1, 10, px_s + 1, 40], fill=pal[7], outline=pal[15])
        d.line([(px_s - 12, 13), (px_s + 12, 13)], fill=pal[8], width=2)
        d.polygon([(px_s - 10, 14), (px_s + 10, 14), (px_s + 8, 29), (px_s - 8, 29)], fill=pal[5], outline=pal[15])

    # Colossal central mast + black bat-skull banner
    d.rectangle([62, 2, 66, 24], fill=pal[7], outline=pal[15])
    d.line([(40, 6), (88, 6)], fill=pal[8], width=2)
    d.polygon([(42, 7), (86, 7), (82, 25), (46, 25)], fill=pal[1], outline=pal[4])
    d.polygon([(50, 14), (58, 11), (58, 19)], fill=pal[4])
    d.polygon([(78, 14), (70, 11), (70, 19)], fill=pal[4])
    d.ellipse([59, 10, 69, 20], fill=pal[5], outline=pal[15])
    d.point([(62, 14), (66, 14)], fill=pal[15])

    # South magenta mouth gate + white teeth
    d.polygon([(48, 52), (58, 48), (64, 50), (70, 48), (80, 52), (76, 60), (64, 62), (52, 60)], fill=pal[9], outline=pal[15])
    d.rectangle([54, 53, 74, 58], fill=pal[15])
    for tx in range(55, 73, 4):
        d.rectangle([tx, 54, tx + 2, 57], fill=pal[5])

    d.line([(6, 61), (122, 61)], fill=pal[13], width=1)
    _save_sea_pano_pair("thriller_bark_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Thriller Bark Sea View (thriller_bark_sea_l + thriller_bark_sea_r)")


def build_iso_thriller_bark_1536(_legacy_pal=None):
    """Thriller Bark 2.5D (1536x1536, ox=768, oy=88):
    - No-green haunted gothic island with cobblestone cross-avenues, dead trees, graves & lamps.
    - Tall outer ghost-ship hull ring (hull_drop=72), dark Florian Triangle moat, south stone
      bridge, and south magenta mouth gate.
    - 2.5D Gothic castle in the center with thick central pole, 4 outer-wall iron chains,
      widened canonical black pirate banner (Gecko Moria's bat-winged skull), and 2 flanking
      white flags on thick upper-left and upper-right outer-wall poles.
    """
    W, H = 1536, 1536
    ox, oy = 768, 88
    SPAWN_WX = 0
    SPAWN_WY = 280

    pal = make_mana_island_palette("shells")

    # Bank 1 (17..24): Florian Triangle dark sea/moat shimmer (17..22) + foam/mist (23..24)
    pal[17] = _tb_snap8((20, 24, 52))
    pal[18] = _tb_snap8((28, 36, 72))
    pal[19] = _tb_snap8((40, 52, 96))
    pal[20] = _tb_snap8((56, 72, 124))
    pal[21] = _tb_snap8((76, 96, 148))
    pal[22] = _tb_snap8((96, 116, 168))
    pal[23] = _tb_snap8((152, 176, 208))
    pal[24] = _tb_snap8((224, 232, 240))

    # Bank 2: dark haunted gothic earth/slate (no green patches)
    pal[33] = _tb_snap8((24, 20, 36))
    pal[34] = _tb_snap8((36, 32, 52))
    pal[35] = _tb_snap8((48, 44, 68))
    pal[36] = _tb_snap8((64, 58, 84))
    pal[37] = _tb_snap8((80, 76, 104))
    pal[38] = _tb_snap8((96, 92, 120))
    pal[39] = _tb_snap8((116, 112, 136))
    pal[40] = _tb_snap8((136, 132, 156))

    # Bank 5 (91..94): animated warm lantern / gothic window glow
    pal[91] = _tb_snap8((152, 88, 24))
    pal[92] = _tb_snap8((208, 136, 40))
    pal[93] = _tb_snap8((248, 208, 88))
    pal[94] = _tb_snap8((248, 240, 168))

    # Bank 8 (129..139): Thriller Bark 2.5D castle, mouth gate, poles, chains & 3 canonical banners
    pal[129] = _tb_snap8((18, 14, 28))     # WINDOW_DARK / ink outline / black banner fabric
    pal[130] = _tb_snap8((46, 44, 68))     # STONE_DARK (shaded side walls, roofs, spires & banner fold)
    pal[131] = _tb_snap8((86, 82, 114))    # STONE_MID (front wing walls, belfry & chain mid)
    pal[132] = _tb_snap8((176, 40, 128))   # magenta mouth-gate lip
    pal[133] = _tb_snap8((224, 88, 168))   # sunlit magenta lip highlight
    pal[134] = _tb_snap8((146, 136, 174))  # STONE_LIGHT (central tower, ledges, bat-wing emblem & white sail fold)
    pal[135] = _tb_snap8((232, 232, 224))  # bone tooth / skull Jolly Roger / white side flags
    pal[136] = _tb_snap8((64, 60, 88))     # STONE_SHADE (mid-dark 2.5D bevel & roof face)
    pal[137] = _tb_snap8((96, 64, 40))     # POLE_DARK (thick mast wood shade)
    pal[138] = _tb_snap8((144, 104, 64))   # POLE_MID (thick mast wood mid)
    pal[139] = _tb_snap8((192, 144, 88))   # POLE_LIT (thick mast wood highlight)

    img = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)

    d = ImageDraw.Draw(img)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    main_isl = set()
    for u in range(28, 51):
        for v in range(28, 51):
            du = (u - 39.0) / 11.2
            dv = (v - 39.0) / 11.2
            if du * du + dv * dv <= 1.04:
                main_isl.add((u, v))

    outer_ring = set()
    moat_tiles = set()
    for u in range(14, 65):
        for v in range(14, 65):
            if (u, v) in main_isl:
                continue
            r_n = math.hypot((u - 39.0) / 21.5, (v - 39.0) / 21.5)
            if 0.84 <= r_n <= 1.03:
                outer_ring.add((u, v))
            elif 0.50 <= r_n < 0.84:
                moat_tiles.add((u, v))

    south_bridge = set()
    for k in range(49, 62):
        for off in (-1, 0, 1):
            south_bridge.add((k + off, k - off))

    # 1. Dark Florian Triangle moat (Bank 1)
    for (u, v) in sorted(moat_tiles, key=lambda p: (p[0] + p[1], p[0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        r_n = math.hypot((u - 39.0) / 21.5, (v - 39.0) / 21.5)
        w_col = pal[17] if r_n < 0.68 else pal[18]
        draw_iso_diamond(d, cx, cy, w_col, edge=None)
        dl_bg.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=2)

    # 2. Outer Ghost-Ship Hull Ring (hull_drop = 72) & Central Haunted Island Cliff Skirt
    hull_drop = 72
    ring_sorted = sorted(outer_ring, key=lambda p: (p[0] + p[1], p[0]))
    isl_sorted = sorted(main_isl, key=lambda p: (p[0] + p[1], p[0]))
    all_tb_land = main_isl | outer_ring | south_bridge
    draw_sculpted_mana_cliff_edge(d, all_tb_land, ring_sorted, pal, ox, oy, drop_h=hull_drop)
    draw_sculpted_mana_cliff_edge(d, all_tb_land, isl_sorted, pal, ox, oy, drop_h=16)

    cell_kinds = {}
    for (u, v) in sorted(main_isl | outer_ring | south_bridge, key=lambda p: (p[0] + p[1], p[0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge_main = (u, v) in main_isl and any(
            (u + du, v + dv) not in main_isl for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        is_edge_ring = (u, v) in outer_ring and any(
            (u + du, v + dv) not in outer_ring for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )

        if (u, v) in south_bridge:
            cell_kinds[(u, v)] = "cobble"
        elif (u, v) in outer_ring:
            cell_kinds[(u, v)] = "plank"
        else:
            cell_kinds[(u, v)] = "cobble"

        if (u, v) in main_isl and not is_edge_main:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
        elif (u, v) in south_bridge:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)
        elif (u, v) in outer_ring and not is_edge_ring:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "shells")

    for (u, v) in isl_sorted:
        is_road = (abs(u - v) <= 1 and 32 <= u <= 50) or (abs((u + v) - 80) <= 1 and 31 <= u <= 47)
        if not is_road:
            cx, cy = iso_to_px(u, v, ox, oy)
            g_col = pal[35] if ((u + v) % 2 == 0) else pal[34]
            draw_iso_diamond(d, cx, cy, g_col, edge=pal[33])
            dl_bg.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=3)

    for (u, v) in ring_sorted:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u + 1, v) not in outer_ring or (u, v + 1) not in outer_ring:
            d.rectangle([cx - 16, cy + 4, cx + 16, cy + hull_drop], fill=pal[50], outline=pal[49])
            for sy_off in range(10, hull_drop, 12):
                d.line([(cx - 12, cy + sy_off), (cx + 12, cy + sy_off)], fill=pal[52 if sy_off == 10 else 51], width=1)
            dl_bg.rectangle([cx - 16, cy, cx + 16, cy + hull_drop + 2], fill=4)
        d.polygon([(cx, cy - 20), (cx + 16, cy - 12), (cx, cy - 4), (cx - 16, cy - 12)],
                  outline=pal[54])
        d.line([(cx - 14, cy - 12), (cx - 14, cy + 4)], fill=pal[52], width=2)
        dl_bg.rectangle([cx - 16, cy - 21, cx + 16, cy + 5], fill=4)

    # 3. South Stone Bridge (seamless abutments into Main Island & Outer Ring!)
    b_tl = iso_to_px(46.5, 49.5, ox, oy)
    b_tr = iso_to_px(49.5, 46.5, ox, oy)
    b_bl = iso_to_px(60.5, 63.5, ox, oy)
    b_br = iso_to_px(63.5, 60.5, ox, oy)
    d.polygon([b_tl, b_bl, (b_bl[0], b_bl[1] + 18), (b_tl[0], b_tl[1] + 18)], fill=pal[67], outline=pal[65])
    d.polygon([b_tr, b_br, (b_br[0], b_br[1] + 18), (b_tr[0], b_tr[1] + 18)], fill=pal[66], outline=pal[65])
    d.polygon([b_tl, b_tr, b_br, b_bl], fill=pal[36], outline=pal[34])
    # Stone flagstone cross-planks & weathered gothic parapet curbs
    for s_i in range(1, 14):
        t = s_i / 14.0
        lx_b = int(b_tl[0] + (b_bl[0] - b_tl[0]) * t)
        ly_b = int(b_tl[1] + (b_bl[1] - b_tl[1]) * t)
        rx_b = int(b_tr[0] + (b_br[0] - b_tr[0]) * t)
        ry_b = int(b_tr[1] + (b_br[1] - b_tr[1]) * t)
        d.line([(lx_b + 3, ly_b), (rx_b - 3, ry_b)], fill=pal[34], width=1)
        if s_i % 2 == 0:
            d.line([(lx_b + 6, ly_b + 1), (rx_b - 6, ry_b + 1)], fill=pal[38], width=1)
    dl_bg.polygon([
        (b_tl[0] - 4, b_tl[1] - 4), (b_tr[0] + 4, b_tr[1] - 4),
        (b_br[0] + 4, b_br[1] + 20), (b_bl[0] - 4, b_bl[1] + 20),
    ], fill=3)
    dfg.line([(b_tl[0] + 2, b_tl[1] - 5), (b_bl[0] + 2, b_bl[1] - 5)], fill=pal[130], width=3)
    dfg.line([(b_tr[0] - 2, b_tr[1] - 5), (b_br[0] - 2, b_br[1] - 5)], fill=pal[130], width=3)
    for p_t in (0.05, 0.35, 0.65, 0.95):
        for px_b, py_b in (
            (int(b_tl[0] + 2 + (b_bl[0] - b_tl[0]) * p_t), int(b_tl[1] + (b_bl[1] - b_tl[1]) * p_t)),
            (int(b_tr[0] - 2 + (b_br[0] - b_tr[0]) * p_t), int(b_tr[1] + (b_br[1] - b_tr[1]) * p_t)),
        ):
            dfg.rectangle([px_b - 3, py_b - 10, px_b + 3, py_b], fill=pal[134], outline=pal[129])
            dfg.point([(px_b, py_b - 11)], fill=pal[137])
    dl_fg.rectangle([
        min(b_tl[0], b_bl[0]) - 6, min(b_tl[1], b_tr[1]) - 14,
        max(b_tr[0], b_br[0]) + 6, max(b_bl[1], b_br[1]) + 4,
    ], fill=9)

    objs = []

    def draw_pygame_style_gothic_castle_25d():
        cx, cy = iso_to_px(37, 37, ox, oy)
        base_y = cy + 10
        half_w = 110
        wing_h = 84
        ddx, ddy = 26, -16

        wing_x0, wing_x1 = cx - half_w, cx + half_w
        wing_top = base_y - wing_h

        d.polygon([
            (wing_x0 + 8, base_y + 4),
            (wing_x1 + ddx + 14, base_y + ddy + 6),
            (wing_x1 + ddx + 22, base_y + ddy + 16),
            (wing_x0 + 18, base_y + 14),
        ], fill=pal[33])

        d.polygon([
            (wing_x1, base_y), (wing_x1 + ddx, base_y + ddy),
            (wing_x1 + ddx, base_y + ddy - 8), (wing_x1, base_y - 8),
        ], fill=pal[130], outline=pal[129])
        d.rectangle([wing_x0 - 4, base_y - 8, wing_x1 + 2, base_y + 2], fill=pal[136], outline=pal[129])

        d.polygon([
            (wing_x1, wing_top), (wing_x1 + ddx, wing_top + ddy),
            (wing_x1 + ddx, base_y + ddy), (wing_x1, base_y),
        ], fill=pal[130], outline=pal[129])
        for s_row in (0.25, 0.60):
            wy_s = int(wing_top + wing_h * s_row)
            d.polygon([
                (wing_x1 + 7, wy_s - 4), (wing_x1 + 17, wy_s - 10),
                (wing_x1 + 17, wy_s + 2), (wing_x1 + 7, wy_s + 8),
            ], fill=pal[129])

        d.rectangle([wing_x0, wing_top, wing_x1, base_y - 6], fill=pal[131], outline=pal[129])
        d.line([(wing_x0, wing_top + 4), (wing_x1, wing_top + 4)], fill=pal[134], width=2)
        d.line([(wing_x0, wing_top + 38), (wing_x1, wing_top + 38)], fill=pal[136], width=2)
        d.line([(wing_x0, wing_top + 40), (wing_x1, wing_top + 40)], fill=pal[134], width=1)

        for row_y in (wing_top + 14, wing_top + 46):
            for col_x in range(wing_x0 + 12, cx - 34, 15):
                d.rectangle([col_x, row_y, col_x + 9, row_y + 14], fill=pal[129])
                d.line([(col_x - 1, row_y + 15), (col_x + 10, row_y + 15)], fill=pal[134], width=1)
            for col_x in range(cx + 30, wing_x1 - 14, 15):
                d.rectangle([col_x, row_y, col_x + 9, row_y + 14], fill=pal[129])
                d.line([(col_x - 1, row_y + 15), (col_x + 10, row_y + 15)], fill=pal[134], width=1)

        tow_x0, tow_x1 = cx - 28, cx + 28
        tow_base = base_y + 4
        d.polygon([
            (tow_x1, wing_top), (tow_x1 + 10, wing_top - 6),
            (tow_x1 + 10, base_y - 2), (tow_x1, tow_base),
        ], fill=pal[136], outline=pal[129])
        d.rectangle([tow_x0, wing_top, tow_x1, tow_base], fill=pal[134], outline=pal[129])
        d.rectangle([tow_x0 + 2, wing_top + 2, tow_x0 + 6, tow_base - 2], fill=pal[131])
        d.rectangle([tow_x1 - 6, wing_top + 2, tow_x1 - 2, tow_base - 2], fill=pal[131])

        d.ellipse([cx - 16, wing_top + 12, cx + 16, wing_top + 44], fill=pal[129], outline=pal[136])
        d.ellipse([cx - 14, wing_top + 14, cx + 14, wing_top + 42], outline=pal[134])
        d.rectangle([cx - 11, tow_base - 32, cx + 11, tow_base], fill=pal[136], outline=pal[129])
        d.rectangle([cx - 8, tow_base - 28, cx + 8, tow_base], fill=pal[129])
        d.ellipse([cx - 8, tow_base - 36, cx + 8, tow_base - 20], fill=pal[129])

        dl_bg.rectangle([wing_x0 - 6, wing_top - 10, wing_x1 + ddx + 16, tow_base + 14], fill=9)

        ridge_y = wing_top - 28
        dfg.polygon([
            (wing_x0 - 3, wing_top), (wing_x0 + 22, ridge_y),
            (wing_x1 - 12, ridge_y), (wing_x1 + 2, wing_top),
        ], fill=pal[136], outline=pal[129])
        dfg.polygon([
            (wing_x1 + 2, wing_top), (wing_x1 - 12, ridge_y),
            (wing_x1 + ddx - 12, ridge_y + ddy), (wing_x1 + ddx + 2, wing_top + ddy),
        ], fill=pal[130], outline=pal[129])
        dfg.line([(wing_x0 + 22, ridge_y), (wing_x1 - 12, ridge_y)], fill=pal[134], width=2)

        lx0, lx1 = wing_x0 + 2, wing_x0 + 24
        l_top = wing_top - 38
        dfg.rectangle([lx0, l_top, lx1, wing_top], fill=pal[131], outline=pal[129])
        dfg.polygon([
            (lx1, l_top), (lx1 + 10, l_top - 6), (lx1 + 10, wing_top - 6), (lx1, wing_top),
        ], fill=pal[130], outline=pal[129])
        l_tip = (lx0 + 13, l_top - 42)
        dfg.polygon([(lx0 - 3, l_top), l_tip, (lx1 + 2, l_top)], fill=pal[136], outline=pal[129])
        dfg.polygon([(lx1 + 2, l_top), l_tip, (lx1 + 12, l_top - 6)], fill=pal[130], outline=pal[129])

        rx0, rx1 = wing_x1 - 24, wing_x1 - 2
        r_top = wing_top - 44
        dfg.rectangle([rx0, r_top, rx1, wing_top], fill=pal[131], outline=pal[129])
        dfg.polygon([
            (rx1, r_top), (rx1 + 12, r_top - 7), (rx1 + 12, wing_top - 7), (rx1, wing_top),
        ], fill=pal[130], outline=pal[129])
        r_tip = (rx0 + 14, r_top - 46)
        dfg.polygon([(rx0 - 3, r_top), r_tip, (rx1 + 2, r_top)], fill=pal[136], outline=pal[129])
        dfg.polygon([(rx1 + 2, r_top), r_tip, (rx1 + 14, r_top - 7)], fill=pal[130], outline=pal[129])

        t_mid = wing_top - 40
        dfg.rectangle([tow_x0, t_mid, tow_x1, wing_top], fill=pal[134], outline=pal[129])
        dfg.polygon([
            (tow_x1, t_mid), (tow_x1 + 12, t_mid - 7), (tow_x1 + 12, wing_top - 7), (tow_x1, wing_top),
        ], fill=pal[136], outline=pal[129])
        dfg.rectangle([tow_x0 - 3, t_mid - 5, tow_x1 + 3, t_mid + 1], fill=pal[134], outline=pal[129])

        bx0, bx1 = cx - 20, cx + 20
        b_top = t_mid - 42
        dfg.rectangle([bx0, b_top, bx1, t_mid - 5], fill=pal[131], outline=pal[129])
        dfg.polygon([
            (bx1, b_top), (bx1 + 10, b_top - 6), (bx1 + 10, t_mid - 11), (bx1, t_mid - 5),
        ], fill=pal[130], outline=pal[129])
        dfg.rectangle([cx - 12, b_top + 8, cx - 3, t_mid - 12], fill=pal[129])
        dfg.rectangle([cx + 3, b_top + 8, cx + 12, t_mid - 12], fill=pal[129])

        c_tip = (cx + 2, b_top - 52)
        dfg.polygon([(bx0 - 4, b_top), c_tip, (bx1 + 2, b_top)], fill=pal[136], outline=pal[129])
        dfg.polygon([(bx1 + 2, b_top), c_tip, (bx1 + 12, b_top - 6)], fill=pal[130], outline=pal[129])
        dfg.line([(bx0 - 3, b_top), c_tip], fill=pal[134], width=1)

        # Gothic stone ashlar courses & battlements on the castle wings
        for cy_s in range(wing_top + 12, base_y - 8, 12):
            d.line([(wing_x0 + 2, cy_s), (tow_x0 - 2, cy_s)], fill=pal[130], width=1)
            d.line([(tow_x1 + 2, cy_s), (wing_x1 - 2, cy_s)], fill=pal[130], width=1)
        for bx_m in range(wing_x0 + 6, wing_x1 - 6, 12):
            if not (tow_x0 - 4 <= bx_m <= tow_x1 + 4):
                d.rectangle([bx_m, wing_top - 4, bx_m + 6, wing_top], fill=pal[134], outline=pal[129])
        # Arch mullions & rose-window crossbars
        d.line([(cx - 14, wing_top + 28), (cx + 14, wing_top + 28)], fill=pal[134], width=1)
        d.line([(cx, wing_top + 14), (cx, wing_top + 42)], fill=pal[134], width=1)
        dl_fg.rectangle([wing_x0 - 8, b_top - 56, wing_x1 + ddx + 10, wing_top + 4], fill=9)
        # Full castle solid collision footprint (prevents walking on castle walls/windows!)
        cd.rectangle([wing_x0 - 4, wing_top - 6, wing_x1 + ddx + 4, tow_base + 4], fill=255)

    def draw_side_white_flag_pole(u_wall, v_wall, side_sign):
        px_b, py_b = iso_to_px(u_wall, v_wall, ox, oy)
        pole_hw = 11
        pole_top_y = 148
        pole_bot_y = py_b - 8

        dfg.rectangle([px_b - pole_hw, pole_top_y, px_b + pole_hw, pole_bot_y],
                      fill=pal[138], outline=pal[129])
        dfg.rectangle([px_b - pole_hw + 2, pole_top_y + 1, px_b - 2, pole_bot_y - 1],
                      fill=pal[139])
        dfg.rectangle([px_b + 3, pole_top_y + 1, px_b + pole_hw - 2, pole_bot_y - 1],
                      fill=pal[137])

        for band_y in range(pole_top_y + 26, pole_bot_y - 14, 48):
            dfg.rectangle([px_b - pole_hw - 2, band_y, px_b + pole_hw + 2, band_y + 7],
                          fill=pal[131], outline=pal[129])
            dfg.line([(px_b - pole_hw, band_y + 2), (px_b + pole_hw, band_y + 2)], fill=pal[134], width=1)

        dfg.polygon([
            (px_b - pole_hw - 3, pole_top_y),
            (px_b, pole_top_y - 20),
            (px_b + pole_hw + 3, pole_top_y),
        ], fill=pal[131], outline=pal[129])

        yard_y = pole_top_y + 34
        yard_hw = 116
        dfg.rectangle([px_b - yard_hw, yard_y - 6, px_b + yard_hw, yard_y + 6],
                      fill=pal[138], outline=pal[129])
        dfg.line([(px_b - yard_hw + 2, yard_y - 4), (px_b + yard_hw - 2, yard_y - 4)],
                 fill=pal[139], width=2)

        fl_top = yard_y + 5
        fl_bot = yard_y + 136
        fl_hw_top = 104
        fl_hw_bot = 90
        white_flag_poly = [
            (px_b - fl_hw_top, fl_top),
            (px_b + fl_hw_top, fl_top),
            (px_b + fl_hw_bot, fl_bot),
            (px_b + 54, fl_bot - 12),
            (px_b + 18, fl_bot + 4),
            (px_b - 18, fl_bot - 10),
            (px_b - 54, fl_bot + 4),
            (px_b - fl_hw_bot, fl_bot),
        ]
        dfg.polygon(white_flag_poly, fill=pal[135], outline=pal[129])
        for fx_off in (-64, -24, 24, 64):
            dfg.line([(px_b + fx_off, fl_top + 4), (px_b + int(fx_off * 0.90), fl_bot - 12)],
                     fill=pal[134], width=3)
        dfg.line([(px_b - fl_hw_top + 6, fl_top + 46), (px_b + fl_hw_top - 6, fl_top + 46)],
                 fill=pal[134], width=2)
        dfg.line([(px_b - fl_hw_top + 10, fl_top + 92), (px_b + fl_hw_top - 10, fl_top + 92)],
                 fill=pal[134], width=2)

        dl_fg.rectangle([
            px_b - yard_hw - 4, pole_top_y - 22,
            px_b + yard_hw + 4, pole_bot_y + 4,
        ], fill=9)

    def draw_colossal_pole_4_chains_and_pirate_banner():
        cx, cy = iso_to_px(37, 37, ox, oy)
        pole_x = cx + 2
        pole_base_y = cy - 192
        pole_top_y = 72
        pole_hw = 14
        chain_anchor_y = pole_top_y + 115

        hull_anchors = [
            iso_to_px(21, 39, ox, oy),
            iso_to_px(39, 21, ox, oy),
            iso_to_px(30, 56, ox, oy),
            iso_to_px(56, 30, ox, oy),
        ]
        for (hx, hy) in hull_anchors:
            p0 = (pole_x, chain_anchor_y)
            p1 = (hx, hy - 8)
            steps = 26
            prev_pt = p0
            for s in range(1, steps + 1):
                t = s / float(steps)
                sag = math.sin(t * math.pi) * 28.0
                px_c = int(p0[0] + (p1[0] - p0[0]) * t)
                py_c = int(p0[1] + (p1[1] - p0[1]) * t + sag)
                dfg.line([prev_pt, (px_c, py_c)], fill=pal[129], width=7)
                dfg.line([prev_pt, (px_c, py_c)], fill=pal[131], width=4)
                if s % 2 == 0:
                    dfg.ellipse([px_c - 4, py_c - 3, px_c + 4, py_c + 3], fill=pal[134], outline=pal[129])
                dl_fg.line([prev_pt, (px_c, py_c)], fill=9, width=10)
                prev_pt = (px_c, py_c)
            dfg.ellipse([p1[0] - 7, p1[1] - 6, p1[0] + 7, p1[1] + 6], fill=pal[131], outline=pal[129])
            dfg.ellipse([p1[0] - 3, p1[1] - 3, p1[0] + 3, p1[1] + 3], fill=pal[134])
            dl_fg.rectangle([p1[0] - 9, p1[1] - 8, p1[0] + 9, p1[1] + 8], fill=9)

        dfg.rectangle([pole_x - pole_hw, pole_top_y, pole_x + pole_hw, pole_base_y],
                      fill=pal[138], outline=pal[129])
        dfg.rectangle([pole_x - pole_hw + 2, pole_top_y + 1, pole_x - 3, pole_base_y - 1],
                      fill=pal[139])
        dfg.rectangle([pole_x + 4, pole_top_y + 1, pole_x + pole_hw - 2, pole_base_y - 1],
                      fill=pal[137])

        for band_y in range(pole_top_y + 24, pole_base_y - 10, 44):
            dfg.rectangle([pole_x - pole_hw - 2, band_y, pole_x + pole_hw + 2, band_y + 8],
                          fill=pal[131], outline=pal[129])
            dfg.line([(pole_x - pole_hw, band_y + 2), (pole_x + pole_hw, band_y + 2)], fill=pal[134], width=2)

        dfg.rectangle([pole_x - pole_hw - 6, chain_anchor_y - 10, pole_x + pole_hw + 6, chain_anchor_y + 10],
                      fill=pal[130], outline=pal[129])
        dfg.rectangle([pole_x - pole_hw - 4, chain_anchor_y - 6, pole_x + pole_hw + 4, chain_anchor_y + 6],
                      fill=pal[134], outline=pal[129])

        dfg.polygon([
            (pole_x - pole_hw - 4, pole_top_y),
            (pole_x, pole_top_y - 26),
            (pole_x + pole_hw + 4, pole_top_y),
        ], fill=pal[131], outline=pal[129])
        dfg.line([(pole_x - pole_hw - 2, pole_top_y), (pole_x, pole_top_y - 24)], fill=pal[135], width=2)

        yard_y = pole_top_y + 42
        yard_hw = 224
        dfg.rectangle([pole_x - yard_hw, yard_y - 7, pole_x + yard_hw, yard_y + 7],
                      fill=pal[138], outline=pal[129])
        dfg.line([(pole_x - yard_hw + 2, yard_y - 5), (pole_x + yard_hw - 2, yard_y - 5)],
                 fill=pal[139], width=2)
        dfg.line([(pole_x - yard_hw + 2, yard_y + 4), (pole_x + yard_hw - 2, yard_y + 4)],
                 fill=pal[137], width=2)

        bn_top = yard_y + 6
        bn_bot = yard_y + 162
        bn_hw_top = 204
        bn_hw_bot = 182
        banner_poly = [
            (pole_x - bn_hw_top, bn_top),
            (pole_x + bn_hw_top, bn_top),
            (pole_x + bn_hw_bot, bn_bot),
            (pole_x + 124, bn_bot - 14),
            (pole_x + 64, bn_bot + 4),
            (pole_x, bn_bot - 12),
            (pole_x - 64, bn_bot + 4),
            (pole_x - 124, bn_bot - 14),
            (pole_x - bn_hw_bot, bn_bot),
        ]
        dfg.polygon(banner_poly, fill=pal[129], outline=pal[134])
        for fx_off in (-136, -72, 72, 136):
            dfg.line([(pole_x + fx_off, bn_top + 4), (pole_x + int(fx_off * 0.92), bn_bot - 14)],
                     fill=pal[130], width=3)

        ex, ey = pole_x, bn_top + 76
        left_wing = [
            (ex - 26, ey - 8), (ex - 88, ey - 44), (ex - 150, ey - 26),
            (ex - 132, ey + 20), (ex - 102, ey + 5), (ex - 76, ey + 24),
            (ex - 50, ey + 8), (ex - 28, ey + 15),
        ]
        right_wing = [
            (ex + 26, ey - 8), (ex + 88, ey - 44), (ex + 150, ey - 26),
            (ex + 132, ey + 20), (ex + 102, ey + 5), (ex + 76, ey + 24),
            (ex + 50, ey + 8), (ex + 28, ey + 15),
        ]
        dfg.polygon(left_wing, fill=pal[134], outline=pal[135])
        dfg.polygon(right_wing, fill=pal[134], outline=pal[135])
        dfg.line([(ex - 30, ey - 6), (ex - 88, ey - 40)], fill=pal[131], width=2)
        dfg.line([(ex - 30, ey + 2), (ex - 102, ey + 2)], fill=pal[131], width=2)
        dfg.line([(ex + 30, ey - 6), (ex + 88, ey - 40)], fill=pal[131], width=2)
        dfg.line([(ex + 30, ey + 2), (ex + 102, ey + 2)], fill=pal[131], width=2)

        dfg.polygon([(ex - 24, ey - 24), (ex - 40, ey - 50), (ex - 10, ey - 34)],
                    fill=pal[135], outline=pal[129])
        dfg.polygon([(ex + 24, ey - 24), (ex + 40, ey - 50), (ex + 10, ey - 34)],
                    fill=pal[135], outline=pal[129])

        dfg.ellipse([ex - 34, ey - 34, ex + 34, ey + 18], fill=pal[135], outline=pal[129])
        dfg.rectangle([ex - 20, ey + 12, ex + 20, ey + 34], fill=pal[135], outline=pal[129])
        dfg.ellipse([ex - 22, ey - 16, ex - 6, ey - 1], fill=pal[129])
        dfg.ellipse([ex + 6, ey - 16, ex + 22, ey - 1], fill=pal[129])
        dfg.polygon([(ex, ey + 1), (ex - 5, ey + 10), (ex + 5, ey + 10)], fill=pal[129])
        dfg.line([(ex - 18, ey + 22), (ex + 18, ey + 22)], fill=pal[129], width=2)
        for tx_s in (-11, -4, 4, 11):
            dfg.line([(ex + tx_s, ey + 14), (ex + tx_s, ey + 32)], fill=pal[129], width=2)

        dl_fg.rectangle([
            pole_x - yard_hw - 4, pole_top_y - 28,
            pole_x + yard_hw + 4, pole_base_y + 4,
        ], fill=9)

    objs.append((74, draw_pygame_style_gothic_castle_25d))
    objs.append((74, lambda: draw_side_white_flag_pole(19, 38, -1)))
    objs.append((74, lambda: draw_side_white_flag_pole(38, 19, +1)))
    objs.append((75, draw_colossal_pole_4_chains_and_pirate_banner))

    def draw_mouth_gate():
        gx, gy = iso_to_px(60, 60, ox, oy)
        d.rectangle([gx - 34, gy - 26, gx - 14, gy + 6], fill=pal[132], outline=pal[129])
        d.rectangle([gx + 14, gy - 26, gx + 34, gy + 6], fill=pal[132], outline=pal[129])
        d.rectangle([gx - 14, gy - 22, gx + 14, gy + 6], fill=pal[129])
        for tx in range(gx - 28, gx + 26, 12):
            d.rectangle([tx, gy - 20, tx + 7, gy - 11], fill=pal[135], outline=pal[129])
            d.rectangle([tx, gy - 6, tx + 7, gy + 3], fill=pal[135], outline=pal[129])
        dl_bg.rectangle([gx - 36, gy - 28, gx + 36, gy + 8], fill=9)
        dfg.polygon(
            [
                (gx - 38, gy - 22), (gx - 16, gy - 34), (gx, gy - 28),
                (gx + 16, gy - 34), (gx + 38, gy - 22), (gx + 34, gy - 16),
                (gx, gy - 22), (gx - 34, gy - 16),
            ],
            fill=pal[133], outline=pal[129],
        )
        dl_fg.rectangle([gx - 40, gy - 36, gx + 40, gy - 14], fill=9)

    objs.append((121, draw_mouth_gate))

    for gu, gv in [(35, 45), (37, 46), (45, 35), (46, 37), (33, 43), (43, 33)]:
        if (gu, gv) in main_isl:
            def _grave(tu=gu, tv=gv):
                px_g, py_g = iso_to_px(tu, tv, ox, oy)
                d.rectangle([px_g - 3, py_g - 8, px_g + 3, py_g + 2], fill=pal[68], outline=pal[65])
                dl_bg.rectangle([px_g - 4, py_g - 9, px_g + 4, py_g + 3], fill=5)
            objs.append((gu + gv, _grave))

    for tu, tv in [(31, 41), (41, 31), (32, 46), (46, 32)]:
        if (tu, tv) in main_isl:
            def _dead_tree(tu=tu, tv=tv):
                tx, ty = iso_to_px(tu, tv, ox, oy)
                d.ellipse([tx - 8, ty - 2, tx + 8, ty + 5], fill=pal[33])
                d.line([(tx, ty + 2), (tx, ty - 18)], fill=pal[129], width=5)
                d.line([(tx, ty + 2), (tx, ty - 18)], fill=pal[130], width=3)
                dl_bg.rectangle([tx - 10, ty - 20, tx + 10, ty + 6], fill=9)
                dfg.line([(tx, ty - 12), (tx - 10, ty - 24)], fill=pal[131], width=2)
                dfg.line([(tx, ty - 14), (tx + 11, ty - 26)], fill=pal[131], width=2)
                dfg.line([(tx, ty - 18), (tx - 4, ty - 30)], fill=pal[130], width=2)
                dl_fg.rectangle([tx - 12, ty - 32, tx + 12, ty - 10], fill=9)
                cd.rectangle([tx - 5, ty - 4, tx + 5, ty + 4], fill=255)
            objs.append((tu + tv, _dead_tree))

    for lu, lv in [(37, 41), (41, 37), (47, 47)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(
            d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy
        )))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    for k in range(41, 61):
        nx, ny = iso_to_px(k - 2, k - 2, ox, oy)
        ex, ey = iso_to_px(k + 2, k - 2, ox, oy)
        sx, sy = iso_to_px(k + 2, k + 2, ox, oy)
        wx, wy = iso_to_px(k - 2, k + 2, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=0)

    pnx, pny = iso_to_px(39, 39, ox, oy)
    pex, pey = iso_to_px(46, 39, ox, oy)
    psx, psy = iso_to_px(46, 46, ox, oy)
    pwx, pwy = iso_to_px(39, 46, ox, oy)
    cd.polygon([(pnx, pny), (pex, pey), (psx, psy), (pwx, pwy)], fill=0)

    save_bg_4bpp_multibank(
        "bg_thriller_bark", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=560
    )
    save_bg_4bpp_multibank(
        "bg_thriller_bark_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=600
    )

    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Thriller Bark 1536", rows, 192, SPAWN_WX, SPAWN_WY, [
        ("South Bridge Approach", 0, 280),
        ("Lower Main Avenue", 0, 152),
        ("Castle Front Plaza", 0, 24),
        ("Castle East Flank", 144, -24),
    ])
    return rows


def write_collision_header(foosha_64, shells_town_128, orange_192, syrup_192, baratie_192, arlong_192, loguetown_192, whisky_192, little_garden_192, drum_192, alabasta_192, jaya_192, skypiea_1536, water_7_1536, enies_lobby_1536, thriller_bark_1536, alvida_hold_64, alvida_galley_64, alvida_deck_64, shells_arena_64, marine_floor_64, morgan_chamber_64, sabaody_1536_coll=None, amazon_lily_1536_coll=None, impel_down_1536_coll=None, marineford_1536_coll=None):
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
        fmt192("COLL_SHELLS_TOWN_1536", shells_town_128),
        "",
        fmt192("COLL_ORANGE_TOWN_1536", orange_192),
        "",
        fmt192("COLL_SYRUP_VILLAGE_1536", syrup_192),
        "",
        fmt192("COLL_BARATIE_1536", baratie_192),
        "",
        fmt192("COLL_ARLONG_PARK_1536", arlong_192),
        "",
        fmt192("COLL_LOGUETOWN_1536", loguetown_192),
        "",
        fmt192("COLL_WHISKY_PEAK_1536", whisky_192),
        "",
        fmt192("COLL_LITTLE_GARDEN_1536", little_garden_192),
        fmt192("COLL_DRUM_ISLAND_1536", drum_192),
        fmt192("COLL_ALABASTA_1536", alabasta_192),
        fmt192("COLL_JAYA_1536", jaya_192),
        fmt192("COLL_SKYPIEA_1536", skypiea_1536),
        "",
        fmt192("COLL_WATER_7_1536", water_7_1536),
        fmt192("COLL_ENIES_LOBBY_1536", enies_lobby_1536),
        fmt192("COLL_THRILLER_BARK_1536", thriller_bark_1536),
        (fmt192("COLL_SABAODY_1536", sabaody_1536_coll) if sabaody_1536_coll is not None else ""),
        (fmt192("COLL_AMAZON_LILY_1536", amazon_lily_1536_coll) if amazon_lily_1536_coll is not None else ""),
        (fmt192("COLL_IMPEL_DOWN_1536", impel_down_1536_coll) if impel_down_1536_coll is not None else ""),
        (fmt192("COLL_MARINEFORD_1536", marineford_1536_coll) if marineford_1536_coll is not None else ""),
        "",
        fmt64("COLL_ALVIDA_HOLD", alvida_hold_64),
        "",
        fmt64("COLL_ALVIDA_GALLEY", alvida_galley_64),
        "",
        fmt64("COLL_ALVIDA_DECK", alvida_deck_64),
        "",
        fmt64("COLL_SHELLS_ARENA", shells_arena_64),
        "",
        fmt64("COLL_MARINE_FLOOR", marine_floor_64),
        "",
        fmt64("COLL_MORGAN_CHAMBER", morgan_chamber_64),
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


def make_mana_chart_palette():
    """4-Bank (64-color) Sword of Mana Antique Brass & Nautical Atlas Palette for bg_world_map.
    - Bank 0 (0..15):  Carved oak backdrop, twilight-slate HUD plates & antique brass map bezel
    - Bank 1 (16..31): Painterly Four Blues, Paradise, New World, Calm Belt & rhumb lines
    - Bank 2 (32..47): Sculpted Crimson Red Line Continents, Reverse Mountain X-Canal & Brass Gates
    - Bank 3 (48..63): Hand-drawn emerald/olive island archipelagos with coastal sand & ocean blends
    """
    pal = []
    # Bank 0: Twilight Slate HUD Plates, Carved Oak Backdrop & Antique Brass Frame
    pal.extend([
        TRANS_KEY,
        (22, 18, 28),    # 1 deepest midnight-plum ink outline
        (36, 32, 52),    # 2 HUD plate upper twilight slate
        (48, 44, 70),    # 3 HUD plate lower slate
        (66, 62, 92),    # 4 HUD plate inner bevel
        (60, 42, 34),    # 5 dark carved oak backdrop
        (82, 58, 42),    # 6 warm mahogany panel base
        (106, 76, 52),   # 7 sunlit oak grain stripe
        (134, 96, 40),   # 8 antique brass shadow
        (178, 134, 52),  # 9 antique brass mid
        (224, 184, 82),  # 10 bright gold trim
        (252, 232, 146), # 11 brass corner rivet specular
        (24, 68, 126),   # 12 ocean border blend dark (West/South/New World edge)
        (42, 114, 174),  # 13 ocean border blend mid (East/North/Paradise edge)
        (146, 54, 48),   # 14 Red Line border blend crimson
        (166, 200, 178), # 15 Calm Belt border blend sage
    ])
    # Bank 1: Painterly Four Blues, Grand Line, New World, Calm Belt & Etched Nautical Lines
    pal.extend([
        TRANS_KEY,
        (18, 46, 98),    # 17 New World stormy abyssal indigo
        (26, 64, 124),   # 18 West/South Blue deep cerulean
        (34, 84, 146),   # 19 West/South Blue mid-wave
        (42, 108, 170),  # 20 East/North Blue bright cerulean
        (58, 134, 192),  # 21 East/North Blue sunlit wave
        (44, 142, 186),  # 22 Paradise tropical teal-cyan
        (74, 174, 210),  # 23 Paradise sunlit current highlight
        (36, 86, 132),   # 24 subtle nautical rhumb grid line (West/New World)
        (76, 152, 204),  # 25 subtle nautical rhumb grid line (East/Paradise)
        (114, 158, 152), # 26 Calm Belt misty sage-teal dark
        (146, 188, 174), # 27 Calm Belt misty seafoam mid
        (186, 216, 200), # 28 Calm Belt boundary shimmer line
        (216, 234, 224), # 29 Equator / Grand Line compass glint
        (178, 134, 52),  # 30 antique brass bezel edge blend
        (224, 184, 82),  # 31 gold compass rose highlight
    ])
    # Bank 2: Sculpted Crimson Red Line Continents & Reverse Mountain X-Canal
    pal.extend([
        TRANS_KEY,
        (54, 20, 32),    # 33 deep cliff plum outline
        (96, 36, 42),    # 34 shadowed crimson cliff face
        (138, 52, 46),   # 35 Red Line deep terracotta body
        (176, 74, 54),   # 36 Red Line sunlit crimson slope
        (212, 108, 68),  # 37 sunlit mesa ridge spine
        (242, 154, 96),  # 38 peak ridge highlight
        (44, 138, 184),  # 39 Reverse Mountain canal water mid
        (106, 200, 228), # 40 Reverse Mountain surging foam stream
        (216, 244, 250), # 41 canal sunlit crest
        (178, 134, 52),  # 42 brass gate ring shadow
        (232, 192, 86),  # 43 brass gate emblem gold
        (252, 234, 154), # 44 brass gate glint
        (26, 64, 124),   # 45 West ocean coastline blend
        (42, 108, 170),  # 46 East ocean coastline blend
        (146, 188, 174), # 47 Calm Belt seam blend
    ])
    # Bank 3: Hand-Drawn Emerald/Olive Archipelagos + Coastal Sand + Ocean Surround
    pal.extend([
        TRANS_KEY,
        (24, 56, 48),    # 49 island dark forest outline
        (38, 86, 54),    # 50 deep emerald highland shadow
        (60, 122, 62),   # 51 rich island jungle green
        (92, 158, 70),   # 52 sunlit highland plateau
        (138, 190, 84),  # 53 bright hilltop highlight
        (208, 184, 124), # 54 warm coastal sand beach rim
        (236, 218, 162), # 55 sunlit beach highlight
        (18, 46, 98),    # 56 ocean shadow drop under island
        (26, 64, 124),   # 57 West/South Blue water surround
        (42, 108, 170),  # 58 East/North Blue water surround
        (44, 142, 186),  # 59 Paradise water surround
        (76, 152, 204),  # 60 subtle wave/grid blend
        (146, 188, 174), # 61 Calm Belt blend
        (178, 134, 52),  # 62 brass bezel blend
        (224, 184, 82),  # 63 gold detail
    ])
    assert len(pal) == 64
    return pal


def build_world_sea_chart_bg(pal=None):
    """Sword of Mana Antique Brass & Nautical Cartographer's World Sea Chart (256x256, 4bpp).
    Preserves exact canonical map frame [20..236, 74..182] and HUD plates [10..245, 49..70] / [185..206]
    so all 32 WORLD_ISLANDS sprite pins and cursor align pixel-perfectly!
    """
    cpal = make_mana_chart_palette()
    img = Image.new("RGB", (256, 256), cpal[5])
    lock = Image.new("L", (256, 256), 0)  # Smart auto-bank + explicit locks on interior regions
    d = ImageDraw.Draw(img)
    dl = ImageDraw.Draw(lock)

    # 1. Carved Mahogany Cartographer's Desk Backdrop with Subtle Horizontal Woodgrain
    for y in range(0, 256):
        c_row = cpal[6] if ((y >> 2) & 1) == 0 else cpal[5]
        d.line([(0, y), (255, y)], fill=c_row)
        if (y % 11) == 0:
            d.line([(0, y), (255, y)], fill=cpal[7])

    # Sword of Mana Framed Twilight-Slate HUD Plates (matching Step 1 bg_ui_bars aesthetic!)
    def draw_mana_plate(x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=cpal[1])
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=cpal[9])
        d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=cpal[10])
        d.line([(x0 + 1, y0 + 1), (x0 + 1, y1 - 1)], fill=cpal[10])
        d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=cpal[8])
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=cpal[2])
        mid_y = (y0 + y1) // 2
        d.rectangle([x0 + 2, mid_y, x1 - 2, y1 - 2], fill=cpal[3])
        d.line([(x0 + 3, y0 + 3), (x1 - 3, y0 + 3)], fill=cpal[4])
        # Brass corner rivets
        for rx, ry in ((x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x0 + 3, y1 - 3), (x1 - 3, y1 - 3)):
            d.rectangle([rx - 1, ry - 1, rx + 1, ry + 1], fill=cpal[10])
            d.point([(rx - 1, ry - 1)], fill=cpal[11])

    draw_mana_plate(10, 49, 245, 70)
    draw_mana_plate(10, 185, 245, 206)

    # 2. Canonical Globe Map Frame [20..236, 74..182] with Double Antique-Brass Bezel
    mx0, my0, mx1, my1 = 20, 74, 236, 182
    d.rectangle([mx0 - 4, my0 - 4, mx1 + 4, my1 + 4], fill=cpal[1])
    d.rectangle([mx0 - 3, my0 - 3, mx1 + 3, my1 + 3], fill=cpal[8])
    d.rectangle([mx0 - 2, my0 - 2, mx1 + 2, my1 + 2], fill=cpal[10])
    d.rectangle([mx0 - 1, my0 - 1, mx1 + 1, my1 + 1], fill=cpal[1])
    # Corner brass brackets
    for cx, cy in ((mx0 - 3, my0 - 3), (mx1 + 1, my0 - 3), (mx0 - 3, my1 + 1), (mx1 + 1, my1 + 1)):
        d.rectangle([cx, cy, cx + 2, cy + 2], fill=cpal[11])

    # 3. Four Blues, Paradise, New World & Calm Belts (Bank 1 interior)
    d.rectangle([mx0, my0, 128, my1], fill=cpal[18])        # West & South Blue
    d.rectangle([128, my0, mx1, my1], fill=cpal[20])        # East & North Blue
    d.rectangle([mx0, 115, 128, 141], fill=cpal[17])        # New World (stormy indigo)
    d.rectangle([128, 115, mx1, 141], fill=cpal[22])        # Paradise (tropical teal-cyan)

    # Subtle painterly wave-etch horizontal stippling across the seas
    for y in range(my0 + 4, my1 - 2, 6):
        if 108 <= y <= 116 or 140 <= y <= 148:
            continue
        for x in range(mx0 + 10, mx1 - 10, 14):
            ox_s = x + ((y // 6) & 1) * 7
            if ox_s + 5 < mx1 - 8:
                if ox_s < 120:
                    c_w = cpal[19] if (y < 115 or y > 141) else cpal[24]
                elif ox_s > 136:
                    c_w = cpal[21] if (y < 115 or y > 141) else cpal[23]
                else:
                    continue
                d.line([(ox_s, y), (ox_s + 4, y)], fill=c_w)

    # Subtle Nautical Latitude/Longitude Rhumb Lines
    for gx in range(36, mx1, 24):
        if 116 <= gx <= 140:
            continue
        gc = cpal[24] if gx < 128 else cpal[25]
        for gy in range(my0 + 2, my1 - 1, 3):
            if not (109 <= gy <= 115 or 141 <= gy <= 147):
                d.point([(gx, gy)], fill=gc)
    for gy in (92, 164):
        for gx in range(mx0 + 9, mx1 - 9, 3):
            if not (118 <= gx <= 138):
                d.point([(gx, gy)], fill=cpal[24] if gx < 128 else cpal[25])

    # Calm Belts (y=109..115 and y=141..147) — misty sage-teal flat sea bands
    for cy0, cy1 in ((109, 115), (141, 147)):
        d.rectangle([mx0, cy0, mx1, cy1], fill=cpal[27])
        d.line([(mx0, cy0), (mx1, cy0)], fill=cpal[28])
        d.line([(mx0, cy1), (mx1, cy1)], fill=cpal[28])
        d.line([(mx0, (cy0 + cy1) // 2), (mx1, (cy0 + cy1) // 2)], fill=cpal[26])

    # Grand Line Equatorial Compass Line (y=128)
    for gx in range(mx0 + 9, mx1 - 9, 2):
        d.point([(gx, 128)], fill=cpal[29] if ((gx >> 1) & 1) else cpal[23])

    # Antique 8-Point Cartographer's Compass Rose etched in SW open sea (x=36, y=166)
    crx, cry = 36, 166
    d.ellipse([crx - 7, cry - 7, crx + 7, cry + 7], outline=cpal[30])
    d.line([(crx - 9, cry), (crx + 9, cry)], fill=cpal[31])
    d.line([(crx, cry - 9), (crx, cry + 9)], fill=cpal[31])
    d.line([(crx - 5, cry - 5), (crx + 5, cry + 5)], fill=cpal[30])
    d.line([(crx - 5, cry + 5), (crx + 5, cry - 5)], fill=cpal[30])
    d.rectangle([crx - 1, cry - 1, crx + 1, cry + 1], fill=cpal[29])

    # Lock interior ocean region to Bank 1 (overridden below by Red Line Bank 2 & Islands Bank 3!)
    dl.rectangle([mx0 + 4, my0 + 4, mx1 - 4, my1 - 4], fill=2)  # Bank 1

    # 4. Sculpted Craggy Crimson Red Line Continents & Reverse Mountain (Bank 2)
    center_rl = [
        (120, my0), (136, my0), (138, 86), (133, 98), (136, 110),
        (134, 128), (137, 146), (133, 160), (137, 172), (135, my1),
        (121, my1), (119, 170), (123, 156), (120, 144), (122, 128),
        (119, 112), (123, 96), (118, 84)
    ]
    d.polygon(center_rl, fill=cpal[35], outline=cpal[33])
    # Sculpted western shadow slope + sunlit eastern ridge spine
    d.line([(123, my0 + 2), (122, 128), (123, my1 - 2)], fill=cpal[34], width=3)
    d.line([(129, my0 + 2), (128, 128), (129, my1 - 2)], fill=cpal[36], width=4)
    d.line([(128, my0 + 2), (128, my1 - 2)], fill=cpal[37], width=2)
    for ry in range(my0 + 6, my1 - 4, 10):
        d.point([(128, ry), (129, ry + 1)], fill=cpal[38])

    left_rl = [(mx0, my0), (mx0 + 7, my0), (mx0 + 9, 96), (mx0 + 6, 116), (mx0 + 8, 138), (mx0 + 6, 162), (mx0 + 8, my1), (mx0, my1)]
    right_rl = [(mx1, my0), (mx1 - 7, my0), (mx1 - 9, 96), (mx1 - 6, 116), (mx1 - 8, 138), (mx1 - 6, 162), (mx1 - 8, my1), (mx1, my1)]
    d.polygon(left_rl, fill=cpal[35], outline=cpal[33])
    d.polygon(right_rl, fill=cpal[35], outline=cpal[33])
    d.line([(mx0 + 3, my0 + 2), (mx0 + 3, my1 - 2)], fill=cpal[37], width=2)
    d.line([(mx1 - 3, my0 + 2), (mx1 - 3, my1 - 2)], fill=cpal[37], width=2)

    # Iconic Reverse Mountain Glowing X-Canal + Twin Cape Exit + Brass Summit Seal
    d.line([(118, 108), (138, 148)], fill=cpal[39], width=3)
    d.line([(138, 108), (118, 148)], fill=cpal[39], width=3)
    d.line([(118, 108), (138, 148)], fill=cpal[40], width=1)
    d.line([(138, 108), (118, 148)], fill=cpal[40], width=1)
    d.line([(128, 128), (140, 128)], fill=cpal[40], width=3)
    d.line([(129, 128), (139, 128)], fill=cpal[41], width=1)
    d.ellipse([125, 125, 131, 131], fill=cpal[43], outline=cpal[33])
    d.point([(127, 127)], fill=cpal[44])
    # Sabaody / Fish-Man Island Pass Gates on outer Red Line meridian
    d.rectangle([mx0, 125, mx0 + 8, 131], fill=cpal[43], outline=cpal[33])
    d.rectangle([mx0 + 1, 126, mx0 + 6, 129], fill=cpal[44])
    d.rectangle([mx1 - 8, 125, mx1, 131], fill=cpal[43], outline=cpal[33])
    d.rectangle([mx1 - 6, 126, mx1 - 1, 129], fill=cpal[44])

    dl.rectangle([116, my0 + 4, 140, my1 - 4], fill=3)  # Bank 2 on center Red Line!
    dl.rectangle([mx0, my0 + 6, mx0 + 9, my1 - 6], fill=3)  # Bank 2 on left outer Red Line!
    dl.rectangle([mx1 - 9, my0 + 6, mx1, my1 - 6], fill=3)  # Bank 2 on right outer Red Line!

    # 5. Hand-Drawn Emerald & Sand Island Archipelagos (Bank 3)
    blobs = [
        (48, 86, 8, 4), (78, 92, 10, 5), (102, 84, 7, 4), (62, 102, 6, 3),
        (158, 92, 7, 4), (184, 86, 9, 4), (208, 84, 8, 4), (170, 103, 6, 3),
        (56, 160, 10, 5), (82, 166, 8, 4), (104, 158, 7, 4),
        (154, 164, 11, 6), (188, 168, 9, 5), (212, 158, 7, 4),
    ]
    for bx, by, rx, ry in blobs:
        # Subtle sea-depth drop shadow
        d.ellipse([bx - rx + 1, by - ry + 2, bx + rx + 1, by + ry + 2], fill=cpal[56])
        # Sandy coastal beach rim
        d.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=cpal[54], outline=cpal[49])
        # Lush emerald island jungle & sunlit hilltop
        d.ellipse([bx - rx + 1, by - ry + 1, bx + rx - 1, by + ry - 1], fill=cpal[51])
        d.ellipse([bx - rx + 2, by - ry + 1, bx + rx - 3, by + ry - 2], fill=cpal[52])
        d.point([(bx - 1, by - 1), (bx, by - 1)], fill=cpal[53])
        dl.rectangle([bx - rx - 1, max(80, by - ry - 1), bx + rx + 1, min(175, by + ry + 2)], fill=4)  # Bank 3!

    save_bg_4bpp_multibank("bg_world_map", img, cpal, bank_lock_img=lock, allow_transparent=False, max_tiles=440)


def write_world_registry_header():
    import math
    os.makedirs(SRC_DIR, exist_ok=True)
    path = os.path.join(SRC_DIR, "world_registry.h")
    sin_vals = [int(round(math.sin(i * 2.0 * math.pi / 256.0) * 256.0)) for i in range(256)]

    # town_id: 1=Foosha, 2=Shells, 3=Orange, 4=Syrup, 5=Baratie, 6=Arlong Park, 10=ReverseMtn, 11=FishMan
    islands = [
        ("FOOSHA VILLAGE",  "EAST BLUE",  "CH.1 ROMANCE DAWN",  14850, -3350, 2,  1, 0),
        ("ALVIDA'S SHIP",   "EAST BLUE",  "CH.1 COBY RESCUE",   13950, -3100, 5,  8, 0),
        ("SHELLS TOWN",     "EAST BLUE",  "CH.1 MORGAN & ZORO", 13000, -2800, 0,  2, 0),
        ("ORANGE TOWN",     "EAST BLUE",  "CH.2 BUGGY ARC",     12050, -2950, 6,  3, 0),
        ("SYRUP VILLAGE",   "EAST BLUE",  "CH.2 USOPP & KURO",  11150, -2500, 7,  4, 0),
        ("BARATIE",         "EAST BLUE",  "CH.2 SANJI & KRIEG", 10400, -2050, 8,  5, 0),
        ("ARLONG PARK",     "EAST BLUE",  "CH.3 NAMI'S ARC",     9650, -2450, 9,  6, 0),
        ("LOGUETOWN",       "EAST BLUE",  "CH.3 GOLD ROGER",     8950, -1950, 0,  7, 0),
        ("REVERSE MTN",     "RED LINE",   "GATE TO PARADISE",    8600, -1620, 3, 10, 1),
        ("TWIN CAPE",       "PARADISE",   "CH.4 LABOON GATE",    8720,     0, 3, 10, 1),
        ("WHISKY PEAK",     "PARADISE",   "CH.4 BAROQUE WKS",    9450,  -260, 5,  9, 0),
        ("LITTLE GARDEN",   "PARADISE",   "CH.4 GIANTS ISLE",   10200,   320, 5, 12, 0),
        ("DRUM ISLAND",     "PARADISE",   "CH.4 CHOPPER ARC",   10950,  -380, 5, 13, 0),
        ("ALABASTA",        "PARADISE",   "CH.5 CROCODILE",     11750,   180, 5, 14, 0),
        ("JAYA",            "PARADISE",   "CH.6 MOCK TOWN",     12550,  -220, 5, 15, 0),
        ("SKYPIEA",         "SKY SEA",    "CH.6 UPPER YARD",    12750,  -520, 5, 16, 0),
        ("WATER 7",         "PARADISE",   "CH.7 FRANKY ARC",    13350,   -80, 0, 17, 0),
        ("ENIES LOBBY",     "PARADISE",   "CH.7 CP9 ROB LUCCI", 14100,   520, 0, 18, 0),
        ("THRILLER BARK",   "FLORIAN",    "CH.8 BROOK & MORIA", 14750,  -360, 5, 19, 0),
        ("SABAODY ARCH.",   "PARADISE",   "CH.9 SABAODY GROVES",15550,    40, 5, 20, 0),
        ("MARINEFORD HQ",   "PARADISE",   "CH.9 SUMMIT WAR",    15720,   640, 0, 23, 0),
        ("AMAZON LILY",     "CALM BELT",  "CH.9 BOA HANCOCK",   14900,  1280, 5, 21, 0),
        ("IMPEL DOWN",      "CALM BELT",  "CH.9 GREAT PRISON",  15550,  1320, 0, 22, 0),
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
        "constexpr int THRILLER_BARK_SPAWN_WX = 0;",
        "constexpr int THRILLER_BARK_SPAWN_WY = 280;",
        "constexpr int THRILLER_BARK_CAM_MIN_X = -640;",
        "constexpr int THRILLER_BARK_CAM_MAX_X = 640;",
        "constexpr int THRILLER_BARK_CAM_MIN_Y = -640;",
        "constexpr int THRILLER_BARK_CAM_MAX_Y = 640;",
        "constexpr int SABAODY_SPAWN_WX = 576;",
        "constexpr int SABAODY_SPAWN_WY = 0;",
        "constexpr int SABAODY_CAM_MIN_X = -640;",
        "constexpr int SABAODY_CAM_MAX_X = 640;",
        "constexpr int SABAODY_CAM_MIN_Y = -640;",
        "constexpr int SABAODY_CAM_MAX_Y = 640;",
        "constexpr int AMAZON_LILY_SPAWN_WX = 280;",
        "constexpr int AMAZON_LILY_SPAWN_WY = 512;",
        "constexpr int AMAZON_LILY_CAM_MIN_X = -640;",
        "constexpr int AMAZON_LILY_CAM_MAX_X = 640;",
        "constexpr int AMAZON_LILY_CAM_MIN_Y = -640;",
        "constexpr int AMAZON_LILY_CAM_MAX_Y = 640;",
        "constexpr int IMPEL_DOWN_SPAWN_WX = 0;",
        "constexpr int IMPEL_DOWN_SPAWN_WY = 408;",
        "constexpr int IMPEL_DOWN_CAM_MIN_X = -640;",
        "constexpr int IMPEL_DOWN_CAM_MAX_X = 640;",
        "constexpr int IMPEL_DOWN_CAM_MIN_Y = -640;",
        "constexpr int IMPEL_DOWN_CAM_MAX_Y = 640;",
        "constexpr int MARINEFORD_SPAWN_WX = 0;",
        "constexpr int MARINEFORD_SPAWN_WY = 152;",
        "constexpr int MARINEFORD_CAM_MIN_X = -640;",
        "constexpr int MARINEFORD_CAM_MAX_X = 640;",
        "constexpr int MARINEFORD_CAM_MIN_Y = -640;",
        "constexpr int MARINEFORD_CAM_MAX_Y = 640;",
        "",
        "#endif",
        "",
    ]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    with open(path, "r", encoding="utf-8") as rf:
        reg_txt = rf.read()
    if "WHISKY_PEAK_SPAWN_WX" not in reg_txt:
        whisky_consts = (
            "constexpr int WHISKY_PEAK_SPAWN_WX = -144;\n"
            "constexpr int WHISKY_PEAK_SPAWN_WY = 120;\n"
            "constexpr int WHISKY_PEAK_CAM_MIN_X = -640;\n"
            "constexpr int WHISKY_PEAK_CAM_MAX_X = 640;\n"
            "constexpr int WHISKY_PEAK_CAM_MIN_Y = -640;\n"
            "constexpr int WHISKY_PEAK_CAM_MAX_Y = 640;\n"
            "constexpr int LITTLE_GARDEN_SPAWN_WX = -48;\n"
            "constexpr int LITTLE_GARDEN_SPAWN_WY = 184;\n"
            "constexpr int LITTLE_GARDEN_CAM_MIN_X = -640;\n"
            "constexpr int LITTLE_GARDEN_CAM_MAX_X = 640;\n"
            "constexpr int LITTLE_GARDEN_CAM_MIN_Y = -640;\n"
            "constexpr int LITTLE_GARDEN_CAM_MAX_Y = 640;\n"
            "constexpr int DRUM_ISLAND_SPAWN_WX = 192;\n"
            "constexpr int DRUM_ISLAND_SPAWN_WY = 176;\n"
            "constexpr int DRUM_ISLAND_CAM_MIN_X = -640;\n"
            "constexpr int DRUM_ISLAND_CAM_MAX_X = 640;\n"
            "constexpr int DRUM_ISLAND_CAM_MIN_Y = -640;\n"
            "constexpr int DRUM_ISLAND_CAM_MAX_Y = 640;\n"
            "constexpr int ALABASTA_SPAWN_WX = -80;\n"
            "constexpr int ALABASTA_SPAWN_WY = 248;\n"
            "constexpr int ALABASTA_CAM_MIN_X = -640;\n"
            "constexpr int ALABASTA_CAM_MAX_X = 640;\n"
            "constexpr int ALABASTA_CAM_MIN_Y = -640;\n"
            "constexpr int ALABASTA_CAM_MAX_Y = 640;\n"
            "constexpr int JAYA_SPAWN_WX = -496;\n"
            "constexpr int JAYA_SPAWN_WY = -168;\n"
            "constexpr int JAYA_CAM_MIN_X = -640;\n"
            "constexpr int JAYA_CAM_MAX_X = 640;\n"
            "constexpr int JAYA_CAM_MIN_Y = -640;\n"
            "constexpr int JAYA_CAM_MAX_Y = 640;\n"
            "constexpr int SKYPIEA_SPAWN_WX = 64;\n"
            "constexpr int SKYPIEA_SPAWN_WY = 144;\n"
            "constexpr int SKYPIEA_CAM_MIN_X = -640;\n"
            "constexpr int SKYPIEA_CAM_MAX_X = 640;\n"
            "constexpr int SKYPIEA_CAM_MIN_Y = -640;\n"
            "constexpr int SKYPIEA_CAM_MAX_Y = 640;\n\n"
        )
        reg_txt = reg_txt.replace("#endif", whisky_consts + "#endif", 1)
        with open(path, "w", encoding="utf-8", newline="\n") as wf:
            wf.write(reg_txt)
    print(f"[OK]   Generated {path} (LIVE Towns + Whisky Peak spawn/camera bounds!)")




def build_iso_themed_boss_arena(theme, bg_name, fg_name):
    """Island-Specific 512x512 2.5D Isometric Boss Arena (Dual-Layer 4bpp, 128-color 8-bank palette).
    Matches exact COLL_SHELLS_ARENA playable courtyard (u in 3..14, v in 3..14) so all boss AI,
    projectiles, and camera framing work identically across every East Blue island!
    Themes: 'orange', 'syrup', 'baratie', 'arlong', 'logue'
    """
    mpal = make_mana_boss_arena_palette()
    if theme == "orange":
        mpal[5]  = (176, 168, 152); mpal[6]  = (204, 196, 176); mpal[7]  = (228, 220, 200)
        mpal[51] = (152, 48, 40);   mpal[52] = (196, 72, 48);   mpal[53] = (232, 112, 56);  mpal[54] = (248, 168, 88)
        mpal[45] = (176, 56, 48);   mpal[46] = (224, 96, 56)
    elif theme == "syrup":
        mpal[4]  = (152, 120, 80);  mpal[5]  = (184, 148, 96);  mpal[6]  = (208, 172, 112); mpal[7]  = (232, 200, 144)
        mpal[36] = (128, 96, 68);   mpal[38] = (168, 128, 88);  mpal[40] = (104, 176, 72);  mpal[41] = (152, 212, 88)
        mpal[45] = (72, 128, 56);   mpal[46] = (104, 168, 64)
    elif theme == "baratie":
        mpal[4]  = (120, 72, 48);   mpal[5]  = (160, 104, 64);  mpal[6]  = (196, 140, 84);  mpal[7]  = (224, 176, 112)
        mpal[10] = (168, 120, 48);  mpal[11] = (216, 168, 56);  mpal[12] = (248, 224, 112)
        mpal[36] = (40, 104, 112);  mpal[38] = (64, 144, 144);  mpal[40] = (224, 176, 56);  mpal[41] = (248, 232, 128)
        mpal[45] = (184, 48, 56);   mpal[46] = (224, 176, 48)
        mpal[51] = (24, 96, 112);   mpal[52] = (48, 144, 144);  mpal[53] = (96, 192, 184);  mpal[54] = (152, 224, 216)
    elif theme == "arlong":
        mpal[4]  = (72, 84, 108);   mpal[5]  = (96, 112, 136);  mpal[6]  = (120, 136, 160); mpal[7]  = (156, 172, 192)
        mpal[10] = (168, 180, 196); mpal[11] = (212, 220, 232); mpal[12] = (244, 248, 248)
        mpal[45] = (184, 48, 56);   mpal[46] = (48, 152, 152)
        mpal[51] = (24, 96, 108);   mpal[52] = (44, 148, 148);  mpal[53] = (88, 192, 184);  mpal[54] = (144, 224, 212)
    elif theme == "logue":
        mpal[4]  = (144, 148, 164); mpal[5]  = (184, 188, 200); mpal[6]  = (212, 216, 224); mpal[7]  = (236, 240, 244)
        mpal[45] = (168, 48, 48);   mpal[46] = (224, 176, 56)
        mpal[51] = (44, 68, 116);   mpal[52] = (64, 100, 156);  mpal[53] = (104, 144, 196); mpal[54] = (152, 192, 224)

    W, H = 512, 512
    bg_fill = mpal[99] if theme in ("baratie", "arlong") else (mpal[25] if theme == "logue" else mpal[19])
    img = Image.new("RGB", (W, H), bg_fill)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 7 if theme in ("baratie", "arlong") else 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img); dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg); dl_fg = ImageDraw.Draw(lock_fg)
    ox, oy = 256, 64

    if theme in ("baratie", "arlong"):
        for y in range(0, H, 16):
            for x in range(0, W, 16):
                d.line([(x + 2, y + 4), (x + 9, y + 4)], fill=mpal[101])
                d.point([(x + 5, y + 3)], fill=mpal[102])
                d.line([(x + 8, y + 12), (x + 14, y + 12)], fill=mpal[98])
    elif theme == "logue":
        for y in range(0, H, 16):
            for x in range(0, W, 16):
                d.rectangle([x, y, x + 15, y + 15], fill=mpal[25], outline=mpal[23])
                d.line([(x + 1, y + 1), (x + 13, y + 1)], fill=mpal[27])
    else:
        for y in range(0, H, 16):
            for x in range(0, W, 16):
                d.point([(x + 2, y + 3), (x + 10, y + 8), (x + 6, y + 13)], fill=mpal[20])
                d.point([(x + 3, y + 2), (x + 11, y + 7)], fill=mpal[21])
                d.point([(x + 13, y + 12)], fill=mpal[18])

    if theme == "syrup":
        for u in range(0, 26):
            for v in range(0, 26):
                if u >= 16 or v >= 16:
                    cx, cy = iso_to_px(u, v, ox, oy)
                    if -24 <= cx <= W + 24 and -16 <= cy <= H + 16:
                        pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
                        d.polygon(pts, fill=mpal[100] if max(u, v) <= 17 else mpal[99])
                        if max(u, v) == 16:
                            d.line([(cx - 8, cy - 2), (cx + 8, cy - 2)], fill=mpal[103])
                        dl_bg.polygon(pts, fill=7)

    for u in range(3, 15):
        for v in range(3, 15):
            cx, cy = iso_to_px(u, v, ox, oy)
            pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
            is_ring = (u == 3 or u == 14 or v == 3 or v == 14)
            if is_ring:
                base_c = mpal[11] if ((u + v) & 1) == 0 else mpal[10]
                d.polygon(pts, fill=base_c, outline=mpal[9])
                d.line([(cx - 11, cy - 1), (cx, cy - 6), (cx + 11, cy - 1)], fill=mpal[12])
            else:
                h_seed = (u * 37 + v * 17) & 7
                base_c = mpal[6] if (h_seed < 5) else mpal[5]
                d.polygon(pts, fill=base_c, outline=(mpal[4] if theme in ("orange", "baratie", "arlong", "logue") else None))
                if theme == "baratie":
                    d.line([(cx - 10, cy), (cx + 10, cy)], fill=mpal[4])
                    d.line([(cx - 8, cy - 2), (cx + 8, cy - 2)], fill=mpal[7])
                elif h_seed in (0, 3):
                    d.point([(cx - 4, cy - 1), (cx + 5, cy + 2)], fill=mpal[7])
                elif h_seed == 2:
                    d.line([(cx - 5, cy + 1), (cx - 2, cy + 1)], fill=mpal[4])
            dl_bg.polygon(pts, fill=1)

    def draw_border_wall(u0, v0, du, dv, h_px):
        nx, ny = iso_to_px(u0, v0, ox, oy); ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy); wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(wx, wy - h_px), (sx, sy - h_px), (sx, sy), (wx, wy)], fill=mpal[38], outline=mpal[33])
        d.polygon([(sx, sy - h_px), (ex, ey - h_px), (ex, ey), (sx, sy)], fill=mpal[36], outline=mpal[33])
        d.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=mpal[40], outline=mpal[33])
        st_y = max(4, h_px - 6)
        d.line([(wx + 1, wy - st_y), (sx - 1, sy - st_y)], fill=mpal[46], width=2)
        d.line([(sx + 1, sy - st_y), (ex - 1, ey - st_y)], fill=mpal[45], width=2)
        dl_bg.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy), (wx, wy)], fill=3)
        fg_h = min(10, h_px)
        dfg.polygon([(nx, ny - h_px), (ex, ey - h_px), (sx, sy - h_px), (wx, wy - h_px)], fill=mpal[40], outline=mpal[33])
        dfg.polygon([(wx, wy - h_px), (sx, sy - h_px), (sx, sy - h_px + fg_h), (wx, wy - h_px + fg_h)], fill=mpal[38], outline=mpal[33])
        dfg.polygon([(sx, sy - h_px), (ex, ey - h_px), (ex, ey - h_px + fg_h), (sx, sy - h_px + fg_h)], fill=mpal[36], outline=mpal[33])
        dl_fg.polygon([(nx - 2, ny - h_px - 2), (ex + 2, ey - h_px), (sx, sy - h_px + fg_h + 2), (wx - 2, wy - h_px + fg_h)], fill=3)

    wall_h = 14 if theme == "baratie" else (24 if theme == "syrup" else 22)
    draw_border_wall(2, 2, 13, 1, wall_h)
    draw_border_wall(2, 3, 1, 12, wall_h)

    ax, ay = iso_to_px(2.5, 2.5, ox, oy)
    if theme == "orange":
        dfg.polygon([(ax - 28, ay - 22), (ax, ay - 56), (ax + 28, ay - 22)], fill=mpal[52], outline=mpal[49])
        dfg.polygon([(ax - 12, ay - 22), (ax, ay - 56), (ax + 4, ay - 22)], fill=mpal[56])
        dfg.line([(ax, ay - 56), (ax, ay - 66)], fill=mpal[49], width=2)
        dfg.polygon([(ax, ay - 66), (ax + 12, ay - 62), (ax, ay - 58)], fill=mpal[60], outline=mpal[49])
        dl_fg.rectangle([ax - 30, ay - 68, ax + 30, ay - 20], fill=4)
    elif theme == "syrup":
        dfg.rectangle([ax - 22, ay - 40, ax + 22, ay - 22], fill=mpal[56], outline=mpal[49])
        dfg.polygon([(ax - 26, ay - 39), (ax, ay - 56), (ax + 26, ay - 39)], fill=mpal[52], outline=mpal[49])
        dl_fg.rectangle([ax - 28, ay - 58, ax + 28, ay - 20], fill=4)
    elif theme == "baratie":
        dfg.ellipse([ax - 22, ay - 46, ax + 22, ay - 16], fill=mpal[52], outline=mpal[49])
        dfg.ellipse([ax - 14, ay - 44, ax + 6, ay - 24], fill=mpal[53])
        dfg.rectangle([ax - 3, ay - 54, ax + 3, ay - 45], fill=mpal[60], outline=mpal[49])
        dl_fg.rectangle([ax - 24, ay - 56, ax + 24, ay - 14], fill=4)
    elif theme == "arlong":
        for hw, ty in [(28, ay - 24), (20, ay - 36), (13, ay - 48)]:
            dfg.polygon([(ax - hw - 4, ty), (ax, ty - 10), (ax + hw + 4, ty), (ax + hw, ty + 4), (ax - hw, ty + 4)],
                        fill=mpal[52], outline=mpal[49])
            dfg.line([(ax - hw, ty - 1), (ax + hw, ty - 1)], fill=mpal[54])
        dl_fg.rectangle([ax - 34, ay - 60, ax + 34, ay - 18], fill=4)
    elif theme == "logue":
        dfg.rectangle([ax - 16, ay - 54, ax - 12, ay - 18], fill=mpal[67], outline=mpal[65])
        dfg.rectangle([ax + 12, ay - 54, ax + 16, ay - 18], fill=mpal[67], outline=mpal[65])
        dfg.line([(ax - 14, ay - 22), (ax + 14, ay - 50)], fill=mpal[66], width=2)
        dfg.line([(ax + 14, ay - 22), (ax - 14, ay - 50)], fill=mpal[66], width=2)
        dfg.rectangle([ax - 20, ay - 58, ax + 20, ay - 52], fill=mpal[69], outline=mpal[65])
        dl_fg.rectangle([ax - 22, ay - 60, ax + 22, ay - 16], fill=5)

    for bu, bv in [(5, 2.5), (12, 2.5), (2.5, 5), (2.5, 12)]:
        bx, by = iso_to_px(bu, bv, ox, oy)
        dfg.rectangle([bx - 4, by - wall_h - 6, bx + 4, by - wall_h + 1], fill=mpal[82], outline=mpal[81])
        dfg.ellipse([bx - 4, by - wall_h - 14, bx + 4, by - wall_h - 5], fill=mpal[91])
        dfg.ellipse([bx - 3, by - wall_h - 13, bx + 3, by - wall_h - 6], fill=mpal[92])
        dfg.ellipse([bx - 2, by - wall_h - 11, bx + 2, by - wall_h - 7], fill=mpal[94])
        dl_fg.rectangle([bx - 6, by - wall_h - 16, bx + 6, by - wall_h + 2], fill=6)

    # Cast SE shadows from NW & NE walls onto the playable courtyard for crisp 2.5D depth
    for su in range(3, 15):
        scx, scy = iso_to_px(su, 3, ox, oy)
        d.polygon([(scx, scy - 8), (scx + 16, scy), (scx + 10, scy + 5), (scx - 10, scy - 3)], fill=mpal[3])
        d.line([(scx - 14, scy - 1), (scx, scy - 8), (scx + 14, scy - 1)], fill=mpal[2])
    for sv in range(3, 15):
        scx, scy = iso_to_px(3, sv, ox, oy)
        d.polygon([(scx - 16, scy), (scx, scy - 8), (scx + 4, scy - 5), (scx - 12, scy + 3)], fill=mpal[3])

    # Signature perimeter corner props (outside playable u=3..14, v=3..14 so collision stays 100% intact!)
    for (pu, pv) in [(1.2, 6), (1.2, 11), (6, 1.2), (11, 1.2)]:
        px_p, py_p = iso_to_px(pu, pv, ox, oy)
        if theme == "orange":
            # Merchant crates & rum barrels outside town square walls
            d.rectangle([px_p - 7, py_p - 9, px_p + 1, py_p + 1], fill=mpal[68], outline=mpal[65])
            d.line([(px_p - 7, py_p - 9), (px_p + 1, py_p + 1)], fill=mpal[66])
            d.ellipse([px_p + 1, py_p - 7, px_p + 9, py_p + 2], fill=mpal[67], outline=mpal[65])
            dl_bg.rectangle([px_p - 9, py_p - 11, px_p + 11, py_p + 4], fill=5)
        elif theme == "syrup":
            # Hillside cypress shrubs & coastal rocks framing the dirt slope
            d.ellipse([px_p - 10, py_p - 12, px_p + 10, py_p + 3], fill=mpal[115], outline=mpal[113])
            d.ellipse([px_p - 7, py_p - 11, px_p + 5, py_p - 2], fill=mpal[117])
            d.point([(px_p - 3, py_p - 8), (px_p + 2, py_p - 6)], fill=mpal[119])
            dl_bg.rectangle([px_p - 11, py_p - 13, px_p + 11, py_p + 4], fill=8)
        elif theme == "baratie":
            # Brass deck bollards & coiled mooring ropes
            d.rectangle([px_p - 3, py_p - 8, px_p + 3, py_p + 1], fill=mpal[60], outline=mpal[49])
            d.ellipse([px_p - 6, py_p - 2, px_p + 6, py_p + 4], fill=mpal[59], outline=mpal[49])
            dl_bg.rectangle([px_p - 8, py_p - 10, px_p + 8, py_p + 6], fill=4)
        elif theme == "arlong":
            # Arlong crimson sun-shark wall medallions along the outer border
            d.ellipse([px_p - 6, py_p - 10, px_p + 6, py_p + 2], fill=mpal[45], outline=mpal[33])
            d.ellipse([px_p - 2, py_p - 6, px_p + 2, py_p - 2], fill=mpal[47])
            dl_bg.rectangle([px_p - 8, py_p - 12, px_p + 8, py_p + 4], fill=3)
        elif theme == "logue":
            # Ornate Loguetown marble plaza bollards & lantern pedestals
            d.rectangle([px_p - 4, py_p - 12, px_p + 4, py_p + 2], fill=mpal[39], outline=mpal[33])
            d.rectangle([px_p - 5, py_p - 14, px_p + 5, py_p - 11], fill=mpal[46], outline=mpal[33])
            dl_bg.rectangle([px_p - 7, py_p - 16, px_p + 7, py_p + 4], fill=3)

    save_bg_4bpp_multibank(bg_name, img, mpal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=490)
    save_bg_4bpp_multibank(fg_name, fg, mpal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=320)


def build_sabaody_coating_area():
    """Sabaody Archipelago 2.5D (1536x1536, ox=768, oy=64) — 100% Lossless GBA 4bpp Multi-Bank Build:
    - 8 groves + central Resin Islet with 8x8 tile-periodic sunlit Sabaody turf, mossy mangrove-root cliff skirts,
      and 8x8 animated turquoise ocean waves.
    - Elevated wooden boardwalk bridges with decorative post-and-rail fences, sagging golden rope swags, and brass caps.
    - 8x8-tile-aligned Yarukiman Mangroves with wide walk-behind FG canopies (H-flip reused, zero overlap bloat) and tight root-base collision.
    - Clean single-bank landmarks with ZERO tile loss or palette bleed: Shakky's Rip-Off Bar (Grove 13), 2.5D Shabondy Auction House (Grove 24),
      Ship Coating Workshop & Coating Resin Station (Grove 01), Marine Patrol Gate (Grove 07), central Resin Pool, and tile-aligned floating soap bubbles.
    """
    W, H = 1536, 1536
    ox, oy = 768, 64
    pal = make_mana_island_palette("shells")

    def _snap8(rgb):
        return (
            min(248, (rgb[0] // 8) * 8),
            min(248, (rgb[1] // 8) * 8),
            min(248, (rgb[2] // 8) * 8),
        )

    # Bank 0 (1..15): Rich sunlit light-green Sabaody terrain ramp
    pal[1] = _snap8((32, 64, 48))
    pal[2] = _snap8((64, 128, 72))
    pal[3] = _snap8((96, 168, 80))
    pal[4] = _snap8((128, 192, 88))
    pal[5] = _snap8((160, 216, 104))
    pal[6] = _snap8((200, 232, 128))
    pal[7] = _snap8((80, 144, 80))
    pal[8] = _snap8((144, 200, 96))
    pal[9] = _snap8((176, 224, 112))

    # Bank 1 cliff skirt greens
    pal[26] = _snap8((152, 208, 104))
    pal[27] = _snap8((96, 160, 80))
    pal[28] = _snap8((64, 120, 72))
    pal[29] = _snap8((40, 88, 56))

    # Bank 2 secondary turf/shadow tones
    pal[34] = _snap8((88, 152, 80))
    pal[35] = _snap8((120, 184, 88))
    pal[36] = _snap8((144, 200, 96))
    pal[37] = _snap8((168, 216, 112))
    pal[38] = _snap8((200, 232, 136))
    pal[42] = _snap8((96, 160, 80))
    pal[43] = _snap8((128, 192, 88))
    pal[44] = _snap8((160, 216, 104))
    pal[45] = _snap8((192, 232, 128))
    pal[46] = _snap8((80, 136, 80))

    # Bank 3, 4, 5 ground-seam match slots -> exact Sabaody turf (zero border halos!)
    pal[59] = _snap8((160, 216, 104))
    pal[60] = _snap8((128, 192, 88))
    pal[77] = _snap8((160, 216, 104))
    pal[78] = _snap8((128, 192, 88))
    pal[89] = _snap8((160, 216, 104))
    pal[90] = _snap8((176, 224, 112))

    # Bank 6 (96..111): Yarukiman Mangrove green trunks, roots, canopies & Sabaody turf match
    pal[103] = _snap8((40, 80, 56))
    pal[104] = _snap8((72, 128, 72))
    pal[105] = _snap8((104, 168, 88))
    pal[106] = _snap8((152, 208, 112))
    pal[107] = _snap8((56, 112, 64))
    pal[108] = _snap8((88, 152, 80))
    pal[109] = _snap8((128, 192, 88))
    pal[110] = _snap8((160, 216, 104))

    # Bank 8 (128..143): Auction House lavender/purple/gold, Resin Tanks, Patrol Gate & Soap Bubbles
    pal[129] = _snap8((32, 24, 48))
    pal[130] = _snap8((72, 32, 104))
    pal[131] = _snap8((120, 64, 152))
    pal[132] = _snap8((168, 104, 200))
    pal[133] = _snap8((112, 200, 232))
    pal[134] = _snap8((184, 240, 248))
    pal[135] = _snap8((248, 248, 248))
    pal[136] = _snap8((248, 208, 72))
    pal[137] = _snap8((208, 152, 48))
    pal[138] = _snap8((64, 136, 200))
    pal[139] = _snap8((40, 88, 144))
    pal[140] = _snap8((216, 208, 224))
    pal[141] = _snap8((176, 168, 192))
    pal[142] = _snap8((160, 216, 104))
    pal[143] = _snap8((128, 192, 88))

    # 8x8 periodic shimmering turquoise ocean (1 tile for open sea, halves shoreline/bridge seam tiles)
    sea_8 = Image.new("RGB", (8, 8), pal[19])
    sp = sea_8.load()
    for x in range(8):
        sp[x, 0] = pal[18]
        sp[x, 7] = pal[18]
    for x in range(1, 7):
        sp[x, 3] = pal[20]
    for x in range(2, 6):
        sp[x, 2] = pal[21]
    sp[4, 2] = pal[22]
    img = Image.new("RGB", (W, H), pal[19])
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            img.paste(sea_8, (x, y))

    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    def make_rounded_grove(u0, v0, u1, v1, corner_cut=2):
        s = set()
        for u in range(u0, u1 + 1):
            for v in range(v0, v1 + 1):
                du = min(u - u0, u1 - u)
                dv = min(v - v0, v1 - v)
                if du + dv < corner_cut:
                    continue
                s.add((u, v))
        return s

    grove_13 = make_rounded_grove(18, 18, 34, 34, corner_cut=3)
    grove_01 = make_rounded_grove(44, 18, 60, 34, corner_cut=3)
    grove_24 = make_rounded_grove(18, 44, 34, 60, corner_cut=3)
    grove_07 = make_rounded_grove(44, 44, 60, 60, corner_cut=3)
    resin_islet = make_rounded_grove(36, 36, 42, 42, corner_cut=2)
    grove_33 = make_rounded_grove(6, 21, 15, 30, corner_cut=2)
    grove_41 = make_rounded_grove(21, 6, 30, 15, corner_cut=2)
    grove_56 = make_rounded_grove(28, 63, 37, 72, corner_cut=2)
    grove_66 = make_rounded_grove(63, 46, 72, 55, corner_cut=2)

    coating_dock = {(u, v) for u in range(60, 66) for v in range(25, 29)}
    br_n = {(u, v) for u in range(34, 45) for v in range(25, 28)}
    br_s = {(u, v) for u in range(34, 45) for v in range(51, 54)}
    br_w = {(u, v) for u in range(25, 28) for v in range(34, 45)}
    br_e = {(u, v) for u in range(51, 54) for v in range(34, 45)}
    br_c1 = {(u, v) for u in range(32, 38) for v in range(32, 38) if abs(u - v) <= 1}
    br_c2 = {(u, v) for u in range(41, 47) for v in range(41, 47) if abs(u - v) <= 1}
    br_33 = {(u, v) for u in range(15, 19) for v in range(25, 28)}
    br_41 = {(u, v) for u in range(25, 28) for v in range(15, 19)}
    br_56 = {(u, v) for u in range(29, 32) for v in range(60, 64)}
    br_66 = {(u, v) for u in range(60, 64) for v in range(50, 53)}
    bridges = br_n | br_s | br_w | br_e | br_c1 | br_c2 | br_33 | br_41 | br_56 | br_66 | coating_dock

    islands_only = (
        grove_13 | grove_01 | grove_24 | grove_07 | resin_islet |
        grove_33 | grove_41 | grove_56 | grove_66
    )
    land = islands_only | bridges

    sorted_islands = sorted(islands_only, key=lambda p: (p[0] + p[1], p[0]))
    draw_sculpted_mana_cliff_edge(d, islands_only, sorted_islands, pal, ox, oy, drop_h=14)
    for (u, v) in sorted_islands:
        cx, cy = iso_to_px(u, v, ox, oy)
        if (u, v + 1) not in islands_only:
            dl_bg.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 24), (cx - 16, cy + 16)], fill=2)
        if (u + 1, v) not in islands_only:
            dl_bg.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 16), (cx, cy + 24)], fill=2)

    def is_grove_path(u, v):
        if (u, v) in grove_13 and (25 <= u <= 27 or 25 <= v <= 27):
            return True
        if (u, v) in grove_01 and (51 <= u <= 53 or 25 <= v <= 27):
            return True
        if (u, v) in grove_24 and (25 <= u <= 27 or 51 <= v <= 53 or (29 <= u <= 31 and v >= 53)):
            return True
        if (u, v) in grove_07 and (51 <= u <= 53 or 50 <= v <= 53):
            return True
        if (u, v) in resin_islet and (38 <= u <= 40 and 38 <= v <= 40):
            return True
        if (u, v) in grove_33 and (10 <= u <= 11 or 25 <= v <= 27):
            return True
        if (u, v) in grove_41 and (25 <= u <= 27 or 10 <= v <= 11):
            return True
        if (u, v) in grove_56 and (29 <= u <= 31 or 67 <= v <= 68):
            return True
        if (u, v) in grove_66 and (67 <= u <= 68 or 50 <= v <= 52):
            return True
        return False

    for (u, v) in sorted(land, key=lambda p: (p[0] + p[1], p[0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        is_edge_isl = (u, v) in islands_only and any(
            (u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if not is_edge_isl or (u, v) in bridges:
            draw_iso_diamond(cd, cx, cy, 0, edge=None)

    # Strictly 8x8 periodic Sabaody turf & oak boardwalk swatches
    sw_p = [[pal[9]] * 8 for _ in range(8)]
    sw_p[1][2] = pal[6]
    sw_p[1][3] = pal[6]
    sw_p[5][6] = pal[6]

    sw_g = [[pal[5]] * 8 for _ in range(8)]
    sw_g[2][2] = pal[3]
    sw_g[2][1] = pal[4]
    sw_g[2][3] = pal[4]
    sw_g[1][2] = pal[4]
    sw_g[1][3] = pal[6]
    sw_g[6][6] = pal[4]
    sw_g[5][6] = pal[6]

    sw_plk = [[pal[53]] * 8 for _ in range(8)]
    for x in range(8):
        sw_plk[0][x] = pal[50]
        sw_plk[4][x] = pal[50]
        sw_plk[1][x] = pal[54]
        sw_plk[5][x] = pal[54]
        sw_plk[3][x] = pal[52]
        sw_plk[7][x] = pal[52]
    sw_plk[2][3] = pal[50]
    sw_plk[6][7] = pal[50]
    sw_plk[2][4] = pal[63]
    sw_plk[6][0] = pal[63]

    t_mask = Image.new("L", (W, H), 0)
    tmd = ImageDraw.Draw(t_mask)
    for (u, v) in sorted(land, key=lambda p: (p[0] + p[1], p[0])):
        cx, cy = iso_to_px(u, v, ox, oy)
        tid = 3 if (u, v) in bridges else (1 if is_grove_path(u, v) else 2)
        tmd.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=tid)

    tm_px = t_mask.load()
    img_px = img.load()
    lb_px = lock_bg.load()
    tables = [None, sw_p, sw_g, sw_plk]
    lks = [0, 1, 1, 4]
    for y in range(H):
        ym = y & 7
        for x in range(W):
            tid = tm_px[x, y]
            if tid:
                img_px[x, y] = tables[tid][ym][x & 7]
                lb_px[x, y] = lks[tid]

    def draw_bridge_fence_segment(draw_tgt, lock_tgt, p0, p1):
        draw_tgt.line([(p0[0], p0[1] - 10), (p1[0], p1[1] - 10)], fill=pal[49], width=4)
        draw_tgt.line([(p0[0], p0[1] - 10), (p1[0], p1[1] - 10)], fill=pal[54], width=2)
        draw_tgt.line([(p0[0], p0[1] - 5), (p1[0], p1[1] - 5)], fill=pal[49], width=2)
        mid_x = (p0[0] + p1[0]) // 2
        mid_y = (p0[1] + p1[1]) // 2 - 7
        draw_tgt.line([(p0[0], p0[1] - 9), (mid_x, mid_y), (p1[0], p1[1] - 9)], fill=pal[63], width=1)
        for (px_p, py_p) in (p0, p1):
            draw_tgt.rectangle([px_p - 2, py_p - 13, px_p + 2, py_p], fill=pal[52], outline=pal[49])
            draw_tgt.point([(px_p - 1, py_p - 12), (px_p, py_p - 12)], fill=pal[63])
        lock_tgt.rectangle([
            min(p0[0], p1[0]) - 2, min(p0[1], p1[1]) - 14,
            max(p0[0], p1[0]) + 2, max(p0[1], p1[1]) + 1,
        ], fill=4)

    straight_bridges = br_n | br_s | br_w | br_e | br_33 | br_41 | br_56 | br_66 | coating_dock
    for (u, v) in sorted(bridges, key=lambda p: (p[0] + p[1], p[0])):
        if (u, v) in islands_only:
            continue
        cx, cy = iso_to_px(u, v, ox, oy)
        is_str = (u, v) in straight_bridges
        if is_str and (u - 1, v) not in land:
            draw_bridge_fence_segment(d, dl_bg, (cx - 16, cy), (cx, cy - 8))
        if is_str and (u, v - 1) not in land:
            draw_bridge_fence_segment(d, dl_bg, (cx, cy - 8), (cx + 16, cy))
        if (u, v + 1) not in land:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 14), (cx - 16, cy + 6)], fill=pal[51], outline=pal[49])
            dl_bg.rectangle([cx - 16, cy, cx + 1, cy + 15], fill=4)
            if is_str:
                draw_bridge_fence_segment(dfg, dl_fg, (cx - 16, cy), (cx, cy + 8))
        if (u + 1, v) not in land:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 6), (cx, cy + 14)], fill=pal[50], outline=pal[49])
            dl_bg.rectangle([cx - 1, cy, cx + 16, cy + 15], fill=4)
            if is_str:
                draw_bridge_fence_segment(dfg, dl_fg, (cx, cy + 8), (cx + 16, cy))

    def make_mangrove_stamp():
        SW, BG_H, FG_H = 112, 32, 160
        cx, cy = 56, 22
        tw = 13

        st_bg = Image.new("RGB", (SW, BG_H), TRANS_KEY)
        db = ImageDraw.Draw(st_bg)
        db.ellipse([cx - 22, cy - 5, cx + 24, cy + 10], fill=pal[108])
        db.ellipse([cx - 15, cy - 3, cx + 17, cy + 7], fill=pal[107])
        for rdx, rdy in [(-20, 6), (-12, 9), (12, 9), (20, 6), (-14, -4), (14, -4)]:
            rx, ry = cx + rdx, cy + rdy
            db.line([(cx, cy - 10), (rx, ry)], fill=pal[103], width=6)
            db.line([(cx, cy - 10), (rx, ry)], fill=pal[105] if rdx < 0 else pal[104], width=3)
            if rdx < 0:
                db.line([(cx - 2, cy - 11), (rx, ry - 1)], fill=pal[106], width=1)
        db.rectangle([cx - tw, 0, cx + tw, cy + 1], fill=pal[105], outline=pal[103])
        db.rectangle([cx - tw + 2, 0, cx - 2, cy - 1], fill=pal[106])
        db.rectangle([cx + 4, 0, cx + tw - 2, cy - 1], fill=pal[104])
        db.line([(cx - 6, 0), (cx - 6, cy - 2)], fill=pal[105], width=1)
        db.line([(cx + 5, 0), (cx + 5, cy - 2)], fill=pal[104], width=1)

        st_fg = Image.new("RGB", (SW, FG_H), TRANS_KEY)
        df = ImageDraw.Draw(st_fg)
        top_y = 44
        df.rectangle([cx - tw + 1, top_y, cx + tw - 1, FG_H - 1], fill=pal[105], outline=pal[103])
        df.rectangle([cx - tw + 3, top_y, cx - 2, FG_H - 1], fill=pal[106])
        df.rectangle([cx + 4, top_y, cx + tw - 3, FG_H - 1], fill=pal[104])
        df.line([(cx - 6, top_y), (cx - 6, FG_H - 1)], fill=pal[105], width=1)
        df.line([(cx + 5, top_y), (cx + 5, FG_H - 1)], fill=pal[104], width=1)
        df.line([(cx - 4, top_y + 12), (cx - 30, top_y - 2)], fill=pal[103], width=6)
        df.line([(cx - 4, top_y + 12), (cx - 30, top_y - 2)], fill=pal[106], width=2)
        df.line([(cx + 4, top_y + 12), (cx + 30, top_y - 2)], fill=pal[103], width=6)
        df.line([(cx + 4, top_y + 12), (cx + 30, top_y - 2)], fill=pal[104], width=2)
        mounds = [
            (-32, 5, 22, 14), (32, 5, 22, 14),
            (-20, -6, 26, 16), (20, -6, 26, 16),
            (-10, -17, 25, 16), (10, -17, 25, 16),
            (0, -24, 28, 16), (0, 5, 28, 14),
        ]
        for mdx, mdy, mrx, mry in mounds:
            mx, my = cx + mdx, top_y + mdy
            df.ellipse([mx - mrx, my - mry, mx + mrx, my + mry], fill=pal[98], outline=pal[97])
            df.ellipse([mx - mrx + 2, my - mry + 1, mx + mrx - 3, my + mry - 2], fill=pal[99])
            df.ellipse([mx - mrx + 4, my - mry + 2, mx + mrx - 6, my + mry - 5], fill=pal[100])
            df.ellipse([mx - mrx + 6, my - mry + 3, mx + int(mrx * 0.2), my - int(mry * 0.1)], fill=pal[101])
            df.ellipse([mx - mrx + 8, my - mry + 4, mx - 1, my - int(mry * 0.3)], fill=pal[102])
        return st_bg, st_fg

    mg_bg_stamp, mg_fg_stamp = make_mangrove_stamp()
    mg_fg_flip = mg_fg_stamp.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    def blit_stamp(dst_img, dst_lock, stamp, x0, y0, lock_val):
        sw, sh = stamp.size
        spx = stamp.load()
        dpx = dst_img.load()
        lpx = dst_lock.load()
        touched = set()
        for ry in range(sh):
            yy = y0 + ry
            if yy < 0 or yy >= H:
                continue
            for rx in range(sw):
                c = spx[rx, ry]
                if c == TRANS_KEY:
                    continue
                xx = x0 + rx
                if xx < 0 or xx >= W:
                    continue
                dpx[xx, yy] = c
                touched.add((xx >> 3, yy >> 3))
        for tx, ty in touched:
            tx0, ty0 = tx << 3, ty << 3
            for dy in range(8):
                for dx in range(8):
                    lpx[tx0 + dx, ty0 + dy] = lock_val

    def draw_yarukiman_mangrove(u, v, short=False, flip_x=False):
        raw_cx, raw_cy = iso_to_px(u, v, ox, oy)
        x0 = ((raw_cx - 56 + 4) // 8) * 8
        bg_y0 = ((raw_cy - 22 + 4) // 8) * 8
        blit_stamp(img, lock_bg, mg_bg_stamp, x0, bg_y0, 7)
        fg_st = mg_fg_flip if flip_x else mg_fg_stamp
        if short:
            top_part = fg_st.crop((0, 0, 112, 112))
            bot_part = fg_st.crop((0, 136, 112, 160))
            fg_y0 = bg_y0 - 136
            blit_stamp(fg, lock_fg, top_part, x0, fg_y0, 7)
            blit_stamp(fg, lock_fg, bot_part, x0, fg_y0 + 112, 7)
        else:
            fg_y0 = bg_y0 - 160
            blit_stamp(fg, lock_fg, fg_st, x0, fg_y0, 7)
        tcx = x0 + 56
        tcy = bg_y0 + 22
        cd.ellipse([tcx - 10, tcy - 4, tcx + 10, tcy + 5], fill=255)

    objs = []

    def draw_shakkys_ripoff_bar():
        u0, v0, du, dv, h_px, pitch = 20, 20, 4, 3, 36, 18
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 20, ey + 10), (sx + 20, sy + 10), (sx, sy)], fill=pal[78])
        p_wx, p_wy = iso_to_px(u0, v0 + dv + 0.8, ox, oy)
        p_sx, p_sy = iso_to_px(u0 + du, v0 + dv + 0.8, ox, oy)
        d.polygon([(wx, wy), (sx, sy), (p_sx, p_sy), (p_wx, p_wy)], fill=pal[72], outline=pal[65])
        d.polygon([(p_wx, p_wy), (p_sx, p_sy), (p_sx, p_sy + 5), (p_wx, p_wy + 5)], fill=pal[71], outline=pal[65])
        _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="plaster")
        mx, my = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(mx - 9, my - 4), (mx + 9, my + 5), (mx + 9, my - 13), (mx - 9, my - 22)], fill=pal[71], outline=pal[65])
        d.line([(mx, my), (mx, my - 18)], fill=pal[65], width=2)
        d.point([(mx - 3, my - 9), (mx + 3, my - 6)], fill=pal[79])
        for i in range(2):
            t0 = (i + 0.22) / 2.0
            t1 = (i + 0.72) / 2.0
            x0 = int(sx + (ex - sx) * t0)
            y0 = int(sy + (ey - sy) * t0)
            x1 = int(sx + (ex - sx) * t1)
            y1 = int(sy + (ey - sy) * t1)
            d.polygon([(x0, y0 - 10), (x1, y1 - 10), (x1, y1 - 18), (x0, y0 - 18)], fill=pal[79], outline=pal[65])
            d.line([(x0 + 2, y0 - 16), (x1 - 2, y1 - 16)], fill=pal[69])
            mx_w = (x0 + x1) // 2
            my_w = (y0 + y1) // 2 - 10
            d.line([(mx_w, my_w), (mx_w, my_w - 8)], fill=pal[70])
        dl_bg.polygon([(wx - 2, wy - h_px), (ex + 2, ey - h_px), (ex + 2, ey + 2), (p_sx + 2, p_sy + 6), (p_wx - 2, p_wy + 6)], fill=5)
        mx0, my0, mx1, my1 = _mana_draw_scalloped_roof_fg(
            dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
            roof_bank=4, ridge_dir="nw_se", roof_style="shingle"
        )
        for i in range(6):
            t0 = i / 6.0
            t1 = (i + 1) / 6.0
            ax0 = int(wx + (sx - wx) * t0)
            ay0 = int(wy + (sy - wy) * t0) - 18
            ax1 = int(wx + (sx - wx) * t1)
            ay1 = int(wy + (sy - wy) * t1) - 18
            poly = [(ax0, ay0), (ax1, ay1), (ax1 - 6, ay1 + 8), (ax0 - 6, ay0 + 8)]
            dfg.polygon(poly, fill=pal[75] if (i % 2 == 0) else pal[69], outline=pal[65])
            dl_fg.polygon(poly, fill=5)
        rcx = (mx0 + mx1) // 2 - 4
        rcy = (my0 + my1) // 2 + 2
        dfg.line([(rcx - 16, rcy + 4), (rcx - 16, rcy - 10)], fill=pal[65], width=2)
        dfg.line([(rcx + 16, rcy + 4), (rcx + 16, rcy - 10)], fill=pal[65], width=2)
        dfg.rectangle([rcx - 22, rcy - 22, rcx + 22, rcy - 6], fill=pal[74], outline=pal[65])
        dfg.rectangle([rcx - 20, rcy - 20, rcx + 20, rcy - 8], outline=pal[79])
        dfg.line([(rcx - 15, rcy - 18), (rcx - 15, rcy - 10)], fill=pal[69], width=2)
        dfg.line([(rcx - 15, rcy - 18), (rcx - 10, rcy - 18)], fill=pal[69], width=1)
        dfg.line([(rcx - 15, rcy - 14), (rcx - 10, rcy - 14)], fill=pal[69], width=1)
        dfg.line([(rcx - 15, rcy - 10), (rcx - 10, rcy - 10)], fill=pal[69], width=1)
        dfg.line([(rcx - 9, rcy - 17), (rcx - 9, rcy - 11)], fill=pal[69], width=1)
        dfg.line([(rcx - 3, rcy - 10), (rcx, rcy - 18), (rcx + 3, rcy - 10)], fill=pal[69], width=2)
        dfg.line([(rcx - 2, rcy - 13), (rcx + 2, rcy - 13)], fill=pal[69], width=1)
        dfg.line([(rcx + 8, rcy - 18), (rcx + 8, rcy - 10)], fill=pal[69], width=2)
        dfg.line([(rcx + 8, rcy - 18), (rcx + 13, rcy - 18)], fill=pal[69], width=1)
        dfg.line([(rcx + 8, rcy - 14), (rcx + 13, rcy - 14)], fill=pal[69], width=1)
        dfg.line([(rcx + 14, rcy - 17), (rcx + 14, rcy - 15)], fill=pal[69], width=1)
        dfg.line([(rcx + 11, rcy - 14), (rcx + 15, rcy - 10)], fill=pal[69], width=2)
        dl_fg.rectangle([rcx - 24, rcy - 24, rcx + 24, rcy + 6], fill=5)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 12, ox, oy, roof_pitch=0, top_margin=0)

    objs.append((44, draw_shakkys_ripoff_bar))

    def draw_coating_workshop_25d():
        u0, v0, du, dv, h_px, pitch = 53, 19, 4, 3, 36, 16
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 20, ey + 10), (sx + 20, sy + 10), (sx, sy)], fill=pal[60])
        p_wx, p_wy = iso_to_px(u0, v0 + dv + 0.8, ox, oy)
        p_sx, p_sy = iso_to_px(u0 + du, v0 + dv + 0.8, ox, oy)
        d.polygon([(wx, wy), (sx, sy), (p_sx, p_sy), (p_wx, p_wy)], fill=pal[53], outline=pal[49])
        d.polygon([(p_wx, p_wy), (p_sx, p_sy), (p_sx, p_sy + 4), (p_wx, p_wy + 4)], fill=pal[51], outline=pal[49])
        _mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="wood")
        mx, my = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(mx - 12, my - 6), (mx + 12, my + 6), (mx + 12, my - 15), (mx - 12, my - 27)], fill=pal[51], outline=pal[49])
        d.line([(mx, my), (mx, my - 21)], fill=pal[49], width=2)
        d.line([(mx - 11, my - 6), (mx - 1, my - 20)], fill=pal[53], width=1)
        d.line([(mx + 1, my - 20), (mx + 11, my + 5)], fill=pal[53], width=1)
        for i in range(2):
            t0 = (i + 0.22) / 2.0
            t1 = (i + 0.72) / 2.0
            x0 = int(sx + (ex - sx) * t0)
            y0 = int(sy + (ey - sy) * t0)
            x1 = int(sx + (ex - sx) * t1)
            y1 = int(sy + (ey - sy) * t1)
            d.polygon([(x0, y0 - 10), (x1, y1 - 10), (x1, y1 - 18), (x0, y0 - 18)], fill=pal[63], outline=pal[49])
            d.line([(x0 + 2, y0 - 16), (x1 - 2, y1 - 16)], fill=pal[62])
        dl_bg.polygon([(wx - 2, wy - h_px), (ex + 2, ey - h_px), (ex + 2, ey + 2), (p_sx + 2, p_sy + 6), (p_wx - 2, p_wy + 6)], fill=4)
        mx0, my0, mx1, my1 = _mana_draw_scalloped_roof_fg(
            dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
            roof_bank=3, ridge_dir="nw_se", roof_style="shingle"
        )
        rcx = (mx0 + mx1) // 2
        rcy = (my0 + my1) // 2 + 2
        dfg.line([(rcx - 12, rcy + 3), (rcx - 12, rcy - 8)], fill=pal[49], width=2)
        dfg.line([(rcx + 12, rcy + 3), (rcx + 12, rcy - 8)], fill=pal[49], width=2)
        dfg.rectangle([rcx - 18, rcy - 20, rcx + 18, rcy - 5], fill=pal[55], outline=pal[49])
        dfg.rectangle([rcx - 16, rcy - 18, rcx + 16, rcy - 7], outline=pal[63])
        dfg.ellipse([rcx - 6, rcy - 17, rcx + 6, rcy - 8], fill=pal[61], outline=pal[58])
        dfg.point([(rcx - 3, rcy - 15), (rcx - 2, rcy - 15)], fill=pal[62])
        dl_fg.rectangle([rcx - 20, rcy - 22, rcx + 20, rcy + 5], fill=4)
        gx0, gy0 = sx + 2, sy - h_px + 2
        gx1, gy1 = sx + 24, sy - h_px - 10
        dfg.line([(gx0, gy0), (gx1, gy1)], fill=pal[49], width=5)
        dfg.line([(gx0, gy0), (gx1, gy1)], fill=pal[54], width=2)
        dfg.line([(gx0, gy0 + 10), (gx0 + 14, gy0 - 4)], fill=pal[51], width=2)
        dfg.line([(gx1 - 2, gy1 + 1), (gx1 - 2, gy1 + 20)], fill=pal[63], width=1)
        dfg.ellipse([gx1 - 5, gy1 + 18, gx1 + 1, gy1 + 24], outline=pal[49], width=2)
        dl_fg.rectangle([gx0 - 2, gy1 - 4, gx1 + 4, gy1 + 26], fill=4)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 12, ox, oy, roof_pitch=0, top_margin=0)

    objs.append((72, draw_coating_workshop_25d))

    def draw_coating_resin_station():
        p_n = iso_to_px(53.2, 29.0, ox, oy)
        p_e = iso_to_px(58.4, 29.0, ox, oy)
        p_s = iso_to_px(58.4, 31.6, ox, oy)
        p_w = iso_to_px(53.2, 31.6, ox, oy)
        d.polygon([p_n, p_e, p_s, p_w], fill=pal[53], outline=pal[49])
        d.polygon([p_w, p_s, (p_s[0], p_s[1] + 5), (p_w[0], p_w[1] + 5)], fill=pal[51], outline=pal[49])
        d.polygon([p_s, p_e, (p_e[0], p_e[1] + 5), (p_s[0], p_s[1] + 5)], fill=pal[50], outline=pal[49])
        dl_bg.polygon([p_n, p_e, (p_e[0], p_e[1] + 6), (p_s[0], p_s[1] + 6), (p_w[0], p_w[1] + 6)], fill=4)
        t1x, t1y = iso_to_px(54.5, 30.2, ox, oy)
        t2x, t2y = iso_to_px(57.2, 30.2, ox, oy)
        for (tx, ty, c_body, c_hi, c_sh) in [
            (t1x, t1y, pal[133], pal[135], pal[138]),
            (t2x, t2y, pal[136], pal[135], pal[137]),
        ]:
            dfg.ellipse([tx - 11, ty - 3, tx + 13, ty + 6], fill=pal[129])
            dfg.rectangle([tx - 10, ty - 26, tx + 10, ty + 2], fill=c_body, outline=pal[129])
            dfg.rectangle([tx - 8, ty - 25, tx - 3, ty + 1], fill=c_hi)
            dfg.rectangle([tx + 4, ty - 25, tx + 9, ty + 1], fill=c_sh)
            dfg.ellipse([tx - 10, ty - 32, tx + 10, ty - 20], fill=c_body, outline=pal[129])
            dfg.ellipse([tx - 7, ty - 30, tx - 1, ty - 24], fill=c_hi)
            dfg.rectangle([tx - 3, ty - 36, tx + 3, ty - 31], fill=pal[131], outline=pal[129])
            dfg.rectangle([tx - 11, ty - 18, tx + 11, ty - 15], fill=pal[130], outline=pal[129])
            dfg.rectangle([tx - 11, ty - 7, tx + 11, ty - 4], fill=pal[130], outline=pal[129])
            dfg.ellipse([tx - 3, ty - 14, tx + 3, ty - 8], fill=pal[135], outline=pal[129])
            dl_fg.rectangle([tx - 12, ty - 37, tx + 12, ty + 6], fill=9)
            cd.ellipse([tx - 11, ty - 6, tx + 11, ty + 6], fill=255)
        dfg.line([(t1x + 8, t1y - 26), (t2x - 8, t2y - 26)], fill=pal[129], width=5)
        dfg.line([(t1x + 8, t1y - 26), (t2x - 8, t2y - 26)], fill=pal[136], width=2)
        dl_fg.rectangle([t1x + 6, t1y - 29, t2x - 6, t2y - 23], fill=9)
        vx, vy = (t1x + t2x) // 2, t1y + 10
        dfg.ellipse([vx - 10, vy - 5, vx + 10, vy + 5], fill=pal[130], outline=pal[129])
        dfg.ellipse([vx - 7, vy - 3, vx + 7, vy + 3], fill=pal[134], outline=pal[133])
        dfg.point([(vx - 3, vy - 1), (vx + 2, vy)], fill=pal[135])
        dl_fg.rectangle([vx - 11, vy - 6, vx + 11, vy + 6], fill=9)

    objs.append((86, draw_coating_resin_station))

    def draw_auction_house_25d():
        u0, v0, du, dv, h_px = 20, 53, 5, 4, 42
        nx, ny = iso_to_px(u0, v0, ox, oy)
        ex, ey = iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = iso_to_px(u0, v0 + dv, ox, oy)
        d.polygon([(ex, ey), (ex + 22, ey + 11), (sx + 22, sy + 11), (sx, sy)], fill=pal[143])
        s_ex, s_ey = iso_to_px(u0 + du + 0.9, v0 + 0.6, ox, oy)
        s_sx, s_sy = iso_to_px(u0 + du + 0.9, v0 + dv - 0.6, ox, oy)
        d.polygon([(sx, sy), (ex, ey), (s_ex, s_ey), (s_sx, s_sy)], fill=pal[140], outline=pal[129])
        d.line([(sx + 4, sy + 2), (ex + 4, ey + 2)], fill=pal[141], width=2)
        d.line([(sx + 8, sy + 4), (ex + 8, ey + 4)], fill=pal[135], width=1)
        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[140], outline=pal[129])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[141], outline=pal[129])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 6), (wx, wy - 6)], fill=pal[141], outline=pal[129])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 6), (sx, sy - 6)], fill=pal[130], outline=pal[129])
        d.line([(wx, wy - h_px + 3), (sx, sy - h_px + 3)], fill=pal[136], width=2)
        d.line([(sx, sy - h_px + 3), (ex, ey - h_px + 3)], fill=pal[137], width=2)
        for t in (0.14, 0.38, 0.62, 0.86):
            cx_w = int(wx + (sx - wx) * t)
            cy_w = int(wy + (sy - wy) * t)
            d.rectangle([cx_w - 3, cy_w - h_px + 5, cx_w + 3, cy_w - 5], fill=pal[135], outline=pal[129])
            d.line([(cx_w + 1, cy_w - h_px + 6), (cx_w + 1, cy_w - 6)], fill=pal[141], width=1)
        for t in (0.16, 0.84):
            cx_e = int(sx + (ex - sx) * t)
            cy_e = int(sy + (ey - sy) * t)
            d.rectangle([cx_e - 3, cy_e - h_px + 5, cx_e + 3, cy_e - 5], fill=pal[140], outline=pal[129])
        emx, emy = (sx + ex) // 2, (sy + ey) // 2
        d.polygon([(emx - 11, emy + 4), (emx + 11, emy - 7), (emx + 11, emy - 29), (emx - 11, emy - 18)], fill=pal[136], outline=pal[129])
        d.polygon([(emx - 8, emy + 2), (emx + 8, emy - 6), (emx + 8, emy - 24), (emx - 8, emy - 16)], fill=pal[130], outline=pal[129])
        d.line([(emx, emy - 2), (emx, emy - 20)], fill=pal[136], width=2)
        for t in (0.26, 0.50, 0.74):
            wx_i = int(wx + (sx - wx) * t)
            wy_i = int(wy + (sy - wy) * t)
            d.rectangle([wx_i - 4, wy_i - 26, wx_i + 4, wy_i - 12], fill=pal[136], outline=pal[129])
            d.rectangle([wx_i - 2, wy_i - 24, wx_i + 2, wy_i - 14], fill=pal[135])
        dl_bg.polygon([(wx - 4, wy - h_px - 2), (ex + 12, ey - h_px - 2), (s_ex + 4, s_ey + 4), (sx, sy + 6), (wx - 4, wy + 4)], fill=9)
        mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - 20
        mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - 20
        dfg.polygon([(nx, ny - h_px), (ex + 3, ey - h_px), (mx1, my1), (mx0, my0)], fill=pal[132], outline=pal[129])
        dfg.polygon([(wx - 3, wy - h_px), (sx, sy - h_px), (mx1, my1), (mx0, my0)], fill=pal[131], outline=pal[129])
        dfg.polygon([(sx, sy - h_px), (ex + 3, ey - h_px), (mx1, my1)], fill=pal[130], outline=pal[129])
        dfg.line([(mx0, my0 + 1), (mx1, my1 + 1)], fill=pal[136], width=2)
        dcx, dcy = (nx + sx) // 2, (ny + sy) // 2 - h_px - 14
        dfg.rectangle([dcx - 20, dcy - 10, dcx + 20, dcy + 6], fill=pal[140], outline=pal[129])
        dfg.ellipse([dcx - 24, dcy - 34, dcx + 24, dcy - 2], fill=pal[131], outline=pal[129])
        dfg.chord([dcx - 22, dcy - 33, dcx + 12, dcy - 4], start=120, end=290, fill=pal[132])
        dfg.arc([dcx - 14, dcy - 33, dcx + 14, dcy - 3], start=270, end=90, fill=pal[130], width=2)
        dfg.line([(dcx, dcy - 34), (dcx, dcy - 2)], fill=pal[136], width=2)
        dfg.ellipse([dcx - 6, dcy - 41, dcx + 6, dcy - 32], fill=pal[136], outline=pal[129])
        dfg.line([(dcx, dcy - 41), (dcx, dcy - 52)], fill=pal[136], width=2)
        dfg.point([(dcx, dcy - 53)], fill=pal[135])
        px_c, py_c = dcx + 8, dcy + 12
        dfg.rectangle([px_c - 18, py_c - 8, px_c + 18, py_c + 4], fill=pal[130], outline=pal[136])
        dfg.line([(px_c - 13, py_c - 2), (px_c + 13, py_c - 2)], fill=pal[136], width=2)
        dfg.ellipse([px_c - 4, py_c - 6, px_c + 4, py_c + 2], fill=pal[136], outline=pal[129])
        dl_fg.rectangle([wx - 8, dcy - 56, ex + 8, sy - h_px + 8], fill=9)
        mark_iso_prism_solid_px(cd, u0, v0, du, dv, 14, ox, oy, roof_pitch=0, top_margin=0)

    objs.append((78, draw_auction_house_25d))

    def draw_patrol_gate():
        p1 = iso_to_px(55, 55, ox, oy)
        p2 = iso_to_px(58, 52, ox, oy)
        for (gx, gy) in (p1, p2):
            d.rectangle([gx - 8, gy - 26, gx + 8, gy + 2], fill=pal[135], outline=pal[129])
            d.rectangle([gx - 6, gy - 16, gx + 6, gy - 8], fill=pal[138], outline=pal[129])
            dl_bg.rectangle([gx - 10, gy - 28, gx + 10, gy + 4], fill=9)
            cd.rectangle([gx - 8, gy - 8, gx + 8, gy + 4], fill=255)
        ax0, ay0 = p1[0], p1[1] - 26
        ax1, ay1 = p2[0], p2[1] - 26
        dfg.polygon([(ax0 - 8, ay0 + 4), (ax0 - 8, ay0 - 10), (ax1 + 8, ay1 - 10), (ax1 + 8, ay1 + 4)], fill=pal[138], outline=pal[129])
        dfg.line([(ax0 - 6, ay0 - 8), (ax1 + 6, ay1 - 8)], fill=pal[135], width=2)
        dl_fg.rectangle([min(ax0, ax1) - 10, min(ay0, ay1) - 12, max(ax0, ax1) + 10, max(ay0, ay1) + 6], fill=9)

    objs.append((112, draw_patrol_gate))

    def draw_resin_center():
        rx, ry = iso_to_px(39, 39, ox, oy)
        d.ellipse([rx - 14, ry - 7, rx + 14, ry + 7], fill=pal[133], outline=pal[129])
        d.ellipse([rx - 8, ry - 4, rx + 8, ry + 4], fill=pal[136], outline=pal[129])
        d.point([(rx - 3, ry - 1), (rx + 2, ry - 2)], fill=pal[135])
        dl_bg.ellipse([rx - 16, ry - 9, rx + 16, ry + 9], fill=9)

    objs.append((78, draw_resin_center))

    mangroves = [
        (20, 31, False, False), (32, 20, True,  True),
        (46, 20, False, False), (48, 33, True,  True),
        (20, 46, False, False), (32, 46, True,  True),
        (46, 46, False, False), (47, 58, True,  True), (58, 46, True, False),
        (9,  24, False, False), (24,  9, True,  True),
        (31, 70, True,  True),  (68, 52, False, True),
    ]
    for (mu, mv, msh, mflp) in mangroves:
        objs.append((mu + mv + 2, lambda mu=mu, mv=mv, msh=msh, mflp=mflp: draw_yarukiman_mangrove(mu, mv, short=msh, flip_x=mflp)))

    for (lu, lv) in [(28, 28), (50, 28), (28, 50), (50, 50)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv: mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    # Live floating physics soap bubbles are rendered dynamically via sabaody_bubble.bmp in main.cpp!
    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

    mark_ground_px(33, 25, 13, 3, 0)
    mark_ground_px(33, 51, 13, 3, 0)
    mark_ground_px(25, 33, 3, 13, 0)
    mark_ground_px(51, 33, 3, 13, 0)
    mark_ground_px(59, 25, 7, 4, 0)
    mark_ground_px(14, 25, 6, 3, 0)
    mark_ground_px(25, 14, 3, 6, 0)
    mark_ground_px(29, 59, 3, 6, 0)
    mark_ground_px(59, 50, 6, 3, 0)
    for k in range(32, 47):
        mark_ground_px(k - 1, k - 1, 3, 3, 0)

    bg_tiles = save_bg_4bpp_multibank(
        "bg_sabaody", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=576
    )
    fg_tiles = save_bg_4bpp_multibank(
        "bg_sabaody_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=544
    )

    coll_192 = downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)

    def is_pt_walk(wx, wy):
        tx = (wx + 768) >> 3
        ty = (wy + 768) >> 3
        if tx < 0 or tx >= 192 or ty < 0 or ty >= 192:
            return False
        return ((rows[ty][tx >> 6] >> (tx & 63)) & 1) == 0

    def is_box_walk(wx, wy):
        fy = wy + 10
        for dx in (-5, 0, 5):
            for dy in (-4, 0, 4):
                if not is_pt_walk(wx + dx, fy + dy):
                    return False
        return True

    def iso_to_world(u, v):
        px_x, px_y = iso_to_px(u, v, ox, oy)
        return (px_x - 768, px_y - 768)

    spawn_wx, spawn_wy = iso_to_world(62, 26)
    targets = [
        ("Grove 01 Coating Dock", *iso_to_world(62, 26)),
        ("Grove 13 Shakky Bar", *iso_to_world(26, 26)),
        ("Central Resin Islet", *iso_to_world(39, 39)),
        ("Grove 24 Auction", *iso_to_world(26, 52)),
        ("Grove 07 Patrol Gate", *iso_to_world(52, 52)),
        ("Grove 33 NW Outer", *iso_to_world(11, 26)),
        ("Grove 41 NE Outer", *iso_to_world(26, 11)),
        ("Grove 56 SW Outer", *iso_to_world(31, 67)),
        ("Grove 66 SE Outer", *iso_to_world(67, 51)),
    ]

    vis = {(spawn_wx, spawn_wy)}
    q = deque([(spawn_wx, spawn_wy)])
    step = 4
    while q:
        cx, cy = q.popleft()
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = cx + dx, cy + dy
                if (nx, ny) not in vis and -756 <= nx <= 756 and -756 <= ny <= 756:
                    if dx != 0 and dy != 0:
                        if not (is_box_walk(cx + dx, cy) and is_box_walk(cx, cy + dy)):
                            continue
                    if is_box_walk(nx, ny):
                        vis.add((nx, ny))
                        q.append((nx, ny))

    for label, twx, twy in targets:
        ok = any(
            (twx + ox_t, twy + oy_t) in vis
            for ox_t in range(-28, 32, 4)
            for oy_t in range(-28, 32, 4)
        )
        print(f"11x9 Target {label:24s} ({twx:4d}, {twy:4d}) -> reachable={ok}")
        assert ok, f"11x9 BFS failed for {label}"

    print(f"Coating Area Sabaody: bg_tiles={bg_tiles}/576 | fg_tiles={fg_tiles}/544 | 11x9 states={len(vis)}")
    return rows



def generate_sabaody_bubble_sheet():
    """8-Frame 32x32 4bpp Iridescent See-Through Sabaody Soap Bubbles + Pop Sparkle Burst:
      0: Tiny (10px)   1: Small (15px)  2: Medium (21px)  3: Medium Wobble
      4: Large (28px)  5: Large Wide    6: Large Tall     7: Pop Burst!
    """
    def _s8(rgb):
        return (min(248, (rgb[0] // 8) * 8), min(248, (rgb[1] // 8) * 8), min(248, (rgb[2] // 8) * 8))

    pal = [
        TRANS_KEY,
        _s8((32, 88, 136)),
        _s8((56, 152, 208)),
        _s8((104, 208, 240)),
        _s8((176, 240, 248)),
        _s8((248, 248, 248)),
        _s8((160, 120, 224)),
        _s8((224, 152, 232)),
        _s8((248, 200, 232)),
        _s8((248, 232, 136)),
        _s8((128, 232, 192)),
        _s8((72, 112, 176)),
        _s8((216, 248, 248)),
        _s8((136, 176, 240)),
        _s8((200, 224, 248)),
        _s8((40, 64, 104)),
    ]

    num_frames = 8
    img = Image.new("RGB", (32, 32 * num_frames), TRANS_KEY)
    px = img.load()

    def draw_soap_bubble(frame_idx, rx, ry):
        y_base = frame_idx * 32
        cx, cy = 15.5, 15.5
        for dy in range(32):
            for dx in range(32):
                nx = (dx - cx) / rx
                ny = (dy - cy) / ry
                r = math.hypot(nx, ny)
                if r > 1.0:
                    continue
                ang = math.atan2(ny, nx)
                col = None
                if r >= 0.84:
                    if -2.8 <= ang <= -0.9:
                        col = pal[3] if r < 0.93 else pal[2]
                    elif 0.15 <= ang <= 1.65:
                        col = pal[7] if r < 0.93 else pal[6]
                    elif -0.9 < ang < 0.15:
                        col = pal[10] if r < 0.93 else pal[2]
                    else:
                        col = pal[13] if r < 0.93 else pal[1]
                elif r >= 0.68:
                    if -2.65 <= ang <= -1.35:
                        col = pal[4]
                    elif 0.35 <= ang <= 1.35:
                        col = pal[8] if (ang > 0.75) else pal[9]
                    elif -0.6 <= ang <= 0.35:
                        col = pal[10] if ((dx + dy) & 1) == 0 else None
                    elif ((dx + dy) & 1) == 0:
                        col = pal[14]
                else:
                    if r >= 0.54 and ((dx + dy) % 3 == 0):
                        col = pal[12] if ny < 0 else pal[8]

                hx = (dx - (cx - rx * 0.38)) / max(1.5, rx * 0.24)
                hy = (dy - (cy - ry * 0.38)) / max(1.5, ry * 0.18)
                if hx * hx + hy * hy <= 1.0:
                    col = pal[5]
                elif (dx - (cx - rx * 0.50)) ** 2 + (dy - (cy - ry * 0.14)) ** 2 <= max(0.8, (rx * 0.11) ** 2):
                    col = pal[5]
                if (dx - (cx + rx * 0.42)) ** 2 + (dy - (cy + ry * 0.40)) ** 2 <= max(0.7, (rx * 0.10) ** 2):
                    col = pal[5]

                if col is not None:
                    px[dx, y_base + dy] = col

    draw_soap_bubble(0, 4.6, 4.6)
    draw_soap_bubble(1, 7.2, 7.2)
    draw_soap_bubble(2, 10.2, 10.2)
    draw_soap_bubble(3, 10.9, 9.4)
    draw_soap_bubble(4, 13.7, 13.7)
    draw_soap_bubble(5, 14.3, 12.6)
    draw_soap_bubble(6, 12.6, 14.3)

    # Frame 7: Crisp sparkling soap-bubble POP burst!
    y7 = 7 * 32
    d = ImageDraw.Draw(img)
    pop_rays = [
        (16, 4, 16, 8, pal[5]), (16, 24, 16, 28, pal[5]),
        (4, 16, 8, 16, pal[5]), (24, 16, 28, 16, pal[5]),
        (7, 7, 10, 10, pal[3]), (25, 7, 22, 10, pal[7]),
        (7, 25, 10, 22, pal[10]), (25, 25, 22, 22, pal[9]),
    ]
    for x0, y0, x1, y1, c in pop_rays:
        d.line([(x0, y7 + y0), (x1, y7 + y1)], fill=c, width=2)
    for dx, dy, c in [
        (11, 5, pal[4]), (21, 6, pal[8]), (6, 12, pal[3]), (26, 12, pal[7]),
        (5, 20, pal[10]), (26, 21, pal[9]), (12, 26, pal[4]), (20, 26, pal[5]),
        (15, 11, pal[5]), (20, 16, pal[4]), (12, 18, pal[8]), (17, 21, pal[5]),
    ]:
        d.rectangle([dx, y7 + dy, dx + 1, y7 + dy + 1], fill=c)

    c2i = {c: i for i, c in enumerate(pal)}
    w, h = img.size
    indices = [c2i[px[x, y]] for y in range(h) for x in range(w)]
    write_bmp_4bpp(os.path.join(OUT_DIR, "sabaody_bubble.bmp"), indices, w, h, pal)
    with open(os.path.join(OUT_DIR, "sabaody_bubble.json"), "w", encoding="utf-8") as jf:
        json.dump({"type": "sprite", "height": 32, "bpp_mode": "bpp_4"}, jf, indent=4)
    print(f"[OK]   Sabaody Physics Soap Bubbles {OUT_DIR}/sabaody_bubble.bmp (32x{h}, {num_frames}f)")


def generate_sabaody_sea_128():
    """128x64 Panoramic Anime Sabaody Archipelago Sea View (sabaody_sea_l + sabaody_sea_r):
    - Towering Yarukiman Mangroves with lush emerald canopies & floating soap bubbles rising over the groves.
    - Boardwalk bridges, coastal docks & resin/bubble highlights along the waterline.
    """
    pal = [
        TRANS_KEY,       # 0 transparent
        (248, 248, 248), # 1 bright soap bubble highlight & surf foam
        (184, 240, 248), # 2 translucent bubble sheen
        (112, 200, 232), # 3 bubble rim & shallow turquoise
        (200, 232, 128), # 4 sunlit light-green canopy tip
        (144, 200, 96),  # 5 mid sunlit Sabaody foliage
        (88, 152, 80),   # 6 shaded green foliage
        (56, 112, 64),   # 7 deep mangrove shadow
        (104, 168, 88),  # 8 Yarukiman mangrove trunk light
        (40, 80, 56),    # 9 Yarukiman mangrove trunk dark / ink
        (192, 144, 88),  # 10 boardwalk & dock plank light
        (120, 72, 48),   # 11 boardwalk & dock plank dark
        (248, 208, 72),  # 12 golden resin / lantern accent
        (168, 104, 200), # 13 Shabondy Auction House violet dome accent
        (64, 136, 200),  # 14 Marine patrol / ocean mid
        (32, 24, 48),    # 15 crisp ink outline
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)

    mangrove_specs = [
        (14, 52, 26, 12, 7),
        (30, 48, 34, 16, 8),
        (48, 51, 28, 13, 7),
        (66, 46, 36, 17, 9),
        (86, 49, 32, 15, 8),
        (104, 47, 35, 16, 9),
        (118, 52, 24, 11, 7),
    ]
    for mx, base_y, th, crx, cry in mangrove_specs:
        top_y = base_y - th
        d.line([(mx, base_y - 2), (mx - 6, base_y + 3)], fill=pal[9], width=2)
        d.line([(mx, base_y - 2), (mx + 6, base_y + 3)], fill=pal[9], width=2)
        d.rectangle([mx - 3, top_y, mx + 3, base_y + 1], fill=pal[8], outline=pal[9])
        d.line([(mx - 1, top_y + 1), (mx - 1, base_y)], fill=pal[4])
        d.ellipse([mx - crx, top_y - cry, mx + crx, top_y + cry // 2], fill=pal[6], outline=pal[9])
        d.ellipse([mx - crx + 2, top_y - cry + 1, mx + crx - 3, top_y + 1], fill=pal[5])
        d.ellipse([mx - crx + 5, top_y - cry + 2, mx + 2, top_y - cry // 3], fill=pal[4])

    d.rectangle([56, 46, 74, 54], fill=pal[13], outline=pal[15])
    d.ellipse([58, 39, 72, 48], fill=pal[13], outline=pal[15])
    d.line([(65, 37), (65, 40)], fill=pal[12], width=2)

    d.rectangle([82, 49, 112, 53], fill=pal[10], outline=pal[11])
    for px_b in range(84, 112, 6):
        d.line([(px_b, 53), (px_b, 58)], fill=pal[11], width=2)

    bubbles = [
        (22, 14, 6), (38, 9, 4), (56, 17, 7), (74, 10, 5),
        (92, 15, 6), (110, 11, 4), (44, 25, 5), (80, 23, 5),
    ]
    for bx, by, br in bubbles:
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=pal[2], outline=pal[3], width=1)
        d.point([(bx - br // 2, by - br // 2), (bx - br // 2 + 1, by - br // 2)], fill=pal[1])

    d.rectangle([2, 57, 125, 62], fill=pal[3])
    d.line([(6, 57), (120, 57)], fill=pal[1], width=2)
    d.line([(12, 60), (114, 60)], fill=pal[2], width=1)

    _save_sea_pano_pair("sabaody_sea", img, pal)
    print("[OK]   Generated 128x64 Panoramic Sabaody Sea View (sabaody_sea_l + sabaody_sea_r)")





def build_amazon_lily_25d_gba():
    """Slight-2.5D GBA-legal (bpp_4_manual) Amazon Lily (1536x1536):
    - Textured 16x8 tile-periodic Sword of Mana jungle meadow grass (Bank 0)
    - Textured 16x8 tile-periodic packed-earth dirt trails with pebbles, ruts,
      stepping stones & seamless grass-tuft borders in Bank 2 (ZERO color clashes!)
    - Textured 16x8 golden sand beaches in Bank 2
    - 8px-snapped Grand Mountain Stairs, Colosseum, Kuja Village, Kuja Palace,
      Jungle Archway, Mushroom Clearing, Harbor Pier & Stone Serpents
    - Minimized raw tile bloat so tile compression never produces rigged/glitched tiles!
    """
    W, H = 1536, 1536
    pal = make_mana_island_palette("shells")

    def _s8(rgb):
        return (min(248, (rgb[0] // 8) * 8), min(248, (rgb[1] // 8) * 8), min(248, (rgb[2] // 8) * 8))

    # Bank 8 (128..143): Kuja Sandstone Cliffs, Carved Serpents, Imperial Crimson/Gold Palace & Purple Mushrooms
    pal[129] = _s8((32, 24, 40))     # ink
    pal[130] = _s8((112, 96, 80))    # dark sandstone / shadow
    pal[131] = _s8((156, 138, 112))  # mid sandstone / cobble mortar
    pal[132] = _s8((200, 182, 144))  # sunlit sandstone / warm terrace
    pal[133] = _s8((120, 128, 116))  # serpent dark stone
    pal[134] = _s8((168, 176, 162))  # serpent mid stone / shaded plaster
    pal[135] = _s8((216, 224, 208))  # sunlit white plaster / limestone
    pal[136] = _s8((192, 48, 40))    # imperial crimson roof / pillars
    pal[137] = _s8((136, 32, 32))    # deep crimson roof shade
    pal[138] = _s8((248, 200, 64))   # imperial gold trim / flame
    pal[139] = _s8((152, 80, 196))   # glowing Kuja purple mushroom cap
    pal[140] = _s8((216, 144, 240))  # mushroom spot / highlight
    pal[141] = _s8((64, 128, 72))    # exact Bank 0 shaded grass blend!
    pal[142] = _s8((96, 168, 72))    # exact Bank 0 mid grass blend!
    pal[143] = _s8((216, 184, 128))  # arena battle sand / warm ochre

    bg = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)
    solid = Image.new("L", (W, H), 255)

    d = ImageDraw.Draw(bg)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    cd = ImageDraw.Draw(solid)

    def pt(nx, ny):
        return (int(nx * 1.536), int(ny * 1.536))

    def pts(pairs):
        return [pt(x, y) for x, y in pairs]

    def sc(v):
        return max(1, int(round(v * 1.536)))

    def draw_sea_king(nx, ny, flip=1):
        cx, cy = pt(nx, ny)
        cx = (cx // 8) * 8; cy = (cy // 8) * 8
        body = [
            (cx - 40 * flip, cy + 12), (cx - 18 * flip, cy - 12),
            (cx - 4 * flip, cy - 22), (cx + 12 * flip, cy - 8),
            (cx + 26 * flip, cy - 18), (cx + 40 * flip, cy + 12),
        ]
        d.polygon(body, fill=pal[17], outline=pal[18])
        d.line([(cx - 44, cy + 12), (cx + 44, cy + 12)], fill=pal[23], width=2)

    draw_sea_king(155, 255, flip=1)
    draw_sea_king(848, 260, flip=-1)

    island_coast = [
        (88, 570), (118, 468), (174, 392), (248, 344), (348, 304),
        (500, 268), (652, 304), (750, 348), (832, 424), (886, 536),
        (872, 614), (904, 714), (880, 774), (804, 796), (756, 776),
        (712, 798), (690, 868), (618, 916), (528, 932), (432, 916),
        (366, 874), (274, 882), (186, 838), (154, 774), (176, 704),
        (118, 646),
    ]

    def expand_poly(poly, sxy, center=(500, 590)):
        return [(center[0] + (x - center[0]) * sxy, center[1] + (y - center[1]) * sxy) for x, y in poly]

    # Coastal surf foam ring (Bank 1)
    d.polygon(pts(expand_poly(island_coast, 1.015)), fill=pal[23])
    dl_bg.polygon(pts(expand_poly(island_coast, 1.02)), fill=2)

    # Coastal sandstone cliffs (Bank 8)
    cliff_base = [(x, y + 20) for x, y in island_coast]
    d.polygon(pts(cliff_base), fill=pal[130], outline=pal[129])
    dl_bg.polygon(pts(cliff_base), fill=9)
    for i in range(len(island_coast)):
        x0, y0 = island_coast[i]
        x1, y1 = island_coast[(i + 1) % len(island_coast)]
        if y0 > 500 or y1 > 500:
            p0, p1 = pt(x0, y0), pt(x1, y1)
            p1b, p0b = pt(x1, y1 + 20), pt(x0, y0 + 20)
            d.polygon([p0, p1, p1b, p0b], fill=pal[131] if x0 < 500 else pal[130], outline=pal[129])

    # 1. Lush 16x8 Tile-Periodic Sword of Mana Jungle Grass (Bank 0, only 2 unique interior tiles!)
    coast_px = pts(island_coast)
    grass_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(grass_mask).polygon(coast_px, fill=255)
    gm_px = grass_mask.load()
    bpx = bg.load()
    lb_px = lock_bg.load()

    # Build 16x8 Sword of Mana meadow grass swatch (Bank 0)
    grass_sw, _ = _make_mana_terrain_16x8("grass", pal, "shells")
    gsp = grass_sw.load()
    grass_tbl = [[gsp[x, y] for x in range(16)] for y in range(8)]

    c_xs = [p[0] for p in coast_px]; c_ys = [p[1] for p in coast_px]
    for yy in range(max(0, min(c_ys)), min(H, max(c_ys) + 1)):
        ym = yy & 7
        row_t = grass_tbl[ym]
        for xx in range(max(0, min(c_xs)), min(W, max(c_xs) + 1)):
            if gm_px[xx, yy]:
                bpx[xx, yy] = row_t[xx & 15]
                lb_px[xx, yy] = 1
    d.line(coast_px + [coast_px[0]], fill=pal[2], width=2)
    cd.polygon(pts(expand_poly(island_coast, 0.92, center=(500, 620))), fill=0)

    # Scatter 16x8-aligned meadow wildflowers & clover tufts across open jungle grass (0 tile bloat!)
    for wy_g in range(420, 910, 48):
        for wx_g in range(140, 860, 56):
            gx_p, gy_p = pt(wx_g, wy_g)
            sx = (gx_p // 16) * 16
            sy = (gy_p // 8) * 8
            if 16 <= sx < W - 16 and 16 <= sy < H - 16 and gm_px[sx + 4, sy + 4]:
                hsh = (wx_g * 7 + wy_g * 13) % 11
                if hsh == 0:
                    d.point([(sx + 2, sy + 2), (sx + 4, sy + 2), (sx + 3, sy + 1), (sx + 3, sy + 3)], fill=pal[10])
                    d.point([(sx + 3, sy + 2)], fill=pal[11])
                elif hsh == 4:
                    d.rectangle([sx + 10, sy + 2, sx + 11, sy + 3], fill=pal[12])
                    d.point([(sx + 10, sy + 2)], fill=pal[10])
                elif hsh == 7:
                    d.point([(sx + 6, sy + 4), (sx + 7, sy + 3), (sx + 8, sy + 4)], fill=pal[13])

    # 2. Textured 16x8 Golden Sand Beaches (Bank 2 — exact grass seam match, ZERO color clash!)
    sand_sw, _ = _make_mana_terrain_16x8("sand", pal, "shells")
    ssp = sand_sw.load()
    sand_tbl = [[ssp[x, y] for x in range(16)] for y in range(8)]

    beach_mask = Image.new("L", (W, H), 0)
    bmd = ImageDraw.Draw(beach_mask)
    landing_beach_poly = pts([(296, 862), (356, 846), (392, 868), (374, 892), (318, 888)])
    harbor_beach_poly = pts([(618, 818), (696, 748), (766, 736), (766, 766), (708, 788), (684, 854), (640, 854)])
    bmd.polygon(landing_beach_poly, fill=255)
    bmd.polygon(harbor_beach_poly, fill=255)
    bm_px = beach_mask.load()
    for poly_b in (landing_beach_poly, harbor_beach_poly):
        bx0 = max(0, min(p[0] for p in poly_b)); bx1 = min(W - 1, max(p[0] for p in poly_b))
        by0 = max(0, min(p[1] for p in poly_b)); by1 = min(H - 1, max(p[1] for p in poly_b))
        for yy in range(by0, by1 + 1):
            ym = yy & 7
            row_s = sand_tbl[ym]
            for xx in range(bx0, bx1 + 1):
                if bm_px[xx, yy]:
                    bpx[xx, yy] = row_s[xx & 15]
                    lb_px[xx, yy] = 3  # Bank 2!
        d.line(poly_b + [poly_b[0]], fill=pal[42], width=2)

    # 3. RICH TEXTURED PACKED-EARTH & PEBBLE DIRT PATHS (Bank 2 — lock=3, exact grass seam match!)
    #    - 16x8 tile-periodic sunlit dirt texture with warm earth ruts, cream pebbles & darker soil grain
    #    - Organic shaded earth edge + scalloped grass-tuft overhang + scattered cobblestone stepping stones!
    dirt_tbl = [[pal[43] for _ in range(16)] for _ in range(8)]
    # Rich 16x8 hand-crafted packed-earth & pebble pattern (Bank 2: 42=shade, 43=mid, 44=lit, 45=pebble hi, 35=stone)
    for y_d in range(8):
        for x_d in range(16):
            if (x_d + y_d * 2) % 7 == 0:
                dirt_tbl[y_d][x_d] = pal[42]
    # Warm sunlit earth streaks & wheel/foot ruts
    for x_d, y_d in [
        (2, 1), (3, 1), (4, 1), (5, 1), (10, 5), (11, 5), (12, 5), (13, 5),
        (1, 5), (2, 5), (9, 1), (10, 1), (14, 2), (6, 6),
    ]:
        dirt_tbl[y_d][x_d] = pal[44]
    # Shaded soil depressions directly below sunlit ruts
    for x_d, y_d in [
        (2, 2), (3, 2), (4, 2), (10, 6), (11, 6), (12, 6), (6, 7), (14, 3),
    ]:
        dirt_tbl[y_d][x_d] = pal[42]
    # Crisp 2px sunlit pebbles with dark underside shadow (tactile 16-bit RPG trail detail!)
    dirt_tbl[1][7] = pal[45]; dirt_tbl[1][8] = pal[44]; dirt_tbl[2][7] = pal[35]; dirt_tbl[2][8] = pal[42]
    dirt_tbl[5][14] = pal[45]; dirt_tbl[5][15] = pal[44]; dirt_tbl[6][14] = pal[35]; dirt_tbl[6][15] = pal[42]
    dirt_tbl[4][4] = pal[37]; dirt_tbl[4][5] = pal[36]; dirt_tbl[5][4] = pal[42]

    path_core_mask = Image.new("L", (W, H), 0)
    path_edge_mask = Image.new("L", (W, H), 0)
    pcm_d = ImageDraw.Draw(path_core_mask)
    pem_d = ImageDraw.Draw(path_edge_mask)

    main_trail = [
        (686, 836), (674, 804), (648, 758), (620, 796), (558, 836), (474, 842),
        (434, 796), (398, 756), (344, 774), (274, 754), (234, 714),
        (232, 650), (196, 594), (222, 566),
    ]
    trail_branches = [
        (main_trail, 24),
        ([(398, 756), (434, 728), (476, 706), (534, 718), (632, 724), (632, 676)], 22),
        ([(510, 838), (510, 868)], 22),
        ([(354, 592), (414, 586), (456, 548), (456, 496)], 25),
        ([(414, 586), (464, 628), (512, 654)], 23),
    ]

    for waypoints, width_n in trail_branches:
        w_px = sc(width_n)
        px_pts = pts(waypoints)
        for i in range(len(px_pts) - 1):
            p_a, p_b = px_pts[i], px_pts[i + 1]
            pem_d.line([p_a, p_b], fill=255, width=w_px + 6)
            pem_d.ellipse([p_a[0] - w_px // 2 - 3, p_a[1] - w_px // 2 - 3,
                           p_a[0] + w_px // 2 + 3, p_a[1] + w_px // 2 + 3], fill=255)
            pem_d.ellipse([p_b[0] - w_px // 2 - 3, p_b[1] - w_px // 2 - 3,
                           p_b[0] + w_px // 2 + 3, p_b[1] + w_px // 2 + 3], fill=255)
            pcm_d.line([p_a, p_b], fill=255, width=w_px)
            pcm_d.ellipse([p_a[0] - w_px // 2, p_a[1] - w_px // 2,
                           p_a[0] + w_px // 2, p_a[1] + w_px // 2], fill=255)
            pcm_d.ellipse([p_b[0] - w_px // 2, p_b[1] - w_px // 2,
                           p_b[0] + w_px // 2, p_b[1] + w_px // 2], fill=255)
            cd.line([p_a, p_b], fill=0, width=w_px + 18)
            cd.ellipse([p_a[0] - w_px // 2 - 9, p_a[1] - w_px // 2 - 9,
                        p_a[0] + w_px // 2 + 9, p_a[1] + w_px // 2 + 9], fill=0)

    # Blit textured Bank 2 dirt paths with organic earth rims & mossy grass-edge tufts (ZERO color clashes!)
    pcm_px = path_core_mask.load()
    pem_px = path_edge_mask.load()
    for yy in range(sc(470), sc(895)):
        ym = yy & 7
        row_d = dirt_tbl[ym]
        for xx in range(sc(160), sc(740)):
            if pcm_px[xx, yy]:
                bpx[xx, yy] = row_d[xx & 15]
                lb_px[xx, yy] = 3  # Bank 2!
            elif pem_px[xx, yy]:
                # Organic weathered trail shoulder: alternating shaded earth & creeping grass blades
                pat = (xx + yy * 2) & 3
                if pat == 0:
                    bpx[xx, yy] = pal[41]  # Bank 2 exact shaded grass blade!
                elif pat == 1:
                    bpx[xx, yy] = pal[42]  # Bank 2 warm earth border!
                else:
                    bpx[xx, yy] = pal[42] if (yy > 0 and pcm_px[xx, yy - 1]) else pal[44]
                lb_px[xx, yy] = 3  # Bank 2!

    # Add 8x8-aligned worn limestone stepping stones along the main trails & trail junctions!
    stepping_spots = [
        (674, 804), (648, 758), (558, 836), (474, 842), (398, 756),
        (274, 754), (232, 650), (476, 706), (566, 720), (414, 586),
        (456, 548), (464, 628), (510, 854),
    ]
    for sx_n, sy_n in stepping_spots:
        spx, spy = pt(sx_n, sy_n)
        spx = (spx // 16) * 16 + 4
        spy = (spy // 8) * 8 + 2
        if pcm_px[spx, spy]:
            d.rectangle([spx - 3, spy - 2, spx + 4, spy + 2], fill=pal[37], outline=pal[34])
            d.line([(spx - 2, spy - 1), (spx + 3, spy - 1)], fill=pal[38])
            d.rectangle([spx + 6, spy + 1, spx + 11, spy + 4], fill=pal[36], outline=pal[34])
            d.line([(spx + 7, spy + 2), (spx + 10, spy + 2)], fill=pal[37])

    def draw_bush_cluster(target_d, target_l, cx, cy, w_px, h_px):
        cx = (cx // 8) * 8; cy = (cy // 8) * 8
        blobs = [
            (-int(w_px * 0.34), int(h_px * 0.12), int(w_px * 0.34), int(h_px * 0.44)),
            (int(w_px * 0.34), int(h_px * 0.12), int(w_px * 0.32), int(h_px * 0.42)),
            (0, -int(h_px * 0.16), int(w_px * 0.38), int(h_px * 0.48)),
        ]
        for bx, by, rx, ry in blobs:
            rx, ry = max(6, rx), max(5, ry)
            target_d.ellipse([cx + bx - rx, cy + by - ry, cx + bx + rx, cy + by + ry], fill=pal[98], outline=pal[97])
            target_d.ellipse([cx + bx - rx + 3, cy + by - ry + 2, cx + bx + rx - 4, cy + by + ry - 4], fill=pal[100])
            target_d.ellipse([cx + bx - rx + 5, cy + by - ry + 3, cx + bx + 2, cy + by], fill=pal[101])
        target_l.rectangle([cx - w_px, cy - h_px, cx + w_px, cy + h_px], fill=7)

    def draw_crag(poly_n, ridge_n, moss_cap=True, solid_base=True):
        """Tile-periodic 2.5D textured mountain crag (16x16 repeating rock strata & ledges)."""
        poly = pts(poly_n)
        ridge = pts(ridge_n)
        xs = [x for x, _ in poly]
        ys = [y for _, y in poly]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        rx_top = ridge[0][0]

        d.polygon(poly, fill=pal[131], outline=pal[129])
        left_side = [q for q in poly if q[0] <= rx_top + 12]
        lit_poly = left_side + list(reversed(ridge))
        if len(lit_poly) >= 3:
            d.polygon(lit_poly, fill=pal[132])
        right_side = [q for q in poly if q[0] >= rx_top]
        sh_poly = list(ridge) + list(reversed(right_side))
        if len(sh_poly) >= 3:
            d.polygon(sh_poly, fill=pal[130])

        mw, mh = x1 - x0 + 1, y1 - y0 + 1
        cmask = Image.new("L", (mw, mh), 0)
        ImageDraw.Draw(cmask).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
        mpx = cmask.load()

        def ridge_x_at(yy):
            if len(ridge) < 2:
                return rx_top
            for k in range(len(ridge) - 1):
                ry0, ry1 = ridge[k][1], ridge[k + 1][1]
                if ry0 <= yy <= ry1 or k == len(ridge) - 2:
                    t = 0.0 if ry1 == ry0 else max(0.0, min(1.0, (yy - ry0) / float(ry1 - ry0)))
                    return int(ridge[k][0] + (ridge[k + 1][0] - ridge[k][0]) * t)
            return rx_top

        for yy in range(y0 + 4, y1 - 2):
            rx_y = ridge_x_at(yy)
            ym = yy & 15
            for xx in range(x0, x1 + 1):
                if mpx[xx - x0, yy - y0] == 0:
                    continue
                xm = xx & 15
                if xx < rx_y - 1:
                    if ym == 0 or (ym == 8 and xm < 12):
                        bpx[xx, yy] = pal[131]
                    elif ym == 1 and xm < 10:
                        bpx[xx, yy] = pal[135]
                    elif (xm == 0 and ym < 8) or (xm == 8 and ym >= 8):
                        bpx[xx, yy] = pal[131]
                elif xx > rx_y + 1:
                    if ym == 0 or (ym == 8 and xm >= 4):
                        bpx[xx, yy] = pal[129]
                    elif (xm == 4 and ym < 8) or (xm == 12 and ym >= 8):
                        bpx[xx, yy] = pal[129]
                    elif ym == 1 and xm >= 6:
                        bpx[xx, yy] = pal[131]

        d.line(ridge, fill=pal[129], width=2)
        d.line(poly + [poly[0]], fill=pal[129], width=2)
        dl_bg.polygon(poly, fill=9)

        if moss_cap:
            ax, ay = ridge[0]
            draw_bush_cluster(dfg, dl_fg, ax, ay + 6, max(32, int((x1 - x0) * 0.38)), max(16, int((y1 - y0) * 0.14)))
        if solid_base:
            base_poly = [(x, max(y, int(y0 + (y1 - y0) * 0.55))) for x, y in poly]
            cd.polygon(base_poly, fill=255)

    def draw_stone_serpent(target_d, target_l, nx, ny, facing=1, scale=1.0, tall=True, solid_pedestal=True):
        """8px-snapped 2.5D Stone Serpent Statue with zero square halo artifacts."""
        raw_cx, raw_cy = pt(nx, ny)
        cx = (raw_cx // 8) * 8
        cy = (raw_cy // 8) * 8
        s = scale * 1.536
        r1x, r1y = int(16 * s), int(9 * s)
        target_d.ellipse([cx - r1x, cy - r1y, cx + r1x, cy + r1y], fill=pal[133], outline=pal[129], width=2)
        target_d.ellipse([cx - r1x + 3, cy - r1y - int(4 * s), cx + r1x - 3, cy + int(4 * s)],
                         fill=pal[134], outline=pal[129], width=2)
        neck_h = int((30 if tall else 18) * s)
        neck_pts = [
            (cx - int(6 * s * facing), cy - int(4 * s)),
            (cx - int(10 * s * facing), cy - int(neck_h * 0.52)),
            (cx - int(3 * s * facing), cy - neck_h),
            (cx + int(7 * s * facing), cy - neck_h + int(3 * s)),
            (cx + int(6 * s * facing), cy - int(3 * s)),
        ]
        dfg.polygon(neck_pts, fill=pal[134], outline=pal[129])
        hx = cx + int(5 * s * facing)
        hy = cy - neck_h - int(2 * s)
        hw, hh = int(10 * s), int(6 * s)
        dfg.ellipse([hx - hw, hy - hh, hx + hw, hy + hh], fill=pal[135], outline=pal[129], width=2)
        dfg.point([(hx + int(3 * s * facing), hy - 1)], fill=pal[136])
        # Lock ONLY the serpent pedestal ellipse (not an oversized rectangle over adjacent dirt!)
        target_l.ellipse([cx - r1x - 1, cy - r1y - int(4 * s), cx + r1x + 1, cy + r1y + 1], fill=9)
        dl_fg.rectangle([cx - r1x - 4, hy - hh - 4, cx + r1x + 4, cy + 4], fill=9)
        if solid_pedestal:
            cd.ellipse([cx - r1x + 2, cy - r1y + 1, cx + r1x - 2, cy + r1y - 1], fill=255)

    def draw_imperial_roof(target_d, target_l, x0, y0, x1, y1, ridge_h, gold=False, side_dx=14):
        """True 2.5D 3/4-angle Chinese upturned hip-and-gable roof (front slope + shaded 2:1 right hip)."""
        c_mid = pal[138] if gold else pal[136]
        c_dk = pal[130] if gold else pal[137]
        c_rim = pal[135] if gold else pal[138]
        side_dy = max(4, side_dx // 2)
        w_f = max(16, x1 - x0)
        mx = (x0 + x1) // 2 + side_dx // 4
        rw = max(8, w_f // 4)
        ry = y0 - ridge_h

        fl = (x0 - 7, y0 - 3)
        fl_in = (x0 + 2, y0 + 5)
        fr_in = (x1 - 2, y1 + 5)
        fr = (x1 + 5, y1 - 2)
        br = (x1 + side_dx + 4, y1 - side_dy - 4)
        rl = (mx - rw, ry)
        rr = (mx + rw, ry)

        target_d.polygon([fl_in, fr_in, (fr_in[0], fr_in[1] + 3), (fl_in[0], fl_in[1] + 3)], fill=pal[129])
        target_d.polygon([fr_in, br, (br[0], br[1] + 3), (fr_in[0], fr_in[1] + 3)], fill=pal[129])
        target_d.polygon([fl, fl_in, fr_in, fr, rr, rl], fill=c_mid, outline=pal[129])

        n_ribs = max(4, w_f // 12)
        for ri in range(1, n_ribs):
            tf = ri / float(n_ribs)
            rx_t = int(rl[0] + (rr[0] - rl[0]) * tf)
            rx_b = int(fl_in[0] + (fr_in[0] - fl_in[0]) * tf)
            target_d.line([(rx_t, ry + 2), (rx_b, y0 + 3)], fill=c_dk, width=1)

        target_d.polygon([fr_in, fr, br, rr], fill=c_dk, outline=pal[129])
        for ri in (0.33, 0.66):
            rx_b = int(fr[0] + (br[0] - fr[0]) * ri)
            ry_b = int(fr[1] + (br[1] - fr[1]) * ri)
            target_d.line([(rr[0], rr[1] + 2), (rx_b, ry_b)], fill=pal[129], width=1)

        target_d.line([rl, fl], fill=c_rim, width=2)
        target_d.line([rr, fr_in], fill=c_rim, width=2)
        target_d.line([rr, br], fill=c_rim, width=2)
        target_d.line([fl, fl_in, fr_in, fr], fill=c_rim, width=2)
        target_d.line([fr, br], fill=c_rim, width=2)

        target_d.line([(rl[0] - 4, ry - 1), (rr[0] + 4, ry - 1)], fill=pal[129], width=4)
        target_d.line([(rl[0] - 3, ry - 1), (rr[0] + 3, ry - 1)], fill=pal[138], width=2)
        target_d.rectangle([rl[0] - 5, ry - 5, rl[0] - 1, ry - 1], fill=pal[138], outline=pal[129])
        target_d.rectangle([rr[0] + 1, ry - 5, rr[0] + 5, ry - 1], fill=pal[138], outline=pal[129])

        target_l.rectangle([x0 - 10, ry - 7, x1 + side_dx + 8, y1 + 9], fill=9)

    def draw_kuja_building(nx, ny, w_n, h_n, wall_h_n, tiers=1, to_fg_roof=True, solid_box=True):
        """True 2.5D 3/4-perspective Chinese-style Kuja Palace & Village House (8px-snapped)."""
        raw_cx, raw_cy = pt(nx, ny)
        cx = (raw_cx // 8) * 8
        cy = (raw_cy // 8) * 8
        hw = max(16, (sc(w_n * 0.5) // 8) * 8)
        hh = max(12, (sc(h_n * 0.5) // 4) * 4)
        wh = max(16, (sc(wall_h_n) // 4) * 4)
        side_dx = max(16, min(32, ((hw // 2) // 8) * 8))
        side_dy = side_dx // 2
        by = cy + hh

        d.polygon([(cx - hw + 6, by + 6), (cx + hw + side_dx + 10, by - side_dy + 6),
                   (cx + hw + side_dx + 10, by - side_dy - 4), (cx - hw + 6, by - 4)], fill=pal[130])

        d.rectangle([cx - hw - 3, by - 6, cx + hw + 2, by + 5], fill=pal[131], outline=pal[129], width=2)
        d.line([(cx - hw - 1, by - 5), (cx + hw, by - 5)], fill=pal[132], width=1)
        d.polygon([(cx + hw + 2, by + 5), (cx + hw + side_dx + 3, by - side_dy + 5),
                   (cx + hw + side_dx + 3, by - side_dy - 6), (cx + hw + 2, by - 6)],
                  fill=pal[130], outline=pal[129])

        d.rectangle([cx - hw, by - wh - 6, cx + hw, by - 5], fill=pal[135], outline=pal[129], width=2)
        d.rectangle([cx - hw + 1, by - wh - 5, cx + hw - 1, by - wh - 1], fill=pal[137])
        d.line([(cx - hw + 1, by - wh), (cx + hw - 1, by - wh)], fill=pal[138], width=1)
        d.polygon([(cx + hw, by - 5), (cx + hw + side_dx, by - side_dy - 5),
                   (cx + hw + side_dx, by - side_dy - wh - 6), (cx + hw, by - wh - 6)],
                  fill=pal[134], outline=pal[129])
        d.polygon([(cx + hw + 1, by - wh - 5), (cx + hw + side_dx - 1, by - side_dy - wh - 5),
                   (cx + hw + side_dx - 1, by - side_dy - wh - 1), (cx + hw + 1, by - wh - 1)],
                  fill=pal[137])

        for tp in (0.04, 0.28, 0.72, 0.96):
            px_p = int((cx - hw) + (2 * hw) * tp)
            d.rectangle([px_p - 2, by - wh - 5, px_p + 2, by - 6], fill=pal[136], outline=pal[129])
        smx = cx + hw + side_dx // 2
        smy = by - side_dy // 2
        d.rectangle([smx - 1, smy - wh - 5, smx + 2, smy - 6], fill=pal[137])
        d.rectangle([cx + hw + side_dx - 2, by - side_dy - wh - 5, cx + hw + side_dx + 1, by - side_dy - 6], fill=pal[137])

        dw = max(7, hw // 4)
        dh = max(11, int(wh * 0.62))
        d.rectangle([cx - dw - 2, by - 5 - dh - 2, cx + dw + 2, by - 5], fill=pal[136], outline=pal[129])
        d.rectangle([cx - dw, by - 5 - dh, cx + dw, by - 5], fill=pal[129])
        d.rectangle([cx - dw - 2, by - 5, cx + dw + 2, by + 2], fill=pal[132], outline=pal[129])
        d.line([(cx - dw, by - 2), (cx + dw, by - 2)], fill=pal[129], width=1)
        if hw >= 24:
            for wx_f in (0.16, 0.84):
                wx_c = int((cx - hw) + (2 * hw) * wx_f)
                wy_c = by - wh // 2 - 5
                d.rectangle([wx_c - 4, wy_c - 5, wx_c + 4, wy_c + 4], fill=pal[130], outline=pal[129])
                d.line([(wx_c, wy_c - 4), (wx_c, wy_c + 3)], fill=pal[138], width=1)
                d.line([(wx_c - 3, wy_c), (wx_c + 3, wy_c)], fill=pal[138], width=1)
        if side_dx >= 14:
            swx = cx + hw + side_dx // 2
            swy = by - side_dy // 2 - wh // 2 - 5
            d.polygon([(swx - 3, swy - 4), (swx + 3, swy - 7), (swx + 3, swy + 1), (swx - 3, swy + 4)],
                      fill=pal[129], outline=pal[137])

        dl_bg.rectangle([cx - hw - 6, by - wh - side_dy - 10, cx + hw + side_dx + 12, by + 8], fill=9)

        if solid_box:
            cd.rectangle([cx - hw - 2, by - wh // 2, cx + hw + side_dx, by + 4], fill=255)

        rtgt = dfg if to_fg_roof else d
        rlock = dl_fg if to_fg_roof else dl_bg
        cur_y = by - wh - 6
        cur_hw = hw + 5
        cur_sdx = side_dx
        for ti in range(tiers):
            rh = max(16, int(sc(16) * (0.86 ** ti)))
            draw_imperial_roof(rtgt, rlock, cx - cur_hw, cur_y, cx + cur_hw, cur_y, rh, gold=False, side_dx=cur_sdx)
            if ti < tiers - 1:
                nhw = max(16, (int(cur_hw * 0.70) // 8) * 8)
                nwh = max(16, (int(wh * 0.60) // 4) * 4)
                nsdx = max(8, (int(cur_sdx * 0.72) // 4) * 4)
                nsdy = nsdx // 2
                ny_u = cur_y - rh + 2
                rtgt.rectangle([cx - nhw, ny_u - nwh, cx + nhw, ny_u + 1], fill=pal[135], outline=pal[129], width=2)
                rtgt.polygon([(cx + nhw, ny_u + 1), (cx + nhw + nsdx, ny_u - nsdy + 1),
                              (cx + nhw + nsdx, ny_u - nsdy - nwh), (cx + nhw, ny_u - nwh)],
                             fill=pal[134], outline=pal[129])
                rtgt.line([(cx - nhw - 2, ny_u - 2), (cx + nhw + 2, ny_u - 2)], fill=pal[138], width=2)
                rtgt.line([(cx + nhw + 2, ny_u - 2), (cx + nhw + nsdx + 1, ny_u - nsdy - 2)], fill=pal[138], width=2)
                for tp in (0.12, 0.38, 0.62, 0.88):
                    px_u = int((cx - nhw) + (2 * nhw) * tp)
                    rtgt.rectangle([px_u - 2, ny_u - nwh + 1, px_u + 2, ny_u], fill=pal[136])
                rlock.rectangle([cx - nhw - 4, ny_u - nwh - nsdy - 4, cx + nhw + nsdx + 4, ny_u + 4], fill=9)
                cur_y = ny_u - nwh
                cur_hw = nhw + 5
                cur_sdx = nsdx
            else:
                fy = cur_y - rh - 2
                f_cx = cx + cur_sdx // 4
                rtgt.rectangle([f_cx - 2, fy - 10, f_cx + 2, fy + 1], fill=pal[138], outline=pal[129])
                rtgt.ellipse([f_cx - 5, fy - 13, f_cx + 5, fy - 5], fill=pal[138], outline=pal[129])

    # Northern Mountain Crags
    draw_crag([(176, 434), (196, 338), (222, 280), (254, 258), (282, 286), (304, 344), (322, 418)],
              [(254, 258), (264, 334), (252, 420)], moss_cap=True)
    draw_crag([(136, 476), (156, 384), (174, 338), (206, 338), (224, 388), (238, 452)],
              [(186, 338), (196, 396), (188, 458)], moss_cap=True)
    draw_crag([(672, 428), (696, 334), (722, 288), (754, 274), (784, 308), (808, 372), (826, 458)],
              [(754, 274), (762, 354), (752, 444)], moss_cap=True)
    draw_crag([(742, 502), (768, 408), (794, 362), (828, 354), (856, 402), (882, 518)],
              [(820, 356), (826, 432), (818, 506)], moss_cap=True)
    draw_crag([(312, 426), (336, 296), (362, 224), (394, 192), (422, 246), (438, 328), (446, 434)],
              [(394, 192), (402, 294), (392, 426)], moss_cap=False)
    draw_crag([(554, 434), (568, 304), (592, 244), (618, 210), (646, 254), (668, 334), (682, 426)],
              [(618, 210), (626, 308), (616, 426)], moss_cap=False)
    draw_crag([(384, 444), (414, 244), (444, 144), (478, 96), (524, 78), (558, 118), (586, 224), (614, 444)],
              [(548, 108), (556, 226), (546, 438)], moss_cap=False)

    # Carved Kanji on Peak
    kx, ky = pt(498, 154)
    d.line([(kx - 34, ky - 12), (kx - 14, ky - 12), (kx - 14, ky + 10), (kx - 6, ky + 12)], fill=pal[129], width=4)
    d.line([(kx - 24, ky - 22), (kx - 28, ky + 2), (kx - 38, ky + 16)], fill=pal[129], width=4)
    d.rectangle([kx + 6, ky - 10, kx + 18, ky + 2], outline=pal[129], width=3)
    d.line([(kx + 12, ky - 18), (kx + 12, ky + 14)], fill=pal[129], width=3)
    d.line([(kx + 24, ky - 16), (kx + 42, ky - 16)], fill=pal[129], width=3)
    d.line([(kx + 26, ky - 14), (kx + 26, ky + 12), (kx + 42, ky + 12)], fill=pal[129], width=3)

    # Twin Mountain Waterfalls with crisp 8px-aligned turquoise streams & foam basins (Bank 1, zero cliff bleed!)
    wf1_x0, wf1_y0 = (pt(398, 348)[0] // 8) * 8, (pt(398, 348)[1] // 8) * 8
    wf1_x1, wf1_y1 = wf1_x0 + 32, (pt(398, 444)[1] // 8) * 8
    d.rectangle([wf1_x0, wf1_y0, wf1_x1, wf1_y1], fill=pal[20], outline=pal[18])
    d.rectangle([wf1_x0 + 8, wf1_y0 + 2, wf1_x0 + 16, wf1_y1 - 2], fill=pal[21])
    d.line([(wf1_x0 + 12, wf1_y0 + 4), (wf1_x0 + 12, wf1_y1 - 4)], fill=pal[24], width=2)
    d.ellipse([wf1_x0 - 16, wf1_y1 - 8, wf1_x1 + 16, wf1_y1 + 24], fill=pal[20], outline=pal[18])
    d.ellipse([wf1_x0 - 8, wf1_y1 - 4, wf1_x1 + 8, wf1_y1 + 12], fill=pal[23])
    dl_bg.rectangle([wf1_x0, wf1_y0, wf1_x1, wf1_y1], fill=2)
    dl_bg.ellipse([wf1_x0 - 16, wf1_y1 - 8, wf1_x1 + 16, wf1_y1 + 24], fill=2)

    wf2_x0, wf2_y0 = (pt(582, 348)[0] // 8) * 8, (pt(582, 348)[1] // 8) * 8
    wf2_x1, wf2_y1 = wf2_x0 + 32, (pt(582, 456)[1] // 8) * 8
    d.rectangle([wf2_x0, wf2_y0, wf2_x1, wf2_y1], fill=pal[20], outline=pal[18])
    d.rectangle([wf2_x0 + 16, wf2_y0 + 2, wf2_x0 + 24, wf2_y1 - 2], fill=pal[21])
    d.line([(wf2_x0 + 20, wf2_y0 + 4), (wf2_x0 + 20, wf2_y1 - 4)], fill=pal[24], width=2)
    d.ellipse([wf2_x0 - 16, wf2_y1 - 8, wf2_x1 + 16, wf2_y1 + 28], fill=pal[20], outline=pal[18])
    d.ellipse([wf2_x0 - 8, wf2_y1 - 4, wf2_x1 + 8, wf2_y1 + 14], fill=pal[23])
    dl_bg.rectangle([wf2_x0, wf2_y0, wf2_x1, wf2_y1], fill=2)
    dl_bg.ellipse([wf2_x0 - 16, wf2_y1 - 8, wf2_x1 + 16, wf2_y1 + 28], fill=2)

    draw_stone_serpent(d, dl_bg, 432, 224, facing=-1, scale=1.20, tall=True)
    draw_stone_serpent(d, dl_bg, 568, 212, facing=1, scale=1.20, tall=True)
    draw_stone_serpent(d, dl_bg, 396, 316, facing=1, scale=1.12, tall=True)
    draw_stone_serpent(d, dl_bg, 604, 316, facing=-1, scale=1.12, tall=True)

    # Kuja Palace Cliff Base & White Terrace (8px-snapped!)
    draw_crag([(404, 446), (416, 360), (584, 360), (596, 446)],
              [(516, 362), (524, 404), (512, 446)], moss_cap=False, solid_base=False)
    tx0, ty0 = (pt(430, 272)[0] // 8) * 8, (pt(430, 272)[1] // 8) * 8
    tx1, ty1 = (pt(570, 356)[0] // 8) * 8, (pt(570, 356)[1] // 8) * 8
    d.polygon([(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)], fill=pal[135], outline=pal[129])
    for py_s in range(ty0 + 16, ty1, 16):
        d.line([(tx0 + 2, py_s), (tx1 - 2, py_s)], fill=pal[134], width=1)
    for px_s in range(tx0 + 24, tx1, 24):
        d.line([(px_s, ty0 + 2), (px_s, ty1 - 2)], fill=pal[134], width=1)
    d.rectangle([tx0 + 2, ty0 + 2, tx1 - 2, ty1 - 2], outline=pal[133], width=1)
    rcx = ((tx0 + tx1) // 16) * 8
    d.rectangle([rcx - 16, ty0 + 64, rcx + 16, ty1 - 1], fill=pal[136], outline=pal[138], width=2)
    d.line([(rcx - 12, ty0 + 66), (rcx - 12, ty1 - 2)], fill=pal[137], width=1)
    d.line([(rcx + 12, ty0 + 66), (rcx + 12, ty1 - 2)], fill=pal[137], width=1)
    dl_bg.rectangle([tx0 - 4, ty0 - 4, tx1 + 4, ty1 + 4], fill=9)

    draw_kuja_building(448, 306, 22, 16, 18, tiers=1, to_fg_roof=False, solid_box=True)
    draw_kuja_building(552, 306, 22, 16, 18, tiers=1, to_fg_roof=False, solid_box=True)
    draw_kuja_building(500, 314, 86, 28, 26, tiers=3, to_fg_roof=True, solid_box=True)
    cd.rectangle([pt(442, 326)[0], pt(442, 326)[1], pt(558, 366)[0], pt(558, 366)[1]], fill=0)

    # Grand Mountain Stairs: 8px-snapped stone steps -> crisp, uniform, zero rigged stair blocks!
    stair_waypoints = [(500, 356), (514, 390), (498, 412), (448, 434), (432, 464), (456, 496)]
    sw_pts = pts(stair_waypoints)
    seg_lens = [math.hypot(sw_pts[i + 1][0] - sw_pts[i][0], sw_pts[i + 1][1] - sw_pts[i][1]) for i in range(len(sw_pts) - 1)]
    total_len = sum(seg_lens)
    for k in range(28):
        td = total_len * (k / 27.0)
        acc = 0.0
        for i, sl in enumerate(seg_lens):
            if acc + sl >= td or i == len(seg_lens) - 1:
                t = 0.0 if sl == 0 else min(1.0, max(0.0, (td - acc) / sl))
                sx = (int(sw_pts[i][0] + (sw_pts[i + 1][0] - sw_pts[i][0]) * t) // 8) * 8
                sy = (int(sw_pts[i][1] + (sw_pts[i + 1][1] - sw_pts[i][1]) * t) // 8) * 8
                hw = 24
                d.rectangle([sx - hw, sy + 2, sx + hw, sy + 8], fill=pal[130], outline=pal[129])
                d.rectangle([sx - hw, sy - 4, sx + hw, sy + 3], fill=pal[132], outline=pal[129])
                d.line([(sx - hw + 2, sy - 3), (sx + hw - 2, sy - 3)], fill=pal[135], width=1)
                dl_bg.rectangle([sx - hw - 2, sy - 4, sx + hw + 2, sy + 8], fill=9)
                cd.rectangle([sx - 30, sy - 20, sx + 30, sy + 20], fill=0)
                break
            acc += sl

    # Kuja Battle Arena / Colosseum (crisp 8px-aligned, clean stone arches & seating tiers!)
    ax, ay = pt(296, 514)
    ax = (ax // 8) * 8
    ay = (ay // 8) * 8
    rx_o, ry_o, wall_drop = sc(112), sc(70), sc(30)

    d.ellipse([ax - rx_o, ay - ry_o + wall_drop, ax + rx_o, ay + ry_o + wall_drop], fill=pal[130], outline=pal[129], width=2)
    d.rectangle([ax - rx_o, ay, ax + rx_o, ay + wall_drop], fill=pal[131])
    d.rectangle([ax - rx_o, ay, ax - rx_o // 3, ay + wall_drop], fill=pal[132])
    d.rectangle([ax + rx_o // 3, ay, ax + rx_o, ay + wall_drop], fill=pal[130])
    d.arc([ax - rx_o, ay - ry_o + wall_drop // 2, ax + rx_o, ay + ry_o + wall_drop // 2], start=0, end=180, fill=pal[129], width=2)
    for idx_b, deg in enumerate(range(18, 168, 18)):
        rad_m = math.radians(deg + 9)
        ax_m = ax + int(math.cos(rad_m) * (rx_o - 3))
        ay_m = ay + int(math.sin(rad_m) * (ry_o - 2))
        if deg + 18 <= 170:
            d.rectangle([ax_m - 6, ay_m + 10, ax_m + 6, ay_m + wall_drop - 3], fill=pal[129])
            d.chord([ax_m - 6, ay_m + 4, ax_m + 6, ay_m + 16], start=180, end=360, fill=pal[129])
            if idx_b % 2 == 0:
                d.rectangle([ax_m - 3, ay_m + 8, ax_m + 3, ay_m + 22], fill=pal[136], outline=pal[138])
        rad = math.radians(deg)
        px_c = ax + int(math.cos(rad) * (rx_o - 2))
        py_c = ay + int(math.sin(rad) * (ry_o - 2))
        p_fill = pal[135] if deg > 100 else (pal[132] if deg > 55 else pal[131])
        d.rectangle([px_c - 4, py_c - 2, px_c + 4, py_c + wall_drop], fill=p_fill, outline=pal[129])
        d.rectangle([px_c - 5, py_c - 2, px_c + 5, py_c + 3], fill=pal[135], outline=pal[129])
    d.line([(ax - rx_o, ay), (ax - rx_o, ay + wall_drop)], fill=pal[129], width=2)
    d.line([(ax + rx_o, ay), (ax + rx_o, ay + wall_drop)], fill=pal[129], width=2)
    d.arc([ax - rx_o, ay - ry_o + wall_drop, ax + rx_o, ay + ry_o + wall_drop], start=0, end=180, fill=pal[129], width=2)

    d.ellipse([ax - rx_o, ay - ry_o, ax + rx_o, ay + ry_o], fill=pal[135], outline=pal[129], width=2)
    for fr_x, fr_y, t_col in [(0.88, 0.86, pal[131]), (0.76, 0.72, pal[132]), (0.64, 0.58, pal[130])]:
        trx, try_ = int(rx_o * fr_x), int(ry_o * fr_y)
        d.ellipse([ax - trx, ay - try_, ax + trx, ay + try_], fill=t_col, outline=pal[129], width=2)
    # Clean cardinal stair aisles (zero diagonal aliasing glitches!)
    for ix_a, iy_a, ox_a, oy_a in [
        (ax - int(rx_o * 0.55), ay, ax - int(rx_o * 0.94), ay),
        (ax + int(rx_o * 0.55), ay, ax + int(rx_o * 0.94), ay),
        (ax, ay + int(ry_o * 0.50), ax, ay + int(ry_o * 0.92)),
    ]:
        d.line([(ix_a, iy_a), (ox_a, oy_a)], fill=pal[129], width=6)
        d.line([(ix_a, iy_a), (ox_a, oy_a)], fill=pal[135], width=3)

    pit_rx, pit_ry = int(rx_o * 0.53), int(ry_o * 0.46)
    d.ellipse([ax - pit_rx, ay - pit_ry + 2, ax + pit_rx, ay + pit_ry + 10], fill=pal[130], outline=pal[129], width=2)
    d.ellipse([ax - pit_rx + 2, ay - pit_ry + 10, ax + pit_rx - 2, ay + pit_ry + 10], fill=pal[143], outline=pal[129], width=2)
    d.ellipse([ax - 24, ay - 14 + 10, ax + 24, ay + 14 + 10], outline=pal[132], width=2)

    gx_l, gx_r = ax - 20, ax + 20
    gy_b = ay - pit_ry + 11
    d.rectangle([gx_l, gy_b - 18, gx_r, gy_b], fill=pal[132], outline=pal[129], width=2)
    d.rectangle([gx_l + 6, gy_b - 13, gx_r - 6, gy_b], fill=pal[129])
    d.polygon([(gx_l - 6, gy_b - 18), (gx_r + 6, gy_b - 18), (gx_r + 2, gy_b - 28), (gx_l - 2, gy_b - 28)],
              fill=pal[136], outline=pal[129])
    d.line([(gx_l - 6, gy_b - 18), (gx_r + 6, gy_b - 18)], fill=pal[138], width=2)
    d.line([(gx_l - 2, gy_b - 28), (gx_r + 2, gy_b - 28)], fill=pal[138], width=2)

    for bx_o, by_o in [(-sc(36), -sc(22)), (sc(36), -sc(22)), (-sc(34), sc(26)), (sc(34), sc(26))]:
        fx, fy = ((ax + bx_o) // 8) * 8, ((ay + by_o) // 8) * 8
        d.rectangle([fx - 6, fy - 4, fx + 6, fy + 6], fill=pal[131], outline=pal[129], width=2)
        d.polygon([(fx - 6, fy - 4), (fx, fy - 18), (fx + 6, fy - 4)], fill=pal[136], outline=pal[129])
        d.polygon([(fx - 3, fy - 4), (fx, fy - 13), (fx + 3, fy - 4)], fill=pal[138])

    dl_bg.ellipse([ax - rx_o - 2, ay - ry_o - 2, ax + rx_o + 2, ay + ry_o + wall_drop + 2], fill=9)
    cd.ellipse([ax - rx_o - 36, ay - ry_o - 28, ax + rx_o + 36, ay + ry_o + wall_drop + 32], fill=0)
    cd.ellipse([ax - rx_o, ay - ry_o, ax + rx_o, ay + ry_o + wall_drop - 6], fill=255)
    cd.ellipse([ax - pit_rx + 4, ay - pit_ry + 8, ax + pit_rx - 4, ay + pit_ry + 6], fill=0)
    cd.line([(ax, ay + 10), pt(414, 586)], fill=0, width=52)
    cd.line([(ax, ay + 10), pt(222, 566)], fill=0, width=52)
    cd.line([(ax, ay + 10), (ax, ay + ry_o + wall_drop + 28)], fill=0, width=48)

    # Kuja Village Stone Platform
    village_outer = [
        (434, 624), (508, 554), (620, 502), (766, 540),
        (782, 594), (694, 668), (626, 706), (502, 706), (432, 654),
    ]
    v_pts = pts(village_outer)
    v_base = pts([(x, y + 20) for x, y in village_outer])
    d.polygon(v_base, fill=pal[130], outline=pal[129])
    d.polygon(v_pts, fill=pal[132], outline=pal[129])

    vmask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vmask).polygon(v_pts, fill=255)
    vmpx = vmask.load()
    vxs = [p[0] for p in v_pts]; vys = [p[1] for p in v_pts]
    for yy in range(min(vys), max(vys) + 1):
        ym = yy & 7
        for xx in range(min(vxs), max(vxs) + 1):
            if vmpx[xx, yy] == 0:
                continue
            xm = xx & 15
            if ym == 0 or (xm == 0 and ym < 4) or (xm == 8 and ym >= 4):
                bpx[xx, yy] = pal[131]
            elif ym == 1 and xm in (2, 3, 4, 10, 11, 12):
                bpx[xx, yy] = pal[135]
            elif ym == 5 and xm in (5, 6, 13, 14):
                bpx[xx, yy] = pal[131]

    d.line(v_pts + [v_pts[0]], fill=pal[135], width=5)
    d.line(v_pts + [v_pts[0]], fill=pal[129], width=2)
    dl_bg.polygon(v_base, fill=9)
    dl_bg.polygon(v_pts, fill=9)
    cd.polygon(v_pts, fill=0)

    # White upper stone terrace
    upper_terrace = [(594, 514), (684, 464), (762, 516), (674, 566)]
    ut_pts = pts(upper_terrace)
    ut_base = pts([(x, y + 22) for x, y in upper_terrace])
    d.polygon(ut_base, fill=pal[130], outline=pal[129])
    d.polygon(ut_pts, fill=pal[135], outline=pal[129])
    utmask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(utmask).polygon(ut_pts, fill=255)
    utmpx = utmask.load()
    uxs = [p[0] for p in ut_pts]; uys = [p[1] for p in ut_pts]
    for yy in range(min(uys), max(uys) + 1):
        ym = yy & 7
        for xx in range(min(uxs), max(uxs) + 1):
            if utmpx[xx, yy] == 0:
                continue
            xm = xx & 7
            if ym == 0 or xm == 0:
                bpx[xx, yy] = pal[134]
    d.line(ut_pts + [ut_pts[0]], fill=pal[129], width=2)
    dl_bg.polygon(ut_base, fill=9)
    dl_bg.polygon(ut_pts, fill=9)
    for st_i in range(6):
        stx, sty = (pt(636 - st_i * 4, 536 + st_i * 5)[0] // 8) * 8, (pt(636 - st_i * 4, 536 + st_i * 5)[1] // 8) * 8
        d.rectangle([stx - 20, sty - 4, stx + 20, sty + 4], fill=pal[132], outline=pal[129])

    # Plaza Fountain
    fx, fy = (pt(532, 608)[0] // 8) * 8, (pt(532, 608)[1] // 8) * 8
    d.ellipse([fx - 34, fy - 20, fx + 34, fy + 20], fill=pal[135], outline=pal[129], width=2)
    d.ellipse([fx - 26, fy - 15, fx + 26, fy + 15], fill=pal[131], outline=pal[129], width=1)
    dl_bg.ellipse([fx - 36, fy - 22, fx + 36, fy + 22], fill=9)
    d.ellipse([fx - 20, fy - 11, fx + 20, fy + 11], fill=pal[20], outline=pal[18], width=2)
    d.ellipse([fx - 13, fy - 7, fx + 13, fy + 7], fill=pal[23])
    dl_bg.ellipse([fx - 22, fy - 13, fx + 22, fy + 13], fill=2)
    cd.ellipse([fx - 18, fy - 10, fx + 18, fy + 10], fill=255)

    # Decorative 8px-snapped Kuja stone lanterns (100% tile reuse!)
    for lx_n, ly_n in [(578, 566), (624, 624), (508, 634), (664, 616)]:
        lx, ly = (pt(lx_n, ly_n)[0] // 16) * 16 + 8, (pt(lx_n, ly_n)[1] // 8) * 8
        d.rectangle([lx - 4, ly - 10, lx + 4, ly + 4], fill=pal[131], outline=pal[129])
        d.rectangle([lx - 5, ly - 16, lx + 5, ly - 10], fill=pal[138], outline=pal[129])
        d.polygon([(lx - 7, ly - 16), (lx, ly - 22), (lx + 7, ly - 16)], fill=pal[136], outline=pal[129])

    # 8px-snapped Market Stalls
    for mx_s, my_s, gold_aw in [(504, 578, True), (566, 616, False)]:
        sx_m, sy_m = (pt(mx_s, my_s)[0] // 8) * 8, (pt(mx_s, my_s)[1] // 8) * 8
        d.rectangle([sx_m - 14, sy_m - 7, sx_m + 14, sy_m + 7], fill=pal[130], outline=pal[129], width=2)
        d.line([(sx_m - 12, sy_m - 5), (sx_m + 12, sy_m - 5)], fill=pal[132], width=2)
        dfg.polygon([(sx_m - 18, sy_m - 14), (sx_m + 18, sy_m - 14), (sx_m + 14, sy_m - 24), (sx_m - 14, sy_m - 24)],
                    fill=pal[138] if gold_aw else pal[136], outline=pal[129])
        dfg.line([(sx_m - 18, sy_m - 14), (sx_m + 18, sy_m - 14)], fill=pal[138], width=2)
        dl_fg.rectangle([sx_m - 20, sy_m - 26, sx_m + 20, sy_m - 12], fill=9)
        cd.rectangle([sx_m - 14, sy_m - 7, sx_m + 14, sy_m + 7], fill=255)

    # Kuja Village Houses & Upper Hall
    draw_kuja_building(678, 512, 68, 32, 24, tiers=2, to_fg_roof=True)
    draw_kuja_building(538, 502, 52, 26, 22, tiers=2, to_fg_roof=True)
    draw_kuja_building(742, 546, 50, 26, 22, tiers=2, to_fg_roof=True)
    draw_kuja_building(478, 556, 36, 20, 16, tiers=1, to_fg_roof=True)
    draw_kuja_building(698, 586, 38, 22, 18, tiers=1, to_fg_roof=True)
    draw_kuja_building(468, 624, 36, 20, 16, tiers=1, to_fg_roof=True)
    draw_kuja_building(540, 662, 36, 20, 16, tiers=1, to_fg_roof=True)
    draw_kuja_building(582, 666, 34, 20, 16, tiers=1, to_fg_roof=True)

    # Kuja Village South Torii Gate (8px-snapped, wide walk-through!)
    vgx, vgy = (pt(632, 676)[0] // 8) * 8, (pt(632, 676)[1] // 8) * 8
    d.rectangle([vgx - 36, vgy - 26, vgx - 26, vgy + 10], fill=pal[136], outline=pal[129], width=2)
    d.rectangle([vgx + 26, vgy - 26, vgx + 36, vgy + 10], fill=pal[136], outline=pal[129], width=2)
    dl_bg.rectangle([vgx - 40, vgy - 30, vgx + 40, vgy + 14], fill=9)
    draw_imperial_roof(dfg, dl_fg, vgx - 44, vgy - 26, vgx + 44, vgy - 26, 16)
    cd.rectangle([vgx - 36, vgy - 10, vgx - 26, vgy + 10], fill=255)
    cd.rectangle([vgx + 26, vgy - 10, vgx + 36, vgy + 10], fill=255)
    cd.rectangle([vgx - 24, vgy - 36, vgx + 24, vgy + 72], fill=0)

    # Outer Jungle Stone Archway (8px-snapped, clean carved stone pillars, walk-under lintel on FG!)
    arx, ary = (pt(378, 728)[0] // 8) * 8, (pt(378, 728)[1] // 8) * 8
    d.rectangle([arx - 32, ary - 32, arx - 22, ary + 8], fill=pal[131], outline=pal[129], width=2)
    d.rectangle([arx + 22, ary - 32, arx + 32, ary + 8], fill=pal[130], outline=pal[129], width=2)
    dl_bg.rectangle([arx - 34, ary - 34, arx - 20, ary + 10], fill=9)
    dl_bg.rectangle([arx + 20, ary - 34, arx + 34, ary + 10], fill=9)
    dfg.polygon([(arx - 38, ary - 32), (arx - 28, ary - 48), (arx + 28, ary - 48), (arx + 38, ary - 32)],
                fill=pal[132], outline=pal[129])
    dl_fg.rectangle([arx - 40, ary - 50, arx + 40, ary - 30], fill=9)
    cd.rectangle([arx - 32, ary - 10, arx - 22, ary + 10], fill=255)
    cd.rectangle([arx + 22, ary - 10, arx + 32, ary + 10], fill=255)
    cd.rectangle([arx - 20, ary - 36, arx + 20, ary + 48], fill=0)

    # Glowing Purple Kuja Mushrooms: 16x8-snapped uniform stamp -> 100% crisp purple caps, ZERO tile glitches!
    for mx_n, my_n in [(296, 704), (320, 720), (344, 696), (328, 748), (308, 756)]:
        mx = (pt(mx_n, my_n)[0] // 16) * 16 + 8
        my = (pt(mx_n, my_n)[1] // 8) * 8
        mr = 12
        # Stalk on BG (Bank 8 has exact grass pal[141..142] so ZERO halo!)
        d.rectangle([mx - 4, my - 2, mx + 4, my + 8], fill=pal[135], outline=pal[129])
        d.chord([mx - mr, my - mr, mx + mr, my + 6], start=180, end=360, fill=pal[139], outline=pal[129], width=2)
        d.ellipse([mx - 7, my - 8, mx - 3, my - 4], fill=pal[140])
        d.ellipse([mx + 2, my - 9, mx + 6, my - 5], fill=pal[140])
        d.point([(mx - 1, my - 4)], fill=pal[140])
        dl_bg.rectangle([mx - mr, my - mr, mx + mr, my + 8], fill=9)

    # Bamboo Groves (shifted cleanly onto grass — NEVER overlapping the dirt trail!)
    def draw_bamboo(nx, ny, stalks=6):
        bx = (pt(nx, ny)[0] // 16) * 16
        by = (pt(ny, ny)[1] // 8) * 8
        bx, by = (pt(nx, ny)[0] // 16) * 16, (pt(nx, ny)[1] // 8) * 8
        for i in range(stalks):
            ox_b = (i - stalks // 2) * 8
            h_b = 56 if (i % 2 == 0) else 48
            d.line([(bx + ox_b, by + 4), (bx + ox_b, by - 20)], fill=pal[98], width=4)
            dfg.line([(bx + ox_b, by - 20), (bx + ox_b, by - h_b)], fill=pal[101], width=4)
        dl_bg.rectangle([bx - (stalks // 2) * 8 - 4, by - 22, bx + (stalks // 2) * 8 + 4, by + 6], fill=7)
        dl_fg.rectangle([bx - (stalks // 2) * 8 - 4, by - 60, bx + (stalks // 2) * 8 + 4, by - 16], fill=7)

    draw_bamboo(188, 694, stalks=6)
    draw_bamboo(472, 774, stalks=6)
    draw_bamboo(798, 636, stalks=6)

    # SE Harbor Wooden Pier & Textured Stone Landing (8px-aligned, zero blocky edges!)
    px0, py0 = (pt(676, 822)[0] // 8) * 8, (pt(676, 822)[1] // 8) * 8
    px1, py1 = (pt(798, 858)[0] // 8) * 8, (pt(798, 858)[1] // 8) * 8
    d.rectangle([px0 - 24, py0 - 8, px0 + 16, py1 + 8], fill=pal[132], outline=pal[129], width=2)
    for st_y in range(py0, py1 + 8, 8):
        d.line([(px0 - 22, st_y), (px0 + 14, st_y)], fill=pal[131], width=1)
    dl_bg.rectangle([px0 - 24, py0 - 8, px0 + 16, py1 + 8], fill=9)
    for pil_x in range(px0 + 16, px1 - 4, 24):
        d.rectangle([pil_x - 3, py1, pil_x + 3, py1 + 16], fill=pal[50], outline=pal[49])
    d.rectangle([px0 + 8, py1 - 2, px1, py1 + 8], fill=pal[51], outline=pal[49])
    d.rectangle([px0 + 8, py0, px1, py1], fill=pal[53], outline=pal[49], width=2)
    for pl_x in range(px0 + 16, px1, 8):
        d.line([(pl_x, py0 + 2), (pl_x, py1 - 2)], fill=pal[51], width=2)
    dl_bg.rectangle([px0 + 8, py0, px1, py1 + 16], fill=4)
    cd.rectangle([px0 - 28, py0 - 12, px1 - 8, py1 + 10], fill=0)

    # Harbor Stone Serpents cleanly flanking the pier (out of the trail & pier!)
    draw_stone_serpent(d, dl_bg, 650, 816, facing=1, scale=0.70, tall=True, solid_pedestal=True)
    draw_stone_serpent(d, dl_bg, 766, 730, facing=-1, scale=0.68, tall=True, solid_pedestal=True)

    def draw_tree_25d(nx, ny, scale=1.0, flip_x=False):
        """True 2.5D Sword of Mana sculpted oak/hero_oak tree (Bank 6: gnarled trunk/roots/AO on BG, 3D canopy on FG)."""
        tx, ty = pt(nx, ny)
        kind = "hero_oak" if scale >= 1.0 else "oak"
        st = _get_mana_foliage_stamps()[kind]
        x0 = int(round((tx - st["trunk_cx"]) / 16.0)) * 16
        y0 = int(round((ty - st["trunk_cy"]) / 8.0)) * 8
        base_col = 6 * 16
        lock_val = 7
        bg_px = bg.load()
        fg_px = fg.load()
        lf_px = lock_fg.load()

        def blit_mat(mat, dst_px, dst_lpx, off_y, do_flip):
            mh = len(mat); mw = len(mat[0])
            touched = set()
            for ry in range(mh):
                yy = y0 + off_y + ry
                if yy < 0 or yy >= H:
                    continue
                row = mat[ry]
                for rx in range(mw):
                    val = row[mw - 1 - rx] if do_flip else row[rx]
                    if val == 0:
                        continue
                    xx = x0 + rx
                    if xx < 0 or xx >= W:
                        continue
                    dst_px[xx, yy] = pal[base_col + val]
                    touched.add((xx >> 3, yy >> 3))
            for ttx, tty in touched:
                tx0, ty0 = ttx << 3, tty << 3
                for ddy in range(8):
                    for ddx in range(8):
                        dst_lpx[tx0 + ddx, ty0 + ddy] = lock_val

        blit_mat(st["bg"], bg_px, lb_px, st["bg_dy"], False)
        blit_mat(st["fg"], fg_px, lf_px, st["fg_dy"], flip_x)
        tcx = x0 + st["trunk_cx"]
        tcy = y0 + st["trunk_cy"]
        cd.ellipse([tcx - st["coll_rx"], tcy - st["coll_ry"], tcx + st["coll_rx"], tcy + st["coll_ry"]], fill=255)

    for idx_t, (tx_n, ty_n, tsc) in enumerate(sorted([
        (280, 650, 1.05), (356, 652, 1.08), (506, 756, 1.00),
        (554, 752, 1.08), (604, 764, 0.92), (728, 668, 0.95),
        (788, 524, 0.92), (144, 512, 0.88),
    ], key=lambda q: q[1])):
        draw_tree_25d(tx_n, ty_n, scale=tsc, flip_x=(idx_t % 2 == 1))

    # Final safety pass: ensure all paths, stairs & spawn are 100% walkable
    for path_w, _ in trail_branches:
        px_w = pts(path_w)
        for i in range(len(px_w) - 1):
            cd.line([px_w[i], px_w[i + 1]], fill=0, width=42)
            cd.ellipse([px_w[i][0] - 21, px_w[i][1] - 21, px_w[i][0] + 21, px_w[i][1] + 21], fill=0)
    px_s = pts(stair_waypoints)
    for i in range(len(px_s) - 1):
        cd.line([px_s[i], px_s[i + 1]], fill=0, width=42)

    cd.rectangle([pt(660, 814)[0], pt(660, 814)[1], pt(790, 856)[0], pt(790, 856)[1]], fill=0)

    save_bg_4bpp_multibank("bg_amazon_lily", bg, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=640)
    save_bg_4bpp_multibank("bg_amazon_lily_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=576)

    coll_192 = downsample_solid_mask(solid, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)
    verify_bfs_walkability("Amazon Lily 1536", rows, 192, 280, 512, [
        ("Dock Pier", 408, 516),
        ("Landing Beach", 16, 512),
        ("Mushroom Clearing", -240, 416),
        ("Bamboo Guard Post", -416, 224),
        ("Kuja Village Square", 120, 168),
        ("Kuja Battle Arena", -320, 16),
        ("Kuja Palace Terrace", 0, -240),
    ])
    return rows

def generate_amazon_lily_sea_128():
    """128x64 Panoramic Sea Silhouette for Amazon Lily (Kuja Mountain + Palace + Serpents + Jungle)."""
    W, H = 128, 64
    pal = [
        TRANS_KEY,
        (32, 24, 40),
        (112, 96, 80),
        (156, 138, 112),
        (200, 182, 144),
        (64, 128, 72),
        (104, 176, 72),
        (152, 208, 88),
        (192, 48, 40),
        (248, 200, 64),
        (224, 224, 216),
        (152, 160, 144),
        (72, 176, 216),
        (232, 248, 248),
        (48, 112, 160),
        (136, 88, 48),
    ]
    im = Image.new("RGB", (W, H), TRANS_KEY)
    d = ImageDraw.Draw(im)

    d.polygon([(14, 56), (24, 30), (36, 30), (46, 56)], fill=pal[3], outline=pal[1])
    d.polygon([(82, 56), (92, 30), (104, 30), (114, 56)], fill=pal[2], outline=pal[1])
    d.ellipse([20, 25, 40, 34], fill=pal[6], outline=pal[1])
    d.ellipse([88, 25, 108, 34], fill=pal[6], outline=pal[1])

    d.polygon([(38, 56), (50, 14), (64, 4), (78, 14), (90, 56)], fill=pal[4], outline=pal[1])
    d.polygon([(64, 4), (78, 14), (90, 56), (66, 56)], fill=pal[3])

    d.rectangle([48, 34, 53, 56], fill=pal[12])
    d.line([(50, 35), (50, 55)], fill=pal[13], width=1)
    d.rectangle([75, 34, 80, 56], fill=pal[12])
    d.line([(77, 35), (77, 55)], fill=pal[13], width=1)

    d.rectangle([54, 36, 74, 52], fill=pal[10], outline=pal[1])
    d.polygon([(50, 36), (64, 30), (78, 36)], fill=pal[8], outline=pal[1])
    d.line([(50, 36), (78, 36)], fill=pal[9], width=1)
    d.rectangle([57, 26, 71, 32], fill=pal[10], outline=pal[1])
    d.polygon([(54, 26), (64, 21), (74, 26)], fill=pal[8], outline=pal[1])
    d.line([(54, 26), (74, 26)], fill=pal[9], width=1)
    d.point([(64, 19)], fill=pal[9])

    d.ellipse([44, 18, 52, 26], fill=pal[11], outline=pal[1])
    d.ellipse([76, 18, 84, 26], fill=pal[11], outline=pal[1])

    d.polygon([(8, 56), (22, 46), (106, 46), (120, 56)], fill=pal[6], outline=pal[1])
    d.line([(6, 57), (122, 57)], fill=pal[13], width=2)
    d.line([(10, 59), (118, 59)], fill=pal[14], width=2)

    _save_sea_pano_pair("amazon_lily_sea", im, pal)
    print("[OK]   Generated 128x64 Panoramic Amazon Lily Sea View (amazon_lily_sea_l + amazon_lily_sea_r)")


# ==============================================================================
# GRAND LINE / CALM BELT SET-PIECE: IMPEL DOWN (1536x1536 Canon 2.5D Concentric Fortress)
# ==============================================================================
def build_impel_down_25d_gba():
    """Canon Straight-2.5D GBA-legal (bpp_4_manual) Impel Down Great Prison (1536x1536):
    Matches the canonical Impel Down architecture & existing Sword of Mana 2.5D pipeline:
    - Two foreshortened 2.5D concentric circular white-marble fortress walls (oval in 2.5D
      perspective with visible thick top parapet ring, tall extruded outer south wall faces,
      visible concave inner north wall faces, directional upper-left cel-shading & panel seams)
    - Turquoise Calm Belt water moat ring between outer and inner walls with concentric ripples
    - Front double twin-towered 3/4-extruded gatehouse (outer + inner pyramidal-roofed towers)
      with overhanging walk-under arches on Priority 1 FG, stone/timber moat bridge & docking pier
    - Lush inner green courtyard using Sword of Mana 16x8 grass, golden entrance plaza, SE sand
      cove, sculpted 2.5D oak/hero_oak foliage stamps (Bank 6), and the 3/4-extruded Central
      Impel Down Prison Fortress (4 corner crenellated turrets + dark slate-navy 2.5D hip roof)
    - 8 angled 2.5D Marine Battleships stationed in a blockade ring around the outer Calm Belt
    - Strict 9-bank 144-color 4bpp palette preserving animated Bank 1 ocean & Bank 5 lanterns
    - Verified with both tile-level BFS and strict 11x9 8-way sliding hitbox BFS
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    W, H = 1536, 1536
    CX = 768        # Exact symmetry axis (96 tiles * 8px)
    CY_GND = 768    # Ground & sea-level center of concentric circular fortress

    def _s8(rgb):
        return (
            min(248, (rgb[0] // 8) * 8),
            min(248, (rgb[1] // 8) * 8),
            min(248, (rgb[2] // 8) * 8),
        )

    # Reuse approved Sword of Mana island palette ("shells") for 100% cohesion across ocean,
    # meadow grass, golden sand/cobble, weathered pier wood, animated lanterns & sculpted trees!
    pal = make_mana_island_palette("shells")

    # Customize Bank 4 (64..79, lock=5) EXCLUSIVELY for the two Concentric Circular Dark-Charcoal
    # Weathered Stone Fortress Walls (zero geometry/collision changes; exact Bank 1 ocean/moat matches!)
    pal[64:80] = [
        TRANS_KEY,
        _s8((16, 16, 24)),    # 65 deep charcoal-indigo ink outline
        _s8((32, 32, 40)),    # 66 deep charcoal vertical panel seam
        _s8((40, 44, 52)),    # 67 deep greyish-black shaded stone (right face & concave left shadow)
        _s8((56, 60, 68)),    # 68 dark charcoal mid-shaded weathered stone & parapet seams
        _s8((76, 80, 88)),    # 69 weathered slate-charcoal lit wall face & shaded parapet top
        _s8((104, 108, 116)), # 70 upper-left key-lit charcoal parapet top & weathered stone highlight
        _s8((56, 160, 208)),  # 71 exact Bank 1 turquoise moat/ocean edge match
        _s8((24, 112, 168)),  # 72 exact Bank 1 deep ocean edge match
        _s8((160, 224, 240)), # 73 exact Bank 1 surf foam edge match
        _s8((240, 248, 248)), # 74 exact Bank 1 bright breaker white match
        _s8((32, 36, 44)),    # 75 dark charcoal shadow transition
        _s8((48, 128, 184)),  # 76 mid ocean waterline transition
        _s8((88, 92, 100)),   # 77 mid-light weathered charcoal transition
        _s8((64, 68, 76)),    # 78 soft charcoal stone bevel transition
        _s8((24, 28, 36)),    # 79 wet waterline dark stone shadow
    ]

    # Customize Bank 8 (128..143, lock=9) EXCLUSIVELY for the Central Prison Fortress, Twin-Towered
    # Gatehouses, Moat Bridge & 2.5D Marine Battleships (ZERO grass green -> impossible to bleed into arches!)
    pal[128:144] = [
        TRANS_KEY,
        _s8((32, 24, 48)),    # 129 deep plum-indigo ink outline
        _s8((88, 96, 120)),   # 130 deep shaded slate-marble
        _s8((136, 144, 168)), # 131 shaded cool blue-grey stone (right 2:1 wall)
        _s8((184, 192, 208)), # 132 mid cool marble stone (bridge / trim)
        _s8((216, 224, 232)), # 133 sunlit white-marble wall (front face)
        _s8((240, 248, 248)), # 134 bright sunlit parapet / white Marine sails
        _s8((40, 56, 88)),    # 135 deep navy-slate roof shadow / dark arch depth
        _s8((64, 96, 144)),   # 136 mid Marine navy-slate roof / warship stripe
        _s8((104, 144, 192)), # 137 sunlit slate-blue roof ridge / sail emblem
        _s8((184, 48, 56)),   # 138 crimson Marine pennant / fortress crest
        _s8((240, 200, 72)),  # 139 antique gold turret/prow trim & lit window
        _s8((168, 120, 72)),  # 140 warm oak warship deck timber
        _s8((120, 72, 48)),   # 141 dark oak ship mast / railing timber
        _s8((56, 160, 208)),  # 142 exact Bank 1 ocean turquoise match
        _s8((64, 80, 104)),   # 143 grounded cool cast shadow
    ]
    assert len(pal) == 144

    # 1. Animated Sword of Mana Calm Belt Ocean Base (Bank 1, lock=2 -> 2 base tiles!)
    bg = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)   # Bank 1 (ocean)
    lock_fg = Image.new("L", (W, H), 0)
    solid = Image.new("L", (W, H), 255)   # Default solid (water/walls)

    d = ImageDraw.Draw(bg)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    cd = ImageDraw.Draw(solid)
    bpx = bg.load()
    lb_px = lock_bg.load()

    def lock_rect(dl, x0, y0, x1, y1, val):
        ax0 = max(0, (int(x0) // 8) * 8)
        ay0 = max(0, (int(y0) // 8) * 8)
        ax1 = min(W, ((int(x1) + 7) // 8) * 8)
        ay1 = min(H, ((int(y1) + 7) // 8) * 8)
        if ax1 > ax0 and ay1 > ay0:
            dl.rectangle([ax0, ay0, ax1 - 1, ay1 - 1], fill=val)

    # ------------------------------------------------------------------
    # GEOMETRIC PARAMETERS FOR CONCENTRIC 2.5D IMPEL DOWN RINGS
    # ------------------------------------------------------------------
    RX_OUT, RY_OUT = 536, 300          # Outer circular wall exterior radius
    RX_OUT_IN, RY_OUT_IN = 488, 272    # Outer circular wall interior radius (48px thick parapet!)
    H_OUT = 96                         # Tall extruded outer wall height (px)

    RX_IN, RY_IN = 360, 200            # Inner circular wall exterior radius (128px wide water moat!)
    RX_IN_IN, RY_IN_IN = 324, 180      # Inner circular wall interior radius (36px thick parapet!)
    H_IN = 80                          # Tall extruded inner wall height (px)

    N_FACETS = 48

    def ring_pt(cx, cy, rx, ry, deg):
        rad = math.radians(deg)
        return (int(round(cx + rx * math.cos(rad))), int(round(cy + ry * math.sin(rad))))

    def draw_ring_back_half(rx_o, ry_o, rx_i, ry_i, h_wall, cy_base):
        """Draw the northern (back) half of a 2.5D concentric circular white stone wall (Bank 4, lock=5)."""
        cy_top = cy_base - h_wall
        step = 360.0 / N_FACETS
        for k in range(N_FACETS // 2, N_FACETS):
            a0 = k * step
            a1 = (k + 1) * step
            am = 0.5 * (a0 + a1)
            # Inner concave upper-left lighting: left concave shaded -> right concave sunlit!
            c_face = pal[67] if am < 240 else (pal[68] if am < 275 else (pal[69] if am < 325 else pal[70]))
            p0t = ring_pt(CX, cy_top, rx_i, ry_i, a0)
            p1t = ring_pt(CX, cy_top, rx_i, ry_i, a1)
            p1b = (p1t[0], p1t[1] + h_wall)
            p0b = (p0t[0], p0t[1] + h_wall)
            d.polygon([p0t, p1t, p1b, p0b], fill=c_face)
            dl_bg.polygon([p0t, p1t, p1b, p0b], fill=5)
            d.line([p0b, p1b], fill=pal[65], width=2)
            if int(round(a0)) % 30 == 0:
                d.line([p0t, p0b], fill=pal[66], width=2)

        for k in range(N_FACETS // 2, N_FACETS):
            a0 = k * step
            a1 = (k + 1) * step
            am = 0.5 * (a0 + a1)
            po0 = ring_pt(CX, cy_top, rx_o, ry_o, a0)
            po1 = ring_pt(CX, cy_top, rx_o, ry_o, a1)
            pi1 = ring_pt(CX, cy_top, rx_i, ry_i, a1)
            pi0 = ring_pt(CX, cy_top, rx_i, ry_i, a0)
            d.polygon([po0, po1, pi1, pi0], fill=pal[70] if am < 305 else pal[69])
            dl_bg.polygon([po0, po1, pi1, pi0], fill=5)
            if int(round(a0)) % 30 == 0:
                d.line([po0, pi0], fill=pal[68], width=1)
            d.line([po0, po1], fill=pal[65], width=2)
            d.line([pi0, pi1], fill=pal[65], width=2)

    def draw_ring_front_half(target_d, target_l, rx_o, ry_o, rx_i, ry_i, h_wall, cy_base, gate_gap_deg=11.0,
                             draw_wall_face=True, draw_top_parapet=True):
        """Draw the southern (front) half of a 2.5D concentric circular white stone wall (Bank 4, lock=5)."""
        cy_top = cy_base - h_wall
        step = 360.0 / N_FACETS
        for k in range(0, N_FACETS // 2):
            a0 = k * step
            a1 = (k + 1) * step
            am = 0.5 * (a0 + a1)
            if abs(am - 90.0) < gate_gap_deg:
                continue
            if draw_wall_face:
                c_face = pal[70] if am >= 132 else (pal[69] if am >= 82 else (pal[68] if am >= 38 else pal[67]))
                p0t = ring_pt(CX, cy_top, rx_o, ry_o, a0)
                p1t = ring_pt(CX, cy_top, rx_o, ry_o, a1)
                p1b = (p1t[0], p1t[1] + h_wall)
                p0b = (p0t[0], p0t[1] + h_wall)
                target_d.polygon([p0t, p1t, p1b, p0b], fill=c_face)
                target_l.polygon([p0t, p1t, p1b, p0b], fill=5)
                target_d.line([(p0b[0], p0b[1] - 4), (p1b[0], p1b[1] - 4)], fill=pal[79], width=3)
                target_d.line([p0b, p1b], fill=pal[65], width=2)
                if int(round(a0)) % 30 == 0:
                    target_d.line([p0t, p0b], fill=pal[66], width=2)
            if draw_top_parapet:
                po0 = ring_pt(CX, cy_top, rx_o, ry_o, a0)
                po1 = ring_pt(CX, cy_top, rx_o, ry_o, a1)
                pi1 = ring_pt(CX, cy_top, rx_i, ry_i, a1)
                pi0 = ring_pt(CX, cy_top, rx_i, ry_i, a0)
                target_d.polygon([po0, po1, pi1, pi0], fill=pal[70] if am >= 55 else pal[69])
                target_l.polygon([po0, po1, pi1, pi0], fill=5)
                if int(round(a0)) % 30 == 0:
                    target_d.line([po0, pi0], fill=pal[68], width=1)
                target_d.line([po0, po1], fill=pal[65], width=2)
                target_d.line([pi0, pi1], fill=pal[65], width=2)

    # ------------------------------------------------------------------
    # 2. OUTER WATERLINE SURF FOAM & OUTER RING BACK HALF (Painter's Order!)
    # ------------------------------------------------------------------
    d.ellipse([CX - RX_OUT - 12, CY_GND - RY_OUT - 6, CX + RX_OUT + 12, CY_GND + RY_OUT + 8],
              outline=pal[23], width=5)
    d.ellipse([CX - RX_OUT - 6, CY_GND - RY_OUT - 3, CX + RX_OUT + 6, CY_GND + RY_OUT + 4],
              outline=pal[24], width=3)

    draw_ring_back_half(RX_OUT, RY_OUT, RX_OUT_IN, RY_OUT_IN, H_OUT, CY_GND)

    # ------------------------------------------------------------------
    # 3. TURQUOISE WATER MOAT RING (Between Outer Wall & Inner Wall, Bank 1!)
    # ------------------------------------------------------------------
    d.ellipse([CX - RX_OUT_IN, CY_GND - RY_OUT_IN, CX + RX_OUT_IN, CY_GND + RY_OUT_IN], fill=pal[20])
    dl_bg.ellipse([CX - RX_OUT_IN, CY_GND - RY_OUT_IN, CX + RX_OUT_IN, CY_GND + RY_OUT_IN], fill=2)
    # Clean concentric moat water-current highlight & surf foam collar (low tile count, crisp read!)
    d.ellipse([CX - int(RX_OUT_IN * 0.89), CY_GND - int(RY_OUT_IN * 0.89),
               CX + int(RX_OUT_IN * 0.89), CY_GND + int(RY_OUT_IN * 0.89)],
              outline=pal[23], width=2)
    d.ellipse([CX - RX_IN - 8, CY_GND - RY_IN - 4, CX + RX_IN + 8, CY_GND + RY_IN + 6],
              outline=pal[24], width=4)

    # ------------------------------------------------------------------
    # 4. INNER RING BACK HALF + LUSH INNER GREEN COURTYARD (Bank 0 / Bank 2!)
    # ------------------------------------------------------------------
    draw_ring_back_half(RX_IN, RY_IN, RX_IN_IN, RY_IN_IN, H_IN, CY_GND)

    court_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(court_mask).ellipse(
        [CX - RX_IN_IN, CY_GND - RY_IN_IN, CX + RX_IN_IN, CY_GND + RY_IN_IN], fill=255
    )
    cm_px = court_mask.load()
    grass_sw, _ = _make_mana_terrain_16x8("grass", pal, "shells")
    gsp = grass_sw.load()
    grass_tbl = [[gsp[x, y] for x in range(16)] for y in range(8)]

    for yy in range(CY_GND - RY_IN_IN, CY_GND + RY_IN_IN + 1):
        ym = yy & 7
        row_g = grass_tbl[ym]
        for xx in range(CX - RX_IN_IN, CX + RX_IN_IN + 1):
            if cm_px[xx, yy]:
                bpx[xx, yy] = row_g[xx & 15]
                lb_px[xx, yy] = 1  # Bank 0!

    d.arc([CX - RX_IN_IN + 2, CY_GND - RY_IN_IN + 2, CX + RX_IN_IN - 2, CY_GND + RY_IN_IN - 2],
          start=185, end=355, fill=pal[7], width=8)
    cd.ellipse([CX - RX_IN_IN + 18, CY_GND - RY_IN_IN + 18, CX + RX_IN_IN - 18, CY_GND + RY_IN_IN - 18], fill=0)

    for gy in range(CY_GND - 160, CY_GND + 152, 32):
        for gx in range(CX - 304, CX + 304, 48):
            if cm_px[gx + 4, gy + 4]:
                hsh = (gx * 7 + gy * 13) % 9
                if hsh == 0:
                    d.point([(gx + 2, gy + 2), (gx + 4, gy + 2), (gx + 3, gy + 1), (gx + 3, gy + 3)], fill=pal[10])
                    d.point([(gx + 3, gy + 2)], fill=pal[11])
                elif hsh == 4:
                    d.rectangle([gx + 10, gy + 2, gx + 11, gy + 3], fill=pal[12])
                    d.point([(gx + 10, gy + 2)], fill=pal[10])

    sand_sw, _ = _make_mana_terrain_16x8("sand", pal, "shells")
    ssp = sand_sw.load()
    sand_tbl = [[ssp[x, y] for x in range(16)] for y in range(8)]
    cob_sw, _ = _make_mana_terrain_16x8("cobble", pal, "shells")
    csp = cob_sw.load()
    cob_tbl = [[csp[x, y] for x in range(16)] for y in range(8)]

    plaza_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(plaza_mask).rectangle([688, 760, 847, 944], fill=255)
    se_sand_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(se_sand_mask).ellipse([880, 800, 1072, 912], fill=255)
    pm_px = plaza_mask.load()
    ss_px = se_sand_mask.load()

    for yy in range(CY_GND - RY_IN_IN, CY_GND + RY_IN_IN + 1):
        ym = yy & 7
        row_s = sand_tbl[ym]
        row_c = cob_tbl[ym]
        for xx in range(CX - RX_IN_IN, CX + RX_IN_IN + 1):
            if not cm_px[xx, yy]:
                continue
            if pm_px[xx, yy]:
                bpx[xx, yy] = row_c[xx & 15] if (712 <= xx <= 824 and yy <= 848) else row_s[xx & 15]
                lb_px[xx, yy] = 3  # Bank 2 (exact grass seam pal[39..41]!)
            elif ss_px[xx, yy]:
                bpx[xx, yy] = row_s[xx & 15]
                lb_px[xx, yy] = 3
    d.line([(688, 760), (688, 920)], fill=pal[42], width=2)
    d.line([(847, 760), (847, 920)], fill=pal[42], width=2)

    # ------------------------------------------------------------------
    # 5. TRUE 2.5D 3/4-EXTRUDED ARCHITECTURAL HELPERS (BANK 8 -> ZERO GREEN BLEED!)
    # ------------------------------------------------------------------
    def draw_25d_square_tower(cx, y_base, w, wall_h, side_dx=14, spire_h=30, roof_style="pyramid",
                              to_fg_top=True, solid_base=True):
        """True 2.5D 3/4-projected white-marble fortress tower (Bank 8)."""
        cx = (int(cx) // 8) * 8
        y_base = (int(y_base) // 8) * 8
        hw = max(12, (int(w) // 16) * 8)
        wh = max(24, (int(wall_h) // 8) * 8)
        sdx = max(8, (int(side_dx) // 4) * 4)
        sdy = sdx // 2
        y_top = y_base - wh

        # Grounded SE cast shadow
        d.polygon([(cx + hw, y_base), (cx + hw + sdx + 8, y_base - sdy + 4),
                   (cx + hw + sdx + 8, y_base - sdy - 8), (cx + hw, y_base - 8)], fill=pal[143])
        # Front white-marble wall (sunlit upper-left)
        d.rectangle([cx - hw, y_top, cx + hw, y_base], fill=pal[133], outline=pal[129], width=2)
        d.line([(cx - hw + 2, y_top + 2), (cx - hw + 2, y_base - 2)], fill=pal[134], width=2)
        # Shaded 2:1 right-side wall face
        d.polygon([(cx + hw, y_base), (cx + hw + sdx, y_base - sdy),
                   (cx + hw + sdx, y_top - sdy), (cx + hw, y_top)],
                  fill=pal[131], outline=pal[129])
        for m_off in (8, wh // 2, wh - 8):
            my = y_base - m_off
            d.line([(cx - hw + 1, my), (cx + hw - 1, my)], fill=pal[132], width=1)
            d.line([(cx + hw + 1, my), (cx + hw + sdx - 1, my - sdy)], fill=pal[130], width=1)
        for wy_off in (wh // 4, (wh * 3) // 5):
            wy = y_base - wy_off
            d.rectangle([cx - 4, wy - 7, cx + 4, wy + 5], fill=pal[135], outline=pal[129])
            d.line([(cx, wy - 6), (cx, wy + 4)], fill=pal[132], width=1)
        swx = cx + hw + sdx // 2
        swy = y_base - sdy // 2 - (wh * 3) // 5
        d.polygon([(swx - 2, swy - 5), (swx + 2, swy - 7), (swx + 2, swy + 3), (swx - 2, swy + 5)],
                  fill=pal[129])
        # Tight lock to exact tower silhouette (zero spill onto ocean/grass outside!)
        dl_bg.rectangle([cx - hw, y_top, cx + hw, y_base], fill=9)
        dl_bg.polygon([(cx + hw, y_base), (cx + hw + sdx, y_base - sdy),
                       (cx + hw + sdx, y_top - sdy), (cx + hw, y_top)], fill=9)

        if solid_base:
            cd.rectangle([cx - hw - 2, y_base - 20, cx + hw + sdx, y_base + 4], fill=255)

        rtgt = dfg if to_fg_top else d
        rlock = dl_fg if to_fg_top else dl_bg
        if roof_style == "pyramid":
            rtgt.rectangle([cx - hw - 3, y_top - 4, cx + hw + 3, y_top + 2], fill=pal[134], outline=pal[129])
            rtgt.polygon([(cx + hw + 3, y_top + 2), (cx + hw + sdx + 3, y_top - sdy + 2),
                          (cx + hw + sdx + 3, y_top - sdy - 4), (cx + hw + 3, y_top - 4)],
                         fill=pal[131], outline=pal[129])
            apex = (cx + sdx // 2, y_top - spire_h)
            fl = (cx - hw - 3, y_top - 4)
            fr = (cx + hw + 3, y_top - 4)
            br = (cx + hw + sdx + 3, y_top - sdy - 4)
            rtgt.polygon([fl, fr, apex], fill=pal[134], outline=pal[129])
            rtgt.polygon([fr, br, apex], fill=pal[131], outline=pal[129])
            rtgt.line([fl, apex], fill=pal[134], width=1)
            rtgt.line([fr, apex], fill=pal[129], width=2)
            rtgt.rectangle([apex[0] - 1, apex[1] - 5, apex[0] + 1, apex[1]], fill=pal[139], outline=pal[129])
            lock_rect(rlock, cx - hw - 6, y_top - spire_h - 8, cx + hw + sdx + 8, y_top + 6, 9)
        else:
            rtgt.rectangle([cx - hw - 4, y_top - 10, cx + hw + 4, y_top + 2], fill=pal[134], outline=pal[129], width=2)
            rtgt.polygon([(cx + hw + 4, y_top + 2), (cx + hw + sdx + 4, y_top - sdy + 2),
                          (cx + hw + sdx + 4, y_top - sdy - 10), (cx + hw + 4, y_top - 10)],
                         fill=pal[131], outline=pal[129])
            for mx_c in range(cx - hw - 4, cx + hw + 2, 10):
                rtgt.rectangle([mx_c, y_top - 16, mx_c + 5, y_top - 9], fill=pal[134], outline=pal[129])
            apex = (cx + sdx // 2, y_top - 24)
            rtgt.polygon([(cx - hw, y_top - 10), (cx + hw, y_top - 10), apex], fill=pal[136], outline=pal[129])
            rtgt.polygon([(cx + hw, y_top - 10), (cx + hw + sdx, y_top - sdy - 10), apex],
                         fill=pal[135], outline=pal[129])
            lock_rect(rlock, cx - hw - 8, y_top - 28, cx + hw + sdx + 8, y_top + 6, 9)

    # ------------------------------------------------------------------
    # 6. CENTRAL IMPEL DOWN PRISON FORTRESS (True 2.5D 3/4 Extruded Keep!)
    # ------------------------------------------------------------------
    draw_25d_square_tower(664, 712, w=32, wall_h=64, side_dx=12, roof_style="crenel", to_fg_top=True, solid_base=True)
    draw_25d_square_tower(872, 712, w=32, wall_h=64, side_dx=12, roof_style="crenel", to_fg_top=True, solid_base=True)

    fh_cx, fh_by = CX, 760
    fh_hw, fh_wh = 96, 56
    fh_sdx, fh_sdy = 28, 14
    fh_yt = fh_by - fh_wh

    d.polygon([(fh_cx - fh_hw + 12, fh_by + 10), (fh_cx + fh_hw + fh_sdx + 14, fh_by - fh_sdy + 10),
               (fh_cx + fh_hw + fh_sdx + 14, fh_by - fh_sdy - 6), (fh_cx - fh_hw + 12, fh_by - 6)],
              fill=pal[143])
    d.rectangle([fh_cx - fh_hw - 3, fh_by - 8, fh_cx + fh_hw + 3, fh_by + 4], fill=pal[132], outline=pal[129], width=2)
    d.polygon([(fh_cx + fh_hw + 3, fh_by + 4), (fh_cx + fh_hw + fh_sdx + 3, fh_by - fh_sdy + 4),
               (fh_cx + fh_hw + fh_sdx + 3, fh_by - fh_sdy - 8), (fh_cx + fh_hw + 3, fh_by - 8)],
              fill=pal[130], outline=pal[129])
    d.rectangle([fh_cx - fh_hw, fh_yt, fh_cx + fh_hw, fh_by - 6], fill=pal[133], outline=pal[129], width=2)
    d.line([(fh_cx - fh_hw + 2, fh_yt + 2), (fh_cx + fh_hw - 2, fh_yt + 2)], fill=pal[134], width=2)
    d.polygon([(fh_cx + fh_hw, fh_by - 6), (fh_cx + fh_hw + fh_sdx, fh_by - fh_sdy - 6),
               (fh_cx + fh_hw + fh_sdx, fh_yt - fh_sdy), (fh_cx + fh_hw, fh_yt)],
              fill=pal[131], outline=pal[129])
    d.line([(fh_cx - fh_hw + 1, fh_yt + 16), (fh_cx + fh_hw - 1, fh_yt + 16)], fill=pal[132], width=2)
    d.line([(fh_cx + fh_hw + 1, fh_yt + 16), (fh_cx + fh_hw + fh_sdx - 1, fh_yt + 16 - fh_sdy)], fill=pal[130], width=2)

    # Grand Recessed Dark Arched Central Prison Entrance Portal (strictly Bank 8 -> ZERO green bleed!)
    d.rectangle([fh_cx - 22, fh_by - 36, fh_cx + 22, fh_by - 5], fill=pal[135], outline=pal[129], width=2)
    d.chord([fh_cx - 22, fh_by - 50, fh_cx + 22, fh_by - 20], start=180, end=360, fill=pal[135], outline=pal[129], width=2)
    d.rectangle([fh_cx - 18, fh_by - 34, fh_cx + 18, fh_by - 5], fill=pal[129])
    d.chord([fh_cx - 18, fh_by - 46, fh_cx + 18, fh_by - 20], start=180, end=360, fill=pal[129])
    for bx_p in range(fh_cx - 12, fh_cx + 14, 6):
        d.line([(bx_p, fh_by - 42), (bx_p, fh_by - 6)], fill=pal[131], width=1)
    d.rectangle([fh_cx - 10, fh_yt + 4, fh_cx + 10, fh_yt + 12], fill=pal[139], outline=pal[129])

    for wx_f in (fh_cx - 58, fh_cx + 58):
        d.rectangle([wx_f - 10, fh_by - 28, wx_f + 10, fh_by - 12], fill=pal[135], outline=pal[129], width=2)
        d.chord([wx_f - 10, fh_by - 36, wx_f + 10, fh_by - 18], start=180, end=360, fill=pal[135], outline=pal[129], width=2)
        d.line([(wx_f, fh_by - 34), (wx_f, fh_by - 13)], fill=pal[132], width=1)
        d.line([(wx_f - 9, fh_by - 22), (wx_f + 9, fh_by - 22)], fill=pal[132], width=1)
    swx_f = fh_cx + fh_hw + fh_sdx // 2
    swy_f = fh_by - fh_sdy // 2 - 22
    d.polygon([(swx_f - 5, swy_f - 6), (swx_f + 5, swy_f - 11), (swx_f + 5, swy_f + 3), (swx_f - 5, swy_f + 8)],
              fill=pal[129], outline=pal[130])
    lock_rect(dl_bg, fh_cx - fh_hw, fh_yt, fh_cx + fh_hw + fh_sdx + 8, fh_by + 8, 9)
    cd.rectangle([fh_cx - fh_hw - 16, fh_yt + 12, fh_cx + fh_hw + fh_sdx + 8, fh_by + 4], fill=255)

    # True 2.5D Dark Slate-Navy Hipped Roof on Priority 1 FG (Bank 8)
    rh_main = 34
    rl = (fh_cx - fh_hw + 22, fh_yt - rh_main)
    rr = (fh_cx + fh_hw - 10, fh_yt - rh_main)
    fl = (fh_cx - fh_hw - 6, fh_yt + 2)
    fr = (fh_cx + fh_hw + 4, fh_yt + 2)
    br = (fh_cx + fh_hw + fh_sdx + 6, fh_yt - fh_sdy + 2)
    dfg.polygon([fl, fr, rr, rl], fill=pal[136], outline=pal[129])
    dfg.polygon([fr, br, rr], fill=pal[135], outline=pal[129])
    for ri in range(1, 7):
        tf = ri / 7.0
        rx_t = int(rl[0] + (rr[0] - rl[0]) * tf)
        rx_b = int(fl[0] + (fr[0] - fl[0]) * tf)
        dfg.line([(rx_t, rl[1] + 2), (rx_b, fl[1] - 2)], fill=pal[135], width=1)
    dfg.line([rl, rr], fill=pal[137], width=2)
    dfg.line([fl, fr, br], fill=pal[134], width=2)
    dfg.line([(fh_cx, rl[1]), (fh_cx, rl[1] - 22)], fill=pal[139], width=2)
    dfg.polygon([(fh_cx + 1, rl[1] - 22), (fh_cx + 21, rl[1] - 17), (fh_cx + 1, rl[1] - 12)],
                fill=pal[138], outline=pal[129])
    lock_rect(dl_fg, fh_cx - fh_hw - 8, rl[1] - 26, fh_cx + fh_hw + fh_sdx + 10, fh_yt + 8, 9)

    draw_25d_square_tower(664, 764, w=32, wall_h=68, side_dx=12, roof_style="crenel", to_fg_top=True, solid_base=True)
    draw_25d_square_tower(872, 764, w=32, wall_h=68, side_dx=12, roof_style="crenel", to_fg_top=True, solid_base=True)

    # ------------------------------------------------------------------
    # 7. LUSH 2.5D SCULPTED SWORD OF MANA TREES IN INNER COURTYARD (Bank 6!)
    # ------------------------------------------------------------------
    def draw_courtyard_tree(tx, ty, hero=True, flip_x=False):
        kind = "hero_oak" if hero else "oak"
        st = _get_mana_foliage_stamps()[kind]
        x0 = int(round((tx - st["trunk_cx"]) / 16.0)) * 16
        y0 = int(round((ty - st["trunk_cy"]) / 8.0)) * 8
        base_col = 6 * 16  # Bank 6
        lock_val = 7
        fg_px = fg.load()
        lf_px = lock_fg.load()

        def blit_mat(mat, dst_px, dst_lpx, off_y, do_flip):
            mh = len(mat)
            mw = len(mat[0])
            touched = set()
            for ry in range(mh):
                yy = y0 + off_y + ry
                if yy < 0 or yy >= H:
                    continue
                row = mat[ry]
                for rx in range(mw):
                    val = row[mw - 1 - rx] if do_flip else row[rx]
                    if val == 0:
                        continue
                    xx = x0 + rx
                    if xx < 0 or xx >= W:
                        continue
                    dst_px[xx, yy] = pal[base_col + val]
                    touched.add((xx >> 3, yy >> 3))
            for ttx, tty in touched:
                tx0, ty0 = ttx << 3, tty << 3
                for ddy in range(8):
                    for ddx in range(8):
                        dst_lpx[tx0 + ddx, ty0 + ddy] = lock_val

        blit_mat(st["bg"], bpx, lb_px, st["bg_dy"], False)
        blit_mat(st["fg"], fg_px, lf_px, st["fg_dy"], flip_x)
        tcx = x0 + st["trunk_cx"]
        tcy = y0 + st["trunk_cy"]
        cd.ellipse([tcx - st["coll_rx"], tcy - st["coll_ry"], tcx + st["coll_rx"], tcy + st["coll_ry"]], fill=255)

    courtyard_trees = [
        (536, 704, True,  False),
        (592, 680, False, True),
        (496, 768, True,  False),
        (576, 808, False, True),
        (616, 744, False, False),
        (1000, 704, True,  True),
        (944, 680, False, False),
        (1040, 768, True,  True),
        (960, 808, False, False),
        (920, 744, False, True),
    ]
    for tx_t, ty_t, is_hero, flp in sorted(courtyard_trees, key=lambda q: q[1]):
        draw_courtyard_tree(tx_t, ty_t, hero=is_hero, flip_x=flp)

    # ------------------------------------------------------------------
    # 8. INNER RING FRONT WALL (Bank 4: Outer Face on BG + Walk-Behind Parapet on FG!)
    # ------------------------------------------------------------------
    draw_ring_front_half(d, dl_bg, RX_IN, RY_IN, RX_IN_IN, RY_IN_IN, H_IN, CY_GND,
                         gate_gap_deg=12.0, draw_wall_face=True, draw_top_parapet=False)
    draw_ring_front_half(dfg, dl_fg, RX_IN, RY_IN, RX_IN_IN, RY_IN_IN, H_IN, CY_GND,
                         gate_gap_deg=13.5, draw_wall_face=False, draw_top_parapet=True)

    # ------------------------------------------------------------------
    # 9. MOAT BRIDGE & INNER TWIN-TOWERED GATEHOUSE (South Axis, cx=768!)
    # ------------------------------------------------------------------
    d.rectangle([724, 944, 811, 1072], fill=pal[131], outline=pal[129], width=2)
    d.rectangle([732, 944, 803, 1072], fill=pal[132], outline=pal[129])
    for by_br in range(952, 1072, 12):
        d.line([(734, by_br), (801, by_br)], fill=pal[131], width=1)
    d.rectangle([724, 944, 731, 1072], fill=pal[134], outline=pal[129])
    d.rectangle([804, 944, 811, 1072], fill=pal[131], outline=pal[129])
    lock_rect(dl_bg, 720, 944, 816, 1072, 9)

    draw_25d_square_tower(704, 960, w=38, wall_h=104, side_dx=14, spire_h=34, roof_style="pyramid",
                          to_fg_top=True, solid_base=True)
    draw_25d_square_tower(832, 960, w=38, wall_h=104, side_dx=14, spire_h=34, roof_style="pyramid",
                          to_fg_top=True, solid_base=True)
    dfg.rectangle([720, 880, 815, 922], fill=pal[133], outline=pal[129], width=2)
    dfg.polygon([(720, 880), (815, 880), (815, 872), (732, 872)], fill=pal[136], outline=pal[129])
    dfg.line([(722, 882), (813, 882)], fill=pal[134], width=2)
    dfg.chord([740, 896, 796, 948], start=180, end=360, fill=pal[135], outline=pal[129], width=2)
    lock_rect(dl_fg, 720, 872, 816, 928, 9)

    # ------------------------------------------------------------------
    # 10. OUTER RING FRONT WALL (Bank 4: Tall Extruded Cylindrical White Stone Wall!)
    # ------------------------------------------------------------------
    draw_ring_front_half(d, dl_bg, RX_OUT, RY_OUT, RX_OUT_IN, RY_OUT_IN, H_OUT, CY_GND,
                         gate_gap_deg=9.0, draw_wall_face=True, draw_top_parapet=True)

    # ------------------------------------------------------------------
    # 11. FRONT OUTER TWIN-TOWERED GATEHOUSE & 2.5D DOCKING PIER!
    # ------------------------------------------------------------------
    # Surf foam collar hugging pier base in Calm Belt sea (Bank 1)
    d.rectangle([720, 1232, 818, 1255], fill=pal[23])
    d.line([(724, 1246), (814, 1246)], fill=pal[24], width=3)
    lock_rect(dl_bg, 712, 1224, 824, 1256, 2)

    # Pier starts cleanly at y=1080 (exact 8px boundary below Outer Gatehouse threshold -> ZERO bank overlap!)
    d.rectangle([728, 1224, 807, 1242], fill=pal[50], outline=pal[49])
    for pil_x in range(734, 806, 18):
        d.rectangle([pil_x - 3, 1224, pil_x + 3, 1242], fill=pal[51], outline=pal[49])
    d.polygon([(807, 1080), (815, 1076), (815, 1220), (807, 1226)], fill=pal[51], outline=pal[49])
    d.rectangle([728, 1080, 807, 1226], fill=pal[52], outline=pal[49], width=2)
    for py_p in range(1088, 1224, 8):
        d.line([(730, py_p), (805, py_p)], fill=pal[50], width=1)
        d.line([(730, py_p + 1), (805, py_p + 1)], fill=pal[53], width=1)
    for by_b in (1104, 1144, 1184, 1216):
        d.rectangle([728, by_b, 735, by_b + 7], fill=pal[62], outline=pal[49])
        d.rectangle([800, by_b, 807, by_b + 7], fill=pal[62], outline=pal[49])
    lock_rect(dl_bg, 728, 1080, 816, 1244, 4)

    # Stone threshold bridge apron joining Outer Gatehouse (y=1064..1080) cleanly to pier (Bank 8)
    d.rectangle([728, 1064, 807, 1079], fill=pal[132], outline=pal[129])
    lock_rect(dl_bg, 728, 1064, 808, 1080, 9)

    draw_25d_square_tower(692, 1080, w=44, wall_h=120, side_dx=16, spire_h=38, roof_style="pyramid",
                          to_fg_top=True, solid_base=True)
    draw_25d_square_tower(844, 1080, w=44, wall_h=120, side_dx=16, spire_h=38, roof_style="pyramid",
                          to_fg_top=True, solid_base=True)

    dfg.rectangle([712, 984, 824, 1036], fill=pal[133], outline=pal[129], width=2)
    dfg.polygon([(712, 984), (824, 984), (838, 974), (726, 974)], fill=pal[136], outline=pal[129])
    dfg.line([(714, 986), (822, 986)], fill=pal[134], width=2)
    dfg.rectangle([752, 992, 784, 1004], fill=pal[138], outline=pal[129])
    dfg.rectangle([756, 995, 780, 1001], fill=pal[139])
    dfg.chord([736, 1008, 800, 1064], start=180, end=360, fill=pal[135], outline=pal[129], width=2)
    lock_rect(dl_fg, 712, 968, 840, 1044, 9)

    # Animated Warm Courtyard Lanterns (cleanly flanking the cobblestone plaza, well north of Inner Gate towers!)
    def draw_impel_lantern(lx, ly):
        lx = (int(lx) // 16) * 16 + 8
        ly = (int(ly) // 8) * 8
        d.rectangle([lx - 3, ly - 4, lx + 2, ly + 5], fill=pal[82], outline=pal[81])
        d.rectangle([lx - 5, ly + 2, lx + 4, ly + 6], fill=pal[83], outline=pal[81])
        lock_rect(dl_bg, lx - 8, ly - 8, lx + 8, ly + 8, 6)
        cd.rectangle([lx - 4, ly - 2, lx + 4, ly + 6], fill=255)
        dfg.rectangle([lx - 5, ly - 15, lx + 4, ly - 5], fill=pal[91], outline=pal[81])
        dfg.rectangle([lx - 3, ly - 13, lx + 2, ly - 7], fill=pal[93])
        dfg.point([(lx - 1, ly - 10), (lx, ly - 10)], fill=pal[94])
        dfg.polygon([(lx - 6, ly - 15), (lx, ly - 21), (lx + 5, ly - 15)], fill=pal[81])
        lock_rect(dl_fg, lx - 8, ly - 24, lx + 8, ly - 4, 6)

    for lx_l, ly_l in ((688, 792), (848, 792), (688, 832), (848, 832)):
        draw_impel_lantern(lx_l, ly_l)

    # ------------------------------------------------------------------
    # 12. RING OF 8 ANGLED 2.5D MARINE BATTLESHIPS IN THE CALM BELT!
    # ------------------------------------------------------------------
    # Exact 8px-aligned 128x88 local templates + FLIP_LEFT_RIGHT guarantee 0-cost GBA H-flip tile reuse!
    _ship_templates = {}

    def _get_marine_ship_template(bow_up=False):
        if bow_up in _ship_templates:
            return _ship_templates[bow_up]
        SW, SH = 128, 88
        sim = Image.new("RGB", (SW, SH), TRANS_KEY)
        sd = ImageDraw.Draw(sim)
        cx_l, cy_l = 64, 56
        dy_b = -12 if bow_up else 12

        st_x, st_y = cx_l - 36, cy_l - dy_b // 2
        bw_x, bw_y = cx_l + 44, cy_l + dy_b
        hull_side = [
            (st_x, st_y), (cx_l + 26, cy_l + dy_b - 2), (bw_x, bw_y - 6),
            (bw_x - 6, bw_y + 10), (cx_l + 22, cy_l + dy_b + 14),
            (st_x + 4, st_y + 14),
        ]
        sd.polygon(hull_side, fill=pal[132], outline=pal[129])
        sd.line([(st_x + 4, st_y + 7), (cx_l + 24, cy_l + dy_b + 6), (bw_x - 5, bw_y + 2)],
                fill=pal[136], width=4)
        deck_poly = [
            (st_x, st_y), (st_x + 10, st_y - 12),
            (cx_l + 30, cy_l + dy_b - 12), (bw_x, bw_y - 6),
            (cx_l + 26, cy_l + dy_b - 2),
        ]
        sd.polygon(deck_poly, fill=pal[140], outline=pal[129])
        # Crisp raised stern quarterdeck cabin with navy roof cap & gold windows
        cab = [
            (st_x - 2, st_y - 2), (st_x + 18, st_y - 4),
            (st_x + 18, st_y - 16), (st_x - 2, st_y - 14),
        ]
        sd.polygon(cab, fill=pal[133], outline=pal[129])
        sd.polygon([(st_x - 3, st_y - 14), (st_x + 19, st_y - 16),
                    (st_x + 16, st_y - 20), (st_x - 1, st_y - 18)],
                   fill=pal[136], outline=pal[129])
        sd.rectangle([st_x + 3, st_y - 11, st_x + 7, st_y - 7], fill=pal[139], outline=pal[129])
        sd.rectangle([st_x + 10, st_y - 12, st_x + 14, st_y - 8], fill=pal[139], outline=pal[129])
        sd.line([(bw_x, bw_y - 6), (bw_x + 12, bw_y - 10)], fill=pal[139], width=2)

        # Three 2.5D Billowing Marine Sails angled along the deck
        for off_m, sw_m, sh_m in ((-8, 12, 30), (10, 16, 38), (24, 11, 26)):
            mx_m = cx_l + off_m
            my_m = cy_l + int((off_m / 40.0) * dy_b) - 4
            sd.line([(mx_m, my_m), (mx_m, my_m - sh_m)], fill=pal[129], width=2)
            sy_t = my_m - sh_m + 5
            sy_b = my_m - 6
            sail_poly = [
                (mx_m - sw_m, sy_t), (mx_m + sw_m, sy_t - 2),
                (mx_m + sw_m + 3, (sy_t + sy_b) // 2),
                (mx_m + sw_m, sy_b - 2), (mx_m - sw_m, sy_b),
                (mx_m - sw_m + 2, (sy_t + sy_b) // 2),
            ]
            sd.polygon(sail_poly, fill=pal[134], outline=pal[129])
            sd.line([(mx_m - sw_m + 2, sy_t + 3), (mx_m + sw_m - 2, sy_t + 2)], fill=pal[136], width=2)
            sd.line([(mx_m - sw_m + 2, sy_b - 3), (mx_m + sw_m - 2, sy_b - 4)], fill=pal[135], width=2)
            sm_y = (sy_t + sy_b) // 2
            sd.line([(mx_m - 5, sm_y - 2), (mx_m, sm_y + 2), (mx_m + 5, sm_y - 2)], fill=pal[136], width=2)
            if sw_m == 16:
                sd.polygon([(mx_m, my_m - sh_m), (mx_m + 12, my_m - sh_m + 3), (mx_m, my_m - sh_m + 6)],
                           fill=pal[138], outline=pal[129])

        _ship_templates[bow_up] = sim
        return sim

    def draw_25d_marine_battleship(cx_s, cy_s, facing=1, bow_up=False):
        cx_s = (int(cx_s) // 8) * 8
        cy_s = (int(cy_s) // 8) * 8
        f = facing
        dy_b = -12 if bow_up else 12

        # Contoured white surf wake on wavy Calm Belt sea (BG Bank 1)
        wake_pts = [
            (cx_s - 46 * f, cy_s + 14 - dy_b // 2),
            (cx_s + 46 * f, cy_s + 14 + dy_b),
            (cx_s + 36 * f, cy_s + 22 + dy_b),
            (cx_s - 38 * f, cy_s + 22 - dy_b // 2),
        ]
        d.polygon(wake_pts, fill=pal[23])
        d.line([wake_pts[0], wake_pts[1]], fill=pal[24], width=2)

        # Blit 8px-aligned ship template (exact H-mirror for facing=-1 -> 0 extra tiles!)
        tmpl = _get_marine_ship_template(bow_up=bow_up)
        if f < 0:
            tmpl = tmpl.transpose(Image.FLIP_LEFT_RIGHT)
        fg_px = fg.load()
        t_px = tmpl.load()
        ox_s, oy_s = cx_s - 64, cy_s - 56
        for ry in range(tmpl.height):
            yy = oy_s + ry
            if yy < 0 or yy >= H:
                continue
            for rx in range(tmpl.width):
                col = t_px[rx, ry]
                if col != TRANS_KEY:
                    xx = ox_s + rx
                    if 0 <= xx < W:
                        fg_px[xx, yy] = col
        lock_rect(dl_fg, ox_s, oy_s, ox_s + tmpl.width, oy_s + tmpl.height, 9)

    ship_ring = [
        (560, 1176,  1, False),
        (976, 1176, -1, False),
        (288, 1056,  1, False),
        (1248, 1056, -1, False),
        (144,  768,  1, True),
        (1392, 768, -1, True),
        (296,  432,  1, True),
        (1240, 432, -1, True),
    ]
    for sx_b, sy_b, s_fac, s_up in ship_ring:
        draw_25d_marine_battleship(sx_b, sy_b, facing=s_fac, bow_up=s_up)

    # ------------------------------------------------------------------
    # 13. FINAL WALKABILITY SAFETY PASS (ZERO 1-TILE PINCHES!)
    # ------------------------------------------------------------------
    # Wide unobstructed central approach: Docking Pier -> Outer Gate -> Moat Bridge -> Inner Gate -> Plaza
    cd.rectangle([740, 764, 795, 1219], fill=0)
    # Wide unobstructed inner courtyard loop around the Central Prison Fortress (N/S/W/E)
    cd.rectangle([636, 764, 900, 868], fill=0)    # Southern courtyard entrance plaza
    cd.rectangle([636, 616, 900, 668], fill=0)    # Northern rear courtyard walkway behind fortress
    cd.rectangle([488, 660, 648, 840], fill=0)    # West courtyard grove avenue
    cd.rectangle([896, 660, 1048, 840], fill=0)   # East courtyard grove avenue
    # Re-assert crisp solid collision on the 10 courtyard tree trunks & fortress core
    cd.rectangle([fh_cx - fh_hw - 12, fh_yt + 16, fh_cx + fh_hw + fh_sdx + 4, fh_by + 2], fill=255)
    for tx_t, ty_t, is_hero, _ in courtyard_trees:
        st = _get_mana_foliage_stamps()["hero_oak" if is_hero else "oak"]
        x0 = int(round((tx_t - st["trunk_cx"]) / 16.0)) * 16
        y0 = int(round((ty_t - st["trunk_cy"]) / 8.0)) * 8
        tcx, tcy = x0 + st["trunk_cx"], y0 + st["trunk_cy"]
        cd.ellipse([tcx - st["coll_rx"], tcy - st["coll_ry"], tcx + st["coll_rx"], tcy + st["coll_ry"]], fill=255)
    # Re-assert outer & inner twin gatehouse tower footprints while keeping 56px archways wide open!
    cd.rectangle([668, 1052, 730, 1084], fill=255)
    cd.rectangle([806, 1052, 868, 1084], fill=255)
    cd.rectangle([680, 936, 730, 964], fill=255)
    cd.rectangle([806, 936, 856, 964], fill=255)

    # ------------------------------------------------------------------
    # 14. ENCODE 4BPP MULTI-BANK BG + FG (VRAM CAP: 640 BG / 576 FG = 1216)
    # ------------------------------------------------------------------
    bg_tiles = save_bg_4bpp_multibank("bg_impel_down", bg, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=640)
    fg_tiles = save_bg_4bpp_multibank("bg_impel_down_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=576)

    # ------------------------------------------------------------------
    # 15. COLLISION BITMASK PACKING + AUTOMATED 11x9 8-WAY HITBOX BFS
    # ------------------------------------------------------------------
    coll_192 = downsample_solid_mask(solid, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)

    SPAWN_WX = 0     # px = 768 (center of Naval Docking Pier)
    SPAWN_WY = 408   # px = 1176

    landmarks = [
        ("Docking Pier Spawn",            0,  408),
        ("Docking Pier Tip",              0,  436),
        ("Outer Twin-Towered Gate",       0,  296),
        ("Water Moat Bridge",             0,  224),
        ("Inner Twin-Towered Gate",       0,  152),
        ("Courtyard Entrance Plaza",      0,   64),
        ("Central Prison Portal",         0,    8),
        ("West Courtyard Grove",       -208,   16),
        ("East Courtyard Grove",        208,   16),
        ("SE Sand Cove",                168,   96),
        ("NW Inner Wall Overlook",     -176,  -84),
        ("NE Inner Wall Overlook",      176,  -84),
        ("North Rear Fortress Path",      0, -120),
    ]

    verify_bfs_walkability("Impel Down 1536", rows, 192, SPAWN_WX, SPAWN_WY, landmarks)

    # Strict 11x9 Player Hitbox 8-Way Sliding BFS Proof (ZERO 1-tile pinches!)
    def is_pt_walk(wx, wy):
        tx = (wx + 768) >> 3
        ty = (wy + 768) >> 3
        if tx < 0 or tx >= 192 or ty < 0 or ty >= 192:
            return False
        return ((rows[ty][tx >> 6] >> (tx & 63)) & 1) == 0

    def is_box_walk(wx, wy):
        fy = wy + 10
        for dx in (-5, 0, 5):
            for dy in (-4, 0, 4):
                if not is_pt_walk(wx + dx, fy + dy):
                    return False
        return True

    assert is_box_walk(SPAWN_WX, SPAWN_WY), f"[11x9 BFS FAIL] Impel Down spawn ({SPAWN_WX},{SPAWN_WY}) blocked!"
    vis = {(SPAWN_WX, SPAWN_WY)}
    q = deque([(SPAWN_WX, SPAWN_WY)])
    step = 4
    while q:
        cx_b, cy_b = q.popleft()
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = cx_b + dx, cy_b + dy
                if (nx, ny) not in vis and -756 <= nx <= 756 and -756 <= ny <= 756:
                    if dx != 0 and dy != 0:
                        if not (is_box_walk(cx_b + dx, cy_b) and is_box_walk(cx_b, cy_b + dy)):
                            continue
                    if is_box_walk(nx, ny):
                        vis.add((nx, ny))
                        q.append((nx, ny))

    for label, twx, twy in landmarks:
        ok = any(
            (twx + ox_t, twy + oy_t) in vis
            for ox_t in range(-20, 24, 4)
            for oy_t in range(-20, 24, 4)
        )
        assert ok, f"[11x9 BFS FAIL] Impel Down cannot reach '{label}' at ({twx},{twy})!"

    print(f"[11x9 BFS OK] Impel Down 1536 | bg_tiles={bg_tiles}/640 | fg_tiles={fg_tiles}/576 | 11x9 states={len(vis)} | {len(landmarks)}/{len(landmarks)} landmarks verified!")
    return rows


def generate_impel_down_sea_128():
    """128x64 Panoramic Sea Silhouette for Impel Down (Dark-Charcoal Concentric Rings + Central Prison Keep + Twin Gatehouses + Marine Battleships)."""
    W, H = 128, 64
    pal = [
        TRANS_KEY,
        (16, 16, 24),     # 1  deep charcoal-indigo ink outline
        (40, 44, 52),     # 2  deep greyish-black shaded wall face
        (64, 68, 76),     # 3  mid-dark charcoal weathered stone
        (104, 108, 116),  # 4  upper-left sunlit charcoal parapet top
        (136, 144, 168),  # 5  shaded marble right wall (gatehouses & fortress)
        (216, 224, 232),  # 6  sunlit white-marble front wall
        (240, 248, 248),  # 7  bright white highlight / Marine sails
        (48, 72, 112),    # 8  dark navy-slate hipped roof / arch depth
        (80, 120, 168),   # 9  mid Marine slate-blue roof ridge / hull stripe
        (184, 48, 56),    # 10 crimson fortress flag & Marine pennants
        (240, 200, 72),   # 11 antique gold gate plaque & trim
        (80, 152, 64),    # 12 green courtyard treetops peeking over inner wall
        (176, 232, 248),  # 13 bright Calm Belt surf foam waterline
        (32, 96, 144),    # 14 ocean waterline reflection shadow
        (152, 104, 64),   # 15 weathered oak docking pier & ship deck
    ]
    im = Image.new("RGB", (W, H), TRANS_KEY)
    d = ImageDraw.Draw(im)

    # 1. Inner Concentric Dark-Charcoal Ring (rising behind the outer wall)
    d.polygon([(28, 42), (32, 30), (96, 30), (100, 42)], fill=pal[3], outline=pal[1])
    d.polygon([(66, 30), (96, 30), (100, 42), (66, 42)], fill=pal[2])
    d.line([(32, 30), (96, 30)], fill=pal[4], width=2)
    d.line([(32, 29), (96, 29)], fill=pal[1], width=1)
    # Lush courtyard treetops peeking above inner dark stone rim
    for tx_s in (35, 42, 85, 92):
        d.ellipse([tx_s - 4, 25, tx_s + 4, 31], fill=pal[12], outline=pal[1])

    # 2. Central White-Marble Impel Down Prison Fortress Keep (4 turrets + navy hipped roof + crimson flag)
    d.rectangle([48, 17, 80, 32], fill=pal[6], outline=pal[1])
    d.rectangle([76, 17, 80, 32], fill=pal[5], outline=pal[1])
    # Dark slate-navy 2.5D hipped roof & crimson pennant
    d.polygon([(46, 18), (52, 11), (76, 11), (82, 18)], fill=pal[8], outline=pal[1])
    d.line([(52, 12), (76, 12)], fill=pal[9], width=1)
    d.line([(64, 5), (64, 11)], fill=pal[11], width=1)
    d.polygon([(65, 5), (72, 7), (65, 9)], fill=pal[10], outline=pal[1])
    # Central dark prison portal & gold crest
    d.rectangle([60, 23, 68, 31], fill=pal[8], outline=pal[1])
    d.rectangle([62, 20, 66, 22], fill=pal[11])
    # Corner crenellated turrets flanking the central keep
    for tcx in (48, 80):
        d.rectangle([tcx - 4, 14, tcx + 4, 32], fill=pal[6], outline=pal[1])
        d.rectangle([tcx + 2, 14, tcx + 4, 32], fill=pal[5])
        d.polygon([(tcx - 5, 14), (tcx, 10), (tcx + 5, 14)], fill=pal[8], outline=pal[1])

    # 3. Outer Concentric Dark-Charcoal Weathered Stone Wall (sweeping across horizon)
    d.polygon([(14, 56), (16, 40), (112, 40), (114, 56)], fill=pal[3], outline=pal[1])
    d.polygon([(68, 40), (112, 40), (114, 56), (68, 56)], fill=pal[2])
    # Upper-left sunlit parapet top bevel & vertical panel seams
    d.line([(16, 40), (112, 40)], fill=pal[4], width=2)
    d.line([(16, 39), (112, 39)], fill=pal[1], width=1)
    for sx_w in (28, 42, 86, 100):
        d.line([(sx_w, 41), (sx_w, 55)], fill=pal[1], width=1)

    # 4. Front White-Marble Twin-Towered Gatehouse + Arched Portal + Timber Pier
    d.rectangle([57, 42, 71, 56], fill=pal[6], outline=pal[1])
    d.line([(57, 42), (71, 42)], fill=pal[8], width=2)
    d.rectangle([61, 44, 67, 46], fill=pal[10])
    d.line([(62, 45), (66, 45)], fill=pal[11], width=1)
    d.chord([59, 47, 69, 57], start=180, end=360, fill=pal[8], outline=pal[1])
    for gtx in (55, 73):
        d.rectangle([gtx - 4, 36, gtx + 4, 56], fill=pal[6], outline=pal[1])
        d.rectangle([gtx + 2, 36, gtx + 4, 56], fill=pal[5])
        d.polygon([(gtx - 5, 36), (gtx, 29), (gtx + 5, 36)], fill=pal[7], outline=pal[1])
        d.polygon([(gtx, 29), (gtx + 5, 36), (gtx + 2, 36)], fill=pal[5], outline=pal[1])
        d.point([(gtx, 28)], fill=pal[11])
        d.rectangle([gtx - 1, 41, gtx, 44], fill=pal[8])
        d.rectangle([gtx - 1, 49, gtx, 52], fill=pal[8])
    # Weathered oak docking pier extending to the Calm Belt waterline
    d.rectangle([60, 54, 68, 57], fill=pal[15], outline=pal[1])

    # 5. Flanking 2.5D Marine Blockade Battleships (Left & Right on the Calm Belt)
    for sx_b, f_b in ((10, 1), (118, -1)):
        # Hull & navy stripe
        d.polygon([(sx_b - 7 * f_b, 53), (sx_b + 7 * f_b, 54), (sx_b + 5 * f_b, 57), (sx_b - 5 * f_b, 57)],
                  fill=pal[6], outline=pal[1])
        d.line([(sx_b - 5 * f_b, 55), (sx_b + 5 * f_b, 55)], fill=pal[9], width=1)
        # Billowing white sails & crimson Marine pennant
        d.line([(sx_b, 44), (sx_b, 53)], fill=pal[1], width=1)
        d.rectangle([sx_b - 3, 46, sx_b + 3, 52], fill=pal[7], outline=pal[1])
        d.line([(sx_b - 2, 47), (sx_b + 2, 47)], fill=pal[9], width=1)
        d.polygon([(sx_b, 43), (sx_b + 4 * f_b, 44), (sx_b, 45)], fill=pal[10])

    # 6. Calm Belt Waterline Surf Foam & Reflection Shadow (exact anchor y=57..59!)
    d.line([(4, 57), (124, 57)], fill=pal[13], width=2)
    d.line([(8, 59), (120, 59)], fill=pal[14], width=2)

    _save_sea_pano_pair("impel_down_sea", im, pal)
    print("[OK]   Generated 128x64 Panoramic Impel Down Sea View (impel_down_sea_l + impel_down_sea_r)")


# ==============================================================================
# MARINEFORD HQ (1536x1536 Canon 2.5D Crescent Harbor, Dense Town & Pagoda HQ)
# ==============================================================================
def build_marineford_25d_gba():
    """Canon Straight-2.5D GBA-legal (bpp_4_manual) Marineford HQ (1536x1536):
    Sword of Mana x FFTA 2.5D Detail, Texture & Color-Grading Edition:
    - Exact canon crescent harbor layout, inner-bay pier, 16 angled 2.5D battleships & 11x9 walkability.
    - Warm sunlit ivory/limestone key lighting transitioning into cool slate-blue shadows (no blinding #FFFFFF).
    - Marine HQ fortress wall with weathered 16x8 stone-block ashlar masonry, 6 sculpted 2.5D vertical
      buttress columns, beveled 2:1 shadow side-wall return, recessed cannon embrasures, deep under-battlement
      cast shadows, crisp '海 [Seagull] 軍' calligraphy, and 4-tier curved-eave Japanese pagoda with ribbed
      tiled roofs & eave shadows on crimson galleries.
    - Dense 26-building Marineford town built from rich 2.5D Sword of Mana x FFTA templates (warm ivory
      plaster, exposed timber trim, stone plinths, shaded 2:1 walls, textured terracotta/slate/ochre shingle
      roofs with overhanging eave shadows, shuttered windows, chimneys, and grounded cobblestone shadows) +
      4 cylindrical stone bastions with curved brick courses & shadowed gun-wells.
    - Four jagged multi-faceted 2.5D craggy rock spires (sunlit ochre/limestone facets, deep crevice shadows,
      layered rock ridges, and cliffside bush tufts) crowned with crimson-and-dark Marine watchtowers.
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    W, H = 1536, 1536
    CX = 768

    def _s8(rgb):
        return (
            min(248, (rgb[0] // 8) * 8),
            min(248, (rgb[1] // 8) * 8),
            min(248, (rgb[2] // 8) * 8),
        )

    pal = make_mana_island_palette("shells")

    # Bank 0 (0..15, lock=1): UNIFIED Walkable Ground — Warm Weathered Limestone Oris Plaza + Town Cobble + Emerald Grass!
    # Color-graded Sword of Mana x FFTA: warm sunlit ivory/limestone -> cool slate-blue mortar & grounded ambient shadows!
    pal[0:16] = [
        TRANS_KEY,
        _s8((32, 32, 56)),     # 1  plum-indigo ink
        _s8((120, 128, 152)),  # 2  cool slate-blue flagstone mortar / worn seam
        _s8((168, 168, 176)),  # 3  weathered cool-warm mid limestone
        _s8((200, 192, 176)),  # 4  warm limestone Oris Plaza base
        _s8((224, 216, 192)),  # 5  sunlit warm ivory flagstone highlight
        _s8((240, 232, 208)),  # 6  warm cream-ivory bevel highlight (NO harsh pure white!)
        _s8((184, 168, 144)),  # 7  warm weathered town cobblestone lit
        _s8((144, 136, 128)),  # 8  shaded town cobblestone mid
        _s8((32, 72, 56)),     # 9  deep coastal emerald grass shadow
        _s8((56, 112, 64)),    # 10 mid coastal emerald grass
        _s8((96, 152, 80)),    # 11 sunlit emerald grass tuft
        _s8((144, 192, 96)),   # 12 bright warm-lit grass highlight
        _s8((88, 96, 128)),    # 13 grounded cool slate-blue ambient/cast shadow
        _s8((112, 120, 148)),  # 14 soft penumbra ambient shadow transition
        _s8((64, 72, 104)),    # 15 deep building-base & alley shadow
    ]

    # Bank 2 (32..47, lock=3): Four Faceted Craggy 2.5D Rocky Cliffs (Layered Ochre/Grey Rock + Deep Crevices + Bushes!)
    pal[32:48] = [
        TRANS_KEY,
        _s8((32, 24, 44)),     # 33 deep plum-charcoal cliff outline & fissure ink
        _s8((56, 48, 64)),     # 34 deep cool-plum crevice & ravine shadow
        _s8((88, 72, 76)),     # 35 shaded right-slope slate-brown crag face
        _s8((120, 100, 88)),   # 36 mid weathered brown-grey cliff rock
        _s8((160, 136, 104)),  # 37 sunlit warm ochre-sandstone cliff facet
        _s8((208, 184, 144)),  # 38 bright sunlit warm limestone-ochre ridge edge
        _s8((128, 136, 156)),  # 39 cool weathered grey-slate rock plane
        _s8((176, 176, 184)),  # 40 pale limestone upper crag highlight
        _s8((32, 80, 56)),     # 41 cliffside bush/moss shadow
        _s8((64, 128, 72)),    # 42 cliffside bush mid emerald
        _s8((112, 168, 88)),   # 43 cliffside sunlit foliage highlight
        _s8((56, 160, 208)),   # 44 exact Bank 1 ocean turquoise match
        _s8((24, 112, 168)),   # 45 exact Bank 1 deep ocean match
        _s8((160, 224, 240)),  # 46 exact Bank 1 surf foam match
        _s8((104, 88, 84)),    # 47 mid-dark crag ledge transition
    ]

    # Bank 4 (64..79, lock=5): Warm Ivory-Limestone Crescent Seawalls, Slate-Blue Shadows & Dark Iron Cannons!
    pal[64:80] = [
        TRANS_KEY,
        _s8((32, 32, 52)),     # 65 plum-navy masonry ink
        _s8((80, 92, 120)),    # 66 deep cool slate-blue seawall shadow (east/concave)
        _s8((120, 132, 160)),  # 67 mid cool slate-blue seawall & ashlar seams
        _s8((168, 172, 184)),  # 68 weathered neutral limestone seawall
        _s8((208, 204, 192)),  # 69 sunlit warm limestone seawall face
        _s8((240, 232, 216)),  # 70 warm sunlit ivory top parapet coping
        _s8((56, 160, 208)),   # 71 exact Bank 1 ocean turquoise match
        _s8((24, 112, 168)),   # 72 exact Bank 1 deep ocean match
        _s8((160, 224, 240)),  # 73 exact Bank 1 surf foam match
        _s8((240, 248, 248)),  # 74 exact Bank 1 breaker white match
        _s8((48, 56, 76)),     # 75 dark iron cannon turret body
        _s8((88, 100, 124)),   # 76 lit iron cannon dome highlight
        _s8((16, 20, 32)),     # 77 black cannon muzzle bore
        _s8((56, 72, 104)),    # 78 wet waterline seawall shadow
        _s8((144, 152, 176)),  # 79 parapet bevel transition
    ]

    # Bank 7 (112..127, lock=8): Sword of Mana x FFTA Dense Town District
    # (Warm Ivory Plaster, Cool Slate-Blue 2:1 Shadows, Exposed Timber, Shingled Terracotta/Slate/Ochre Roofs!)
    pal[112:128] = [
        TRANS_KEY,
        _s8((32, 24, 48)),     # 113 deep plum-indigo ink outline
        _s8((112, 120, 152)),  # 114 cool slate-blue shaded 2:1 east wall & under-eave shadow
        _s8((176, 176, 184)),  # 115 weathered stone plinth / mid trim
        _s8((224, 216, 196)),  # 116 warm sunlit ivory-cream plaster front wall
        _s8((248, 240, 216)),  # 117 warm ivory upper-left wall highlight
        _s8((120, 40, 48)),    # 118 shaded burgundy-terracotta roof & shingle shadow
        _s8((184, 64, 56)),    # 119 rich sunlit terracotta shingle roof
        _s8((224, 120, 72)),   # 120 warm coral-terracotta sunlit roof ridge highlight
        _s8((48, 64, 96)),     # 121 deep marine-slate roof shadow / dark shutters
        _s8((88, 112, 152)),   # 122 sunlit periwinkle-slate roof shingles
        _s8((168, 128, 72)),   # 123 warm ochre-amber shingle roof / exposed oak timber
        _s8((104, 68, 48)),    # 124 dark timber cross-beams, shutters & roof eaves
        _s8((40, 44, 72)),     # 125 deep recessed doorway/window interior
        _s8((248, 208, 96)),   # 126 warm glowing sunlit window panes & awning trim
        _s8((72, 80, 112)),    # 127 grounded cool slate-blue cast shadow on cobbles
    ]

    # Bank 8 (128..143, lock=9): Marine HQ Weathered Limestone Fortress, 4-Tier Ribbed Japanese Pagoda,
    # Curved-Brick Cylindrical Bastions, Peak Watchtowers + Flags, and 16 Angled 2.5D Marine Battleships!
    pal[128:144] = [
        TRANS_KEY,
        _s8((24, 24, 44)),     # 129 deep plum-navy ink ('海軍' calligraphy & dark outlines!)
        _s8((80, 92, 124)),    # 130 deep cool slate-blue shadow (under-battlement shadow & east shade)
        _s8((128, 140, 168)),  # 131 shaded cool slate-blue 2:1 fortress side return & mortar
        _s8((184, 184, 184)),  # 132 weathered cool-warm limestone masonry course / shadow face
        _s8((224, 216, 200)),  # 133 warm sunlit ivory-limestone fortress stone block
        _s8((248, 240, 224)),  # 134 bright sunlit warm ivory bevel / white sails & flags
        _s8((40, 48, 72)),     # 135 deep midnight-slate pagoda roof shadow & shaded 2:1 hip
        _s8((68, 84, 116)),    # 136 mid Japanese roof slate tile / warship navy stripe
        _s8((116, 136, 168)),  # 137 sunlit periwinkle-slate roof tile rib & upturned eave trim
        _s8((184, 44, 48)),    # 138 vivid lacquered crimson pagoda railings & watchtower timber
        _s8((120, 28, 40)),    # 139 shaded crimson gallery under overhanging eaves
        _s8((240, 196, 72)),   # 140 antique gold pagoda shachihoko finials & warship trim
        _s8((168, 120, 72)),   # 141 warm oak warship deck & execution scaffold planks
        _s8((56, 160, 208)),   # 142 exact Bank 1 ocean turquoise match
        _s8((64, 76, 108)),    # 143 grounded cool slate-blue ambient shadow
    ]

    bg = fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)   # Bank 1 (animated ocean)
    lock_fg = Image.new("L", (W, H), 0)
    solid = Image.new("L", (W, H), 255)   # Default solid (ocean & cliffs)

    d = ImageDraw.Draw(bg)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    cd = ImageDraw.Draw(solid)
    bpx = bg.load()
    lb_px = lock_bg.load()
    fg_px = fg.load()
    lf_px = lock_fg.load()

    def lock_rect(dl, x0, y0, x1, y1, val):
        ax0 = max(0, (int(x0) // 8) * 8)
        ay0 = max(0, (int(y0) // 8) * 8)
        ax1 = min(W, ((int(x1) + 7) // 8) * 8)
        ay1 = min(H, ((int(y1) + 7) // 8) * 8)
        if ax1 > ax0 and ay1 > ay0:
            dl.rectangle([ax0, ay0, ax1 - 1, ay1 - 1], fill=val)

    def blit_8px_template(tmpl, dst_px, dst_lpx, ox, oy, lock_val):
        """Blit an exact 8px-aligned RGB template onto BG or FG, locking only touched 8x8 tiles."""
        ox = (int(ox) // 8) * 8
        oy = (int(oy) // 8) * 8
        t_px = tmpl.load()
        tw, th = tmpl.size
        touched = set()
        for ry in range(th):
            yy = oy + ry
            if yy < 0 or yy >= H:
                continue
            for rx in range(tw):
                c = t_px[rx, ry]
                if c != TRANS_KEY:
                    xx = ox + rx
                    if 0 <= xx < W:
                        dst_px[xx, yy] = c
                        touched.add((xx >> 3, yy >> 3))
        for ttx, tty in touched:
            tx0, ty0 = ttx << 3, tty << 3
            for ddy in range(8):
                for ddx in range(8):
                    dst_lpx[tx0 + ddx, ty0 + ddy] = lock_val

    def ring_pt(cx, cy, rx, ry, deg):
        rad = math.radians(deg)
        return (int(round(cx + rx * math.cos(rad))), int(round(cy + ry * math.sin(rad))))

    # ==================================================================
    # 1. ICONIC CRESCENT / HORSESHOE ISLAND LANDMASK + HARBOR BAY CUTOUT (UNCHANGED!)
    # ==================================================================
    CY_OUT = 904
    RX_OUT, RY_OUT = 468, 368
    CY_BAY = 1044
    RX_BAY, RY_BAY = 256, 224
    MOUTH_HALF_W = 128

    land_mask = Image.new("L", (W, H), 0)
    lmd = ImageDraw.Draw(land_mask)
    lmd.ellipse([CX - RX_OUT, CY_OUT - RY_OUT, CX + RX_OUT, CY_OUT + RY_OUT], fill=255)
    lmd.polygon([
        (296, 840), (288, 704), (344, 520), (456, 360),
        (1080, 360), (1192, 520), (1248, 704), (1240, 840),
    ], fill=255)
    lmd.ellipse([CX - RX_BAY, CY_BAY - RY_BAY, CX + RX_BAY, CY_BAY + RY_BAY], fill=0)
    lmd.rectangle([CX - MOUTH_HALF_W, CY_BAY + 64, CX + MOUTH_HALF_W, H - 1], fill=0)
    lm_px = land_mask.load()

    d.arc([CX - RX_OUT - 12, CY_OUT - RY_OUT - 6, CX + RX_OUT + 12, CY_OUT + RY_OUT + 58],
          start=114, end=66, fill=pal[23], width=6)
    d.arc([CX - RX_OUT - 6, CY_OUT - RY_OUT - 3, CX + RX_OUT + 6, CY_OUT + RY_OUT + 54],
          start=114, end=66, fill=pal[24], width=3)

    # ==================================================================
    # 2. UNIFIED BANK 0 GROUND: WEATHERED WARM-LIMESTONE PLAZA + TOWN COBBLE + COASTAL GRASS
    # ==================================================================
    # Two subtly alternating 16x8 weathered limestone swatches (adds organic Sword of Mana paving variation!)
    plaza_tbl_a, plaza_tbl_b = [], []
    for ym in range(8):
        ra, rb = [], []
        for xm in range(16):
            if ym == 0:
                ca, cb = pal[2], pal[2]
            elif ym == 1:
                ca, cb = pal[5], pal[6] if xm < 8 else pal[5]
            elif (ym < 4 and xm == 0) or (ym >= 4 and xm == 8):
                ca, cb = pal[2], pal[2]
            elif ym == 4:
                ca, cb = pal[2], pal[3]
            elif ym == 5:
                ca, cb = pal[5], pal[4]
            else:
                ca = pal[4] if ((xm + ym) & 7) != 2 else pal[3]
                cb = pal[3] if xm >= 8 else pal[4]
            ra.append(ca)
            rb.append(cb)
        plaza_tbl_a.append(ra)
        plaza_tbl_b.append(rb)

    # Rich weathered warm town cobblestone (16x8 tile-periodic)
    cob_tbl = []
    for ym in range(8):
        row = []
        for xm in range(16):
            if ym in (0, 4):
                c = pal[14]
            elif (ym < 4 and xm in (0, 8)) or (ym >= 4 and xm in (4, 12)):
                c = pal[2]
            elif ym in (1, 5):
                c = pal[7] if (xm & 3) != 0 else pal[5]
            elif ((xm + ym) & 3) == 1:
                c = pal[8]
            else:
                c = pal[3]
            row.append(c)
        cob_tbl.append(row)

    grass_tbl = []
    for ym in range(8):
        row = []
        for xm in range(16):
            if ((xm * 3 + ym * 5) % 13) == 0:
                c = pal[12]
            elif ((xm + ym * 2) % 7) == 0:
                c = pal[9]
            elif ((xm + ym) & 3) == 0:
                c = pal[11]
            else:
                c = pal[10]
            row.append(c)
        grass_tbl.append(row)

    town_ground_mask = Image.new("L", (W, H), 0)
    tgd = ImageDraw.Draw(town_ground_mask)
    tgd.polygon([(336, 752), (368, 520), (1168, 520), (1200, 752), (920, 752), (880, 728), (656, 728), (616, 752)], fill=255)
    tg_px = town_ground_mask.load()

    grass_mask = Image.new("L", (W, H), 0)
    gmd = ImageDraw.Draw(grass_mask)
    for gx_e, gy_e, grx, gry in (
        (368, 808, 56, 48), (404, 868, 36, 26), (344, 712, 68, 60),
        (1168, 808, 56, 48), (1132, 868, 36, 26), (1192, 712, 68, 60),
        (432, 528, 72, 48), (1104, 528, 72, 48),
        (512, 424, 60, 36), (1024, 424, 60, 36),
    ):
        gmd.ellipse([gx_e - grx, gy_e - gry, gx_e + grx, gy_e + gry], fill=255)
    gmd.ellipse([CX - RX_BAY - 36, CY_BAY - RY_BAY - 32, CX + RX_BAY + 36, CY_BAY + RY_BAY + 32], fill=0)
    gm_px = grass_mask.load()

    for yy in range(360, 1280):
        ym = yy & 7
        ty_g = yy >> 4
        rpa = plaza_tbl_a[ym]
        rpb = plaza_tbl_b[ym]
        rc = cob_tbl[ym]
        rg = grass_tbl[ym]
        for xx in range(288, 1252):
            if lm_px[xx, yy]:
                if gm_px[xx, yy]:
                    bpx[xx, yy] = rg[xx & 15]
                elif tg_px[xx, yy]:
                    bpx[xx, yy] = rc[xx & 15]
                else:
                    # Subtle large-block weathered paving variation (8px-tile aligned!)
                    use_b = (((xx >> 5) + ty_g) % 5) == 0
                    bpx[xx, yy] = (rpb if use_b else rpa)[xx & 15]
                lb_px[xx, yy] = 1  # Unified Bank 0!

    # Grounded ambient plaza curbing & subtle shadow band separating cobblestone town from Oris Plaza!
    d.line([(368, 752), (616, 752), (656, 728), (880, 728), (920, 752), (1168, 752)], fill=pal[14], width=3)
    d.line([(368, 754), (616, 754), (656, 730), (880, 730), (920, 754), (1168, 754)], fill=pal[6], width=1)

    walk_mask = Image.new("L", (W, H), 255)
    wmd = ImageDraw.Draw(walk_mask)
    wmd.ellipse([CX - RX_OUT + 28, CY_OUT - RY_OUT + 28, CX + RX_OUT - 28, CY_OUT + RY_OUT - 28], fill=0)
    wmd.rectangle([384, 540, 1152, 784], fill=0)
    wmd.ellipse([CX - RX_BAY - 22, CY_BAY - RY_BAY - 22, CX + RX_BAY + 22, CY_BAY + RY_BAY + 22], fill=255)
    wmd.rectangle([CX - MOUTH_HALF_W - 22, CY_BAY + 48, CX + MOUTH_HALF_W + 22, H - 1], fill=255)
    solid.paste(walk_mask)

    # ==================================================================
    # 3. 2.5D EXTRUDED WARM-LIMESTONE CRESCENT SEAWALLS & NAVAL CANNONS (Bank 4!)
    # ==================================================================
    H_SEA = 52
    for xx in range(298, 1239):
        yy = 1276
        while yy > 700:
            if lm_px[xx, yy] and not lm_px[xx, yy + 1]:
                dx_b = (xx - CX) / float(RX_BAY + 8)
                dy_b = (yy - CY_BAY) / float(RY_BAY + 8)
                is_inner_bay = (dx_b * dx_b + dy_b * dy_b <= 1.06) and (yy < CY_BAY + 120)
                if not is_inner_bay:
                    for d_off in range(1, H_SEA + 1):
                        cy_c = yy + d_off
                        if cy_c >= H or lm_px[xx, cy_c]:
                            break
                        if d_off >= H_SEA - 2:
                            col = pal[65]
                        elif d_off >= H_SEA - 7:
                            col = pal[78]
                        elif d_off <= 6:
                            col = pal[70] if xx < CX + 120 else pal[69]
                        elif d_off in (7, 8):
                            col = pal[65]
                        elif d_off == 26:
                            col = pal[67]
                        elif (xx % 32) == 0:
                            col = pal[67]
                        elif xx < CX - 80:
                            col = pal[69]
                        elif xx < CX + 120:
                            col = pal[68]
                        else:
                            col = pal[66]
                        bpx[xx, cy_c] = col
                        lb_px[xx, cy_c] = 5
                    break
            yy -= 1

    H_BAY = 48
    N_ARC = 48
    bay_start, bay_end = 148.0, 392.0
    step_b = (bay_end - bay_start) / N_ARC
    d.arc([CX - RX_BAY + 2, CY_BAY - RY_BAY + H_BAY - 4, CX + RX_BAY - 2, CY_BAY + RY_BAY + H_BAY - 4],
          start=152, end=388, fill=pal[23], width=4)

    for k in range(N_ARC):
        a0 = bay_start + k * step_b
        a1 = bay_start + (k + 1) * step_b
        am = 0.5 * (a0 + a1)
        c_wall = pal[66] if am < 228 else (pal[67] if am < 268 else (pal[68] if am < 318 else pal[69]))
        p0t = ring_pt(CX, CY_BAY, RX_BAY, RY_BAY, a0)
        p1t = ring_pt(CX, CY_BAY, RX_BAY, RY_BAY, a1)
        p1b = (p1t[0], p1t[1] + H_BAY)
        p0b = (p0t[0], p0t[1] + H_BAY)
        if abs(am - 270.0) > 6.5:
            d.polygon([p0t, p1t, p1b, p0b], fill=c_wall)
            dl_bg.polygon([p0t, p1t, p1b, p0b], fill=5)
            d.line([(p0b[0], p0b[1] - 4), (p1b[0], p1b[1] - 4)], fill=pal[78], width=3)
            d.line([p0b, p1b], fill=pal[65], width=2)
            if (k % 4) == 0:
                d.line([p0t, p0b], fill=pal[67], width=2)
        po0 = ring_pt(CX, CY_BAY, RX_BAY + 20, RY_BAY + 16, a0)
        po1 = ring_pt(CX, CY_BAY, RX_BAY + 20, RY_BAY + 16, a1)
        if abs(am - 270.0) > 6.8:
            d.polygon([po0, po1, p1t, p0t], fill=pal[70] if am > 240 else pal[69])
            dl_bg.polygon([po0, po1, p1t, p0t], fill=5)
            d.line([po0, po1], fill=pal[65], width=2)
            d.line([p0t, p1t], fill=pal[65], width=2)

    for s_deg, e_deg in ((114.0, 198.0), (-18.0, 66.0)):
        n_seg = 20
        st_o = (e_deg - s_deg) / n_seg
        for k in range(n_seg):
            a0 = s_deg + k * st_o
            a1 = s_deg + (k + 1) * st_o
            po0 = ring_pt(CX, CY_OUT, RX_OUT, RY_OUT, a0)
            po1 = ring_pt(CX, CY_OUT, RX_OUT, RY_OUT, a1)
            pi0 = ring_pt(CX, CY_OUT, RX_OUT - 18, RY_OUT - 16, a0)
            pi1 = ring_pt(CX, CY_OUT, RX_OUT - 18, RY_OUT - 16, a1)
            d.polygon([po0, po1, pi1, pi0], fill=pal[70] if (a0 > 100) else pal[69])
            dl_bg.polygon([po0, po1, pi1, pi0], fill=5)
            d.line([po0, po1], fill=pal[65], width=2)
            d.line([pi0, pi1], fill=pal[65], width=2)

    for end_x, is_west in ((632, True), (896, False)):
        x_a = end_x - 8 if is_west else end_x
        d.rectangle([x_a, 1216, x_a + 16, 1264], fill=pal[70] if is_west else pal[69], outline=pal[65], width=2)
        d.rectangle([x_a, 1264, x_a + 16, 1314], fill=pal[68] if is_west else pal[66], outline=pal[65], width=2)
        d.line([(x_a + 2, 1308), (x_a + 14, 1308)], fill=pal[78], width=3)
        lock_rect(dl_bg, x_a, 1216, x_a + 16, 1316, 5)

    cannon_tmpl = Image.new("RGB", (24, 24), TRANS_KEY)
    ctd = ImageDraw.Draw(cannon_tmpl)
    ctd.ellipse([2, 4, 22, 20], fill=pal[75], outline=pal[65], width=2)
    ctd.arc([4, 5, 20, 17], start=190, end=340, fill=pal[76], width=2)
    ctd.ellipse([6, 10, 11, 15], fill=pal[77], outline=pal[76])
    ctd.ellipse([13, 10, 18, 15], fill=pal[77], outline=pal[76])

    def place_naval_cannon(cx_c, cy_c):
        ox = ((int(cx_c) - 12) // 8) * 8
        oy = ((int(cy_c) - 12) // 8) * 8
        blit_8px_template(cannon_tmpl, bpx, lb_px, ox, oy, 5)
        cd.ellipse([ox + 2, oy + 4, ox + 22, oy + 20], fill=255)

    for c_deg in (162, 186, 210, 232, 252, 288, 308, 330, 354, 378):
        px_c, py_c = ring_pt(CX, CY_BAY, RX_BAY + 10, RY_BAY + 8, c_deg)
        place_naval_cannon(px_c, py_c)
    for c_deg in (126, 152, 178, 2, 28, 54):
        px_c, py_c = ring_pt(CX, CY_OUT, RX_OUT - 10, RY_OUT - 8, c_deg)
        place_naval_cannon(px_c, py_c)

    # ==================================================================
    # 4. PROTECTED INNER-BAY DOCKING PIER (UNCHANGED GEOMETRY & SPAWN!)
    # ==================================================================
    pier_x0, pier_x1 = 736, 799
    pier_y0, pier_y1 = 816, 984
    d.rectangle([pier_x0 - 8, pier_y1 - 8, pier_x1 + 12, pier_y1 + 14], fill=pal[23])
    d.line([(pier_x0 - 4, pier_y1 + 6), (pier_x1 + 8, pier_y1 + 6)], fill=pal[24], width=3)
    lock_rect(dl_bg, pier_x0 - 8, pier_y1 - 8, pier_x1 + 16, pier_y1 + 16, 2)
    d.rectangle([pier_x0, pier_y1 - 16, pier_x1, pier_y1 + 4], fill=pal[50], outline=pal[49])
    for pil_x in range(pier_x0 + 6, pier_x1 - 2, 18):
        d.rectangle([pil_x - 3, pier_y1 - 16, pil_x + 3, pier_y1 + 4], fill=pal[51], outline=pal[49])
    d.polygon([(pier_x1, pier_y0), (pier_x1 + 8, pier_y0 - 4), (pier_x1 + 8, pier_y1 - 16), (pier_x1, pier_y1 - 12)],
              fill=pal[51], outline=pal[49])
    d.rectangle([pier_x0, pier_y0, pier_x1, pier_y1 - 12], fill=pal[52], outline=pal[49], width=2)
    for py_p in range(pier_y0 + 8, pier_y1 - 14, 8):
        d.line([(pier_x0 + 2, py_p), (pier_x1 - 2, py_p)], fill=pal[50], width=1)
        d.line([(pier_x0 + 2, py_p + 1), (pier_x1 - 2, py_p + 1)], fill=pal[53], width=1)
    for by_b in (pier_y0 + 24, pier_y0 + 64, pier_y0 + 104, pier_y1 - 24):
        d.rectangle([pier_x0, by_b, pier_x0 + 7, by_b + 7], fill=pal[62], outline=pal[49])
        d.rectangle([pier_x1 - 7, by_b, pier_x1, by_b + 7], fill=pal[62], outline=pal[49])
    lock_rect(dl_bg, pier_x0, pier_y0, pier_x1 + 8, pier_y1 + 4, 4)
    d.rectangle([pier_x0 - 4, pier_y0 - 16, pier_x1 + 4, pier_y0], fill=pal[69], outline=pal[65], width=2)
    for sty in (pier_y0 - 12, pier_y0 - 6):
        d.line([(pier_x0 - 2, sty), (pier_x1 + 2, sty)], fill=pal[67], width=1)
    lock_rect(dl_bg, pier_x0 - 8, pier_y0 - 16, pier_x1 + 8, pier_y0, 5)

    # ==================================================================
    # 5. FOUR FACETED, CRAGGY 2.5D CLIFF SPIRES + RICH 2.5D WATCHTOWERS!
    # ==================================================================
    # Upgraded 8px-aligned reusable Marine Peak Watchtower Template (with eave shadow & ribbed curved roof!)
    wt_tmpl = Image.new("RGB", (96, 112), TRANS_KEY)
    wtd = ImageDraw.Draw(wt_tmpl)
    wcx, wyb = 40, 104
    whw, wwh, wsdx, wsdy = 22, 26, 12, 6
    wyt = wyb - wwh
    # Beveled stone summit pedestal with shaded 2:1 east return
    wtd.rectangle([wcx - whw - 4, wyb - 6, wcx + whw + 2, wyb + 4], fill=pal[133], outline=pal[129], width=2)
    wtd.polygon([(wcx + whw + 2, wyb + 4), (wcx + whw + wsdx + 2, wyb - wsdy + 4),
                 (wcx + whw + wsdx + 2, wyb - wsdy - 6), (wcx + whw + 2, wyb - 6)],
                fill=pal[131], outline=pal[129])
    # Vivid crimson timber watchtower gallery + deep shaded 2:1 right face
    wtd.rectangle([wcx - whw, wyt, wcx + whw, wyb - 5], fill=pal[138], outline=pal[129], width=2)
    wtd.polygon([(wcx + whw, wyb - 5), (wcx + whw + wsdx, wyb - wsdy - 5),
                 (wcx + whw + wsdx, wyt - wsdy), (wcx + whw, wyt)],
                fill=pal[139], outline=pal[129])
    # Dark eave cast shadow across upper gallery + observation windows + crimson railing spindles
    wtd.rectangle([wcx - whw + 2, wyt + 1, wcx + whw - 2, wyt + 6], fill=pal[139])
    wtd.rectangle([wcx - whw + 4, wyt + 6, wcx + whw - 4, wyt + 13], fill=pal[135], outline=pal[129])
    for px_g in range(wcx - whw + 6, wcx + whw - 2, 7):
        wtd.line([(px_g, wyt + 13), (px_g, wyb - 6)], fill=pal[129], width=1)
    # Curved upturned dark-slate Japanese tiled watchtower roof with sunlit tile ribs & golden ridge
    wry = wyt - 18
    wtd.polygon([(wcx - whw - 10, wyt + 1), (wcx - whw - 4, wyt + 5), (wcx + whw + 4, wyt + 5),
                 (wcx + whw + 8, wyt + 1), (wcx + whw // 2 + 2, wry), (wcx - whw // 2, wry)],
                fill=pal[136], outline=pal[129])
    for ri_w in range(-14, 16, 7):
        wtd.line([(wcx + ri_w // 2, wry + 2), (wcx + ri_w, wyt + 3)], fill=pal[135], width=1)
    wtd.polygon([(wcx + whw + 4, wyt + 5), (wcx + whw + 8, wyt + 1),
                 (wcx + whw + wsdx + 8, wyt - wsdy - 1), (wcx + whw // 2 + 2, wry)],
                fill=pal[135], outline=pal[129])
    wtd.line([(wcx - whw - 8, wyt + 2), (wcx + whw + 6, wyt + 2)], fill=pal[137], width=2)
    wtd.line([(wcx - whw // 2 - 2, wry), (wcx + whw // 2 + 4, wry)], fill=pal[140], width=2)
    # Tall flagpole + billowing warm-ivory Marine Seagull Flag!
    fpx = wcx + 2
    wtd.line([(fpx, wry), (fpx, wry - 46)], fill=pal[129], width=2)
    wtd.polygon([(fpx + 1, wry - 44), (fpx + 22, wry - 41), (fpx + 42, wry - 43),
                 (fpx + 38, wry - 28), (fpx + 20, wry - 25), (fpx + 1, wry - 27)],
                fill=pal[134], outline=pal[129])
    wtd.line([(fpx + 2, wry - 28), (fpx + 36, wry - 29)], fill=pal[132], width=2)
    wtd.line([(fpx + 11, wry - 36), (fpx + 19, wry - 32), (fpx + 27, wry - 36)], fill=pal[136], width=2)

    def draw_faceted_crag_spire(poly, ridge_main, facets, bushes, tower_cx, tower_y, flip_flag=False):
        """Multi-faceted, jagged 2.5D craggy cliff spire (layered ridges, deep crevice shadows, sunlit left planes & ledge bushes!)."""
        xs = [x for x, _ in poly]
        ys = [y for _, y in poly]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        rx_top = ridge_main[0][0]
        # Base weathered rocky brown fill
        d.polygon(poly, fill=pal[36], outline=pal[33])
        # Primary left sunlit / right shaded split along jagged spine
        left_side = [q for q in poly if q[0] <= rx_top + 18]
        lit_poly = left_side + list(reversed(ridge_main))
        if len(lit_poly) >= 3:
            d.polygon(lit_poly, fill=pal[37])
        right_side = [q for q in poly if q[0] >= rx_top - 4]
        sh_poly = list(ridge_main) + list(reversed(right_side))
        if len(sh_poly) >= 3:
            d.polygon(sh_poly, fill=pal[35])

        # Draw 6+ interlocking sculpted 3D rocky facets & deep vertical ravines
        for f_poly, f_col, f_edge in facets:
            d.polygon(f_poly, fill=f_col)
            if f_edge:
                d.line(f_edge, fill=pal[33], width=2)

        # Layered craggy strata ledges & fractured rock shading (8x8 tile-periodic for lean BG tiles!)
        mw, mh = x1 - x0 + 1, y1 - y0 + 1
        cmask = Image.new("L", (mw, mh), 0)
        ImageDraw.Draw(cmask).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
        mpx = cmask.load()
        for yy in range(y0 + 4, y1 - 3):
            ym = yy & 7
            for xx in range(x0 + 2, x1 - 2):
                if not mpx[xx - x0, yy - y0]:
                    continue
                xm = xx & 7
                cur = bpx[xx, yy]
                if cur == pal[37]:
                    if ym == 0 and xm in (1, 2, 3, 4):
                        bpx[xx, yy] = pal[38]
                    elif (xm == 6 and ym in (1, 2, 3)) or (ym == 4 and xm in (5, 6, 7)):
                        bpx[xx, yy] = pal[36]
                elif cur == pal[38]:
                    if ym == 6 and xm in (2, 3, 4):
                        bpx[xx, yy] = pal[37]
                elif cur == pal[36]:
                    if ym == 0 and xm in (0, 1, 2):
                        bpx[xx, yy] = pal[37]
                    elif xm == 7 and ym in (3, 4, 5):
                        bpx[xx, yy] = pal[47]
                elif cur == pal[35]:
                    if (ym == 2 and xm in (3, 4, 5)) or (xm == 2 and ym in (2, 3, 4)):
                        bpx[xx, yy] = pal[34]
                    elif ym == 0 and xm in (0, 1):
                        bpx[xx, yy] = pal[39]
                elif cur == pal[34]:
                    if xm == 5 and ym in (1, 2):
                        bpx[xx, yy] = pal[33]
                elif cur == pal[40]:
                    if ym == 3 and xm in (4, 5, 6):
                        bpx[xx, yy] = pal[39]

        # Bold jagged main ridge crease & outer dark-ink cliff silhouette
        d.line(ridge_main, fill=pal[33], width=2)
        d.line(poly + [poly[0]], fill=pal[33], width=2)

        # Sculpted 2.5D cliffside emerald bush & grass tufts clinging naturally to rocky ledges!
        for bx_c, by_c, brx, bry in bushes:
            d.ellipse([bx_c - brx, by_c - bry + 2, bx_c + brx, by_c + bry + 3], fill=pal[34])
            d.ellipse([bx_c - brx, by_c - bry, bx_c + brx, by_c + bry], fill=pal[41], outline=pal[33])
            d.ellipse([bx_c - brx + 2, by_c - bry + 1, bx_c + brx - 3, by_c + bry - 2], fill=pal[42])
            d.ellipse([bx_c - brx + 4, by_c - bry + 1, bx_c, by_c], fill=pal[43])

        dl_bg.polygon(poly, fill=3)
        cd.polygon([(x, max(y, int(y0 + (y1 - y0) * 0.48))) for x, y in poly], fill=255)

        wt_use = wt_tmpl.transpose(Image.FLIP_LEFT_RIGHT) if flip_flag else wt_tmpl
        ox_w = ((int(tower_cx) - (56 if flip_flag else 40)) // 8) * 8
        oy_w = ((int(tower_y) - 104) // 8) * 8
        blit_8px_template(wt_use, fg_px, lf_px, ox_w, oy_w, 9)

    # Rear Flanking Craggy Spires (jagged broken rocky silhouettes matching images_(2).jpeg!)
    draw_faceted_crag_spire(
        [(364, 520), (376, 440), (396, 384), (404, 320), (424, 280), (436, 240), (476, 240),
         (488, 288), (508, 328), (520, 392), (544, 448), (552, 512)],
        [(456, 240), (444, 304), (464, 376), (448, 448), (460, 512)],
        [
            ([(436, 240), (456, 240), (444, 304), (404, 320), (424, 280)], pal[40], [(404, 320), (444, 304)]),
            ([(396, 384), (404, 320), (444, 304), (428, 392)], pal[38], [(428, 392), (444, 304)]),
            ([(428, 392), (444, 304), (464, 376), (448, 448)], pal[36], [(428, 392), (464, 376)]),
            ([(456, 240), (476, 240), (488, 288), (464, 376), (444, 304)], pal[34], [(464, 376), (488, 288)]),
            ([(464, 376), (508, 328), (520, 392), (492, 464), (448, 448)], pal[35], [(492, 464), (520, 392)]),
            ([(492, 464), (520, 392), (544, 448), (552, 512), (460, 512)], pal[34], None),
            ([(376, 440), (396, 384), (428, 392), (416, 488), (364, 520)], pal[37], [(416, 488), (428, 392)]),
        ],
        [(412, 322, 14, 6), (496, 390, 14, 6), (394, 448, 16, 7), (474, 456, 12, 5)],
        tower_cx=456, tower_y=248, flip_flag=False,
    )
    draw_faceted_crag_spire(
        [(984, 512), (992, 448), (1016, 392), (1028, 328), (1048, 288), (1060, 240), (1100, 240),
         (1112, 280), (1132, 320), (1140, 384), (1160, 440), (1172, 520)],
        [(1080, 240), (1072, 304), (1092, 376), (1076, 448), (1088, 512)],
        [
            ([(1060, 240), (1080, 240), (1072, 304), (1028, 328), (1048, 288)], pal[40], [(1028, 328), (1072, 304)]),
            ([(1016, 392), (1028, 328), (1072, 304), (1052, 392)], pal[38], [(1052, 392), (1072, 304)]),
            ([(1052, 392), (1072, 304), (1092, 376), (1076, 448)], pal[36], [(1052, 392), (1092, 376)]),
            ([(1080, 240), (1100, 240), (1112, 280), (1132, 320), (1092, 376), (1072, 304)], pal[34], [(1092, 376), (1112, 280)]),
            ([(1092, 376), (1132, 320), (1140, 384), (1120, 464), (1076, 448)], pal[35], [(1120, 464), (1140, 384)]),
            ([(1120, 464), (1140, 384), (1160, 440), (1172, 520), (1088, 512)], pal[34], None),
            ([(992, 448), (1016, 392), (1052, 392), (1040, 488), (984, 512)], pal[37], [(1040, 488), (1052, 392)]),
        ],
        [(1038, 328, 14, 6), (1118, 390, 14, 6), (1020, 450, 16, 7), (1098, 456, 12, 5)],
        tower_cx=1080, tower_y=248, flip_flag=True,
    )

    # ==================================================================
    # 6. MARINE HQ FORTRESS: WEATHERED MASONRY + BUTTRESSES + RIBBED 4-TIER PAGODA!
    # ==================================================================
    # 16x8 Tile-Periodic Weathered Limestone Ashlar Block Swatch (Bank 8 — warm ivory stone -> cool slate mortar!)
    hq_stone_tbl = []
    for ym in range(8):
        row = []
        for xm in range(16):
            if ym == 0:
                c = pal[131]       # cool slate horizontal mortar seam
            elif ym == 1:
                c = pal[134]       # sunlit warm ivory top stone lip
            elif (ym < 4 and xm == 0) or (ym >= 4 and xm == 8):
                c = pal[131]       # staggered vertical stone joint
            elif (ym < 4 and xm == 1) or (ym >= 4 and xm == 9):
                c = pal[134]       # sunlit left bevel on each stone block
            elif ym == 7:
                c = pal[132]       # subtle bottom stone bevel shade
            else:
                c = pal[133]       # warm ivory-limestone block face
            row.append(c)
        hq_stone_tbl.append(row)

    # Stepped Crenellated Flanking Fortress Wing Ramparts (Weathered Limestone Masonry + Shaded Side Returns!)
    for wx0, wx1, is_l in ((496, 592, True), (944, 1040, False)):
        # Fill rampart wall with weathered masonry blocks
        for yy in range(392, 528):
            ym = yy & 7
            rs = hq_stone_tbl[ym]
            for xx in range(wx0, wx1):
                c = rs[xx & 15]
                if not is_l and c == pal[133]:
                    c = pal[132]
                elif not is_l and c == pal[134]:
                    c = pal[133]
                bpx[xx, yy] = c
                lb_px[xx, yy] = 9
        d.rectangle([wx0, 392, wx1, 528], outline=pal[129], width=2)
        # Deep cast shadow directly under the overhanging top battlement cornice!
        d.rectangle([wx0 + 2, 394, wx1 - 2, 402], fill=pal[130])
        d.rectangle([wx0 + 2, 402, wx1 - 2, 405], fill=pal[131])
        # Grounded base ambient shadow along rampart foot
        d.rectangle([wx0 + 2, 522, wx1 - 2, 528], fill=pal[130])
        # Sunlit top stone battlement walkway + 2.5D merlons with shaded right sides!
        d.rectangle([wx0, 384, wx1, 394], fill=pal[134] if is_l else pal[133], outline=pal[129], width=2)
        for mx_m in range(wx0 + 8, wx1 - 8, 16):
            d.rectangle([mx_m, 376, mx_m + 9, 386], fill=pal[134] if is_l else pal[133], outline=pal[129])
            d.rectangle([mx_m + 7, 377, mx_m + 9, 385], fill=pal[131])
        # Recessed dark arrow embrasures with cool bevel reveals
        for sx_a in range(wx0 + 20, wx1 - 12, 28):
            for sy_a in (412, 466):
                d.rectangle([sx_a - 4, sy_a - 1, sx_a + 4, sy_a + 14], fill=pal[131])
                d.rectangle([sx_a - 3, sy_a, sx_a + 3, sy_a + 13], fill=pal[135], outline=pal[129])
        # Crimson Marine wing banner with cast shadow
        bx_w = (wx0 + wx1) // 2
        d.rectangle([bx_w - 4, 434, bx_w + 9, 461], fill=pal[130])
        d.rectangle([bx_w - 6, 432, bx_w + 6, 458], fill=pal[138], outline=pal[129])
        d.line([(bx_w, 436), (bx_w, 452)], fill=pal[140], width=2)
        lock_rect(dl_bg, wx0, 376, wx1, 532, 9)
    cd.rectangle([496, 360, 1040, 536], fill=255)

    # MAIN MASSIVE MARINE HQ '海軍' FORTRESS WALL (x=592..944, y=352..544) — WEATHERED MASONRY + 6 BUTTRESSES!
    hq_x0, hq_x1 = 592, 944
    hq_yt, hq_yb = 352, 544
    hq_sdx, hq_sdy = 28, 14
    hq_front = [(hq_x0 + 8, hq_yt), (hq_x1 - 8, hq_yt), (hq_x1, hq_yb), (hq_x0, hq_yb)]
    hq_side = [(hq_x1, hq_yb), (hq_x1 + hq_sdx, hq_yb - hq_sdy),
               (hq_x1 - 8 + hq_sdx, hq_yt - hq_sdy), (hq_x1 - 8, hq_yt)]
    hq_top = [(hq_x0 + 8, hq_yt), (hq_x0 + 8 + hq_sdx, hq_yt - hq_sdy),
              (hq_x1 - 8 + hq_sdx, hq_yt - hq_sdy), (hq_x1 - 8, hq_yt)]

    # 1) Fill battered front facade with weathered 16x8 warm-ivory limestone ashlar masonry!
    hq_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hq_mask).polygon(hq_front, fill=255)
    hqm_px = hq_mask.load()
    for yy in range(hq_yt, hq_yb + 1):
        ym = yy & 7
        rs = hq_stone_tbl[ym]
        ty_w = yy >> 3
        for xx in range(hq_x0, hq_x1 + 1):
            if hqm_px[xx, yy]:
                c = rs[xx & 15]
                # Subtle weathered block patina (periodic on 16px blocks -> minimal unique tiles!)
                if c == pal[133] and (((xx >> 4) * 3 + ty_w * 5) % 11) == 0:
                    c = pal[132]
                bpx[xx, yy] = c
                lb_px[xx, yy] = 9

    # 2) Beveled 2.5D Shaded Side-Wall Return in Cool Slate-Blue Shadow + Masonry Courses!
    d.polygon(hq_side, fill=pal[131], outline=pal[129])
    d.polygon([(hq_x1 + hq_sdx // 2, hq_yb - hq_sdy // 2), (hq_x1 + hq_sdx, hq_yb - hq_sdy),
               (hq_x1 - 8 + hq_sdx, hq_yt - hq_sdy), (hq_x1 - 4 + hq_sdx // 2, hq_yt - hq_sdy // 2)],
              fill=pal[130])
    for my_s in range(hq_yt + 16, hq_yb, 16):
        d.line([(hq_x1 - 2, my_s), (hq_x1 + hq_sdx - 4, my_s - hq_sdy)], fill=pal[129], width=1)
    d.polygon(hq_side, outline=pal[129])
    d.polygon(hq_top, fill=pal[134], outline=pal[129])
    d.line(hq_front + [hq_front[0]], fill=pal[129], width=2)
    d.line([(hq_x0 + 10, hq_yt + 2), (hq_x0 + 3, hq_yb - 2)], fill=pal[134], width=3)

    # 3) Deep Cast Shadow Band underneath Upper Battlements & Cornice Molding (y=352..386)!
    d.rectangle([hq_x0 + 8, hq_yt, hq_x1 - 8, hq_yt + 20], fill=pal[132], outline=pal[129], width=2)
    d.line([(hq_x0 + 10, hq_yt + 2), (hq_x1 - 10, hq_yt + 2)], fill=pal[134], width=2)
    # Recessed 2.5D Naval Cannon Embrasures with dark iron gun muzzles & deep shaded reveals!
    for bx_g in range(hq_x0 + 24, hq_x1 - 16, 24):
        d.rectangle([bx_g - 5, hq_yt + 4, bx_g + 5, hq_yt + 15], fill=pal[130], outline=pal[129])
        d.rectangle([bx_g - 4, hq_yt + 6, bx_g + 4, hq_yt + 14], fill=pal[135])
        d.ellipse([bx_g - 2, hq_yt + 8, bx_g + 2, hq_yt + 12], fill=pal[129])
    # Bold graded slate-blue cast shadow falling from overhanging parapet onto the stone wall below!
    d.rectangle([hq_x0 + 8, hq_yt + 20, hq_x1 - 8, hq_yt + 27], fill=pal[130])
    d.rectangle([hq_x0 + 8, hq_yt + 27, hq_x1 - 8, hq_yt + 31], fill=pal[131])

    # 4) Six Sculpted 2.5D Vertical Stone Buttress Columns framing '海', Seagull, and '軍' (8px-snapped!)
    # Gives strong vertical 3D relief & architectural depth across the massive Marine HQ facade!
    for bcx_f in (608, 704, 832, 928):
        # Cast shadow to the right of each vertical buttress
        d.rectangle([bcx_f + 8, hq_yt + 22, bcx_f + 14, hq_yb - 2], fill=pal[130])
        # Sunlit warm-ivory front face + cool slate-blue 2:1 shaded east return
        d.rectangle([bcx_f - 8, hq_yt + 20, bcx_f + 4, hq_yb], fill=pal[133], outline=pal[129], width=2)
        d.line([(bcx_f - 6, hq_yt + 22), (bcx_f - 6, hq_yb - 2)], fill=pal[134], width=2)
        d.rectangle([bcx_f + 4, hq_yt + 20, bcx_f + 9, hq_yb], fill=pal[131], outline=pal[129])
        # Sculpted stone belt-course caps at top, mid & base plinth of each buttress
        for cap_y in (hq_yt + 22, 464, hq_yb - 10):
            d.rectangle([bcx_f - 10, cap_y, bcx_f + 10, cap_y + 8], fill=pal[134], outline=pal[129])
            d.rectangle([bcx_f + 4, cap_y + 1, bcx_f + 9, cap_y + 7], fill=pal[130])

    # 5) Grounded Ambient Occlusion Shadow along bottom plinth of Marine HQ Fortress Wall!
    d.rectangle([hq_x0 + 2, hq_yb - 8, hq_x1 - 2, hq_yb], fill=pal[131])
    d.rectangle([hq_x0, hq_yb, hq_x1 + hq_sdx, hq_yb + 5], fill=pal[143])

    # Upper Crimson Gun-Battery Railing Gallery crowning the '海軍' wall (solid gallery on BG, corner turret peaks over ocean on FG!)
    d.rectangle([hq_x0 + 12, hq_yt - 16, hq_x1 - 12, hq_yt + 2], fill=pal[133], outline=pal[129], width=2)
    d.rectangle([hq_x0 + 12, hq_yt - 16, hq_x1 - 12, hq_yt - 8], fill=pal[138], outline=pal[129])
    for rx_r in range(hq_x0 + 16, hq_x1 - 12, 16):
        d.line([(rx_r, hq_yt - 16), (rx_r, hq_yt)], fill=pal[138], width=2)
    lock_rect(dl_bg, hq_x0 + 8, hq_yt - 16, hq_x1 - 8, hq_yt + 4, 9)
    for tcx_u in (hq_x0 + 12, hq_x1 - 12):
        dfg.rectangle([tcx_u - 12, hq_yt - 36, tcx_u + 12, hq_yt + 4], fill=pal[133], outline=pal[129], width=2)
        dfg.rectangle([tcx_u + 6, hq_yt - 35, tcx_u + 12, hq_yt + 3], fill=pal[131])
        dfg.rectangle([tcx_u - 10, hq_yt - 34, tcx_u + 10, hq_yt - 28], fill=pal[138])
        dfg.polygon([(tcx_u - 16, hq_yt - 36), (tcx_u + 16, hq_yt - 36), (tcx_u, hq_yt - 48)],
                    fill=pal[136], outline=pal[129])
        dfg.polygon([(tcx_u, hq_yt - 48), (tcx_u + 16, hq_yt - 36), (tcx_u + 4, hq_yt - 36)],
                    fill=pal[135], outline=pal[129])
        lock_rect(dl_fg, tcx_u - 16, hq_yt - 52, tcx_u + 16, hq_yt + 8, 9)

    # RAZOR-SHARP '海  [Marine Seagull]  軍' CALLIGRAPHY ON 100% LOSSLESS PRIORITY 1 FG!
    ink_k = pal[129]
    # 1) LEFT KANJI: '海' (x=626..688, y=392..472)
    dfg.rectangle([628, 400, 636, 410], fill=ink_k)
    dfg.rectangle([624, 424, 634, 434], fill=ink_k)
    dfg.line([(626, 468), (638, 446)], fill=ink_k, width=6)
    dfg.line([(654, 392), (644, 416)], fill=ink_k, width=6)
    dfg.rectangle([648, 404, 686, 410], fill=ink_k)
    dfg.rectangle([646, 420, 652, 458], fill=ink_k)
    dfg.rectangle([646, 420, 680, 426], fill=ink_k)
    dfg.rectangle([674, 420, 680, 470], fill=ink_k)
    dfg.rectangle([664, 464, 680, 470], fill=ink_k)
    dfg.rectangle([640, 436, 688, 442], fill=ink_k)
    dfg.rectangle([644, 452, 686, 458], fill=ink_k)
    dfg.rectangle([660, 424, 666, 454], fill=ink_k)
    # 2) CENTER MARINE SEAGULL EMBLEM (x=726..810, y=400..456)
    dfg.arc([726, 404, 770, 450], start=185, end=355, fill=ink_k, width=6)
    dfg.arc([766, 404, 810, 450], start=185, end=355, fill=ink_k, width=6)
    dfg.rectangle([765, 422, 771, 446], fill=ink_k)
    dfg.line([(756, 442), (768, 430), (780, 442)], fill=ink_k, width=5)
    # 3) RIGHT KANJI: '軍' (x=848..910, y=392..472)
    dfg.rectangle([848, 398, 910, 404], fill=ink_k)
    dfg.rectangle([848, 398, 854, 412], fill=ink_k)
    dfg.rectangle([904, 398, 910, 412], fill=ink_k)
    dfg.rectangle([856, 414, 902, 420], fill=ink_k)
    dfg.rectangle([856, 426, 902, 450], outline=ink_k, width=5)
    dfg.rectangle([856, 436, 902, 441], fill=ink_k)
    dfg.rectangle([848, 458, 910, 464], fill=ink_k)
    dfg.rectangle([876, 402, 882, 472], fill=ink_k)
    lock_rect(dl_fg, 616, 384, 920, 480, 9)

    # GRAND CENTRAL ARCHED MARINE HQ MAIN GATE WITH DEEP RECESSED ARCH SHADOW (Phase 1B Doorway at cx=768, y=544!)
    d.rectangle([730, 484, 812, 544], fill=pal[130])
    d.rectangle([728, 484, 807, 544], fill=pal[133], outline=pal[129], width=2)
    d.line([(730, 486), (805, 486)], fill=pal[134], width=2)
    d.rectangle([799, 486, 807, 544], fill=pal[131])
    d.rectangle([742, 502, 793, 544], fill=pal[130], outline=pal[129], width=2)
    d.chord([742, 490, 793, 524], start=180, end=360, fill=pal[129], outline=pal[129], width=2)
    d.rectangle([746, 508, 789, 544], fill=pal[135], outline=pal[129], width=2)
    d.chord([746, 496, 789, 524], start=180, end=360, fill=pal[129])
    d.line([(768, 502), (768, 544)], fill=pal[129], width=2)
    for dy_g in (518, 532):
        d.line([(748, dy_g), (787, dy_g)], fill=pal[136], width=1)
    d.rectangle([750, 476, 785, 486], fill=pal[138], outline=pal[129], width=2)
    d.rectangle([756, 479, 779, 483], fill=pal[140])
    lock_rect(dl_bg, hq_x0, hq_yt - hq_sdy, hq_x1 + hq_sdx + 4, hq_yb + 8, 9)

    # Grand White-Stone Ceremonial Stairway with Shaded Side Wall & Grounded Cast Shadow (y=544..632)
    d.polygon([(807, 632), (831, 624), (831, 548), (807, 548)], fill=pal[143])
    d.rectangle([728, 544, 807, 632], fill=pal[133], outline=pal[129], width=2)
    d.polygon([(807, 632), (823, 624), (823, 544), (807, 544)], fill=pal[131], outline=pal[129])
    for sty_h in range(552, 628, 8):
        d.line([(734, sty_h), (801, sty_h)], fill=pal[130], width=2)
        d.line([(734, sty_h + 2), (801, sty_h + 2)], fill=pal[134], width=1)
    d.rectangle([728, 544, 735, 632], fill=pal[134], outline=pal[129])
    d.rectangle([800, 544, 807, 632], fill=pal[132], outline=pal[129])
    d.rectangle([728, 632, 815, 636], fill=pal[143])
    lock_rect(dl_bg, 728, 544, 832, 640, 9)

    # 8px-SNAPPED 4-TIER CURVED-EAVE JAPANESE CASTLE PAGODA ON PRIORITY 1 FG (UNIFIED sdx=16 -> 100% LOSSLESS!)
    def draw_curved_pagoda_roof_fg(cx_r, y_eave, hw, rh, sdx=16):
        y_eave = (int(y_eave) // 8) * 8
        rh = max(16, (int(rh) // 8) * 8)
        sdy = sdx // 2
        ry = y_eave - rh
        rw = max(16, (int(hw * 0.56) // 8) * 8)
        fl_tip = (cx_r - hw - 16, y_eave - 6)
        fl_mid = (cx_r - hw - 2,  y_eave + 4)
        fl_in  = (cx_r - hw + 8,  y_eave + 6)
        fr_in  = (cx_r + hw - 8,  y_eave + 6)
        fr_mid = (cx_r + hw + 2,  y_eave + 4)
        fr_tip = (cx_r + hw + 14, y_eave - 6)
        br_tip = (cx_r + hw + sdx + 10, y_eave - sdy - 8)
        rl = (cx_r - rw, ry)
        rr = (cx_r + rw, ry)
        dfg.polygon([fl_mid, fl_in, fr_in, fr_mid,
                     (fr_mid[0], fr_mid[1] + 6), (fl_mid[0], fl_mid[1] + 6)], fill=pal[129])
        front_poly = [fl_tip, fl_mid, fl_in, fr_in, fr_mid, fr_tip, rr, rl]
        dfg.polygon(front_poly, fill=pal[136], outline=pal[129])
        x_min_r = cx_r - hw - 16
        x_max_r = cx_r + hw + 14
        rmask = Image.new("L", (x_max_r - x_min_r + 1, y_eave - ry + 10), 0)
        ImageDraw.Draw(rmask).polygon([(x - x_min_r, y - ry) for x, y in front_poly], fill=255)
        rm_px = rmask.load()
        for yy_r in range(ry + 2, y_eave + 5):
            ym_r = yy_r & 7
            for xx_r in range(x_min_r + 2, x_max_r - 2):
                if rm_px[xx_r - x_min_r, yy_r - ry]:
                    xm_r = xx_r & 7
                    if xm_r == 0:
                        fg_px[xx_r, yy_r] = pal[135]
                    elif xm_r == 1:
                        fg_px[xx_r, yy_r] = pal[137]
                    elif ym_r == 7:
                        fg_px[xx_r, yy_r] = pal[135]
        dfg.polygon([fr_in, fr_mid, fr_tip, br_tip, rr], fill=pal[135], outline=pal[129])
        dfg.line([fl_tip, fl_mid, fl_in, fr_in, fr_mid, fr_tip], fill=pal[137], width=2)
        dfg.line([rl, fl_tip], fill=pal[137], width=2)
        dfg.line([rr, fr_in], fill=pal[137], width=2)
        dfg.line([rr, br_tip], fill=pal[136], width=2)
        dfg.line([(rl[0] - 4, ry - 1), (rr[0] + 4, ry - 1)], fill=pal[129], width=5)
        dfg.line([(rl[0] - 3, ry - 1), (rr[0] + 3, ry - 1)], fill=pal[134], width=2)
        dfg.rectangle([rl[0] - 6, ry - 7, rl[0] - 1, ry], fill=pal[140], outline=pal[129])
        dfg.rectangle([rr[0] + 1, ry - 7, rr[0] + 6, ry], fill=pal[140], outline=pal[129])
        lock_rect(dl_fg, cx_r - hw - 16, ry - 8, cx_r + hw + sdx + 12, y_eave + 14, 9)

    # All 4 pagoda stories share exact 8px height (24px) & exact sdx=16 for massive tile sharing!
    pagoda_tiers = [
        (112, 24, 24, 16),  # Tier 1: broad base keep
        (88,  24, 24, 16),  # Tier 2: mid keep
        (64,  24, 16, 16),  # Tier 3: upper keep
        (40,  24, 16, 16),  # Tier 4: summit tenshu
    ]
    cur_py = 336
    for idx_t, (phw, pwh, prh, psdx) in enumerate(pagoda_tiers):
        psdy = psdx // 2
        py_top = cur_py - pwh
        dfg.rectangle([CX - phw, py_top, CX + phw, cur_py], fill=pal[133], outline=pal[129], width=2)
        dfg.polygon([(CX + phw, cur_py), (CX + phw + psdx, cur_py - psdy),
                     (CX + phw + psdx, py_top - psdy), (CX + phw, py_top)],
                    fill=pal[131], outline=pal[129])
        dfg.rectangle([CX - phw + 2, py_top + 1, CX + phw - 2, py_top + 6], fill=pal[130])
        dfg.rectangle([CX - phw - 2, cur_py - 8, CX + phw + 2, cur_py - 1], fill=pal[138], outline=pal[129])
        dfg.polygon([(CX + phw + 2, cur_py - 1), (CX + phw + psdx + 1, cur_py - psdy - 1),
                     (CX + phw + psdx + 1, cur_py - psdy - 8), (CX + phw + 2, cur_py - 8)],
                    fill=pal[139], outline=pal[129])
        for px_c in range(CX - phw + 8, CX + phw - 4, 16):
            dfg.line([(px_c, py_top + 2), (px_c, cur_py - 8)], fill=pal[138], width=2)
            dfg.rectangle([px_c + 4, py_top + 6, px_c + 10, cur_py - 10], fill=pal[135], outline=pal[129])
        if idx_t >= 1:
            dfg.rectangle([CX - 14, py_top + 5, CX + 14, cur_py - 8], fill=pal[140], outline=pal[129], width=2)
            dfg.rectangle([CX - 8, py_top + 7, CX + 8, cur_py - 10], fill=pal[135])
        lock_rect(dl_fg, CX - phw - 4, py_top - psdy - 4, CX + phw + psdx + 6, cur_py + 4, 9)
        draw_curved_pagoda_roof_fg(CX, py_top, phw + 8, prh, sdx=psdx)
        cur_py = py_top - prh
    dfg.rectangle([CX - 3, cur_py - 18, CX + 3, cur_py + 2], fill=pal[140], outline=pal[129])
    dfg.ellipse([CX - 6, cur_py - 22, CX + 6, cur_py - 12], fill=pal[140], outline=pal[129])
    lock_rect(dl_fg, CX - 12, cur_py - 26, CX + 12, cur_py + 4, 9)

    # ==================================================================
    # 7. FOUR CYLINDRICAL STONE BASTIONS WITH CURVED BRICKWORK & SHADOWED RIM DEPTH!
    # ==================================================================
    def _make_bastion_template(rx=36, h_cyl=56):
        tw, th = 104, 104
        bim = Image.new("RGB", (tw, th), TRANS_KEY)
        bd = ImageDraw.Draw(bim)
        bcx, byb = 48, 80
        ry = max(14, int(rx * 0.46))
        byt = byb - h_cyl
        # Grounded cool slate-blue cast & ambient shadow hugging bastion base!
        bd.ellipse([bcx - rx + 6, byb - ry + 4, bcx + rx + 18, byb + ry + 8], fill=pal[143])
        bd.ellipse([bcx - rx - 2, byb - ry + 2, bcx + rx + 6, byb + ry + 4], fill=pal[130])
        # Smooth 12-facet cylindrical barrel shading (warm ivory left -> cool slate-blue deep east shadow!)
        n_f = 12
        for fi in range(n_f):
            a0 = 180.0 - fi * (180.0 / n_f)
            a1 = 180.0 - (fi + 1) * (180.0 / n_f)
            p0t = ring_pt(bcx, byt, rx, ry, a0)
            p1t = ring_pt(bcx, byt, rx, ry, a1)
            p1b = (p1t[0], p1t[1] + h_cyl)
            p0b = (p0t[0], p0t[1] + h_cyl)
            if fi < 2:
                c_sh = pal[134]
            elif fi < 5:
                c_sh = pal[133]
            elif fi < 8:
                c_sh = pal[132]
            elif fi < 10:
                c_sh = pal[131]
            else:
                c_sh = pal[130]
            bd.polygon([p0t, p1t, p1b, p0b], fill=c_sh)
            bd.line([p0b, p1b], fill=pal[129], width=2)
        bd.line([(bcx - rx, byt), (bcx - rx, byb)], fill=pal[129], width=2)
        bd.line([(bcx + rx, byt), (bcx + rx, byb)], fill=pal[129], width=2)
        # Curved stone-brick horizontal masonry courses + staggered vertical mortar joints wrapping the cylinder!
        for c_idx, c_y in enumerate(range(byt + 12, byb - 4, 10)):
            bd.arc([bcx - rx, c_y - ry, bcx + rx, c_y + ry], start=4, end=176, fill=pal[131], width=1)
            bd.arc([bcx - rx + 2, c_y + 1 - ry, bcx + rx - 2, c_y + 1 + ry], start=110, end=172, fill=pal[134], width=1)
            for j_deg in range(20 + (c_idx % 2) * 18, 165, 36):
                jp0 = ring_pt(bcx, c_y, rx, ry, j_deg)
                jp1 = (jp0[0], min(byb + ry - 2, jp0[1] + 9))
                bd.line([jp0, jp1], fill=pal[130], width=1)
        # Protruding corbelled stone parapet lip casting a deep slate shadow onto the cylinder below!
        bd.arc([bcx - rx, byt + 5 - ry, bcx + rx, byt + 5 + ry], start=4, end=176, fill=pal[130], width=4)
        bd.ellipse([bcx - rx - 3, byt - ry - 2, bcx + rx + 3, byt + ry + 2], fill=pal[134], outline=pal[129], width=2)
        bd.arc([bcx - rx - 3, byt - ry - 2, bcx + rx + 3, byt + ry + 2], start=0, end=85, fill=pal[131], width=3)
        # Deep shadowed recessed circular gun-deck well with visible concave inner stone wall!
        irx, iry = int(rx * 0.56), int(ry * 0.56)
        bd.ellipse([bcx - irx, byt - iry, bcx + irx, byt + iry], fill=pal[130], outline=pal[129], width=2)
        bd.chord([bcx - irx + 2, byt - iry + 3, bcx + irx - 2, byt + iry + 2], start=0, end=180, fill=pal[135])
        bd.arc([bcx - irx + 1, byt - iry + 1, bcx + irx - 1, byt + iry - 1], start=210, end=330, fill=pal[133], width=2)
        return bim, bcx, byb, ry

    bast_upper, bu_cx, bu_yb, bu_ry = _make_bastion_template(rx=32, h_cyl=52)
    bast_lower, bl_cx, bl_yb, bl_ry = _make_bastion_template(rx=36, h_cyl=56)

    for bx_u, by_u in ((488, 592), (1048, 592)):
        blit_8px_template(bast_upper, bpx, lb_px, bx_u - bu_cx, by_u - bu_yb, 9)
        cd.ellipse([bx_u - 32, by_u - bu_ry - 6, bx_u + 32, by_u + bu_ry + 2], fill=255)
    for bx_l, by_l in ((568, 672), (968, 672)):
        blit_8px_template(bast_lower, bpx, lb_px, bx_l - bl_cx, by_l - bl_yb, 9)
        cd.ellipse([bx_l - 36, by_l - bl_ry - 6, bx_l + 36, by_l + bl_ry + 2], fill=255)

    # ==================================================================
    # 8. TRUE 2.5D SWORD OF MANA x FFTA TOWN BUILDINGS (26 RICHLY DETAILED HOUSES!)
    # ==================================================================
    def _make_mana_town_templates(w, wall_h, roof_h, roof_col, roof_style, doorway, chimney=True):
        """True 2.5D Sword of Mana x FFTA town building templates:
        - Warm ivory plaster walls + weathered stone foundation plinth + exposed dark timber beams
        - Shaded cool slate-blue 2:1 right-side wall with side windows & cast shadow on cobblestones
        - Shuttered paned windows, recessed arched/timber doorway + stone entry step
        - Textured shingle/terracotta overhanging roof with eave cast shadows & chimney on Priority 1 FG!
        """
        tw, th = 104, 88
        w_im = Image.new("RGB", (tw, th), TRANS_KEY)
        r_im = Image.new("RGB", (tw, th), TRANS_KEY)
        wd = ImageDraw.Draw(w_im)
        rd = ImageDraw.Draw(r_im)
        hcx, hyb = 40, 76
        hw = max(16, (int(w) // 16) * 8)
        wh = max(24, (int(wall_h) // 4) * 4)
        sdx = max(12, min(18, ((hw // 2) // 2) * 2))
        sdy = sdx // 2
        yt = hyb - wh

        # 1) Grounded Cool Slate-Blue Cast Shadow & Ambient Occlusion onto Cobblestones!
        wd.polygon([(hcx - hw + 6, hyb + 5), (hcx + hw + sdx + 10, hyb - sdy + 5),
                    (hcx + hw + sdx + 10, hyb - sdy - 3), (hcx + hw, hyb - 3)], fill=pal[127])
        wd.line([(hcx - hw, hyb + 2), (hcx + hw + 2, hyb + 2)], fill=pal[127], width=3)

        # 2) Weathered Stone Foundation Plinth (front + 2:1 shaded east face)
        wd.rectangle([hcx - hw - 1, hyb - 6, hcx + hw + 1, hyb + 1], fill=pal[115], outline=pal[113], width=2)
        wd.polygon([(hcx + hw + 1, hyb + 1), (hcx + hw + sdx + 1, hyb - sdy + 1),
                    (hcx + hw + sdx + 1, hyb - sdy - 6), (hcx + hw + 1, hyb - 6)],
                   fill=pal[114], outline=pal[113])

        # 3) Warm Sunlit Ivory Plaster Front Wall + Cool Slate-Blue 2:1 Shaded East Wall!
        wd.rectangle([hcx - hw, yt, hcx + hw, hyb - 5], fill=pal[116], outline=pal[113], width=2)
        wd.line([(hcx - hw + 2, yt + 4), (hcx - hw + 2, hyb - 7)], fill=pal[117], width=2)
        wd.polygon([(hcx + hw, hyb - 5), (hcx + hw + sdx, hyb - sdy - 5),
                    (hcx + hw + sdx, yt - sdy), (hcx + hw, yt)],
                   fill=pal[114], outline=pal[113])

        # 4) Deep Overhanging Eave Cast Shadow across top of front & east walls!
        wd.rectangle([hcx - hw + 2, yt + 1, hcx + hw - 2, yt + 5], fill=pal[114])
        wd.polygon([(hcx + hw + 1, yt + 5), (hcx + hw + sdx - 1, yt - sdy + 5),
                    (hcx + hw + sdx - 1, yt - sdy + 1), (hcx + hw + 1, yt + 1)], fill=pal[127])

        # 5) Exposed Half-Timber Corner Posts & Horizontal Story Beam!
        mid_y = yt + wh // 2
        wd.line([(hcx - hw + 2, mid_y), (hcx + hw - 2, mid_y)], fill=pal[124], width=2)
        wd.line([(hcx + hw + 1, mid_y), (hcx + hw + sdx - 1, mid_y - sdy)], fill=pal[121], width=2)
        for tx_p in (hcx - hw + 3, hcx + hw - 3):
            wd.line([(tx_p, yt + 2), (tx_p, hyb - 6)], fill=pal[124], width=2)

        # 6) Recessed Timber Doorway + Warm Awning + Stone Step (Phase 1B Enterable Buildings!)
        if doorway:
            dw = max(7, min(10, hw // 3))
            dh = max(13, int(wh * 0.54))
            wd.rectangle([hcx - dw - 2, hyb - dh - 2, hcx + dw + 2, hyb - 2], fill=pal[124], outline=pal[113])
            wd.rectangle([hcx - dw, hyb - dh, hcx + dw, hyb - 2], fill=pal[125], outline=pal[113])
            # Striped red/gold shop/barracks awning over door + stone threshold step!
            wd.rectangle([hcx - dw - 3, hyb - dh - 5, hcx + dw + 3, hyb - dh - 1], fill=pal[119], outline=pal[113])
            wd.line([(hcx - dw - 1, hyb - dh - 3), (hcx + dw + 1, hyb - dh - 3)], fill=pal[126], width=1)
            wd.rectangle([hcx - dw - 2, hyb - 2, hcx + dw + 2, hyb + 2], fill=pal[117], outline=pal[113])

        # 7) Shuttered Windows (dark timber shutters flanking warm sunlit/lit panes + stone sill!)
        win_ys = [yt + max(9, wh // 3)]
        if hw >= 24:
            for wx_f in (-0.56, 0.56):
                wx_c = int(hcx + hw * wx_f)
                wy_c = win_ys[0]
                # Flanking timber shutters
                wd.rectangle([wx_c - 6, wy_c - 4, wx_c - 4, wy_c + 4], fill=pal[124])
                wd.rectangle([wx_c + 4, wy_c - 4, wx_c + 6, wy_c + 4], fill=pal[124])
                # Window frame & warm glowing cross-paned glass + sill
                wd.rectangle([wx_c - 4, wy_c - 4, wx_c + 4, wy_c + 4], fill=pal[125], outline=pal[113])
                wd.rectangle([wx_c - 3, wy_c - 3, wx_c + 2, wy_c + 2], fill=pal[126])
                wd.line([(wx_c, wy_c - 3), (wx_c, wy_c + 3)], fill=pal[113], width=1)
                wd.line([(wx_c - 3, wy_c), (wx_c + 3, wy_c)], fill=pal[113], width=1)
                wd.line([(wx_c - 5, wy_c + 5), (wx_c + 5, wy_c + 5)], fill=pal[117], width=1)
        else:
            wy_c = win_ys[0]
            wd.rectangle([hcx - 6, wy_c - 4, hcx - 4, wy_c + 4], fill=pal[124])
            wd.rectangle([hcx + 4, wy_c - 4, hcx + 6, wy_c + 4], fill=pal[124])
            wd.rectangle([hcx - 4, wy_c - 4, hcx + 4, wy_c + 4], fill=pal[126], outline=pal[113])
            wd.line([(hcx, wy_c - 3), (hcx, wy_c + 3)], fill=pal[113], width=1)
        # Side-wall 2:1 shaded window on the east wall!
        swx = hcx + hw + sdx // 2
        swy = yt + wh // 3 - sdy // 2
        wd.polygon([(swx - 3, swy - 3), (swx + 3, swy - 5), (swx + 3, swy + 2), (swx - 3, swy + 4)],
                   fill=pal[125], outline=pal[113])

        # 8) TEXTURED SHINGLE / TERRACOTTA OVERHANGING 2.5D ROOF ON PRIORITY 1 FG!
        if roof_col == "red":
            r_md, r_dk, r_hi = pal[119], pal[118], pal[120]
        elif roof_col == "slate":
            r_md, r_dk, r_hi = pal[122], pal[121], pal[117]
        else:
            r_md, r_dk, r_hi = pal[123], pal[118], pal[126]
        ry = yt - roof_h
        r_px = r_im.load()
        if roof_style == "gable":
            front_r = [(hcx - hw - 5, yt + 3), (hcx + hw + 5, yt + 3), (hcx, ry)]
            side_r  = [(hcx, ry), (hcx + hw + 5, yt + 3), (hcx + hw + sdx + 5, yt - sdy + 1), (hcx + sdx, ry - sdy)]
            rd.polygon(front_r, fill=r_md, outline=pal[113])
            # Textured shingle courses across gable front!
            for sy_r in range(ry + 5, yt + 2, 5):
                frac = (sy_r - ry) / float(max(1, yt + 3 - ry))
                lx_g = int(hcx - (hw + 4) * frac) + 2
                rx_g = int(hcx + (hw + 4) * frac) - 2
                if rx_g > lx_g:
                    rd.line([(lx_g, sy_r), (rx_g, sy_r)], fill=r_dk, width=1)
                    for sx_t in range(lx_g + (sy_r % 6), rx_g, 6):
                        r_px[sx_t, max(0, sy_r - 2)] = r_hi
            rd.polygon(side_r, fill=r_dk, outline=pal[113])
            # Shingle ribs on shaded 2:1 east slope
            for t_s in (0.33, 0.66):
                p0 = (int(hcx + sdx * t_s), int(ry - sdy * t_s))
                p1 = (int(hcx + hw + 4 + sdx * t_s), int(yt + 2 - sdy * t_s))
                rd.line([p0, p1], fill=pal[113], width=1)
            rd.line([(hcx - hw - 5, yt + 3), (hcx + hw + 5, yt + 3)], fill=pal[113], width=2)
            rd.line([(hcx, ry), (hcx + sdx, ry - sdy)], fill=r_hi, width=2)
        else:
            rw = max(10, hw // 2)
            front_r = [(hcx - hw - 5, yt + 3), (hcx + hw + 5, yt + 3), (hcx + rw, ry), (hcx - rw, ry)]
            side_r  = [(hcx + hw + 5, yt + 3), (hcx + hw + sdx + 5, yt - sdy + 1),
                       (hcx + rw + sdx, ry - sdy), (hcx + rw, ry)]
            rd.polygon(front_r, fill=r_md, outline=pal[113])
            # Scalloped horizontal shingle tile rows + warm sunlit shingle highlights!
            for sy_r in range(ry + 4, yt + 2, 4):
                frac = (sy_r - ry) / float(max(1, yt + 3 - ry))
                lx_h = int((hcx - rw) + (-hw - 5 + rw) * frac) + 2
                rx_h = int((hcx + rw) + (hw + 5 - rw) * frac) - 2
                if rx_h > lx_h:
                    rd.line([(lx_h, sy_r), (rx_h, sy_r)], fill=r_dk, width=1)
                    for sx_t in range(lx_h + ((sy_r // 4) % 2) * 3, rx_h, 6):
                        r_px[sx_t, max(0, sy_r - 2)] = r_hi
            rd.polygon(side_r, fill=r_dk, outline=pal[113])
            rd.line([(hcx - hw - 5, yt + 3), (hcx + hw + 5, yt + 3)], fill=pal[113], width=2)
            rd.line([(hcx - rw, ry), (hcx + rw, ry)], fill=r_hi, width=2)
            rd.line([(hcx + rw, ry), (hcx + hw + 5, yt + 3)], fill=r_hi, width=1)
        # Optional brick/stone chimney rising from roof slope!
        if chimney:
            ch_x = hcx - max(6, hw // 3)
            rd.rectangle([ch_x - 3, ry - 7, ch_x + 3, ry + 2], fill=pal[116], outline=pal[113])
            rd.rectangle([ch_x + 1, ry - 6, ch_x + 3, ry + 1], fill=pal[114])
            rd.rectangle([ch_x - 4, ry - 8, ch_x + 4, ry - 6], fill=pal[118], outline=pal[113])
        return w_im, r_im, hw, wh, sdx

    town_tmpls = {
        "barracks_red":   _make_mana_town_templates(64, 32, 18, "red",   "hip",   True,  chimney=True),
        "garrison_slate": _make_mana_town_templates(64, 32, 18, "slate", "hip",   True,  chimney=True),
        "shop_ochre":     _make_mana_town_templates(48, 28, 16, "ochre", "gable", True,  chimney=False),
        "house_red":      _make_mana_town_templates(48, 28, 16, "red",   "gable", False, chimney=True),
        "house_slate":    _make_mana_town_templates(48, 28, 16, "slate", "hip",   False, chimney=False),
    }

    # Exact same 26 Marineford Town Placements (preserving exact layout & walkable alleys!)
    town_placements = [
        (560, 560, "house_red"),      (648, 584, "barracks_red"),
        (888, 584, "garrison_slate"), (976, 560, "house_slate"),
        (560, 608, "shop_ochre"),     (976, 608, "house_red"),
        (456, 632, "house_red"),      (648, 648, "house_slate"),
        (448, 696, "barracks_red"),   (504, 736, "shop_ochre"),
        (632, 728, "barracks_red"),   (392, 744, "house_slate"),
        (448, 792, "house_red"),      (568, 736, "house_slate"),
        (488, 648, "house_red"),
        (1080, 632, "house_slate"),   (888, 648, "house_red"),
        (1088, 696, "garrison_slate"),(1032, 736, "house_slate"),
        (904, 728, "shop_ochre"),     (1144, 744, "house_red"),
        (1088, 792, "garrison_slate"),(968, 736, "house_red"),
        (1048, 648, "shop_ochre"),
        (400, 824, "shop_ochre"),     (1136, 824, "house_red"),
    ]
    for hcx, hyb, tkey in sorted(town_placements, key=lambda q: q[1]):
        w_im, r_im, hw, wh, sdx = town_tmpls[tkey]
        ox_h = ((int(hcx) - 40) // 8) * 8
        oy_h = ((int(hyb) - 76) // 8) * 8
        blit_8px_template(w_im, bpx, lb_px, ox_h, oy_h, 8)
        blit_8px_template(r_im, fg_px, lf_px, ox_h, oy_h, 8)
        cd.rectangle([ox_h + 40 - hw - 2, oy_h + 76 - wh // 2, ox_h + 40 + hw + sdx, oy_h + 76 + 2], fill=255)

    # Foreground Flanking Craggy Spires (jagged faceted rocky cliffs + clinging cliffside bushes!)
    draw_faceted_crag_spire(
        [(284, 712), (288, 632), (304, 560), (312, 488), (328, 444), (336, 408), (376, 408),
         (392, 464), (412, 520), (428, 592), (440, 688), (368, 728)],
        [(356, 408), (344, 488), (364, 568), (348, 648), (360, 722)],
        [
            ([(336, 408), (356, 408), (344, 488), (312, 488), (328, 444)], pal[40], [(312, 488), (344, 488)]),
            ([(304, 560), (312, 488), (344, 488), (332, 576)], pal[38], [(332, 576), (344, 488)]),
            ([(332, 576), (344, 488), (364, 568), (348, 648)], pal[36], [(332, 576), (364, 568)]),
            ([(356, 408), (376, 408), (392, 464), (364, 568), (344, 488)], pal[34], [(364, 568), (392, 464)]),
            ([(364, 568), (392, 464), (412, 520), (404, 624), (348, 648)], pal[35], [(404, 624), (412, 520)]),
            ([(404, 624), (412, 520), (428, 592), (440, 688), (360, 722), (348, 648)], pal[34], None),
            ([(288, 632), (304, 560), (332, 576), (320, 688), (284, 712)], pal[37], [(320, 688), (332, 576)]),
        ],
        [(318, 492, 14, 6), (392, 568, 16, 7), (312, 628, 18, 7), (374, 668, 14, 6)],
        tower_cx=356, tower_y=416, flip_flag=False,
    )
    draw_faceted_crag_spire(
        [(1096, 688), (1108, 592), (1124, 520), (1144, 464), (1160, 408), (1200, 408),
         (1208, 444), (1224, 488), (1232, 560), (1248, 632), (1252, 712), (1168, 728)],
        [(1180, 408), (1172, 488), (1192, 568), (1176, 648), (1188, 722)],
        [
            ([(1160, 408), (1180, 408), (1172, 488), (1144, 464)], pal[40], [(1144, 464), (1172, 488)]),
            ([(1124, 520), (1144, 464), (1172, 488), (1156, 576)], pal[38], [(1156, 576), (1172, 488)]),
            ([(1156, 576), (1172, 488), (1192, 568), (1176, 648)], pal[36], [(1156, 576), (1192, 568)]),
            ([(1180, 408), (1200, 408), (1208, 444), (1224, 488), (1192, 568), (1172, 488)], pal[34], [(1192, 568), (1224, 488)]),
            ([(1192, 568), (1224, 488), (1232, 560), (1216, 636), (1176, 648)], pal[35], [(1216, 636), (1232, 560)]),
            ([(1216, 636), (1232, 560), (1248, 632), (1252, 712), (1188, 722), (1176, 648)], pal[34], None),
            ([(1108, 592), (1124, 520), (1156, 576), (1144, 680), (1096, 688)], pal[37], [(1144, 680), (1156, 576)]),
        ],
        [(1158, 496, 13, 6), (1216, 568, 16, 7), (1146, 628, 16, 7), (1202, 668, 14, 6)],
        tower_cx=1180, tower_y=416, flip_flag=True,
    )

    # ==================================================================
    # 9. RAISED EXECUTION SCAFFOLD PLATFORM WITH WEATHERED STONE & AMBIENT SHADOWS!
    # ==================================================================
    sc_cx, sc_yb = CX, 736
    sc_hw, sc_wh = 56, 36
    sc_sdx, sc_sdy = 16, 8
    sc_yt = sc_yb - sc_wh
    # Grounded cool slate-blue cast & ambient shadow onto Oris Plaza flagstones!
    d.polygon([(sc_cx - sc_hw + 6, sc_yb + 8), (sc_cx + sc_hw + sc_sdx + 12, sc_yb - sc_sdy + 8),
               (sc_cx + sc_hw + sc_sdx + 12, sc_yb - sc_sdy - 4), (sc_cx + sc_hw, sc_yb - 4)], fill=pal[143])
    d.rectangle([sc_cx - sc_hw - 6, sc_yb, sc_cx + sc_hw + 8, sc_yb + 5], fill=pal[143])
    # Weathered warm-ivory limestone fortress base + shaded 2:1 right face + sunlit deck!
    d.rectangle([sc_cx - sc_hw, sc_yt, sc_cx + sc_hw, sc_yb], fill=pal[133], outline=pal[129], width=2)
    for sy_sc in (sc_yt + 12, sc_yt + 24):
        d.line([(sc_cx - sc_hw + 2, sy_sc), (sc_cx + sc_hw - 2, sy_sc)], fill=pal[131], width=1)
        d.line([(sc_cx - sc_hw + 2, sy_sc + 1), (sc_cx + sc_hw - 2, sy_sc + 1)], fill=pal[134], width=1)
    d.rectangle([sc_cx - sc_hw + 2, sc_yt + 1, sc_cx + sc_hw - 2, sc_yt + 5], fill=pal[130])  # Under-coping shadow!
    d.polygon([(sc_cx + sc_hw, sc_yb), (sc_cx + sc_hw + sc_sdx, sc_yb - sc_sdy),
               (sc_cx + sc_hw + sc_sdx, sc_yt - sc_sdy), (sc_cx + sc_hw, sc_yt)],
              fill=pal[131], outline=pal[129])
    d.polygon([(sc_cx - sc_hw, sc_yt), (sc_cx - sc_hw + sc_sdx, sc_yt - sc_sdy),
               (sc_cx + sc_hw + sc_sdx, sc_yt - sc_sdy), (sc_cx + sc_hw, sc_yt)],
              fill=pal[134], outline=pal[129])
    # Sculpted 2.5D rounded corner pilasters with sunlit left & shaded slate-blue right curves
    for px_s in (sc_cx - sc_hw, sc_cx + sc_hw):
        d.rectangle([px_s - 8, sc_yt - 6, px_s + 8, sc_yb + 2], fill=pal[133], outline=pal[129], width=2)
        d.rectangle([px_s - 6, sc_yt - 5, px_s - 2, sc_yb + 1], fill=pal[134])
        d.rectangle([px_s + 3, sc_yt - 5, px_s + 7, sc_yb + 1], fill=pal[131])
        d.ellipse([px_s - 8, sc_yt - 10, px_s + 8, sc_yt - 2], fill=pal[134], outline=pal[129], width=2)
    # Deep recessed 8px-snapped Arched Under-Gate (Phase 1B Doorway!)
    d.rectangle([752, 712, 783, 736], fill=pal[135], outline=pal[129], width=2)
    d.chord([752, 704, 783, 724], start=180, end=360, fill=pal[129], outline=pal[129], width=2)
    lock_rect(dl_bg, sc_cx - sc_hw - 8, sc_yt - sc_sdy - 8, sc_cx + sc_hw + sc_sdx + 12, sc_yb + 10, 9)
    cd.rectangle([sc_cx - sc_hw - 6, sc_yt, sc_cx + sc_hw + sc_sdx, sc_yb + 2], fill=255)

    # Planked Wooden Execution Scaffold Stage, Spindled Railing, Posts & Crimson Marine Banner on Priority 1 FG!
    dfg.rectangle([sc_cx - 32, sc_yt - 18, sc_cx + 32, sc_yt - 2], fill=pal[141], outline=pal[129], width=2)
    dfg.line([(sc_cx - 30, sc_yt - 14), (sc_cx + 30, sc_yt - 14)], fill=pal[129], width=1)
    for sp_x in range(sc_cx - 24, sc_cx + 26, 8):
        dfg.line([(sp_x, sc_yt - 14), (sp_x, sc_yt - 3)], fill=pal[129], width=1)
    for post_x in (sc_cx - 28, sc_cx + 28):
        dfg.rectangle([post_x - 3, sc_yt - 42, post_x + 3, sc_yt - 16], fill=pal[141], outline=pal[129])
    dfg.rectangle([sc_cx - 36, sc_yt - 46, sc_cx + 36, sc_yt - 38], fill=pal[136], outline=pal[129], width=2)
    dfg.line([(sc_cx - 34, sc_yt - 45), (sc_cx + 34, sc_yt - 45)], fill=pal[137], width=1)
    dfg.rectangle([sc_cx - 16, sc_yt - 38, sc_cx + 16, sc_yt - 28], fill=pal[138], outline=pal[129])
    dfg.line([(sc_cx - 8, sc_yt - 33), (sc_cx + 8, sc_yt - 33)], fill=pal[140], width=2)
    lock_rect(dl_fg, sc_cx - 40, sc_yt - 52, sc_cx + 40, sc_yt, 9)

    # ==================================================================
    # 10. SCULPTED SWORD OF MANA COASTAL TREES (Bank 6) & ANIMATED LANTERNS (Bank 5)
    # ==================================================================
    foliage_stamps = _get_mana_foliage_stamps()

    def blit_coastal_tree(tx, ty, hero=False, flip_x=False):
        st = foliage_stamps["hero_oak" if hero else "oak"]
        tx = (int(tx) // 8) * 8
        ty = (int(ty) // 8) * 8
        x0 = tx - st["w"] // 2
        y0 = ty - st["h"]

        def blit_mat(mat, dst_px, dst_lpx, dy_off, do_flip):
            touched = set()
            mw = len(mat[0])
            for ry, row in enumerate(mat):
                yy = y0 + dy_off + ry
                if yy < 0 or yy >= H:
                    continue
                for rx, val in enumerate(row):
                    if val == 0:
                        continue
                    sx = (mw - 1 - rx) if do_flip else rx
                    xx = x0 + sx
                    if 0 <= xx < W:
                        dst_px[xx, yy] = pal[96 + val]
                        touched.add((xx >> 3, yy >> 3))
            for ttx, tty in touched:
                tx0, ty0 = ttx << 3, tty << 3
                for ddy in range(8):
                    for ddx in range(8):
                        dst_lpx[tx0 + ddx, ty0 + ddy] = 7

        blit_mat(st["bg"], bpx, lb_px, st["bg_dy"], False)
        blit_mat(st["fg"], fg_px, lf_px, st["fg_dy"], flip_x)
        tcx = x0 + st["trunk_cx"]
        tcy = y0 + st["trunk_cy"]
        cd.ellipse([tcx - st["coll_rx"], tcy - st["coll_ry"], tcx + st["coll_rx"], tcy + st["coll_ry"]], fill=255)

    coastal_trees = [
        (352, 816, False, False), (400, 864, False, True),  (336, 744, False, False),
        (1184, 816, False, True), (1136, 864, False, False),(1200, 744, False, True),
        (424, 896, False, False), (1112, 896, False, True),
    ]
    for tx_t, ty_t, is_h, flp in sorted(coastal_trees, key=lambda q: q[1]):
        blit_coastal_tree(tx_t, ty_t, hero=is_h, flip_x=flp)

    def draw_plaza_lantern(lx, ly):
        lx = (int(lx) // 16) * 16 + 8
        ly = (int(ly) // 8) * 8
        d.rectangle([lx - 3, ly - 4, lx + 2, ly + 5], fill=pal[82], outline=pal[81])
        d.rectangle([lx - 5, ly + 2, lx + 4, ly + 6], fill=pal[83], outline=pal[81])
        lock_rect(dl_bg, lx - 8, ly - 8, lx + 8, ly + 8, 6)
        cd.rectangle([lx - 4, ly - 2, lx + 4, ly + 6], fill=255)
        dfg.rectangle([lx - 5, ly - 15, lx + 4, ly - 5], fill=pal[91], outline=pal[81])
        dfg.rectangle([lx - 3, ly - 13, lx + 2, ly - 7], fill=pal[93])
        dfg.point([(lx - 1, ly - 10), (lx, ly - 10)], fill=pal[94])
        dfg.polygon([(lx - 6, ly - 15), (lx, ly - 21), (lx + 5, ly - 15)], fill=pal[81])
        lock_rect(dl_fg, lx - 8, ly - 24, lx + 8, ly - 4, 6)

    for lx_l, ly_l in ((704, 792), (832, 792), (624, 792), (912, 792)):
        draw_plaza_lantern(lx_l, ly_l)

    # ==================================================================
    # 11. OUTER MARINE FLEET: 16 ANGLED 2.5D MARINE BATTLESHIPS (UNCHANGED!)
    # ==================================================================
    _mf_ship_templates = {}

    def _get_mf_ship_template(bow_up=True):
        if bow_up in _mf_ship_templates:
            return _mf_ship_templates[bow_up]
        sim = Image.new("RGB", (128, 88), TRANS_KEY)
        sd = ImageDraw.Draw(sim)
        cx_l, cy_l = 64, 56
        dy_b = -12 if bow_up else 12
        st_x, st_y = cx_l - 36, cy_l - dy_b // 2
        bw_x, bw_y = cx_l + 44, cy_l + dy_b
        hull_side = [
            (st_x, st_y), (cx_l + 26, cy_l + dy_b - 2), (bw_x, bw_y - 6),
            (bw_x - 6, bw_y + 10), (cx_l + 22, cy_l + dy_b + 14),
            (st_x + 4, st_y + 14),
        ]
        sd.polygon(hull_side, fill=pal[132], outline=pal[129])
        sd.line([(st_x + 4, st_y + 7), (cx_l + 24, cy_l + dy_b + 6), (bw_x - 5, bw_y + 2)], fill=pal[136], width=4)
        deck_poly = [
            (st_x, st_y), (st_x + 10, st_y - 12),
            (cx_l + 30, cy_l + dy_b - 12), (bw_x, bw_y - 6),
            (cx_l + 26, cy_l + dy_b - 2),
        ]
        sd.polygon(deck_poly, fill=pal[141], outline=pal[129])
        cab = [(st_x - 2, st_y - 2), (st_x + 18, st_y - 4), (st_x + 18, st_y - 16), (st_x - 2, st_y - 14)]
        sd.polygon(cab, fill=pal[133], outline=pal[129])
        sd.polygon([(st_x - 3, st_y - 14), (st_x + 19, st_y - 16), (st_x + 16, st_y - 20), (st_x - 1, st_y - 18)],
                   fill=pal[136], outline=pal[129])
        sd.rectangle([st_x + 3, st_y - 11, st_x + 7, st_y - 7], fill=pal[140], outline=pal[129])
        sd.rectangle([st_x + 10, st_y - 12, st_x + 14, st_y - 8], fill=pal[140], outline=pal[129])
        sd.line([(bw_x, bw_y - 6), (bw_x + 12, bw_y - 10)], fill=pal[140], width=2)
        for off_m, sw_m, sh_m in ((-8, 12, 30), (10, 16, 38), (24, 11, 26)):
            mx_m = cx_l + off_m
            my_m = cy_l + int((off_m / 40.0) * dy_b) - 4
            sd.line([(mx_m, my_m), (mx_m, my_m - sh_m)], fill=pal[129], width=2)
            sy_t = my_m - sh_m + 5
            sy_b = my_m - 6
            sail_poly = [
                (mx_m - sw_m, sy_t), (mx_m + sw_m, sy_t - 2),
                (mx_m + sw_m + 3, (sy_t + sy_b) // 2),
                (mx_m + sw_m, sy_b - 2), (mx_m - sw_m, sy_b),
                (mx_m - sw_m + 2, (sy_t + sy_b) // 2),
            ]
            sd.polygon(sail_poly, fill=pal[134], outline=pal[129])
            sd.line([(mx_m - sw_m + 2, sy_t + 3), (mx_m + sw_m - 2, sy_t + 2)], fill=pal[136], width=2)
            sd.line([(mx_m - sw_m + 2, sy_b - 3), (mx_m + sw_m - 2, sy_b - 4)], fill=pal[135], width=2)
            sm_y = (sy_t + sy_b) // 2
            sd.line([(mx_m - 5, sm_y - 2), (mx_m, sm_y + 2), (mx_m + 5, sm_y - 2)], fill=pal[136], width=2)
            if sw_m == 16:
                sd.polygon([(mx_m, my_m - sh_m), (mx_m + 12, my_m - sh_m + 3), (mx_m, my_m - sh_m + 6)],
                           fill=pal[138], outline=pal[129])
        _mf_ship_templates[bow_up] = sim
        return sim

    fleet_positions = [
        (568, 1368,  1, True),  (432, 1320,  1, True),  (296, 1232,  1, True),  (200, 1112,  1, True),
        (168,  960,  1, True),  (192,  808,  1, True),  (464, 1432,  1, True),  (312, 1368,  1, True),
        (968, 1368, -1, True),  (1104, 1320, -1, True), (1240, 1232, -1, True), (1336, 1112, -1, True),
        (1368,  960, -1, True), (1344,  808, -1, True), (1072, 1432, -1, True), (1224, 1368, -1, True),
    ]
    for cx_s, cy_s, f_s, bu_s in fleet_positions:
        cx_s = (int(cx_s) // 8) * 8
        cy_s = (int(cy_s) // 8) * 8
        dy_b = -12 if bu_s else 12
        wake_pts = [
            (cx_s - 46 * f_s, cy_s + 14 - dy_b // 2),
            (cx_s + 46 * f_s, cy_s + 14 + dy_b),
            (cx_s + 36 * f_s, cy_s + 22 + dy_b),
            (cx_s - 38 * f_s, cy_s + 22 - dy_b // 2),
        ]
        d.polygon(wake_pts, fill=pal[23])
        d.line([wake_pts[0], wake_pts[1]], fill=pal[24], width=2)
        tmpl = _get_mf_ship_template(bow_up=bu_s)
        if f_s < 0:
            tmpl = tmpl.transpose(Image.FLIP_LEFT_RIGHT)
        blit_8px_template(tmpl, fg_px, lf_px, cx_s - 64, cy_s - 56, 9)

    # ==================================================================
    # 12. FINAL WALKABILITY CLEARANCE (EXACT SAME COLLISION & 11x9 CLEARANCE!)
    # ==================================================================
    cd.rectangle([pier_x0 + 8, pier_y0 - 20, pier_x1 - 8, pier_y1 - 20], fill=0)
    cd.rectangle([488, 748, 1048, 816], fill=0)
    cd.rectangle([672, 624, 708, 764], fill=0)
    cd.rectangle([828, 624, 864, 764], fill=0)
    cd.rectangle([672, 624, 864, 668], fill=0)
    cd.rectangle([CX - 30, 548, CX + 30, 656], fill=0)
    cd.rectangle([424, 748, 672, 816], fill=0)
    cd.rectangle([864, 748, 1112, 816], fill=0)
    cd.rectangle([408, 700, 484, 764], fill=0)
    cd.rectangle([1052, 700, 1128, 764], fill=0)
    cd.rectangle([596, 728, 668, 764], fill=0)
    cd.rectangle([868, 728, 940, 764], fill=0)
    cd.rectangle([sc_cx - sc_hw - 4, sc_yt + 4, sc_cx + sc_hw + 12, sc_yb - 2], fill=255)
    cd.rectangle([404, 664, 480, 696], fill=255)
    cd.rectangle([1060, 664, 1136, 696], fill=255)
    cd.rectangle([600, 696, 672, 726], fill=255)
    cd.rectangle([872, 696, 944, 726], fill=255)
    cd.rectangle([420, 764, 480, 790], fill=255)
    cd.rectangle([1056, 764, 1124, 790], fill=255)

    # ==================================================================
    # 13. SAVE 4BPP MULTI-BANK BG (640) + FG (576) = 1,216 MAX & 11x9 BFS PROOF
    # ==================================================================
    bg_tiles = save_bg_4bpp_multibank("bg_marineford", bg, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=640)
    fg_tiles = save_bg_4bpp_multibank("bg_marineford_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=576)

    coll_192 = downsample_solid_mask(solid, 192, 192, threshold=10)
    rows = pack_coll_192(coll_192)

    SPAWN_WX, SPAWN_WY = 0, 152  # px=(768, 920) on Bay Docking Pier inside Oris Bay!
    landmarks = [
        ("Bay Docking Pier Spawn",           0,  152),
        ("Oris Plaza Center",                0,   24),
        ("Execution Scaffold Gate (1B)",     0,  -20),
        ("Marine HQ Main Gate (1B)",         0, -208),
        ("West Crescent Seawall Arm",     -352,  264),
        ("East Crescent Seawall Arm",      352,  264),
        ("West Marine Barracks (1B)",     -328,  -52),
        ("West Plaza Armory (1B)",        -136,  -24),
        ("East Officers' Quarter (1B)",    328,  -52),
        ("East Garrison Hall (1B)",        136,  -24),
        ("West Harbor Watch House (1B)",  -320,   36),
        ("East Harbor Watch House (1B)",   320,   36),
    ]
    verify_bfs_walkability("Marineford 1536", rows, 192, SPAWN_WX, SPAWN_WY, landmarks)

    from collections import deque as _deque

    def _tile_solid_mf(tx, ty):
        if tx < 0 or tx >= 192 or ty < 0 or ty >= 192:
            return True
        return bool((rows[ty][tx >> 6] >> (tx & 63)) & 1)

    def _hitbox_clear_mf(wx, wy):
        for ox in (-5, 0, 5):
            for oy in (-4, 0, 4):
                tx = (wx + ox + 768) >> 3
                ty = (wy + oy + 768) >> 3
                if _tile_solid_mf(tx, ty):
                    return False
        return True

    sx4, sy4 = SPAWN_WX // 4, SPAWN_WY // 4
    assert _hitbox_clear_mf(sx4 * 4, sy4 * 4), "Marineford spawn blocked for 11x9 hitbox!"
    vis11 = {(sx4, sy4)}
    q11 = _deque([(sx4, sy4)])
    while q11:
        cx4, cy4 = q11.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx4, ny4 = cx4 + dx, cy4 + dy
            if (nx4, ny4) not in vis11 and -190 <= nx4 <= 190 and -190 <= ny4 <= 190:
                if _hitbox_clear_mf(nx4 * 4, ny4 * 4):
                    vis11.add((nx4, ny4))
                    q11.append((nx4, ny4))
    failed11 = []
    for lbl, lx, ly in landmarks:
        tx4, ty4 = lx // 4, ly // 4
        if not any((tx4 + dx, ty4 + dy) in vis11 for dx in range(-2, 3) for dy in range(-2, 3)):
            failed11.append((lbl, lx, ly))
    if failed11:
        raise RuntimeError(f"11x9 hitbox BFS FAILED on Marineford 1536: unreachable={failed11}")
    print(f"[11x9 BFS OK] Marineford 1536 | bg_tiles={bg_tiles}/640 | fg_tiles={fg_tiles}/576 | combined={bg_tiles+fg_tiles}/1216 | 11x9 states={len(vis11)} | {len(landmarks)}/{len(landmarks)} landmarks verified!")
    return rows


def generate_marineford_sea_128():
    """128x64 Panoramic Sea Silhouette for Marineford HQ (4-Tier Japanese Pagoda + '海軍' Limestone Fortress + 4 Craggy Watchtower Spires + Crescent Harbor + Battleships)."""
    W, H = 128, 64
    pal = [
        TRANS_KEY,
        (16, 16, 24),     # 1  deep indigo-ink outline
        (80, 92, 124),    # 2  cool slate-blue deep wall shadow
        (128, 140, 168),  # 3  cool slate-blue mid stone shadow
        (224, 216, 196),  # 4  weathered warm limestone wall
        (248, 240, 216),  # 5  sunlit warm ivory highlight / sails / Marine flags
        (40, 52, 80),     # 6  deep dark-navy pagoda roof shade & arch depth
        (72, 92, 128),    # 7  curved slate-navy pagoda roof midtone / hull stripe
        (184, 48, 56),    # 8  vivid crimson pagoda railings, watchtower galleries, roofs & pennants
        (240, 200, 72),   # 9  antique gold pagoda finials & accents
        (88, 68, 56),     # 10 deep shaded craggy cliff rock
        (152, 124, 88),   # 11 sunlit warm craggy cliff rock
        (64, 152, 64),    # 12 lush emerald coastal trees & cliff bushes
        (176, 232, 248),  # 13 bright Grand Line surf foam waterline
        (32, 96, 144),    # 14 ocean waterline reflection shadow
        (152, 104, 64),   # 15 weathered oak bay pier & ship deck
    ]
    im = Image.new("RGB", (W, H), TRANS_KEY)
    d = ImageDraw.Draw(im)

    # 1. Four Jagged Flanking Craggy Cliff Spires + Crimson/Slate Watchtowers + Marine Flags
    spires = [
        (32, 22, 46, 11,  1),  # Rear-left tall crag spire
        (96, 22, 46, 11, -1),  # Rear-right tall crag spire
        (20, 32, 54,  9,  1),  # Front-left outer crag spire
        (108, 32, 54, 9, -1),  # Front-right outer crag spire
    ]
    for sx_p, yt_p, yb_p, bw_p, f_p in spires:
        d.polygon([(sx_p - bw_p, yb_p), (sx_p - 3, yt_p), (sx_p + 3, yt_p), (sx_p + bw_p, yb_p)],
                  fill=pal[11], outline=pal[1])
        d.polygon([(sx_p, yt_p), (sx_p + 3, yt_p), (sx_p + bw_p, yb_p), (sx_p - 1, yb_p)],
                  fill=pal[10], outline=pal[1])
        d.line([(sx_p - 2, yt_p + 5), (sx_p - bw_p + 3, yb_p - 4)], fill=pal[1], width=1)
        d.ellipse([sx_p - 5 * f_p - 2, (yt_p + yb_p) // 2, sx_p - 5 * f_p + 3, (yt_p + yb_p) // 2 + 3],
                  fill=pal[12], outline=pal[1])
        d.rectangle([sx_p - 4, yt_p - 5, sx_p + 4, yt_p], fill=pal[8], outline=pal[1])
        d.polygon([(sx_p - 6, yt_p - 5), (sx_p + 6, yt_p - 5), (sx_p + 3, yt_p - 9), (sx_p - 3, yt_p - 9)],
                  fill=pal[7], outline=pal[1])
        d.line([(sx_p - 3, yt_p - 9), (sx_p + 3, yt_p - 9)], fill=pal[9], width=1)
        d.line([(sx_p, yt_p - 9), (sx_p, yt_p - 15)], fill=pal[1], width=1)
        d.rectangle([sx_p + (1 if f_p > 0 else -6), yt_p - 15, sx_p + (6 if f_p > 0 else -1), yt_p - 12],
                    fill=pal[5], outline=pal[1])

    # 2. Towering 4-Tier Curved-Eave Marine HQ Japanese Castle Pagoda (x=44..84, y=6..28)
    pag_tiers = [
        (20, 27, 22),  # Tier 1 broad base
        (16, 22, 17),  # Tier 2 mid keep
        (12, 17, 13),  # Tier 3 upper keep
        ( 8, 13,  9),  # Tier 4 summit tenshu
    ]
    for hw_p, yb_t, yt_t in pag_tiers:
        d.rectangle([64 - hw_p + 4, yt_t, 64 + hw_p - 4, yb_t], fill=pal[4], outline=pal[1])
        d.rectangle([64 + hw_p - 7, yt_t, 64 + hw_p - 4, yb_t], fill=pal[3])
        d.line([(64 - hw_p + 4, yb_t - 1), (64 + hw_p - 4, yb_t - 1)], fill=pal[8], width=2)
        d.polygon([
            (64 - hw_p - 4, yt_t + 1), (64 + hw_p + 4, yt_t + 1),
            (64 + hw_p - 3, yt_t - 3), (64 - hw_p + 3, yt_t - 3),
        ], fill=pal[7], outline=pal[1])
        d.polygon([
            (64 + hw_p - 5, yt_t + 1), (64 + hw_p + 4, yt_t + 1),
            (64 + hw_p - 3, yt_t - 3), (64 + hw_p - 6, yt_t - 3),
        ], fill=pal[6])
    d.line([(64, 3), (64, 7)], fill=pal[9], width=2)
    d.point([(64, 2)], fill=pal[5])

    # 3. Massive Weathered Limestone Marine HQ Fortress Wall + Wing Ramparts (x=36..92, y=27..45)
    for wx0, wx1, is_l in ((35, 46, True), (82, 93, False)):
        d.rectangle([wx0, 31, wx1, 45], fill=pal[4] if is_l else pal[3], outline=pal[1])
        d.line([(wx0 + 1, 32), (wx1 - 1, 32)], fill=pal[5], width=1)
        d.rectangle([(wx0 + wx1) // 2 - 1, 35, (wx0 + wx1) // 2 + 1, 39], fill=pal[8])
    d.rectangle([45, 27, 83, 45], fill=pal[4], outline=pal[1])
    d.rectangle([80, 27, 85, 45], fill=pal[3], outline=pal[1])
    d.line([(46, 28), (82, 28)], fill=pal[8], width=2)
    d.line([(46, 30), (82, 30)], fill=pal[2], width=1)
    for tcx_u in (46, 82):
        d.rectangle([tcx_u - 2, 23, tcx_u + 2, 28], fill=pal[5], outline=pal[1])
        d.polygon([(tcx_u - 3, 23), (tcx_u + 3, 23), (tcx_u, 20)], fill=pal[6], outline=pal[1])
    for bx_c in (55, 73):
        d.line([(bx_c, 30), (bx_c, 44)], fill=pal[5], width=1)
        d.line([(bx_c + 1, 30), (bx_c + 1, 44)], fill=pal[2], width=1)
    # Left '海', Center Marine Seagull, Right '軍' accents
    d.rectangle([48, 33, 53, 39], outline=pal[1])
    d.line([(48, 36), (53, 36)], fill=pal[1], width=1)
    d.line([(59, 34), (62, 32), (64, 35), (66, 32), (69, 34)], fill=pal[1], width=1)
    d.line([(64, 34), (64, 37)], fill=pal[1], width=1)
    d.rectangle([75, 33, 80, 39], outline=pal[1])
    d.line([(77, 32), (77, 40)], fill=pal[1], width=1)
    d.rectangle([60, 39, 68, 45], fill=pal[6], outline=pal[1])
    d.line([(61, 39), (67, 39)], fill=pal[8], width=1)

    # 4. Dense Marineford Town Buildings (Terracotta & Slate Roofs) + Execution Scaffold (y=41..51)
    d.rectangle([28, 45, 100, 52], fill=pal[3], outline=pal[1])
    town_sil = [
        (32, 46, 8, pal[8]), (41, 47, 9, pal[7]), (50, 46, 9, pal[8]),
        (78, 46, 9, pal[7]), (87, 47, 9, pal[8]), (96, 46, 8, pal[7]),
    ]
    for tx_h, ty_h, tw_h, rcol in town_sil:
        d.rectangle([tx_h - tw_h // 2, ty_h, tx_h + tw_h // 2, ty_h + 5], fill=pal[4], outline=pal[1])
        d.polygon([(tx_h - tw_h // 2 - 1, ty_h), (tx_h + tw_h // 2 + 1, ty_h), (tx_h, ty_h - 4)],
                  fill=rcol, outline=pal[1])
    d.rectangle([59, 46, 69, 51], fill=pal[4], outline=pal[1])
    d.rectangle([61, 43, 67, 46], fill=pal[15], outline=pal[1])
    d.line([(61, 42), (67, 42)], fill=pal[8], width=1)

    # 5. Crescent Harbor White-Stone Seawall Arms + Central Bay Opening + Oak Pier (y=49..57)
    d.polygon([(14, 57), (18, 49), (56, 49), (54, 57)], fill=pal[4], outline=pal[1])
    d.polygon([(74, 57), (72, 49), (110, 49), (114, 57)], fill=pal[3], outline=pal[1])
    d.line([(18, 49), (56, 49)], fill=pal[5], width=2)
    d.line([(72, 49), (110, 49)], fill=pal[4], width=2)
    for cx_p in (24, 34, 44, 84, 94, 104):
        d.rectangle([cx_p - 1, 52, cx_p + 1, 54], fill=pal[6])
    d.rectangle([54, 51, 74, 57], fill=pal[14], outline=pal[1])
    d.rectangle([60, 51, 68, 57], fill=pal[15], outline=pal[1])
    for tr_x in (21, 107):
        d.ellipse([tr_x - 3, 45, tr_x + 3, 50], fill=pal[12], outline=pal[1])

    # 6. Flanking Angled 2.5D Marine Battleships (Left & Right on the Grand Line)
    for sx_b, f_b in ((9, 1), (119, -1)):
        d.polygon([(sx_b - 6 * f_b, 53), (sx_b + 7 * f_b, 54), (sx_b + 5 * f_b, 57), (sx_b - 5 * f_b, 57)],
                  fill=pal[4], outline=pal[1])
        d.line([(sx_b - 4 * f_b, 55), (sx_b + 5 * f_b, 55)], fill=pal[7], width=1)
        d.line([(sx_b, 44), (sx_b, 53)], fill=pal[1], width=1)
        d.rectangle([sx_b - 3, 46, sx_b + 3, 52], fill=pal[5], outline=pal[1])
        d.line([(sx_b - 2, 47), (sx_b + 2, 47)], fill=pal[7], width=1)
        d.polygon([(sx_b, 43), (sx_b + 4 * f_b, 44), (sx_b, 45)], fill=pal[8])

    # 7. Grand Line Surf Foam & Waterline Reflection Shadow (anchored at y=57..59)
    d.line([(3, 57), (125, 57)], fill=pal[13], width=2)
    d.line([(7, 59), (121, 59)], fill=pal[14], width=2)

    _save_sea_pano_pair("marineford_sea", im, pal)
    print("[OK]   Generated 128x64 Panoramic Marineford Sea View (marineford_sea_l + marineford_sea_r)")


def main():
    if os.path.isfile(OUT_DIR) or os.path.islink(OUT_DIR):
        os.remove(OUT_DIR)
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.lower().endswith((".bmp", ".json")):
            os.remove(os.path.join(OUT_DIR, f))

    all_16 = [(r, c) for r in range(4) for c in range(4)]
    walk_12 = [(r, c) for r in range(3) for c in range(4)]

    # Canonical One Piece Height Scale (Luffy 172cm = 28px baseline; Zoro 178cm = 30px; Nami 169cm = 27px;
    # Rika = 22px; Coby = 24px; Buggy 192cm = 31px; Cabaji 208cm = 31px; Alvida = 54px; Mohji/Richie = 58px; Morgan = 62px)
    process_sprite_cells("luffy_walk", 32, 32, walk_12, ["luffy_walk", "walk", "1797044224642"], (220, 48, 48), max_h_px=28)
    process_sprite_cells("luffy_combat_side", 32, 32, all_16, ["luffy_combat_side", "combat_side", "wa0000", "side"], (220, 64, 48), clean_sparkle=True, max_h_px=28)
    process_sprite_cells("luffy_combat_ud", 32, 32, all_16, ["luffy_combat_ud", "combat_ud", "4dir", "up_down", "ud"], (240, 120, 48), clean_sparkle=True, max_h_px=28)
    process_sprite_cells("morgan_boss", 64, 64, all_16, ["morgan_boss", "morgan", "1797044286847"], (232, 232, 240), clean_sparkle=True, max_h_px=62)
    process_sprite_cells("boat_props", 32, 32, all_16, ["boat_props", "boat", "props"], (160, 108, 60), clean_sparkle=True, strip_floor_shadow=False, anchor_bottom=False, uniform_scale=False)
    process_sprite_cells("boat_battle", 64, 64, [(1, 0), (1, 1), (1, 2), (1, 3)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False, anchor_bottom=True)
    process_sprite_cells("boat_tps", 64, 64, [(0, 1), (0, 0)], ["boat_props", "boat", "props"], (160, 108, 60), strip_floor_shadow=False, anchor_bottom=False)
    process_giant_sea_king_128(["sea_king", "seaking", "lord", "monster"])

    npc_kw = ["foosha_npcs", "foosha", "npc", "makino"]
    process_sprite_cells("npc_makino",  32, 32, [(0, 0), (0, 1), (0, 2), (0, 3)], npc_kw, (72, 168, 84), max_h_px=27)
    process_sprite_cells("npc_woop",    32, 32, [(1, 0), (1, 1), (1, 2), (1, 3)], npc_kw, (148, 104, 68), max_h_px=28)
    process_sprite_cells("npc_dadan",   32, 32, [(2, 0), (2, 1), (2, 2), (2, 3)], npc_kw, (216, 112, 56), max_h_px=31)
    process_sprite_cells("port_luffy",  32, 32, [(3, 0)], npc_kw, (220, 60, 48),  strip_floor_shadow=False, anchor_bottom=False, outline_mode="none")
    process_sprite_cells("port_makino", 32, 32, [(3, 1)], npc_kw, (72, 168, 84),  strip_floor_shadow=False, anchor_bottom=False, outline_mode="none")
    process_sprite_cells("port_woop",   32, 32, [(3, 2)], npc_kw, (148, 104, 68), strip_floor_shadow=False, anchor_bottom=False, outline_mode="none")
    process_sprite_cells("port_dadan",  32, 32, [(3, 3)], npc_kw, (216, 112, 56), strip_floor_shadow=False, anchor_bottom=False, outline_mode="none")

    # Chapter 1 Alvida Pirates Cast (also reused as Buggy's Pirate Crew in Chapter 3!)
    process_sprite_grid_custom("alvida_ship", 64, 64, 3, 6, [(0, 0), (1, 1), (1, 3), (2, 2)], ["alvida_ship", "love_duck"], (232, 128, 168), anchor_bottom=True)
    process_sprite_grid_custom("npc_coby", 32, 32, 2, 16, [(0, 0), (1, 0), (0, 12), (1, 12), (0, 4), (1, 4), (0, 8), (1, 8)], ["npc_coby", "coby"], (236, 148, 184), max_h_px=24)
    process_sprite_grid_custom("alvida_boss", 64, 64, 8, 4, [(r, c) for r in range(4) for c in range(4)], ["alvida_boss", "alvida"], (216, 88, 136), max_h_px=54)
    # Slim Alvida (Loguetown — Sube Sube no Mi): uses dedicated alvida_slim.png if present, else rows 4..7 of alvida_boss.png!
    _slim_src = find_raw_file("alvida_slim", ["alvida_slim", "slim_alvida"])
    if _slim_src is not None:
        _slim_im = Image.open(_slim_src)
        if _slim_im.size[0] > _slim_im.size[1]:
            process_sprite_ragged_rows(
                "alvida_slim", 32, 32, [8, 16, 10, 10],
                [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
                 (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (3, 2), (3, 5), (3, 9)],
                ["alvida_slim", "slim_alvida"], (224, 112, 168), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=31, strip_edge_bleed=True
            )
        else:
            process_sprite_grid_custom(
                "alvida_slim", 32, 32, 4, 4,
                [(0, 0), (2, 0), (1, 0), (0, 1), (0, 2), (2, 1), (2, 2), (1, 1), (1, 2),
                 (3, 0), (3, 1), (3, 2), (3, 0), (3, 2), (3, 3), (3, 1), (3, 2), (3, 3)],
                ["alvida_slim", "slim_alvida"], (224, 112, 168), max_h_px=31
            )
    else:
        process_sprite_grid_custom(
            "alvida_slim", 32, 32, 8, 4,
            [(4, 0), (6, 0), (5, 0), (4, 1), (4, 2), (6, 1), (6, 2), (5, 1), (5, 2),
             (7, 0), (7, 1), (7, 2), (7, 0), (7, 2), (7, 3), (7, 1), (7, 2), (7, 3)],
            ["alvida_boss", "alvida"], (224, 112, 168), max_h_px=31
        )
    process_sprite_grid_custom("alvida_pirate_a", 64, 64, 15, 16,
                               [(0, 0), (1, 0), (2, 0), (2, 2), (0, 12), (1, 12), (2, 12), (2, 14), (0, 8), (1, 8), (2, 8), (2, 10)],
                               ["alvida_pirates", "pirates", "bandits"], (196, 72, 64), uniform_scale=False, max_h_px=40)
    process_sprite_grid_custom("alvida_pirate_b", 64, 64, 15, 16,
                               [(3, 0), (4, 0), (5, 0), (5, 2), (3, 12), (4, 12), (5, 12), (5, 14), (3, 8), (4, 8), (5, 8), (5, 10)],
                               ["alvida_pirates", "pirates", "bandits"], (152, 96, 64), uniform_scale=False, max_h_px=40)
    process_sprite_grid_custom("alvida_pirate_c", 64, 64, 15, 16,
                               [(6, 0), (7, 0), (8, 0), (8, 2), (6, 12), (7, 12), (8, 12), (8, 14), (6, 8), (7, 8), (8, 8), (8, 10)],
                               ["alvida_pirates", "pirates", "bandits"], (112, 88, 144), uniform_scale=False, max_h_px=40)
    process_sprite_grid_custom("alvida_pirate_d", 64, 64, 15, 16,
                               [(9, 0), (10, 0), (11, 0), (11, 2), (9, 12), (10, 12), (11, 12), (11, 14), (9, 8), (10, 8), (11, 8), (11, 10)],
                               ["alvida_pirates", "pirates", "bandits"], (72, 136, 112), uniform_scale=False, max_h_px=40)
    process_sprite_grid_custom("alvida_pirate_e", 64, 64, 15, 16,
                               [(12, 0), (13, 0), (14, 0), (14, 2), (12, 12), (13, 12), (14, 12), (14, 14), (12, 8), (13, 8), (14, 8), (14, 10)],
                               ["alvida_pirates", "pirates", "bandits"], (168, 64, 56), uniform_scale=False, max_h_px=40)

    # Chapter 2 — Shells Town Sprites (Zoro, Rika, Helmeppo, Marine Grunt)
    process_sprite_ragged_rows(
        "npc_zoro", 32, 32, [9, 16, 12, 12],
        [(0, 0), (0, 3), (0, 7), (0, 8), (1, 0), (1, 2), (1, 4), (1, 6), (1, 8),
         (2, 4), (1, 10), (2, 5), (3, 3), (3, 5), (3, 7), (2, 1)],
        ["zoro"], (56, 168, 88), clean_sparkle=False, uniform_scale=False, bg_tol=32, max_h_px=31
    )
    process_sprite_grid_custom(
        "npc_rika", 32, 32, 2, 16,
        [(0, 0), (1, 0), (0, 8), (1, 8), (0, 12), (1, 12)],
        ["rika"], (240, 176, 192), clean_sparkle=True, max_h_px=22
    )
    process_sprite_grid_custom(
        "npc_helmeppo", 32, 32, 2, 16,
        [(0, 0), (1, 0), (0, 8), (1, 8), (0, 12), (1, 12)],
        ["helmeppo"], (144, 72, 184), clean_sparkle=True, max_h_px=29
    )
    process_sprite_ragged_rows(
        "marine_grunt", 32, 32, [8, 16, 10, 10],
        [(1, 0), (1, 2), (1, 12), (1, 14), (1, 4), (1, 6), (2, 1), (2, 3), (3, 1), (3, 2)],
        ["marine", "grunt"], (72, 136, 200), clean_sparkle=True, bg_tol=32, max_h_px=29
    )

    # Chapter 3 — Orange Town Sprites (Nami, Mohji & Richie, Cabaji, Buggy the Clown)
    process_sprite_ragged_rows(
        "npc_nami", 32, 32, [8, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 8), (1, 10), (2, 2), (3, 4), (3, 5)],
        ["nami", "1797095082183"], (240, 144, 64), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=25
    )
    process_sprite_ragged_rows(
        "mohji_boss", 64, 64, [12, 16, 16, 16],
        [(0, 0), (0, 6), (0, 9), (1, 0), (1, 2), (1, 7), (1, 9), (1, 12), (1, 14),
         (2, 0), (2, 8), (2, 14), (3, 0), (3, 8), (3, 14), (3, 1), (3, 9), (3, 15)],
        ["mohji", "richie", "1797143292830"], (224, 152, 64), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=58, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "cabaji_boss", 64, 64, [8, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (3, 2), (3, 5), (3, 9)],
        ["cabaji", "1797103128453"], (136, 88, 168), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=46, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "buggy_boss", 64, 64, [8, 16, 10, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (4, 1), (4, 4), (4, 8)],
        ["buggy", "1797097515417"], (216, 56, 72), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=48, strip_edge_bleed=True
    )

    # Chapter 4 — Baratie Sprites (Sanji, Gin, Pearl, Mihawk, Don Krieg)
    process_sprite_ragged_rows(
        "npc_sanji", 32, 32, [8, 16, 12, 12],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 12), (1, 14), (2, 2), (3, 1), (3, 2), (2, 0)],
        ["sanji", "1797095785490"], (240, 200, 72), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=31, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "gin_boss", 64, 64, [12, 16, 16, 16],
        [(0, 0), (0, 6), (0, 9), (1, 0), (1, 2), (1, 8), (1, 10), (1, 12), (1, 14),
         (2, 1), (2, 9), (2, 14), (3, 1), (3, 9), (3, 14), (3, 2), (3, 10), (3, 15)],
        ["gin", "1797147202428"], (160, 168, 184), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=46, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "pearl_boss", 64, 64, [12, 16, 16, 16],
        [(0, 0), (0, 6), (0, 9), (1, 0), (1, 2), (1, 8), (1, 10), (1, 12), (1, 14),
         (2, 1), (2, 9), (2, 14), (3, 1), (3, 9), (3, 14), (3, 2), (3, 10), (3, 15)],
        ["pearl", "1797147125020"], (216, 128, 72), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=50, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "mihawk_boss", 64, 64, [4, 6, 4, 4, 4],
        [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (1, 4), (1, 3), (1, 5),
         (2, 0), (2, 1), (2, 2), (3, 0), (3, 1), (3, 2), (4, 0), (4, 1), (4, 2)],
        ["mihawk", "1797099839488"], (168, 48, 72), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=52, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "krieg_boss", 64, 64, [8, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (3, 2), (3, 5), (3, 9)],
        ["krieg", "1797102911192"], (224, 184, 56), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=56, strip_edge_bleed=True
    )

    # Chapter 4 — Syrup Village Sprites (Usopp, Sham, Buchi, Jango, Kuro, Going Merry + Firebird)
    process_sprite_ragged_rows(
        "npc_usopp", 32, 32, [10, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 8), (1, 10), (3, 3), (3, 4), (3, 8), (2, 0)],
        ["usopp", "1797095605510"], (168, 136, 72), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=29, strip_edge_bleed=True
    )
    process_firebird_proj(["usopp", "1797095605510"])
    process_sprite_ragged_rows(
        "sham_boss", 64, 64, [12, 16, 16, 16],
        [(0, 0), (0, 6), (0, 9), (1, 0), (1, 2), (1, 8), (1, 10), (1, 12), (1, 14),
         (2, 1), (2, 9), (2, 14), (3, 1), (3, 9), (3, 14), (3, 2), (3, 10), (3, 15)],
        ["sham", "1797150040338"], (96, 152, 112), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=44, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "buchi_boss", 64, 64, [12, 16, 16, 16],
        [(0, 0), (0, 6), (0, 9), (1, 0), (1, 2), (1, 8), (1, 10), (1, 12), (1, 14),
         (2, 1), (2, 9), (2, 14), (3, 1), (3, 9), (3, 14), (3, 2), (3, 10), (3, 15)],
        ["buchi", "bucchi", "1797149963136"], (192, 128, 80), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=54, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "jango_boss", 64, 64, [12, 16, 16, 16],
        [(0, 0), (0, 6), (0, 9), (1, 0), (1, 2), (1, 8), (1, 10), (1, 12), (1, 14),
         (2, 1), (2, 9), (2, 14), (3, 1), (3, 9), (3, 14), (3, 2), (3, 10), (3, 15)],
        ["jango", "1797148805871"], (96, 88, 128), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=46, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "kuro_boss", 64, 64, [8, 14, 12, 12, 12],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 7), (1, 13),
         (2, 1), (2, 5), (2, 10), (3, 1), (3, 5), (3, 10), (4, 1), (4, 5), (4, 10)],
        ["kuro", "1797097955285"], (64, 72, 96), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=48, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "going_merry", 64, 64, [8, 8, 9, 9],
        [(0, 7), (0, 5), (0, 6), (2, 3)],
        ["going_merry", "1797097285250"], (240, 224, 184), clean_sparkle=True, uniform_scale=False, bg_tol=32, max_h_px=60, anchor_bottom=True, strip_edge_bleed=True
    )

    # Chapter 6 & 7 — Arlong Park & Loguetown Sprites (Kuroobi, Chew, Hatchan, Arlong, Smoker, Tashigi)
    process_sprite_ragged_rows(
        "kuroobi_boss", 64, 64, [8, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (3, 2), (3, 5), (3, 9)],
        ["kuroobi", "1797103418871"], (96, 144, 192), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=50, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "chew_boss", 64, 64, [8, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (3, 2), (3, 5), (3, 9)],
        ["chew", "chu", "1797103665108"], (136, 176, 128), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=46, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "hatchan_boss", 64, 64, [8, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (3, 2), (3, 5), (3, 9)],
        ["hatchan", "hachi", "1797103568610"], (216, 128, 136), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=50, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "arlong_boss", 64, 64, [8, 16, 10, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (4, 1), (4, 4), (4, 8)],
        ["arlong", "1797098365368"], (104, 152, 216), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=60, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "smoker_boss", 64, 64, [8, 16, 10, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (4, 1), (4, 4), (4, 8)],
        ["smoker", "1797099354310"], (216, 224, 232), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=52, strip_edge_bleed=True
    )
    process_sprite_ragged_rows(
        "tashigi_boss", 64, 64, [8, 16, 10, 10],
        [(0, 0), (0, 3), (0, 7), (1, 0), (1, 2), (1, 4), (1, 6), (1, 14), (1, 15),
         (2, 1), (2, 4), (2, 8), (3, 1), (3, 4), (3, 8), (3, 2), (3, 5), (3, 9)],
        ["tashigi", "tasigi", "1797103828652"], (104, 128, 176), clean_sparkle=True, uniform_scale=False, bg_tol=36, max_h_px=44, strip_edge_bleed=True
    )

    generate_bg_ui_layers()
    generate_ui_fx_sheet()
    generate_barrel_prop_sheet()
    generate_port_landmarks()
    generate_shells_sea_128()
    generate_east_blue_sea_panos_128()
    generate_whisky_sea_128()
    generate_little_garden_sea_128()
    generate_drum_sea_128()
    generate_alabasta_sea_128()
    generate_jaya_sea_128()
    generate_water_7_sea_128()
    generate_enies_lobby_sea_128()
    generate_thriller_bark_sea_128()

    iso_pal = make_iso_palette()
    foosha_coll = build_iso_foosha(iso_pal)
    shells_town_coll = build_iso_shells_town(iso_pal)
    orange_1536_coll = build_iso_orange_town_1536(iso_pal)
    syrup_1536_coll = build_iso_syrup_village_1536(iso_pal)
    baratie_1536_coll = build_iso_baratie_1536(iso_pal)
    arlong_1536_coll = build_iso_arlong_park_1536(iso_pal)
    loguetown_1536_coll = build_iso_loguetown_1536(iso_pal)
    whisky_1536_coll = build_iso_whisky_peak_1536(iso_pal)
    little_garden_1536_coll = build_iso_little_garden_1536(iso_pal)
    drum_1536_coll = build_iso_drum_island_1536(iso_pal)
    alabasta_1536_coll = build_iso_alabasta_1536(iso_pal)
    jaya_1536_coll = build_iso_jaya_1536(iso_pal)
    skypiea_1536_coll = build_iso_skypiea_1536(iso_pal)
    water_7_1536_coll = build_iso_water_7_1536(iso_pal)
    enies_lobby_1536_coll = build_iso_enies_lobby_1536(iso_pal)
    thriller_bark_1536_coll = build_iso_thriller_bark_1536(iso_pal)
    alvida_hold_coll = build_iso_alvida_hold(iso_pal)
    alvida_galley_coll = build_iso_alvida_galley(iso_pal)
    alvida_deck_coll = build_iso_alvida_deck(iso_pal)
    build_alvida_deck_2d()
    build_reverse_mountain_canal()
    process_laboon_whale()
    shells_arena_coll = build_iso_boss_arena(iso_pal)
    build_iso_themed_boss_arena("orange",  "bg_arena_orange",  "bg_arena_orange_fg")
    build_iso_themed_boss_arena("syrup",   "bg_arena_syrup",   "bg_arena_syrup_fg")
    build_iso_themed_boss_arena("baratie", "bg_arena_baratie", "bg_arena_baratie_fg")
    build_iso_themed_boss_arena("arlong",  "bg_arena_arlong",  "bg_arena_arlong_fg")
    build_iso_themed_boss_arena("logue",   "bg_arena_logue",   "bg_arena_logue_fg")
    marine_floor_coll = build_iso_marine_floor(iso_pal)
    morgan_chamber_coll = build_iso_morgan_chamber(iso_pal)
    sabaody_1536_coll = build_sabaody_coating_area()
    amazon_lily_1536_coll = build_amazon_lily_25d_gba()
    generate_amazon_lily_sea_128()
    impel_down_1536_coll = build_impel_down_25d_gba()
    generate_impel_down_sea_128()
    marineford_1536_coll = build_marineford_25d_gba()
    generate_marineford_sea_128()
    generate_sabaody_sea_128()
    generate_sabaody_bubble_sheet()
    write_collision_header(
foosha_coll, shells_town_coll,
        orange_1536_coll, syrup_1536_coll, baratie_1536_coll, arlong_1536_coll, loguetown_1536_coll, whisky_1536_coll, little_garden_1536_coll, drum_1536_coll, alabasta_1536_coll, jaya_1536_coll, skypiea_1536_coll, water_7_1536_coll, enies_lobby_1536_coll, thriller_bark_1536_coll,
        alvida_hold_coll, alvida_galley_coll, alvida_deck_coll, shells_arena_coll,
        marine_floor_coll, morgan_chamber_coll,
        sabaody_1536_coll=sabaody_1536_coll,
        amazon_lily_1536_coll=amazon_lily_1536_coll,
        impel_down_1536_coll=impel_down_1536_coll,
        marineford_1536_coll=marineford_1536_coll
    )
    build_tps_sailing_bgs(iso_pal)
    build_world_sea_chart_bg(iso_pal)
    write_world_registry_header()
    print("[DONE] Step 4 COMPLETE: 100% Sword of Mana 4bpp Worlds, Cel-Shaded Sprites & Combat VFX Verified!")


if __name__ == "__main__":
    main()
