#include "bn_backdrop.h"
#include "bn_camera_ptr.h"
#include "bn_color.h"
#include "bn_colors.h"
#include "bn_core.h"
#include "bn_fixed.h"
#include "bn_keypad.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_font.h"
#include "bn_sprite_palette_ptr.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_text_generator.h"
#include "bn_vector.h"

#include "bn_regular_bg_items_shells_bg.h"
#include "bn_sprite_items_luffy.h"
#include "bn_sprite_items_pixel_font.h"

namespace
{
    constexpr int GROUND_Y = 12;
    constexpr int ARENA_LEFT = -96;
    constexpr int ARENA_RIGHT = 96;

    enum class Action
    {
        IDLE,
        RUN,
        JUMP,
        ROLL,
        ATTACK,
        BLOCK,
        SPECIAL,
        HURT,
        MEAT
    };

    constexpr const char* FRAME_NAMES[16] = {
        "00: IDLE 1",
        "01: IDLE 2",
        "02: RUN 1",
        "03: RUN 2",
        "04: RUN 3",
        "05: RUN 4",
        "06: JUMP",
        "07: DODGE ROLL",
        "08: LIGHT HIT 1",
        "09: LIGHT HIT 2",
        "10: HEAVY HIT 3",
        "11: BLOCK / PARRY",
        "12: SPECIAL WINDUP",
        "13: GOMU PISTOL",
        "14: HURT RECOIL",
        "15: EAT MEAT"
    };
}

