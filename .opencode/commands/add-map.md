# /add-map

Adds a new island/zone map to the One Piece GBA asset pipeline end-to-end, following the repo's 4bpp/VRAM rules and CI workflow.

Usage: `/add-map <island/zone name>`

Arguments:
- `$ARGUMENTS` — the island/zone name (e.g. `elbaf_zone1_harbor`).

Steps:
1. Read `AGENTS.md` and `GBA_QUANTIZATION_RULES.md` fully before making changes.
2. Read `tools/gen_assets.py` to see how existing maps are registered (BG/FG builders, palette banks, tile caps, sea-view pair `_sea_l`/`_sea_r`).
3. Read existing map/warp definitions in `src/` (`world_registry.h`, `sea_tps.h`, `iso_town.h`, `main.cpp`) to mirror the wiring pattern (globe coordinates, docking radius, display name, sea-view assets, Dock / Return-to-Sea triggers).
4. Add the map cleanly to `tools/gen_assets.py` (new builder + registration) and wire it into `src/` (world registry + sea view + docking). Do not touch unrelated maps/helpers — zero regressions on completed arcs.
5. Run `python3 -m py_compile tools/gen_assets.py`.
6. Generate the quantized `graphics/` assets for the map via the pipeline (never drop unquantized PNGs into `graphics/`).
7. Inspect `git diff --stat` to confirm only intended files changed (no stray `graphics/` churn, no `tools/__pycache__/`). Revert any unintended changes.
8. Commit only the intended files (never `git add .` / `git add -A`).
9. Push to `main`.
10. Verify the GitHub Actions `Build GBA ROM` workflow passes. Do NOT require local `make -j4` if `devkitARM` is not installed; CI builds the ROM.
