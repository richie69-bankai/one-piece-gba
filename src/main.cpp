#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_fixed.h"
#include "bn_color.h"
#include "bn_colors.h"
#include "bn_bg_palettes.h"
#include "bn_bg_palette_ptr.h"
#include "bn_sprite_palettes.h"
#include "bn_sprite_palette_ptr.h"
#include "bn_camera_ptr.h"
#include "bn_vector.h"
#include "bn_sprite_ptr.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_text_generator.h"

#include "common_variable_8x16_sprite_font.h"
#include "world_maps.h"
#include "world_registry.h"
#include "save_data.h"

#include "bn_sprite_items_luffy_walk.h"
#include "bn_sprite_items_ui_fx.h"
#include "bn_sprite_items_port_landmarks.h"
#include "bn_sprite_items_foosha_sea_l.h"
#include "bn_sprite_items_foosha_sea_r.h"
#include "bn_sprite_items_shells_sea_l.h"
#include "bn_sprite_items_shells_sea_r.h"
#include "bn_sprite_items_orange_sea_l.h"
#include "bn_sprite_items_orange_sea_r.h"
#include "bn_sprite_items_syrup_sea_l.h"
#include "bn_sprite_items_syrup_sea_r.h"
#include "bn_sprite_items_baratie_sea_l.h"
#include "bn_sprite_items_baratie_sea_r.h"
#include "bn_sprite_items_arlong_sea_l.h"
#include "bn_sprite_items_arlong_sea_r.h"
#include "bn_sprite_items_loguetown_sea_l.h"
#include "bn_sprite_items_loguetown_sea_r.h"
#include "bn_sprite_items_whisky_sea_l.h"
#include "bn_sprite_items_whisky_sea_r.h"
#include "bn_sprite_items_little_garden_sea_l.h"
#include "bn_sprite_items_little_garden_sea_r.h"
#include "bn_sprite_items_drum_sea_l.h"
#include "bn_sprite_items_drum_sea_r.h"
#include "bn_sprite_items_alabasta_sea_l.h"
#include "bn_sprite_items_alabasta_sea_r.h"
#include "bn_sprite_items_jaya_sea_l.h"
#include "bn_sprite_items_jaya_sea_r.h"
#include "bn_sprite_items_water_7_sea_l.h"
#include "bn_sprite_items_water_7_sea_r.h"
#include "bn_sprite_items_enies_lobby_sea_l.h"
#include "bn_sprite_items_enies_lobby_sea_r.h"
#include "bn_sprite_items_thriller_bark_sea_l.h"
#include "bn_sprite_items_thriller_bark_sea_r.h"
#include "bn_sprite_items_boat_tps.h"
#include "bn_sprite_items_going_merry.h"
#include "bn_sprite_items_alvida_ship.h"

#include "bn_regular_bg_items_bg_foosha.h"
#include "bn_regular_bg_items_bg_foosha_fg.h"
#include "bn_regular_bg_items_bg_sailing_sky.h"
#include "bn_regular_bg_items_bg_ui_bars.h"
#include "bn_regular_bg_items_bg_ui_dialog.h"
#include "bn_regular_bg_items_bg_world_map.h"
#include "bn_regular_bg_items_bg_tps_ocean.h"
#include "bn_regular_bg_items_bg_red_line.h"

namespace
{
    enum class GameState
    {
        EAST_BLUE_SAILING,
        WORLD_SEA_CHART,
        THRILLER_BARK_EXPLORE,
        SABAODY_EXPLORE,
        VICTORY_SCREEN
    };

    enum class Facing
    {
        DOWN = 0,
        UP = 1,
        RIGHT = 2,
        LEFT = 3
    };

    struct WorldProgress
    {
        bool alvida_cleared;
        int ship_tier;
        int log_pose_idx;
        int sea_yaw;
        bool sea_pos_init;
        bn::fixed sea_x;
        bn::fixed sea_z;
    };

