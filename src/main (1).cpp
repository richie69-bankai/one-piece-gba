#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_fixed.h"
#include "bn_vector.h"
#include "bn_sprite_ptr.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_text_generator.h"

#include "common_variable_8x16_sprite_font.h"

#include "bn_sprite_items_luffy_walk.h"
#include "bn_sprite_items_luffy_combat_side.h"
#include "bn_sprite_items_luffy_combat_ud.h"
#include "bn_sprite_items_morgan_boss.h"
#include "bn_sprite_items_foosha_npcs.h"
#include "bn_sprite_items_boat_props.h"
#include "bn_sprite_items_sea_king.h"

#include "bn_regular_bg_items_bg_foosha.h"
#include "bn_regular_bg_items_bg_ocean.h"
#include "bn_regular_bg_items_bg_overworld.h"
#include "bn_regular_bg_items_bg_shells.h"

namespace
{
    enum class GameState { FOOSHA_PORT, SEA_KING_MINIGAME, EAST_BLUE_SAILING, SHELLS_TOWN_MORGAN };
    enum class Facing { DOWN = 0, UP = 1, RIGHT = 2, LEFT = 3 };

    struct DialogLine { int portrait_idx; const char* speaker; const char* text; };

    constexpr int WALK_SEQ[4] = {1, 2, 3, 2};
    constexpr int TICKS_PER_WALK_FRAME = 8;

    bn::fixed clamp_fx(bn::fixed v, bn::fixed lo, bn::fixed hi) { return (v < lo) ? lo : ((v > hi) ? hi : v); }
    bn::fixed abs_fx(bn::fixed v) { return (v < 0) ? -v : v; }
    int min_i(int a, int b) { return (a < b) ? a : b; }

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

    void set_luffy_walk(bn::sprite_ptr& spr, Facing dir, int col)
    {
        int row = (dir == Facing::DOWN) ? 0 : ((dir == Facing::UP) ? 1 : 2);
        spr.set_item(bn::sprite_items::luffy_walk, row * 4 + col);
        spr.set_horizontal_flip(dir == Facing::LEFT);
    }

