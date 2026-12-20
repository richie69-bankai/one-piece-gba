# Butano Runtime Crashes & Fixes

Seed common Butano C++ runtime crashes and their mandatory root-cause fixes. Read this before debugging any in-game crash or black screen, and append a new entry after solving any Butano-related bug.

## 1. `No more bg tiles available`
- **Symptom:** Butano throws `No more bg tiles available` at runtime when loading a zone; map renders garbled or not at all.
- **Root cause:** The map's unique 8×8 tile count exceeds the Butano BG tile budget (BG <= 960, FG <= 256, BG + FG <= 1216 dual-layer cap), usually from unquantized or bloated geometry.
- **Fix:** Reduce unique tiles in `tools/gen_assets.py` (enforce 4bpp quantization with deduplication, Ward pairwise merging, and `--max-tiles`/`--max-fg-tiles` caps). Re-verify with `verify_gba_4bpp_bmp()` and confirm `verified_canonical_tiles <= max_tiles`.

## 2. `bn_bgs_manager.cpp` BG pool overflow (black screen / crash on zone transition)
- **Symptom:** Crash or black screen when transitioning between zones; Butano BG pool exhausted (`bn_bgs_manager.cpp`).
- **Root cause:** `bn::regular_bg_ptr` / `bn::regular_bg_actions` are not freed or reset before loading a new zone, so old BGs accumulate in the pool.
- **Fix:** Explicitly release/reset unused `bn::regular_bg_ptr` instances (and sprite backgrounds) before loading a new zone. Scope background allocations per scene and verify zero BG-pool leaks across sea ↔ island transitions.

## 3. Missing `.json` asset config for a `graphics/*.bmp`
- **Symptom:** Butano fails to load a `.bmp` asset at runtime; missing palette / bpp mode metadata.
- **Root cause:** A `.bmp` was added to `graphics/` without its matching `.json` config (e.g. `{"type": "regular_bg", "bpp_mode": "bpp_4_manual"}`).
- **Fix:** Always generate `.bmp` + `.json` pairs through `tools/gen_assets.py`. Never drop unquantized PNGs or orphan `.bmp` files into `graphics/`. Audit `git diff` for `.bmp` without a companion `.json`.

## 4. Sprite / BG index-0 `TRANS_KEY` bleed (royal-blue backdrop on hardware)
- **Symptom:** Royal-blue `(0, 0, 31)` boxes or backdrop bleed around opaque pixels on GBA hardware / John GBA.
- **Root cause:** An opaque pixel was assigned local index `0` (`TRANS_KEY = (255, 0, 255)`) instead of indices `1..15`.
- **Fix:** Ensure slot `0` of every 16-color bank is reserved for `TRANS_KEY`; all opaque BG pixels use local index `1..15`. Verify with `verify_gba_4bpp_bmp()` — zero opaque pixels may carry local index `0`.

## 5. 15-bit color snapping mismatch
- **Symptom:** Colors shift or look wrong on hardware versus the source art.
- **Root cause:** RGB channels not snapped to GBA 5-bit BGR555 precision (multiples of 8).
- **Fix:** Run `snap_gba_rgb()` on all palette colors (`(c >> 3) << 3`); confirm palette structure `len(palette_rgb) == num_banks * 16` and slot `0` = `(255, 0, 255)` for every bank.

## How to add a new Butano fix
1. Describe the crash symptom observed (exact error text / black screen / freeze).
2. State the root cause (exact Butano function / file / line).
3. State the fix applied and verification performed (`py_compile`, `git diff --stat`, CI `Build GBA ROM`, hardware/emulator test).
4. Sign off with date + map/zone affected.