    constexpr int WALK_SEQ[4] = {1, 2, 3, 2};
    constexpr int TICKS_PER_WALK_FRAME = 7;

    constexpr int UI_STERN_WAKE = 30;
    constexpr int UI_MAP_CURSOR = 32;
    constexpr int UI_PIN_GOLD = 33;
    constexpr int UI_PIN_CYAN = 34;
    constexpr int UI_PIN_RED = 35;
    constexpr int UI_WAVE_CREST = 29;
    constexpr int UI_SHOCK_RING = 39;
    constexpr int UI_PARRY_RING = 23;

    bn::fixed clamp_fx(bn::fixed v, bn::fixed lo, bn::fixed hi) { return (v < lo) ? lo : ((v > hi) ? hi : v); }
    bn::fixed abs_fx(bn::fixed v) { return (v < 0) ? -v : v; }
    int max_i(int a, int b) { return (a > b) ? a : b; }

    void wait_frames(int n)
    {
        for(int i = 0; i < n; ++i) bn::core::update();
    }

    void fade_out(int steps = 8)
    {
        bn::bg_palettes::set_fade_color(bn::colors::black);
        bn::sprite_palettes::set_fade_color(bn::colors::black);
        for(int i = 1; i <= steps; ++i)
        {
            bn::fixed alpha = bn::fixed(i) / steps;
            bn::bg_palettes::set_fade_intensity(alpha);
            bn::sprite_palettes::set_fade_intensity(alpha);
            bn::core::update();
        }
    }

    void fade_in(int steps = 8)
    {
        bn::bg_palettes::set_fade_color(bn::colors::black);
        bn::sprite_palettes::set_fade_color(bn::colors::black);
        for(int i = steps - 1; i >= 0; --i)
        {
            bn::fixed alpha = bn::fixed(i) / steps;
            bn::bg_palettes::set_fade_intensity(alpha);
            bn::sprite_palettes::set_fade_intensity(alpha);
            bn::core::update();
        }
    }

    int append_str(char* dst, int pos, const char* src)
    {
        while(*src && pos < 46) dst[pos++] = *src++;
        dst[pos] = '\0';
        return pos;
    }

    int append_int(char* dst, int pos, int val)
    {
        if(val < 0) { if(pos < 46) dst[pos++] = '-'; val = -val; }
        char tmp[12];
        int len = 0;
        do { tmp[len++] = char('0' + (val % 10)); val /= 10; } while(val > 0 && len < 12);
        for(int i = len - 1; i >= 0 && pos < 46; --i) dst[pos++] = tmp[i];
        dst[pos] = '\0';
        return pos;
    }

    const char* compass_dir_str(int yaw)
    {
        static const char* DIRS[8] = {"N", "NE", "E", "SE", "S", "SW", "W", "NW"};
        return DIRS[((yaw + 16) & 255) >> 5];
    }

    int isqrt_i(int v)
    {
        if(v <= 0) return 0;
        int r = 0;
        int bit = 1 << 24;
        while(bit > v) bit >>= 2;
        while(bit != 0)
        {
            if(v >= r + bit) { v -= r + bit; r = (r >> 1) + bit; }
            else { r >>= 1; }
            bit >>= 2;
        }
        return r;
    }

    void set_sea_spawn_near_island(WorldProgress& prog, int island_idx, int offset_z, int yaw)
    {
        const IslandNode& isl = WORLD_ISLANDS[island_idx];
        prog.sea_x = wrap_world_x(isl.x);
        prog.sea_z = clamp_fx(bn::fixed(isl.z + offset_z), bn::fixed(WORLD_Z_MIN), bn::fixed(WORLD_Z_MAX));
        prog.sea_yaw = yaw & 255;
        prog.sea_pos_init = true;
    }

    void set_tilt(bn::sprite_ptr& spr, bn::fixed deg)
    {
        while(deg < 0) deg += 360;
        while(deg >= 360) deg -= 360;
        spr.set_rotation_angle(deg);
    }

