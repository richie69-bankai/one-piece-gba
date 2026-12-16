# Explicit Collision Layer Workflow (`masks/col_<zone>.png`)

## Purpose
Define a deterministic, artist-verifiable workflow for authoring and maintaining 512×512 GBA map collision layers (`walkable`, `blocked`, `warp`) per zone without ever guessing walkability from visual RGB colors, brightness, or palette heuristics.

## Core Rules

### 1. Strict Separation of Visual Tiles and Explicit Collision Masks
- **Single Source of Truth:** Every playable 512×512 zone stores its collision/warp layer in `masks/col_<zone>.png` (512×512 lossless RGB PNG, aligned to the 64×64 grid of 8×8 GBA tiles). Never infer collision from `bg_<zone>.bmp` pixel colors.
- **Canonical Mask Color Encoding:**
  - `#00FF00` (**Green** — `walkable`): Roads, streets, stone plazas, harbor piers, canal/mountain bridges, viaducts, front and back staircases, courtyard terraces, and behind-prop walkways (behind fountain crowns, pillars, archways, and roof eaves).
  - `#000000` (**Black** — `blocked`): Building walls/footprints, sheer cliff faces and drop-offs, deep water/canals/lava/hazards, bridge side railings, and **bottom base footprints only** of props/fountains/statues.
  - `#0000FF` (**Blue** — `warp`): Wide full-corridor, full-bridge, or full-staircase zone transition / harbor departure trigger bands (`>= 48–64 px` wide). Every `#0000FF` pixel is also treated as walkable in the compiled 64×64 bitboard so players can smoothly walk into the exit.
- **Zero Art Re-Quantization:** Editing `masks/col_<zone>.png` must never alter or re-quantize `bg_<zone>.bmp` / `bg_<zone>_fg.bmp` visual tiles.

### 2. Tight Foot-Anchored Player & Crew Collision
- Anchor the player and crew follower collision hitbox at the **bottom-center feet** (`~10×8 px`, e.g., `feet_y = py + 11`, `half_w = 5`, `half_h = 3` in Butano world space).
- Keep upper visual crowns (fountain tops, arch lintels, roof overhangs, tree canopies) passable behind them — either via Priority 1 `_fg.bmp` overhangs or by keeping only the prop's ground base `#000000` in `masks/col_<zone>.png`.
- Never place walkable bridge decks or stair treads on Priority 1 FG; characters must walk **on top** of bridges and stairs.

### 3. Wide Corridor/Bridge/Stair Warps & Visible Exit Signifiers
- Every zone transition and sea/harbor departure trigger must span the full width of its road, bridge mouth, pier tip, or staircase landing (`48–64+ px` wide) in both `masks/col_<zone>.png` (`#0000FF`) and `src/main.cpp`.
- Place arrival spawns at least `3+` walkable tiles (`>= 24 px`) inside the green `#00FF00` region outside any `#0000FF` warp band, guarded by `warp_cooldown` + `warp_armed` anti-loop latches.
- Render a lightweight pulsing ground marker (`ExitSignifiers`: gold pin for zone warps, cyan pin for sea/harbor departures) at every active exit so players immediately see where exits lead.

### 4. Pre-Commit Debug Overlay & BFS Verification
- Every build via `tools/gen_assets.py` reads `masks/col_<zone>.png` through `load_explicit_collision_mask()`, asserts BFS connectivity across all `#0000FF` warp tiles, compiles `src/world_maps.h` (`COLL_*`), and exports `debug_overlays/debug_col_<zone>.png` (blending `bg_<zone>.bmp` with semi-transparent **Green** = walkable, **Red** = blocked, **Blue** = warp).
- Before committing, visually inspect `debug_overlays/debug_col_<zone>.png` to confirm:
  1. Every bridge, viaduct, staircase (front and back), pier, and main street forms an unbroken green path connecting all blue exit warps.
  2. Zero red tiles block bridges, stairs, archways, or doorway landings.
  3. Zero green tiles bleed onto cliffs, deep water/canals, or building roofs/walls.
