# One Piece GBA — Visual Style Guide (Sword of Mana / Minish Cap Hierarchy)

Canonical art direction and GBA 4bpp hardware contract for Dawn Island and all future islands on `feat/fmi-fixed-tps-test`.

---

## 1. Master 4bpp Palette & Outline Contract

### Transparency & Color Precision
- **Index 0 = Transparency:** Every 4bpp sprite and BG palette bank reserves local index `0` as magenta `(255, 0, 255)` (`TRANS_KEY`). Opaque BG pixels must use local indices `1..15`.
- **15-bit GBA Snapping:** All colors are snapped to BGR555 (`0..31` per channel, 8-step RGB) with `dither=NONE` and opaque-only `MAXCOVERAGE` quantization so transparent fill never dilutes the 15 visible slots.

### Figure-Ground Outline Hierarchy (Minish Cap / Sword of Mana)
- **Near-Black Outlines (`#080810`–`#181420`) — Interactive Foreground ONLY:**
  - Reserved strictly for **Luffy**, **NPCs** (Makino, Mayor Woop Slap, Curly Dadan), **Bandits/Enemies**, **Giant Boar/Wildlife**, and **Pickups/Interactables** (Meat, Fish, Boat).
  - Guarantees instant silhouette readability against any terrain.
- **Colored / Tinted Edge Outlines — Terrain & Static Props:**
  - Grass, paths, roofs, walls, cliffs, and foliage use darkened hue-shifted edge outlines (deep emerald for foliage, warm umber for timber, slate-violet for stone/cliffs, deep cobalt for water) — never pure black.

### Material Separation Across BG Palette Banks (4bpp Multibank)
| Bank | Material Role | Dawn Island Palette |
|---|---|---|
| Bank 0 | Ground, Meadows & Paths | Warm emerald grass, sunlit clover, worn dirt/cobble |
| Bank 1 | Water, Surf & Foam | Deep azure, turquoise shallows, crisp white foam (indices 6 & 10 shimmer-cycled) |
| Bank 2 | Stone, Cliffs & Masonry | Warm limestone, shaded slate-ochre, plum-umber crevice shadows |
| Bank 3 | Wood, Piers & Roofs | Cedar planks, terracotta/moss thatch, dark timber beams |
| Bank 4 | Foliage & Trees | Olive/emerald canopy clusters, sunlit leaf highlights |
| Bank 5+ | Accents, Lanterns & Props | Warm lantern amber, tavern signs, flowers, crates |

### Island Signature Hue Pairs
- **Dawn Island (Foosha / Mt. Corvo):** **Warm Emerald + Limestone** (sunlit coastal meadows, cream/limestone walls, turquoise harbor).
- **Future Islands (Palette-Bank Swap Pattern):**
  - *Alabasta / Whisky Peak:* Desert Ochre + Sandstone (swaps Banks 0/2/4 while preserving shared outline, shadow, and UI/HUD slots).
  - *Drum Island:* Frost Cobalt + Pine Slate.
  - *Wano Country:* Vermilion + Ink Indigo.

---

## 2. Lighting, Atmosphere & Juice (Butano Pool-Safe)

- **Time-of-Day via Palette Tinting (Zero Extra Full-Screen BGs):**
  - Morning (`world_time=0`): neutral / warm dawn tint.
  - Day (`world_time=1`): crisp full-saturation base palette (`fade = 0`).
  - Sunset (`world_time=2`): warm amber fade (`bn::color(28, 12, 4)`, intensity `0.14` overworld / `0.36` TPS ocean).
  - Night (`world_time=3`): cool blue-violet fade (`bn::color(2, 4, 14)`, intensity `0.26` overworld / `0.48` TPS ocean).
  - Never allocate extra full-screen BGs for lighting overlays (protects `bn_bgs_manager` pool limits).
- **Shared Shadow & Depth-Sort Discipline:**
  - All actor ground shadows (`luffy_sh`, `npc_sh[]`) and dust puffs share a single `z_order = 10` layer.
  - 3/4 actor depth sorting uses 8 coarse 32px Y-buckets (`foot_z` in `[-4..+3]`) + 2 shared UI layers (`UI_Z_FRAME = -400`, `UI_Z_TEXT = -450`), staying well within Butano's 16-layer sort limit (`bn_sorted_sprites`).
- **Standardized Movement & Combat Juice:**
  - **Footsteps / Dash:** 2–3 frame dust/ripple puff (`UI_DUST_SM` → `UI_DUST_LG`) synced to cooldown-gated JDSherbert `sfx_footstep` / `sfx_dash`.
  - **Combat Impact:** 2-frame white/star hit-flash (`UI_HIT_STAR`) + walkable-checked knockback + 4-frame hitstop & 8-frame camera shake on heavy moves (Gum-Gum Bazooka).
  - **Ambient Shimmer:** Cycle 2–3 dedicated `bg_palette_ptr` RGB slots every ~12–16 frames (e.g. Dawn Island `dawn_pal` indices 6 & 10) for water/lantern life with zero extra OBJ or BG cost.

---

## 3. Pre-Build Asset Guardrail

Run before committing any new or modified `graphics/*.bmp` asset:

```bash
python3 tools/check_visual_assets.py
```

Checks enforced:
1. Index 0 == magenta `(255, 0, 255)` transparency on 4bpp sprites and regular BGs.
2. Exact 8×8 pixel alignment (and valid GBA hardware OBJ dimensions for sprites).
3. Palette size / bank limits (`≤ 16` colors for 4bpp, `≤ 256` colors / 16 banks for `bpp_4_manual`).
4. `≤ 1,024` unique 8×8 tiles (with H/V/HV flip dedup) for all static `regular_bg` tilesets, while exempting the 84-chunk Dawn Island 768-tile ring-buffer stream (`bg_dawn_c*_*.bmp`).
