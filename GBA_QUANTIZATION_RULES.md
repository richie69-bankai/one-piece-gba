12.18 16:32
# GBA 4bpp Map Quantization & Verification Rules

When quantizing 3/4 top-down pixel-art island maps for GBA (Butano `bpp_4_manual` `regular_bg`), follow the 2-phase hybrid recipe in `tools/img_to_gba_map.py`.

## 1. Preprocessing & Hardware Snapping
- **Resampling:** Use `--resample mode-box` (supersampled `NEAREST` medoid with 34% dark-ink contour preservation). Do NOT use bilinear, bicubic, or anti-aliased resampling.
- **15-Bit GBA Precision:** Snap all RGB channels to BGR555 multiples of 8: `((c >> 3) << 3)`.
- **Dithering:** Strictly disabled (`dither=NONE`) to protect 8x8 tile deduplication.
- **Perceptual Weights:** Keep `PERCEPTUAL_W = [2.0, 4.0, 3.0]` for `[R, G, B]`.

## 2. Multi-Bank Palette & Index-0 `TRANS_KEY` Protection
- **Palette Layout:** 9 banks × 16 colors = 144 colors total (up to 16 banks / 256 colors max).
- **Reserved Key:** Local slot `0` of every 16-color bank MUST be `TRANS_KEY = (255, 0, 255)` (`#FF00FF`).
- **Zero Backdrop Bleed (BG Layers):**
  - Opaque background pixels MUST ONLY match local slots `1..15` (`bank * 16 + 1` through `bank * 16 + 15`).
  - Global pixel bytes are packed as `(bank_index << 4) | local_index` with `1 <= local_index <= 15`.
  - Never assign local slot `0` to any opaque BG pixel (doing so causes GBA royal-blue backdrop bleed in John GBA and hardware).
- **FG Overhang Layers (`_fg.bmp`):** Non-overhang pixels in touched tiles are explicitly set to `bank * 16 + 0` (`TRANS_KEY`) so the BG layer shows through cleanly.

## 3. Tile Budgets & Deduplication
- **Map Size:** 512×512 px = 64×64 grid = 4,096 tiles.
- **BG Limit (`--max-tiles`):** `<= 960` unique canonical 8×8 tiles.
- **FG Limit (`--max-fg-tiles`):** `<= 256` unique canonical 8×8 tiles.
- **Combined Dual-Layer Cap:** `BG + FG <= 1216` tiles.
- **Deduplication:** Canonical 4-bit hashing across `{identity, H-flip, V-flip, HV-flip}` plus Ward pairwise merging and LBG utility-swap (`border_weight=0.70`, `variance_weight=1.50`).

## 4. `verify_gba_4bpp_bmp()` Hard Pass/Fail Gate
Every generated map must pass these assertions before committing:
1. **8px Grid Alignment:** `width % 8 == 0` and `height % 8 == 0`.
2. **Palette Structure:** `len(palette_rgb) == num_banks * 16`.
3. **Index-0 Header Reservation:** `palette_rgb[b * 16] == (255, 0, 255)` for every bank.
4. **15-Bit Channel Snapping:** For slots `1..15` in every bank, `(r & 7) == 0`, `(g & 7) == 0`, `(b & 7) == 0`.
5. **Single Bank Per Tile:** All 64 pixels in every 8×8 tile share one palette bank (`high_nibble == bank`).
6. **Bank Range Bounds:** `max_bank < num_banks`.
7. **VRAM Tile Cap:** `verified_canonical_tiles <= max_tiles`.
8. **Pixel-Level Index-0 Check (Opaque BG):** For all opaque BG BMPs, assert `((pixels & 0x0F) != 0).all()` — **0** pixels may carry local index `0`.

## 5. CI / GitHub Actions Gotchas (`write_bmp_8bpp()` / `write_butano_json()`)
- **Bottom-Up BMP Row Order:** Write rows bottom-to-top (`for y in range(height - 1, -1, -1)`).
- **256-Color Palette Header:** Use an uncompressed 8-bit BMP header with a 256-color palette block (`pixel_offset = 14 + 40 + 256 * 4`), padding unused slots with `(0, 0, 0)` for `grit`.
- **Line Endings:** Keep `*.json text eol=lf` in `.gitattributes` to avoid CRLF diffs on Linux CI runners.
- **Directory Auto-Creation:** Ensure generator scripts run before the Butano `make` step in GitHub Actions.

## 6. Standard CLI Command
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

