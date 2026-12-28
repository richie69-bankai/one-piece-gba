#!/usr/bin/env python3
"""Regenerate COLL_DAWN_192x192 in src/world_registry.h from the Dawn Island CSV.

Only the bitmask table body is rewritten (bit=1 is SOLID). No graphics are touched.
Usage: python3 tools/gen_dawn_collision.py [--check]
"""
import csv, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "raw_maps", "dawn_island", "dawn_island_192x192.csv")
HDR_PATH = os.path.join(ROOT, "src", "world_registry.h")

OCEAN, SHALLOW, SURF, RIVER, CLIFF, WALL, BUILDING, CASTLE, FOUNTAIN, TREE = 0, 1, 2, 3, 7, 11, 13, 14, 17, 19
SOLID_IDS = {OCEAN, SHALLOW, SURF, RIVER, CLIFF, WALL, BUILDING, CASTLE, FOUNTAIN, TREE}
WALKABLE_IDS = {4, 5, 6, 8, 9, 10, 12, 15, 16, 18}  # MEADOW GRASS FOREST ROAD BRIDGE PIER PLAZA FIELD SCRAPYARD STAIRS

# Foosha Village window (CSV tile coords) where roof rows are trimmed.
FOOSHA_X = (138, 176)
FOOSHA_Y = (104, 130)
# Harbor quay: 2-tile openings in the WALL row so the piers connect to the village.
# (CSV is source data and stays untouched; gaps are applied here only.)
PIER_GAP_Y = 126
PIER_GAP_X = (155, 156, 160, 161)

ROOF_ROWS_TRIMMED = 1   # top rows of each vertical BUILDING run that stop blocking
MIN_RUN_FOR_TRIM = 3


def load():
    rows = [[int(v) for v in r] for r in csv.reader(open(CSV_PATH))]
    assert len(rows) == 192 and all(len(r) == 192 for r in rows)
    bad = {v for r in rows for v in r} - SOLID_IDS - WALKABLE_IDS
    assert not bad, "unclassified tile ids: %s" % sorted(bad)
    return rows


def solid_grid(rows):
    g = [[v in SOLID_IDS for v in r] for r in rows]
    for x in range(FOOSHA_X[0], FOOSHA_X[1]):
        y = FOOSHA_Y[0]
        while y < FOOSHA_Y[1]:
            if rows[y][x] == BUILDING:
                y0 = y
                while y < 192 and rows[y][x] == BUILDING:
                    y += 1
                if y - y0 >= MIN_RUN_FOR_TRIM:
                    for t in range(y0, y0 + ROOF_ROWS_TRIMMED):
                        g[t][x] = False
            else:
                y += 1
    for x in PIER_GAP_X:
        assert rows[PIER_GAP_Y][x] == WALL and rows[PIER_GAP_Y + 1][x] == 10, "pier gap misaligned"
        g[PIER_GAP_Y][x] = False
    return g


def table_text(g):
    out = []
    for y in range(192):
        words = []
        for w in range(6):
            v = sum(1 << b for b in range(32) if g[y][w * 32 + b])
            words.append("0x%08Xu" % v)
        out.append("    {" + ", ".join(words) + "},")
    return "\n".join(out)


def main():
    rows = load()
    g = solid_grid(rows)
    s = open(HDR_PATH).read()
    pat = re.compile(r"(constexpr uint32_t COLL_DAWN_192x192\[192\]\[6\] = \{\n)(.*?)(\n\};)", re.S)
    m = pat.search(s)
    assert m
    new = pat.sub(lambda mm: mm.group(1) + table_text(g) + mm.group(3), s, count=1)
    if "--check" in sys.argv:
        print("up to date" if new == s else "OUT OF DATE")
        return
    open(HDR_PATH, "w").write(new)
    print("COLL_DAWN_192x192 rewritten; solid tiles:", sum(map(sum, g)))


if __name__ == "__main__":
    main()
