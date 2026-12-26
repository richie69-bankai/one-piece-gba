#!/usr/bin/env python3
"""
Deterministic generator for SEA_WAVE_SPIKE assets:
  1. graphics/sea_water_swells.bmp  (256x256 uniform-brightness seamless ocean ripples, 4bpp)
  2. graphics/going_merry_pitch.bmp (64x256: 0=Level, 1=Climb, 2=Dive 100% symmetric; 3=3/4 Turn, 4bpp)
"""
import json
import struct
import numpy as np
from PIL import Image


def write_4bpp_bmp(path: str, idx_2d: np.ndarray, palette16: list[tuple[int, int, int]]) -> None:
    h, w = idx_2d.shape
    row_bytes = (w + 1) // 2
    pad = (4 - (row_bytes % 4)) % 4
    pixel_data = bytearray()
    for y in range(h - 1, -1, -1):
        row = idx_2d[y]
        for x in range(0, w, 2):
            hi = int(row[x]) & 0xF
            lo = int(row[x + 1]) & 0xF if (x + 1 < w) else 0
            pixel_data.append((hi << 4) | lo)
        pixel_data.extend(b"\x00" * pad)

    pal_data = bytearray()
    for (r, g, b) in palette16:
        pal_data.extend(struct.pack("<BBBB", b, g, r, 0))

    bf_off = 14 + 40 + len(pal_data)
    bf_size = bf_off + len(pixel_data)
    file_hdr = struct.pack("<2sIHHI", b"BM", bf_size, 0, 0, bf_off)
    info_hdr = struct.pack("<IiiHHIIiiII", 40, w, h, 1, 4, 0, len(pixel_data), 2835, 2835, 16, 16)
    with open(path, "wb") as f:
        f.write(file_hdr + info_hdr + pal_data + pixel_data)


def count_unique_8x8_tiles(idx_2d: np.ndarray) -> int:
    h, w = idx_2d.shape
    seen = set()
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            t = idx_2d[ty : ty + 8, tx : tx + 8]
            cands = (
                t.tobytes(),
                t[:, ::-1].tobytes(),
                t[::-1, :].tobytes(),
                t[::-1, ::-1].tobytes(),
            )
            seen.add(min(cands))
    return len(seen)


def build_uniform_sea_swells() -> None:
    src = Image.open("graphics/sea_water_swells.bmp")
    pal_raw = src.getpalette()[: 16 * 3]
    pal16 = [(pal_raw[i * 3], pal_raw[i * 3 + 1], pal_raw[i * 3 + 2]) for i in range(16)]
    arr = np.array(src, dtype=np.float32)

    # Extract a 64x64 seamless tileable ripple field by removing low-frequency vertical & horizontal drift
    # and blending symmetrically across tile boundaries
    tile = arr[128:192, 0:256].copy()
    # Subtract each row's smooth mean so NO vertical brightness gradient remains!
    row_mean = tile.mean(axis=1, keepdims=True)
    global_mean = 7.5
    tile = tile - row_mean + global_mean
    # Normalize per-row std slightly so ripples stay crisp everywhere
    row_std = np.maximum(tile.std(axis=1, keepdims=True), 1.0)
    tile = (tile - global_mean) * (2.6 / row_std) + global_mean

    # Make vertically seamless over 64 rows via cosine crossfade between top/bottom 16 rows
    out64 = tile.copy()
    for y in range(16):
        alpha = 0.5 * (1.0 - np.cos(np.pi * y / 16.0))
        out64[y] = alpha * tile[y] + (1.0 - alpha) * tile[63 - y]
        out64[63 - y] = alpha * tile[63 - y] + (1.0 - alpha) * tile[y]

    # Quantize to 1..15 (never index 0!)
    q64 = np.clip(np.round(out64), 1, 15).astype(np.uint8)
    # Tile 4x vertically -> 256x256
    q256 = np.tile(q64, (4, 1))

    write_4bpp_bmp("graphics/sea_water_swells.bmp", q256, pal16)
    with open("graphics/sea_water_swells.json", "w") as f:
        json.dump({"type": "regular_bg", "bpp_mode": "bpp_4"}, f, indent=4)
        f.write("\n")

    rm = q256.mean(axis=1)
    n_tiles = count_unique_8x8_tiles(q256)
    print(f"sea_water_swells.bmp: 256x256, row_mean=[{rm.min():.2f}..{rm.max():.2f}], unique_tiles={n_tiles}")


