# TASK — Overnight Handoff: New World (FMI → Elbaf) Only

## Hard Scope Allowlist (ONLY these may be touched)
New World maps/zones from Fish-Man Island through Elbaf, per `src/world_registry.h` (region == "NEW WORLD", town_id 24–31) — all confirmed present in `raw_maps/`:

| # | Map (registry name) | Town ID | raw_maps/ source files |
|---|---------------------|---------|------------------------|
| 1 | FISH-MAN ISLAND | 24 | `raw_maps/fishman_island/`, `fmi_zone1_gyoncorde.png`, `fmi_zone2_coral_mermaid.png`, `fmi_zone3_waterwheel_forest.png`, `fmi_zone4_ryugu_palace.png` |
| 2 | PUNK HAZARD | 25 | `raw_maps/punk_hazard/`, `ph_zone1_burning_factory.png`, `ph_zone2_central_lake.png`, `ph_zone3_caesar_lab.png`, `ph_zone4_frozen_peaks.png`, `ph_zone5_g5_shipwreck.png`, `punk_hazard_macro.png` |
| 3 | DRESSROSA | 26 | `raw_maps/dressrosa/`, `dr_zone1_sebio_acacia.png`, `dr_zone2_carta_primula.png`, `dr_zone3_colosseum_smile.png`, `dr_zone4_flower_hill.png`, `dr_zone5_kings_plateau.jpg`, `dr_zone6_green_bit.png`, `dressrosa_macro.png` |
| 4 | ZOU | 27 | `raw_maps/zou/` |
| 5 | WHOLE CAKE IS. | 28 | `raw_maps/whole_cake_island/` |
| 6 | WANO COUNTRY | 29 | `raw_maps/wano/` |
| 7 | EGGHEAD ISLAND | 30 | `raw_maps/egghead/` |
| 8 | ELBAF | 31 | `raw_maps/elbaf/` |

Out of scope (do not touch): all East Blue & pre-FMI islands (Alvida's Ship, Foosha Village, Shells Town, Orange Town, Syrup Village, Baratie, Arlong Park, Loguetown, Reverse Mtn, Twin Cape, Whisky Peak, Little Garden, Drum Island, Alabasta, Jaya, Skypiea, Water 7, Enies Lobby, Thriller Bark, Sabaody Arch., Marineford HQ, Amazon Lily, Impel Down) plus LVNEEL/OHARA/BATERILLA.

## Hard Do-Not-Touch List
- All East Blue & pre-FMI islands listed above (any map/mask/collision/spawn change)
- All character/ship/UI sprites (graphics/ sprite sheets, `process_sprite_*` in `tools/gen_assets.py`)
- All story/battle C++ logic (`src/` combat, AI, dialogue, sea-view/docking wiring outside the allowlist)
- `src/world_registry.h` (never edit — registry is read-only reference for this task)
- `masks/*.png` (never commit or modify mask sources)
- Already-verified FMI Plaza spawn fix (do not reopen COLL_FMI_ZONE1 spawn logic)

## 4 Active Workflows / Rules (run in this order)

### 1. Memory (`TASK.md`) — checkpoint after every island/zone
- Update the checkbox `[x]` for each island/zone the moment it is done, so crashes/timeouts never redo completed work.
- Resume on crash by reading `TASK.md` + `git status` (AGENTS.md §6).

### 2. Quantization (`tools/audit_quantization.py` + AGENTS.md §10)
- Scope: New World maps only (FMI → Elbaf).
- Run `python3 tools/audit_quantization.py --map <name>` per map; inspect `tmp_playtest/quantization_report.md` (never `Read` the PNGs).
- Flag/fix quantization defects ONLY where source originals actually exist in `raw_maps/`.
- Log sources absent from `raw_maps/` cleanly as `MISSING SOURCE` — never guess or fabricate art.
- Fix order per §10: (a) `dither=Image.Dither.NONE`/light ordered dither, (b) perceptual LAB with BGR555-aware rounding + index-0 transparency, (c) per-tile 4bpp multi-palette packing, (d) `bpp_8`/extra BG layers only if verified safe vs VRAM limits.

### 3. Collision & Spawn Validation (`tools/check_masks.py`)
- Run `python3 tools/check_masks.py` scoped to FMI → Elbaf; run `python3 tools/check_masks.py --map <name>` after each edit.
- Fix hard `ERROR`s only: dimension mismatches, blocked/out-of-bounds spawns, failed 3x3 walkable-box, trapped BFS pockets below `MIN_POCKET_ABS`.
- Geometry rule: curved/diagonal walkable clearance only — never giant axis-aligned rectangles; never block overhead arch openings (AGENTS.md §9: block pillar bases + flanking walls only, arch corridor stays open).
- `MISSING MASK` for unmasked islands is a warning, leave as-is (no `--strict-missing`).

### 4. Playtest & Bug Inspection (`AUTO_PLAYTEST`, `tools/auto_playtest.lua`, `tools/analyze_playtest.py`, `Bugs/known_fixes.md`)
- Priority: remaining FMI bugs first — Fountain Amphitheater basin ellipse, curved east/SE colonnade ring walls, lower arched stone bridge mouth (`Bugs/fmi zone 1.mp4`), Seashell-House Village diagonal staircases (if `Screenshot_20261220_195324_db515fc9b37c13f2bb1ae70a5.png` is available — it is tracked on main).
- Inspect images/video ONLY with Python `PIL`/`numpy`/`ffmpeg`/`cv2` (never `Read` on images/video per AGENTS.md §7).
- Save ASCII `.`/`#` slices + reports to `tmp_playtest/`.
- Read `Bugs/known_fixes.md` before debugging; append root-cause entries after fixes.

## Nightly Verification Gate (before any commit/push)
1. `git diff --name-only` must touch ONLY allowlisted FMI → Elbaf files — revert any out-of-scope file immediately.
2. `python3 -m py_compile` on any edited Python tool.
3. Run `python3 tools/check_masks.py` (fix hard ERRORs first).
4. `tmp_playtest/` reports (incl. `quantization_report.md`, `mask_report.md`, playtest ASCII slices) uploaded as workflow artifacts for morning review.
5. Commit ONLY intended files (never `git add .` / `git add -A`; never `masks/*.png`, never `src/world_registry.h`, never `tools/__pycache__/`).

## Progress checklist
- [ ] FISH-MAN ISLAND (zones 1–4): quantization audit, collision/spawn check, FMI bug playtest
- [ ] PUNK HAZARD (zones 1–5): quantization audit, collision/spawn check
- [ ] DRESSROSA (zones 1–6): quantization audit, collision/spawn check
- [ ] ZOU: quantization audit, collision/spawn check
- [ ] WHOLE CAKE IS.: quantization audit, collision/spawn check
- [ ] WANO COUNTRY: quantization audit, collision/spawn check
- [ ] EGGHEAD ISLAND: quantization audit, collision/spawn check
- [ ] ELBAF: quantization audit, collision/spawn check
- [ ] Nightly gate passed + `tmp_playtest/` artifacts uploaded
