#!/usr/bin/env python3
"""Reusable Two-Phase Hybrid GBA Map Pipeline (Pillow + NumPy).

Converts clean 3/4 top-down pixel-art island maps into hardware-compliant
Butano/grit GBA 4bpp multi-palette regular_bg assets (Phase 1), then generates
11x9-BFS-verified collision bitmasks, optional Priority 1 foreground overhangs,
and visual verification previews (Phase 2).

PHASE 1 — GBA 4bpp Quantization & Tile Deduplication:
  1. Crisp pixel-art alignment to 512x512 (64x64 grid of 8x8 tiles) using
     mode-box medoid selection (or pure Image.NEAREST) with zero soft blur.
  2. Exact GBA 15-bit RGB snapping ((c >> 3) << 3).
  3. Tile-aware multi-bank 4bpp palette quantization (default 9 banks x 16
     colors = 144 colors, index 0 of every bank reserved for TRANS_KEY
     (255, 0, 255)) via K-Means++ regional seeding + iterative Tile-Palette EM
     with zero heavy dithering.
  4. Exact 8x8 tile deduplication across identity, H-flip, V-flip, and HV-flip
     orientations, followed by iterative lowest-MSE pairwise merging and final
     globally-optimal Voronoi reassignment until unique_tiles <= --max-tiles.
  5. Writes Butano-ready indexed .bmp + .json sidecar, Phase 1 state cache
     (.npz), and a side-by-side comparison preview PNG.

PHASE 2 — Collision, Optional Priority 1 FG Overhangs & 11x9 BFS Verification:
  1. Generates a 64x64 tile collision grid (1 = solid, 0 = walkable) combining
     automatic multi-cue terrain/water/cliff/hazard/structure classification
     with optional per-island JSON region overrides (--config).
  2. Optionally extracts elevated Priority 1 Foreground overhangs (arches,
     roof eaves, canopies) into <name>_fg.bmp + .json sharing the exact same
     4bpp palette and respecting the combined <= 1,216 dual-layer tile cap.
  3. Packs collision into Butano C++ `constexpr unsigned long long COLL_*[64]`
     compatible with `map_box_walkable(grid, wx, wy, 5, 4)` (11x9 hitbox),
     runs 1-tile BFS + strict 11x9 8-way sliding BFS, optionally seals
     unreachable noise pockets, and outputs a visual collision overlay preview.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import os
import struct
import sys
import time
from collections import deque
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw

TRANS_KEY = (255, 0, 255)
PERCEPTUAL_W = np.array([2.0, 4.0, 3.0], dtype=np.float32)
PERCEPTUAL_SQRT_W = np.sqrt(PERCEPTUAL_W).astype(np.float32)

# Highlight protection: preserve pure white and near-white colors in palette
# GBA 15-bit snapped white = (248, 248, 248), near-white threshold for protection
HIGHLIGHT_LUM_THRESHOLD = 220  # Luminance above which colors are considered highlights
HIGHLIGHT_CHROMA_MAX = 24      # Max chroma (max-min) for a color to be considered neutral highlight
MAX_DUAL_LAYER_TILES = 1216


# ==============================================================================
# LOW-LEVEL GBA 4BPP / BMP / HARDWARE VERIFICATION HELPERS
# ==============================================================================
def snap_gba_15bit(arr: np.ndarray) -> np.ndarray:
    """Snap RGB values to exact GBA 15-bit BGR555 channel precision."""
    return ((arr.astype(np.uint8) >> 3) << 3).astype(np.uint8)


def write_bmp_8bpp(
    path: str,
    indices: np.ndarray,
    width: int,
    height: int,
    palette_rgb: Sequence[Tuple[int, int, int]],
) -> None:
    """Write uncompressed 8-bit indexed BMP (Butano bpp_4_manual regular_bg)."""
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
        40,
        width,
        height,
        1,
        8,
        0,
        img_size,
        2835,
        2835,
        256,
        256,
    )

    pal_bytes = bytearray()
    for r, g, b in pal:
        pal_bytes.extend((int(b) & 0xFF, int(g) & 0xFF, int(r) & 0xFF, 0))

    idx_2d = np.ascontiguousarray(indices.reshape(height, width), dtype=np.uint8)
    rows = bytearray()
    for y in range(height - 1, -1, -1):
        rows.extend(idx_2d[y].tobytes())
        if pad:
            rows.extend(pad)

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(file_header)
        f.write(info_header)
        f.write(pal_bytes)
        f.write(rows)


def write_butano_json(path: str, colors_count: int) -> None:
    """Write Butano regular_bg bpp_4_manual JSON descriptor."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as jf:
        json.dump(
            {
                "type": "regular_bg",
                "bpp_mode": "bpp_4_manual",
                "colors_count": int(colors_count),
            },
            jf,
            indent=4,
        )


def canonical_4bit_key(tile_8x8: np.ndarray) -> Tuple[bytes, int]:
    """Return (canonical_key_bytes, flip_code) over {0:id, 1:H, 2:V, 3:HV}."""
    t = tile_8x8
    variants = (
        t.tobytes(),
        t[:, ::-1].tobytes(),
        t[::-1, :].tobytes(),
        t[::-1, ::-1].tobytes(),
    )
    best_f = 0
    best_b = variants[0]
    for f in range(1, 4):
        if variants[f] < best_b:
            best_b = variants[f]
            best_f = f
    return best_b, best_f


def apply_flip_2d(tile_8x8: np.ndarray, flip_code: int) -> np.ndarray:
    """Apply flip_code in {0:id, 1:H, 2:V, 3:HV} to an 8x8 tile array."""
    if flip_code == 0:
        return tile_8x8
    if flip_code == 1:
        return tile_8x8[:, ::-1]
    if flip_code == 2:
        return tile_8x8[::-1, :]
    return tile_8x8[::-1, ::-1]


def verify_gba_4bpp_bmp(
    indices_2d: np.ndarray,
    palette_rgb: Sequence[Tuple[int, int, int]],
    num_banks: int,
    max_tiles: int,
    label: str = "BG",
) -> int:
    """Strictly verify GBA 4bpp multi-bank constraints and return canonical tile count."""
    h, w = indices_2d.shape
    assert w % 8 == 0 and h % 8 == 0, f"{label}: dimensions {w}x{h} not 8px-aligned!"
    assert len(palette_rgb) == num_banks * 16, f"{label}: palette size mismatch!"
    for b in range(num_banks):
        assert tuple(palette_rgb[b * 16]) == TRANS_KEY, (
            f"{label}: Bank {b} index 0 must be TRANS_KEY {TRANS_KEY}!"
        )
        for k in range(1, 16):
            r, g, bl = palette_rgb[b * 16 + k]
            assert (r & 7) == 0 and (g & 7) == 0 and (bl & 7) == 0, (
                f"{label}: Bank {b} slot {k} color {(r, g, bl)} is not 15-bit GBA snapped!"
            )

    gh, gw = h // 8, w // 8
    tiles = indices_2d.reshape(gh, 8, gw, 8).transpose(0, 2, 1, 3)  # (gh, gw, 8, 8)
    banks = tiles >> 4
    uniform = np.all(banks == banks[:, :, :1, :1], axis=(2, 3))
    if not np.all(uniform):
        bad = np.argwhere(~uniform)[0]
        raise AssertionError(
            f"{label}: mixed 4bpp palette banks inside tile ({bad[1]}, {bad[0]})!"
        )
    max_bank = int(banks.max())
    assert max_bank < num_banks, f"{label}: bank {max_bank} >= {num_banks}!"

    local = (tiles & 0x0F).reshape(-1, 8, 8)
    unique_shapes = set()
    for i in range(local.shape[0]):
        key, _ = canonical_4bit_key(local[i])
        unique_shapes.add(key)

    tile_count = len(unique_shapes)
    assert tile_count <= max_tiles, (
        f"{label}: unique canonical 4bpp tiles {tile_count} exceeds cap {max_tiles}!"
    )
    return tile_count


# ==============================================================================
# PHASE 1: CRISP GRID ALIGNMENT, 4BPP MULTI-BANK QUANTIZATION & TILE MERGING
# ==============================================================================
def align_to_grid(
    img: Image.Image,
    target_size: int = 512,
    resample_mode: str = "mode-box",
) -> np.ndarray:
    """Resize input image to target_size x target_size with crisp pixel alignment.

    Modes:
      - 'nearest': Pure Image.NEAREST sampling (zero blur).
      - 'mode-box': Supersamples via NEAREST to an exact integer multiple of
        target_size, snaps subpixels to 15-bit RGB, and selects a single crisp
        actual source pixel per cell (perceptual medoid with dark-ink outline
        preservation) — zero soft blur or anti-aliased halos.
    """
    rgb = img.convert("RGB")
    w, h = rgb.size

    if w == target_size and h == target_size:
        return snap_gba_15bit(np.asarray(rgb, dtype=np.uint8))

    if resample_mode == "nearest":
        resized = rgb.resize((target_size, target_size), Image.Resampling.NEAREST)
        return snap_gba_15bit(np.asarray(resized, dtype=np.uint8))

    # Mode-box crisp pixel alignment (zero blending!)
    scale = max(2, min(4, int(round(min(w, h) / float(target_size)))))
    sup_size = target_size * scale
    sup = np.asarray(
        rgb.resize((sup_size, sup_size), Image.Resampling.NEAREST),
        dtype=np.uint8,
    )
    # Shape: (target_size, target_size, scale*scale, 3)
    blocks = (
        sup.reshape(target_size, scale, target_size, scale, 3)
        .transpose(0, 2, 1, 3, 4)
        .reshape(target_size, target_size, scale * scale, 3)
    )
    snapped = snap_gba_15bit(blocks)
    n_sub = scale * scale

    # Perceptual luminance per subpixel
    lum = (
        0.299 * snapped[..., 0]
        + 0.587 * snapped[..., 1]
        + 0.114 * snapped[..., 2]
    )  # (H, W, n_sub)

    # Compute exact 15-bit mode per cell when a color appears >= ceil(n_sub * 0.35),
    # else pick the actual subpixel closest to the cell's component median (medoid).
    # Also preserve crisp dark-ink outlines if >= 35% of the cell is dark ink
    # bordering bright fill (prevents thin 1px pixel-art outlines from dropping out).
    med = np.median(snapped.astype(np.float32), axis=2)  # (H, W, 3)
    diff = snapped.astype(np.float32) - med[:, :, None, :]
    d2 = (
        2.0 * diff[..., 0] ** 2
        + 4.0 * diff[..., 1] ** 2
        + 3.0 * diff[..., 2] ** 2
    )
    medoid_idx = np.argmin(d2, axis=2)  # (H, W)

    # Check dark-ink contour preservation
    dark_mask = lum < 64.0
    dark_frac = dark_mask.mean(axis=2)
    lum_span = lum.max(axis=2) - lum.min(axis=2)
    keep_ink = (dark_frac >= 0.34) & (lum_span >= 68.0)

    # For ink cells, pick the median-dark pixel inside the cell (actual pixel, crisp!)
    dark_lum = np.where(dark_mask, lum, 999.0)
    ink_idx = np.argmin(dark_lum, axis=2)

    chosen_idx = np.where(keep_ink, ink_idx, medoid_idx)
    yy, xx = np.indices((target_size, target_size))
    out = snapped[yy, xx, chosen_idx]
    return out.astype(np.uint8)


