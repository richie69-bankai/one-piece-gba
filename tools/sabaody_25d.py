import math
import os
from collections import deque
from PIL import Image, ImageDraw


def _snap8(rgb):
    return (
        min(248, (rgb[0] // 8) * 8),
        min(248, (rgb[1] // 8) * 8),
        min(248, (rgb[2] // 8) * 8),
    )


def _iso_to_px(u, v, ox=768, oy=64):
    return (ox + (u - v) * 16, oy + (u + v) * 8)


def _draw_iso_diamond(d, cx, cy, fill, edge=None):
    pts = [(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)]
    d.polygon(pts, fill=fill, outline=edge)


def build_sabaody_coating_area():
    """Sabaody Archipelago 2.5D (1536x1536, ox=768, oy=64) collision & layout builder."""
    W, H = 1536, 1536
    ox, oy = 768, 64
    trans_key = (255, 0, 255)

    pal = [trans_key] + [_snap8((128, 192, 88))] * 143
    pal[1]  = _snap8((32, 64, 48))
    pal[2]  = _snap8((64, 128, 72))
    pal[3]  = _snap8((96, 168, 80))
    pal[4]  = _snap8((128, 192, 88))
    pal[5]  = _snap8((160, 216, 104))
    pal[6]  = _snap8((200, 232, 128))
    pal[20] = _snap8((64, 176, 216))
    pal[23] = _snap8((168, 232, 240))
    pal[49] = _snap8((40, 32, 56))
    pal[51] = _snap8((120, 72, 48))
    pal[53] = _snap8((200, 144, 88))
    pal[103] = _snap8((40, 80, 56))
    pal[129] = _snap8((32, 24, 48))
    pal[130] = _snap8((72, 32, 104))
    pal[131] = _snap8((120, 64, 152))
    pal[132] = _snap8((168, 104, 200))
    pal[133] = _snap8((112, 200, 232))
    pal[134] = _snap8((184, 240, 248))
    pal[135] = _snap8((248, 248, 248))
    pal[136] = _snap8((248, 208, 72))
    pal[138] = _snap8((64, 136, 200))

    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = _iso_to_px(u0, v0, ox, oy)
        ex, ey = _iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = _iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = _iso_to_px(u0, v0 + dv, ox, oy)
        cd.polygon([(nx, ny), (ex, ey), (sx, sy), (wx, wy)], fill=solid_val)

    def make_rounded_grove(u0, v0, u1, v1, corner_cut=2):
        s = set()
        for u in range(u0, u1 + 1):
            for v in range(v0, v1 + 1):
                du = min(u - u0, u1 - u)
                dv = min(v - v0, v1 - v)
                if du + dv < corner_cut:
                    continue
                s.add((u, v))
        return s

    grove_13 = make_rounded_grove(18, 18, 34, 34, corner_cut=3)
    grove_01 = make_rounded_grove(44, 18, 60, 34, corner_cut=3)
    grove_24 = make_rounded_grove(18, 44, 34, 60, corner_cut=3)
    grove_07 = make_rounded_grove(44, 44, 60, 60, corner_cut=3)
    resin_islet = make_rounded_grove(36, 36, 42, 42, corner_cut=2)
    grove_33 = make_rounded_grove(6, 21, 15, 30, corner_cut=2)
    grove_41 = make_rounded_grove(21, 6, 30, 15, corner_cut=2)
    grove_56 = make_rounded_grove(28, 63, 37, 72, corner_cut=2)
    grove_66 = make_rounded_grove(63, 46, 72, 55, corner_cut=2)

    coating_dock = {(u, v) for u in range(60, 66) for v in range(25, 29)}
    br_n = {(u, v) for u in range(34, 45) for v in range(25, 28)}
    br_s = {(u, v) for u in range(34, 45) for v in range(51, 54)}
    br_w = {(u, v) for u in range(25, 28) for v in range(34, 45)}
    br_e = {(u, v) for u in range(51, 54) for v in range(34, 45)}
    br_c1 = {(u, v) for u in range(32, 38) for v in range(32, 38) if abs(u - v) <= 1}
    br_c2 = {(u, v) for u in range(41, 47) for v in range(41, 47) if abs(u - v) <= 1}
    br_33 = {(u, v) for u in range(15, 19) for v in range(25, 28)}
    br_41 = {(u, v) for u in range(25, 28) for v in range(15, 19)}
    br_56 = {(u, v) for u in range(29, 32) for v in range(60, 64)}
    br_66 = {(u, v) for u in range(60, 64) for v in range(50, 53)}

    bridges = br_n | br_s | br_w | br_e | br_c1 | br_c2 | br_33 | br_41 | br_56 | br_66 | coating_dock
    islands_only = (
        grove_13 | grove_01 | grove_24 | grove_07 | resin_islet
        | grove_33 | grove_41 | grove_56 | grove_66
    )
    land = islands_only | bridges

    for (u, v) in sorted(land, key=lambda p: (p[0] + p[1], p[0])):
        cx, cy = _iso_to_px(u, v, ox, oy)
        is_edge_isl = (u, v) in islands_only and any(
            (u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if not is_edge_isl or (u, v) in bridges:
            _draw_iso_diamond(cd, cx, cy, 0, edge=None)

    for (mu, mv, msc, _) in [
        (20, 29, 1.05, False), (22, 32, 0.92, True),
        (30, 20, 1.08, True),  (32, 23, 0.95, False),
        (46, 20, 1.08, False), (49, 20, 0.94, True),
        (46, 31, 1.02, True),  (50, 32, 0.92, False),
        (59, 23, 0.92, True),
        (20, 47, 1.06, False), (23, 46, 0.94, True),
        (31, 46, 1.04, True),
        (46, 46, 1.06, False), (49, 46, 0.94, True),
        (46, 57, 1.02, True),  (50, 58, 0.94, False),
        (58, 47, 0.96, True),
        (8, 23, 1.02, False),  (13, 28, 0.92, True),
        (23, 8, 1.02, True),   (28, 13, 0.92, False),
        (30, 70, 0.92, True),
        (65, 48, 1.00, True),  (70, 53, 0.92, False),
    ]:
        cx, cy = _iso_to_px(mu, mv, ox, oy)
        cd.ellipse([cx - int(10 * msc), cy - int(4 * msc), cx + int(10 * msc), cy + int(5 * msc)], fill=255)

    for (bu, bv, du, dv) in [(20, 20, 4, 3), (53, 19, 4, 3), (20, 53, 5, 4), (41, 39, 6, 6)]:
        mark_ground_px(bu, bv, du, dv, 255)

    mark_ground_px(33, 25, 13, 3, 0)
    mark_ground_px(33, 51, 13, 3, 0)
    mark_ground_px(25, 33, 3, 13, 0)
    mark_ground_px(51, 33, 3, 13, 0)
    mark_ground_px(59, 25, 7, 4, 0)
    mark_ground_px(14, 25, 6, 3, 0)
    mark_ground_px(25, 14, 3, 6, 0)
    mark_ground_px(29, 59, 3, 6, 0)
    mark_ground_px(59, 50, 6, 3, 0)
    for k in range(32, 47):
        mark_ground_px(k - 1, k - 1, 3, 3, 0)

    spx = solid_px.load()
    rows = []
    for ty in range(192):
        y0 = ty * 8
        bits = [0, 0, 0]
        for tx in range(192):
            x0 = tx * 8
            cnt = 0
            for dy in range(8):
                for dx in range(8):
                    if spx[x0 + dx, y0 + dy] > 0:
                        cnt += 1
            if cnt >= 10:
                bits[tx >> 6] |= (1 << (tx & 63))
        rows.append(tuple(bits))

    return rows


if __name__ == "__main__":
    r = build_sabaody_coating_area()
    print(f"Built {len(r)} Sabaody collision rows.")
