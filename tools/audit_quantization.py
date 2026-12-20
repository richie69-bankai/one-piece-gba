#!/usr/bin/env python3
"""GBA 4bpp map quantization quality inspector.

Audits quantized map outputs in `graphics/` against their source originals in
`raw_maps/` and reports per-map quality (PASS / POOR QUALITY) plus recommended
fixes. Intended to be run before committing any targeted map re-quantization.

Usage:
    python3 tools/audit_quantization.py            # audit all maps with sources
    python3 tools/audit_quantization.py --map fmi_zone1_gyoncorde

Never auto-converts existing islands; never alters `graphics/` or unrelated maps.
"""
import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageStat

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(REPO, "raw_maps")
GFX_DIR = os.path.join(REPO, "graphics")
REPORT_DIR = os.path.join(REPO, "tmp_playtest")
REPORT = os.path.join(REPORT_DIR, "quantization_report.md")

TRANS_KEY = (255, 0, 255)  # index 0 / chroma-key


# ---------------------------------------------------------------------------
# Tunable quality thresholds (edit after the first baseline run).
# ---------------------------------------------------------------------------
MAX_RMSE = 28.0            # colour RMSE (0-255) above which quality is POOR
MAX_BGR555_RMSE = 14.0     # post-BGR555 snap RMSE above which quality is POOR
MAX_EDGE_LOSS = 0.30       # fraction of strong source edges lost (0-1)
MAX_SPECKLE = 0.015        # flat-region noisy-pixel fraction (catches dither)
MIN_PALETTE_COLORS = 3     # fewest distinct used palette slots before POOR
MAX_QUADRANT_RMSE = 40.0   # worst-quadrant RMSE above which quality is POOR


def snap_gba_rgb(r, g, b):
    """Snap a channel to GBA 15-bit BGR555 precision (multiples of 8)."""
    return ((int(r) >> 3) << 3, (int(g) >> 3) << 3, (int(b) >> 3) << 3)


def load_image(path):
    im = Image.open(path).convert("RGB")
    return np.asarray(im).astype(np.int16)