def _weighted_kmeans_15bit(
    colors_rgb: np.ndarray,
    weights: np.ndarray,
    k: int,
    rng: np.random.Generator,
    n_iter: int = 12,
    protect_highlights: bool = True,
) -> np.ndarray:
    """Weighted K-Means++ in perceptual RGB space, snapped to 15-bit GBA RGB.

    If protect_highlights=True, pre-seeds with white/near-white anchors to preserve
    clouds, domes, and bright architectural elements from quantizing to blue/cyan.
    """
    n = colors_rgb.shape[0]
    if n == 0:
        return np.zeros((k, 3), dtype=np.uint8)

    pts = colors_rgb.astype(np.float32) * PERCEPTUAL_SQRT_W[None, :]
    w = weights.astype(np.float64)
    w = np.maximum(w, 1e-6)

    if n <= k:
        out = np.zeros((k, 3), dtype=np.uint8)
        out[:n] = snap_gba_15bit(colors_rgb)
        if n < k:
            out[n:] = out[n - 1]
        return out

    # Identify highlight colors (high luminance, low chroma) for protection
    highlight_indices = np.array([], dtype=np.int32)
    if protect_highlights:
        lum = 0.299 * colors_rgb[:, 0] + 0.587 * colors_rgb[:, 1] + 0.114 * colors_rgb[:, 2]
        chroma = colors_rgb.max(axis=1) - colors_rgb.min(axis=1)
        highlight_mask = (lum >= HIGHLIGHT_LUM_THRESHOLD) & (chroma <= HIGHLIGHT_CHROMA_MAX)
        highlight_indices = np.where(highlight_mask)[0]

    # Deterministic K-Means++ seeding: start from darkest/most-weighted anchor
    # so dark outlines always get a clean anchor, then furthest weighted points.
    lum = 0.299 * colors_rgb[:, 0] + 0.587 * colors_rgb[:, 1] + 0.114 * colors_rgb[:, 2]
    dark_cands = np.where(lum < 72.0)[0]
    centers = np.empty((k, 3), dtype=np.float32)
    if dark_cands.size > 0:
        first_idx = int(dark_cands[np.argmax(w[dark_cands])])
    else:
        first_idx = int(np.argmax(w))
    centers[0] = pts[first_idx]

    # Pre-seed highlight anchors (white, light grey) if available and k allows
    highlight_seeds_used = 0
    if protect_highlights and highlight_indices.size > 0:
        # Sort highlights by weight (descending) and add top ones as seeds
        hl_weights = w[highlight_indices]
        hl_order = highlight_indices[np.argsort(-hl_weights)]
        for hl_idx in hl_order:
            if highlight_seeds_used >= k - 1:  # Leave at least 1 slot for normal seeding
                break
            centers[1 + highlight_seeds_used] = pts[hl_idx]
            highlight_seeds_used += 1

    # Initialize min_d2 from all current centers (dark anchor + highlight seeds)
    min_d2 = np.full(n, np.inf, dtype=np.float32)
    for c_i in range(1 + highlight_seeds_used):
        d2 = np.sum((pts - centers[c_i]) ** 2, axis=1)
        min_d2 = np.minimum(min_d2, d2)

    # Continue K-Means++ seeding from the next available slot
    for c_i in range(1 + highlight_seeds_used, k):
        probs = w * min_d2
        total = float(probs.sum())
        if total <= 1e-12:
            pick = int(rng.integers(0, n))
        else:
            # Deterministic greedy furthest-weighted-point selection gives
            # crisp, repeatable landmark accent preservation!
            pick = int(np.argmax(probs))
        centers[c_i] = pts[pick]
        new_d2 = np.sum((pts - centers[c_i]) ** 2, axis=1)
        min_d2 = np.minimum(min_d2, new_d2)

    # Lloyd refinement
    w32 = w.astype(np.float32)
    for _ in range(n_iter):
        # (n, k) squared distances
        d2 = (
            np.sum(pts ** 2, axis=1, keepdims=True)
            + np.sum(centers ** 2, axis=1)[None, :]
            - 2.0 * (pts @ centers.T)
        )
        assign = np.argmin(d2, axis=1)
        new_centers = centers.copy()
        changed = False
        for c_i in range(k):
            mask = assign == c_i
            if np.any(mask):
                wc = w32[mask]
                nc = (pts[mask] * wc[:, None]).sum(axis=0) / wc.sum()
                if np.sum((nc - centers[c_i]) ** 2) > 1e-4:
                    changed = True
                new_centers[c_i] = nc
            else:
                # Re-seed empty cluster to highest-error color
                err = w32 * d2[np.arange(n), assign]
                new_centers[c_i] = pts[int(np.argmax(err))]
                changed = True
        centers = new_centers
        if not changed:
            break

    # Convert back from perceptual space and snap to 15-bit GBA RGB
    rgb_f = np.clip(centers / PERCEPTUAL_SQRT_W[None, :], 0.0, 248.0)
    snapped = (np.round(rgb_f / 8.0).astype(np.int32) * 8).clip(0, 248).astype(np.uint8)

    # Deduplicate any identical snapped centroids by splitting highest-error colors
    seen = set()
    uniq_list = []
    for row in snapped:
        t = (int(row[0]), int(row[1]), int(row[2]))
        if t not in seen:
            seen.add(t)
            uniq_list.append(t)

    if len(uniq_list) < k:
        # Compute error against currently selected unique colors
        cur = np.array(uniq_list, dtype=np.float32) * PERCEPTUAL_SQRT_W[None, :]
        d2 = np.min(
            np.sum((pts[:, None, :] - cur[None, :, :]) ** 2, axis=2),
            axis=1,
        )
        order = np.argsort(-(w32 * d2))
        for idx in order:
            t = (
                int(colors_rgb[idx, 0]),
                int(colors_rgb[idx, 1]),
                int(colors_rgb[idx, 2]),
            )
            if t not in seen:
                seen.add(t)
                uniq_list.append(t)
                if len(uniq_list) == k:
                    break
        while len(uniq_list) < k:
            uniq_list.append(uniq_list[-1])

    out = np.array(uniq_list[:k], dtype=np.uint8)
    # Sort palette bank slots 1..15 by luminance for clean organization
    out_lum = 0.299 * out[:, 0] + 0.587 * out[:, 1] + 0.114 * out[:, 2]
    out = out[np.argsort(out_lum)]
    return out


def quantize_4bpp_multibank(
    rgb_img: np.ndarray,
    num_banks: int = 9,
    em_iters: int = 10,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, List[Tuple[int, int, int]]]:
    """Tile-aware multi-bank GBA 4bpp quantization via regional Tile-Palette EM.

    Returns:
      - tile_bank: (gh * gw,) uint8 in [0, num_banks - 1]
      - tile_local: (gh * gw, 8, 8) uint8 in [1, 15]
      - palette_rgb: list of (num_banks * 16) RGB tuples (slot 0 = TRANS_KEY)
    """
    h, w, _ = rgb_img.shape
    gh, gw = h // 8, w // 8
    n_tiles = gh * gw
    rng = np.random.default_rng(seed)

    # Slice into (n_tiles, 64, 3)
    tiles_rgb = (
        rgb_img.reshape(gh, 8, gw, 8, 3)
        .transpose(0, 2, 1, 3, 4)
        .reshape(n_tiles, 64, 3)
    )

    # Compact unique 15-bit color table across the entire image for blazingly fast EM!
    keys = (
        (tiles_rgb[..., 0].astype(np.int32) << 16)
        | (tiles_rgb[..., 1].astype(np.int32) << 8)
        | tiles_rgb[..., 2].astype(np.int32)
    )
    uniq_keys, inv_flat = np.unique(keys.reshape(-1), return_inverse=True)
    tile_cid = inv_flat.reshape(n_tiles, 64)
    n_uniq = uniq_keys.shape[0]
    uniq_rgb = np.stack(
        [
            ((uniq_keys >> 16) & 0xFF).astype(np.uint8),
            ((uniq_keys >> 8) & 0xFF).astype(np.uint8),
            (uniq_keys & 0xFF).astype(np.uint8),
        ],
        axis=1,
    )
    uniq_pts = uniq_rgb.astype(np.float32) * PERCEPTUAL_SQRT_W[None, :]

    # Compute rich per-tile regional color signatures for K-Means++ initialization:
    # combine mean perceptual RGB + high-chroma pixel RGB + luminance spread so
    # ocean, rock/ice, stone, coral/candy, foliage, and landmark accents separate cleanly!
    tiles_f = tiles_rgb.astype(np.float32)
    mean_rgb = tiles_f.mean(axis=1)  # (n_tiles, 3)
    chroma = tiles_f.max(axis=2) - tiles_f.min(axis=2)  # (n_tiles, 64)
    top_c_idx = np.argmax(chroma, axis=1)
    peak_rgb = tiles_f[np.arange(n_tiles), top_c_idx]
    feat = np.concatenate(
        [
            mean_rgb * PERCEPTUAL_SQRT_W[None, :],
            0.55 * peak_rgb * PERCEPTUAL_SQRT_W[None, :],
        ],
        axis=1,
    )  # (n_tiles, 6)

    # Deterministic furthest-point seeding for initial tile bank clusters
    centers = np.empty((num_banks, feat.shape[1]), dtype=np.float32)
    # Start with median-chroma tile (usually dominant ocean/terrain)
    centers[0] = feat[int(np.argmin(np.sum((feat - feat.mean(axis=0)) ** 2, axis=1)))]
    min_d2 = np.sum((feat - centers[0]) ** 2, axis=1)
    for b in range(1, num_banks):
        pick = int(np.argmax(min_d2))
        centers[b] = feat[pick]
        min_d2 = np.minimum(min_d2, np.sum((feat - centers[b]) ** 2, axis=1))

    # Run 6 quick K-Means steps on tile signatures to get balanced initial banks
    for _ in range(6):
        d2 = (
            np.sum(feat ** 2, axis=1, keepdims=True)
            + np.sum(centers ** 2, axis=1)[None, :]
            - 2.0 * (feat @ centers.T)
        )
        tile_bank = np.argmin(d2, axis=1).astype(np.uint8)
        for b in range(num_banks):
            m = tile_bank == b
            if np.any(m):
                centers[b] = feat[m].mean(axis=0)

    # Tile-Palette EM alternating optimization
    bank_palettes = np.zeros((num_banks, 15, 3), dtype=np.uint8)
    prev_bank = None

    for it in range(em_iters):
        # M-step: fit 15 crisp GBA colors per bank using sublinear frequency weighting
        for b in range(num_banks):
            t_idx = np.where(tile_bank == b)[0]
            if t_idx.size == 0:
                # Re-seed empty bank from highest-error tiles
                if it > 0:
                    worst = np.argsort(-best_tile_err)[:32]
                    t_idx = worst
                else:
                    t_idx = np.array([b % n_tiles])
            cids = tile_cid[t_idx].reshape(-1)
            counts = np.bincount(cids, minlength=n_uniq)
            nz = np.where(counts > 0)[0]
            # Sublinear count weighting (c ** 0.55) preserves both smooth ramps AND crisp accents/ink!
            sub_w = counts[nz].astype(np.float64) ** 0.55
            bank_palettes[b] = _weighted_kmeans_15bit(
                uniq_rgb[nz], sub_w, 15, rng, n_iter=10, protect_highlights=True
            )

        # E-step: exact vectorized error of every tile under every bank!
        bank_err = np.empty((num_banks, n_tiles), dtype=np.float32)
        bank_u_idx = np.empty((num_banks, n_uniq), dtype=np.uint8)
        for b in range(num_banks):
            bp = bank_palettes[b].astype(np.float32) * PERCEPTUAL_SQRT_W[None, :]  # (15, 3)
            # Distance from every unique color to each of the 15 colors in bank b
            d2 = (
                np.sum(uniq_pts ** 2, axis=1, keepdims=True)
                + np.sum(bp ** 2, axis=1)[None, :]
                - 2.0 * (uniq_pts @ bp.T)
            )
            d2 = np.maximum(d2, 0.0)
            best_c = np.argmin(d2, axis=1)
            min_err_u = d2[np.arange(n_uniq), best_c]
            bank_u_idx[b] = (best_c + 1).astype(np.uint8)  # local index 1..15!
            # Sum pixel errors over each 8x8 tile
            bank_err[b] = min_err_u[tile_cid].sum(axis=1)

        new_bank = np.argmin(bank_err, axis=0).astype(np.uint8)
        best_tile_err = bank_err[new_bank, np.arange(n_tiles)]

        # Gentle spatial tie-breaker on final 2 iterations: if a neighbor's bank
        # is within 2.5% error, adopt it to eliminate bank-seam flicker across flat areas
        if it >= em_iters - 2:
            nb_grid = new_bank.reshape(gh, gw)
            smoothed = nb_grid.copy()
            for ty in range(gh):
                for tx in range(gw):
                    t_i = ty * gw + tx
                    cur_b = int(nb_grid[ty, tx])
                    cur_e = float(bank_err[cur_b, t_i])
                    if cur_e <= 1e-3:
                        continue
                    nbrs = []
                    if tx > 0:
                        nbrs.append(int(nb_grid[ty, tx - 1]))
                    if tx + 1 < gw:
                        nbrs.append(int(nb_grid[ty, tx + 1]))
                    if ty > 0:
                        nbrs.append(int(nb_grid[ty - 1, tx]))
                    if ty + 1 < gh:
                        nbrs.append(int(nb_grid[ty + 1, tx]))
                    for cand_b in set(nbrs):
                        if cand_b != cur_b and bank_err[cand_b, t_i] <= cur_e * 1.025:
                            if nbrs.count(cand_b) >= 2:
                                smoothed[ty, tx] = cand_b
                                break
            new_bank = smoothed.reshape(-1)

        if prev_bank is not None and np.array_equal(new_bank, prev_bank):
            tile_bank = new_bank
            break
        prev_bank = new_bank.copy()
        tile_bank = new_bank

    # Build final 144-color (or num_banks*16) palette list + local 4-bit tiles
    palette_rgb: List[Tuple[int, int, int]] = []
    for b in range(num_banks):
        palette_rgb.append(TRANS_KEY)
        for k in range(15):
            r, g, bl = bank_palettes[b, k]
            palette_rgb.append((int(r), int(g), int(bl)))

    tile_local = np.empty((n_tiles, 64), dtype=np.uint8)
    for b in range(num_banks):
        m = tile_bank == b
        if np.any(m):
            tile_local[m] = bank_u_idx[b][tile_cid[m]]

    return tile_bank, tile_local.reshape(n_tiles, 8, 8), palette_rgb


