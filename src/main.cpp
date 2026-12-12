#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_display.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_items_luffy.h"
#include "bn_sprite_items_npcs.h"
#include "bn_sprite_items_sea_king.h"
#include "bn_sprite_items_boat.h"
#include "bn_regular_bg_items_port.h"
#include "bn_regular_bg_items_ocean.h"
#include "bn_regular_bg_items_overworld.h"
#include "bn_regular_bg_items_courtyard.h"

enum class GameState {
    FOOSHA_PORT,
    SEA_KING_MINIGAME,
    EAST_BLUE_SAILING,
    SHELLS_TOWN_MORGAN,
    VICTORY_SCREEN
};

struct DialogLine {
    const char* speaker;
    int portrait_id;
    const char* text;
};

// --- DIALOGUE SCRIPT (Foosha Village Port) ---
const DialogLine FOOSHA_FAREWELL[] = {
    {"Makino", 1, "Be careful out there, Luffy! Make sure you eat well!"},
    {"Mayor Woop Slap", 2, "Hmph! Setting out to be a pirate... what a disgrace!"},
    {"Mayor Woop Slap", 2, "But... don't you dare go getting yourself killed, boy!"},
    {"Dadan", 3, "Sniff... stupid brat! Don't look back! Just go already!"},
    {"Luffy", 0, "Shishishi! Thanks everyone! I'll be fine!"},
    {"Luffy", 0, "I'm setting sail! I'm gonna be KING OF THE PIRATES!"}
};

void run_foosha_port(GameState& next_state) {
    bn::regular_bg_ptr bg = bn::regular_bg_items::port.create_bg(0, 0);
    bn::sprite_ptr luffy = bn::sprite_items::luffy.create_sprite(-40, 20);
    bn::sprite_ptr makino = bn::sprite_items::npcs.create_sprite(20, 10, 0);      // Makino idle
    bn::sprite_ptr woop = bn::sprite_items::npcs.create_sprite(40, 10, 4);        // Woop Slap
    bn::sprite_ptr dadan = bn::sprite_items::npcs.create_sprite(60, 10, 8);       // Dadan
    bn::sprite_ptr boat = bn::sprite_items::boat.create_sprite(-90, -10, 4);      // Dinghy at pier

    int dialog_idx = 0;
    bool is_talking = true;
    int luffy_x = -40, luffy_y = 20;

    while(is_talking) {
        bn::core::update();
        // Display GBA dialogue box using text engine
        show_dialog_box(FOOSHA_FAREWELL[dialog_idx]);
        if(bn::keypad::a_pressed()) {
            dialog_idx++;
            if(dialog_idx >= 6) is_talking = false;
        }
    }

    // Walking to boat sequence
    while(luffy_x > -85) {
        bn::core::update();
        luffy_x -= 1;
        luffy.set_x(luffy_x);
        luffy.set_tiles(bn::sprite_items::luffy.tiles_item(), (bn::core::system_time() / 8) % 4 + 4); // Walk left
    }

    // Set sail transition
    fade_to_black();
    next_state = GameState::SEA_KING_MINIGAME;
}

