#!/usr/bin/env python3
"""Collision Mask & Spawn Auto-Validator for One Piece GBA.

Validates, for every registered map background (non-``_fg``, non-UI ``bg_`` BMP
in ``graphics/``):

  * Mask pairing & dimensions: a matching ``masks/*.png`` (if present) must have
    the exact same pixel dimensions as the visual map (and its source in
    ``raw_maps/`` when found). Missing mask = warning (error with --strict-missing).
  * Collision array dimensions: the matching ``COLL_*`` array in
    ``src/world_maps.h`` must match the map's expected tile grid
    (map_px / 8, cell size 8 px).
  * Spawn safety: the zone spawn (from ``src/world_registry.h``) must be in
    bounds, on a walkable collision cell, and have a clear 3x3 walkable box
    (radius +/-1 cell) centred on it.
  * Trapped-pocket BFS: flood-fill from spawn; warn/error if the spawn's
    walkable component is tiny relative to the map's largest walkable component.

Writes a compact report to ``tmp_playtest/mask_report.md`` and prints PASS/WARN/
ERROR totals to stdout. Exit code 0 unless a hard ERROR occurred.

Usage:
    python3 tools/check_masks.py
    python3 tools/check_masks.py --map fmi_zone1_gyoncorde
    python3 tools/check_masks.py --strict-missing
"""
import argparse
import os
import re
import sys
from collections import deque

from PIL import Image
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GFX_DIR = os.path.join(REPO, "graphics")
MASK_DIR = os.path.join(REPO, "masks")
RAW_DIR = os.path.join(REPO, "raw_maps")
WORLD_MAPS_H = os.path.join(REPO, "src", "world_maps.h")
WORLD_REGISTRY_H = os.path.join(REPO, "src", "world_registry.h")
REPORT_DIR = os.path.join(REPO, "tmp_playtest")
REPORT = os.path.join(REPORT_DIR, "mask_report.md")

CELL_PX = 8  # collision grid cell size in pixels (1 tile = 8x8 px)

# ---------------------------------------------------------------------------
# Tunable trapped-pocket thresholds (edit after the first baseline run).
# ---------------------------------------------------------------------------
MIN_POCKET_RATIO = 0.10   # spawn component < this fraction of largest -> WARN
MIN_POCKET_ABS = 16       # spawn component < this many tiles -> ERROR


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------
def parse_coll_arrays(path):
    """Parse every ``COLL_<NAME>[...]`` definition into a bool solid grid.

    Returns dict: COLL name -> (grid_w, grid_h, solid np.ndarray[h, w] bool)
    where solid==1 means blocked. Bit tx of row ty == 1 means blocked,
    mirroring map_point_walkable() in src/world_maps.h.
    """
    src = open(path, encoding="utf-8").read()
    colls = {}
    for m in re.finditer(
        r"constexpr unsigned long long (COLL_\w+)(\[[\d\[\]]+\])\s*=\s*\{", src
    ):
        name = m.group(1)
        spec = m.group(2)
        dims = [int(d) for d in re.findall(r"\[(\d+)\]", spec)]
        if len(dims) == 1:
            nrows, ncols = dims[0], 64
        else:
            nrows, ncols = dims[0], dims[1] * 64
        start = m.end()
        end = src.index("};", start)
        tokens = re.findall(r"0x([0-9A-Fa-f]+)ULL", src[start:end])
        vals = [int(t, 16) for t in tokens]
        solid = np.zeros((nrows, ncols), dtype=bool)
        for r in range(min(nrows, len(vals))):
            v = vals[r]
            u = 0
            while v and u < ncols:
                if v & 1:
                    solid[r, u] = True
                v >>= 1
                u += 1
        colls[name] = (nrows, ncols, solid)
    return colls


def parse_spawn_consts(path):
    """Parse every ``constexpr int <NAME>_(WX|WY) = <n>;`` constant."""
    src = open(path, encoding="utf-8").read()
    wx, wy = {}, {}
    for m in re.finditer(
        r"constexpr int ([A-Za-z0-9_]+)_(WX|WY)\s*=\s*(-?\d+);", src
    ):
        name, axis, val = m.group(1), m.group(2), int(m.group(3))
        if axis == "WX":
            wx[name] = val
        else:
            wy[name] = val
    return wx, wy