def dedup_and_merge_tiles(
    orig_rgb_512: np.ndarray,
    tile_bank: np.ndarray,
    tile_local: np.ndarray,
    palette_rgb: Sequence[Tuple[int, int, int]],
    max_tiles: int = 960,
    lloyd_iters: int = 8,
    border_weight: float = 0.70,
    variance_weight: float = 1.50,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, float]]:
    """Deduplicate 8x8 tiles (H/V/HV flips) and optimize to <= max_tiles.

    Exploits true GBA 4bpp hardware tile sharing (4-bit tile patterns shared
    across luminance-ordered palette banks with H/V/HV screenblock flips):
      1. Exact H/V/HV-flip deduplication on 4-bit tile shapes.
      2. Iterative lowest-MSE Ward pairwise merging weighted by per-tile color
         variance & edge detail (merging flat water/sand/pavement first so
         buildings, stairs, waterwheels, and palace roofs stay crisp).
      3. Exact discrete 4-flip Cross-Bank Lloyd + Utility-Swap (LBG) refinement:
         - Reassigns every map tile to its globally optimal (codebook shape, flip, bank)
           against the original 15-bit-snapped target RGB.
         - Optimizes every 8x8 codebook tile pixel-by-pixel over local indices 1..15
           to strictly minimize true perceptual RGB MSE.
         - Swaps redundant low-removal-cost codebook tiles for highest-error tiles
           whenever net MSE strictly decreases.

    Returns:
      - final_indices_2d: (H, W) uint8 indexed BMP array (bank*16 + local)
      - final_rgb_2d: (H, W, 3) uint8 reconstructed RGB image
      - stats: dict of tile counts, PSNR, and MSE metrics
    """
    h, w, _ = orig_rgb_512.shape
    gh, gw = h // 8, w // 8
    n_tiles = gh * gw
    num_banks = len(palette_rgb) // 16

    pal_arr = np.array(palette_rgb, dtype=np.uint8)
    bank_pal_pts = (
        pal_arr.astype(np.float32) * PERCEPTUAL_SQRT_W[None, :]
    ).reshape(num_banks, 16, 3)
    bp15 = bank_pal_pts[:, 1:16, :]  # (B, 15, 3)

    orig_tiles_rgb = (
        orig_rgb_512.reshape(gh, 8, gw, 8, 3)
        .transpose(0, 2, 1, 3, 4)
        .reshape(n_tiles, 64, 3)
    )
    orig_pts = orig_tiles_rgb.astype(np.float32) * PERCEPTUAL_SQRT_W[None, None, :]
    T_flat = orig_pts.reshape(n_tiles, 192)
    T_norm = np.sum(T_flat ** 2, axis=1)

    # Spatial border weight + variance/edge-detail weight:
    # Low-variance flat water/sand/pavement tiles get lower importance so they
    # cluster first, preserving dedicated tiles for high-detail roofs, stairs,
    # waterwheels, and architectural linework.
    ys, xs = np.indices((gh, gw))
    nx = (xs - (gw - 1) * 0.5) / max(1.0, gw * 0.5)
    ny = (ys - (gh - 1) * 0.5) / max(1.0, gh * 0.5)
    rad = np.hypot(nx, ny).reshape(-1)
    spatial_w = np.where(rad <= 0.88, 1.0, float(border_weight)).astype(np.float64)

    if variance_weight > 0.0:
        t8 = orig_pts.reshape(n_tiles, 8, 8, 3)
        tile_std = np.sqrt(np.mean(np.var(orig_pts, axis=1), axis=1))
        dx_e = np.mean(np.abs(t8[:, :, 1:, :] - t8[:, :, :-1, :]), axis=(1, 2, 3))
        dy_e = np.mean(np.abs(t8[:, 1:, :, :] - t8[:, :-1, :, :]), axis=(1, 2, 3))
        detail = 0.55 * tile_std + 0.45 * (dx_e + dy_e)
        med = float(np.median(detail)) + 1e-5
        norm_det = np.clip(detail / med, 0.0, 2.5)
        # Flat tiles (norm_det ~ 0..0.3) -> ~0.30..0.55; high-detail tiles -> ~1.4..2.4
        detail_w = 0.30 + (0.70 * float(variance_weight)) * np.power(norm_det, 0.85)
        tile_importance = (spatial_w * detail_w).astype(np.float64)
    else:
        tile_importance = spatial_w

    # 1. Exact H/V/HV-flip deduplication on 4-bit canonical patterns
    canon_map: Dict[bytes, int] = {}
    shapes: List[np.ndarray] = []
    shape_banks: List[int] = []
    shape_weights: List[float] = []

    for i in range(n_tiles):
        ck, fl = canonical_4bit_key(tile_local[i])
        sid = canon_map.get(ck)
        if sid is None:
            sid = len(shapes)
            canon_map[ck] = sid
            shapes.append(apply_flip_2d(tile_local[i], fl).copy())
            shape_banks.append(int(tile_bank[i]))
            shape_weights.append(float(tile_importance[i]))
        else:
            shape_weights[sid] += float(tile_importance[i])

    m_shapes = len(shapes)
    raw_unique_4bpp = m_shapes
    merges_done = 0

    if m_shapes <= max_tiles:
        # Already within tile budget: lossless output!
        final_tiles_idx = (
            tile_bank[:, None, None].astype(np.uint8) * 16 + tile_local
        )
        final_indices_2d = (
            final_tiles_idx.reshape(gh, gw, 8, 8)
            .transpose(0, 2, 1, 3)
            .reshape(h, w)
            .astype(np.uint8)
        )
        final_rgb_2d = pal_arr[final_indices_2d]
        err_rgb = final_rgb_2d.astype(np.float64) - orig_rgb_512.astype(np.float64)
        rgb_mse = float(np.mean(err_rgb ** 2))
        psnr = 99.99 if rgb_mse <= 1e-9 else float(10.0 * math.log10((255.0 ** 2) / rgb_mse))
        return (
            final_indices_2d,
            final_rgb_2d,
            {
                "total_map_tiles": int(n_tiles),
                "raw_unique_4bpp_tiles": int(raw_unique_4bpp),
                "merges_performed": 0,
                "final_unique_4bpp_tiles": int(raw_unique_4bpp),
                "max_tiles": int(max_tiles),
                "rgb_mse": round(rgb_mse, 3),
                "psnr_db": round(psnr, 2),
            },
        )

    # 2. Iterative Lowest-MSE Ward Pairwise Merging (4-flip exact perceptual RGB MSE)
    X_flips = np.empty((m_shapes, 4, 192), dtype=np.float32)
    weights = np.array(shape_weights, dtype=np.float64)
    for s in range(m_shapes):
        t4 = shapes[s]
        b0 = shape_banks[s]
        for f in range(4):
            tf = apply_flip_2d(t4, f)
            X_flips[s, f] = bank_pal_pts[b0, tf].reshape(-1)

    X0 = X_flips[:, 0, :]
    norms = np.sum(X0 ** 2, axis=1)
    mse_mat = np.full((m_shapes, m_shapes), np.inf, dtype=np.float32)
    for f in range(4):
        Xf = X_flips[:, f, :]
        d2 = norms[:, None] + norms[None, :] - 2.0 * (X0 @ Xf.T)
        np.maximum(d2, 0.0, out=d2)
        d2 *= 1.0 / 64.0
        np.minimum(mse_mat, d2, out=mse_mat)
    np.minimum(mse_mat, mse_mat.T, out=mse_mat)
    np.fill_diagonal(mse_mat, np.inf)

    active = np.ones(m_shapes, dtype=bool)
    n_active = m_shapes
    nn_idx = np.argmin(mse_mat, axis=1)
    nn_mse = mse_mat[np.arange(m_shapes), nn_idx]

    heap: List[Tuple[float, int, int]] = []
    for i in range(m_shapes):
        j = int(nn_idx[i])
        ward = (weights[i] * weights[j]) / (weights[i] + weights[j])
        heapq.heappush(heap, (float(nn_mse[i]) * ward, i, j))

    while n_active > max_tiles and heap:
        cost, i, j = heapq.heappop(heap)
        if not active[i]:
            continue
        if not active[j] or nn_idx[i] != j:
            row = mse_mat[i]
            best_j = int(np.argmin(row))
            if not np.isfinite(row[best_j]):
                continue
            nn_idx[i] = best_j
            nn_mse[i] = row[best_j]
            ward = (weights[i] * weights[best_j]) / (weights[i] + weights[best_j])
            heapq.heappush(heap, (float(nn_mse[i]) * ward, i, best_j))
            continue

        ward = (weights[i] * weights[j]) / (weights[i] + weights[j])
        true_cost = float(mse_mat[i, j]) * ward
        if true_cost > cost * 1.0001 + 1e-6:
            heapq.heappush(heap, (true_cost, i, j))
            continue

        drop, keep = (i, j) if weights[i] <= weights[j] else (j, i)
        active[drop] = False
        mse_mat[:, drop] = np.inf
        mse_mat[drop, :] = np.inf
        weights[keep] += weights[drop]
        n_active -= 1
        merges_done += 1

    codebook = np.stack([shapes[s] for s in np.where(active)[0]], axis=0)  # (K, 8, 8)
    k_cb = codebook.shape[0]
    cur_bank = tile_bank.copy()

    def _assign_codebook(
        cb: np.ndarray,
        banks_arr: np.ndarray,
        search_all_banks: bool,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        cb_flips = np.stack(
            [cb, cb[:, :, ::-1], cb[:, ::-1, :], cb[:, ::-1, ::-1]],
            axis=1,
        ).reshape(k_cb * 4, 64)
        best_err = np.full(n_tiles, np.inf, dtype=np.float32)
        second_err = np.full(n_tiles, np.inf, dtype=np.float32)
        best_kf = np.zeros(n_tiles, dtype=np.int32)
        best_b = banks_arr.copy()

        if search_all_banks:
            for b in range(num_banks):
                P = bank_pal_pts[b, cb_flips].reshape(k_cb * 4, 192)
                P_norm = np.sum(P ** 2, axis=1)
                for s0 in range(0, n_tiles, 512):
                    s1 = min(n_tiles, s0 + 512)
                    d2 = T_norm[s0:s1, None] + P_norm[None, :] - 2.0 * (T_flat[s0:s1] @ P.T)
                    np.maximum(d2, 0.0, out=d2)
                    idx = np.argmin(d2, axis=1)
                    val = d2[np.arange(s1 - s0), idx]
                    imp = val < best_err[s0:s1]
                    if np.any(imp):
                        sel = np.where(imp)[0] + s0
                        second_err[sel] = np.minimum(second_err[sel], best_err[sel])
                        best_err[sel] = val[imp]
                        best_kf[sel] = idx[imp]
                        best_b[sel] = b
                    not_imp = ~imp
                    if np.any(not_imp):
                        sel2 = np.where(not_imp)[0] + s0
                        second_err[sel2] = np.minimum(second_err[sel2], val[not_imp])
            return cb_flips, best_kf, best_b, best_err, second_err

        for b in range(num_banks):
            t_idx = np.where(banks_arr == b)[0]
            if t_idx.size == 0:
                continue
            P = bank_pal_pts[b, cb_flips].reshape(k_cb * 4, 192)
            P_norm = np.sum(P ** 2, axis=1)
            d2 = T_norm[t_idx, None] + P_norm[None, :] - 2.0 * (T_flat[t_idx] @ P.T)
            np.maximum(d2, 0.0, out=d2)
            d2_k = d2.reshape(t_idx.size, k_cb, 4)
            f_min = np.argmin(d2_k, axis=2)
            e_k = d2_k[np.arange(t_idx.size)[:, None], np.arange(k_cb)[None, :], f_min]
            part = np.argpartition(e_k, 1, axis=1)
            k0, k1 = part[:, 0], part[:, 1]
            e0 = e_k[np.arange(t_idx.size), k0]
            e1 = e_k[np.arange(t_idx.size), k1]
            sw = e1 < e0
            k0_f = np.where(sw, k1, k0)
            e0_f = np.where(sw, e1, e0)
            e1_f = np.where(sw, e0, e1)
            f0 = f_min[np.arange(t_idx.size), k0_f]
            best_kf[t_idx] = k0_f * 4 + f0
            best_err[t_idx] = e0_f
            second_err[t_idx] = e1_f
        return cb_flips, best_kf, best_b, best_err, second_err

    # 3. Cross-Bank Exact Discrete 4-Flip Lloyd + Utility-Swap (LBG) Refinement
    best_kf = np.zeros(n_tiles, dtype=np.int32)
    cb_flips = np.zeros((k_cb * 4, 64), dtype=np.uint8)
    for it in range(lloyd_iters):
        search_all = (it == 0) or (it == lloyd_iters // 2) or (it == lloyd_iters - 1)
        cb_flips, best_kf, cur_bank, best_err, second_err = _assign_codebook(
            codebook, cur_bank, search_all_banks=search_all
        )
        if it == lloyd_iters - 1:
            break

        best_k = best_kf // 4
        best_f = best_kf % 4
        order = np.argsort(best_k)
        sorted_k = best_k[order]
        starts = np.searchsorted(sorted_k, np.arange(k_cb))
        ends = np.searchsorted(sorted_k, np.arange(k_cb), side="right")

        removal_cost = np.zeros(k_cb, dtype=np.float64)
        for c in range(k_cb):
            a, z = int(starts[c]), int(ends[c])
            if a == z:
                removal_cost[c] = -1.0
                continue
            t_ids = order[a:z]
            w_ids = tile_importance[t_ids]
            removal_cost[c] = float(
                np.sum(w_ids * np.maximum(0.0, second_err[t_ids] - best_err[t_ids]))
            )
            acc_err = np.zeros((64, 15), dtype=np.float32)
            for ti in t_ids:
                fl = int(best_f[ti])
                b = int(cur_bank[ti])
                t_p = apply_flip_2d(orig_pts[ti].reshape(8, 8, 3), fl).reshape(64, 3)
                diff = t_p[:, None, :] - bp15[b][None, :, :]
                acc_err += float(tile_importance[ti]) * np.sum(diff ** 2, axis=2)
            codebook[c] = (np.argmin(acc_err, axis=1) + 1).reshape(8, 8).astype(np.uint8)

        # Utility Swap: replace low-utility slots with highest-error tiles
        if not search_all:
            cand_drop = np.argsort(removal_cost)
            counts_k = ends - starts
            tile_gain = np.where(
                counts_k[best_k] > 1, best_err * tile_importance, 0.0
            )
            cand_split = np.argsort(-tile_gain)
            used_k_split = set()
            sp_ptr = 0
            for c_drop in cand_drop[:80]:
                rc = float(removal_cost[c_drop])
                while sp_ptr < n_tiles:
                    ti = int(cand_split[sp_ptr])
                    sp_ptr += 1
                    g = float(tile_gain[ti])
                    if g <= rc * 1.12 + 1e-3:
                        sp_ptr = n_tiles
                        break
                    k_src = int(best_k[ti])
                    if k_src == int(c_drop) or (k_src in used_k_split and rc >= 0.0):
                        continue
                    b = int(cur_bank[ti])
                    d2 = np.sum(
                        (orig_pts[ti, :, None, :] - bp15[b][None, :, :]) ** 2, axis=2
                    )
                    ideal_e = float(np.min(d2, axis=1).sum()) * float(tile_importance[ti])
                    if (g - ideal_e) <= rc * 1.12 + 1e-3:
                        continue
                    codebook[c_drop] = (
                        (np.argmin(d2, axis=1) + 1).reshape(8, 8).astype(np.uint8)
                    )
                    used_k_split.add(k_src)
                    break

    final_local = cb_flips[best_kf].reshape(n_tiles, 8, 8)
    final_tiles_idx = cur_bank[:, None, None].astype(np.uint8) * 16 + final_local
    final_indices_2d = (
        final_tiles_idx.reshape(gh, gw, 8, 8)
        .transpose(0, 2, 1, 3)
        .reshape(h, w)
        .astype(np.uint8)
    )
    final_rgb_2d = pal_arr[final_indices_2d]

    err_rgb = final_rgb_2d.astype(np.float64) - orig_rgb_512.astype(np.float64)
    rgb_mse = float(np.mean(err_rgb ** 2))
    psnr = 99.99 if rgb_mse <= 1e-9 else float(10.0 * math.log10((255.0 ** 2) / rgb_mse))

    final_canon4 = len(
        {canonical_4bit_key(final_local[i])[0] for i in range(n_tiles)}
    )
    stats = {
        "total_map_tiles": int(n_tiles),
        "raw_unique_4bpp_tiles": int(raw_unique_4bpp),
        "merges_performed": int(merges_done),
        "final_unique_4bpp_tiles": int(final_canon4),
        "max_tiles": int(max_tiles),
        "rgb_mse": round(rgb_mse, 3),
        "psnr_db": round(psnr, 2),
    }
    return final_indices_2d, final_rgb_2d, stats


def save_phase1_comparison_png(
    orig_rgb: np.ndarray,
    quant_rgb: np.ndarray,
    palette_rgb: Sequence[Tuple[int, int, int]],
    stats: Dict[str, float],
    num_banks: int,
    out_path: str,
) -> None:
    """Save crisp side-by-side Phase 1 comparison PNG (with palette swatch strip)."""
    h, w, _ = orig_rgb.shape
    pad = 16
    header_h = 56
    swatch_h = 36
    canvas_w = w * 2 + pad * 3
    canvas_h = header_h + h + pad * 2 + swatch_h

    canvas = Image.new("RGB", (canvas_w, canvas_h), (18, 22, 32))
    canvas.paste(Image.fromarray(orig_rgb), (pad, header_h))
    canvas.paste(Image.fromarray(quant_rgb), (pad * 2 + w, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (pad, 10),
        f"ALIGNED SOURCE ({w}x{h}, 15-bit GBA RGB)",
        fill=(235, 240, 250),
    )
    draw.text(
        (pad * 2 + w, 10),
        (
            f"GBA 4BPP QUANTIZED ({num_banks} banks / {num_banks * 16}c) | "
            f"Tiles: {stats['raw_unique_4bpp_tiles']} -> "
            f"{stats['final_unique_4bpp_tiles']}/{stats['max_tiles']} | "
            f"PSNR: {stats['psnr_db']:.2f} dB (MSE {stats['rgb_mse']:.1f})"
        ),
        fill=(140, 245, 190),
    )
    draw.text(
        (pad, 30),
        "Left: Crisp grid-aligned reference (zero soft blur)",
        fill=(160, 175, 198),
    )
    draw.text(
        (pad * 2 + w, 30),
        "Right: Hardware-verified GBA bpp_4_manual output (H/V/HV dedup + lowest-MSE merge)",
        fill=(160, 175, 198),
    )

    # Palette bank swatches strip along bottom
    sy = header_h + h + pad
    cell_w = max(4, (canvas_w - pad * 2) // (num_banks * 16))
    for i, col in enumerate(palette_rgb):
        x0 = pad + i * cell_w
        y0 = sy + 6
        draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + 20], fill=tuple(col))
        if i % 16 == 0:
            draw.line([(x0, sy), (x0, sy + 28)], fill=(255, 255, 255), width=1)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.save(out_path)


def run_phase1(args: argparse.Namespace) -> Dict[str, object]:
    """Execute Phase 1: align, 15-bit snap, 4bpp multi-bank quantize & tile merge."""
    t0 = time.time()
    src_img = Image.open(args.input).convert("RGB")
    aligned_rgb = align_to_grid(src_img, target_size=args.size, resample_mode=args.resample)

    tile_bank, tile_local, palette_rgb = quantize_4bpp_multibank(
        aligned_rgb,
        num_banks=args.banks,
        em_iters=args.em_iters,
        seed=args.seed,
    )

    indices_2d, quant_rgb, stats = dedup_and_merge_tiles(
        aligned_rgb,
        tile_bank,
        tile_local,
        palette_rgb,
        max_tiles=args.max_tiles,
        lloyd_iters=args.lloyd_iters,
        border_weight=args.border_weight,
        variance_weight=args.variance_weight,
    )

    verified_tiles = verify_gba_4bpp_bmp(
        indices_2d,
        palette_rgb,
        num_banks=args.banks,
        max_tiles=args.max_tiles,
        label=args.name,
    )
    stats["verified_canonical_tiles"] = int(verified_tiles)

    bmp_path = os.path.join(args.out_dir, f"{args.name}.bmp")
    json_path = os.path.join(args.out_dir, f"{args.name}.json")
    write_bmp_8bpp(bmp_path, indices_2d, args.size, args.size, palette_rgb)
    write_butano_json(json_path, colors_count=args.banks * 16)

    os.makedirs(args.preview_dir, exist_ok=True)
    preview_path = os.path.join(args.preview_dir, f"{args.name}_phase1_compare.png")
    save_phase1_comparison_png(
        aligned_rgb, quant_rgb, palette_rgb, stats, args.banks, preview_path
    )

    # Save lightweight intermediate cache so --phase 2 can run independently
    cache_path = os.path.join(args.preview_dir, f"{args.name}_phase1_cache.npz")
    np.savez_compressed(
        cache_path,
        aligned_rgb=aligned_rgb,
        quant_rgb=quant_rgb,
        indices_2d=indices_2d,
        palette_rgb=np.array(palette_rgb, dtype=np.uint8),
        num_banks=np.array([args.banks], dtype=np.int32),
        bg_tiles=np.array([verified_tiles], dtype=np.int32),
    )

    elapsed = time.time() - t0
    print(
        f"[PHASE 1 OK] {bmp_path} ({args.size}x{args.size}, {args.banks}b/{args.banks * 16}c) | "
        f"unique_8x8_tiles: raw={stats['raw_unique_4bpp_tiles']} -> "
        f"{verified_tiles}/{args.max_tiles} | "
        f"PSNR={stats['psnr_db']:.2f} dB | MSE={stats['rgb_mse']:.1f} | {elapsed:.2f}s"
    )
    print(f"             Preview: {preview_path}")

    return {
        "aligned_rgb": aligned_rgb,
        "quant_rgb": quant_rgb,
        "indices_2d": indices_2d,
        "palette_rgb": palette_rgb,
        "num_banks": args.banks,
        "stats": stats,
        "bmp_path": bmp_path,
        "json_path": json_path,
        "preview_path": preview_path,
        "cache_path": cache_path,
    }


# ==============================================================================
# PHASE 2: COLLISION / WALKABILITY, FG OVERHANGS & 11x9 BFS VERIFICATION
# ==============================================================================
def _rgb_to_hsv_np(rgb_u8: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized RGB [0..255] -> (H [0..360), S [0..1], V [0..1])."""
    f = rgb_u8.astype(np.float32) / 255.0
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin

    h = np.zeros_like(cmax)
    nz = delta > 1e-6
    rm = nz & (cmax == r)
    gm = nz & (cmax == g) & (~rm)
    bm = nz & (~rm) & (~gm)
    h[rm] = (60.0 * (((g[rm] - b[rm]) / delta[rm]) % 6.0))
    h[gm] = (60.0 * (((b[gm] - r[gm]) / delta[gm]) + 2.0))
    h[bm] = (60.0 * (((r[bm] - g[bm]) / delta[bm]) + 4.0))

    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    return h, s, cmax


def _rasterize_shape_mask(
    shapes: Sequence[Dict[str, object]],
    size: int = 512,
    tile_space: bool = False,
) -> np.ndarray:
    """Rasterize declarative JSON shapes (rect, ellipse, polygon, capsule) to bool mask."""
    if not shapes:
        return np.zeros((size, size), dtype=bool)
    mask_im = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask_im)
    scale = 8.0 if tile_space else 1.0

    for sh in shapes:
        kind = str(sh.get("type", "rect")).lower()
        sc = 8.0 if sh.get("units", "tile" if tile_space else "px") == "tile" else 1.0
        if kind == "rect":
            x0, y0, x1, y1 = [int(round(v * sc)) for v in sh["bounds"]]
            draw.rectangle([x0, y0, x1, y1], fill=255)
        elif kind == "ellipse":
            if "bounds" in sh:
                x0, y0, x1, y1 = [int(round(v * sc)) for v in sh["bounds"]]
            else:
                cx, cy = sh["center"]
                rx, ry = sh["radius"]
                x0 = int(round((cx - rx) * sc))
                y0 = int(round((cy - ry) * sc))
                x1 = int(round((cx + rx) * sc))
                y1 = int(round((cy + ry) * sc))
            draw.ellipse([x0, y0, x1, y1], fill=255)
        elif kind == "polygon":
            pts = [(int(round(p[0] * sc)), int(round(p[1] * sc))) for p in sh["points"]]
            if len(pts) >= 3:
                draw.polygon(pts, fill=255)
        elif kind == "capsule":
            pts = [(int(round(p[0] * sc)), int(round(p[1] * sc))) for p in sh["points"]]
            rad = int(round(float(sh.get("radius", 1.25)) * sc))
            for i in range(len(pts) - 1):
                draw.line([pts[i], pts[i + 1]], fill=255, width=max(1, rad * 2))
            for px, py in pts:
                draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=255)
        else:
            raise ValueError(f"Unsupported shape type in config: {kind}")

    return np.asarray(mask_im, dtype=np.uint8) > 0


def classify_walkability_auto(
    rgb_512: np.ndarray,
    config: Optional[Dict[str, object]] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """Classify 64x64 tile walkability (0 = walkable, 1 = solid) + reason codes.

    Reason codes (uint8):
      0 = walkable ground/path/bridge/plaza
      1 = outer ocean / deep-sea / void backdrop
      2 = interior water / lagoon / moat / waterfall
      3 = lava / hazard
      4 = steep cliff / dark wall / underside rock
      5 = solid building / tree / dense structure
      6 = config force_solid override
    """
    h_px, w_px, _ = rgb_512.shape
    gh, gw = h_px // 8, w_px // 8
    cfg = config or {}
    auto_cfg = cfg.get("auto_classifier", {}) if isinstance(cfg, dict) else {}

    H, S, V = _rgb_to_hsv_np(rgb_512)
    r = rgb_512[..., 0].astype(np.int16)
    g = rgb_512[..., 1].astype(np.int16)
    b = rgb_512[..., 2].astype(np.int16)

    # Pixel-level structural & terrain cues
    dark_ink = V < 0.25
    # Local pixel gradient magnitude (detects dense outlines, roofs, steep cliffs, foliage)
    gx = np.abs(np.diff(rgb_512.astype(np.int16), axis=1, prepend=rgb_512[:, :1, :])).sum(axis=2)
    gy = np.abs(np.diff(rgb_512.astype(np.int16), axis=0, prepend=rgb_512[:1, :, :])).sum(axis=2)
    grad = gx + gy

    # Water / ocean signature (blue/cyan/teal hues where B significantly exceeds R)
    water_px = (
        ((H >= 165.0) & (H <= 245.0) & (S >= 0.22) & ((b - r) >= 16))
        | ((b - r) >= 34) & (g >= r)
    )
    # Lava / fire hazard signature (intense saturated orange/red, e.g. Punk Hazard)
    lava_px = (
        ((H <= 32.0) | (H >= 342.0))
        & (S >= 0.68)
        & (V >= 0.62)
        & ((r - b) >= 110)
    )
    # Deep abyssal / dark cliff / exterior rock signature
    outer_candidate_px = water_px | (V < 0.30) | ((b - r) >= 14)

    # Downsample cues to 64x64 tile grid
    def tile_mean(arr2d: np.ndarray) -> np.ndarray:
        return arr2d.reshape(gh, 8, gw, 8).mean(axis=(1, 3))

    water_frac = tile_mean(water_px.astype(np.float32))
    lava_frac = tile_mean(lava_px.astype(np.float32))
    dark_frac = tile_mean(dark_ink.astype(np.float32))
    outer_frac = tile_mean(outer_candidate_px.astype(np.float32))
    mean_v = tile_mean(V)
    mean_s = tile_mean(S)
    mean_grad = tile_mean(grad.astype(np.float32))

    # High-saturation roof/foliage/accent fraction (crimson roofs, bright yellow/gold, deep green canopy)
    roof_accent_px = (
        ((H <= 22.0) | (H >= 320.0)) & (S >= 0.45) & (V >= 0.30)
    ) | ((H >= 85.0) & (H <= 160.0) & (S >= 0.42) & (V <= 0.58))
    struct_frac = tile_mean(roof_accent_px.astype(np.float32))

    # 1) Border flood-fill to mark exterior ocean / void / outer cliffs
    outer_solid = np.zeros((gh, gw), dtype=bool)
    q = deque()
    for tx in range(gw):
        for ty in (0, gh - 1):
            if outer_frac[ty, tx] >= 0.35 or mean_v[ty, tx] < 0.48:
                outer_solid[ty, tx] = True
                q.append((tx, ty))
    for ty in range(gh):
        for tx in (0, gw - 1):
            if not outer_solid[ty, tx] and (outer_frac[ty, tx] >= 0.35 or mean_v[ty, tx] < 0.48):
                outer_solid[ty, tx] = True
                q.append((tx, ty))

    # Also treat border-connected brown/green exterior features (e.g. outer cliff/tree)
    # outside any bright island boundary if configured with island_hull
    hull_shapes = cfg.get("island_bounds", []) if isinstance(cfg, dict) else []
    if hull_shapes:
        hull_px = _rasterize_shape_mask(hull_shapes, size=w_px, tile_space=True)
        hull_tile = hull_px.reshape(gh, 8, gw, 8).mean(axis=(1, 3)) >= 0.5
        outer_solid = ~hull_tile
    else:
        while q:
            cx, cy = q.popleft()
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < gw and 0 <= ny < gh and not outer_solid[ny, nx]:
                    if outer_frac[ny, nx] >= 0.48 or (
                        water_frac[ny, nx] >= 0.35 and mean_v[ny, nx] < 0.65
                    ):
                        outer_solid[ny, nx] = True
                        q.append((nx, ny))

    # 2) Build initial 64x64 solid grid & reason map
    solid = np.zeros((gh, gw), dtype=bool)
    reason = np.zeros((gh, gw), dtype=np.uint8)

    water_thresh = float(auto_cfg.get("water_thresh", 0.38))
    lava_thresh = float(auto_cfg.get("lava_thresh", 0.25))
    cliff_dark_thresh = float(auto_cfg.get("cliff_dark_thresh", 0.26))
    cliff_v_thresh = float(auto_cfg.get("cliff_v_thresh", 0.40))
    struct_grad_thresh = float(auto_cfg.get("struct_grad_thresh", 135.0))
    struct_frac_thresh = float(auto_cfg.get("struct_frac_thresh", 0.32))

    # Apply priority rules
    m_struct = (struct_frac >= struct_frac_thresh) | (
        (mean_grad >= struct_grad_thresh) & (mean_s >= 0.26)
    )
    solid[m_struct] = True
    reason[m_struct] = 5

    m_cliff = (dark_frac >= cliff_dark_thresh) | (mean_v <= cliff_v_thresh)
    solid[m_cliff] = True
    reason[m_cliff] = 4

    m_lava = lava_frac >= lava_thresh
    solid[m_lava] = True
    reason[m_lava] = 3

    m_water = water_frac >= water_thresh
    solid[m_water] = True
    reason[m_water] = 2

    solid[outer_solid] = True
    reason[outer_solid] = 1

    # Exclude any remaining walkable blobs touching the image border (e.g. outer cliffs/trees)
    if not hull_shapes:
        border_q = deque()
        border_vis = np.zeros((gh, gw), dtype=bool)
        for tx in range(gw):
            for ty in (0, gh - 1):
                if not solid[ty, tx] and not border_vis[ty, tx]:
                    border_vis[ty, tx] = True
                    border_q.append((tx, ty))
        for ty in range(gh):
            for tx in (0, gw - 1):
                if not solid[ty, tx] and not border_vis[ty, tx]:
                    border_vis[ty, tx] = True
                    border_q.append((tx, ty))
        while border_q:
            cx, cy = border_q.popleft()
            solid[cy, cx] = True
            reason[cy, cx] = 1
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < gw and 0 <= ny < gh and not solid[ny, nx] and not border_vis[ny, nx]:
                    border_vis[ny, nx] = True
                    border_q.append((nx, ny))

    # 3) Apply optional declarative per-island config overrides
    if isinstance(cfg, dict):
        strict_mode = bool(cfg.get("strict_walkable", False))
        if strict_mode:
            # Start completely solid (retaining auto reason codes where already solid,
            # otherwise reason 4 = terrain/cliff wall) so ONLY explicitly audited plazas,
            # ground paths, stairs, and bridges become walkable.
            was_walk = ~solid
            solid[:, :] = True
            reason[was_walk] = 4

        if cfg.get("walkable_zones"):
            wz_px = _rasterize_shape_mask(cfg["walkable_zones"], size=w_px, tile_space=True)
            wz_tile = wz_px.reshape(gh, 8, gw, 8).mean(axis=(1, 3)) >= 0.35
            solid[wz_tile] = False
            reason[wz_tile] = 0

        if strict_mode and cfg.get("auto_block_water", True):
            # Re-block cyan/turquoise water tiles nicked by walkable_zones edges
            # (bridges in force_walkable below intentionally carve over water).
            wt_strict = float(cfg.get("strict_water_thresh", 0.32))
            m_w_strict = (water_frac >= wt_strict) | outer_solid
            solid[m_w_strict] = True
            reason[m_w_strict] = 2

        if cfg.get("force_solid"):
            fs_px = _rasterize_shape_mask(cfg["force_solid"], size=w_px, tile_space=True)
            fs_tile = fs_px.reshape(gh, 8, gw, 8).mean(axis=(1, 3)) >= 0.35
            solid[fs_tile] = True
            reason[fs_tile] = 6

        if cfg.get("force_walkable"):
            fw_px = _rasterize_shape_mask(cfg["force_walkable"], size=w_px, tile_space=True)
            fw_tile = fw_px.reshape(gh, 8, gw, 8).mean(axis=(1, 3)) >= 0.35
            solid[fw_tile] = False
            reason[fw_tile] = 0

        if cfg.get("final_solid"):
            fns_px = _rasterize_shape_mask(cfg["final_solid"], size=w_px, tile_space=True)
            fns_tile = fns_px.reshape(gh, 8, gw, 8).mean(axis=(1, 3)) >= 0.35
            solid[fns_tile] = True
            reason[fns_tile] = 6

    return solid, reason


def pack_coll_64_from_bool(solid_64: np.ndarray) -> List[int]:
    """Pack (64, 64) bool solid grid into Butano `COLL_*[64]` uint64 rows."""
    assert solid_64.shape == (64, 64)
    rows: List[int] = []
    for y in range(64):
        val = 0
        for x in range(64):
            if solid_64[y, x]:
                val |= 1 << x
        rows.append(val)
    return rows


def map_point_walkable_64(rows: Sequence[int], wx: int, wy: int) -> bool:
    """Exact Python mirror of `map_point_walkable` in src/world_maps.h."""
    tx = (wx + 256) >> 3
    ty = (wy + 256) >> 3
    if tx < 0 or tx >= 64 or ty < 0 or ty >= 64:
        return False
    return ((rows[ty] >> tx) & 1) == 0


def map_box_walkable_64(
    rows: Sequence[int],
    wx: int,
    wy: int,
    half_w: int = 5,
    half_h: int = 4,
) -> bool:
    """Exact Python mirror of `map_box_walkable(grid, wx, wy, 5, 4)` (11x9 hitbox)."""
    return (
        map_point_walkable_64(rows, wx - half_w, wy - half_h)
        and map_point_walkable_64(rows, wx + half_w, wy - half_h)
        and map_point_walkable_64(rows, wx - half_w, wy + half_h)
        and map_point_walkable_64(rows, wx + half_w, wy + half_h)
    )


def auto_pick_spawn(solid_64: np.ndarray) -> Tuple[int, int]:
    """Find the largest 11x9-walkable connected component and pick its southern entry."""
    rows = pack_coll_64_from_bool(solid_64)
    # Build 4px-step grid of 11x9-clear world states
    valid = set()
    for ty in range(1, 63):
        for tx in range(1, 63):
            for oy in (0, 4):
                for ox in (0, 4):
                    wx = tx * 8 + ox - 256
                    wy = ty * 8 + oy - 256
                    if map_box_walkable_64(rows, wx, wy, 5, 4):
                        valid.add((wx, wy))
    if not valid:
        raise RuntimeError("No 11x9-walkable spawn position found on map!")

    # Find largest connected component on the 4px-step 11x9 graph
    visited = set()
    best_comp: List[Tuple[int, int]] = []
    for pt in valid:
        if pt in visited:
            continue
        comp = []
        q = deque([pt])
        visited.add(pt)
        while q:
            cx, cy = q.popleft()
            comp.append((cx, cy))
            for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4)):
                nxt = (cx + dx, cy + dy)
                if nxt in valid and nxt not in visited:
                    visited.add(nxt)
                    q.append(nxt)
        if len(comp) > len(best_comp):
            best_comp = comp

    # Pick southernmost central state inside the largest component (pier/harbor entry)
    best_pt = max(best_comp, key=lambda p: p[1] * 2.0 - abs(p[0]) * 0.35)
    return best_pt


def run_bfs_verification_64(
    solid_64: np.ndarray,
    spawn_wx: int,
    spawn_wy: int,
    landmarks: Sequence[Tuple[str, int, int]],
    step_px: int = 2,
) -> Dict[str, object]:
    """Run BOTH 1-tile 4-way BFS and strict 11x9 8-way sliding hitbox BFS."""
    rows = pack_coll_64_from_bool(solid_64)
    stx = (spawn_wx + 256) >> 3
    sty = (spawn_wy + 256) >> 3
    if not map_point_walkable_64(rows, spawn_wx, spawn_wy):
        raise RuntimeError(
            f"[BFS FAIL] Spawn ({spawn_wx}, {spawn_wy}) -> tile ({stx}, {sty}) is SOLID!"
        )
    if not map_box_walkable_64(rows, spawn_wx, spawn_wy, 5, 4):
        raise RuntimeError(
            f"[11x9 BFS FAIL] Spawn ({spawn_wx}, {spawn_wy}) blocked for 11x9 hitbox!"
        )

    # 1) 1-tile 4-way BFS
    vis1 = {(stx, sty)}
    q1 = deque([(stx, sty)])
    while q1:
        cx, cy = q1.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < 64 and 0 <= ny < 64 and (nx, ny) not in vis1:
                if not solid_64[ny, nx]:
                    vis1.add((nx, ny))
                    q1.append((nx, ny))

    # 2) Strict 11x9 sliding hitbox BFS (2px world step, 4-dir + 8-way sliding)
    sx = (spawn_wx // step_px) * step_px
    sy = (spawn_wy // step_px) * step_px
    if not map_box_walkable_64(rows, sx, sy, 5, 4):
        sx, sy = spawn_wx, spawn_wy

    vis11 = {(sx, sy)}
    q11 = deque([(sx, sy)])
    # Also track which 8x8 tiles are physically covered by any reachable 11x9 state
    reachable_tiles_11 = np.zeros((64, 64), dtype=bool)

    def mark_covered(wx: int, wy: int) -> None:
        tx0 = max(0, (wx - 5 + 256) >> 3)
        tx1 = min(63, (wx + 5 + 256) >> 3)
        ty0 = max(0, (wy - 4 + 256) >> 3)
        ty1 = min(63, (wy + 4 + 256) >> 3)
        reachable_tiles_11[ty0 : ty1 + 1, tx0 : tx1 + 1] = True

    mark_covered(sx, sy)
    while q11:
        cx, cy = q11.popleft()
        for dx, dy in (
            (step_px, 0),
            (-step_px, 0),
            (0, step_px),
            (0, -step_px),
            (step_px, step_px),
            (step_px, -step_px),
            (-step_px, step_px),
            (-step_px, -step_px),
        ):
            # True GBA 8-way sliding: resolve X then Y independently
            nx = cx + dx if (dx != 0 and map_box_walkable_64(rows, cx + dx, cy, 5, 4)) else cx
            ny = cy + dy if (dy != 0 and map_box_walkable_64(rows, nx, cy + dy, 5, 4)) else cy
            if (nx, ny) not in vis11:
                vis11.add((nx, ny))
                mark_covered(nx, ny)
                q11.append((nx, ny))

    # Check landmarks within a 14px interaction radius of any reachable 11x9 state
    lm_results = []
    failed_11 = []
    for label, lwx, lwy in landmarks:
        ltx = (lwx + 256) >> 3
        lty = (lwy + 256) >> 3
        ok1 = any(
            (ltx + dx, lty + dy) in vis1
            for dx in range(-2, 3)
            for dy in range(-2, 3)
        )
        ok11 = any(
            (
                ((lwx // step_px) * step_px + dx * step_px),
                ((lwy // step_px) * step_px + dy * step_px),
            )
            in vis11
            for dx in range(-6, 7)
            for dy in range(-6, 7)
        )
        lm_results.append(
            {
                "name": label,
                "wx": int(lwx),
                "wy": int(lwy),
                "tx": int(ltx),
                "ty": int(lty),
                "reachable_1tile": bool(ok1),
                "reachable_11x9": bool(ok11),
            }
        )
        if not ok11:
            failed_11.append((label, lwx, lwy))

    total_walkable = int(np.sum(~solid_64))
    reach_11_tile_count = int(np.sum(reachable_tiles_11 & (~solid_64)))
    trapped_tiles = total_walkable - reach_11_tile_count

    return {
        "spawn_wx": int(spawn_wx),
        "spawn_wy": int(spawn_wy),
        "spawn_tx": int(stx),
        "spawn_ty": int(sty),
        "total_walkable_tiles": total_walkable,
        "reachable_1tile_count": len(vis1),
        "reachable_11x9_tiles": reach_11_tile_count,
        "reachable_11x9_states": len(vis11),
        "trapped_unreachable_tiles": trapped_tiles,
        "reachable_tiles_mask": reachable_tiles_11 & (~solid_64),
        "landmarks": lm_results,
        "failed_11x9_landmarks": failed_11,
        "all_landmarks_ok": len(failed_11) == 0,
    }


def extract_fg_overhangs(
    indices_2d: np.ndarray,
    solid_64: np.ndarray,
    palette_rgb: Sequence[Tuple[int, int, int]],
    num_banks: int,
    max_fg_tiles: int,
    config: Optional[Dict[str, object]] = None,
) -> Tuple[np.ndarray, np.ndarray, int]:
    """Extract Priority 1 Foreground overhangs cleanly keyed with TRANS_KEY.

    Overhangs share the exact same 4bpp palette and bank assignment as the BG
    layer (slot 0 = TRANS_KEY per bank), guaranteeing zero palette bleed and
    zero extra palette RAM usage in Butano.
    """
    h, w = indices_2d.shape
    gh, gw = h // 8, w // 8
    cfg = config or {}

    fg_mask = np.zeros((h, w), dtype=bool)
    if isinstance(cfg, dict) and cfg.get("fg_overhangs"):
        fg_mask |= _rasterize_shape_mask(cfg["fg_overhangs"], size=w, tile_space=True)
    else:
        # Automatic conservative overhang heuristic:
        # Find solid high-contrast roof/arch/canopy tiles directly 1 tile NORTH of a
        # walkable tile (where a player walking behind the structure's top edge would
        # naturally tuck beneath the eaves/arch).
        walk_north = np.zeros((gh, gw), dtype=bool)
        walk_north[:-1, :] = (~solid_64[1:, :]) & solid_64[:-1, :]
        # Keep only the upper 6px lip of those overhang tiles when surrounded by walkable
        for ty in range(1, gh - 1):
            for tx in range(1, gw - 1):
                if walk_north[ty, tx] and (not solid_64[ty - 1, tx]):
                    # Bridge/arch span with walkable on BOTH north & south!
                    fg_mask[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8] = True

    # Build FG indexed image: preserve exact bank high-nibble per touched tile,
    # set non-overhang pixels in touched tiles to bank*16 + 0 (TRANS_KEY),
    # and completely empty tiles to 0 (Bank 0 index 0 = TRANS_KEY).
    fg_indices = np.zeros((h, w), dtype=np.uint8)
    pal_arr = np.array(palette_rgb, dtype=np.uint8)

    for ty in range(gh):
        for tx in range(gw):
            m = fg_mask[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8]
            if not np.any(m):
                continue
            bg_tile = indices_2d[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8]
            b0 = int(bg_tile[0, 0]) >> 4
            out_tile = np.full((8, 8), b0 * 16, dtype=np.uint8)
            out_tile[m] = bg_tile[m]
            fg_indices[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8] = out_tile

    # Verify tile count & cap strictly within max_fg_tiles
    local = (fg_indices.reshape(gh, 8, gw, 8).transpose(0, 2, 1, 3) & 0x0F).reshape(-1, 8, 8)
    unique_shapes = {canonical_4bit_key(local[i])[0] for i in range(local.shape[0])}
    fg_tile_count = len(unique_shapes)
    if fg_tile_count > max_fg_tiles:
        # Trim lowest-coverage FG tiles first if ever over budget
        tile_cov = []
        for ty in range(gh):
            for tx in range(gw):
                m = fg_mask[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8]
                c = int(m.sum())
                if c > 0:
                    tile_cov.append((c, tx, ty))
        tile_cov.sort()
        for _, tx, ty in tile_cov:
            fg_indices[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8] = 0
            fg_mask[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8] = False
            local = (
                fg_indices.reshape(gh, 8, gw, 8).transpose(0, 2, 1, 3) & 0x0F
            ).reshape(-1, 8, 8)
            fg_tile_count = len(
                {canonical_4bit_key(local[i])[0] for i in range(local.shape[0])}
            )
            if fg_tile_count <= max_fg_tiles:
                break

    fg_tile_count = verify_gba_4bpp_bmp(
        fg_indices, palette_rgb, num_banks=num_banks, max_tiles=max_fg_tiles, label="FG"
    )
    fg_rgb = pal_arr[fg_indices]
    return fg_indices, fg_rgb, fg_tile_count


def write_collision_header(
    out_path: str,
    symbol: str,
    rows: Sequence[int],
    bfs: Dict[str, object],
    map_name: str,
) -> None:
    """Write Butano C++ header snippet compatible with src/world_maps.h."""
    sym = symbol.upper()
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"// Auto-generated by tools/img_to_gba_map.py for {map_name} (512x512, 64x64 tiles)\n")
        f.write(
            f"// Compatible with map_box_walkable({sym}, wx, wy, 5, 4) in src/world_maps.h\n"
        )
        f.write(
            f"// 11x9 BFS Verified: {bfs['reachable_11x9_tiles']} walkable tiles, "
            f"{bfs['reachable_11x9_states']} states, "
            f"{len(bfs['landmarks'])} landmarks verified.\n\n"
        )
        f.write(f"constexpr int SPAWN_{sym}_WX = {bfs['spawn_wx']};\n")
        f.write(f"constexpr int SPAWN_{sym}_WY = {bfs['spawn_wy']};\n\n")
        if bfs["landmarks"]:
            f.write("// Verified Landmarks (world coordinates centered at 256, 256):\n")
            for lm in bfs["landmarks"]:
                f.write(
                    f"//   - {lm['name']}: ({lm['wx']}, {lm['wy']}) "
                    f"[tile ({lm['tx']}, {lm['ty']})] -> 11x9={'OK' if lm['reachable_11x9'] else 'FAIL'}\n"
                )
            f.write("\n")
        f.write(f"constexpr unsigned long long {sym}[64] = {{\n")
        for r in rows:
            f.write(f"    0x{r:016X}ULL,\n")
        f.write("};\n")


def save_phase2_collision_preview(
    quant_rgb: np.ndarray,
    solid_64: np.ndarray,
    reason_64: np.ndarray,
    bfs: Dict[str, object],
    fg_rgb: Optional[np.ndarray],
    bg_tiles: int,
    fg_tiles: int,
    out_path: str,
) -> None:
    """Save 3-panel visual collision & 11x9 BFS overlay verification PNG."""
    h, w, _ = quant_rgb.shape
    pad = 16
    header_h = 64
    panels = 3 if fg_rgb is not None else 2
    canvas_w = w * panels + pad * (panels + 1)
    canvas_h = header_h + h + pad

    canvas = Image.new("RGB", (canvas_w, canvas_h), (18, 22, 32))
    # Panel 1: Clean quantized GBA map
    canvas.paste(Image.fromarray(quant_rgb), (pad, header_h))

    # Panel 2: Translucent collision + 11x9 BFS reachability overlay
    overlay = quant_rgb.astype(np.float32).copy()
    reach11 = bfs["reachable_tiles_mask"]  # (64, 64) bool

    for ty in range(64):
        for tx in range(64):
            y0, y1 = ty * 8, (ty + 1) * 8
            x0, x1 = tx * 8, (tx + 1) * 8
            if solid_64[ty, tx]:
                rc = int(reason_64[ty, tx])
                if rc == 1:
                    tint = np.array([12.0, 24.0, 48.0])  # outer ocean/void
                    alpha = 0.55
                elif rc == 2:
                    tint = np.array([20.0, 110.0, 220.0])  # interior water
                    alpha = 0.45
                elif rc == 3:
                    tint = np.array([255.0, 90.0, 20.0])  # lava hazard
                    alpha = 0.50
                else:
                    tint = np.array([210.0, 40.0, 60.0])  # cliffs / buildings
                    alpha = 0.45
                overlay[y0:y1, x0:x1] = (1.0 - alpha) * overlay[y0:y1, x0:x1] + alpha * tint
            else:
                if reach11[ty, tx]:
                    tint = np.array([40.0, 245.0, 120.0])  # 11x9 BFS reachable!
                    alpha = 0.42
                else:
                    tint = np.array([255.0, 210.0, 40.0])  # trapped/unreachable
                    alpha = 0.65
                overlay[y0:y1, x0:x1] = (1.0 - alpha) * overlay[y0:y1, x0:x1] + alpha * tint

    ov_im = Image.fromarray(np.clip(overlay, 0, 255).astype(np.uint8))
    od = ImageDraw.Draw(ov_im)
    # Subtle 8px tile grid lines on walkable/border transitions
    for ty in range(64):
        for tx in range(64):
            if not solid_64[ty, tx]:
                x0, y0 = tx * 8, ty * 8
                if tx + 1 < 64 and solid_64[ty, tx + 1]:
                    od.line([(x0 + 7, y0), (x0 + 7, y0 + 7)], fill=(255, 255, 255))
                if tx > 0 and solid_64[ty, tx - 1]:
                    od.line([(x0, y0), (x0, y0 + 7)], fill=(255, 255, 255))
                if ty + 1 < 64 and solid_64[ty + 1, tx]:
                    od.line([(x0, y0 + 7), (x0 + 7, y0 + 7)], fill=(255, 255, 255))
                if ty > 0 and solid_64[ty - 1, tx]:
                    od.line([(x0, y0), (x0 + 7, y0)], fill=(255, 255, 255))

    # Draw FG overhang outlines in bright cyan on Panel 2
    if fg_rgb is not None:
        is_fg = ~np.all(fg_rgb == np.array(TRANS_KEY, dtype=np.uint8), axis=2)
        for ty in range(64):
            for tx in range(64):
                if np.any(is_fg[ty * 8 : (ty + 1) * 8, tx * 8 : (tx + 1) * 8]):
                    od.rectangle(
                        [tx * 8, ty * 8, tx * 8 + 7, ty * 8 + 7],
                        outline=(80, 245, 255),
                    )

    # Mark spawn (yellow square + cross) & verified landmarks (numbered badges)
    spx = bfs["spawn_wx"] + 256
    spy = bfs["spawn_wy"] + 256
    od.rectangle([spx - 6, spy - 5, spx + 6, spy + 5], fill=(255, 235, 40), outline=(0, 0, 0))
    od.line([(spx - 4, spy), (spx + 4, spy)], fill=(0, 0, 0), width=1)
    od.line([(spx, spy - 3), (spx, spy + 3)], fill=(0, 0, 0), width=1)

    for idx, lm in enumerate(bfs["landmarks"], start=1):
        lx = lm["wx"] + 256
        ly = lm["wy"] + 256
        badge_col = (50, 230, 120) if lm["reachable_11x9"] else (255, 60, 60)
        od.ellipse([lx - 7, ly - 7, lx + 7, ly + 7], fill=badge_col, outline=(10, 10, 20))
        od.text((lx - 3 if idx < 10 else lx - 5, ly - 5), str(idx), fill=(10, 10, 20))

    canvas.paste(ov_im, (pad * 2 + w, header_h))

    # Panel 3: Priority 1 FG Overhang Preview on dark checkerboard
    if fg_rgb is not None:
        bg_chk = np.zeros((h, w, 3), dtype=np.uint8)
        yy, xx = np.indices((h, w))
        chk = (((yy // 8) + (xx // 8)) & 1) == 0
        bg_chk[chk] = (34, 38, 52)
        bg_chk[~chk] = (24, 28, 40)
        is_fg = ~np.all(fg_rgb == np.array(TRANS_KEY, dtype=np.uint8), axis=2)
        fg_vis = np.where(is_fg[:, :, None], fg_rgb, bg_chk)
        canvas.paste(Image.fromarray(fg_vis), (pad * 3 + w * 2, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), "1. QUANTIZED GBA 4BPP MAP (512x512)", fill=(235, 240, 250))
    draw.text(
        (pad, 30),
        f"BG Tiles: {bg_tiles} | FG Tiles: {fg_tiles} | Combined: {bg_tiles + fg_tiles}/{MAX_DUAL_LAYER_TILES}",
        fill=(160, 215, 255),
    )

    lm_ok = sum(1 for lm in bfs["landmarks"] if lm["reachable_11x9"])
    lm_tot = len(bfs["landmarks"])
    draw.text(
        (pad * 2 + w, 10),
        f"2. COLLISION & 11x9 BFS OVERLAY ({bfs['reachable_11x9_tiles']} tiles, {bfs['reachable_11x9_states']} states)",
        fill=(140, 245, 190) if bfs["all_landmarks_ok"] else (255, 110, 110),
    )
    draw.text(
        (pad * 2 + w, 30),
        f"Green=11x9 Walkable | Red/Blue=Solid | Cyan=FG Overhang | Yellow=Spawn | Landmarks={lm_ok}/{lm_tot}",
        fill=(185, 198, 218),
    )

    if fg_rgb is not None:
        draw.text(
            (pad * 3 + w * 2, 10),
            f"3. PRIORITY 1 FG OVERHANGS ({fg_tiles} tiles, magenta-keyed)",
            fill=(110, 245, 255),
        )
        draw.text(
            (pad * 3 + w * 2, 30),
            "Walk-behind arches, canopies & roof eaves (shared 4bpp palette)",
            fill=(185, 198, 218),
        )

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.save(out_path)


def run_phase2(
    args: argparse.Namespace,
    phase1_data: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    """Execute Phase 2: collision grid, optional FG overhangs & 11x9 BFS check."""
    t0 = time.time()
    cache_path = os.path.join(args.preview_dir, f"{args.name}_phase1_cache.npz")

    if phase1_data is not None:
        aligned_rgb = phase1_data["aligned_rgb"]
        quant_rgb = phase1_data["quant_rgb"]
        indices_2d = phase1_data["indices_2d"]
        palette_rgb = phase1_data["palette_rgb"]
        num_banks = int(phase1_data["num_banks"])
        bg_tiles = int(phase1_data["stats"]["verified_canonical_tiles"])
        p1_stats = phase1_data["stats"]
    else:
        if not os.path.exists(cache_path):
            raise FileNotFoundError(
                f"Phase 1 cache not found at {cache_path}. Run --phase 1 first!"
            )
        npz = np.load(cache_path)
        aligned_rgb = npz["aligned_rgb"]
        quant_rgb = npz["quant_rgb"]
        indices_2d = npz["indices_2d"]
        palette_rgb = [tuple(int(c) for c in row) for row in npz["palette_rgb"]]
        num_banks = int(npz["num_banks"][0])
        bg_tiles = int(npz["bg_tiles"][0])
        p1_stats = {"verified_canonical_tiles": bg_tiles}

    config: Dict[str, object] = {}
    if args.config:
        with open(args.config, "r", encoding="utf-8") as cf:
            config = json.load(cf)

    solid_64, reason_64 = classify_walkability_auto(aligned_rgb, config=config)

    # Resolve spawn coordinates (config or auto-detected)
    if "spawn" in config:
        sp = config["spawn"]
        if isinstance(sp, dict) and "tx" in sp:
            spawn_wx = int(round(sp["tx"] * 8 + 4 - 256))
            spawn_wy = int(round(sp["ty"] * 8 + 4 - 256))
        elif isinstance(sp, dict):
            spawn_wx, spawn_wy = int(sp["wx"]), int(sp["wy"])
        else:
            spawn_wx, spawn_wy = int(sp[0]), int(sp[1])
    else:
        spawn_wx, spawn_wy = auto_pick_spawn(solid_64)

    # Resolve landmarks list
    landmarks: List[Tuple[str, int, int]] = []
    for lm in config.get("landmarks", []):
        name = str(lm["name"])
        if "tx" in lm and "ty" in lm:
            lwx = int(round(lm["tx"] * 8 + 4 - 256))
            lwy = int(round(lm["ty"] * 8 + 4 - 256))
        else:
            lwx, lwy = int(lm["wx"]), int(lm["wy"])
        landmarks.append((name, lwx, lwy))

    # First BFS pass to discover any trapped/unreachable walkable pockets
    bfs = run_bfs_verification_64(solid_64, spawn_wx, spawn_wy, landmarks)
    sealed_count = 0
    if args.seal_unreachable and bfs["trapped_unreachable_tiles"] > 0:
        trapped_mask = (~solid_64) & (~bfs["reachable_tiles_mask"])
        sealed_count = int(trapped_mask.sum())
        solid_64[trapped_mask] = True
        reason_64[trapped_mask] = 5
        bfs = run_bfs_verification_64(solid_64, spawn_wx, spawn_wy, landmarks)

    rows = pack_coll_64_from_bool(solid_64)

    # Optional Priority 1 FG overhang extraction
    fg_rgb = None
    fg_tiles = 0
    fg_bmp_path = None
    if args.fg:
        remaining_budget = max(1, min(args.max_fg_tiles, MAX_DUAL_LAYER_TILES - bg_tiles))
        fg_indices, fg_rgb, fg_tiles = extract_fg_overhangs(
            indices_2d,
            solid_64,
            palette_rgb,
            num_banks=num_banks,
            max_fg_tiles=remaining_budget,
            config=config,
        )
        fg_bmp_path = os.path.join(args.out_dir, f"{args.name}_fg.bmp")
        fg_json_path = os.path.join(args.out_dir, f"{args.name}_fg.json")
        write_bmp_8bpp(fg_bmp_path, fg_indices, args.size, args.size, palette_rgb)
        write_butano_json(fg_json_path, colors_count=num_banks * 16)

    assert bg_tiles + fg_tiles <= MAX_DUAL_LAYER_TILES, (
        f"Combined dual-layer tile count {bg_tiles + fg_tiles} exceeds GBA cap {MAX_DUAL_LAYER_TILES}!"
    )

    # Save collision C++ header, JSON report & visual overlay preview
    symbol = args.symbol or f"COLL_{args.name.upper().replace('BG_', '')}"
    coll_h_path = os.path.join(args.preview_dir, f"{args.name}_coll.h")
    write_collision_header(coll_h_path, symbol, rows, bfs, args.name)

    overlay_path = os.path.join(args.preview_dir, f"{args.name}_phase2_collision.png")
    save_phase2_collision_preview(
        quant_rgb, solid_64, reason_64, bfs, fg_rgb, bg_tiles, fg_tiles, overlay_path
    )

    report = {
        "name": args.name,
        "input": os.path.abspath(args.input),
        "size": args.size,
        "banks": num_banks,
        "colors_count": num_banks * 16,
        "bg_tiles": bg_tiles,
        "fg_tiles": fg_tiles,
        "combined_tiles": bg_tiles + fg_tiles,
        "dual_layer_cap": MAX_DUAL_LAYER_TILES,
        "phase1_stats": p1_stats,
        "collision_symbol": symbol,
        "spawn": {"wx": bfs["spawn_wx"], "wy": bfs["spawn_wy"], "tx": bfs["spawn_tx"], "ty": bfs["spawn_ty"]},
        "total_walkable_tiles": bfs["total_walkable_tiles"],
        "reachable_1tile_count": bfs["reachable_1tile_count"],
        "reachable_11x9_tiles": bfs["reachable_11x9_tiles"],
        "reachable_11x9_states": bfs["reachable_11x9_states"],
        "sealed_unreachable_tiles": sealed_count,
        "trapped_unreachable_tiles": bfs["trapped_unreachable_tiles"],
        "all_landmarks_ok": bfs["all_landmarks_ok"],
        "landmarks": bfs["landmarks"],
        "outputs": {
            "bg_bmp": os.path.join(args.out_dir, f"{args.name}.bmp"),
            "fg_bmp": fg_bmp_path,
            "coll_header": coll_h_path,
            "collision_preview": overlay_path,
        },
    }
    report_path = os.path.join(args.preview_dir, f"{args.name}_report.json")
    with open(report_path, "w", encoding="utf-8") as rf:
        json.dump(report, rf, indent=2)

    elapsed = time.time() - t0
    lm_ok = sum(1 for lm in bfs["landmarks"] if lm["reachable_11x9"])
    lm_tot = len(bfs["landmarks"])
    print(
        f"[PHASE 2 OK] {coll_h_path} | BG={bg_tiles} + FG={fg_tiles} = "
        f"{bg_tiles + fg_tiles}/{MAX_DUAL_LAYER_TILES} tiles | "
        f"11x9 BFS: {bfs['reachable_11x9_tiles']} tiles ({bfs['reachable_11x9_states']} states), "
        f"trapped={bfs['trapped_unreachable_tiles']} (sealed {sealed_count}) | "
        f"landmarks={lm_ok}/{lm_tot} | {elapsed:.2f}s"
    )
    print(f"             Overlay: {overlay_path}")
    if bfs["failed_11x9_landmarks"]:
        raise RuntimeError(
            f"[11x9 BFS FAIL] Unreachable landmarks: {bfs['failed_11x9_landmarks']}"
        )
    return report


# ==============================================================================
# CLI ENTRYPOINT
# ==============================================================================
def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Two-phase hybrid GBA 4bpp map quantization, tile deduplication, and 11x9 BFS collision pipeline."
    )
    p.add_argument("input", help="Path to clean 3/4 top-down pixel-art island map image.")
    p.add_argument(
        "--name",
        default=None,
        help="Base Butano asset name (e.g. bg_fishman_island_512). Defaults to bg_<input_stem>.",
    )
    p.add_argument(
        "--phase",
        choices=("1", "2", "all"),
        default="all",
        help="Pipeline phase to run: 1 (quantize+dedup), 2 (collision+FG+BFS), or all.",
    )
    p.add_argument(
        "--max-tiles",
        type=int,
        default=960,
        help="Maximum unique canonical 8x8 tiles for BG layer (default: 960).",
    )
    p.add_argument(
        "--banks",
        type=int,
        default=9,
        help="Number of 16-color 4bpp palette banks (default: 9 = 144 colors, index 0 = TRANS_KEY).",
    )
    p.add_argument(
        "--size",
        type=int,
        default=512,
        help="Target square map dimension in pixels (default: 512 = 64x64 grid of 8x8 tiles).",
    )
    p.add_argument(
        "--resample",
        choices=("mode-box", "nearest"),
        default="mode-box",
        help="Crisp pixel-art downscaling mode (default: mode-box).",
    )
    p.add_argument(
        "--em-iters",
        type=int,
        default=10,
        help="Tile-Palette EM optimization iterations (default: 10).",
    )
    p.add_argument(
        "--lloyd-iters",
        type=int,
        default=8,
        help="Cross-bank 4-flip discrete Lloyd + LBG swap refinement iterations (default: 8).",
    )
    p.add_argument(
        "--border-weight",
        type=float,
        default=0.70,
        help="Relative tile-budget weight for outer ocean border margin (default: 0.70; 1.0 = uniform).",
    )
    p.add_argument(
        "--variance-weight",
        type=float,
        default=1.50,
        help="Variance/edge-detail weighting so flat water/sand/pavement tiles merge first (default: 1.50; 0 = off).",
    )
    p.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed.")
    p.add_argument(
        "--out-dir",
        default="graphics",
        help="Output directory for Butano/grit .bmp and .json pairs ONLY (default: graphics).",
    )
    p.add_argument(
        "--preview-dir",
        default=None,
        help="Output directory for preview PNGs, _coll.h, cache, and reports.",
    )
    p.add_argument(
        "--config",
        default=None,
        help="Optional per-island JSON config for spawn, landmarks, collision overrides, and FG overhangs.",
    )
    p.add_argument(
        "--symbol",
        default=None,
        help="C++ constexpr array name for Phase 2 collision header (e.g. COLL_FISHMAN_ISLAND).",
    )
    p.add_argument(
        "--fg",
        action="store_true",
        help="Enable Priority 1 Foreground overhang layer extraction (<name>_fg.bmp).",
    )
    p.add_argument(
        "--max-fg-tiles",
        type=int,
        default=256,
        help="Maximum FG overhang tiles (also clamped to 1216 - bg_tiles; default: 256).",
    )
    p.add_argument(
        "--no-seal-unreachable",
        dest="seal_unreachable",
        action="store_false",
        help="Disable sealing of isolated unreachable walkable tiles in Phase 2.",
    )
    p.set_defaults(seal_unreachable=True)
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.size % 8 != 0:
        parser.error("--size must be a multiple of 8.")
    if not (1 <= args.banks <= 16):
        parser.error("--banks must be in [1, 16].")

    if not args.name:
        stem = os.path.splitext(os.path.basename(args.input))[0]
        clean = "".join(c if c.isalnum() else "_" for c in stem.lower()).strip("_")
        args.name = f"bg_{clean}"

    if not args.preview_dir:
        args.preview_dir = os.path.join("map_previews", args.name)

    p1_data = None
    if args.phase in ("1", "all"):
        p1_data = run_phase1(args)
    if args.phase in ("2", "all"):
        run_phase2(args, phase1_data=p1_data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
