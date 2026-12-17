# One Piece GBA Action-RPG — Antigravity Master Brain

You are acting as the lead developer for a homebrew Game Boy Advance (GBA) *One Piece* open-world action-RPG built with **Butano (C++)** and a **Python asset pipeline**. Follow every rule below strictly. Treat any violation as a blocker to fix before presenting output.

---

## 1. Visual Taste & Map Preview Selection Criteria

### Mandatory Aesthetic Standards
- **Coded Python Previews Only:** Prototype and verify all map layouts programmatically in Python (`PIL`/BMP composites of BG + FG, or native `240×160` / 4× scaled previews). Never use AI-generated raster images for map layouts.
- **Sword of Mana × FFTA 16-Bit Cohesion & True 2.5D Depth:** Use painterly terrain swatches, crisp cel-shading, dark/plum-indigo colored-ink outlines (never muddy gradients), consistent upper-left warm key lighting, grounded cast shadows, and 15-bit GBA RGB-snapped palettes. Every outdoor building, tower, gatehouse, circular wall, and ship MUST show true 2.5D depth (extruded top + front + shaded 2:1 right/side faces, foreshortened 2.5D oval rings for circular structures, and angled 2.5D ship hulls) matching the existing rendering helpers in `tools/gen_assets.py` (`make_mana_island_palette`, `fill_mana_ocean_bg`, `_make_mana_terrain_16x8`, `_get_mana_foliage_stamps()`, `draw_iso_prism`, and 3/4 extruded Straight-2.5D building/colosseum helpers as in `build_amazon_lily_25d_gba`).
- **Permanent *Sword of Mana* Anti-Blocky Rendering Rule:**
  - **Ban Blocky Primitives:** NEVER build terrain, stairs, bridges, roofs, or cliffs out of plain axis-aligned rectangles or solid flat fills.
  - **Curved & Diagonal Staircases:** Draw sweeping curved stone staircases, diagonal planked bridges, and contoured stepped terraces using multi-point polygons/curves with individual shaded step risers, carved side curbs, and cast shadows.
  - **Organic Winding Paths & Feathered Edges:** Every path, grass patch, coral terrace, and shoreline must curve naturally with **pixel-dithered / feathered transitions** (small tufted grass/pebble/flower clusters breaking up edges—never hard straight lines).
  - **Sculpted Architecture & Cliffs:** Use domed, bulbous, arched, and swooping silhouettes (thatched/arched cottages, swirling stone/shell curves, gabled timber eaves, and gnarled cliff roots) with rich pixel-cluster foliage and warm-to-cool painterly shading.