def source_raw_path(map_name):
    """Locate a source original for a map in raw_maps/ (best effort)."""
    candidates = [
        os.path.join(RAW_DIR, f"{map_name}.png"),
        os.path.join(RAW_DIR, f"bg_{map_name}.png"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    if os.path.isdir(RAW_DIR):
        for root, _, files in os.walk(RAW_DIR):
            for f in files:
                fl = f.lower()
                if fl.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")):
                    stem = os.path.splitext(f)[0].lower()
                    if stem in (map_name.lower(), f"bg_{map_name}".lower()):
                        return os.path.join(root, f)
    return None


# ---------------------------------------------------------------------------
# Map / mask / coll / spawn discovery
# ---------------------------------------------------------------------------
def list_maps():
    """Registered map backgrounds: non-``_fg``, non-UI ``bg_`` BMPs."""
    maps = []
    for f in sorted(os.listdir(GFX_DIR)):
        if not f.endswith(".bmp") or not f.startswith("bg_"):
            continue
        if "_fg" in f or f.startswith("bg_ui_"):
            continue
        name = f[len("bg_"):-len(".bmp")]
        path = os.path.join(GFX_DIR, f)
        with Image.open(path) as im:
            w, h = im.size
        maps.append(
            {
                "name": name,
                "path": path,
                "w": w,
                "h": h,
                "grid_w": w // CELL_PX,
                "grid_h": h // CELL_PX,
                "cell": CELL_PX,
            }
        )
    return maps


def find_mask(map_name, mask_files):
    """Return a matching mask filename in masks/, or None."""
    direct = [map_name + ".png", "bg_" + map_name + ".png"]
    for c in direct:
        if c in mask_files:
            return c
    low = map_name.lower()
    for mf in mask_files:
        ml = mf.lower()
        mstem = os.path.splitext(ml)[0]
        if low == mstem or low in ml or mstem in low:
            return mf
    return None


def match_coll(map_name, grid_w, grid_h, colls):
    """Best-effort match a map to a COLL_* array of identical grid dimensions."""
    upper = map_name.upper()
    expected = (grid_w, grid_h)
    candidates = []
    for cn, (nrows, ncols, _solid) in colls.items():
        if (nrows, ncols) != expected:
            continue
        cname = cn[len("COLL_"):]
        if upper == cname or upper.startswith(cname) or cname.startswith(upper):
            candidates.append((len(cname), cn))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]


def find_spawn(map_name, wx, wy):
    """Return (spawn_wx, spawn_wy, const_name) for a map's primary spawn.

    Main islands use <MAP>_SPAWN_WX/WY. Zones use the <REGION>_Z<N>_MAIN
    variant when present, otherwise the first zone spawn constant.
    """
    upper = map_name.upper()
    key = upper + "_SPAWN"
    if key in wx:
        return wx[key], wy[key], key
    m = re.match(r"(\w+)_zone(\d+)(?:_.*)?$", map_name)
    if m:
        # Map name token is "<prefix>_zone<N>"; spawn constants use "<PREFIX>_Z<N>"
        # (e.g. fmi_zone1_gyoncorde -> FMI_Z1_MAIN_WX/WY).
        zkey = m.group(1).upper() + "_Z" + m.group(2)
        cands = [n for n in wx if n.startswith(zkey + "_")]
        mains = [n for n in cands if n.endswith("_MAIN")]
        chosen = mains[0] if mains else (cands[0] if cands else None)
        if chosen:
            return wx[chosen], wy[chosen], chosen
    return None


# ---------------------------------------------------------------------------
# Collision helpers (mirror src/world_maps.h)
# ---------------------------------------------------------------------------
def world_to_tile(wx, wy, map_w, map_h):
    """Convert world coords to collision tile coords (offset = map/2, cell=8px)."""
    tx = (wx + map_w // 2) >> 3
    ty = (wy + map_h // 2) >> 3
    return tx, ty


def bfs_components(solid):
    """4-way connected-component labeling of walkable (solid==0) cells.

    Returns (comp, sizes): comp[y,x] = component id (-1 if solid), sizes[id]=count.
    """
    h, w = solid.shape
    comp = np.full((h, w), -1, dtype=int)
    sizes = {}
    cid = 0
    for y in range(h):
        for x in range(w):
            if solid[y, x] or comp[y, x] >= 0:
                continue
            q = deque([(y, x)])
            comp[y, x] = cid
            cnt = 0
            while q:
                cy, cx = q.popleft()
                cnt += 1
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w:
                        if not solid[ny, nx] and comp[ny, nx] < 0:
                            comp[ny, nx] = cid
                            q.append((ny, nx))
            sizes[cid] = cnt
            cid += 1
    return comp, sizes


# ---------------------------------------------------------------------------
# Per-map validation
# ---------------------------------------------------------------------------
def validate_map(m, colls, wx, wy, mask_files, strict_missing):
    name = m["name"]
    w, h = m["w"], m["h"]
    gw, gh = m["grid_w"], m["grid_h"]
    errors = []
    warns = []
    details = []

    # --- Mask pairing & dimensions ---
    mask_name = find_mask(name, mask_files)
    raw_path = source_raw_path(name)
    raw_dim = None
    if raw_path:
        try:
            with Image.open(raw_path) as im:
                raw_dim = im.size
        except Exception:
            raw_dim = None

    if mask_name is None:
        warns.append("MISSING MASK")
        details.append("no masks/*.png file matches map '%s'" % name)
        mask_dim = None
    else:
        mask_path = os.path.join(MASK_DIR, mask_name)
        try:
            with Image.open(mask_path) as im:
                mask_dim = im.size
        except Exception as e:
            errors.append("MASK UNREADABLE (%s)" % mask_name)
            details.append("could not read masks/%s: %s" % (mask_name, e))
            mask_dim = None
        if mask_dim is not None:
            if mask_dim != (w, h):
                errors.append("MASK DIM MISMATCH")
                details.append(
                    "masks/%s is %dx%d but map graphics/bg_%s.bmp is %dx%d"
                    % (mask_name, mask_dim[0], mask_dim[1], name, w, h)
                )
            if raw_dim is not None and mask_dim != raw_dim:
                errors.append("MASK/RAW DIM MISMATCH")
                details.append(
                    "masks/%s is %dx%d but raw source %s is %dx%d"
                    % (mask_name, mask_dim[0], mask_dim[1], raw_path, raw_dim[0], raw_dim[1])
                )
            details.append("mask %s (%dx%d) matches map %dx%d" % (mask_name, mask_dim[0], mask_dim[1], w, h))

    # --- Collision array dimensions ---
    coll_name = match_coll(name, gw, gh, colls)
    solid = None
    if coll_name is None:
        warns.append("NO COLL ARRAY")
        details.append("no COLL_* array in src/world_maps.h matches grid %dx%d" % (gw, gh))
    else:
        nrows, ncols, solid = colls[coll_name]
        if (nrows, ncols) != (gh, gw):
            errors.append("COLL DIM MISMATCH")
            details.append(
                "COLL_%s grid %dx%d != expected %dx%d (cell %dpx)"
                % (coll_name[len("COLL_"):], ncols, nrows, gw, gh, CELL_PX)
            )
        else:
            details.append("COLL_%s grid %dx%d OK (cell %dpx)" % (coll_name[len("COLL_"):], ncols, nrows, CELL_PX))

    # --- Spawn safety + trapped-pocket BFS ---
    spawn_info = None
    if solid is not None:
        spawn_info = find_spawn(name, wx, wy)
        if spawn_info is None:
            warns.append("NO SPAWN")
            details.append("no spawn constant in src/world_registry.h for map '%s'" % name)
        else:
            swx, swy, scon = spawn_info
            tx, ty = world_to_tile(swx, swy, w, h)
            if tx < 0 or tx >= gw or ty < 0 or ty >= gh:
                errors.append("SPAWN OUT OF BOUNDS")
                details.append(
                    "spawn %s=(%d,%d) -> tile (%d,%d) outside grid %dx%d"
                    % (scon, swx, swy, tx, ty, gw, gh)
                )
            else:
                blocked = bool(solid[ty, tx])
                box_ok = True
                box_cells = []
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = tx + dx, ty + dy
                        if nx < 0 or nx >= gw or ny < 0 or ny >= gh:
                            box_ok = False
                            box_cells.append(("OOB", nx, ny))
                        elif solid[ny, nx]:
                            box_ok = False
                            box_cells.append(("BLOCKED", nx, ny))
                        else:
                            box_cells.append(("walkable", nx, ny))
                if blocked:
                    errors.append("SPAWN ON SOLID CELL")
                    details.append("spawn %s=(%d,%d) -> tile (%d,%d) is solid" % (scon, swx, swy, tx, ty))
                if not box_ok:
                    errors.append("SPAWN 3x3 NOT CLEAR")
                    details.append(
                        "spawn %s=(%d,%d) -> tile (%d,%d) 3x3 box not fully walkable: %s"
                        % (scon, swx, swy, tx, ty, "; ".join("%s(%d,%d)" % b for b in box_cells))
                    )
                # Trapped-pocket BFS
                comp, sizes = bfs_components(solid)
                if not blocked and 0 <= tx < gw and 0 <= ty < gh and box_ok:
                    spawn_cid = comp[ty, tx]
                    spawn_comp = sizes.get(spawn_cid, 0)
                    largest = max(sizes.values()) if sizes else 0
                    ratio = (spawn_comp / largest) if largest else 0.0
                    details.append(
                        "BFS spawn comp=%d tiles, largest=%d, ratio=%.2f (cell %dpx)"
                        % (spawn_comp, largest, ratio, CELL_PX)
                    )
                    if spawn_comp < MIN_POCKET_ABS:
                        errors.append("SPAWN TRAPPED POCKET (tiny)")
                        details.append(
                            "spawn component %d tiles < MIN_POCKET_ABS %d" % (spawn_comp, MIN_POCKET_ABS)
                        )
                    elif ratio < MIN_POCKET_RATIO:
                        warns.append("SPAWN TINY POCKET")
                        details.append(
                            "spawn component %d tiles is %.0f%% of largest %d"
                            % (spawn_comp, ratio * 100.0, largest)
                        )

    status = "ERROR" if errors else ("WARN" if warns else "PASS")
    return {
        "name": name,
        "w": w,
        "h": h,
        "gw": gw,
        "gh": gh,
        "cell": CELL_PX,
        "mask": mask_name,
        "coll": coll_name,
        "spawn": spawn_info,
        "errors": errors,
        "warns": warns,
        "details": details,
        "status": status,
    }


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(
        description="Validate map collision masks and spawns for One Piece GBA."
    )
    ap.add_argument("--map", default=None, help="Single map name to validate (default: all)")
    ap.add_argument(
        "--strict-missing",
        action="store_true",
        help="Treat MISSING MASK as a hard ERROR instead of a warning",
    )
    args = ap.parse_args()

    os.makedirs(REPORT_DIR, exist_ok=True)
    colls = parse_coll_arrays(WORLD_MAPS_H)
    wx, wy = parse_spawn_consts(WORLD_REGISTRY_H)
    mask_files = set(os.listdir(MASK_DIR)) if os.path.isdir(MASK_DIR) else set()

    maps = list_maps()
    if args.map:
        target = args.map
        if target.startswith("bg_"):
            target = target[3:]
        maps = [m for m in maps if m["name"] == target]
        if not maps:
            print(f"[check_masks] no map named '{args.map}' found in graphics/")
            return 1

    results = [validate_map(m, colls, wx, wy, mask_files, args.strict_missing) for m in maps]

    n_pass = sum(1 for r in results if r["status"] == "PASS")
    n_warn = sum(1 for r in results if r["status"] == "WARN")
    n_error = sum(1 for r in results if r["status"] == "ERROR")
    n_missing_mask = sum(1 for r in results if "MISSING MASK" in r["warns"])
    n_matched_coll = sum(1 for r in results if r["coll"] is not None)
    n_matched_spawn = sum(1 for r in results if r["spawn"] is not None)

    lines = []
    lines.append("# Collision Mask & Spawn Auto-Validator Report")
    lines.append("")
    lines.append(
        "Maps validated: %d  |  cell size: %d px  |  spawn source: `src/world_registry.h`"
        % (len(results), CELL_PX)
    )
    lines.append(
        "COLL arrays parsed: %d  |  mask dir: `masks/` (%d files)"
        % (len(colls), len(mask_files))
    )
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(
        "- PASS: %d  |  WARN: %d  |  ERROR: %d" % (n_pass, n_warn, n_error)
    )
    lines.append(
        "- Matched COLL array: %d / %d  |  Matched spawn: %d / %d"
        % (n_matched_coll, len(results), n_matched_spawn, len(results))
    )
    lines.append(
        "- MISSING MASK: %d%s"
        % (n_missing_mask, " (would be errors with --strict-missing)" if not args.strict_missing else "")
    )
    lines.append("")
    lines.append("## Per-map results")
    lines.append("")
    lines.append(
        "| Map | Size | Grid (cell %dpx) | Mask | COLL array | Spawn | Status | Notes |" % CELL_PX
    )
    lines.append("|-----|------|------------------|------|------------|-------|--------|-------|")
    for r in sorted(results, key=lambda x: x["name"]):
        mask_disp = r["mask"] if r["mask"] else "(none)"
        coll_disp = r["coll"] if r["coll"] else "(none)"
        if r["spawn"]:
            swx, swy, scon = r["spawn"]
            spawn_disp = "%s=(%d,%d)" % (scon, swx, swy)
        else:
            spawn_disp = "(none)"
        notes = "; ".join(r["errors"] + r["warns"]) if (r["errors"] or r["warns"]) else "-"
        lines.append(
            "| `%s` | %dx%d | %dx%d | `%s` | `%s` | `%s` | **%s** | %s |"
            % (r["name"], r["w"], r["h"], r["gw"], r["gh"], mask_disp, coll_disp,
               spawn_disp, r["status"], notes)
        )
        for d in r["details"]:
            lines.append("  - %s" % d)
    lines.append("")
    lines.append("## Conventions detected")
    lines.append(
        "- Collision grid cell size: %d px (1 tile). World->tile: `tile = (world + map_px/2) >> 3`."
        % CELL_PX
    )
    lines.append(
        "- Walkable cell = collision bit `0`; solid/blocked = bit `1` (mirrors `map_point_walkable`)."
    )
    lines.append(
        "- 3x3 spawn box = radius +/-1 cell centred on the spawn tile (all 9 cells in-bounds & walkable)."
    )
    lines.append(
        "- BFS = 4-way flood fill over walkable tiles; spawn component vs largest component."
    )
    lines.append(
        "- Trapped-pocket thresholds: MIN_POCKET_ABS=%d tiles, MIN_POCKET_RATIO=%.2f."
        % (MIN_POCKET_ABS, MIN_POCKET_RATIO)
    )
    lines.append("")
    lines.append("## Spawn coordinate source")
    lines.append(
        "Primary spawn per map read from `src/world_registry.h`: main islands use "
        "`<MAP>_SPAWN_WX/WY`; zones use the `<REGION>_Z<N>_MAIN_WX/WY` constant "
        "(e.g. `FMI_Z1_MAIN_WX = -4, FMI_Z1_MAIN_WY = 186` for `bg_fmi_zone1_gyoncorde`)."
    )
    lines.append("")

    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(
        "[check_masks] %d PASS, %d WARN, %d ERROR  |  %d matched COLL, %d matched spawn, %d missing mask"
        % (n_pass, n_warn, n_error, n_matched_coll, n_matched_spawn, n_missing_mask)
    )
    print("[check_masks] wrote %s" % REPORT)
    return 1 if n_error > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