    void apply_breath(bn::sprite_ptr& spr, int tick, int phase_offset)
    {
        int cyc = ((tick + phase_offset) / 14) & 3;
        bn::fixed sy = (cyc == 1) ? bn::fixed(1.04) : ((cyc == 3) ? bn::fixed(0.97) : bn::fixed(1.0));
        bn::fixed sx = (cyc == 1) ? bn::fixed(0.98) : ((cyc == 3) ? bn::fixed(1.03) : bn::fixed(1.0));
        spr.set_scale(sx, sy);
    }

    void set_luffy_walk(bn::sprite_ptr& spr, Facing dir, int col)
    {
        int row = (dir == Facing::DOWN) ? 0 : ((dir == Facing::UP) ? 1 : 2);
        spr.set_item(bn::sprite_items::luffy_walk, row * 4 + col);
        spr.set_horizontal_flip(dir == Facing::LEFT);
    }

    void update_camera_512(bn::camera_ptr& cam, bn::fixed& cx, bn::fixed& cy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed goal_x = clamp_fx(tx, bn::fixed(-136), bn::fixed(136));
        bn::fixed goal_y = clamp_fx(ty, bn::fixed(-176), bn::fixed(176));
        cx += (goal_x - cx) / 7;
        cy += (goal_y - cy) / 7;
        cam.set_position(cx, cy);
    }

    void update_camera_1536(bn::camera_ptr& cam, bn::fixed& cx, bn::fixed& cy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed goal_x = clamp_fx(tx, bn::fixed(SABAODY_CAM_MIN_X), bn::fixed(SABAODY_CAM_MAX_X));
        bn::fixed goal_y = clamp_fx(ty, bn::fixed(SABAODY_CAM_MIN_Y), bn::fixed(SABAODY_CAM_MAX_Y));
        cx += (goal_x - cx) / 7;
        cy += (goal_y - cy) / 7;
        cam.set_position(cx, cy);
    }

    void animate_mana_island_palette(bn::bg_palette_ptr& pal, int tick)
    {
        if(pal.colors_count() < 96) return;
        if((tick % 14) == 0)
        {
            static constexpr bn::color ocean_phases[4][6] = {
                { bn::color(3, 9, 17), bn::color(4, 13, 21), bn::color(5, 17, 24), bn::color(8, 22, 27), bn::color(16, 27, 29), bn::color(28, 31, 31) },
                { bn::color(3, 10, 18), bn::color(5, 14, 22), bn::color(6, 18, 25), bn::color(11, 24, 28), bn::color(21, 29, 30), bn::color(25, 30, 31) },
                { bn::color(4, 11, 19), bn::color(5, 15, 23), bn::color(5, 17, 24), bn::color(9, 23, 27), bn::color(17, 27, 29), bn::color(30, 31, 31) },
                { bn::color(3, 9, 17), bn::color(4, 12, 20), bn::color(6, 18, 25), bn::color(7, 21, 26), bn::color(14, 25, 28), bn::color(26, 30, 31) }
            };
            int p = (tick / 14) & 3;
            for(int i = 0; i < 6; ++i) pal.set_color(17 + i, ocean_phases[p][i]);
        }
        if((tick % 28) == 0)
        {
            bool swap = ((tick / 28) & 1) != 0;
            pal.set_color(23, swap ? bn::color(29, 31, 30) : bn::color(21, 29, 30));
            pal.set_color(24, swap ? bn::color(23, 29, 30) : bn::color(31, 31, 30));
        }
    }

