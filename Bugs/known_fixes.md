# Known Fixes & Root-Cause Registry

Seed bugs and their mandatory root-cause fixes for the One Piece GBA asset pipeline. Read this file **before debugging** anything in `tools/gen_assets.py` or `src/`, and **append a new entry here after solving any bug** (root cause + fix, never just the symptom).

## 1. Active islands must never stay in `temporary_all_walkable`
- **Rule:** Never leave an active island/zone flagged in `temporary_all_walkable` inside `tools/gen_assets.py`. That mask forces every tile walkable, bypassing collision and breaking BFS walkability / `11×9` hitbox checks for the finished map.
- **Fix:** Remove the island from `temporary_all_walkable` once its real collision bitmask is packed and verified, then regenerate only that map's `graphics/*.bmp` + `.json` pair and re-run BFS from spawn.

## 2. Collision masks: no standalone dilation
- **Rule:** Never apply standalone dilation to collision masks — it bleeds green (walkable) into water / blocked tiles, creating false walkable corridors and sea-to-land softlocks.
- **Fix:** Use `NEAREST` resize + morphological closing: `dilate(2px)` then `erode(2px)` (net-zero footprint, cleans noise without bleeding into neighbors). Then re-verify `green = walkable / black = blocked / yellow = ignore / blue = jump` with zero bleed and check `git diff --stat` for unintended mask churn.

## 3. Git hygiene: no unintended graphics regenerations
- **Rule:** Never commit unintended `graphics/*.bmp` (or `*.json`) regenerations, and never commit `tools/__pycache__/`. These bloat the diff and can break the `Build GBA ROM` GitHub Actions workflow.
- **Fix:** Before committing, run `git diff --stat`; revert any stray `graphics/` or `tools/__pycache__/` changes that were not part of the intended island edit. Stage only the intended files (never `git add .` / `git add -A`).

## How to add a new fix
1. Describe the bug symptom observed.
2. State the root cause (exact function / line in `tools/gen_assets.py` or `src/`).
3. State the fix applied and verification performed (`py_compile`, `git diff --stat`, CI `Build GBA ROM`).
4. Sign off with date + map/zone affected.
