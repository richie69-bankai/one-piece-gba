# GBA 4bpp Map Quantization & Tile Deduplication Rules

When quantizing 3/4 top-down pixel-art island maps for GBA (Butano `bpp_4_manual` `regular_bg`), **always** follow this exact 2-phase hybrid recipe using `tools/img_to_gba_map.py`.

---

## 1. Standard CLI Command

```bash
python tools/img_to_gba_map.py raw_png/<map_name>.png \
  --name bg_<map_name> \
  --phase all \
  --size 512 \
  --banks 9 \
  --max-tiles 960 \
  --resample mode-box \
  --em-iters 10 \
  --lloyd-iters 8 \
  --border-weight 0.70 \
  --variance-weight 1.50 \
  --fg \
  --max-fg-tiles 256 \
  --out-dir graphics \
  --preview-dir map_previews/bg_<map_name> \
  --config configs/<map_name>.json
```

---

## 2. Preprocessing & Hardware Snapping

* **Resampling (`align_to_grid`):** Always use `--resample mode-box` (supersampled `NEAREST` medoid in perceptual RGB space). **Never** use bilinear/bicubic blur or anti-aliased resampling.
* **Dark-Ink Outline Preservation:** If $\ge 34\%$ of a subpixel cell is dark ink (luminance $< 64$) bordering a bright fill (luminance span $\ge 68$), select the median-dark source pixel to preserve thin 1px pixel-art outlines.
* **15-Bit GBA Color Snapping:** Snap all RGB channels to 5-bit BGR555 precision (`(c >> 3) << 3` / multiples of 8).

---

## 3. Multi-Bank 4bpp Quantization

* **Primary Pipeline (`quantize_4bpp_multibank`):** Regional Tile-Palette Expectation-Maximization (EM) with `em_iters=10` and K-Means++ seeding (`_weighted_kmeans_15bit`) using 6D tile signatures (mean perceptual RGB, peak chroma RGB, luminance spread).
* **Palette Layout:** Default **9 banks $\times$ 16 colors = 144 colors** (supports up to 16 banks / 256 colors max).
* **Perceptual RGB Weights:** Keep `PERCEPTUAL_W = [2.0, 4.0, 3.0]` for `[R, G, B]` (channel scaling $w = [\sqrt{2.0}, 2.0, \sqrt{3.0}]$).
* **Sublinear Frequency Weighting:** Weight pixel color frequencies by $c^{0.55}$ in the M-step to preserve both smooth environment ramps and crisp 1px ink outlines.
* **Dithering:** Strictly **OFF** (`dither=NONE`). Dithering adds high-entropy 8x8 noise that breaks GBA tile deduplication.
* **Discrete Refinement:** Cross-bank 4-flip discrete Lloyd + LBG Utility-Swap (`lloyd_iters=8`) over local slots `1..15`.

---

## 4. Index 0 (`TRANS_KEY`) & Backdrop Bleed Prevention

* **Reserved Color:** `TRANS_KEY = (255, 0, 255)` (`#FF00FF`).
* **Zero Backdrop Bleed Guarantee (BG Layer):**
  * Slot `0` of every 16-color bank is strictly reserved for `TRANS_KEY`.
  * Distance matching for opaque background pixels **only** evaluates local indices `1..15` (`bp15 = bank_pal_pts[:, 1:16, :]`).
  * Returned local indices are explicitly offset into `1..15` (`best_c + 1`), packed as `(bank_index << 4) | local_index`.
  * **No opaque BG pixel may ever use local index `0`**, preventing royal-blue GBA backdrop bleed on hardware and emulators (e.g., John GBA).
* **Foreground (FG) Layer:** For elevated overhangs (`extract_fg_overhangs`), non-overhang pixels in touched tiles are explicitly set to `bank * 16 + 0` (`TRANS_KEY`) so the BG layer shows through cleanly.

---

## 5. Tile Budgets & Merging Rules

* **Map Dimensions:** `512x512` pixels = `64x64` grid = `4,096` total tiles.
* **BG Layer Cap (`--max-tiles`):** $\le 960$ unique canonical 8x8 tiles.
* **FG Layer Cap (`--max-fg-tiles`):** $\le 256$ unique canonical 8x8 tiles (clamped so `BG + FG <= 1216`).
* **Combined Dual-Layer Cap:** `MAX_DUAL_LAYER_TILES = 1216` (reserving VRAM for sprites and fonts).
* **Deduplication & Merging (`dedup_and_merge_tiles`):**
  * Canonical 4-flip deduplication (`identity`, `H-flip`, `V-flip`, `HV-flip`).
  * Ward pairwise merging when unique tiles exceed `--max-tiles`.
  * `border_weight = 0.70` and `variance_weight = 1.50` so flat ocean/sand/pavement tiles merge first, preserving tile budget for roofs, stairs, and architectural detail.
  * Detail weight formula:
    $$\text{detail\_w} = 0.30 + 1.05 \times \left(\frac{\text{detail}}{\text{median\_detail}}\right)^{0.85}$$

---

## 6. Verification Checklist Before Committing

1. Run `verify_gba_4bpp_bmp()` to confirm bank alignment, 15-bit snapping, slot `0` = `TRANS_KEY`, and tile counts (`BG <= 960`, `BG + FG <= 1216`).
2. Confirm **0** opaque background pixels are mapped to local index `0`.
3. Inspect the generated preview PNGs in `map_previews/bg_<map_name>/` before committing and pushing to GitHub Actions.