void run_sea_king_minigame(GameState& next_state) {
    bn::regular_bg_ptr bg = bn::regular_bg_items::ocean.create_bg(0, 0);
    bn::sprite_ptr boat = bn::sprite_items::boat.create_sprite(0, 20, 4);        // Boat side-view
    bn::sprite_ptr luffy = bn::sprite_items::luffy.create_sprite(0, 5, 0);       // Luffy in boat
    bn::sprite_ptr sea_king = bn::sprite_items::sea_king.create_sprite(60, -10, 0); // Lord of the Coast

    int parries_needed = 4;
    int successful_parries = 0;
    int alert_timer = 0;
    int attack_timer = 120;
    bool monster_attacking = false;
    bool can_parry = false;
    bool prompt_pistol = false;
    bool monster_stunned = false;

    while(true) {
        bn::core::update();
        
        // Boat bobbing effect
        int bob = (bn::core::system_time() / 16) % 2;
        boat.set_y(20 + bob);
        luffy.set_y(5 + bob);

        if(!monster_stunned && !prompt_pistol) {
            attack_timer--;
            if(attack_timer <= 0 && !monster_attacking) {
                monster_attacking = true;
                alert_timer = 45; // Warning "!" prompt duration
                can_parry = false;
            }

            if(monster_attacking) {
                if(alert_timer > 0) {
                    alert_timer--;
                    show_warning_icon(60, -35);
                    if(alert_timer == 0) {
                        can_parry = true; // 12-frame parry window starts
                        sea_king.set_tiles(bn::sprite_items::sea_king.tiles_item(), 6); // Lunge Bite
                    }
                } else {
                    // Lunge attack movement
                    sea_king.set_x(sea_king.x() - 3);
                    if(bn::keypad::l_pressed() && can_parry && sea_king.x() < 35) {
                        // Successful Parry!
                        successful_parries++;
                        can_parry = false;
                        monster_attacking = false;
                        sea_king.set_x(60);
                        sea_king.set_tiles(bn::sprite_items::sea_king.tiles_item(), 3); // Recoil
                        trigger_parry_vfx();
                        attack_timer = 90 + (bn::core::system_time() % 30);
                        
                        if(successful_parries >= parries_needed) {
                            prompt_pistol = true;
                            monster_stunned = true;
                        }
                    } else if(sea_king.x() <= 10) {
                        // Failed to parry: hit animation, reset
                        monster_attacking = false;
                        can_parry = false;
                        sea_king.set_x(60);
                        luffy_hurt_shake();
                        attack_timer = 120;
                    }
                }
            }
        }

        if(prompt_pistol) {
            sea_king.set_tiles(bn::sprite_items::sea_king.tiles_item(), 12); // Stunned/Dizzy frame
            show_prompt_icon("NOW! PRESS [B] — GOMU GOMU PISTOL!");
            
            if(bn::keypad::b_pressed()) {
                // FINISHER!
                luffy.set_tiles(bn::sprite_items::luffy.tiles_item(), 12); // Punch frame
                sea_king.set_tiles(bn::sprite_items::sea_king.tiles_item(), 13); // Punch impact frame
                trigger_giant_punch_vfx();
                
                for(int i = 0; i < 60; ++i) {
                    bn::core::update();
                    sea_king.set_x(sea_king.x() + 4); // Fly back
                    sea_king.set_y(sea_king.y() - 1);
                }
                break; // Minigame completed!
            }
        }
    }

    fade_to_black();
    next_state = GameState::EAST_BLUE_SAILING;
}

void run_east_blue_sailing(GameState& next_state) {
    bn::regular_bg_ptr bg = bn::regular_bg_items::overworld.create_bg(0, 0);
    bn::sprite_ptr boat = bn::sprite_items::boat.create_sprite(-80, 40, 0); // Top-down boat

    int boat_x = -80, boat_y = 40;

    while(true) {
        bn::core::update();

        // Top-down 4-way sailing controls
        if(bn::keypad::left_held()) { boat_x -= 1; boat.set_tiles(bn::sprite_items::boat.tiles_item(), 2); boat.set_horizontal_flip(true); }
        else if(bn::keypad::right_held()) { boat_x += 1; boat.set_tiles(bn::sprite_items::boat.tiles_item(), 2); boat.set_horizontal_flip(false); }
        else if(bn::keypad::up_held()) { boat_y -= 1; boat.set_tiles(bn::sprite_items::boat.tiles_item(), 1); }
        else if(bn::keypad::down_held()) { boat_y += 1; boat.set_tiles(bn::sprite_items::boat.tiles_item(), 0); }

        boat.set_position(boat_x, boat_y);

        // Arrive at Shells Town Dock (X: 70..90, Y: -50..-30)
        if(boat_x >= 70 && boat_y <= -30) {
            break;
        }
    }

    fade_to_black();
    next_state = GameState::SHELLS_TOWN_MORGAN;
}

int main() {
    bn::core::init();
    GameState current_state = GameState::FOOSHA_PORT;

    while(true) {
        switch(current_state) {
            case GameState::FOOSHA_PORT:
                run_foosha_port(current_state);
                break;
            case GameState::SEA_KING_MINIGAME:
                run_sea_king_minigame(current_state);
                break;
            case GameState::EAST_BLUE_SAILING:
                run_east_blue_sailing(current_state);
                break;
            case GameState::SHELLS_TOWN_MORGAN:
                run_morgan_boss_fight(current_state); // Your balanced Boss fight
                break;
            case GameState::VICTORY_SCREEN:
                show_victory_screen();
                break;
        }
    }
}
