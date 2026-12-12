#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_fixed.h"
#include "bn_math.h"
#include "bn_random.h"
#include "bn_sprite_ptr.h"
#include "bn_regular_bg_ptr.h"

#include "bn_sprite_items_luffy_walk.h"
#include "bn_sprite_items_luffy_combat_side.h"
#include "bn_sprite_items_luffy_combat_ud.h"
#include "bn_sprite_items_morgan_boss.h"
#include "bn_sprite_items_foosha_npcs.h"
#include "bn_sprite_items_boat_props.h"
#include "bn_sprite_items_sea_king.h"
#include "bn_sprite_items_ui_bars.h"

#include "bn_regular_bg_items_bg_foosha.h"
#include "bn_regular_bg_items_bg_ocean.h"
#include "bn_regular_bg_items_bg_overworld.h"
#include "bn_regular_bg_items_bg_shells_town.h"

namespace
{
    enum class Scene { FOOSHA_PORT, SEA_KING, EAST_BLUE_SEA, MORGAN_BOSS };
    enum class Dir   { DOWN = 0, UP = 1, RIGHT = 2, LEFT = 3 };

    constexpr int WALK_SEQ[4] = { 1, 2, 3, 2 };
    constexpr int WALK_TICKS = 8;
    constexpr bn::fixed MOVE_SPEED = 1.5;

    // -----------------------------------------------------------------
    // ACT 1: FOOSHA VILLAGE PORT (Say goodbye & walk to the boat)
    // -----------------------------------------------------------------
    void run_foosha_port(Scene& next_scene)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_foosha.create_bg(0, 0);
        bn::sprite_ptr makino = bn::sprite_items::foosha_npcs.create_sprite(-26, -12, 0);
        bn::sprite_ptr woop   = bn::sprite_items::foosha_npcs.create_sprite(0, -16, 4);
        bn::sprite_ptr dadan  = bn::sprite_items::foosha_npcs.create_sprite(28, -12, 8);
        bn::sprite_ptr boat   = bn::sprite_items::boat_props.create_sprite(0, 56, 0);
        bn::sprite_ptr luffy  = bn::sprite_items::luffy_walk.create_sprite(0, 8, 0);

        bn::fixed lx = 0, ly = 8;
        Dir facing = Dir::DOWN;
        int walk_tick = 0, seq_idx = 0, frame_count = 0;

