# /fix-collision

Audits and fixes collision mask packing vs. C++ lookup alignment for an island/zone, enforcing the known-fix rules and CI workflow.

Usage: `/fix-collision <island/zone name>`

Arguments:
- `$ARGUMENTS` — the island/zone name (e.g. `elbaf_zone1_harbor`).

Steps:
1. Read `AGENTS.md` and `Bugs/known_fixes.md` before making changes. Apply any matching root-cause fix first (never leave active islands in `temporary_all_walkable`; never use standalone dilation on collision masks).
2. Audit Python mask packing in `tools/gen_assets.py` against the C++ collision lookup in `src/` (alignment of bitmask grid, `pack_coll_64`/`128`/`192` offsets, spawn coordinates, pier/bridge/warp trigger alignment).
3. Apply the color rules with zero bleed:
   - Green = walkable
   - Black = blocked/solid
   - Yellow = ignore
   - Blue = jump/warp trigger
4. Print the blocked-% for the zone and confirm every bridge, staircase, pier, and main street forms an unbroken walkable path connecting all exit zones with zero red walls blocking stairs/bridges (no 1-tile pinches for the `11×9` hitbox).
5. Run `python3 -m py_compile tools/gen_assets.py`.
6. Inspect `git diff --stat` to confirm only intended files changed (no stray `graphics/` churn, no `tools/__pycache__/`). Revert any unintended changes.
7. Commit only the intended files (never `git add .` / `git add -A`).
8. Push to `main`.
9. Verify the GitHub Actions `Build GBA ROM` workflow passes. Do NOT require local `make -j4` if `devkitARM` is not installed; CI builds the ROM.
