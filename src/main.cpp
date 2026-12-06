#include "bn_backdrop.h"
#include "bn_camera_ptr.h"
#include "bn_color.h"
#include "bn_colors.h"
#include "bn_core.h"
#include "bn_fixed.h"
#include "bn_keypad.h"
#include "bn_math.h"
#include "bn_optional.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_font.h"
#include "bn_sprite_palette_ptr.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_text_generator.h"
#include "bn_vector.h"

#include "bn_regular_bg_items_shells_bg.h"
#include "bn_sprite_items_fx.h"
#include "bn_sprite_items_luffy.h"
#include "bn_sprite_items_morgan.h"
#include "bn_sprite_items_pixel_font.h"
#include "bn_sprite_items_sanji.h"
#include "bn_sprite_items_ui_bar.h"
#include "bn_sprite_items_zoro.h"

namespace
{
    constexpr int GROUND_PLAYER_Y = 14;
    constexpr int GROUND_BOSS_Y = -2;
    constexpr int ARENA_LEFT = -104;
    constexpr int ARENA_RIGHT = 104;
    constexpr int BOSS_MAX_HP = 260;
    constexpr int BOSS_MAX_POSTURE = 100;

    enum class GameState
    {
        TITLE,
        BATTLE,
        VICTORY,
        DEFEAT
    };

    enum class CharId
    {
        LUFFY = 0,
        ZORO = 1,
        SANJI = 2
    };

    enum class PlayerAction
    {
        IDLE,
        ATTACK,
        SPECIAL,
        ROLL,
        BLOCK,
        HEAL,
        HURT
    };

    enum class BossAction
    {
        IDLE,
        WINDUP_CLEAVE,
        CLEAVE,
        WINDUP_DOUBLE,
        DOUBLE_1,
        DOUBLE_2,
        WINDUP_SLAM,
        SLAM,
        RECOVER,
        STAGGERED,
        PHASE_ROAR
    };

    struct CharStats
    {
        const char* name;
        int max_hp;
        int max_stamina;
        bn::fixed move_speed;
        int light_dmg;
        int posture_dmg;
        int parry_window;
        int roll_iframes;
        int special_cost;
        int special_dmg;
        int special_fx;
    };

    constexpr CharStats CHAR_STATS[3] = {
        {"LUFFY", 100, 100, bn::fixed(1.6), 14, 14, 9, 14, 34, 28, 0},
        {"ZORO",  110,  95, bn::fixed(1.4), 17, 22, 13, 12, 38, 32, 1},
        {"SANJI",  90, 120, bn::fixed(2.0), 12, 12, 9, 17, 30, 24, 2}
    };

    const bn::sprite_item& char_sprite_item(CharId id)
    {
        if(id == CharId::ZORO) return bn::sprite_items::zoro;
        if(id == CharId::SANJI) return bn::sprite_items::sanji;
        return bn::sprite_items::luffy;
    }

    struct Projectile
    {
        bool active = false;
        bool from_player = true;
        bool unblockable = false;
        bn::fixed x = 0;
        bn::fixed y = 0;
        bn::fixed vx = 0;
        int dmg = 0;
        int posture_dmg = 0;
        int life = 0;
        bn::optional<bn::sprite_ptr> sprite;
    };

