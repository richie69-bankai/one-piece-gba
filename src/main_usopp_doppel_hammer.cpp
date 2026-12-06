#include "bn_backdrop.h"
#include "bn_color.h"
#include "bn_colors.h"
#include "bn_core.h"
#include "bn_fixed.h"
#include "bn_keypad.h"
#include "bn_optional.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_font.h"
#include "bn_sprite_palette_ptr.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_text_generator.h"
#include "bn_vector.h"

#include "bn_regular_bg_items_shells_bg.h"
#include "bn_sprite_items_brook.h"
#include "bn_sprite_items_chopper.h"
#include "bn_sprite_items_franky.h"
#include "bn_sprite_items_luffy.h"
#include "bn_sprite_items_nami.h"
#include "bn_sprite_items_pixel_font.h"
#include "bn_sprite_items_robin.h"
#include "bn_sprite_items_sanji.h"
#include "bn_sprite_items_usopp.h"
#include "bn_sprite_items_zoro.h"

namespace
{
    constexpr int TOTAL_FRAMES = 16;
    constexpr int CHAR_COUNT = 9;
    constexpr int GROUND_Y = 2;
    constexpr int ARENA_LEFT = -96;
    constexpr int ARENA_RIGHT = 96;

    enum class CharId
    {
        LUFFY = 0,
        ZORO = 1,
        SANJI = 2,
        NAMI = 3,
        USOPP = 4,
        CHOPPER = 5,
        ROBIN = 6,
        FRANKY = 7,
        BROOK = 8
    };

    enum class Action
    {
        IDLE,
        RUN,
        JUMP,
        ROLL,
        COMBO_1,
        COMBO_2,
        COMBO_3,
        BLOCK,
        SPECIAL_WINDUP,
        SPECIAL_STRIKE,
        HURT,
        MEAT
    };

    struct FighterMeta
    {
        const char* sandbox_title;
        const char* inspect_title;
        const char* special_label;
        bn::fixed run_speed;
        int run_step_ticks;
    };

    constexpr FighterMeta FIGHTERS[CHAR_COUNT] = {
        {"SANDBOX: LUFFY",   "INSPECT: LUFFY",   "F13: GOMU PISTOL",      bn::fixed(1.8), 6},
        {"SANDBOX: ZORO",    "INSPECT: ZORO",    "F13: SANTORYU SLASH",   bn::fixed(1.6), 6},
        {"SANDBOX: SANJI",   "INSPECT: SANJI",   "F13: DIABLE JAMBE",     bn::fixed(2.2), 5},
        {"SANDBOX: NAMI",    "INSPECT: NAMI",    "F13: THUNDERBOLT",      bn::fixed(1.7), 6},
        {"SANDBOX: USOPP",   "INSPECT: USOPP",   "F13: FIREBIRD STAR",    bn::fixed(1.6), 6},
        {"SANDBOX: CHOPPER", "INSPECT: CHOPPER", "F13: HEAVY POINT",      bn::fixed(1.9), 5},
        {"SANDBOX: ROBIN",   "INSPECT: ROBIN",   "F13: GIGANTESCO MANO",  bn::fixed(1.7), 6},
        {"SANDBOX: FRANKY",  "INSPECT: FRANKY",  "F13: COUP DE VENT",     bn::fixed(1.5), 7},
        {"SANDBOX: BROOK",   "INSPECT: BROOK",   "F13: HANAUTA SANCHO",   bn::fixed(2.1), 5}
    };

    constexpr const char* FRAME_LABELS[TOTAL_FRAMES] = {
        "F00: IDLE 1",
        "F01: IDLE 2",
        "F02: RUN STRIDE 1",
        "F03: RUN PASS 1",
        "F04: RUN STRIDE 2",
        "F05: RUN PASS 2",
        "F06: JUMP",
        "F07: DODGE ROLL",
        "F08: LIGHT HIT 1",
        "F09: LIGHT HIT 2",
        "F10: HEAVY FINISHER",
        "F11: BLOCK / PARRY",
        "F12: SPECIAL WINDUP",
        "F13: SPECIAL STRIKE",
        "F14: HURT RECOIL",
        "F15: EAT MEAT"
    };

