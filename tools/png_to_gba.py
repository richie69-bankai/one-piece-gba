import json
import math
import os
import struct
from collections import deque
from PIL import Image

RAW_DIR = "raw_png"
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


def remove_background(im):
    """Returns RGBA image with solid background (outer + trapped holes) stripped."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    # Check if image already has significant native transparency
    transparent_border = 0
    border_samples = []
    step_x = max(1, w // 64)
    step_y = max(1, h // 64)
    for x in range(0, w, step_x):
        for y in (0, h - 1):
            r, g, b, a = px[x, y]
            if a < 128:
                transparent_border += 1
            else:
                border_samples.append((r, g, b))
    for y in range(0, h, step_y):
        for x in (0, w - 1):
            r, g, b, a = px[x, y]
            if a < 128:
                transparent_border += 1
            else:
                border_samples.append((r, g, b))

    if transparent_border > len(border_samples):
        return rgba

    # Median RGB of border pixels as background key color
    rs = sorted(c[0] for c in border_samples)
    gs = sorted(c[1] for c in border_samples)
    bs = sorted(c[2] for c in border_samples)
    mid = len(border_samples) // 2
    bg_rgb = (rs[mid], gs[mid], bs[mid])

    # 1) Flood-fill from all 4 borders (tolerance = 42 RGB Euclidean)
    tol_outer2 = 42 * 42
    bg_mask = [[False] * w for _ in range(h)]
    q = deque()

    for x in range(w):
        for y in (0, h - 1):
            r, g, b, a = px[x, y]
            if a < 128 or color_dist2((r, g, b), bg_rgb) <= tol_outer2:
                if not bg_mask[y][x]:
                    bg_mask[y][x] = True
                    q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, a = px[x, y]
            if a < 128 or color_dist2((r, g, b), bg_rgb) <= tol_outer2:
                if not bg_mask[y][x]:
                    bg_mask[y][x] = True
                    q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg_mask[ny][nx]:
                r, g, b, a = px[nx, ny]
                if a < 128 or color_dist2((r, g, b), bg_rgb) <= tol_outer2:
                    bg_mask[ny][nx] = True
                    q.append((nx, ny))

    # 2) Clear trapped interior background pockets (e.g., between legs/arms)
    # Tighter tolerance (26 RGB Euclidean) and minimum pocket size so blue shorts stay untouched
    tol_inner2 = 26 * 26
    visited = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if bg_mask[y][x] or visited[y][x]:
                continue
            r, g, b, a = px[x, y]
            if color_dist2((r, g, b), bg_rgb) <= tol_inner2:
                comp = []
                iq = deque([(x, y)])
                visited[y][x] = True
                while iq:
                    cx, cy = iq.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h and not bg_mask[ny][nx] and not visited[ny][nx]:
                            nr, ng, nb, na = px[nx, ny]
                            if color_dist2((nr, ng, nb), bg_rgb) <= tol_inner2:
                                visited[ny][nx] = True
                                iq.append((nx, ny))
                if len(comp) >= 24:
                    for cx, cy in comp:
                        bg_mask[cy][cx] = True

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if not bg_mask[y][x]:
                r, g, b, a = px[x, y]
                if a >= 128:
                    opx[x, y] = (r, g, b, 255)
    return out


def extract_16_frames(rgba):
    """Extracts 16 sprite frames in row-major order using island detection + 4x4 fallback."""
    w, h = rgba.size
    px = rgba.load()

    # Connected components (8-connected) on downsampled 2x mask for speed if large
    step = 2 if max(w, h) >= 512 else 1
    gw, gh = w // step, h // step
    fg = [[False] * gw for _ in range(gh)]
    for gy in range(gh):
        sy = gy * step
        for gx in range(gw):
            sx = gx * step
            if px[sx, sy][3] >= 128:
                fg[gy][gx] = True

    comp_id = [[-1] * gw for _ in range(gh)]
    comps = []  # (area, minx, miny, maxx, maxy, sumx, sumy)
    for gy in range(gh):
        for gx in range(gw):
            if not fg[gy][gx] or comp_id[gy][gx] != -1:
                continue
            cid = len(comps)
            q = deque([(gx, gy)])
            comp_id[gy][gx] = cid
            minx = maxx = gx
            miny = maxy = gy
            area = 0
            sumx = 0
            sumy = 0
            while q:
                cx, cy = q.popleft()
                area += 1
                sumx += cx
                sumy += cy
                if cx < minx: minx = cx
                if cx > maxx: maxx = cx
                if cy < miny: miny = cy
                if cy > maxy: maxy = cy
                for dy in (-1, 0, 1):
                    ny = cy + dy
                    if ny < 0 or ny >= gh:
                        continue
                    for dx in (-1, 0, 1):
                        nx = cx + dx
                        if 0 <= nx < gw and fg[ny][nx] and comp_id[ny][nx] == -1:
                            comp_id[ny][nx] = cid
                            q.append((nx, ny))
            comps.append([area, minx, miny, maxx, maxy, sumx / area, sumy / area, cid])

    # Keep substantial components
    big_comps = [c for c in comps if c[0] >= (120 // (step * step))]
    big_comps.sort(key=lambda c: c[0], reverse=True)

    if len(big_comps) < 16:
        # Fallback to strict 4x4 grid crop
        frames = []
        cw, ch = w // 4, h // 4
        for r in range(4):
            for c in range(4):
                crop = rgba.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
                bbox = crop.getbbox()
                frames.append(crop.crop(bbox) if bbox else Image.new("RGBA", (16, 16), (0, 0, 0, 0)))
        return frames

    # Top 16 largest components are the 16 character poses
    main16 = big_comps[:16]
    # Sort into 4 rows by vertical center, then left-to-right by left edge + center blend
    main16.sort(key=lambda c: c[6])
    ordered = []
    for r in range(4):
        row = main16[r * 4 : (r + 1) * 4]
        row.sort(key=lambda c: c[1])  # left edge keeps stretched-arm frame in correct column
        ordered.extend(row)

    main_cids = {c[7]: idx for idx, c in enumerate(ordered)}

    # Attach small nearby components (e.g., dodge-roll motion arcs) to nearest main body
    cid_to_frame = dict(main_cids)
    max_attach_dist = max(gw, gh) * 0.06
    for c in comps:
        cid = c[7]
        if cid in cid_to_frame or c[0] < 3:
            continue
        best_idx = -1
        best_d = 1e9
        c_cx, c_cy = c[5], c[6]
        for idx, m in enumerate(ordered):
            # Distance to main bounding box
            dx = max(m[1] - c_cx, 0, c_cx - m[3])
            dy = max(m[2] - c_cy, 0, c_cy - m[4])
            d = math.hypot(dx, dy)
            if d < best_d:
                best_d = d
                best_idx = idx
        if best_idx != -1 and best_d <= max_attach_dist:
            cid_to_frame[cid] = best_idx

    # Compute full-res bounding box for each of the 16 frames
    frame_boxes = [[w, h, 0, 0] for _ in range(16)]
    for c in comps:
        idx = cid_to_frame.get(c[7])
        if idx is None:
            continue
        b = frame_boxes[idx]
        b[0] = min(b[0], max(0, c[1] * step - step))
        b[1] = min(b[1], max(0, c[2] * step - step))
        b[2] = max(b[2], min(w, (c[3] + 1) * step + step))
        b[3] = max(b[3], min(h, (c[4] + 1) * step + step))

    # Build isolated RGBA image per frame using component ownership mask
    frames = []
    for idx in range(16):
        x0, y0, x1, y1 = frame_boxes[idx]
        if x1 <= x0 or y1 <= y0:
            frames.append(Image.new("RGBA", (16, 16), (0, 0, 0, 0)))
            continue
        fw, fh = x1 - x0, y1 - y0
        fr = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        fpx = fr.load()
        for y in range(y0, y1):
            gy = min(gh - 1, y // step)
            for x in range(x0, x1):
                gx = min(gw - 1, x // step)
                owner = cid_to_frame.get(comp_id[gy][gx])
                if owner == idx:
                    fpx[x - x0, y - y0] = px[x, y]
                elif comp_id[gy][gx] == -1 and px[x, y][3] >= 128:
                    # Check 1-cell neighborhood for edge pixels on step=2 boundary
                    for dy in (-1, 0, 1):
                        ny = gy + dy
                        if 0 <= ny < gh:
                            for dx in (-1, 0, 1):
                                nx = gx + dx
                                if 0 <= nx < gw and cid_to_frame.get(comp_id[ny][nx]) == idx:
                                    fpx[x - x0, y - y0] = px[x, y]
                                    break
        bbox = fr.getbbox()
        frames.append(fr.crop(bbox) if bbox else fr)
    return frames


def convert_sheet(png_path, out_name, frame_size=64):
    im = Image.open(png_path)
    clean = remove_background(im)
    raw_frames = extract_16_frames(clean)

    # Compute consistent scale from standing frames (idle/run/combat: indices 0..5, 8..11)
    ref_heights = sorted(raw_frames[i].size[1] for i in [0, 1, 2, 3, 8, 9, 10, 11])
    median_h = max(1, ref_heights[len(ref_heights) // 2])
    target_h = int(frame_size * 0.80)  # ~51px tall inside 64x64
    base_scale = target_h / float(median_h)

    placed_frames = []
    for idx, fr in enumerate(raw_frames):
        fw, fh = fr.size
        scale = base_scale
        # Ensure frame never exceeds 62px wide or 62px tall
        if fw * scale > frame_size - 2:
            scale = (frame_size - 2) / float(fw)
        if fh * scale > frame_size - 2:
            scale = min(scale, (frame_size - 2) / float(fh))

        nw = max(1, int(round(fw * scale)))
        nh = max(1, int(round(fh * scale)))
        # NEAREST preserves crisp dark outlines without muddy anti-aliased fringes
        resized = fr.resize((nw, nh), Image.Resampling.NEAREST)

        canvas = Image.new("RGBA", (frame_size, frame_size), (0, 0, 0, 0))
        # Center horizontally, align feet to y = frame_size - 2 (except jump frame 6 slightly raised)
        ox = (frame_size - nw) // 2
        if idx == 6:
            oy = (frame_size - nh) // 2
        else:
            oy = (frame_size - 2) - nh
        canvas.paste(resized, (ox, oy), resized)
        placed_frames.append(canvas)

    # Stack all 16 frames vertically into a single 64 x (64*16) strip
    strip_h = frame_size * len(placed_frames)
    strip_rgba = Image.new("RGBA", (frame_size, strip_h), (0, 0, 0, 0))
    for i, fr in enumerate(placed_frames):
        strip_rgba.paste(fr, (0, i * frame_size))

    # Quantize ONLY opaque pixels to 15 colors (index 0 reserved for transparent magenta)
    spx = strip_rgba.load()
    opaque_pixels = []
    for y in range(strip_h):
        for x in range(frame_size):
            r, g, b, a = spx[x, y]
            if a >= 128:
                opaque_pixels.append((r, g, b))

    if not opaque_pixels:
        raise RuntimeError(f"No visible pixels found in {png_path}")

    sample_img = Image.new("RGB", (len(opaque_pixels), 1))
    sample_img.putdata(opaque_pixels)
    quant_pal_img = sample_img.quantize(colors=15, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_pal = quant_pal_img.getpalette()[: 15 * 3]

    # Snap palette colors to GBA 5-bit RGB (multiples of 8) and reserve index 0 = magenta
    palette = [(255, 0, 255)]
    for i in range(0, len(raw_pal), 3):
        r = (raw_pal[i] // 8) * 8
        g = (raw_pal[i + 1] // 8) * 8
        b = (raw_pal[i + 2] // 8) * 8
        if (r, g, b) == (255, 0, 255):
            r = 248
        palette.append((r, g, b))
    while len(palette) < 16:
        palette.append((0, 0, 0))

    # Map every pixel cleanly to palette index 0..15 (fast nearest-color cache)
    color_cache = {}
    indexed = [[0] * frame_size for _ in range(strip_h)]
    fg_pal = palette[1:]
    for y in range(strip_h):
        row = indexed[y]
        for x in range(frame_size):
            r, g, b, a = spx[x, y]
            if a < 128:
                row[x] = 0
            else:
                key = (r >> 2, g >> 2, b >> 2)
                idx = color_cache.get(key)
                if idx is None:
                    best_i = 1
                    best_d = 10**9
                    for pi, pc in enumerate(fg_pal, start=1):
                        d = color_dist2((r, g, b), pc)
                        if d < best_d:
                            best_d = d
                            best_i = pi
                    color_cache[key] = best_i
                    idx = best_i
                row[x] = idx

    bmp_path = os.path.join(OUT_DIR, f"{out_name}.bmp")
    json_path = os.path.join(OUT_DIR, f"{out_name}.json")
    save_bmp_4bpp(bmp_path, frame_size, strip_h, indexed, palette)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"type": "sprite", "height": frame_size}, f, indent=2)
    print(f"Converted {png_path} -> {bmp_path} ({frame_size}x{strip_h}, 16 frames, 16 colors)")


def main():
    if not os.path.isdir(RAW_DIR):
        return
    for fname in sorted(os.listdir(RAW_DIR)):
        if fname.lower().endswith(".png"):
            name = os.path.splitext(fname)[0].lower()
            convert_sheet(os.path.join(RAW_DIR, fname), name, frame_size=64)


if __name__ == "__main__":
    main()