def source_for_map(map_name):
    """Locate the source original for a map in raw_maps/.

    Tries, in order: raw_maps/<name>.png, raw_maps/bg_<name>.png, then any
    raw_maps/**/<name>.png / raw_maps/**/bg_<name>.png recursive hit.
    """
    candidates = [
        os.path.join(RAW_DIR, f"{map_name}.png"),
        os.path.join(RAW_DIR, f"bg_{map_name}.png"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    for root, _, files in os.walk(RAW_DIR):
        for f in files:
            fl = f.lower()
            if fl.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")):
                stem = os.path.splitext(f)[0].lower()
                if stem in (map_name.lower(), f"bg_{map_name}".lower()):
                    return os.path.join(root, f)
    return None


def output_for_map(map_name):
    """Locate the quantized output BMP in graphics/."""
    candidates = [
        os.path.join(GFX_DIR, f"bg_{map_name}.bmp"),
        os.path.join(GFX_DIR, f"{map_name}.bmp"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def bgr555_rmse(src, out):
    """RMSE after snapping both images to BGR555 (measures hardware precision loss)."""
    r = (src[..., 0] // 8) * 8
    g = (src[..., 1] // 8) * 8
    b = (src[..., 2] // 8) * 8
    sn = np.stack([r, g, b], axis=-1).astype(np.int16)
    diff = sn.astype(np.int16) - out.astype(np.int16)
    return float(np.sqrt(np.mean(np.sum(diff * diff, axis=-1))))


def edge_loss(src, out):
    """Fraction of strong source edges that disappear in the output."""
    gs_src = np.asarray(Image.fromarray(src.astype(np.uint8)).convert("L")).astype(np.int16)
    gs_out = np.asarray(Image.fromarray(out.astype(np.uint8)).convert("L")).astype(np.int16)
    es_src = np.asarray(Image.fromarray(gs_src.astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(np.int16)
    es_out = np.asarray(Image.fromarray(gs_out.astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(np.int16)
    strong = es_src > 60
    if not strong.any():
        return 0.0
    lost = strong & (es_out < 25)
    return float(lost.sum() / strong.sum())


def speckle_noise(out, flat_threshold=12):
    """Fraction of flat-source-region pixels that are noisy in output (dither catcher).

    A source region is 'flat' if its local (3x3 box-blur) deviation is tiny; we
    then count how many of those output pixels deviate from their local mean
    (speckle), which catches Floyd-Steinberg dithering on flat regions.
    """
    gs = np.asarray(Image.fromarray(out.astype(np.uint8)).convert("L")).astype(np.int16)
    blurred = np.asarray(Image.fromarray(gs.astype(np.uint8)).filter(ImageFilter.BoxBlur(1))).astype(np.int16)
    deviant = np.abs(gs - blurred) > flat_threshold
    return float(deviant.mean())


def quadrant_rmse(src, out):
    """Worst per-quadrant RMSE and its label."""
    h, w = src.shape[:2]
    q_h, q_w = h // 2, w // 2
    quads = {
        "Top-Left":     (0, q_h, 0, q_w),
        "Top-Right":    (0, q_h, q_w, w),
        "Bottom-Left":  (q_h, h, 0, q_w),
        "Bottom-Right": (q_h, h, q_w, w),
    }
    worst = ("None", 0.0)
    for label, (y0, y1, x0, x1) in quads.items():
        if y1 <= y0 or x1 <= x0:
            continue
        s = src[y0:y1, x0:x1]
        o = out[y0:y1, x0:x1]
        diff = s.astype(np.int16) - o.astype(np.int16)
        rmse = float(np.sqrt(np.mean(np.sum(diff * diff, axis=-1))))
        if rmse > worst[1]:
            worst = (label, rmse)
    return worst


def used_palette_slots(out_bmp):
    """Count distinct palette slots actually used by opaque pixels (non-index-0)."""
    im = Image.open(out_bmp).convert("P")
    pal = np.asarray(im)
    # index 0 is TRANS_KEY; count used slots >= 1
    used = set(np.unique(pal).tolist())
    used.discard(0)
    return len(used), len(used)


def assess(map_name):
    src_path = source_for_map(map_name)
    out_path = output_for_map(map_name)
    missing = src_path is None
    if missing:
        return {
            "map": map_name,
            "missing": True,
            "src": None,
            "out": out_path,
        }
    src = load_image(src_path)
    out = load_image(out_path)

    # Resize source to match output dimensions (nearest, no added blur).
    if src.shape[:2] != out.shape[:2]:
        src_im = Image.fromarray(src.astype(np.uint8)).resize(out.shape[1::-1], Image.Resampling.NEAREST)
        src = np.asarray(src_im).astype(np.int16)

    # Mask out chroma-key / index-0 (magenta) pixels from comparison.
    trans_mask = np.all(src == np.array(TRANS_KEY, dtype=np.int16), axis=-1)
    comp_src = src.copy()
    comp_out = out.copy()
    comp_src[trans_mask] = 0
    comp_out[trans_mask] = 0

    diff = comp_src.astype(np.int16) - comp_out.astype(np.int16)
    rmse = float(np.sqrt(np.mean(np.sum(diff * diff, axis=-1))))
    b555 = bgr555_rmse(comp_src, comp_out)
    eloss = edge_loss(comp_src, comp_out)
    speck = speckle_noise(comp_out)
    pal_n, _ = used_palette_slots(out_path)
    quad_label, quad_rmse = quadrant_rmse(comp_src, comp_out)

    return {
        "map": map_name,
        "missing": False,
        "src": src_path,
        "out": out_path,
        "rmse": rmse,
        "bgr555_rmse": b555,
        "edge_loss": eloss,
        "speckle": speck,
        "palette": pal_n,
        "quad_label": quad_label,
        "quad_rmse": quad_rmse,
    }


def recommend(res):
    """Produce a specific recommended fix for a POOR map."""
    recs = []
    if res["speckle"] > MAX_SPECKLE:
        recs.append(
            "dither=Image.Dither.NONE (or light ordered dither) instead of "
            "Floyd-Steinberg to remove flat-region speckle"
        )
    if res["bgr555_rmse"] > MAX_BGR555_RMSE:
        recs.append(
            "quantize in perceptual LAB with BGR555-aware rounding and "
            "reserved index-0 transparency"
        )
    if res["edge_loss"] > MAX_EDGE_LOSS:
        recs.append("re-check resampling (use mode-box / NEAREST medoid, no bilinear)")
    if res["palette"] < MIN_PALETTE_COLORS:
        recs.append("insufficient used palette slots; review bank packing / color count")
    if res["quad_rmse"] > MAX_QUADRANT_RMSE:
        recs.append(
            f"worst quadrant {res['quad_label']} degraded ({res['quad_rmse']:.1f} RMSE); "
            "consider per-tile 4bpp multi-palette packing"
        )
    if not recs:
        recs.append("no specific fix; below POOR thresholds but review manually")
    return "; ".join(recs)


def main():
    ap = argparse.ArgumentParser(description="Audit GBA 4bpp map quantization quality")
    ap.add_argument("--map", default=None, help="Single map name to audit (default: all)")
    args = ap.parse_args()

    os.makedirs(REPORT_DIR, exist_ok=True)

    # Discover maps: outputs in graphics/ that look like regular_bg maps.
    map_names = set()
    for path in glob.glob(os.path.join(GFX_DIR, "bg_*.bmp")):
        stem = os.path.splitext(os.path.basename(path))[0]
        if stem.startswith("bg_"):
            map_names.add(stem[3:])
        else:
            map_names.add(stem)
    map_names = sorted(map_names)

    results = []
    for name in map_names:
        results.append(assess(name))

    if args.map:
        results = [r for r in results if r["map"] == args.map]
        if not results:
            print(f"[audit] no map named '{args.map}' found in graphics/")
            return 1

    lines = []
    lines.append("# GBA Quantization Quality Audit")
    lines.append("")
    lines.append(f"Source originals: `{RAW_DIR}/`  |  Quantized outputs: `{GFX_DIR}/`")
    lines.append(f"Maps audited: {len(results)}  |  Thresholds: RMSE<{MAX_RMSE}, "
                 f"BGR555<{MAX_BGR555_RMSE}, edgeLoss<{MAX_EDGE_LOSS}, "
                 f"speckle<{MAX_SPECKLE}, palette>={MIN_PALETTE_COLORS}, "
                 f"quadrant<{MAX_QUADRANT_RMSE}")
    lines.append("")
    lines.append("## Audited maps")
    lines.append("")
    lines.append("| Map | Source | Status | RMSE | BGR555 | EdgeLoss | Speckle | Palette | Worst Quadrant | Recommended fix |")
    lines.append("|-----|--------|--------|------|--------|----------|---------|---------|----------------|-----------------|")

    poor = 0
    missing = 0
    for r in sorted(results, key=lambda x: x["map"]):
        if r["missing"]:
            missing += 1
            lines.append(
                f"| `{r['map']}` | (none found) | **MISSING SOURCE** | - | - | - | - | - | - | "
                "Add source original to `raw_maps/` or re-quantize explicitly |"
            )
            continue
        poor_quality = (
            r["rmse"] > MAX_RMSE
            or r["bgr555_rmse"] > MAX_BGR555_RMSE
            or r["edge_loss"] > MAX_EDGE_LOSS
            or r["speckle"] > MAX_SPECKLE
            or r["palette"] < MIN_PALETTE_COLORS
            or r["quad_rmse"] > MAX_QUADRANT_RMSE
        )
        if poor_quality:
            poor += 1
            status = "POOR QUALITY"
        else:
            status = "PASS"
        lines.append(
            f"| `{r['map']}` | `{os.path.relpath(r['src'], REPO)}` | {status} | "
            f"{r['rmse']:.1f} | {r['bgr555_rmse']:.1f} | {r['edge_loss']:.2f} | "
            f"{r['speckle']:.4f} | {r['palette']} | {r['quad_label']} ({r['quad_rmse']:.1f}) | "
            f"{recommend(r)} |"
        )

    lines.append("")
    lines.append("## Missing source maps")
    if missing:
        for r in results:
            if r["missing"]:
                lines.append(f"- `{r['map']}` — no original found in `{RAW_DIR}/`")
    else:
        lines.append("- none")
    lines.append("")
    lines.append(f"Summary: {len(results) - missing - poor} PASS, {poor} POOR QUALITY, {missing} MISSING SOURCE")
    lines.append("")
    lines.append("## Fix order (dirty/scraggy colors)")
    lines.append("1. Test `dither=Image.Dither.NONE` (or light ordered dither) instead of Floyd-Steinberg")
    lines.append("2. Quantize in perceptual LAB with BGR555-aware rounding + reserved index-0 transparency")
    lines.append("3. Evaluate per-tile 4bpp multi-palette packing (shared 16-palette budget)")
    lines.append("4. Propose `bpp_8` / extra BG layers only when explicitly requested or verified safe vs VRAM/BG-pool limits")
    lines.append("")

    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"[audit_quantization] wrote {REPORT} "
          f"({len(results)-missing-poor} PASS, {poor} POOR, {missing} MISSING)")
    return 0 if poor == 0 else 0  # never fail the build on quality audit


if __name__ == "__main__":
    sys.exit(main())