    void animate_sea_ocean_palette(bn::bg_palette_ptr& pal, int wave_phase)
    {
        if(pal.colors_count() < 23) return;
        static constexpr bn::color wave_roll[6][6] = {
            { bn::color(2, 8, 17),  bn::color(3, 12, 21), bn::color(4, 16, 24), bn::color(7, 20, 27),  bn::color(15, 26, 29), bn::color(31, 31, 31) },
            { bn::color(2, 8, 17),  bn::color(3, 12, 21), bn::color(4, 16, 24), bn::color(8, 21, 28),  bn::color(23, 29, 31), bn::color(26, 30, 31) },
            { bn::color(2, 8, 17),  bn::color(3, 12, 21), bn::color(5, 17, 25), bn::color(13, 25, 29), bn::color(18, 27, 30), bn::color(28, 31, 31) },
            { bn::color(2, 9, 18),  bn::color(4, 13, 22), bn::color(8, 21, 27), bn::color(10, 23, 28), bn::color(15, 26, 29), bn::color(29, 31, 31) },
            { bn::color(3, 10, 19), bn::color(6, 17, 25), bn::color(6, 18, 26), bn::color(7, 20, 27),  bn::color(15, 26, 29), bn::color(27, 30, 31) },
            { bn::color(4, 14, 22), bn::color(4, 13, 22), bn::color(4, 16, 24), bn::color(7, 20, 27),  bn::color(16, 26, 29), bn::color(30, 31, 31) }
        };
        int p = wave_phase % 6;
        if(p < 0) p += 6;
        for(int i = 0; i < 6; ++i) pal.set_color(17 + i, wave_roll[p][i]);
    }

    GameState run_sabaody_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = bn::fixed(SABAODY_SPAWN_WX);
        bn::fixed ly = bn::fixed(SABAODY_SPAWN_WY);
        bn::fixed cx = clamp_fx(lx, bn::fixed(SABAODY_CAM_MIN_X), bn::fixed(SABAODY_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(SABAODY_CAM_MIN_Y), bn::fixed(SABAODY_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_foosha.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_foosha_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        luffy.set_camera(cam);
        luffy.set_bg_priority(2);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2) {
            ui_bg.set_visible(true);
            hud.clear();
            text_gen.set_left_alignment();
            text_gen.generate(-106, 50, l1, hud);
            text_gen.generate(-106, 64, l2, hud);
        };
        auto hide_hud = [&]() {
            hud.clear();
            ui_bg.set_visible(false);
        };

        Facing dir = Facing::LEFT;
        int walk_t = 0, walk_s = 0, tick = 0;
        bool dialog_open = false;

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);

            if(dialog_open)
            {
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed())
                {
                    dialog_open = false;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = lx + dx;
                if(map_box_walkable_1536(COLL_SABAODY_1536, nx.integer(), (ly + 10).integer(), 5, 4)) lx = nx;
                bn::fixed ny = ly + dy;
                if(map_box_walkable_1536(COLL_SABAODY_1536, lx.integer(), (ny + 10).integer(), 5, 4)) ly = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                }
                set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
            }
            else
            {
                walk_t = 0;
                walk_s = 0;
                set_luffy_walk(luffy, dir, 0);
                apply_breath(luffy, tick, 0);
            }

            luffy.set_position(lx, ly);
            luffy.set_z_order(-(ly.integer() + 14));
            update_camera_1536(cam, cx, cy, lx, ly);

