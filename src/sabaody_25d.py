import math
import os
from collections import deque
from PIL import Image, ImageDraw
import gen_assets as ga

os.makedirs("graphics", exist_ok=True)


def _snap8(rgb):
    return (
        min(248, (rgb[0] // 8) * 8),
        min(248, (rgb[1] // 8) * 8),
        min(248, (rgb[2] // 8) * 8),
    )


def build_sabaody_coating_area():
    """Sabaody Archipelago 2.5D (1536x1536, ox=768, oy=64):
    - 8 groves + central Resin Islet with canonical light-green gradient terrain,
      organic turf textures, and mossy mangrove-root cliff skirts.
    - Elevated wooden boardwalk bridges with decorative post-and-rail fences,
      sagging golden rope swags, and brass finial caps.
    - Towering smooth green-trunked Yarukiman Mangroves with wide walk-behind FG
      canopies and tight root-base collision.
    - Landmarks: Shakky's Rip-Off Bar (Grove 13), 2.5D Shabondy Auction House
      (Grove 24), Ship Coating Workshop & Coating Resin Station (Grove 01),
      Marine Patrol Gate (Grove 07), central Resin Pool, and floating soap bubbles.
    """
    W, H = 1536, 1536
    ox, oy = 768, 64

    pal = ga.make_mana_island_palette("shells")

    # Bank 0 (1..15): Rich sunlit light-green Sabaody terrain gradient & texture ramp
    pal[1]  = _snap8((32, 64, 48))
    pal[2]  = _snap8((64, 128, 72))
    pal[3]  = _snap8((96, 168, 80))
    pal[4]  = _snap8((128, 192, 88))
    pal[5]  = _snap8((160, 216, 104))
    pal[6]  = _snap8((200, 232, 128))
    pal[7]  = _snap8((80, 144, 80))
    pal[8]  = _snap8((144, 200, 96))
    pal[9]  = _snap8((176, 224, 112))

    # Bank 1 (26..29): Mossy light-green mangrove-root cliff skirt along the waterline
    pal[26] = _snap8((152, 208, 104))
    pal[27] = _snap8((96, 160, 80))
    pal[28] = _snap8((64, 120, 72))
    pal[29] = _snap8((40, 88, 56))

    # Bank 2 (33..47): Soft light-green path & blended turf tones
    pal[34] = _snap8((88, 152, 80))
    pal[35] = _snap8((120, 184, 88))
    pal[36] = _snap8((144, 200, 96))
    pal[37] = _snap8((168, 216, 112))
    pal[38] = _snap8((200, 232, 136))
    pal[42] = _snap8((96, 160, 80))
    pal[43] = _snap8((128, 192, 88))
    pal[44] = _snap8((160, 216, 104))
    pal[45] = _snap8((192, 232, 128))
    pal[46] = _snap8((80, 136, 80))

    # Bank 6 (103..109): Smooth, light, rich green Yarukiman Mangrove bark + matching ground blend
    pal[103] = _snap8((40, 80, 56))
    pal[104] = _snap8((72, 128, 72))
    pal[105] = _snap8((104, 168, 88))
    pal[106] = _snap8((152, 208, 112))
    pal[107] = _snap8((56, 112, 64))
    pal[108] = _snap8((88, 152, 80))
    pal[109] = _snap8((128, 192, 88))

    # Bank 8 (129..141): Sabaody Auction House, soap bubbles, coating resin & patrol gate
    pal[129] = _snap8((32, 24, 48))
    pal[130] = _snap8((72, 32, 104))
    pal[131] = _snap8((120, 64, 152))
    pal[132] = _snap8((168, 104, 200))
    pal[133] = _snap8((112, 200, 232))
    pal[134] = _snap8((184, 240, 248))
    pal[135] = _snap8((248, 248, 248))
    pal[136] = _snap8((248, 208, 72))
    pal[137] = _snap8((208, 152, 48))
    pal[138] = _snap8((64, 136, 200))
    pal[139] = _snap8((40, 88, 144))
    pal[140] = _snap8((216, 208, 224))
    pal[141] = _snap8((176, 168, 192))

    img = ga.fill_mana_ocean_bg(W, H, pal)
    fg = Image.new("RGB", (W, H), ga.TRANS_KEY)
    lock_bg = Image.new("L", (W, H), 2)
    lock_fg = Image.new("L", (W, H), 0)

    d = ImageDraw.Draw(img)
    dfg = ImageDraw.Draw(fg)
    dl_bg = ImageDraw.Draw(lock_bg)
    dl_fg = ImageDraw.Draw(lock_fg)
    solid_px = Image.new("L", (W, H), 255)
    cd = ImageDraw.Draw(solid_px)

    def mark_ground_px(u0, v0, du, dv, solid_val):
        nx, ny = ga.iso_to_px(u0, v0, ox, oy)
        ex, ey = ga.iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = ga.iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = ga.iso_to_px(u0, v0 + dv, ox, oy)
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

    grove_centers = [
        (grove_13, 26.0, 26.0, 9.0),
        (grove_01, 52.0, 26.0, 9.0),
        (grove_24, 26.0, 52.0, 9.0),
        (grove_07, 52.0, 52.0, 9.0),
        (resin_islet, 39.0, 39.0, 4.0),
        (grove_33, 10.5, 25.5, 5.5),
        (grove_41, 25.5, 10.5, 5.5),
        (grove_56, 32.5, 67.5, 5.5),
        (grove_66, 67.5, 50.5, 5.5),
    ]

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

    for (u, v) in sorted(islands_only, key=lambda p: (p[0] + p[1], p[0])):
        if any((u + du, v + dv) not in islands_only for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            cx, cy = ga.iso_to_px(u, v, ox, oy)
            d.ellipse([cx - 22, cy - 6, cx + 22, cy + 24], fill=pal[20])
            d.ellipse([cx - 18, cy - 4, cx + 18, cy + 20], fill=pal[23])
            dl_bg.ellipse([cx - 22, cy - 6, cx + 22, cy + 24], fill=2)

    sorted_islands = sorted(islands_only, key=lambda p: (p[0] + p[1], p[0]))
    ga.draw_sculpted_mana_cliff_edge(d, islands_only, sorted_islands, pal, ox, oy, drop_h=14)

    def is_grove_path(u, v):
        if (u, v) in grove_13 and (25 <= u <= 27 or 25 <= v <= 27):
            return True
        if (u, v) in grove_01 and (51 <= u <= 53 or 25 <= v <= 27):
            return True
        if (u, v) in grove_24 and (25 <= u <= 27 or 51 <= v <= 53 or (29 <= u <= 31 and v >= 53)):
            return True
        if (u, v) in grove_07 and (51 <= u <= 53 or 50 <= v <= 53):
            return True
        if (u, v) in resin_islet and (38 <= u <= 40 and 38 <= v <= 40):
            return True
        if (u, v) in grove_33 and (10 <= u <= 11 or 25 <= v <= 27):
            return True
        if (u, v) in grove_41 and (25 <= u <= 27 or 10 <= v <= 11):
            return True
        if (u, v) in grove_56 and (29 <= u <= 31 or 67 <= v <= 68):
            return True
        if (u, v) in grove_66 and (67 <= u <= 68 or 50 <= v <= 52):
            return True
        return False

    cell_kinds = {}
    for (u, v) in sorted(land, key=lambda p: (p[0] + p[1], p[0])):
        cx, cy = ga.iso_to_px(u, v, ox, oy)
        is_edge_isl = (u, v) in islands_only and any(
            (u + du, v + dv) not in land for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if (u, v) in bridges:
            cell_kinds[(u, v)] = "plank"
        else:
            cell_kinds[(u, v)] = "grass"

        if not is_edge_isl or (u, v) in bridges:
            ga.draw_iso_diamond(cd, cx, cy, 0, edge=None)

    ga.paint_mana_terrain_layer(img, lock_bg, cell_kinds, pal, ox, oy, "shells")

    # Smooth sunlit light-green gradient + organic grass-blade/clover textures across all groves
    for (g_set, gcu, gcv, g_rad) in grove_centers:
        for (u, v) in sorted(g_set, key=lambda p: (p[0] + p[1], p[0])):
            if (u, v) in bridges:
                continue
            cx, cy = ga.iso_to_px(u, v, ox, oy)
            du_n = (u - gcu) / g_rad
            dv_n = (v - gcv) / g_rad
            r_dist = math.hypot(du_n, dv_n)
            sun_bias = -0.35 * du_n - 0.35 * dv_n
            grad = (1.0 - r_dist * 0.72) + sun_bias

            if is_grove_path(u, v):
                base_c = pal[6] if grad > 0.78 else (pal[9] if grad > 0.42 else pal[8])
                ga.draw_iso_diamond(d, cx, cy, base_c, edge=None)
                if (u + v) % 2 == 0:
                    d.line([(cx - 5, cy - 1), (cx + 1, cy - 4)], fill=pal[6], width=1)
                    d.point([(cx + 3, cy + 2), (cx - 2, cy + 3)], fill=pal[4])
            else:
                if grad > 0.85:
                    base_c = pal[6]
                elif grad > 0.52:
                    base_c = pal[5]
                elif grad > 0.18:
                    base_c = pal[4]
                else:
                    base_c = pal[3]
                ga.draw_iso_diamond(d, cx, cy, base_c, edge=None)

                h = (u * 13 + v * 7) % 5
                if h == 0:
                    d.line([(cx - 4, cy + 1), (cx - 2, cy - 2)], fill=pal[3], width=1)
                    d.line([(cx - 2, cy + 1), (cx - 1, cy - 1)], fill=pal[6], width=1)
                    d.point([(cx + 4, cy - 2), (cx + 5, cy - 1)], fill=pal[5])
                elif h == 2:
                    d.line([(cx + 2, cy + 2), (cx + 4, cy - 1)], fill=pal[2], width=1)
                    d.point([(cx - 5, cy - 1), (cx - 4, cy - 2), (cx - 3, cy - 1)], fill=pal[6])
                elif h == 4:
                    d.point([(cx, cy - 2), (cx + 2, cy), (cx - 2, cy + 1)], fill=pal[5])
            dl_bg.polygon([(cx, cy - 8), (cx + 16, cy), (cx, cy + 8), (cx - 16, cy)], fill=1)

    ga.scatter_mana_wildflowers(d, cell_kinds, pal, ox, oy, mod_step=23)

    # Detailed 2.5D Bridge Pilings + Wooden Fences/Railings & Decorations around ALL bridges
    def draw_bridge_fence_segment(draw_tgt, lock_tgt, p0, p1, post_deco=False):
        draw_tgt.line([(p0[0], p0[1] - 11), (p1[0], p1[1] - 11)], fill=pal[49], width=4)
        draw_tgt.line([(p0[0], p0[1] - 11), (p1[0], p1[1] - 11)], fill=pal[54], width=2)
        draw_tgt.line([(p0[0], p0[1] - 5), (p1[0], p1[1] - 5)], fill=pal[49], width=3)
        draw_tgt.line([(p0[0], p0[1] - 5), (p1[0], p1[1] - 5)], fill=pal[52], width=1)
        mid_x = (p0[0] + p1[0]) // 2
        mid_y = (p0[1] + p1[1]) // 2 - 7
        draw_tgt.line([(p0[0], p0[1] - 10), (mid_x, mid_y), (p1[0], p1[1] - 10)], fill=pal[63], width=1)
        for (px_p, py_p) in (p0, p1):
            draw_tgt.rectangle([px_p - 2, py_p - 14, px_p + 2, py_p + 1], fill=pal[52], outline=pal[49])
            draw_tgt.point([(px_p - 1, py_p - 13), (px_p, py_p - 13)], fill=pal[54])
            if post_deco:
                draw_tgt.rectangle([px_p - 2, py_p - 17, px_p + 2, py_p - 14], fill=pal[63], outline=pal[49])
                draw_tgt.point([(px_p, py_p - 16)], fill=pal[62])
        lock_tgt.rectangle([
            min(p0[0], p1[0]) - 4, min(p0[1], p1[1]) - 18,
            max(p0[0], p1[0]) + 4, max(p0[1], p1[1]) + 2,
        ], fill=4)

    for (u, v) in sorted(bridges, key=lambda p: (p[0] + p[1], p[0])):
        if (u, v) in islands_only:
            continue
        cx, cy = ga.iso_to_px(u, v, ox, oy)
        deco_here = ((u + v) % 3 == 0)

        if (u - 1, v) not in land:
            draw_bridge_fence_segment(d, dl_bg, (cx - 16, cy), (cx, cy - 8), post_deco=deco_here)
        if (u, v - 1) not in land:
            draw_bridge_fence_segment(d, dl_bg, (cx, cy - 8), (cx + 16, cy), post_deco=deco_here)

        if (u, v + 1) not in land:
            d.polygon([(cx - 16, cy), (cx, cy + 8), (cx, cy + 14), (cx - 16, cy + 6)],
                      fill=pal[51], outline=pal[49])
            if (u + v) % 2 == 0:
                d.rectangle([cx - 10, cy + 6, cx - 7, cy + 18], fill=pal[50], outline=pal[49])
            dl_bg.rectangle([cx - 16, cy, cx + 2, cy + 19], fill=4)
            draw_bridge_fence_segment(dfg, dl_fg, (cx - 16, cy), (cx, cy + 8), post_deco=deco_here)
        if (u + 1, v) not in land:
            d.polygon([(cx, cy + 8), (cx + 16, cy), (cx + 16, cy + 6), (cx, cy + 14)],
                      fill=pal[50], outline=pal[49])
            if (u + v) % 2 == 0:
                d.rectangle([cx + 7, cy + 6, cx + 10, cy + 18], fill=pal[50], outline=pal[49])
            dl_bg.rectangle([cx - 2, cy, cx + 16, cy + 19], fill=4)
            draw_bridge_fence_segment(dfg, dl_fg, (cx, cy + 8), (cx + 16, cy), post_deco=deco_here)

    objs = []

    def draw_yarukiman_mangrove(u, v, scale=1.0, flip_x=False):
        cx, cy = ga.iso_to_px(u, v, ox, oy)
        tw = int(15 * scale)
        th = int(164 * scale)

        d.ellipse([cx - int(26 * scale), cy - int(7 * scale),
                   cx + int(30 * scale), cy + int(13 * scale)], fill=pal[108])
        d.ellipse([cx - int(18 * scale), cy - int(5 * scale),
                   cx + int(20 * scale), cy + int(8 * scale)], fill=pal[107])

        root_offsets = [(-24, 7), (-16, 12), (16, 12), (24, 6), (-18, -5), (18, -5)]
        for rdx, rdy in root_offsets:
            rx = cx + int(rdx * scale)
            ry = cy + int(rdy * scale)
            d.line([(cx, cy - 12), (rx, ry)], fill=pal[103], width=7)
            d.line([(cx, cy - 12), (rx, ry)], fill=pal[105] if rdx < 0 else pal[104], width=4)
            if rdx < 0:
                d.line([(cx - 2, cy - 13), (rx, ry - 1)], fill=pal[106], width=2)

        split_y = cy - int(22 * scale)
        d.rectangle([cx - tw, split_y, cx + tw, cy + 3], fill=pal[105], outline=pal[103])
        d.rectangle([cx - tw + 2, split_y + 1, cx - 2, cy + 1], fill=pal[106])
        d.rectangle([cx + 4, split_y + 1, cx + tw - 2, cy + 1], fill=pal[104])
        d.line([(cx - tw // 2, split_y + 2), (cx - tw // 2, cy)], fill=pal[105], width=1)
        d.line([(cx + tw // 3, split_y + 2), (cx + tw // 3, cy)], fill=pal[104], width=1)
        dl_bg.rectangle([cx - int(28 * scale), split_y - 2, cx + int(30 * scale), cy + int(14 * scale)], fill=7)

        top_y = cy - th
        dfg.rectangle([cx - tw + 1, top_y, cx + tw - 1, split_y + 2], fill=pal[105], outline=pal[103])
        dfg.rectangle([cx - tw + 3, top_y + 1, cx - 2, split_y + 1], fill=pal[106])
        dfg.rectangle([cx + 4, top_y + 1, cx + tw - 3, split_y + 1], fill=pal[104])
        for by_g in range(top_y + 12, split_y - 4, 20):
            dfg.line([(cx - tw // 2, by_g), (cx - tw // 2, by_g + 8)], fill=pal[105], width=1)
            dfg.line([(cx + tw // 3, by_g + 6), (cx + tw // 3, by_g + 14)], fill=pal[104], width=1)

        dfg.line([(cx - 5, top_y + 14), (cx - int(38 * scale), top_y - 4)], fill=pal[103], width=7)
        dfg.line([(cx - 5, top_y + 14), (cx - int(38 * scale), top_y - 4)], fill=pal[106], width=3)
        dfg.line([(cx + 5, top_y + 14), (cx + int(38 * scale), top_y - 4)], fill=pal[103], width=7)
        dfg.line([(cx + 5, top_y + 14), (cx + int(38 * scale), top_y - 4)], fill=pal[104], width=3)

        crx = int(74 * scale)
        cry = int(34 * scale)
        mounds = [
            (-42, 6, 30, 18), (42, 6, 30, 18),
            (-26, -6, 34, 20), (26, -6, 34, 20),
            (-14, -20, 34, 20), (14, -19, 33, 20),
            (0, -28, 36, 20), (0, 6, 36, 18),
        ]
        for mdx, mdy, mrx, mry in mounds:
            mx = cx + int((-mdx if flip_x else mdx) * scale)
            my = top_y + int(mdy * scale)
            rx_m = int(mrx * scale)
            ry_m = int(mry * scale)
            dfg.ellipse([mx - rx_m, my - ry_m, mx + rx_m, my + ry_m], fill=pal[98], outline=pal[97])
            dfg.ellipse([mx - rx_m + 2, my - ry_m + 1, mx + rx_m - 3, my + ry_m - 2], fill=pal[99])
            dfg.ellipse([mx - rx_m + 4, my - ry_m + 2, mx + rx_m - 6, my + ry_m - 5], fill=pal[100])
            dfg.ellipse([mx - rx_m + 6, my - ry_m + 3, mx + int(rx_m * 0.2), my - int(ry_m * 0.1)], fill=pal[101])
            dfg.ellipse([mx - rx_m + 8, my - ry_m + 4, mx - 1, my - int(ry_m * 0.3)], fill=pal[102])

        dl_fg.rectangle([cx - crx - 8, top_y - cry - 24, cx + crx + 8, split_y + 4], fill=7)
        cd.ellipse([cx - int(10 * scale), cy - int(4 * scale),
                    cx + int(10 * scale), cy + int(5 * scale)], fill=255)

    def draw_shakkys_ripoff_bar():
        u0, v0, du, dv, h_px, pitch = 20, 20, 4, 3, 36, 18
        nx, ny = ga.iso_to_px(u0, v0, ox, oy)
        ex, ey = ga.iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = ga.iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = ga.iso_to_px(u0, v0 + dv, ox, oy)

        d.polygon([(ex, ey), (ex + 22, ey + 11), (sx + 22, sy + 11), (sx, sy)], fill=pal[46])

        p_wx, p_wy = ga.iso_to_px(u0, v0 + dv + 0.8, ox, oy)
        p_sx, p_sy = ga.iso_to_px(u0 + du, v0 + dv + 0.8, ox, oy)
        d.polygon([(wx, wy), (sx, sy), (p_sx, p_sy), (p_wx, p_wy)], fill=pal[53], outline=pal[49])
        d.polygon([(p_wx, p_wy), (p_sx, p_sy), (p_sx, p_sy + 5), (p_wx, p_wy + 5)], fill=pal[51], outline=pal[49])
        dl_bg.polygon([(wx - 2, wy), (sx + 2, sy), (p_sx + 2, p_sy + 6), (p_wx - 2, p_wy + 6)], fill=4)

        ga._mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="plaster")
        mx, my = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(mx - 9, my - 4), (mx + 9, my + 5), (mx + 9, my - 13), (mx - 9, my - 22)],
                  fill=pal[71], outline=pal[65])
        d.line([(mx, my), (mx, my - 18)], fill=pal[65], width=2)
        d.point([(mx - 3, my - 9), (mx + 3, my - 6)], fill=pal[79])
        ga._mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=10, glowing=True)
        bx, by = ex + 4, ey + 2
        d.ellipse([bx - 4, by - 7, bx + 4, by + 3], fill=pal[120], outline=pal[113])
        d.line([(bx - 3, by - 2), (bx + 3, by - 2)], fill=pal[113])
        d.ellipse([bx + 5, by - 5, bx + 12, by + 4], fill=pal[119], outline=pal[113])

        mx0, my0, mx1, my1 = ga._mana_draw_scalloped_roof_fg(
            dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
            roof_bank=4, ridge_dir="nw_se", roof_style="shingle"
        )
        for i in range(6):
            t0 = i / 6.0
            t1 = (i + 1) / 6.0
            ax0 = int(wx + (sx - wx) * t0)
            ay0 = int(wy + (sy - wy) * t0) - 18
            ax1 = int(wx + (sx - wx) * t1)
            ay1 = int(wy + (sy - wy) * t1) - 18
            poly = [(ax0, ay0), (ax1, ay1), (ax1 - 6, ay1 + 8), (ax0 - 6, ay0 + 8)]
            dfg.polygon(poly, fill=pal[115] if (i % 2 == 0) else pal[118], outline=pal[113])
            dl_fg.polygon(poly, fill=8)

        rcx = (mx0 + mx1) // 2 - 4
        rcy = (my0 + my1) // 2 + 2
        dfg.line([(rcx - 16, rcy + 4), (rcx - 16, rcy - 10)], fill=pal[113], width=2)
        dfg.line([(rcx + 16, rcy + 4), (rcx + 16, rcy - 10)], fill=pal[113], width=2)
        dfg.rectangle([rcx - 22, rcy - 22, rcx + 22, rcy - 6], fill=pal[115], outline=pal[113])
        dfg.rectangle([rcx - 20, rcy - 20, rcx + 20, rcy - 8], outline=pal[121])
        dfg.line([(rcx - 15, rcy - 18), (rcx - 15, rcy - 10)], fill=pal[118], width=2)
        dfg.line([(rcx - 15, rcy - 18), (rcx - 10, rcy - 18)], fill=pal[118], width=1)
        dfg.line([(rcx - 15, rcy - 14), (rcx - 10, rcy - 14)], fill=pal[118], width=1)
        dfg.line([(rcx - 15, rcy - 10), (rcx - 10, rcy - 10)], fill=pal[118], width=1)
        dfg.line([(rcx - 9, rcy - 17), (rcx - 9, rcy - 11)], fill=pal[118], width=1)
        dfg.line([(rcx - 3, rcy - 10), (rcx, rcy - 18), (rcx + 3, rcy - 10)], fill=pal[118], width=2)
        dfg.line([(rcx - 2, rcy - 13), (rcx + 2, rcy - 13)], fill=pal[118], width=1)
        dfg.line([(rcx + 8, rcy - 18), (rcx + 8, rcy - 10)], fill=pal[118], width=2)
        dfg.line([(rcx + 8, rcy - 18), (rcx + 13, rcy - 18)], fill=pal[118], width=1)
        dfg.line([(rcx + 8, rcy - 14), (rcx + 13, rcy - 14)], fill=pal[118], width=1)
        dfg.line([(rcx + 14, rcy - 17), (rcx + 14, rcy - 15)], fill=pal[118], width=1)
        dfg.line([(rcx + 11, rcy - 14), (rcx + 15, rcy - 10)], fill=pal[118], width=2)
        dl_fg.rectangle([rcx - 24, rcy - 24, rcx + 24, rcy + 6], fill=8)

        ga._mana_attach_exterior_props(
            d, dfg, dl_bg, dl_fg, wx, wy, sx, sy, ex, ey, mx0, my0, mx1, my1, pal,
            extras=("chimney", "smoke", "sign", "flowerbox")
        )
        ga.mark_iso_prism_solid_px(cd, u0, v0, du, dv, 12, ox, oy, roof_pitch=0, top_margin=0)

    objs.append((44, draw_shakkys_ripoff_bar))

    # Detailed 2.5D Ship Coating Workshop House (Grove 01, u=53..57, v=19..22)
    def draw_coating_workshop_25d():
        u0, v0, du, dv, h_px, pitch = 53, 19, 4, 3, 36, 16
        nx, ny = ga.iso_to_px(u0, v0, ox, oy)
        ex, ey = ga.iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = ga.iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = ga.iso_to_px(u0, v0 + dv, ox, oy)

        d.polygon([(ex, ey), (ex + 22, ey + 11), (sx + 22, sy + 11), (sx, sy)], fill=pal[46])

        p_wx, p_wy = ga.iso_to_px(u0, v0 + dv + 0.8, ox, oy)
        p_sx, p_sy = ga.iso_to_px(u0 + du, v0 + dv + 0.8, ox, oy)
        d.polygon([(wx, wy), (sx, sy), (p_sx, p_sy), (p_wx, p_wy)], fill=pal[53], outline=pal[49])
        d.polygon([(p_wx, p_wy), (p_sx, p_sy), (p_sx, p_sy + 4), (p_wx, p_wy + 4)], fill=pal[51], outline=pal[49])
        dl_bg.polygon([(wx - 2, wy), (sx + 2, sy), (p_sx + 2, p_sy + 6), (p_wx - 2, p_wy + 6)], fill=4)

        ga._mana_draw_wall_surface(d, wx, wy, sx, sy, ex, ey, h_px, pal, wall_style="wood")
        mx, my = (wx + sx) // 2, (wy + sy) // 2
        d.polygon([(mx - 12, my - 6), (mx + 12, my + 6), (mx + 12, my - 15), (mx - 12, my - 27)],
                  fill=pal[51], outline=pal[49])
        d.line([(mx, my), (mx, my - 21)], fill=pal[49], width=2)
        d.line([(mx - 11, my - 6), (mx - 1, my - 20)], fill=pal[53], width=1)
        d.line([(mx + 1, my - 20), (mx + 11, my + 5)], fill=pal[53], width=1)
        ga._mana_draw_window_bg(d, dl_bg, sx, sy, ex, ey, 2, pal, y_off=10, glowing=True)
        lx, ly = wx - 8, wy + 2
        d.rectangle([lx - 6, ly - 5, lx + 6, ly + 2], fill=pal[53], outline=pal[49])
        d.line([(lx - 5, ly - 2), (lx + 5, ly - 2)], fill=pal[50], width=1)
        d.ellipse([ex + 4, ey - 6, ex + 12, ey + 3], fill=pal[52], outline=pal[49])
        d.line([(ex + 5, ey - 2), (ex + 11, ey - 2)], fill=pal[63], width=1)

        mx0, my0, mx1, my1 = ga._mana_draw_scalloped_roof_fg(
            dfg, dl_fg, nx, ny, ex, ey, sx, sy, wx, wy, h_px, pitch, pal,
            roof_bank=3, ridge_dir="nw_se", roof_style="shingle"
        )
        rcx = (mx0 + mx1) // 2
        rcy = (my0 + my1) // 2 + 2
        dfg.line([(rcx - 12, rcy + 3), (rcx - 12, rcy - 8)], fill=pal[129], width=2)
        dfg.line([(rcx + 12, rcy + 3), (rcx + 12, rcy - 8)], fill=pal[129], width=2)
        dfg.rectangle([rcx - 18, rcy - 20, rcx + 18, rcy - 5], fill=pal[139], outline=pal[129])
        dfg.rectangle([rcx - 16, rcy - 18, rcx + 16, rcy - 7], outline=pal[136])
        dfg.ellipse([rcx - 6, rcy - 17, rcx + 6, rcy - 8], fill=pal[134], outline=pal[133])
        dfg.point([(rcx - 3, rcy - 15), (rcx - 2, rcy - 15)], fill=pal[135])
        dl_fg.rectangle([rcx - 20, rcy - 22, rcx + 20, rcy + 5], fill=9)

        gx0, gy0 = sx + 2, sy - h_px + 2
        gx1, gy1 = sx + 26, sy - h_px - 10
        dfg.line([(gx0, gy0), (gx1, gy1)], fill=pal[49], width=5)
        dfg.line([(gx0, gy0), (gx1, gy1)], fill=pal[54], width=2)
        dfg.line([(gx0, gy0 + 10), (gx0 + 14, gy0 - 4)], fill=pal[51], width=2)
        dfg.line([(gx1 - 2, gy1 + 1), (gx1 - 2, gy1 + 22)], fill=pal[63], width=1)
        dfg.ellipse([gx1 - 5, gy1 + 20, gx1 + 1, gy1 + 26], outline=pal[49], width=2)
        dl_fg.rectangle([gx0 - 2, gy1 - 4, gx1 + 4, gy1 + 28], fill=4)

        ga.mark_iso_prism_solid_px(cd, u0, v0, du, dv, 12, ox, oy, roof_pitch=0, top_margin=0)

    objs.append((72, draw_coating_workshop_25d))

    # Detailed 2.5D Coating Resin Station & Dockside Supplies (Grove 01, u=53..59, v=29..32)
    def draw_coating_resin_station():
        p_n = ga.iso_to_px(53.2, 29.0, ox, oy)
        p_e = ga.iso_to_px(58.4, 29.0, ox, oy)
        p_s = ga.iso_to_px(58.4, 31.6, ox, oy)
        p_w = ga.iso_to_px(53.2, 31.6, ox, oy)
        d.polygon([p_n, p_e, p_s, p_w], fill=pal[53], outline=pal[49])
        d.polygon([p_w, p_s, (p_s[0], p_s[1] + 5), (p_w[0], p_w[1] + 5)], fill=pal[51], outline=pal[49])
        d.polygon([p_s, p_e, (p_e[0], p_e[1] + 5), (p_s[0], p_s[1] + 5)], fill=pal[50], outline=pal[49])
        dl_bg.polygon([p_n, p_e, (p_e[0], p_e[1] + 6), (p_s[0], p_s[1] + 6), (p_w[0], p_w[1] + 6)], fill=4)

        t1x, t1y = ga.iso_to_px(54.5, 30.2, ox, oy)
        t2x, t2y = ga.iso_to_px(57.2, 30.2, ox, oy)
        for (tx, ty, c_body, c_hi, c_sh) in [
            (t1x, t1y, pal[133], pal[135], pal[138]),
            (t2x, t2y, pal[136], pal[135], pal[137]),
        ]:
            d.ellipse([tx - 12, ty - 3, tx + 14, ty + 7], fill=pal[129])
            d.rectangle([tx - 11, ty - 26, tx + 11, ty + 2], fill=c_body, outline=pal[129])
            d.rectangle([tx - 9, ty - 25, tx - 3, ty + 1], fill=c_hi)
            d.rectangle([tx + 4, ty - 25, tx + 10, ty + 1], fill=c_sh)
            d.ellipse([tx - 11, ty - 33, tx + 11, ty - 19], fill=c_body, outline=pal[129])
            d.ellipse([tx - 8, ty - 31, tx - 1, ty - 24], fill=c_hi)
            d.rectangle([tx - 3, ty - 37, tx + 3, ty - 32], fill=pal[131], outline=pal[129])
            d.rectangle([tx - 12, ty - 18, tx + 12, ty - 15], fill=pal[130], outline=pal[129])
            d.rectangle([tx - 12, ty - 7, tx + 12, ty - 4], fill=pal[130], outline=pal[129])
            d.ellipse([tx - 3, ty - 14, tx + 3, ty - 8], fill=pal[135], outline=pal[129])
            dl_bg.rectangle([tx - 14, ty - 39, tx + 14, ty + 8], fill=9)
            cd.ellipse([tx - 11, ty - 6, tx + 11, ty + 6], fill=255)

        d.line([(t1x + 8, t1y - 26), (t2x - 8, t2y - 26)], fill=pal[129], width=5)
        d.line([(t1x + 8, t1y - 26), (t2x - 8, t2y - 26)], fill=pal[136], width=2)
        vx, vy = (t1x + t2x) // 2, t1y + 10
        d.ellipse([vx - 10, vy - 5, vx + 10, vy + 5], fill=pal[130], outline=pal[129])
        d.ellipse([vx - 7, vy - 3, vx + 7, vy + 3], fill=pal[134], outline=pal[133])
        d.point([(vx - 3, vy - 1), (vx + 2, vy)], fill=pal[135])
        dl_bg.rectangle([vx - 12, vy - 7, vx + 12, vy + 7], fill=9)

        for (bu, bv) in [(61, 25), (64, 25), (64, 28)]:
            bx, by = ga.iso_to_px(bu, bv, ox, oy)
            d.rectangle([bx - 3, by - 7, bx + 3, by + 1], fill=pal[51], outline=pal[49])
            d.rectangle([bx - 4, by - 9, bx + 4, by - 6], fill=pal[63], outline=pal[49])
            dl_bg.rectangle([bx - 5, by - 10, bx + 5, by + 2], fill=4)

    objs.append((86, draw_coating_resin_station))

    def draw_auction_house_25d():
        u0, v0, du, dv, h_px = 20, 53, 5, 4, 42
        nx, ny = ga.iso_to_px(u0, v0, ox, oy)
        ex, ey = ga.iso_to_px(u0 + du, v0, ox, oy)
        sx, sy = ga.iso_to_px(u0 + du, v0 + dv, ox, oy)
        wx, wy = ga.iso_to_px(u0, v0 + dv, ox, oy)

        d.polygon([(ex, ey), (ex + 28, ey + 14), (sx + 28, sy + 14), (sx, sy)], fill=pal[46])

        s_ex, s_ey = ga.iso_to_px(u0 + du + 0.9, v0 + 0.6, ox, oy)
        s_sx, s_sy = ga.iso_to_px(u0 + du + 0.9, v0 + dv - 0.6, ox, oy)
        d.polygon([(sx, sy), (ex, ey), (s_ex, s_ey), (s_sx, s_sy)], fill=pal[140], outline=pal[129])
        d.line([(sx + 4, sy + 2), (ex + 4, ey + 2)], fill=pal[141], width=2)
        d.line([(sx + 8, sy + 4), (ex + 8, ey + 4)], fill=pal[135], width=1)

        d.polygon([(wx, wy), (sx, sy), (sx, sy - h_px), (wx, wy - h_px)], fill=pal[140], outline=pal[129])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - h_px), (sx, sy - h_px)], fill=pal[141], outline=pal[129])
        d.polygon([(wx, wy), (sx, sy), (sx, sy - 6), (wx, wy - 6)], fill=pal[141], outline=pal[129])
        d.polygon([(sx, sy), (ex, ey), (ex, ey - 6), (sx, sy - 6)], fill=pal[130], outline=pal[129])
        d.line([(wx, wy - h_px + 3), (sx, sy - h_px + 3)], fill=pal[136], width=2)
        d.line([(sx, sy - h_px + 3), (ex, ey - h_px + 3)], fill=pal[137], width=2)

        for t in (0.14, 0.38, 0.62, 0.86):
            cx_w = int(wx + (sx - wx) * t)
            cy_w = int(wy + (sy - wy) * t)
            d.rectangle([cx_w - 3, cy_w - h_px + 5, cx_w + 3, cy_w - 5], fill=pal[135], outline=pal[129])
            d.line([(cx_w + 1, cy_w - h_px + 6), (cx_w + 1, cy_w - 6)], fill=pal[141], width=1)
        for t in (0.16, 0.84):
            cx_e = int(sx + (ex - sx) * t)
            cy_e = int(sy + (ey - sy) * t)
            d.rectangle([cx_e - 3, cy_e - h_px + 5, cx_e + 3, cy_e - 5], fill=pal[140], outline=pal[129])

        emx, emy = (sx + ex) // 2, (sy + ey) // 2
        d.polygon([(emx - 11, emy + 4), (emx + 11, emy - 7), (emx + 11, emy - 29), (emx - 11, emy - 18)],
                  fill=pal[136], outline=pal[129])
        d.polygon([(emx - 8, emy + 2), (emx + 8, emy - 6), (emx + 8, emy - 24), (emx - 8, emy - 16)],
                  fill=pal[130], outline=pal[129])
        d.line([(emx, emy - 2), (emx, emy - 20)], fill=pal[136], width=2)

        for t in (0.26, 0.50, 0.74):
            wx_i = int(wx + (sx - wx) * t)
            wy_i = int(wy + (sy - wy) * t)
            d.rectangle([wx_i - 4, wy_i - 26, wx_i + 4, wy_i - 12], fill=pal[136], outline=pal[129])
            d.rectangle([wx_i - 2, wy_i - 24, wx_i + 2, wy_i - 14], fill=pal[135])

        dl_bg.polygon([(wx - 4, wy - h_px - 2), (ex + 12, ey - h_px - 2),
                       (s_ex + 4, s_ey + 4), (sx, sy + 6), (wx - 4, wy + 4)], fill=9)

        mx0, my0 = (nx + wx) // 2, (ny + wy) // 2 - h_px - 20
        mx1, my1 = (ex + sx) // 2, (ey + sy) // 2 - h_px - 20
        dfg.polygon([(nx, ny - h_px), (ex + 3, ey - h_px), (mx1, my1), (mx0, my0)],
                    fill=pal[132], outline=pal[129])
        dfg.polygon([(wx - 3, wy - h_px), (sx, sy - h_px), (mx1, my1), (mx0, my0)],
                    fill=pal[131], outline=pal[129])
        dfg.polygon([(sx, sy - h_px), (ex + 3, ey - h_px), (mx1, my1)],
                    fill=pal[130], outline=pal[129])
        dfg.line([(mx0, my0 + 1), (mx1, my1 + 1)], fill=pal[136], width=2)

        dcx, dcy = (nx + sx) // 2, (ny + sy) // 2 - h_px - 14
        dfg.rectangle([dcx - 20, dcy - 10, dcx + 20, dcy + 6], fill=pal[140], outline=pal[129])
        dfg.ellipse([dcx - 24, dcy - 34, dcx + 24, dcy - 2], fill=pal[131], outline=pal[129])
        dfg.chord([dcx - 22, dcy - 33, dcx + 12, dcy - 4], start=120, end=290, fill=pal[132])
        dfg.arc([dcx - 14, dcy - 33, dcx + 14, dcy - 3], start=270, end=90, fill=pal[130], width=2)
        dfg.line([(dcx, dcy - 34), (dcx, dcy - 2)], fill=pal[136], width=2)
        dfg.ellipse([dcx - 6, dcy - 41, dcx + 6, dcy - 32], fill=pal[136], outline=pal[129])
        dfg.line([(dcx, dcy - 41), (dcx, dcy - 52)], fill=pal[136], width=2)
        dfg.point([(dcx, dcy - 53)], fill=pal[135])

        px_c, py_c = dcx + 8, dcy + 12
        dfg.rectangle([px_c - 18, py_c - 8, px_c + 18, py_c + 4], fill=pal[130], outline=pal[136])
        dfg.line([(px_c - 13, py_c - 2), (px_c + 13, py_c - 2)], fill=pal[136], width=2)
        dfg.ellipse([px_c - 4, py_c - 6, px_c + 4, py_c + 2], fill=pal[136], outline=pal[129])

        dl_fg.rectangle([wx - 8, dcy - 56, ex + 8, sy - h_px + 8], fill=9)
        ga.mark_iso_prism_solid_px(cd, u0, v0, du, dv, 14, ox, oy, roof_pitch=0, top_margin=0)

    objs.append((78, draw_auction_house_25d))

    def draw_patrol_gate():
        p1 = ga.iso_to_px(55, 55, ox, oy)
        p2 = ga.iso_to_px(58, 52, ox, oy)
        for (gx, gy) in (p1, p2):
            d.rectangle([gx - 8, gy - 26, gx + 8, gy + 2], fill=pal[69], outline=pal[129])
            d.rectangle([gx - 6, gy - 16, gx + 6, gy - 8], fill=pal[138], outline=pal[129])
            dl_bg.rectangle([gx - 10, gy - 28, gx + 10, gy + 4], fill=9)
            cd.rectangle([gx - 8, gy - 8, gx + 8, gy + 4], fill=255)
        ax0, ay0 = p1[0], p1[1] - 26
        ax1, ay1 = p2[0], p2[1] - 26
        dfg.polygon([(ax0 - 8, ay0 + 4), (ax0 - 8, ay0 - 10), (ax1 + 8, ay1 - 10), (ax1 + 8, ay1 + 4)],
                    fill=pal[138], outline=pal[129])
        dfg.line([(ax0 - 6, ay0 - 8), (ax1 + 6, ay1 - 8)], fill=pal[135], width=2)
        dl_fg.rectangle([min(ax0, ax1) - 10, min(ay0, ay1) - 12, max(ax0, ax1) + 10, max(ay0, ay1) + 6], fill=9)

    objs.append((112, draw_patrol_gate))

    def draw_resin_center():
        rx, ry = ga.iso_to_px(39, 39, ox, oy)
        d.ellipse([rx - 14, ry - 7, rx + 14, ry + 7], fill=pal[133], outline=pal[129])
        d.ellipse([rx - 8, ry - 4, rx + 8, ry + 4], fill=pal[136], outline=pal[129])
        d.point([(rx - 3, ry - 1), (rx + 2, ry - 2)], fill=pal[135])
        dl_bg.ellipse([rx - 16, ry - 9, rx + 16, ry + 9], fill=9)

    objs.append((78, draw_resin_center))

    mangroves = [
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
    ]
    for (mu, mv, msc, mflp) in mangroves:
        objs.append((mu + mv + 2, lambda mu=mu, mv=mv, msc=msc, mflp=mflp:
                     draw_yarukiman_mangrove(mu, mv, scale=msc, flip_x=mflp)))

    for (lu, lv) in [(28, 28), (50, 28), (28, 50), (50, 50)]:
        objs.append((lu + lv + 1, lambda lu=lu, lv=lv:
                     ga.mana_lamp(d, dfg, dl_bg, dl_fg, cd, lu, lv, pal, ox, oy)))

    def draw_sabaody_bubbles():
        bubble_coords = [
            (38, 20, 14), (40, 23, 10), (22, 38, 13), (56, 38, 14),
            (38, 56, 12), (41, 59, 9), (35, 34, 9), (44, 43, 11),
            (63, 24, 12), (24, 24, 8), (52, 24, 9), (26, 56, 10),
        ]
        for (bu, bv, br) in bubble_coords:
            bx, by = ga.iso_to_px(bu, bv, ox, oy)
            by -= 22
            dfg.ellipse([bx - br, by - br, bx + br, by + br], fill=pal[134], outline=pal[133], width=2)
            dfg.ellipse([bx - br + 3, by - br + 3, bx - 1, by - 1], fill=pal[135])
            dfg.point([(bx + br - 4, by + br - 4)], fill=pal[135])
            dl_fg.rectangle([bx - br - 2, by - br - 2, bx + br + 2, by + br + 2], fill=9)

    objs.append((200, draw_sabaody_bubbles))

    objs.sort(key=lambda item: item[0])
    for _, fn in objs:
        fn()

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

    bg_tiles = ga.save_bg_4bpp_multibank(
        "bg_sabaody", img, pal, bank_lock_img=lock_bg, allow_transparent=False, max_tiles=512
    )
    fg_tiles = ga.save_bg_4bpp_multibank(
        "bg_sabaody_fg", fg, pal, bank_lock_img=lock_fg, allow_transparent=True, max_tiles=448
    )

    comp = img.copy()
    cpx = comp.load()
    fpx = fg.load()
    for y in range(H):
        for x in range(W):
            fc = fpx[x, y]
            if fc != ga.TRANS_KEY:
                cpx[x, y] = fc
    comp.save("sabaody_25d_preview.png")

    coll_192 = ga.downsample_solid_mask(solid_px, 192, 192, threshold=10)
    rows = ga.pack_coll_192(coll_192)

    def is_pt_walk(wx, wy):
        tx = (wx + 768) >> 3
        ty = (wy + 768) >> 3
        if tx < 0 or tx >= 192 or ty < 0 or ty >= 192:
            return False
        return ((rows[ty][tx >> 6] >> (tx & 63)) & 1) == 0

    def is_box_walk(wx, wy):
        fy = wy + 10
        for dx in (-5, 0, 5):
            for dy in (-4, 0, 4):
                if not is_pt_walk(wx + dx, fy + dy):
                    return False
        return True

    def iso_to_world(u, v):
        px_x, px_y = ga.iso_to_px(u, v, ox, oy)
        return (px_x - 768, px_y - 768)

    spawn_wx, spawn_wy = iso_to_world(62, 26)
    targets = [
        ("Grove 01 Coating Dock", *iso_to_world(62, 26)),
        ("Grove 13 Shakky Bar",   *iso_to_world(26, 26)),
        ("Central Resin Islet",   *iso_to_world(39, 39)),
        ("Grove 24 Auction",      *iso_to_world(26, 52)),
        ("Grove 07 Patrol Gate",  *iso_to_world(52, 52)),
        ("Grove 33 NW Outer",     *iso_to_world(11, 26)),
        ("Grove 41 NE Outer",     *iso_to_world(26, 11)),
        ("Grove 56 SW Outer",     *iso_to_world(31, 67)),
        ("Grove 66 SE Outer",     *iso_to_world(67, 51)),
    ]

    vis = {(spawn_wx, spawn_wy)}
    q = deque([(spawn_wx, spawn_wy)])
    step = 4
    while q:
        cx, cy = q.popleft()
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = cx + dx, cy + dy
                if (nx, ny) not in vis and -756 <= nx <= 756 and -756 <= ny <= 756:
                    if dx != 0 and dy != 0:
                        if not (is_box_walk(cx + dx, cy) and is_box_walk(cx, cy + dy)):
                            continue
                    if is_box_walk(nx, ny):
                        vis.add((nx, ny))
                        q.append((nx, ny))

    for label, twx, twy in targets:
        ok = any(
            (twx + ox_t, twy + oy_t) in vis
            for ox_t in range(-28, 32, 4)
            for oy_t in range(-28, 32, 4)
        )
        print(f"11x9 Target {label:24s} ({twx:4d}, {twy:4d}) -> reachable={ok}")
        assert ok, f"11x9 BFS failed for {label}"

    print(f"Coating Area Sabaody: bg_tiles={bg_tiles}/512 | fg_tiles={fg_tiles}/448 | 11x9 states={len(vis)}")
    return rows


if __name__ == "__main__":
    build_sabaody_coating_area()