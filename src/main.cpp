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

#include "bn_sprite_items_luffy_walk.h"
#include "bn_sprite_items_luffy_combat_side.h"
#include "bn_sprite_items_luffy_combat_ud.h"
#include "bn_sprite_items_morgan_boss.h"
#include "bn_sprite_items_npc_makino.h"
#include "bn_sprite_items_npc_woop.h"
#include "bn_sprite_items_npc_dadan.h"
#include "bn_sprite_items_port_luffy.h"
#include "bn_sprite_items_port_makino.h"
#include "bn_sprite_items_port_woop.h"
#include "bn_sprite_items_port_dadan.h"
#include "bn_sprite_items_boat_props.h"
#include "bn_sprite_items_boat_battle.h"
#include "bn_sprite_items_boat_tps.h"
#include "bn_sprite_items_sea_king_tl.h"
#include "bn_sprite_items_sea_king_tr.h"
#include "bn_sprite_items_sea_king_bl.h"
#include "bn_sprite_items_sea_king_br.h"
#include "bn_sprite_items_ui_fx.h"
#include "bn_sprite_items_port_landmarks.h"

#include "bn_regular_bg_items_bg_foosha.h"
#include "bn_regular_bg_items_bg_shells_town.h"
#include "bn_regular_bg_items_bg_shells.h"
#include "bn_regular_bg_items_bg_sailing_sky.h"
#include "bn_regular_bg_items_bg_sailing_sea.h"
#include "bn_regular_bg_items_bg_ui_dialog.h"
#include "bn_regular_bg_items_bg_ui_bars.h"
#include "bn_regular_bg_items_bg_ui_boss.h"
#include "bn_regular_bg_items_bg_ui_victory.h"
#include "bn_regular_bg_items_bg_world_map.h"

namespace
{
    enum class GameState
    {
        FOOSHA_VILLAGE,
        SEA_KING_MINIGAME,
        EAST_BLUE_SAILING,
        WORLD_SEA_CHART,
        SHELLS_TOWN_EXPLORE,
        SHELLS_TOWN_MORGAN,
        VICTORY_SCREEN
    };

    enum class Facing
    {
        DOWN = 0,
        UP = 1,
        RIGHT = 2,
        LEFT = 3
    };

    struct DialogLine
    {
        int portrait_id; // 0=Luffy, 1=Makino, 2=Woop Slap, 3=Dadan, -1=None
        const char* speaker;
        const char* text;
    };

    struct FightStats
    {
        int hp_left;
        int parries;
        int seconds;
    };

    struct WorldProgress
    {
        bool sea_king_cleared;
        bool morgan_cleared;
        bool spawn_sea_at_shells;
        bn::fixed sea_x;
        bn::fixed sea_z;
        int sea_yaw;       // 0..255 (0=N, 64=E, 128=S, 192=W)
        int log_pose_idx;  // Target island index in WORLD_ISLANDS
        bool sea_pos_init;
    };

    constexpr int WALK_SEQ[4] = {1, 2, 3, 2};
    constexpr int TICKS_PER_WALK_FRAME = 7;

    // ui_fx frame indices (0..31)
    constexpr int UI_HP_LUFFY_BASE = 0;   // 0..4
    constexpr int UI_HP_BOSS_BASE = 5;    // 5..9
    constexpr int UI_POISE_BASE = 10;     // 10..14
    constexpr int UI_ARM_H = 15;
    constexpr int UI_ARM_V = 16;
    constexpr int UI_FIST_H = 17;
    constexpr int UI_FIST_V = 18;
    constexpr int UI_CRACK = 19;
    constexpr int UI_DANGER = 20;
    constexpr int UI_MEAT = 21;
    constexpr int UI_HIT_STAR = 22;
    constexpr int UI_PARRY_RING = 23;
    constexpr int UI_STAR_BADGE = 24;
    constexpr int UI_ALERT = 25;
    constexpr int UI_GROUND_SHADOW = 26;
    constexpr int UI_DUST_SM = 27;
    constexpr int UI_DUST_LG = 28;
    constexpr int UI_WAVE_CREST = 29;
    constexpr int UI_STERN_WAKE = 30;
    constexpr int UI_SEA_ROCK = 31;
    constexpr int UI_MAP_CURSOR = 32;
    constexpr int UI_PIN_GOLD = 33;
    constexpr int UI_PIN_CYAN = 34;
    constexpr int UI_PIN_RED = 35;

    bn::fixed clamp_fx(bn::fixed v, bn::fixed lo, bn::fixed hi) { return (v < lo) ? lo : ((v > hi) ? hi : v); }
    bn::fixed abs_fx(bn::fixed v) { return (v < 0) ? -v : v; }
    int min_i(int a, int b) { return (a < b) ? a : b; }
    int max_i(int a, int b) { return (a > b) ? a : b; }

    void wait_frames(int n)
    {
        for(int i = 0; i < n; ++i) bn::core::update();
    }

    // Smooth GBA hardware fade-out / fade-in (eliminates blue screen flashes between scenes!)
    void fade_out(int steps = 10)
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

    void fade_in(int steps = 10)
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

