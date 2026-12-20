# One Piece GBA — OpenCode Repo Rules

Lead-developer rules for the Butano/C++ + Python asset pipeline GBA homebrew.
Repo root: `/home/antigravity/one-piece-gba` (git branch `main`).

## 1. Mandatory pre-task reading
Before editing anything, read:
- `tools/gen_assets.py` — single source of truth for 4bpp BG/FG maps, sprite quantization, collision packing, BFS walkability.
- Existing map/warp definitions in `src/` (e.g. `world_registry.h`, `sea_tps.h`, `iso_town.h`, `main.cpp`) — so edits stay surgical and do not break sea-view, docking, or world-registry wiring.

## 2. 4bpp / VRAM discipline (never violate)
- Never drop unquantized PNGs directly into `graphics/`. All map/sprite assets must go through `tools/gen_assets.py` / the quantization pipeline so they are 4bpp, 15-bit GBA-snapped, magenta `(255,0,255)` at index 0 of every bank, and tile-deduplicated.
- Never break 4bpp/VRAM limits: BG <= 960 tiles, FG <= 256 tiles, BG + FG <= 1216 per dual-layer island; every opaque BG pixel must use local index 1..15 (index 0 is reserved `TRANS_KEY`).
- Verify generated maps with `verify_gba_4bpp_bmp()` and inspect `map_previews/bg_<map_name>/` before committing.

## 3. Git hygiene (never violate)
- Never run `git add .`.
- Never commit unintended `graphics/` regenerations.
- Never commit `tools/__pycache__/`.
- Commit only the specific files requested, with a concise message.

## 4. Verification loop (every task)
1. Read `tools/gen_assets.py` and relevant `src/` map/warp definitions.
2. Make the surgical edit.
3. Run `python3 -m py_compile tools/gen_assets.py`.
4. Inspect `git diff --stat` to confirm only intended files changed (no stray `graphics/` churn, no `tools/__pycache__/`).
5. Commit the staged files only.
6. Push to `main`.
7. Verify the GitHub Actions `Build GBA ROM` workflow passes.
   - Do NOT require local `make -j4` if `devkitARM` is not installed; CI builds the ROM.

## 5. Debugging & known fixes (never violate)
- Before debugging anything in `tools/gen_assets.py` or `src/`, read `Bugs/known_fixes.md` and apply any matching root-cause fix first.
- After solving a bug, append a new entry to `Bugs/known_fixes.md` (symptom → root cause → fix → verification).
- Never leave active islands in `temporary_all_walkable`; never use standalone dilation on collision masks; never commit unintended `graphics/*.bmp` regenerations or `tools/__pycache__/`.

## 6. Live TASK.md Scratchpad (never violate)
- Before any multi-step task, write a short checklist to `TASK.md` in the repo root and check off items (`[x]`) as they finish.
- If a session crashes, resume by reading `TASK.md` and `git status`.
- Never commit `TASK.md` unless asked (it is gitignored along with `tools/__pycache__/`).

## 7. Image-inspection rule (never violate)
- NEVER use the `Read` tool on `.png` or `.bmp` files (triggers API image-screening errors and bloats context). Inspect images only via Python (`PIL`/`numpy`) through bash or via `tools/read_bugs.py` (tesseract OCR).

## 8. New map/sprite loader rule (never violate)
- For any new map or sprite loader added to `src/`, wrap it with a `BN_ASSERT` check.
- When hunting recent regressions, use `git log -n 5 --stat`.

## 9. Overhead arch rule (never violate)
- For any overhead gate, tunnel, or archway, block ONLY pillar ground bases and solid flanking walls; NEVER block the curved overhead arch pixels — the corridor between pillar bases must stay continuously walkable past the arch roof.

## 10. Map visual quality rule (never violate)
- When adding or re-quantizing a map, run `python3 tools/audit_quantization.py --map <name>` and inspect `tmp_playtest/quantization_report.md` (never use `Read` on `.png`/`.bmp`).
- Fix "dirty/scraggy" colors in this order:
  (a) test `dither=Image.Dither.NONE` (or light ordered dithering) instead of Floyd-Steinberg,
  (b) quantize in perceptual LAB color space with BGR555-aware rounding and reserved index-0 transparency,
  (c) evaluate per-tile 4bpp multi-palette packing (checking shared 16-palette budget), and
  (d) only propose `bpp_8` or extra BG layers when explicitly requested or verified safe against VRAM/BG-pool limits (`bn_bgs_manager.cpp:581`) via build + playtest.
- When committing a targeted map quantization fix, revert unrelated files under `graphics/` and stage only the target map's assets.

## 11. Collision mask & spawn validation (never violate)
- Before committing any map, mask, collision, or spawn change, run `python3 tools/check_masks.py`
  (or `python3 tools/check_masks.py --map <name>` for a single map) and fix all hard `ERROR`s
  before pushing. `MISSING MASK` is a warning unless `--strict-missing` is passed.
- The report is written to `tmp_playtest/mask_report.md` (gitignored) and totals are printed to stdout.
- Exit code is non-zero when any hard `ERROR` occurs (dimension mismatch, blocked/out-of-bounds spawn,
  failed 3x3 walkable-box check, or trapped spawn pocket below `MIN_POCKET_ABS`).
