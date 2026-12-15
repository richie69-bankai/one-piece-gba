#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_fixed.h"
#include "bn_color.h"
#include "bn_colors.h"
#include "bn_bg_palettes.h"
#include "bn_sprite_palettes.h"
#include "bn_camera_ptr.h"
#include "bn_vector.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_text_generator.h"

#include "common_variable_8x16_sprite_font.h"
#include "world_maps.h"
#include "world_registry.h"
#include "save_data.h"

namespace
{
    enum class GameState
    {
        EAST_BLUE_SAILING,
        WORLD_SEA_CHART,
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

    void update_camera_1536(bn::camera_ptr& cam, bn::fixed& cx, bn::fixed& cy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed goal_x = clamp_fx(tx, bn::fixed(SABAODY_CAM_MIN_X), bn::fixed(SABAODY_CAM_MAX_X));
        bn::fixed goal_y = clamp_fx(ty, bn::fixed(SABAODY_CAM_MIN_Y), bn::fixed(SABAODY_CAM_MAX_Y));
        cx += (goal_x - cx) / 7;
        cy += (goal_y - cy) / 7;
        cam.set_position(cx, cy);
    }

    GameState run_sabaody_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::fixed lx = bn::fixed(SABAODY_SPAWN_WX);
        bn::fixed ly = bn::fixed(SABAODY_SPAWN_WY);
        bn::fixed cx = clamp_fx(lx, bn::fixed(SABAODY_CAM_MIN_X), bn::fixed(SABAODY_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(SABAODY_CAM_MIN_Y), bn::fixed(SABAODY_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::vector<bn::sprite_ptr, 64> hud;
        int tick = 0;

        auto draw_hud = [&]() {
            int wx = lx.integer();
            int wy = ly.integer();
            bool walkable = map_box_walkable_1536(COLL_SABAODY_1536, wx, wy + 10, 5, 4);

            char top_l[48];
            int p = append_str(top_l, 0, walkable ? "SABAODY GROVE [PATH] " : "SABAODY GROVE [EDGE] ");
            p = append_int(top_l, p, wx);
            p = append_str(top_l, p, ",");
            append_int(top_l, p, wy);

            char bot_l[48];
            append_str(bot_l, 0, "D-PAD:Move  A:Dock  B/SEL:Sea");

            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -64, top_l, hud);
            text_gen.generate(0, 64, bot_l, hud);
        };

        draw_hud();
        while(true)
        {
            bn::core::update();
            ++tick;

            int phase = (tick >> 4) & 3;
            bn::color bg_col = (phase == 0) ? bn::color(4, 16, 10)
                            : (phase == 1) ? bn::color(5, 18, 12)
                            : (phase == 2) ? bn::color(6, 17, 11)
                                           : bn::color(4, 15, 10);
            bn::bg_palettes::set_transparent_color(bg_col);

            bn::fixed dx = 0, dy = 0;
            bool moved = false;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); moved = true; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); moved = true; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); moved = true; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); moved = true; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = lx + dx;
                if(map_box_walkable_1536(COLL_SABAODY_1536, nx.integer(), (ly + 10).integer(), 5, 4)) lx = nx;
                bn::fixed ny = ly + dy;
                if(map_box_walkable_1536(COLL_SABAODY_1536, lx.integer(), (ny + 10).integer(), 5, 4)) ly = ny;
            }
            update_camera_1536(cam, cx, cy, lx, ly);

            if(moved && (tick % 6) == 0) draw_hud();

            if(bn::keypad::a_pressed() || bn::keypad::b_pressed() || bn::keypad::select_pressed())
            {
                set_sea_spawn_near_island(prog, 19, 130, 192);
                return GameState::EAST_BLUE_SAILING;
            }
        }
    }

    GameState run_world_sea_chart(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::color(2, 7, 18));
        int sel = prog.log_pose_idx;
        if(sel < 0 || sel >= ISLAND_COUNT) sel = 0;

        bn::vector<bn::sprite_ptr, 64> hud;
        auto update_chart_hud = [&]() {
            const IslandNode& isl = WORLD_ISLANDS[sel];
            char top_l[48];
            int p = append_str(top_l, 0, isl.name);
            p = append_str(top_l, p, " [");
            p = append_str(top_l, p, isl.region);
            append_str(top_l, p, "]");

            char mid_l[48];
            int mp = append_str(mid_l, 0, isl.arc);
            mp = append_str(mid_l, mp, "  X:");
            append_int(mid_l, mp, isl.x);

            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -64, top_l, hud);
            text_gen.generate(0, 0, mid_l, hud);
            text_gen.generate(0, 64, "L/R:Island A:Pose R:Sail B:Back", hud);
        };

        update_chart_hud();
        while(true)
        {
            bn::core::update();
            if(bn::keypad::right_pressed()) { sel = (sel + 1) % ISLAND_COUNT; update_chart_hud(); }
            else if(bn::keypad::left_pressed()) { sel = (sel + ISLAND_COUNT - 1) % ISLAND_COUNT; update_chart_hud(); }
            if(bn::keypad::a_pressed()) { prog.log_pose_idx = sel; return GameState::EAST_BLUE_SAILING; }
            if(bn::keypad::r_pressed()) { prog.log_pose_idx = sel; set_sea_spawn_near_island(prog, sel, 120, 160); return GameState::EAST_BLUE_SAILING; }
            if(bn::keypad::b_pressed() || bn::keypad::select_pressed()) { return GameState::EAST_BLUE_SAILING; }
        }
    }

    GameState run_east_blue_sailing(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        // Default spawn near Sabaody Archipelago (index 19) so docking is immediately reachable
        if(!prog.sea_pos_init) set_sea_spawn_near_island(prog, 19, 120, 160);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_sea_hud = [&](const char* top, const char* mid, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -64, top, hud);
            text_gen.generate(0, 0, mid, hud);
            text_gen.generate(0, 64, bot, hud);
        };

        bn::fixed speed = 0, turn_vel = 0, yaw_fx = prog.sea_yaw;
        int tick = 0, last_dock_idx = -2, last_near_idx = -2;

        while(true)
        {
            bn::core::update();
            ++tick;

            int wave = (tick >> 4) & 3;
            bn::color sea_col = (wave == 0) ? bn::color(3, 12, 24)
                            : (wave == 1) ? bn::color(4, 14, 26)
                            : (wave == 2) ? bn::color(5, 15, 27)
                                           : bn::color(3, 13, 25);
            bn::bg_palettes::set_transparent_color(sea_col);

            if(bn::keypad::select_pressed()) return GameState::WORLD_SEA_CHART;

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

            int dock_idx = -1, dock_dist = 9999, near_idx = -1, near_dist = 9999;
            for(int i = 0; i < ISLAND_COUNT; ++i)
            {
                int dx = wrap_dx(px_i, WORLD_ISLANDS[i].x);
                int dz = WORLD_ISLANDS[i].z - pz_i;
                if(dx > 900 || dx < -900 || dz > 900 || dz < -900) continue;
                int dist = isqrt_i(dx * dx + dz * dz);
                if(dist < near_dist)
                {
                    near_dist = dist;
                    near_idx = i;
                }
                int depth = (dx * fwd_x + dz * fwd_z) >> 8;
                int lat = (dx * right_x + dz * right_z) >> 8;
                int abs_lat = (lat < 0) ? -lat : lat;
                if(dist < 220 && depth > -40 && abs_lat <= depth + 90 && dist < dock_dist)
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
                    set_sea_hud("DOCKING AT SABAODY!", "Entering Sabaody Groves...", "Please wait...");
                    wait_frames(18);
                    return GameState::SABAODY_EXPLORE;
                }
            }

            if((tick % 10) == 0 || dock_idx != last_dock_idx || near_idx != last_near_idx)
            {
                last_dock_idx = dock_idx;
                last_near_idx = near_idx;

                char top_l[48];
                int p = append_str(top_l, 0, get_sea_region_name(px_i, pz_i));
                p = append_str(top_l, p, " ");
                append_str(top_l, p, compass_dir_str(prog.sea_yaw));

                char mid_l[48];
                if(near_idx >= 0)
                {
                    int mp = append_str(mid_l, 0, WORLD_ISLANDS[near_idx].name);
                    mp = append_str(mid_l, mp, " ");
                    append_int(mid_l, mp, near_dist);
                }
                else
                {
                    append_str(mid_l, 0, "OPEN SEA - SAIL TO SABAODY");
                }

                char bot_l[48];
                if(dock_idx >= 0)
                {
                    int bp = append_str(bot_l, 0, "PRESS A TO DOCK: ");
                    append_str(bot_l, bp, WORLD_ISLANDS[dock_idx].name);
                }
                else
                {
                    append_str(bot_l, 0, "SEL:Map UP:Sail L/R:Turn");
                }
                set_sea_hud(top_l, mid_l, bot_l);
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
            case GameState::SABAODY_EXPLORE:
                state = run_sabaody_explore(text_gen, prog);
                break;
        }
    }
}
