#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_math.h"
#include "bn_fixed.h"
#include "bn_vector.h"
#include "bn_string_view.h"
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
    enum class GameState
    {
        FOOSHA_PORT,
        SEA_KING_MINIGAME,
        EAST_BLUE_SAILING,
        SHELLS_TOWN_MORGAN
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
        int portrait_idx;
        const char* speaker;
        const char* text;
    };

    constexpr int WALK_SEQ[4] = {1, 2, 3, 2};
    constexpr int TICKS_PER_WALK_FRAME = 8;

    void wait_frames(int frames)
    {
        for(int i = 0; i < frames; ++i)
        {
            bn::core::update();
        }
    }

    int append_str(char* dst, int pos, const char* src)
    {
        while(*src && pos < 46)
        {
            dst[pos++] = *src++;
        }
        dst[pos] = '\0';
        return pos;
    }

    int append_int(char* dst, int pos, int val)
    {
        if(val < 0)
        {
            if(pos < 46) dst[pos++] = '-';
            val = -val;
        }
        char tmp[12];
        int len = 0;
        do
        {
            tmp[len++] = char('0' + (val % 10));
            val /= 10;
        } while(val > 0 && len < 12);

        for(int i = len - 1; i >= 0 && pos < 46; --i)
        {
            dst[pos++] = tmp[i];
        }
        dst[pos] = '\0';
        return pos;
    }

    void set_luffy_walk_frame(bn::sprite_ptr& spr, Facing dir, int col)
    {
        int row = 0;
        bool hflip = false;
        if(dir == Facing::DOWN) row = 0;
        else if(dir == Facing::UP) row = 1;
        else if(dir == Facing::RIGHT) { row = 2; hflip = false; }
        else { row = 2; hflip = true; }

        spr.set_item(bn::sprite_items::luffy_walk, row * 4 + col);
        spr.set_horizontal_flip(hflip);
    }

    // ================================================================
    // ACT 1: FOOSHA VILLAGE PORT (Explore, Talk to NPCs, Board Boat)
    // ================================================================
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

        bn::vector<bn::sprite_ptr, 48> hud_text;

        const DialogLine farewell[] = {
            {13, "MAKINO:", "Be careful out there, Luffy!"},
            {14, "WOOP SLAP:", "Don't get yourself killed!"},
            {15, "DADAN:", "Sniff... Just set sail brat!"},
            {12, "LUFFY:", "I'm gonna be Pirate King!"}
        };

        bn::fixed lx = 24, ly = 16;
        Facing dir = Facing::DOWN;
        int walk_timer = 0;
        int walk_step = 0;
        int tick = 0;

        bool talked_all = false;
        int talk_idx = -1;

        auto refresh_hud = [&](const char* line1, const char* line2) {
            hud_text.clear();
            text_gen.set_left_alignment();
            text_gen.generate(-74, 48, line1, hud_text);
            text_gen.generate(-74, 64, line2, hud_text);
        };

        refresh_hud("FOOSHA PORT", "A:Talk  Walk to Boat");

        while(true)
        {
            bn::core::update();
            ++tick;

            // Gentle NPC idle waving & boat bobbing
            boat.set_y(22 + ((tick / 20) % 2));
            makino.set_item(bn::sprite_items::foosha_npcs, (tick / 24) % 2);
            dadan.set_item(bn::sprite_items::foosha_npcs, 8 + ((tick / 30) % 2));

            if(bn::keypad::start_pressed())
            {
                return GameState::SEA_KING_MINIGAME;
            }

            if(talk_idx >= 0)
            {
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed())
                {
                    ++talk_idx;
                    if(talk_idx >= 4)
                    {
                        talk_idx = -1;
                        talked_all = true;
                        portrait.set_visible(false);
                        refresh_hud("READY TO SAIL!", "Walk left to the boat");
                    }
                    else
                    {
                        portrait.set_item(bn::sprite_items::foosha_npcs, farewell[talk_idx].portrait_idx);
                        refresh_hud(farewell[talk_idx].speaker, farewell[talk_idx].text);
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
                lx = bn::clamp(lx + dx, bn::fixed(-90), bn::fixed(96));
                ly = bn::clamp(ly + dy, bn::fixed(-34), bn::fixed(44));
                ++walk_timer;
                if(walk_timer >= TICKS_PER_WALK_FRAME)
                {
                    walk_timer = 0;
                    walk_step = (walk_step + 1) & 3;
                }
                set_luffy_walk_frame(luffy, dir, WALK_SEQ[walk_step]);
            }
            else
            {
                walk_timer = 0;
                walk_step = 0;
                set_luffy_walk_frame(luffy, dir, 0);
            }

            luffy.set_position(lx, ly);

            // Press A near any villager to trigger farewell scene
            if(bn::keypad::a_pressed() && lx > -10)
            {
                talk_idx = 0;
                portrait.set_visible(true);
                portrait.set_item(bn::sprite_items::foosha_npcs, farewell[0].portrait_idx);
                refresh_hud(farewell[0].speaker, farewell[0].text);
            }

            // Board the boat at the left tip of the pier
            if(lx <= -74 && ly >= 2 && ly <= 36)
            {
                if(!talked_all)
                {
                    talk_idx = 0;
                    portrait.set_visible(true);
                    portrait.set_item(bn::sprite_items::foosha_npcs, farewell[0].portrait_idx);
                    refresh_hud(farewell[0].speaker, farewell[0].text);
                }
                else
                {
                    refresh_hud("SETTING SAIL!", "To the East Blue!");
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

    // ================================================================
    // ACT 2: LORD OF THE COAST MINIGAME (Boat Parry -> Pistol Finisher)
    // ================================================================
    GameState run_sea_king_minigame(bn::sprite_text_generator& text_gen)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_ocean.create_bg(0, 0);

        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-56, 36, 4);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_combat_side.create_sprite(-56, 22, 11);
        bn::sprite_ptr sea_king = bn::sprite_items::sea_king.create_sprite(56, 8, 0);
        bn::sprite_ptr vfx = bn::sprite_items::boat_props.create_sprite(0, -16, 14);
        vfx.set_visible(false);
        vfx.set_z_order(-10);

        bn::vector<bn::sprite_ptr, 48> hud_text;
        text_gen.set_center_alignment();

        auto show_banner = [&](const char* top_msg, const char* bot_msg) {
            hud_text.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -64, top_msg, hud_text);
            text_gen.generate(0, 62, bot_msg, hud_text);
        };

        // Sea King emerge intro
        show_banner("LORD OF THE COAST!", "ONLY [L] PARRY ON BOAT!");
        for(int i = 0; i < 60; ++i)
        {
            bn::core::update();
            sea_king.set_item(bn::sprite_items::sea_king, (i / 15) % 4);
            boat.set_y(36 + ((i / 15) % 2));
            luffy.set_y(22 + ((i / 15) % 2));
        }

        int tick = 0;
        int parries = 0;
        int parries_target = 3 + (bn::core::current_cpu_usage().data() & 1); // 3 or 4 parries
        int state = 0; // 0=idle, 1=telegraph, 2=lunge(parry window), 3=stunned(pistol!), 4=ko
        int timer = 75;
        int attack_type = 0; // 0=Jaw Bite, 1=Wave Slam
        int luffy_guard_timer = 0;
        int shake_timer = 0;

        auto update_status = [&]() {
            char line[48];
            int p = 0;
            p = append_str(line, p, "PARRIES: ");
            p = append_int(line, p, parries);
            p = append_str(line, p, " / ");
            append_int(line, p, parries_target);
            show_banner(line, "Press [L] when ! flashes");
        };

        update_status();

        while(true)
        {
            bn::core::update();
            ++tick;

            if(bn::keypad::start_pressed())
            {
                return GameState::EAST_BLUE_SAILING;
            }

            // Boat rocking on ocean waves
            int boat_frame = 4 + ((tick / 16) % 4);
            int bob = (tick / 16) % 2;
            boat.set_item(bn::sprite_items::boat_props, boat_frame);
            boat.set_y(36 + bob);

            if(shake_timer > 0)
            {
                --shake_timer;
                bg.set_x((shake_timer & 1) ? 3 : -3);
            }
            else
            {
                bg.set_x(0);
            }

            if(luffy_guard_timer > 0)
            {
                --luffy_guard_timer;
                luffy.set_item(bn::sprite_items::luffy_combat_side, 11); // Guard
            }
            else if(state != 4)
            {
                luffy.set_item(bn::sprite_items::luffy_walk, 8); // Ready facing right
            }
            luffy.set_position(-56, 22 + bob);

            if(bn::keypad::l_pressed() && state < 3)
            {
                luffy_guard_timer = 14;
            }

            if(state == 0)
            {
                sea_king.set_position(56, 8 + bob);
                sea_king.set_item(bn::sprite_items::sea_king, 1 + ((tick / 18) % 3));
                vfx.set_visible(false);
                --timer;
                if(timer <= 0)
                {
                    state = 1;
                    attack_type = (tick & 1);
                    timer = 38;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 14); // ! warning
                    vfx.set_position(48, -32);
                    show_banner("INCOMING ATTACK!", "READY [L] PARRY!");
                }
            }
            else if(state == 1)
            {
                // Telegraph pose
                int base_row = (attack_type == 0) ? 4 : 8;
                sea_king.set_item(bn::sprite_items::sea_king, base_row + ((38 - timer) / 20));
                --timer;
                if(timer <= 0)
                {
                    state = 2;
                    timer = 22; // Generous GBA parry window
                    vfx.set_visible(false);
                }
            }
            else if(state == 2)
            {
                // Lunge toward boat
                int base_row = (attack_type == 0) ? 4 : 8;
                sea_king.set_item(bn::sprite_items::sea_king, base_row + 2);
                sea_king.set_x(sea_king.x() - 3);
                --timer;

                if(luffy_guard_timer > 0 && sea_king.x() < 34)
                {
                    // PERFECT PARRY!
                    ++parries;
                    shake_timer = 10;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 12); // Parry Ring
                    vfx.set_position(-24, 16);
                    sea_king.set_item(bn::sprite_items::sea_king, base_row + 3);
                    sea_king.set_x(56);

                    if(parries >= parries_target)
                    {
                        state = 3;
                        timer = 240;
                        vfx.set_item(bn::sprite_items::boat_props, 15); // PUNCH [B]
                        vfx.set_position(0, -28);
                        show_banner("IT'S STUNNED!", "PRESS [B] GOMU PISTOL!");
                    }
                    else
                    {
                        state = 0;
                        timer = 60 + (tick % 35);
                        update_status();
                    }
                    wait_frames(12);
                }
                else if(timer <= 0 || sea_king.x() <= -12)
                {
                    // Boat took a splash hit; recover & retry
                    shake_timer = 16;
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 12);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 13); // Splash
                    vfx.set_position(-32, 24);
                    sea_king.set_x(56);
                    state = 0;
                    timer = 75;
                    show_banner("MISSED PARRY!", "Time [L] right as it bites!");
                    wait_frames(16);
                }
            }
            else if(state == 3)
            {
                // Stunned: waiting for Gomu Gomu no Pistol [B]!
                sea_king.set_position(50, 10 + bob);
                sea_king.set_item(bn::sprite_items::sea_king, 12); // Dizzy stars
                vfx.set_visible((tick / 8) % 2 == 0);
                vfx.set_item(bn::sprite_items::boat_props, 15);
                vfx.set_position(0, -28);

                if(bn::keypad::b_pressed())
                {
                    state = 4;
                    vfx.set_visible(false);
                    show_banner("GOMU GOMU NO...", "PISTOL!!");
                    for(int f = 0; f < 4; ++f)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_side, f);
                        if(f >= 2)
                        {
                            sea_king.set_item(bn::sprite_items::sea_king, 13); // Punched!
                            bg.set_x((f & 1) ? 4 : -4);
                        }
                        wait_frames(6);
                    }
                    bg.set_x(0);

                    // Launch Sea King flying out of the ocean
                    sea_king.set_item(bn::sprite_items::sea_king, 14);
                    for(int i = 0; i < 45; ++i)
                    {
                        bn::core::update();
                        sea_king.set_position(sea_king.x() + 2, sea_king.y() - 1);
                    }
                    sea_king.set_item(bn::sprite_items::sea_king, 15);
                    show_banner("SEA KING DEFEATED!", "Sailing to East Blue!");
                    wait_frames(55);
                    return GameState::EAST_BLUE_SAILING;
                }
            }
        }
    }

    // ================================================================
    // ACT 3: EAST BLUE OPEN-SEA SAILING (Dawn Island -> Shells Town)
    // ================================================================
    GameState run_east_blue_sailing(bn::sprite_text_generator& text_gen)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_overworld.create_bg(0, 0);
        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-48, 52, 2);

        bn::vector<bn::sprite_ptr, 48> hud_text;
        text_gen.set_center_alignment();
        text_gen.generate(0, -68, "EAST BLUE SEA", hud_text);
        text_gen.generate(0, 66, "Sail NE to Shells Town", hud_text);

        bn::fixed bx = -48, by = 52;

        while(true)
        {
            bn::core::update();

            if(bn::keypad::start_pressed())
            {
                return GameState::SHELLS_TOWN_MORGAN;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held())
            {
                dx = bn::fixed(-1.25);
                boat.set_item(bn::sprite_items::boat_props, 2);
                boat.set_horizontal_flip(true);
            }
            else if(bn::keypad::right_held())
            {
                dx = bn::fixed(1.25);
                boat.set_item(bn::sprite_items::boat_props, 2);
                boat.set_horizontal_flip(false);
            }
            if(bn::keypad::up_held())
            {
                dy = bn::fixed(-1.25);
                if(dx == 0)
                {
                    boat.set_item(bn::sprite_items::boat_props, 1);
                    boat.set_horizontal_flip(false);
                }
            }
            else if(bn::keypad::down_held())
            {
                dy = bn::fixed(1.25);
                if(dx == 0)
                {
                    boat.set_item(bn::sprite_items::boat_props, 0);
                    boat.set_horizontal_flip(false);
                }
            }

            bx = bn::clamp(bx + dx, bn::fixed(-104), bn::fixed(104));
            by = bn::clamp(by + dy, bn::fixed(-64), bn::fixed(64));
            boat.set_position(bx, by);

            // Dock arrival zone at Shells Town Marine Base (NE island)
            if(bx >= 22 && bx <= 72 && by >= -58 && by <= -18)
            {
                hud_text.clear();
                text_gen.generate(0, -68, "ARRIVED: SHELLS TOWN!", hud_text);
                text_gen.generate(0, 66, "153rd Marine Base...", hud_text);
                wait_frames(55);
                return GameState::SHELLS_TOWN_MORGAN;
            }
        }
    }

    // ================================================================
    // ACT 4: SHELLS TOWN COURTYARD — BALANCED AXE-HAND MORGAN BOSS
    // ================================================================
    GameState run_shells_town_morgan(bn::sprite_text_generator& text_gen)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells.create_bg(0, 0);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-60, 12, 8);
        bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(56, 8, 8);
        morgan.set_horizontal_flip(true);

        bn::sprite_ptr vfx = bn::sprite_items::boat_props.create_sprite(0, 0, 12);
        vfx.set_visible(false);
        vfx.set_z_order(-10);

        bn::vector<bn::sprite_ptr, 48> hud_text;

        bn::fixed lx = -60, ly = 12;
        Facing dir = Facing::RIGHT;
        int luffy_hp = 120;
        int luffy_max_hp = 120;
        int walk_timer = 0, walk_step = 0;

        // Luffy combat state: 0=free, 1=pistol, 2=gatling, 3=whip, 4=dash, 5=hurt
        int l_state = 0;
        int l_timer = 0;
        int l_iframes = 0;
        int parry_window = 0;
        bool l_hit_done = false;
        int guard_hold = 0;

        // Morgan state: 0=chase, 1=windup, 2=swing, 3=recover, 4=stagger, 5=ko
        bn::fixed mx = 56, my = 8;
        int m_hp = 260;
        int m_max_hp = 260;
        int m_poise = 100;
        int m_state = 0;
        int m_timer = 45;
        int m_move = 0; // 0=Cleave, 1=Lunge Chop, 2=Ground-Splitter Slam
        bool m_hit_done = false;
        bool phase2 = false;
        int m_walk_timer = 0;
        int shake = 0;
        int vfx_timer = 0;
        int tick = 0;

        auto draw_hud = [&](const char* banner) {
            hud_text.clear();
            text_gen.set_left_alignment();
            char lbuf[48];
            int p = 0;
            p = append_str(lbuf, p, "LUFFY ");
            p = append_int(lbuf, p, luffy_hp);
            p = append_str(lbuf, p, "  MORGAN ");
            append_int(lbuf, p, m_hp);
            text_gen.generate(-112, -68, lbuf, hud_text);

            text_gen.set_center_alignment();
            text_gen.generate(0, 68, banner, hud_text);
        };

        draw_hud("B:Pistol A:Gatling R:Whip L:Parry");

        while(true)
        {
            bn::core::update();
            ++tick;

            if(shake > 0)
            {
                --shake;
                bg.set_x((shake & 1) ? 3 : -3);
            }
            else
            {
                bg.set_x(0);
            }

            if(vfx_timer > 0)
            {
                --vfx_timer;
                if(vfx_timer == 0) vfx.set_visible(false);
            }

            if(l_iframes > 0) --l_iframes;
            if(parry_window > 0) --parry_window;

            // --- LUFFY INPUT & COMBAT ---
            if(l_state == 0)
            {
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.5); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.5); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed())
                {
                    parry_window = 10; // Perfect parry window
                    if(dx != 0 || dy != 0)
                    {
                        l_state = 4; // Dash
                        l_timer = 12;
                        l_iframes = 12;
                    }
                }

                guard_hold = bn::keypad::l_held() ? 1 : 0;

                if(l_state == 0 && bn::keypad::b_pressed())
                {
                    l_state = 1; // 4-Dir Gomu Gomu Pistol
                    l_timer = 20;
                    l_hit_done = false;
                }
                else if(l_state == 0 && bn::keypad::a_pressed())
                {
                    l_state = 2; // 4-Dir Gomu Gomu Gatling
                    l_timer = 32;
                    l_hit_done = false;
                }
                else if(l_state == 0 && bn::keypad::r_pressed())
                {
                    l_state = 3; // 360 Whip Spin
                    l_timer = 22;
                    l_hit_done = false;
                }
                else if(l_state == 0)
                {
                    if(guard_hold)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_side, 11);
                        luffy.set_horizontal_flip(dir == Facing::LEFT);
                    }
                    else if(dx != 0 || dy != 0)
                    {
                        lx = bn::clamp(lx + dx, bn::fixed(-104), bn::fixed(104));
                        ly = bn::clamp(ly + dy, bn::fixed(-34), bn::fixed(52));
                        ++walk_timer;
                        if(walk_timer >= TICKS_PER_WALK_FRAME)
                        {
                            walk_timer = 0;
                            walk_step = (walk_step + 1) & 3;
                        }
                        set_luffy_walk_frame(luffy, dir, WALK_SEQ[walk_step]);
                    }
                    else
                    {
                        walk_timer = 0;
                        walk_step = 0;
                        set_luffy_walk_frame(luffy, dir, 0);
                    }
                }
            }
            else
            {
                // Dash-cancel Gatling with L after initial hits
                if(l_state == 2 && l_timer < 20 && bn::keypad::l_pressed())
                {
                    l_state = 4;
                    l_timer = 12;
                    l_iframes = 12;
                }

                --l_timer;
                int atk_frame = 0;

                if(l_state == 1) // Pistol (20f)
                {
                    atk_frame = (20 - l_timer) / 5;
                    if(atk_frame > 3) atk_frame = 3;
                    if(dir == Facing::DOWN)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_ud, atk_frame);
                        luffy.set_horizontal_flip(false);
                    }
                    else if(dir == Facing::UP)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_ud, 8 + atk_frame);
                        luffy.set_horizontal_flip(false);
                    }
                    else
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_side, atk_frame);
                        luffy.set_horizontal_flip(dir == Facing::LEFT);
                    }

                    if(!l_hit_done && l_timer <= 12 && l_timer >= 6 && m_state != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 38 : (dir == Facing::LEFT ? -38 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 36 : (dir == Facing::UP ? -36 : 0);
                        if(bn::abs((lx + rx) - mx) < 34 && bn::abs((ly + ry) - my) < 34)
                        {
                            l_hit_done = true;
                            int dmg = (m_state == 4) ? 26 : 18;
                            m_hp -= dmg;
                            m_poise -= 22;
                            shake = 6;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::boat_props, 12);
                            vfx.set_position(mx, my);
                            vfx_timer = 8;
                        }
                    }
                }
                else if(l_state == 2) // Gatling (32f)
                {
                    atk_frame = ((32 - l_timer) / 4) % 4;
                    if(dir == Facing::DOWN)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_ud, 4 + atk_frame);
                        luffy.set_horizontal_flip(false);
                    }
                    else if(dir == Facing::UP)
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_ud, 12 + atk_frame);
                        luffy.set_horizontal_flip(false);
                    }
                    else
                    {
                        luffy.set_item(bn::sprite_items::luffy_combat_side, 4 + atk_frame);
                        luffy.set_horizontal_flip(dir == Facing::LEFT);
                    }

                    if((l_timer % 7 == 0) && m_state != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 30 : (dir == Facing::LEFT ? -30 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 28 : (dir == Facing::UP ? -28 : 0);
                        if(bn::abs((lx + rx) - mx) < 32 && bn::abs((ly + ry) - my) < 32)
                        {
                            int dmg = (m_state == 4) ? 10 : 7;
                            m_hp -= dmg;
                            m_poise -= 8;
                            shake = 3;
                        }
                    }
                }
                else if(l_state == 3) // 360 Whip Spin
                {
                    atk_frame = ((22 - l_timer) / 6) % 2;
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 8 + atk_frame);
                    if(!l_hit_done && l_timer <= 14 && m_state != 5)
                    {
                        if(bn::abs(lx - mx) < 42 && bn::abs(ly - my) < 40)
                        {
                            l_hit_done = true;
                            m_hp -= (m_state == 4) ? 20 : 14;
                            m_poise -= 28;
                            shake = 7;
                            mx = bn::clamp(mx + ((mx >= lx) ? 16 : -16), bn::fixed(-92), bn::fixed(92));
                        }
                    }
                }
                else if(l_state == 4) // Dash
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 10);
                    bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(3.0) : (dir == Facing::LEFT ? bn::fixed(-3.0) : 0);
                    bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(3.0) : (dir == Facing::UP ? bn::fixed(-3.0) : 0);
                    lx = bn::clamp(lx + ddx, bn::fixed(-104), bn::fixed(104));
                    ly = bn::clamp(ly + ddy, bn::fixed(-34), bn::fixed(52));
                }
                else if(l_state == 5) // Hurt
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 12 + ((16 - l_timer) / 8));
                }

                if(l_timer <= 0)
                {
                    l_state = 0;
                }
            }

            luffy.set_position(lx, ly);

            // Check Phase 2 (<= 50% HP) & Poise Break
            if(!phase2 && m_hp <= m_max_hp / 2 && m_hp > 0)
            {
                phase2 = true;
                luffy_hp = bn::min(luffy_max_hp, luffy_hp + 35); // Bone-in Meat heal!
                draw_hud("PHASE 2! MEAT +35 HP!");
            }

            if(m_poise <= 0 && m_state < 4 && m_hp > 0)
            {
                m_state = 4; // Staggered!
                m_timer = 90;
                m_poise = 100;
                shake = 10;
                draw_hud("MORGAN STAGGERED! ATTACK!");
            }

            if(m_hp <= 0 && m_state != 5)
            {
                m_hp = 0;
                m_state = 5;
                morgan.set_item(bn::sprite_items::morgan_boss, 15); // KO
                draw_hud("AXE-HAND MORGAN DEFEATED!");
                wait_frames(120);
                return GameState::FOOSHA_PORT;
            }

            // --- MORGAN CANON MELEE BOSS AI ---
            if(m_state == 0) // Chase
            {
                bn::fixed spd = phase2 ? bn::fixed(0.95) : bn::fixed(0.75);
                bn::fixed dmx = lx - mx;
                bn::fixed dmy = ly - my;

                if(dmx > 8) mx += spd;
                else if(dmx < -8) mx -= spd;
                if(dmy > 6) my += spd;
                else if(dmy < -6) my -= spd;

                mx = bn::clamp(mx, bn::fixed(-92), bn::fixed(92));
                my = bn::clamp(my, bn::fixed(-30), bn::fixed(48));

                ++m_walk_timer;
                int mcol = WALK_SEQ[(m_walk_timer / 10) & 3];
                if(bn::abs(dmx) >= bn::abs(dmy))
                {
                    morgan.set_item(bn::sprite_items::morgan_boss, 8 + mcol);
                    morgan.set_horizontal_flip(dmx < 0);
                }
                else
                {
                    morgan.set_item(bn::sprite_items::morgan_boss, (dmy >= 0 ? 0 : 4) + mcol);
                    morgan.set_horizontal_flip(false);
                }

                --m_timer;
                if(m_timer <= 0 && bn::abs(dmx) < 62 && bn::abs(dmy) < 42)
                {
                    m_state = 1; // Windup
                    m_move = (tick % 3);
                    m_timer = phase2 ? 30 : 38;
                    m_hit_done = false;
                    morgan.set_item(bn::sprite_items::morgan_boss, 12);
                    morgan.set_horizontal_flip(lx < mx);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 14); // ! telegraph
                    vfx.set_position(mx, my - 30);
                    vfx_timer = 18;
                }
            }
            else if(m_state == 1) // Telegraph windup
            {
                morgan.set_item(bn::sprite_items::morgan_boss, 12);
                --m_timer;
                if(m_timer <= 0)
                {
                    m_state = 2; // Active Melee Cleave / Lunge / Ground-Splitter
                    m_timer = 14;
                    morgan.set_item(bn::sprite_items::morgan_boss, 13);
                    shake = (m_move == 2) ? 10 : 5;
                }
            }
            else if(m_state == 2) // Active melee swing
            {
                if(m_move == 1) // Brutal Lunge Chop
                {
                    mx += (lx >= mx) ? bn::fixed(2.2) : bn::fixed(-2.2);
                    mx = bn::clamp(mx, bn::fixed(-92), bn::fixed(92));
                }

                if(!m_hit_done && l_iframes == 0)
                {
                    bn::fixed range_x = (m_move == 2) ? 58 : 42;
                    bn::fixed range_y = (m_move == 2) ? 32 : 34;
                    if(bn::abs(lx - mx) < range_x && bn::abs(ly - my) < range_y)
                    {
                        m_hit_done = true;
                        if(parry_window > 0)
                        {
                            // PERFECT PARRY ON MORGAN!
                            m_poise -= 45;
                            shake = 8;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::boat_props, 12);
                            vfx.set_position(lx, ly);
                            vfx_timer = 12;
                            draw_hud("PERFECT PARRY! +45 POISE DMG");
                        }
                        else
                        {
                            int dmg = guard_hold ? 6 : (m_move == 2 ? 22 : 16);
                            luffy_hp -= dmg;
                            l_iframes = 32;
                            if(!guard_hold)
                            {
                                l_state = 5;
                                l_timer = 16;
                            }
                            shake = 8;
                        }
                    }
                }

                --m_timer;
                if(m_timer <= 0)
                {
                    m_state = 3; // Recovery punish window
                    m_timer = phase2 ? 36 : 44;
                    morgan.set_item(bn::sprite_items::morgan_boss, 14);
                }
            }
            else if(m_state == 3) // Punish window
            {
                --m_timer;
                if(m_timer <= 0)
                {
                    m_state = 0;
                    m_timer = phase2 ? 28 : 40;
                }
            }
            else if(m_state == 4) // Staggered
            {
                morgan.set_item(bn::sprite_items::morgan_boss, 14);
                morgan.set_x(mx + ((tick & 2) ? 1 : -1));
                --m_timer;
                if(m_timer <= 0)
                {
                    m_state = 0;
                    m_timer = 30;
                }
            }

            if(m_state != 4)
            {
                morgan.set_position(mx, my);
            }

            if(luffy_hp <= 0)
            {
                luffy_hp = 0;
                luffy.set_item(bn::sprite_items::luffy_combat_side, 15); // KO
                draw_hud("DEFEATED! PRESS A TO RETRY");
                while(!bn::keypad::a_pressed() && !bn::keypad::start_pressed())
                {
                    bn::core::update();
                }
                return GameState::SHELLS_TOWN_MORGAN;
            }

            if((tick % 12) == 0 && m_state != 4 && !phase2)
            {
                draw_hud("B:Pistol A:Gatling R:Whip L:Parry");
            }
            else if((tick % 12) == 0 && m_state != 4 && phase2)
            {
                draw_hud("TYRANT PHASE 2! PARRY [L]!");
            }
        }
    }
}

int main()
{
    bn::core::init();
    bn::sprite_text_generator text_gen(common::variable_8x16_sprite_font);

    GameState state = GameState::FOOSHA_PORT;

    while(true)
    {
        switch(state)
        {
            case GameState::FOOSHA_PORT:
                state = run_foosha_port(text_gen);
                break;
            case GameState::SEA_KING_MINIGAME:
                state = run_sea_king_minigame(text_gen);
                break;
            case GameState::EAST_BLUE_SAILING:
                state = run_east_blue_sailing(text_gen);
                break;
            case GameState::SHELLS_TOWN_MORGAN:
                state = run_shells_town_morgan(text_gen);
                break;
        }
        wait_frames(15);
    }
}