    const bn::sprite_item& char_sprite_item(CharId id)
    {
        switch(id)
        {
            case CharId::ZORO:    return bn::sprite_items::zoro;
            case CharId::SANJI:   return bn::sprite_items::sanji;
            case CharId::NAMI:    return bn::sprite_items::nami;
            case CharId::USOPP:   return bn::sprite_items::usopp;
            case CharId::CHOPPER: return bn::sprite_items::chopper;
            case CharId::ROBIN:   return bn::sprite_items::robin;
            case CharId::FRANKY:  return bn::sprite_items::franky;
            case CharId::BROOK:   return bn::sprite_items::brook;
            case CharId::LUFFY:
            default:              return bn::sprite_items::luffy;
        }
    }

    const char* frame_label(CharId id, int frame)
    {
        if(frame == 13)
        {
            return FIGHTERS[static_cast<int>(id)].special_label;
        }
        if(frame < 0 || frame >= TOTAL_FRAMES)
        {
            return "F00: IDLE 1";
        }
        return FRAME_LABELS[frame];
    }

    void clear_fade(bn::sprite_ptr& spr)
    {
        bn::sprite_palette_ptr pal = spr.palette();
        pal.set_fade_intensity(0);
    }
}

int main()
{
    bn::core::init();
    bn::backdrop::set_color(bn::color(4, 10, 18));

    bn::regular_bg_ptr arena_bg = bn::regular_bg_items::shells_bg.create_bg(0, 0);
    arena_bg.set_priority(3);

    bn::sprite_font pixel_font(bn::sprite_items::pixel_font);
    bn::sprite_text_generator text_gen(pixel_font);
    text_gen.set_bg_priority(0);
    text_gen.set_z_order(-10);
    text_gen.set_center_alignment();

    CharId current_char = CharId::LUFFY;
    bn::sprite_ptr fighter_spr = char_sprite_item(current_char).create_sprite(0, GROUND_Y, 0);
    fighter_spr.set_z_order(1);

    // Doppelganger / decoy clone sprite for Usopp's L special
    bn::optional<bn::sprite_ptr> clone_spr;
    bn::fixed clone_x = 0;
    bn::fixed clone_y = GROUND_Y;
    int clone_timer = 0;

    // Flying Firebird projectile sprite launched from Usopp's slingshot on L
    bn::optional<bn::sprite_ptr> firebird_spr;
    bn::fixed fb_x = 0;
    bn::fixed fb_y = GROUND_Y;
    bn::fixed fb_vx = 0;
    int fb_timer = 0;
    bool fb_launched_this_special = false;

    bn::vector<bn::sprite_ptr, 64> header_text;
    bn::vector<bn::sprite_ptr, 48> footer_text;

    bool inspector_mode = false;
    int inspect_frame = 0;
    int auto_play_mode = 0; // 0 = OFF, 1 = FAST, 2 = SLOW-MO
    bool run_loop_only = false;

    bn::fixed px = 0;
    bn::fixed py = GROUND_Y;
    bn::fixed pvy = 0;
    bool facing_right = true;

    Action act = Action::IDLE;
    int act_timer = 0;
    int combo_window = 0;
    int combo_step = 0;
    bool combo_queued = false;
    int parry_flash = 0;
    bool next_down_is_hurt = false;

    int tick = 0;
    int cur_frame = 0;
    int last_shown_frame = -1;
    bool header_dirty = true;

    auto clear_usopp_effects = [&]() {
        clone_spr.reset();
        clone_timer = 0;
        firebird_spr.reset();
        fb_timer = 0;
        fb_launched_this_special = false;
    };

    auto spawn_doppelganger = [&](bn::fixed pos_x, bn::fixed pos_y, bool dir_right) {
        if(!clone_spr.has_value())
        {
            clone_spr = bn::sprite_items::usopp.create_sprite(pos_x, pos_y, 12);
            clone_spr->set_z_order(2);
        }
        clone_x = pos_x;
        clone_y = pos_y;
        clone_timer = 45;
        clone_spr->set_position(clone_x, clone_y);
        clone_spr->set_horizontal_flip(!dir_right);
        clone_spr->set_tiles(bn::sprite_items::usopp.tiles_item(), 12);
        bn::sprite_palette_ptr c_pal = clone_spr->palette();
        c_pal.set_fade(bn::colors::cyan, bn::fixed(0.45));
    };

    auto spawn_firebird = [&](bn::fixed start_x, bn::fixed start_y, bool dir_right) {
        if(!firebird_spr.has_value())
        {
            firebird_spr = bn::sprite_items::usopp.create_sprite(start_x, start_y, 13);
            firebird_spr->set_z_order(0);
        }
        fb_x = start_x;
        fb_y = start_y;
        fb_vx = dir_right ? bn::fixed(4.4) : bn::fixed(-4.4);
        fb_timer = 38;
        firebird_spr->set_position(fb_x, fb_y);
        firebird_spr->set_horizontal_flip(!dir_right);
        firebird_spr->set_tiles(bn::sprite_items::usopp.tiles_item(), 13);
        bn::sprite_palette_ptr fb_pal = firebird_spr->palette();
        fb_pal.set_fade(bn::colors::orange, bn::fixed(0.35));
    };

    auto redraw_header = [&]() {
        header_text.clear();
        const FighterMeta& fm = FIGHTERS[static_cast<int>(current_char)];
        if(!inspector_mode)
        {
            text_gen.generate(0, -68, fm.sandbox_title, header_text);
            text_gen.generate(0, -56, "SEL:NEXT  START:INSPECT", header_text);
        }
        else
        {
            text_gen.generate(0, -68, fm.inspect_title, header_text);
            if(run_loop_only)
            {
                text_gen.generate(0, -56, "RUN LOOP  B:ALL  A:PLAY", header_text);
            }
            else if(auto_play_mode == 1)
            {
                text_gen.generate(0, -56, "AUTO:FAST B:RUN  SEL:CH", header_text);
            }
            else if(auto_play_mode == 2)
            {
                text_gen.generate(0, -56, "AUTO:SLOW B:RUN  SEL:CH", header_text);
            }
            else
            {
                text_gen.generate(0, -56, "L/R:STEP  A:PLAY B:RUN", header_text);
            }
        }
        header_dirty = false;
    };

    auto redraw_footer = [&](int frame_idx) {
        footer_text.clear();
        text_gen.generate(0, 64, frame_label(current_char, frame_idx), footer_text);
        last_shown_frame = frame_idx;
    };

    auto switch_fighter = [&]() {
        int next_idx = (static_cast<int>(current_char) + 1) % CHAR_COUNT;
        current_char = static_cast<CharId>(next_idx);
        fighter_spr.set_item(char_sprite_item(current_char), cur_frame);
        clear_fade(fighter_spr);
        clear_usopp_effects();
        act = Action::IDLE;
        act_timer = 0;
        combo_window = 0;
        combo_step = 0;
        combo_queued = false;
        parry_flash = 0;
        header_dirty = true;
        last_shown_frame = -1;
    };

    while(true)
    {
        ++tick;

        if(bn::keypad::select_pressed())
        {
            switch_fighter();
        }

        if(bn::keypad::start_pressed())
        {
            inspector_mode = !inspector_mode;
            act = Action::IDLE;
            act_timer = 0;
            parry_flash = 0;
            clear_fade(fighter_spr);
            clear_usopp_effects();
            if(inspector_mode)
            {
                px = 0;
                py = GROUND_Y;
                pvy = 0;
                inspect_frame = cur_frame;
                auto_play_mode = 0;
                run_loop_only = false;
            }
            header_dirty = true;
            last_shown_frame = -1;
        }

        if(header_dirty)
        {
            redraw_header();
        }

        if(inspector_mode)
        {
            if(bn::keypad::left_pressed())
            {
                auto_play_mode = 0;
                header_dirty = true;
                if(run_loop_only)
                {
                    inspect_frame = (inspect_frame <= 2 || inspect_frame > 5) ? 5 : (inspect_frame - 1);
                }
                else
                {
                    inspect_frame = (inspect_frame + TOTAL_FRAMES - 1) % TOTAL_FRAMES;
                }
            }
            else if(bn::keypad::right_pressed())
            {
                auto_play_mode = 0;
                header_dirty = true;
                if(run_loop_only)
                {
                    inspect_frame = (inspect_frame < 2 || inspect_frame >= 5) ? 2 : (inspect_frame + 1);
                }
                else
                {
                    inspect_frame = (inspect_frame + 1) % TOTAL_FRAMES;
                }
            }

            if(bn::keypad::up_pressed() || bn::keypad::down_pressed())
            {
                facing_right = !facing_right;
            }

            if(bn::keypad::a_pressed())
            {
                auto_play_mode = (auto_play_mode + 1) % 3;
                header_dirty = true;
            }

            if(bn::keypad::b_pressed())
            {
                run_loop_only = !run_loop_only;
                if(run_loop_only)
                {
                    inspect_frame = 2;
                    if(auto_play_mode == 0) auto_play_mode = 1;
                }
                header_dirty = true;
            }

            if(auto_play_mode > 0)
            {
                int step = (auto_play_mode == 1) ? 7 : 18;
                if((tick % step) == 0)
                {
                    if(run_loop_only)
                    {
                        inspect_frame = (inspect_frame < 2 || inspect_frame >= 5) ? 2 : (inspect_frame + 1);
                    }
                    else
                    {
                        inspect_frame = (inspect_frame + 1) % TOTAL_FRAMES;
                    }
                }
            }

            cur_frame = inspect_frame;
            fighter_spr.set_position(0, GROUND_Y);
            fighter_spr.set_horizontal_flip(!facing_right);
            fighter_spr.set_tiles(char_sprite_item(current_char).tiles_item(), cur_frame);
            clear_fade(fighter_spr);

            if(cur_frame != last_shown_frame)
            {
                redraw_footer(cur_frame);
            }

            bn::core::update();
            continue;
        }

        const FighterMeta& fm = FIGHTERS[static_cast<int>(current_char)];

        if(combo_window > 0) --combo_window;
        if(parry_flash > 0) --parry_flash;

        bool on_ground = (py >= GROUND_Y);

        if(act == Action::IDLE || act == Action::RUN || act == Action::JUMP || act == Action::BLOCK)
        {
            if(bn::keypad::r_pressed())
            {
                parry_flash = 12;
            }

            if(bn::keypad::r_held() && on_ground)
            {
                act = Action::BLOCK;
            }
            else if(bn::keypad::a_pressed())
            {
                act = Action::ROLL;
                act_timer = 18;
            }
            else if(bn::keypad::l_pressed())
            {
                act = Action::SPECIAL_WINDUP;
                act_timer = 12;
                fb_launched_this_special = false;
                if(current_char == CharId::USOPP)
                {
                    spawn_doppelganger(px, py, facing_right);
                }
            }
            else if(bn::keypad::b_pressed())
            {
                if(current_char == CharId::USOPP)
                {
                    // Usopp's B button uses only hammer / melee strike (never slingshot)
                    act = Action::COMBO_3;
                    combo_step = 0;
                    act_timer = 18;
                }
                else if(combo_window > 0 && combo_step == 1)
                {
                    act = Action::COMBO_2;
                    combo_step = 2;
                    act_timer = 14;
                }
                else if(combo_window > 0 && combo_step == 2)
                {
                    act = Action::COMBO_3;
                    combo_step = 0;
                    act_timer = 20;
                }
                else
                {
                    act = Action::COMBO_1;
                    combo_step = 1;
                    act_timer = 14;
                }
                combo_queued = false;
                combo_window = 0;
            }
            else if(bn::keypad::down_pressed() && on_ground)
            {
                if(next_down_is_hurt)
                {
                    act = Action::HURT;
                    act_timer = 24;
                }
                else
                {
                    act = Action::MEAT;
                    act_timer = 32;
                }
                next_down_is_hurt = !next_down_is_hurt;
            }
            else
            {
                bool moving = false;
                if(bn::keypad::left_held())
                {
                    px -= fm.run_speed;
                    facing_right = false;
                    moving = true;
                }
                else if(bn::keypad::right_held())
                {
                    px += fm.run_speed;
                    facing_right = true;
                    moving = true;
                }

                if(bn::keypad::up_pressed() && on_ground)
                {
                    pvy = bn::fixed(-4.8);
                    on_ground = false;
                }

                if(!on_ground)
                {
                    act = Action::JUMP;
                }
                else if(moving)
                {
                    act = Action::RUN;
                }
                else
                {
                    act = Action::IDLE;
                }
            }
        }
        else if(act == Action::ROLL)
        {
            --act_timer;
            px += facing_right ? bn::fixed(2.8) : bn::fixed(-2.8);
            if(act_timer <= 0) act = Action::IDLE;
        }
        else if(act == Action::COMBO_1 || act == Action::COMBO_2 || act == Action::COMBO_3)
        {
            if(current_char != CharId::USOPP && bn::keypad::b_pressed() && act != Action::COMBO_3)
            {
                combo_queued = true;
            }
            --act_timer;
            if(act_timer == 10)
            {
                px += facing_right ? bn::fixed(3) : bn::fixed(-3);
            }
            if(act_timer <= 0)
            {
                if(combo_queued && act == Action::COMBO_1)
                {
                    act = Action::COMBO_2;
                    combo_step = 2;
                    act_timer = 14;
                    combo_queued = false;
                }
                else if(combo_queued && act == Action::COMBO_2)
                {
                    act = Action::COMBO_3;
                    combo_step = 0;
                    act_timer = 20;
                    combo_queued = false;
                }
                else
                {
                    act = Action::IDLE;
                    combo_window = 16;
                }
            }
        }
        else if(act == Action::SPECIAL_WINDUP)
        {
            --act_timer;
            if(act_timer <= 0)
            {
                act = Action::SPECIAL_STRIKE;
                act_timer = 24;
                if(current_char == CharId::USOPP && !fb_launched_this_special)
                {
                    fb_launched_this_special = true;
                    bn::fixed muzzle_x = px + (facing_right ? bn::fixed(24) : bn::fixed(-24));
                    spawn_firebird(muzzle_x, py - bn::fixed(4), facing_right);
                }
            }
        }
        else if(act == Action::SPECIAL_STRIKE)
        {
            --act_timer;
            if(current_char != CharId::USOPP && act_timer > 14)
            {
                px += facing_right ? bn::fixed(2.2) : bn::fixed(-2.2);
            }
            if(act_timer <= 0) act = Action::IDLE;
        }
        else if(act == Action::HURT)
        {
            --act_timer;
            if(act_timer > 16)
            {
                px += facing_right ? bn::fixed(-1.6) : bn::fixed(1.6);
            }
            if(act_timer <= 0) act = Action::IDLE;
        }
        else if(act == Action::MEAT)
        {
            --act_timer;
            if(act_timer <= 0) act = Action::IDLE;
        }

        if(py < GROUND_Y || pvy < 0)
        {
            py += pvy;
            pvy += bn::fixed(0.26);
            if(py >= GROUND_Y)
            {
                py = GROUND_Y;
                pvy = 0;
            }
        }
        if(px < ARENA_LEFT) px = ARENA_LEFT;
        if(px > ARENA_RIGHT) px = ARENA_RIGHT;

        // Update Usopp doppelganger decoy
        if(clone_spr.has_value())
        {
            --clone_timer;
            if(clone_timer <= 0)
            {
                clone_spr.reset();
            }
            else if(clone_timer < 15)
            {
                bn::sprite_palette_ptr c_pal = clone_spr->palette();
                c_pal.set_fade(bn::colors::cyan, bn::fixed(0.75));
            }
        }

        // Update active Firebird projectile
        if(firebird_spr.has_value())
        {
            --fb_timer;
            fb_x += fb_vx;
            if(fb_timer <= 0 || fb_x < bn::fixed(-128) || fb_x > bn::fixed(128))
            {
                firebird_spr.reset();
            }
            else
            {
                firebird_spr->set_position(fb_x, fb_y);
            }
        }

        switch(act)
        {
            case Action::IDLE:
                cur_frame = (tick / 22) & 1;
                break;
            case Action::RUN:
                cur_frame = 2 + ((tick / fm.run_step_ticks) % 4);
                break;
            case Action::JUMP:
                cur_frame = 6;
                break;
            case Action::ROLL:
                cur_frame = 7;
                break;
            case Action::COMBO_1:
                cur_frame = (current_char == CharId::USOPP) ? 10 : 8;
                break;
            case Action::COMBO_2:
                cur_frame = (current_char == CharId::USOPP) ? 10 : 9;
                break;
            case Action::COMBO_3:
                cur_frame = 10;
                break;
            case Action::BLOCK:
                cur_frame = 11;
                break;
            case Action::SPECIAL_WINDUP:
                cur_frame = 12;
                break;
            case Action::SPECIAL_STRIKE:
                cur_frame = 13;
                break;
            case Action::HURT:
                cur_frame = 14;
                break;
            case Action::MEAT:
                cur_frame = 15;
                break;
        }

        fighter_spr.set_position(px, py);
        fighter_spr.set_horizontal_flip(!facing_right);
        fighter_spr.set_tiles(char_sprite_item(current_char).tiles_item(), cur_frame);

        bn::sprite_palette_ptr pal = fighter_spr.palette();
        if(parry_flash > 0)
        {
            pal.set_fade(bn::colors::yellow, bn::fixed(0.55));
        }
        else if(act == Action::HURT)
        {
            pal.set_fade(bn::colors::red, bn::fixed(0.5));
        }
        else if(act == Action::MEAT)
        {
            pal.set_fade(bn::colors::green, bn::fixed(0.35));
        }
        else
        {
            pal.set_fade_intensity(0);
        }

        if(cur_frame != last_shown_frame)
        {
            redraw_footer(cur_frame);
        }

        bn::core::update();
    }
}
