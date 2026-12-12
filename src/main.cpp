#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_fixed.h"
#include "bn_color.h"
#include "bn_colors.h"
#include "bn_bg_palettes.h"
#include "bn_sprite_palette_ptr.h"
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
#include "bn_sprite_items_boat_battle.h"
#include "bn_sprite_items_sea_king.h"
#include "bn_sprite_items_ui_fx.h"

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
        int portrait_idx;
        const char* speaker;
        const char* text;
    };

    struct FightStats
    {
        int hp_left;
        int parries;
        int seconds;
    };

    constexpr int WALK_SEQ[4] = {1, 2, 3, 2};
    constexpr int TICKS_PER_WALK_FRAME = 8;

    // ui_fx frame indices
    constexpr int UI_PANEL_RIM = 0;
    constexpr int UI_PANEL_FILL = 1;
    constexpr int UI_HP_LUFFY_BASE = 2;   // 2..6 (0..4 fill)
    constexpr int UI_HP_BOSS_BASE = 7;    // 7..11 (0..4 fill)
    constexpr int UI_POISE_BASE = 12;     // 12..16 (0..4 fill)
    constexpr int UI_ARM_H = 17;
    constexpr int UI_ARM_V = 18;
    constexpr int UI_FIST_H = 19;
    constexpr int UI_FIST_V = 20;
    constexpr int UI_CRACK = 21;
    constexpr int UI_DANGER = 22;
    constexpr int UI_MEAT = 23;
    constexpr int UI_HIT_STAR = 24;
    constexpr int UI_PARRY_RING = 25;
    constexpr int UI_STAR_BADGE = 26;
    constexpr int UI_ALERT = 27;

    bn::fixed clamp_fx(bn::fixed v, bn::fixed lo, bn::fixed hi) { return (v < lo) ? lo : ((v > hi) ? hi : v); }
    bn::fixed abs_fx(bn::fixed v) { return (v < 0) ? -v : v; }
    int min_i(int a, int b) { return (a < b) ? a : b; }
    int max_i(int a, int b) { return (a > b) ? a : b; }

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

    // Update a segmented pixel-art HUD bar (each 16px segment has 4 fill steps)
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

    // Check walkable area in Foosha Port (matches bg_foosha pixel map!)
    bool foosha_walkable(bn::fixed x, bn::fixed y)
    {
        // Wooden pier: x in [-96..20], y in [4..40]
        bool on_pier = (x >= -96 && x <= 20 && y >= 4 && y <= 40);
        // Beach & village ground: x in [-22..106], y in [-32..64]
        bool on_land = (x >= -22 && x <= 106 && y >= -32 && y <= 64);
        if(!on_pier && !on_land) return false;

        // Solid NPC collision circles: Makino (52,-16), Woop (16,-20), Dadan (64,24)
        const int nx[3] = {52, 16, 64};
        const int ny[3] = {-16, -20, 24};
        for(int i = 0; i < 3; ++i)
        {
            bn::fixed dx = x - nx[i];
            bn::fixed dy = y - ny[i];
            if((dx * dx + dy * dy) < bn::fixed(240)) return false;
        }
        return true;
    }

    // Check sailable sea in East Blue Overworld (matches bg_overworld rocks & islands!)
    bool sea_sailable(bn::fixed x, bn::fixed y)
    {
        if(x < -104 || x > 104 || y < -66 || y > 66) return false;

        // Dawn Island (-80, 60, r=30), Rocks: (-8, 4, r=17), (18, 48, r=15), (-44, -44, r=15)
        // Shells Town solid core (74, -50, r=28) - leaves west harbor dock accessible!
        const int ox[5] = {-80, -8, 18, -44, 74};
        const int oy[5] = {60, 4, 48, -44, -50};
        const int or2[5] = {900, 320, 256, 256, 784};
        for(int i = 0; i < 5; ++i)
        {
            bn::fixed dx = x - ox[i];
            bn::fixed dy = y - oy[i];
            if((dx * dx + dy * dy) < bn::fixed(or2[i])) return false;
        }
        return true;
    }

    // =========================================================================
    // ACT 1: FOOSHA VILLAGE PORT (Y-Sorting, Collisions, RPG Dialogue Window)
    // =========================================================================
    GameState run_foosha_port(bn::sprite_text_generator& text_gen)
    {
        bn::bg_palettes::set_transparent_color(bn::color(4, 12, 24));
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_foosha.create_bg(0, 0);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(24, 18, 0);
        bn::sprite_ptr makino = bn::sprite_items::foosha_npcs.create_sprite(52, -16, 0);
        bn::sprite_ptr woop = bn::sprite_items::foosha_npcs.create_sprite(16, -20, 4);
        bn::sprite_ptr dadan = bn::sprite_items::foosha_npcs.create_sprite(64, 24, 8);
        bn::sprite_ptr boat = bn::sprite_items::boat_battle.create_sprite(-98, 22, 0);
        boat.set_z_order(10);

        // Dark RPG Dialogue Window backing (2 rows x 14 tiles along bottom)
        bn::vector<bn::sprite_ptr, 28> panel;
        for(int row = 0; row < 2; ++row)
        {
            for(int col = 0; col < 14; ++col)
            {
                bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(
                    -104 + col * 16, 48 + row * 16, (row == 0) ? UI_PANEL_RIM : UI_PANEL_FILL);
                p.set_z_order(-400);
                panel.push_back(p);
            }
        }

        bn::sprite_ptr portrait = bn::sprite_items::foosha_npcs.create_sprite(-96, 56, 12);
        portrait.set_visible(false);
        portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        const DialogLine farewell[] = {
            {13, "MAKINO:", "Be careful out there, Luffy!"},
            {14, "WOOP SLAP:", "Don't get yourself killed!"},
            {15, "DADAN:", "Sniff... Just set sail, brat!"},
            {12, "LUFFY:", "I'm gonna be Pirate King!"}
        };

        bn::fixed lx = 24, ly = 18;
        Facing dir = Facing::DOWN;
        int walk_t = 0, walk_s = 0, tick = 0, talk_idx = -1;
        bool talked = false;

        auto show_hud = [&](const char* l1, const char* l2, bool with_portrait) {
            hud.clear();
            text_gen.set_left_alignment();
            int tx = with_portrait ? -74 : -106;
            text_gen.generate(tx, 48, l1, hud);
            text_gen.generate(tx, 64, l2, hud);
        };
        show_hud("FOOSHA VILLAGE PORT", "Press [A] near crew to say bye", false);

        while(true)
        {
            bn::core::update();
            ++tick;

            // Animate boat & NPCs + Y-depth sort everyone
            boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
            boat.set_y(22 + ((tick / 20) % 2));
            makino.set_item(bn::sprite_items::foosha_npcs, (tick / 24) % 2);
            dadan.set_item(bn::sprite_items::foosha_npcs, 8 + ((tick / 30) % 2));

            makino.set_z_order(-(-16 + 14));
            woop.set_z_order(-(-20 + 14));
            dadan.set_z_order(-(24 + 14));
            luffy.set_z_order(-(ly.integer() + 14));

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
                        show_hud("READY TO SET SAIL!", "Walk west down pier to boat", false);
                    }
                    else
                    {
                        portrait.set_item(bn::sprite_items::foosha_npcs, farewell[talk_idx].portrait_idx);
                        show_hud(farewell[talk_idx].speaker, farewell[talk_idx].text, true);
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
                if(foosha_walkable(lx + dx, ly)) lx += dx;
                if(foosha_walkable(lx, ly + dy)) ly += dy;
                if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
            }
            else
            {
                walk_t = 0;
                walk_s = 0;
                set_luffy_walk(luffy, dir, 0);
            }
            luffy.set_position(lx, ly);

            // Press A near Makino, Woop Slap, or Dadan
            if(bn::keypad::a_pressed() && lx > -12)
            {
                talk_idx = 0;
                portrait.set_visible(true);
                portrait.set_item(bn::sprite_items::foosha_npcs, farewell[0].portrait_idx);
                show_hud(farewell[0].speaker, farewell[0].text, true);
            }

            // Board the boat at west tip of pier
            if(lx <= -74 && ly >= 6 && ly <= 38)
            {
                if(!talked)
                {
                    talk_idx = 0;
                    portrait.set_visible(true);
                    portrait.set_item(bn::sprite_items::foosha_npcs, farewell[0].portrait_idx);
                    show_hud(farewell[0].speaker, farewell[0].text, true);
                }
                else
                {
                    show_hud("SETTING SAIL!", "Off to the East Blue!", false);
                    luffy.set_z_order(5);
                    boat.set_z_order(0);
                    for(int i = 0; i < 48; ++i)
                    {
                        bn::core::update();
                        boat.set_x(boat.x() - 1);
                        luffy.set_position(boat.x(), boat.y() - 12);
                    }
                    return GameState::SEA_KING_MINIGAME;
                }
            }
        }
    }

    // =========================================================================
    // ACT 2: LORD OF THE COAST (64x32 Boat, Parry Minigame, Stretching Pistol!)
    // =========================================================================
    GameState run_sea_king_minigame(bn::sprite_text_generator& text_gen)
    {
        bn::bg_palettes::set_transparent_color(bn::color(8, 18, 28));
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_ocean.create_bg(0, 0);

        // Big 64x32 side-view battle boat + Luffy standing inside hull
        bn::sprite_ptr boat = bn::sprite_items::boat_battle.create_sprite(-60, 32, 0);
        boat.set_z_order(-10);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-62, 16, 8);
        luffy.set_z_order(-5);

        bn::sprite_ptr sea_king = bn::sprite_items::sea_king.create_sprite(58, 10, 0);
        sea_king.set_z_order(-8);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, -16, UI_ALERT);
        vfx.set_visible(false);
        vfx.set_z_order(-100);

        // Stretching rubber arm + fist for the Gomu Gomu no Pistol finisher
        bn::vector<bn::sprite_ptr, 6> arm_segs;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_ARM_H);
            s.set_visible(false);
            s.set_z_order(-50);
            arm_segs.push_back(s);
        }
        bn::sprite_ptr fist = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_FIST_H);
        fist.set_visible(false);
        fist.set_z_order(-60);

        // High-contrast top & bottom HUD backing strips (readable over clouds!)
        bn::vector<bn::sprite_ptr, 28> bars;
        for(int col = 0; col < 12; ++col)
        {
            bn::sprite_ptr t = bn::sprite_items::ui_fx.create_sprite(-88 + col * 16, -64, UI_PANEL_RIM);
            t.set_z_order(-400);
            bars.push_back(t);
            bn::sprite_ptr b = bn::sprite_items::ui_fx.create_sprite(-88 + col * 16, 64, UI_PANEL_RIM);
            b.set_z_order(-400);
            bars.push_back(b);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto banner = [&](const char* top, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -64, top, hud);
            text_gen.generate(0, 64, bot, hud);
        };

        banner("LORD OF THE COAST!", "ONLY [L] PARRY ON BOAT!");
        for(int i = 0; i < 60; ++i)
        {
            bn::core::update();
            sea_king.set_item(bn::sprite_items::sea_king, (i / 15) % 4);
            boat.set_item(bn::sprite_items::boat_battle, (i / 15) % 4);
            int bob = (i / 15) % 2;
            boat.set_y(32 + bob);
            luffy.set_y(16 + bob);
        }

        int tick = 0, parries = 0, state = 0, timer = 70, atk_type = 0, guard_t = 0, shake = 0;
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
            boat.set_item(bn::sprite_items::boat_battle, (tick / 16) % 4);
            boat.set_y(32 + bob);
            if(shake > 0) { --shake; bg.set_x((shake & 1) ? 3 : -3); } else bg.set_x(0);

            if(guard_t > 0) { --guard_t; luffy.set_item(bn::sprite_items::luffy_combat_side, 11); }
            else if(state != 4) luffy.set_item(bn::sprite_items::luffy_walk, 8);
            luffy.set_position(-62, 16 + bob);

            if(bn::keypad::l_pressed() && state < 3) guard_t = 14;

            if(state == 0)
            {
                sea_king.set_position(58, 10 + bob);
                sea_king.set_item(bn::sprite_items::sea_king, 1 + ((tick / 18) % 3));
                vfx.set_visible(false);
                if(--timer <= 0)
                {
                    state = 1; atk_type = tick & 1; timer = 36;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_ALERT);
                    vfx.set_position(48, -28);
                    banner("INCOMING ATTACK!", "READY [L] PARRY!");
                }
            }
            else if(state == 1)
            {
                int row = (atk_type == 0) ? 4 : 8;
                sea_king.set_item(bn::sprite_items::sea_king, row + ((36 - timer) / 18));
                if(--timer <= 0) { state = 2; timer = 24; vfx.set_visible(false); }
            }
            else if(state == 2)
            {
                int row = (atk_type == 0) ? 4 : 8;
                sea_king.set_item(bn::sprite_items::sea_king, row + 2);
                sea_king.set_x(sea_king.x() - 3);
                --timer;

                if(guard_t > 0 && sea_king.x() < 36)
                {
                    ++parries;
                    shake = 10;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_RING);
                    vfx.set_position(-24, 14);
                    sea_king.set_item(bn::sprite_items::sea_king, row + 3);
                    sea_king.set_x(58);

                    if(parries >= target)
                    {
                        state = 3;
                        vfx.set_item(bn::sprite_items::boat_props, 15);
                        vfx.set_position(0, -24);
                        banner("NOW! IT'S STUNNED!", "PRESS [B] GOMU PISTOL!");
                    }
                    else
                    {
                        state = 0;
                        timer = 55 + (tick % 35);
                        show_parries();
                    }
                    wait_frames(10);
                }
                else if(timer <= 0 || sea_king.x() <= -12)
                {
                    shake = 16;
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 12);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::boat_props, 13);
                    vfx.set_position(-34, 24);
                    sea_king.set_x(58);
                    state = 0;
                    timer = 72;
                    banner("MISSED PARRY!", "Tap [L] right as it lunges!");
                    wait_frames(14);
                }
            }
            else if(state == 3)
            {
                sea_king.set_position(50, 10 + bob);
                sea_king.set_item(bn::sprite_items::sea_king, 12);
                vfx.set_visible((tick / 8) % 2 == 0);
                vfx.set_item(bn::sprite_items::boat_props, 15);
                vfx.set_position(0, -24);

                if(bn::keypad::b_pressed())
                {
                    state = 4;
                    vfx.set_visible(false);
                    banner("GOMU GOMU NO...", "PISTOL!!");
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 2);

                    // Stretch Luffy's rubber arm all the way across the sea into the Sea King!
                    for(int step = 1; step <= 5; ++step)
                    {
                        for(int s = 0; s < step; ++s)
                        {
                            arm_segs[s].set_visible(true);
                            arm_segs[s].set_position(-44 + s * 16, 14);
                        }
                        fist.set_visible(true);
                        fist.set_position(-36 + step * 16, 14);
                        wait_frames(2);
                    }

                    // Impact hitstop + flash + burst!
                    bn::sprite_palette_ptr sk_pal = sea_king.palette();
                    sk_pal.set_fade(bn::colors::white, bn::fixed(0.8));
                    sea_king.set_item(bn::sprite_items::sea_king, 13);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(46, 12);
                    for(int f = 0; f < 10; ++f)
                    {
                        bg.set_x((f & 1) ? 4 : -4);
                        bn::core::update();
                    }
                    sk_pal.set_fade_intensity(0);
                    bg.set_x(0);

                    // Snap arm back & launch Sea King flying!
                    for(int s = 0; s < 5; ++s) arm_segs[s].set_visible(false);
                    fist.set_visible(false);
                    vfx.set_visible(false);
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 3);
                    sea_king.set_item(bn::sprite_items::sea_king, 14);

                    for(int i = 0; i < 42; ++i)
                    {
                        bn::core::update();
                        sea_king.set_position(sea_king.x() + 2, sea_king.y() - 1);
                    }
                    sea_king.set_item(bn::sprite_items::sea_king, 15);
                    banner("SEA KING DEFEATED!", "Sailing to East Blue!");
                    wait_frames(50);
                    return GameState::EAST_BLUE_SAILING;
                }
            }
        }
    }

    // =========================================================================
    // ACT 3: EAST BLUE OPEN-SEA SAILING (Solid Rocks & Island Collisions)
    // =========================================================================
    GameState run_east_blue_sailing(bn::sprite_text_generator& text_gen)
    {
        bn::bg_palettes::set_transparent_color(bn::color(3, 10, 22));
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_overworld.create_bg(0, 0);
        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-40, 54, 2);

        bn::vector<bn::sprite_ptr, 24> bars;
        for(int col = 0; col < 12; ++col)
        {
            bn::sprite_ptr t = bn::sprite_items::ui_fx.create_sprite(-88 + col * 16, -68, UI_PANEL_RIM);
            t.set_z_order(-400);
            bars.push_back(t);
            bn::sprite_ptr b = bn::sprite_items::ui_fx.create_sprite(-88 + col * 16, 68, UI_PANEL_RIM);
            b.set_z_order(-400);
            bars.push_back(b);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        text_gen.set_center_alignment();
        text_gen.generate(0, -68, "EAST BLUE SEA", hud);
        text_gen.generate(0, 68, "Sail NE to Shells Town Dock", hud);

        bn::fixed bx = -40, by = 54;
        while(true)
        {
            bn::core::update();
            if(bn::keypad::start_pressed()) return GameState::SHELLS_TOWN_MORGAN;

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.25); boat.set_item(bn::sprite_items::boat_props, 2); boat.set_horizontal_flip(true); }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.25); boat.set_item(bn::sprite_items::boat_props, 2); boat.set_horizontal_flip(false); }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.25); if(dx == 0) { boat.set_item(bn::sprite_items::boat_props, 1); boat.set_horizontal_flip(false); } }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.25); if(dx == 0) { boat.set_item(bn::sprite_items::boat_props, 0); boat.set_horizontal_flip(false); } }

            // Separate X & Y collision checks so boat slides smoothly around sea rocks
            if(sea_sailable(bx + dx, by)) bx += dx;
            if(sea_sailable(bx, by + dy)) by += dy;
            boat.set_position(bx, by);

            // Arrive at Shells Town Harbor Dock (golden beacon at x=22..50, y=-56..-32)
            if(bx >= 18 && bx <= 54 && by >= -58 && by <= -30)
            {
                hud.clear();
                text_gen.generate(0, -68, "ARRIVED: SHELLS TOWN!", hud);
                text_gen.generate(0, 68, "153rd Marine Base...", hud);
                wait_frames(55);
                return GameState::SHELLS_TOWN_MORGAN;
            }
        }
    }

    // =========================================================================
    // ACT 4: SHELLS TOWN COURTYARD - BALANCED AXE-HAND MORGAN BOSS
    // =========================================================================
    GameState run_shells_town_morgan(bn::sprite_text_generator& text_gen, FightStats& stats)
    {
        bn::bg_palettes::set_transparent_color(bn::color(24, 21, 15));
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells.create_bg(0, 0);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-60, 14, 8);
        bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(56, 8, 8);
        morgan.set_horizontal_flip(true);
        bn::sprite_palette_ptr m_pal = morgan.palette();
        m_pal.set_fade_intensity(0);

        // Stretching rubber arm + fist for 4-dir Pistol
        bn::vector<bn::sprite_ptr, 3> arm_segs;
        for(int i = 0; i < 3; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_ARM_H);
            s.set_visible(false);
            arm_segs.push_back(s);
        }
        bn::sprite_ptr fist = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_FIST_H);
        fist.set_visible(false);

        // Ground-Splitter Earth Cracks & Melee Telegraph Danger Markers (4 tiles)
        bn::vector<bn::sprite_ptr, 4> ground_fx;
        for(int i = 0; i < 4; ++i)
        {
            bn::sprite_ptr g = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
            g.set_visible(false);
            g.set_z_order(90);
            ground_fx.push_back(g);
        }

        // Phase 2 Bone-In Meat pickup on courtyard floor
        bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(0, 26, UI_MEAT);
        meat.set_visible(false);
        bool meat_active = false;
        bn::fixed meat_x = 0, meat_y = 26;

        // Impact spark / Parry ring / Alert icon
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_visible(false);
        vfx.set_z_order(-150);

        // Graphical HUD Bars: Luffy HP (5 segs), Morgan HP (7 segs), Morgan Poise (7 segs)
        bn::vector<bn::sprite_ptr, 5> l_hp_bar;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-104 + i * 16, -64, UI_HP_LUFFY_BASE + 4);
            s.set_z_order(-420);
            l_hp_bar.push_back(s);
        }
        bn::vector<bn::sprite_ptr, 7> m_hp_bar;
        bn::vector<bn::sprite_ptr, 7> m_poise_bar;
        for(int i = 0; i < 7; ++i)
        {
            bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
            h.set_z_order(-420);
            m_hp_bar.push_back(h);
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -58, UI_POISE_BASE + 4);
            p.set_z_order(-420);
            m_poise_bar.push_back(p);
        }

        // Bottom status bar backing
        bn::vector<bn::sprite_ptr, 14> bot_panel;
        for(int col = 0; col < 14; ++col)
        {
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(-104 + col * 16, 68, UI_PANEL_RIM);
            p.set_z_order(-400);
            bot_panel.push_back(p);
        }

        bn::vector<bn::sprite_ptr, 48> hud;
        auto set_banner = [&](const char* msg) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, msg, hud);
        };
        set_banner("B:Pistol A:Gatling R:Whip L:Parry");

        bn::fixed lx = -60, ly = 14, mx = 56, my = 8;
        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0;
        int l_st = 0, l_tm = 0, l_inv = 0, parry_w = 0, guard = 0;
        bool l_hit = false;

        int m_hp = 260, m_max = 260, m_poise = 100, m_max_poise = 100;
        int m_st = 0, m_tm = 42, m_mv = 0, m_wt = 0, m_flash = 0;
        bool m_hit = false, p2 = false, m_lock_left = true;
        int shake = 0, vfx_t = 0, hitstop = 0, tick = 0, parry_count = 0;
        int banner_hold = 0;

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

            // 3-frame impact hitstop freeze for heavy combat juice!
            if(hitstop > 0)
            {
                --hitstop;
                bg.set_x((hitstop & 1) ? 3 : -3);
                continue;
            }

            ++tick;
            if(shake > 0) { --shake; bg.set_x((shake & 1) ? 3 : -3); } else bg.set_x(0);
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(l_inv > 0) --l_inv;
            if(parry_w > 0) --parry_w;
            if(banner_hold > 0) --banner_hold;

            if(m_flash > 0)
            {
                --m_flash;
                m_pal.set_fade(bn::colors::white, (m_flash > 0) ? bn::fixed(0.75) : bn::fixed(0));
            }

            // Update graphical HP & Poise bars
            update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
            update_bar(m_hp_bar, m_hp, m_max, UI_HP_BOSS_BASE);
            update_bar(m_poise_bar, m_poise, m_max_poise, UI_POISE_BASE);

            // LUFFY MOVEMENT & 4-DIR COMBAT
            if(l_st == 0)
            {
                hide_arm();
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
                        lx = clamp_fx(lx + dx, bn::fixed(-102), bn::fixed(102));
                        ly = clamp_fx(ly + dy, bn::fixed(-34), bn::fixed(46));
                        if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                        set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                    }
                    else { walk_t = 0; walk_s = 0; set_luffy_walk(luffy, dir, 0); }
                }
            }
            else
            {
                // Dash-cancel out of Gatling after first hits
                if(l_st == 2 && l_tm < 20 && bn::keypad::l_pressed()) { l_st = 4; l_tm = 12; l_inv = 12; hide_arm(); }
                --l_tm;

                if(l_st == 1) // 4-Dir Stretching Gomu Gomu Pistol!
                {
                    int f = min_i(3, (20 - l_tm) / 5);
                    if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, f); luffy.set_horizontal_flip(false); }
                    else if(dir == Facing::UP) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 8 + f); luffy.set_horizontal_flip(false); }
                    else { luffy.set_item(bn::sprite_items::luffy_combat_side, f); luffy.set_horizontal_flip(dir == Facing::LEFT); }

                    // Show stretching rubber arm & fist during active punch window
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
                    else
                    {
                        hide_arm();
                    }

                    if(!l_hit && l_tm <= 13 && l_tm >= 6 && m_st != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 44 : (dir == Facing::LEFT ? -44 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 40 : (dir == Facing::UP ? -40 : 0);
                        if(abs_fx((lx + rx) - mx) < 34 && abs_fx((ly + ry) - my) < 34)
                        {
                            l_hit = true;
                            m_hp -= (m_st == 4) ? 26 : 18;
                            m_poise -= 22;
                            m_flash = 6;
                            hitstop = 3;
                            shake = 5;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                            vfx.set_position(mx, my);
                            vfx_t = 8;
                        }
                    }
                }
                else if(l_st == 2) // 4-Dir Gatling
                {
                    hide_arm();
                    int f = ((32 - l_tm) / 4) % 4;
                    if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 4 + f); luffy.set_horizontal_flip(false); }
                    else if(dir == Facing::UP) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 12 + f); luffy.set_horizontal_flip(false); }
                    else { luffy.set_item(bn::sprite_items::luffy_combat_side, 4 + f); luffy.set_horizontal_flip(dir == Facing::LEFT); }

                    if((l_tm % 7 == 0) && m_st != 5)
                    {
                        bn::fixed rx = (dir == Facing::RIGHT) ? 32 : (dir == Facing::LEFT ? -32 : 0);
                        bn::fixed ry = (dir == Facing::DOWN) ? 28 : (dir == Facing::UP ? -28 : 0);
                        if(abs_fx((lx + rx) - mx) < 32 && abs_fx((ly + ry) - my) < 32)
                        {
                            m_hp -= (m_st == 4) ? 10 : 7;
                            m_poise -= 8;
                            m_flash = 4;
                            shake = 3;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                            vfx.set_position(mx + ((tick & 4) ? 6 : -6), my + ((tick & 2) ? -4 : 4));
                            vfx_t = 5;
                        }
                    }
                }
                else if(l_st == 3) // 360 Whip Spin
                {
                    hide_arm();
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 8 + (((22 - l_tm) / 6) % 2));
                    if(!l_hit && l_tm <= 14 && m_st != 5 && abs_fx(lx - mx) < 42 && abs_fx(ly - my) < 40)
                    {
                        l_hit = true;
                        m_hp -= (m_st == 4) ? 20 : 14;
                        m_poise -= 28;
                        m_flash = 6;
                        hitstop = 3;
                        shake = 6;
                        mx = clamp_fx(mx + ((mx >= lx) ? 16 : -16), bn::fixed(-90), bn::fixed(90));
                    }
                }
                else if(l_st == 4) // Dash
                {
                    hide_arm();
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 10);
                    bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(3.0) : (dir == Facing::LEFT ? bn::fixed(-3.0) : 0);
                    bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(3.0) : (dir == Facing::UP ? bn::fixed(-3.0) : 0);
                    lx = clamp_fx(lx + ddx, bn::fixed(-102), bn::fixed(102));
                    ly = clamp_fx(ly + ddy, bn::fixed(-34), bn::fixed(46));
                }
                else if(l_st == 5) // Hurt
                {
                    hide_arm();
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 12 + ((16 - l_tm) / 8));
                }

                if(l_tm <= 0) { l_st = 0; hide_arm(); }
            }
            luffy.set_position(lx, ly);

            // Blink Luffy softly while invulnerable
            luffy.set_visible((l_inv == 0) || ((l_inv & 2) == 0));

            // PHASE 2 TRIGGER: Spawn physical Bone-In Meat on courtyard floor!
            if(!p2 && m_hp <= m_max / 2 && m_hp > 0)
            {
                p2 = true;
                meat_active = true;
                meat_x = (mx >= 0) ? -48 : 48;
                meat_y = 26;
                meat.set_visible(true);
                meat.set_position(meat_x, meat_y);
                set_banner("TYRANT PHASE 2! GRAB THE MEAT!");
                banner_hold = 90;
            }

            if(meat_active)
            {
                meat.set_y(meat_y + ((tick / 14) % 2));
                meat.set_z_order(-(meat_y.integer() + 8));
                if(abs_fx(lx - meat_x) < 20 && abs_fx(ly - meat_y) < 20)
                {
                    meat_active = false;
                    meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 35);
                    set_banner("BONE-IN MEAT! +35 HP!");
                    banner_hold = 65;
                }
            }

            // POISE BREAK -> STAGGER!
            if(m_poise <= 0 && m_st < 4 && m_hp > 0)
            {
                m_st = 4;
                m_tm = 90;
                m_poise = m_max_poise;
                hide_ground_fx();
                hitstop = 4;
                shake = 8;
                set_banner("MORGAN STAGGERED! 1.4x DMG!");
                banner_hold = 90;
            }

            // BOSS VICTORY -> BOUNTY SCREEN!
            if(m_hp <= 0 && m_st != 5)
            {
                m_hp = 0;
                m_st = 5;
                m_pal.set_fade_intensity(0);
                hide_arm();
                hide_ground_fx();
                update_bar(m_hp_bar, 0, m_max, UI_HP_BOSS_BASE);
                morgan.set_item(bn::sprite_items::morgan_boss, 15);
                set_banner("AXE-HAND MORGAN DEFEATED!");
                stats.hp_left = l_hp;
                stats.parries = parry_count;
                stats.seconds = max_i(1, tick / 60);
                wait_frames(100);
                return GameState::VICTORY_SCREEN;
            }

            // MORGAN CANON MELEE BOSS AI (Cleave / Lunge Chop / Ground-Splitter Fissure)
            if(m_st == 0)
            {
                hide_ground_fx();
                bn::fixed spd = p2 ? bn::fixed(0.95) : bn::fixed(0.75);
                bn::fixed dmx = lx - mx, dmy = ly - my;
                if(dmx > 10) mx += spd; else if(dmx < -10) mx -= spd;
                if(dmy > 8) my += spd; else if(dmy < -8) my -= spd;
                mx = clamp_fx(mx, bn::fixed(-90), bn::fixed(90));
                my = clamp_fx(my, bn::fixed(-28), bn::fixed(42));

                int mcol = WALK_SEQ[(++m_wt / 10) & 3];
                if(abs_fx(dmx) >= abs_fx(dmy)) { morgan.set_item(bn::sprite_items::morgan_boss, 8 + mcol); morgan.set_horizontal_flip(dmx < 0); }
                else { morgan.set_item(bn::sprite_items::morgan_boss, (dmy >= 0 ? 0 : 4) + mcol); morgan.set_horizontal_flip(false); }

                if(--m_tm <= 0 && abs_fx(dmx) < 68 && abs_fx(dmy) < 44)
                {
                    m_st = 1;
                    m_mv = tick % 3; // 0=Axe Cleave, 1=Lunge Chop, 2=Ground-Splitter Slam
                    m_tm = p2 ? 32 : 40;
                    m_hit = false;
                    m_lock_left = (lx < mx);
                    morgan.set_item(bn::sprite_items::morgan_boss, 12);
                    morgan.set_horizontal_flip(m_lock_left);
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_ALERT);
                    vfx.set_position(mx, my - 30);
                    vfx_t = 18;
                    if(banner_hold == 0)
                    {
                        set_banner(m_mv == 2 ? "GROUND-SPLITTER! PARRY [L]!" :
                                   (m_mv == 1 ? "LUNGE CHOP! PARRY [L]!" : "HEAVY AXE CLEAVE!"));
                        banner_hold = 35;
                    }
                }
            }
            else if(m_st == 1) // Telegraph windup (55% track, 45% aim-lock!)
            {
                int total_w = p2 ? 32 : 40;
                if(m_tm > (total_w * 45) / 100) m_lock_left = (lx < mx);
                morgan.set_item(bn::sprite_items::morgan_boss, 12);
                morgan.set_horizontal_flip(m_lock_left);

                // Show glowing ground telegraph markers
                int dir_s = m_lock_left ? -1 : 1;
                int count = (m_mv == 2) ? 4 : 2;
                for(int i = 0; i < 4; ++i)
                {
                    bool show = (i < count) && ((tick / 4) % 2 == 0);
                    ground_fx[i].set_visible(show);
                    if(show)
                    {
                        ground_fx[i].set_item(bn::sprite_items::ui_fx, UI_DANGER);
                        ground_fx[i].set_position(clamp_fx(mx + dir_s * (22 + i * 18), bn::fixed(-104), bn::fixed(104)), my + 18);
                        ground_fx[i].set_z_order(80);
                    }
                }

                if(--m_tm <= 0)
                {
                    m_st = 2;
                    m_tm = 16;
                    morgan.set_item(bn::sprite_items::morgan_boss, 13);
                    shake = (m_mv == 2) ? 10 : 5;
                }
            }
            else if(m_st == 2) // Active melee swing / Ground-Splitter Earth Cracks
            {
                int dir_s = m_lock_left ? -1 : 1;
                if(m_mv == 1)
                {
                    mx = clamp_fx(mx + dir_s * bn::fixed(2.3), bn::fixed(-90), bn::fixed(90));
                }

                // Tear physical Earth Fissure cracks along floor for Ground-Splitter Slam!
                if(m_mv == 2)
                {
                    int prog = min_i(4, 1 + (16 - m_tm) / 3);
                    for(int i = 0; i < 4; ++i)
                    {
                        bool show = (i < prog);
                        ground_fx[i].set_visible(show);
                        if(show)
                        {
                            ground_fx[i].set_item(bn::sprite_items::ui_fx, UI_CRACK);
                            ground_fx[i].set_position(clamp_fx(mx + dir_s * (22 + i * 18), bn::fixed(-104), bn::fixed(104)), my + 18);
                            ground_fx[i].set_z_order(75);
                        }
                    }
                }
                else
                {
                    hide_ground_fx();
                }

                if(!m_hit && l_inv == 0)
                {
                    bool in_front = (m_lock_left ? (lx <= mx + 12) : (lx >= mx - 12));
                    bn::fixed rx = (m_mv == 2) ? 84 : 46;
                    bn::fixed ry = (m_mv == 2) ? 28 : 34;
                    if(in_front && abs_fx(lx - mx) < rx && abs_fx(ly - my) < ry)
                    {
                        m_hit = true;
                        if(parry_w > 0)
                        {
                            ++parry_count;
                            m_poise -= 45;
                            hitstop = 4;
                            shake = 7;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_RING);
                            vfx.set_position(lx, ly);
                            vfx_t = 12;
                            set_banner("PERFECT PARRY! +45 POISE!");
                            banner_hold = 50;
                        }
                        else
                        {
                            l_hp -= guard ? 6 : (m_mv == 2 ? 22 : 16);
                            l_inv = 34;
                            shake = 8;
                            if(!guard) { l_st = 5; l_tm = 16; hide_arm(); }
                        }
                    }
                }

                if(--m_tm <= 0)
                {
                    m_st = 3;
                    m_tm = p2 ? 36 : 46;
                    morgan.set_item(bn::sprite_items::morgan_boss, 14);
                }
            }
            else if(m_st == 3) // Recovery punish window
            {
                if(m_tm < 24) hide_ground_fx();
                if(--m_tm <= 0) { m_st = 0; m_tm = p2 ? 26 : 38; }
            }
            else if(m_st == 4) // Staggered!
            {
                morgan.set_item(bn::sprite_items::morgan_boss, 14);
                morgan.set_x(mx + ((tick & 2) ? 1 : -1));
                if(--m_tm <= 0) { m_st = 0; m_tm = 28; }
            }

            if(m_st != 4) morgan.set_position(mx, my);

            // TRUE FOOT-BASED Y-DEPTH SORTING!
            luffy.set_z_order(-(ly.integer() + 14));
            morgan.set_z_order(-(my.integer() + 26));

            if(l_hp <= 0)
            {
                l_hp = 0;
                update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                luffy.set_visible(true);
                luffy.set_item(bn::sprite_items::luffy_combat_side, 15);
                m_pal.set_fade_intensity(0);
                set_banner("DEFEATED! PRESS [A] TO RETRY");
                while(!bn::keypad::a_pressed() && !bn::keypad::start_pressed()) bn::core::update();
                return GameState::SHELLS_TOWN_MORGAN;
            }

            if(banner_hold == 0 && (tick % 20) == 0 && m_st != 4)
            {
                set_banner(p2 ? "TYRANT PHASE 2! PARRY [L]!" : "B:Pistol A:Gatling R:Whip L:Parry");
            }
        }
    }

    // =========================================================================
    // ACT 5: VICTORY & BOUNTY SCREEN (Rank S/A/B/C + Rematch or New Journey)
    // =========================================================================
    GameState run_victory_screen(bn::sprite_text_generator& text_gen, const FightStats& stats)
    {
        bn::bg_palettes::set_transparent_color(bn::color(4, 6, 14));
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells.create_bg(0, 0);

        // Dark victory card backdrop
        bn::vector<bn::sprite_ptr, 64> panel;
        for(int r = 0; r < 6; ++r)
        {
            for(int c = 0; c < 10; ++c)
            {
                bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(
                    -72 + c * 16, -42 + r * 16, (r == 0 || r == 5) ? UI_PANEL_RIM : UI_PANEL_FILL);
                p.set_z_order(-400);
                panel.push_back(p);
            }
        }

        bn::sprite_ptr luffy_port = bn::sprite_items::foosha_npcs.create_sprite(-56, -8, 12);
        luffy_port.set_z_order(-450);
        bn::sprite_ptr star_l = bn::sprite_items::ui_fx.create_sprite(-68, -42, UI_STAR_BADGE);
        star_l.set_z_order(-450);
        bn::sprite_ptr star_r = bn::sprite_items::ui_fx.create_sprite(68, -42, UI_STAR_BADGE);
        star_r.set_z_order(-450);

        // Grade calculation
        char rank = 'C';
        if(stats.hp_left >= 85 && stats.parries >= 2) rank = 'S';
        else if(stats.hp_left >= 60) rank = 'A';
        else if(stats.hp_left >= 30) rank = 'B';

        char stat_line[48];
        int p = append_str(stat_line, 0, "RANK ");
        stat_line[p++] = rank;
        stat_line[p] = '\0';
        p = append_str(stat_line, p, "  PARRIES:");
        p = append_int(stat_line, p, stats.parries);

        char time_line[48];
        p = append_str(time_line, 0, "TIME:");
        p = append_int(time_line, p, stats.seconds);
        p = append_str(time_line, p, "s  HP:");
        append_int(time_line, p, stats.hp_left);

        bn::vector<bn::sprite_ptr, 64> hud;
        text_gen.set_center_alignment();
        text_gen.generate(0, -42, "SHELLS TOWN LIBERATED!", hud);
        text_gen.set_left_alignment();
        text_gen.generate(-32, -20, stat_line, hud);
        text_gen.generate(-32, -4, time_line, hud);
        text_gen.generate(-32, 12, "EAST BLUE CLEARED!", hud);
        text_gen.set_center_alignment();
        text_gen.generate(0, 38, "A:Rematch  B:Foosha", hud);

        int tick = 0;
        while(true)
        {
            bn::core::update();
            ++tick;
            star_l.set_y(-42 + ((tick / 16) % 2));
            star_r.set_y(-42 + ((tick / 16) % 2));

            if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) return GameState::SHELLS_TOWN_MORGAN;
            if(bn::keypad::b_pressed()) return GameState::FOOSHA_PORT;
        }
    }
}

int main()
{
    bn::core::init();
    bn::sprite_text_generator text_gen(common::variable_8x16_sprite_font);
    text_gen.set_z_order(-500);

    GameState state = GameState::FOOSHA_PORT;
    FightStats stats = {120, 0, 1};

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
                state = run_shells_town_morgan(text_gen, stats);
                break;
            case GameState::VICTORY_SCREEN:
                state = run_victory_screen(text_gen, stats);
                break;
        }
        wait_frames(15);
    }
}
// === END OF PATCH 1 MAIN.CPP ===