            if(bn::keypad::a_pressed())
            {
                if(abs_fx(lx - SABAODY_SPAWN_WX) < 48 && abs_fx(ly - SABAODY_SPAWN_WY) < 48)
                {
                    set_sea_spawn_near_island(prog, 19, 130, 192);
                    fade_out(6);
                    return GameState::EAST_BLUE_SAILING;
                }
                show_hud("SABAODY GROVES:", "Coating Dock | B/START: Sail");
                dialog_open = true;
            }
            else if(bn::keypad::b_pressed() || bn::keypad::start_pressed())
            {
                set_sea_spawn_near_island(prog, 19, 130, 192);
                fade_out(6);
                return GameState::EAST_BLUE_SAILING;
            }
        }
    }

    GameState run_world_sea_chart(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr map_bg = bn::regular_bg_items::bg_world_map.create_bg(0, 0);
        map_bg.set_priority(3);

        auto to_map_x = [](int wx) -> int { return -104 + ((wrap_world_x(wx) * 208) >> 14); };
        auto to_map_y = [](int wz) -> int { return (wz * 52) >> 12; };

        bn::vector<bn::sprite_ptr, ISLAND_COUNT> pins;
        for(int i = 0; i < ISLAND_COUNT; ++i)
        {
            const IslandNode& isl = WORLD_ISLANDS[i];
            int frame = (isl.town_id > 0 || isl.is_passage) ? UI_PIN_GOLD : UI_PIN_CYAN;
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(to_map_x(isl.x), to_map_y(isl.z), frame);
            p.set_bg_priority(2);
            p.set_z_order(-10);
            pins.push_back(p);
        }

        int sel = prog.log_pose_idx;
        if(sel < 0 || sel >= ISLAND_COUNT) sel = 0;
        bn::sprite_ptr cursor = bn::sprite_items::ui_fx.create_sprite(
            to_map_x(WORLD_ISLANDS[sel].x), to_map_y(WORLD_ISLANDS[sel].z), UI_MAP_CURSOR
        );
        cursor.set_bg_priority(1);
        cursor.set_z_order(-60);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto update_chart_hud = [&]() {
            const IslandNode& isl = WORLD_ISLANDS[sel];
            cursor.set_position(to_map_x(isl.x), to_map_y(isl.z));
            char top_l[48];
            int p = append_str(top_l, 0, isl.name);
            p = append_str(top_l, p, " (");
            p = append_str(top_l, p, isl.region);
            append_str(top_l, p, ")");
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top_l, hud);
            text_gen.generate(0, 68, "A:Log Pose  R:Fast Sail  B:Back", hud);
        };

        update_chart_hud();
        fade_in(6);

        while(true)
        {
            bn::core::update();
            if(bn::keypad::right_pressed()) { sel = (sel + 1) % ISLAND_COUNT; update_chart_hud(); }
            else if(bn::keypad::left_pressed()) { sel = (sel + ISLAND_COUNT - 1) % ISLAND_COUNT; update_chart_hud(); }
            if(bn::keypad::a_pressed()) { prog.log_pose_idx = sel; fade_out(6); return GameState::EAST_BLUE_SAILING; }
            if(bn::keypad::r_pressed()) { prog.log_pose_idx = sel; set_sea_spawn_near_island(prog, sel, 165, 160); fade_out(6); return GameState::EAST_BLUE_SAILING; }
            if(bn::keypad::b_pressed() || bn::keypad::select_pressed()) { fade_out(6); return GameState::EAST_BLUE_SAILING; }
        }
    }

    GameState run_east_blue_sailing(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        if(!prog.sea_pos_init) set_sea_spawn_near_island(prog, 18, 165, 160); // Thriller Bark area by default

        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
        sky.set_priority(3);
        bn::bg_palette_ptr sky_pal = sky.palette();

        bn::regular_bg_ptr red_line_bg = bn::regular_bg_items::bg_red_line.create_bg(0, 56);
        red_line_bg.set_priority(2);
        red_line_bg.set_visible(false);

        bn::regular_bg_ptr ocean_bg = bn::regular_bg_items::bg_tps_ocean.create_bg(0, 0);
        ocean_bg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(0, 28, 0)
            : bn::sprite_items::boat_tps.create_sprite(0, 34, 0);
        boat.set_bg_priority(1);
        boat.set_z_order(-40);

        bn::sprite_ptr stern_wake = bn::sprite_items::ui_fx.create_sprite(0, 56, UI_STERN_WAKE);
        stern_wake.set_bg_priority(1);
        stern_wake.set_z_order(-35);

        bn::sprite_ptr pano0_l = bn::sprite_items::foosha_sea_l.create_sprite(0, -14, 0);
        pano0_l.set_bg_priority(1);
        pano0_l.set_z_order(30);
        pano0_l.set_visible(false);
        bn::sprite_ptr pano0_r = bn::sprite_items::foosha_sea_r.create_sprite(0, -14, 0);
        pano0_r.set_bg_priority(1);
        pano0_r.set_z_order(30);
        pano0_r.set_visible(false);
        int pano0_loaded = -1;

        auto load_sea_pano = [](int idx, bn::sprite_ptr& sl, bn::sprite_ptr& sr, int& loaded_idx) {
            if(idx == loaded_idx) return;
            loaded_idx = idx;
            if(idx == 0)       { sl.set_item(bn::sprite_items::foosha_sea_l, 0);        sr.set_item(bn::sprite_items::foosha_sea_r, 0); }
            else if(idx == 2)  { sl.set_item(bn::sprite_items::shells_sea_l, 0);        sr.set_item(bn::sprite_items::shells_sea_r, 0); }
            else if(idx == 3)  { sl.set_item(bn::sprite_items::orange_sea_l, 0);        sr.set_item(bn::sprite_items::orange_sea_r, 0); }
            else if(idx == 4)  { sl.set_item(bn::sprite_items::syrup_sea_l, 0);         sr.set_item(bn::sprite_items::syrup_sea_r, 0); }
            else if(idx == 5)  { sl.set_item(bn::sprite_items::baratie_sea_l, 0);       sr.set_item(bn::sprite_items::baratie_sea_r, 0); }
            else if(idx == 6)  { sl.set_item(bn::sprite_items::arlong_sea_l, 0);        sr.set_item(bn::sprite_items::arlong_sea_r, 0); }
            else if(idx == 7)  { sl.set_item(bn::sprite_items::loguetown_sea_l, 0);     sr.set_item(bn::sprite_items::loguetown_sea_r, 0); }
            else if(idx == 10) { sl.set_item(bn::sprite_items::whisky_sea_l, 0);        sr.set_item(bn::sprite_items::whisky_sea_r, 0); }
            else if(idx == 11) { sl.set_item(bn::sprite_items::little_garden_sea_l, 0); sr.set_item(bn::sprite_items::little_garden_sea_r, 0); }
            else if(idx == 12) { sl.set_item(bn::sprite_items::drum_sea_l, 0);          sr.set_item(bn::sprite_items::drum_sea_r, 0); }
            else if(idx == 14) { sl.set_item(bn::sprite_items::jaya_sea_l, 0);          sr.set_item(bn::sprite_items::jaya_sea_r, 0); }
            else if(idx == 16) { sl.set_item(bn::sprite_items::water_7_sea_l, 0);       sr.set_item(bn::sprite_items::water_7_sea_r, 0); }
            else if(idx == 17) { sl.set_item(bn::sprite_items::enies_lobby_sea_l, 0);   sr.set_item(bn::sprite_items::enies_lobby_sea_r, 0); }
            else if(idx == 18) { sl.set_item(bn::sprite_items::thriller_bark_sea_l, 0); sr.set_item(bn::sprite_items::thriller_bark_sea_r, 0); }
            else if(idx == 19) { sl.set_item(bn::sprite_items::foosha_sea_l, 0);        sr.set_item(bn::sprite_items::foosha_sea_r, 0); }
            else               { sl.set_item(bn::sprite_items::alabasta_sea_l, 0);      sr.set_item(bn::sprite_items::alabasta_sea_r, 0); }
        };

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_sea_hud = [&](const char* top, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top, hud);
            text_gen.generate(0, 68, bot, hud);
        };

        bn::fixed speed = 0, turn_vel = 0, yaw_fx = prog.sea_yaw, boat_sway = 0, wave_scroll = 0;
        int last_wave_phase = -1, tick = 0, last_dock_idx = -2;

        set_sea_hud("SEA EXPLORATION  SEL:MAP", "UP:Sail L/R:Turn A:Dock");
        fade_in(6);

        while(true)
        {
            bn::core::update();
            ++tick;

            if(bn::keypad::select_pressed()) { fade_out(6); return GameState::WORLD_SEA_CHART; }

            if(bn::keypad::left_held()) turn_vel = clamp_fx(turn_vel - bn::fixed(0.24), bn::fixed(-2.2), bn::fixed(2.2));
            else if(bn::keypad::right_held()) turn_vel = clamp_fx(turn_vel + bn::fixed(0.24), bn::fixed(-2.2), bn::fixed(2.2));
            else { turn_vel = turn_vel * bn::fixed(0.84); if(abs_fx(turn_vel) < bn::fixed(0.05)) turn_vel = 0; }

            yaw_fx += turn_vel;
            if(yaw_fx < 0) yaw_fx += 256;
            else if(yaw_fx >= 256) yaw_fx -= 256;
            prog.sea_yaw = yaw_fx.integer() & 255;

            bn::fixed max_spd = bn::keypad::b_held() ? bn::fixed(7.2) : bn::fixed(3.8);
            if(bn::keypad::up_held()) speed = clamp_fx(speed + bn::fixed(0.25), bn::fixed(-1.6), max_spd);
            else if(bn::keypad::down_held()) speed = clamp_fx(speed - bn::fixed(0.22), bn::fixed(-1.6), max_spd);
            else { speed = speed * bn::fixed(0.90); if(abs_fx(speed) < bn::fixed(0.06)) speed = 0; }

            int fwd_x = lut_sin(prog.sea_yaw);
            int fwd_z = -lut_cos(prog.sea_yaw);
            int right_x = lut_cos(prog.sea_yaw);
            int right_z = lut_sin(prog.sea_yaw);

            bn::fixed next_x = prog.sea_x + (speed * fwd_x) / 256;
            bn::fixed next_z = clamp_fx(prog.sea_z + (speed * fwd_z) / 256, bn::fixed(WORLD_Z_MIN), bn::fixed(WORLD_Z_MAX));
            if(next_x < 0) next_x += WORLD_W;
            else if(next_x >= WORLD_W) next_x -= WORLD_W;

            if(!is_red_line(next_x.integer()))
            {
                prog.sea_x = next_x;
                prog.sea_z = next_z;
            }
            else
            {
                speed = bn::fixed(-0.3);
                prog.sea_z = next_z;
            }

            int px_i = prog.sea_x.integer();
            int pz_i = prog.sea_z.integer();

            wave_scroll += (speed > bn::fixed(0.2)) ? speed * bn::fixed(0.65) : bn::fixed(0.22);
            int cur_wave_phase = (wave_scroll / 3).integer();
            if(cur_wave_phase != last_wave_phase)
            {
                last_wave_phase = cur_wave_phase;
                animate_sea_ocean_palette(sky_pal, cur_wave_phase);
            }

            bn::fixed sway_target = clamp_fx(turn_vel * bn::fixed(8.2), bn::fixed(-18), bn::fixed(18));
            boat_sway += (sway_target - boat_sway) / 5;
            sky.set_x(-yaw_fx);
            ocean_bg.set_position(-(yaw_fx * 2) - (boat_sway / 2), bn::fixed((wave_scroll * bn::fixed(0.75)).integer() & 7));

            int bob = (tick / 12) % 2;
            boat.set_position(boat_sway, 30 + bob);
            set_tilt(boat, clamp_fx(-turn_vel * bn::fixed(5.5), bn::fixed(-12), bn::fixed(12)));
            stern_wake.set_visible(speed > bn::fixed(0.25));
            stern_wake.set_position(boat_sway, 54 + (tick % 3));

            int best_idx = -1, best_depth = 9999, best_sx = 0, dock_idx = -1, dock_dist = 9999;
            for(int i = 0; i < ISLAND_COUNT; ++i)
            {
                int dx = wrap_dx(px_i, WORLD_ISLANDS[i].x);
                int dz = WORLD_ISLANDS[i].z - pz_i;
                if(dx > 880 || dx < -880 || dz > 880 || dz < -880) continue;
                int dist = isqrt_i(dx * dx + dz * dz);
                int depth = (dx * fwd_x + dz * fwd_z) >> 8;
                int lat = (dx * right_x + dz * right_z) >> 8;
                int abs_lat = (lat < 0) ? -lat : lat;
                if(dist < 160 && depth > 30 && abs_lat <= depth + 40 && dist < dock_dist)
                {
                    dock_dist = dist;
                    dock_idx = i;
                }
                if(depth > 24 && depth < 820 && depth < best_depth)
                {
                    int sx = (lat * 140) / (depth + 36);
                    if(sx >= -144 && sx <= 144) { best_depth = depth; best_idx = i; best_sx = sx; }
                }
            }

            pano0_l.set_visible(false);
            pano0_r.set_visible(false);
            if(best_idx >= 0)
            {
                bn::fixed t = clamp_fx(bn::fixed(820 - best_depth) / 740, bn::fixed(0), bn::fixed(1));
                bn::fixed sc = bn::fixed(0.30) + t * t * bn::fixed(0.95);
                bn::fixed sy = (bn::fixed(2) + t * t * 18) - bn::fixed(29) * sc;
                bn::fixed half_w = bn::fixed(31.0) * sc;
                load_sea_pano(best_idx, pano0_l, pano0_r, pano0_loaded);
                pano0_l.set_visible(true); pano0_l.set_position(bn::fixed(best_sx) - half_w, sy); pano0_l.set_scale(sc, sc);
                pano0_r.set_visible(true); pano0_r.set_position(bn::fixed(best_sx) + half_w, sy); pano0_r.set_scale(sc, sc);
            }

            if(dock_idx >= 0 && bn::keypad::a_pressed())
            {
                const IslandNode& isl = WORLD_ISLANDS[dock_idx];
                if(isl.town_id == 20)
                {
                    set_sea_hud("DOCKING AT SABAODY!", "Entering Sabaody Groves...");
                    wait_frames(20);
                    fade_out(6);
                    return GameState::SABAODY_EXPLORE;
                }
            }

            if((tick % 12) == 0 || dock_idx != last_dock_idx)
            {
                last_dock_idx = dock_idx;
                char top_l[48];
                int p = append_str(top_l, 0, get_sea_region_name(px_i, pz_i));
                p = append_str(top_l, p, " ");
                append_str(top_l, p, compass_dir_str(prog.sea_yaw));

                char bot_l[48];
                if(dock_idx >= 0)
                {
                    int bp = append_str(bot_l, 0, "A:DOCK ");
                    append_str(bot_l, bp, WORLD_ISLANDS[dock_idx].name);
                }
                else append_str(bot_l, 0, "SEL:Map UP:Sail B:Boost");
                set_sea_hud(top_l, bot_l);
            }
        }
    }
}

int main()
{
    bn::core::init();
    bn::sprite_text_generator text_gen(common::variable_8x16_sprite_font);

    SaveSlot sv;
    load_game_sram(sv);

    WorldProgress prog{};
    prog.alvida_cleared = (sv.alvida_cleared != 0);
    prog.ship_tier = sv.ship_tier;
    prog.log_pose_idx = 19; // Sabaody Archipelago
    prog.sea_yaw = 160;
    prog.sea_pos_init = false;
    prog.sea_x = 15550;
    prog.sea_z = 200;

    GameState state = GameState::EAST_BLUE_SAILING;
    while(true)
    {
        switch(state)
        {
            case GameState::EAST_BLUE_SAILING:
                state = run_east_blue_sailing(text_gen, prog);
                break;
            case GameState::WORLD_SEA_CHART:
                state = run_world_sea_chart(text_gen, prog);
                break;
            case GameState::THRILLER_BARK_EXPLORE:
                state = run_east_blue_sailing(text_gen, prog);
                break;
            case GameState::SABAODY_EXPLORE:
                state = run_sabaody_explore(text_gen, prog);
                break;
            case GameState::VICTORY_SCREEN:
                state = run_east_blue_sailing(text_gen, prog);
                break;
        }
    }
}