    bool debug_skip_pressed()
    {
        return bn::keypad::select_held() && bn::keypad::start_pressed();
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

    void set_portrait(bn::sprite_ptr& spr, int id)
    {
        if(id < 0) { spr.set_visible(false); return; }
        spr.set_visible(true);
        if(id == 0) spr.set_item(bn::sprite_items::port_luffy, 0);
        else if(id == 1) spr.set_item(bn::sprite_items::port_makino, 0);
        else if(id == 2) spr.set_item(bn::sprite_items::port_woop, 0);
        else spr.set_item(bn::sprite_items::port_dadan, 0);
    }

    void update_camera_512(bn::camera_ptr& cam, bn::fixed& cx, bn::fixed& cy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed goal_x = clamp_fx(tx, bn::fixed(-136), bn::fixed(136));
        bn::fixed goal_y = clamp_fx(ty, bn::fixed(-176), bn::fixed(176));
        cx += (goal_x - cx) / 7;
        cy += (goal_y - cy) / 7;
        cam.set_position(cx, cy);
    }

    template <int N>
    void update_bar(bn::vector<bn::sprite_ptr, N>& segs, int val, int max_val, int base_frame)
    {
        int count = segs.size();
        int total_steps = count * 4;
        int filled = 0;
        if(max_val > 0 && val > 0)
        {
            filled = (val * total_steps + max_val - 1) / max_val;
            if(filled > total_steps) filled = total_steps;
        }
        for(int i = 0; i < count; ++i)
        {
            int seg_fill = filled - (i * 4);
            if(seg_fill < 0) seg_fill = 0;
            if(seg_fill > 4) seg_fill = 4;
            segs[i].set_item(bn::sprite_items::ui_fx, base_frame + seg_fill);
        }
    }

    bool npc_blocked(bn::fixed x, bn::fixed y, const int* nx, const int* ny, int count)
    {
        for(int i = 0; i < count; ++i)
        {
            bn::fixed dx = x - nx[i];
            bn::fixed dy = y - ny[i];
            if((dx * dx + dy * dy) < bn::fixed(240)) return true;
        }
        return false;
    }


    // Colossal 128x128 Anime-Scale Sea King assembled from 4 seamless 64x64 GBA sprites!
    struct GiantSeaKing
    {
        bn::sprite_ptr tl;
        bn::sprite_ptr tr;
        bn::sprite_ptr bl;
        bn::sprite_ptr br;
        bn::fixed cx;
        bn::fixed cy;

        GiantSeaKing(bn::fixed start_x, bn::fixed start_y) :
            tl(bn::sprite_items::sea_king_tl.create_sprite(start_x - 32, start_y - 32, 0)),
            tr(bn::sprite_items::sea_king_tr.create_sprite(start_x + 32, start_y - 32, 0)),
            bl(bn::sprite_items::sea_king_bl.create_sprite(start_x - 32, start_y + 32, 0)),
            br(bn::sprite_items::sea_king_br.create_sprite(start_x + 32, start_y + 32, 0)),
            cx(start_x),
            cy(start_y)
        {
            tl.set_bg_priority(2); tr.set_bg_priority(2);
            bl.set_bg_priority(2); br.set_bg_priority(2);
            set_z_order(-12);
        }

        void set_frame(int frame)
        {
            tl.set_item(bn::sprite_items::sea_king_tl, frame);
            tr.set_item(bn::sprite_items::sea_king_tr, frame);
            bl.set_item(bn::sprite_items::sea_king_bl, frame);
            br.set_item(bn::sprite_items::sea_king_br, frame);
        }

        void set_position(bn::fixed x, bn::fixed y)
        {
            cx = x; cy = y;
            tl.set_position(x - 32, y - 32);
            tr.set_position(x + 32, y - 32);
            bl.set_position(x - 32, y + 32);
            br.set_position(x + 32, y + 32);
        }

        void set_x(bn::fixed x) { set_position(x, cy); }
        bn::fixed x() const { return cx; }
        bn::fixed y() const { return cy; }

        void set_z_order(int z)
        {
            tl.set_z_order(z); tr.set_z_order(z);
            bl.set_z_order(z); br.set_z_order(z);
        }

        void set_fade(bn::color color, bn::fixed intensity)
        {
            bn::sprite_palette_ptr p_tl = tl.palette();
            bn::sprite_palette_ptr p_tr = tr.palette();
            bn::sprite_palette_ptr p_bl = bl.palette();
            bn::sprite_palette_ptr p_br = br.palette();
            p_tl.set_fade(color, intensity);
            p_tr.set_fade(color, intensity);
            p_bl.set_fade(color, intensity);
            p_br.set_fade(color, intensity);
        }
    };

    // =========================================================================
    // ACT 1: ISOMETRIC 2.5D FOOSHA VILLAGE & HARBOR PORT
    // =========================================================================
    GameState run_foosha_village(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -16, ly = -88;
        bn::fixed cx = clamp_fx(lx, bn::fixed(-136), bn::fixed(136));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-176), bn::fixed(176));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_foosha.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false); // Hidden during free roam -> pops up only when talking!

        const int npc_x[3] = {48, -32, 0};
        const int npc_y[3] = {-88, -112, -48};

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 0);
        bn::sprite_ptr makino = bn::sprite_items::npc_makino.create_sprite(npc_x[0], npc_y[0], 0);
        bn::sprite_ptr woop = bn::sprite_items::npc_woop.create_sprite(npc_x[1], npc_y[1], 0);
        bn::sprite_ptr dadan = bn::sprite_items::npc_dadan.create_sprite(npc_x[2], npc_y[2], 0);
        // Full-size 64x64 boat moored cleanly next to the SW pier tip!
        bn::sprite_ptr boat = bn::sprite_items::boat_battle.create_sprite(-204, 20, 0);

        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr mak_sh = bn::sprite_items::ui_fx.create_sprite(npc_x[0], npc_y[0] + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr woop_sh = bn::sprite_items::ui_fx.create_sprite(npc_x[1], npc_y[1] + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr dad_sh = bn::sprite_items::ui_fx.create_sprite(npc_x[2], npc_y[2] + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);

        bn::sprite_ptr* world_sprs[10] = {&luffy, &makino, &woop, &dadan, &boat, &luffy_sh, &mak_sh, &woop_sh, &dad_sh, &dust};
        for(int i = 0; i < 10; ++i)
        {
            world_sprs[i]->set_camera(cam);
            world_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);

        bn::vector<bn::sprite_ptr, 3> markers;
        for(int i = 0; i < 3; ++i)
        {
            bn::sprite_ptr m = bn::sprite_items::ui_fx.create_sprite(npc_x[i], npc_y[i] - 24, UI_ALERT);
            m.set_camera(cam);
            m.set_bg_priority(1);
            m.set_z_order(-350);
            markers.push_back(m);
        }

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false);
        portrait.set_bg_priority(0);
        portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;

        const DialogLine dlg_makino[2] = {
            {1, "MAKINO:", "Be careful out at sea, Luffy!"},
            {0, "LUFFY:", "Shishishi! Don't worry Makino!"}
        };
        const DialogLine dlg_woop[2] = {
            {2, "WOOP SLAP:", "A pirate? Don't get killed!"},
            {0, "LUFFY:", "I'll be King of the Pirates!"}
        };
        const DialogLine dlg_dadan[2] = {
            {3, "DADAN:", "Sniff... Just set sail, brat!"},
            {0, "LUFFY:", "Thanks Dadan! See ya!"}
        };

        bool met[3] = {false, false, false};
        int active_npc = -1;
        int talk_step = 0;
        int talk_cooldown = 0;
        Facing dir = Facing::DOWN;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0;

        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true);
            hud.clear();
            text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud);
            text_gen.generate(tx, 64, l2, hud);
        };

        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        auto update_objective = [&]() {
            // Keep screen clean during isometric exploration (no permanent square dialogue box!)
            hide_hud();
        };
        update_objective();
        fade_in();

        while(true)
        {
            bn::core::update();
            ++tick;
            if(talk_cooldown > 0) --talk_cooldown;

            boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
            boat.set_y(20 + ((tick / 18) % 2));
            set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3));

            // Calm natural idle, expressive animation ONLY while talking!
            makino.set_item(bn::sprite_items::npc_makino, (active_npc == 0) ? (1 + ((tick / 14) % 2)) : 0);
            woop.set_item(bn::sprite_items::npc_woop, (active_npc == 1) ? 1 : 0);
            dadan.set_item(bn::sprite_items::npc_dadan, (active_npc == 2) ? (2 + ((tick / 14) % 2)) : 0);

            apply_breath(makino, tick, 0);
            apply_breath(woop, tick, 14);
            apply_breath(dadan, tick, 28);

            makino.set_y(npc_y[0] - ((active_npc == 0 && ((tick / 8) % 2 == 0)) ? 2 : 0));
            woop.set_y(npc_y[1] - ((active_npc == 1 && ((tick / 8) % 2 == 0)) ? 2 : 0));
            dadan.set_y(npc_y[2] - ((active_npc == 2 && ((tick / 8) % 2 == 0)) ? 2 : 0));

            for(int i = 0; i < 3; ++i)
            {
                markers[i].set_visible(!met[i]);
                markers[i].set_y(npc_y[i] - 24 + ((tick / 10) % 3));
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            makino.set_z_order(-(npc_y[0] + 14));
            mak_sh.set_z_order(-(npc_y[0] + 10));
            woop.set_z_order(-(npc_y[1] + 14));
            woop_sh.set_z_order(-(npc_y[1] + 10));
            dadan.set_z_order(-(npc_y[2] + 14));
            dad_sh.set_z_order(-(npc_y[2] + 10));
            luffy.set_z_order(-(ly.integer() + 14));
            luffy_sh.set_position(lx, ly + 13);
            luffy_sh.set_z_order(-(ly.integer() + 10));

            bn::fixed look_x = (dir == Facing::RIGHT) ? 14 : (dir == Facing::LEFT ? -14 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 22 : (dir == Facing::UP ? 4 : 14);
            update_camera_512(cam, cx, cy, lx + look_x, ly + look_y);

            if(debug_skip_pressed())
            {
                fade_out();
                return prog.sea_king_cleared ? GameState::EAST_BLUE_SAILING : GameState::SEA_KING_MINIGAME;
            }

            if(active_npc >= 0)
            {
                apply_breath(luffy, tick, 7);
                if(talk_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    ++talk_step;
                    talk_cooldown = 14; // Prevents double-triggering NPC on closing tap!
                    if(talk_step >= 2)
                    {
                        met[active_npc] = true;
                        active_npc = -1;
                        portrait.set_visible(false);
                        update_objective();
                    }
                    else
                    {
                        const DialogLine& line = (active_npc == 0) ? dlg_makino[1] :
                                                 (active_npc == 1 ? dlg_woop[1] : dlg_dadan[1]);
                        set_portrait(portrait, line.portrait_id);
                        show_hud(line.speaker, line.text, true);
                    }
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.6); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.6); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.4); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.4); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = lx + dx;
                if(map_box_walkable(COLL_FOOSHA, nx.integer(), (ly + 10).integer(), 5, 4) &&
                   !npc_blocked(nx, ly, npc_x, npc_y, 3))
                {
                    lx = nx;
                }
                bn::fixed ny = ly + dy;
                if(map_box_walkable(COLL_FOOSHA, lx.integer(), (ny + 10).integer(), 5, 4) &&
                   !npc_blocked(lx, ny, npc_x, npc_y, 3))
                {
                    ly = ny;
                }
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(lx - dx * 3, ly + 12);
                        dust.set_z_order(-(ly.integer() + 8));
                        dust_t = 9;
                    }
                }
                set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04));
            }
            else
            {
                walk_t = 0; walk_s = 0;
                set_luffy_walk(luffy, dir, 0);
                apply_breath(luffy, tick, 7);
            }
            luffy.set_position(lx, ly);

            if(talk_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 3; ++i)
                {
                    if(abs_fx(lx - npc_x[i]) < 36 && abs_fx(ly - npc_y[i]) < 36)
                    {
                        active_npc = i;
                        talk_step = 0;
                        talk_cooldown = 14;
                        const DialogLine& line = (i == 0) ? dlg_makino[0] : (i == 1 ? dlg_woop[0] : dlg_dadan[0]);
                        set_portrait(portrait, line.portrait_id);
                        show_hud(line.speaker, line.text, true);
                        break;
                    }
                }
            }

            // Walk all the way to the SW pier tip to hop into the moored 64x64 boat!
            if(lx <= -160 && ly >= -6)
            {
                set_portrait(portrait, 0);
                show_hud("LUFFY:", "I'm setting sail! East Blue!", true);
                luffy_sh.set_visible(false);
                luffy.set_scale(1, 1);
                luffy.set_z_order(-30);
                boat.set_z_order(-45);
                for(int i = 0; i < 42; ++i)
                {
                    bn::core::update();
                    boat.set_position(boat.x() - bn::fixed(1.1), boat.y() + bn::fixed(0.45));
                    luffy.set_position(boat.x(), boat.y() - 6);
                    update_camera_512(cam, cx, cy, boat.x(), boat.y());
                }
                prog.spawn_sea_at_shells = false;
                set_sea_spawn_near_island(prog, 0, 72, 76); // Spawn off Foosha SW coast heading ESE!
                fade_out();
                return prog.sea_king_cleared ? GameState::EAST_BLUE_SAILING : GameState::SEA_KING_MINIGAME;
            }
        }
    }

    // =========================================================================
    // ACT 2: LORD OF THE COAST MINIGAME (COLOSSAL 128x128 ANIME-SCALE SEA KING!)
    // =========================================================================
    GameState run_sea_king_minigame(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
        sky.set_priority(3);
        bn::regular_bg_ptr sea = bn::regular_bg_items::bg_sailing_sea.create_bg(0, 0);
        sea.set_priority(2);
        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
        ui_bg.set_priority(0);

        // Luffy in his dinghy lower-left so the colossal 128x128 Sea King towers over him!
        bn::sprite_ptr boat = bn::sprite_items::boat_battle.create_sprite(-70, 26, 0);
        boat.set_bg_priority(2);
        boat.set_scale(bn::fixed(0.85), bn::fixed(0.85));
        boat.set_z_order(-15);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-72, 20, 8);
        luffy.set_bg_priority(2);
        luffy.set_z_order(-10);
        bn::sprite_ptr wake = bn::sprite_items::ui_fx.create_sprite(-102, 40, UI_WAVE_CREST);
        wake.set_bg_priority(2);
        wake.set_z_order(-8);

        // COLOSSAL 128x128 Lord of the Coast (4 seamless 64x64 quadrants!)
        GiantSeaKing sea_king(46, -2);

        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, -16, UI_ALERT);
        vfx.set_visible(false);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-100);

        bn::vector<bn::sprite_ptr, 6> arm_segs;
        for(int i = 0; i < 6; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_ARM_H);
            s.set_visible(false);
            s.set_bg_priority(2);
            s.set_z_order(-50);
            arm_segs.push_back(s);
        }
        bn::sprite_ptr fist = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_FIST_H);
        fist.set_visible(false);
        fist.set_bg_priority(2);
        fist.set_z_order(-60);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto banner = [&](const char* top, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top, hud);
            text_gen.generate(0, 68, bot, hud);
        };

        banner("LORD OF THE COAST!", "ONLY [L] PARRY ON BOAT!");
        fade_in();

        // Dramatic Colossal Rise from the Deep!
        for(int i = 0; i < 56; ++i)
        {
            bn::core::update();
            sea.set_x(sea.x() - bn::fixed(0.45));
            sea_king.set_frame((i / 14) % 4);
            sea_king.set_position(46, 22 - (i * 24) / 56);
            boat.set_item(bn::sprite_items::boat_battle, (i / 14) % 4);
            int bob = (i / 14) % 2;
            boat.set_y(26 + bob);
            luffy.set_y(20 + bob);
            set_tilt(boat, (bob == 0) ? bn::fixed(3) : bn::fixed(-3));
        }

        int tick = 0, parries = 0, state = 0, timer = 64, atk_type = 0, guard_t = 0, shake = 0;
        int target = 3 + (bn::core::current_cpu_usage().data() & 1);
        bn::fixed sea_x = 0;

        auto show_parries = [&]() {
            char line[48];
            int p = append_str(line, 0, "PARRIES: ");
            p = append_int(line, p, parries);
            p = append_str(line, p, " / ");
            append_int(line, p, target);
            banner(line, "Press [L] when ! flashes");
        };
        show_parries();

        while(true)
        {
            bn::core::update();
            ++tick;
            if(debug_skip_pressed()) { prog.sea_king_cleared = true; fade_out(); return GameState::EAST_BLUE_SAILING; }

            sea_x -= bn::fixed(0.45);
            sky.set_x(sea_x / 4);
            int bob = (tick / 14) % 2;
            boat.set_item(bn::sprite_items::boat_battle, (tick / 14) % 4);
            boat.set_y(26 + bob);
            set_tilt(boat, (bob == 0) ? bn::fixed(4) : bn::fixed(-4));
            wake.set_position(-102, 40 + bob);

            if(shake > 0) { --shake; sea.set_x(sea_x + ((shake & 1) ? 3 : -3)); }
            else sea.set_x(sea_x);

            if(guard_t > 0)
            {
                --guard_t;
                luffy.set_item(bn::sprite_items::luffy_combat_side, 11);
                luffy.set_scale(bn::fixed(1.06), bn::fixed(0.95));
            }
            else if(state != 4)
            {
                luffy.set_item(bn::sprite_items::luffy_walk, 8);
                apply_breath(luffy, tick, 0);
            }
            luffy.set_position(-72, 20 + bob);

            if(bn::keypad::l_pressed() && state < 3) guard_t = 14;

            if(state == 0)
            {
                int sk_bob = (tick / 18) % 3;
                sea_king.set_position(46, -2 + sk_bob);
                sea_king.set_frame(1 + ((tick / 16) % 3));
                vfx.set_visible(false);
                if(--timer <= 0)
                {
                    state = 1; atk_type = tick & 1; timer = 36;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_ALERT);
                    vfx.set_position(14, -42);
                    banner("GIANT SEA KING ATTACK!", "READY [L] PARRY!");
                }
            }
            else if(state == 1)
            {
                int row = (atk_type == 0) ? 4 : 8;
                sea_king.set_frame(row + ((36 - timer) / 18));
                sea_king.set_position(52, -4); // Pulls back massively before lunging!
                if(--timer <= 0) { state = 2; timer = 24; vfx.set_visible(false); }
            }
            else if(state == 2)
            {
                int row = (atk_type == 0) ? 4 : 8;
                sea_king.set_frame(row + 2);
                sea_king.set_x(sea_king.x() - bn::fixed(3.5));
                --timer;

                if(guard_t > 0 && sea_king.x() < 26)
                {
                    ++parries; shake = 12;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_RING);
                    vfx.set_position(-34, 16);
                    sea_king.set_frame(row + 3);
                    sea_king.set_position(50, -2);

                    if(parries >= target)
                    {
                        state = 3;
                        vfx.set_item(bn::sprite_items::boat_props, 15);
                        vfx.set_position(-10, -26);
                        banner("NOW! IT'S STUNNED!", "PRESS [B] GOMU PISTOL!");
                    }
                    else
                    {
                        state = 0; timer = 52 + (tick % 32);
                        show_parries();
                    }
                    wait_frames(10);
                }
                else if(timer <= 0 || sea_king.x() <= -24)
                {
                    shake = 18;
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 12);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 13);
                    vfx.set_position(-42, 26);
                    sea_king.set_position(46, -2);
                    state = 0; timer = 70;
                    banner("MISSED PARRY!", "Tap [L] right as it lunges!");
                    wait_frames(14);
                }
            }
            else if(state == 3)
            {
                sea_king.set_position(40, 0 + bob);
                sea_king.set_frame(12);
                vfx.set_visible((tick / 8) % 2 == 0);
                vfx.set_item(bn::sprite_items::boat_props, 15);
                vfx.set_position(-10, -26);

                if(bn::keypad::b_pressed())
                {
                    state = 4;
                    vfx.set_visible(false);
                    banner("GOMU GOMU NO...", "PISTOL!!");
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 2);
                    luffy.set_scale(bn::fixed(1.12), bn::fixed(0.92));

                    // Stretch Luffy's rubber arm right across the ocean into the giant Sea King's jaw!
                    for(int step = 1; step <= 6; ++step)
                    {
                        for(int s = 0; s < step; ++s)
                        {
                            arm_segs[s].set_visible(true);
                            arm_segs[s].set_position(-56 + s * 15, 16 - s * 2);
                        }
                        fist.set_visible(true);
                        fist.set_position(-48 + step * 15, 14 - step * 2);
                        wait_frames(2);
                    }

                    sea_king.set_fade(bn::colors::white, bn::fixed(0.8));
                    sea_king.set_frame(13);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(34, 2);
                    for(int f = 0; f < 12; ++f)
                    {
                        sea.set_x(sea_x + ((f & 1) ? 5 : -5));
                        bn::core::update();
                    }
                    sea_king.set_fade(bn::colors::white, bn::fixed(0));
                    luffy.set_scale(1, 1);

                    for(int s = 0; s < 6; ++s) arm_segs[s].set_visible(false);
                    fist.set_visible(false);
                    vfx.set_visible(false);
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 3);
                    sea_king.set_frame(14);

                    for(int i = 0; i < 40; ++i)
                    {
                        bn::core::update();
                        sea_king.set_position(sea_king.x() + bn::fixed(2.2), sea_king.y() - bn::fixed(0.8));
                    }
                    sea_king.set_frame(15);
                    banner("SEA KING DEFEATED!", "Sailing to East Blue!");
                    wait_frames(45);
                    prog.sea_king_cleared = true;
                    fade_out();
                    return GameState::EAST_BLUE_SAILING;
                }
            }
        }
    }

    // =========================================================================
    // ACT 3A: FULL ONE PIECE PLANET 360-DEGREE 3RD-PERSON (TPS) EXPLORATION!
    // - Continuous 4096x2048 wrapping globe: 4 Blues + Red Line + Calm Belts + Paradise + New World + Wano!
    // - Steer freely 360 deg (LEFT/RIGHT turn, UP sail, B dash, SELECT opens Full World Sea Chart!)
    // - Approaching Islands & Red Line Crimson Cliffs project live in 3D perspective on the horizon!
    // =========================================================================
    GameState run_east_blue_sailing(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        if(!prog.sea_pos_init)
        {
            if(prog.spawn_sea_at_shells) set_sea_spawn_near_island(prog, 2, 72, 84);
            else set_sea_spawn_near_island(prog, 0, 72, 76);
        }

        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
        sky.set_priority(3);
        bn::bg_palette_ptr sky_pal = sky.palette();

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
        ui_bg.set_priority(0);

        // 3rd-Person Behind-the-Boat Dinghy (64x64) + Luffy facing forward toward the horizon!
        bn::sprite_ptr boat = bn::sprite_items::boat_tps.create_sprite(0, 34, 0);
        boat.set_bg_priority(2);
        boat.set_z_order(-40);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(0, 18, 4);
        luffy.set_bg_priority(2);
        luffy.set_z_order(-45);

        bn::sprite_ptr stern_wake = bn::sprite_items::ui_fx.create_sprite(0, 56, UI_STERN_WAKE);
        stern_wake.set_bg_priority(2);
        stern_wake.set_z_order(-35);

        // 6 Perspective Ocean Wave Crests rushing forward from horizon
        bn::vector<bn::sprite_ptr, 6> waves;
        const int wave_lanes[6] = {-82, -32, 28, 80, -56, 54};
        for(int i = 0; i < 6; ++i)
        {
            bn::sprite_ptr w = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_WAVE_CREST);
            w.set_bg_priority(2);
            waves.push_back(w);
        }

        // Up to 3 simultaneously visible approaching Islands + 1 Docking Pier foreground
        bn::vector<bn::sprite_ptr, 3> vis_islands;
        for(int i = 0; i < 3; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::port_landmarks.create_sprite(0, -14, 5);
            s.set_bg_priority(2);
            s.set_visible(false);
            vis_islands.push_back(s);
        }
        bn::sprite_ptr dock_pier = bn::sprite_items::port_landmarks.create_sprite(0, 14, 1);
        dock_pier.set_bg_priority(2);
        dock_pier.set_visible(false);

        // 4 Seamless Towering RED LINE Crimson Cliff Wall Segments (when near X=0 or X=2048!)
        bn::vector<bn::sprite_ptr, 4> red_line_walls;
        for(int i = 0; i < 4; ++i)
        {
            bn::sprite_ptr rw = bn::sprite_items::port_landmarks.create_sprite(0, -14, 3);
            rw.set_bg_priority(2);
            rw.set_visible(false);
            red_line_walls.push_back(rw);
        }

        // Floating Log Pose Directional Arrow on horizon guiding you to locked destination!
        bn::sprite_ptr log_marker = bn::sprite_items::ui_fx.create_sprite(0, -34, UI_PIN_GOLD);
        log_marker.set_bg_priority(1);
        log_marker.set_z_order(-120);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_sea_hud = [&](const char* top, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top, hud);
            text_gen.generate(0, 68, bot, hud);
        };

        auto apply_region_tint = [&](int reg_id) {
            if(reg_id == 0) sky_pal.set_fade_intensity(0);                                        // Four Blues: Bright Azure
            else if(reg_id == 1) sky_pal.set_fade(bn::color(4, 16, 14), bn::fixed(0.28));         // Calm Belt: Eerie Still Teal
            else if(reg_id == 2) sky_pal.set_fade(bn::color(24, 19, 8), bn::fixed(0.12));         // Paradise: Golden Tropical
            else if(reg_id == 3) sky_pal.set_fade(bn::color(11, 4, 18), bn::fixed(0.38));         // Florian Triangle: Spooky Fog
            else sky_pal.set_fade(bn::color(16, 4, 10), bn::fixed(0.26));                         // New World / Wano: Stormy Indigo
        };

        bn::fixed speed = 0;
        bn::fixed wave_scroll = 0;
        int tick = 0;
        int bump_shake = 0;
        int last_reg_id = -1;
        int msg_timer = 0;

        int init_reg = get_sea_region_id(prog.sea_x.integer(), prog.sea_z.integer());
        apply_region_tint(init_reg);
        last_reg_id = init_reg;
        set_sea_hud("EAST BLUE  SEL:WORLD MAP", "UP:Sail L/R:Turn B:Boost");
        fade_in();

        while(true)
        {
            bn::core::update();
            ++tick;
            if(msg_timer > 0) --msg_timer;

            // Open the Full One Piece Planet Sea Chart anytime with SELECT!
            if(bn::keypad::select_pressed())
            {
                fade_out(6);
                return GameState::WORLD_SEA_CHART;
            }

            // 1. 360-Degree Steering & Throttle (Hold B for Oar Dash / Calm Belt Push!)
            int turn_step = 0;
            if(bn::keypad::left_held()) turn_step = -2;
            else if(bn::keypad::right_held()) turn_step = 2;
            prog.sea_yaw = (prog.sea_yaw + turn_step) & 255;

            bool in_calm = is_calm_belt(prog.sea_z.integer());
            bool boosting = bn::keypad::b_held();
            bn::fixed max_spd = in_calm ? (boosting ? bn::fixed(1.25) : bn::fixed(0.35))
                                        : (boosting ? bn::fixed(3.0)  : bn::fixed(1.75));

            if(bn::keypad::up_held())
            {
                speed = clamp_fx(speed + bn::fixed(0.14), bn::fixed(-0.8), max_spd);
            }
            else if(bn::keypad::down_held())
            {
                speed = clamp_fx(speed - bn::fixed(0.12), bn::fixed(-0.8), max_spd);
            }
            else
            {
                speed = speed * bn::fixed(0.90);
                if(abs_fx(speed) < bn::fixed(0.05)) speed = 0;
            }

            // Advance boat along 360-degree heading vector (wrapping East-West around the 4096 globe!)
            int fwd_x = lut_sin(prog.sea_yaw);   // -256..+256
            int fwd_z = -lut_cos(prog.sea_yaw);  // -256..+256
            int right_x = lut_cos(prog.sea_yaw);
            int right_z = lut_sin(prog.sea_yaw);

            bn::fixed next_x = prog.sea_x + (speed * fwd_x) / 256;
            bn::fixed next_z = clamp_fx(prog.sea_z + (speed * fwd_z) / 256, bn::fixed(WORLD_Z_MIN), bn::fixed(WORLD_Z_MAX));
            if(next_x < 0) next_x += WORLD_W;
            else if(next_x >= WORLD_W) next_x -= WORLD_W;

            // Physical RED LINE Continent Wall Collision (X=0+-55 and X=2048+-55!)
            if(is_red_line(next_x.integer()))
            {
                bump_shake = 8;
                speed = bn::fixed(-0.2);
                prog.sea_z = next_z; // Allow sliding cleanly North/South along the Red Line cliff!
            }
            else
            {
                prog.sea_x = next_x;
                prog.sea_z = next_z;
            }

            // Region atmosphere shift (East Blue -> Calm Belt -> Paradise -> Florian -> New World/Wano!)
            int cur_reg = get_sea_region_id(prog.sea_x.integer(), prog.sea_z.integer());
            if(cur_reg != last_reg_id)
            {
                last_reg_id = cur_reg;
                apply_region_tint(cur_reg);
            }

            wave_scroll += (speed > bn::fixed(0.15)) ? speed * bn::fixed(1.1) : bn::fixed(0.22);

            // 2. Smooth 360-Degree Sky Panorama + Boat Banking & Wake
            bn::fixed shake_ox = (bump_shake > 0) ? ((bump_shake & 1) ? 3 : -3) : 0;
            if(bump_shake > 0) --bump_shake;
            sky.set_x(bn::fixed(-prog.sea_yaw) + shake_ox);

            int bob = (tick / 12) % 2;
            bn::fixed bank_angle = (turn_step < 0) ? bn::fixed(8) : ((turn_step > 0) ? bn::fixed(-8) : bn::fixed(0));
            boat.set_position(0, 34 + bob);
            set_tilt(boat, bank_angle);
            boat.set_scale(bn::fixed(1.0) + (abs_fx(speed) / 36), bn::fixed(1.0) - (bob ? bn::fixed(0.03) : bn::fixed(0)));

            luffy.set_position(turn_step, 18 + bob);
            set_tilt(luffy, bank_angle / 2);
            apply_breath(luffy, tick, 0);

            stern_wake.set_visible(speed > bn::fixed(0.18));
            stern_wake.set_position(-turn_step * 2, 54 + (tick % 3));
            stern_wake.set_scale(bn::fixed(1.1) + ((tick / 4) % 2) * bn::fixed(0.25), bn::fixed(1.0));

            // 3. Perspective Ocean Waves rushing from horizon toward bow
            for(int i = 0; i < 6; ++i)
            {
                int raw_p = ((wave_scroll * 2).integer() + i * 17) % 100;
                if(raw_p < 0) raw_p += 100;
                bn::fixed d = bn::fixed(raw_p) / 100;
                bn::fixed d2 = d * d;
                bn::fixed wy = bn::fixed(-2) + d2 * 56;
                bn::fixed wx = bn::fixed(wave_lanes[i]) * (bn::fixed(0.35) + d * bn::fixed(0.95)) - turn_step * 3;
                bn::fixed sc = bn::fixed(0.35) + d * bn::fixed(0.95);
                waves[i].set_position(clamp_fx(wx, bn::fixed(-118), bn::fixed(118)), wy);
                waves[i].set_scale(sc, bn::fixed(0.55) + d * bn::fixed(0.5));
                waves[i].set_z_order(20 - (raw_p / 5));
            }

            // 4. Project Nearest Visible Islands in Real 3D Perspective (up to 3 simultaneously!)
            int px_i = prog.sea_x.integer();
            int pz_i = prog.sea_z.integer();
            int near_idx[3] = {-1, -1, -1};
            int near_depth[3] = {9999, 9999, 9999};
            int near_sx[3] = {0, 0, 0};

            int dock_idx = -1;
            int dock_dist = 9999;

            for(int i = 0; i < ISLAND_COUNT; ++i)
            {
                int dx = wrap_dx(px_i, WORLD_ISLANDS[i].x);
                int dz = WORLD_ISLANDS[i].z - pz_i;
                if(dx > 450 || dx < -450 || dz > 450 || dz < -450) continue;

                int dist = isqrt_i(dx * dx + dz * dz);
                if(dist < 72 && dist < dock_dist)
                {
                    dock_dist = dist;
                    dock_idx = i;
                }

                int depth = (dx * fwd_x + dz * fwd_z) >> 8;
                if(depth <= 14 || depth >= 420) continue;

                int lat = (dx * right_x + dz * right_z) >> 8;
                int sx = (lat * 140) / (depth + 28);
                if(sx < -136 || sx > 136) continue;

                // Insert into top 3 closest visible islands
                for(int slot = 0; slot < 3; ++slot)
                {
                    if(depth < near_depth[slot])
                    {
                        for(int sh = 2; sh > slot; --sh)
                        {
                            near_idx[sh] = near_idx[sh - 1];
                            near_depth[sh] = near_depth[sh - 1];
                            near_sx[sh] = near_sx[sh - 1];
                        }
                        near_idx[slot] = i;
                        near_depth[slot] = depth;
                        near_sx[slot] = sx;
                        break;
                    }
                }
            }

            dock_pier.set_visible(false);
            for(int slot = 0; slot < 3; ++slot)
            {
                if(near_idx[slot] >= 0)
                {
                    int idx = near_idx[slot];
                    int depth = near_depth[slot];
                    bn::fixed t = clamp_fx(bn::fixed(420 - depth) / 400, bn::fixed(0), bn::fixed(1));
                    bn::fixed sc = bn::fixed(0.28) + t * bn::fixed(0.82);
                    bn::fixed sy = bn::fixed(-16) - t * 4;

                    vis_islands[slot].set_visible(true);
                    vis_islands[slot].set_item(bn::sprite_items::port_landmarks, WORLD_ISLANDS[idx].landmark_frame);
                    vis_islands[slot].set_position(near_sx[slot], sy);
                    vis_islands[slot].set_scale(sc, sc);
                    vis_islands[slot].set_z_order(30 + depth / 10);

                    // Show wooden harbor pier in front of closest live town when approaching closely!
                    if(slot == 0 && depth < 220 && WORLD_ISLANDS[idx].town_id > 0 && !WORLD_ISLANDS[idx].is_passage)
                    {
                        dock_pier.set_visible(true);
                        dock_pier.set_position(near_sx[slot], sy + bn::fixed(26) * sc);
                        dock_pier.set_scale(sc, sc);
                        dock_pier.set_z_order(25 + depth / 10);
                    }
                }
                else
                {
                    vis_islands[slot].set_visible(false);
                }
            }

            // 5. Project Towering RED LINE Crimson Cliff Wall along X=0 or X=2048!
            int rl_dx = nearest_red_line_dx(px_i);
            int rl_abs = (rl_dx < 0) ? -rl_dx : rl_dx;
            if(rl_abs <= 340)
            {
                int z_center = pz_i;
                if(fwd_x > 24 || fwd_x < -24)
                {
                    int ray_z = (rl_dx * fwd_z) / fwd_x;
                    if(ray_z < -220) ray_z = -220;
                    if(ray_z > 220) ray_z = 220;
                    z_center = pz_i + ray_z;
                }
                const int wall_z_off[4] = {-135, -45, 45, 135};
                for(int w = 0; w < 4; ++w)
                {
                    int wdz = (z_center + wall_z_off[w]) - pz_i;
                    int wdepth = (rl_dx * fwd_x + wdz * fwd_z) >> 8;
                    if(wdepth > 22 && wdepth < 360)
                    {
                        int wlat = (rl_dx * right_x + wdz * right_z) >> 8;
                        int wsx = (wlat * 140) / (wdepth + 24);
                        if(wsx >= -140 && wsx <= 140)
                        {
                            bn::fixed wt = clamp_fx(bn::fixed(360 - wdepth) / 338, bn::fixed(0), bn::fixed(1));
                            bn::fixed wsc = bn::fixed(0.45) + wt * bn::fixed(0.90);
                            red_line_walls[w].set_visible(true);
                            red_line_walls[w].set_position(wsx, bn::fixed(-18) - wt * 4);
                            red_line_walls[w].set_scale(wsc, wsc);
                            red_line_walls[w].set_z_order(50 + wdepth / 10);
                            continue;
                        }
                    }
                    red_line_walls[w].set_visible(false);
                }
            }
            else
            {
                for(int w = 0; w < 4; ++w) red_line_walls[w].set_visible(false);
            }

            // 6. Log Pose Horizon Compass Indicator pointing toward your locked island!
            int lp_idx = clamp_fx(bn::fixed(prog.log_pose_idx), bn::fixed(0), bn::fixed(ISLAND_COUNT - 1)).integer();
            int lp_dx = wrap_dx(px_i, WORLD_ISLANDS[lp_idx].x);
            int lp_dz = WORLD_ISLANDS[lp_idx].z - pz_i;
            int lp_dist = isqrt_i(lp_dx * lp_dx + lp_dz * lp_dz);
            int lp_depth = (lp_dx * fwd_x + lp_dz * fwd_z) >> 8;
            int lp_lat = (lp_dx * right_x + lp_dz * right_z) >> 8;
            int lp_sx = 0;
            if(lp_depth > 16)
            {
                lp_sx = (lp_lat * 140) / (lp_depth + 28);
                if(lp_sx < -104) lp_sx = -104;
                if(lp_sx > 104) lp_sx = 104;
            }
            else
            {
                lp_sx = (lp_lat >= 0) ? 104 : -104;
            }
            log_marker.set_position(lp_sx, -38 + ((tick / 12) % 2));

            // 7. Docking / Passage Crossing / Island Preview on [A] Press!
            if(dock_idx >= 0 && bn::keypad::a_pressed())
            {
                const IslandNode& isl = WORLD_ISLANDS[dock_idx];
                if(isl.town_id == 1)
                {
                    set_sea_hud("DOCKING AT FOOSHA!", "Dawn Island Harbor...");
                    wait_frames(22);
                    fade_out();
                    return GameState::FOOSHA_VILLAGE;
                }
                else if(isl.town_id == 2)
                {
                    set_sea_hud("DOCKING AT SHELLS TOWN!", "153rd Marine Base Harbor...");
                    wait_frames(22);
                    fade_out();
                    return GameState::SHELLS_TOWN_EXPLORE;
                }
                else if(isl.town_id == 10) // Reverse Mountain <-> Twin Cape!
                {
                    bool to_paradise = (prog.sea_z < -200);
                    set_sea_hud("REVERSE MOUNTAIN CANAL!", to_paradise ? "Entering GRAND LINE!" : "Returning to EAST BLUE!");
                    wait_frames(38);
                    fade_out(8);
                    if(to_paradise)
                    {
                        set_sea_spawn_near_island(prog, 9, 45, 64); // Twin Cape facing East into Paradise!
                        prog.log_pose_idx = 13; // Lock Log Pose to Alabasta!
                    }
                    else
                    {
                        set_sea_spawn_near_island(prog, 8, -35, 72); // East Blue side of Reverse Mtn!
                        prog.log_pose_idx = 2;
                    }
                    speed = 0;
                    fade_in(8);
                    continue;
                }
                else if(isl.town_id == 11) // Sabaody <-> Fish-Man Island / New World!
                {
                    bool to_nw = (prog.sea_x < 2048);
                    set_sea_hud("FISH-MAN UNDERSEA DIVE!", to_nw ? "Entering NEW WORLD!" : "Returning to PARADISE!");
                    wait_frames(38);
                    fade_out(8);
                    if(to_nw)
                    {
                        set_sea_spawn_near_island(prog, 22, 45, 64); // New World side facing Wano!
                        prog.log_pose_idx = 27; // Lock Log Pose to WANO COUNTRY!
                    }
                    else
                    {
                        set_sea_spawn_near_island(prog, 18, 45, 192); // Sabaody side!
                        prog.log_pose_idx = 13;
                    }
                    speed = 0;
                    fade_in(8);
                    continue;
                }
                else
                {
                    // Charted future island preview!
                    char top_m[48];
                    int p = append_str(top_m, 0, isl.name);
                    append_str(top_m, p, " (CHARTED)");
                    set_sea_hud(top_m, isl.arc);
                    msg_timer = 95;
                }
            }

            // 8. Refresh Live Compass & Region HUD every 12 frames (when no temporary preview is showing)
            if(msg_timer == 0 && (tick % 12) == 0)
            {
                char top_l[48];
                int p = append_str(top_l, 0, get_sea_region_name(px_i, pz_i));
                p = append_str(top_l, p, " ");
                p = append_str(top_l, p, compass_dir_str(prog.sea_yaw));
                p = append_str(top_l, p, " ");
                p = append_int(top_l, p, lp_dist);
                append_str(top_l, p, "m");

                char bot_l[48];
                if(dock_idx >= 0)
                {
                    const IslandNode& isl = WORLD_ISLANDS[dock_idx];
                    int bp = append_str(bot_l, 0, isl.is_passage ? "A:CROSS " : "A:DOCK ");
                    append_str(bot_l, bp, isl.name);
                }
                else if(in_calm)
                {
                    append_str(bot_l, 0, "CALM BELT! Hold [B] Boost");
                }
                else if(rl_abs < 95)
                {
                    append_str(bot_l, 0, "RED LINE! Find Canal Gate");
                }
                else
                {
                    append_str(bot_l, 0, "SEL:Map UP:Sail B:Boost");
                }
                set_sea_hud(top_l, bot_l);
            }
        }
    }

    // =========================================================================
    // ACT 3B: FULL ONE PIECE PLANET WORLD SEA CHART (Opened via SELECT at Sea!)
    // - Displays entire 4096x2048 world: Red Line, Calm Belts, 4 Blues, Paradise, New World & Wano!
    // - L/R: Browse all 32 Islands | A: Lock Log Pose | R: Fast-Sail Jump | B/SEL: Return to Boat!
    // =========================================================================
    GameState run_world_sea_chart(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr map_bg = bn::regular_bg_items::bg_world_map.create_bg(0, 0);
        map_bg.set_priority(3);

        auto to_map_x = [](int wx) -> int { return -104 + ((wrap_world_x(wx) * 208) >> 12); };
        auto to_map_y = [](int wz) -> int { return (wz * 52) >> 10; };

        // Plot all 32 One Piece Island Pins accurately on the Globe!
        bn::vector<bn::sprite_ptr, ISLAND_COUNT> pins;
        for(int i = 0; i < ISLAND_COUNT; ++i)
        {
            const IslandNode& isl = WORLD_ISLANDS[i];
            int frame = UI_PIN_CYAN;
            if(isl.town_id == 1 || isl.town_id == 2) frame = UI_PIN_GOLD;     // Live Isometric Town!
            else if(i == 27 || i == 19) frame = UI_PIN_RED;                   // Wano / Marineford!
            else if(isl.is_passage) frame = UI_PIN_GOLD;                      // Red Line Gate!
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(to_map_x(isl.x), to_map_y(isl.z), frame);
            p.set_bg_priority(2);
            p.set_z_order(-10);
            pins.push_back(p);
        }

        // Player Boat Blinking Marker on the Sea Chart
        bn::sprite_ptr boat_pin = bn::sprite_items::ui_fx.create_sprite(
            to_map_x(prog.sea_x.integer()), to_map_y(prog.sea_z.integer()), UI_PIN_RED
        );
        boat_pin.set_bg_priority(1);
        boat_pin.set_z_order(-40);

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

            char bot_l[48];
            int bp = append_str(bot_l, 0, "A:Pose R:Sail ");
            append_str(bot_l, bp, (isl.town_id == 1 || isl.town_id == 2) ? "[LIVE TOWN]" : isl.arc);

            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top_l, hud);
            text_gen.generate(0, 68, bot_l, hud);
        };

        update_chart_hud();
        fade_in(6);

        int tick = 0;
        while(true)
        {
            bn::core::update();
            ++tick;

            // Blink player boat position & pulse cursor
            boat_pin.set_visible((tick / 12) % 2 == 0);
            cursor.set_scale(((tick / 10) % 2 == 0) ? bn::fixed(1.1) : bn::fixed(0.95));

            if(bn::keypad::right_pressed())
            {
                sel = (sel + 1) % ISLAND_COUNT;
                update_chart_hud();
            }
            else if(bn::keypad::left_pressed())
            {
                sel = (sel + ISLAND_COUNT - 1) % ISLAND_COUNT;
                update_chart_hud();
            }
            else if(bn::keypad::down_pressed())
            {
                // Quick-jump by Sea Region (East Blue -> Paradise -> Calm Belt -> New World -> Blues)
                if(sel < 9) sel = 9;
                else if(sel < 20) sel = 20;
                else if(sel < 22) sel = 22;
                else if(sel < 29) sel = 29;
                else sel = 0;
                update_chart_hud();
            }
            else if(bn::keypad::up_pressed())
            {
                if(sel >= 29) sel = 22;
                else if(sel >= 22) sel = 20;
                else if(sel >= 20) sel = 9;
                else if(sel >= 9) sel = 0;
                else sel = 27; // Instant shortcut to WANO COUNTRY!
                update_chart_hud();
            }

            // [A]: Lock Log Pose to selected island & return to TPS sailing!
            if(bn::keypad::a_pressed())
            {
                prog.log_pose_idx = sel;
                fade_out(6);
                return GameState::EAST_BLUE_SAILING;
            }

            // [R]: Fast-Sail / Chart Jump right outside selected island (great for exploring Wano/Red Line!)
            if(bn::keypad::r_pressed())
            {
                prog.log_pose_idx = sel;
                set_sea_spawn_near_island(prog, sel, 110, 0); // Spawns 110m South facing North straight at the island!
                fade_out(6);
                return GameState::EAST_BLUE_SAILING;
            }

            if(bn::keypad::b_pressed() || bn::keypad::select_pressed())
            {
                fade_out(6);
                return GameState::EAST_BLUE_SAILING;
            }
        }
    }

    // =========================================================================
    // ACT 4: ISOMETRIC 2.5D SHELLS TOWN HARBOR -> PLAZA -> MARINE BASE GATE
    // =========================================================================
    GameState run_shells_town_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -160, ly = 0;
        bn::fixed cx = clamp_fx(lx, bn::fixed(-136), bn::fixed(136));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-176), bn::fixed(176));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells_town.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false); // Hidden during free roam -> pops up only when talking!

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr boat = bn::sprite_items::boat_battle.create_sprite(-204, 20, 0);
        bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(48, -88, 0);
        bn::sprite_ptr morgan_sh = bn::sprite_items::ui_fx.create_sprite(48, -64, UI_GROUND_SHADOW);
        bn::sprite_ptr alert = bn::sprite_items::ui_fx.create_sprite(48, -124, UI_ALERT);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);

        bn::sprite_ptr* w_sprs[6] = {&luffy, &luffy_sh, &boat, &morgan, &morgan_sh, &dust};
        for(int i = 0; i < 6; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        alert.set_camera(cam);
        alert.set_bg_priority(1);
        alert.set_z_order(-350);
        boat.set_z_order(-40);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false);
        portrait.set_bg_priority(0);
        portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true);
            hud.clear();
            text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud);
            text_gen.generate(tx, 64, l2, hud);
        };
        // Clean unobstructed isometric exploration: dialogue box pops up only for cutscenes/boarding!
        fade_in();

        Facing dir = Facing::RIGHT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, zone_hint = 0;

        while(true)
        {
            bn::core::update();
            ++tick;

            boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
            boat.set_y(20 + ((tick / 18) % 2));
            set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3));
            apply_breath(morgan, tick, 8);
            alert.set_y(-124 + ((tick / 10) % 3));

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            luffy.set_z_order(-(ly.integer() + 14));
            luffy_sh.set_position(lx, ly + 13);
            luffy_sh.set_z_order(-(ly.integer() + 10));
            morgan.set_z_order(-(-88 + 26));
            morgan_sh.set_z_order(-(-88 + 22));

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? 0 : 12);
            update_camera_512(cam, cx, cy, lx + look_x, ly + look_y);

            if(debug_skip_pressed()) { fade_out(); return GameState::SHELLS_TOWN_MORGAN; }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.6); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.6); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.4); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.4); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = lx + dx;
                if(map_box_walkable(COLL_SHELLS_TOWN, nx.integer(), (ly + 10).integer(), 5, 4)) lx = nx;
                bn::fixed ny = ly + dy;
                if(map_box_walkable(COLL_SHELLS_TOWN, lx.integer(), (ny + 10).integer(), 5, 4)) ly = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(lx - dx * 3, ly + 12);
                        dust.set_z_order(-(ly.integer() + 8));
                        dust_t = 9;
                    }
                }
                set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04));
            }
            else
            {
                walk_t = 0; walk_s = 0;
                set_luffy_walk(luffy, dir, 0);
                apply_breath(luffy, tick, 0);
            }
            luffy.set_position(lx, ly);

            (void)zone_hint;

            if(lx <= -148 && ly >= -14 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING DINGHY...", "Sailing into East Blue!", false);
                wait_frames(28);
                prog.spawn_sea_at_shells = true;
                set_sea_spawn_near_island(prog, 2, 72, 84); // Spawn off Shells Town Harbor!
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            // Clean Pre-Boss Cutscene in front of 153rd Marine Base Iron Gate!
            if(abs_fx(lx - 48) < 42 && abs_fx(ly + 88) < 42)
            {
                set_luffy_walk(luffy, Facing::RIGHT, 0);
                luffy.set_scale(1, 1);
                morgan.set_item(bn::sprite_items::morgan_boss, 12);
                alert.set_visible(false);

                const char* speakers[3] = {"CAPT. MORGAN:", "LUFFY:", "CAPT. MORGAN:"};
                const char* lines[3] = {
                    "I am great! Kneel, pirate!",
                    "No way! I'll send you flying!",
                    "Guards! Clear the courtyard!"
                };
                const int ports[3] = {-1, 0, -1};

                for(int step = 0; step < 3; ++step)
                {
                    set_portrait(portrait, ports[step]);
                    show_hud(speakers[step], lines[step], ports[step] >= 0);
                    wait_frames(18);
                    while(!bn::keypad::a_pressed() && !bn::keypad::b_pressed())
                    {
                        bn::core::update();
                    }
                }
                fade_out();
                return GameState::SHELLS_TOWN_MORGAN;
            }
        }
    }

    // =========================================================================
    // ACT 5: REBALANCED ISOMETRIC 2.5D BOSS COURTYARD (Body Push + Top HUD Plates!)
    // =========================================================================
    GameState run_shells_town_morgan(bn::sprite_text_generator& text_gen, FightStats& stats, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -64, ly = -64;
        bn::fixed mx = 64, my = -48;
        bn::fixed cx = 0, cy = -56;
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(mx, my, 8);
        bn::sprite_ptr morgan_sh = bn::sprite_items::ui_fx.create_sprite(mx, my + 25, UI_GROUND_SHADOW);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        morgan.set_horizontal_flip(true);

        bn::sprite_ptr* act_sprs[5] = {&luffy, &luffy_sh, &morgan, &morgan_sh, &dust};
        for(int i = 0; i < 5; ++i)
        {
            act_sprs[i]->set_camera(cam);
            act_sprs[i]->set_bg_priority(2);
        }

        bn::sprite_palette_ptr m_pal = morgan.palette();
        m_pal.set_fade_intensity(0);

        bn::vector<bn::sprite_ptr, 3> arm_segs;
        for(int i = 0; i < 3; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_ARM_H);
            s.set_visible(false);
            s.set_camera(cam);
            s.set_bg_priority(2);
            arm_segs.push_back(s);
        }
        bn::sprite_ptr fist = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_FIST_H);
        fist.set_visible(false);
        fist.set_camera(cam);
        fist.set_bg_priority(2);

        bn::vector<bn::sprite_ptr, 4> ground_fx;
        for(int i = 0; i < 4; ++i)
        {
            bn::sprite_ptr g = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
            g.set_visible(false);
            g.set_camera(cam);
            g.set_bg_priority(2);
            g.set_z_order(180);
            ground_fx.push_back(g);
        }

        bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-16, -56, UI_MEAT);
        meat.set_visible(false);
        meat.set_camera(cam);
        meat.set_bg_priority(2);
        bool meat_active = false;
        bn::fixed meat_x = -16, meat_y = -56;

        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_visible(false);
        vfx.set_camera(cam);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

        // Aligned inside the new Top-Left & Top-Right Gold-Trimmed Navy HUD Plates!
        bn::vector<bn::sprite_ptr, 5> l_hp_bar;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
            s.set_bg_priority(0);
            s.set_z_order(-420);
            l_hp_bar.push_back(s);
        }
        bn::vector<bn::sprite_ptr, 7> m_hp_bar;
        bn::vector<bn::sprite_ptr, 7> m_poise_bar;
        for(int i = 0; i < 7; ++i)
        {
            bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
            h.set_bg_priority(0);
            h.set_z_order(-420);
            m_hp_bar.push_back(h);
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -59, UI_POISE_BASE + 4);
            p.set_bg_priority(0);
            p.set_z_order(-420);
            m_poise_bar.push_back(p);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_banner = [&](const char* msg) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, msg, hud);
        };
        set_banner("B:Pistol A:Gatling R:Whip L:Parry");
        fade_in();

        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0, dust_t = 0;
        int l_st = 0, l_tm = 0, l_cd = 0, l_inv = 0, parry_w = 0, guard = 0;
        bool l_hit = false;

        // Rebalanced Boss Stats: True Skill-Based 35-45s Duel!
        int m_hp = 360, m_max = 360, m_poise = 120, m_max_poise = 120;
        int m_st = 0, m_tm = 36, m_mv = 0, m_wt = 0, m_flash = 0;
        bool m_hit = false, p2 = false, m_lock_left = true;
        int m_diag_sy = 0;
        int shake = 0, vfx_t = 0, hitstop = 0, tick = 0, parry_count = 0, banner_hold = 0;

        auto hide_arm = [&]() {
            for(int i = 0; i < 3; ++i) arm_segs[i].set_visible(false);
            fist.set_visible(false);
        };
        auto hide_ground_fx = [&]() {
            for(int i = 0; i < 4; ++i) ground_fx[i].set_visible(false);
        };

        while(true)
        {
            bn::core::update();

            if(hitstop > 0)
            {
                --hitstop;
                cam.set_position(cx + ((hitstop & 1) ? 3 : -3), cy);
                continue;
            }

            ++tick;
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(l_inv > 0) --l_inv;
            if(l_cd > 0) --l_cd;
            if(parry_w > 0) --parry_w;
            if(banner_hold > 0) --banner_hold;
            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            if(m_flash > 0)
            {
                --m_flash;
                m_pal.set_fade(bn::colors::white, (m_flash > 0) ? bn::fixed(0.75) : bn::fixed(0));
            }

            update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
            update_bar(m_hp_bar, m_hp, m_max, UI_HP_BOSS_BASE);
            update_bar(m_poise_bar, m_poise, m_max_poise, UI_POISE_BASE);

            if(l_st == 0)
            {
                hide_arm();
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.6); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.6); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.4); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.4); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed())
                {
                    parry_w = 11;
                    if(dx != 0 || dy != 0)
                    {
                        l_st = 4; l_tm = 12; l_inv = 13;
                        dust.set_visible(true);
                        dust.set_position(lx, ly + 12);
                        dust_t = 10;
                    }
                }
                guard = bn::keypad::l_held() ? 1 : 0;

                if(l_st == 0 && l_cd == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 20; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 34; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 22; l_hit = false; }
                else if(l_st == 0)
                {
                    if(guard)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_side, 11);
                        luffy.set_horizontal_flip(dir == Facing::LEFT);
                        luffy.set_scale(bn::fixed(1.06), bn::fixed(0.94));
                    }
                    else if(dx != 0 || dy != 0)
                    {
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                        if(++walk_t >= TICKS_PER_WALK_FRAME)
                        {
                            walk_t = 0;
                            walk_s = (walk_s + 1) & 3;
                            if(walk_s == 0 || walk_s == 2)
                            {
                                dust.set_visible(true);
                                dust.set_position(lx - dx * 3, ly + 12);
                                dust_t = 8;
                            }
                        }
                        set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                        luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04));
                    }
                    else
                    {
                        walk_t = 0; walk_s = 0;
                        set_luffy_walk(luffy, dir, 0);
                        apply_breath(luffy, tick, 0);
                    }
                }
            }
            else
            {
                // Dash-cancel out of Gatling with [L]
                if(l_st == 2 && l_tm < 22 && bn::keypad::l_pressed()) { l_st = 4; l_tm = 12; l_inv = 13; hide_arm(); }
                --l_tm;

                if(l_st == 1) // Gomu Gomu Pistol (High-Reward Safe Mid-Range Punisher: 24 dmg / 20 poise!)
                {
                    int f = min_i(3, (20 - l_tm) / 5);
                    if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, f); luffy.set_horizontal_flip(false); }
                    else if(dir == Facing::UP) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 8 + f); luffy.set_horizontal_flip(false); }
                    else { luffy.set_item(bn::sprite_items::luffy_combat_side, f); luffy.set_horizontal_flip(dir == Facing::LEFT); }
                    luffy.set_scale((l_tm > 14) ? bn::fixed(0.92) : bn::fixed(1.10), (l_tm > 14) ? bn::fixed(1.08) : bn::fixed(0.94));

                    if(l_tm <= 15 && l_tm >= 4)
                    {
                        int ext = (l_tm >= 12) ? 1 : ((l_tm >= 7) ? 2 : 1);
                        int sx = (dir == Facing::RIGHT) ? 1 : (dir == Facing::LEFT ? -1 : 0);
                        int sy = (dir == Facing::DOWN) ? 1 : (dir == Facing::UP ? -1 : 0);
                        bool horiz = (sx != 0);
                        for(int i = 0; i < 3; ++i)
                        {
                            bool show = (i < ext);
                            arm_segs[i].set_visible(show);
                            if(show)
                            {
                                arm_segs[i].set_item(bn::sprite_items::ui_fx, horiz ? UI_ARM_H : UI_ARM_V);
                                arm_segs[i].set_position(lx + sx * (14 + i * 14), ly + sy * (12 + i * 14));
                                arm_segs[i].set_z_order(-(ly.integer() + 16));
                            }
                        }
                        fist.set_visible(true);
                        fist.set_item(bn::sprite_items::ui_fx, horiz ? UI_FIST_H : UI_FIST_V);
                        fist.set_horizontal_flip(dir == Facing::LEFT);
                        fist.set_vertical_flip(dir == Facing::UP);
                        fist.set_position(lx + sx * (16 + ext * 14), ly + sy * (14 + ext * 14));
                        fist.set_z_order(-(ly.integer() + 18));
                    }
                    else hide_arm();

                    if(!l_hit && l_tm <= 13 && l_tm >= 6 && m_st != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 46 : (dir == Facing::LEFT ? -46 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 40 : (dir == Facing::UP ? -40 : 0);
                        if(abs_fx((lx + rx) - mx) < 36 && abs_fx((ly + ry) - my) < 34)
                        {
                            l_hit = true;
                            m_hp -= (m_st == 4) ? 34 : 24;
                            m_poise -= 20;
                            m_flash = 6; hitstop = 3; shake = 5;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                            vfx.set_position(mx, my);
                            vfx_t = 8;
                        }
                    }
                }
                else if(l_st == 2) // Rebalanced Gatling (6 dmg / 5 poise every 9f + 14f cooldown after!)
                {
                    hide_arm();
                    int f = ((34 - l_tm) / 4) % 4;
                    if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 4 + f); luffy.set_horizontal_flip(false); }
                    else if(dir == Facing::UP) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 12 + f); luffy.set_horizontal_flip(false); }
                    else { luffy.set_item(bn::sprite_items::luffy_combat_side, 4 + f); luffy.set_horizontal_flip(dir == Facing::LEFT); }
                    luffy.set_scale((tick & 2) ? bn::fixed(1.06) : bn::fixed(0.98), (tick & 2) ? bn::fixed(0.96) : bn::fixed(1.04));

                    if((l_tm % 9 == 0) && m_st != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 30 : (dir == Facing::LEFT ? -30 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 26 : (dir == Facing::UP ? -26 : 0);
                        if(abs_fx((lx + rx) - mx) < 30 && abs_fx((ly + ry) - my) < 28)
                        {
                            m_hp -= (m_st == 4) ? 9 : 6;
                            m_poise -= 5; m_flash = 4; shake = 2;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                            vfx.set_position(mx + ((tick & 4) ? 6 : -6), my + ((tick & 2) ? -4 : 4));
                            vfx_t = 5;
                        }
                    }
                }
                else if(l_st == 3) // 360 Whip Spin (18 dmg / 28 poise + knockback!)
                {
                    hide_arm();
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 8 + (((22 - l_tm) / 6) % 2));
                    luffy.set_scale(bn::fixed(1.10), bn::fixed(0.94));
                    if(!l_hit && l_tm <= 14 && m_st != 5 && abs_fx(lx - mx) < 44 && abs_fx(ly - my) < 40)
                    {
                        l_hit = true;
                        m_hp -= (m_st == 4) ? 26 : 18;
                        m_poise -= 28; m_flash = 6; hitstop = 3; shake = 6;
                        bn::fixed kb = (mx >= lx) ? 18 : -18;
                        if(map_box_walkable(COLL_SHELLS_ARENA, (mx + kb).integer(), (my + 10).integer(), 8, 5)) mx += kb;
                    }
                }
                else if(l_st == 4) // Stretch Dash
                {
                    hide_arm();
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 10);
                    luffy.set_scale(bn::fixed(1.14), bn::fixed(0.88));
                    bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(3.0) : (dir == Facing::LEFT ? bn::fixed(-3.0) : 0);
                    bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.6) : (dir == Facing::UP ? bn::fixed(-2.6) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                }
                else if(l_st == 5)
                {
                    hide_arm();
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 12 + ((16 - l_tm) / 8));
                    luffy.set_scale(bn::fixed(0.92), bn::fixed(1.08));
                }

                if(l_tm <= 0)
                {
                    if(l_st == 2) l_cd = 14; // Recovery cooldown after Gatling spam!
                    else if(l_st == 1 || l_st == 3) l_cd = 6;
                    l_st = 0; luffy.set_scale(1, 1); hide_arm();
                }
            }

            // Soft Body-Push Separation so Luffy & Morgan NEVER clip inside each other!
            if(m_st != 5 && abs_fx(lx - mx) < 22 && abs_fx(ly - my) < 18)
            {
                bn::fixed push_x = (lx <= mx) ? bn::fixed(-1.6) : bn::fixed(1.6);
                bn::fixed push_y = (ly <= my) ? bn::fixed(-1.0) : bn::fixed(1.0);
                if(map_box_walkable(COLL_SHELLS_ARENA, (lx + push_x).integer(), (ly + 10).integer(), 6, 4)) lx += push_x;
                if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + push_y + 10).integer(), 6, 4)) ly += push_y;
            }

            luffy.set_position(lx, ly);
            luffy.set_visible((l_inv == 0) || ((l_inv & 2) == 0));

            if(!p2 && m_hp <= m_max / 2 && m_hp > 0)
            {
                p2 = true;
                meat_active = true;
                meat_x = (mx >= 0) ? bn::fixed(-56) : bn::fixed(56);
                meat_y = -52;
                meat.set_visible(true);
                meat.set_position(meat_x, meat_y);
                set_banner("TYRANT PHASE 2! GRAB THE MEAT!");
                banner_hold = 85;
            }

            if(meat_active)
            {
                meat.set_y(meat_y + ((tick / 12) % 3));
                meat.set_z_order(-(meat_y.integer() + 8));
                if(abs_fx(lx - meat_x) < 22 && abs_fx(ly - meat_y) < 22)
                {
                    meat_active = false;
                    meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 35);
                    set_banner("BONE-IN MEAT! +35 HP!");
                    banner_hold = 65;
                }
            }

            if(m_poise <= 0 && m_st < 4 && m_hp > 0)
            {
                m_st = 4; m_tm = 84; m_poise = m_max_poise;
                hide_ground_fx(); hitstop = 4; shake = 8;
                set_banner("MORGAN STAGGERED! 1.4x DMG!");
                banner_hold = 84;
            }

            if(m_hp <= 0 && m_st != 5)
            {
                m_hp = 0; m_st = 5;
                m_pal.set_fade_intensity(0);
                morgan.set_scale(1, 1);
                hide_arm(); hide_ground_fx();
                update_bar(m_hp_bar, 0, m_max, UI_HP_BOSS_BASE);
                morgan.set_item(bn::sprite_items::morgan_boss, 15);
                set_banner("AXE-HAND MORGAN DEFEATED!");
                stats.hp_left = l_hp;
                stats.parries = parry_count;
                stats.seconds = max_i(1, tick / 60);
                prog.morgan_cleared = true;
                wait_frames(80);
                fade_out();
                return GameState::VICTORY_SCREEN;
            }

            // MORGAN CANON MELEE BOSS AI (0=Cleave, 1=Lunge Chop, 2=Diagonal Ground-Splitter, 3=360 Anti-Hug Spin!)
            if(m_st == 0)
            {
                hide_ground_fx();
                bn::fixed spd = p2 ? bn::fixed(1.1) : bn::fixed(0.88);
                bn::fixed dmx = lx - mx, dmy = ly - my;
                bn::fixed step_x = (dmx > 12) ? spd : ((dmx < -12) ? -spd : bn::fixed(0));
                bn::fixed step_y = (dmy > 10) ? spd : ((dmy < -10) ? -spd : bn::fixed(0));
                if(map_box_walkable(COLL_SHELLS_ARENA, (mx + step_x).integer(), (my + 10).integer(), 8, 5)) mx += step_x;
                if(map_box_walkable(COLL_SHELLS_ARENA, mx.integer(), (my + step_y + 10).integer(), 8, 5)) my += step_y;

                int mcol = WALK_SEQ[(++m_wt / 10) & 3];
                if(abs_fx(dmx) >= abs_fx(dmy)) { morgan.set_item(bn::sprite_items::morgan_boss, 8 + mcol); morgan.set_horizontal_flip(dmx < 0); }
                else { morgan.set_item(bn::sprite_items::morgan_boss, (dmy >= 0 ? 0 : 4) + mcol); morgan.set_horizontal_flip(false); }
                apply_breath(morgan, tick, 14);

                if(--m_tm <= 0 && abs_fx(dmx) < 78 && abs_fx(dmy) < 52)
                {
                    m_st = 1;
                    // If Luffy is hugging Morgan closely, punish with 360 Tyrant Spin Cleave!
                    bool hugging = (abs_fx(dmx) < 34 && abs_fx(dmy) < 28);
                    m_mv = hugging ? 3 : (tick % 3);
                    m_tm = (m_mv == 3) ? (p2 ? 24 : 30) : (p2 ? 28 : 36);
                    m_hit = false;
                    m_lock_left = (lx < mx);
                    m_diag_sy = (ly > my + 10) ? 7 : ((ly < my - 10) ? -7 : 0);
                    morgan.set_item(bn::sprite_items::morgan_boss, 12);
                    morgan.set_horizontal_flip(m_lock_left);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_ALERT);
                    // Clamp alert Y so it NEVER overlaps the top HP plate!
                    bn::fixed alert_y = clamp_fx(my - 30, cy - 36, cy + 50);
                    vfx.set_position(mx, alert_y);
                    vfx_t = 16;
                    if(banner_hold == 0)
                    {
                        set_banner(m_mv == 3 ? "TYRANT SPIN CLEAVE! PARRY [L]!" :
                                   (m_mv == 2 ? "GROUND-SPLITTER! PARRY [L]!" :
                                   (m_mv == 1 ? "LUNGE CHOP! PARRY [L]!" : "HEAVY AXE CLEAVE!")));
                        banner_hold = 35;
                    }
                }
            }
            else if(m_st == 1) // Telegraph windup
            {
                int total_w = (m_mv == 3) ? (p2 ? 24 : 30) : (p2 ? 28 : 36);
                if(m_tm > (total_w * 45) / 100)
                {
                    m_lock_left = (lx < mx);
                    m_diag_sy = (ly > my + 10) ? 7 : ((ly < my - 10) ? -7 : 0);
                }
                morgan.set_item(bn::sprite_items::morgan_boss, 12);
                morgan.set_horizontal_flip(m_lock_left);
                morgan.set_scale(bn::fixed(0.95), bn::fixed(1.07));

                int dir_s = m_lock_left ? -1 : 1;
                if(m_mv == 3)
                {
                    // 4 surrounding danger circles for 360 Spin Cleave!
                    const int ox[4] = {-28, 28, 0, 0};
                    const int oy[4] = {12, 12, -8, 28};
                    for(int i = 0; i < 4; ++i)
                    {
                        bool show = ((tick / 3) % 2 == 0);
                        ground_fx[i].set_visible(show);
                        if(show)
                        {
                            ground_fx[i].set_item(bn::sprite_items::ui_fx, UI_DANGER);
                            ground_fx[i].set_position(mx + ox[i], my + oy[i]);
                            ground_fx[i].set_z_order(180);
                        }
                    }
                }
                else
                {
                    int count = (m_mv == 2) ? 4 : 2;
                    for(int i = 0; i < 4; ++i)
                    {
                        bool show = (i < count) && ((tick / 4) % 2 == 0);
                        ground_fx[i].set_visible(show);
                        if(show)
                        {
                            ground_fx[i].set_item(bn::sprite_items::ui_fx, UI_DANGER);
                            ground_fx[i].set_position(mx + dir_s * (22 + i * 18), my + 16 + i * m_diag_sy);
                            ground_fx[i].set_z_order(180);
                        }
                    }
                }

                if(--m_tm <= 0)
                {
                    m_st = 2; m_tm = 16;
                    morgan.set_item(bn::sprite_items::morgan_boss, 13);
                    morgan.set_scale(bn::fixed(1.09), bn::fixed(0.93));
                    shake = (m_mv >= 2) ? 9 : 5;
                }
            }
            else if(m_st == 2) // Active Melee Swing (Hyper-armor!)
            {
                int dir_s = m_lock_left ? -1 : 1;
                if(m_mv == 1)
                {
                    bn::fixed lx_step = dir_s * bn::fixed(2.5);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (mx + lx_step).integer(), (my + 10).integer(), 8, 5)) mx += lx_step;
                }
                else if(m_mv == 3)
                {
                    morgan.set_horizontal_flip((m_tm / 4) % 2 == 0);
                }

                if(m_mv == 2)
                {
                    int prog_idx = min_i(4, 1 + (16 - m_tm) / 3);
                    for(int i = 0; i < 4; ++i)
                    {
                        bool show = (i < prog_idx);
                        ground_fx[i].set_visible(show);
                        if(show)
                        {
                            ground_fx[i].set_item(bn::sprite_items::ui_fx, UI_CRACK);
                            ground_fx[i].set_position(mx + dir_s * (22 + i * 18), my + 16 + i * m_diag_sy);
                            ground_fx[i].set_z_order(175);
                        }
                    }
                }
                else hide_ground_fx();

                if(!m_hit && l_inv == 0)
                {
                    bool hit_zone = false;
                    if(m_mv == 3)
                    {
                        hit_zone = (abs_fx(lx - mx) < 46 && abs_fx(ly - my) < 38);
                    }
                    else
                    {
                        bool in_front = (m_lock_left ? (lx <= mx + 14) : (lx >= mx - 14));
                        bn::fixed rx = (m_mv == 2) ? 88 : 48;
                        bn::fixed ry = (m_mv == 2) ? 36 : 34;
                        hit_zone = in_front && abs_fx(lx - mx) < rx && abs_fx(ly - my) < ry;
                    }

                    if(hit_zone)
                    {
                        m_hit = true;
                        if(parry_w > 0)
                        {
                            ++parry_count; m_poise -= 55; hitstop = 4; shake = 7;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_RING);
                            vfx.set_position(lx, ly);
                            vfx_t = 12;
                            set_banner("PERFECT PARRY! +55 POISE!");
                            banner_hold = 50;
                        }
                        else
                        {
                            int dmg = guard ? 7 : ((m_mv >= 2) ? 24 : 18);
                            l_hp -= dmg;
                            l_inv = 32; shake = 8;
                            if(!guard) { l_st = 5; l_tm = 16; hide_arm(); }
                        }
                    }
                }

                if(--m_tm <= 0)
                {
                    m_st = 3; m_tm = p2 ? 32 : 42;
                    morgan.set_item(bn::sprite_items::morgan_boss, 14);
                    morgan.set_scale(1, 1);
                }
            }
            else if(m_st == 3)
            {
                if(m_tm < 20) hide_ground_fx();
                if(--m_tm <= 0) { m_st = 0; m_tm = p2 ? 22 : 34; }
            }
            else if(m_st == 4)
            {
                morgan.set_item(bn::sprite_items::morgan_boss, 14);
                morgan.set_x(mx + ((tick & 2) ? 1 : -1));
                if(--m_tm <= 0) { m_st = 0; m_tm = 24; }
            }

            if(m_st != 4) morgan.set_position(mx, my);

            bn::fixed focus_x = (lx * 2 + mx) / 3;
            bn::fixed focus_y = (ly * 2 + my) / 3 + 6;
            update_camera_512(cam, cx, cy, focus_x, focus_y);
            if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }

            luffy.set_z_order(-(ly.integer() + 14));
            luffy_sh.set_position(lx, ly + 13);
            luffy_sh.set_z_order(-(ly.integer() + 10));
            morgan.set_z_order(-(my.integer() + 26));
            morgan_sh.set_position(mx, my + 25);
            morgan_sh.set_z_order(-(my.integer() + 22));

            if(l_hp <= 0)
            {
                l_hp = 0;
                update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                luffy.set_visible(true);
                luffy.set_scale(1, 1);
                luffy.set_item(bn::sprite_items::luffy_combat_side, 15);
                m_pal.set_fade_intensity(0);
                set_banner("DEFEATED! A:Retry B:Town");
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) { fade_out(); return GameState::SHELLS_TOWN_MORGAN; }
                    if(bn::keypad::b_pressed()) { fade_out(); return GameState::SHELLS_TOWN_EXPLORE; }
                }
            }

            if(banner_hold == 0 && (tick % 20) == 0 && m_st != 4)
            {
                set_banner(p2 ? "TYRANT PHASE 2! PARRY [L]!" : "B:Pistol A:Gatling R:Whip L:Parry");
            }
        }
    }

    // =========================================================================
    // ACT 6: HARDWARE-BG BOUNTY & VICTORY PLAQUE
    // =========================================================================
    GameState run_victory_screen(bn::sprite_text_generator& text_gen, const FightStats& stats, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells.create_bg(0, 0);
        bg.set_priority(3);
        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr luffy_port = bn::sprite_items::port_luffy.create_sprite(-74, -6, 0);
        luffy_port.set_bg_priority(0);
        luffy_port.set_z_order(-450);

        bn::sprite_ptr star_l = bn::sprite_items::ui_fx.create_sprite(-82, -38, UI_STAR_BADGE);
        star_l.set_bg_priority(0);
        star_l.set_z_order(-450);
        bn::sprite_ptr star_r = bn::sprite_items::ui_fx.create_sprite(82, -38, UI_STAR_BADGE);
        star_r.set_bg_priority(0);
        star_r.set_z_order(-450);

        char rank = 'C';
        if(stats.hp_left >= 85 && stats.parries >= 2) rank = 'S';
        else if(stats.hp_left >= 60) rank = 'A';
        else if(stats.hp_left >= 30) rank = 'B';

        char stat_line[48];
        int p = append_str(stat_line, 0, "RANK ");
        stat_line[p++] = rank;
        stat_line[p] = '\0';
        p = append_str(stat_line, p, "  PARRY:");
        append_int(stat_line, p, stats.parries);

        char time_line[48];
        p = append_str(time_line, 0, "TIME:");
        p = append_int(time_line, p, stats.seconds);
        p = append_str(time_line, p, "s HP:");
        append_int(time_line, p, stats.hp_left);

        bn::vector<bn::sprite_ptr, 64> hud;
        text_gen.set_center_alignment();
        text_gen.generate(0, -38, "SHELLS TOWN CLEAR!", hud);
        text_gen.set_left_alignment();
        text_gen.generate(-44, -18, stat_line, hud);
        text_gen.generate(-44, -2, time_line, hud);
        text_gen.generate(-44, 14, "NEXT: ALVIDA & COBY!", hud);
        text_gen.set_center_alignment();
        text_gen.generate(0, 38, "A:Rematch   B:Open Sea", hud);
        fade_in();

        int tick = 0;
        while(true)
        {
            bn::core::update();
            ++tick;
            star_l.set_y(-38 + ((tick / 14) % 2));
            star_r.set_y(-38 + ((tick / 14) % 2));

            if(bn::keypad::a_pressed() || bn::keypad::start_pressed())
            {
                fade_out();
                return GameState::SHELLS_TOWN_MORGAN;
            }
            if(bn::keypad::b_pressed())
            {
                prog.spawn_sea_at_shells = true;
                set_sea_spawn_near_island(prog, 2, 72, 84); // Spawn off Shells Town Harbor!
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }
        }
    }
}