def symmetrize_frame(frame: np.ndarray) -> np.ndarray:
    """Enforce exact horizontal left-right mirror symmetry around x=31.5."""
    out = frame.copy()
    # Mirror left half (0..31) onto right half (63..32) for 100% deterministic symmetry
    out[:, 32:] = out[:, 31::-1]
    return out


def warp_vertical(frame: np.ndarray, scale_y: float, shift_y: float, clip_bot: int = 62) -> np.ndarray:
    """Nearest-neighbor vertical foreshortening anchored near waterline (y=58)."""
    h, w = frame.shape
    out = np.zeros_like(frame)
    anchor_y = 58.0
    for y in range(h):
        if y > clip_bot:
            continue
        sy = int(round((y - (anchor_y + shift_y)) / scale_y + anchor_y))
        if 0 <= sy < h:
            out[y, :] = frame[sy, :]
    return out


def build_merry_pitch_sheet() -> None:
    gmp = Image.open("graphics/going_merry_pitch.bmp")
    gmp_pal_raw = gmp.getpalette()[: 16 * 3]
    pal16 = [(gmp_pal_raw[i * 3], gmp_pal_raw[i * 3 + 1], gmp_pal_raw[i * 3 + 2]) for i in range(16)]
    gmp_arr = np.array(gmp, dtype=np.uint8)

    # Frame 0: Clean dead-center rear view, 100% horizontally symmetrized
    f0 = symmetrize_frame(gmp_arr[0:64, 0:64])

    # Frame 1 (Climb - Bow Up): stern sunk 4-5px deeper (clipped at y=57), upper sail/mast shifted up
    f1 = symmetrize_frame(warp_vertical(f0, scale_y=1.06, shift_y=3.0, clip_bot=57))

    # Frame 2 (Dive - Bow Down): stern raised 3-4px higher, mast/sail compressed downward (~0.88x)
    f2 = symmetrize_frame(warp_vertical(f0, scale_y=0.88, shift_y=-4.0, clip_bot=60))

    # Frame 3 (Turn - 3/4 Rear): clean 3/4 frame from original going_merry.bmp Frame 1 (strip bottom foam)
    gm = Image.open("graphics/going_merry.bmp").convert("RGBA")
    gm_f1 = np.array(gm.crop((0, 64, 64, 128)))
    # Strip any baked foam collar in bottom rows (y >= 56) where bright cyan/white sits on hull bottom
    r, g, b, a = gm_f1[:, :, 0], gm_f1[:, :, 1], gm_f1[:, :, 2], gm_f1[:, :, 3]
    foam = (np.arange(64)[:, None] >= 55) & (b.astype(int) > 175) & (g.astype(int) > 175)
    # Also check palette index 0 in original indexed going_merry.bmp
    gm_idx = np.array(Image.open("graphics/going_merry.bmp"))[64:128, :]
    opaque_f3 = (gm_idx > 0) & (~foam)

    pal_arr = np.array(pal16[1:], dtype=np.int32)
    f3 = np.zeros((64, 64), dtype=np.uint8)
    op_rgb = gm_f1[opaque_f3][:, :3].astype(np.int32)
    dists = ((op_rgb[:, None, :] - pal_arr[None, :, :]) ** 2).sum(axis=2)
    f3[opaque_f3] = (np.argmin(dists, axis=1) + 1).astype(np.uint8)

    # Verify 100% left-right symmetry on Frames 0, 1, 2
    for idx, fr in enumerate((f0, f1, f2)):
        assert np.array_equal(fr, fr[:, ::-1]), f"Frame {idx} is not 100% symmetric!"

    strip = np.vstack([f0, f1, f2, f3])
    write_4bpp_bmp("graphics/going_merry_pitch.bmp", strip, pal16)
    with open("graphics/going_merry_pitch.json", "w") as f:
        json.dump({"type": "sprite", "height": 64, "bpp_mode": "bpp_4"}, f, indent=4)
        f.write("\n")

    print("going_merry_pitch.bmp: 64x256, Frames 0/1/2 100% symmetric, Frame 3 clean 3/4 turn")


if __name__ == "__main__":
    build_uniform_sea_swells()
    build_merry_pitch_sheet()