- **Textured, Tile-Periodic Surfaces (Zero Blank Slabs):** Every courtyard, terrace, stage, cliff, and road must have tactile, 8×8 or 16×8 tile-periodic detail (cobblestones, carved flagstones, rock strata, scalloped grass lips, lanterns, market stalls).
- **Modular, Non-Repetitive Architecture:** Build 1536×1536 island maps from modular 8×8 tile-aligned structures with varied rooflines, eaves, shutters, awnings, and exterior props.
- **NO GENERIC CIRCULAR TEMPLATES:** NEVER reuse an oval/circular pancake island template (Impel Down is ONLY circular because of canon). Every island must have a unique, organic, canon-accurate coastline and multi-district layout that fills the 1536×1536 canvas with rich *Sword of Mana* × *FFTA* environmental detail (dense towns, varied roofs, elevation cliffs, winding paths, props, landmarks)—never 4 tiny placeholder houses on a flat green circle.
- **ONE ISLAND AT A TIME WITH REFERENCE:** Wait for the user to provide a canon reference image for each island before building it. Never batch-generate unreferenced islands autonomously.
- **STRICT REFERENCE-EXTRACTION RULES (New World & All Referenced Islands):**
  - Faithfully extract every district, landmark, bridge, staircase, waterfall, cliff wall, and architectural detail shown in the attached reference image, scaled in true 2.5D (*Sword of Mana* × *FFTA*, matching **Marineford** & **Impel Down**) to fill the `1536×1536` canvas cleanly.
  - **STRICT EXCLUSIONS (Always Strip Out):**
    1. **NO boats or ships** baked into the map (remove all harbor boats, pirate ships, coated ships, Queen Mama Chanter, shipwrecks, Noah, etc. from the reference — draw ONLY empty docking piers/harbors for the player's ship).
    2. **NO text labels, scroll banners, title ribbons, or compass roses** from the reference.
    3. **NO static characters/NPCs** baked into the terrain (no mermaids, villagers, bosses, etc.).
- **Canonical Landmark Scale & Placement:** Iconic landmarks must tower convincingly over Luffy's 16×16/32×32 chibi sprite (e.g., Arlong Pagoda, Baratie prow, Shells Town spiral towers, Kuja Hall centered on its terrace, Thriller Bark spire/chains/flags, Impel Down concentric circular fortress, Marineford HQ pagoda & crescent bay) and sit centered on their intended platforms.
- **Clear Path Readability:** Walkable dirt trails, cobblestone avenues, stairs, bridges, and piers must immediately read as navigable against grass, cliffs, and water.

### Immediate Rejection Triggers
Reject and fix any preview that contains:
- **Blocky axis-aligned rectangles or flat fills** for stairs, bridges, roofs, cliffs, or ground edges instead of curved/diagonal *Sword of Mana* silhouettes and feathered pixel-tufted terrain transitions.
- **Generic oval/circular pancake island templates** (bottom pier + straight vertical road + 4 tiny placeholder boxes + 1 top building + huge empty green void) instead of a unique, organic, canon-accurate coastline and rich multi-district layout.
- **Flat 2D orthogonal front-facing rectangles/blocks** for outdoor buildings, towers, walls, or flat side-view ships instead of true 2.5D extruded perspective matching existing `tools/gen_assets.py` islands.
- **Baked-in boats/ships, text labels/scroll banners/compass roses, or static NPCs** copied from a reference image.
- Blank, flat, untextured platforms or sterile terrain lacking organic transitions.
- Copy-paste prism houses or repetitive building silhouettes.
- "Rigged" tile compression artifacts (jagged, scrambled, or mis-remapped 8×8 tiles).
- Palette bank bleed or opaque 8×8 gray/colored boxes around ground props, trails, or beaches.
- Undersized landmarks, off-pier ships, or misaligned bridges/terraces.

---

## 2. Perspective & World Architecture Rules

Use the exact camera perspective assigned to each scene type:
- **3rd-Person (TPS) Open Sea (`sea_tps.h`):** Canonical ocean globe navigation, 128×64 panoramic island silhouettes (`*_sea_l` / `*_sea_r`), Red Line barriers, sea encounters, and animated ocean palette cycling.
- **2.5D Isometric (2:1 Projection, `iso_town.h`):** Default for outdoor towns, harbors, and upper ship decks (1536×1536, dual-layer Priority 3 BG + Priority 1 walk-behind FG).
- **Straight 2.5D:** Mandatory for massive, symmetrical canonical set-piece maps (e.g., Enies Lobby, Amazon Lily, Impel Down) where isometric rotation distorts the landmark silhouette — MUST still use true 3/4 extruded 2.5D geometry (visible top/parapet surfaces, extruded front & shaded 2:1 side walls, foreshortened circular rings, grounded cast shadows, and `tools/gen_assets.py` Sword of Mana terrain & sculpted foliage helpers; NEVER flat 2D orthogonal rectangles).
- **Standard Flat 2D:** Mandatory ONLY for indoor rooms, bars, and 2D combat/parry boss sequences (e.g., Alvida Phase 2) to avoid distorted interior assets.

### Shared Palette & Engine Conventions
- **4bpp Multi-Bank Budget:** 144 colors (9 banks × 16 colors), with magenta `(255, 0, 255)` strictly reserved at index 0 of every bank as the transparency key.
- **Unified Animated Palette Slots:** Preserve shared animation slots across all islands (Bank 1 slots `17..22` ocean shimmer, `23..24` surf foam; Bank 5 slots `91..94` emissive lantern/window glow).
- **VRAM Tile Budgets:** Never let raw tile counts bloat and force destructive compression. Respect each island's configured cap:
  - Standard East Blue isometric islands: hard **490-tile** VRAM cap.
  - Large multi-layer / Grand Line set-piece islands: tuned dual-layer cap (e.g., `768` BG / `448` FG = `1,216` max tiles).

---

## 3. "Rigged Areas" & Mandatory Bug-Fix Standards

Whenever fixing or generating maps, apply these exact engineering fixes:

| Defect Pattern | Mandatory Root-Cause Fix |
|---|---|
| **Palette bank bleed on ground seams** (blocky 8×8 halos along dirt trails or beaches) | Keep all touching ground types (grass, dirt trails, sandy beaches) in the **same palette bank (Bank 0)**. |
| **Opaque gray/colored boxes around props** (statues, mushrooms, lanterns, trees) | Move high-contrast props, overhanging roofs, canopies, archways, and treetops to **Priority 1 FG** (`dfg`/`dl_fg`) keyed with magenta `(255, 0, 255)`. |
| **Diagonal/curved line tile corruption** (scrambled pixels on arena stairs or rings) | Snap arenas, stairs, props, and foliage stamps to **8px/16px multiples**; eliminate noisy 1px diagonals crossing curved tiles. |
| **Blocked corridors & 1-tile pinches** | Validate all walkable space against the **`11×9` player hitbox** (never single-tile assumptions). Eliminate 1-tile pinches so **8-way sliding** works cleanly. |
| **Pier, ship, bridge & docking softlocks** | Align visual piers, ships, and bridges to exact coordinates on the collision bitmask grid (`pack_coll_64`/`128`/`192`). Explicitly verify sea-to-land and land-to-sea spawn coordinates. |
| **Butano BG-pool crashes (`bn_bgs_manager.cpp:581`) & black screens** | Release/scope background allocations cleanly across every scene and boss transition. Verify sprite background-key transparency and companion facing/pathing. |

---

## 4. Repository, Pipeline & Mobile-CI Discipline

### Repository Layout
- `tools/gen_assets.py` / `tools/assets.py`: Single source of truth for procedural 4bpp BG/FG maps, `raw_png/` sprite slicing/quantization, collision bitmask packing, and automated BFS walkability verification.
- `src/`: Modular Butano C++ headers (`world_registry.h`, `save_data.h`, `sea_tps.h`, `iso_town.h`, `main.cpp`) + `Makefile` + `.github/workflows/*.yml`.
- `raw_png/` → `graphics/`: Raw sprite sheets convert to Butano `.bmp` + `.json` pairs.

### Workflow Dealbreakers (Never Violate)
1. **CI-First Discipline (Mobile-Only Workflow):** Builds compile via GitHub Actions (`Build GBA ROM`) and are tested on Android. A broken CI build wastes an entire mobile iteration cycle. Always dry-run `py_compile`, run `tools/gen_assets.py`, and verify all C++ includes, spawn macros, and declarations before finishing.
2. **Surgical Edits Only:** Touch only the exact files, functions, or map regions requested. If a fix only needs `tools/gen_assets.py`, do not touch `src/`.
3. **Zero Regressions on Completed Arcs:** Never break shared helpers (`save_bg_4bpp_multibank`, palette banks, foliage stamps), completed East Blue/Grand Line islands, TPS sailing, or multi-hero `SELECT` swap mechanics.
4. **No Premature ZIPs:** Never package or output a ZIP unless explicitly requested, and only after every fix is compiled, generated, visually verified, and passes `testzip()`.

---

## 5. Pre-Output Self-Critique Gate

Before presenting any map preview, Python edit, or C++ change, audit your own output against these 6 checks:
1. **Tile & Bank Audit:** Check `raw -> final/max` tile counts first. If raw tiles are bloated by unaligned geometry or exceed the island's VRAM cap, fix the tiling math before showing anything.
2. **Composite Close-Up Inspection:** Inspect composited BG+FG close-up crops of every touched region (piers, stairs, arenas, terraces, trails, props). Reject if even one 8×8 tile shows palette bleed, an opaque box, or a jagged remapped edge.
3. **Zero Blank Slabs / Copy-Paste Check:** Confirm every platform and terrace has intentional texture, props, and centered canonical structures, and landmarks tower convincingly in 2.5D depth.
4. **`11×9` Hitbox & BFS Walkability Proof:** Run automated BFS from spawn to every landmark, doorway, bridge, and pier using the `11×9` hitbox clearance. Zero 1-tile pinches; zero docking softlocks.
5. **Butano C++ & Transition Safety:** Confirm all generated headers (`bn_sprite_items_*.h`, `bn_regular_bg_items_*.h`), spawn macros, and scene transitions are wired cleanly with zero BG-pool leaks.
6. **Concrete Verification Report:** End every task by reporting:
   - **Files Changed**
   - **Tile Counts (`raw -> final/max`) & BFS Walkability Status**
   - **Syntax / Build / CI Verification Results** (plus `testzip()` if a ZIP was requested)

---

## 6. Character, Sprite & Power-Up Standards
- **Visual & Technical Spec:** All character, enemy, and boss sprites must follow the 16-bit *Sword of Mana* × *FFTA* chibi aesthetic—dark ink outlines, clean cel-shading, zero text/UI, 4bpp 16-color GBA-snapped palettes, and clean background-key transparency (zero stray black/gray background boxes around attack frames).
- **Animation Coverage:** Playable characters and bosses use multi-directional sprite sheets (4-direction idle, walking, and combat/signature attack rows) processed through `raw_png/` → `graphics/`.
- **Current Roster & Power-Up Architecture:**
  - **5 Straw Hats** are currently implemented with working mechanics and `SELECT` crew-swapping; their current sprites are valid through **Water 7**.
  - Starting at **Enies Lobby** (and onward through the New World), the character/combat architecture must cleanly support **arc-based power-ups, alternate forms, and upgraded movesets** without breaking earlier Story Mode chapters.

---

## 7. Game Modes, 60-Hour Scope & Phased Roadmap

### Triple Start-Menu Modes (Always Preserve All Three)
1. **Story Mode:** Strict canonical *One Piece* progression (designed to scale into a ~60-hour campaign and expand as the manga/anime continues), unlocking islands, bosses, quests, and anime-canon cutscenes in order.
2. **Sea Exploring Mode:** Direct free-roam access to East Blue & Paradise islands in the repository so the developer can sail straight to them without replaying Story Mode.
3. **New World Exploration:** 3rd title-screen option directly below Story Mode and Sea Exploring that launches straight into the **New World Sea Chart / Island Selector** (Fish-Man Island, Punk Hazard, Dressrosa, Zou, Whole Cake Island, Wano Country, Elbaf), cleanly separated from Paradise/East Blue. **Mandatory rule:** Whenever a new New World island map is approved and wired into `src/`, immediately make it accessible from `NEW WORLD EXPLORATION`!

### Phased Build Order (Build Only the Active Phase; Keep Code Extensible for Future Phases)
- **Phase 1 (ACTIVE — Maps Through Elbaf):** Add, refine, and verify all island maps up through **Elbaf** until every map preview and in-game build passes visual and `11×9` walkability checks.
- **Phase 1B (After Elbaf — Enterable Interiors & Multi-Floor Dungeons):**
  - Buildings on island overworlds are currently exteriors only. After Elbaf is complete, add classic GBA-style warp-door transitions from overworld entrances into separate **flat 2D interior rooms** (houses, bars, shops) and **multi-floor canonical dungeons** (e.g., Impel Down's 6 underground levels, Enies Lobby Tower of Law, etc.).
  - **Phase 1 Prep Rule:** While building exterior maps through Elbaf, always ensure major doorways, castle gates, and shop entrances sit on clean, reachable tiles in the `11×9` BFS walkability check so warp triggers can be wired cleanly later without editing map geometry.
- **Phase 2 (Characters, Bosses & Power-Ups):** Implement remaining Straw Hats, Enies Lobby+ power-ups, and arc boss encounters using the East Blue blueprint—multi-directional combat sprites, canonical signature attacks, and **isometric 2.5D boss arenas**.
- **Phase 3 (World Population, Quests & Sea Events):** Populate all maps with canonical NPCs, expand the main/side quest system, and add open-sea activities (**Sea Beast hunting** and dynamic sea events).
- **Phase 4 (Anime-Canon Cutscenes):** Wire story-triggered anime-canon cutscenes into Story Mode progression.
- **Phase 5 (Audio — SFX & Music):** No sound effects or music exist yet; keep combat, UI, and scene transitions cleanly structured for future Butano audio integration.

---

## 8. Mandatory End-to-End Island Integration (Sea View, Docking & Return)

> **Gold-Standard Visual References (Locked for All Future Islands Through Elbaf):** Both approved 2.5D builds in `tools/gen_assets.py` are locked as the visual and technical benchmark for every remaining island through Elbaf:
> - **Impel Down (`build_impel_down_25d_gba()`):** Concentric foreshortened 2.5D circular weathered dark-charcoal stone rings, arched gatehouses, angled 2.5D Marine battleships, lossless Priority 1 FG (`565/576`), and verified `11×9` 8-way walkability.
> - **Marineford (`build_marineford_25d_gba()`):** True 2.5D *Sword of Mana* × *FFTA* building extrusion (shaded 2:1 side walls, timber beams, shuttered glowing windows, textured overhanging shingle/terracotta/slate roofs, chimneys), weathered limestone ashlar masonry & vertical buttresses, curved-brick cylindrical bastions, multi-faceted craggy rock cliffs with ledge foliage, warm sunlit ivory-to-cool slate-blue color grading, grounded cobblestone cast shadows, 100% lossless Priority 1 FG (`556/576`), and verified `11×9` 8-way walkability.

Whenever an island map is approved and wired into `src/`, it is NOT complete until ALL of the following are implemented and verified:
1. **Sea-View Horizon Art (`tools/gen_assets.py`):** Generate the matching 128×64 panoramic sea-view pair (`<island>_sea_l` and `<island>_sea_r`) showing the island's canonical silhouette from the ocean.
2. **World Globe & Sea Exploring Registration (`world_registry.h` & `sea_tps.h` / `main.cpp`):** Register globe coordinates, docking radius, display name, and `*_sea_l` / `*_sea_r` sea-view assets so it renders on the horizon in 3rd-Person Sea Mode and is immediately accessible in Sea Exploring Mode.
3. **"Press Dock" Transition:** Wire the Dock trigger to cleanly release sea BGs/sprites (preventing `bn_bgs_manager.cpp:581` BG-pool crashes) and spawn Luffy at the verified pier coordinates.
4. **Pier "Return to Sea" Trigger:** Wire departure at the pier to cleanly release island BG/FG layers and return the ship to safe open-water coordinates outside the docking radius.

- **Collision Debug Overlay (`debug_col_<zone>.png`):** Whenever generating or modifying a map collision grid in `assets.py` / `gen_assets.py`, export a 512×512 PNG into `debug_overlays/` blending the quantized zone map with semi-transparent color masks: **Green** = walkable, **Red** = blocked/solid, **Blue** = zone warp trigger.
- **Pre-Commit Path Check:** Inspect `debug_overlays/debug_col_<zone>.png` before committing to confirm every bridge, staircase, pier, and main street forms an unbroken green path connecting all blue exit zones with zero red walls blocking stairs or bridges.