    // ACT 1: FOOSHA VILLAGE PORT
    GameState run_foosha_port(bn::sprite_text_generator& text_gen)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_foosha.create_bg(0, 0);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(24, 16, 0);
        bn::sprite_ptr makino = bn::sprite_items::foosha_npcs.create_sprite(56, -12, 0);
        bn::sprite_ptr woop = bn::sprite_items::foosha_npcs.create_sprite(20, -18, 4);
        bn::sprite_ptr dadan = bn::sprite_items::foosha_npcs.create_sprite(64, 24, 8);
        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-92, 22, 4);
        bn::sprite_ptr portrait = bn::sprite_items::foosha_npcs.create_sprite(-96, 56, 12);
        portrait.set_visible(false);
        portrait.set_z_order(-10);

        bn::vector<bn::sprite_ptr, 64> hud;
        const DialogLine farewell[] = {
            {13, "MAKINO:", "Be careful out there, Luffy!"},
            {14, "WOOP SLAP:", "Don't get yourself killed!"},
            {15, "DADAN:", "Sniff... Just set sail brat!"},
            {12, "LUFFY:", "I'm gonna be Pirate King!"}
        };

        bn::fixed lx = 24, ly = 16;
        Facing dir = Facing::DOWN;
        int walk_t = 0, walk_s = 0, tick = 0, talk_idx = -1;
        bool talked = false;

        auto show_hud = [&](const char* l1, const char* l2) {
            hud.clear();
            text_gen.set_left_alignment();
            text_gen.generate(-74, 48, l1, hud);
            text_gen.generate(-74, 64, l2, hud);
        };
        show_hud("FOOSHA PORT", "A:Talk  Walk to Boat");

        while(true)
        {
            bn::core::update();
            ++tick;
            boat.set_y(22 + ((tick / 20) % 2));
            makino.set_item(bn::sprite_items::foosha_npcs, (tick / 24) % 2);
            dadan.set_item(bn::sprite_items::foosha_npcs, 8 + ((tick / 30) % 2));

            if(bn::keypad::start_pressed()) return GameState::SEA_KING_MINIGAME;

            if(talk_idx >= 0)
            {
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed())
                {
                    ++talk_idx;
                    if(talk_idx >= 4)
                    {
                        talk_idx = -1;
                        talked = true;
                        portrait.set_visible(false);
                        show_hud("READY TO SAIL!", "Walk left to the boat");
                    }
                    else
                    {
                        portrait.set_item(bn::sprite_items::foosha_npcs, farewell[talk_idx].portrait_idx);
                        show_hud(farewell[talk_idx].speaker, farewell[talk_idx].text);
                    }
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.5); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.5); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                lx = clamp_fx(lx + dx, bn::fixed(-90), bn::fixed(96));
                ly = clamp_fx(ly + dy, bn::fixed(-34), bn::fixed(44));
                if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
            }
            else { walk_t = 0; walk_s = 0; set_luffy_walk(luffy, dir, 0); }
            luffy.set_position(lx, ly);

            if(bn::keypad::a_pressed() && lx > -10)
            {
                talk_idx = 0;
                portrait.set_visible(true);
                portrait.set_item(bn::sprite_items::foosha_npcs, farewell[0].portrait_idx);
                show_hud(farewell[0].speaker, farewell[0].text);
            }

            if(lx <= -74 && ly >= 2 && ly <= 36)
            {
                if(!talked)
                {
                    talk_idx = 0;
                    portrait.set_visible(true);
                    portrait.set_item(bn::sprite_items::foosha_npcs, farewell[0].portrait_idx);
                    show_hud(farewell[0].speaker, farewell[0].text);
                }
                else
                {
                    show_hud("SETTING SAIL!", "To the East Blue!");
                    for(int i = 0; i < 45; ++i)
                    {
                        bn::core::update();
                        boat.set_x(boat.x() - 1);
                        luffy.set_position(boat.x(), boat.y() - 10);
                    }
                    return GameState::SEA_KING_MINIGAME;
                }
            }
        }
    }

    // ACT 2: LORD OF THE COAST (Boat Parry -> Pistol Finisher)
    GameState run_sea_king_minigame(bn::sprite_text_generator& text_gen)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_ocean.create_bg(0, 0);
        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-56, 36, 4);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_combat_side.create_sprite(-56, 22, 11);
        bn::sprite_ptr sea_king = bn::sprite_items::sea_king.create_sprite(56, 8, 0);
        bn::sprite_ptr vfx = bn::sprite_items::boat_props.create_sprite(0, -16, 14);
        vfx.set_visible(false);
        vfx.set_z_order(-10);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto banner = [&](const char* top, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -64, top, hud);
            text_gen.generate(0, 62, bot, hud);
        };

        banner("LORD OF THE COAST!", "ONLY [L] PARRY ON BOAT!");
        for(int i = 0; i < 60; ++i)
        {
            bn::core::update();
            sea_king.set_item(bn::sprite_items::sea_king, (i / 15) % 4);
            boat.set_y(36 + ((i / 15) % 2));
            luffy.set_y(22 + ((i / 15) % 2));
        }

        int tick = 0, parries = 0, state = 0, timer = 75, atk_type = 0, guard_t = 0, shake = 0;
        int target = 3 + (bn::core::current_cpu_usage().data() & 1);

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
            if(bn::keypad::start_pressed()) return GameState::EAST_BLUE_SAILING;

            int bob = (tick / 16) % 2;
            boat.set_item(bn::sprite_items::boat_props, 4 + ((tick / 16) % 4));
            boat.set_y(36 + bob);
            if(shake > 0) { --shake; bg.set_x((shake & 1) ? 3 : -3); } else bg.set_x(0);

            if(guard_t > 0) { --guard_t; luffy.set_item(bn::sprite_items::luffy_combat_side, 11); }
            else if(state != 4) luffy.set_item(bn::sprite_items::luffy_walk, 8);
            luffy.set_position(-56, 22 + bob);

            if(bn::keypad::l_pressed() && state < 3) guard_t = 14;

            if(state == 0)
            {
                sea_king.set_position(56, 8 + bob);
                sea_king.set_item(bn::sprite_items::sea_king, 1 + ((tick / 18) % 3));
                vfx.set_visible(false);
                if(--timer <= 0)
                {
                    state = 1; atk_type = tick & 1; timer = 38;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 14);
                    vfx.set_position(48, -32);
                    banner("INCOMING ATTACK!", "READY [L] PARRY!");
                }
            }
            else if(state == 1)
            {
                int row = (atk_type == 0) ? 4 : 8;
                sea_king.set_item(bn::sprite_items::sea_king, row + ((38 - timer) / 20));
                if(--timer <= 0) { state = 2; timer = 22; vfx.set_visible(false); }
            }
            else if(state == 2)
            {
                int row = (atk_type == 0) ? 4 : 8;
                sea_king.set_item(bn::sprite_items::sea_king, row + 2);
                sea_king.set_x(sea_king.x() - 3);
                --timer;

                if(guard_t > 0 && sea_king.x() < 34)
                {
                    ++parries; shake = 10;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 12);
                    vfx.set_position(-24, 16);
                    sea_king.set_item(bn::sprite_items::sea_king, row + 3);
                    sea_king.set_x(56);

                    if(parries >= target)
                    {
                        state = 3;
                        vfx.set_item(bn::sprite_items::boat_props, 15);
                        vfx.set_position(0, -28);
                        banner("IT'S STUNNED!", "PRESS [B] GOMU PISTOL!");
                    }
                    else { state = 0; timer = 60 + (tick % 35); show_parries(); }
                    wait_frames(12);
                }
                else if(timer <= 0 || sea_king.x() <= -12)
                {
                    shake = 16;
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 12);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 13);
                    vfx.set_position(-32, 24);
                    sea_king.set_x(56);
                    state = 0; timer = 75;
                    banner("MISSED PARRY!", "Time [L] right as it bites!");
                    wait_frames(16);
                }
            }
            else if(state == 3)
            {
                sea_king.set_position(50, 10 + bob);
                sea_king.set_item(bn::sprite_items::sea_king, 12);
                vfx.set_visible((tick / 8) % 2 == 0);
                vfx.set_item(bn::sprite_items::boat_props, 15);
                vfx.set_position(0, -28);

                if(bn::keypad::b_pressed())
                {
                    state = 4;
                    vfx.set_visible(false);
                    banner("GOMU GOMU NO...", "PISTOL!!");
                    for(int f = 0; f < 4; ++f)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_side, f);
                        if(f >= 2) { sea_king.set_item(bn::sprite_items::sea_king, 13); bg.set_x((f & 1) ? 4 : -4); }
                        wait_frames(6);
                    }
                    bg.set_x(0);
                    sea_king.set_item(bn::sprite_items::sea_king, 14);
                    for(int i = 0; i < 45; ++i)
                    {
                        bn::core::update();
                        sea_king.set_position(sea_king.x() + 2, sea_king.y() - 1);
                    }
                    sea_king.set_item(bn::sprite_items::sea_king, 15);
                    banner("SEA KING DEFEATED!", "Sailing to East Blue!");
                    wait_frames(55);
                    return GameState::EAST_BLUE_SAILING;
                }
            }
        }
    }

    // ACT 3: EAST BLUE OPEN-SEA SAILING
    GameState run_east_blue_sailing(bn::sprite_text_generator& text_gen)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_overworld.create_bg(0, 0);
        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-48, 52, 2);
        bn::vector<bn::sprite_ptr, 64> hud;
        text_gen.set_center_alignment();
        text_gen.generate(0, -68, "EAST BLUE SEA", hud);
        text_gen.generate(0, 66, "Sail NE to Shells Town", hud);

        bn::fixed bx = -48, by = 52;
        while(true)
        {
            bn::core::update();
            if(bn::keypad::start_pressed()) return GameState::SHELLS_TOWN_MORGAN;

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.25); boat.set_item(bn::sprite_items::boat_props, 2); boat.set_horizontal_flip(true); }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.25); boat.set_item(bn::sprite_items::boat_props, 2); boat.set_horizontal_flip(false); }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.25); if(dx == 0) { boat.set_item(bn::sprite_items::boat_props, 1); boat.set_horizontal_flip(false); } }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.25); if(dx == 0) { boat.set_item(bn::sprite_items::boat_props, 0); boat.set_horizontal_flip(false); } }

            bx = clamp_fx(bx + dx, bn::fixed(-104), bn::fixed(104));
            by = clamp_fx(by + dy, bn::fixed(-64), bn::fixed(64));
            boat.set_position(bx, by);

            if(bx >= 22 && bx <= 72 && by >= -58 && by <= -18)
            {
                hud.clear();
                text_gen.generate(0, -68, "ARRIVED: SHELLS TOWN!", hud);
                text_gen.generate(0, 66, "153rd Marine Base...", hud);
                wait_frames(55);
                return GameState::SHELLS_TOWN_MORGAN;
            }
        }
    }

    // ACT 4: SHELLS TOWN - BALANCED AXE-HAND MORGAN BOSS
    GameState run_shells_town_morgan(bn::sprite_text_generator& text_gen)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells.create_bg(0, 0);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-60, 12, 8);
        bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(56, 8, 8);
        morgan.set_horizontal_flip(true);
        bn::sprite_ptr vfx = bn::sprite_items::boat_props.create_sprite(0, 0, 12);
        vfx.set_visible(false);
        vfx.set_z_order(-10);

        bn::vector<bn::sprite_ptr, 64> hud;
        bn::fixed lx = -60, ly = 12, mx = 56, my = 8;
        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0;
        int l_st = 0, l_tm = 0, l_inv = 0, parry_w = 0, guard = 0;
        bool l_hit = false;

        int m_hp = 260, m_max = 260, m_poise = 100, m_st = 0, m_tm = 45, m_mv = 0, m_wt = 0;
        bool m_hit = false, p2 = false;
        int shake = 0, vfx_t = 0, tick = 0;

        auto draw_hud = [&](const char* msg) {
            hud.clear();
            text_gen.set_left_alignment();
            char buf[48];
            int p = append_str(buf, 0, "LUFFY ");
            p = append_int(buf, p, l_hp);
            p = append_str(buf, p, "  MORGAN ");
            append_int(buf, p, m_hp);
            text_gen.generate(-112, -68, buf, hud);
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, msg, hud);
        };
        draw_hud("B:Pistol A:Gatling R:Whip L:Parry");

        while(true)
        {
            bn::core::update();
            ++tick;
            if(shake > 0) { --shake; bg.set_x((shake & 1) ? 3 : -3); } else bg.set_x(0);
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(l_inv > 0) --l_inv;
            if(parry_w > 0) --parry_w;

            // LUFFY CONTROL & 4-DIR COMBAT
            if(l_st == 0)
            {
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.5); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.5); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed())
                {
                    parry_w = 10;
                    if(dx != 0 || dy != 0) { l_st = 4; l_tm = 12; l_inv = 12; }
                }
                guard = bn::keypad::l_held() ? 1 : 0;

                if(l_st == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 20; l_hit = false; }
                else if(l_st == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 32; l_hit = false; }
                else if(l_st == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 22; l_hit = false; }
                else if(l_st == 0)
                {
                    if(guard) { luffy.set_item(bn::sprite_items::luffy_combat_side, 11); luffy.set_horizontal_flip(dir == Facing::LEFT); }
                    else if(dx != 0 || dy != 0)
                    {
                        lx = clamp_fx(lx + dx, bn::fixed(-104), bn::fixed(104));
                        ly = clamp_fx(ly + dy, bn::fixed(-34), bn::fixed(52));
                        if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                        set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                    }
                    else { walk_t = 0; walk_s = 0; set_luffy_walk(luffy, dir, 0); }
                }
            }
            else
            {
                if(l_st == 2 && l_tm < 20 && bn::keypad::l_pressed()) { l_st = 4; l_tm = 12; l_inv = 12; }
                --l_tm;

                if(l_st == 1) // 4-Dir Pistol
                {
                    int f = min_i(3, (20 - l_tm) / 5);
                    if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, f); luffy.set_horizontal_flip(false); }
                    else if(dir == Facing::UP) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 8 + f); luffy.set_horizontal_flip(false); }
                    else { luffy.set_item(bn::sprite_items::luffy_combat_side, f); luffy.set_horizontal_flip(dir == Facing::LEFT); }

                    if(!l_hit && l_tm <= 12 && l_tm >= 6 && m_st != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 38 : (dir == Facing::LEFT ? -38 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 36 : (dir == Facing::UP ? -36 : 0);
                        if(abs_fx((lx + rx) - mx) < 34 && abs_fx((ly + ry) - my) < 34)
                        {
                            l_hit = true;
                            m_hp -= (m_st == 4) ? 26 : 18;
                            m_poise -= 22; shake = 6;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::boat_props, 12); vfx.set_position(mx, my); vfx_t = 8;
                        }
                    }
                }
                else if(l_st == 2) // 4-Dir Gatling
                {
                    int f = ((32 - l_tm) / 4) % 4;
                    if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 4 + f); luffy.set_horizontal_flip(false); }
                    else if(dir == Facing::UP) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 12 + f); luffy.set_horizontal_flip(false); }
                    else { luffy.set_item(bn::sprite_items::luffy_combat_side, 4 + f); luffy.set_horizontal_flip(dir == Facing::LEFT); }

                    if((l_tm % 7 == 0) && m_st != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 30 : (dir == Facing::LEFT ? -30 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 28 : (dir == Facing::UP ? -28 : 0);
                        if(abs_fx((lx + rx) - mx) < 32 && abs_fx((ly + ry) - my) < 32) { m_hp -= (m_st == 4) ? 10 : 7; m_poise -= 8; shake = 3; }
                    }
                }
                else if(l_st == 3) // 360 Whip Spin
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 8 + (((22 - l_tm) / 6) % 2));
                    if(!l_hit && l_tm <= 14 && m_st != 5 && abs_fx(lx - mx) < 42 && abs_fx(ly - my) < 40)
                    {
                        l_hit = true; m_hp -= (m_st == 4) ? 20 : 14; m_poise -= 28; shake = 7;
                        mx = clamp_fx(mx + ((mx >= lx) ? 16 : -16), bn::fixed(-92), bn::fixed(92));
                    }
                }
                else if(l_st == 4) // Dash
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 10);
                    bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(3.0) : (dir == Facing::LEFT ? bn::fixed(-3.0) : 0);
                    bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(3.0) : (dir == Facing::UP ? bn::fixed(-3.0) : 0);
                    lx = clamp_fx(lx + ddx, bn::fixed(-104), bn::fixed(104));
                    ly = clamp_fx(ly + ddy, bn::fixed(-34), bn::fixed(52));
                }
                else if(l_st == 5) luffy.set_item(bn::sprite_items::luffy_combat_side, 12 + ((16 - l_tm) / 8));

                if(l_tm <= 0) l_st = 0;
            }
            luffy.set_position(lx, ly);

            // PHASE 2 MEAT HEAL, POISE STAGGER & VICTORY
            if(!p2 && m_hp <= m_max / 2 && m_hp > 0) { p2 = true; l_hp = min_i(l_max, l_hp + 35); draw_hud("PHASE 2! MEAT +35 HP!"); }
            if(m_poise <= 0 && m_st < 4 && m_hp > 0) { m_st = 4; m_tm = 90; m_poise = 100; shake = 10; draw_hud("MORGAN STAGGERED! ATTACK!"); }
            if(m_hp <= 0 && m_st != 5)
            {
                m_hp = 0; m_st = 5;
                morgan.set_item(bn::sprite_items::morgan_boss, 15);
                draw_hud("AXE-HAND MORGAN DEFEATED!");
                wait_frames(120);
                return GameState::FOOSHA_PORT;
            }

            // MORGAN CANON MELEE BOSS AI
            if(m_st == 0)
            {
                bn::fixed spd = p2 ? bn::fixed(0.95) : bn::fixed(0.75);
                bn::fixed dmx = lx - mx, dmy = ly - my;
                if(dmx > 8) mx += spd; else if(dmx < -8) mx -= spd;
                if(dmy > 6) my += spd; else if(dmy < -6) my -= spd;
                mx = clamp_fx(mx, bn::fixed(-92), bn::fixed(92));
                my = clamp_fx(my, bn::fixed(-30), bn::fixed(48));

                int mcol = WALK_SEQ[(++m_wt / 10) & 3];
                if(abs_fx(dmx) >= abs_fx(dmy)) { morgan.set_item(bn::sprite_items::morgan_boss, 8 + mcol); morgan.set_horizontal_flip(dmx < 0); }
                else { morgan.set_item(bn::sprite_items::morgan_boss, (dmy >= 0 ? 0 : 4) + mcol); morgan.set_horizontal_flip(false); }

                if(--m_tm <= 0 && abs_fx(dmx) < 62 && abs_fx(dmy) < 42)
                {
                    m_st = 1; m_mv = tick % 3; m_tm = p2 ? 30 : 38; m_hit = false;
                    morgan.set_item(bn::sprite_items::morgan_boss, 12);
                    morgan.set_horizontal_flip(lx < mx);
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::boat_props, 14); vfx.set_position(mx, my - 30); vfx_t = 18;
                }
            }
            else if(m_st == 1)
            {
                morgan.set_item(bn::sprite_items::morgan_boss, 12);
                if(--m_tm <= 0) { m_st = 2; m_tm = 14; morgan.set_item(bn::sprite_items::morgan_boss, 13); shake = (m_mv == 2) ? 10 : 5; }
            }
            else if(m_st == 2)
            {
                if(m_mv == 1) mx = clamp_fx(mx + ((lx >= mx) ? bn::fixed(2.2) : bn::fixed(-2.2)), bn::fixed(-92), bn::fixed(92));
                if(!m_hit && l_inv == 0)
                {
                    bn::fixed rx = (m_mv == 2) ? 58 : 42, ry = (m_mv == 2) ? 32 : 34;
                    if(abs_fx(lx - mx) < rx && abs_fx(ly - my) < ry)
                    {
                        m_hit = true;
                        if(parry_w > 0)
                        {
                            m_poise -= 45; shake = 8;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::boat_props, 12); vfx.set_position(lx, ly); vfx_t = 12;
                            draw_hud("PERFECT PARRY! +45 POISE");
                        }
                        else
                        {
                            l_hp -= guard ? 6 : (m_mv == 2 ? 22 : 16);
                            l_inv = 32; shake = 8;
                            if(!guard) { l_st = 5; l_tm = 16; }
                        }
                    }
                }
                if(--m_tm <= 0) { m_st = 3; m_tm = p2 ? 36 : 44; morgan.set_item(bn::sprite_items::morgan_boss, 14); }
            }
            else if(m_st == 3)
            {
                if(--m_tm <= 0) { m_st = 0; m_tm = p2 ? 28 : 40; }
            }
            else if(m_st == 4)
            {
                morgan.set_item(bn::sprite_items::morgan_boss, 14);
                morgan.set_x(mx + ((tick & 2) ? 1 : -1));
                if(--m_tm <= 0) { m_st = 0; m_tm = 30; }
            }

            if(m_st != 4) morgan.set_position(mx, my);

            if(l_hp <= 0)
            {
                l_hp = 0;
                luffy.set_item(bn::sprite_items::luffy_combat_side, 15);
                draw_hud("DEFEATED! PRESS A TO RETRY");
                while(!bn::keypad::a_pressed() && !bn::keypad::start_pressed()) bn::core::update();
                return GameState::SHELLS_TOWN_MORGAN;
            }

            if((tick % 12) == 0 && m_st != 4)
            {
                draw_hud(p2 ? "TYRANT PHASE 2! PARRY [L]!" : "B:Pistol A:Gatling R:Whip L:Parry");
            }
        }
    }
}

int main()
{
    bn::core::init();
    bn::sprite_text_generator text_gen(common::variable_8x16_sprite_font);
    text_gen.set_z_order(-20);

    GameState state = GameState::FOOSHA_PORT;
    while(true)
    {
        switch(state)
        {
            case GameState::FOOSHA_PORT: state = run_foosha_port(text_gen); break;
            case GameState::SEA_KING_MINIGAME: state = run_sea_king_minigame(text_gen); break;
            case GameState::EAST_BLUE_SAILING: state = run_east_blue_sailing(text_gen); break;
            case GameState::SHELLS_TOWN_MORGAN: state = run_shells_town_morgan(text_gen); break;
        }
        wait_frames(15);
    }
}
// === END OF MAIN.CPP ===