int main()
{
    bn::core::init();
    bn::bg_palettes::set_transparent_color(bn::colors::black);
    bn::sprite_text_generator text_gen(common::variable_8x16_sprite_font);
    text_gen.set_bg_priority(0);
    text_gen.set_z_order(-500);

    GameState state = GameState::FOOSHA_VILLAGE;
    FightStats stats = {120, 0, 1};
    WorldProgress prog = {false, false, false, bn::fixed(340), bn::fixed(-700), 76, 2, false};

    while(true)
    {
        switch(state)
        {
            case GameState::FOOSHA_VILLAGE:
                state = run_foosha_village(text_gen, prog);
                break;
            case GameState::SEA_KING_MINIGAME:
                state = run_sea_king_minigame(text_gen, prog);
                break;
            case GameState::EAST_BLUE_SAILING:
                state = run_east_blue_sailing(text_gen, prog);
                break;
            case GameState::WORLD_SEA_CHART:
                state = run_world_sea_chart(text_gen, prog);
                break;
            case GameState::SHELLS_TOWN_EXPLORE:
                state = run_shells_town_explore(text_gen, prog);
                break;
            case GameState::SHELLS_TOWN_MORGAN:
                state = run_shells_town_morgan(text_gen, stats, prog);
                break;
            case GameState::VICTORY_SCREEN:
                state = run_victory_screen(text_gen, stats, prog);
                break;
            default:
                state = GameState::FOOSHA_VILLAGE;
                break;
        }
    }
}
// === END OF FULL ONE PIECE WORLD MAP MAIN.CPP ===