int main()
{
    bn::core::init();
    bn::backdrop::set_color(bn::color(4, 12, 22));

    bn::camera_ptr camera = bn::camera_ptr::create(0, 0);
    bn::regular_bg_ptr bg = bn::regular_bg_items::shells_bg.create_bg(0, 0);
    bg.set_camera(camera);
    bg.set_priority(3);

    bn::sprite_font font(bn::sprite_items::pixel_font);
    bn::sprite_text_generator text_gen(font);
    text_gen.set_bg_priority(0);
    text_gen.set_z_order(-10);

    bn::sprite_ptr luffy = bn::sprite_items::luffy.create_sprite(0, GROUND_Y, 0);
    luffy.set_camera(camera);
    luffy.set_z_order(1);

    bn::vector<bn::sprite_ptr, 64> header_text;
    bn::vector<bn::sprite_ptr, 48> footer_text;

    bool inspector_mode = false;
    bool ui_dirty = true;
    int inspect_frame = 0;
    bool inspect_autoplay = false;
    bool inspect_slowmo = false;

    bn::fixed px = 0;
    bn::fixed py = GROUND_Y;
    bn::fixed pvy = 0;
    bool facing_right = true;
    Action act = Action::IDLE;
    int act_timer = 0;
    int combo_step = 0;
    int combo_window = 0;
    int parry_flash = 0;
    int shake_timer = 0;
    int frame_count = 0;
    int shown_frame = 0;
    int last_labeled_frame = -1;

    auto redraw_header = [&]() {
        header_text.clear();
        text_gen.set_center_alignment();
        if(!inspector_mode)
        {
            text_gen.generate(0, -68, "LUFFY ANIMATION SANDBOX", header_text);
            text_gen.generate(0, -56, "START: FRAME INSPECTOR", header_text);
        }
        else
        {
            text_gen.generate(0, -68, "FRAME INSPECTOR (START:BACK)", header_text);
            if(inspect_autoplay)
            {
                text_gen.generate(0, -56, inspect_slowmo ? "A:AUTO SLOW  UP:FLIP" : "A:AUTO NORM  UP:FLIP", header_text);
            }
            else
            {
                text_gen.generate(0, -56, "L/R:STEP  A:AUTO  UP:FLIP", header_text);
            }
        }
        ui_dirty = false;
    };

    auto redraw_footer = [&](int fidx) {
        footer_text.clear();
        text_gen.set_center_alignment();
        text_gen.generate(0, 56, FRAME_NAMES[fidx & 15], footer_text);
        if(!inspector_mode)
        {
            text_gen.generate(0, 68, "B:COMBO A:ROLL L:PISTOL R:BLK", footer_text);
        }
        else
        {
            text_gen.generate(0, 68, "SEL:MEAT  DOWN:HURT", footer_text);
        }
        last_labeled_frame = fidx;
    };

    while(true)
    {
        ++frame_count;

        if(bn::keypad::start_pressed())
        {
            inspector_mode = !inspector_mode;
            act = Action::IDLE;
            act_timer = 0;
            px = 0;
            py = GROUND_Y;
            pvy = 0;
            parry_flash = 0;
            shake_timer = 0;
            ui_dirty = true;
            last_labeled_frame = -1;
        }

        if(ui_dirty)
        {
            redraw_header();
        }

        if(shake_timer > 0)
        {
            --shake_timer;
            int sx = (frame_count & 1) ? 2 : -2;
            int sy = (frame_count & 2) ? 1 : -1;
            camera.set_position(sx, sy);
        }
        else
        {
            camera.set_position(0, 0);
        }

        bn::sprite_palette_ptr pal = luffy.palette();
        pal.set_fade_intensity(0);

        if(inspector_mode)
        {
            if(bn::keypad::left_pressed())
            {
                inspect_autoplay = false;
                inspect_frame = (inspect_frame + 15) % 16;
                ui_dirty = true;
            }
            else if(bn::keypad::right_pressed())
            {
                inspect_autoplay = false;
                inspect_frame = (inspect_frame + 1) % 16;
                ui_dirty = true;
            }
            else if(bn::keypad::up_pressed() || bn::keypad::down_pressed())
            {
                facing_right = !facing_right;
            }
            else if(bn::keypad::a_pressed())
            {
                if(!inspect_autoplay)
                {
                    inspect_autoplay = true;
                    inspect_slowmo = false;
                }
                else if(!inspect_slowmo)
                {
                    inspect_slowmo = true;
                }
                else
                {
                    inspect_autoplay = false;
                }
                ui_dirty = true;
            }

            if(inspect_autoplay)
            {
                int rate = inspect_slowmo ? 24 : 10;
                if((frame_count % rate) == 0)
                {
                    inspect_frame = (inspect_frame + 1) % 16;
                }
            }

            shown_frame = inspect_frame;
            luffy.set_position(0, GROUND_Y);
            luffy.set_horizontal_flip(!facing_right);
            luffy.set_tiles(bn::sprite_items::luffy.tiles_item(), shown_frame);

            if(shown_frame != last_labeled_frame)
            {
                redraw_footer(shown_frame);
            }

            bn::core::update();
            continue;
        }

        // ============================================================
        // PLAYABLE SANDBOX MODE
        // ============================================================
        if(combo_window > 0) --combo_window;
        if(parry_flash > 0) --parry_flash;

        if(act == Action::IDLE || act == Action::RUN || act == Action::BLOCK)
        {
            if(bn::keypad::r_pressed())
            {
                parry_flash = 10;
            }

            if(bn::keypad::r_held() && py >= GROUND_Y)
            {
                act = Action::BLOCK;
                shown_frame = 11;
            }
            else
            {
                act = Action::IDLE;

                if(bn::keypad::left_held())
                {
                    px -= bn::fixed(1.8);
                    facing_right = false;
                    act = Action::RUN;
                }
                else if(bn::keypad::right_held())
                {
                    px += bn::fixed(1.8);
                    facing_right = true;
                    act = Action::RUN;
                }

                if(bn::keypad::up_pressed() && py >= GROUND_Y)
                {
                    pvy = bn::fixed(-4.6);
                }

                if(bn::keypad::a_pressed())
                {
                    act = Action::ROLL;
                    act_timer = 18;
                }
                else if(bn::keypad::b_pressed())
                {
                    act = Action::ATTACK;
                    combo_step = (combo_window > 0) ? ((combo_step + 1) % 3) : 0;
                    combo_window = 28;
                    act_timer = (combo_step == 2) ? 18 : 13;
                    if(combo_step == 2) shake_timer = 5;
                }
                else if(bn::keypad::l_pressed())
                {
                    act = Action::SPECIAL;
                    act_timer = 28;
                }
                else if(bn::keypad::select_pressed() && py >= GROUND_Y)
                {
                    act = Action::MEAT;
                    act_timer = 36;
                }
                else if(bn::keypad::down_pressed())
                {
                    act = Action::HURT;
                    act_timer = 22;
                    shake_timer = 6;
                }
            }
        }

        if(act == Action::IDLE)
        {
            shown_frame = (frame_count / 24) & 1;
        }
        else if(act == Action::RUN)
        {
            shown_frame = 2 + ((frame_count / 6) % 4);
        }
        else if(act == Action::BLOCK)
        {
            shown_frame = 11;
            if(parry_flash > 0)
            {
                pal.set_fade(bn::colors::yellow, bn::fixed(0.45));
            }
        }
        else if(act == Action::ROLL)
        {
            --act_timer;
            px += facing_right ? bn::fixed(2.8) : bn::fixed(-2.8);
            shown_frame = 7;
            if(act_timer <= 0) act = Action::IDLE;
        }
        else if(act == Action::ATTACK)
        {
            --act_timer;
            if(act_timer == 10) px += facing_right ? bn::fixed(3) : bn::fixed(-3);
            shown_frame = 8 + combo_step;
            if(act_timer <= 0) act = Action::IDLE;
        }
        else if(act == Action::SPECIAL)
        {
            --act_timer;
            if(act_timer > 18)
            {
                shown_frame = 12;
            }
            else
            {
                if(act_timer == 18) shake_timer = 7;
                shown_frame = 13;
            }
            if(act_timer <= 0) act = Action::IDLE;
        }
        else if(act == Action::HURT)
        {
            --act_timer;
            px += facing_right ? bn::fixed(-1.1) : bn::fixed(1.1);
            shown_frame = 14;
            pal.set_fade(bn::colors::red, bn::fixed(0.45));
            if(act_timer <= 0) act = Action::IDLE;
        }
        else if(act == Action::MEAT)
        {
            --act_timer;
            shown_frame = 15;
            if(act_timer < 18) pal.set_fade(bn::colors::green, bn::fixed(0.35));
            if(act_timer <= 0) act = Action::IDLE;
        }

        // Jump physics
        if(py < GROUND_Y || pvy < 0)
        {
            py += pvy;
            pvy += bn::fixed(0.25);
            if(py >= GROUND_Y)
            {
                py = GROUND_Y;
                pvy = 0;
            }
            else if(act == Action::IDLE || act == Action::RUN)
            {
                shown_frame = 6;
            }
        }

        if(px < ARENA_LEFT) px = ARENA_LEFT;
        if(px > ARENA_RIGHT) px = ARENA_RIGHT;

        luffy.set_position(px, py);
        luffy.set_horizontal_flip(!facing_right);
        luffy.set_tiles(bn::sprite_items::luffy.tiles_item(), shown_frame);

        if(shown_frame != last_labeled_frame)
        {
            redraw_footer(shown_frame);
        }

        bn::core::update();
    }
}