    void update_bar(bn::vector<bn::sprite_ptr, 18>& bar, int val, int max_val, int fill_tile)
    {
        int count = bar.size();
        int filled = (val <= 0) ? 0 : (val * count + max_val - 1) / max_val;
        if(filled > count) filled = count;
        for(int i = 0; i < count; ++i)
        {
            bar[i].set_tiles(bn::sprite_items::ui_bar.tiles_item(), (i < filled) ? fill_tile : 0);
        }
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
    bn::backdrop::set_color(bn::color(4, 12, 22));

    bn::camera_ptr camera = bn::camera_ptr::create(0, 0);
    bn::regular_bg_ptr arena_bg = bn::regular_bg_items::shells_bg.create_bg(0, 0);
    arena_bg.set_camera(camera);
    arena_bg.set_priority(3);

    bn::sprite_font pixel_font(bn::sprite_items::pixel_font);
    bn::sprite_text_generator text_gen(pixel_font);
    text_gen.set_bg_priority(0);
    text_gen.set_z_order(-10);

    // Core actors
    CharId current_char = CharId::LUFFY;
    bn::sprite_ptr player_spr = char_sprite_item(current_char).create_sprite(-56, GROUND_PLAYER_Y, 0);
    player_spr.set_camera(camera);
    player_spr.set_z_order(1);

    bn::sprite_ptr boss_spr = bn::sprite_items::morgan.create_sprite(56, GROUND_BOSS_Y, 0);
    boss_spr.set_camera(camera);
    boss_spr.set_z_order(2);

    bn::sprite_ptr spark_spr = bn::sprite_items::fx.create_sprite(0, 0, 4);
    spark_spr.set_camera(camera);
    spark_spr.set_z_order(-1);
    spark_spr.set_visible(false);

    Projectile projs[4];

    // HUD bars (screen-locked)
    bn::vector<bn::sprite_ptr, 18> p_hp_bar;
    bn::vector<bn::sprite_ptr, 18> p_st_bar;
    bn::vector<bn::sprite_ptr, 18> b_hp_bar;
    bn::vector<bn::sprite_ptr, 18> b_po_bar;
    bn::vector<bn::sprite_ptr, 3> meat_icons;

    for(int i = 0; i < 8; ++i)
    {
        bn::sprite_ptr hp = bn::sprite_items::ui_bar.create_sprite(-108 + i * 8, -62, 1);
        hp.set_z_order(-5);
        p_hp_bar.push_back(hp);

        bn::sprite_ptr st = bn::sprite_items::ui_bar.create_sprite(-108 + i * 8, -53, 2);
        st.set_z_order(-5);
        p_st_bar.push_back(st);
    }

    for(int i = 0; i < 18; ++i)
    {
        bn::sprite_ptr bhp = bn::sprite_items::ui_bar.create_sprite(-68 + i * 8, 63, 4);
        bhp.set_z_order(-5);
        b_hp_bar.push_back(bhp);
    }

    for(int i = 0; i < 10; ++i)
    {
        bn::sprite_ptr bpo = bn::sprite_items::ui_bar.create_sprite(-36 + i * 8, 72, 0);
        bpo.set_z_order(-5);
        b_po_bar.push_back(bpo);
    }

    for(int i = 0; i < 3; ++i)
    {
        bn::sprite_ptr m = bn::sprite_items::fx.create_sprite(76 + i * 16, -64, 5);
        m.set_z_order(-5);
        meat_icons.push_back(m);
    }

    bn::vector<bn::sprite_ptr, 64> static_text;
    bn::vector<bn::sprite_ptr, 24> banner_text;

    auto set_hud_visible = [&](bool vis) {
        for(bn::sprite_ptr& s : p_hp_bar) s.set_visible(vis);
        for(bn::sprite_ptr& s : p_st_bar) s.set_visible(vis);
        for(bn::sprite_ptr& s : b_hp_bar) s.set_visible(vis);
        for(bn::sprite_ptr& s : b_po_bar) s.set_visible(vis);
        for(bn::sprite_ptr& s : meat_icons) s.set_visible(vis);
    };

    // Battle state variables
    GameState state = GameState::TITLE;
    bool state_dirty = true;
    int frame_count = 0;
    int hitstop = 0;
    int shake_timer = 0;
    int spark_timer = 0;
    int banner_timer = 0;

    // Player vars
    bn::fixed px = -56;
    bn::fixed py = GROUND_PLAYER_Y;
    bn::fixed pvy = 0;
    bool p_facing_right = true;
    int p_hp = 100;
    int p_stamina = 100;
    int st_regen_delay = 0;
    int meats = 3;
    PlayerAction p_act = PlayerAction::IDLE;
    int p_timer = 0;
    int p_iframes = 0;
    int p_parry_timer = 0;
    int p_combo = 0;
    bool p_hit_dealt = false;
    int p_flash = 0;

    // Boss vars
    bn::fixed bx = 56;
    bool b_facing_left = true;
    int b_hp = BOSS_MAX_HP;
    int b_posture = 0;
    int b_phase = 1;
    BossAction b_act = BossAction::IDLE;
    int b_timer = 45;
    bool b_hit_dealt = false;
    int b_ai_seed = 0;
    int b_flash = 0;

    auto show_banner = [&](const char* msg, int duration) {
        banner_timer = duration;
        banner_text.clear();
        if(msg)
        {
            text_gen.set_center_alignment();
            text_gen.generate(0, -34, msg, banner_text);
        }
    };

    auto clear_projs = [&]() {
        for(int i = 0; i < 4; ++i)
        {
            projs[i].active = false;
            projs[i].sprite.reset();
        }
    };

    auto spawn_proj = [&](bool from_player, bool unblockable, bn::fixed x, bn::fixed y,
                          bn::fixed vx, int dmg, int posture, int life, int fx_frame) {
        for(int i = 0; i < 4; ++i)
        {
            if(!projs[i].active)
            {
                projs[i].active = true;
                projs[i].from_player = from_player;
                projs[i].unblockable = unblockable;
                projs[i].x = x;
                projs[i].y = y;
                projs[i].vx = vx;
                projs[i].dmg = dmg;
                projs[i].posture_dmg = posture;
                projs[i].life = life;
                bn::sprite_ptr sp = bn::sprite_items::fx.create_sprite(x, y, fx_frame);
                sp.set_camera(camera);
                sp.set_z_order(0);
                sp.set_horizontal_flip(vx < 0);
                projs[i].sprite = sp;
                return;
            }
        }
    };

    auto refresh_battle_labels = [&]() {
        static_text.clear();
        text_gen.set_left_alignment();
        text_gen.generate(-112, -72, CHAR_STATS[static_cast<int>(current_char)].name, static_text);
        text_gen.set_center_alignment();
        text_gen.generate(0, 52, "CAPT. AXE-HAND MORGAN", static_text);
    };

    auto start_battle = [&]() {
        const CharStats& cs = CHAR_STATS[static_cast<int>(current_char)];
        px = -60;
        py = GROUND_PLAYER_Y;
        pvy = 0;
        p_facing_right = true;
        p_hp = cs.max_hp;
        p_stamina = cs.max_stamina;
        st_regen_delay = 0;
        meats = 3;
        p_act = PlayerAction::IDLE;
        p_timer = 0;
        p_iframes = 0;
        p_parry_timer = 0;
        p_combo = 0;
        p_hit_dealt = false;
        p_flash = 0;

        bx = 58;
        b_facing_left = true;
        b_hp = BOSS_MAX_HP;
        b_posture = 0;
        b_phase = 1;
        b_act = BossAction::IDLE;
        b_timer = 50;
        b_hit_dealt = false;
        b_flash = 0;

        hitstop = 0;
        shake_timer = 0;
        spark_timer = 0;
        spark_spr.set_visible(false);
        clear_projs();

        player_spr.set_item(char_sprite_item(current_char), 0);
        clear_fade(player_spr);
        player_spr.set_visible(true);
        clear_fade(boss_spr);
        boss_spr.set_visible(true);
        set_hud_visible(true);
        refresh_battle_labels();
        show_banner("SHELLS TOWN DUEL", 75);
        state = GameState::BATTLE;
        state_dirty = false;
    };

    auto damage_boss = [&](int dmg, int posture_add) {
        int mult = (b_act == BossAction::STAGGERED) ? 2 : 1;
        b_hp -= dmg * mult;
        if(b_hp < 0) b_hp = 0;
        b_flash = 8;
        hitstop = (mult == 2) ? 6 : 3;
        shake_timer = (mult == 2) ? 8 : 4;

        if(b_act != BossAction::STAGGERED && b_act != BossAction::PHASE_ROAR)
        {
            b_posture += posture_add;
            if(b_posture >= BOSS_MAX_POSTURE)
            {
                b_posture = BOSS_MAX_POSTURE;
                b_act = BossAction::STAGGERED;
                b_timer = 150;
                shake_timer = 12;
                show_banner("STANCE BROKEN!", 70);
            }
        }

        if(b_phase == 1 && b_hp > 0 && b_hp <= BOSS_MAX_HP / 2)
        {
            b_phase = 2;
            b_act = BossAction::PHASE_ROAR;
            b_timer = 70;
            b_posture = 0;
            shake_timer = 18;
            show_banner("PHASE 2: TYRANT!", 90);
        }
    };

    auto hit_player = [&](int dmg, bool unblockable, bn::fixed knock_dir) {
        if(p_iframes > 0) return;

        // Perfect Parry check (non-unblockable hits)
        if(!unblockable && p_parry_timer > 0)
        {
            const CharStats& cs = CHAR_STATS[static_cast<int>(current_char)];
            p_stamina += 22;
            if(p_stamina > cs.max_stamina) p_stamina = cs.max_stamina;
            p_iframes = 14;
            hitstop = 8;
            shake_timer = 10;
            spark_spr.set_position((px + bx) / 2, py - 4);
            spark_spr.set_visible(true);
            spark_timer = 14;
            show_banner("PERFECT PARRY!", 45);
            damage_boss(6, (current_char == CharId::ZORO) ? 45 : 32);
            return;
        }

        // Normal Block check
        if(p_act == PlayerAction::BLOCK)
        {
            if(unblockable)
            {
                p_stamina = 0;
                st_regen_delay = 55;
                p_hp -= dmg;
                if(p_hp < 0) p_hp = 0;
                p_act = PlayerAction::HURT;
                p_timer = 26;
                p_iframes = 28;
                p_flash = 14;
                shake_timer = 10;
                px += knock_dir * 12;
                show_banner("GUARD BREAK!", 50);
                return;
            }
            else if(p_stamina >= 18)
            {
                p_stamina -= 18;
                st_regen_delay = 30;
                p_iframes = 12;
                px += knock_dir * 6;
                shake_timer = 4;
                show_banner("BLOCKED", 24);
                return;
            }
        }

        // Direct Hit
        p_hp -= dmg;
        if(p_hp < 0) p_hp = 0;
        p_act = PlayerAction::HURT;
        p_timer = 20;
        p_iframes = 30;
        p_flash = 12;
        hitstop = 5;
        shake_timer = 9;
        px += knock_dir * 10;
    };

    while(true)
    {
        ++frame_count;

        if(shake_timer > 0)
        {
            --shake_timer;
            int sx = ((frame_count & 1) ? 2 : -2) * ((shake_timer > 6) ? 2 : 1);
            int sy = ((frame_count & 2) ? 1 : -1);
            camera.set_position(sx, sy);
        }
        else
        {
            camera.set_position(0, 0);
        }

        // ============================================================
        // TITLE SCREEN
        // ============================================================
        if(state == GameState::TITLE)
        {
            if(state_dirty)
            {
                set_hud_visible(false);
                boss_spr.set_visible(false);
                spark_spr.set_visible(false);
                clear_projs();
                player_spr.set_visible(true);
                player_spr.set_position(0, 14);
                player_spr.set_horizontal_flip(false);
                player_spr.set_item(char_sprite_item(current_char), 0);
                clear_fade(player_spr);

                static_text.clear();
                banner_text.clear();
                text_gen.set_center_alignment();
                text_gen.generate(0, -56, "ONE PIECE: GRAND SOUL", static_text);
                text_gen.generate(0, -40, "V0.1 - SHELLS TOWN", static_text);
                text_gen.generate(0, -14, "< SELECT FIGHTER >", static_text);
                text_gen.generate(0, 42, CHAR_STATS[static_cast<int>(current_char)].name, static_text);
                text_gen.generate(0, 62, "PRESS START TO DUEL", static_text);
                state_dirty = false;
            }

            if(bn::keypad::left_pressed())
            {
                int idx = (static_cast<int>(current_char) + 2) % 3;
                current_char = static_cast<CharId>(idx);
                state_dirty = true;
            }
            else if(bn::keypad::right_pressed())
            {
                int idx = (static_cast<int>(current_char) + 1) % 3;
                current_char = static_cast<CharId>(idx);
                state_dirty = true;
            }
            else if(bn::keypad::start_pressed() || bn::keypad::a_pressed())
            {
                start_battle();
            }

            bn::core::update();
            continue;
        }

        // ============================================================
        // VICTORY / DEFEAT SCREENS
        // ============================================================
        if(state == GameState::VICTORY || state == GameState::DEFEAT)
        {
            if(state_dirty)
            {
                clear_projs();
                banner_text.clear();
                static_text.clear();
                text_gen.set_center_alignment();
                if(state == GameState::VICTORY)
                {
                    text_gen.generate(0, -28, "AXE-HAND MORGAN DEFEATED!", static_text);
                    text_gen.generate(0, -10, "SHELLS TOWN LIBERATED", static_text);
                }
                else
                {
                    text_gen.generate(0, -22, "YOU DIED", static_text);
                }
                text_gen.generate(0, 12, "START: REMATCH  B: TITLE", static_text);
                state_dirty = false;
            }

            if(bn::keypad::start_pressed())
            {
                start_battle();
            }
            else if(bn::keypad::b_pressed())
            {
                state = GameState::TITLE;
                state_dirty = true;
            }

            bn::core::update();
            continue;
        }

        // ============================================================
        // BATTLE LOOP
        // ============================================================
        if(hitstop > 0)
        {
            --hitstop;
            bn::core::update();
            continue;
        }

        if(banner_timer > 0)
        {
            --banner_timer;
            if(banner_timer == 0)
            {
                banner_text.clear();
            }
        }

        if(spark_timer > 0)
        {
            --spark_timer;
            if(spark_timer == 0) spark_spr.set_visible(false);
        }

        // Mid-fight Character Switch (Start)
        if(bn::keypad::start_pressed() && p_act == PlayerAction::IDLE)
        {
            int old_max = CHAR_STATS[static_cast<int>(current_char)].max_hp;
            int idx = (static_cast<int>(current_char) + 1) % 3;
            current_char = static_cast<CharId>(idx);
            int new_max = CHAR_STATS[static_cast<int>(current_char)].max_hp;
            p_hp = (p_hp * new_max + old_max - 1) / old_max;
            if(p_hp > new_max) p_hp = new_max;
            if(p_stamina > CHAR_STATS[idx].max_stamina) p_stamina = CHAR_STATS[idx].max_stamina;
            player_spr.set_item(char_sprite_item(current_char), 0);
            refresh_battle_labels();
            show_banner(CHAR_STATS[idx].name, 35);
        }

        const CharStats& cs = CHAR_STATS[static_cast<int>(current_char)];

        if(p_iframes > 0) --p_iframes;
        if(p_parry_timer > 0) --p_parry_timer;
        if(p_flash > 0) --p_flash;
        if(b_flash > 0) --b_flash;

        if(st_regen_delay > 0)
        {
            --st_regen_delay;
        }
        else if(p_act == PlayerAction::IDLE && p_stamina < cs.max_stamina)
        {
            int rate = (current_char == CharId::SANJI) ? 2 : 1;
            if((frame_count & 1) == 0 || rate == 2)
            {
                p_stamina += 1;
                if(p_stamina > cs.max_stamina) p_stamina = cs.max_stamina;
            }
        }

        // ---------------- PLAYER CONTROLS ----------------
        int p_frame = 0;

        if(p_act == PlayerAction::IDLE || p_act == PlayerAction::BLOCK)
        {
            if(bn::keypad::r_pressed())
            {
                p_parry_timer = cs.parry_window;
            }

            if(bn::keypad::r_held() && py >= GROUND_PLAYER_Y)
            {
                p_act = PlayerAction::BLOCK;
                p_frame = 4;
            }
            else
            {
                p_act = PlayerAction::IDLE;

                if(bn::keypad::left_held())
                {
                    px -= cs.move_speed;
                    p_facing_right = false;
                    p_frame = ((frame_count / 6) & 1);
                }
                else if(bn::keypad::right_held())
                {
                    px += cs.move_speed;
                    p_facing_right = true;
                    p_frame = ((frame_count / 6) & 1);
                }

                if(bn::keypad::up_pressed() && py >= GROUND_PLAYER_Y)
                {
                    pvy = bn::fixed(-4.4);
                }

                if(bn::keypad::a_pressed() && p_stamina >= 20)
                {
                    p_stamina -= 20;
                    st_regen_delay = 28;
                    p_act = PlayerAction::ROLL;
                    p_timer = 18;
                    p_iframes = cs.roll_iframes;
                }
                else if(bn::keypad::b_pressed() && p_stamina >= 14)
                {
                    p_stamina -= 14;
                    st_regen_delay = 26;
                    p_act = PlayerAction::ATTACK;
                    p_timer = (current_char == CharId::SANJI) ? 14 : 18;
                    p_hit_dealt = false;
                    p_combo = (p_combo + 1) % 3;
                    p_facing_right = (bx >= px);
                }
                else if(bn::keypad::l_pressed() && p_stamina >= cs.special_cost)
                {
                    p_stamina -= cs.special_cost;
                    st_regen_delay = 38;
                    p_act = PlayerAction::SPECIAL;
                    p_timer = 24;
                    p_hit_dealt = false;
                    p_facing_right = (bx >= px);
                }
                else if(bn::keypad::select_pressed() && meats > 0 && p_hp < cs.max_hp && py >= GROUND_PLAYER_Y)
                {
                    --meats;
                    p_act = PlayerAction::HEAL;
                    p_timer = 32;
                    p_hit_dealt = false;
                    show_banner("EATING MEAT...", 30);
                }
            }
        }
        else if(p_act == PlayerAction::ROLL)
        {
            --p_timer;
            bn::fixed dir = p_facing_right ? bn::fixed(2.7) : bn::fixed(-2.7);
            px += dir;
            p_frame = 3;
            if(p_timer <= 0) p_act = PlayerAction::IDLE;
        }
        else if(p_act == PlayerAction::ATTACK)
        {
            --p_timer;
            p_frame = (p_timer > 4) ? 2 : 0;
            bn::fixed dir = p_facing_right ? bn::fixed(1) : bn::fixed(-1);
            if(p_timer == 10) px += dir * 4;

            if(!p_hit_dealt && p_timer <= 11 && p_timer >= 6)
            {
                bn::fixed reach = (current_char == CharId::LUFFY) ? bn::fixed(44) :
                                  (current_char == CharId::ZORO)  ? bn::fixed(46) : bn::fixed(38);
                bn::fixed dx = bx - px;
                bool in_front = p_facing_right ? (dx >= -6 && dx <= reach) : (dx <= 6 && dx >= -reach);
                if(in_front && py > -12)
                {
                    p_hit_dealt = true;
                    int bonus = (p_combo == 2) ? 5 : 0;
                    damage_boss(cs.light_dmg + bonus, cs.posture_dmg);
                }
            }
            if(p_timer <= 0) p_act = PlayerAction::IDLE;
        }
        else if(p_act == PlayerAction::SPECIAL)
        {
            --p_timer;
            p_frame = 2;
            bn::fixed dir = p_facing_right ? bn::fixed(1) : bn::fixed(-1);
            if(!p_hit_dealt && p_timer == 15)
            {
                p_hit_dealt = true;
                if(current_char == CharId::SANJI)
                {
                    px += dir * 18;
                    spawn_proj(true, false, px + dir * 14, py, dir * bn::fixed(3.4),
                               cs.special_dmg, 20, 26, cs.special_fx);
                }
                else
                {
                    spawn_proj(true, false, px + dir * 16, py, dir * bn::fixed(3.8),
                               cs.special_dmg, 24, 34, cs.special_fx);
                }
            }
            if(p_timer <= 0) p_act = PlayerAction::IDLE;
        }
        else if(p_act == PlayerAction::HEAL)
        {
            --p_timer;
            p_frame = 4;
            if(!p_hit_dealt && p_timer == 10)
            {
                p_hit_dealt = true;
                p_hp += 45;
                if(p_hp > cs.max_hp) p_hp = cs.max_hp;
                show_banner("+45 HP!", 30);
            }
            if(p_timer <= 0) p_act = PlayerAction::IDLE;
        }
        else if(p_act == PlayerAction::HURT)
        {
            --p_timer;
            p_frame = 4;
            if(p_timer <= 0) p_act = PlayerAction::IDLE;
        }

        if(py < GROUND_PLAYER_Y || pvy < 0)
        {
            py += pvy;
            pvy += bn::fixed(0.26);
            if(py >= GROUND_PLAYER_Y)
            {
                py = GROUND_PLAYER_Y;
                pvy = 0;
            }
        }
        if(px < ARENA_LEFT) px = ARENA_LEFT;
        if(px > ARENA_RIGHT) px = ARENA_RIGHT;

        // ---------------- BOSS AI (AXE-HAND MORGAN) ----------------
        int b_frame = 0;
        bool b_red_warning = false;
        bn::fixed dist = bx - px;
        bn::fixed abs_dist = bn::abs(dist);
        int speed_up = (b_phase == 2) ? 6 : 0;

        if(b_act == BossAction::IDLE && b_posture > 0 && (frame_count % 20) == 0)
        {
            --b_posture;
        }

        if(b_act == BossAction::IDLE)
        {
            b_facing_left = (px < bx);
            bn::fixed b_spd = (b_phase == 2) ? bn::fixed(1.15) : bn::fixed(0.8);
            if(abs_dist > 44)
            {
                bx += b_facing_left ? -b_spd : b_spd;
            }

            --b_timer;
            if(b_timer <= 0)
            {
                ++b_ai_seed;
                b_hit_dealt = false;
                if(abs_dist > 68)
                {
                    b_act = BossAction::WINDUP_SLAM;
                    b_timer = 36 - speed_up;
                }
                else
                {
                    int pick = (b_ai_seed + frame_count) % 3;
                    if(pick == 0)
                    {
                        b_act = BossAction::WINDUP_CLEAVE;
                        b_timer = 28 - speed_up;
                    }
                    else if(pick == 1)
                    {
                        b_act = BossAction::WINDUP_DOUBLE;
                        b_timer = 24 - speed_up;
                    }
                    else
                    {
                        b_act = BossAction::WINDUP_SLAM;
                        b_timer = 34 - speed_up;
                    }
                }
            }
        }
        else if(b_act == BossAction::WINDUP_CLEAVE)
        {
            b_frame = 1;
            b_facing_left = (px < bx);
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::CLEAVE;
                b_timer = 16;
                b_hit_dealt = false;
            }
        }
        else if(b_act == BossAction::CLEAVE)
        {
            b_frame = 2;
            bn::fixed bdir = b_facing_left ? bn::fixed(-1) : bn::fixed(1);
            if(b_timer > 10) bx += bdir * bn::fixed(2.2);
            if(!b_hit_dealt && b_timer <= 13 && b_timer >= 7)
            {
                bn::fixed rel = px - bx;
                bool in_hit = b_facing_left ? (rel <= 12 && rel >= -50) : (rel >= -12 && rel <= 50);
                if(in_hit && py > -6)
                {
                    b_hit_dealt = true;
                    hit_player(22, false, bdir);
                }
            }
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::RECOVER;
                b_timer = (b_phase == 2) ? 24 : 36;
            }
        }
        else if(b_act == BossAction::WINDUP_DOUBLE)
        {
            b_frame = 1;
            b_facing_left = (px < bx);
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::DOUBLE_1;
                b_timer = 14;
                b_hit_dealt = false;
            }
        }
        else if(b_act == BossAction::DOUBLE_1)
        {
            b_frame = 2;
            bn::fixed bdir = b_facing_left ? bn::fixed(-1) : bn::fixed(1);
            if(b_timer > 9) bx += bdir * bn::fixed(1.6);
            if(!b_hit_dealt && b_timer <= 11 && b_timer >= 6)
            {
                bn::fixed rel = px - bx;
                bool in_hit = b_facing_left ? (rel <= 10 && rel >= -48) : (rel >= -10 && rel <= 48);
                if(in_hit && py > -4)
                {
                    b_hit_dealt = true;
                    hit_player(16, false, bdir);
                }
            }
            --b_timer;
            if(b_timer <= 0)
            {
                b_facing_left = (px < bx);
                b_act = BossAction::DOUBLE_2;
                b_timer = 18;
                b_hit_dealt = false;
            }
        }
        else if(b_act == BossAction::DOUBLE_2)
        {
            b_frame = (b_timer > 11) ? 1 : 2;
            bn::fixed bdir = b_facing_left ? bn::fixed(-1) : bn::fixed(1);
            if(b_timer <= 11 && b_timer > 6) bx += bdir * bn::fixed(2.0);
            if(!b_hit_dealt && b_timer <= 10 && b_timer >= 5)
            {
                bn::fixed rel = px - bx;
                bool in_hit = b_facing_left ? (rel <= 10 && rel >= -50) : (rel >= -10 && rel <= 50);
                if(in_hit && py > -4)
                {
                    b_hit_dealt = true;
                    hit_player(20, false, bdir);
                }
            }
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::RECOVER;
                b_timer = (b_phase == 2) ? 28 : 42;
            }
        }
        else if(b_act == BossAction::WINDUP_SLAM)
        {
            b_frame = 1;
            b_red_warning = true;
            b_facing_left = (px < bx);
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::SLAM;
                b_timer = 22;
                b_hit_dealt = false;
                shake_timer = 10;
            }
        }
        else if(b_act == BossAction::SLAM)
        {
            b_frame = 2;
            bn::fixed bdir = b_facing_left ? bn::fixed(-1) : bn::fixed(1);
            if(!b_hit_dealt && b_timer == 20)
            {
                b_hit_dealt = true;
                bn::fixed rel = px - bx;
                bool in_hit = b_facing_left ? (rel <= 14 && rel >= -48) : (rel >= -14 && rel <= 48);
                if(in_hit && py > -2)
                {
                    hit_player(28, true, bdir);
                }
                bn::fixed wave_spd = (b_phase == 2) ? bn::fixed(2.9) : bn::fixed(2.3);
                spawn_proj(false, true, bx + bdir * 24, GROUND_PLAYER_Y, bdir * wave_spd, 24, 0, 75, 3);
                if(b_phase == 2)
                {
                    spawn_proj(false, true, bx - bdir * 20, GROUND_PLAYER_Y, -bdir * wave_spd, 24, 0, 75, 3);
                }
            }
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::RECOVER;
                b_timer = (b_phase == 2) ? 26 : 40;
            }
        }
        else if(b_act == BossAction::RECOVER)
        {
            b_frame = 0;
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::IDLE;
                b_timer = (b_phase == 2) ? 20 : 34;
            }
        }
        else if(b_act == BossAction::STAGGERED)
        {
            b_frame = 3;
            --b_timer;
            if(b_timer <= 0)
            {
                b_posture = 0;
                b_act = BossAction::IDLE;
                b_timer = 26;
            }
        }
        else if(b_act == BossAction::PHASE_ROAR)
        {
            b_frame = 4;
            --b_timer;
            if(b_timer <= 0)
            {
                b_act = BossAction::IDLE;
                b_timer = 18;
            }
        }

        if(bx < ARENA_LEFT + 8) bx = ARENA_LEFT + 8;
        if(bx > ARENA_RIGHT - 8) bx = ARENA_RIGHT - 8;

        // ---------------- PROJECTILES UPDATE ----------------
        for(int i = 0; i < 4; ++i)
        {
            if(!projs[i].active) continue;
            projs[i].x += projs[i].vx;
            --projs[i].life;
            if(projs[i].sprite) projs[i].sprite->set_position(projs[i].x, projs[i].y);

            bool remove = (projs[i].life <= 0 || projs[i].x < -130 || projs[i].x > 130);

            if(!remove && projs[i].from_player)
            {
                if(bn::abs(projs[i].x - bx) < 26)
                {
                    damage_boss(projs[i].dmg, projs[i].posture_dmg);
                    remove = true;
                }
            }
            else if(!remove && !projs[i].from_player)
            {
                if(bn::abs(projs[i].x - px) < 16 && bn::abs(projs[i].y - py) < 18)
                {
                    bn::fixed kdir = (projs[i].vx >= 0) ? bn::fixed(1) : bn::fixed(-1);
                    hit_player(projs[i].dmg, projs[i].unblockable, kdir);
                    remove = true;
                }
            }

            if(remove)
            {
                projs[i].active = false;
                projs[i].sprite.reset();
            }
        }

        // ---------------- RENDER SPRITES & PALETTE FLASHES ----------------
        player_spr.set_position(px, py);
        player_spr.set_horizontal_flip(!p_facing_right);
        player_spr.set_tiles(char_sprite_item(current_char).tiles_item(), p_frame);
        player_spr.set_visible(!(p_iframes > 0 && p_act != PlayerAction::ROLL && (frame_count & 2)));

        bn::sprite_palette_ptr p_pal = player_spr.palette();
        if(p_flash > 0)
        {
            p_pal.set_fade(bn::colors::red, bn::fixed(0.6));
        }
        else if(p_act == PlayerAction::HEAL)
        {
            p_pal.set_fade(bn::colors::green, bn::fixed(0.4));
        }
        else if(p_parry_timer > 0)
        {
            p_pal.set_fade(bn::colors::yellow, bn::fixed(0.5));
        }
        else
        {
            p_pal.set_fade_intensity(0);
        }

        boss_spr.set_position(bx, GROUND_BOSS_Y);
        boss_spr.set_horizontal_flip(!b_facing_left);
        boss_spr.set_tiles(bn::sprite_items::morgan.tiles_item(), b_frame);

        bn::sprite_palette_ptr b_pal = boss_spr.palette();
        if(b_flash > 0)
        {
            b_pal.set_fade(bn::colors::white, bn::fixed(0.75));
        }
        else if(b_red_warning && (frame_count & 4))
        {
            b_pal.set_fade(bn::colors::red, bn::fixed(0.75));
        }
        else if(b_act == BossAction::STAGGERED && (frame_count & 8))
        {
            b_pal.set_fade(bn::colors::yellow, bn::fixed(0.45));
        }
        else if(b_phase == 2)
        {
            b_pal.set_fade(bn::colors::red, bn::fixed(0.18));
        }
        else
        {
            b_pal.set_fade_intensity(0);
        }

        // Update HUD bars & Meat icons
        update_bar(p_hp_bar, p_hp, cs.max_hp, 1);
        update_bar(p_st_bar, p_stamina, cs.max_stamina, 2);
        update_bar(b_hp_bar, b_hp, BOSS_MAX_HP, 4);
        update_bar(b_po_bar, b_posture, BOSS_MAX_POSTURE, 3);
        for(int i = 0; i < 3; ++i)
        {
            meat_icons[i].set_visible(i < meats);
        }

        if(b_hp <= 0)
        {
            state = GameState::VICTORY;
            state_dirty = true;
        }
        else if(p_hp <= 0)
        {
            state = GameState::DEFEAT;
            state_dirty = true;
        }

        bn::core::update();
    }
}