        while(true)
        {
            bn::core::update();
            frame_count++;

            // NPCs wave goodbye
            makino.set_tiles(bn::sprite_items::foosha_npcs.tiles_item(), (frame_count / 24) % 2);
            dadan.set_tiles(bn::sprite_items::foosha_npcs.tiles_item(), 8 + ((frame_count / 30) % 2));

            bool moving = false;
            if(bn::keypad::left_held())       { lx -= MOVE_SPEED; facing = Dir::LEFT;  moving = true; }
            else if(bn::keypad::right_held()) { lx += MOVE_SPEED; facing = Dir::RIGHT; moving = true; }
            if(bn::keypad::up_held())         { ly -= MOVE_SPEED; facing = Dir::UP;    moving = true; }
            else if(bn::keypad::down_held())  { ly += MOVE_SPEED; facing = Dir::DOWN;  moving = true; }

            if(lx < -96) lx = -96;
            if(lx > 96)  lx = 96;
            if(ly < -10) ly = -10;
            if(ly > 64)  ly = 64;

            if(moving)
            {
                if(++walk_tick >= WALK_TICKS) { walk_tick = 0; seq_idx = (seq_idx + 1) % 4; }
            }
            else { walk_tick = 0; seq_idx = 0; }

            int row = (facing == Dir::DOWN) ? 0 : (facing == Dir::UP ? 1 : 2);
            int col = moving ? WALK_SEQ[seq_idx] : 0;
            luffy.set_tiles(bn::sprite_items::luffy_walk.tiles_item(), row * 4 + col);
            luffy.set_horizontal_flip(facing == Dir::LEFT);
            luffy.set_position(lx, ly);

            // Board the boat at the tip of the pier!
            if(ly >= 44 && bn::abs(lx) <= 22)
            {
                next_scene = Scene::SEA_KING;
                return;
            }
        }
    }

    // -----------------------------------------------------------------
    // ACT 2: LORD OF THE COAST — PARRY ONLY + RANDOM PISTOL FINISHER
    // -----------------------------------------------------------------
    void run_sea_king_minigame(Scene& next_scene, bn::random& rng)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_ocean.create_bg(0, 0);
        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-52, 26, 4);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_combat_side.create_sprite(-52, 10, 11); // Guard ready
        bn::sprite_ptr monster = bn::sprite_items::sea_king.create_sprite(56, 2, 1);
        bn::sprite_ptr alert = bn::sprite_items::boat_props.create_sprite(56, -42, 14);
        alert.set_visible(false);

        int parries_needed = 3 + (rng.get_int(3)); // Random 3 to 5 parries
        int parries = 0;
        int tick = 0;
        int attack_cd = 75;
        int lunge_tick = 0;
        bool lunging = false;
        bool pistol_ready = false;

        while(true)
        {
            bn::core::update();
            tick++;

            int bob = ((tick / 16) % 2) * 2;
            boat.set_tiles(bn::sprite_items::boat_props.tiles_item(), 4 + ((tick / 18) % 3));
            boat.set_y(26 + bob);
            luffy.set_y(10 + bob);

            if(!pistol_ready)
            {
                if(!lunging)
                {
                    monster.set_position(56, 2 + bob);
                    monster.set_tiles(bn::sprite_items::sea_king.tiles_item(), 1 + ((tick / 20) % 2));
                    if(--attack_cd <= 0)
                    {
                        lunging = true;
                        lunge_tick = 0;
                    }
                }
                else
                {
                    lunge_tick++;
                    if(lunge_tick < 34)
                    {
                        alert.set_visible(true);
                        alert.set_tiles(bn::sprite_items::boat_props.tiles_item(), 14); // [!] Warning
                        monster.set_tiles(bn::sprite_items::sea_king.tiles_item(), 4);
                    }
                    else
                    {
                        alert.set_visible(false);
                        monster.set_tiles(bn::sprite_items::sea_king.tiles_item(), 6); // Jaw Lunge
                        monster.set_x(monster.x() - 4);

                        // Parry window when pressing L as monster lunges in
                        if(bn::keypad::l_pressed() && monster.x() <= 20 && monster.x() >= -36)
                        {
                            parries++;
                            lunging = false;
                            monster.set_x(56);
                            attack_cd = 55 + rng.get_int(35);
                            if(parries >= parries_needed)
                            {
                                pistol_ready = true;
                                monster.set_tiles(bn::sprite_items::sea_king.tiles_item(), 12); // Stunned
                                alert.set_visible(true);
                                alert.set_position(0, -44);
                                alert.set_tiles(bn::sprite_items::boat_props.tiles_item(), 15); // PUNCH! [B]
                            }
                        }
                        else if(monster.x() < -42)
                        {
                            // Missed parry -> reset lunge
                            lunging = false;
                            monster.set_x(56);
                            attack_cd = 80;
                        }
                    }
                }
            }
            else
            {
                // Stunned: Press B for Gomu Gomu no Pistol!
                if(bn::keypad::b_pressed())
                {
                    alert.set_visible(false);
                    luffy.set_tiles(bn::sprite_items::luffy_combat_side.tiles_item(), 2); // Pistol impact
                    monster.set_tiles(bn::sprite_items::sea_king.tiles_item(), 13);      // Punched!
                    for(int i = 0; i < 45; ++i)
                    {
                        bn::core::update();
                        if(i > 12)
                        {
                            monster.set_tiles(bn::sprite_items::sea_king.tiles_item(), 14);
                            monster.set_x(monster.x() + 4);
                            monster.set_y(monster.y() - 1);
                        }
                    }
                    next_scene = Scene::EAST_BLUE_SEA;
                    return;
                }
            }
        }
    }

    // -----------------------------------------------------------------
    // ACT 3: EAST BLUE OPEN SEA (Sail from Dawn Island to Shells Town)
    // -----------------------------------------------------------------
    void run_east_blue_sea(Scene& next_scene)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_overworld.create_bg(0, 0);
        bn::sprite_ptr boat = bn::sprite_items::boat_props.create_sprite(-76, 48, 2);

        bn::fixed bx = -76, by = 48;
        while(true)
        {
            bn::core::update();
            if(bn::keypad::left_held())       { bx -= 1.2; boat.set_tiles(bn::sprite_items::boat_props.tiles_item(), 2); boat.set_horizontal_flip(true); }
            else if(bn::keypad::right_held()) { bx += 1.2; boat.set_tiles(bn::sprite_items::boat_props.tiles_item(), 2); boat.set_horizontal_flip(false); }
            if(bn::keypad::up_held())         { by -= 1.2; boat.set_tiles(bn::sprite_items::boat_props.tiles_item(), 1); }
            else if(bn::keypad::down_held())  { by += 1.2; boat.set_tiles(bn::sprite_items::boat_props.tiles_item(), 0); }

            if(bx < -104) bx = -104;
            if(bx > 104)  bx = 104;
            if(by < -64)  by = -64;
            if(by > 64)   by = 64;
            boat.set_position(bx, by);

            // Arrive at Shells Town (top-right island)
            if(bx >= 52 && by <= -24)
            {
                next_scene = Scene::MORGAN_BOSS;
                return;
            }
        }
    }

    // -----------------------------------------------------------------
    // ACT 4: SHELLS TOWN — BALANCED AXE-HAND MORGAN BOSS FIGHT
    // -----------------------------------------------------------------
    void run_morgan_boss(Scene& next_scene)
    {
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells_town.create_bg(0, 0);
        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-60, 20, 8);
        bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(56, 20, 8);
        morgan.set_horizontal_flip(true);

        bn::sprite_ptr hp_luffy = bn::sprite_items::ui_bars.create_sprite(-92, -68, 0);
        bn::sprite_ptr hp_boss  = bn::sprite_items::ui_bars.create_sprite(92, -68, 0);
        bn::sprite_ptr poise_bar = bn::sprite_items::ui_bars.create_sprite(92, -58, 1);

        bn::fixed lx = -60, ly = 20;
        bn::fixed bx = 56,  by = 20;
        Dir facing = Dir::RIGHT;
        int luffy_hp = 100, boss_hp = 240, boss_poise = 0;
        int walk_tick = 0, seq_idx = 0, invuln = 0, guard_ticks = 0;
        int atk_timer = 0, atk_type = 0; // 0=none, 1=pistol, 2=gatling, 3=whip
        int boss_state = 0, boss_tick = 0, boss_cd = 40; // 0=stalk, 1=windup, 2=cleave, 3=rec, 4=stagger

        while(true)
        {
            bn::core::update();
            if(invuln > 0) invuln--;

            // Rematch on START after KO
            if(luffy_hp <= 0 || boss_hp <= 0)
            {
                if(bn::keypad::start_pressed() || bn::keypad::a_pressed())
                {
                    next_scene = Scene::MORGAN_BOSS;
                    return;
                }
                continue;
            }

            // Player Actions
            if(atk_timer > 0)
            {
                atk_timer--;
                if(atk_timer == 10 && bn::abs(lx - bx) < 38 && bn::abs(ly - by) < 30)
                {
                    int dmg = (atk_type == 1) ? 14 : (atk_type == 2 ? 18 : 16);
                    if(boss_state == 4) dmg = (dmg * 14) / 10;
                    boss_hp = bn::max(0, boss_hp - dmg);
                    boss_poise = bn::min(100, boss_poise + 18);
                    if(boss_poise >= 100 && boss_state != 4) { boss_state = 4; boss_tick = 0; }
                }
            }
            else if(bn::keypad::b_pressed())
            {
                atk_type = 1; atk_timer = 18;
                if(facing == Dir::DOWN || facing == Dir::UP)
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_ud, (facing == Dir::DOWN ? 2 : 10));
                }
                else
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 2);
                    luffy.set_horizontal_flip(facing == Dir::LEFT);
                }
            }
            else if(bn::keypad::a_pressed())
            {
                atk_type = 2; atk_timer = 24;
                if(facing == Dir::DOWN || facing == Dir::UP)
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_ud, (facing == Dir::DOWN ? 6 : 14));
                }
                else
                {
                    luffy.set_item(bn::sprite_items::luffy_combat_side, 6);
                    luffy.set_horizontal_flip(facing == Dir::LEFT);
                }
            }
            else if(bn::keypad::r_pressed())
            {
                atk_type = 3; atk_timer = 19;
                luffy.set_item(bn::sprite_items::luffy_combat_side, 9);
            }
            else if(bn::keypad::l_held())
            {
                guard_ticks++;
                luffy.set_item(bn::sprite_items::luffy_combat_side, 11);
                luffy.set_horizontal_flip(facing == Dir::LEFT);
            }
            else
            {
                guard_ticks = 0;
                bool moving = false;
                if(bn::keypad::left_held())       { lx -= MOVE_SPEED; facing = Dir::LEFT;  moving = true; }
                else if(bn::keypad::right_held()) { lx += MOVE_SPEED; facing = Dir::RIGHT; moving = true; }
                if(bn::keypad::up_held())         { ly -= MOVE_SPEED; facing = Dir::UP;    moving = true; }
                else if(bn::keypad::down_held())  { ly += MOVE_SPEED; facing = Dir::DOWN;  moving = true; }

                if(lx < -104) lx = -104;
                if(lx > 104)  lx = 104;
                if(ly < -28)  ly = -28;
                if(ly > 64)   ly = 64;

                if(moving) { if(++walk_tick >= WALK_TICKS) { walk_tick = 0; seq_idx = (seq_idx + 1) % 4; } }
                else { walk_tick = 0; seq_idx = 0; }

                int row = (facing == Dir::DOWN) ? 0 : (facing == Dir::UP ? 1 : 2);
                luffy.set_item(bn::sprite_items::luffy_walk, row * 4 + (moving ? WALK_SEQ[seq_idx] : 0));
                luffy.set_horizontal_flip(facing == Dir::LEFT);
            }
            luffy.set_position(lx, ly);

            // Balanced Melee Morgan AI
            morgan.set_horizontal_flip(lx < bx);
            if(boss_state == 0) // Stalk
            {
                if(bx < lx - 28) bx += 0.72; else if(bx > lx + 28) bx -= 0.72;
                if(by < ly) by += 0.55; else if(by > ly) by -= 0.55;
                morgan.set_tiles(bn::sprite_items::morgan_boss.tiles_item(), 8 + ((boss_tick++ / 10) % 4));
                if(--boss_cd <= 0 && bn::abs(lx - bx) < 44) { boss_state = 1; boss_tick = 0; }
            }
            else if(boss_state == 1) // Windup (26f)
            {
                morgan.set_tiles(bn::sprite_items::morgan_boss.tiles_item(), 12);
                if(++boss_tick >= 26) { boss_state = 2; boss_tick = 0; }
            }
            else if(boss_state == 2) // Heavy Axe Cleave (8f)
            {
                morgan.set_tiles(bn::sprite_items::morgan_boss.tiles_item(), 13);
                if(boss_tick == 3 && invuln == 0 && bn::abs(lx - bx) < 40 && bn::abs(ly - by) < 28)
                {
                    if(bn::keypad::l_held() && guard_ticks <= 9)
                    {
                        // Perfect Parry!
                        boss_poise = bn::min(100, boss_poise + 45);
                        invuln = 20;
                        if(boss_poise >= 100) { boss_state = 4; boss_tick = 0; }
                    }
                    else
                    {
                        luffy_hp = bn::max(0, luffy_hp - (bn::keypad::l_held() ? 4 : 16));
                        invuln = 44;
                    }
                }
                if(++boss_tick >= 8) { boss_state = 3; boss_tick = 0; }
            }
            else if(boss_state == 3) // Recovery (36f)
            {
                morgan.set_tiles(bn::sprite_items::morgan_boss.tiles_item(), 14);
                if(++boss_tick >= 36) { boss_state = 0; boss_tick = 0; boss_cd = (boss_hp <= 120 ? 18 : 30); }
            }
            else if(boss_state == 4) // Staggered (90f)
            {
                morgan.set_tiles(bn::sprite_items::morgan_boss.tiles_item(), 14);
                if(++boss_tick >= 90) { boss_poise = 0; boss_state = 0; boss_tick = 0; boss_cd = 18; }
            }

            if(boss_hp <= 0) morgan.set_tiles(bn::sprite_items::morgan_boss.tiles_item(), 15);
            morgan.set_position(bx, by);

            // Scale HUD bars visually
            hp_luffy.set_horizontal_scale(bn::max(bn::fixed(0.05), bn::fixed(luffy_hp) / 100));
            hp_boss.set_horizontal_scale(bn::max(bn::fixed(0.05), bn::fixed(boss_hp) / 240));
            poise_bar.set_horizontal_scale(bn::max(bn::fixed(0.05), bn::fixed(boss_poise) / 100));
        }
    }
}

int main()
{
    bn::core::init();
    bn::random rng;
    Scene scene = Scene::FOOSHA_PORT;

    while(true)
    {
        if(scene == Scene::FOOSHA_PORT)        run_foosha_port(scene);
        else if(scene == Scene::SEA_KING)      run_sea_king_minigame(scene, rng);
        else if(scene == Scene::EAST_BLUE_SEA) run_east_blue_sea(scene);
        else                                   run_morgan_boss(scene);
    }
}
