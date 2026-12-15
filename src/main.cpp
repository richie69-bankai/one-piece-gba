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
        SABAODY_EXPLORE
    };

    struct WorldProgress
    {
        int log_pose_idx;
        int sea_yaw;
        bool sea_pos_init;
        bn::fixed sea_x;
        bn::fixed sea_z;
    };

    bn::fixed clamp_fx(bn::fixed v, bn::fixed lo, bn::fixed hi) { return (v < lo) ? lo : ((v > hi) ? hi : v); }
    bn::fixed abs_fx(bn::fixed v) { return (v < 0) ? -v : v; }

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

    void update_camera_1536(bn::camera_ptr& cam, bn::fixed& cx, bn::fixed& cy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed goal_x = clamp_fx(tx, bn::fixed(SABAODY_CAM_MIN_X), bn::fixed(SABAODY_CAM_MAX_X));
        bn::fixed goal_y = clamp_fx(ty, bn::fixed(SABAODY_CAM_MIN_Y), bn::fixed(SABAODY_CAM_MAX_Y));
        cx += (goal_x - cx) / 7;
        cy += (goal_y - cy) / 7;
        cam.set_position(cx, cy);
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

        bn::regular_bg_ptr sea_bg = bn::regular_bg_items::bg_tps_ocean.create_bg(0, 0);
        sea_bg.set_camera(cam);
        sea_bg.set_priority(2);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto draw_hud = [&](const char* top_l, const char* bot_l) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top_l, hud);
            text_gen.generate(0, 68, bot_l, hud);
        };

        int tick = 0;
        draw_hud("SABAODY GROVES (COLLISION ON)", "A:Sail to Sea  B/SEL:Return");
        fade_in(6);

        while(true)
        {
            bn::core::update();
            ++tick;
            sea_bg.set_position(bn::fixed((tick >> 2) & 7), bn::fixed((tick >> 3) & 7));

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) dx = bn::fixed(-1.8);
            else if(bn::keypad::right_held()) dx = bn::fixed(1.8);
            if(bn::keypad::up_held()) dy = bn::fixed(-1.8);
            else if(bn::keypad::down_held()) dy = bn::fixed(1.8);

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = lx + dx;
                if(map_box_walkable_1536(COLL_SABAODY_1536, nx.integer(), (ly + 10).integer(), 5, 4)) lx = nx;
                bn::fixed ny = ly + dy;
                if(map_box_walkable_1536(COLL_SABAODY_1536, lx.integer(), (ny + 10).integer(), 5, 4)) ly = ny;
            }
            update_camera_1536(cam, cx, cy, lx, ly);

            if(bn::keypad::a_pressed() || bn::keypad::b_pressed() || bn::keypad::select_pressed())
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
        map_bg.set_priority(2);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
        ui_bg.set_priority(0);

        int sel = prog.log_pose_idx;
        if(sel < 0 || sel >= ISLAND_COUNT) sel = 0;

        bn::vector<bn::sprite_ptr, 64> hud;
        auto update_chart_hud = [&]() {
            const IslandNode& isl = WORLD_ISLANDS[sel];
            char top_l[48];
            int p = append_str(top_l, 0, isl.name);
            p = append_str(top_l, p, " (");
            append_str(top_l, p, isl.region);
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top_l, hud);
            text_gen.generate(0, 68, "L/R:Select A:Pose R:Sail B:Back", hud);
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
        if(!prog.sea_pos_init) set_sea_spawn_near_island(prog, 18, 165, 160);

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

            int dock_idx = -1, dock_dist = 9999;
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
    prog.log_pose_idx = 19;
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
        }
    }
}
