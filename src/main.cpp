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
#include "fmi_jump_nodes.h"
#include "world_registry.h"
#include "save_data.h"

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
#include "bn_sprite_items_barrel_prop.h"
#include "bn_sprite_items_boat_battle.h"
#include "bn_sprite_items_boat_tps.h"
#include "bn_sprite_items_sea_king_tl.h"
#include "bn_sprite_items_sea_king_tr.h"
#include "bn_sprite_items_sea_king_bl.h"
#include "bn_sprite_items_sea_king_br.h"
#include "bn_sprite_items_ui_fx.h"
#include "bn_sprite_items_port_landmarks.h"
#include "bn_sprite_items_foosha_sea_l.h"
#include "bn_sprite_items_foosha_sea_r.h"
#include "bn_sprite_items_shells_sea_l.h"
#include "bn_sprite_items_shells_sea_r.h"
#include "bn_sprite_items_orange_sea_l.h"
#include "bn_sprite_items_orange_sea_r.h"
#include "bn_sprite_items_syrup_sea_l.h"
#include "bn_sprite_items_syrup_sea_r.h"
#include "bn_sprite_items_baratie_sea_l.h"
#include "bn_sprite_items_baratie_sea_r.h"
#include "bn_sprite_items_arlong_sea_l.h"
#include "bn_sprite_items_arlong_sea_r.h"
#include "bn_sprite_items_loguetown_sea_l.h"
#include "bn_sprite_items_loguetown_sea_r.h"
#include "bn_sprite_items_whisky_sea_l.h"
#include "bn_sprite_items_whisky_sea_r.h"
#include "bn_sprite_items_little_garden_sea_l.h"
#include "bn_sprite_items_little_garden_sea_r.h"
#include "bn_sprite_items_drum_sea_l.h"
#include "bn_sprite_items_drum_sea_r.h"
#include "bn_sprite_items_alabasta_sea_l.h"
#include "bn_sprite_items_alabasta_sea_r.h"
#include "bn_sprite_items_jaya_sea_l.h"
#include "bn_sprite_items_jaya_sea_r.h"
#include "bn_sprite_items_water_7_sea_l.h"
#include "bn_sprite_items_water_7_sea_r.h"
#include "bn_sprite_items_enies_lobby_sea_l.h"
#include "bn_sprite_items_enies_lobby_sea_r.h"
#include "bn_sprite_items_thriller_bark_sea_l.h"
#include "bn_sprite_items_thriller_bark_sea_r.h"
#include "bn_sprite_items_sabaody_sea_l.h"
#include "bn_sprite_items_sabaody_sea_r.h"
#include "bn_sprite_items_amazon_lily_sea_l.h"
#include "bn_sprite_items_amazon_lily_sea_r.h"
#include "bn_sprite_items_impel_down_sea_l.h"
#include "bn_sprite_items_impel_down_sea_r.h"
#include "bn_sprite_items_marineford_sea_l.h"
#include "bn_sprite_items_marineford_sea_r.h"
#include "bn_sprite_items_fishman_island_sea_l.h"
#include "bn_sprite_items_fishman_island_sea_r.h"
#include "bn_sprite_items_sabaody_bubble.h"
#include "bn_sprite_items_alvida_ship.h"
#include "bn_sprite_items_npc_coby.h"
#include "bn_sprite_items_alvida_boss.h"
#include "bn_sprite_items_alvida_slim.h"
#include "bn_sprite_items_alvida_pirate_a.h"
#include "bn_sprite_items_alvida_pirate_b.h"
#include "bn_sprite_items_alvida_pirate_c.h"
#include "bn_sprite_items_alvida_pirate_d.h"
#include "bn_sprite_items_alvida_pirate_e.h"
#include "bn_sprite_items_npc_zoro.h"
#include "bn_sprite_items_npc_rika.h"
#include "bn_sprite_items_npc_helmeppo.h"
#include "bn_sprite_items_marine_grunt.h"
#include "bn_sprite_items_npc_nami.h"
#include "bn_sprite_items_mohji_boss.h"
#include "bn_sprite_items_cabaji_boss.h"
#include "bn_sprite_items_buggy_boss.h"
#include "bn_sprite_items_npc_sanji.h"
#include "bn_sprite_items_gin_boss.h"
#include "bn_sprite_items_pearl_boss.h"
#include "bn_sprite_items_mihawk_boss.h"
#include "bn_sprite_items_krieg_boss.h"
#include "bn_sprite_items_npc_usopp.h"
#include "bn_sprite_items_firebird_proj.h"
#include "bn_sprite_items_sham_boss.h"
#include "bn_sprite_items_buchi_boss.h"
#include "bn_sprite_items_jango_boss.h"
#include "bn_sprite_items_kuro_boss.h"
#include "bn_sprite_items_going_merry.h"
#include "bn_sprite_items_kuroobi_boss.h"
#include "bn_sprite_items_chew_boss.h"
#include "bn_sprite_items_hatchan_boss.h"
#include "bn_sprite_items_arlong_boss.h"
#include "bn_sprite_items_smoker_boss.h"
#include "bn_sprite_items_tashigi_boss.h"
#include "bn_sprite_items_laboon_whale.h"

#include "bn_regular_bg_items_bg_foosha.h"
#include "bn_regular_bg_items_bg_foosha_fg.h"
#include "bn_regular_bg_items_bg_shells_town.h"
#include "bn_regular_bg_items_bg_shells_town_fg.h"
#include "bn_regular_bg_items_bg_orange_town.h"
#include "bn_regular_bg_items_bg_orange_town_fg.h"
#include "bn_regular_bg_items_bg_syrup_village.h"
#include "bn_regular_bg_items_bg_syrup_village_fg.h"
#include "bn_regular_bg_items_bg_baratie.h"
#include "bn_regular_bg_items_bg_baratie_fg.h"
#include "bn_regular_bg_items_bg_arlong_park.h"
#include "bn_regular_bg_items_bg_arlong_park_fg.h"
#include "bn_regular_bg_items_bg_loguetown.h"
#include "bn_regular_bg_items_bg_loguetown_fg.h"
#include "bn_regular_bg_items_bg_whisky_peak.h"
#include "bn_regular_bg_items_bg_whisky_peak_fg.h"
#include "bn_regular_bg_items_bg_little_garden.h"
#include "bn_regular_bg_items_bg_little_garden_fg.h"
#include "bn_regular_bg_items_bg_drum_island.h"
#include "bn_regular_bg_items_bg_drum_island_fg.h"
#include "bn_regular_bg_items_bg_alabasta.h"
#include "bn_regular_bg_items_bg_alabasta_fg.h"
#include "bn_regular_bg_items_bg_jaya.h"
#include "bn_regular_bg_items_bg_jaya_fg.h"
#include "bn_regular_bg_items_bg_skypiea.h"
#include "bn_regular_bg_items_bg_skypiea_fg.h"
#include "bn_regular_bg_items_bg_water_7.h"
#include "bn_regular_bg_items_bg_water_7_fg.h"
#include "bn_regular_bg_items_bg_enies_lobby.h"
#include "bn_regular_bg_items_bg_enies_lobby_fg.h"
#include "bn_regular_bg_items_bg_thriller_bark.h"
#include "bn_regular_bg_items_bg_thriller_bark_fg.h"
#include "bn_regular_bg_items_bg_sabaody.h"
#include "bn_regular_bg_items_bg_sabaody_fg.h"
#include "bn_regular_bg_items_bg_amazon_lily.h"
#include "bn_regular_bg_items_bg_amazon_lily_fg.h"
#include "bn_regular_bg_items_bg_impel_down.h"
#include "bn_regular_bg_items_bg_impel_down_fg.h"
#include "bn_regular_bg_items_bg_marineford.h"
#include "bn_regular_bg_items_bg_marineford_fg.h"
#include "bn_regular_bg_items_bg_fishman_island_512.h"
#include "bn_regular_bg_items_bg_fmi_zone1_gyoncorde.h"
#include "bn_regular_bg_items_bg_fmi_zone1_gyoncorde_fg.h"
#include "bn_regular_bg_items_bg_fmi_entrance.h"
#include "bn_regular_bg_items_bg_fmi_entrance_sbz2.h"
#include "bn_regular_bg_items_bg_fmi_spawn.h"
#include "bn_regular_bg_items_fmi_mermaid_cove.h"
#include "bn_regular_bg_items_ryuga_tube.h"
#include "bn_regular_bg_items_plaza_bridge.h"
#include "bn_regular_bg_items_coral_heels.h"
#if __has_include("bn_regular_bg_items_ryuga_palace.h")
#include "bn_regular_bg_items_ryuga_palace.h"
#endif
#if __has_include("bn_regular_bg_items_groverly_hills.h")
#include "bn_regular_bg_items_groverly_hills.h"
#endif
#if __has_include("bn_regular_bg_items_cake_factory_town.h")
#include "bn_regular_bg_items_cake_factory_town.h"
#endif
#include "bn_regular_bg_items_sea_forest.h"
#if __has_include("bn_regular_bg_items_noah.h")
#include "bn_regular_bg_items_noah.h"
#endif
#if __has_include("bn_regular_bg_items_gynoclaude_plaza.h")
#include "bn_regular_bg_items_gynoclaude_plaza.h"
#endif
#include "bn_regular_bg_items_bg_fmi_zone2_coral_mermaid.h"
#include "bn_regular_bg_items_bg_fmi_zone2_coral_mermaid_fg.h"
#include "bn_regular_bg_items_bg_fmi_zone3_waterwheel_forest.h"
#include "bn_regular_bg_items_bg_fmi_zone3_waterwheel_forest_fg.h"
#include "bn_regular_bg_items_bg_fmi_zone4_ryugu_palace.h"
#include "bn_regular_bg_items_bg_fmi_zone4_ryugu_palace_fg.h"
#include "bn_regular_bg_items_bg_fmi_zone5_plaza.h"
#include "bn_regular_bg_items_bg_fmi_zone5_plaza_fg.h"
#include "bn_regular_bg_items_bg_fmi_zone6_coral_hill.h"
#include "bn_regular_bg_items_bg_fmi_zone6_coral_hill_fg.h"
#include "bn_regular_bg_items_bg_punk_hazard_512.h"
#include "bn_regular_bg_items_bg_ph_zone1_burning_factory.h"
#include "bn_regular_bg_items_bg_ph_zone1_burning_factory_fg.h"
#include "bn_regular_bg_items_bg_ph_zone2_central_lake.h"
#include "bn_regular_bg_items_bg_ph_zone2_central_lake_fg.h"
#include "bn_regular_bg_items_bg_ph_zone3_caesar_lab.h"
#include "bn_regular_bg_items_bg_ph_zone3_caesar_lab_fg.h"
#include "bn_regular_bg_items_bg_ph_zone4_frozen_peaks.h"
#include "bn_regular_bg_items_bg_ph_zone4_frozen_peaks_fg.h"
#include "bn_regular_bg_items_bg_ph_zone5_g5_shipwreck.h"
#include "bn_regular_bg_items_bg_ph_zone5_g5_shipwreck_fg.h"
#include "bn_regular_bg_items_bg_dressrosa_512.h"
#include "bn_regular_bg_items_bg_dr_zone1_sebio_acacia.h"
#include "bn_regular_bg_items_bg_dr_zone1_sebio_acacia_fg.h"
#include "bn_regular_bg_items_bg_dr_zone2_carta_primula.h"
#include "bn_regular_bg_items_bg_dr_zone2_carta_primula_fg.h"
#include "bn_regular_bg_items_bg_dr_zone3_colosseum_smile.h"
#include "bn_regular_bg_items_bg_dr_zone3_colosseum_smile_fg.h"
#include "bn_regular_bg_items_bg_dr_zone4_flower_hill.h"
#include "bn_regular_bg_items_bg_dr_zone4_flower_hill_fg.h"
#include "bn_regular_bg_items_bg_dr_zone5_kings_plateau.h"
#include "bn_regular_bg_items_bg_dr_zone5_kings_plateau_fg.h"
#include "bn_regular_bg_items_bg_dr_zone6_green_bit.h"
#include "bn_regular_bg_items_bg_dr_zone6_green_bit_fg.h"
#include "bn_regular_bg_items_bg_zou_512.h"
#include "bn_regular_bg_items_bg_zou_zone1_main_gate.h"
#include "bn_regular_bg_items_bg_zou_zone1_main_gate_fg.h"
#include "bn_regular_bg_items_bg_zou_zone2_ancient_ruins.h"
#include "bn_regular_bg_items_bg_zou_zone2_ancient_ruins_fg.h"
#include "bn_regular_bg_items_bg_zou_zone3_kurau_city.h"
#include "bn_regular_bg_items_bg_zou_zone3_kurau_city_fg.h"
#include "bn_regular_bg_items_bg_zou_zone4_whale_tree.h"
#include "bn_regular_bg_items_bg_zou_zone4_whale_tree_fg.h"
#include "bn_regular_bg_items_bg_wci_512.h"
#include "bn_regular_bg_items_bg_wci_zone1_sweet_city.h"
#include "bn_regular_bg_items_bg_wci_zone1_sweet_city_fg.h"
#include "bn_regular_bg_items_bg_wci_zone2_seducing_woods.h"
#include "bn_regular_bg_items_bg_wci_zone2_seducing_woods_fg.h"
#include "bn_regular_bg_items_bg_wci_zone3_cream_falls.h"
#include "bn_regular_bg_items_bg_wci_zone3_cream_falls_fg.h"
#include "bn_regular_bg_items_bg_wci_zone4_tea_party.h"
#include "bn_regular_bg_items_bg_wci_zone4_tea_party_fg.h"
#include "bn_regular_bg_items_bg_wci_zone5_chateau.h"
#include "bn_regular_bg_items_bg_wci_zone5_chateau_fg.h"
#include "bn_regular_bg_items_bg_wano_512.h"
#include "bn_regular_bg_items_bg_wano_zone1_kuri.h"
#include "bn_regular_bg_items_bg_wano_zone1_kuri_fg.h"
#include "bn_regular_bg_items_bg_wano_zone2_kibi_amigasa.h"
#include "bn_regular_bg_items_bg_wano_zone2_kibi_amigasa_fg.h"
#include "bn_regular_bg_items_bg_wano_zone3_udon_mines.h"
#include "bn_regular_bg_items_bg_wano_zone3_udon_mines_fg.h"
#include "bn_regular_bg_items_bg_wano_zone4_flower_capital.h"
#include "bn_regular_bg_items_bg_wano_zone4_flower_capital_fg.h"
#include "bn_regular_bg_items_bg_wano_zone5_hakumai_port.h"
#include "bn_regular_bg_items_bg_wano_zone5_hakumai_port_fg.h"
#include "bn_regular_bg_items_bg_wano_zone6_ringo_graveyard.h"
#include "bn_regular_bg_items_bg_wano_zone6_ringo_graveyard_fg.h"
#include "bn_regular_bg_items_bg_wano_zone7_onigashima_entrance.h"
#include "bn_regular_bg_items_bg_wano_zone7_onigashima_entrance_fg.h"
#include "bn_regular_bg_items_bg_wano_zone8_onigashima_roof.h"
#include "bn_regular_bg_items_bg_wano_zone8_onigashima_roof_fg.h"
// EGGHEAD ISLAND (town_id == 30)
#include "bn_regular_bg_items_bg_egghead_512.h"
#include "bn_regular_bg_items_bg_eh_zone1_harbor.h"
#include "bn_regular_bg_items_bg_eh_zone1_harbor_fg.h"
#include "bn_regular_bg_items_bg_eh_zone2_fabiriophase.h"
#include "bn_regular_bg_items_bg_eh_zone2_fabiriophase_fg.h"
#include "bn_regular_bg_items_bg_eh_zone3_scrapyard.h"
#include "bn_regular_bg_items_bg_eh_zone3_scrapyard_fg.h"
#include "bn_regular_bg_items_bg_eh_zone4_frontier_dome.h"
#include "bn_regular_bg_items_bg_eh_zone4_frontier_dome_fg.h"
#include "bn_regular_bg_items_bg_eh_zone5_labophase.h"
#include "bn_regular_bg_items_bg_eh_zone5_labophase_fg.h"
#include "bn_regular_bg_items_bg_eh_zone6_punk_records.h"
#include "bn_regular_bg_items_bg_eh_zone6_punk_records_fg.h"
// ELBAF ISLAND (town_id == 31)
#include "bn_regular_bg_items_bg_elbaf_512.h"
#include "bn_regular_bg_items_bg_elbaf_zone1_harbor.h"
#include "bn_regular_bg_items_bg_elbaf_zone1_harbor_fg.h"
#include "bn_regular_bg_items_bg_elbaf_zone2_village.h"
#include "bn_regular_bg_items_bg_elbaf_zone2_village_fg.h"
#include "bn_regular_bg_items_bg_elbaf_zone3_bridges.h"
#include "bn_regular_bg_items_bg_elbaf_zone3_bridges_fg.h"
#include "bn_regular_bg_items_bg_elbaf_zone4_roots.h"
#include "bn_regular_bg_items_bg_elbaf_zone4_roots_fg.h"
#include "bn_regular_bg_items_bg_elbaf_zone5_canopy.h"
#include "bn_regular_bg_items_bg_elbaf_zone5_canopy_fg.h"
#include "bn_regular_bg_items_bg_elbaf_zone6_hall.h"
#include "bn_regular_bg_items_bg_elbaf_zone6_hall_fg.h"
#include "bn_regular_bg_items_bg_alvida_hold.h"
#include "bn_regular_bg_items_bg_alvida_galley.h"
#include "bn_regular_bg_items_bg_alvida_deck.h"
#include "bn_regular_bg_items_bg_alvida_deck_fg.h"
#include "bn_regular_bg_items_bg_alvida_deck_2d.h"
#include "bn_regular_bg_items_bg_shells.h"
#include "bn_regular_bg_items_bg_shells_fg.h"
#include "bn_regular_bg_items_bg_arena_orange.h"
#include "bn_regular_bg_items_bg_arena_orange_fg.h"
#include "bn_regular_bg_items_bg_arena_syrup.h"
#include "bn_regular_bg_items_bg_arena_syrup_fg.h"
#include "bn_regular_bg_items_bg_arena_baratie.h"
#include "bn_regular_bg_items_bg_arena_baratie_fg.h"
#include "bn_regular_bg_items_bg_arena_arlong.h"
#include "bn_regular_bg_items_bg_arena_arlong_fg.h"
#include "bn_regular_bg_items_bg_arena_logue.h"
#include "bn_regular_bg_items_bg_arena_logue_fg.h"
#include "bn_regular_bg_items_bg_marine_floor.h"
#include "bn_regular_bg_items_bg_morgan_chamber.h"
#include "bn_regular_bg_items_bg_sailing_sky.h"
#include "bn_regular_bg_items_bg_sailing_sea.h"
#include "bn_regular_bg_items_bg_ui_dialog.h"
#include "bn_regular_bg_items_bg_ui_bars.h"
#include "bn_regular_bg_items_bg_ui_boss.h"
#include "bn_regular_bg_items_bg_ui_victory.h"
#include "bn_regular_bg_items_bg_world_map.h"
#include "bn_regular_bg_items_bg_tps_ocean.h"
#include "bn_regular_bg_items_bg_red_line.h"
#include "bn_regular_bg_items_bg_reverse_canal.h"

namespace
{
#ifdef AUTO_PLAYTEST
    // Optional headless playtest telemetry (0 impact when AUTO_PLAYTEST undefined).
    // Stable global so tools/auto_playtest.lua can resolve its RAM address via
    // arm-none-eabi-nm and read (zone_id, wx, wy, can_move) each frame.
    struct AutoPlaytestTelemetry
    {
        int zone_id;
        int wx;
        int wy;
        int can_move;
        int tick;
    };
    extern "C" volatile AutoPlaytestTelemetry g_auto_playtest_telemetry{0, 0, 0, 0, 0};
    int g_auto_playtest_prev_wx = 0;
    int g_auto_playtest_prev_wy = 0;
#endif
    enum class GameState
    {
        TITLE_MENU,
        FOOSHA_VILLAGE,
        SEA_KING_MINIGAME,
        EAST_BLUE_SAILING,
        WORLD_SEA_CHART,
        SHELLS_TOWN_EXPLORE,
        ORANGE_TOWN_EXPLORE,
        SYRUP_VILLAGE_EXPLORE,
        BARATIE_EXPLORE,
        ARLONG_PARK_EXPLORE,
        LOGUETOWN_EXPLORE,
        ALVIDA_SHIP_ARC,
        MARINE_TOWER_ARC,
        SHELLS_TOWN_MORGAN,
        ORANGE_TOWN_BOSS_ARC,
        SYRUP_VILLAGE_BOSS_ARC,
        BARATIE_BOSS_ARC,
        ARLONG_PARK_BOSS_ARC,
        LOGUETOWN_BOSS_ARC,
        REVERSE_MOUNTAIN_ARC,
        TWIN_CAPE_LABOON_ARC,
        WHISKY_PEAK_EXPLORE,
        LITTLE_GARDEN_EXPLORE,
        DRUM_ISLAND_EXPLORE,
        ALABASTA_EXPLORE,
        JAYA_EXPLORE,
        SKYPIEA_ASCENT_CUTSCENE,
        SKYPIEA_EXPLORE,
        WATER_7_EXPLORE,
        ENIES_LOBBY_EXPLORE,
        THRILLER_BARK_EXPLORE,
        SABAODY_EXPLORE,
        AMAZON_LILY_EXPLORE,
        IMPEL_DOWN_EXPLORE,
        MARINEFORD_EXPLORE,
        FMI_ARRIVAL_CUTSCENE,
        FMI_ZONE1_EXPLORE,
        FMI_ZONE2_EXPLORE,
        FMI_ZONE3_EXPLORE,
        FMI_ZONE4_EXPLORE,
        FMI_ZONE5_EXPLORE,
        FMI_ZONE6_EXPLORE,
         PH_ARRIVAL_CUTSCENE,
        PH_ZONE1_EXPLORE,
        PH_ZONE2_EXPLORE,
        PH_ZONE3_EXPLORE,
        PH_ZONE4_EXPLORE,
        PH_ZONE5_EXPLORE,
        DR_ARRIVAL_CUTSCENE,
        DR_ZONE1_EXPLORE,
        DR_ZONE2_EXPLORE,
        DR_ZONE3_EXPLORE,
        DR_ZONE4_EXPLORE,
        DR_ZONE5_EXPLORE,
        DR_ZONE6_EXPLORE,
        ZOU_ARRIVAL_CUTSCENE,
        ZOU_ZONE1_EXPLORE,
        ZOU_ZONE2_EXPLORE,
        ZOU_ZONE3_EXPLORE,
        ZOU_ZONE4_EXPLORE,
        WCI_ARRIVAL_CUTSCENE,
        WCI_ZONE1_EXPLORE,
        WCI_ZONE2_EXPLORE,
        WCI_ZONE3_EXPLORE,
        WCI_ZONE4_EXPLORE,
        WCI_ZONE5_EXPLORE,
        WANO_ARRIVAL_CUTSCENE,
        WANO_ZONE1_EXPLORE,
        WANO_ZONE2_EXPLORE,
        WANO_ZONE3_EXPLORE,
        WANO_ZONE4_EXPLORE,
        WANO_ZONE5_EXPLORE,
        WANO_ZONE6_EXPLORE,
        WANO_ZONE7_EXPLORE,
        WANO_ZONE8_EXPLORE,
        EGGHEAD_ARRIVAL_CUTSCENE,
        EGGHEAD_ZONE1_EXPLORE,
        EGGHEAD_ZONE2_EXPLORE,
        EGGHEAD_ZONE3_EXPLORE,
        EGGHEAD_ZONE4_EXPLORE,
        EGGHEAD_ZONE5_EXPLORE,
        EGGHEAD_ZONE6_EXPLORE,
        ELBAF_ARRIVAL_CUTSCENE,
        ELBAF_ZONE1_EXPLORE,
        ELBAF_ZONE2_EXPLORE,
        ELBAF_ZONE3_EXPLORE,
        ELBAF_ZONE4_EXPLORE,
        ELBAF_ZONE5_EXPLORE,
        ELBAF_ZONE6_EXPLORE,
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
        bool alvida_cleared;
        bool morgan_cleared;
        bool coby_rescued;
        bool zoro_joined;
        int ch2_beat;
        bool playing_zoro;
        bool buggy_cleared;
        bool nami_joined;
        int ch3_beat;
        int ship_tier; // 0=Dinghy, 1=Going Merry
        bool kuro_cleared;
        bool usopp_joined;
        int ch4_syrup_beat;
        bool krieg_cleared;
        bool sanji_joined;
        int ch4_beat;
        bool arlong_cleared;
        int ch6_arlong_beat;
        bool loguetown_cleared;
        int ch7_logue_beat;
        int active_char; // 0=Luffy, 1=Zoro, 2=Nami, 3=Usopp, 4=Sanji
        bool spawn_sea_at_shells;
        bn::fixed sea_x;
        bn::fixed sea_z;
        int sea_yaw;       // 0..255 (0=N, 64=E, 128=S, 192=W)
        int log_pose_idx;  // Target island index in WORLD_ISLANDS
        bool sea_pos_init;
        bool free_roam;
        bool new_world_mode;
        int fmi_entry_slot; // 0=Default/Main, 1=From West(Z2), 2=From East(Z3), 3=From NW/Tube(Z4)
        int fmi_palace_return_zone; // 1=Zone 1, 2=Zone 2 (tracks where player entered Zone 4 from)
        int ph_entry_slot;  // 0=Default, 1=From East/NE/NW, 2=From East(Z5)
        int ph_g5_return_zone; // 3=Zone 3, 4=Zone 4 (tracks where player entered Zone 5 from)
        int dr_entry_slot;  // 0=Default, 1=From NW/NE/West, 2=From East/SE/North, 3=From NE(Z5)
        int nw_entry_slot = 0;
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
    constexpr int UI_PETAL_SPARK = 36;
    constexpr int UI_LEAF_MOTE = 37;
    constexpr int UI_PARRY_SPARK = 38;
    constexpr int UI_SHOCK_RING = 39;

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
        const IslandNode& isl = (island_idx >= 0 && island_idx < ISLAND_COUNT) ? WORLD_ISLANDS[island_idx] : WORLD_ISLANDS[0];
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

    [[maybe_unused]] void update_camera_1024(bn::camera_ptr& cam, bn::fixed& cx, bn::fixed& cy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed goal_x = clamp_fx(tx, bn::fixed(-392), bn::fixed(392));
        bn::fixed goal_y = clamp_fx(ty, bn::fixed(-432), bn::fixed(432));
        cx += (goal_x - cx) / 7;
        cy += (goal_y - cy) / 7;
        cam.set_position(cx, cy);
    }

    void update_camera_1536(bn::camera_ptr& cam, bn::fixed& cx, bn::fixed& cy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed goal_x = clamp_fx(tx, bn::fixed(-648), bn::fixed(648));
        bn::fixed goal_y = clamp_fx(ty, bn::fixed(-688), bn::fixed(688));
        cx += (goal_x - cx) / 7;
        cy += (goal_y - cy) / 7;
        cam.set_position(cx, cy);
    }

    // VBlank 4bpp Multi-Bank Palette Cycling for Sword of Mana Overhauled Islands (128-color 8-bank palette):
    //   Bank 1 (17..22): Animated turquoise ocean wave shimmer cycle
    //   Bank 1 (23..24): Animated shoreline surf foam toggle
    //   Bank 5 (91..94): Emissive warm streetlamp & lit tavern window glow pulse
    void animate_mana_island_palette(bn::bg_palette_ptr& pal, int tick)
    {
        if(pal.colors_count() < 96) return;

        // 1. Ocean Wave Shimmer (4 smooth phases, 14 frames/step)
        if((tick % 14) == 0)
        {
            static constexpr bn::color ocean_phases[4][6] = {
                { bn::color(3, 9, 17), bn::color(4, 13, 21), bn::color(5, 17, 24), bn::color(8, 22, 27), bn::color(16, 27, 29), bn::color(28, 31, 31) },
                { bn::color(3, 10, 18), bn::color(5, 14, 22), bn::color(6, 18, 25), bn::color(11, 24, 28), bn::color(21, 29, 30), bn::color(25, 30, 31) },
                { bn::color(4, 11, 19), bn::color(5, 15, 23), bn::color(5, 17, 24), bn::color(9, 23, 27), bn::color(17, 27, 29), bn::color(30, 31, 31) },
                { bn::color(3, 9, 17), bn::color(4, 12, 20), bn::color(6, 18, 25), bn::color(7, 21, 26), bn::color(14, 25, 28), bn::color(26, 30, 31) }
            };
            int p = (tick / 14) & 3;
            for(int i = 0; i < 6; ++i)
            {
                pal.set_color(17 + i, ocean_phases[p][i]);
            }
        }

        // 2. Shoreline Surf Foam Toggle (every 28 frames)
        if((tick % 28) == 0)
        {
            bool swap = ((tick / 28) & 1) != 0;
            pal.set_color(23, swap ? bn::color(29, 31, 30) : bn::color(21, 29, 30));
            pal.set_color(24, swap ? bn::color(23, 29, 30) : bn::color(31, 31, 30));
        }

        // 3. Emissive Warm Streetlamp & Tavern Window Glow Pulse (every 12 frames)
        if((tick % 12) == 0)
        {
            int g = (tick / 12) & 3;
            static constexpr bn::color glow_91[4] = { bn::color(29, 19, 5), bn::color(30, 20, 6), bn::color(31, 21, 7), bn::color(30, 20, 6) };
            static constexpr bn::color glow_92[4] = { bn::color(31, 24, 8), bn::color(31, 25, 10), bn::color(31, 26, 12), bn::color(31, 25, 10) };
            static constexpr bn::color glow_93[4] = { bn::color(31, 28, 14), bn::color(31, 29, 16), bn::color(31, 27, 13), bn::color(31, 29, 15) };
            static constexpr bn::color glow_94[4] = { bn::color(31, 31, 24), bn::color(31, 31, 27), bn::color(31, 30, 22), bn::color(31, 31, 26) };
            pal.set_color(91, glow_91[g]);
            pal.set_color(92, glow_92[g]);
            pal.set_color(93, glow_93[g]);
            pal.set_color(94, glow_94[g]);
        }
    }

    // VBlank 4bpp Multi-Bank Traveling Wave-Crest Palette Cycle rolling Horizon (22) -> Foreground (17) in Bank 1!
    void animate_sea_ocean_palette(bn::bg_palette_ptr& pal, int wave_phase)
    {
        if(pal.colors_count() < 23) return;
        // 6-step rolling crest pulse traveling horizon (index 5) -> deep foreground trough (index 0)
        static constexpr bn::color wave_roll[6][6] = {
            { bn::color(2, 8, 17),  bn::color(3, 12, 21), bn::color(4, 16, 24), bn::color(7, 20, 27),  bn::color(15, 26, 29), bn::color(31, 31, 31) },
            { bn::color(2, 8, 17),  bn::color(3, 12, 21), bn::color(4, 16, 24), bn::color(8, 21, 28),  bn::color(23, 29, 31), bn::color(26, 30, 31) },
            { bn::color(2, 8, 17),  bn::color(3, 12, 21), bn::color(5, 17, 25), bn::color(13, 25, 29), bn::color(18, 27, 30), bn::color(28, 31, 31) },
            { bn::color(2, 9, 18),  bn::color(4, 13, 22), bn::color(8, 21, 27), bn::color(10, 23, 28), bn::color(15, 26, 29), bn::color(29, 31, 31) },
            { bn::color(3, 10, 19), bn::color(6, 17, 25), bn::color(6, 18, 26), bn::color(7, 20, 27),  bn::color(15, 26, 29), bn::color(27, 30, 31) },
            { bn::color(4, 14, 22), bn::color(4, 13, 22), bn::color(4, 16, 24), bn::color(7, 20, 27),  bn::color(16, 26, 29), bn::color(30, 31, 31) }
        };
        int p = wave_phase % 6;
        if(p < 0) p += 6;
        for(int i = 0; i < 6; ++i)
        {
            pal.set_color(17 + i, wave_roll[p][i]);
        }
    }

    // VBlank 4bpp Multi-Bank Animation for Captain Morgan's 153rd Marine Base Arena (128-color 8-bank palette):
    //   Bank 5 (91..94): Live flickering iron wall brazier flames
    //   Bank 6 (101..102): Shimmering East Blue harbor sea glints beyond SE seawall
    void animate_boss_arena_palette(bn::bg_palette_ptr& pal, int tick)
    {
        if(pal.colors_count() < 104) return;

        if((tick % 8) == 0)
        {
            int f = (tick / 8) & 3;
            static constexpr bn::color flame_91[4] = { bn::color(28, 14, 4), bn::color(30, 16, 5), bn::color(29, 13, 3), bn::color(31, 17, 6) };
            static constexpr bn::color flame_92[4] = { bn::color(31, 21, 6), bn::color(31, 23, 8), bn::color(30, 19, 5), bn::color(31, 24, 9) };
            static constexpr bn::color flame_93[4] = { bn::color(31, 27, 12), bn::color(31, 29, 15), bn::color(31, 25, 10), bn::color(31, 28, 14) };
            static constexpr bn::color flame_94[4] = { bn::color(31, 31, 24), bn::color(31, 31, 28), bn::color(31, 30, 21), bn::color(31, 31, 26) };
            pal.set_color(91, flame_91[f]);
            pal.set_color(92, flame_92[f]);
            pal.set_color(93, flame_93[f]);
            pal.set_color(94, flame_94[f]);
        }

        if((tick % 16) == 0)
        {
            bool glint = ((tick / 16) & 1) != 0;
            pal.set_color(101, glint ? bn::color(15, 25, 29) : bn::color(11, 23, 28));
            pal.set_color(102, glint ? bn::color(24, 29, 31) : bn::color(18, 27, 30));
        }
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


    // Lightweight Zero-Affine Sword of Mana Overworld Ambient Motes (4 drifting petals/leaves/glints!)
    // Uses 0 extra VRAM tiles (shares ui_fx) and 0 affine matrices!
    struct AmbientMotes
    {
        bn::vector<bn::sprite_ptr, 4> sprs;
        int mode; // 0=petals+leaves (islands), 1=sea-breeze glints (Baratie), 2=sandstone motes (Boss Arena)

        explicit AmbientMotes(int m) : mode(m)
        {
            for(int i = 0; i < 4; ++i)
            {
                int frame = (m == 0) ? ((i & 1) ? UI_LEAF_MOTE : UI_PETAL_SPARK) : UI_PETAL_SPARK;
                bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(0, 0, frame);
                s.set_bg_priority(1);
                s.set_z_order(-280);
                sprs.push_back(s);
            }
        }

        void update(int tick)
        {
            static constexpr int BASE_X[4] = {-96, -24, 48, 104};
            static constexpr int BASE_Y[4] = {-64, -18, 22, 54};
            for(int i = 0; i < 4; ++i)
            {
                int drift = (tick / (2 + (i & 1))) + i * 57;
                int sx = ((BASE_X[i] + drift + 128) & 255) - 128;
                int sway = lut_sin((tick * 2 + i * 64) & 255) >> 5; // +-8 px gentle breeze arc
                int sy = ((BASE_Y[i] + (drift >> 1) + sway + 96) % 160) - 80;
                sprs[i].set_position(sx, sy);
                sprs[i].set_horizontal_flip(((tick / 20) + i) & 1);
            }
        }
    };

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
        bn::bg_palette_ptr bg_pal = bg.palette();

        // Priority 1 Walk-Behind Overhang Layer (shares identical 128-color 4bpp palette with bg_foosha!)
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_foosha_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false); // Hidden during free roam -> pops up only when talking!
        AmbientMotes motes(0);

        const int npc_x[3] = {48, -32, 0};
        const int npc_y[3] = {-88, -112, -48};

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 0);
        bn::sprite_ptr makino = bn::sprite_items::npc_makino.create_sprite(npc_x[0], npc_y[0], 0);
        bn::sprite_ptr woop = bn::sprite_items::npc_woop.create_sprite(npc_x[1], npc_y[1], 0);
        bn::sprite_ptr dadan = bn::sprite_items::npc_dadan.create_sprite(npc_x[2], npc_y[2], 0);
        // Full-size 64x64 boat moored cleanly next to the SW pier tip!
        bn::sprite_ptr boat = (prog.ship_tier >= 1) ? bn::sprite_items::going_merry.create_sprite(-204, 16, 3) : bn::sprite_items::boat_battle.create_sprite(-204, 20, 0);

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

        const DialogLine dlg_makino[4] = {
            {1, "MAKINO:", "Be careful out at sea, Luffy!"},
            {1, "MAKINO:", "That Sea King took Shanks's arm!"},
            {0, "LUFFY:", "I promised Shanks on this hat!"},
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
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(talk_cooldown > 0) --talk_cooldown;

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(16 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(20 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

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
            mak_sh.set_z_order(200);
            woop.set_z_order(-(npc_y[1] + 14));
            woop_sh.set_z_order(200);
            dadan.set_z_order(-(npc_y[2] + 14));
            dad_sh.set_z_order(200);
            luffy.set_z_order(-(ly.integer() + 14));
            luffy_sh.set_position(lx, ly + 13);
            luffy_sh.set_z_order(200);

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
                    int max_steps = (active_npc == 0) ? 4 : 2;
                    if(talk_step >= max_steps)
                    {
                        met[active_npc] = true;
                        active_npc = -1;
                        portrait.set_visible(false);
                        update_objective();
                    }
                    else
                    {
                        const DialogLine& line = (active_npc == 0) ? dlg_makino[talk_step] :
                                                 (active_npc == 1 ? dlg_woop[talk_step] : dlg_dadan[talk_step]);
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
                        dust.set_z_order(200);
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
                if(!prog.free_roam && !(met[0] && met[1] && met[2]))
                {
                    set_portrait(portrait, 0);
                    show_hud("LUFFY:", "I should say bye to Makino, Woop & Dadan!", true);
                    wait_frames(38);
                    hide_hud();
                    lx = -146;
                    continue;
                }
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
                set_sea_spawn_near_island(prog, 0, 165, 160); // Spawn off Foosha coast facing SE into open sea!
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
        bn::bg_palette_ptr sky_pal = sky.palette();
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
        bn::sprite_ptr vfx_ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
        vfx_ring.set_visible(false);
        vfx_ring.set_bg_priority(1);
        vfx_ring.set_z_order(-95);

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
            if((i % 6) == 0) animate_sea_ocean_palette(sky_pal, i / 6);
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
            if((tick % 6) == 0) animate_sea_ocean_palette(sky_pal, tick / 6);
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
                    vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                    vfx.set_position(-34, 16);
                    vfx_ring.set_visible(true);
                    vfx_ring.set_item(bn::sprite_items::ui_fx, UI_PARRY_RING);
                    vfx_ring.set_position(-34, 16);
                    sea_king.set_frame(row + 3);
                    sea_king.set_position(50, -2);
                    {
                        bn::sprite_palette_ptr lp = luffy.palette();
                        lp.set_fade(bn::color(31, 27, 10), bn::fixed(0.65));
                        for(int f = 0; f < 10; ++f)
                        {
                            bn::fixed sc = bn::fixed(0.65) + bn::fixed(f) * bn::fixed(0.11);
                            vfx_ring.set_scale(sc, sc);
                            if(f == 5) lp.set_fade_intensity(0);
                            bn::core::update();
                        }
                        lp.set_fade_intensity(0);
                    }
                    vfx_ring.set_visible(false);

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
                    vfx_ring.set_visible(true);
                    vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                    vfx_ring.set_position(34, 2);
                    for(int f = 0; f < 12; ++f)
                    {
                        bn::fixed sc = bn::fixed(0.70) + bn::fixed(f) * bn::fixed(0.11);
                        vfx_ring.set_scale(sc, sc);
                        sea.set_x(sea_x + ((f & 1) ? 5 : -5));
                        bn::core::update();
                    }
                    vfx_ring.set_visible(false);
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
                    return prog.alvida_cleared ? GameState::EAST_BLUE_SAILING : GameState::ALVIDA_SHIP_ARC;
                }
            }
        }
    }

    // =========================================================================
    // SKYPIEA ASCENT CUTSCENE: WHIRLPOOL / WATERSPOUT & KNOCK UP STREAM LAUNCH!
    // =========================================================================
    GameState run_skypiea_ascent_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
        sky.set_priority(3);
        bn::bg_palette_ptr sky_pal = sky.palette();

        bn::regular_bg_ptr sea = bn::regular_bg_items::bg_sailing_sea.create_bg(0, 0);
        sea.set_priority(2);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
        ui_bg.set_priority(0);

        // Going Merry rising out of the swirling sea current
        bn::sprite_ptr merry = bn::sprite_items::going_merry.create_sprite(0, 26, 0);
        merry.set_bg_priority(1);
        merry.set_z_order(-40);

        // Swirling vortex / waterspout rings & spray bursts around the ship
        bn::sprite_ptr vortex_outer = bn::sprite_items::ui_fx.create_sprite(0, 34, UI_SHOCK_RING);
        vortex_outer.set_bg_priority(1);
        vortex_outer.set_z_order(-25);

        bn::sprite_ptr vortex_inner = bn::sprite_items::ui_fx.create_sprite(0, 34, UI_PARRY_RING);
        vortex_inner.set_bg_priority(1);
        vortex_inner.set_z_order(-26);

        bn::vector<bn::sprite_ptr, 4> spray;
        for(int i = 0; i < 4; ++i)
        {
            bn::sprite_ptr sp = bn::sprite_items::ui_fx.create_sprite(-36 + i * 24, 32, UI_WAVE_CREST);
            sp.set_bg_priority(1);
            sp.set_z_order(-30);
            spray.push_back(sp);
        }

        bn::vector<bn::sprite_ptr, 4> clouds;
        for(int i = 0; i < 4; ++i)
        {
            bn::sprite_ptr cl = bn::sprite_items::ui_fx.create_sprite(-68 + i * 45, -76, UI_DUST_LG);
            cl.set_bg_priority(1);
            cl.set_z_order(-110);
            cl.set_scale(bn::fixed(2.0), bn::fixed(1.7));
            cl.set_visible(false);
            clouds.push_back(cl);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_cutscene_hud = [&](const char* top, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top, hud);
            text_gen.generate(0, 68, bot, hud);
        };

        set_cutscene_hud("WHIRLPOOL & KNOCK UP STREAM!", "HOLD ON!! TO SKYPIEA!");
        fade_in(8);

        // Phase 1: Swirling whirlpool / waterspout pull (72 frames)
        for(int t = 0; t < 72; ++t)
        {
            bn::core::update();
            if(debug_skip_pressed()) break;

            if((t % 5) == 0) animate_sea_ocean_palette(sky_pal, t / 5);
            sea.set_position(((t & 1) ? 2 : -2), bn::fixed(t) * bn::fixed(0.35));
            sky.set_x(-bn::fixed(t) * bn::fixed(1.4));

            // Spin the whirlpool rings around Going Merry
            bn::fixed r_outer = bn::fixed(0.9) + bn::fixed((t % 18)) * bn::fixed(0.06);
            bn::fixed r_inner = bn::fixed(1.45) - bn::fixed((t % 18)) * bn::fixed(0.04);
            vortex_outer.set_scale(r_outer, bn::fixed(0.55));
            set_tilt(vortex_outer, t * 14);
            vortex_inner.set_scale(r_inner, bn::fixed(0.45));
            set_tilt(vortex_inner, -t * 18);

            // Merry tilts and rises into the waterspout
            merry.set_position(bn::fixed(t) * bn::fixed(0.18), bn::fixed(26) - bn::fixed(t) * bn::fixed(0.45));
            set_tilt(merry, bn::fixed(6) * bn::fixed(lut_sin((t * 8) & 255)) / 128);

            for(int i = 0; i < 4; ++i)
            {
                int ang = (t * 7 + i * 64) & 255;
                bn::fixed sx = bn::fixed(lut_sin(ang)) * bn::fixed(0.16);
                bn::fixed sy = bn::fixed(30) - bn::fixed(t) * bn::fixed(0.35) + bn::fixed(lut_cos(ang)) * bn::fixed(0.04);
                spray[i].set_position(sx, sy);
            }
        }

        // Phase 2: High-speed Knock Up Stream rocket ascent through clouds (84 frames)
        set_cutscene_hud("BLASTING UP TO THE SKY SEA!", "BREAKING THROUGH THE CLOUDS!");
        vortex_outer.set_visible(false);
        vortex_inner.set_visible(false);

        for(int t = 0; t < 84; ++t)
        {
            bn::core::update();
            if(debug_skip_pressed()) break;

            int shx = (t & 1) ? 3 : -3;
            sea.set_position(shx, bn::fixed(24) + bn::fixed(t) * bn::fixed(4.2));
            sky.set_position(shx, -bn::fixed(t) * bn::fixed(1.2));

            // Merry rockets upward & forward into the sky
            bn::fixed my = bn::fixed(-2) - bn::fixed(t) * bn::fixed(0.95);
            if(my < bn::fixed(-56)) my = bn::fixed(-56);
            merry.set_position(bn::fixed(t) * bn::fixed(0.35), my);
            set_tilt(merry, bn::fixed(-10));
            bn::fixed msc = bn::fixed(1.0) + bn::fixed(t) * bn::fixed(0.004);
            merry.set_scale(msc, msc);

            for(int i = 0; i < 4; ++i)
            {
                spray[i].set_position(merry.x() + bn::fixed(-18 + i * 12), merry.y() + bn::fixed(18 + ((t + i * 5) % 14)));
            }

            if(t >= 18)
            {
                for(int i = 0; i < 4; ++i)
                {
                    clouds[i].set_visible(true);
                    int cy_off = -84 + (((t - 18) * 4 + i * 38) % 176);
                    clouds[i].set_position(bn::fixed(-66 + i * 44) + ((t & 2) ? 3 : -3), cy_off);
                }
            }
        }

        // Phase 3: Bright White-White Sea flash transition into Skypiea
        bn::bg_palettes::set_fade_color(bn::colors::white);
        bn::sprite_palettes::set_fade_color(bn::colors::white);
        for(int i = 1; i <= 8; ++i)
        {
            bn::fixed alpha = bn::fixed(i) / 8;
            bn::bg_palettes::set_fade_intensity(alpha);
            bn::sprite_palettes::set_fade_intensity(alpha);
            bn::core::update();
        }
        bn::bg_palettes::set_fade_intensity(0);
        bn::sprite_palettes::set_fade_intensity(0);
        bn::bg_palettes::set_fade_color(bn::colors::black);
        bn::sprite_palettes::set_fade_color(bn::colors::black);

        }
        prog.log_pose_idx = 15;
        return GameState::SKYPIEA_EXPLORE;
    }

    // =========================================================================
    // ACT 3A: MASSIVE 16384x8192 CANON ONE PIECE 360-DEG TPS OCEAN EXPLORATION!
    // - BG3: 360-deg Sky Panorama | BG2: SEAMLESS CONTINUOUS RED LINE CLIFF WALL
    // - BG1: Ocean Horizon Plane (clips Red Line cleanly at water!) | BG0: HUD
    // - Vast realistic spacing (~750-1200m between islands) in exact canon order!
    // =========================================================================
    GameState run_sabaody_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog);
    GameState run_amazon_lily_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog);
    GameState run_impel_down_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog);
    GameState run_marineford_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog);
    GameState run_fmi_arrival_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog);
    GameState run_fmi_zone_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog, int zone_id);
    GameState run_ph_arrival_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog);
    GameState run_ph_zone_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog, int zone_id);
    GameState run_dr_arrival_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog);
    GameState run_dr_zone_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog, int zone_id);

    void set_zoro_walk(bn::sprite_ptr& zoro, Facing dir, int step_f, bool moving)
    {
        if(!moving)
        {
            zoro.set_item(bn::sprite_items::npc_zoro, 0);
            zoro.set_horizontal_flip(dir == Facing::LEFT);
            return;
        }
        int frame = 4;
        bool flip = false;
        if(dir == Facing::DOWN) frame = 4 + (step_f & 1);
        else if(dir == Facing::UP) frame = (step_f & 1) ? 10 : 8;
        else { frame = 6 + (step_f & 1); flip = (dir == Facing::LEFT); }
        zoro.set_item(bn::sprite_items::npc_zoro, frame);
        zoro.set_horizontal_flip(flip);
    }

    void set_nami_walk(bn::sprite_ptr& nami, Facing dir, int step_f, bool moving)
    {
        if(!moving)
        {
            int idl = (dir == Facing::DOWN) ? 0 : ((dir == Facing::UP) ? 2 : 1);
            nami.set_item(bn::sprite_items::npc_nami, idl);
            nami.set_horizontal_flip(dir == Facing::LEFT);
            return;
        }
        int frame = 3;
        bool flip = false;
        if(dir == Facing::DOWN) frame = 3 + (step_f & 1);
        else if(dir == Facing::UP) frame = 7 + (step_f & 1);
        else { frame = 5 + (step_f & 1); flip = (dir == Facing::LEFT); }
        nami.set_item(bn::sprite_items::npc_nami, frame);
        nami.set_horizontal_flip(flip);
    }

    void set_sanji_walk(bn::sprite_ptr& sanji, Facing dir, int step_f, bool moving)
    {
        if(!moving)
        {
            int idl = (dir == Facing::DOWN) ? 0 : ((dir == Facing::UP) ? 2 : 1);
            sanji.set_item(bn::sprite_items::npc_sanji, idl);
            sanji.set_horizontal_flip(dir == Facing::LEFT);
            return;
        }
        int frame = 3;
        bool flip = false;
        if(dir == Facing::DOWN) frame = 3 + (step_f & 1);
        else if(dir == Facing::UP) frame = 7 + (step_f & 1);
        else { frame = 5 + (step_f & 1); flip = (dir == Facing::LEFT); }
        sanji.set_item(bn::sprite_items::npc_sanji, frame);
        sanji.set_horizontal_flip(flip);
    }

    void set_usopp_walk(bn::sprite_ptr& usopp, Facing dir, int step_f, bool moving)
    {
        if(!moving)
        {
            int idl = (dir == Facing::DOWN) ? 0 : ((dir == Facing::UP) ? 2 : 1);
            usopp.set_item(bn::sprite_items::npc_usopp, idl);
            usopp.set_horizontal_flip(dir == Facing::LEFT);
            return;
        }
        int frame = 3;
        bool flip = false;
        if(dir == Facing::DOWN) frame = 3 + (step_f & 1);
        else if(dir == Facing::UP) frame = 7 + (step_f & 1);
        else { frame = 5 + (step_f & 1); flip = (dir == Facing::LEFT); }
        usopp.set_item(bn::sprite_items::npc_usopp, frame);
        usopp.set_horizontal_flip(flip);
    }

    template <typename CollMap>
    void place_crew_safe_1536(const CollMap& coll, bn::fixed lx, bn::fixed ly,
                              bn::fixed& x, bn::fixed& y, int slot)
    {
        static constexpr int OFF_X[5] = {-24, 24, -22, 22, 0};
        static constexpr int OFF_Y[5] = {-12, -10, 18, 18, 26};
        int ox = OFF_X[slot % 5];
        int oy = OFF_Y[slot % 5];
        if(map_box_walkable_1536(coll, (lx + ox).integer(), (ly + oy + 10).integer(), 5, 4))
        {
            x = lx + ox; y = ly + oy; return;
        }
        static constexpr int FALL_X[8] = {18, -18, 0, 0, 14, -14, 14, -14};
        static constexpr int FALL_Y[8] = {0, 0, 18, -18, 14, 14, -14, -14};
        for(int i = 0; i < 8; ++i)
        {
            int idx = (i + slot) & 7;
            if(map_box_walkable_1536(coll, (lx + FALL_X[idx]).integer(), (ly + FALL_Y[idx] + 10).integer(), 5, 4))
            {
                x = lx + FALL_X[idx]; y = ly + FALL_Y[idx]; return;
            }
        }
        x = lx; y = ly;
    }

    template <typename CollMap>
    void update_crew_ai_1536(const CollMap& coll, int slot, int active_char,
                             bn::sprite_ptr& spr, bn::sprite_ptr& sh,
                             bn::fixed& x, bn::fixed& y,
                             bn::fixed lead_x, bn::fixed lead_y,
                             const bn::fixed* all_x, const bn::fixed* all_y,
                             const bool* all_act, int tick)
    {
        // Independent personal flank + organic wandering around leader (NO single-file conga line!)
        static constexpr int FLANK_X[5] = {-28, 28, -26, 28, 0};
        static constexpr int FLANK_Y[5] = {-14, -12, 20, 20, 30};
        int phase = ((tick >> 2) + slot * 53) & 255;
        int wx_off = (lut_sin(phase) * 14) >> 8;
        int wy_off = (lut_cos((phase + slot * 31) & 255) * 10) >> 8;
        bn::fixed tx = lead_x + FLANK_X[slot] + wx_off;
        bn::fixed ty = lead_y + FLANK_Y[slot] + wy_off;

        // Narrow-pier/gangplank safety: if flank target is unwalkable (water/wall), pull inward toward leader!
        if(!map_box_walkable_1536(coll, tx.integer(), (ty + 10).integer(), 5, 4))
        {
            bn::fixed mx = (lead_x + tx) / 2;
            bn::fixed my = (lead_y + ty) / 2;
            if(map_box_walkable_1536(coll, mx.integer(), (my + 10).integer(), 5, 4)) { tx = mx; ty = my; }
            else { tx = lead_x; ty = lead_y; }
        }

        // Soft separation from leader and other crewmates so they spread out like real players
        for(int i = 0; i < 5; ++i)
        {
            if(i == slot || !all_act[i]) continue;
            bn::fixed sdx = x - all_x[i];
            bn::fixed sdy = y - all_y[i];
            bn::fixed min_sep = (i == active_char) ? bn::fixed(18) : bn::fixed(20);
            if(abs_fx(sdx) < min_sep && abs_fx(sdy) < min_sep)
            {
                bn::fixed px_s = tx + ((sdx >= 0) ? bn::fixed(12) : bn::fixed(-12));
                bn::fixed py_s = ty + ((sdy >= 0) ? bn::fixed(10) : bn::fixed(-10));
                if(map_box_walkable_1536(coll, px_s.integer(), (py_s + 10).integer(), 5, 4))
                {
                    tx = px_s; ty = py_s;
                }
            }
        }

        bn::fixed dx = tx - x;
        bn::fixed dy = ty - y;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);

        // Catch-up relocation if separated far behind a large fortress/building
        if(abs_fx(lead_x - x) > 155 || abs_fx(lead_y - y) > 155)
        {
            place_crew_safe_1536(coll, lead_x, lead_y, x, y, slot);
            dx = 0; dy = 0; adx = 0; ady = 0;
        }

        bool moved = false;
        bn::fixed mvx = 0, mvy = 0;
        if(adx > 7 || ady > 7)
        {
            bn::fixed spd = (abs_fx(lead_x - x) > 64 || abs_fx(lead_y - y) > 64) ? bn::fixed(1.75) : bn::fixed(1.35);
            bn::fixed vx = (adx > 4) ? ((dx > 0) ? spd : -spd) : bn::fixed(0);
            bn::fixed vy = (ady > 4) ? ((dy > 0) ? spd : -spd) : bn::fixed(0);

            // Real obstacle avoidance: test direct -> X-slide -> Y-slide -> tangent wrap around houses/walls/pools!
            if(map_box_walkable_1536(coll, (x + vx).integer(), (y + vy + 10).integer(), 5, 4))
            {
                x += vx; y += vy; mvx = vx; mvy = vy; moved = true;
            }
            else if(vx != 0 && map_box_walkable_1536(coll, (x + vx).integer(), (y + 10).integer(), 5, 4))
            {
                x += vx; mvx = vx; moved = true;
            }
            else if(vy != 0 && map_box_walkable_1536(coll, x.integer(), (y + vy + 10).integer(), 5, 4))
            {
                y += vy; mvy = vy; moved = true;
            }
            else
            {
                // Perpendicular tangent steering around obstacle corners
                bn::fixed side = (((tick >> 6) + slot) & 1) ? bn::fixed(1) : bn::fixed(-1);
                bn::fixed tx1 = -vy * side, ty1 = vx * side;
                if(tx1 == 0 && ty1 == 0) { tx1 = spd * side; ty1 = 0; }
                if(map_box_walkable_1536(coll, (x + tx1).integer(), (y + ty1 + 10).integer(), 5, 4))
                {
                    x += tx1; y += ty1; mvx = tx1; mvy = ty1; moved = true;
                }
                else if(map_box_walkable_1536(coll, (x - tx1).integer(), (y - ty1 + 10).integer(), 5, 4))
                {
                    x -= tx1; y -= ty1; mvx = -tx1; mvy = -ty1; moved = true;
                }
            }
        }

        Facing fdir = Facing::DOWN;
        if(moved)
        {
            fdir = (abs_fx(mvy) > abs_fx(mvx))
                ? ((mvy >= 0) ? Facing::DOWN : Facing::UP)
                : ((mvx >= 0) ? Facing::RIGHT : Facing::LEFT);
        }
        else
        {
            bn::fixed ldx = lead_x - x, ldy = lead_y - y;
            fdir = (abs_fx(ldy) > abs_fx(ldx))
                ? ((ldy >= 0) ? Facing::DOWN : Facing::UP)
                : ((ldx >= 0) ? Facing::RIGHT : Facing::LEFT);
        }

        int step_f = (tick / 7) & 3;
        if(slot == 0)
        {
            if(moved) set_luffy_walk(spr, fdir, WALK_SEQ[step_f]);
            else { set_luffy_walk(spr, fdir, 0); apply_breath(spr, tick, 0); }
        }
        else if(slot == 1)
        {
            set_zoro_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 8);
        }
        else if(slot == 2)
        {
            set_nami_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 16);
        }
        else if(slot == 3)
        {
            set_usopp_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 24);
        }
        else
        {
            set_sanji_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 32);
        }

        spr.set_position(x, y);
        spr.set_z_order(-(y.integer() + 14));
        sh.set_position(x, y + 13);
        sh.set_z_order(200);
    }

    template <typename CollMap>
    void place_crew_safe_64(const CollMap& coll, bn::fixed lx, bn::fixed ly,
                            bn::fixed& x, bn::fixed& y, int slot)
    {
        static constexpr int OFF_X[5] = {-16, 16, -14, 14, 0};
        static constexpr int OFF_Y[5] = {-10, -8, 12, 12, 16};
        int ox = OFF_X[slot % 5];
        int oy = OFF_Y[slot % 5];
        if(map_box_walkable(coll, (lx + ox).integer(), (ly + oy + 11).integer(), 5, 3))
        {
            x = lx + ox; y = ly + oy; return;
        }
        static constexpr int FALL_X[8] = {12, -12, 0, 0, 10, -10, 10, -10};
        static constexpr int FALL_Y[8] = {0, 0, 12, -12, 10, 10, -10, -10};
        for(int i = 0; i < 8; ++i)
        {
            int idx = (i + slot) & 7;
            if(map_box_walkable(coll, (lx + FALL_X[idx]).integer(), (ly + FALL_Y[idx] + 11).integer(), 5, 3))
            {
                x = lx + FALL_X[idx]; y = ly + FALL_Y[idx]; return;
            }
        }
        x = lx; y = ly;
    }

    template <typename CollMap>
    void update_crew_ai_64(const CollMap& coll, int slot, int active_char,
                           bn::sprite_ptr& spr, bn::sprite_ptr& sh,
                           bn::fixed& x, bn::fixed& y,
                           bn::fixed lead_x, bn::fixed lead_y,
                           const bn::fixed* all_x, const bn::fixed* all_y,
                           const bool* all_act, int tick)
    {
        static constexpr int FLANK_X[5] = {-20, 20, -18, 18, 0};
        static constexpr int FLANK_Y[5] = {-10, -8, 14, 14, 20};
        int phase = ((tick >> 2) + slot * 53) & 255;
        int wx_off = (lut_sin(phase) * 8) >> 8;
        int wy_off = (lut_cos((phase + slot * 31) & 255) * 6) >> 8;
        bn::fixed tx = lead_x + FLANK_X[slot] + wx_off;
        bn::fixed ty = lead_y + FLANK_Y[slot] + wy_off;

        if(!map_box_walkable(coll, tx.integer(), (ty + 11).integer(), 5, 3))
        {
            bn::fixed mx = (lead_x + tx) / 2;
            bn::fixed my = (lead_y + ty) / 2;
            if(map_box_walkable(coll, mx.integer(), (my + 11).integer(), 5, 3)) { tx = mx; ty = my; }
            else { tx = lead_x; ty = lead_y; }
        }

        for(int i = 0; i < 5; ++i)
        {
            if(i == slot || !all_act[i]) continue;
            bn::fixed sdx = x - all_x[i];
            bn::fixed sdy = y - all_y[i];
            bn::fixed min_sep = (i == active_char) ? bn::fixed(14) : bn::fixed(16);
            if(abs_fx(sdx) < min_sep && abs_fx(sdy) < min_sep)
            {
                bn::fixed px_s = tx + ((sdx >= 0) ? bn::fixed(8) : bn::fixed(-8));
                bn::fixed py_s = ty + ((sdy >= 0) ? bn::fixed(8) : bn::fixed(-8));
                if(map_box_walkable(coll, px_s.integer(), (py_s + 11).integer(), 5, 3))
                {
                    tx = px_s; ty = py_s;
                }
            }
        }

        bn::fixed dx = tx - x;
        bn::fixed dy = ty - y;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);

        if(!map_box_walkable(coll, x.integer(), (y + 11).integer(), 5, 3) ||
           abs_fx(lead_x - x) > 96 || abs_fx(lead_y - y) > 96)
        {
            place_crew_safe_64(coll, lead_x, lead_y, x, y, slot);
            dx = 0; dy = 0; adx = 0; ady = 0;
        }

        bool moved = false;
        bn::fixed mvx = 0, mvy = 0;
        if(adx > 6 || ady > 6)
        {
            bn::fixed spd = (abs_fx(lead_x - x) > 48 || abs_fx(lead_y - y) > 48) ? bn::fixed(1.6) : bn::fixed(1.2);
            bn::fixed vx = (adx > 3) ? ((dx > 0) ? spd : -spd) : bn::fixed(0);
            bn::fixed vy = (ady > 3) ? ((dy > 0) ? spd : -spd) : bn::fixed(0);
            if(map_box_walkable(coll, (x + vx).integer(), (y + vy + 11).integer(), 5, 3))
            {
                x += vx; y += vy; mvx = vx; mvy = vy; moved = true;
            }
            else if(vx != 0 && map_box_walkable(coll, (x + vx).integer(), (y + 11).integer(), 5, 3))
            {
                x += vx; mvx = vx; moved = true;
            }
            else if(vy != 0 && map_box_walkable(coll, x.integer(), (y + vy + 11).integer(), 5, 3))
            {
                y += vy; mvy = vy; moved = true;
            }
            else
            {
                bn::fixed side = (((tick >> 6) + slot) & 1) ? bn::fixed(1) : bn::fixed(-1);
                bn::fixed tx1 = -vy * side, ty1 = vx * side;
                if(tx1 == 0 && ty1 == 0) { tx1 = spd * side; ty1 = 0; }
                if(map_box_walkable(coll, (x + tx1).integer(), (y + ty1 + 11).integer(), 5, 3))
                {
                    x += tx1; y += ty1; mvx = tx1; mvy = ty1; moved = true;
                }
                else if(map_box_walkable(coll, (x - tx1).integer(), (y - ty1 + 11).integer(), 5, 3))
                {
                    x -= tx1; y -= ty1; mvx = -tx1; mvy = -ty1; moved = true;
                }
            }
        }

        Facing fdir = Facing::DOWN;
        if(moved)
        {
            fdir = (abs_fx(mvy) > abs_fx(mvx))
                ? ((mvy >= 0) ? Facing::DOWN : Facing::UP)
                : ((mvx >= 0) ? Facing::RIGHT : Facing::LEFT);
        }
        else
        {
            bn::fixed ldx = lead_x - x, ldy = lead_y - y;
            fdir = (abs_fx(ldy) > abs_fx(ldx))
                ? ((ldy >= 0) ? Facing::DOWN : Facing::UP)
                : ((ldx >= 0) ? Facing::RIGHT : Facing::LEFT);
        }

        int step_f = (tick / 7) & 3;
        if(slot == 0)
        {
            if(moved) set_luffy_walk(spr, fdir, WALK_SEQ[step_f]);
            else { set_luffy_walk(spr, fdir, 0); apply_breath(spr, tick, 0); }
        }
        else if(slot == 1)
        {
            set_zoro_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 8);
        }
        else if(slot == 2)
        {
            set_nami_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 16);
        }
        else if(slot == 3)
        {
            set_usopp_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 24);
        }
        else
        {
            set_sanji_walk(spr, fdir, step_f, moved);
            if(!moved) apply_breath(spr, tick, 32);
        }

        spr.set_position(x, y);
        spr.set_z_order(-(y.integer() + 14));
        sh.set_position(x, y + 13);
        sh.set_z_order(200);
    }

    GameState run_east_blue_sailing(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        if(!prog.sea_pos_init)
        {
            if(prog.spawn_sea_at_shells) set_sea_spawn_near_island(prog, 2, 165, 160);
            else set_sea_spawn_near_island(prog, 0, 165, 160);
        }

        bn::bg_palettes::set_transparent_color(bn::colors::black);

        // 4 Hardware BG Layers (shared 4-bank 4bpp mana_sailing_pal -> tints Sky + Red Line + Ocean together!)
        bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
        sky.set_priority(3);
        bn::bg_palette_ptr sky_pal = sky.palette();

        bn::regular_bg_ptr red_line_bg = bn::regular_bg_items::bg_red_line.create_bg(0, 56);
        red_line_bg.set_priority(2);
        red_line_bg.set_visible(false);

        bn::regular_bg_ptr ocean_bg = bn::regular_bg_items::bg_tps_ocean.create_bg(0, 0);
        ocean_bg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
        ui_bg.set_priority(0);

        // All TPS sprites on bg_priority(1) with strictly FIXED sort layers
        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(0, 28, 0)
            : bn::sprite_items::boat_tps.create_sprite(0, 34, 0);
        boat.set_bg_priority(1);
        boat.set_z_order(-40);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(0, 18, 4);
        luffy.set_bg_priority(1);
        luffy.set_z_order(-45);

        bn::sprite_ptr coby_boat = bn::sprite_items::npc_coby.create_sprite(12, 22, 2);
        coby_boat.set_bg_priority(1);
        coby_boat.set_z_order(-44);
        coby_boat.set_scale(bn::fixed(0.85), bn::fixed(0.85));
        coby_boat.set_visible(prog.coby_rescued && !prog.zoro_joined);

        bn::sprite_ptr zoro_boat = bn::sprite_items::npc_zoro.create_sprite(12, 20, 2);
        zoro_boat.set_bg_priority(1);
        zoro_boat.set_z_order(-44);
        zoro_boat.set_scale(bn::fixed(0.90), bn::fixed(0.90));
        zoro_boat.set_visible(prog.zoro_joined);

        bn::sprite_ptr nami_boat = bn::sprite_items::npc_nami.create_sprite(-14, 21, 2);
        nami_boat.set_bg_priority(1);
        nami_boat.set_z_order(-44);
        nami_boat.set_scale(bn::fixed(0.88), bn::fixed(0.88));
        nami_boat.set_visible(prog.nami_joined);

        bn::sprite_ptr sanji_boat = bn::sprite_items::npc_sanji.create_sprite(20, 22, 2);
        sanji_boat.set_bg_priority(1);
        sanji_boat.set_z_order(-43);
        sanji_boat.set_scale(bn::fixed(0.88), bn::fixed(0.88));
        sanji_boat.set_visible(prog.sanji_joined);

        bn::sprite_ptr stern_wake = bn::sprite_items::ui_fx.create_sprite(0, 56, UI_STERN_WAKE);
        stern_wake.set_bg_priority(1);
        stern_wake.set_z_order(-35);

        // Dual Bow Spray Foam Crests flanking the dinghy when sailing/boosting!
        bn::sprite_ptr bow_spray_l = bn::sprite_items::ui_fx.create_sprite(-14, 46, UI_WAVE_CREST);
        bow_spray_l.set_bg_priority(1);
        bow_spray_l.set_z_order(-36);
        bow_spray_l.set_visible(false);

        bn::sprite_ptr bow_spray_r = bn::sprite_items::ui_fx.create_sprite(14, 46, UI_WAVE_CREST);
        bow_spray_r.set_bg_priority(1);
        bow_spray_r.set_z_order(-36);
        bow_spray_r.set_visible(false);

        // 8 Perspective Ocean Wave Crests sharing 1 fixed sort layer (z=10)
        bn::vector<bn::sprite_ptr, 8> waves;
        const int wave_lanes[8] = {-92, -46, -12, 34, 78, -68, 16, 94};
        for(int i = 0; i < 8; ++i)
        {
            bn::sprite_ptr w = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_WAVE_CREST);
            w.set_bg_priority(1);
            w.set_z_order(10);
            waves.push_back(w);
        }

        // Up to 2 distant/approaching Islands (sorted closest->farthest: z=30, 40)
        bn::vector<bn::sprite_ptr, 2> vis_islands;
        for(int i = 0; i < 2; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::port_landmarks.create_sprite(0, -14, 5);
            s.set_bg_priority(1);
            s.set_z_order(30 + i * 10);
            s.set_visible(false);
            vis_islands.push_back(s);
        }

        // TWO 128x64 Panoramic Anime Sea Silhouette Pairs (z=30 and z=40) so ALL 6 East Blue islands
        // render in full panoramic anime detail even when two islands are in view simultaneously!
        bn::sprite_ptr pano0_l = bn::sprite_items::foosha_sea_l.create_sprite(0, -14, 0);
        pano0_l.set_bg_priority(1);
        pano0_l.set_z_order(30);
        pano0_l.set_visible(false);
        bn::sprite_ptr pano0_r = bn::sprite_items::foosha_sea_r.create_sprite(0, -14, 0);
        pano0_r.set_bg_priority(1);
        pano0_r.set_z_order(30);
        pano0_r.set_visible(false);
        int pano0_loaded = 0;

        bn::sprite_ptr pano1_l = bn::sprite_items::shells_sea_l.create_sprite(0, -14, 0);
        pano1_l.set_bg_priority(1);
        pano1_l.set_z_order(40);
        pano1_l.set_visible(false);
        bn::sprite_ptr pano1_r = bn::sprite_items::shells_sea_r.create_sprite(0, -14, 0);
        pano1_r.set_bg_priority(1);
        pano1_r.set_z_order(40);
        pano1_r.set_visible(false);
        int pano1_loaded = 2;

        auto load_east_blue_pano = [](int idx, bn::sprite_ptr& sl, bn::sprite_ptr& sr, int& loaded_idx) {
            if(idx == loaded_idx) return;
            loaded_idx = idx;
            if(idx == 0)      { sl.set_item(bn::sprite_items::foosha_sea_l, 0);  sr.set_item(bn::sprite_items::foosha_sea_r, 0); }
            else if(idx == 2) { sl.set_item(bn::sprite_items::shells_sea_l, 0);  sr.set_item(bn::sprite_items::shells_sea_r, 0); }
            else if(idx == 3) { sl.set_item(bn::sprite_items::orange_sea_l, 0);  sr.set_item(bn::sprite_items::orange_sea_r, 0); }
            else if(idx == 4) { sl.set_item(bn::sprite_items::syrup_sea_l, 0);   sr.set_item(bn::sprite_items::syrup_sea_r, 0); }
            else if(idx == 5) { sl.set_item(bn::sprite_items::baratie_sea_l, 0); sr.set_item(bn::sprite_items::baratie_sea_r, 0); }
            else if(idx == 6) { sl.set_item(bn::sprite_items::arlong_sea_l, 0);  sr.set_item(bn::sprite_items::arlong_sea_r, 0); }
            else if(idx == 7)  { sl.set_item(bn::sprite_items::loguetown_sea_l, 0); sr.set_item(bn::sprite_items::loguetown_sea_r, 0); }
            else if(idx == 10) { sl.set_item(bn::sprite_items::whisky_sea_l, 0); sr.set_item(bn::sprite_items::whisky_sea_r, 0); }
            else if(idx == 11) { sl.set_item(bn::sprite_items::little_garden_sea_l, 0); sr.set_item(bn::sprite_items::little_garden_sea_r, 0); }
            else if(idx == 12) { sl.set_item(bn::sprite_items::drum_sea_l, 0); sr.set_item(bn::sprite_items::drum_sea_r, 0); }
            else if(idx == 14) { sl.set_item(bn::sprite_items::jaya_sea_l, 0);     sr.set_item(bn::sprite_items::jaya_sea_r, 0); }
            else if(idx == 16) { sl.set_item(bn::sprite_items::water_7_sea_l, 0);  sr.set_item(bn::sprite_items::water_7_sea_r, 0); }
            else if(idx == 17) { sl.set_item(bn::sprite_items::enies_lobby_sea_l, 0); sr.set_item(bn::sprite_items::enies_lobby_sea_r, 0); }
            else if(idx == 18) { sl.set_item(bn::sprite_items::thriller_bark_sea_l, 0); sr.set_item(bn::sprite_items::thriller_bark_sea_r, 0); }
            else if(idx == 19) { sl.set_item(bn::sprite_items::sabaody_sea_l, 0);       sr.set_item(bn::sprite_items::sabaody_sea_r, 0); }
            else if(idx == 20) { sl.set_item(bn::sprite_items::marineford_sea_l, 0);    sr.set_item(bn::sprite_items::marineford_sea_r, 0); }
            else if(idx == 21) { sl.set_item(bn::sprite_items::amazon_lily_sea_l, 0);   sr.set_item(bn::sprite_items::amazon_lily_sea_r, 0); }
            else if(idx == 22) { sl.set_item(bn::sprite_items::impel_down_sea_l, 0);    sr.set_item(bn::sprite_items::impel_down_sea_r, 0); }
            else if(idx == 23) { sl.set_item(bn::sprite_items::fishman_island_sea_l, 0); sr.set_item(bn::sprite_items::fishman_island_sea_r, 0); }
            else               { sl.set_item(bn::sprite_items::alabasta_sea_l, 0); sr.set_item(bn::sprite_items::alabasta_sea_r, 0); }
        };

        // Floating Log Pose Horizon Indicator pointing toward your locked destination!
        bn::sprite_ptr log_marker = bn::sprite_items::ui_fx.create_sprite(0, -36, UI_PIN_GOLD);
        log_marker.set_bg_priority(1);
        log_marker.set_z_order(-120);

        bn::sprite_ptr sea_whirl_outer = bn::sprite_items::ui_fx.create_sprite(0, 12, UI_SHOCK_RING);
        sea_whirl_outer.set_bg_priority(1);
        sea_whirl_outer.set_z_order(15);
        sea_whirl_outer.set_visible(false);

        bn::sprite_ptr sea_whirl_inner = bn::sprite_items::ui_fx.create_sprite(0, 12, UI_PARRY_RING);
        sea_whirl_inner.set_bg_priority(1);
        sea_whirl_inner.set_z_order(14);
        sea_whirl_inner.set_visible(false);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_sea_hud = [&](const char* top, const char* bot) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, top, hud);
            text_gen.generate(0, 68, bot, hud);
        };

        auto apply_region_tint = [&](int reg_id) {
            if(reg_id == 0) sky_pal.set_fade_intensity(0);                                        // Four Blues: Bright Azure
            else if(reg_id == 1) sky_pal.set_fade(bn::color(4, 16, 14), bn::fixed(0.26));         // Calm Belt: Eerie Still Teal
            else if(reg_id == 2) sky_pal.set_fade(bn::color(24, 19, 8), bn::fixed(0.10));         // Paradise: Golden Tropical
            else if(reg_id == 3) sky_pal.set_fade(bn::color(11, 4, 18), bn::fixed(0.36));         // Florian Triangle: Purple Fog
            else sky_pal.set_fade(bn::color(16, 4, 10), bn::fixed(0.24));                         // New World / Wano: Stormy Indigo
        };

        bn::fixed speed = 0;
        bn::fixed turn_vel = 0;
        bn::fixed yaw_fx = prog.sea_yaw;
        bn::fixed boat_sway = 0;
        bn::fixed wave_scroll = 0;
        int last_wave_phase = -1;
        int tick = 0;
        int bump_shake = 0;
        int last_reg_id = -1;
        int last_dock_idx = -2;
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

            // Open the Real Canonical One Piece World Map anytime with SELECT!
            if(bn::keypad::select_pressed())
            {
                fade_out(6);
                return GameState::WORLD_SEA_CHART;
            }

            // 1. Natural 360-Degree Steering Inertia & Vast-Ocean Speed Tuning (Hold [B] for Fast Sail Boost!)
            if(bn::keypad::left_held())
            {
                turn_vel = clamp_fx(turn_vel - bn::fixed(0.24), bn::fixed(-2.2), bn::fixed(2.2));
            }
            else if(bn::keypad::right_held())
            {
                turn_vel = clamp_fx(turn_vel + bn::fixed(0.24), bn::fixed(-2.2), bn::fixed(2.2));
            }
            else
            {
                turn_vel = turn_vel * bn::fixed(0.84);
                if(abs_fx(turn_vel) < bn::fixed(0.05)) turn_vel = 0;
            }

            yaw_fx += turn_vel;
            if(yaw_fx < 0) yaw_fx += 256;
            else if(yaw_fx >= 256) yaw_fx -= 256;
            prog.sea_yaw = yaw_fx.integer() & 255;

            bool in_calm = is_calm_belt(prog.sea_z.integer());
            bool boosting = bn::keypad::b_held();
            bool has_merry = (prog.ship_tier >= 1);
            bn::fixed max_spd = in_calm ? (boosting ? bn::fixed(2.6) : bn::fixed(0.85))
                                        : (has_merry ? (boosting ? bn::fixed(8.2) : bn::fixed(4.4))
                                                     : (boosting ? bn::fixed(6.8) : bn::fixed(3.4)));

            if(bn::keypad::up_held())
            {
                speed = clamp_fx(speed + bn::fixed(0.25), bn::fixed(-1.6), max_spd);
            }
            else if(bn::keypad::down_held())
            {
                speed = clamp_fx(speed - bn::fixed(0.22), bn::fixed(-1.6), max_spd);
            }
            else
            {
                speed = speed * bn::fixed(0.90);
                if(abs_fx(speed) < bn::fixed(0.06)) speed = 0;
            }

            int fwd_x = lut_sin(prog.sea_yaw);
            int fwd_z = -lut_cos(prog.sea_yaw);
            int right_x = lut_cos(prog.sea_yaw);
            int right_z = lut_sin(prog.sea_yaw);

            bn::fixed next_x = prog.sea_x + (speed * fwd_x) / 256;
            bn::fixed next_z = clamp_fx(prog.sea_z + (speed * fwd_z) / 256, bn::fixed(WORLD_Z_MIN), bn::fixed(WORLD_Z_MAX));
            if(next_x < 0) next_x += WORLD_W;
            else if(next_x >= WORLD_W) next_x -= WORLD_W;

            // Physical RED LINE Continent Wall Collision (Center X=8192+-320 & Outer X=0+-320)
            if(is_red_line(next_x.integer()))
            {
                bump_shake = 8;
                speed = bn::fixed(-0.4);
                prog.sea_z = next_z; // Slide cleanly North/South along the Red Line cliff!
            }
            else
            {
                // Smooth Tangential Island Coastline Collision (stops boat at harbor & glides smoothly along coast!)
                constexpr int ISLAND_COLL_R = 92;
                int nx_i = next_x.integer();
                int nz_i = next_z.integer();
                for(int i = 0; i < ISLAND_COUNT; ++i)
                {
                    if(i == 1 && prog.alvida_cleared) continue;
                    int cdx = wrap_dx(WORLD_ISLANDS[i].x, nx_i);
                    int cdz = nz_i - WORLD_ISLANDS[i].z;
                    if(cdx > -104 && cdx < 104 && cdz > -104 && cdz < 104)
                    {
                        int cdist = isqrt_i(cdx * cdx + cdz * cdz);
                        if(cdist < ISLAND_COLL_R)
                        {
                            if(cdist < 2) { cdx = 0; cdz = 1; cdist = 1; }
                            next_x = bn::fixed(wrap_world_x(WORLD_ISLANDS[i].x + (cdx * ISLAND_COLL_R) / cdist));
                            next_z = clamp_fx(
                                bn::fixed(WORLD_ISLANDS[i].z + (cdz * ISLAND_COLL_R) / cdist),
                                bn::fixed(WORLD_Z_MIN), bn::fixed(WORLD_Z_MAX)
                            );
                            // Damp only inward velocity component so coastal steering glides smoothly
                            int inward = -(fwd_x * cdx + fwd_z * cdz) / cdist;
                            if(inward > 96 && speed > bn::fixed(0.45))
                            {
                                speed = bn::fixed(0.35);
                            }
                            break;
                        }
                    }
                }
                prog.sea_x = next_x;
                prog.sea_z = next_z;
            }

            int px_i = prog.sea_x.integer();
            int pz_i = prog.sea_z.integer();

            int cur_reg = get_sea_region_id(px_i, pz_i);
            if(cur_reg != last_reg_id)
            {
                last_reg_id = cur_reg;
                apply_region_tint(cur_reg);
            }

            wave_scroll += (speed > bn::fixed(0.2)) ? speed * bn::fixed(0.65) : bn::fixed(0.22);
            int cur_wave_phase = (wave_scroll / 3).integer();
            if(cur_wave_phase != last_wave_phase)
            {
                last_wave_phase = cur_wave_phase;
                animate_sea_ocean_palette(sky_pal, cur_wave_phase);
            }

            // Smooth lateral boat carving sway across the waves (+-18 px!)
            bn::fixed sway_target = clamp_fx(turn_vel * bn::fixed(8.2), bn::fixed(-18), bn::fixed(18));
            boat_sway += (sway_target - boat_sway) / 5;

            // 2. Smooth 360-Deg Sky Panorama + Rolling Ocean Scroll (X & Y!) + Red Line Cliff Wall (BG2!)
            bn::fixed shake_ox = (bump_shake > 0) ? ((bump_shake & 1) ? 3 : -3) : 0;
            if(bump_shake > 0) --bump_shake;
            sky.set_x(-yaw_fx + shake_ox);
            int ocean_y_roll = (wave_scroll * bn::fixed(0.75)).integer() & 7;
            ocean_bg.set_position(-(yaw_fx * 2) - (boat_sway / 2) + shake_ox, bn::fixed(ocean_y_roll));

            // Compute distance to nearest Red Line cliff face (edge is 320m from meridian center)
            int rl_center_dx = nearest_red_line_dx(px_i);
            int rl_abs_center = (rl_center_dx < 0) ? -rl_center_dx : rl_center_dx;
            int rl_edge_dist = max_i(0, rl_abs_center - 320);
            int facing_wall = (rl_center_dx > 0) ? fwd_x : -fwd_x; // >0 means looking toward the Red Line!

            if(rl_edge_dist < 1050 && facing_wall > 28)
            {
                int ray_dist = (rl_edge_dist * 256) / facing_wall;
                if(ray_dist < 1150)
                {
                    // Smoothly rise from behind the water horizon (+56) up to towering cliff (-14)!
                    bn::fixed rise_t = clamp_fx(bn::fixed(1150 - ray_dist) / 1080, bn::fixed(0), bn::fixed(1));
                    bn::fixed rl_y = bn::fixed(56) - rise_t * 70;
                    red_line_bg.set_visible(true);
                    red_line_bg.set_position(bn::fixed(-(prog.sea_yaw * 2)) + shake_ox, rl_y);
                }
                else
                {
                    red_line_bg.set_visible(false);
                }
            }
            else
            {
                red_line_bg.set_visible(false);
            }

            // 3. Natural TPS Boat Carving Sway (+-18px) + Realistic Going Merry Multi-Angle Banking!
            int bob = (tick / 12) % 2;
            bn::fixed bank_angle = clamp_fx(-turn_vel * bn::fixed(5.5), bn::fixed(-12), bn::fixed(12));
            if(has_merry)
            {
                // Going Merry Caravel: Pure Rear Stern (f0) straight, Banked Quarter View (f1) when turning!
                if(turn_vel > bn::fixed(0.55)) { boat.set_item(bn::sprite_items::going_merry, 1); boat.set_horizontal_flip(false); }
                else if(turn_vel < bn::fixed(-0.55)) { boat.set_item(bn::sprite_items::going_merry, 1); boat.set_horizontal_flip(true); }
                else { boat.set_item(bn::sprite_items::going_merry, 0); boat.set_horizontal_flip(false); }
                boat.set_position(boat_sway, 26 + bob);
                set_tilt(boat, bank_angle * bn::fixed(0.6));
                boat.set_scale(bn::fixed(1.04) + (abs_fx(speed) / 55), bn::fixed(1.02) - (bob ? bn::fixed(0.03) : bn::fixed(0)));
                // Full Straw Hat crew rides aboard the Going Merry deck!
                luffy.set_visible(false);
                coby_boat.set_visible(false);
                zoro_boat.set_visible(false);
                nami_boat.set_visible(false);
                sanji_boat.set_visible(false);
            }
            else
            {
                boat.set_position(boat_sway, 34 + bob);
                set_tilt(boat, bank_angle);
                boat.set_scale(bn::fixed(1.0) + (abs_fx(speed) / 60), bn::fixed(1.0) - (bob ? bn::fixed(0.03) : bn::fixed(0)));

                bool has_mate = prog.coby_rescued || prog.zoro_joined;
                luffy.set_visible(true);
                luffy.set_position(boat_sway + turn_vel * bn::fixed(1.8) - (has_mate ? 4 : 0), 18 + bob);
                set_tilt(luffy, bank_angle * bn::fixed(0.65));
                apply_breath(luffy, tick, 0);
                if(prog.zoro_joined)
                {
                    coby_boat.set_visible(false);
                    zoro_boat.set_visible(true);
                    zoro_boat.set_position(boat_sway + turn_vel * bn::fixed(1.8) + 10, 19 + bob);
                    set_tilt(zoro_boat, bank_angle * bn::fixed(0.65));
                }
                else if(prog.coby_rescued)
                {
                    zoro_boat.set_visible(false);
                    coby_boat.set_visible(true);
                    coby_boat.set_position(boat_sway + turn_vel * bn::fixed(1.8) + 10, 21 + bob);
                    set_tilt(coby_boat, bank_angle * bn::fixed(0.65));
                }
                if(prog.nami_joined)
                {
                    nami_boat.set_visible(true);
                    nami_boat.set_position(boat_sway + turn_vel * bn::fixed(1.8) - 14, 21 + bob);
                    set_tilt(nami_boat, bank_angle * bn::fixed(0.65));
                }
                if(prog.sanji_joined)
                {
                    sanji_boat.set_visible(true);
                    sanji_boat.set_position(boat_sway + turn_vel * bn::fixed(1.8) + 20, 22 + bob);
                    set_tilt(sanji_boat, bank_angle * bn::fixed(0.65));
                }
            }

            bool moving_fast = (speed > bn::fixed(0.35));
            stern_wake.set_visible(speed > bn::fixed(0.25));
            stern_wake.set_position(boat_sway - turn_vel * bn::fixed(2.5), 54 + (tick % 3));
            stern_wake.set_scale(bn::fixed(1.15) + ((tick / 4) % 2) * bn::fixed(0.25), bn::fixed(1.0));

            bow_spray_l.set_visible(moving_fast);
            bow_spray_r.set_visible(moving_fast);
            if(moving_fast)
            {
                int sp_bob = (tick / 5) % 2;
                bn::fixed sp_sc = boosting ? bn::fixed(0.95) : bn::fixed(0.70);
                bow_spray_l.set_position(boat_sway - 13 - sp_bob * 2, 47 + sp_bob);
                bow_spray_l.set_scale(sp_sc, sp_sc);
                bow_spray_r.set_position(boat_sway + 13 + sp_bob * 2, 47 + sp_bob);
                bow_spray_r.set_scale(sp_sc, sp_sc);
            }

            for(int i = 0; i < 8; ++i)
            {
                int raw_p = ((wave_scroll * 2).integer() + i * 13) % 100;
                if(raw_p < 0) raw_p += 100;
                bn::fixed d = bn::fixed(raw_p) / 100;
                bn::fixed d2 = d * d;
                bn::fixed wy = bn::fixed(4) + d2 * 52;
                bn::fixed wx = bn::fixed(wave_lanes[i]) * (bn::fixed(0.35) + d * bn::fixed(0.95)) - turn_vel * 4;
                bn::fixed sc = bn::fixed(0.35) + d * bn::fixed(0.95);
                waves[i].set_position(clamp_fx(wx, bn::fixed(-118), bn::fixed(118)), wy);
                waves[i].set_scale(sc, bn::fixed(0.55) + d * bn::fixed(0.5));
            }

            // 4. Project Approaching Islands in Vast-World Perspective (horizon range 820m -> no clumping!)
            int near_idx[2] = {-1, -1};
            int near_depth[2] = {9999, 9999};
            int near_sx[2] = {0, 0};

            int dock_idx = -1;
            int dock_dist = 9999;

            for(int i = 0; i < ISLAND_COUNT; ++i)
            {
                if(i == 1 && prog.alvida_cleared) continue;
                int dx = wrap_dx(px_i, WORLD_ISLANDS[i].x);
                int dz = WORLD_ISLANDS[i].z - pz_i;
                if((dx > 880 || dx < -880 || dz > 880 || dz < -880) && WORLD_ISLANDS[i].town_id != 31) continue;

                int dist = isqrt_i(dx * dx + dz * dz);
                int depth = (dx * fwd_x + dz * fwd_z) >> 8;
                int lat = (dx * right_x + dz * right_z) >> 8;
                int abs_lat = (lat < 0) ? -lat : lat;

                // Trigger A:DOCK ONLY when the island is ahead in your forward visual cone!
                if(dist < 150 && depth > 40 && abs_lat <= depth + 36 && dist < dock_dist)
                {
                    dock_dist = dist;
                    dock_idx = i;
                }

                if(depth <= 24 || depth >= 820) continue;

                int sx = (lat * 140) / (depth + 36);
                if(sx < -144 || sx > 144) continue;

                for(int slot = 0; slot < 2; ++slot)
                {
                    if(depth < near_depth[slot])
                    {
                        if(slot == 0)
                        {
                            near_idx[1] = near_idx[0];
                            near_depth[1] = near_depth[0];
                            near_sx[1] = near_sx[0];
                        }
                        near_idx[slot] = i;
                        near_depth[slot] = depth;
                        near_sx[slot] = sx;
                        break;
                    }
                }
            }

            pano0_l.set_visible(false);
            pano0_r.set_visible(false);
            pano1_l.set_visible(false);
            pano1_r.set_visible(false);
            sea_whirl_outer.set_visible(false);
            sea_whirl_inner.set_visible(false);
            for(int slot = 0; slot < 2; ++slot)
            {
                if(near_idx[slot] >= 0)
                {
                    int idx = near_idx[slot];
                    int depth = near_depth[slot];
                    bn::fixed t = clamp_fx(bn::fixed(820 - depth) / 740, bn::fixed(0), bn::fixed(1));
                    bn::fixed t2 = t * t;
                    bn::fixed sc = bn::fixed(0.30) + t2 * bn::fixed(0.95);
                    // Anchor waterline (sprite center + 29px) FLUSH on water horizon (+2) -> foreground (+20)!
                    bn::fixed y_base = bn::fixed(2) + t2 * 18;
                    bn::fixed sy = y_base - bn::fixed(29) * sc;

                    if(WORLD_ISLANDS[idx].town_id == 16)
                    {
                        vis_islands[slot].set_visible(false);
                        sea_whirl_outer.set_visible(true);
                        sea_whirl_outer.set_position(near_sx[slot], y_base + 2);
                        sea_whirl_outer.set_scale(sc * bn::fixed(1.6), sc * bn::fixed(0.65));
                        set_tilt(sea_whirl_outer, tick * 12);

                        sea_whirl_inner.set_visible(true);
                        sea_whirl_inner.set_position(near_sx[slot], y_base + 2);
                        sea_whirl_inner.set_scale(sc * bn::fixed(1.05), sc * bn::fixed(0.45));
                        set_tilt(sea_whirl_inner, -tick * 16);
                        continue;
                    }

                    bool is_east_blue_pano = (idx == 0) || (idx >= 2 && idx <= 7) || (idx >= 10 && idx <= 23);
                    if(is_east_blue_pano)
                    {
                        vis_islands[slot].set_visible(false);
                        // 31.0 * sc overlaps the center seam by 1px so GBA affine scaling never shows a vertical gap!
                        bn::fixed half_w = bn::fixed(31.0) * sc;
                        if(slot == 0)
                        {
                            load_east_blue_pano(idx, pano0_l, pano0_r, pano0_loaded);
                            pano0_l.set_visible(true);
                            pano0_l.set_position(bn::fixed(near_sx[slot]) - half_w, sy);
                            pano0_l.set_scale(sc, sc);
                            pano0_r.set_visible(true);
                            pano0_r.set_position(bn::fixed(near_sx[slot]) + half_w, sy);
                            pano0_r.set_scale(sc, sc);
                        }
                        else
                        {
                            load_east_blue_pano(idx, pano1_l, pano1_r, pano1_loaded);
                            pano1_l.set_visible(true);
                            pano1_l.set_position(bn::fixed(near_sx[slot]) - half_w, sy);
                            pano1_l.set_scale(sc, sc);
                            pano1_r.set_visible(true);
                            pano1_r.set_position(bn::fixed(near_sx[slot]) + half_w, sy);
                            pano1_r.set_scale(sc, sc);
                        }
                    }
                    else if(idx == 1)
                    {
                        vis_islands[slot].set_visible(true);
                        vis_islands[slot].set_item(bn::sprite_items::alvida_ship, (tick / 14) & 3);
                        vis_islands[slot].set_position(near_sx[slot], sy);
                        vis_islands[slot].set_scale(sc, sc);
                    }
                    else
                    {
                        vis_islands[slot].set_visible(true);
                        vis_islands[slot].set_item(bn::sprite_items::port_landmarks, WORLD_ISLANDS[idx].landmark_frame);
                        vis_islands[slot].set_position(near_sx[slot], sy);
                        vis_islands[slot].set_scale(sc, sc);
                    }
                }
                else
                {
                    vis_islands[slot].set_visible(false);
                }
            }

            // 5. Log Pose Horizon Compass Indicator pointing toward your locked target island!
            if(prog.alvida_cleared && prog.log_pose_idx == 1) prog.log_pose_idx = 2;
            int lp_idx = clamp_fx(bn::fixed(prog.log_pose_idx), bn::fixed(0), bn::fixed(ISLAND_COUNT - 1)).integer();
            int lp_dx = wrap_dx(px_i, WORLD_ISLANDS[lp_idx].x);
            int lp_dz = WORLD_ISLANDS[lp_idx].z - pz_i;
            int lp_dist = isqrt_i(lp_dx * lp_dx + lp_dz * lp_dz);
            int lp_depth = (lp_dx * fwd_x + lp_dz * fwd_z) >> 8;
            int lp_lat = (lp_dx * right_x + lp_dz * right_z) >> 8;
            int lp_sx = 0;
            if(lp_depth > 20)
            {
                lp_sx = (lp_lat * 140) / (lp_depth + 36);
                if(lp_sx < -104) lp_sx = -104;
                if(lp_sx > 104) lp_sx = 104;
            }
            else
            {
                lp_sx = (lp_lat >= 0) ? 104 : -104;
            }
            log_marker.set_position(lp_sx, -38 + ((tick / 12) % 2));

            // 6. Dock into Isometric Town / Cross Red Line Passages / Inspect Charted Island on [A]!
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
                else if(isl.town_id == 3)
                {
                    set_sea_hud("DOCKING AT ORANGE TOWN!", "Buggy Pirates Harbor...");
                    wait_frames(22);
                    fade_out();
                    return GameState::ORANGE_TOWN_EXPLORE;
                }
                else if(isl.town_id == 4)
                {
                    set_sea_hud("DOCKING AT SYRUP VILLAGE!", "Gecko Islands South Cove...");
                    wait_frames(22);
                    fade_out();
                    return GameState::SYRUP_VILLAGE_EXPLORE;
                }
                else if(isl.town_id == 5)
                {
                    set_sea_hud("DOCKING AT BARATIE!", "Sea-Going Restaurant Ship...");
                    wait_frames(22);
                    fade_out();
                    return GameState::BARATIE_EXPLORE;
                }
                else if(isl.town_id == 6)
                {
                    set_sea_hud("DOCKING AT ARLONG PARK!", "Cocoyashi Village Harbor...");
                    wait_frames(22);
                    fade_out();
                    return GameState::ARLONG_PARK_EXPLORE;
                }
                else if(isl.town_id == 7)
                {
                    set_sea_hud("DOCKING AT LOGUETOWN!", "Town of Beginning & End...");
                    wait_frames(22);
                    fade_out();
                    return GameState::LOGUETOWN_EXPLORE;
                }
                else if(isl.town_id == 8)
                {
                    set_sea_hud("BOARDING MISS LOVE DUCK!", "Alvida Pirates' Ship...");
                    wait_frames(22);
                    fade_out();
                    return GameState::ALVIDA_SHIP_ARC;
                }
                else if(isl.town_id == 9)
                {
                    set_sea_hud("DOCKING AT WHISKY PEAK!", "Cactus Island Harbor...");
                    wait_frames(22);
                    fade_out();
                    return GameState::WHISKY_PEAK_EXPLORE;
                }
                else if(isl.town_id == 12)
                {
                    set_sea_hud("LANDING AT LITTLE GARDEN!", "Prehistoric Giants Isle...");
                    wait_frames(22);
                    fade_out();
                    return GameState::LITTLE_GARDEN_EXPLORE;
                }
                else if(isl.town_id == 13)
                {
                    set_sea_hud("DOCKING AT DRUM ISLAND!", "Snowy Kingdom of Doctors...");
                    wait_frames(22);
                    fade_out();
                    return GameState::DRUM_ISLAND_EXPLORE;
                }
                else if(isl.town_id == 14)
                {
                    set_sea_hud("DOCKING AT ALABASTA!", "Nanohana Desert Kingdom...");
                    wait_frames(22);
                    fade_out();
                    return GameState::ALABASTA_EXPLORE;
                }
                else if(isl.town_id == 15)
                {
                    set_sea_spawn_near_island(prog, 14, 155, 160);
                    set_sea_hud("DOCKING AT JAYA!", "Mock Town & South Grave...");
                    wait_frames(22);
                    fade_out();
                    return GameState::JAYA_EXPLORE;
                }
                else if(isl.town_id == 16)
                {
                    set_sea_hud("WHIRLPOOL & KNOCK UP STREAM!", "Ascending toward Skypiea...");
                    wait_frames(18);
                    fade_out(8);
                    return GameState::SKYPIEA_ASCENT_CUTSCENE;
                }
                else if(isl.town_id == 17)
                {
                    set_sea_hud("DOCKING AT WATER 7!", "Stepped City of Water...");
                    wait_frames(22);
                    fade_out();
                    return GameState::WATER_7_EXPLORE;
                }
                else if(isl.town_id == 18)
                {
                    set_sea_hud("DOCKING AT ENIES LOBBY!", "The Judicial Island...");
                    wait_frames(22);
                    fade_out();
                    return GameState::ENIES_LOBBY_EXPLORE;
                }
                else if(isl.town_id == 20)
                {
                    set_sea_hud("DOCKING AT SABAODY!", "Grove Exploration Area...");
                    wait_frames(22);
                    fade_out();
                    return GameState::SABAODY_EXPLORE;
                }
                else if(isl.town_id == 21)
                {
                    set_sea_hud("DOCKING AT AMAZON LILY!", "Calm Belt Kuja Isle...");
                    wait_frames(22);
                    fade_out();
                    return GameState::AMAZON_LILY_EXPLORE;
                }
                else if(isl.town_id == 22)
                {
                    set_sea_hud("DOCKING AT IMPEL DOWN!", "Calm Belt Great Prison...");
                    wait_frames(22);
                    fade_out();
                    return GameState::IMPEL_DOWN_EXPLORE;
                }
                else if(isl.town_id == 23)
                {
                    set_sea_hud("DOCKING AT MARINEFORD!", "Marine Headquarters Bay...");
                    wait_frames(22);
                    fade_out();
                    return GameState::MARINEFORD_EXPLORE;
                }
                else if(isl.town_id == 24)
                {
                    set_sea_hud("DOCKING AT FISH-MAN IS.!", "Entering Ryugu Kingdom...");
                    wait_frames(22);
                    prog.fmi_entry_slot = 0;
                    prog.fmi_palace_return_zone = 1;
                    fade_out();
                    return GameState::FMI_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 25)
                {
                    set_sea_hud("DOCKING AT PUNK HAZARD!", "Half Fire, Half Ice Isle...");
                    wait_frames(22);
                    prog.ph_entry_slot = 0;
                    prog.ph_g5_return_zone = 3;
                    fade_out();
                    return GameState::PH_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 26)
                {
                    set_sea_hud("DOCKING AT DRESSROSA!", "Kingdom of Passion & Toys...");
                    wait_frames(22);
                    prog.dr_entry_slot = 0;
                    fade_out();
                    return GameState::DR_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 27)
                {
                    set_sea_hud("DOCKING AT ZOU!", "Mokomo Dukedom on Zunesha...");
                    wait_frames(22);
                    prog.nw_entry_slot = 0;
                    fade_out();
                    return GameState::ZOU_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 28)
                {
                    set_sea_hud("DOCKING AT WHOLE CAKE!", "Totto Land - Big Mom's Territory...");
                    wait_frames(22);
                    prog.nw_entry_slot = 0;
                    fade_out();
                    return GameState::WCI_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 29)
                {
                    set_sea_hud("DOCKING AT WANO COUNTRY!", "Land of Samurai & Onigashima...");
                    wait_frames(22);
                    prog.nw_entry_slot = 0;
                    fade_out();
                    return GameState::WANO_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 30)
                {
                    set_sea_hud("DOCKING AT EGGHEAD!", "Future Island Harbor...");
                    wait_frames(22);
                    prog.nw_entry_slot = 0;
                    fade_out();
                    return GameState::EGGHEAD_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 31)
                {
                    set_sea_hud("DOCKING AT ELBAF!", "Warland of Giants...");
                    wait_frames(22);
                    prog.nw_entry_slot = 0;
                    const bn::regular_bg_item* elbaf_bg = &bn::regular_bg_items::bg_elbaf_512;
                    fade_out();
                    return GameState::ELBAF_ARRIVAL_CUTSCENE;
                }
                else if(isl.town_id == 19)
                {
                    set_sea_hud("DOCKING AT THRILLER BARK!", "Florian Triangle Ghost Ship...");
                    wait_frames(22);
                    fade_out();
                    return GameState::THRILLER_BARK_EXPLORE;
                }
                else if(isl.town_id == 10) // Reverse Mountain (East Blue <-> Paradise Twin Cape!)
                {
                    bool to_paradise = (prog.sea_z < -800);
                    if(to_paradise)
                    {
                        set_sea_hud("REVERSE MOUNTAIN STORM!", "Heading for the Grand Line!");
                        wait_frames(28);
                        fade_out(8);
                        return GameState::REVERSE_MOUNTAIN_ARC;
                    }
                    set_sea_hud("REVERSE MOUNTAIN CANAL!", "Returning to EAST BLUE!");
                    wait_frames(38);
                    fade_out(8);
                    if(false)
                    {
                        set_sea_spawn_near_island(prog, 9, 130, 64);
                    }
                    else
                    {
                        set_sea_spawn_near_island(prog, 8, -165, 48); // East Blue side!
                        prog.log_pose_idx = 2;
                    }
                    speed = 0;
                    turn_vel = 0;
                    boat_sway = 0;
                    yaw_fx = prog.sea_yaw;
                    fade_in(8);
                    continue;
                }
                else if(isl.town_id == 11) // Sabaody (Paradise) <-> Fish-Man Port (New World)!
                {
                    bool to_nw = (prog.sea_x >= 8192);
                    set_sea_hud("FISH-MAN UNDERSEA DIVE!", to_nw ? "Entering NEW WORLD!" : "Returning to PARADISE!");
                    wait_frames(38);
                    fade_out(8);
                    if(to_nw)
                    {
                        set_sea_spawn_near_island(prog, 23, 130, 64); // Fish-Man Port (index 23) facing East toward WANO!
                        prog.log_pose_idx = 28; // Lock Log Pose to WANO COUNTRY (index 28)!
                    }
                    else
                    {
                        set_sea_spawn_near_island(prog, 19, 130, 192); // Sabaody side (index 19)!
                        prog.log_pose_idx = 19;
                    }
                    speed = 0;
                    turn_vel = 0;
                    boat_sway = 0;
                    yaw_fx = prog.sea_yaw;
                    fade_in(8);
                    continue;
                }
                else
                {
                    char top_m[48];
                    int p = append_str(top_m, 0, isl.name);
                    append_str(top_m, p, " (CHARTED)");
                    set_sea_hud(top_m, isl.arc);
                    msg_timer = 95;
                }
            }

            // 7. Refresh Live Compass, Region & Target Distance HUD immediately on dock change or every 12 frames
            if(msg_timer == 0 && ((tick % 12) == 0 || dock_idx != last_dock_idx))
            {
                last_dock_idx = dock_idx;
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
                else if(rl_edge_dist < 180)
                {
                    append_str(bot_l, 0, "RED LINE! Sail to Canal");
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
    // ACT 3B: REAL CANONICAL ONE PIECE WORLD MAP (Opened via SELECT at Sea!)
    // - Exact Official Layout: North Blue (TL), East Blue (TR), West Blue (BL), South Blue (BR),
    //   Center Red Line + Reverse Mtn X, Paradise (Mid-Right), New World + WANO (Mid-Left)!
    // - L/R: Cycle all 32 Islands in Story Order | UP/DOWN: Jump Seas (UP from Foosha = WANO!)
    // - A: Lock Log Pose | R: Fast-Sail straight to Selected Island | B/SEL: Back to Boat!
    // =========================================================================
    GameState run_sabaody_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        constexpr int sabaody_spawn_wx = 576;
        constexpr int sabaody_spawn_wy = 0;
        constexpr int sabaody_cam_min_x = -640;
        constexpr int sabaody_cam_max_x = 640;
        constexpr int sabaody_cam_min_y = -640;
        constexpr int sabaody_cam_max_y = 640;

        bn::fixed lx = bn::fixed(sabaody_spawn_wx);
        bn::fixed ly = bn::fixed(sabaody_spawn_wy);
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_SABAODY_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_SABAODY_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_SABAODY_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_SABAODY_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(sabaody_cam_min_x), bn::fixed(sabaody_cam_max_x));
        bn::fixed cy = clamp_fx(ly, bn::fixed(sabaody_cam_min_y), bn::fixed(sabaody_cam_max_y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_sabaody.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_sabaody_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(656, 36, 3)
            : bn::sprite_items::boat_battle.create_sprite(656, 40, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        luffy_sh.set_z_order(200);
        zoro_sh.set_z_order(200);
        nami_sh.set_z_order(200);
        usopp_sh.set_z_order(200);
        sanji_sh.set_z_order(200);
        dust.set_z_order(200);
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            {  416,  -80, "GROVE 01 WORKSHOP:",  "Resin tanks & ship coating yard!" },
            {    0, -288, "SHAKKY'S BAR (G13):", "Rip-off bar & Rayleigh rumors!"   },
            { -416,  -80, "SHABONDY AUCTION:",   "Grove 24 Human Auction House!"   },
            {    0,  128, "PATROL GATE (G07):",  "Grove 07 Marine checkpoint!"     },
            {    0,  -80, "CENTRAL RESIN POOL:", "Bubbling Yarukiman resin pool!"  }
        };

        // =====================================================================
        // LIVE PHYSICS SOAP BUBBLES (Big, Medium, Small — 0 Affine Matrices!)
        //   - Buoyancy, shifting sea breeze, harmonic flutter & liquid wobble
        //   - Soft bubble-to-bubble elastic bounce & player slipstream push
        //   - Walk-through / [B]-tap pop burst + automatic ground/resin respawn
        // =====================================================================
        constexpr int NUM_BUBBLES = 14;
        struct SabaodyBubble
        {
            bn::fixed x;
            bn::fixed y;
            bn::fixed alt;
            bn::fixed vx;
            bn::fixed vy;
            bn::fixed valt;
            int size_tier;   // 0=tiny, 1=small, 2=medium, 3=large
            int phase;
            int age;
            int max_alt;
            int pop_timer;
        };

        SabaodyBubble bubbles[NUM_BUBBLES];
        bn::vector<bn::sprite_ptr, NUM_BUBBLES> bubble_sprs;
        unsigned int bub_rng = 0x5ABA0D1U;
        auto bub_rand = [&]() -> int {
            bub_rng = bub_rng * 1664525U + 1013904223U;
            return static_cast<int>((bub_rng >> 16) & 0x7FFFU);
        };

        auto respawn_bubble = [&](int i, bool initial_scatter) {
            static constexpr int TIERS[NUM_BUBBLES] = {3, 3, 3, 3, 2, 2, 2, 2, 2, 1, 1, 1, 0, 0};
            SabaodyBubble& b = bubbles[i];
            b.size_tier = TIERS[i];
            b.phase = (i * 19 + (bub_rand() & 63)) & 255;
            b.pop_timer = 0;
            b.max_alt = 112 + (bub_rand() % 64);

            // Bias spawns around the active camera & iconic Sabaody resin vents / groves
            int ox_r = (bub_rand() % 276) - 138;
            int oy_r = (bub_rand() % 184) - 72;
            b.x = clamp_fx(cx + ox_r, bn::fixed(-720), bn::fixed(720));
            b.y = clamp_fx(cy + oy_r, bn::fixed(-700), bn::fixed(700));
            b.alt = initial_scatter ? bn::fixed(8 + (bub_rand() % 108)) : bn::fixed(0);
            b.age = initial_scatter ? (24 + (bub_rand() % 60)) : 0;

            // Smaller bubbles rise brisker; big Sabaody bubbles float lazily
            bn::fixed base_lift = (b.size_tier == 0) ? bn::fixed(0.42) :
                                  ((b.size_tier == 1) ? bn::fixed(0.34) :
                                  ((b.size_tier == 2) ? bn::fixed(0.25) : bn::fixed(0.18)));
            b.valt = base_lift;
            b.vx = bn::fixed(((bub_rand() % 11) - 5)) / 24;
            b.vy = bn::fixed(((bub_rand() % 9) - 4)) / 32;
        };

        for(int i = 0; i < NUM_BUBBLES; ++i)
        {
            respawn_bubble(i, true);
            bn::sprite_ptr bs = bn::sprite_items::sabaody_bubble.create_sprite(bubbles[i].x, bubbles[i].y - bubbles[i].alt, 0);
            bs.set_camera(cam);
            bs.set_bg_priority(1);
            bs.set_z_order(-140);
            bubble_sprs.push_back(bs);
        }

        auto update_bubbles = [&](int cur_tick, bn::fixed act_x, bn::fixed act_y,
                                  bn::fixed act_dx, bn::fixed act_dy, bool pop_action) {
            // Shifting Sabaody coastal breeze + gentle periodic gust
            bn::fixed wind_x = bn::fixed(lut_sin((cur_tick >> 2) & 255)) / 680
                             + bn::fixed(lut_cos(((cur_tick >> 3) + 40) & 255)) / 1024;
            bn::fixed wind_y = bn::fixed(lut_sin(((cur_tick >> 3) + 96) & 255)) / 1400;

            for(int i = 0; i < NUM_BUBBLES; ++i)
            {
                SabaodyBubble& b = bubbles[i];
                if(b.pop_timer > 0)
                {
                    --b.pop_timer;
                    if(b.pop_timer == 0)
                    {
                        respawn_bubble(i, false);
                    }
                    continue;
                }

                ++b.age;
                int freq = (b.size_tier == 0) ? 4 : ((b.size_tier == 1) ? 3 : 2);
                int ang = (cur_tick * freq + b.phase) & 255;

                // Harmonic flutter & size-dependent buoyancy target
                bn::fixed flutter_x = bn::fixed(lut_sin(ang)) / ((b.size_tier == 3) ? 620 : 520);
                bn::fixed flutter_v = bn::fixed(lut_cos((ang + 64) & 255)) / 1800;
                bn::fixed target_valt = (b.size_tier == 0) ? bn::fixed(0.42) :
                                        ((b.size_tier == 1) ? bn::fixed(0.34) :
                                        ((b.size_tier == 2) ? bn::fixed(0.25) : bn::fixed(0.18)));

                // Real drag + wind/buoyancy acceleration
                b.vx = b.vx * bn::fixed(0.94) + (wind_x + flutter_x) * bn::fixed(0.14);
                b.vy = b.vy * bn::fixed(0.94) + wind_y * bn::fixed(0.12);
                b.valt = b.valt * bn::fixed(0.93) + (target_valt + flutter_v) * bn::fixed(0.08);

                // Player slipstream wake push & direct contact / [B] pop!
                bn::fixed scr_y = b.y - b.alt;
                bn::fixed pdx = b.x - act_x;
                bn::fixed pdy = scr_y - act_y;
                bn::fixed apx = abs_fx(pdx);
                bn::fixed apy = abs_fx(pdy);

                if(b.alt < 48 && apx < 42 && apy < 38)
                {
                    if(act_dx != 0 || act_dy != 0)
                    {
                        // Gentle air current pushes nearby bubbles away as you run past
                        b.vx += act_dx * bn::fixed(0.16) + ((pdx >= 0) ? bn::fixed(0.06) : bn::fixed(-0.06));
                        b.vy += act_dy * bn::fixed(0.10);
                        b.valt += bn::fixed(0.08);
                    }
                    int pop_r = (b.size_tier >= 2) ? 16 : 12;
                    if(b.age > 18 && ((b.alt < 32 && apx < pop_r && apy < pop_r) || (pop_action && apx < 36 && apy < 34)))
                    {
                        b.pop_timer = 11;
                        continue;
                    }
                }

                b.x += b.vx;
                b.y += b.vy;
                b.alt += b.valt;

                // Pop naturally at max altitude
                if(b.alt >= b.max_alt)
                {
                    b.pop_timer = 11;
                    continue;
                }

                // Recycle seamlessly if drifted far outside the active viewport
                if(abs_fx(b.x - cx) > 176 || abs_fx((b.y - b.alt) - cy) > 136)
                {
                    respawn_bubble(i, false);
                }
            }

            // Soft elastic bubble-to-bubble bounce so big & small bubbles deflect naturally
            for(int i = 0; i < NUM_BUBBLES; ++i)
            {
                if(bubbles[i].pop_timer > 0) continue;
                int ri = (bubbles[i].size_tier == 3) ? 13 : ((bubbles[i].size_tier == 2) ? 10 : 7);
                bn::fixed yi = bubbles[i].y - bubbles[i].alt;
                for(int j = i + 1; j < NUM_BUBBLES; ++j)
                {
                    if(bubbles[j].pop_timer > 0) continue;
                    int rj = (bubbles[j].size_tier == 3) ? 13 : ((bubbles[j].size_tier == 2) ? 10 : 7);
                    int min_d = ri + rj;
                    bn::fixed bdx = bubbles[i].x - bubbles[j].x;
                    bn::fixed bdy = yi - (bubbles[j].y - bubbles[j].alt);
                    if(abs_fx(bdx) < min_d && abs_fx(bdy) < min_d)
                    {
                        bn::fixed push_x = (bdx >= 0) ? bn::fixed(0.14) : bn::fixed(-0.14);
                        bn::fixed push_a = (bdy >= 0) ? bn::fixed(-0.08) : bn::fixed(0.08);
                        bubbles[i].vx += push_x;
                        bubbles[j].vx -= push_x;
                        bubbles[i].valt += push_a;
                        bubbles[j].valt -= push_a;
                    }
                }
            }

            // Commit sprite frame, surface-tension wobble & 2.5D depth priority (0 affine matrices!)
            for(int i = 0; i < NUM_BUBBLES; ++i)
            {
                const SabaodyBubble& b = bubbles[i];
                bn::sprite_ptr& sp = bubble_sprs[i];
                if(b.pop_timer > 0)
                {
                    sp.set_visible(b.pop_timer > 2);
                    sp.set_item(bn::sprite_items::sabaody_bubble, 7);
                    sp.set_position(b.x, b.y - b.alt);
                    sp.set_bg_priority(1);
                    sp.set_z_order(-140);
                    continue;
                }

                sp.set_visible(true);
                int frame = 0;
                // Smooth inflation right after spawning from the ground/resin
                if(b.age < 10) frame = 0;
                else if(b.age < 18 && b.size_tier >= 1) frame = 1;
                else if(b.size_tier == 0) frame = 0;
                else if(b.size_tier == 1) frame = 1;
                else if(b.size_tier == 2)
                {
                    frame = (((cur_tick + b.phase) / 16) & 1) ? 3 : 2;
                }
                else
                {
                    static constexpr int BIG_WOBBLE[4] = {4, 5, 4, 6};
                    frame = BIG_WOBBLE[((cur_tick + b.phase) / 14) & 3];
                }

                sp.set_item(bn::sprite_items::sabaody_bubble, frame);
                sp.set_position(b.x, b.y - b.alt);
                // Share strictly 2 fixed sort layers across all 14 bubbles (stays <= 12/16 Butano sort layers!):
                //   Low bubbles (alt < 26):  prio 2, z=-760 (in front of crew, behind roofs/canopies)
                //   High bubbles (alt >= 26): prio 1, z=-140 (floats above canopies, beneath HUD)
                if(b.alt < 26)
                {
                    sp.set_bg_priority(2);
                    sp.set_z_order(-760);
                }
                else
                {
                    sp.set_bg_priority(1);
                    sp.set_z_order(-140);
                }
            }
        };

        Facing dir = Facing::LEFT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bn::fixed last_dx = 0, last_dy = 0;
        bool dialog_open = false;

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(20);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            int bob = (tick / 18) % 2;
            if(prog.ship_tier >= 1)
            {
                boat.set_item(bn::sprite_items::going_merry, 3);
                boat.set_position(656, 36 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(2) : bn::fixed(-2));
            }
            else
            {
                boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
                boat.set_position(656, 40 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(3) : bn::fixed(-3));
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_SABAODY_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_SABAODY_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_SABAODY_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_SABAODY_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_SABAODY_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);
            update_bubbles(tick, px, py, dialog_open ? bn::fixed(0) : last_dx, dialog_open ? bn::fixed(0) : last_dy, !dialog_open && bn::keypad::b_pressed());

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }
            last_dx = dx;
            last_dy = dy;

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = clamp_fx(px + dx, bn::fixed(-748), bn::fixed(748));
                bn::fixed ny = clamp_fx(py + dy, bn::fixed(-748), bn::fixed(748));
                if(map_box_walkable_1536(COLL_SABAODY_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                if(map_box_walkable_1536(COLL_SABAODY_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            // Board ship at Grove 01 Coating Dock (576, 0) to sail back into Paradise!
            if(px >= 544 && abs_fx(py) <= 44 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING SHIP...", "Sailing from Sabaody!", false);
                wait_frames(24);
                set_sea_spawn_near_island(prog, 19, 165, 192);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 60 && abs_fx(py - landmarks[i].y) < 60)
                    {
                        bool show_p = (prog.active_char == 0);
                        set_portrait(portrait, show_p ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, show_p);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }


    GameState run_amazon_lily_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = bn::fixed(AMAZON_LILY_SPAWN_WX);
        bn::fixed ly = bn::fixed(AMAZON_LILY_SPAWN_WY);
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_AMAZON_LILY_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_AMAZON_LILY_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_AMAZON_LILY_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_AMAZON_LILY_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(AMAZON_LILY_CAM_MIN_X), bn::fixed(AMAZON_LILY_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(AMAZON_LILY_CAM_MIN_Y), bn::fixed(AMAZON_LILY_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_amazon_lily.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_amazon_lily_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(456, 520, 3)
            : bn::sprite_items::boat_battle.create_sprite(456, 524, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        luffy_sh.set_z_order(200);
        zoro_sh.set_z_order(200);
        nami_sh.set_z_order(200);
        usopp_sh.set_z_order(200);
        sanji_sh.set_z_order(200);
        dust.set_z_order(200);
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[6] = {
            {    0, -272, "KUJA PALACE:",        "Boa Hancock's Throne Citadel!"   },
            { -320,   16, "KUJA BATTLE ARENA:",  "Colosseum of the Kuja Warriors!" },
            {  120,  168, "KUJA VILLAGE:",       "Walled market & fountain square!"},
            { -240,  416, "MUSHROOM CLEARING:",  "Glowing purple Kuja mushrooms!"  },
            { -416,  224, "BAMBOO GUARD POST:",  "Outer jungle watchtower trail!"  },
            {   16,  512, "LANDING BEACH:",      "Where Luffy washed ashore!"      }
        };

        Facing dir = Facing::LEFT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(20);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            int bob = (tick / 18) % 2;
            if(prog.ship_tier >= 1)
            {
                boat.set_item(bn::sprite_items::going_merry, 3);
                boat.set_position(456, 520 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(2) : bn::fixed(-2));
            }
            else
            {
                boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
                boat.set_position(456, 524 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(3) : bn::fixed(-3));
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_AMAZON_LILY_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_AMAZON_LILY_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_AMAZON_LILY_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_AMAZON_LILY_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_AMAZON_LILY_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = clamp_fx(px + dx, bn::fixed(-748), bn::fixed(748));
                bn::fixed ny = clamp_fx(py + dy, bn::fixed(-748), bn::fixed(748));
                if(map_box_walkable_1536(COLL_AMAZON_LILY_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                if(map_box_walkable_1536(COLL_AMAZON_LILY_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            if(px >= 328 && abs_fx(py - 516) <= 44 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING SHIP...", "Sailing from Amazon Lily!", false);
                wait_frames(24);
                set_sea_spawn_near_island(prog, 21, 165, 0);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 6; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 60 && abs_fx(py - landmarks[i].y) < 60)
                    {
                        bool show_p = (prog.active_char == 0);
                        set_portrait(portrait, show_p ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, show_p);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    GameState run_impel_down_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = bn::fixed(IMPEL_DOWN_SPAWN_WX);
        bn::fixed ly = bn::fixed(IMPEL_DOWN_SPAWN_WY);
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_IMPEL_DOWN_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_IMPEL_DOWN_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_IMPEL_DOWN_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_IMPEL_DOWN_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(IMPEL_DOWN_CAM_MIN_X), bn::fixed(IMPEL_DOWN_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(IMPEL_DOWN_CAM_MIN_Y), bn::fixed(IMPEL_DOWN_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_impel_down.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_impel_down_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        // Moored neatly beside the SE tip of the Impel Down docking pier
        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(76, 432, 3)
            : bn::sprite_items::boat_battle.create_sprite(76, 436, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        luffy_sh.set_z_order(200);
        zoro_sh.set_z_order(200);
        nami_sh.set_z_order(200);
        usopp_sh.set_z_order(200);
        sanji_sh.set_z_order(200);
        dust.set_z_order(200);
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[6] = {
            {    0,    8, "CENTRAL PRISON KEEP:", "Impel Down's iron-barred gate!"  },
            {    0,   64, "ENTRANCE PLAZA:",      "Lantern-lit courtyard square!"   },
            {    0,  152, "INNER GATEHOUSE:",     "Twin-towered inner checkpoint!"  },
            {    0,  224, "WATER MOAT BRIDGE:",   "Calm Belt seawater moat span!"   },
            {    0,  296, "OUTER GATEHOUSE:",     "Great Prison fortress entrance!" },
            {  168,   96, "SE COURTYARD COVE:",   "Inner sandy alcove & grove!"     }
        };

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(20);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            int bob = (tick / 18) % 2;
            if(prog.ship_tier >= 1)
            {
                boat.set_item(bn::sprite_items::going_merry, 3);
                boat.set_position(76, 432 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(2) : bn::fixed(-2));
            }
            else
            {
                boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
                boat.set_position(76, 436 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(3) : bn::fixed(-3));
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_IMPEL_DOWN_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_IMPEL_DOWN_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_IMPEL_DOWN_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_IMPEL_DOWN_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_IMPEL_DOWN_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = clamp_fx(px + dx, bn::fixed(-748), bn::fixed(748));
                bn::fixed ny = clamp_fx(py + dy, bn::fixed(-748), bn::fixed(748));
                if(map_box_walkable_1536(COLL_IMPEL_DOWN_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                if(map_box_walkable_1536(COLL_IMPEL_DOWN_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            // Pier "Return to Sea" Trigger: cleanly releases island BG/FG & spawns ship outside 150m docking radius
            if(abs_fx(px) <= 44 && py >= 384 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING SHIP...", "Sailing from Impel Down!", false);
                wait_frames(24);
                set_sea_spawn_near_island(prog, 22, 165, 0);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 6; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 60 && abs_fx(py - landmarks[i].y) < 60)
                    {
                        bool show_p = (prog.active_char == 0);
                        set_portrait(portrait, show_p ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, show_p);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    GameState run_marineford_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = bn::fixed(MARINEFORD_SPAWN_WX);
        bn::fixed ly = bn::fixed(MARINEFORD_SPAWN_WY);
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_MARINEFORD_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_MARINEFORD_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_MARINEFORD_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_MARINEFORD_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(MARINEFORD_CAM_MIN_X), bn::fixed(MARINEFORD_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(MARINEFORD_CAM_MIN_Y), bn::fixed(MARINEFORD_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_marineford.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_marineford_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        // Moored cleanly in Oris Bay beside the east tip of the wooden docking pier
        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(68, 196, 3)
            : bn::sprite_items::boat_battle.create_sprite(68, 200, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        luffy_sh.set_z_order(200);
        zoro_sh.set_z_order(200);
        nami_sh.set_z_order(200);
        usopp_sh.set_z_order(200);
        sanji_sh.set_z_order(200);
        dust.set_z_order(200);
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[6] = {
            {    0, -208, "MARINE HQ MAIN GATE:", "Fortress of Absolute Justice!"   },
            {    0,  -20, "EXECUTION SCAFFOLD:",  "Ace's platform in Oris Plaza!"   },
            {    0,   24, "ORIS PLAZA SQUARE:",   "Crescent bay battlefield!"       },
            { -352,  264, "WEST CRESCENT WALL:",  "Naval cannons guard the bay!"    },
            {  352,  264, "EAST CRESCENT WALL:",  "Marine fleet encircles outside!" },
            { -136,  -24, "MARINEFORD TOWN:",     "Barracks & officers' quarters!"  }
        };

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(20);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            int bob = (tick / 18) % 2;
            if(prog.ship_tier >= 1)
            {
                boat.set_item(bn::sprite_items::going_merry, 3);
                boat.set_position(68, 196 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(2) : bn::fixed(-2));
            }
            else
            {
                boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
                boat.set_position(68, 200 + bob);
                set_tilt(boat, (bob == 0) ? bn::fixed(3) : bn::fixed(-3));
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_MARINEFORD_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_MARINEFORD_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_MARINEFORD_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_MARINEFORD_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_MARINEFORD_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = clamp_fx(px + dx, bn::fixed(-748), bn::fixed(748));
                bn::fixed ny = clamp_fx(py + dy, bn::fixed(-748), bn::fixed(748));
                if(map_box_walkable_1536(COLL_MARINEFORD_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                if(map_box_walkable_1536(COLL_MARINEFORD_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            // Pier "Return to Sea" Trigger: cleanly releases island BG/FG & spawns ship outside 150m docking radius
            if(abs_fx(px) <= 44 && py >= 124 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING SHIP...", "Sailing from Marineford!", false);
                wait_frames(24);
                set_sea_spawn_near_island(prog, 20, 165, 0);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 6; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 60 && abs_fx(py - landmarks[i].y) < 60)
                    {
                        bool show_p = (prog.active_char == 0);
                        set_portrait(portrait, show_p ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, show_p);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // FISH-MAN ISLAND ARRIVAL CUTSCENE (FULL MACRO 512x512 OVERVIEW PAN!)
    // - Displays full quantized Fish-Man Island map (bg_fishman_island_512)
    // - Smooth vertical pan from Ryugu Palace down to Main Entrance Bubble Arch
    // - Skippable anytime with [A] or [START], then fades smoothly into Zone 1
    // =========================================================================
    GameState run_fmi_arrival_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        const bn::fixed start_x(-70);
        const bn::fixed start_y(-110);
        const bn::fixed end_x(-40);
        const bn::fixed end_y(80);
        bn::camera_ptr cam = bn::camera_ptr::create(start_x, start_y);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_fishman_island_512.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(true);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_bg_priority(0);
        portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        text_gen.set_left_alignment();
        text_gen.generate(-74, 50, "FISH-MAN ISLAND!", hud);
        text_gen.generate(-74, 64, "10,000m deep! [A/START]:Skip", hud);

        fade_in(8);
        const int pan_frames = 140;
        const int hold_frames = 55;
        for(int f = 0; f < pan_frames + hold_frames; ++f)
        {
            bn::core::update();
            motes.update(f);

            int pf = (f < pan_frames) ? f : pan_frames;
            bn::fixed t = bn::fixed(pf) / bn::fixed(pan_frames);
            bn::fixed cx = start_x + (end_x - start_x) * t;
            bn::fixed cy = start_y + (end_y - start_y) * t;
            cam.set_position(cx, cy);

            if(f >= 12 && (bn::keypad::a_pressed() || bn::keypad::start_pressed()))
            {
                break;
            }
        }

        prog.fmi_entry_slot = 0;
        prog.fmi_palace_return_zone = 1;
        fade_out(8);
        return GameState::FMI_ZONE1_EXPLORE;
    }

    // =========================================================================
    // NEW WORLD ISLAND 1: FISH-MAN ISLAND — 4 CONNECTED 512x512 HYBRID ZONES!
    // - Zone 1 (bg_fmi_zone1_gyoncorde):        Gyoncorde Plaza & Main Entrance
    // - Zone 2 (bg_fmi_zone2_coral_mermaid):    Coral Hills & Mermaid Cove
    // - Zone 3 (bg_fmi_zone3_waterwheel_forest):Waterwheel, Candy & Sea Forest
    // - Zone 4 (bg_fmi_zone4_ryugu_palace):     Ryugu Palace Courtyard
    // - Every zone: 960 BG + <=160 FG <= 1,120/1,216 cap, 9 banks (144c), 11x9 BFS
    // =========================================================================
    struct ExitPinDef
    {
        int x;
        int y;
        bool is_sea;
    };

    struct ExitSignifiers
    {
        bn::vector<bn::sprite_ptr, 6> sprites;
        bn::vector<int, 6> base_y;

        void init(const ExitPinDef* defs, int count, const bn::camera_ptr& cam)
        {
            for(int i = 0; i < count && i < 6; ++i)
            {
                bn::sprite_ptr sp = bn::sprite_items::ui_fx.create_sprite(
                    defs[i].x, defs[i].y, defs[i].is_sea ? UI_PIN_CYAN : UI_PIN_GOLD);
                sp.set_camera(cam);
                sp.set_bg_priority(2);
                sp.set_z_order(195);
                sprites.push_back(bn::move(sp));
                base_y.push_back(defs[i].y);
            }
        }

        void update(int tick)
        {
            int phase = (tick >> 3) & 7;
            int bob = (phase < 4) ? (phase - 2) : (6 - phase - 2);
            bn::fixed sc = (phase == 2 || phase == 3) ? bn::fixed(1.12) : bn::fixed(0.96);
            for(int i = 0; i < sprites.size(); ++i)
            {
                sprites[i].set_y(base_y[i] + bob);
                sprites[i].set_scale(sc, sc);
            }
        }
    };

    GameState run_fmi_zone_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog, int zone_id)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        const bool is_fmi_entrance = (zone_id == 1 && (prog.fmi_entry_slot == 5 || prog.fmi_entry_slot == 8));
        const bool is_fmi_sbz2 = (zone_id == 1 && prog.fmi_entry_slot == 7);
        const bool is_fmi_subzone = (is_fmi_entrance || is_fmi_sbz2);
        const int fmi_new_zone =
            (prog.fmi_entry_slot == 16) ? 16 :
            (prog.fmi_entry_slot == 17) ? 17 :
            (prog.fmi_entry_slot == 18) ? 18 :
            (prog.fmi_entry_slot == 19) ? 19 :
            (prog.fmi_entry_slot == 20) ? 20 :
            (prog.fmi_entry_slot == 21) ? 21 : 0;
        const bool is_z2_plaza = (zone_id == 2 && prog.fmi_entry_slot == 10);
        const bool is_z2_tube  = (zone_id == 2 && prog.fmi_entry_slot == 12);
        const bool is_z2_coral = (zone_id == 2 && prog.fmi_entry_slot == 14);
        const bool is_z2_subzone = (is_z2_plaza || is_z2_tube || is_z2_coral);
        static constexpr unsigned long long COLL_EMPTY_64[64] = {};
        const unsigned long long (&coll)[64] =
            is_fmi_subzone ? COLL_EMPTY_64 : ((zone_id == 1) ? COLL_EMPTY_64 :
            ((zone_id == 2) ? COLL_EMPTY_64 :
            ((zone_id == 3) ? COLL_FMI_ZONE3 : ((zone_id == 4) ? COLL_FMI_ZONE4 :
            ((zone_id == 5) ? COLL_FMI_ZONE5 : COLL_FMI_ZONE6)))));

        int spawn_wx = FMI_Z1_MAIN_WX;
        int spawn_wy = FMI_Z1_MAIN_WY;
        Facing dir = Facing::UP;
        if(zone_id == 1)
        {
            if(prog.fmi_entry_slot == 1) { spawn_wx = -56; spawn_wy = 0; dir = Facing::DOWN; }
            else if(prog.fmi_entry_slot == 2) { spawn_wx = FMI_Z1_EAST_WX; spawn_wy = FMI_Z1_EAST_WY; dir = Facing::LEFT; }
            else if(prog.fmi_entry_slot == 3) { spawn_wx = FMI_Z1_NW_WX; spawn_wy = FMI_Z1_NW_WY; dir = Facing::DOWN; }
            else if(prog.fmi_entry_slot == 4) { spawn_wx = FMI_Z6_TO_Z1_WX; spawn_wy = FMI_Z6_TO_Z1_WY; dir = Facing::UP; }
            else if(prog.fmi_entry_slot == 5) { spawn_wx = 0; spawn_wy = 90; dir = Facing::UP; }
            else if(prog.fmi_entry_slot == 6) { spawn_wx = 0; spawn_wy = -30; dir = Facing::DOWN; }
            else if(prog.fmi_entry_slot == 7) { spawn_wx = 0; spawn_wy = 90; dir = Facing::UP; }
            else if(prog.fmi_entry_slot == 8) { spawn_wx = 0; spawn_wy = 68; dir = Facing::DOWN; }
            else if(prog.fmi_entry_slot == 9) { spawn_wx = 52; spawn_wy = -6; dir = Facing::DOWN; }
            else { spawn_wx = 0; spawn_wy = 90; dir = Facing::UP; }
        }
        else if(zone_id == 2)
        {
            if(is_z2_plaza || is_z2_coral) { spawn_wx = -76; spawn_wy = 84; dir = Facing::RIGHT; }
            else if(is_z2_tube) { spawn_wx = 0; spawn_wy = 90; dir = Facing::UP; }
            else if(prog.fmi_entry_slot == 11) { spawn_wx = 58; spawn_wy = 34; dir = Facing::LEFT; }
            else if(prog.fmi_entry_slot == 13) { spawn_wx = 24; spawn_wy = -8; dir = Facing::DOWN; }
            else if(prog.fmi_entry_slot == 15) { spawn_wx = -56; spawn_wy = -2; dir = Facing::DOWN; }
            else { spawn_wx = 0; spawn_wy = 92; dir = Facing::UP; }
        }
        else if(zone_id == 3)
        {
            spawn_wx = FMI_Z3_WEST_WX; spawn_wy = FMI_Z3_WEST_WY; dir = Facing::RIGHT;
        }
        else if(zone_id == 4)
        {
            if(prog.fmi_entry_slot == 4) { spawn_wx = FMI_Z4_STAIR_WX; spawn_wy = FMI_Z4_STAIR_WY; dir = Facing::UP; }
            else { spawn_wx = FMI_Z4_PORTAL_WX; spawn_wy = FMI_Z4_PORTAL_WY; dir = Facing::UP; }
        }
        else if(zone_id == 5)
        {
            spawn_wx = FMI_Z5_MAIN_WX; spawn_wy = FMI_Z5_MAIN_WY; dir = Facing::UP;
        }
        else
        {
            spawn_wx = FMI_Z6_MAIN_WX; spawn_wy = FMI_Z6_MAIN_WY; dir = Facing::UP;
        }

#ifdef AUTO_PLAYTEST
        #ifdef AUTO_PLAYTEST_ZONE
            // Optional test spawn override: force a safe spawn for the target zone.
            if(zone_id == AUTO_PLAYTEST_ZONE)
            {
                if(AUTO_PLAYTEST_ZONE == 1) { spawn_wx = 0; spawn_wy = 440; dir = Facing::UP; }
            }
        #endif
#endif

        bn::fixed lx = bn::fixed(spawn_wx);
        bn::fixed ly = bn::fixed(spawn_wy);
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_64(coll, lx, ly, zx, zy, 1);
        place_crew_safe_64(coll, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_64(coll, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_64(coll, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = (zone_id == 1 && !is_fmi_subzone) ? clamp_fx(lx, bn::fixed(-8), bn::fixed(8)) : is_fmi_subzone ? clamp_fx(lx, bn::fixed(-8), bn::fixed(8)) : clamp_fx(lx, bn::fixed(FMI_CAM_MIN_X), bn::fixed(FMI_CAM_MAX_X));
        bn::fixed cy = (zone_id == 1 && !is_fmi_subzone) ? clamp_fx(ly, bn::fixed(-48), bn::fixed(48)) : is_fmi_subzone ? clamp_fx(ly, bn::fixed(-48), bn::fixed(48)) : clamp_fx(ly, bn::fixed(FMI_CAM_MIN_Y), bn::fixed(FMI_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        // Dual-layer 4bpp Fish-Man Island Zone (shared 9-bank 144c palette; static to preserve quantized banks!)
        const bn::regular_bg_item& bg_item =
            is_fmi_sbz2 ? bn::regular_bg_items::bg_fmi_entrance_sbz2 :
            is_fmi_entrance ? bn::regular_bg_items::bg_fmi_entrance :
#if __has_include("bn_regular_bg_items_ryuga_palace.h")
            (fmi_new_zone == 16) ? bn::regular_bg_items::ryuga_palace :
#else
            (fmi_new_zone == 16) ? bn::regular_bg_items::sea_forest :
#endif
#if __has_include("bn_regular_bg_items_groverly_hills.h")
            (fmi_new_zone == 17) ? bn::regular_bg_items::groverly_hills :
#else
            (fmi_new_zone == 17) ? bn::regular_bg_items::sea_forest :
#endif
#if __has_include("bn_regular_bg_items_cake_factory_town.h")
            (fmi_new_zone == 18) ? bn::regular_bg_items::cake_factory_town :
#else
            (fmi_new_zone == 18) ? bn::regular_bg_items::sea_forest :
#endif
            (fmi_new_zone == 19) ? bn::regular_bg_items::sea_forest :
#if __has_include("bn_regular_bg_items_noah.h")
            (fmi_new_zone == 20) ? bn::regular_bg_items::noah :
#else
            (fmi_new_zone == 20) ? bn::regular_bg_items::sea_forest :
#endif
#if __has_include("bn_regular_bg_items_gynoclaude_plaza.h")
            (fmi_new_zone == 21) ? bn::regular_bg_items::gynoclaude_plaza :
#else
            (fmi_new_zone == 21) ? bn::regular_bg_items::sea_forest :
#endif
            (is_z2_plaza) ? bn::regular_bg_items::plaza_bridge :
            (is_z2_tube) ? bn::regular_bg_items::ryuga_tube :
            (is_z2_coral) ? bn::regular_bg_items::coral_heels :
            (zone_id == 2) ? bn::regular_bg_items::fmi_mermaid_cove :
            (zone_id == 1) ? bn::regular_bg_items::bg_fmi_spawn :
            bn::regular_bg_items::bg_fmi_spawn;
        const bn::regular_bg_item& fg_item =
            is_fmi_subzone ? bn::regular_bg_items::bg_fmi_zone1_gyoncorde_fg :
        (zone_id == 1) ? bn::regular_bg_items::bg_fmi_spawn :
        (zone_id == 2) ? bn::regular_bg_items::bg_fmi_zone2_coral_mermaid_fg :
        (zone_id == 3) ? bn::regular_bg_items::bg_fmi_zone3_waterwheel_forest_fg :
        (zone_id == 4) ? bn::regular_bg_items::bg_fmi_zone4_ryugu_palace_fg :
        (zone_id == 5) ? bn::regular_bg_items::bg_fmi_zone5_plaza_fg :
        bn::regular_bg_items::bg_fmi_zone6_coral_hill_fg;

        bn::regular_bg_ptr bg = bg_item.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);

        bn::optional<bn::regular_bg_ptr> bg_fg;
        if(!is_fmi_subzone && fmi_new_zone == 0 && zone_id != 1 && zone_id != 2)
        {
            if(zone_id != 2) { bg_fg = fg_item.create_bg(0, 0); }
            bg_fg->set_camera(cam);
            bg_fg->set_priority(1);
        }
        AmbientMotes motes(0);
        ExitSignifiers exit_pins;
        {
            static constexpr ExitPinDef Z1_PINS[] = {
                {FMI_Z1_MAIN_WX, 224, true},      // Return to Sea
                {-234, 40, false},                 // Zone 2 (West road)
                {232, -60, false},                 // Zone 3 (East bridge)
                {-52, 24, false},                  // Stair to Entrance Sub-Zone
            };
            static constexpr ExitPinDef Z2_PINS[] = { {234, 48, false}, {32, -162, false}, {128, -191, false}, {99, -37, false} };
            static constexpr ExitPinDef Z3_PINS[] = { {-234, 22, false} };
            static constexpr ExitPinDef Z4_PINS[] = { {-148, 148, false} };
            static constexpr ExitPinDef Z5_PINS[] = {
                {-180, 224, false},                // Zone 2 (wooden bridge return)
            };
            static constexpr ExitPinDef Z6_PINS[] = { {-64, 79, false} };
            if(false && zone_id == 1) exit_pins.init(Z1_PINS, 3, cam);
            // else if(zone_id == 2) exit_pins.init(Z2_PINS, 4, cam);
            else if(zone_id == 3) exit_pins.init(Z3_PINS, 1, cam);
            else if(zone_id == 4) exit_pins.init(Z4_PINS, 1, cam);
            else if(zone_id == 5) exit_pins.init(Z5_PINS, 1, cam);
            else exit_pins.init(Z6_PINS, 1, cam);
        }

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[12] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &dust, &vfx
        };
        for(int i = 0; i < 12; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        luffy_sh.set_z_order(200);
        zoro_sh.set_z_order(200);
        nami_sh.set_z_order(200);
        usopp_sh.set_z_order(200);
        sanji_sh.set_z_order(200);
        dust.set_z_order(200);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo lm_z1[8] = {
            {   -4,  204, "MAIN ENTRANCE ARCH:",  "[R] to sail or New World Chart" },
            { -236,   36, "WEST ROAD -> ZONE 2:", "Coral Hills & Mermaid Cove!"     },
            {   -4,  -20, "GYONCORDE PLAZA:",     "Grand circular amphitheater!"    },
            { -204, -180, "NW BUBBLE TUBE:",      "[A] to ascend to Ryugu Palace!"  },
            { -124, -212, "NW CORAL STAIRS:",     "[A] to climb to Ryugu Palace!"   },
            {  132, -188, "CANDY STALLS:",        "Sweet terrace above the plaza!"  },
            {  236,  -52, "EAST BRIDGE -> Z3:",   "Waterwheel Town & Sea Forest!"   },
            {  148,  156, "FISH-MAN DISTRICT:",   "Sunken canyon & Sun Pirates!"    }
        };
        const LandmarkInfo lm_z2[7] = {
            {  228,   44, "EAST ROAD -> ZONE 1:", "Back to Gyoncorde Plaza!"        },
            { -108,   92, "MERMAID COVE PIER:",   "Crystal lagoon & wooden dock!"   },
            { -148,   68, "MERMAID GAZEBO:",      "Peaceful cove pavilion!"         },
            { -124,  -28, "CONCH SHELL VILLAGE:", "Spiral coral shell houses!"      },
            {  -92, -140, "CORAL HILLS TERRACE:", "Mushroom huts on pink reefs!"    },
            {   28, -156, "RYUGU BUBBLE TUBE:",   "[A] to ride up to Palace!"       },
            {  212,  -76, "HILLSIDE COTTAGE:",    "East terrace overlooking falls!" }
        };
        const LandmarkInfo lm_z3[6] = {
            { -228,   20, "WEST BRIDGE -> Z1:",   "Back to Gyoncorde Plaza!"        },
            {  -36, -124, "CANDY FACTORY:",       "Big Mom's sweet confectionary!"  },
            {   60, -108, "WATERWHEEL DECK:",     "Giant twin wooden mill wheels!"  },
            {  108,   12, "WATERWHEEL TOWN:",     "Canal-side timber cottages!"     },
            {  -44,   76, "RIVER FOOTBRIDGE:",    "Crossing toward Sea Forest!"     },
            {  164,  148, "SEA FOREST PONEGLYPH:","Joy Boy's ancient apology!"      }
        };
        const LandmarkInfo lm_z4[7] = {
            {  -84,  100, "PALACE COURTYARD:",    "Grand Ryugu Dragon Palace!"      },
            { -140,  148, "BUBBLE-TUBE PORTAL:",  "[A] to descend to Zone 1!"       },
            {  -44,   84, "ROYAL DIAMOND PLAZA:", "Pearl-inlaid stone terrace!"     },
            {   36,  -36, "RYUGU PALACE GATE:",   "King Neptune's throne hall!"     },
            { -132,  -60, "WEST WING PAVILION:",  "Coral bridge & royal veranda!"   },
            { -196,   28, "WATERFALL GARDEN:",    "Tranquil koi ponds & falls!"     },
            {  108,  228, "SOUTH GARDEN STAIRS:", "Steps descending to Zone 1!"     }
        };
        const LandmarkInfo lm_z5[3] = {
            { -180, 224, "PORTAL -> ZONE 4:",   "Descending to Ryugu Palace!"        },
            {  232, -60, "BRIDGE -> ZONE 6:",   "Coral Hill & Sunken Garden!"        },
            { -200, -180,"ALTAR STAIRS -> Z4:", "Alternate descent to Palace!"       }
        };
        const LandmarkInfo lm_z6[2] = {
            {  234,  48, "BRIDGE -> ZONE 5:",   "Back to the Plaza!"                 },
            {   32, -162,"TUBE ENTRANCE -> Z5:", "Ascending back to the Plaza!"     }
        };
        const LandmarkInfo* lms = (zone_id == 1) ? lm_z1 : ((zone_id == 2) ? lm_z2 : ((zone_id == 3) ? lm_z3 : ((zone_id == 5) ? lm_z5 : ((zone_id == 6) ? lm_z6 : lm_z4))));
        const int lm_count = (zone_id == 1) ? 8 : ((zone_id == 2) ? 7 : ((zone_id == 3) ? 6 : ((zone_id == 5) ? 3 : ((zone_id == 6) ? 2 : 7))));

        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0, warp_cooldown = 36;

        // Blue-dot jump (B button) state: smooth arc to the nearest blue-dot jump
        // node in the facing direction. Luffy-only while exploring Fish-Man Island.
        int jump_t = 0;
        bn::fixed jump_from_x = 0, jump_from_y = 0;
        bn::fixed jump_to_x = 0, jump_to_y = 0;
        constexpr int JUMP_DURATION = 24;
        constexpr int JUMP_MAX_DIST = 150;
        bool dialog_open = false;
        bool warp_armed = false;

        // Zone title banner on initial entry to Zone 1 (or quick zone banner on arrival)
        if(zone_id == 1 && prog.fmi_entry_slot == 0)
        {
            set_portrait(portrait, 0);
            show_hud("GYONCORDE PLAZA (Z1)", "W:Coral E:Forest NW:Palace [R]:Sea", true);
            dialog_open = true;
            dialog_cooldown = 14;
        }

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            motes.update(tick);
            exit_pins.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;
            if(warp_cooldown > 0) --warp_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(20);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_64(coll, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_64(coll, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_64(coll, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_64(coll, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_64(coll, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 14 : (dir == Facing::LEFT ? -14 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 16 : (dir == Facing::UP ? -8 : 6);
            if((zone_id == 1 || zone_id == 2) && !is_fmi_subzone) { cx = 0; cy = 0; }
if(zone_id == 1 && !is_fmi_subzone && fmi_new_zone == 0) { px = clamp_fx(px, bn::fixed(-108), bn::fixed(108)); py = clamp_fx(py, bn::fixed(-68), bn::fixed(68)); } else if(zone_id == 2 || fmi_new_zone != 0) { px = clamp_fx(px, bn::fixed(-108), bn::fixed(108)); py = clamp_fx(py, bn::fixed(-108), bn::fixed(108)); }
        if(fmi_new_zone != 0) { cx = bn::fixed(0); cy = clamp_fx(py + look_y, bn::fixed(-48), bn::fixed(48)); cam.set_position(cx, cy); } else if(is_fmi_subzone || zone_id == 2) { cx = bn::fixed(0); cy = clamp_fx(py + look_y, bn::fixed(-48), bn::fixed(48)); cam.set_position(cx, cy); } else if(zone_id == 1) { cx = bn::fixed(0); cy = bn::fixed(0); cam.set_position(cx, cy); } else { update_camera_512(cam, cx, cy, px + look_x, py + look_y); }

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.5); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.5); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

            if(jump_t == 0 && (dx != 0 || dy != 0))
            {
                bn::fixed nx = is_fmi_sbz2 ? clamp_fx(px + dx, bn::fixed(-86), bn::fixed(86)) : is_fmi_entrance ? clamp_fx(px + dx, bn::fixed(-40), bn::fixed(40)) : (fmi_new_zone != 0) ? clamp_fx(px + dx, bn::fixed(-108), bn::fixed(108)) : clamp_fx(px + dx, bn::fixed(-248), bn::fixed(248));
                bn::fixed ny = is_fmi_sbz2 ? clamp_fx(py + dy, bn::fixed(-32), bn::fixed(108)) : is_fmi_entrance ? clamp_fx(py + dy, bn::fixed(20), bn::fixed(108)) : (fmi_new_zone != 0) ? clamp_fx(py + dy, bn::fixed(-108), bn::fixed(108)) : clamp_fx(py + dy, bn::fixed(-248), bn::fixed(248));
                if(is_fmi_sbz2)
                {
                    if(nx.integer() < 28 && ny.integer() < -14)
                    {
                        if(py.integer() >= -14) ny = bn::fixed(-14);
                        else nx = bn::fixed(28);
                    }
                    int fx = nx.integer();
                    int fy = ny.integer() + 13 - 39;
                    if(fx * fx * 196 + fy * fy * 1156 < 196 * 1156)
                    {
                        int ofx = px.integer();
                        int ofy = py.integer() + 13 - 39;
                        if(ofx * ofx * 196 + ofy * ofy * 1156 >= 196 * 1156)
                        {
                            if(fx * fx * 196 + ofy * ofy * 1156 >= 196 * 1156) ny = py;
                            else if(ofx * ofx * 196 + fy * fy * 1156 >= 196 * 1156) nx = px;
                            else { nx = px; ny = py; }
                        }
                    }
                }
                if(map_box_walkable(coll, nx.integer(), (py + 11).integer(), 5, 3)) px = nx;
                if(map_box_walkable(coll, px.integer(), (ny + 11).integer(), 5, 3)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else if(jump_t > 0)
            {
                // Mid-air jump arc: keep facing direction, no ground movement this frame.
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }

#ifdef AUTO_PLAYTEST
            g_auto_playtest_telemetry.zone_id = zone_id;
            g_auto_playtest_telemetry.wx = lx.integer();
            g_auto_playtest_telemetry.wy = ly.integer();
            g_auto_playtest_telemetry.can_move = (lx.integer() != g_auto_playtest_prev_wx || ly.integer() != g_auto_playtest_prev_wy) ? 1 : 0;
            g_auto_playtest_prev_wx = lx.integer();
            g_auto_playtest_prev_wy = ly.integer();
            g_auto_playtest_telemetry.tick = tick;
#endif

            // Blue-dot jump trigger (B): nearest blue-dot jump node in the facing direction.
            if(jump_t == 0 && bn::keypad::b_pressed() && warp_cooldown == 0 && prog.active_char == 0)
            {
                int fdx = 0, fdy = 0;
                if(dir == Facing::RIGHT) { fdx = 1; fdy = 0; }
                else if(dir == Facing::LEFT) { fdx = -1; fdy = 0; }
                else if(dir == Facing::UP) { fdx = 0; fdy = -1; }
                else { fdx = 0; fdy = 1; }

                const FmiJumpNode* nodes = nullptr;
                int node_count = 0;
                if(zone_id == 1) { nodes = FMI_Z1_JUMP_NODES; node_count = FMI_Z1_JUMP_NODE_COUNT; }
                else if(zone_id == 2) { nodes = FMI_Z2_JUMP_NODES; node_count = FMI_Z2_JUMP_NODE_COUNT; }
                else if(zone_id == 3) { nodes = FMI_Z3_JUMP_NODES; node_count = FMI_Z3_JUMP_NODE_COUNT; }
                else if(zone_id == 4) { nodes = FMI_Z4_JUMP_NODES; node_count = FMI_Z4_JUMP_NODE_COUNT; }
                else if(zone_id == 5) { nodes = FMI_Z5_JUMP_NODES; node_count = FMI_Z5_JUMP_NODE_COUNT; }
                else { nodes = FMI_Z6_JUMP_NODES; node_count = FMI_Z6_JUMP_NODE_COUNT; }

                int px0 = lx.integer();
                int py0 = ly.integer();
                int best_dist = 1 << 29;
                int best_wx = 0, best_wy = 0;
                bool jump_found = false;
                for(int i = 0; i < node_count; ++i)
                {
                    int ddx = nodes[i].wx - px0;
                    int ddy = nodes[i].wy - py0;
                    int dist = ddx * ddx + ddy * ddy;
                    if(dist == 0 || dist > JUMP_MAX_DIST * JUMP_MAX_DIST)
                        continue;
                    int dot = ddx * fdx + ddy * fdy;
                    if(dot <= 0)
                        continue;
                    // Directional facing cone: within ~45 degrees of the facing vector.
                    if(dot * dot < dist / 2)
                        continue;
                    if(dist < best_dist)
                    {
                        best_dist = dist;
                        best_wx = nodes[i].wx;
                        best_wy = nodes[i].wy;
                        jump_found = true;
                    }
                }
                if(jump_found)
                {
                    dust.set_visible(false);
                    jump_from_x = lx;
                    jump_from_y = ly;
                    jump_to_x = bn::fixed(best_wx);
                    jump_to_y = bn::fixed(best_wy);
                    jump_t = JUMP_DURATION;
                    int jdx = best_wx - px0;
                    int jdy = best_wy - py0;
                    int adx = jdx < 0 ? -jdx : jdx;
                    int ady = jdy < 0 ? -jdy : jdy;
                    if(adx >= ady)
                        dir = (jdx >= 0) ? Facing::RIGHT : Facing::LEFT;
                    else
                        dir = (jdy >= 0) ? Facing::DOWN : Facing::UP;
                }
            }

            // Apply smooth jump arc or normal sprite positioning.
            if(jump_t > 0)
            {
                bn::fixed t = bn::fixed(JUMP_DURATION - jump_t) / bn::fixed(JUMP_DURATION);
                bn::fixed ease = t * (bn::fixed(2) - t);
                lx = jump_from_x + (jump_to_x - jump_from_x) * ease;
                ly = jump_from_y + (jump_to_y - jump_from_y) * ease;
                bn::fixed hop = bn::fixed(4) * t * (bn::fixed(1) - t) * bn::fixed(30);
                luffy.set_position(lx, ly - hop);
                luffy_sh.set_position(lx, ly - hop + 13);
                luffy_sh.set_z_order(200);
                if(--jump_t == 0)
                {
                    lx = jump_to_x;
                    ly = jump_to_y;
                    luffy.set_position(lx, ly);
                    luffy_sh.set_position(lx, ly + 13);
                }
            }
            else
            {
                luffy.set_position(lx, ly);
            }
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);
            if(is_fmi_subzone || zone_id == 1 || zone_id == 2)
            {
                const int p_min_y = is_fmi_subzone ? -32 : ((zone_id == 1) ? -68 : -108);
                const int p_span  = is_fmi_subzone ? 124 : ((zone_id == 1) ? 136 : 216);
                auto apply_persp = [&](bn::sprite_ptr& spr) {
                    int sc64 = 40 + ((spr.y().integer() - p_min_y) * 24) / p_span;
                    if(sc64 < 40) sc64 = 40;
                    if(sc64 > 64) sc64 = 64;
                    bn::fixed sc = bn::fixed(sc64) / bn::fixed(64);
                    spr.set_scale(sc, sc);
                    spr.set_y(spr.y() + bn::fixed((64 - sc64) * 13) / bn::fixed(64));
                };
                apply_persp(luffy);
                apply_persp(zoro);
                if(prog.nami_joined) apply_persp(nami);
                if(prog.usopp_joined) apply_persp(usopp);
                if(prog.sanji_joined) apply_persp(sanji);
            }

            const int feet_x = px.integer();
            const int feet_y = (py + 11).integer();

            // [R] Return to Sea / New World Chart (or strictly bottom edge of southern Main Entrance tunnel y >= 225)
            bool z1_arch_walk = (zone_id == 1 && !is_fmi_subzone && feet_x >= -32 && feet_x <= 32 && feet_y >= 56);
            bool z1_arch_btn  = (z1_arch_walk && bn::keypad::a_pressed());

            // Evaluate walk-in warp zones for the current zone so warp_armed only latches
            // AFTER warp_cooldown expires AND the player is completely outside every warp trigger.
            bool in_walk_warp = z1_arch_walk;
            if(zone_id == 1)
            {
                in_walk_warp = in_walk_warp ||
                    (!is_fmi_subzone && feet_x >= -76 && feet_x <= -34 && feet_y >= -46 && feet_y <= -10) ||
                    (!is_fmi_subzone && feet_x >= -24 && feet_x <= 24 && feet_y >= -72 && feet_y <= -38);
            }
            else if(zone_id == 2)
            {
                if(is_z2_subzone)
                {
                    in_walk_warp = in_walk_warp || (py.integer() >= 104);
                }
                else
                {
                    in_walk_warp = in_walk_warp ||
                        (feet_x >= -28 && feet_x <= 28 && feet_y >= 104) ||
                        (feet_x >= 72 && feet_x <= 108 && feet_y >= 16 && feet_y <= 56) ||
                        (feet_x >= 0 && feet_x <= 48 && feet_y >= -64 && feet_y <= -24) ||
                        (feet_x >= -96 && feet_x <= -40 && feet_y >= -64 && feet_y <= -16);
                }
            }
            else if(zone_id == 3)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -224 && feet_y >= -24 && feet_y <= 68);
            }
            else if(zone_id == 4)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -136 && feet_y >= 132) ||
                    (feet_x >= 68 && feet_x <= 148 && feet_y >= 220);
            }
            else if(zone_id == 5)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -184 && feet_y >= 212) ||
                    (feet_x >= 220 && feet_y >= -76 && feet_y <= -44) ||
                    (feet_x <= -204 && feet_y >= -184 && feet_y <= -152) ||
                    (feet_x >= -110 && feet_x <= -90 && feet_y >= 90 && feet_y <= 110);
            }
            else if(zone_id == 6)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x >= -74 && feet_x <= -54 && feet_y >= 69 && feet_y <= 89);
            }
            if(warp_cooldown == 0 && !in_walk_warp)
            {
                warp_armed = true;
            }

            if(fmi_new_zone == 0 && dialog_cooldown == 0 && (bn::keypad::r_pressed() || z1_arch_btn || (warp_armed && z1_arch_walk)))
            {
                show_hud("BOARDING SHIP...",
                         prog.new_world_mode ? "Returning to New World Chart!" : "Sailing from Fish-Man Island!",
                         false);
                wait_frames(20);
                set_sea_spawn_near_island(prog, 23, 165, 64);
                fade_out(6);
                return prog.new_world_mode ? GameState::WORLD_SEA_CHART : GameState::EAST_BLUE_SAILING;
            }

            // Inter-Zone Warps (walk-in requires warp_armed; [A] at bubble tubes/portals requires warp_cooldown == 0)
            if(warp_cooldown == 0)
            {
                auto do_warp = [&](const char* title, const char* subtitle, int entry_slot, GameState target) -> GameState {
                    show_hud(title, subtitle, false);
                    wait_frames(14);
                    prog.fmi_entry_slot = entry_slot;
                    fade_out(6);
                    return target;
                };

                if(fmi_new_zone == 16)
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("MERMAID COVE", "Returning to Mermaid Cove...", 13, GameState::FMI_ZONE2_EXPLORE);
                    if(warp_armed && feet_x >= 72 && py.integer() <= -20)
                        return do_warp("GROVERLY HILLS", "Heading to Groverly Hills...", 17, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 17)
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("RYUGU PALACE", "Returning to Ryugu Palace...", 16, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && feet_x >= 72 && py.integer() <= -20)
                        return do_warp("CANDY FACTORY TOWN", "Heading to Candy Factory Town...", 18, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 18)
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("GROVERLY HILLS", "Returning to Groverly Hills...", 17, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && py.integer() <= -56)
                        return do_warp("GYONCORDE PLAZA", "Entering Hody Arena...", 21, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 19)
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("RING STRUCTURE", "Returning to Ring Structure...", 9, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && py.integer() <= -56)
                        return do_warp("ARK NOAH", "Approaching Ark of Promise...", 20, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 20)
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("SEA FOREST", "Returning to Sea Forest...", 19, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && py.integer() <= -56)
                        return do_warp("GYONCORDE PLAZA", "Heading to Gyoncorde Plaza...", 21, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 21)
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("CANDY FACTORY TOWN", "Returning to Candy Factory Town...", 18, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(zone_id == 1)
                {
                    if(is_fmi_entrance && py.integer() >= 104)
                        return do_warp("GYONCORDE PLAZA", "Returning to Fish-Man Island...", 6, GameState::FMI_ZONE1_EXPLORE);
                    if(is_fmi_entrance && py.integer() <= 38)
                        return do_warp("RING STRUCTURE", "Entering the Ring Structure...", 7, GameState::FMI_ZONE1_EXPLORE);
                    if(is_fmi_sbz2 && py.integer() >= 104)
                        return do_warp("ENTRANCE GATE", "Returning to Entrance Gate...", 8, GameState::FMI_ZONE1_EXPLORE);
                    if(is_fmi_sbz2 && px.integer() >= 36 && py.integer() <= -18)
                        return do_warp("SEA FOREST", "Climbing Ring stairs to Sea Forest...", 19, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && !is_fmi_subzone && feet_x >= -76 && feet_x <= -34 && feet_y >= -46 && feet_y <= -10)
                        return do_warp("CORAL HILLS & COVE", "Entering Fish-Man Zone 2...", 0, GameState::FMI_ZONE2_EXPLORE);
                    if(warp_armed && feet_x >= 220 && feet_y >= -96 && feet_y <= -24)
                        return do_warp("WATERWHEEL & FOREST", "Entering Fish-Man Zone 3...", 0, GameState::FMI_ZONE3_EXPLORE);
                    if(warp_armed && !is_fmi_subzone && feet_x >= -24 && feet_x <= 24 && feet_y >= -72 && feet_y <= -38)
                        return do_warp("ENTRANCE SUB-ZONE", "Entering Fish-Man Island entrance...", 5, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(zone_id == 2)
                {
                    if(is_z2_plaza && warp_armed && py.integer() >= 104)
                        return do_warp("MERMAID COVE", "Returning to Mermaid Cove...", 11, GameState::FMI_ZONE2_EXPLORE);
                    if(is_z2_tube && warp_armed && py.integer() >= 104)
                        return do_warp("MERMAID COVE", "Returning to Mermaid Cove...", 13, GameState::FMI_ZONE2_EXPLORE);
                    if(is_z2_coral && warp_armed && py.integer() >= 104)
                        return do_warp("MERMAID COVE", "Returning to Mermaid Cove...", 15, GameState::FMI_ZONE2_EXPLORE);
                    if(!is_z2_subzone && warp_armed && feet_x >= -28 && feet_x <= 28 && feet_y >= 104)
                        return do_warp("GYONCORDE PLAZA", "Returning to Fish-Man Zone 1...", 1, GameState::FMI_ZONE1_EXPLORE);
                    if(!is_z2_subzone && warp_armed && feet_x >= 72 && feet_x <= 108 && feet_y >= 16 && feet_y <= 56)
                        return do_warp("PLAZA PATH", "Entering Plaza Bridge...", 10, GameState::FMI_ZONE2_EXPLORE);
                    if(!is_z2_subzone && warp_armed && feet_x >= 0 && feet_x <= 48 && feet_y >= -64 && feet_y <= -24)
                        return do_warp("RYUGU TUBE", "Entering Ryugu Bubble Tube...", 12, GameState::FMI_ZONE2_EXPLORE);
                    if(!is_z2_subzone && warp_armed && feet_x >= -96 && feet_x <= -40 && feet_y >= -64 && feet_y <= -16)
                        return do_warp("CORAL HILLS", "Ascending to Coral Hills...", 14, GameState::FMI_ZONE2_EXPLORE);
                }
                else if(fmi_new_zone == 16) // Ryugu Palace -> Groverly Hills / Mermaid Cove
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("MERMAID COVE", "Returning to Mermaid Cove...", 13, GameState::FMI_ZONE2_EXPLORE);
                    if(warp_armed && feet_x >= 72 && py.integer() <= -20)
                        return do_warp("GROVERLY HILLS", "Heading to Groverly Hills...", 17, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 17) // Groverly Hills -> Cake Factory Town / Ryugu Palace
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("RYUGU PALACE", "Returning to Ryugu Palace...", 16, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && feet_x >= 72 && py.integer() <= -20)
                        return do_warp("CANDY FACTORY TOWN", "Heading to Candy Factory Town...", 18, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 18) // Candy Factory Town -> Gynoclaude Plaza / Groverly Hills
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("GROVERLY HILLS", "Returning to Groverly Hills...", 17, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && py.integer() <= -56)
                        return do_warp("GYONCORDE PLAZA", "Entering Hody Arena...", 21, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 19) // Sea Forest -> Noah / Ring Structure
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("RING STRUCTURE", "Returning to Ring Structure...", 9, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && py.integer() <= -56)
                        return do_warp("ARK NOAH", "Approaching Ark of Promise...", 20, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 20) // Noah -> Gynoclaude Plaza / Sea Forest
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("SEA FOREST", "Returning to Sea Forest...", 19, GameState::FMI_ZONE1_EXPLORE);
                    if(warp_armed && py.integer() <= -56)
                        return do_warp("GYONCORDE PLAZA", "Heading to Gyoncorde Plaza...", 21, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(fmi_new_zone == 21) // Gynoclaude Plaza -> Candy Factory Town
                {
                    if(warp_armed && py.integer() >= 104)
                        return do_warp("CANDY FACTORY TOWN", "Returning to Candy Factory Town...", 18, GameState::FMI_ZONE1_EXPLORE);
                }
                else if(zone_id == 4)
                {
                    bool portal_exit = (warp_armed && feet_x <= -136 && feet_y >= 132) ||
                                       (bn::keypad::a_pressed() && abs_fx(bn::fixed(feet_x - (-140))) <= 26 && abs_fx(bn::fixed(feet_y - 148)) <= 24);
                    if(portal_exit)
                    {
                        if(prog.fmi_palace_return_zone == 2)
                            return do_warp("CORAL HILLS & COVE", "Descending to Fish-Man Zone 2...", 3, GameState::FMI_ZONE2_EXPLORE);
                        return do_warp("GYONCORDE PLAZA", "Descending to Fish-Man Zone 1...", 3, GameState::FMI_ZONE1_EXPLORE);
                    }
                }
                else if(zone_id == 5)
                {
                    bool to_zone2 = (warp_armed && feet_x >= -184 && feet_x <= -176 && feet_y >= 228 && feet_y <= 240);
                    if(to_zone2)
                        return do_warp("SHELL HOUSES", "Returning to Fish-Man Zone 2...", 5, GameState::FMI_ZONE2_EXPLORE);
                }
                else if(zone_id == 6)
                {
                    if(warp_armed && feet_x >= -74 && feet_x <= -54 && feet_y >= 69 && feet_y <= 89)
                        return do_warp("MUSHROOM HOUSE", "Returning to Fish-Man Zone 2...", 4, GameState::FMI_ZONE2_EXPLORE);
                }
            }

            // [A] Landmark inspection
            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                int best_lm = -1;
                int best_d2 = 38 * 38;
                for(int i = 0; i < lm_count; ++i)
                {
                    int ldx = feet_x - lms[i].x;
                    int ldy = feet_y - lms[i].y;
                    int d2 = ldx * ldx + ldy * ldy;
                    if(d2 < best_d2)
                    {
                        best_d2 = d2;
                        best_lm = i;
                    }
                }
                if(best_lm >= 0)
                {
                    bool show_p = (prog.active_char == 0);
                    set_portrait(portrait, show_p ? 0 : -1);
                    show_hud(lms[best_lm].title, lms[best_lm].desc, show_p);
                    dialog_open = true;
                    dialog_cooldown = 14;
                }
            }
        }
    }

    // =========================================================================
    // PUNK HAZARD ARRIVAL CUTSCENE (FULL MACRO 512x512 OVERVIEW PAN!)
    // - Displays full quantized Punk Hazard map (bg_punk_hazard_512)
    // - Smooth pan across the Blazing Volcanoes, Central Lake & Caesar's Frozen Lab
    // - Skippable anytime with [A] or [START], then fades smoothly into Zone 1
    // =========================================================================
    GameState run_ph_arrival_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        const bn::fixed start_x(78);
        const bn::fixed start_y(-92);
        const bn::fixed end_x(-76);
        const bn::fixed end_y(84);
        bn::camera_ptr cam = bn::camera_ptr::create(start_x, start_y);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_punk_hazard_512.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(true);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_bg_priority(0);
        portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        text_gen.set_left_alignment();
        text_gen.generate(-74, 50, "PUNK HAZARD!", hud);
        text_gen.generate(-74, 64, "Fire & Ice! [A/START]:Skip", hud);

        fade_in(8);
        const int pan_frames = 140;
        const int hold_frames = 55;
        for(int f = 0; f < pan_frames + hold_frames; ++f)
        {
            bn::core::update();
            motes.update(f);

            int pf = (f < pan_frames) ? f : pan_frames;
            bn::fixed t = bn::fixed(pf) / bn::fixed(pan_frames);
            bn::fixed cx = start_x + (end_x - start_x) * t;
            bn::fixed cy = start_y + (end_y - start_y) * t;
                        cam.set_position(cx, cy);

            if(f >= 12 && (bn::keypad::a_pressed() || bn::keypad::start_pressed()))
            {
                break;
            }
        }

        prog.ph_entry_slot = 0;
        prog.ph_g5_return_zone = 3;
        fade_out(8);
        return GameState::PH_ZONE1_EXPLORE;
    }

    // =========================================================================
    // NEW WORLD ISLAND 2: PUNK HAZARD — 5 CONNECTED 512x512 HYBRID ZONES!
    // - Zone 1 (bg_ph_zone1_burning_factory): Burning Lands & Ruined Factory
    // - Zone 2 (bg_ph_zone2_central_lake):    Central Lake & Broken Bridges
    // - Zone 3 (bg_ph_zone3_caesar_lab):      Caesar Clown's Research Lab
    // - Zone 4 (bg_ph_zone4_frozen_peaks):    Frozen Peaks & Shinokuni Crater
    // - Zone 5 (bg_ph_zone5_g5_shipwreck):    Marine G-5 Frozen Shipwreck Coast
    // - Every zone: 960 BG + <=160 FG <= 1,120/1,216 cap, 9 banks (144c), 11x9 BFS
    // =========================================================================
    GameState run_ph_zone_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog, int zone_id)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        const unsigned long long (&coll)[64] =
            (zone_id == 1) ? COLL_PH_ZONE1 :
            ((zone_id == 2) ? COLL_PH_ZONE2 :
            ((zone_id == 3) ? COLL_PH_ZONE3 :
            ((zone_id == 4) ? COLL_PH_ZONE4 : COLL_PH_ZONE5)));

        int spawn_wx = PH_Z1_MAIN_WX;
        int spawn_wy = PH_Z1_MAIN_WY;
        Facing dir = Facing::UP;
        if(zone_id == 1)
        {
            if(prog.ph_entry_slot == 1) { spawn_wx = PH_Z1_EAST_WX; spawn_wy = PH_Z1_EAST_WY; dir = Facing::LEFT; }
            else { spawn_wx = PH_Z1_MAIN_WX; spawn_wy = PH_Z1_MAIN_WY; dir = Facing::UP; }
        }
        else if(zone_id == 2)
        {
            if(prog.ph_entry_slot == 1) { spawn_wx = PH_Z2_NE_WX; spawn_wy = PH_Z2_NE_WY; dir = Facing::DOWN; }
            else { spawn_wx = PH_Z2_WEST_WX; spawn_wy = PH_Z2_WEST_WY; dir = Facing::RIGHT; }
        }
        else if(zone_id == 3)
        {
            if(prog.ph_entry_slot == 1) { spawn_wx = PH_Z3_NW_WX; spawn_wy = PH_Z3_NW_WY; dir = Facing::RIGHT; }
            else if(prog.ph_entry_slot == 2) { spawn_wx = PH_Z3_EAST_WX; spawn_wy = PH_Z3_EAST_WY; dir = Facing::LEFT; }
            else { spawn_wx = PH_Z3_SOUTH_WX; spawn_wy = PH_Z3_SOUTH_WY; dir = Facing::UP; }
        }
        else if(zone_id == 4)
        {
            if(prog.ph_entry_slot == 1) { spawn_wx = PH_Z4_EAST_WX; spawn_wy = PH_Z4_EAST_WY; dir = Facing::LEFT; }
            else { spawn_wx = PH_Z4_SOUTH_WX; spawn_wy = PH_Z4_SOUTH_WY; dir = Facing::UP; }
        }
        else
        {
            spawn_wx = PH_Z5_GATE_WX; spawn_wy = PH_Z5_GATE_WY; dir = Facing::DOWN;
        }

        bn::fixed lx = bn::fixed(spawn_wx);
        bn::fixed ly = bn::fixed(spawn_wy);
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_64(coll, lx, ly, zx, zy, 1);
        place_crew_safe_64(coll, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_64(coll, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_64(coll, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(PH_CAM_MIN_X), bn::fixed(PH_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(PH_CAM_MIN_Y), bn::fixed(PH_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        const bn::regular_bg_item& bg_item =
            (zone_id == 1) ? bn::regular_bg_items::bg_ph_zone1_burning_factory :
            ((zone_id == 2) ? bn::regular_bg_items::bg_ph_zone2_central_lake :
            ((zone_id == 3) ? bn::regular_bg_items::bg_ph_zone3_caesar_lab :
            ((zone_id == 4) ? bn::regular_bg_items::bg_ph_zone4_frozen_peaks :
                              bn::regular_bg_items::bg_ph_zone5_g5_shipwreck)));
        const bn::regular_bg_item& fg_item =
            (zone_id == 1) ? bn::regular_bg_items::bg_ph_zone1_burning_factory_fg :
            ((zone_id == 2) ? bn::regular_bg_items::bg_ph_zone2_central_lake_fg :
            ((zone_id == 3) ? bn::regular_bg_items::bg_ph_zone3_caesar_lab_fg :
            ((zone_id == 4) ? bn::regular_bg_items::bg_ph_zone4_frozen_peaks_fg :
                              bn::regular_bg_items::bg_ph_zone5_g5_shipwreck_fg)));

        bn::regular_bg_ptr bg = bg_item.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);

        bn::regular_bg_ptr bg_fg = fg_item.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);
        ExitSignifiers exit_pins;
        {
            static constexpr ExitPinDef Z1_PINS[] = { {-168, 224, true}, {228, -62, false} };
            static constexpr ExitPinDef Z2_PINS[] = { {-232, 6, false}, {128, -228, false} };
            static constexpr ExitPinDef Z3_PINS[] = { {0, 224, false}, {-232, -34, false}, {228, -50, false} };
            static constexpr ExitPinDef Z4_PINS[] = { {18, 224, false}, {184, 112, false} };
            static constexpr ExitPinDef Z5_PINS[] = { {-180, -152, false} };
            if(zone_id == 1) exit_pins.init(Z1_PINS, 2, cam);
            else if(zone_id == 2) exit_pins.init(Z2_PINS, 2, cam);
            else if(zone_id == 3) exit_pins.init(Z3_PINS, 3, cam);
            else if(zone_id == 4) exit_pins.init(Z4_PINS, 2, cam);
            else exit_pins.init(Z5_PINS, 1, cam);
        }

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[12] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &dust, &vfx
        };
        for(int i = 0; i < 12; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        luffy_sh.set_z_order(200);
        zoro_sh.set_z_order(200);
        nami_sh.set_z_order(200);
        usopp_sh.set_z_order(200);
        sanji_sh.set_z_order(200);
        dust.set_z_order(200);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo lm_z1[7] = {
            { -164,  228, "BURNING LANDS ENTRY:", "Walk south or [R] for Chart!"   },
            { -124,  188, "BASALT ENTRY STAIRS:", "Scorched road from Akainu!"     },
            {  -60,  -20, "RUINED FACTORY:",      "Vegapunk's abandoned works!"    },
            {   92,  -92, "MAGMA PIPE BRIDGE:",   "Overhead ducts & lava river!"   },
            {  148, -196, "NE VOLCANIC RIDGE:",   "Smoldering northern ledges!"    },
            {  228,  -44, "EAST BRIDGE -> Z2:",   "Crossing to the Central Lake!"  },
            {  156,  156, "SE MAGMA OVERLOOK:",   "Molten falls & obsidian!"       }
        };
        const LandmarkInfo lm_z2[7] = {
            { -236,   20, "WEST BANK -> ZONE 1:", "Back to Burning Factory!"       },
            { -148,  -92, "BROKEN PIPE BRIDGE:",  "Severed span over icy lake!"    },
            {  -28,   36, "CENTRAL STEEL BRIDGE:","Intact crossing: Fire to Ice!"  },
            {  172,   36, "ICE COAST WATCHTOWER:","Frozen timber sentry post!"     },
            {  100,  -92, "BROKEN SPAN (EAST):",  "Impassable gap across lake!"    },
            {  124, -228, "NE TRAIL -> ZONE 3:",  "Path to Caesar's Research Lab!" },
            {  140,  132, "SE ICE CLIFF LANDING:","Drift ice along the coast!"     }
        };
        const LandmarkInfo lm_z3[6] = {
            {    4,  228, "LAB FRONT GATE -> Z2:","Back to Central Lake!"          },
            {    4,  100, "RESEARCH COURTYARD:",  "Caesar Clown's facility!"       },
            {    4,   68, "MAIN LAB COMPOUND:",   "Reinforced dome & gas ducts!"   },
            { -172,   36, "SW GUARD WATCHTOWER:", "Frozen perimeter sentry!"       },
            { -236,  -36, "NW PASS -> ZONE 4:",   "Trail to Frozen Peaks!"         },
            {  228,  -44, "EAST BRIDGE -> Z5:",   "Route to G-5 Shipwreck Coast!"  }
        };
        const LandmarkInfo lm_z4[6] = {
            {   12,  228, "SOUTH TRAIL -> Z3:",   "Back to Caesar's Lab!"          },
            {   20,  108, "CHASM FOOTBRIDGE:",    "Suspended over glacial gorge!"  },
            { -132,   52, "RESEARCH OUTPOST:",    "Snowbound weather station!"     },
            {   12,  -20, "SHINOKUNI CRATER:",    "Toxic purple gas pit! Keep out!"},
            { -172, -116, "NW ROPE BRIDGE:",      "High alpine ridge crossing!"    },
            {  184,  112, "EAST CAVE -> ZONE 5:", "[A] to pass to G-5 Coast!"      }
        };
        const LandmarkInfo lm_z5[6] = {
            { -188, -164, "LAB REAR DOORWAY:",    "[A] to return to Lab / Peaks!"  },
            {  -84, -108, "LAB REAR SEA-GATE:",   "Open steel bulkhead entrance!"  },
            {  -52,  -84, "UPPER DOCK LANDING:",  "Frozen supply depot!"           },
            { -116,  116, "COASTAL ICE STAIRS:",  "Descending to G-5 landing!"     },
            {   60,   84, "WOODEN GANGPLANK:",    "Boarding the frozen warship!"   },
            {  140,   60, "G-5 MARINE WARSHIP:",  "Smoker & Tashigi's frozen ship!"}
        };
        const LandmarkInfo* lms =
            (zone_id == 1) ? lm_z1 :
            ((zone_id == 2) ? lm_z2 :
            ((zone_id == 3) ? lm_z3 :
            ((zone_id == 4) ? lm_z4 : lm_z5)));
        const int lm_count = (zone_id <= 2) ? 7 : 6;

        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0, warp_cooldown = 36;
        bool dialog_open = false;
        bool warp_armed = false;

        if(zone_id == 1 && prog.ph_entry_slot == 0)
        {
            set_portrait(portrait, 0);
            show_hud("BURNING LANDS (PH Z1)", "E:Lake -> Lab -> Peaks -> G-5 [R]:Sea", true);
            dialog_open = true;
            dialog_cooldown = 14;
        }

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            motes.update(tick);
            exit_pins.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;
            if(warp_cooldown > 0) --warp_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(20);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_64(coll, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_64(coll, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_64(coll, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_64(coll, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_64(coll, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 14 : (dir == Facing::LEFT ? -14 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 16 : (dir == Facing::UP ? -8 : 6);
            update_camera_512(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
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
                bn::fixed nx = clamp_fx(px + dx, bn::fixed(-248), bn::fixed(248));
                bn::fixed ny = clamp_fx(py + dy, bn::fixed(-248), bn::fixed(248));
                if(map_box_walkable(coll, nx.integer(), (py + 11).integer(), 5, 3)) px = nx;
                if(map_box_walkable(coll, px.integer(), (ny + 11).integer(), 5, 3)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            const int feet_x = px.integer();
            const int feet_y = (py + 11).integer();

            // [R] Return to Sea / New World Chart (or Zone 1 South Entry Edge y >= 225)
            bool z1_south_walk = (zone_id == 1 && feet_y >= 220 && feet_x >= -240 && feet_x <= -96);
            bool z1_south_btn  = (z1_south_walk && bn::keypad::a_pressed());

            bool in_walk_warp = z1_south_walk;
            if(zone_id == 1)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x >= 216 && feet_y >= -100 && feet_y <= -24);
            }
            else if(zone_id == 2)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -224 && feet_y >= -60 && feet_y <= 72) ||
                    (feet_x >= 80 && feet_x <= 176 && feet_y <= -220);
            }
            else if(zone_id == 3)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x >= -56 && feet_x <= 56 && feet_y >= 220) ||
                    (feet_x <= -224 && feet_y >= -80 && feet_y <= 12) ||
                    (feet_x >= 220 && feet_y >= -88 && feet_y <= -12);
            }
            else if(zone_id == 4)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x >= -36 && feet_x <= 72 && feet_y >= 220) ||
                    (feet_x >= 144 && feet_y >= 68 && feet_y <= 160);
            }
            else if(zone_id == 5)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -156 && feet_y <= -136);
            }
            if(warp_cooldown == 0 && !in_walk_warp)
            {
                warp_armed = true;
            }

            if(dialog_cooldown == 0 && (bn::keypad::r_pressed() || z1_south_btn || (warp_armed && z1_south_walk)))
            {
                show_hud("BOARDING SHIP...",
                         prog.new_world_mode ? "Returning to New World Chart!" : "Sailing from Punk Hazard!",
                         false);
                wait_frames(20);
                set_sea_spawn_near_island(prog, 24, 165, 64);
                fade_out(6);
                return prog.new_world_mode ? GameState::WORLD_SEA_CHART : GameState::EAST_BLUE_SAILING;
            }

            if(warp_cooldown == 0)
            {
                auto do_warp = [&](const char* title, const char* subtitle, int entry_slot, GameState target) -> GameState {
                    show_hud(title, subtitle, false);
                    wait_frames(14);
                    prog.ph_entry_slot = entry_slot;
                    fade_out(6);
                    return target;
                };

                if(zone_id == 1)
                {
                    if(warp_armed && feet_x >= 216 && feet_y >= -100 && feet_y <= -24)
                        return do_warp("CENTRAL LAKE", "Crossing to Punk Hazard Zone 2...", 0, GameState::PH_ZONE2_EXPLORE);
                }
                else if(zone_id == 2)
                {
                    if(warp_armed && feet_x <= -224 && feet_y >= -60 && feet_y <= 72)
                        return do_warp("BURNING FACTORY", "Returning to Punk Hazard Zone 1...", 1, GameState::PH_ZONE1_EXPLORE);
                    if(warp_armed && feet_x >= 80 && feet_x <= 176 && feet_y <= -220)
                        return do_warp("CAESAR'S LAB", "Approaching Punk Hazard Zone 3...", 0, GameState::PH_ZONE3_EXPLORE);
                }
                else if(zone_id == 3)
                {
                    if(warp_armed && feet_x >= -56 && feet_x <= 56 && feet_y >= 220)
                        return do_warp("CENTRAL LAKE", "Returning to Punk Hazard Zone 2...", 1, GameState::PH_ZONE2_EXPLORE);
                    if(warp_armed && feet_x <= -224 && feet_y >= -80 && feet_y <= 12)
                        return do_warp("FROZEN PEAKS", "Entering Shinokuni Zone 4...", 0, GameState::PH_ZONE4_EXPLORE);
                    if(warp_armed && feet_x >= 220 && feet_y >= -88 && feet_y <= -12)
                    {
                        prog.ph_g5_return_zone = 3;
                        return do_warp("G-5 SHIPWRECK COAST", "Heading to Rear Sea-Gate (Z5)...", 0, GameState::PH_ZONE5_EXPLORE);
                    }
                }
                else if(zone_id == 4)
                {
                    if(warp_armed && feet_x >= -36 && feet_x <= 72 && feet_y >= 220)
                        return do_warp("CAESAR'S LAB", "Returning to Punk Hazard Zone 3...", 1, GameState::PH_ZONE3_EXPLORE);
                    bool east_cave = (warp_armed && feet_x >= 144 && feet_y >= 68 && feet_y <= 160) ||
                                     (bn::keypad::a_pressed() && abs_fx(bn::fixed(feet_x - 184)) <= 24 && abs_fx(bn::fixed(feet_y - 112)) <= 24);
                    if(east_cave)
                    {
                        prog.ph_g5_return_zone = 4;
                        return do_warp("G-5 SHIPWRECK COAST", "Emerging at Rear Sea-Gate (Z5)...", 0, GameState::PH_ZONE5_EXPLORE);
                    }
                }
                else if(zone_id == 5)
                {
                    bool rear_gate = (warp_armed && feet_x <= -156 && feet_y <= -136) ||
                                     (bn::keypad::a_pressed() && abs_fx(bn::fixed(feet_x - (-188))) <= 28 && abs_fx(bn::fixed(feet_y - (-164))) <= 24);
                    if(rear_gate)
                    {
                        if(prog.ph_g5_return_zone == 4)
                            return do_warp("FROZEN PEAKS", "Returning to Punk Hazard Zone 4...", 1, GameState::PH_ZONE4_EXPLORE);
                        return do_warp("CAESAR'S LAB", "Returning to Punk Hazard Zone 3...", 2, GameState::PH_ZONE3_EXPLORE);
                    }
                }
            }

            // [A] Landmark inspection
            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                int best_lm = -1;
                int best_d2 = 38 * 38;
                for(int i = 0; i < lm_count; ++i)
                {
                    int ldx = feet_x - lms[i].x;
                    int ldy = feet_y - lms[i].y;
                    int d2 = ldx * ldx + ldy * ldy;
                    if(d2 < best_d2)
                    {
                        best_d2 = d2;
                        best_lm = i;
                    }
                }
                if(best_lm >= 0)
                {
                    bool show_p = (prog.active_char == 0);
                    set_portrait(portrait, show_p ? 0 : -1);
                    show_hud(lms[best_lm].title, lms[best_lm].desc, show_p);
                    dialog_open = true;
                    dialog_cooldown = 14;
                }
            }
        }
    }

    // =========================================================================
    // DRESSROSA ARRIVAL CUTSCENE (FULL MACRO 512x512 OVERVIEW PAN!)
    // - Displays cleaned quantized Dressrosa Kingdom overview (bg_dressrosa_512)
    // - Smooth pan from Green Bit & Royal Palace down to Sebio Harbor & Acacia
    // - Skippable anytime with [A] or [START], then fades smoothly into Zone 1
    // =========================================================================
    GameState run_dr_arrival_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        const bn::fixed start_x(72);
        const bn::fixed start_y(-96);
        const bn::fixed end_x(-58);
        const bn::fixed end_y(88);
        bn::camera_ptr cam = bn::camera_ptr::create(start_x, start_y);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_dressrosa_512.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(true);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_bg_priority(0);
        portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        text_gen.set_left_alignment();
        text_gen.generate(-74, 50, "DRESSROSA KINGDOM!", hud);
        text_gen.generate(-74, 64, "Passion & Toys! [A/START]:Skip", hud);

        fade_in(8);
        const int pan_frames = 140;
        const int hold_frames = 55;
        for(int f = 0; f < pan_frames + hold_frames; ++f)
        {
            bn::core::update();
            motes.update(f);

            int pf = (f < pan_frames) ? f : pan_frames;
            bn::fixed t = bn::fixed(pf) / bn::fixed(pan_frames);
            bn::fixed cx = start_x + (end_x - start_x) * t;
            bn::fixed cy = start_y + (end_y - start_y) * t;
            cam.set_position(cx, cy);

            if(f >= 12 && (bn::keypad::a_pressed() || bn::keypad::start_pressed()))
            {
                break;
            }
        }

        prog.dr_entry_slot = 0;
        fade_out(8);
        return GameState::DR_ZONE1_EXPLORE;
    }

    // =========================================================================
    // NEW WORLD ISLAND 3: DRESSROSA — 6 CONNECTED 512x512 HYBRID EXTERIOR ZONES!
    // - Zone 1 (bg_dr_zone1_sebio_acacia):    Sebio Harbor & Acacia Port Town
    // - Zone 2 (bg_dr_zone2_carta_primula):   Carta & Primula Canal District
    // - Zone 3 (bg_dr_zone3_colosseum_smile): Corrida Colosseum & Toy/SMILE Qtr
    // - Zone 4 (bg_dr_zone4_flower_hill):     Flower Hill & Upper Garden Ridge
    // - Zone 5 (bg_dr_zone5_kings_plateau):   King's Plateau & Royal Palace
    // - Zone 6 (bg_dr_zone6_green_bit):       Iron Bridge & Green Bit Jungle
    // - Every zone: 960 BG + <=160 FG <= 1,120/1,216 cap, 9 banks (144c), 11x9 BFS
    // =========================================================================
    GameState run_dr_zone_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog, int zone_id)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        const unsigned long long (&coll)[64] =
            (zone_id == 1) ? COLL_DR_ZONE1 :
            ((zone_id == 2) ? COLL_DR_ZONE2 :
            ((zone_id == 3) ? COLL_DR_ZONE3 :
            ((zone_id == 4) ? COLL_DR_ZONE4 :
            ((zone_id == 5) ? COLL_DR_ZONE5 : COLL_DR_ZONE6))));

        int spawn_wx = DR_Z1_MAIN_WX;
        int spawn_wy = DR_Z1_MAIN_WY;
        Facing dir = Facing::UP;
        if(zone_id == 1)
        {
            if(prog.dr_entry_slot == 1) { spawn_wx = DR_Z1_NW_WX; spawn_wy = DR_Z1_NW_WY; dir = Facing::DOWN; }
            else if(prog.dr_entry_slot == 2) { spawn_wx = DR_Z1_EAST_WX; spawn_wy = DR_Z1_EAST_WY; dir = Facing::LEFT; }
            else if(prog.dr_entry_slot == 3) { spawn_wx = DR_Z1_NE_WX; spawn_wy = DR_Z1_NE_WY; dir = Facing::DOWN; }
            else { spawn_wx = DR_Z1_MAIN_WX; spawn_wy = DR_Z1_MAIN_WY; dir = Facing::UP; }
        }
        else if(zone_id == 2)
        {
            if(prog.dr_entry_slot == 1) { spawn_wx = DR_Z2_NE_WX; spawn_wy = DR_Z2_NE_WY; dir = Facing::DOWN; }
            else if(prog.dr_entry_slot == 2) { spawn_wx = DR_Z2_EAST_WX; spawn_wy = DR_Z2_EAST_WY; dir = Facing::LEFT; }
            else { spawn_wx = DR_Z2_SOUTH_WX; spawn_wy = DR_Z2_SOUTH_WY; dir = Facing::UP; }
        }
        else if(zone_id == 3)
        {
            if(prog.dr_entry_slot == 1) { spawn_wx = DR_Z3_NW_WX; spawn_wy = DR_Z3_NW_WY; dir = Facing::RIGHT; }
            else if(prog.dr_entry_slot == 2) { spawn_wx = DR_Z3_NORTH_WX; spawn_wy = DR_Z3_NORTH_WY; dir = Facing::DOWN; }
            else { spawn_wx = DR_Z3_SOUTH_WX; spawn_wy = DR_Z3_SOUTH_WY; dir = Facing::UP; }
        }
        else if(zone_id == 4)
        {
            if(prog.dr_entry_slot == 1) { spawn_wx = DR_Z4_EAST_WX; spawn_wy = DR_Z4_EAST_WY; dir = Facing::LEFT; }
            else { spawn_wx = DR_Z4_SOUTH_WX; spawn_wy = DR_Z4_SOUTH_WY; dir = Facing::UP; }
        }
        else if(zone_id == 5)
        {
            if(prog.dr_entry_slot == 1) { spawn_wx = DR_Z5_WEST_WX; spawn_wy = DR_Z5_WEST_WY; dir = Facing::RIGHT; }
            else if(prog.dr_entry_slot == 2) { spawn_wx = DR_Z5_SE_WX; spawn_wy = DR_Z5_SE_WY; dir = Facing::LEFT; }
            else { spawn_wx = DR_Z5_SOUTH_WX; spawn_wy = DR_Z5_SOUTH_WY; dir = Facing::UP; }
        }
        else
        {
            spawn_wx = DR_Z6_SW_WX; spawn_wy = DR_Z6_SW_WY; dir = Facing::UP;
        }

        bn::fixed lx = bn::fixed(spawn_wx);
        bn::fixed ly = bn::fixed(spawn_wy);
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_64(coll, lx, ly, zx, zy, 1);
        place_crew_safe_64(coll, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_64(coll, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_64(coll, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(DR_CAM_MIN_X), bn::fixed(DR_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(DR_CAM_MIN_Y), bn::fixed(DR_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        const bn::regular_bg_item& bg_item =
            (zone_id == 1) ? bn::regular_bg_items::bg_dr_zone1_sebio_acacia :
            ((zone_id == 2) ? bn::regular_bg_items::bg_dr_zone2_carta_primula :
            ((zone_id == 3) ? bn::regular_bg_items::bg_dr_zone3_colosseum_smile :
            ((zone_id == 4) ? bn::regular_bg_items::bg_dr_zone4_flower_hill :
            ((zone_id == 5) ? bn::regular_bg_items::bg_dr_zone5_kings_plateau :
                              bn::regular_bg_items::bg_dr_zone6_green_bit))));
        const bn::regular_bg_item& fg_item =
            (zone_id == 1) ? bn::regular_bg_items::bg_dr_zone1_sebio_acacia_fg :
            ((zone_id == 2) ? bn::regular_bg_items::bg_dr_zone2_carta_primula_fg :
            ((zone_id == 3) ? bn::regular_bg_items::bg_dr_zone3_colosseum_smile_fg :
            ((zone_id == 4) ? bn::regular_bg_items::bg_dr_zone4_flower_hill_fg :
            ((zone_id == 5) ? bn::regular_bg_items::bg_dr_zone5_kings_plateau_fg :
                              bn::regular_bg_items::bg_dr_zone6_green_bit_fg))));

        bn::regular_bg_ptr bg = bg_item.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);

        bn::regular_bg_ptr bg_fg = fg_item.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);
        ExitSignifiers exit_pins;
        {
            static constexpr ExitPinDef Z1_PINS[] = {
                {-140, 148, true}, {0, 204, true},
                {-120, -226, false}, {230, -28, false}, {168, -226, false}
            };
            static constexpr ExitPinDef Z2_PINS[] = { {156, 224, false}, {216, -210, false}, {230, 94, false} };
            static constexpr ExitPinDef Z3_PINS[] = { {-96, 224, false}, {-230, -180, false}, {-74, -228, false} };
            static constexpr ExitPinDef Z4_PINS[] = { {-108, 224, false}, {230, -50, false}, {212, 224, false} };
            static constexpr ExitPinDef Z5_PINS[] = { {-112, 224, false}, {-230, -110, false}, {230, 88, false} };
            static constexpr ExitPinDef Z6_PINS[] = { {-112, 224, false} };
            if(zone_id == 1) exit_pins.init(Z1_PINS, 5, cam);
            else if(zone_id == 2) exit_pins.init(Z2_PINS, 3, cam);
            else if(zone_id == 3) exit_pins.init(Z3_PINS, 3, cam);
            else if(zone_id == 4) exit_pins.init(Z4_PINS, 3, cam);
            else if(zone_id == 5) exit_pins.init(Z5_PINS, 3, cam);
            else exit_pins.init(Z6_PINS, 1, cam);
        }

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[12] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &dust, &vfx
        };
        for(int i = 0; i < 12; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        luffy_sh.set_z_order(200);
        zoro_sh.set_z_order(200);
        nami_sh.set_z_order(200);
        usopp_sh.set_z_order(200);
        sanji_sh.set_z_order(200);
        dust.set_z_order(200);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo lm_z1[7] = {
            { -132,  140, "SEBIO HARBOR PIER:",   "Walk to pier tip or [R] to sail!" },
            {    4,  196, "SEBIO STONE JETTY:",   "Departing Dressrosa Harbor!"      },
            {   36,   44, "SEBIO STONE ARCH:",    "Gateway into Acacia Port Town!"   },
            {   84,  -36, "ACACIA FOUNTAIN:",     "Living toys & flamenco square!"   },
            { -108, -228, "NW ROAD -> ZONE 2:",   "Carta & Primula Canal District!"  },
            {  236,  -76, "EAST AVE -> ZONE 3:",  "Corrida Colosseum & Toy House!"   },
            {  148, -228, "NE STAIRS -> ZONE 5:", "Climbing to King's Plateau!"      }
        };
        const LandmarkInfo lm_z2[6] = {
            {  164,  236, "SOUTH PLAZA -> Z1:",   "Back to Acacia & Sebio Harbor!"   },
            { -116,  -84, "CARTA FOUNTAIN SQ.:",  "Sunlit canals & pastel villas!"   },
            {   20, -140, "STONE AQUEDUCT:",      "High archways over Primula!"      },
            {  -60,   12, "PRIMULA CANAL BRIDGE:","Gondola waterways of Dressrosa!"  },
            {  212, -212, "NE PATH -> ZONE 4:",   "Climbing up to Flower Hill!"      },
            {  220,  116, "EAST STAIRS -> Z5:",   "Ascent toward Royal Palace!"      }
        };
        const LandmarkInfo lm_z3[6] = {
            { -132,  236, "SW ROAD -> ZONE 1:",   "Back to Acacia Port Town!"        },
            { -124,  196, "TOY HOUSE & SMILE:",   "Doflamingo's secret factory!"     },
            {   92,  -28, "CORRIDA COLOSSEUM:",   "Mera Mera no Mi tournament gate!" },
            {   92,   28, "COLOSSEUM PROMENADE:", "Gladiators gather outside!"       },
            { -220, -196, "NW PASS -> ZONE 5:",   "Cliff stairs to King's Plateau!"  },
            {  -76, -236, "NORTH BRIDGE -> Z6:",  "Route to Iron Bridge & Green Bit!"}
        };
        const LandmarkInfo lm_z4[7] = {
            { -156,  236, "SW TRAIL -> ZONE 2:",  "Back to Carta & Primula!"         },
            {   -4, -124, "FLOWER HILL COTTAGE:", "Kyros's sunflower hillside home!" },
            {  188, -180, "SUNFLOWER RIDGE:",     "Golden blooms overlooking town!"  },
            {  228,  -52, "EAST BRIDGE -> Z5:",   "Crossing to King's Plateau!"      },
            {   76,  148, "GARDEN FOUNTAIN:",     "Upper rose terrace & veranda!"    },
            {  196,  100, "ROSE PERGOLA:",        "Shaded vine trellis walkway!"     },
            {  220,  236, "SE STAIRS -> ZONE 5:", "Steps toward Royal Palace!"       }
        };
        const LandmarkInfo lm_z5[6] = {
            { -116,  236, "SOUTH STAIRS -> Z1:",  "Switchback descent to Acacia!"    },
            { -236, -108, "WEST BRIDGE -> Z4:",   "Across to Flower Hill!"           },
            {   36,  100, "RAMPART TERRACE:",     "Fortress walls of King's Plateau!"},
            {  -52,  -84, "PALACE COURTYARD:",    "Royal fountain & white pillars!"  },
            {   52, -140, "ROYAL PALACE DOORS:",  "Doflamingo's throne hall entry!"  },
            {  236,  132, "SE TUNNEL -> ZONE 3:", "Down to Corrida Colosseum!"       }
        };
        const LandmarkInfo lm_z6[6] = {
            { -116,  236, "SW STAIRS -> ZONE 3:", "Back to Dressrosa & Colosseum!"   },
            { -132,   92, "IRON BRIDGE GATE:",    "Steel span to Green Bit Island!"  },
            {  -12,   28, "IRON BRIDGE:",         "Watch for leaping Fighting Fish!" },
            {   92,  -76, "GREEN BIT JUNGLE:",    "Giant primeval forest canopy!"    },
            {    4, -100, "MOSSY LOG TRAIL:",     "Dense undergrowth of Green Bit!"  },
            {  220, -140, "TONTATTA RUINS:",      "Ancient dwarf kingdom entrance!"  }
        };
        const LandmarkInfo* lms =
            (zone_id == 1) ? lm_z1 :
            ((zone_id == 2) ? lm_z2 :
            ((zone_id == 3) ? lm_z3 :
            ((zone_id == 4) ? lm_z4 :
            ((zone_id == 5) ? lm_z5 : lm_z6))));
        const int lm_count = (zone_id == 1 || zone_id == 4) ? 7 : 6;

        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0, warp_cooldown = 36;
        bool dialog_open = false;
        bool warp_armed = false;

        if(zone_id == 1 && prog.dr_entry_slot == 0)
        {
            set_portrait(portrait, 0);
            show_hud("SEBIO HARBOR (DR Z1)", "NW:Carta E:Colosseum NE:Palace [R]:Sea", true);
            dialog_open = true;
            dialog_cooldown = 14;
        }

        fade_in(6);
        while(true)
        {
            bn::core::update();
            ++tick;
            motes.update(tick);
            exit_pins.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;
            if(warp_cooldown > 0) --warp_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(20);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_64(coll, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_64(coll, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_64(coll, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_64(coll, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_64(coll, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 14 : (dir == Facing::LEFT ? -14 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 16 : (dir == Facing::UP ? -8 : 6);
            update_camera_512(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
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
                bn::fixed nx = clamp_fx(px + dx, bn::fixed(-248), bn::fixed(248));
                bn::fixed ny = clamp_fx(py + dy, bn::fixed(-248), bn::fixed(248));
                if(map_box_walkable(coll, nx.integer(), (py + 11).integer(), 5, 3)) px = nx;
                if(map_box_walkable(coll, px.integer(), (ny + 11).integer(), 5, 3)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            const int feet_x = px.integer();
            const int feet_y = (py + 11).integer();

            // [R] Return to Sea / New World Chart (or Zone 1 Sebio Harbor Pier/Jetty Tips)
            bool z1_pier_walk = (zone_id == 1 && (
                (feet_x >= -172 && feet_x <= -108 && feet_y >= 136) ||
                (feet_x >= -36 && feet_x <= 36 && feet_y >= 192)));
            bool z1_pier_btn  = (z1_pier_walk && bn::keypad::a_pressed());

            bool in_walk_warp = z1_pier_walk;
            if(zone_id == 1)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -68 && feet_y <= -218) ||
                    (feet_x >= 220 && feet_y >= -116 && feet_y <= 64) ||
                    (feet_x >= 104 && feet_x <= 228 && feet_y <= -218);
            }
            else if(zone_id == 2)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x >= 100 && feet_y >= 218) ||
                    (feet_x >= 184 && feet_y <= -196) ||
                    (feet_x >= 216 && feet_y >= 28 && feet_y <= 160);
            }
            else if(zone_id == 3)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -36 && feet_y >= 218) ||
                    (feet_x <= -216 && feet_y <= -144) ||
                    (feet_x >= -128 && feet_x <= -20 && feet_y <= -220);
            }
            else if(zone_id == 4)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -52 && feet_y >= 218) ||
                    (feet_x >= 216 && feet_y >= -92 && feet_y <= -8) ||
                    (feet_x >= 176 && feet_y >= 218);
            }
            else if(zone_id == 5)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x >= -168 && feet_x <= -56 && feet_y >= 218) ||
                    (feet_x <= -220 && feet_y >= -152 && feet_y <= -68) ||
                    (feet_x >= 216 && feet_y >= 40 && feet_y <= 140);
            }
            else if(zone_id == 6)
            {
                in_walk_warp = in_walk_warp ||
                    (feet_x <= -48 && feet_y >= 218);
            }
            if(warp_cooldown == 0 && !in_walk_warp)
            {
                warp_armed = true;
            }

            if(dialog_cooldown == 0 && (bn::keypad::r_pressed() || z1_pier_btn || (warp_armed && z1_pier_walk)))
            {
                show_hud("BOARDING SHIP...",
                         prog.new_world_mode ? "Returning to New World Chart!" : "Sailing from Dressrosa!",
                         false);
                wait_frames(20);
                set_sea_spawn_near_island(prog, 25, 165, 64);
                fade_out(6);
                return prog.new_world_mode ? GameState::WORLD_SEA_CHART : GameState::EAST_BLUE_SAILING;
            }

            if(warp_cooldown == 0)
            {
                auto do_warp = [&](const char* title, const char* subtitle, int entry_slot, GameState target) -> GameState {
                    show_hud(title, subtitle, false);
                    wait_frames(14);
                    prog.dr_entry_slot = entry_slot;
                    fade_out(6);
                    return target;
                };

                if(zone_id == 1)
                {
                    if(warp_armed && feet_x <= -68 && feet_y <= -218)
                        return do_warp("CARTA & PRIMULA", "Entering Canal District (Z2)...", 0, GameState::DR_ZONE2_EXPLORE);
                    if(warp_armed && feet_x >= 220 && feet_y >= -116 && feet_y <= 64)
                        return do_warp("CORRIDA COLOSSEUM", "Entering Toy/SMILE Quarter (Z3)...", 0, GameState::DR_ZONE3_EXPLORE);
                    if(warp_armed && feet_x >= 104 && feet_x <= 228 && feet_y <= -218)
                        return do_warp("KING'S PLATEAU", "Climbing to Royal Palace (Z5)...", 0, GameState::DR_ZONE5_EXPLORE);
                }
                else if(zone_id == 2)
                {
                    if(warp_armed && feet_x >= 100 && feet_y >= 218)
                        return do_warp("SEBIO & ACACIA", "Returning to Dressrosa Zone 1...", 1, GameState::DR_ZONE1_EXPLORE);
                    if(warp_armed && feet_x >= 184 && feet_y <= -196)
                        return do_warp("FLOWER HILL", "Ascending to Sunflower Ridge (Z4)...", 0, GameState::DR_ZONE4_EXPLORE);
                    if(warp_armed && feet_x >= 216 && feet_y >= 28 && feet_y <= 160)
                        return do_warp("KING'S PLATEAU", "Climbing to Royal Palace (Z5)...", 0, GameState::DR_ZONE5_EXPLORE);
                }
                else if(zone_id == 3)
                {
                    if(warp_armed && feet_x <= -36 && feet_y >= 218)
                        return do_warp("SEBIO & ACACIA", "Returning to Dressrosa Zone 1...", 2, GameState::DR_ZONE1_EXPLORE);
                    if(warp_armed && feet_x <= -216 && feet_y <= -144)
                        return do_warp("KING'S PLATEAU", "Entering Royal Palace (Z5)...", 2, GameState::DR_ZONE5_EXPLORE);
                    if(warp_armed && feet_x >= -128 && feet_x <= -20 && feet_y <= -220)
                        return do_warp("IRON BRIDGE & GREEN BIT", "Crossing Sea Channel (Z6)...", 0, GameState::DR_ZONE6_EXPLORE);
                }
                else if(zone_id == 4)
                {
                    if(warp_armed && feet_x <= -52 && feet_y >= 218)
                        return do_warp("CARTA & PRIMULA", "Descending to Canal District (Z2)...", 1, GameState::DR_ZONE2_EXPLORE);
                    if(warp_armed && ((feet_x >= 216 && feet_y >= -92 && feet_y <= -8) || (feet_x >= 176 && feet_y >= 218)))
                        return do_warp("KING'S PLATEAU", "Crossing to Royal Palace (Z5)...", 1, GameState::DR_ZONE5_EXPLORE);
                }
                else if(zone_id == 5)
                {
                    if(warp_armed && feet_x >= -168 && feet_x <= -56 && feet_y >= 218)
                        return do_warp("SEBIO & ACACIA", "Descending to Acacia Town (Z1)...", 3, GameState::DR_ZONE1_EXPLORE);
                    if(warp_armed && feet_x <= -220 && feet_y >= -152 && feet_y <= -68)
                        return do_warp("FLOWER HILL", "Crossing to Sunflower Ridge (Z4)...", 1, GameState::DR_ZONE4_EXPLORE);
                    if(warp_armed && feet_x >= 216 && feet_y >= 40 && feet_y <= 140)
                        return do_warp("CORRIDA COLOSSEUM", "Descending to Colosseum (Z3)...", 1, GameState::DR_ZONE3_EXPLORE);
                }
                else if(zone_id == 6)
                {
                    if(warp_armed && feet_x <= -48 && feet_y >= 218)
                        return do_warp("CORRIDA COLOSSEUM", "Returning to Dressrosa (Z3)...", 2, GameState::DR_ZONE3_EXPLORE);
                }
            }

            // [A] Landmark inspection
            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                int best_lm = -1;
                int best_d2 = 38 * 38;
                for(int i = 0; i < lm_count; ++i)
                {
                    int ldx = feet_x - lms[i].x;
                    int ldy = feet_y - lms[i].y;
                    int d2 = ldx * ldx + ldy * ldy;
                    if(d2 < best_d2)
                    {
                        best_d2 = d2;
                        best_lm = i;
                    }
                }
                if(best_lm >= 0)
                {
                    bool show_p = (prog.active_char == 0);
                    set_portrait(portrait, show_p ? 0 : -1);
                    show_hud(lms[best_lm].title, lms[best_lm].desc, show_p);
                    dialog_open = true;
                    dialog_cooldown = 14;
                }
            }
        }
    }


    // =========================================================================
    // SHARED NEW WORLD ARRIVAL CUTSCENE (ZOU / WHOLE CAKE ISLAND / WANO / EGGHEAD)
    // =========================================================================
    GameState run_nw_arrival_cutscene(bn::sprite_text_generator& text_gen, WorldProgress& prog, int island_id)
    {
        bn::bg_palettes::set_fade_intensity(0);
        bn::sprite_palettes::set_fade_intensity(0);
        bn::bg_palettes::set_transparent_color(bn::color(4, 14, 24));

        const bn::regular_bg_item& bg_item =
            (island_id == 27) ? bn::regular_bg_items::bg_zou_512 :
            ((island_id == 28) ? bn::regular_bg_items::bg_wci_512 :
            ((island_id == 29) ? bn::regular_bg_items::bg_wano_512 :
            ((island_id == 31) ? bn::regular_bg_items::bg_elbaf_512 :
                                 bn::regular_bg_items::bg_egghead_512)));
        const char* title =
            (island_id == 27) ? "MOKOMO DUKEDOM - ZOU!" :
            ((island_id == 28) ? "WHOLE CAKE ISLAND!" :
            ((island_id == 29) ? "WANO COUNTRY!" :
            ((island_id == 31) ? "ELBAF ISLAND!" : "EGGHEAD ISLAND!")));
        const char* sub =
            (island_id == 27) ? "Atop Zunesha - Land of Minks" :
            ((island_id == 28) ? "Totto Land - Big Mom's Kingdom" :
            ((island_id == 29) ? "Land of Samurai & Onigashima" :
            ((island_id == 31) ? "Warland of Giants" : "Future Island - Egghead")));
        const GameState target =
            (island_id == 27) ? GameState::ZOU_ZONE1_EXPLORE :
            ((island_id == 28) ? GameState::WCI_ZONE1_EXPLORE :
            ((island_id == 29) ? GameState::WANO_ZONE1_EXPLORE :
            ((island_id == 31) ? GameState::ELBAF_ZONE1_EXPLORE :
                                 GameState::EGGHEAD_ZONE1_EXPLORE)));

        bn::camera_ptr cam = bn::camera_ptr::create(0, 72);
        bn::regular_bg_ptr bg = bg_item.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::vector<bn::sprite_ptr, 72> hud;
        text_gen.set_bg_priority(0);
        text_gen.set_z_order(-3000);
        text_gen.generate(-84, 50, title, hud);
        text_gen.generate(-92, 62, sub, hud);
        text_gen.generate(-68, 72, "[A/START] EXPLORE", hud);

        const int total_frames = 210;
        for(int f = 0; f < total_frames; ++f)
        {
            bn::fixed cy = bn::fixed(72) - (bn::fixed(144) * f) / total_frames;
            cam.set_position(0, cy);
            motes.update(f);
            bn::core::update();
            if(f >= 12 && (bn::keypad::a_pressed() || bn::keypad::start_pressed() || bn::keypad::b_pressed()))
                break;
        }
        fade_out(6);
        prog.nw_entry_slot = 0;
        return target;
    }

    struct NwWarpDef
    {
        int x0, y0, x1, y1;
        int pin_x, pin_y;
        bool is_sea;
        int entry_slot;
        GameState target;
        const char* title;
        const char* subtitle;
    };

    struct NwLmDef
    {
        int x, y;
        const char* title;
        const char* subtitle;
    };

    GameState run_nw_zone_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog, int island_id, int zone_id)
    {
        bn::bg_palettes::set_fade_intensity(0);
        bn::sprite_palettes::set_fade_intensity(0);
        bn::bg_palettes::set_transparent_color(bn::color(4, 14, 24));

        const unsigned long long* coll = COLL_ZOU_ZONE1;
        const bn::regular_bg_item* bg_item = &bn::regular_bg_items::bg_zou_zone1_main_gate;
        const bn::regular_bg_item* fg_item = &bn::regular_bg_items::bg_zou_zone1_main_gate_fg;
        const char* banner_title = "ZOU";
        const char* banner_sub   = "[A] Inspect  [L] Swap  [R] Chart";
        int sea_island_idx = 26;
        int spawn_wx = 0, spawn_wy = 120;
        Facing dir = Facing::UP;

        bn::vector<NwWarpDef, 6> warps;
        bn::vector<NwLmDef, 6> lms;

        if(island_id == 27) // ZOU (4 ZONES)
        {
            sea_island_idx = 26;
            if(zone_id == 1)
            {
                coll = COLL_ZOU_ZONE1;
                bg_item = &bn::regular_bg_items::bg_zou_zone1_main_gate;
                fg_item = &bn::regular_bg_items::bg_zou_zone1_main_gate_fg;
                banner_title = "ZOU Z1: MAIN GATE";
                spawn_wx = 0; spawn_wy = 120; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 192; spawn_wy = -88; dir = Facing::LEFT; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 12; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-32, 218, 24, 256, -4, 224, true, 0, GameState::WORLD_SEA_CHART, "BOARDING SHIP...", "Leaving Zou for New World!"});
                warps.push_back({216, -120, 256, -48, 228, -84, false, 1, GameState::ZOU_ZONE2_EXPLORE, "ANCIENT RUINS", "Entering Left Belly Forest (Z2)..."});
                warps.push_back({-28, -256, 60, -218, 16, -226, false, 0, GameState::ZOU_ZONE3_EXPLORE, "KURAU CITY", "Entering Claw City (Z3)..."});
                lms.push_back({-116, -88, "RIGHT BELLY FORTRESS", "Duke Inuarashi's fortified keep!"});
                lms.push_back({-4, 160, "MOKOMO MAIN GATE", "Walk south to return to the ship!"});
            }
            else if(zone_id == 2)
            {
                coll = COLL_ZOU_ZONE2;
                bg_item = &bn::regular_bg_items::bg_zou_zone2_ancient_ruins;
                fg_item = &bn::regular_bg_items::bg_zou_zone2_ancient_ruins_fg;
                banner_title = "ZOU Z2: ANCIENT RUINS";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -188; spawn_wy = -88; dir = Facing::RIGHT; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = -136; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-44, 218, 52, 256, 4, 224, false, 1, GameState::ZOU_ZONE1_EXPLORE, "MAIN GATE", "Returning to Zou Zone 1..."});
                warps.push_back({-256, -120, -216, -48, -228, -84, false, 1, GameState::ZOU_ZONE1_EXPLORE, "MAIN GATE", "Returning to Zou Zone 1..."});
                warps.push_back({-180, -256, -96, -218, -138, -226, false, 1, GameState::ZOU_ZONE4_EXPLORE, "WHALE FOREST", "Approaching Great Whale Tree (Z4)..."});
                lms.push_back({-12, 36, "AQUEDUCT STONE BRIDGE", "Rain-eruption canal crossing!"});
                lms.push_back({116, -44, "ANCIENT STONE TOWERS", "Millennia-old Mink watchtowers!"});
            }
            else if(zone_id == 3)
            {
                coll = COLL_ZOU_ZONE3;
                bg_item = &bn::regular_bg_items::bg_zou_zone3_kurau_city;
                fg_item = &bn::regular_bg_items::bg_zou_zone3_kurau_city_fg;
                banner_title = "ZOU Z3: KURAU CITY";
                spawn_wx = 4; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 4; spawn_wy = -184; dir = Facing::DOWN; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 180; spawn_wy = 4; dir = Facing::LEFT; }
                warps.push_back({-28, 218, 28, 256, 0, 224, false, 2, GameState::ZOU_ZONE1_EXPLORE, "MAIN GATE", "Heading south to Zou Zone 1..."});
                warps.push_back({-28, -256, 28, -218, 0, -226, false, 0, GameState::ZOU_ZONE4_EXPLORE, "WHALE TREE", "Entering Whale Forest (Z4)..."});
                warps.push_back({216, -28, 256, 36, 228, 4, false, 0, GameState::ZOU_ZONE2_EXPLORE, "ANCIENT RUINS", "Heading east to Zou Zone 2..."});
                lms.push_back({4, 68, "KURAU PYRAMID PLAZA", "Heart of the Mokomo Dukedom!"});
            }
            else
            {
                coll = COLL_ZOU_ZONE4;
                bg_item = &bn::regular_bg_items::bg_zou_zone4_whale_tree;
                fg_item = &bn::regular_bg_items::bg_zou_zone4_whale_tree_fg;
                banner_title = "ZOU Z4: WHALE TREE";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 188; spawn_wy = 136; dir = Facing::LEFT; }
                warps.push_back({-44, 218, 44, 256, 0, 224, false, 1, GameState::ZOU_ZONE3_EXPLORE, "KURAU CITY", "Returning to Kurau City (Z3)..."});
                warps.push_back({216, 88, 256, 184, 228, 136, false, 2, GameState::ZOU_ZONE2_EXPLORE, "ANCIENT RUINS", "Heading SE to Ancient Ruins (Z2)..."});
                lms.push_back({4, 24, "WHALE TREE ARCHWAY", "Road Poneglyph Shrine (Phase 1B)!"});
                lms.push_back({124, -20, "WHALE FOREST BRIDGE", "Master Nekomamushi's Guardians!"});
            }
        }
        else if(island_id == 28) // WHOLE CAKE ISLAND (5 ZONES)
        {
            sea_island_idx = 27;
            if(zone_id == 1)
            {
                coll = COLL_WCI_ZONE1;
                bg_item = &bn::regular_bg_items::bg_wci_zone1_sweet_city;
                fg_item = &bn::regular_bg_items::bg_wci_zone1_sweet_city_fg;
                banner_title = "WCI Z1: SWEET CITY";
                spawn_wx = -4; spawn_wy = 32; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -4; spawn_wy = -184; dir = Facing::DOWN; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 188; spawn_wy = -148; dir = Facing::LEFT; }
                warps.push_back({-212, 136, -120, 256, -164, 160, true, 0, GameState::WORLD_SEA_CHART, "BOARDING SHIP...", "Sailing from Whole Cake Island!"});
                warps.push_back({-48, 168, 64, 256, 8, 186, true, 0, GameState::WORLD_SEA_CHART, "BOARDING SHIP...", "Sailing from Whole Cake Island!"});
                warps.push_back({-52, -256, 36, -218, -8, -226, false, 0, GameState::WCI_ZONE2_EXPLORE, "SEDUCING WOODS", "Entering Seducing Woods (Z2)..."});
                warps.push_back({216, -172, 256, -116, 228, -144, false, 0, GameState::WCI_ZONE3_EXPLORE, "CREAM FALLS", "Heading to Biscuit Highlands (Z3)..."});
                lms.push_back({-4, -40, "CHOCOLATE AVENUE", "Edible roofs & caramel cobblestones!"});
            }
            else if(zone_id == 2)
            {
                coll = COLL_WCI_ZONE2;
                bg_item = &bn::regular_bg_items::bg_wci_zone2_seducing_woods;
                fg_item = &bn::regular_bg_items::bg_wci_zone2_seducing_woods_fg;
                banner_title = "WCI Z2: SEDUCING WOODS";
                spawn_wx = 92; spawn_wy = 164; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 84; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({24, 218, 176, 256, 100, 224, false, 1, GameState::WCI_ZONE1_EXPLORE, "SWEET CITY", "Returning to Sweet City (Z1)..."});
                warps.push_back({40, -256, 128, -218, 84, -226, false, 0, GameState::WCI_ZONE3_EXPLORE, "CREAM FALLS", "Climbing to Cream Falls (Z3)..."});
                lms.push_back({-92, 76, "MIRRO-WORLD CLEARING", "Brulee's Mirror Dimension (Phase 1B)!"});
                lms.push_back({-60, -92, "KINGBAUM", "Lord of the Seducing Woods!"});
            }
            else if(zone_id == 3)
            {
                coll = COLL_WCI_ZONE3;
                bg_item = &bn::regular_bg_items::bg_wci_zone3_cream_falls;
                fg_item = &bn::regular_bg_items::bg_wci_zone3_cream_falls_fg;
                banner_title = "WCI Z3: CREAM FALLS";
                spawn_wx = -112; spawn_wy = 164; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 128; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-176, 218, -32, 256, -104, 224, false, 1, GameState::WCI_ZONE2_EXPLORE, "SEDUCING WOODS", "Descending to Seducing Woods (Z2)..."});
                warps.push_back({72, -256, 192, -218, 132, -226, false, 0, GameState::WCI_ZONE4_EXPLORE, "TEA PARTY TERRACE", "Entering Wedding Cake Plaza (Z4)..."});
                lms.push_back({12, 116, "WAFER ARCH BRIDGE", "Whipped-cream falls & strawberry river!"});
            }
            else if(zone_id == 4)
            {
                coll = COLL_WCI_ZONE4;
                bg_item = &bn::regular_bg_items::bg_wci_zone4_tea_party;
                fg_item = &bn::regular_bg_items::bg_wci_zone4_tea_party_fg;
                banner_title = "WCI Z4: TEA PARTY";
                spawn_wx = -56; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -52; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-104, 218, -8, 256, -56, 224, false, 1, GameState::WCI_ZONE3_EXPLORE, "CREAM FALLS", "Returning to Cream Falls (Z3)..."});
                warps.push_back({-88, -256, -16, -218, -52, -226, false, 0, GameState::WCI_ZONE5_EXPLORE, "WHOLE CAKE CHATEAU", "Approaching Big Mom's Chateau (Z5)..."});
                lms.push_back({-52, -20, "WEDDING CAKE PLAZA", "Sanji & Pudding's Tea Party venue!"});
            }
            else
            {
                coll = COLL_WCI_ZONE5;
                bg_item = &bn::regular_bg_items::bg_wci_zone5_chateau;
                fg_item = &bn::regular_bg_items::bg_wci_zone5_chateau_fg;
                banner_title = "WCI Z5: CHATEAU";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                warps.push_back({-48, 218, 48, 256, 0, 224, false, 1, GameState::WCI_ZONE4_EXPLORE, "TEA PARTY", "Descending to Tea Party Terrace (Z4)..."});
                lms.push_back({0, -60, "WHOLE CAKE CHATEAU", "Big Mom's Throne Room (Phase 1B)!"});
            }
        }
        else if(island_id == 29) // WANO COUNTRY (8 ZONES)
        {
            sea_island_idx = 28;
            if(zone_id == 1)
            {
                coll = COLL_WANO_ZONE1;
                bg_item = &bn::regular_bg_items::bg_wano_zone1_kuri;
                fg_item = &bn::regular_bg_items::bg_wano_zone1_kuri_fg;
                banner_title = "WANO Z1: KURI";
                spawn_wx = 32; spawn_wy = 128; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 188; spawn_wy = 56; dir = Facing::LEFT; }
                warps.push_back({96, 218, 208, 256, 152, 224, true, 0, GameState::WORLD_SEA_CHART, "BOARDING SHIP...", "Sailing from Wano Country!"});
                warps.push_back({216, 16, 256, 104, 228, 60, false, 0, GameState::WANO_ZONE2_EXPLORE, "KIBI & AMIGASA", "Heading east to Kibi (Z2)..."});
                lms.push_back({-44, 32, "BAKURA TOWN GATE", "Holdem's stronghold in Kuri!"});
                lms.push_back({36, -196, "ODEN CASTLE RUINS", "Kozuki Oden's hill fortress!"});
            }
            else if(zone_id == 2)
            {
                coll = COLL_WANO_ZONE2;
                bg_item = &bn::regular_bg_items::bg_wano_zone2_kibi_amigasa;
                fg_item = &bn::regular_bg_items::bg_wano_zone2_kibi_amigasa_fg;
                banner_title = "WANO Z2: KIBI";
                spawn_wx = -180; spawn_wy = 132; dir = Facing::RIGHT;
                if(prog.nw_entry_slot == 1) { spawn_wx = 48; spawn_wy = 168; dir = Facing::UP; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 132; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-256, 96, -216, 176, -228, 136, false, 1, GameState::WANO_ZONE1_EXPLORE, "KURI", "Returning west to Kuri (Z1)..."});
                warps.push_back({0, 218, 112, 256, 56, 224, false, 0, GameState::WANO_ZONE3_EXPLORE, "UDON PRISONER MINES", "Crossing bridge to Udon (Z3)..."});
                warps.push_back({80, -256, 192, -218, 136, -226, false, 0, GameState::WANO_ZONE4_EXPLORE, "FLOWER CAPITAL", "Approaching Flower Capital (Z4)..."});
                lms.push_back({-100, -116, "AMIGASA RUINS", "Tenguyama Hitetsu's hidden village!"});
            }
            else if(zone_id == 3)
            {
                coll = COLL_WANO_ZONE3;
                bg_item = &bn::regular_bg_items::bg_wano_zone3_udon_mines;
                fg_item = &bn::regular_bg_items::bg_wano_zone3_udon_mines_fg;
                banner_title = "WANO Z3: UDON MINES";
                spawn_wx = -84; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 136; spawn_wy = -80; dir = Facing::DOWN; }
                warps.push_back({-136, 218, -24, 256, -80, 224, false, 1, GameState::WANO_ZONE2_EXPLORE, "KIBI", "Returning to Kibi Village (Z2)..."});
                warps.push_back({112, -196, 208, -120, 160, -156, false, 1, GameState::WANO_ZONE4_EXPLORE, "FLOWER CAPITAL", "Exiting Udon toward Capital (Z4)..."});
                lms.push_back({36, -28, "UDON SMELTER YARD", "Prisoner Mines - Queen's Ring (Phase 1B)!"});
            }
            else if(zone_id == 4)
            {
                coll = COLL_WANO_ZONE4;
                bg_item = &bn::regular_bg_items::bg_wano_zone4_flower_capital;
                fg_item = &bn::regular_bg_items::bg_wano_zone4_flower_capital_fg;
                banner_title = "WANO Z4: FLOWER CAPITAL";
                spawn_wx = -36; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -184; spawn_wy = 36; dir = Facing::RIGHT; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 184; spawn_wy = 0; dir = Facing::LEFT; }
                warps.push_back({-80, 218, 8, 256, -36, 224, false, 2, GameState::WANO_ZONE2_EXPLORE, "KIBI", "Heading south to Kibi (Z2)..."});
                warps.push_back({-256, -8, -216, 80, -228, 36, false, 1, GameState::WANO_ZONE3_EXPLORE, "UDON MINES", "Heading west to Udon (Z3)..."});
                warps.push_back({216, -48, 256, 48, 228, 0, false, 0, GameState::WANO_ZONE5_EXPLORE, "HAKUMAI & HABU PORT", "Heading east to Hakumai (Z5)..."});
                lms.push_back({20, 20, "SHOGUN CASTLE TORII", "Orochi's Castle interior (Phase 1B)!"});
            }
            else if(zone_id == 5)
            {
                coll = COLL_WANO_ZONE5;
                bg_item = &bn::regular_bg_items::bg_wano_zone5_hakumai_port;
                fg_item = &bn::regular_bg_items::bg_wano_zone5_hakumai_port_fg;
                banner_title = "WANO Z5: HAKUMAI PORT";
                spawn_wx = -180; spawn_wy = -96; dir = Facing::RIGHT;
                if(prog.nw_entry_slot == 1) { spawn_wx = 52; spawn_wy = -184; dir = Facing::DOWN; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 48; spawn_wy = 56; dir = Facing::LEFT; }
                warps.push_back({-256, -144, -216, -56, -228, -100, false, 2, GameState::WANO_ZONE4_EXPLORE, "FLOWER CAPITAL", "Returning to Flower Capital (Z4)..."});
                warps.push_back({-8, -256, 112, -218, 52, -226, false, 0, GameState::WANO_ZONE6_EXPLORE, "RINGO GRAVEYARD", "Ascending to snowy Ringo (Z6)..."});
                warps.push_back({-168, 168, -48, 256, -108, 192, true, 0, GameState::WORLD_SEA_CHART, "BOARDING SHIP...", "Sailing from Habu Port!"});
                warps.push_back({96, 64, 220, 148, 152, 92, false, 0, GameState::WANO_ZONE7_EXPLORE, "RAID ON ONIGASHIMA!", "Sailing to Skull Dome (Z7)..."});
                lms.push_back({148, 88, "HABU TORII PIER", "Walk onto the red torii pier to raid Onigashima!"});
            }
            else if(zone_id == 6)
            {
                coll = COLL_WANO_ZONE6;
                bg_item = &bn::regular_bg_items::bg_wano_zone6_ringo_graveyard;
                fg_item = &bn::regular_bg_items::bg_wano_zone6_ringo_graveyard_fg;
                banner_title = "WANO Z6: RINGO";
                spawn_wx = -88; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -140; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-144, 218, -24, 256, -84, 224, false, 1, GameState::WANO_ZONE5_EXPLORE, "HAKUMAI PORT", "Descending to Hakumai Port (Z5)..."});
                warps.push_back({-192, -256, -88, -218, -140, -226, false, 2, GameState::WANO_ZONE4_EXPLORE, "FLOWER CAPITAL", "Crossing mountain pass to Capital (Z4)..."});
                lms.push_back({36, -76, "NORTHERN GRAVEYARD", "Eternal snowy graves of Wano's samurai!"});
            }
            else if(zone_id == 7)
            {
                coll = COLL_WANO_ZONE7;
                bg_item = &bn::regular_bg_items::bg_wano_zone7_onigashima_entrance;
                fg_item = &bn::regular_bg_items::bg_wano_zone7_onigashima_entrance_fg;
                banner_title = "WANO Z7: ONIGASHIMA";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 0; spawn_wy = 64; dir = Facing::DOWN; }
                warps.push_back({-48, 218, 48, 256, 0, 224, false, 2, GameState::WANO_ZONE5_EXPLORE, "HABU PORT", "Sailing back to Wano mainland (Z5)..."});
                warps.push_back({-44, -76, 44, -12, 0, -40, false, 0, GameState::WANO_ZONE8_EXPLORE, "SKULL DOME ROOF!", "Ascending to Kaido's Rooftop Arena (Z8)..."});
                lms.push_back({0, 88, "ONIGASHIMA FORTRESS", "The Beast Pirates' Skull Dome!"});
            }
            else
            {
                coll = COLL_WANO_ZONE8;
                bg_item = &bn::regular_bg_items::bg_wano_zone8_onigashima_roof;
                fg_item = &bn::regular_bg_items::bg_wano_zone8_onigashima_roof_fg;
                banner_title = "WANO Z8: SKULL ROOF";
                spawn_wx = -116; spawn_wy = 160; dir = Facing::UP;
                warps.push_back({-192, 218, -64, 256, -128, 224, false, 1, GameState::WANO_ZONE7_EXPLORE, "SKULL ENTRANCE", "Descending to Skull Entrance (Z7)..."});
                lms.push_back({-12, -4, "ROOFTOP BATTLEGROUND", "Site of the Raid on Onigashima climax!"});
                lms.push_back({68, -116, "KAIDO'S PAVILION", "Performance Floor interior (Phase 1B)!"});
            }
        }
        else if(island_id == 31) // ELBAF (6 ZONES)
        {
            sea_island_idx = 30;
            if(zone_id == 1)
            {
                coll = COLL_ELBAF_ZONE1;
                bg_item = &bn::regular_bg_items::bg_elbaf_zone1_harbor;
                fg_item = &bn::regular_bg_items::bg_elbaf_zone1_harbor_fg;
                banner_title = "ELBAF Z1: HARBOR";
                spawn_wx = 0; spawn_wy = 0; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 0; spawn_wy = -96; dir = Facing::DOWN; }
                warps.push_back({-16, 128, 16, 160, 0, 144, true, 0, GameState::WORLD_SEA_CHART, "BOARDING SHIP...", "Leaving Elbaf Island!"});
                warps.push_back({-16, -160, 16, -128, 0, -144, false, 0, GameState::ELBAF_ZONE2_EXPLORE, "ZONE 2", "Entering Zone 2..."});
                lms.push_back({0, 48, "ELBAF HARBOR", "The island's giant entrance!"});
            }
            else if(zone_id == 2)
            {
                coll = COLL_ELBAF_ZONE2;
                bg_item = &bn::regular_bg_items::bg_elbaf_zone2_village;
                fg_item = &bn::regular_bg_items::bg_elbaf_zone2_village_fg;
                banner_title = "ELBAF Z2: VILLAGE";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -188; spawn_wy = -88; dir = Facing::RIGHT; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = -136; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-16, 128, 16, 160, 0, 144, false, 1, GameState::ELBAF_ZONE1_EXPLORE, "HARBOR", "Returning to Zone 1..."});
                warps.push_back({-256, -120, -216, -48, -228, -84, false, 1, GameState::ELBAF_ZONE3_EXPLORE, "ZONE 3", "Entering Zone 3..."});
                lms.push_back({-12, 36, "ELBAF VILLAGE", "Home of the giant tribe!"});
            }
            else if(zone_id == 3)
            {
                coll = COLL_ELBAF_ZONE3;
                bg_item = &bn::regular_bg_items::bg_elbaf_zone3_bridges;
                fg_item = &bn::regular_bg_items::bg_elbaf_zone3_bridges_fg;
                banner_title = "ELBAF Z3: BRIDGES";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 188; spawn_wy = 136; dir = Facing::LEFT; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 136; spawn_wy = -88; dir = Facing::DOWN; }
                warps.push_back({-28, 218, 28, 256, 0, 224, false, 2, GameState::ELBAF_ZONE2_EXPLORE, "VILLAGE", "Returning to Zone 2..."});
                warps.push_back({-28, -256, 28, -218, 0, -226, false, 0, GameState::ELBAF_ZONE4_EXPLORE, "ROOTS", "Entering Zone 4..."});
                lms.push_back({4, 68, "ELBAF BRIDGE", "Ancient giant construction!"});
            }
            else if(zone_id == 4)
            {
                coll = COLL_ELBAF_ZONE4;
                bg_item = &bn::regular_bg_items::bg_elbaf_zone4_roots;
                fg_item = &bn::regular_bg_items::bg_elbaf_zone4_roots_fg;
                banner_title = "ELBAF Z4: ROOTS";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -184; spawn_wy = 36; dir = Facing::RIGHT; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 184; spawn_wy = 0; dir = Facing::LEFT; }
                warps.push_back({-44, 218, 44, 256, 0, 224, false, 1, GameState::ELBAF_ZONE3_EXPLORE, "BRIDGES", "Returning to Zone 3..."});
                warps.push_back({-256, -120, -216, -48, -228, -84, false, 1, GameState::ELBAF_ZONE5_EXPLORE, "CANOPY", "Entering Zone 5..."});
                lms.push_back({-4, 24, "ELBAF ROOT CHAMBER", "Giant root system!"});
            }
            else if(zone_id == 5)
            {
                coll = COLL_ELBAF_ZONE5;
                bg_item = &bn::regular_bg_items::bg_elbaf_zone5_canopy;
                fg_item = &bn::regular_bg_items::bg_elbaf_zone5_canopy_fg;
                banner_title = "ELBAF Z5: CANOPY";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -52; spawn_wy = -184; dir = Facing::DOWN; }
                else if(prog.nw_entry_slot == 2) { spawn_wx = 188; spawn_wy = 56; dir = Facing::LEFT; }
                warps.push_back({-88, 218, -16, 256, -56, 224, false, 2, GameState::ELBAF_ZONE4_EXPLORE, "ROOTS", "Returning to Zone 4..."});
                warps.push_back({-256, -172, -216, -116, -228, -144, false, 0, GameState::ELBAF_ZONE6_EXPLORE, "HALL", "Entering Zone 6..."});
                lms.push_back({80, -40, "ELBAF CANOPY PLATFORM", "Giant tree top!"});
            }
            else if(zone_id == 6)
            {
                coll = COLL_ELBAF_ZONE6;
                bg_item = &bn::regular_bg_items::bg_elbaf_zone6_hall;
                fg_item = &bn::regular_bg_items::bg_elbaf_zone6_hall_fg;
                banner_title = "ELBAF Z6: HALL";
                spawn_wx = 0; spawn_wy = 168; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = -140; spawn_wy = -184; dir = Facing::DOWN; }
                warps.push_back({-144, 218, -24, 256, -84, 224, false, 1, GameState::ELBAF_ZONE5_EXPLORE, "CANOPY", "Returning to Zone 5..."});
                lms.push_back({68, -116, "ELBAF GRAND HALL", "Hall of the giant king!"});
            }
        }
        else // EGGHEAD (6 ZONES)
        {
            sea_island_idx = 29;
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            if(zone_id == 1)
            {
                coll = COLL_EH_ZONE1;
                bg_item = &bn::regular_bg_items::bg_eh_zone1_harbor;
                fg_item = &bn::regular_bg_items::bg_eh_zone1_harbor_fg;
                banner_title = "EGGHEAD Z1: HARBOR";
                spawn_wx = 0; spawn_wy = 0; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 0; spawn_wy = -96; dir = Facing::DOWN; }
                warps.push_back({-16, 128, 16, 160, 0, 144, true, 0, GameState::WORLD_SEA_CHART, "BOARDING SHIP...", "Leaving Egghead Island!"});
                warps.push_back({-16, -160, 16, -128, 0, -144, false, 0, GameState::EGGHEAD_ZONE2_EXPLORE, "FABIRIOPHASE", "Entering Egghead Zone 2..."});
                lms.push_back({0, 48, "EGGHEAD HARBOR", "The island's futuristic sea gate!"});
            }
            else if(zone_id == 2)
            {
                coll = COLL_EH_ZONE2;
                bg_item = &bn::regular_bg_items::bg_eh_zone2_fabiriophase;
                fg_item = &bn::regular_bg_items::bg_eh_zone2_fabiriophase_fg;
                banner_title = "EGGHEAD Z2: FABIRIOPHASE";
                spawn_wx = 0; spawn_wy = 96; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 0; spawn_wy = -96; dir = Facing::DOWN; }
                warps.push_back({-16, 128, 16, 160, 0, 144, false, 1, GameState::EGGHEAD_ZONE1_EXPLORE, "HARBOR", "Returning to Egghead Harbor..."});
                warps.push_back({-16, -160, 16, -128, 0, -144, false, 0, GameState::EGGHEAD_ZONE3_EXPLORE, "SCRAPYARD", "Crossing to Egghead Zone 3..."});
                lms.push_back({0, 32, "FABIRIOPHASE", "The lower research and manufacturing district!"});
            }
            else if(zone_id == 3)
            {
                coll = COLL_EH_ZONE3;
                bg_item = &bn::regular_bg_items::bg_eh_zone3_scrapyard;
                fg_item = &bn::regular_bg_items::bg_eh_zone3_scrapyard_fg;
                banner_title = "EGGHEAD Z3: SCRAPYARD";
                spawn_wx = 0; spawn_wy = 96; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 0; spawn_wy = -96; dir = Facing::DOWN; }
                warps.push_back({-16, 128, 16, 160, 0, 144, false, 1, GameState::EGGHEAD_ZONE2_EXPLORE, "FABIRIOPHASE", "Returning to Egghead Zone 2..."});
                warps.push_back({-16, -160, 16, -128, 0, -144, false, 0, GameState::EGGHEAD_ZONE4_EXPLORE, "FRONTIER DOME", "Entering Egghead Zone 4..."});
                lms.push_back({0, 32, "SCRAPYARD", "Abandoned inventions of the old laboratory!"});
            }
            else if(zone_id == 4)
            {
                coll = COLL_EH_ZONE4;
                bg_item = &bn::regular_bg_items::bg_eh_zone4_frontier_dome;
                fg_item = &bn::regular_bg_items::bg_eh_zone4_frontier_dome_fg;
                banner_title = "EGGHEAD Z4: FRONTIER DOME";
                spawn_wx = 0; spawn_wy = 96; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 0; spawn_wy = -96; dir = Facing::DOWN; }
                warps.push_back({-16, 128, 16, 160, 0, 144, false, 1, GameState::EGGHEAD_ZONE3_EXPLORE, "SCRAPYARD", "Returning to Egghead Zone 3..."});
                warps.push_back({-16, -160, 16, -128, 0, -144, false, 0, GameState::EGGHEAD_ZONE5_EXPLORE, "LABOPHASE", "Entering Egghead Zone 5..."});
                lms.push_back({0, 32, "FRONTIER DOME", "The laboratory's protective energy barrier!"});
            }
            else if(zone_id == 5)
            {
                coll = COLL_EH_ZONE5;
                bg_item = &bn::regular_bg_items::bg_eh_zone5_labophase;
                fg_item = &bn::regular_bg_items::bg_eh_zone5_labophase_fg;
                banner_title = "EGGHEAD Z5: LABOPHASE";
                spawn_wx = 0; spawn_wy = 96; dir = Facing::UP;
                if(prog.nw_entry_slot == 1) { spawn_wx = 0; spawn_wy = -96; dir = Facing::DOWN; }
                warps.push_back({-16, 128, 16, 160, 0, 144, false, 1, GameState::EGGHEAD_ZONE4_EXPLORE, "FRONTIER DOME", "Returning to Egghead Zone 4..."});
                warps.push_back({-16, -160, 16, -128, 0, -144, false, 0, GameState::EGGHEAD_ZONE6_EXPLORE, "PUNK RECORDS", "Ascending to Egghead Zone 6..."});
                lms.push_back({0, 32, "LABOPHASE", "The upper research and development district!"});
            }
            else
            {
                coll = COLL_EH_ZONE6;
                bg_item = &bn::regular_bg_items::bg_eh_zone6_punk_records;
                fg_item = &bn::regular_bg_items::bg_eh_zone6_punk_records_fg;
                banner_title = "EGGHEAD Z6: PUNK RECORDS";
                spawn_wx = 0; spawn_wy = 96; dir = Facing::UP;
                warps.push_back({-16, 128, 16, 160, 0, 144, false, 1, GameState::EGGHEAD_ZONE5_EXPLORE, "LABOPHASE", "Returning to Egghead Zone 5..."});
                lms.push_back({0, 32, "PUNK RECORDS", "The island's vast repository of knowledge!"});
            }
        }

        bn::fixed lx = spawn_wx, ly = spawn_wy;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_64(coll, lx, ly, zx, zy, 1);
        place_crew_safe_64(coll, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_64(coll, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_64(coll, lx, ly, sx_p, sy_p, 4);

        bn::fixed cam_min_x = bn::fixed(-136), cam_max_x = bn::fixed(136);
        bn::fixed cam_min_y = bn::fixed(-176), cam_max_y = bn::fixed(176);
        if(island_id == 31)
        {
            cam_min_x = bn::fixed(-136);
            cam_max_x = bn::fixed(136);
            cam_min_y = bn::fixed(-176);
            cam_max_y = bn::fixed(176);
        }
        bn::fixed cx = clamp_fx(lx, cam_min_x, cam_max_x);
        bn::fixed cy = clamp_fx(ly, cam_min_y, cam_max_y);
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bg_item->create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);

        bn::optional<bn::regular_bg_ptr> bg_fg;
        if(island_id != 31)
        {
            bg_fg = fg_item->create_bg(0, 0);
            bg_fg->set_camera(cam);
            bg_fg->set_priority(1);
        }
        AmbientMotes motes(0);

        ExitSignifiers exit_pins;
        {
            ExitPinDef pin_defs[6];
            int pc = 0;
            for(int i = 0; i < warps.size() && pc < 6; ++i)
                pin_defs[pc++] = {warps[i].pin_x, warps[i].pin_y, warps[i].is_sea};
            exit_pins.init(pin_defs, pc, cam);
        }

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[12] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &dust, &vfx
        };
        for(int i = 0; i < 12; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }

        bn::vector<bn::sprite_ptr, 64> hud_text;
        auto show_hud = [&](const char* l1, const char* l2, bool show_luffy_port) {
            (void)show_luffy_port;
            hud_text.clear();
            ui_bg.set_visible(true);
            text_gen.set_bg_priority(0);
            text_gen.set_z_order(-3000);
            text_gen.generate(-106, 52, l1, hud_text);
            text_gen.generate(-106, 64, l2, hud_text);
        };
        auto hide_hud = [&]() {
            hud_text.clear();
            ui_bg.set_visible(false);
        };

        show_hud(banner_title, banner_sub, false);
        int banner_timer = 75;
        int tick = 0, walk_t = 0, walk_s = 0, dust_t = 0;
        bool dialog_open = false;
        int dialog_cooldown = 12;
        int warp_cooldown = 28;
        bool warp_armed = false;

        while(true)
        {
            ++tick;
            motes.update(tick);
            exit_pins.update(tick);
            bn::core::update();

            if(dialog_cooldown > 0) --dialog_cooldown;
            if(warp_cooldown > 0) --warp_cooldown;
            if(banner_timer > 0 && !dialog_open)
            {
                --banner_timer;
                if(banner_timer == 0) hide_hud();
            }

            if(!dialog_open && dialog_cooldown == 0 && bn::keypad::l_pressed())
            {
                int next_c = prog.active_char;
                for(int k = 0; k < 5; ++k)
                {
                    next_c = (next_c + 1) % 5;
                    if(next_c == 0 || next_c == 1 ||
                       (next_c == 2 && prog.nami_joined) ||
                       (next_c == 3 && prog.usopp_joined) ||
                       (next_c == 4 && prog.sanji_joined)) break;
                }
                prog.active_char = next_c;
                dialog_cooldown = 14;
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(18);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_64(coll, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_64(coll, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_64(coll, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_64(coll, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_64(coll, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 14 : (dir == Facing::LEFT ? -14 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 16 : (dir == Facing::UP ? -8 : 6);
            update_camera_512(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else if(prog.active_char == 3) apply_breath(usopp, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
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
                bn::fixed nx = clamp_fx(px + dx, bn::fixed(-248), bn::fixed(248));
                bn::fixed ny = clamp_fx(py + dy, bn::fixed(-248), bn::fixed(248));
                if(map_box_walkable(coll, nx.integer(), (py + 11).integer(), 5, 3)) px = nx;
                if(map_box_walkable(coll, px.integer(), (ny + 11).integer(), 5, 3)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            const int feet_x = px.integer();
            const int feet_y = (py + 11).integer();

            int hit_warp = -1;
            for(int i = 0; i < warps.size(); ++i)
            {
                const NwWarpDef& w = warps[i];
                if(feet_x >= w.x0 && feet_x <= w.x1 && feet_y >= w.y0 && feet_y <= w.y1)
                {
                    hit_warp = i;
                    break;
                }
            }
            if(warp_cooldown == 0 && hit_warp < 0)
            {
                warp_armed = true;
            }

            if(dialog_cooldown == 0 && bn::keypad::r_pressed())
            {
                show_hud("BOARDING SHIP...",
                         prog.new_world_mode ? "Returning to New World Chart!" : "Setting sail!",
                         false);
                wait_frames(18);
                set_sea_spawn_near_island(prog, sea_island_idx, 165, 64);
                fade_out(6);
                return prog.new_world_mode ? GameState::WORLD_SEA_CHART : GameState::EAST_BLUE_SAILING;
            }

            if(warp_cooldown == 0 && hit_warp >= 0 && (warp_armed || bn::keypad::a_pressed()))
            {
                const NwWarpDef& w = warps[hit_warp];
                show_hud(w.title, w.subtitle, false);
                wait_frames(16);
                if(w.is_sea)
                {
                    set_sea_spawn_near_island(prog, sea_island_idx, 165, 64);
                    fade_out(6);
                    return prog.new_world_mode ? GameState::WORLD_SEA_CHART : GameState::EAST_BLUE_SAILING;
                }
                prog.nw_entry_slot = w.entry_slot;
                fade_out(6);
                return w.target;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                int best = -1, best_d2 = 44 * 44;
                for(int i = 0; i < lms.size(); ++i)
                {
                    int ddx = feet_x - lms[i].x, ddy = feet_y - lms[i].y;
                    int d2 = ddx * ddx + ddy * ddy;
                    if(d2 < best_d2) { best_d2 = d2; best = i; }
                }
                if(best >= 0)
                {
                    show_hud(lms[best].title, lms[best].subtitle, false);
                    dialog_open = true;
                    dialog_cooldown = 14;
                }
            }
        }
    }

    GameState run_world_sea_chart(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr map_bg = bn::regular_bg_items::bg_world_map.create_bg(0, 0);
        map_bg.set_priority(3);

        // Exact linear projection for the 16384x8192 Canonical Globe!
        auto to_map_x = [](int wx) -> int { return -104 + ((wrap_world_x(wx) * 208) >> 14); };
        auto to_map_y = [](int wz) -> int { return (wz * 52) >> 12; };

        constexpr int NW_MIN_IDX = 23; // FISH-MAN ISLAND (start of New World)
        constexpr int NW_MAX_IDX = 30; // ELBAF (idx 30, town_id 31)
        const bool nw_only = prog.new_world_mode;

        bn::vector<bn::sprite_ptr, ISLAND_COUNT> pins;
        for(int i = 0; i < ISLAND_COUNT; ++i)
        {
            const IslandNode& isl = WORLD_ISLANDS[i];
            int frame = UI_PIN_CYAN;
            if((isl.town_id >= 1 && isl.town_id <= 9) || (isl.town_id >= 12 && isl.town_id <= 26) || isl.is_passage) frame = UI_PIN_GOLD;
            else if(i == 28 || i == 20) frame = UI_PIN_RED; // Wano Country & Marineford!
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(to_map_x(isl.x), to_map_y(isl.z), frame);
            p.set_bg_priority(2);
            p.set_z_order(-10);
            if(i == 1 && prog.alvida_cleared) p.set_visible(false);
            if(nw_only && (i < NW_MIN_IDX || i > NW_MAX_IDX)) p.set_visible(false);
            pins.push_back(p);
        }

        // Player Boat Blinking Marker on the Real World Map
        bn::sprite_ptr boat_pin = bn::sprite_items::ui_fx.create_sprite(
            to_map_x(prog.sea_x.integer()), to_map_y(prog.sea_z.integer()), UI_PIN_RED
        );
        boat_pin.set_bg_priority(1);
        boat_pin.set_z_order(-40);

        int sel = prog.log_pose_idx;
        if(nw_only)
        {
            if(sel < NW_MIN_IDX || sel > NW_MAX_IDX) sel = (sel == 31) ? NW_MAX_IDX : NW_MIN_IDX;
        }
        else
        {
            if(sel < 0 || sel >= ISLAND_COUNT) sel = 0;
            if(sel == 1 && prog.alvida_cleared) sel = 2;
        }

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
            bool is_live_nw = (isl.town_id >= 24 && isl.town_id <= 31);
            if(nw_only)
            {
                if(is_live_nw)
                {
                    append_str(bot_l, 0, "A:Enter Island R:Sail B:Menu");
                }
                else
                {
                    int bp = append_str(bot_l, 0, "R:Sail B:Menu [");
                    bp = append_str(bot_l, bp, isl.arc);
                    append_str(bot_l, bp, "]");
                }
            }
            else
            {
                if(isl.town_id == 31)
                {
                    append_str(bot_l, 0, "A:Enter Island R:Sail");
                }
                else
                {
                    int bp = append_str(bot_l, 0, "A:Pose R:Sail ");
                    append_str(bot_l, bp, ((isl.town_id >= 1 && isl.town_id <= 9) || (isl.town_id >= 12 && isl.town_id <= 26)) ? "[LIVE TOWN]" : isl.arc);
                }
            }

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

            boat_pin.set_visible((tick / 12) % 2 == 0);
            cursor.set_scale(((tick / 10) % 2 == 0) ? bn::fixed(1.1) : bn::fixed(0.95));

            if(bn::keypad::right_pressed() || (nw_only && bn::keypad::down_pressed()))
            {
                if(nw_only)
                {
                    sel = (sel >= NW_MAX_IDX) ? NW_MIN_IDX : (sel + 1);
                }
                else
                {
                    sel = (sel + 1) % ISLAND_COUNT;
                    if(sel == 1 && prog.alvida_cleared) sel = 2;
                }
                update_chart_hud();
            }
            else if(bn::keypad::left_pressed() || (nw_only && bn::keypad::up_pressed()))
            {
                if(nw_only)
                {
                    sel = (sel <= NW_MIN_IDX) ? NW_MAX_IDX : (sel - 1);
                }
                else
                {
                    sel = (sel + ISLAND_COUNT - 1) % ISLAND_COUNT;
                    if(sel == 1 && prog.alvida_cleared) sel = 0;
                }
                update_chart_hud();
            }
            else if(bn::keypad::down_pressed())
            {
                // Quick-jump by Sea Region: East Blue -> Paradise -> Calm Belt -> New World -> Wano -> Blues!
                if(sel < 9) sel = 9;
                else if(sel < 20) sel = 20;
                else if(sel < 23) sel = 23;
                else if(sel < 28) sel = 28; // Straight to WANO COUNTRY!
                else if(sel < 30) sel = 30;
                else sel = nw_only ? NW_MAX_IDX : 0;
                update_chart_hud();
            }
            else if(bn::keypad::up_pressed())
            {
                if(sel == 31) sel = 30;
                else if(sel >= 30) sel = 28;
                else if(sel > 28) sel = 28;
                else if(sel >= 23) sel = 20;
                else if(sel >= 20) sel = 9;
                else if(sel >= 9) sel = 0;
                else sel = 28; // Instant shortcut to WANO COUNTRY!
                update_chart_hud();
            }

            if(bn::keypad::a_pressed())
            {
                prog.log_pose_idx = sel;
                const IslandNode& isl = WORLD_ISLANDS[sel];
                if(nw_only && isl.town_id == 24)
                {
                    // Full-island Fish-Man Island arrival cutscene -> Zone 1 (Main Entrance)!
                    set_sea_spawn_near_island(prog, 23, 165, 64);
                    prog.fmi_entry_slot = 0;
                    prog.fmi_palace_return_zone = 1;
                    fade_out(6);
                    return GameState::FMI_ARRIVAL_CUTSCENE;
                }
                if(nw_only && isl.town_id == 25)
                {
                    // Full-island Punk Hazard arrival cutscene -> Zone 1 (Burning Lands)!
                    set_sea_spawn_near_island(prog, 24, 165, 64);
                    prog.ph_entry_slot = 0;
                    prog.ph_g5_return_zone = 3;
                    fade_out(6);
                    return GameState::PH_ARRIVAL_CUTSCENE;
                }
                if(nw_only && isl.town_id == 26)
                {
                    // Full-island Dressrosa arrival cutscene -> Zone 1 (Sebio Harbor & Acacia)!
                    set_sea_spawn_near_island(prog, 25, 165, 64);
                    prog.dr_entry_slot = 0;
                    fade_out(6);
                    return GameState::DR_ARRIVAL_CUTSCENE;
                }
                if(nw_only && isl.town_id == 27)
                {
                    set_sea_spawn_near_island(prog, 26, 165, 64);
                    prog.nw_entry_slot = 0;
                    fade_out(6);
                    return GameState::ZOU_ARRIVAL_CUTSCENE;
                }
                if(nw_only && isl.town_id == 28)
                {
                    set_sea_spawn_near_island(prog, 27, 165, 64);
                    prog.nw_entry_slot = 0;
                    fade_out(6);
                    return GameState::WCI_ARRIVAL_CUTSCENE;
                }
                if(nw_only && isl.town_id == 29)
                {
                    set_sea_spawn_near_island(prog, 28, 165, 64);
                    prog.nw_entry_slot = 0;
                    fade_out(6);
                    return GameState::WANO_ARRIVAL_CUTSCENE;
                }
                if(nw_only && isl.town_id == 30)
                {
                    set_sea_spawn_near_island(prog, 29, 165, 64);
                    prog.nw_entry_slot = 0;
                    fade_out(6);
                    return GameState::EGGHEAD_ARRIVAL_CUTSCENE;
                }
                if(isl.town_id == 31)
                {
                    set_sea_spawn_near_island(prog, 30, 165, 64);
                    prog.nw_entry_slot = 0;
                    prog.log_pose_idx = 30;
                    fade_out(6);
                    return GameState::ELBAF_ARRIVAL_CUTSCENE;
                }
                fade_out(6);
                return GameState::EAST_BLUE_SAILING;
            }

            if(bn::keypad::r_pressed())
            {
                prog.log_pose_idx = sel;
                // Avoid dropping player into the Calm Belt when fast-sailing to Reverse Mountain or Amazon Lily
                if(sel == 8) set_sea_spawn_near_island(prog, sel, -220, 128);
                else if(sel == 14 || sel == 15) set_sea_spawn_near_island(prog, sel, 165, 160);
                else if(sel == 20) set_sea_spawn_near_island(prog, sel, 140, 0);
                else if(sel == 23) set_sea_spawn_near_island(prog, sel, 165, 64);
                else set_sea_spawn_near_island(prog, sel, 220, 0);
                fade_out(6);
                return GameState::EAST_BLUE_SAILING;
            }

            if(bn::keypad::b_pressed() || bn::keypad::select_pressed())
            {
                fade_out(6);
                return (nw_only && bn::keypad::b_pressed()) ? GameState::TITLE_MENU : GameState::EAST_BLUE_SAILING;
            }
        }
    }

    // =========================================================================
    // ACT 4: FULL 1024x1024 POKEMON-STYLE SHELLS TOWN ISLAND EXPLORATION!
    // - SE Harbor Pier (Spawn) -> Dense Colorful Lower Town & Food Foo Tavern ->
    //   SW Forest & Zoro's Execution Yard -> Grand Stairs -> Upper 153rd Marine Base Plateau!
    // =========================================================================
    void set_luffy_ship_combat_pose(bn::sprite_ptr& luffy, Facing dir, int l_st, int l_tm);
    int bandit_dir_base(bn::fixed dx, bn::fixed dy, bool& flip_x);
    void update_coby_follower(bn::sprite_ptr& coby, bn::sprite_ptr& coby_sh,
                              bn::fixed& cbx, bn::fixed& cby,
                              bn::fixed tx, bn::fixed ty, int min_dist, int tick);
    [[maybe_unused]] void update_zoro_follower(bn::sprite_ptr& zoro, bn::sprite_ptr& zoro_sh,
                              bn::fixed& zx, bn::fixed& zy,
                              bn::fixed tx, bn::fixed ty, int min_dist, int tick);
    [[maybe_unused]] void update_luffy_follower(bn::sprite_ptr& luffy, bn::sprite_ptr& luffy_sh,
                               bn::fixed& lx, bn::fixed& ly,
                               bn::fixed tx, bn::fixed ty, int min_dist, int tick);
    void set_zoro_walk(bn::sprite_ptr& zoro, Facing dir, int step_f, bool moving);
    void set_nami_walk(bn::sprite_ptr& nami, Facing dir, int step_f, bool moving);
    [[maybe_unused]] void update_nami_follower(bn::sprite_ptr& nami, bn::sprite_ptr& nami_sh,
                              bn::fixed& nx, bn::fixed& ny,
                              bn::fixed tx, bn::fixed ty, int min_dist, int tick);
    void set_sanji_walk(bn::sprite_ptr& sanji, Facing dir, int step_f, bool moving);
    [[maybe_unused]] void update_sanji_follower(bn::sprite_ptr& sanji, bn::sprite_ptr& sanji_sh,
                               bn::fixed& sx, bn::fixed& sy,
                               bn::fixed tx, bn::fixed ty, int min_dist, int tick);
    void set_usopp_walk(bn::sprite_ptr& usopp, Facing dir, int step_f, bool moving);
    [[maybe_unused]] void update_usopp_follower(bn::sprite_ptr& usopp, bn::sprite_ptr& usopp_sh,
                               bn::fixed& ux, bn::fixed& uy,
                               bn::fixed tx, bn::fixed ty, int min_dist, int tick);


    // 4-Directional Boss Attack Frame Selector (18-frame standardized boss sheets):
    //   base_row: 9 (Atk 1), 12 (Atk 2), or 15 (Special / Phase 2)
    //   Returns base_row+0 (Down), base_row+1 (Side), or base_row+2 (Up), setting flip_x!
    Facing face_toward(bn::fixed sx, bn::fixed sy, bn::fixed tx, bn::fixed ty)
    {
        bn::fixed dx = tx - sx, dy = ty - sy;
        if(abs_fx(dy) > abs_fx(dx)) return (dy >= 0) ? Facing::DOWN : Facing::UP;
        return (dx >= 0) ? Facing::RIGHT : Facing::LEFT;
    }

    int boss_dir_atk_frame(int base_row, bn::fixed dx, bn::fixed dy, bool& flip_x)
    {
        if(abs_fx(dy) > abs_fx(dx))
        {
            flip_x = false;
            return (dy >= 0) ? base_row : (base_row + 2);
        }
        flip_x = (dx < 0);
        return base_row + 1;
    }

    // Reusable Gomu Gomu no Pistol / Gatling Stretched Rubber Arm VFX (4 segments + clenched fist!)
    struct LuffyRubberArm
    {
        bn::vector<bn::sprite_ptr, 4> segs;
        bn::sprite_ptr fist;

        explicit LuffyRubberArm(bn::camera_ptr& cam) :
            fist(bn::sprite_items::ui_fx.create_sprite(0, 0, UI_FIST_H))
        {
            for(int i = 0; i < 4; ++i)
            {
                bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_ARM_H);
                s.set_camera(cam); s.set_bg_priority(2); s.set_z_order(-180); s.set_visible(false);
                segs.push_back(s);
            }
            fist.set_camera(cam); fist.set_bg_priority(2); fist.set_z_order(-190); fist.set_visible(false);
        }

        void hide()
        {
            for(int i = 0; i < 4; ++i) segs[i].set_visible(false);
            fist.set_visible(false);
        }

        // Updates rubber arm stretch during l_st == 1 (Pistol, l_tm 18..0) or l_st == 2 (Gatling, l_tm 26..0)
        // Returns fist world (fx, fy) and whether the fist is actively extended for long-range hits!
        bool update(bn::fixed lx, bn::fixed ly, Facing dir, int l_st, int l_tm, int tick, bn::fixed& fx, bn::fixed& fy)
        {
            if(l_st != 1 && l_st != 2) { hide(); return false; }

            bool horiz = (dir == Facing::RIGHT || dir == Facing::LEFT);
            int dx = (dir == Facing::RIGHT) ? 1 : ((dir == Facing::LEFT) ? -1 : 0);
            int dy = (dir == Facing::DOWN) ? 1 : ((dir == Facing::UP) ? -1 : 0);

            int reach = 0;
            int spread = 0;
            if(l_st == 1) // Gomu Gomu no Pistol: rapid extension out to 4 segments, then snap back!
            {
                if(l_tm >= 14) reach = 2;
                else if(l_tm >= 7) reach = 4;
                else if(l_tm >= 3) reach = 2;
                else reach = 0;
            }
            else // Gomu Gomu no Gatling: rapid oscillating twin-range rubber fists!
            {
                reach = 2 + ((tick >> 1) & 1);
                spread = ((tick & 2) ? 6 : -6);
            }

            if(reach <= 0) { hide(); return false; }

            int arm_f = horiz ? UI_ARM_H : UI_ARM_V;
            int fist_f = horiz ? UI_FIST_H : UI_FIST_V;
            bool flip_x = (dir == Facing::LEFT);
            bool flip_y = (dir == Facing::UP);

            for(int i = 0; i < 4; ++i)
            {
                if(i < reach)
                {
                    bn::fixed sx = lx + dx * (12 + i * 14) + (horiz ? 0 : spread);
                    bn::fixed sy = ly + dy * (12 + i * 12) + (horiz ? spread : 0);
                    segs[i].set_visible(true);
                    segs[i].set_item(bn::sprite_items::ui_fx, arm_f);
                    segs[i].set_horizontal_flip(flip_x);
                    segs[i].set_vertical_flip(flip_y);
                    segs[i].set_position(sx, sy);
                }
                else segs[i].set_visible(false);
            }

            fx = lx + dx * (14 + reach * 14) + (horiz ? 0 : spread);
            fy = ly + dy * (14 + reach * 12) + (horiz ? spread : 0);
            fist.set_visible(true);
            fist.set_item(bn::sprite_items::ui_fx, fist_f);
            fist.set_horizontal_flip(flip_x);
            fist.set_vertical_flip(flip_y);
            fist.set_position(fx, fy);
            return true;
        }
    };




    GameState run_shells_town_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        // 1536x1536 Shells Town World Coords:
        //   SE Harbor Pier: (176, 168) | Food Foo Tavern: (-16, 40)
        //   Execution Yard: (-244, -84) [Zoro Cross at (-288, -108)] | Tallest Tower Gate: (64, -240)
        bool at_yard = (prog.ch2_beat == 3 || prog.ch2_beat == 4);
        bn::fixed lx = at_yard ? bn::fixed(-244) : bn::fixed(176);
        bn::fixed ly = at_yard ? bn::fixed(-84) : bn::fixed(168);
        bn::fixed cbx = at_yard ? bn::fixed(-204) : bn::fixed(194);
        bn::fixed cby = at_yard ? bn::fixed(-72) : bn::fixed(176);
        bn::fixed zx = at_yard ? bn::fixed(-272) : bn::fixed(192);
        bn::fixed zy = at_yard ? bn::fixed(-92) : bn::fixed(174);
        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_shells_town.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_shells_town_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        luffy.set_horizontal_flip(true);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);

        bool coby_follows = (prog.ch2_beat < 4);
        bn::sprite_ptr coby = bn::sprite_items::npc_coby.create_sprite(cbx, cby, 4);
        coby.set_visible(coby_follows || prog.ch2_beat == 4);
        bn::sprite_ptr coby_sh = bn::sprite_items::ui_fx.create_sprite(cbx, cby + 13, UI_GROUND_SHADOW);
        coby_sh.set_visible(coby_follows || prog.ch2_beat == 4);

        bn::sprite_ptr boat = (prog.ship_tier >= 1) ? bn::sprite_items::going_merry.create_sprite(264, 214, 3) : bn::sprite_items::boat_battle.create_sprite(264, 218, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);

        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(
            (prog.ch2_beat <= 3) ? bn::fixed(-288) : zx,
            (prog.ch2_beat <= 3) ? bn::fixed(-108) : zy,
            (prog.ch2_beat <= 3) ? 3 : 0
        );
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        zoro_sh.set_visible(prog.ch2_beat >= 4);

        bn::sprite_ptr rika = bn::sprite_items::npc_rika.create_sprite(
            (prog.ch2_beat >= 4) ? bn::fixed(-8) : bn::fixed(-236),
            (prog.ch2_beat >= 4) ? bn::fixed(48) : bn::fixed(-72),
            0
        );
        rika.set_visible(prog.ch2_beat == 0 || prog.ch2_beat >= 4);

        bn::sprite_ptr helmeppo = bn::sprite_items::npc_helmeppo.create_sprite(-218, -88, 0);
        helmeppo.set_visible(prog.ch2_beat == 0);

        bn::sprite_ptr morgan_cs = bn::sprite_items::morgan_boss.create_sprite(-128, -180, 8);
        morgan_cs.set_horizontal_flip(true);
        morgan_cs.set_visible(false);
        bn::vector<bn::sprite_ptr, 3> cs_grunts;
        for(int i = 0; i < 3; ++i)
        {
            bn::sprite_ptr g = bn::sprite_items::marine_grunt.create_sprite(-120 + i * 16, -160 + i * 8, 4);
            g.set_camera(cam);
            g.set_bg_priority(2);
            g.set_horizontal_flip(true);
            g.set_visible(false);
            cs_grunts.push_back(g);
        }

        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[12] = {&luffy, &luffy_sh, &coby, &coby_sh, &boat, &dust, &zoro, &zoro_sh, &rika, &helmeppo, &morgan_cs, &vfx};
        for(int i = 0; i < 12; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true)
            {
                bn::core::update();
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
            }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[4] = {
            { 112,  112, "SHELLS HARBOR:",  "People whisper about Morgan!"},
            { -16,   40, "FOOD FOO TAVERN:", "Rika's mom: Zoro saved Rika!"},
            {-288, -108, "EXECUTION YARD:",  "Zoro's 3-week bet ended here!"},
            {  64, -240, "TALLEST TOWER:",   "153rd Marine Base HQ Gate!"}
        };

        bool banquet_done = false;
        fade_in();

        // ---------------------------------------------------------------------
        // BEAT 4: Crash-landed next to Zoro -> Slow Cinematic Marine March & Rescue!
        // ---------------------------------------------------------------------
        if(prog.ch2_beat == 3)
        {
            luffy.set_position(lx, ly);
            luffy_sh.set_position(lx, ly + 13);
            wait_frames(20);
            blocking_say("LUFFY:", "Ow! Here's your 3 swords!", true);
            zoro.set_item(bn::sprite_items::npc_zoro, 0);
            zoro.set_position(-272, -92);
            wait_frames(18);
            blocking_say("ZORO:", "Heh... right on time.", false);

            // Slow, deliberate 84-frame Marine March from the NE Tower path!
            morgan_cs.set_visible(true);
            helmeppo.set_visible(true);
            for(int i = 0; i < 3; ++i) cs_grunts[i].set_visible(true);
            for(int k = 0; k < 84; ++k)
            {
                bn::core::update();
                morgan_cs.set_position(-128 - k * bn::fixed(0.75), -180 + k * bn::fixed(0.85));
                morgan_cs.set_item(bn::sprite_items::morgan_boss, 8 + ((k / 10) & 3));
                helmeppo.set_position(-110 - k * bn::fixed(0.70), -160 + k * bn::fixed(0.85));
                helmeppo.set_item(bn::sprite_items::npc_helmeppo, (k / 10) & 1);
                for(int i = 0; i < 3; ++i)
                {
                    cs_grunts[i].set_position(-136 + i * 16 - k * bn::fixed(0.70), -148 + i * 8 + k * bn::fixed(0.80));
                    cs_grunts[i].set_item(bn::sprite_items::marine_grunt, 4 + ((k / 10) & 1));
                }
            }
            morgan_cs.set_item(bn::sprite_items::morgan_boss, 8);
            wait_frames(24);
            blocking_say("MORGAN:", "Firing squad! Shoot them!", false);

            // Luffy leaps in front and bounces bullets back!
            lx = -244; ly = -84;
            luffy.set_position(lx, ly);
            luffy_sh.set_position(lx, ly + 13);
            luffy.set_item(bn::sprite_items::luffy_combat_side, 11);
            luffy.set_horizontal_flip(false);
            for(int k = 0; k < 30; ++k)
            {
                bn::core::update();
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(lx + 10 + ((k & 2) ? 4 : -4), ly - 2);
            }
            vfx.set_visible(false);
            wait_frames(16);
            blocking_say("LUFFY:", "Bullets don't work on rubber!", true);

            // Zoro draws Santoryu and slashes through the Marine squad (42f with hitstop!)
            zoro.set_item(bn::sprite_items::npc_zoro, 9);
            blocking_say("ZORO:", "Three-Sword Style!!", false);
            for(int k = 0; k < 42; ++k)
            {
                bn::core::update();
                zoro.set_position(-272 + k * bn::fixed(2.5), -92 + k * bn::fixed(0.5));
                if(k == 14 || k == 24 || k == 34)
                {
                    int gi = (k - 14) / 10;
                    vfx.set_visible(true);
                    vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(cs_grunts[gi].x(), cs_grunts[gi].y());
                    cs_grunts[gi].set_visible(false);
                    wait_frames(8);
                }
            }
            vfx.set_visible(false);
            helmeppo.set_visible(false);
            zoro.set_item(bn::sprite_items::npc_zoro, 0);
            wait_frames(20);
            blocking_say("ZORO:", "I'll join your crew, Luffy!", false);
            blocking_say("MORGAN:", "Fools! Rank is everything!", false);
            blocking_say("LUFFY:", "Leave Axe-Hand to me, Zoro!", true);
            fade_out();
            return GameState::SHELLS_TOWN_MORGAN;
        }

        // ---------------------------------------------------------------------
        // BEAT 5 EPILOGUE: Morgan's Cruelty Monologue, Helmeppo Crying & Zoro Swap Unlock!
        // ---------------------------------------------------------------------
        if(prog.ch2_beat == 4)
        {
            prog.ch2_beat = 5;
            morgan_cs.set_visible(true);
            morgan_cs.set_position(-192, -100);
            morgan_cs.set_item(bn::sprite_items::morgan_boss, 15);
            helmeppo.set_visible(true);
            helmeppo.set_position(-172, -84);
            for(int i = 0; i < 3; ++i)
            {
                cs_grunts[i].set_visible(true);
                cs_grunts[i].set_position(-184 + i * 16, -62);
            }
            wait_frames(20);
            blocking_say("MORGAN:", "Gah! Why did I lose?!", false);
            blocking_say("MORGAN:", "Only the strong deserve rank!", false);
            blocking_say("MORGAN:", "Fear kept this base in line!", false);
            blocking_say("HELMEPPO:", "Waaah!! Papa! Don't leave me!", false);
            blocking_say("MARINES:", "We're free from Morgan!!", false);
            blocking_say("MARINES:", "Thank you, Straw Hat & Zoro!", false);
            morgan_cs.set_visible(false);
            helmeppo.set_visible(false);
            for(int i = 0; i < 3; ++i) cs_grunts[i].set_visible(false);

            blocking_say("COBY:", "Visit Rika at the Tavern!", false);
            blocking_say("COBY:", "Then meet me at the Harbor!", false);
            coby.set_visible(false);
            coby_sh.set_visible(false);
            blocking_say("ZORO:", "Press [SELECT] to swap us!", false);
        }

        if(prog.ch2_beat == 0)
        {
            blocking_say("COBY:", "Everyone fears Capt. Morgan!", false);
            blocking_say("LUFFY:", "Let's check the Execution Yard!", true);
        }

        Facing dir = Facing::LEFT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            // Instant Character Swap [SELECT] between Luffy & Zoro after Beat 5!
            if(prog.ch2_beat >= 5 && !dialog_open && bn::keypad::select_pressed())
            {
                prog.playing_zoro = !prog.playing_zoro;
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(prog.playing_zoro ? zx : lx, prog.playing_zoro ? zy : ly);
                show_hud("CHARACTER SWAP!", prog.playing_zoro ? "Now controlling: ZORO" : "Now controlling: LUFFY", !prog.playing_zoro);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(214 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(218 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.ch2_beat >= 5 && prog.playing_zoro) ? zx : lx;
            bn::fixed& py = (prog.ch2_beat >= 5 && prog.playing_zoro) ? zy : ly;

            if(prog.ch2_beat < 4)
            {
                update_coby_follower(coby, coby_sh, cbx, cby, lx, ly, 26, tick);
                zoro.set_z_order(-(zoro.y().integer() + 14));
                rika.set_z_order(-(rika.y().integer() + 14));
                helmeppo.set_z_order(-(helmeppo.y().integer() + 14));
            }
            else
            {
                bn::fixed cx_a[5] = {lx, zx, 0, 0, 0}; bn::fixed cy_a[5] = {ly, zy, 0, 0, 0};
                bool ca_a[5] = {true, true, false, false, false};
                int act_s = prog.playing_zoro ? 1 : 0;
                if(prog.playing_zoro) update_crew_ai_1536(COLL_SHELLS_TOWN_1536, 0, act_s, luffy, luffy_sh, lx, ly, zx, zy, cx_a, cy_a, ca_a, tick);
                else update_crew_ai_1536(COLL_SHELLS_TOWN_1536, 1, act_s, zoro, zoro_sh, zx, zy, lx, ly, cx_a, cy_a, ca_a, tick);
                rika.set_z_order(-(rika.y().integer() + 14));
            }

            luffy.set_z_order(-(ly.integer() + 14));
            luffy_sh.set_position(lx, ly + 13);
            luffy_sh.set_z_order(200);
            if(prog.ch2_beat >= 4)
            {
                zoro.set_z_order(-(zy.integer() + 14));
                zoro_sh.set_position(zx, zy + 13);
                zoro_sh.set_z_order(200);
            }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(debug_skip_pressed()) { fade_out(); return GameState::SHELLS_TOWN_MORGAN; }

            // BEAT 2: Execution Yard — Rika's Rice Balls & Helmeppo
            if(prog.ch2_beat == 0 && abs_fx(lx + 244) < 72 && abs_fx(ly + 84) < 64)
            {
                prog.ch2_beat = 1;
                set_luffy_walk(luffy, Facing::LEFT, 0);
                blocking_say("RIKA:", "Zoro! I made rice balls!", false);
                blocking_say("HELMEPPO:", "Feeding a criminal? *STOMP*", false);
                for(int k = 0; k < 24; ++k)
                {
                    bn::core::update();
                    helmeppo.set_y(-88 - ((k / 4) & 1) * 3);
                }
                helmeppo.set_y(-88);
                blocking_say("HELMEPPO:", "We're executing him tomorrow!", false);
                blocking_say("HELMEPPO:", "His swords are in the Tower!", false);
                helmeppo.set_visible(false);
                rika.set_visible(false);
                blocking_say("ZORO:", "Tell her... it was delicious.", false);
                blocking_say("LUFFY:", "Join my crew, Zoro!", true);
                blocking_say("LUFFY:", "I'll raid the Marine Tower!", true);
                blocking_say("COBY:", "Enter the tallest tower gate!", false);
                continue;
            }

            // BEAT 3 ENTRY: Touch the Grand Arched Gate of the Tallest Marine Tower (64, -240)!
            if(prog.ch2_beat == 1 && abs_fx(lx - 64) < 38 && abs_fx(ly + 240) < 32)
            {
                blocking_say("LUFFY:", "Into the tallest Marine Tower!", true);
                fade_out();
                return GameState::MARINE_TOWER_ARC;
            }

            if(dialog_open)
            {
                if(prog.ch2_beat >= 5 && prog.playing_zoro) apply_breath(zoro, tick, 0);
                else apply_breath(luffy, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_SHELLS_TOWN_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_SHELLS_TOWN_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.ch2_beat >= 5 && prog.playing_zoro)
                {
                    set_zoro_walk(zoro, dir, walk_s, true);
                    zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04));
                }
                else
                {
                    set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                    luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04));
                }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.ch2_beat >= 5 && prog.playing_zoro)
                {
                    set_zoro_walk(zoro, dir, 0, false);
                    apply_breath(zoro, tick, 0);
                }
                else
                {
                    set_luffy_walk(luffy, dir, 0);
                    apply_breath(luffy, tick, 0);
                }
            }
            luffy.set_position(lx, ly);
            if(prog.ch2_beat >= 4) zoro.set_position(zx, zy);

            // Board dinghy at SE Harbor Pier (176, 168) -> Player's own free will!
            if(px >= 156 && py >= 152 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                if(prog.ch2_beat == 5)
                {
                    coby.set_visible(true);
                    coby.set_position(144, 152);
                    blocking_say("MARINES:", "Pirates! Leave this island!", false);
                    blocking_say("MARINES:", "...Wait. Thank you, Luffy!", false);
                    if(prog.playing_zoro)
                    {
                        blocking_say("COBY:", "Zoro! Take care of Luffy!", false);
                        blocking_say("ZORO:", "Heh. Good luck, Marine.", false);
                    }
                    else
                    {
                        blocking_say("COBY:", "Luffy! I'm joining the Marines!", false);
                        blocking_say("LUFFY:", "Shishishi! See ya, Coby!", true);
                    }
                    blocking_say("ZORO:", "Set sail for Orange Town!", false);
                    fade_out();

                    // Anime CHAPTER 2 CLEAR Splash Card!
                    bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
                    ui_vic.set_priority(0);
                    ui_bg.set_visible(false);
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, -38, "CHAPTER 2 CLEAR!", hud);
                    text_gen.set_left_alignment();
                    text_gen.generate(-44, -14, "FIRST MATE ZORO!", hud);
                    text_gen.generate(-44, 4, "ZORO PLAYABLE [SEL]", hud);
                    text_gen.generate(-44, 20, "NEXT: ORANGE TOWN", hud);
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 42, "Press [A] to Set Sail!", hud);
                    fade_in();
                    wait_frames(24);
                    while(true)
                    {
                        bn::core::update();
                        if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break;
                    }
                }
                else
                {
                    show_hud("BOARDING DINGHY...", "Sailing into East Blue!", false);
                    wait_frames(26);
                }
                prog.spawn_sea_at_shells = true;
                set_sea_spawn_near_island(prog, 2, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                // Post-Boss Food Foo Tavern Banquet with Rika (-16, 40)!
                if(prog.ch2_beat == 5 && !banquet_done && abs_fx(px + 16) < 48 && abs_fx(py - 40) < 48)
                {
                    banquet_done = true;
                    if(prog.playing_zoro)
                    {
                        blocking_say("RIKA:", "Mister Zoro! You're okay!!", false);
                        blocking_say("ZORO:", "Those rice balls saved me.", false);
                        blocking_say("RIKA:", "Have a feast! +500 Berries!", false);
                    }
                    else
                    {
                        blocking_say("RIKA:", "Thank you for saving Zoro!", false);
                        blocking_say("ZORO:", "Best meal I've had in weeks!", false);
                        blocking_say("LUFFY:", "MEAT & RICE BALLS! +500B!", true);
                    }
                    SaveSlot sv;
                    load_game_sram(sv);
                    sv.berries += 500;
                    save_game_sram(sv);
                    dialog_cooldown = 14;
                    continue;
                }

                for(int i = 0; i < 4; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 48 && abs_fx(py - landmarks[i].y) < 48)
                    {
                        set_portrait(portrait, (i == 2 && !prog.playing_zoro) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, i == 2 && !prog.playing_zoro);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // CHAPTER 2 DUNGEON: 153RD MARINE TOWER (4-FLOOR ARC + RUBBER BULLET IMMUNITY!)
    //   Floor 1: Marine Barracks (Swordsmen + Rifleman)
    //   Floor 2: Officer's Hall (Squad + Meat pickup + Helmeppo flees)
    //   Floor 3: Helmeppo's Armory (Reclaim Zoro's 3 Katanas)
    //   Floor 4: Morgan's Peak Chamber (Morgan spots & punches Luffy flying!)
    // =========================================================================
    GameState run_marine_tower_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        for(int floor = 1; floor <= 3; ++floor)
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::fixed lx = -104, ly = 72;
            bn::fixed cx = 0, cy = 0;
            bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

            bn::regular_bg_ptr bg = bn::regular_bg_items::bg_marine_floor.create_bg(0, 0);
            bg.set_camera(cam);
            bg.set_priority(3);
            bn::bg_palette_ptr bg_pal = bg.palette();

            bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_bg.set_priority(0);
            ui_bg.set_visible(false);

            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
            bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
            bn::sprite_ptr helmeppo = bn::sprite_items::npc_helmeppo.create_sprite(92, -32, 0);
            helmeppo.set_visible(floor >= 2);
            bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-48, -16, UI_MEAT);
            meat.set_visible(floor == 2);
            bn::sprite_ptr swords_drop = bn::sprite_items::ui_fx.create_sprite(48, 8, UI_STAR_BADGE);
            swords_drop.set_visible(false);

            bn::fixed gx[3] = {-12, 48, 96};
            bn::fixed gy[3] = {-12, 32, -8};
            int g_hp[3] = {
                (floor == 3 ? 85 : 70),
                (floor == 3 ? 85 : 70),
                (floor == 1 ? 80 : (floor == 2 ? 85 : 0))
            };
            int g_cd[3] = {34, 50, 64};
            int g_atk[3] = {0, 0, 0};
            bn::vector<bn::sprite_ptr, 3> grunts;
            for(int i = 0; i < 3; ++i)
            {
                bn::sprite_ptr g = bn::sprite_items::marine_grunt.create_sprite(gx[i], gy[i], 0);
                g.set_camera(cam);
                g.set_bg_priority(2);
                g.set_visible(g_hp[i] > 0);
                grunts.push_back(g);
            }

            bn::sprite_ptr bullet = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
            bullet.set_visible(false);
            bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
            vfx.set_visible(false);

            bn::sprite_ptr* fs[7] = {&luffy, &luffy_sh, &helmeppo, &meat, &swords_drop, &bullet, &vfx};
            for(int i = 0; i < 7; ++i) { fs[i]->set_camera(cam); fs[i]->set_bg_priority(2); }
            vfx.set_bg_priority(1); vfx.set_z_order(-250);

            bn::vector<bn::sprite_ptr, 5> l_hp_bar;
            for(int i = 0; i < 5; ++i)
            {
                bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
                s.set_bg_priority(0); s.set_z_order(-420); s.set_visible(false);
                l_hp_bar.push_back(s);
            }
            bn::vector<bn::sprite_ptr, 7> g_hp_bar;
            for(int i = 0; i < 7; ++i)
            {
                bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
                h.set_bg_priority(0); h.set_z_order(-420); h.set_visible(false);
                g_hp_bar.push_back(h);
            }

            bn::vector<bn::sprite_ptr, 64> hud;
            auto set_hud_bars = [&](bool vis) {
                ui_bg.set_item(bn::regular_bg_items::bg_ui_boss);
                ui_bg.set_visible(vis);
                for(int i = 0; i < 5; ++i) l_hp_bar[i].set_visible(vis);
                for(int i = 0; i < 7; ++i) g_hp_bar[i].set_visible(vis);
            };
            auto floor_say = [&](const char* l1, const char* l2) {
                set_hud_bars(false);
                ui_bg.set_item(bn::regular_bg_items::bg_ui_dialog);
                ui_bg.set_visible(true);
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(12);
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
                hud.clear();
                ui_bg.set_visible(false);
            };

            fade_in();
            if(floor == 1) floor_say("FLOOR 1: BARRACKS", "Shoot him! Wait... rubber?!");
            else if(floor == 2)
            {
                floor_say("HELMEPPO (FLOOR 2):", "Stop him! I'm running up!");
                helmeppo.set_visible(false);
            }
            else floor_say("HELMEPPO (FLOOR 3):", "Guards! Protect the swords!");

            set_hud_bars(true);
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68,
                floor == 1 ? "FLOOR 1: MARINE BARRACKS" :
                (floor == 2 ? "FLOOR 2: OFFICER'S HALL" : "FLOOR 3: HELMEPPO ARMORY"), hud);

            int total_hp = g_hp[0] + g_hp[1] + g_hp[2];
            int l_hp = 120, l_max = 120, l_st = 0, l_tm = 0, l_inv = 0, parry_w = 0;
            bool l_hit = false, bul_act = false, cleared = false, got_swords = (floor < 3), meat_act = (floor == 2);
            bn::fixed bx = 0, by = 0, bvx = 0, bvy = 0;
            Facing dir = Facing::RIGHT;
            int walk_t = 0, walk_s = 0, tick = 0, vfx_t = 0, shake = 0;

            while(true)
            {
                bn::core::update();
                ++tick;
                animate_mana_island_palette(bg_pal, tick);
                if(l_inv > 0) --l_inv;
                if(parry_w > 0) --parry_w;
                if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);

                if(!cleared)
                {
                    update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
                    update_bar(g_hp_bar, max_i(0, g_hp[0]) + max_i(0, g_hp[1]) + max_i(0, g_hp[2]), total_hp, UI_HP_BOSS_BASE);
                }

                if(meat_act && abs_fx(lx + 48) < 20 && abs_fx(ly + 16) < 20)
                {
                    meat_act = false; meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 45);
                }

                if(l_st == 0)
                {
                    bn::fixed dx = 0, dy = 0;
                    if(bn::keypad::left_held()) { dx = bn::fixed(-1.7); dir = Facing::LEFT; }
                    else if(bn::keypad::right_held()) { dx = bn::fixed(1.7); dir = Facing::RIGHT; }
                    if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
                    else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

                    if(!cleared && bn::keypad::l_pressed()) { parry_w = 12; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 10; l_inv = 12; } }
                    if(!cleared && l_st == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 18; l_hit = false; }
                    else if(!cleared && l_st == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 26; l_hit = false; }
                    else if(!cleared && l_st == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 20; l_hit = false; }
                    else if(l_st == 0)
                    {
                        if(dx != 0 || dy != 0)
                        {
                            if(map_box_walkable(COLL_MARINE_FLOOR, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                            if(map_box_walkable(COLL_MARINE_FLOOR, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                            if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                            set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                        }
                        else { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                    }
                }
                else
                {
                    --l_tm;
                    set_luffy_ship_combat_pose(luffy, dir, l_st, l_tm);
                    if(l_st == 4)
                    {
                        bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                        bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                        if(map_box_walkable(COLL_MARINE_FLOOR, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                        if(map_box_walkable(COLL_MARINE_FLOOR, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                    }
                    bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 12 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                    if(active_hit)
                    {
                        int dmg = (l_st == 1) ? 22 : ((l_st == 3) ? 18 : 8);
                        for(int i = 0; i < 3; ++i)
                        {
                            if(g_hp[i] > 0 && abs_fx(lx - gx[i]) < 42 && abs_fx(ly - gy[i]) < 34)
                            {
                                l_hit = true; g_hp[i] -= dmg; shake = 4;
                                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                                vfx.set_position(gx[i], gy[i]); vfx_t = 7;
                                if(g_hp[i] <= 0) grunts[i].set_visible(false);
                            }
                        }
                    }
                    if(l_tm <= 0) l_st = 0;
                }

                luffy.set_position(lx, ly); luffy.set_z_order(-(ly.integer() + 14));
                luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);

                int alive = 0;
                for(int i = 0; i < 3; ++i)
                {
                    if(g_hp[i] <= 0) continue;
                    ++alive;
                    bool is_rifle = (i == 2);
                    bn::fixed ddx = lx - gx[i], ddy = ly - gy[i];
                    bool flip = (ddx < 0);
                    if(g_atk[i] > 0)
                    {
                        --g_atk[i];
                        grunts[i].set_item(bn::sprite_items::marine_grunt, is_rifle ? (g_atk[i] > 10 ? 8 : 9) : (g_atk[i] > 10 ? 6 : 7));
                        grunts[i].set_horizontal_flip(flip);
                        if(is_rifle && g_atk[i] == 10 && !bul_act)
                        {
                            bul_act = true; bx = gx[i]; by = gy[i];
                            bvx = (ddx >= 0) ? bn::fixed(2.2) : bn::fixed(-2.2);
                            bvy = (ddy > 16) ? bn::fixed(0.6) : ((ddy < -16) ? bn::fixed(-0.6) : 0);
                            bullet.set_visible(true);
                        }
                        else if(!is_rifle && g_atk[i] == 8 && abs_fx(ddx) < 32 && abs_fx(ddy) < 28)
                        {
                            if(l_inv == 0 && parry_w == 0) { l_hp -= 12; l_inv = 26; shake = 5; }
                        }
                    }
                    else
                    {
                        bn::fixed sx = (ddx > 18) ? bn::fixed(0.85) : ((ddx < -18) ? bn::fixed(-0.85) : 0);
                        bn::fixed sy = (ddy > 14) ? bn::fixed(0.75) : ((ddy < -14) ? bn::fixed(-0.75) : 0);
                        if(is_rifle && abs_fx(ddx) < 60) sx = -sx;
                        if(map_box_walkable(COLL_MARINE_FLOOR, (gx[i] + sx).integer(), (gy[i] + 10).integer(), 6, 4)) gx[i] += sx;
                        if(map_box_walkable(COLL_MARINE_FLOOR, gx[i].integer(), (gy[i] + sy + 10).integer(), 6, 4)) gy[i] += sy;
                        int step = (tick / 10) & 1;
                        int f = (abs_fx(ddy) > abs_fx(ddx)) ? ((ddy >= 0 ? 0 : 2) + step) : (4 + step);
                        grunts[i].set_item(bn::sprite_items::marine_grunt, f);
                        grunts[i].set_horizontal_flip(abs_fx(ddy) <= abs_fx(ddx) && flip);
                        if(--g_cd[i] <= 0 && (is_rifle || (abs_fx(ddx) < 32 && abs_fx(ddy) < 28)))
                        {
                            g_cd[i] = is_rifle ? 78 : 50;
                            g_atk[i] = 20;
                        }
                    }
                    grunts[i].set_position(gx[i], gy[i]); grunts[i].set_z_order(-(gy[i].integer() + 14));
                }

                if(bul_act)
                {
                    bx += bvx; by += bvy;
                    bullet.set_position(bx, by);
                    if(abs_fx(bx - lx) < 16 && abs_fx(by - ly) < 16)
                    {
                        // Luffy is made of rubber: bullets bounce right off for 0 damage!
                        bul_act = false; bullet.set_visible(false);
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                        vfx.set_position(lx, ly); vfx_t = 8;
                    }
                    else if(!map_box_walkable(COLL_MARINE_FLOOR, bx.integer(), by.integer(), 2, 2))
                    {
                        bul_act = false; bullet.set_visible(false);
                    }
                }

                if(l_hp <= 0)
                {
                    floor_say("DEFEATED!", "Press A to retry Tower!");
                    fade_out();
                    return GameState::MARINE_TOWER_ARC;
                }

                if(!cleared && alive == 0)
                {
                    cleared = true; l_st = 0; bul_act = false; bullet.set_visible(false);
                    set_hud_bars(false);
                    if(floor == 1)
                    {
                        floor_say("FLOOR 1 CLEAR!", "Up NE stairs to Floor 2!");
                        hud.clear(); text_gen.set_center_alignment();
                        text_gen.generate(0, 68, "GO UP NE STAIRS TO FLOOR 2!", hud);
                    }
                    else if(floor == 2)
                    {
                        floor_say("FLOOR 2 CLEAR!", "Helmeppo fled to Floor 3!");
                        hud.clear(); text_gen.set_center_alignment();
                        text_gen.generate(0, 68, "GO UP NE STAIRS TO ARMORY!", hud);
                    }
                    else
                    {
                        floor_say("HELMEPPO:", "Eek! Take Zoro's 3 swords!");
                        helmeppo.set_visible(false);
                        swords_drop.set_visible(true);
                        hud.clear(); text_gen.set_center_alignment();
                        text_gen.generate(0, 68, "GRAB ZORO'S 3 KATANAS!", hud);
                    }
                }

                if(cleared && !got_swords)
                {
                    swords_drop.set_y(8 + ((tick / 10) % 3));
                    if(abs_fx(lx - 48) < 22 && abs_fx(ly - 8) < 22)
                    {
                        got_swords = true;
                        swords_drop.set_visible(false);
                        floor_say("GOT ZORO'S 3 KATANAS!", "Up NE stairs to the Peak!");
                        hud.clear(); text_gen.set_center_alignment();
                        text_gen.generate(0, 68, "UP NE STAIRS TO MORGAN!", hud);
                    }
                }

                if(cleared && got_swords && lx >= 100 && ly <= -48)
                {
                    fade_out();
                    break;
                }

                update_camera_512(cam, cx, cy, lx, ly);
                if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
            }
        }

        // --- FLOOR 4: MORGAN'S PEAK CHAMBER -> MORGAN PUNCHES LUFFY FLYING! ---
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::camera_ptr cam = bn::camera_ptr::create(0, 0);
            bn::regular_bg_ptr bg = bn::regular_bg_items::bg_morgan_chamber.create_bg(0, 0);
            bg.set_camera(cam);
            bg.set_priority(3);

            bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_bg.set_priority(0);
            ui_bg.set_visible(false);

            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(0, 64, 4);
            luffy.set_camera(cam); luffy.set_bg_priority(2);
            bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(0, -16, 0);
            morgan.set_camera(cam); morgan.set_bg_priority(2);
            bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 20, UI_HIT_STAR);
            vfx.set_camera(cam); vfx.set_bg_priority(1); vfx.set_visible(false);

            bn::vector<bn::sprite_ptr, 64> hud;
            auto peak_say = [&](const char* l1, const char* l2) {
                ui_bg.set_visible(true);
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(12);
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
                hud.clear();
                ui_bg.set_visible(false);
            };

            fade_in();
            peak_say("MORGAN:", "A rat in my Peak Chamber?!");
            peak_say("LUFFY:", "Oops! Wrong room! Shishishi!");
            peak_say("MORGAN:", "GET OUT OF MY TOWER!!");

            morgan.set_item(bn::sprite_items::morgan_boss, 13);
            for(int k = 0; k < 18; ++k) { bn::core::update(); morgan.set_y(-16 + k * bn::fixed(2.2)); }
            vfx.set_visible(true); vfx.set_position(0, 44);
            luffy.set_item(bn::sprite_items::luffy_combat_side, 12);
            wait_frames(10);
            for(int k = 0; k < 36; ++k)
            {
                bn::core::update();
                luffy.set_position(k * bn::fixed(1.8), 64 - k * bn::fixed(3.0));
                cam.set_position((k & 1) ? 4 : -4, 0);
            }
            fade_out();
        }

        // --- TOWER-LAUNCH GAG SHOT ---
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
            sky.set_priority(3);
            bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
            ui_bg.set_priority(0);

            bn::sprite_ptr tw_l = bn::sprite_items::shells_sea_l.create_sprite(-31, 16, 0);
            tw_l.set_bg_priority(2);
            bn::sprite_ptr tw_r = bn::sprite_items::shells_sea_r.create_sprite(31, 16, 0);
            tw_r.set_bg_priority(2);
            bn::sprite_ptr luffy = bn::sprite_items::luffy_combat_side.create_sprite(6, -12, 12);
            luffy.set_bg_priority(1);

            bn::vector<bn::sprite_ptr, 64> hud;
            text_gen.set_center_alignment();
            text_gen.generate(0, -68, "LUFFY: WHOAAAAAAA!!", hud);
            text_gen.generate(0, 68, "FLYING TO EXECUTION YARD!", hud);

            fade_in(6);
            for(int k = 0; k < 105; ++k)
            {
                bn::core::update();
                luffy.set_position(6 - k * bn::fixed(1.25), -12 - k * bn::fixed(0.25) + (k * k) / 140);
                set_tilt(luffy, k * 14);
            }
            fade_out(6);
        }

        prog.ch2_beat = 3;
        return GameState::SHELLS_TOWN_EXPLORE;
    }

    // =========================================================================
    // ACT 4B: FULL 1536x1536 ISOMETRIC 2.5D ORANGE TOWN EXPLORATION!
    // - SE Wooden Harbor Pier -> Buggy's Big Top Ship ->
    //   Central Town Square -> Chouchou's Pet Food Shop -> Buggy's Town Hall!
    // =========================================================================
    GameState run_orange_town_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        // Spawn cleanly based on Chapter 3 story beat (all BFS-verified on 1536x1536 Orange Town!)
        //   SE Pier: (256, 190) | Harbor Plaza: (64, 128) | Pet Food Shop: (0, 16) | Buggy Town Hall: (-192, 80)
        bn::fixed lx = (prog.ch3_beat == 0) ? bn::fixed(256) :
                       (prog.ch3_beat == 1 ? bn::fixed(64) :
                       (prog.ch3_beat == 2 ? bn::fixed(0) :
                       (prog.ch3_beat == 3 ? bn::fixed(-64) : bn::fixed(-160))));
        bn::fixed ly = (prog.ch3_beat == 0) ? bn::fixed(190) :
                       (prog.ch3_beat == 1 ? bn::fixed(128) :
                       (prog.ch3_beat == 2 ? bn::fixed(28) :
                       (prog.ch3_beat == 3 ? bn::fixed(64) : bn::fixed(92))));
        bn::fixed zx = lx + 20, zy = ly + 6;
        bn::fixed nx_p = lx - 20, ny_p = ly + 6;

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_orange_town.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_orange_town_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        luffy.set_horizontal_flip(true);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);

        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);

        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(
            (prog.ch3_beat == 0) ? bn::fixed(64) : nx_p,
            (prog.ch3_beat == 0) ? bn::fixed(124) : ny_p,
            0
        );
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nami.x(), nami.y() + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.ch3_beat == 0 || prog.ch3_beat >= 4);
        nami_sh.set_visible(prog.ch3_beat == 0 || prog.ch3_beat >= 4);

        // Story encounter NPCs (reusing the 5 pirate bandits as Buggy's Crew!)
        bn::sprite_ptr mohji_npc = bn::sprite_items::mohji_boss.create_sprite(0, 8, 0);
        mohji_npc.set_visible(prog.ch3_beat == 1);
        bn::sprite_ptr cabaji_npc = bn::sprite_items::cabaji_boss.create_sprite(-104, 60, 0);
        cabaji_npc.set_visible(prog.ch3_beat == 2);
        bn::sprite_ptr buggy_npc = bn::sprite_items::buggy_boss.create_sprite(-192, 72, 0);
        buggy_npc.set_visible(prog.ch3_beat == 3);
        bn::sprite_ptr crew_a = bn::sprite_items::alvida_pirate_a.create_sprite(42, 114, 0);
        crew_a.set_visible(prog.ch3_beat == 0);
        bn::sprite_ptr crew_b = bn::sprite_items::alvida_pirate_b.create_sprite(86, 114, 0);
        crew_b.set_visible(prog.ch3_beat == 0);

        bn::sprite_ptr boat = (prog.ship_tier >= 1) ? bn::sprite_items::going_merry.create_sprite(296, 236, 3) : bn::sprite_items::boat_battle.create_sprite(296, 240, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[14] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &mohji_npc, &cabaji_npc, &buggy_npc, &crew_a, &crew_b, &boat, &dust, &vfx
        };
        for(int i = 0; i < 14; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true)
            {
                bn::core::update();
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
            }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[4] = {
            {  64,  128, "ORANGE TOWN HARBOR:", "Quiet port of Mayor Boodle!"},
            { 196,  152, "BUGGY'S BIG TOP:",    "Buggy Pirates moored here!"},
            {   0,   16, "PET FOOD SHOP:",      "Chouchou guards this shop!"},
            {-192,   80, "BUGGY'S TOWN HALL:",  "Buggy's Orange Town HQ!"}
        };

        fade_in();

        // Story beat intros & post-boss epilogue
        if(prog.ch3_beat == 0)
        {
            blocking_say("ZORO:", "Orange Town looks deserted...", false);
            blocking_say("LUFFY:", "Someone's running in the plaza!", true);
        }
        else if(prog.ch3_beat == 1)
        {
            blocking_say("NAMI:", "Sorry about Buggy's cage trap!", false);
            blocking_say("NAMI:", "Mohji & Richie are at the Pet Shop!", false);
            blocking_say("LUFFY:", "Let's save Chouchou's shop!", true);
        }
        else if(prog.ch3_beat == 2)
        {
            blocking_say("LUFFY:", "Mohji & Richie are done!", true);
            blocking_say("ZORO:", "Cabaji's waiting in the square.", false);
            blocking_say("ZORO:", "Leave that swordsman to me!", false);
        }
        else if(prog.ch3_beat == 3)
        {
            blocking_say("ZORO:", "Cabaji's down! Now get Buggy!", false);
            blocking_say("LUFFY:", "Time to smash Buggy at Town Hall!", true);
        }
        else if(prog.ch3_beat == 4)
        {
            prog.ch3_beat = 5;
            prog.buggy_cleared = true;
            prog.nami_joined = true;
            prog.log_pose_idx = 4; // Syrup Village!
            SaveSlot sv;
            load_game_sram(sv);
            if(sv.buggy_cleared == 0) sv.berries += 2500;
            sv.story_step = 4;
            sv.buggy_cleared = 1;
            sv.nami_joined = 1;
            save_game_sram(sv);

            blocking_say("NAMI:", "You really sent Buggy flying!!", false);
            blocking_say("LUFFY:", "Be my Navigator, Nami!", true);
            blocking_say("NAMI:", "Deal! I'll navigate to Grand Line!", false);
            blocking_say("NAMI:", "Press [SELECT] to swap Luffy/Zoro/Nami!", false);
            blocking_say("ZORO:", "Head to the SE Pier when ready!", false);
        }

        Facing dir = Facing::LEFT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0;
        int dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            // Instant Character Swap [SELECT] (Luffy -> Zoro, or Luffy -> Zoro -> Nami after Ch3!)
            if(!dialog_open && bn::keypad::select_pressed())
            {
                int max_chars = prog.nami_joined ? 3 : 2;
                prog.active_char = (prog.active_char + 1) % max_chars;
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : nx_p);
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ny_p);
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" : "Now controlling: NAMI"),
                         prog.active_char == 0);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(236 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(240 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : nx_p);
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ny_p);

            // Autonomous obstacle-avoiding Straw Hat crew AI!
            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, 0, 0}; bn::fixed cy_a[5] = {ly, zy, ny_p, 0, 0};
                bool ca_a[5] = {true, true, prog.ch3_beat >= 4, false, false};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_ORANGE_TOWN_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_ORANGE_TOWN_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.ch3_beat >= 4 && prog.active_char != 2) update_crew_ai_1536(COLL_ORANGE_TOWN_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14));
            luffy_sh.set_position(lx, ly + 13);
            luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14));
            zoro_sh.set_position(zx, zy + 13);
            zoro_sh.set_z_order(200);
            if(nami.visible())
            {
                nami.set_z_order(-(nami.y().integer() + 14));
                nami_sh.set_position(nami.x(), nami.y() + 13);
                nami_sh.set_z_order(200);
            }
            mohji_npc.set_z_order(-(mohji_npc.y().integer() + 24));
            cabaji_npc.set_z_order(-(cabaji_npc.y().integer() + 14));
            buggy_npc.set_z_order(-(buggy_npc.y().integer() + 14));
            crew_a.set_z_order(-(crew_a.y().integer() + 14));
            crew_b.set_z_order(-(crew_b.y().integer() + 14));

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            // STORY TRIGGER 1: Harbor Plaza — Nami & Buggy's Crew Ambush!
            if(prog.ch3_beat == 0 && abs_fx(px - 64) < 60 && abs_fx(py - 128) < 56)
            {
                blocking_say("NAMI:", "Hey! Help me lose Buggy's pirates!", false);
                blocking_say("BUGGY CREW:", "Hand over that Grand Line map!", false);
                blocking_say("LUFFY:", "A map to the Grand Line? I'll help!", true);
                fade_out();
                return GameState::ORANGE_TOWN_BOSS_ARC;
            }

            // STORY TRIGGER 2: Pet Food Shop — Mohji & Richie Mini-Boss!
            if(prog.ch3_beat == 1 && abs_fx(px) < 58 && abs_fx(py - 16) < 54)
            {
                blocking_say("MOHJI:", "Beast Tamer Mohji! Sic 'em, Richie!", false);
                blocking_say("LUFFY:", "Nobody burns Chouchou's shop!", true);
                fade_out();
                return GameState::ORANGE_TOWN_BOSS_ARC;
            }

            // STORY TRIGGER 3: Central Square — Mandatory Playable Zoro vs. Cabaji!
            if(prog.ch3_beat == 2 && abs_fx(px + 104) < 58 && abs_fx(py - 60) < 54)
            {
                blocking_say("CABAJI:", "Acrobat Cabaji! Face my blade!", false);
                blocking_say("ZORO:", "Step back, Luffy! I'm fighting him!", false);
                fade_out();
                return GameState::ORANGE_TOWN_BOSS_ARC;
            }

            // STORY TRIGGER 4: Buggy's Town Hall — Main Boss: Buggy the Clown!
            if(prog.ch3_beat == 3 && abs_fx(px + 192) < 62 && abs_fx(py - 80) < 58)
            {
                blocking_say("BUGGY:", "Flashy! Who dared mock my nose?!", false);
                blocking_say("LUFFY:", "Big red nose!! Here I come!", true);
                fade_out();
                return GameState::ORANGE_TOWN_BOSS_ARC;
            }

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else apply_breath(nami, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_ORANGE_TOWN_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_ORANGE_TOWN_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0)
                {
                    set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                    luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04));
                }
                else if(prog.active_char == 1)
                {
                    set_zoro_walk(zoro, dir, walk_s, true);
                    zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04));
                }
                else
                {
                    set_nami_walk(nami, dir, walk_s, true);
                    nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04));
                }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.ch3_beat >= 4) nami.set_position(nx_p, ny_p);

            // Board dinghy at SE Wooden Harbor Pier -> Chapter 3 Clear Splash Card when done!
            if(px >= 238 && py >= 176 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                if(prog.ch3_beat == 5)
                {
                    blocking_say("NAMI:", "Next stop: Syrup Village!", false);
                    blocking_say("LUFFY:", "Shishishi! Let's get a real ship!", true);
                    fade_out();

                    bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
                    ui_vic.set_priority(0);
                    ui_bg.set_visible(false);
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, -38, "CHAPTER 3 CLEAR!", hud);
                    text_gen.set_left_alignment();
                    text_gen.generate(-44, -14, "NAVIGATOR NAMI!", hud);
                    text_gen.generate(-44, 4, "3-HERO SWAP [SEL]", hud);
                    text_gen.generate(-44, 20, "NEXT: SYRUP VILLAGE", hud);
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 42, "Press [A] to Set Sail!", hud);
                    fade_in();
                    wait_frames(24);
                    while(true)
                    {
                        bn::core::update();
                        if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break;
                    }
                }
                else
                {
                    show_hud("BOARDING DINGHY...", "Sailing into East Blue!", false);
                    wait_frames(26);
                }
                set_sea_spawn_near_island(prog, 3, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 4; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 56 && abs_fx(py - landmarks[i].y) < 56)
                    {
                        set_portrait(portrait, (i == 3 && prog.active_char == 0) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, i == 3 && prog.active_char == 0);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // CHAPTER 3 BOSS ARENA ARC:
    //   beat 0: Buggy's 5-Pirate Crew Ambush (reusing alvida_pirate_a..e!)
    //   beat 1: Mini-Boss — Luffy vs. Mohji & Richie (64x64 Lion Tamer!)
    //   beat 2: Mini-Boss — Mandatory Playable Zoro vs. Cabaji (Fire Breath & Spin!)
    //   beat 3: Main Boss — Luffy vs. Buggy the Clown (2-Phase Bara Bara + Buggy Ball!)
    // =========================================================================
    GameState run_orange_town_boss_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        int beat = prog.ch3_beat;
        bool as_zoro = (beat == 2);

        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -64, ly = -56;
        bn::fixed bx = 56, by = -56;
        bn::fixed cx = 0, cy = -56;
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        // Reuse the crisp 512x512 Sword of Mana courtyard arena for tight 60fps boss duels!
        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_arena_orange.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_arena_orange_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr hero = as_zoro ? bn::sprite_items::npc_zoro.create_sprite(lx, ly, 6)
                                      : bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        bn::sprite_ptr hero_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        hero.set_camera(cam); hero.set_bg_priority(2);
        hero_sh.set_camera(cam); hero_sh.set_bg_priority(2);
        LuffyRubberArm rubber_arm(cam);

        // Spectators cheering on the perimeter!
        bn::sprite_ptr spec_ally = as_zoro ? bn::sprite_items::luffy_walk.create_sprite(-104, -104, 0)
                                           : bn::sprite_items::npc_zoro.create_sprite(-104, -104, 0);
        spec_ally.set_camera(cam); spec_ally.set_bg_priority(2); spec_ally.set_z_order(90);
        bn::sprite_ptr spec_nami = bn::sprite_items::npc_nami.create_sprite(-76, -110, 0);
        spec_nami.set_camera(cam); spec_nami.set_bg_priority(2); spec_nami.set_z_order(90);

        // Buggy Crew bandits (alvida_pirate_a..e) — active fighters on beat 0, spectators on beat 3!
        bn::fixed cr_x[5] = {16, 48, 64, 32, 56};
        bn::fixed cr_y[5] = {-72, -40, -64, -80, -24};
        int cr_hp[5] = {75, 85, 80, 75, 95};
        int cr_cd[5] = {32, 48, 60, 40, 56};
        int cr_atk[5] = {0, 0, 0, 0, 0};
        bn::sprite_ptr p_a = bn::sprite_items::alvida_pirate_a.create_sprite(cr_x[0], cr_y[0], 8);
        bn::sprite_ptr p_b = bn::sprite_items::alvida_pirate_b.create_sprite(cr_x[1], cr_y[1], 8);
        bn::sprite_ptr p_c = bn::sprite_items::alvida_pirate_c.create_sprite(cr_x[2], cr_y[2], 8);
        bn::sprite_ptr p_d = bn::sprite_items::alvida_pirate_d.create_sprite(cr_x[3], cr_y[3], 8);
        bn::sprite_ptr p_e = bn::sprite_items::alvida_pirate_e.create_sprite(cr_x[4], cr_y[4], 8);
        bn::sprite_ptr* crew_ptrs[5] = {&p_a, &p_b, &p_c, &p_d, &p_e};
        for(int i = 0; i < 5; ++i)
        {
            crew_ptrs[i]->set_camera(cam);
            crew_ptrs[i]->set_bg_priority(2);
            crew_ptrs[i]->set_horizontal_flip(true);
                        if(beat == 0) crew_ptrs[i]->set_visible(true);
            else if(beat == 3 && (i == 3 || i == 4))
            {
                crew_ptrs[i]->set_position(88 + (i - 3) * 22, -104 + (i - 3) * 10);
                crew_ptrs[i]->set_z_order(90);
                crew_ptrs[i]->set_visible(true);
            }
            else crew_ptrs[i]->set_visible(false);
        }

        // Boss sprite (only used on beats 1, 2, 3)
        bn::sprite_ptr boss = (beat == 1) ? bn::sprite_items::mohji_boss.create_sprite(bx, by, 1) :
                              ((beat == 2) ? bn::sprite_items::cabaji_boss.create_sprite(bx, by, 1)
                                           : bn::sprite_items::buggy_boss.create_sprite(bx, by, 1));
        boss.set_camera(cam); boss.set_bg_priority(2);
        boss.set_horizontal_flip(true);
        bn::fixed b_sc = bn::fixed(1.0);
        boss.set_scale(b_sc, b_sc);
        boss.set_visible(beat >= 1);
        bn::sprite_ptr boss_sh = bn::sprite_items::ui_fx.create_sprite(bx, by + 24, UI_GROUND_SHADOW);
        boss_sh.set_camera(cam); boss_sh.set_bg_priority(2);
        boss_sh.set_scale(bn::fixed(1.75), bn::fixed(1.25));
        boss_sh.set_visible(beat >= 1);
        bn::sprite_palette_ptr b_pal = boss.palette();
        b_pal.set_fade_intensity(0);

        bn::sprite_ptr proj = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        proj.set_camera(cam); proj.set_bg_priority(2); proj.set_visible(false);
        bn::sprite_ptr proj2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        proj2.set_camera(cam); proj2.set_bg_priority(2); proj2.set_visible(false);
        bn::sprite_ptr proj3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        proj3.set_camera(cam); proj3.set_bg_priority(2); proj3.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_camera(cam); vfx.set_bg_priority(1); vfx.set_z_order(-250); vfx.set_visible(false);
        bn::sprite_ptr vfx_ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
        vfx_ring.set_camera(cam); vfx_ring.set_bg_priority(1); vfx_ring.set_z_order(-245); vfx_ring.set_visible(false);
        bn::sprite_ptr danger = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger.set_camera(cam); danger.set_bg_priority(2); danger.set_z_order(180); danger.set_visible(false);
        bn::sprite_ptr danger2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger2.set_camera(cam); danger2.set_bg_priority(2); danger2.set_z_order(180); danger2.set_visible(false);
        bn::sprite_ptr danger3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger3.set_camera(cam); danger3.set_bg_priority(2); danger3.set_z_order(180); danger3.set_visible(false);
        bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-16, -52, UI_MEAT);
        meat.set_camera(cam); meat.set_bg_priority(2); meat.set_visible(false);

        bn::vector<bn::sprite_ptr, 5> l_hp_bar;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
            s.set_bg_priority(0); s.set_z_order(-420);
            l_hp_bar.push_back(s);
        }
        bn::vector<bn::sprite_ptr, 7> b_hp_bar;
        bn::vector<bn::sprite_ptr, 7> b_poise_bar;
        for(int i = 0; i < 7; ++i)
        {
            bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
            h.set_bg_priority(0); h.set_z_order(-420);
            b_hp_bar.push_back(h);
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -59, UI_POISE_BASE + 4);
            p.set_bg_priority(0); p.set_z_order(-420);
            p.set_visible(beat >= 1);
            b_poise_bar.push_back(p);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_banner = [&](const char* msg) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, msg, hud);
        };

        fade_in();
        set_banner(
            beat == 0 ? "=== BUGGY'S 5-PIRATE CREW ===" :
            (beat == 1 ? "=== MINI-BOSS: MOHJI & RICHIE ===" :
            (beat == 2 ? "=== ZORO DUEL: ACROBAT CABAJI ===" : "=== BOSS: BUGGY THE CLOWN ==="))
        );
        wait_frames(46);
        set_banner(as_zoro ? "ZORO: B:Slash A:Tatsumaki R:Heavy L:Parry" : "B:Pistol A:Gatling R:Whip L:Parry");

        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0;
        int l_st = 0, l_tm = 0, l_cd = 0, l_inv = 0, parry_w = 0;
        bool l_hit = false, meat_act = false;

        int b_max = (beat == 0) ? 410 : (beat == 1 ? 380 : (beat == 2 ? 420 : 560));
        int b_hp = b_max, b_poise = 190, b_max_poise = 190;
        int b_st = 0, b_tm = 34, b_mv = 0, b_flash = 0;
        bool b_hit = false, p2 = false, b_left = true;
        bool proj_act = false, proj_reflected = false;
        bn::fixed prx = 0, pry = 0, prvx = 0, prvy = 0;
        bool p2_act = false, p3_act = false;
        bn::fixed p2x = 0, p2y = 0, p2vx = 0, p2vy = 0, p3x = 0, p3y = 0, p3vx = 0, p3vy = 0;

        int tick = 0, vfx_t = 0, ring_t = 0, shake = 0, hitstop = 0;

        while(true)
        {
            bn::core::update();
            if(hitstop > 0) { --hitstop; cam.set_position(cx + ((hitstop & 1) ? 3 : -3), cy); continue; }
            ++tick;
            animate_boss_arena_palette(bg_pal, tick);
            if(l_inv > 0) --l_inv;
            if(l_cd > 0) --l_cd;
            if(parry_w > 0) --parry_w;
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(ring_t > 0)
            {
                --ring_t;
                if(ring_t == 0) vfx_ring.set_visible(false);
                else { bn::fixed sc = bn::fixed(0.6) + bn::fixed(10 - ring_t) * bn::fixed(0.12); vfx_ring.set_scale(sc, sc); }
            }
            if(b_flash > 0)
            {
                --b_flash;
                b_pal.set_fade(bn::colors::white, (b_flash > 0) ? bn::fixed(0.75) : bn::fixed(0));
            }
            else b_pal.set_fade_intensity(0);

            int cur_enemy_hp = (beat == 0)
                ? (max_i(0, cr_hp[0]) + max_i(0, cr_hp[1]) + max_i(0, cr_hp[2]) + max_i(0, cr_hp[3]) + max_i(0, cr_hp[4]))
                : max_i(0, b_hp);
            update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
            update_bar(b_hp_bar, cur_enemy_hp, b_max, UI_HP_BOSS_BASE);
            if(beat >= 1) update_bar(b_poise_bar, b_poise, b_max_poise, UI_POISE_BASE);

            if(!meat_act && cur_enemy_hp <= b_max / 2 && cur_enemy_hp > 0)
            {
                meat_act = true;
                meat.set_visible(true);
                meat.set_position(-16, -52);
                if(beat == 3 && !p2)
                {
                    p2 = true;
                    set_banner("PHASE 2: CHOP-CHOP FESTIVAL!!");
                }
            }
            if(meat_act)
            {
                meat.set_y(-52 + ((tick / 12) % 3));
                if(abs_fx(lx + 16) < 22 && abs_fx(ly + 52) < 22)
                {
                    meat_act = false; meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 40);
                }
            }

            // Hero Controls (Luffy or Mandatory Playable Zoro on Beat 2!)
            if(l_st == 0)
            {
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.75); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.75); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.55); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.55); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed()) { parry_w = 14; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 11; l_inv = 13; } else { dir = face_toward(lx, ly, bx, by); } }
                if(l_st == 0 && l_cd == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 18; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 26; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 20; l_hit = false; }
                else if(l_st == 0)
                {
                    if(dx != 0 || dy != 0)
                    {
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                        if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                        if(as_zoro) set_zoro_walk(hero, dir, walk_s, true);
                        else set_luffy_walk(hero, dir, WALK_SEQ[walk_s]);
                    }
                    else
                    {
                        if(as_zoro) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_zoro, 15); hero.set_horizontal_flip(dir != Facing::LEFT); } else set_zoro_walk(hero, dir, 0, false); }
                        else if(parry_w > 0) { hero.set_item(bn::sprite_items::luffy_combat_side, 11); hero.set_horizontal_flip(dir == Facing::LEFT); } else set_luffy_walk(hero, dir, 0);
                        apply_breath(hero, tick, 0);
                    }
                }
            }
            else
            {
                --l_tm;
                if(as_zoro)
                {
                    int zf = (l_st == 4) ? 6 : ((l_st == 1) ? ((l_tm > 9) ? 9 : 11) : ((l_st == 2) ? (((tick / 4) & 1) ? 12 : 13) : 14));
                    hero.set_item(bn::sprite_items::npc_zoro, zf);
                    hero.set_horizontal_flip(dir == Facing::LEFT);
                }
                else set_luffy_ship_combat_pose(hero, dir, l_st, l_tm);

                if(l_st == 4 || (as_zoro && l_st == 2 && l_tm > 14))
                {
                    bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                    bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                }

                bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 13 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                if(active_hit)
                {
                    int dmg = (l_st == 1) ? 24 : ((l_st == 3) ? 20 : 8);
                    if(beat == 0)
                    {
                        for(int i = 0; i < 5; ++i)
                        {
                            if(cr_hp[i] > 0 && abs_fx(lx - cr_x[i]) < 44 && abs_fx(ly - cr_y[i]) < 36)
                            {
                                l_hit = true; cr_hp[i] -= dmg; shake = 4;
                                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                                vfx.set_position(cr_x[i], cr_y[i]); vfx_t = 7;
                                if(cr_hp[i] <= 0) crew_ptrs[i]->set_visible(false);
                            }
                        }
                    }
                    else
                    {
                        int reach_x = (beat == 1 || beat == 3) ? 56 : 46;
                        int reach_y = (beat == 1 || beat == 3) ? 46 : 38;
                        if(abs_fx(lx - bx) < reach_x && abs_fx(ly - by) < reach_y)
                        {
                            l_hit = true;
                            b_hp -= (b_st == 4) ? (dmg + 12) : dmg;
                            b_poise -= (l_st == 3) ? 16 : 9;
                            b_flash = 6; hitstop = 3; shake = 5;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                            vfx.set_position(bx, by); vfx_t = 8;
                        }
                    }
                }
                if(l_tm <= 0) { l_cd = (l_st == 2) ? 10 : 5; l_st = 0; }
            }

            bn::fixed fist_x = lx, fist_y = ly;
            bool arm_ext = (!as_zoro && beat >= 1) ? rubber_arm.update(lx, ly, dir, l_st, l_tm, tick, fist_x, fist_y) : false;
            if(arm_ext && (l_st == 1 || (l_st == 2 && (l_tm % 8 == 0))) && !l_hit)
            {
                int admg = (l_st == 1) ? 24 : 8;
                if(b_hp > 0 && abs_fx(fist_x - bx) < 34 && abs_fx(fist_y - by) < 32)
                {
                    l_hit = true;
                    b_hp -= (b_st == 4) ? (admg + 12) : admg;
                    b_poise -= 10; b_flash = 6; hitstop = 3; shake = 5;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 8;
                }
            }
            hero.set_position(lx, ly);
            hero.set_visible((l_inv == 0) || ((l_inv & 2) == 0));
            hero.set_z_order(-(ly.integer() + 14));
            hero_sh.set_position(lx, ly + 13); hero_sh.set_z_order(200);

            // ENEMY AI: Beat 0 (5 Buggy Crew Pirates) vs Beats 1..3 (Mohji / Cabaji / Buggy!)
            if(beat == 0)
            {
                int alive = 0;
                for(int i = 0; i < 5; ++i)
                {
                    if(cr_hp[i] <= 0) continue;
                    ++alive;
                    bn::fixed ddx = lx - cr_x[i], ddy = ly - cr_y[i];
                    bool flip = false;
                    int dbase = bandit_dir_base(ddx, ddy, flip);
                    if(cr_atk[i] > 0)
                    {
                        --cr_atk[i];
                        int f = dbase + ((cr_atk[i] > 10) ? 2 : 3);
                        if(i == 0) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_a, f);
                        else if(i == 1) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_b, f);
                        else if(i == 2) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_c, f);
                        else if(i == 3) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_d, f);
                        else crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_e, f);
                        crew_ptrs[i]->set_horizontal_flip(flip);
                        if(cr_atk[i] == 8 && abs_fx(ddx) < 34 && abs_fx(ddy) < 28 && l_inv == 0 && parry_w == 0)
                        {
                            l_hp -= 10; l_inv = 26; shake = 5;
                        }
                    }
                    else
                    {
                        bn::fixed sx = (ddx > 18) ? bn::fixed(0.75) : ((ddx < -18) ? bn::fixed(-0.75) : 0);
                        bn::fixed sy = (ddy > 14) ? bn::fixed(0.65) : ((ddy < -14) ? bn::fixed(-0.65) : 0);
                        if(map_box_walkable(COLL_SHELLS_ARENA, (cr_x[i] + sx).integer(), (cr_y[i] + 10).integer(), 6, 4)) cr_x[i] += sx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, cr_x[i].integer(), (cr_y[i] + sy + 10).integer(), 6, 4)) cr_y[i] += sy;
                        int f = dbase + ((tick / 10) & 1);
                        if(i == 0) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_a, f);
                        else if(i == 1) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_b, f);
                        else if(i == 2) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_c, f);
                        else if(i == 3) crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_d, f);
                        else crew_ptrs[i]->set_item(bn::sprite_items::alvida_pirate_e, f);
                        crew_ptrs[i]->set_horizontal_flip(flip);
                        if(--cr_cd[i] <= 0 && abs_fx(ddx) < 34 && abs_fx(ddy) < 28) { cr_cd[i] = 56; cr_atk[i] = 20; }
                    }
                    crew_ptrs[i]->set_position(cr_x[i], cr_y[i]);
                    crew_ptrs[i]->set_z_order(-(cr_y[i].integer() + 14));
                }
                if(alive == 0)
                {
                    set_banner("BUGGY'S CREW DEFEATED!");
                    wait_frames(55);
                    prog.ch3_beat = 1;
                    fade_out();
                    return GameState::ORANGE_TOWN_EXPLORE;
                }
            }
            else
            {
                if(b_poise <= 0 && b_st < 4 && b_hp > 0)
                {
                    b_st = 4; b_tm = 48; b_poise = b_max_poise;
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    set_banner("BOSS STAGGERED! 1.4x DMG!"); boss.set_scale(b_sc, b_sc);
                }

                if(b_hp <= 0)
                {
                    b_pal.set_fade_intensity(0);
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false); proj.set_visible(false); proj2.set_visible(false); proj3.set_visible(false);
                    update_bar(b_hp_bar, 0, b_max, UI_HP_BOSS_BASE);
                    if(beat == 3)
                    {
                        set_banner("GOMU GOMU NO BAZOOKA!!");
                        for(int k = 0; k < 44; ++k)
                        {
                            bn::core::update();
                            boss.set_position(bx + k * bn::fixed(2.6), by - k * bn::fixed(2.0));
                            set_tilt(boss, k * 18);
                        }
                    }
                    else
                    {
                        set_banner(beat == 1 ? "MOHJI & RICHIE DEFEATED!" : "CABAJI DEFEATED BY ZORO!");
                        wait_frames(64);
                    }
                    prog.ch3_beat = beat + 1;
                    fade_out();
                    return GameState::ORANGE_TOWN_EXPLORE;
                }

                // Boss State Machine (0=Chase, 1=Telegraph, 2=Attack, 3=Recover, 4=Stagger)
                if(b_st == 0)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    bn::fixed spd = (beat == 3 && p2) ? bn::fixed(1.25) : bn::fixed(0.92);
                    bn::fixed dmx = lx - bx, dmy = ly - by;
                    bn::fixed sx = (dmx > 16) ? spd : ((dmx < -16) ? -spd : 0);
                    bn::fixed sy = (dmy > 14) ? spd : ((dmy < -14) ? -spd : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (bx + sx).integer(), (by + 10).integer(), 8, 5)) bx += sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + sy + 10).integer(), 8, 5)) by += sy;
                    b_left = (lx < bx);
                    int wf = (abs_fx(dmy) > abs_fx(dmx)) ? ((dmy >= 0 ? 3 : 7) + ((tick / 10) & 1)) : (5 + ((tick / 10) & 1));
                    if(beat == 1) boss.set_item(bn::sprite_items::mohji_boss, wf);
                    else if(beat == 2) boss.set_item(bn::sprite_items::cabaji_boss, wf);
                    else boss.set_item(bn::sprite_items::buggy_boss, p2 ? (12 + ((tick / 8) & 1)) : wf);
                    boss.set_horizontal_flip(b_left);
                    if(--b_tm <= 0)
                    {
                        b_st = 1; b_mv = (b_mv + 1) % 3; b_tm = (beat == 3 && p2) ? 20 : 26; b_hit = false;
                        if(beat == 1) set_banner(b_mv == 0 ? "RICHIE CLAW RUSH! [L]" : (b_mv == 1 ? "LION POUNCE SLAM! [L]" : "BEAST TAMER SHOCKWAVE! [L]"));
                        else if(beat == 2) set_banner(b_mv == 0 ? "UNICYCLE SPIN SLASH! [L]" : (b_mv == 1 ? "3-WAY FIRE BREATH! [L]" : "ACROBAT BACKFLIP TOPS! [L]"));
                        else set_banner(b_mv == 0 ? "3-KNIFE BARA SPREAD! [L]" : (b_mv == 1 ? "BUGGY BALL! PARRY [L] BACK!" : "BARA BARA FESTIVAL AMBUSH! [L]"));
                    }
                }
                else if(b_st == 1)
                {
                    if(b_tm > 8) { b_left = (lx < bx); boss.set_horizontal_flip(b_left); }
                    bool d_vis = (tick / 4) % 2 == 0;
                    int d_dir = b_left ? -1 : 1;
                    danger.set_visible(d_vis); danger.set_position(bx + d_dir * 24, by + 10);
                    danger2.set_visible(d_vis); danger2.set_position(bx + d_dir * 42, by + 10);
                    danger3.set_visible(d_vis); danger3.set_position(bx + d_dir * 60, by + 10);
                    if(--b_tm <= 0)
                    {
                        b_st = 2; b_tm = 20; shake = 5;
                        // Buggy Move 2: Bara-Bara Split & Teleport behind Luffy!
                        if(beat == 3 && b_mv == 2)
                        {
                            bn::fixed tx_b = lx + (b_left ? -38 : 38);
                            if(map_box_walkable(COLL_SHELLS_ARENA, tx_b.integer(), (ly + 10).integer(), 8, 5)) { bx = tx_b; by = ly; }
                            b_left = (lx < bx);
                            vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                            vfx_ring.set_position(bx, by); ring_t = 10; shake = 7;
                        }
                        // Cabaji Move 2: Acrobatic backflip hop + fast top projectile!
                        if(beat == 2 && b_mv == 2)
                        {
                            bn::fixed hop = b_left ? bn::fixed(32) : bn::fixed(-32);
                            if(map_box_walkable(COLL_SHELLS_ARENA, (bx + hop).integer(), (by + 10).integer(), 8, 5)) bx += hop;
                        }
                        // Fire 3-way fan for Cabaji Fire Breath (beat 2 mv 1) & Buggy 3-Knife Spread (beat 3 mv 0), or single for Buggy Ball / Cabaji Top!
                        if((beat == 2 && b_mv >= 1) || (beat == 3 && b_mv <= 1))
                        {
                            int p_ico = (beat == 3 && b_mv == 1) ? UI_DANGER : ((beat == 3) ? UI_PARRY_SPARK : UI_HIT_STAR);
                            bn::fixed p_spd = (beat == 3 && b_mv == 1) ? bn::fixed(2.5) : bn::fixed(3.1);
                            proj_act = true; proj_reflected = false;
                            prx = bx + (b_left ? -14 : 14); pry = by;
                            prvx = b_left ? -p_spd : p_spd;
                            prvy = (ly > by + 12) ? bn::fixed(0.65) : ((ly < by - 12) ? bn::fixed(-0.65) : 0);
                            proj.set_visible(true); proj.set_item(bn::sprite_items::ui_fx, p_ico);
                            if((beat == 2 && b_mv == 1) || (beat == 3 && b_mv == 0))
                            {
                                p2_act = true; p2x = prx; p2y = pry; p2vx = prvx; p2vy = prvy - bn::fixed(1.25);
                                proj2.set_visible(true); proj2.set_item(bn::sprite_items::ui_fx, p_ico);
                                p3_act = true; p3x = prx; p3y = pry; p3vx = prvx; p3vy = prvy + bn::fixed(1.25);
                                proj3.set_visible(true); proj3.set_item(bn::sprite_items::ui_fx, p_ico);
                            }
                        }
                    }
                }
                else if(b_st == 2)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    bool atk_flip = b_left;
                    int atk_row = (p2 || b_mv == 2) ? 15 : ((b_mv == 0) ? 9 : 12);
                    int atk_f = boss_dir_atk_frame(atk_row, lx - bx, ly - by, atk_flip);
                    if(beat == 1)
                    {
                        boss.set_item(bn::sprite_items::mohji_boss, atk_f);
                        if((b_mv == 0 || b_mv == 1) && b_tm > 7)
                        {
                            bn::fixed step = b_left ? bn::fixed(-2.9) : bn::fixed(2.9);
                            if(map_box_walkable(COLL_SHELLS_ARENA, (bx + step).integer(), (by + 10).integer(), 8, 5)) bx += step;
                        }
                        if((b_mv == 1 || b_mv == 2) && b_tm == 8)
                        {
                            vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                            vfx_ring.set_position(bx, by + 10); ring_t = 10; shake = 8;
                        }
                    }
                    else if(beat == 2)
                    {
                        boss.set_item(bn::sprite_items::cabaji_boss, atk_f);
                        if(b_mv == 0)
                        {
                            bn::fixed step = b_left ? bn::fixed(-2.4) : bn::fixed(2.4);
                            if(map_box_walkable(COLL_SHELLS_ARENA, (bx + step).integer(), (by + 10).integer(), 6, 4)) bx += step;
                        }
                    }
                    else
                    {
                        boss.set_item(bn::sprite_items::buggy_boss, atk_f);
                        if(p2 || b_mv == 2)
                        {
                            bn::fixed step_x = (lx > bx + 12) ? bn::fixed(2.9) : ((lx < bx - 12) ? bn::fixed(-2.9) : 0);
                            bn::fixed step_y = (ly > by + 10) ? bn::fixed(1.3) : ((ly < by - 10) ? bn::fixed(-1.3) : 0);
                            if(map_box_walkable(COLL_SHELLS_ARENA, (bx + step_x).integer(), (by + 10).integer(), 6, 4)) bx += step_x;
                            if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + step_y + 10).integer(), 6, 4)) by += step_y;
                            if(b_tm == 8)
                            {
                                vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                                vfx_ring.set_position(bx, by + 10); ring_t = 10; shake = 8;
                            }
                        }
                    }
                    boss.set_horizontal_flip(atk_flip);

                    if(!b_hit && l_inv == 0 && abs_fx(lx - bx) < ((beat == 1 || beat == 3) ? 54 : 44) && abs_fx(ly - by) < 40)
                    {
                        b_hit = true;
                        if(parry_w > 0)
                        {
                            b_poise -= 55; hitstop = 4; shake = 6;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                            vfx.set_position(lx, ly); vfx_t = 10;
                            dir = face_toward(lx, ly, bx, by); set_banner("PERFECT PARRY! +55 POISE!");
                        }
                        else { l_hp -= 16; l_inv = 30; shake = 7; }
                    }
                    if(--b_tm <= 0) { b_st = 3; b_tm = 24; }
                }
                else if(b_st == 3)
                {
                    if(--b_tm <= 0) { b_st = 0; b_tm = (beat == 3 && p2) ? 20 : 30; }
                }
                else if(b_st == 4)
                {
                    boss.set_x(bx + ((tick & 2) ? 1 : -1));
                    if(--b_tm <= 0) { b_st = 0; b_tm = 24; }
                }

                if(proj_act)
                {
                    prx += prvx; pry += prvy;
                    proj.set_position(prx, pry);
                    if(!proj_reflected && abs_fx(prx - lx) < 20 && abs_fx(pry - ly) < 20)
                    {
                        if(parry_w > 0)
                        {
                            proj_reflected = true;
                            prvx = -prvx * bn::fixed(1.4); prvy = -prvy;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                            vfx.set_position(lx, ly); vfx_t = 10;
                            dir = face_toward(lx, ly, bx, by); set_banner("BOUNCED BACK! DIRECT HIT!");
                        }
                        else
                        {
                            proj_act = false; proj.set_visible(false);
                            if(l_inv == 0) { l_hp -= 16; l_inv = 28; shake = 7; }
                        }
                    }
                    else if(proj_reflected && abs_fx(prx - bx) < 26 && abs_fx(pry - by) < 26)
                    {
                        proj_act = false; proj.set_visible(false);
                        b_hp -= 30; b_poise -= 60; b_flash = 8; shake = 8;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                        vfx.set_position(bx, by); vfx_t = 10;
                    }
                    else if(!map_box_walkable(COLL_SHELLS_ARENA, prx.integer(), pry.integer(), 2, 2))
                    {
                        proj_act = false; proj.set_visible(false);
                    }
                }
                auto upd_sub_proj = [&](bool& act, bn::fixed& sx, bn::fixed& sy, bn::fixed vx, bn::fixed vy, bn::sprite_ptr& sp) {
                    if(!act) return;
                    sx += vx; sy += vy; sp.set_position(sx, sy);
                    if(abs_fx(sx - lx) < 18 && abs_fx(sy - ly) < 18)
                    {
                        act = false; sp.set_visible(false);
                        if(parry_w > 0) { b_poise -= 20; vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 8; }
                        else if(l_inv == 0) { l_hp -= 12; l_inv = 26; shake = 5; }
                    }
                    else if(!map_box_walkable(COLL_SHELLS_ARENA, sx.integer(), sy.integer(), 2, 2)) { act = false; sp.set_visible(false); }
                };
                upd_sub_proj(p2_act, p2x, p2y, p2vx, p2vy, proj2);
                upd_sub_proj(p3_act, p3x, p3y, p3vx, p3vy, proj3);

                if(b_st != 4) boss.set_position(bx, by);
                boss.set_z_order(-(by.integer() + 24));
                boss_sh.set_position(bx, by + 24);
                boss_sh.set_z_order(200);
            }

            if(l_hp <= 0)
            {
                l_hp = 0; update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                set_banner("DEFEATED! A:Retry B:Town");
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) { fade_out(); return GameState::ORANGE_TOWN_BOSS_ARC; }
                    if(bn::keypad::b_pressed()) { fade_out(); return GameState::ORANGE_TOWN_EXPLORE; }
                }
            }

            bn::fixed fx = (beat == 0) ? lx : ((lx * 2 + bx) / 3);
            bn::fixed fy = (beat == 0) ? ly : ((ly * 2 + by) / 3 + 6);
            update_camera_512(cam, cx, cy, fx, fy);
            if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
        }
    }

    // =========================================================================
    // ACT 4C: FULL 1536x1536 ISOMETRIC 2.5D SYRUP VILLAGE EXPLORATION!
    // - South Cove Pier -> Steep Pirate Battle Slope -> Village Square ->
    //   Kaya's Hilltop Marble Mansion -> North Cove Beach!
    // =========================================================================
    GameState run_syrup_village_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        // BFS-verified Syrup Village 1536x1536 coords:
        //   South Cove Pier: (0, 310) | South Pirate Slope: (0, 224) | Village Square: (48, 48)
        //   Kaya's Mansion Gate: (-16, -80) | North Cove Beach: (0, -352)
        bn::fixed lx = (prog.ch4_syrup_beat == 0) ? bn::fixed(0) :
                       (prog.ch4_syrup_beat == 1 ? bn::fixed(0) :
                       (prog.ch4_syrup_beat == 2 ? bn::fixed(-16) : bn::fixed(48)));
        bn::fixed ly = (prog.ch4_syrup_beat == 0) ? bn::fixed(310) :
                       (prog.ch4_syrup_beat == 1 ? bn::fixed(192) :
                       (prog.ch4_syrup_beat == 2 ? bn::fixed(-56) : bn::fixed(60)));
        bn::fixed zx = lx + 18, zy = ly + 6;
        bn::fixed nx_p = lx - 18, ny_p = ly + 6;
        bn::fixed ux_p = lx, uy_p = ly + 18;

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_syrup_village.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_syrup_village_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0); ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);

        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(
            (prog.ch4_syrup_beat >= 3) ? ux_p : bn::fixed(48),
            (prog.ch4_syrup_beat >= 3) ? uy_p : bn::fixed(44),
            0
        );
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(usopp.x(), usopp.y() + 13, UI_GROUND_SHADOW);

        // Syrup Village Boss Encounter NPCs
        bn::sprite_ptr sham_npc = bn::sprite_items::sham_boss.create_sprite(-16, 220, 0);
        bn::sprite_ptr buchi_npc = bn::sprite_items::buchi_boss.create_sprite(18, 220, 0);
                sham_npc.set_visible(prog.ch4_syrup_beat == 0);
        buchi_npc.set_visible(prog.ch4_syrup_beat == 0);
        bn::sprite_ptr jango_npc = bn::sprite_items::jango_boss.create_sprite(-16, -84, 0);
        jango_npc.set_visible(prog.ch4_syrup_beat == 1);
        bn::sprite_ptr kuro_npc = bn::sprite_items::kuro_boss.create_sprite(0, -348, 0);
        kuro_npc.set_visible(prog.ch4_syrup_beat == 2);

        // Moored Harbor Ship upgrades visually to Going Merry (frame 3) after Kuro is defeated!
        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(-32, 388, 3)
            : bn::sprite_items::boat_battle.create_sprite(-32, 392, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[15] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh,
            &sham_npc, &buchi_npc, &jango_npc, &kuro_npc, &boat, &dust, &vfx
        };
        for(int i = 0; i < 15; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true)
            {
                bn::core::update();
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
            }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            {   0,  224, "SOUTH PIRATE SLOPE:", "Nyaban Brothers' ambush!"},
            {  48,   48, "SYRUP VILLAGE SQ.:",  "Home of Sniper Usopp!"},
            { 136, -136, "USOPP'S EAST HILL:",  "Captain Usopp's lookout!"},
            { -16,  -80, "KAYA'S MANSION:",     "Kaya & Going Merry gift!"},
            {   0, -352, "NORTH COVE BEACH:",   "Captain Kuro's showdown!"}
        };

        fade_in();

        if(prog.ch4_syrup_beat == 0)
        {
            blocking_say("USOPP:", "Black Cat Pirates are on the South Slope!", false);
            blocking_say("ZORO:", "Sham & Buchi? I'll cut them down!", false);
        }
        else if(prog.ch4_syrup_beat == 1)
        {
            blocking_say("ZORO:", "Nyaban Brothers are done! Jango ran to Kaya!", false);
            blocking_say("USOPP:", "I'm a sniper! I'll stop Jango at Kaya's Gate!", false);
        }
        else if(prog.ch4_syrup_beat == 2)
        {
            blocking_say("USOPP:", "Firebird Star got Jango! Kaya is safe!", false);
            blocking_say("LUFFY:", "Captain Kuro's at North Cove Beach! My turn!", true);
        }
        else if(prog.ch4_syrup_beat == 3)
        {
            prog.ch4_syrup_beat = 4;
            prog.kuro_cleared = true;
            prog.usopp_joined = true;
            prog.ship_tier = 1; // GOING MERRY UNLOCKED!!
            prog.log_pose_idx = 5; // Baratie (Chapter 5)!
            boat.set_item(bn::sprite_items::going_merry, 3);

            SaveSlot sv;
            load_game_sram(sv);
            if(sv.kuro_cleared == 0) sv.berries += 2800;
            sv.story_step = 5;
            sv.kuro_cleared = 1;
            sv.usopp_joined = 1;
            sv.ship_tier = 1;
            save_game_sram(sv);

            blocking_say("KAYA:", "Thank you! Please take the GOING MERRY!", false);
            blocking_say("LUFFY:", "WHOA! A real pirate ship!! Hop on, Usopp!", true);
            blocking_say("USOPP:", "I'm your Sniper! Press [SELECT] to swap!", false);
            blocking_say("NAMI:", "Board Going Merry at South Cove Pier!", false);
        }

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0;
        int dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            // Instant Character Swap [SELECT] (Luffy -> Zoro -> Nami -> Usopp!)
            if(!dialog_open && bn::keypad::select_pressed())
            {
                int max_chars = prog.usopp_joined ? 4 : (prog.nami_joined ? 3 : 2);
                prog.active_char = (prog.active_char + 1) % max_chars;
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ux_p));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : uy_p));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" : "Now controlling: USOPP")),
                         prog.active_char == 0);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1)
            {
                boat.set_item(bn::sprite_items::going_merry, 3);
                boat.set_y(388 + ((tick / 18) % 2));
                set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2));
            }
            else
            {
                boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4);
                boat.set_y(392 + ((tick / 18) % 2));
                set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3));
            }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ux_p));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : uy_p));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, 0}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, 0};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.ch4_syrup_beat >= 3, false};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_SYRUP_VILLAGE_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_SYRUP_VILLAGE_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_SYRUP_VILLAGE_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.ch4_syrup_beat >= 3 && prog.active_char != 3) update_crew_ai_1536(COLL_SYRUP_VILLAGE_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            usopp.set_z_order(-(usopp.y().integer() + 14)); usopp_sh.set_position(usopp.x(), usopp.y() + 13); usopp_sh.set_z_order(200);
            sham_npc.set_z_order(-(sham_npc.y().integer() + 14));
            buchi_npc.set_z_order(-(buchi_npc.y().integer() + 14));
            jango_npc.set_z_order(-(jango_npc.y().integer() + 14));
            kuro_npc.set_z_order(-(kuro_npc.y().integer() + 14));

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            // STORY TRIGGER 1: South Pirate Slope — Mandatory Playable Zoro vs. Sham & Buchi!
            if(prog.ch4_syrup_beat == 0 && abs_fx(px) < 62 && abs_fx(py - 224) < 56)
            {
                blocking_say("SHAM & BUCHI:", "Nyaban Brothers! Shred the slope!", false);
                blocking_say("ZORO:", "Two cats at once? Fine by me!", false);
                fade_out();
                return GameState::SYRUP_VILLAGE_BOSS_ARC;
            }

            // STORY TRIGGER 2: Kaya's Mansion Gate — Mandatory Playable Sniper Usopp vs. Jango!
            if(prog.ch4_syrup_beat == 1 && abs_fx(px + 16) < 62 && abs_fx(py + 80) < 56)
            {
                blocking_say("JANGO:", "One, two, Jango! Hand over Kaya!", false);
                blocking_say("USOPP:", "Stay back! Taste my Firebird Star!", false);
                fade_out();
                return GameState::SYRUP_VILLAGE_BOSS_ARC;
            }

            // STORY TRIGGER 3: North Cove Beach — Main Boss: Luffy vs. Captain Kuro!
            if(prog.ch4_syrup_beat == 2 && abs_fx(px) < 64 && abs_fx(py + 352) < 60)
            {
                blocking_say("CAPT. KURO:", "Three years of planning... ruined?!", false);
                blocking_say("LUFFY:", "I'll smash your sneaky plan right now!", true);
                fade_out();
                return GameState::SYRUP_VILLAGE_BOSS_ARC;
            }

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else apply_breath(usopp, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_SYRUP_VILLAGE_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_SYRUP_VILLAGE_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.ch4_syrup_beat >= 3) usopp.set_position(ux_p, uy_p);

            // Board Going Merry / Dinghy at South Cove Pier!
            if(abs_fx(px) <= 44 && py >= 294 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                if(prog.ch4_syrup_beat == 4)
                {
                    blocking_say("USOPP:", "All aboard the GOING MERRY!!", false);
                    blocking_say("LUFFY:", "Next stop: Baratie for a Cook!", true);
                    fade_out();

                    bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
                    ui_vic.set_priority(0);
                    ui_bg.set_visible(false);
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, -38, "CHAPTER 4 CLEAR!", hud);
                    text_gen.set_left_alignment();
                    text_gen.generate(-44, -14, "GOING MERRY UNLOCKED", hud);
                    text_gen.generate(-44, 4, "SNIPER USOPP JOINED!", hud);
                    text_gen.generate(-44, 20, "NEXT: BARATIE (CH.5)", hud);
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 42, "Press [A] to Set Sail!", hud);
                    fade_in();
                    wait_frames(24);
                    while(true)
                    {
                        bn::core::update();
                        if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break;
                    }
                }
                else
                {
                    show_hud("BOARDING SHIP...", "Sailing into East Blue!", false);
                    wait_frames(26);
                }
                set_sea_spawn_near_island(prog, 4, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 56 && abs_fx(py - landmarks[i].y) < 56)
                    {
                        bool show_p = (i == 2 || i == 3) && prog.active_char == 0;
                        set_portrait(portrait, show_p ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, show_p);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // CHAPTER 4 SYRUP VILLAGE BOSS ARENA ARC:
    //   beat 0: Mandatory Playable Zoro vs. Sham & Buchi (Tag-Team Nyaban Brothers!)
    //   beat 1: Mandatory Playable Usopp (PURE RANGED SNIPER + FIREBIRD STAR!) vs. Jango
    //   beat 2: Main Boss — Luffy vs. Captain Kuro (Phase 1 Nuki Ashi -> Phase 2 Shakushi!)
    // =========================================================================
    GameState run_syrup_village_boss_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        int beat = prog.ch4_syrup_beat;
        int hero_id = (beat == 0) ? 1 : ((beat == 1) ? 3 : 0); // 0=Luffy, 1=Zoro, 3=Usopp(Sniper!)

        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -72, ly = -56;
        bn::fixed bx = 56, by = -56;
        bn::fixed b2x = 56, b2y = -24; // Buchi (tag-team partner on beat 0!)
        bn::fixed cx = 0, cy = -56;
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_arena_syrup.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_arena_syrup_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr hero = (hero_id == 1) ? bn::sprite_items::npc_zoro.create_sprite(lx, ly, 6) :
                              ((hero_id == 3) ? bn::sprite_items::npc_usopp.create_sprite(lx, ly, 5)
                                              : bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8));
        bn::sprite_ptr hero_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        hero.set_camera(cam); hero.set_bg_priority(2);
        hero_sh.set_camera(cam); hero_sh.set_bg_priority(2);
        LuffyRubberArm rubber_arm(cam);

        bn::sprite_ptr boss = (beat == 0) ? bn::sprite_items::sham_boss.create_sprite(bx, by, 1) :
                              ((beat == 1) ? bn::sprite_items::jango_boss.create_sprite(bx, by, 1)
                                           : bn::sprite_items::kuro_boss.create_sprite(bx, by, 1));
        boss.set_camera(cam); boss.set_bg_priority(2);
        boss.set_horizontal_flip(true);
        bn::fixed b_sc = bn::fixed(1.0);
        boss.set_scale(b_sc, b_sc);
        bn::sprite_ptr boss_sh = bn::sprite_items::ui_fx.create_sprite(bx, by + 24, UI_GROUND_SHADOW);
        boss_sh.set_scale(bn::fixed(1.75), bn::fixed(1.25));
        boss_sh.set_camera(cam); boss_sh.set_bg_priority(2);
        bn::sprite_palette_ptr b_pal = boss.palette();
        b_pal.set_fade_intensity(0);

        // Second Tag-Team Boss (Buchi) active on Beat 0!
        bn::sprite_ptr boss2 = bn::sprite_items::buchi_boss.create_sprite(b2x, b2y, 1);
        boss2.set_camera(cam); boss2.set_bg_priority(2);
        boss2.set_horizontal_flip(true);
        bn::fixed b2_sc = bn::fixed(1.0);
        boss2.set_scale(b2_sc, b2_sc);
        boss2.set_visible(beat == 0);
        bn::sprite_ptr boss2_sh = bn::sprite_items::ui_fx.create_sprite(b2x, b2y + 24, UI_GROUND_SHADOW);
        boss2_sh.set_scale(bn::fixed(1.75), bn::fixed(1.25));
        boss2_sh.set_camera(cam); boss2_sh.set_bg_priority(2);
        boss2_sh.set_visible(beat == 0);

        // Nami AI Partner joins Zoro in the 2v2 Sham & Buchi Double Battle!
        bn::fixed ax = -72, ay = -24;
        int a_cd = 42, a_atk = 0;
        bn::sprite_ptr ally_nami = bn::sprite_items::npc_nami.create_sprite(ax, ay, 5);
        ally_nami.set_camera(cam); ally_nami.set_bg_priority(2); ally_nami.set_visible(beat == 0);
        bn::sprite_ptr ally_sh = bn::sprite_items::ui_fx.create_sprite(ax, ay + 13, UI_GROUND_SHADOW);
        ally_sh.set_camera(cam); ally_sh.set_bg_priority(2); ally_sh.set_visible(beat == 0);

        // Usopp's 3 Ranged Sniper Projectiles (Lead Star pellets + Blazing Firebird Phoenix!)
        bn::vector<bn::sprite_ptr, 3> u_projs;
        bool u_p_act[3] = {false, false, false};
        bool u_p_fire[3] = {false, false, false};
        bn::fixed u_px[3] = {0, 0, 0}, u_py[3] = {0, 0, 0};
        bn::fixed u_pvx[3] = {0, 0, 0}, u_pvy[3] = {0, 0, 0};
        for(int i = 0; i < 3; ++i)
        {
            bn::sprite_ptr sp = bn::sprite_items::firebird_proj.create_sprite(0, 0, 1);
            sp.set_camera(cam); sp.set_bg_priority(2); sp.set_visible(false);
            u_projs.push_back(sp);
        }

        // Boss Projectile (Jango's Spinning Chakram!)
        bn::sprite_ptr proj = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        proj.set_camera(cam); proj.set_bg_priority(2); proj.set_visible(false);
        bn::sprite_ptr proj2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        proj2.set_camera(cam); proj2.set_bg_priority(2); proj2.set_visible(false);
        bn::sprite_ptr proj3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        proj3.set_camera(cam); proj3.set_bg_priority(2); proj3.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_camera(cam); vfx.set_bg_priority(1); vfx.set_z_order(-250); vfx.set_visible(false);
        bn::sprite_ptr vfx_ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
        vfx_ring.set_camera(cam); vfx_ring.set_bg_priority(1); vfx_ring.set_z_order(-245); vfx_ring.set_visible(false);
        bn::sprite_ptr danger = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger.set_camera(cam); danger.set_bg_priority(2); danger.set_z_order(180); danger.set_visible(false);
        bn::sprite_ptr danger2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger2.set_camera(cam); danger2.set_bg_priority(2); danger2.set_z_order(180); danger2.set_visible(false);
        bn::sprite_ptr danger3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger3.set_camera(cam); danger3.set_bg_priority(2); danger3.set_z_order(180); danger3.set_visible(false);
        bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-16, -52, UI_MEAT);
        meat.set_camera(cam); meat.set_bg_priority(2); meat.set_visible(false);

        bn::vector<bn::sprite_ptr, 5> l_hp_bar;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
            s.set_bg_priority(0); s.set_z_order(-420);
            l_hp_bar.push_back(s);
        }
        bn::vector<bn::sprite_ptr, 7> b_hp_bar;
        bn::vector<bn::sprite_ptr, 7> b_poise_bar;
        for(int i = 0; i < 7; ++i)
        {
            bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
            h.set_bg_priority(0); h.set_z_order(-420);
            b_hp_bar.push_back(h);
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -59, UI_POISE_BASE + 4);
            p.set_bg_priority(0); p.set_z_order(-420);
            b_poise_bar.push_back(p);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_banner = [&](const char* msg) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, msg, hud);
        };

        fade_in();
        set_banner(
            beat == 0 ? "=== ZORO VS. SHAM & BUCHI ===" :
            (beat == 1 ? "=== SNIPER USOPP VS. JANGO ===" : "=== BOSS: CAPTAIN KURO ===")
        );
        wait_frames(46);
        set_banner(hero_id == 1 ? "ZORO+NAMI: B:Slash A:Tatsumaki R:Heavy L:Parry" :
                  (hero_id == 3 ? "USOPP: B:Shot A:3-Shot R:Firebird L:Parry" : "B:Pistol A:Gatling R:Whip L:Parry"));

        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0;
        int l_st = 0, l_tm = 0, l_cd = 0, l_inv = 0, parry_w = 0;
        bool l_hit = false, meat_act = false;

        int b_hp = (beat == 0) ? 240 : (beat == 1 ? 380 : 560);
        int b2_hp = (beat == 0) ? 280 : 0;
        int b_total_max = b_hp + b2_hp;
        int b_poise = 190, b_max_poise = 190;
        int b_st = 0, b_tm = 30, b_mv = 0, b_flash = 0;
        int b2_cd = 48, b2_atk = 0;
        bool b_hit = false, p2 = false, b_left = true;
        bool proj_act = false, proj_reflected = false;
        bn::fixed prx = 0, pry = 0, prvx = 0, prvy = 0;
        bool p2_act = false, p3_act = false;
        bn::fixed p2x = 0, p2y = 0, p2vx = 0, p2vy = 0, p3x = 0, p3y = 0, p3vx = 0, p3vy = 0;

        int tick = 0, vfx_t = 0, ring_t = 0, shake = 0, hitstop = 0;

        auto spawn_usopp_shot = [&](int slot, bn::fixed vx, bn::fixed vy, bool firebird) {
            u_p_act[slot] = true;
            u_p_fire[slot] = firebird;
            u_px[slot] = lx + (vx >= 0 ? 12 : -12);
            u_py[slot] = ly;
            u_pvx[slot] = vx;
            u_pvy[slot] = vy;
            u_projs[slot].set_visible(true);
            u_projs[slot].set_item(bn::sprite_items::firebird_proj, firebird ? 0 : 1);
            // Firebird Phoenix sprite faces left natively -> flip horizontally when shooting right!
            u_projs[slot].set_horizontal_flip(vx > 0);
            u_projs[slot].set_position(u_px[slot], u_py[slot]);
        };

        while(true)
        {
            bn::core::update();
            if(hitstop > 0) { --hitstop; cam.set_position(cx + ((hitstop & 1) ? 3 : -3), cy); continue; }
            ++tick;
            animate_boss_arena_palette(bg_pal, tick);
            if(l_inv > 0) --l_inv;
            if(l_cd > 0) --l_cd;
            if(parry_w > 0) --parry_w;
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(ring_t > 0)
            {
                --ring_t;
                if(ring_t == 0) vfx_ring.set_visible(false);
                else { bn::fixed sc = bn::fixed(0.6) + bn::fixed(10 - ring_t) * bn::fixed(0.12); vfx_ring.set_scale(sc, sc); }
            }
            if(b_flash > 0)
            {
                --b_flash;
                b_pal.set_fade(bn::colors::white, (b_flash > 0) ? bn::fixed(0.75) : bn::fixed(0));
            }
            else b_pal.set_fade_intensity(0);

            int cur_b_hp = max_i(0, b_hp) + max_i(0, b2_hp);
            update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
            update_bar(b_hp_bar, cur_b_hp, b_total_max, UI_HP_BOSS_BASE);
            update_bar(b_poise_bar, b_poise, b_max_poise, UI_POISE_BASE);

            if(!meat_act && cur_b_hp <= b_total_max / 2 && cur_b_hp > 0)
            {
                meat_act = true; meat.set_visible(true); meat.set_position(-16, -52);
                if(beat == 2 && !p2)
                {
                    p2 = true;
                    set_banner("PHASE 2: KURO'S SHAKUSHI BLITZ!!");
                }
            }
            if(meat_act)
            {
                meat.set_y(-52 + ((tick / 12) % 3));
                if(abs_fx(lx + 16) < 22 && abs_fx(ly + 52) < 22)
                {
                    meat_act = false; meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 40);
                }
            }

            if(l_st == 0)
            {
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.6); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.6); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed()) { parry_w = 14; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 11; l_inv = 13; } else { dir = face_toward(lx, ly, bx, by); } }
                if(l_st == 0 && l_cd == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = (hero_id == 3 ? 14 : 18); l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = (hero_id == 3 ? 20 : 26); l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = (hero_id == 3 ? 24 : 20); l_hit = false; }
                else if(l_st == 0)
                {
                    if(dx != 0 || dy != 0)
                    {
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                        if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                        if(hero_id == 1) set_zoro_walk(hero, dir, walk_s, true);
                        else if(hero_id == 3) set_usopp_walk(hero, dir, walk_s, true);
                        else set_luffy_walk(hero, dir, WALK_SEQ[walk_s]);
                    }
                    else
                    {
                        if(hero_id == 1) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_zoro, 15); hero.set_horizontal_flip(dir != Facing::LEFT); } else set_zoro_walk(hero, dir, 0, false); }
                        else if(hero_id == 3) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_usopp, 12); hero.set_horizontal_flip(bx < lx); } else set_usopp_walk(hero, dir, 0, false); }
                        else if(parry_w > 0) { hero.set_item(bn::sprite_items::luffy_combat_side, 11); hero.set_horizontal_flip(dir == Facing::LEFT); } else set_luffy_walk(hero, dir, 0);
                        apply_breath(hero, tick, 0);
                    }
                }
            }
            else
            {
                --l_tm;
                if(hero_id == 3)
                {
                    // PURE RANGED SNIPER USOPP (NO MELEE! Fires Slingshot Lead Stars & Blazing Firebird Phoenix!)
                    bool face_left = (bx < lx);
                    if(l_st == 4)
                    {
                        // Evasive sniper backstep away from Jango!
                        bn::fixed step = face_left ? bn::fixed(3.0) : bn::fixed(-3.0);
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + step).integer(), (ly + 10).integer(), 6, 4)) lx += step;
                        set_usopp_walk(hero, face_left ? Facing::RIGHT : Facing::LEFT, 1, true);
                    }
                    else
                    {
                        hero.set_item(bn::sprite_items::npc_usopp, (l_st == 3) ? ((l_tm > 12) ? 11 : 10) : 9);
                        hero.set_horizontal_flip(face_left);
                        if(!l_hit && l_tm == ((l_st == 3) ? 12 : 9))
                        {
                            l_hit = true;
                            bn::fixed sx = face_left ? bn::fixed(-3.8) : bn::fixed(3.8);
                            if(l_st == 1) // [B] Lead Star single sniper shot
                            {
                                spawn_usopp_shot(0, sx, 0, false);
                            }
                            else if(l_st == 2) // [A] 3-Shot Rapid Scatter volley!
                            {
                                spawn_usopp_shot(0, sx, bn::fixed(-1.1), false);
                                spawn_usopp_shot(1, sx, 0, false);
                                spawn_usopp_shot(2, sx, bn::fixed(1.1), false);
                            }
                            else if(l_st == 3) // [R] HISSATSU: FIREBIRD STAR (Blazing Phoenix!)
                            {
                                spawn_usopp_shot(0, sx * bn::fixed(1.15), 0, true);
                                set_banner("HISSATSU: FIREBIRD STAR!!");
                                shake = 5;
                            }
                        }
                    }
                    if(l_tm <= 0) { l_cd = (l_st == 4) ? 6 : 90; l_st = 0; }
                }
                else
                {
                    if(hero_id == 1)
                    {
                        int zf = (l_st == 4) ? 6 : ((l_st == 1) ? ((l_tm > 9) ? 9 : 11) : ((l_st == 2) ? (((tick / 4) & 1) ? 12 : 13) : 14));
                        hero.set_item(bn::sprite_items::npc_zoro, zf);
                        hero.set_horizontal_flip(dir == Facing::LEFT);
                    }
                    else set_luffy_ship_combat_pose(hero, dir, l_st, l_tm);

                    if(l_st == 4 || (hero_id == 1 && l_st == 2 && l_tm > 14))
                    {
                        bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                        bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                    }

                    bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 13 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                    if(active_hit)
                    {
                        int dmg = (l_st == 1) ? 24 : ((l_st == 3) ? 20 : 8);
                        if(b_hp > 0 && abs_fx(lx - bx) < 56 && abs_fx(ly - by) < 46)
                        {
                            l_hit = true;
                            b_hp -= (b_st == 4) ? (dmg + 12) : dmg;
                            b_poise -= (l_st == 3) ? 16 : 9;
                            b_flash = 6; hitstop = 3; shake = 5;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                            vfx.set_position(bx, by); vfx_t = 8;
                            if(b_hp <= 0 && beat == 0) { boss.set_visible(false); boss_sh.set_visible(false); }
                        }
                        if(beat == 0 && b2_hp > 0 && abs_fx(lx - b2x) < 56 && abs_fx(ly - b2y) < 46)
                        {
                            l_hit = true;
                            b2_hp -= dmg;
                            hitstop = 3; shake = 5;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                            vfx.set_position(b2x, b2y); vfx_t = 8;
                            if(b2_hp <= 0) { boss2.set_visible(false); boss2_sh.set_visible(false); }
                        }
                    }
                    if(l_tm <= 0) { l_cd = (l_st == 2) ? 10 : 5; l_st = 0; }
                }
            }

            // Update Usopp's Ranged Sniper Projectiles & Firebird Star Phoenix hits!
            for(int i = 0; i < 3; ++i)
            {
                if(!u_p_act[i]) continue;
                u_px[i] += u_pvx[i];
                u_py[i] += u_pvy[i];
                u_projs[i].set_position(u_px[i], u_py[i]);
                u_projs[i].set_z_order(-(u_py[i].integer() + 16));
                if(b_hp > 0 && abs_fx(u_px[i] - bx) < 26 && abs_fx(u_py[i] - by) < 26)
                {
                    u_p_act[i] = false; u_projs[i].set_visible(false);
                    int sdmg = u_p_fire[i] ? 38 : 16;
                    b_hp -= (b_st == 4) ? (sdmg + 12) : sdmg;
                    b_poise -= u_p_fire[i] ? 32 : 8;
                    b_flash = 6; shake = u_p_fire[i] ? 7 : 3;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 8;
                    if(u_p_fire[i])
                    {
                        vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                        vfx_ring.set_position(bx, by); ring_t = 10;
                    }
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, u_px[i].integer(), u_py[i].integer(), 2, 2))
                {
                    u_p_act[i] = false; u_projs[i].set_visible(false);
                }
            }

            bn::fixed fist_x = lx, fist_y = ly;
            bool arm_ext = (hero_id == 0) ? rubber_arm.update(lx, ly, dir, l_st, l_tm, tick, fist_x, fist_y) : false;
            if(arm_ext && (l_st == 1 || (l_st == 2 && (l_tm % 8 == 0))) && !l_hit)
            {
                int admg = (l_st == 1) ? 24 : 8;
                if(b_hp > 0 && abs_fx(fist_x - bx) < 34 && abs_fx(fist_y - by) < 32)
                {
                    l_hit = true;
                    b_hp -= (b_st == 4) ? (admg + 12) : admg;
                    b_poise -= 10; b_flash = 6; hitstop = 3; shake = 5;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 8;
                }
            }
            hero.set_position(lx, ly);
            hero.set_visible((l_inv == 0) || ((l_inv & 2) == 0));
            hero.set_z_order(-(ly.integer() + 14));
            hero_sh.set_position(lx, ly + 13); hero_sh.set_z_order(200);

            // Nami AI Ally fights alongside Zoro in Sham & Buchi 2v2!
            if(beat == 0 && (b_hp > 0 || b2_hp > 0))
            {
                bool tgt2 = (b2_hp > 0);
                bn::fixed tx = tgt2 ? b2x : bx;
                bn::fixed ty = tgt2 ? b2y : by;
                bn::fixed adx = tx - ax, ady = ty - ay;
                if(a_atk > 0)
                {
                    --a_atk;
                    ally_nami.set_item(bn::sprite_items::npc_nami, (a_atk > 7) ? 9 : 10);
                    ally_nami.set_horizontal_flip(adx < 0);
                    if(a_atk == 6 && abs_fx(adx) < 42 && abs_fx(ady) < 34)
                    {
                        if(tgt2) { b2_hp -= 12; if(b2_hp <= 0) { boss2.set_visible(false); boss2_sh.set_visible(false); } }
                        else { b_hp -= 12; b_poise -= 6; if(b_hp <= 0) { boss.set_visible(false); boss_sh.set_visible(false); } }
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                        vfx.set_position(tx, ty); vfx_t = 6;
                    }
                }
                else
                {
                    bn::fixed sx = (adx > 22) ? bn::fixed(1.25) : ((adx < -22) ? bn::fixed(-1.25) : 0);
                    bn::fixed sy_a = (ady > 16) ? bn::fixed(1.05) : ((ady < -16) ? bn::fixed(-1.05) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (ax + sx).integer(), (ay + 10).integer(), 6, 4)) ax += sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, ax.integer(), (ay + sy_a + 10).integer(), 6, 4)) ay += sy_a;
                    Facing adir = (abs_fx(ady) > abs_fx(adx)) ? ((ady >= 0) ? Facing::DOWN : Facing::UP) : ((adx >= 0) ? Facing::RIGHT : Facing::LEFT);
                    set_nami_walk(ally_nami, adir, (tick / 8) & 3, (sx != 0 || sy_a != 0));
                    if(--a_cd <= 0 && abs_fx(adx) < 38 && abs_fx(ady) < 30) { a_cd = 52; a_atk = 14; }
                }
                ally_nami.set_position(ax, ay); ally_nami.set_z_order(-(ay.integer() + 14));
                ally_sh.set_position(ax, ay + 13); ally_sh.set_z_order(200);
            }

            if(b_hp > 0 && b_poise <= 0 && b_st < 4)
            {
                b_st = 4; b_tm = 48; b_poise = b_max_poise;
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                set_banner("BOSS STAGGERED! 1.4x DMG!"); boss.set_scale(b_sc, b_sc);
            }

            if(b_hp <= 0 && b2_hp <= 0)
            {
                b_pal.set_fade_intensity(0);
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false); proj.set_visible(false); proj2.set_visible(false); proj3.set_visible(false);
                for(int i = 0; i < 3; ++i) u_projs[i].set_visible(false);
                update_bar(b_hp_bar, 0, b_total_max, UI_HP_BOSS_BASE);
                if(beat == 2)
                {
                    set_banner("GOMU GOMU NO BELL!!");
                    for(int k = 0; k < 40; ++k)
                    {
                        bn::core::update();
                        boss.set_position(bx + k * bn::fixed(2.4), by - k * bn::fixed(1.8));
                        set_tilt(boss, k * 18);
                    }
                }
                else
                {
                    set_banner(beat == 0 ? "NYABAN BROTHERS DEFEATED!" : "JANGO DOWN! FIREBIRD VICTORY!");
                    wait_frames(64);
                }
                prog.ch4_syrup_beat = beat + 1;
                fade_out();
                return GameState::SYRUP_VILLAGE_EXPLORE;
            }

            // Primary Boss AI (Sham / Jango / Kuro)
            if(b_hp > 0)
            {
                if(b_st == 0)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    bn::fixed spd = (beat == 2) ? (p2 ? bn::fixed(1.95) : bn::fixed(1.45)) : ((beat == 0) ? bn::fixed(1.38) : bn::fixed(1.15));
                    bn::fixed dmx = lx - bx, dmy = ly - by;
                    bn::fixed sx = (dmx > 16) ? spd : ((dmx < -16) ? -spd : 0);
                    bn::fixed sy = (dmy > 14) ? spd : ((dmy < -14) ? -spd : 0);
                    // Jango moonwalks backward to keep sniper range instead of walking into Usopp!
                    if(beat == 1 && abs_fx(dmx) < 68) sx = -sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, (bx + sx).integer(), (by + 10).integer(), 8, 5)) bx += sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + sy + 10).integer(), 8, 5)) by += sy;
                    b_left = (lx < bx);
                    int wf = (abs_fx(dmy) > abs_fx(dmx)) ? ((dmy >= 0 ? 3 : 7) + ((tick / 9) & 1)) : (5 + ((tick / 9) & 1));
                    if(beat == 0) boss.set_item(bn::sprite_items::sham_boss, wf);
                    else if(beat == 1) boss.set_item(bn::sprite_items::jango_boss, wf);
                    else boss.set_item(bn::sprite_items::kuro_boss, p2 ? 9 : wf);
                    boss.set_horizontal_flip(b_left);
                    if(--b_tm <= 0)
                    {
                        b_st = 1; b_mv = (b_mv + 1) % 3; b_tm = (beat == 2 && p2) ? 16 : 24; b_hit = false;
                        if(beat == 0) set_banner(b_mv == 0 ? "SHAM CAT-CLAW POUNCE! [L]" : (b_mv == 1 ? "NYABAN BACK-DASH! [L]" : "CAT-CLAW FLURRY! [L]"));
                        else if(beat == 1) set_banner(b_mv == 0 ? "TWIN SPINNING CHAKRAMS! [L]" : (b_mv == 1 ? "ONE, TWO, JANGO HYPNOTISM! [L]" : "MOONWALK CHAKRAM! [L]"));
                        else
                        {
                            set_banner(p2 ? "SHAKUSHI VANISH BLITZ! [L]" : (b_mv == 0 ? "NUKI ASHI STEALTH VANISH! [L]" : "10-BLADE CAT CLAW DASH! [L]"));
                            if(b_mv == 0 || p2) { boss.set_visible(false); boss_sh.set_visible(false); }
                        }
                    }
                }
                else if(b_st == 1)
                {
                    if(b_tm > 8 && !(beat == 2 && (b_mv == 0 || p2))) { b_left = (lx < bx); boss.set_horizontal_flip(b_left); }
                    bool d_vis = (tick / 4) % 2 == 0;
                    int d_dir = b_left ? -1 : 1;
                    danger.set_visible(d_vis); danger.set_position(bx + d_dir * 24, by + 10);
                    danger2.set_visible(d_vis); danger2.set_position(bx + d_dir * 42, by + 10);
                    danger3.set_visible(d_vis); danger3.set_position(bx + d_dir * 60, by + 10);
                    if(--b_tm <= 0)
                    {
                        b_st = 2; b_tm = 20; shake = 5;
                        // Sham Move 1: agile back-hop before counter-lunge!
                        if(beat == 0 && b_mv == 1)
                        {
                            bn::fixed hop = b_left ? bn::fixed(26) : bn::fixed(-26);
                            if(map_box_walkable(COLL_SHELLS_ARENA, (bx + hop).integer(), (by + 10).integer(), 8, 5)) bx += hop;
                        }
                        // Captain Kuro Nuki Ashi / Shakushi: reappear behind Luffy + 3-way razor air-slashes on Move 2 / Phase 2!
                        if(beat == 2 && (b_mv == 0 || p2))
                        {
                            bn::fixed tx_k = lx + (b_left ? -38 : 38);
                            if(map_box_walkable(COLL_SHELLS_ARENA, tx_k.integer(), (ly + 10).integer(), 8, 5)) { bx = tx_k; by = ly; }
                            b_left = (lx < bx);
                            boss.set_visible(true); boss_sh.set_visible(true);
                            vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                            vfx_ring.set_position(bx, by); ring_t = 10; shake = 7;
                            if(p2 || b_mv == 2)
                            {
                                proj_act = true; proj_reflected = false;
                                prx = bx + (b_left ? -14 : 14); pry = by;
                                prvx = b_left ? bn::fixed(-3.4) : bn::fixed(3.4); prvy = 0;
                                proj.set_visible(true); proj.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                                p2_act = true; p2x = prx; p2y = pry; p2vx = prvx; p2vy = bn::fixed(-1.35);
                                proj2.set_visible(true); proj2.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                                p3_act = true; p3x = prx; p3y = pry; p3vx = prvx; p3vy = bn::fixed(1.35);
                                proj3.set_visible(true); proj3.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                            }
                        }
                        if(beat == 1)
                        {
                            proj_act = true; proj_reflected = false;
                            prx = bx + (b_left ? -14 : 14); pry = by;
                            prvx = b_left ? bn::fixed(-3.0) : bn::fixed(3.0);
                            prvy = (ly > by + 12) ? bn::fixed(0.65) : ((ly < by - 12) ? bn::fixed(-0.65) : 0);
                            proj.set_visible(true);
                            proj.set_item(bn::sprite_items::ui_fx, (b_mv == 1) ? UI_PARRY_RING : UI_PARRY_SPARK);
                            if(b_mv == 0) // Twin angled chakrams!
                            {
                                p2_act = true; p2x = prx; p2y = pry; p2vx = prvx; p2vy = prvy + ((ly >= by) ? bn::fixed(-1.3) : bn::fixed(1.3));
                                proj2.set_visible(true); proj2.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                            }
                        }
                    }
                }
                else if(b_st == 2)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    bool atk_flip = b_left;
                    int atk_row = (p2 || b_mv == 2) ? 15 : ((b_mv == 0) ? 9 : 12);
                    int atk_f = boss_dir_atk_frame(atk_row, lx - bx, ly - by, atk_flip);
                    if(beat == 0) boss.set_item(bn::sprite_items::sham_boss, atk_f);
                    else if(beat == 1) boss.set_item(bn::sprite_items::jango_boss, atk_f);
                    else boss.set_item(bn::sprite_items::kuro_boss, atk_f);
                    boss.set_horizontal_flip(atk_flip);

                    if(beat == 0 || beat == 2)
                    {
                        bn::fixed spd_a = (beat == 2 && p2) ? bn::fixed(4.0) : ((beat == 2) ? bn::fixed(3.3) : bn::fixed(3.0));
                        bn::fixed step_x = (lx > bx + 10) ? spd_a : ((lx < bx - 10) ? -spd_a : 0);
                        bn::fixed step_y = (ly > by + 10) ? bn::fixed(1.4) : ((ly < by - 10) ? bn::fixed(-1.4) : 0);
                        if(map_box_walkable(COLL_SHELLS_ARENA, (bx + step_x).integer(), (by + 10).integer(), 6, 4)) bx += step_x;
                        if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + step_y + 10).integer(), 6, 4)) by += step_y;
                        if(b_tm == 8 && ((beat == 0 && b_mv == 2) || beat == 2))
                        {
                            vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                            vfx_ring.set_position(bx, by + 10); ring_t = 10; shake = 8;
                        }
                    }
                    if(!b_hit && l_inv == 0 && abs_fx(lx - bx) < 52 && abs_fx(ly - by) < 42)
                    {
                        b_hit = true;
                        if(parry_w > 0)
                        {
                            b_poise -= 55; hitstop = 4; shake = 6;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                            vfx.set_position(lx, ly); vfx_t = 10;
                            dir = face_toward(lx, ly, bx, by); set_banner("PERFECT PARRY! +55 POISE!");
                        }
                        else { l_hp -= 16; l_inv = 30; shake = 7; }
                    }
                    if(--b_tm <= 0) { b_st = 3; b_tm = 24; }
                }
                else if(b_st == 3)
                {
                    if(--b_tm <= 0) { b_st = 0; b_tm = (beat == 2 && p2) ? 16 : 28; }
                }
                else if(b_st == 4)
                {
                    boss.set_x(bx + ((tick & 2) ? 1 : -1));
                    if(--b_tm <= 0) { b_st = 0; b_tm = 24; }
                }
                if(b_st != 4) boss.set_position(bx, by);
                boss.set_z_order(-(by.integer() + 24));
                boss_sh.set_position(bx, by + 24); boss_sh.set_z_order(200);
            }

            // Buchi Tag-Team AI (Beat 0!)
            if(beat == 0 && b2_hp > 0)
            {
                bn::fixed d2x = lx - b2x, d2y = ly - b2y;
                bool b2_left = (d2x < 0);
                if(b2_atk > 0)
                {
                    --b2_atk;
                    bool b2_af = b2_left;
                    int b2_afrm = boss_dir_atk_frame((b2_atk > 10) ? 9 : 12, d2x, d2y, b2_af);
                    boss2.set_item(bn::sprite_items::buchi_boss, b2_afrm);
                    boss2.set_horizontal_flip(b2_af);
                    if(b2_atk > 8)
                    {
                        bn::fixed bx_s = (d2x > 12) ? bn::fixed(2.2) : ((d2x < -12) ? bn::fixed(-2.2) : 0);
                        bn::fixed by_s = (d2y > 10) ? bn::fixed(1.0) : ((d2y < -10) ? bn::fixed(-1.0) : 0);
                        if(map_box_walkable(COLL_SHELLS_ARENA, (b2x + bx_s).integer(), (b2y + 10).integer(), 8, 5)) b2x += bx_s;
                        if(map_box_walkable(COLL_SHELLS_ARENA, b2x.integer(), (b2y + by_s + 10).integer(), 8, 5)) b2y += by_s;
                    }
                    if(b2_atk == 8)
                    {
                        vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                        vfx_ring.set_position(b2x, b2y + 10); ring_t = 10; shake = 8;
                        if(abs_fx(d2x) < 54 && abs_fx(d2y) < 44 && l_inv == 0)
                        {
                            if(parry_w > 0)
                            {
                                b2_hp -= 22; hitstop = 4; shake = 6;
                                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                                vfx.set_position(lx, ly); vfx_t = 10;
                                dir = face_toward(lx, ly, b2x, b2y); set_banner("PERFECT PARRY! BUCHI COUNTER!");
                                if(b2_hp <= 0) { boss2.set_visible(false); boss2_sh.set_visible(false); }
                            }
                            else { l_hp -= 18; l_inv = 28; }
                        }
                    }
                }
                else
                {
                    bn::fixed b2_spd = (b_hp <= 0) ? bn::fixed(1.25) : bn::fixed(0.88);
                    bn::fixed sx = (d2x > 18) ? b2_spd : ((d2x < -18) ? -b2_spd : 0);
                    bn::fixed sy = (d2y > 14) ? bn::fixed(0.65) : ((d2y < -14) ? bn::fixed(-0.65) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (b2x + sx).integer(), (b2y + 10).integer(), 8, 5)) b2x += sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, b2x.integer(), (b2y + sy + 10).integer(), 8, 5)) b2y += sy;
                    int wf2 = (abs_fx(d2y) > abs_fx(d2x)) ? ((d2y >= 0 ? 3 : 7) + ((tick / 11) & 1)) : (5 + ((tick / 11) & 1));
                    boss2.set_item(bn::sprite_items::buchi_boss, wf2);
                    boss2.set_horizontal_flip(b2_left);
                    if(--b2_cd <= 0 && abs_fx(d2x) < 40 && abs_fx(d2y) < 32) { b2_cd = 62; b2_atk = 20; }
                }
                boss2.set_position(b2x, b2y);
                boss2.set_z_order(-(b2y.integer() + 24));
                boss2_sh.set_position(b2x, b2y + 24); boss2_sh.set_z_order(200);
            }

            if(proj_act)
            {
                prx += prvx; pry += prvy;
                proj.set_position(prx, pry);
                if(!proj_reflected && abs_fx(prx - lx) < 20 && abs_fx(pry - ly) < 20)
                {
                    if(parry_w > 0)
                    {
                        proj_reflected = true;
                        prvx = -prvx * bn::fixed(1.4); prvy = -prvy;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                        vfx.set_position(lx, ly); vfx_t = 10;
                        dir = face_toward(lx, ly, bx, by); set_banner("DEFLECTED BACK!!");
                    }
                    else
                    {
                        proj_act = false; proj.set_visible(false);
                        if(l_inv == 0) { l_hp -= 15; l_inv = 28; shake = 7; }
                    }
                }
                else if(proj_reflected && b_hp > 0 && abs_fx(prx - bx) < 26 && abs_fx(pry - by) < 26)
                {
                    proj_act = false; proj.set_visible(false);
                    b_hp -= 28; b_poise -= 55; b_flash = 8; shake = 8;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 10;
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, prx.integer(), pry.integer(), 2, 2))
                {
                    proj_act = false; proj.set_visible(false);
                }
            }
            if(p2_act)
            {
                p2x += p2vx; p2y += p2vy; proj2.set_position(p2x, p2y);
                if(abs_fx(p2x - lx) < 18 && abs_fx(p2y - ly) < 18)
                {
                    p2_act = false; proj2.set_visible(false);
                    if(l_inv == 0 && parry_w == 0) { l_hp -= 13; l_inv = 26; shake = 5; }
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, p2x.integer(), p2y.integer(), 2, 2))
                {
                    p2_act = false; proj2.set_visible(false);
                }
            }
            if(p3_act)
            {
                p3x += p3vx; p3y += p3vy; proj3.set_position(p3x, p3y);
                if(abs_fx(p3x - lx) < 18 && abs_fx(p3y - ly) < 18)
                {
                    p3_act = false; proj3.set_visible(false);
                    if(l_inv == 0 && parry_w == 0) { l_hp -= 13; l_inv = 26; shake = 5; }
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, p3x.integer(), p3y.integer(), 2, 2))
                {
                    p3_act = false; proj3.set_visible(false);
                }
            }

            if(l_hp <= 0)
            {
                l_hp = 0; update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                set_banner("DEFEATED! A:Retry B:Village");
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) { fade_out(); return GameState::SYRUP_VILLAGE_BOSS_ARC; }
                    if(bn::keypad::b_pressed()) { fade_out(); return GameState::SYRUP_VILLAGE_EXPLORE; }
                }
            }

            bn::fixed fx = (b_hp > 0) ? ((lx * 2 + bx) / 3) : ((lx * 2 + b2x) / 3);
            bn::fixed fy = (b_hp > 0) ? ((ly * 2 + by) / 3 + 6) : ((ly * 2 + b2y) / 3 + 6);
            update_camera_512(cam, cx, cy, fx, fy);
            if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
        }
    }

    // =========================================================================
    // ACT 4D: FULL 1536x1536 ISOMETRIC 2.5D BARATIE FLOATING RESTAURANT!
    // - South Boarding Gangplank -> Main Dining Hall -> West & East Battle Fins ->
    //   Giant Sculpted Fish-Head Bow (Sabagashira)!
    // =========================================================================
    GameState run_baratie_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        // BFS-verified Baratie 1536x1536 coords:
        //   SE Gangplank: (272, 116) | Main Deck: (96, 48)
        //   Starboard Fin (Mihawk): (224, -112) | Port Fin (Pearl): (-224, 112) | Prow (Krieg): (-144, -72)
        bn::fixed lx = (prog.ch4_beat == 0) ? bn::fixed(272) :
                       (prog.ch4_beat == 1 ? bn::fixed(160) :
                       (prog.ch4_beat == 2 ? bn::fixed(-120) :
                       (prog.ch4_beat == 3 ? bn::fixed(40) : bn::fixed(96))));
        bn::fixed ly = (prog.ch4_beat == 0) ? bn::fixed(116) :
                       (prog.ch4_beat == 1 ? bn::fixed(-64) :
                       (prog.ch4_beat == 2 ? bn::fixed(64) :
                       (prog.ch4_beat == 3 ? bn::fixed(16) : bn::fixed(48))));
        bn::fixed zx = lx + 18, zy = ly + 6;
        bn::fixed nx_p = lx - 18, ny_p = ly + 6;
        bn::fixed ux_p = lx + 12, uy_p = ly + 18;
        bn::fixed sx_p = lx - 12, sy_p = ly + 18;

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_baratie.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_baratie_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        luffy.set_horizontal_flip(true);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);

        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);

        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined);
        nami_sh.set_visible(prog.nami_joined);

        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined);
        usopp_sh.set_visible(prog.usopp_joined);

        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(
            (prog.ch4_beat >= 4) ? sx_p : bn::fixed(96),
            (prog.ch4_beat >= 4) ? sy_p : bn::fixed(40),
            0
        );
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sanji.x(), sanji.y() + 13, UI_GROUND_SHADOW);

        // Baratie Boss Encounter NPCs
        bn::sprite_ptr mihawk_npc = bn::sprite_items::mihawk_boss.create_sprite(224, -112, 0);
        mihawk_npc.set_visible(prog.ch4_beat == 0);
        bn::sprite_ptr pearl_npc = bn::sprite_items::pearl_boss.create_sprite(-224, 112, 0);
        pearl_npc.set_visible(prog.ch4_beat == 1);
        bn::sprite_ptr gin_npc = bn::sprite_items::gin_boss.create_sprite(96, 48, 0);
        gin_npc.set_visible(prog.ch4_beat == 2);
        bn::sprite_ptr krieg_npc = bn::sprite_items::krieg_boss.create_sprite(-144, -72, 0);
        krieg_npc.set_visible(prog.ch4_beat == 3);

        bn::sprite_ptr boat = (prog.ship_tier >= 1) ? bn::sprite_items::going_merry.create_sprite(328, 160, 3) : bn::sprite_items::boat_battle.create_sprite(328, 164, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[17] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh, &sanji, &sanji_sh,
            &mihawk_npc, &pearl_npc, &gin_npc, &krieg_npc, &boat, &dust, &vfx
        };
        for(int i = 0; i < 17; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true)
            {
                bn::core::update();
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
            }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[4] = {
            {   96,   48, "BARATIE MAIN DECK:", "Sea-going restaurant deck!"},
            { -224,  112, "PORT BATTLE FIN:",   "Pearl's fiery raid deck!"},
            {  224, -112, "STARBOARD FIN:",     "Zoro vs Mihawk duel deck!"},
            { -144,  -72, "SABAGASHIRA PROW:",  "Don Krieg's final stand!"}
        };

        fade_in();

        if(prog.ch4_beat == 0)
        {
            blocking_say("ZORO:", "Hawk-Eye Mihawk is on Starboard Fin!", false);
            blocking_say("ZORO:", "This is the duel I trained for!", false);
        }
        else if(prog.ch4_beat == 1)
        {
            blocking_say("ZORO:", "I'll never lose again, Pirate King!", false);
            blocking_say("SANJI:", "Pearl's torching the Port Battle Fin!", false);
            blocking_say("SANJI:", "Nobody wrecks this restaurant!", false);
        }
        else if(prog.ch4_beat == 2)
        {
            blocking_say("SANJI:", "Pearl's down... Now Gin's on Main Deck.", false);
            blocking_say("LUFFY:", "Go settle it, Sanji!", true);
        }
        else if(prog.ch4_beat == 3)
        {
            blocking_say("GIN:", "I can't kill the man who fed me...", false);
            blocking_say("LUFFY:", "Don Krieg's at the Fish Prow! My turn!", true);
        }
        else if(prog.ch4_beat == 4)
        {
            prog.ch4_beat = 5;
            prog.krieg_cleared = true;
            prog.sanji_joined = true;
            prog.log_pose_idx = 6; // Arlong Park!
            SaveSlot sv;
            load_game_sram(sv);
            if(sv.krieg_cleared == 0) sv.berries += 3000;
            sv.story_step = 5;
            sv.krieg_cleared = 1;
            sv.sanji_joined = 1;
            save_game_sram(sv);

            blocking_say("SANJI:", "Have you ever heard of the All Blue?", false);
            blocking_say("LUFFY:", "Join my crew as our Cook, Sanji!", true);
            blocking_say("SANJI:", "I'm coming with you! Press [SELECT]!", false);
            blocking_say("ZORO:", "4-Hero Swap unlocked! Head to SE Pier!", false);
        }

        Facing dir = Facing::LEFT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0;
        int dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            // Instant 5-Hero Character Swap [SELECT] (Luffy -> Zoro -> Nami -> Usopp -> Sanji!)
            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(160 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(164 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.ch4_beat >= 4};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_BARATIE_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_BARATIE_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_BARATIE_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_BARATIE_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.ch4_beat >= 4 && prog.active_char != 4) update_crew_ai_1536(COLL_BARATIE_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            sanji.set_z_order(-(sanji.y().integer() + 14)); sanji_sh.set_position(sanji.x(), sanji.y() + 13); sanji_sh.set_z_order(200);
            mihawk_npc.set_z_order(-(mihawk_npc.y().integer() + 14));
            pearl_npc.set_z_order(-(pearl_npc.y().integer() + 14));
            gin_npc.set_z_order(-(gin_npc.y().integer() + 14));
            krieg_npc.set_z_order(-(krieg_npc.y().integer() + 14));

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            // STORY TRIGGER 1: Starboard Fin — Mandatory Playable Zoro vs. Mihawk!
            if(prog.ch4_beat == 0 && abs_fx(px - 224) < 62 && abs_fx(py + 112) < 62)
            {
                blocking_say("MIHAWK:", "Frog in a well... know the world!", false);
                blocking_say("ZORO:", "Santoryu! Face me, Hawk-Eye!!", false);
                fade_out();
                return GameState::BARATIE_BOSS_ARC;
            }

            // STORY TRIGGER 2: Port Battle Fin — Mandatory Playable Sanji vs. Pearl!
            if(prog.ch4_beat == 1 && abs_fx(px + 224) < 62 && abs_fx(py - 112) < 62)
            {
                blocking_say("PEARL:", "Iron Wall Pearl! Burn, Baratie!", false);
                blocking_say("SANJI:", "Hands off my kitchen, shield-boy!", false);
                fade_out();
                return GameState::BARATIE_BOSS_ARC;
            }

            // STORY TRIGGER 3: Main Deck — Playable Sanji vs. Gin!
            if(prog.ch4_beat == 2 && abs_fx(px - 96) < 62 && abs_fx(py - 48) < 62)
            {
                blocking_say("GIN:", "I owe you a meal... but Krieg is boss!", false);
                blocking_say("SANJI:", "Come at me, Demon Gin!", false);
                fade_out();
                return GameState::BARATIE_BOSS_ARC;
            }

            // STORY TRIGGER 4: Sabagashira Prow — Main Boss: Luffy vs. Don Krieg!
            if(prog.ch4_beat == 3 && abs_fx(px + 144) < 64 && abs_fx(py + 72) < 64)
            {
                blocking_say("DON KRIEG:", "I am the strongest in East Blue!", false);
                blocking_say("LUFFY:", "I'm gonna be King of the Pirates!", true);
                fade_out();
                return GameState::BARATIE_BOSS_ARC;
            }

            if(dialog_open)
            {
                if(prog.active_char == 0) apply_breath(luffy, tick, 0);
                else if(prog.active_char == 1) apply_breath(zoro, tick, 0);
                else if(prog.active_char == 2) apply_breath(nami, tick, 0);
                else apply_breath(sanji, tick, 0);
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_BARATIE_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_BARATIE_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]); luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04)); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, walk_s, true); zoro.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, walk_s, true); nami.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, walk_s, true); usopp.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
                else { set_sanji_walk(sanji, dir, walk_s, true); sanji.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.96) : bn::fixed(1.04)); }
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.ch4_beat >= 4) sanji.set_position(sx_p, sy_p);

            // Board dinghy at SE Boarding Gangplank -> Chapter 4 Clear Splash Card when done!
            if(px >= 240 && py >= 96 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                if(prog.ch4_beat == 5)
                {
                    blocking_say("SANJI:", "Next stop: Arlong Park for Nami!", false);
                    blocking_say("LUFFY:", "Let's go!!", true);
                    fade_out();

                    bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
                    ui_vic.set_priority(0);
                    ui_bg.set_visible(false);
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, -38, "CHAPTER 5 CLEAR!", hud);
                    text_gen.set_left_alignment();
                    text_gen.generate(-44, -14, "BLACK LEG SANJI!", hud);
                    text_gen.generate(-44, 4, "4-HERO SWAP [SEL]", hud);
                    text_gen.generate(-44, 20, "NEXT: ARLONG PARK", hud);
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 42, "Press [A] to Set Sail!", hud);
                    fade_in();
                    wait_frames(24);
                    while(true)
                    {
                        bn::core::update();
                        if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break;
                    }
                }
                else
                {
                    show_hud("BOARDING DINGHY...", "Sailing into East Blue!", false);
                    wait_frames(26);
                }
                set_sea_spawn_near_island(prog, 5, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 4; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 60 && abs_fx(py - landmarks[i].y) < 60)
                    {
                        set_portrait(portrait, (i == 0 && prog.active_char == 0) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, i == 0 && prog.active_char == 0);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // CHAPTER 4 BARATIE BOSS ARENA ARC:
    //   beat 0: Mandatory Playable Zoro vs. Dracule Mihawk (Yoru Slash Waves!)
    //   beat 1: Mandatory Playable Sanji vs. Pearl (Phase 2 Fire Pearl!)
    //   beat 2: Mandatory Playable Sanji vs. Gin (Iron-Ball Tonfa Combos!)
    //   beat 3: Main Boss — Luffy vs. Don Krieg (Phase 1 Hammer -> Phase 2 Daisenso Spear!)
    // =========================================================================
    GameState run_baratie_boss_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        int beat = prog.ch4_beat;
        int hero_id = (beat == 0) ? 1 : ((beat == 1 || beat == 2) ? 3 : 0); // 0=Luffy, 1=Zoro, 3=Sanji

        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -64, ly = -56;
        bn::fixed bx = 56, by = -56;
        bn::fixed cx = 0, cy = -56;
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_arena_baratie.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_arena_baratie_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr hero = (hero_id == 1) ? bn::sprite_items::npc_zoro.create_sprite(lx, ly, 6) :
                              ((hero_id == 3) ? bn::sprite_items::npc_sanji.create_sprite(lx, ly, 5)
                                              : bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8));
        bn::sprite_ptr hero_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        hero.set_camera(cam); hero.set_bg_priority(2);
        hero_sh.set_camera(cam); hero_sh.set_bg_priority(2);
        LuffyRubberArm rubber_arm(cam);

        bn::sprite_ptr boss = (beat == 0) ? bn::sprite_items::mihawk_boss.create_sprite(bx, by, 1) :
                              ((beat == 1) ? bn::sprite_items::pearl_boss.create_sprite(bx, by, 1) :
                              ((beat == 2) ? bn::sprite_items::gin_boss.create_sprite(bx, by, 1)
                                           : bn::sprite_items::krieg_boss.create_sprite(bx, by, 1)));
        boss.set_camera(cam); boss.set_bg_priority(2);
        boss.set_horizontal_flip(true);
        bn::fixed b_sc = bn::fixed(1.0);
        boss.set_scale(b_sc, b_sc);
        bn::sprite_ptr boss_sh = bn::sprite_items::ui_fx.create_sprite(bx, by + 24, UI_GROUND_SHADOW);
        boss_sh.set_scale(bn::fixed(1.75), bn::fixed(1.25));
        boss_sh.set_camera(cam); boss_sh.set_bg_priority(2);
        bn::sprite_palette_ptr b_pal = boss.palette();
        b_pal.set_fade_intensity(0);

        bn::sprite_ptr proj = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        proj.set_camera(cam); proj.set_bg_priority(2); proj.set_visible(false);
        bn::sprite_ptr proj2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        proj2.set_camera(cam); proj2.set_bg_priority(2); proj2.set_visible(false);
        bn::sprite_ptr proj3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        proj3.set_camera(cam); proj3.set_bg_priority(2); proj3.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_camera(cam); vfx.set_bg_priority(1); vfx.set_z_order(-250); vfx.set_visible(false);
        bn::sprite_ptr vfx_ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
        vfx_ring.set_camera(cam); vfx_ring.set_bg_priority(1); vfx_ring.set_z_order(-245); vfx_ring.set_visible(false);
        bn::sprite_ptr danger = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger.set_camera(cam); danger.set_bg_priority(2); danger.set_z_order(180); danger.set_visible(false);
        bn::sprite_ptr danger2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger2.set_camera(cam); danger2.set_bg_priority(2); danger2.set_z_order(180); danger2.set_visible(false);
        bn::sprite_ptr danger3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger3.set_camera(cam); danger3.set_bg_priority(2); danger3.set_z_order(180); danger3.set_visible(false);
        bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-16, -52, UI_MEAT);
        meat.set_camera(cam); meat.set_bg_priority(2); meat.set_visible(false);

        bn::vector<bn::sprite_ptr, 5> l_hp_bar;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
            s.set_bg_priority(0); s.set_z_order(-420);
            l_hp_bar.push_back(s);
        }
        bn::vector<bn::sprite_ptr, 7> b_hp_bar;
        bn::vector<bn::sprite_ptr, 7> b_poise_bar;
        for(int i = 0; i < 7; ++i)
        {
            bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
            h.set_bg_priority(0); h.set_z_order(-420);
            b_hp_bar.push_back(h);
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -59, UI_POISE_BASE + 4);
            p.set_bg_priority(0); p.set_z_order(-420);
            b_poise_bar.push_back(p);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_banner = [&](const char* msg) {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, msg, hud);
        };

        fade_in();
        set_banner(
            beat == 0 ? "=== DUEL: HAWK-EYE MIHAWK ===" :
            (beat == 1 ? "=== SANJI VS. IRON WALL PEARL ===" :
            (beat == 2 ? "=== SANJI VS. DEMON GIN ===" : "=== BOSS: ADMIRAL DON KRIEG ==="))
        );
        wait_frames(46);
        set_banner(hero_id == 1 ? "ZORO: B:Slash A:Tatsumaki R:Heavy L:Parry" :
                  (hero_id == 3 ? "SANJI: B:Kick A:PartyTable R:HighKick L:Parry" : "B:Pistol A:Gatling R:Whip L:Parry"));

        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0;
        int l_st = 0, l_tm = 0, l_cd = 0, l_inv = 0, parry_w = 0;
        bool l_hit = false, meat_act = false;

        int b_max = (beat == 0) ? 460 : (beat == 1 ? 440 : (beat == 2 ? 460 : 600));
        int b_hp = b_max, b_poise = 200, b_max_poise = 200;
        int b_st = 0, b_tm = 32, b_mv = 0, b_flash = 0;
        bool b_hit = false, p2 = false, b_left = true;
        bool proj_act = false, proj_reflected = false;
        bn::fixed prx = 0, pry = 0, prvx = 0, prvy = 0;
        bool p2_act = false, p3_act = false;
        bn::fixed p2x = 0, p2y = 0, p2vx = 0, p2vy = 0, p3x = 0, p3y = 0, p3vx = 0, p3vy = 0;

        int tick = 0, vfx_t = 0, ring_t = 0, shake = 0, hitstop = 0;

        while(true)
        {
            bn::core::update();
            if(hitstop > 0) { --hitstop; cam.set_position(cx + ((hitstop & 1) ? 3 : -3), cy); continue; }
            ++tick;
            animate_boss_arena_palette(bg_pal, tick);
            if(l_inv > 0) --l_inv;
            if(l_cd > 0) --l_cd;
            if(parry_w > 0) --parry_w;
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(ring_t > 0)
            {
                --ring_t;
                if(ring_t == 0) vfx_ring.set_visible(false);
                else { bn::fixed sc = bn::fixed(0.6) + bn::fixed(10 - ring_t) * bn::fixed(0.12); vfx_ring.set_scale(sc, sc); }
            }
            if(b_flash > 0)
            {
                --b_flash;
                b_pal.set_fade(bn::colors::white, (b_flash > 0) ? bn::fixed(0.75) : bn::fixed(0));
            }
            else b_pal.set_fade_intensity(0);

            update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
            update_bar(b_hp_bar, max_i(0, b_hp), b_max, UI_HP_BOSS_BASE);
            update_bar(b_poise_bar, b_poise, b_max_poise, UI_POISE_BASE);

            if(!meat_act && b_hp <= b_max / 2 && b_hp > 0)
            {
                meat_act = true; meat.set_visible(true); meat.set_position(-16, -52);
                if(!p2)
                {
                    p2 = true;
                    if(beat == 1) set_banner("PHASE 2: FIRE PEARL IGNITED!!");
                    else if(beat == 3) set_banner("PHASE 2: DAISENSO GOLDEN SPEAR!!");
                }
            }
            if(meat_act)
            {
                meat.set_y(-52 + ((tick / 12) % 3));
                if(abs_fx(lx + 16) < 22 && abs_fx(ly + 52) < 22)
                {
                    meat_act = false; meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 40);
                }
            }

            if(l_st == 0)
            {
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.75); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.75); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.55); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.55); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed()) { parry_w = 14; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 11; l_inv = 13; } else { dir = face_toward(lx, ly, bx, by); } }
                if(l_st == 0 && l_cd == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 18; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 26; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 20; l_hit = false; }
                else if(l_st == 0)
                {
                    if(dx != 0 || dy != 0)
                    {
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                        if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                        if(hero_id == 1) set_zoro_walk(hero, dir, walk_s, true);
                        else if(hero_id == 3) set_sanji_walk(hero, dir, walk_s, true);
                        else set_luffy_walk(hero, dir, WALK_SEQ[walk_s]);
                    }
                    else
                    {
                        if(hero_id == 1) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_zoro, 15); hero.set_horizontal_flip(dir != Facing::LEFT); } else set_zoro_walk(hero, dir, 0, false); }
                        else if(hero_id == 3) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_sanji, 12); hero.set_horizontal_flip(dir == Facing::LEFT); } else set_sanji_walk(hero, dir, 0, false); }
                        else if(parry_w > 0) { hero.set_item(bn::sprite_items::luffy_combat_side, 11); hero.set_horizontal_flip(dir == Facing::LEFT); } else set_luffy_walk(hero, dir, 0);
                        apply_breath(hero, tick, 0);
                    }
                }
            }
            else
            {
                --l_tm;
                if(hero_id == 1)
                {
                    int zf = (l_st == 4) ? 6 : ((l_st == 1) ? ((l_tm > 9) ? 9 : 11) : ((l_st == 2) ? (((tick / 4) & 1) ? 12 : 13) : 14));
                    hero.set_item(bn::sprite_items::npc_zoro, zf);
                    hero.set_horizontal_flip(dir == Facing::LEFT);
                }
                else if(hero_id == 3)
                {
                    hero.set_item(bn::sprite_items::npc_sanji, (l_st == 2) ? 9 : ((l_st == 1) ? 10 : ((l_st == 3) ? 11 : 5)));
                    hero.set_horizontal_flip(dir == Facing::LEFT);
                }
                else set_luffy_ship_combat_pose(hero, dir, l_st, l_tm);

                if(l_st == 4 || (hero_id != 0 && l_st == 2 && l_tm > 14))
                {
                    bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                    bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                }

                bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 13 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                if(active_hit && abs_fx(lx - bx) < 56 && abs_fx(ly - by) < 46)
                {
                    l_hit = true;
                    int dmg = (l_st == 1) ? 24 : ((l_st == 3) ? 20 : 8);
                    b_hp -= (b_st == 4) ? (dmg + 12) : dmg;
                    b_poise -= (l_st == 3) ? 16 : 9;
                    b_flash = 6; hitstop = 3; shake = 5;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 8;
                }
                if(l_tm <= 0) { l_cd = (l_st == 2) ? 10 : 5; l_st = 0; }
            }

            bn::fixed fist_x = lx, fist_y = ly;
            bool arm_ext = (hero_id == 0) ? rubber_arm.update(lx, ly, dir, l_st, l_tm, tick, fist_x, fist_y) : false;
            if(arm_ext && (l_st == 1 || (l_st == 2 && (l_tm % 8 == 0))) && !l_hit)
            {
                int admg = (l_st == 1) ? 24 : 8;
                if(b_hp > 0 && abs_fx(fist_x - bx) < 34 && abs_fx(fist_y - by) < 32)
                {
                    l_hit = true;
                    b_hp -= (b_st == 4) ? (admg + 12) : admg;
                    b_poise -= 10; b_flash = 6; hitstop = 3; shake = 5;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 8;
                }
            }
            hero.set_position(lx, ly);
            hero.set_visible((l_inv == 0) || ((l_inv & 2) == 0));
            hero.set_z_order(-(ly.integer() + 14));
            hero_sh.set_position(lx, ly + 13); hero_sh.set_z_order(200);

            if(b_poise <= 0 && b_st < 4 && b_hp > 0)
            {
                b_st = 4; b_tm = 48; b_poise = b_max_poise;
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                set_banner("BOSS STAGGERED! 1.4x DMG!"); boss.set_scale(b_sc, b_sc);
            }

            if(b_hp <= 0)
            {
                b_pal.set_fade_intensity(0);
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false); proj.set_visible(false); proj2.set_visible(false); proj3.set_visible(false);
                update_bar(b_hp_bar, 0, b_max, UI_HP_BOSS_BASE);
                if(beat == 0)
                {
                    set_banner("MIHAWK: SURPASS ME, RORONOA ZORO!");
                    wait_frames(72);
                }
                else if(beat == 3)
                {
                    set_banner("GOMU GOMU NO BAZOOKA!!");
                    for(int k = 0; k < 44; ++k)
                    {
                        bn::core::update();
                        boss.set_position(bx + k * bn::fixed(2.6), by - k * bn::fixed(2.0));
                        set_tilt(boss, k * 18);
                    }
                }
                else
                {
                    set_banner(beat == 1 ? "IRON WALL PEARL DEFEATED!" : "DEMON GIN YIELDS TO SANJI!");
                    wait_frames(64);
                }
                prog.ch4_beat = beat + 1;
                fade_out();
                return GameState::BARATIE_EXPLORE;
            }

            // Boss State Machine (0=Chase, 1=Telegraph, 2=Attack, 3=Recover, 4=Stagger)
            if(b_st == 0)
            {
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                bn::fixed spd = p2 ? bn::fixed(1.22) : bn::fixed(0.94);
                bn::fixed dmx = lx - bx, dmy = ly - by;
                bn::fixed sx = (dmx > 16) ? spd : ((dmx < -16) ? -spd : 0);
                bn::fixed sy = (dmy > 14) ? spd : ((dmy < -14) ? -spd : 0);
                if(map_box_walkable(COLL_SHELLS_ARENA, (bx + sx).integer(), (by + 10).integer(), 8, 5)) bx += sx;
                if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + sy + 10).integer(), 8, 5)) by += sy;
                b_left = (lx < bx);
                int wf = (abs_fx(dmy) > abs_fx(dmx)) ? ((dmy >= 0 ? 3 : 7) + ((tick / 10) & 1)) : (5 + ((tick / 10) & 1));
                if(beat == 0) boss.set_item(bn::sprite_items::mihawk_boss, wf);
                else if(beat == 1) boss.set_item(bn::sprite_items::pearl_boss, wf);
                else if(beat == 2) boss.set_item(bn::sprite_items::gin_boss, wf);
                else boss.set_item(bn::sprite_items::krieg_boss, wf);
                boss.set_horizontal_flip(b_left);
                if(--b_tm <= 0)
                {
                    b_st = 1; b_mv = (b_mv + 1) % 3; b_tm = p2 ? 20 : 26; b_hit = false;
                    if(beat == 0) set_banner(b_mv == 0 ? "3-WAY YORU SLASH WAVE! [L]" : (b_mv == 1 ? "BLACK BLADE OVERHEAD! [L]" : "HAWK-EYE CROSS DASH! [L]"));
                    else if(beat == 1) set_banner(p2 ? "FIRE PEARL 3-FLAME BURST! [L]" : (b_mv == 0 ? "IRON SHIELD BASH! [L]" : "PEARL GUARD SLAM! [L]"));
                    else if(beat == 2) set_banner(b_mv == 0 ? "DEMON TONFA RUSH! [L]" : (b_mv == 1 ? "TONFA SHOCKWAVE SLAM! [L]" : "IRON-BALL SPIN COUNTER! [L]"));
                    else set_banner(p2 ? "DAISENSO GOLDEN SPEAR! [L]" : (b_mv == 0 ? "MH5 STAKE 3-VOLLEY! [L]" : "GIANT BATTLE HAMMER! [L]"));
                }
            }
            else if(b_st == 1)
            {
                if(b_tm > 8) { b_left = (lx < bx); boss.set_horizontal_flip(b_left); }
                bool d_vis = (tick / 4) % 2 == 0;
                    int d_dir = b_left ? -1 : 1;
                    danger.set_visible(d_vis); danger.set_position(bx + d_dir * 24, by + 10);
                    danger2.set_visible(d_vis); danger2.set_position(bx + d_dir * 42, by + 10);
                    danger3.set_visible(d_vis); danger3.set_position(bx + d_dir * 60, by + 10);
                if(--b_tm <= 0)
                {
                    b_st = 2; b_tm = 20; shake = 5;
                    if((beat == 0 && b_mv == 0) || (beat == 1 && p2) || (beat == 3 && b_mv == 0))
                    {
                        int p_ico = (beat == 0) ? UI_PARRY_SPARK : ((beat == 1) ? UI_HIT_STAR : UI_DANGER);
                        proj_act = true; proj_reflected = false;
                        prx = bx + (b_left ? -14 : 14); pry = by;
                        prvx = b_left ? bn::fixed(-3.0) : bn::fixed(3.0);
                        prvy = (ly > by + 12) ? bn::fixed(0.65) : ((ly < by - 12) ? bn::fixed(-0.65) : 0);
                        proj.set_visible(true); proj.set_item(bn::sprite_items::ui_fx, p_ico);
                        p2_act = true; p2x = prx; p2y = pry; p2vx = prvx; p2vy = prvy - bn::fixed(1.25);
                        proj2.set_visible(true); proj2.set_item(bn::sprite_items::ui_fx, p_ico);
                        p3_act = true; p3x = prx; p3y = pry; p3vx = prvx; p3vy = prvy + bn::fixed(1.25);
                        proj3.set_visible(true); proj3.set_item(bn::sprite_items::ui_fx, p_ico);
                    }
                }
            }
            else if(b_st == 2)
            {
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                bool atk_flip = b_left;
                int atk_row = (p2 || b_mv == 2) ? 15 : ((b_mv == 0) ? 9 : 12);
                int atk_f = boss_dir_atk_frame(atk_row, lx - bx, ly - by, atk_flip);
                if(beat == 0) boss.set_item(bn::sprite_items::mihawk_boss, atk_f);
                else if(beat == 1) boss.set_item(bn::sprite_items::pearl_boss, atk_f);
                else if(beat == 2) boss.set_item(bn::sprite_items::gin_boss, atk_f);
                else boss.set_item(bn::sprite_items::krieg_boss, atk_f);
                boss.set_horizontal_flip(atk_flip);

                if((beat == 0 && b_mv >= 1) || (beat == 1) || (beat == 2 && b_mv <= 1) || (beat == 3 && (p2 || b_mv >= 1)))
                {
                    bn::fixed step_x = (lx > bx + 12) ? bn::fixed(2.7) : ((lx < bx - 12) ? bn::fixed(-2.7) : 0);
                    bn::fixed step_y = (ly > by + 10) ? bn::fixed(1.2) : ((ly < by - 10) ? bn::fixed(-1.2) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (bx + step_x).integer(), (by + 10).integer(), 6, 4)) bx += step_x;
                    if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + step_y + 10).integer(), 6, 4)) by += step_y;
                }
                if(b_tm == 8 && (beat == 2 || beat == 3))
                {
                    vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                    vfx_ring.set_position(bx, by + 10); ring_t = 10; shake = 8;
                }

                int b_reach_x = (beat == 3 && b_mv >= 1) ? 66 : 46;
                int b_reach_y = (beat == 3 && b_mv >= 1) ? 52 : 38;
                if(!b_hit && l_inv == 0 && abs_fx(lx - bx) < b_reach_x && abs_fx(ly - by) < b_reach_y)
                {
                    b_hit = true;
                    if(parry_w > 0)
                    {
                        b_poise -= 55; hitstop = 4; shake = 6;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                        vfx.set_position(lx, ly); vfx_t = 10;
                        dir = face_toward(lx, ly, bx, by); set_banner("PERFECT PARRY! +55 POISE!");
                    }
                    else { l_hp -= 16; l_inv = 30; shake = 7; }
                }
                if(--b_tm <= 0) { b_st = 3; b_tm = 24; }
            }
            else if(b_st == 3)
            {
                if(--b_tm <= 0) { b_st = 0; b_tm = p2 ? 20 : 30; }
            }
            else if(b_st == 4)
            {
                boss.set_x(bx + ((tick & 2) ? 1 : -1));
                if(--b_tm <= 0) { b_st = 0; b_tm = 24; }
            }

            if(proj_act)
            {
                prx += prvx; pry += prvy;
                proj.set_position(prx, pry);
                if(!proj_reflected && abs_fx(prx - lx) < 20 && abs_fx(pry - ly) < 20)
                {
                    if(parry_w > 0)
                    {
                        proj_reflected = true;
                        prvx = -prvx * bn::fixed(1.4); prvy = -prvy;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                        vfx.set_position(lx, ly); vfx_t = 10;
                        dir = face_toward(lx, ly, bx, by); set_banner("DEFLECTED BACK!!");
                    }
                    else
                    {
                        proj_act = false; proj.set_visible(false);
                        if(l_inv == 0) { l_hp -= 16; l_inv = 28; shake = 7; }
                    }
                }
                else if(proj_reflected && abs_fx(prx - bx) < 26 && abs_fx(pry - by) < 26)
                {
                    proj_act = false; proj.set_visible(false);
                    b_hp -= 30; b_poise -= 60; b_flash = 8; shake = 8;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 10;
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, prx.integer(), pry.integer(), 2, 2))
                {
                    proj_act = false; proj.set_visible(false);
                }
            }
            auto upd_sub_proj = [&](bool& act, bn::fixed& sx, bn::fixed& sy, bn::fixed vx, bn::fixed vy, bn::sprite_ptr& sp) {
                if(!act) return;
                sx += vx; sy += vy; sp.set_position(sx, sy);
                if(abs_fx(sx - lx) < 18 && abs_fx(sy - ly) < 18)
                {
                    act = false; sp.set_visible(false);
                    if(parry_w > 0) { b_poise -= 22; vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 8; }
                    else if(l_inv == 0) { l_hp -= 12; l_inv = 26; shake = 5; }
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, sx.integer(), sy.integer(), 2, 2)) { act = false; sp.set_visible(false); }
            };
            upd_sub_proj(p2_act, p2x, p2y, p2vx, p2vy, proj2);
            upd_sub_proj(p3_act, p3x, p3y, p3vx, p3vy, proj3);

            if(b_st != 4) boss.set_position(bx, by);
            boss.set_z_order(-(by.integer() + 24));
            boss_sh.set_position(bx, by + 24);
            boss_sh.set_z_order(200);

            if(l_hp <= 0)
            {
                l_hp = 0; update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                set_banner("DEFEATED! A:Retry B:Baratie");
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) { fade_out(); return GameState::BARATIE_BOSS_ARC; }
                    if(bn::keypad::b_pressed()) { fade_out(); return GameState::BARATIE_EXPLORE; }
                }
            }

            bn::fixed fx = (lx * 2 + bx) / 3;
            bn::fixed fy = (ly * 2 + by) / 3 + 6;
            update_camera_512(cam, cx, cy, fx, fy);
            if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
        }
    }

    // =========================================================================
    // ACT 4E: FULL 1536x1536 ISOMETRIC 2.5D ARLONG PARK & COCOYASHI VILLAGE!
    // - SW Cocoyashi Pier -> Tangerine Groves -> Cocoyashi Square ->
    //   Arlong Park Gate -> Poolside Courtyard -> 5-Tier Teal Pagoda!
    // =========================================================================
    GameState run_arlong_park_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        // BFS-verified Arlong Park 1536x1536 coords:
        //   SW Pier: (-336, 142) | Cocoyashi Square: (-144, 56) | Tangerine Grove: (-320, -80)
        //   Arlong Gate: (32, -32) | Poolside Arena: (16, -136) | 5-Tier Pagoda Entry: (176, -104)
        bn::fixed lx = (prog.ch6_arlong_beat == 0) ? bn::fixed(-336) :
                       (prog.ch6_arlong_beat == 1 ? bn::fixed(32) :
                       (prog.ch6_arlong_beat == 2 ? bn::fixed(16) :
                       (prog.ch6_arlong_beat == 3 ? bn::fixed(16) : bn::fixed(-144))));
        bn::fixed ly = (prog.ch6_arlong_beat == 0) ? bn::fixed(142) :
                       (prog.ch6_arlong_beat == 1 ? bn::fixed(-32) :
                       (prog.ch6_arlong_beat == 2 ? bn::fixed(-136) :
                       (prog.ch6_arlong_beat == 3 ? bn::fixed(-136) : bn::fixed(56))));
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_ARLONG_PARK_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_ARLONG_PARK_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_ARLONG_PARK_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_ARLONG_PARK_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_arlong_park.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_arlong_park_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0); ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(
            (prog.ch6_arlong_beat == 0) ? bn::fixed(32) : nx_p,
            (prog.ch6_arlong_beat == 0) ? bn::fixed(-32) : ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nami.x(), nami.y() + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr chew_npc = bn::sprite_items::chew_boss.create_sprite(56, -42, 0);
        chew_npc.set_visible(prog.ch6_arlong_beat == 0);
        bn::sprite_ptr hatchan_npc = bn::sprite_items::hatchan_boss.create_sprite(16, -140, 0);
        hatchan_npc.set_visible(prog.ch6_arlong_beat == 1);
        bn::sprite_ptr kuroobi_npc = bn::sprite_items::kuroobi_boss.create_sprite(42, -136, 0);
        kuroobi_npc.set_visible(prog.ch6_arlong_beat == 2);
        bn::sprite_ptr arlong_npc = bn::sprite_items::arlong_boss.create_sprite(192, -112, 0);
        arlong_npc.set_visible(prog.ch6_arlong_beat == 3);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(-436, 202, 3)
            : bn::sprite_items::boat_battle.create_sprite(-436, 206, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[17] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh, &sanji, &sanji_sh,
            &chew_npc, &hatchan_npc, &kuroobi_npc, &arlong_npc, &boat, &dust, &vfx
        };
        for(int i = 0; i < 17; ++i) { w_sprs[i]->set_camera(cam); w_sprs[i]->set_bg_priority(2); }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1); vfx.set_z_order(-250);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false); portrait.set_bg_priority(0); portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true); hud.clear(); text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud); text_gen.generate(tx, 64, l2, hud);
        };
        auto hide_hud = [&]() { hud.clear(); portrait.set_visible(false); ui_bg.set_visible(false); };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true) { bn::core::update(); if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break; }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            {-144,   56, "COCOYASHI VILLAGE:", "Nami & Nojiko's hometown!"},
            {-320,  -80, "TANGERINE GROVE:",   "Bell-mere's citrus orchard!"},
            {  32,  -32, "ARLONG PARK GATE:",  "Walk to Arlong Park!"},
            {  16, -136, "POOLSIDE ARENA:",    "Arlong's Fish-Man Officers!"},
            { 176, -104, "5-TIER PAGODA:",     "Saw-Tooth Arlong's Throne!"}
        };

        fade_in();

        if(prog.ch6_arlong_beat == 0)
        {
            blocking_say("ZORO:", "Nami is near the Arlong Park Gate!", false);
            blocking_say("LUFFY:", "Let's go find her!!", true);
        }
        else if(prog.ch6_arlong_beat == 1)
        {
            blocking_say("USOPP:", "Chew's down! Firebird Star wins!", false);
            blocking_say("ZORO:", "Hatchan's at the Poolside Arena!", false);
        }
        else if(prog.ch6_arlong_beat == 2)
        {
            blocking_say("ZORO:", "Six swords weren't enough for Santoryu!", false);
            blocking_say("SANJI:", "Kuroobi's waiting by the pool! My turn!", false);
        }
        else if(prog.ch6_arlong_beat == 3)
        {
            blocking_say("SANJI:", "Fish-Man Karate crushed! Go get Arlong!", false);
            blocking_say("LUFFY:", "Arlong is at the 5-Tier Pagoda!", true);
        }
        else if(prog.ch6_arlong_beat == 4)
        {
            prog.ch6_arlong_beat = 5;
            prog.arlong_cleared = true;
            prog.log_pose_idx = 7; // Loguetown (Chapter 7)!
            SaveSlot sv;
            load_game_sram(sv);
            if(sv.arlong_cleared == 0) sv.berries += 4000;
            sv.bounty = 30000000;
            sv.story_step = 7;
            sv.arlong_cleared = 1;
            save_game_sram(sv);

            blocking_say("LUFFY:", "NAMI!! YOU ARE MY NAKAMA!!", true);
            blocking_say("NAMI:", "...Yes!! Thank you, everyone!", false);
            blocking_say("USOPP:", "WHOA! Luffy got a 30,000,000 BOUNTY!", false);
            blocking_say("NAMI:", "Board Going Merry! Next: LOGUETOWN!", false);
        }

        Facing dir = Facing::RIGHT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined && prog.ch6_arlong_beat >= 1) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22); vfx.set_visible(false); hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(202 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(206 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0) { --dust_t; dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG); if(dust_t == 0) dust.set_visible(false); }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.ch6_arlong_beat >= 1, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_ARLONG_PARK_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_ARLONG_PARK_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.ch6_arlong_beat >= 1 && prog.active_char != 2) update_crew_ai_1536(COLL_ARLONG_PARK_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_ARLONG_PARK_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_ARLONG_PARK_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            nami.set_z_order(-(nami.y().integer() + 14)); nami_sh.set_position(nami.x(), nami.y() + 13); nami_sh.set_z_order(200);
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }
            chew_npc.set_z_order(-(chew_npc.y().integer() + 14));
            hatchan_npc.set_z_order(-(hatchan_npc.y().integer() + 14));
            kuroobi_npc.set_z_order(-(kuroobi_npc.y().integer() + 14));
            arlong_npc.set_z_order(-(arlong_npc.y().integer() + 14));

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            // STORY TRIGGER 1: Arlong Park Gate — Nami's Plea -> Usopp vs. Chew!
            if(prog.ch6_arlong_beat == 0 && abs_fx(px - 32) < 62 && abs_fx(py + 32) < 58)
            {
                blocking_say("NAMI:", "...Luffy... help me!!", false);
                blocking_say("LUFFY:", "OF COURSE I WILL!! LET'S GO!!", true);
                blocking_say("CHEW:", "Chuu! Taste my Water Gun!", false);
                blocking_say("USOPP:", "Leave this sniper to me!!", false);
                fade_out();
                return GameState::ARLONG_PARK_BOSS_ARC;
            }
            // STORY TRIGGER 2: Poolside Arena — Zoro vs. Hatchan!
            if(prog.ch6_arlong_beat == 1 && abs_fx(px - 16) < 62 && abs_fx(py + 136) < 58)
            {
                blocking_say("HATCHAN:", "Nyu! Six-Sword Style Rokutoryu!", false);
                blocking_say("ZORO:", "Three blades are all I need!", false);
                fade_out();
                return GameState::ARLONG_PARK_BOSS_ARC;
            }
            // STORY TRIGGER 3: Poolside Courtyard — Sanji vs. Kuroobi!
            if(prog.ch6_arlong_beat == 2 && abs_fx(px - 42) < 64 && abs_fx(py + 136) < 58)
            {
                blocking_say("KUROOBI:", "40th Dan Fish-Man Karate!", false);
                blocking_say("SANJI:", "You hurt Nami-swan! Unforgivable!", false);
                fade_out();
                return GameState::ARLONG_PARK_BOSS_ARC;
            }
            // STORY TRIGGER 4: 5-Tier Pagoda — Main Boss: Luffy vs. Arlong!
            if(prog.ch6_arlong_beat == 3 && abs_fx(px - 192) < 66 && abs_fx(py + 112) < 62)
            {
                blocking_say("ARLONG:", "Shahaha! Humans are inferior!", false);
                blocking_say("LUFFY:", "I'm gonna destroy this whole place!", true);
                fade_out();
                return GameState::ARLONG_PARK_BOSS_ARC;
            }

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed())) { dialog_open = false; dialog_cooldown = 14; hide_hud(); }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_ARLONG_PARK_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_ARLONG_PARK_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0; walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2) { dust.set_visible(true); dust.set_position(px - dx * 3, py + 12); dust.set_z_order(200); dust_t = 9; }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly); zoro.set_position(zx, zy);
            if(prog.ch6_arlong_beat >= 1) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            if(px <= -316 && py >= 132 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                if(prog.ch6_arlong_beat == 5)
                {
                    blocking_say("NAMI:", "Cocoyashi is free! Set sail for Loguetown!", false);
                    fade_out();
                    bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
                    ui_vic.set_priority(0); ui_bg.set_visible(false); hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, -38, "CHAPTER 6 CLEAR!", hud);
                    text_gen.set_left_alignment();
                    text_gen.generate(-44, -14, "BOUNTY: 30,000,000 B", hud);
                    text_gen.generate(-44, 4, "NAMI IS FREE!", hud);
                    text_gen.generate(-44, 20, "NEXT: LOGUETOWN (CH.7)", hud);
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 42, "Press [A] to Set Sail!", hud);
                    fade_in(); wait_frames(24);
                    while(true) { bn::core::update(); if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break; }
                }
                else { show_hud("BOARDING SHIP...", "Sailing into East Blue!", false); wait_frames(26); }
                set_sea_spawn_near_island(prog, 6, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 58 && abs_fx(py - landmarks[i].y) < 58)
                    {
                        set_portrait(portrait, (i == 2 || i == 4) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, (i == 2 || i == 4));
                        dialog_open = true; dialog_cooldown = 14; break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // CHAPTER 6 ARLONG PARK BOSS ARENA ARC:
    //   beat 0: Playable Sniper Usopp (Pure Ranged + Firebird Star!) vs. Chew
    //   beat 1: Playable Zoro vs. Hatchan (Six-Sword Style Rokutoryu!)
    //   beat 2: Playable Sanji vs. Kuroobi (Fish-Man Karate!)
    //   beat 3: Main Boss — Luffy vs. Saw-Tooth Arlong (Shark-On-Darts -> Kiribachi!)
    // =========================================================================
    GameState run_arlong_park_boss_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        int beat = prog.ch6_arlong_beat;
        int hero_id = (beat == 0) ? 3 : ((beat == 1) ? 1 : ((beat == 2) ? 4 : 0)); // 0=Luffy,1=Zoro,3=Usopp,4=Sanji

        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -72, ly = -56;
        bn::fixed bx = 56, by = -56;
        bn::fixed cx = 0, cy = -56;
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_arena_arlong.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_arena_arlong_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr hero = (hero_id == 1) ? bn::sprite_items::npc_zoro.create_sprite(lx, ly, 6) :
                              ((hero_id == 3) ? bn::sprite_items::npc_usopp.create_sprite(lx, ly, 5) :
                              ((hero_id == 4) ? bn::sprite_items::npc_sanji.create_sprite(lx, ly, 5)
                                              : bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8)));
        bn::sprite_ptr hero_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        hero.set_camera(cam); hero.set_bg_priority(2);
        hero_sh.set_camera(cam); hero_sh.set_bg_priority(2);
        LuffyRubberArm rubber_arm(cam);

        bn::sprite_ptr boss = (beat == 0) ? bn::sprite_items::chew_boss.create_sprite(bx, by, 1) :
                              ((beat == 1) ? bn::sprite_items::hatchan_boss.create_sprite(bx, by, 1) :
                              ((beat == 2) ? bn::sprite_items::kuroobi_boss.create_sprite(bx, by, 1)
                                           : bn::sprite_items::arlong_boss.create_sprite(bx, by, 1)));
        boss.set_camera(cam); boss.set_bg_priority(2); boss.set_horizontal_flip(true);
        bn::fixed b_sc = bn::fixed(1.0);
        boss.set_scale(b_sc, b_sc);
        bn::sprite_ptr boss_sh = bn::sprite_items::ui_fx.create_sprite(bx, by + 24, UI_GROUND_SHADOW);
        boss_sh.set_scale(bn::fixed(1.75), bn::fixed(1.25));
        boss_sh.set_camera(cam); boss_sh.set_bg_priority(2);
        bn::sprite_palette_ptr b_pal = boss.palette();
        b_pal.set_fade_intensity(0);

        bn::vector<bn::sprite_ptr, 3> u_projs;
        bool u_p_act[3] = {false, false, false};
        bool u_p_fire[3] = {false, false, false};
        bn::fixed u_px[3] = {0, 0, 0}, u_py[3] = {0, 0, 0}, u_pvx[3] = {0, 0, 0}, u_pvy[3] = {0, 0, 0};
        for(int i = 0; i < 3; ++i)
        {
            bn::sprite_ptr sp = bn::sprite_items::firebird_proj.create_sprite(0, 0, 1);
            sp.set_camera(cam); sp.set_bg_priority(2); sp.set_visible(false);
            u_projs.push_back(sp);
        }

        bn::sprite_ptr proj = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        proj.set_camera(cam); proj.set_bg_priority(2); proj.set_visible(false);
        bn::sprite_ptr proj2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_WAVE_CREST);
        proj2.set_camera(cam); proj2.set_bg_priority(2); proj2.set_visible(false);
        bn::sprite_ptr proj3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_WAVE_CREST);
        proj3.set_camera(cam); proj3.set_bg_priority(2); proj3.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_camera(cam); vfx.set_bg_priority(1); vfx.set_z_order(-250); vfx.set_visible(false);
        bn::sprite_ptr vfx_ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
        vfx_ring.set_camera(cam); vfx_ring.set_bg_priority(1); vfx_ring.set_z_order(-245); vfx_ring.set_visible(false);
        bn::sprite_ptr danger = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger.set_camera(cam); danger.set_bg_priority(2); danger.set_z_order(180); danger.set_visible(false);
        bn::sprite_ptr danger2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger2.set_camera(cam); danger2.set_bg_priority(2); danger2.set_z_order(180); danger2.set_visible(false);
        bn::sprite_ptr danger3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger3.set_camera(cam); danger3.set_bg_priority(2); danger3.set_z_order(180); danger3.set_visible(false);
        bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-16, -52, UI_MEAT);
        meat.set_camera(cam); meat.set_bg_priority(2); meat.set_visible(false);

        bn::vector<bn::sprite_ptr, 5> l_hp_bar;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
            s.set_bg_priority(0); s.set_z_order(-420); l_hp_bar.push_back(s);
        }
        bn::vector<bn::sprite_ptr, 7> b_hp_bar;
        bn::vector<bn::sprite_ptr, 7> b_poise_bar;
        for(int i = 0; i < 7; ++i)
        {
            bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
            h.set_bg_priority(0); h.set_z_order(-420); b_hp_bar.push_back(h);
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -59, UI_POISE_BASE + 4);
            p.set_bg_priority(0); p.set_z_order(-420); b_poise_bar.push_back(p);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_banner = [&](const char* msg) { hud.clear(); text_gen.set_center_alignment(); text_gen.generate(0, 68, msg, hud); };

        fade_in();
        set_banner(
            beat == 0 ? "=== SNIPER USOPP VS. CHEW ===" :
            (beat == 1 ? "=== ZORO VS. HATCHAN (6 SWORDS) ===" :
            (beat == 2 ? "=== SANJI VS. KUROOBI ===" : "=== BOSS: SAW-TOOTH ARLONG ==="))
        );
        wait_frames(46);
        set_banner(hero_id == 3 ? "USOPP: B:Shot A:3-Shot R:Firebird L:Parry" :
                  (hero_id == 1 ? "ZORO: B:Slash A:Tatsumaki R:Heavy L:Parry" :
                  (hero_id == 4 ? "SANJI: B:Kick A:PartyTable R:HighKick L:Parry" : "B:Pistol A:Gatling R:Whip L:Parry")));

        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0;
        int l_st = 0, l_tm = 0, l_cd = 0, l_inv = 0, parry_w = 0;
        bool l_hit = false, meat_act = false;

        int b_max = (beat == 0) ? 400 : (beat == 1 ? 460 : (beat == 2 ? 480 : 640));
        int b_hp = b_max, b_poise = 210, b_max_poise = 210;
        int b_st = 0, b_tm = 30, b_mv = 0, b_flash = 0;
        bool b_hit = false, p2 = false, b_left = true;
        bool proj_act = false, proj_reflected = false;
        bn::fixed prx = 0, pry = 0, prvx = 0, prvy = 0;
        bool p2_act = false, p3_act = false;
        bn::fixed p2x = 0, p2y = 0, p2vx = 0, p2vy = 0, p3x = 0, p3y = 0, p3vx = 0, p3vy = 0;
        int tick = 0, vfx_t = 0, ring_t = 0, shake = 0, hitstop = 0;

        auto spawn_usopp_shot = [&](int slot, bn::fixed vx, bn::fixed vy, bool firebird) {
            u_p_act[slot] = true; u_p_fire[slot] = firebird;
            u_px[slot] = lx + (vx >= 0 ? 12 : -12); u_py[slot] = ly;
            u_pvx[slot] = vx; u_pvy[slot] = vy;
            u_projs[slot].set_visible(true);
            u_projs[slot].set_item(bn::sprite_items::firebird_proj, firebird ? 0 : 1);
            u_projs[slot].set_horizontal_flip(vx > 0);
            u_projs[slot].set_position(u_px[slot], u_py[slot]);
        };

        while(true)
        {
            bn::core::update();
            if(hitstop > 0) { --hitstop; cam.set_position(cx + ((hitstop & 1) ? 3 : -3), cy); continue; }
            ++tick;
            animate_boss_arena_palette(bg_pal, tick);
            if(l_inv > 0) --l_inv;
            if(l_cd > 0) --l_cd;
            if(parry_w > 0) --parry_w;
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(ring_t > 0) { --ring_t; if(ring_t == 0) vfx_ring.set_visible(false); else { bn::fixed sc = bn::fixed(0.6) + bn::fixed(10 - ring_t) * bn::fixed(0.12); vfx_ring.set_scale(sc, sc); } }
            if(b_flash > 0) { --b_flash; b_pal.set_fade(bn::colors::white, (b_flash > 0) ? bn::fixed(0.75) : bn::fixed(0)); }
            else b_pal.set_fade_intensity(0);

            update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
            update_bar(b_hp_bar, max_i(0, b_hp), b_max, UI_HP_BOSS_BASE);
            update_bar(b_poise_bar, b_poise, b_max_poise, UI_POISE_BASE);

            if(!meat_act && b_hp <= b_max / 2 && b_hp > 0)
            {
                meat_act = true; meat.set_visible(true); meat.set_position(-16, -52);
                if(beat == 3 && !p2) { p2 = true; set_banner("PHASE 2: ARLONG'S KIRIBACHI SAWBLADE!!"); }
            }
            if(meat_act)
            {
                meat.set_y(-52 + ((tick / 12) % 3));
                if(abs_fx(lx + 16) < 22 && abs_fx(ly + 52) < 22) { meat_act = false; meat.set_visible(false); l_hp = min_i(l_max, l_hp + 40); }
            }

            if(l_st == 0)
            {
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.6); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.6); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed()) { parry_w = 14; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 11; l_inv = 13; } else { dir = face_toward(lx, ly, bx, by); } }
                if(l_st == 0 && l_cd == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = (hero_id == 3 ? 14 : 18); l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = (hero_id == 3 ? 20 : 26); l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = (hero_id == 3 ? 24 : 20); l_hit = false; }
                else if(l_st == 0)
                {
                    if(dx != 0 || dy != 0)
                    {
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                        if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                        if(hero_id == 1) set_zoro_walk(hero, dir, walk_s, true);
                        else if(hero_id == 3) set_usopp_walk(hero, dir, walk_s, true);
                        else if(hero_id == 4) set_sanji_walk(hero, dir, walk_s, true);
                        else set_luffy_walk(hero, dir, WALK_SEQ[walk_s]);
                    }
                    else
                    {
                        if(hero_id == 1) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_zoro, 15); hero.set_horizontal_flip(dir != Facing::LEFT); } else set_zoro_walk(hero, dir, 0, false); }
                        else if(hero_id == 3) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_usopp, 12); hero.set_horizontal_flip(bx < lx); } else set_usopp_walk(hero, dir, 0, false); }
                        else if(hero_id == 4) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_sanji, 12); hero.set_horizontal_flip(dir == Facing::LEFT); } else set_sanji_walk(hero, dir, 0, false); }
                        else if(parry_w > 0) { hero.set_item(bn::sprite_items::luffy_combat_side, 11); hero.set_horizontal_flip(dir == Facing::LEFT); } else set_luffy_walk(hero, dir, 0);
                        apply_breath(hero, tick, 0);
                    }
                }
            }
            else
            {
                --l_tm;
                if(hero_id == 3)
                {
                    bool face_left = (bx < lx);
                    if(l_st == 4)
                    {
                        bn::fixed step = face_left ? bn::fixed(3.0) : bn::fixed(-3.0);
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + step).integer(), (ly + 10).integer(), 6, 4)) lx += step;
                        set_usopp_walk(hero, face_left ? Facing::RIGHT : Facing::LEFT, 1, true);
                    }
                    else
                    {
                        hero.set_item(bn::sprite_items::npc_usopp, (l_st == 3) ? ((l_tm > 12) ? 11 : 10) : 9);
                        hero.set_horizontal_flip(face_left);
                        if(!l_hit && l_tm == ((l_st == 3) ? 12 : 9))
                        {
                            l_hit = true;
                            bn::fixed sx = face_left ? bn::fixed(-3.8) : bn::fixed(3.8);
                            if(l_st == 1) spawn_usopp_shot(0, sx, 0, false);
                            else if(l_st == 2) { spawn_usopp_shot(0, sx, bn::fixed(-1.1), false); spawn_usopp_shot(1, sx, 0, false); spawn_usopp_shot(2, sx, bn::fixed(1.1), false); }
                            else if(l_st == 3) { spawn_usopp_shot(0, sx * bn::fixed(1.15), 0, true); set_banner("HISSATSU: FIREBIRD STAR!!"); shake = 5; }
                        }
                    }
                    if(l_tm <= 0) { l_cd = (l_st == 4) ? 6 : 90; l_st = 0; }
                }
                else
                {
                    if(hero_id == 1) { int zf = (l_st == 4) ? 6 : ((l_st == 1) ? ((l_tm > 9) ? 9 : 11) : ((l_st == 2) ? (((tick / 4) & 1) ? 12 : 13) : 14)); hero.set_item(bn::sprite_items::npc_zoro, zf); hero.set_horizontal_flip(dir == Facing::LEFT); }
                    else if(hero_id == 4) { hero.set_item(bn::sprite_items::npc_sanji, (l_st == 2) ? 9 : ((l_st == 1) ? 10 : ((l_st == 3) ? 11 : 5))); hero.set_horizontal_flip(dir == Facing::LEFT); }
                    else set_luffy_ship_combat_pose(hero, dir, l_st, l_tm);

                    if(l_st == 4 || (hero_id != 0 && l_st == 2 && l_tm > 14))
                    {
                        bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                        bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                    }

                    bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 13 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                    if(active_hit && abs_fx(lx - bx) < 56 && abs_fx(ly - by) < 46)
                    {
                        l_hit = true;
                        int dmg = (l_st == 1) ? 24 : ((l_st == 3) ? 20 : 8);
                        b_hp -= (b_st == 4) ? (dmg + 12) : dmg;
                        b_poise -= (l_st == 3) ? 16 : 9;
                        b_flash = 6; hitstop = 3; shake = 5;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(bx, by); vfx_t = 8;
                    }
                    if(l_tm <= 0) { l_cd = (l_st == 2) ? 10 : 5; l_st = 0; }
                }
            }

            for(int i = 0; i < 3; ++i)
            {
                if(!u_p_act[i]) continue;
                u_px[i] += u_pvx[i]; u_py[i] += u_pvy[i];
                u_projs[i].set_position(u_px[i], u_py[i]);
                u_projs[i].set_z_order(-(u_py[i].integer() + 16));
                if(abs_fx(u_px[i] - bx) < 26 && abs_fx(u_py[i] - by) < 26)
                {
                    u_p_act[i] = false; u_projs[i].set_visible(false);
                    int sdmg = u_p_fire[i] ? 38 : 16;
                    b_hp -= (b_st == 4) ? (sdmg + 12) : sdmg;
                    b_poise -= u_p_fire[i] ? 32 : 8;
                    b_flash = 6; shake = u_p_fire[i] ? 7 : 3;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(bx, by); vfx_t = 8;
                    if(u_p_fire[i]) { vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING); vfx_ring.set_position(bx, by); ring_t = 10; }
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, u_px[i].integer(), u_py[i].integer(), 2, 2))
                {
                    u_p_act[i] = false; u_projs[i].set_visible(false);
                }
            }

            bn::fixed fist_x = lx, fist_y = ly;
            bool arm_ext = (hero_id == 0) ? rubber_arm.update(lx, ly, dir, l_st, l_tm, tick, fist_x, fist_y) : false;
            if(arm_ext && (l_st == 1 || (l_st == 2 && (l_tm % 8 == 0))) && !l_hit)
            {
                int admg = (l_st == 1) ? 24 : 8;
                if(b_hp > 0 && abs_fx(fist_x - bx) < 34 && abs_fx(fist_y - by) < 32)
                {
                    l_hit = true;
                    b_hp -= (b_st == 4) ? (admg + 12) : admg;
                    b_poise -= 10; b_flash = 6; hitstop = 3; shake = 5;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 8;
                }
            }
            hero.set_position(lx, ly);
            hero.set_visible((l_inv == 0) || ((l_inv & 2) == 0));
            hero.set_z_order(-(ly.integer() + 14));
            hero_sh.set_position(lx, ly + 13); hero_sh.set_z_order(200);

            if(b_poise <= 0 && b_st < 4 && b_hp > 0)
            {
                b_st = 4; b_tm = 48; b_poise = b_max_poise; danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                set_banner("BOSS STAGGERED! 1.4x DMG!"); boss.set_scale(b_sc, b_sc);
            }

            if(b_hp <= 0)
            {
                b_pal.set_fade_intensity(0); danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false); proj.set_visible(false); proj2.set_visible(false); proj3.set_visible(false);
                for(int i = 0; i < 3; ++i) u_projs[i].set_visible(false);
                update_bar(b_hp_bar, 0, b_max, UI_HP_BOSS_BASE);
                if(beat == 3)
                {
                    set_banner("GOMU GOMU NO BATTLE AXE!!");
                    for(int k = 0; k < 44; ++k)
                    {
                        bn::core::update();
                        boss.set_position(bx + k * bn::fixed(2.5), by - k * bn::fixed(1.9));
                        set_tilt(boss, k * 18);
                    }
                }
                else
                {
                    set_banner(beat == 0 ? "CHEW DEFEATED BY USOPP!" : (beat == 1 ? "HATCHAN CUT DOWN BY ZORO!" : "KUROOBI KO'D BY SANJI!"));
                    wait_frames(64);
                }
                prog.ch6_arlong_beat = beat + 1;
                fade_out();
                return GameState::ARLONG_PARK_EXPLORE;
            }

            if(b_st == 0)
            {
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                bn::fixed spd = (beat == 3 && p2) ? bn::fixed(1.30) : bn::fixed(0.95);
                bn::fixed dmx = lx - bx, dmy = ly - by;
                bn::fixed sx = (dmx > 16) ? spd : ((dmx < -16) ? -spd : 0);
                if(beat == 0 && abs_fx(dmx) < 68) sx = -sx;
                bn::fixed sy = (dmy > 14) ? spd : ((dmy < -14) ? -spd : 0);
                if(map_box_walkable(COLL_SHELLS_ARENA, (bx + sx).integer(), (by + 10).integer(), 8, 5)) bx += sx;
                if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + sy + 10).integer(), 8, 5)) by += sy;
                b_left = (lx < bx);
                int wf = (abs_fx(dmy) > abs_fx(dmx)) ? ((dmy >= 0 ? 3 : 7) + ((tick / 10) & 1)) : (5 + ((tick / 10) & 1));
                if(beat == 0) boss.set_item(bn::sprite_items::chew_boss, wf);
                else if(beat == 1) boss.set_item(bn::sprite_items::hatchan_boss, wf);
                else if(beat == 2) boss.set_item(bn::sprite_items::kuroobi_boss, wf);
                else boss.set_item(bn::sprite_items::arlong_boss, wf);
                boss.set_horizontal_flip(b_left);
                if(--b_tm <= 0)
                {
                    b_st = 1; b_mv = (b_mv + 1) % 3; b_tm = (beat == 3 && p2) ? 18 : 25; b_hit = false;
                    if(beat == 0) set_banner(b_mv == 0 ? "3-WAY WATER GUN JET! [L]" : (b_mv == 1 ? "HIGH-PRESSURE WATER CANNON! [L]" : "CHUU RAPID SPIT! [L]"));
                    else if(beat == 1) set_banner(b_mv == 0 ? "ROKUTORYU 6-BLADE CYCLONE! [L]" : (b_mv == 1 ? "OCTOPUS SWORD CHARGE! [L]" : "6-SWORD SLAM SHOCKWAVE! [L]"));
                    else if(beat == 2) set_banner(b_mv == 0 ? "FISH-MAN KARATE SHOCKWAVE! [L]" : (b_mv == 1 ? "HYAKUMAIGAWARA DASH KICK! [L]" : "THOUSAND-TILE TRUE PUNCH! [L]"));
                    else set_banner(p2 ? "KIRIBACHI SAWBLADE CLEAVE! [L]" : (b_mv == 0 ? "SHARK-ON-DARTS TORPEDO! [L]" : "3-WAY SHARK TOOTH SPREAD! [L]"));
                }
            }
            else if(b_st == 1)
            {
                bool d_vis = (tick / 4) % 2 == 0;
                    int d_dir = b_left ? -1 : 1;
                    danger.set_visible(d_vis); danger.set_position(bx + d_dir * 24, by + 10);
                    danger2.set_visible(d_vis); danger2.set_position(bx + d_dir * 42, by + 10);
                    danger3.set_visible(d_vis); danger3.set_position(bx + d_dir * 60, by + 10);
                if(--b_tm <= 0)
                {
                    b_st = 2; b_tm = 20; shake = 5;
                    if(beat == 0 || (beat == 2 && b_mv == 0) || (beat == 3 && !p2 && b_mv >= 1))
                    {
                        int p_ico = (beat == 0) ? UI_WAVE_CREST : ((beat == 2) ? UI_PARRY_RING : UI_HIT_STAR);
                        proj_act = true; proj_reflected = false;
                        prx = bx + (b_left ? -14 : 14); pry = by;
                        prvx = b_left ? bn::fixed(-3.1) : bn::fixed(3.1);
                        prvy = (ly > by + 12) ? bn::fixed(0.65) : ((ly < by - 12) ? bn::fixed(-0.65) : 0);
                        proj.set_visible(true); proj.set_item(bn::sprite_items::ui_fx, p_ico);
                        if((beat == 0 && b_mv == 0) || (beat == 3 && !p2 && b_mv >= 1))
                        {
                            p2_act = true; p2x = prx; p2y = pry; p2vx = prvx; p2vy = prvy - bn::fixed(1.25);
                            proj2.set_visible(true); proj2.set_item(bn::sprite_items::ui_fx, p_ico);
                            p3_act = true; p3x = prx; p3y = pry; p3vx = prvx; p3vy = prvy + bn::fixed(1.25);
                            proj3.set_visible(true); proj3.set_item(bn::sprite_items::ui_fx, p_ico);
                        }
                    }
                }
            }
            else if(b_st == 2)
            {
                danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                bool atk_flip = b_left;
                int atk_row = (p2 || b_mv == 2) ? 15 : ((b_mv == 0) ? 9 : 12);
                int atk_f = boss_dir_atk_frame(atk_row, lx - bx, ly - by, atk_flip);
                if(beat == 0) boss.set_item(bn::sprite_items::chew_boss, atk_f);
                else if(beat == 1) boss.set_item(bn::sprite_items::hatchan_boss, atk_f);
                else if(beat == 2) boss.set_item(bn::sprite_items::kuroobi_boss, atk_f);
                else boss.set_item(bn::sprite_items::arlong_boss, atk_f);
                boss.set_horizontal_flip(atk_flip);

                if(beat == 3 || (beat == 1 && b_mv == 1) || (beat == 2 && b_mv == 1))
                {
                    bn::fixed step = b_left ? (beat == 3 && !p2 ? bn::fixed(-3.5) : bn::fixed(-2.5))
                                            : (beat == 3 && !p2 ? bn::fixed(3.5) : bn::fixed(2.5));
                    if(map_box_walkable(COLL_SHELLS_ARENA, (bx + step).integer(), (by + 10).integer(), 6, 4)) bx += step;
                }
                if(b_tm == 8 && (beat == 1 || beat == 3))
                {
                    vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                    vfx_ring.set_position(bx, by + 10); ring_t = 10; shake = 8;
                }
                if(!b_hit && l_inv == 0 && abs_fx(lx - bx) < 46 && abs_fx(ly - by) < 36)
                {
                    b_hit = true;
                    if(parry_w > 0)
                    {
                        b_poise -= 55; hitstop = 4; shake = 6;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 10;
                        dir = face_toward(lx, ly, bx, by); set_banner("PERFECT PARRY! +55 POISE!");
                    }
                    else { l_hp -= 17; l_inv = 30; shake = 7; }
                }
                if(--b_tm <= 0) { b_st = 3; b_tm = 24; }
            }
            else if(b_st == 3) { if(--b_tm <= 0) { b_st = 0; b_tm = (beat == 3 && p2) ? 18 : 28; } }
            else if(b_st == 4) { boss.set_x(bx + ((tick & 2) ? 1 : -1)); if(--b_tm <= 0) { b_st = 0; b_tm = 24; } }

            if(proj_act)
            {
                prx += prvx; pry += prvy; proj.set_position(prx, pry);
                if(!proj_reflected && abs_fx(prx - lx) < 20 && abs_fx(pry - ly) < 20)
                {
                    if(parry_w > 0)
                    {
                        proj_reflected = true; prvx = -prvx * bn::fixed(1.4); prvy = -prvy;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 10;
                        dir = face_toward(lx, ly, bx, by); set_banner("DEFLECTED BACK!!");
                    }
                    else { proj_act = false; proj.set_visible(false); if(l_inv == 0) { l_hp -= 15; l_inv = 28; shake = 7; } }
                }
                else if(proj_reflected && abs_fx(prx - bx) < 26 && abs_fx(pry - by) < 26)
                {
                    proj_act = false; proj.set_visible(false); b_hp -= 28; b_poise -= 55; b_flash = 8; shake = 8;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(bx, by); vfx_t = 10;
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, prx.integer(), pry.integer(), 2, 2))
                {
                    proj_act = false; proj.set_visible(false);
                }
            }
            auto upd_sub_proj = [&](bool& act, bn::fixed& sx, bn::fixed& sy, bn::fixed vx, bn::fixed vy, bn::sprite_ptr& sp) {
                if(!act) return;
                sx += vx; sy += vy; sp.set_position(sx, sy);
                if(abs_fx(sx - lx) < 18 && abs_fx(sy - ly) < 18)
                {
                    act = false; sp.set_visible(false);
                    if(parry_w > 0) { b_poise -= 22; vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 8; }
                    else if(l_inv == 0) { l_hp -= 12; l_inv = 26; shake = 5; }
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, sx.integer(), sy.integer(), 2, 2)) { act = false; sp.set_visible(false); }
            };
            upd_sub_proj(p2_act, p2x, p2y, p2vx, p2vy, proj2);
            upd_sub_proj(p3_act, p3x, p3y, p3vx, p3vy, proj3);

            if(b_st != 4) boss.set_position(bx, by);
            boss.set_z_order(-(by.integer() + 24));
            boss_sh.set_position(bx, by + 24); boss_sh.set_z_order(200);

            if(l_hp <= 0)
            {
                l_hp = 0; update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                set_banner("DEFEATED! A:Retry B:Village");
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) { fade_out(); return GameState::ARLONG_PARK_BOSS_ARC; }
                    if(bn::keypad::b_pressed()) { fade_out(); return GameState::ARLONG_PARK_EXPLORE; }
                }
            }

            update_camera_512(cam, cx, cy, (lx * 2 + bx) / 3, (ly * 2 + by) / 3 + 6);
            if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
        }
    }

    // =========================================================================
    // ACT 4F: FULL 1536x1536 ISOMETRIC 2.5D LOGUETOWN (EAST BLUE FINALE!)
    //   Beat 0: Weapon Shop (-176, -56) -> Playable Zoro vs. Tashigi
    //   Beat 1: Execution Scaffold (0, -64) -> Buggy's Alliance Ambush (Buggy + Alvida + Cabaji + Mohji)
    //   Beat 2: Marine Garrison (-256, -112) -> Main Boss: Luffy vs. Captain Smoker
    //   Beat 3: Harbor Escape -> EAST BLUE SAGA COMPLETE! Log Pose -> Reverse Mountain!
    // =========================================================================
    GameState run_loguetown_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = (prog.ch7_logue_beat == 0) ? bn::fixed(48) :
                       (prog.ch7_logue_beat == 1 ? bn::fixed(-144) :
                       (prog.ch7_logue_beat == 2 ? bn::fixed(-40) : bn::fixed(48)));
        bn::fixed ly = (prog.ch7_logue_beat == 0) ? bn::fixed(174) :
                       (prog.ch7_logue_beat == 1 ? bn::fixed(-48) :
                       (prog.ch7_logue_beat == 2 ? bn::fixed(-64) : bn::fixed(140)));
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_LOGUETOWN_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_LOGUETOWN_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_LOGUETOWN_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_LOGUETOWN_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_loguetown.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_loguetown_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0); ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr tashigi_npc = bn::sprite_items::tashigi_boss.create_sprite(-176, -56, 0);
        tashigi_npc.set_visible(prog.ch7_logue_beat == 0);
        bn::sprite_ptr buggy_npc = bn::sprite_items::buggy_boss.create_sprite(0, -64, 0);
        buggy_npc.set_visible(prog.ch7_logue_beat == 1);
        bn::sprite_ptr alvida_slim_npc = bn::sprite_items::alvida_slim.create_sprite(-28, -56, 0);
        alvida_slim_npc.set_visible(prog.ch7_logue_beat == 1);
        bn::sprite_ptr cabaji_npc = bn::sprite_items::cabaji_boss.create_sprite(28, -56, 0);
        cabaji_npc.set_visible(prog.ch7_logue_beat == 1);
        bn::sprite_ptr mohji_npc = bn::sprite_items::mohji_boss.create_sprite(0, -32, 0);
        mohji_npc.set_visible(prog.ch7_logue_beat == 1);
        bn::sprite_ptr smoker_npc = bn::sprite_items::smoker_boss.create_sprite(-256, -112, 0);
        smoker_npc.set_visible(prog.ch7_logue_beat == 2);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(124, 214, 3)
            : bn::sprite_items::boat_battle.create_sprite(124, 218, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[19] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh, &sanji, &sanji_sh,
            &tashigi_npc, &buggy_npc, &alvida_slim_npc, &cabaji_npc, &mohji_npc, &smoker_npc, &boat, &dust, &vfx
        };
        for(int i = 0; i < 19; ++i) { w_sprs[i]->set_camera(cam); w_sprs[i]->set_bg_priority(2); }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1); vfx.set_z_order(-250);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false); portrait.set_bg_priority(0); portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true); hud.clear(); text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud); text_gen.generate(tx, 64, l2, hud);
        };
        auto hide_hud = [&]() { hud.clear(); portrait.set_visible(false); ui_bg.set_visible(false); };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true) { bn::core::update(); if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break; }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[6] = {
            {    0,  -64, "EXECUTION SCAFFOLD:", "Where Gold Roger smiled!" },
            {    0, -144, "LOGUETOWN HALL:",     "Grand Plaza & Garden!"    },
            {  160,  -96, "LOGUE CATHEDRAL:",    "Terracotta-domed spire!"  },
            { -256, -112, "MARINE GARRISON:",    "Capt. Smoker's HQ!"       },
            { -176,  -56, "WEAPON SHOP:",        "Ipponmatsu's blade shop!" },
            {  128,   16, "LOGUETOWN MARKET:",   "Gateway to Grand Line!"   }
        };

        fade_in();

        if(prog.ch7_logue_beat == 0)
        {
            blocking_say("ZORO:", "I need new swords at the West Weapon Shop!", false);
            blocking_say("LUFFY:", "I'm gonna see the Execution Scaffold too!", true);
        }
        else if(prog.ch7_logue_beat == 1)
        {
            blocking_say("ZORO:", "Got Sandai Kitetsu & Yubashiri!", false);
            blocking_say("LUFFY:", "Now let's head to Gold Roger's Scaffold!", true);
        }
        else if(prog.ch7_logue_beat == 2)
        {
            blocking_say("LUFFY:", "Lightning saved me from Buggy!!", true);
            blocking_say("SANJI:", "Capt. Smoker is blocking the West Garrison!", false);
        }
        else if(prog.ch7_logue_beat == 3)
        {
            prog.ch7_logue_beat = 4;
            prog.loguetown_cleared = true;
            prog.log_pose_idx = 8; // Reverse Mountain (Grand Line!)
            SaveSlot sv;
            load_game_sram(sv);
            if(sv.loguetown_cleared == 0) sv.berries += 5000;
            sv.story_step = 8;
            sv.loguetown_cleared = 1;
            save_game_sram(sv);

            blocking_say("DRAGON:", "The world awaits our answer... Set sail!", false);
            blocking_say("LUFFY:", "RUN TO THE GOING MERRY! GRAND LINE!!", true);
        }

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22); vfx.set_visible(false); hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(214 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(218 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0) { --dust_t; dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG); if(dust_t == 0) dust.set_visible(false); }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_LOGUETOWN_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_LOGUETOWN_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_LOGUETOWN_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_LOGUETOWN_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_LOGUETOWN_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }
            tashigi_npc.set_z_order(-(tashigi_npc.y().integer() + 14));
            buggy_npc.set_z_order(-(buggy_npc.y().integer() + 14));
            alvida_slim_npc.set_z_order(-(alvida_slim_npc.y().integer() + 14));
            cabaji_npc.set_z_order(-(cabaji_npc.y().integer() + 14));
            mohji_npc.set_z_order(-(mohji_npc.y().integer() + 24));
            smoker_npc.set_z_order(-(smoker_npc.y().integer() + 14));

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            // STORY TRIGGER 1: Weapon Shop — Playable Zoro vs. Tashigi!
            if(prog.ch7_logue_beat == 0 && abs_fx(px + 176) < 62 && abs_fx(py + 56) < 58)
            {
                blocking_say("TASHIGI:", "You're Roronoa Zoro! Draw your blade!", false);
                blocking_say("ZORO:", "Why do you look just like Kuina?!", false);
                fade_out();
                return GameState::LOGUETOWN_BOSS_ARC;
            }
            // STORY TRIGGER 2: Execution Scaffold — Buggy's Alliance Ambush!
            if(prog.ch7_logue_beat == 1 && abs_fx(px) < 64 && abs_fx(py + 64) < 60)
            {
                blocking_say("BUGGY & ALVIDA:", "Straw Hat! Payback at the Scaffold!", false);
                blocking_say("LUFFY:", "Buggy?! And who's the lady with a mace?!", true);
                fade_out();
                return GameState::LOGUETOWN_BOSS_ARC;
            }
            // STORY TRIGGER 3: Marine Garrison — Main Boss: Luffy vs. Captain Smoker!
            if(prog.ch7_logue_beat == 2 && abs_fx(px + 256) < 66 && abs_fx(py + 112) < 62)
            {
                blocking_say("CAPT. SMOKER:", "No pirate leaves Loguetown alive!", false);
                blocking_say("LUFFY:", "I'm going to the Grand Line!!", true);
                fade_out();
                return GameState::LOGUETOWN_BOSS_ARC;
            }

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed())) { dialog_open = false; dialog_cooldown = 14; hide_hud(); }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_LOGUETOWN_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_LOGUETOWN_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0; walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2) { dust.set_visible(true); dust.set_position(px - dx * 3, py + 12); dust_t = 9; }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly); zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            if(px >= 24 && py >= 152 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                if(prog.ch7_logue_beat == 4)
                {
                    blocking_say("LUFFY:", "TO THE GRAND LINE!! REVERSE MOUNTAIN!!", true);
                    fade_out();
                    bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
                    ui_vic.set_priority(0); ui_bg.set_visible(false); hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, -38, "EAST BLUE COMPLETE!", hud);
                    text_gen.set_left_alignment();
                    text_gen.generate(-44, -14, "ALL 5 STRAW HATS READY", hud);
                    text_gen.generate(-44, 4, "GOING MERRY AT FULL SAIL", hud);
                    text_gen.generate(-44, 20, "NEXT: REVERSE MOUNTAIN!", hud);
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 42, "Press [A] to Set Sail!", hud);
                    fade_in(); wait_frames(24);
                    while(true) { bn::core::update(); if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break; }
                }
                else { show_hud("BOARDING SHIP...", "Sailing toward Grand Line!", false); wait_frames(26); }
                set_sea_spawn_near_island(prog, 7, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 6; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 58 && abs_fx(py - landmarks[i].y) < 58)
                    {
                        set_portrait(portrait, (i == 0 || i == 3) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, (i == 0 || i == 3));
                        dialog_open = true; dialog_cooldown = 14; break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // CHAPTER 7 LOGUETOWN BOSS ARENA ARC:
    //   beat 0: Playable Zoro vs. Tashigi (Iaido Slashes & Thrusts!)
    //   beat 1: Luffy vs. Buggy's Alliance (Buggy + Cabaji + Alvida Returning Tag-Team!)
    //   beat 2: Main Boss — Luffy vs. Captain Smoker (White Out Smoke & Seastone Jitte!)
    // =========================================================================
    GameState run_loguetown_boss_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        int beat = prog.ch7_logue_beat;
        bool as_zoro = (beat == 0);

        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::fixed lx = -72, ly = -56;
        bn::fixed bx = 56, by = -56;
        bn::fixed b2x = 56, b2y = -24;
        bn::fixed cx = 0, cy = -56;
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_arena_logue.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_arena_logue_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr hero = as_zoro ? bn::sprite_items::npc_zoro.create_sprite(lx, ly, 6)
                                      : bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        bn::sprite_ptr hero_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        hero.set_camera(cam); hero.set_bg_priority(2);
        hero_sh.set_camera(cam); hero_sh.set_bg_priority(2);
        LuffyRubberArm rubber_arm(cam);

        // Beat 1 Wave 0 = Mohji & Richie + Cabaji | Beat 1 Wave 1 = Buggy + Slim Alvida!
        int wave = 0;
        bn::sprite_ptr boss = (beat == 0) ? bn::sprite_items::tashigi_boss.create_sprite(bx, by, 1) :
                              ((beat == 1) ? bn::sprite_items::mohji_boss.create_sprite(bx, by, 1)
                                           : bn::sprite_items::smoker_boss.create_sprite(bx, by, 1));
        boss.set_camera(cam); boss.set_bg_priority(2); boss.set_horizontal_flip(true);
        bn::fixed b_sc = bn::fixed(1.0);
        boss.set_scale(b_sc, b_sc);
        bn::sprite_ptr boss_sh = bn::sprite_items::ui_fx.create_sprite(bx, by + 24, UI_GROUND_SHADOW);
        boss_sh.set_scale(bn::fixed(1.75), bn::fixed(1.25));
        boss_sh.set_camera(cam); boss_sh.set_bg_priority(2);
        bn::sprite_palette_ptr b_pal = boss.palette();
        b_pal.set_fade_intensity(0);

        bn::sprite_ptr boss2 = bn::sprite_items::cabaji_boss.create_sprite(b2x, b2y, 1);
        boss2.set_camera(cam); boss2.set_bg_priority(2); boss2.set_horizontal_flip(true);
        bn::fixed b2_sc = bn::fixed(1.0);
        boss2.set_scale(b2_sc, b2_sc);
        boss2.set_visible(beat == 1);
        bn::sprite_ptr boss2_sh = bn::sprite_items::ui_fx.create_sprite(b2x, b2y + 13, UI_GROUND_SHADOW);
        boss2_sh.set_camera(cam); boss2_sh.set_bg_priority(2);
        boss2_sh.set_visible(beat == 1);

        // Zoro AI Partner joins Luffy in the Loguetown 2v2 Double Battles!
        bn::fixed ax = -72, ay = -24;
        int a_cd = 40, a_atk = 0;
        bn::sprite_ptr ally_zoro = bn::sprite_items::npc_zoro.create_sprite(ax, ay, 6);
        ally_zoro.set_camera(cam); ally_zoro.set_bg_priority(2); ally_zoro.set_visible(beat == 1);
        bn::sprite_ptr ally_sh = bn::sprite_items::ui_fx.create_sprite(ax, ay + 13, UI_GROUND_SHADOW);
        ally_sh.set_camera(cam); ally_sh.set_bg_priority(2); ally_sh.set_visible(beat == 1);

        bn::sprite_ptr proj = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        proj.set_camera(cam); proj.set_bg_priority(2); proj.set_visible(false);
        bn::sprite_ptr proj2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DUST_LG);
        proj2.set_camera(cam); proj2.set_bg_priority(2); proj2.set_visible(false);
        bn::sprite_ptr proj3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DUST_LG);
        proj3.set_camera(cam); proj3.set_bg_priority(2); proj3.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
        vfx.set_camera(cam); vfx.set_bg_priority(1); vfx.set_z_order(-250); vfx.set_visible(false);
        bn::sprite_ptr vfx_ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
        vfx_ring.set_camera(cam); vfx_ring.set_bg_priority(1); vfx_ring.set_z_order(-245); vfx_ring.set_visible(false);
        bn::sprite_ptr danger = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger.set_camera(cam); danger.set_bg_priority(2); danger.set_z_order(180); danger.set_visible(false);
        bn::sprite_ptr danger2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger2.set_camera(cam); danger2.set_bg_priority(2); danger2.set_z_order(180); danger2.set_visible(false);
        bn::sprite_ptr danger3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
        danger3.set_camera(cam); danger3.set_bg_priority(2); danger3.set_z_order(180); danger3.set_visible(false);
        bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-16, -52, UI_MEAT);
        meat.set_camera(cam); meat.set_bg_priority(2); meat.set_visible(false);

        bn::vector<bn::sprite_ptr, 5> l_hp_bar;
        for(int i = 0; i < 5; ++i)
        {
            bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
            s.set_bg_priority(0); s.set_z_order(-420); l_hp_bar.push_back(s);
        }
        bn::vector<bn::sprite_ptr, 7> b_hp_bar;
        bn::vector<bn::sprite_ptr, 7> b_poise_bar;
        for(int i = 0; i < 7; ++i)
        {
            bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
            h.set_bg_priority(0); h.set_z_order(-420); b_hp_bar.push_back(h);
            bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -59, UI_POISE_BASE + 4);
            p.set_bg_priority(0); p.set_z_order(-420); b_poise_bar.push_back(p);
        }

        bn::vector<bn::sprite_ptr, 64> hud;
        auto set_banner = [&](const char* msg) { hud.clear(); text_gen.set_center_alignment(); text_gen.generate(0, 68, msg, hud); };

        fade_in();
        set_banner(
            beat == 0 ? "=== ZORO VS. TASHIGI ===" :
            (beat == 1 ? "=== WAVE 1: MOHJI & CABAJI ===" : "=== BOSS: CAPTAIN SMOKER ===")
        );
        wait_frames(46);
        set_banner(as_zoro ? "ZORO: B:Slash A:Tatsumaki R:Heavy L:Parry" : (beat == 1 ? "LUFFY+ZORO: B:Pistol A:Gatling R:Whip L:Parry" : "B:Pistol A:Gatling R:Whip L:Parry"));

        Facing dir = Facing::RIGHT;
        int l_hp = 120, l_max = 120, walk_t = 0, walk_s = 0;
        int l_st = 0, l_tm = 0, l_cd = 0, l_inv = 0, parry_w = 0;
        bool l_hit = false, meat_act = false;

        int b_hp = (beat == 0) ? 420 : (beat == 1 ? 280 : 640);
        int b2_hp = (beat == 1) ? 260 : 0;
        int b_total_max = b_hp + b2_hp;
        int b_poise = 210, b_max_poise = 210;
        int b_st = 0, b_tm = 30, b_mv = 0, b_flash = 0;
        int b2_cd = 48, b2_atk = 0;
        bool b_hit = false, p2 = false, b_left = true;
        bool proj_act = false, proj_reflected = false;
        bn::fixed prx = 0, pry = 0, prvx = 0, prvy = 0;
        bool p2_act = false, p3_act = false;
        bn::fixed p2x = 0, p2y = 0, p2vx = 0, p2vy = 0, p3x = 0, p3y = 0, p3vx = 0, p3vy = 0;
        int tick = 0, vfx_t = 0, ring_t = 0, shake = 0, hitstop = 0;

        while(true)
        {
            bn::core::update();
            if(hitstop > 0) { --hitstop; cam.set_position(cx + ((hitstop & 1) ? 3 : -3), cy); continue; }
            ++tick;
            animate_boss_arena_palette(bg_pal, tick);
            if(l_inv > 0) --l_inv;
            if(l_cd > 0) --l_cd;
            if(parry_w > 0) --parry_w;
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(ring_t > 0) { --ring_t; if(ring_t == 0) vfx_ring.set_visible(false); else { bn::fixed sc = bn::fixed(0.6) + bn::fixed(10 - ring_t) * bn::fixed(0.12); vfx_ring.set_scale(sc, sc); } }
            if(b_flash > 0) { --b_flash; b_pal.set_fade(bn::colors::white, (b_flash > 0) ? bn::fixed(0.75) : bn::fixed(0)); }
            else b_pal.set_fade_intensity(0);

            int cur_b_hp = max_i(0, b_hp) + max_i(0, b2_hp);
            update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
            update_bar(b_hp_bar, cur_b_hp, b_total_max, UI_HP_BOSS_BASE);
            update_bar(b_poise_bar, b_poise, b_max_poise, UI_POISE_BASE);

            if(!meat_act && cur_b_hp <= b_total_max / 2 && cur_b_hp > 0)
            {
                meat_act = true; meat.set_visible(true); meat.set_position(-16, -52);
                if(beat == 2 && !p2) { p2 = true; set_banner("PHASE 2: SMOKER'S WHITE LAUNCHER!!"); }
            }
            if(meat_act)
            {
                meat.set_y(-52 + ((tick / 12) % 3));
                if(abs_fx(lx + 16) < 22 && abs_fx(ly + 52) < 22) { meat_act = false; meat.set_visible(false); l_hp = min_i(l_max, l_hp + 40); }
            }

            if(l_st == 0)
            {
                bn::fixed dx = 0, dy = 0;
                if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
                else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
                if(bn::keypad::up_held()) { dy = bn::fixed(-1.6); dir = Facing::UP; }
                else if(bn::keypad::down_held()) { dy = bn::fixed(1.6); dir = Facing::DOWN; }

                if(bn::keypad::l_pressed()) { parry_w = 14; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 11; l_inv = 13; } else { dir = face_toward(lx, ly, bx, by); } }
                if(l_st == 0 && l_cd == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 18; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 26; l_hit = false; }
                else if(l_st == 0 && l_cd == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 20; l_hit = false; }
                else if(l_st == 0)
                {
                    if(dx != 0 || dy != 0)
                    {
                        if(map_box_walkable(COLL_SHELLS_ARENA, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                        if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                        if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                        if(as_zoro) set_zoro_walk(hero, dir, walk_s, true); else set_luffy_walk(hero, dir, WALK_SEQ[walk_s]);
                    }
                    else
                    {
                        if(as_zoro) { if(parry_w > 0) { hero.set_item(bn::sprite_items::npc_zoro, 15); hero.set_horizontal_flip(dir != Facing::LEFT); } else set_zoro_walk(hero, dir, 0, false); } else if(parry_w > 0) { hero.set_item(bn::sprite_items::luffy_combat_side, 11); hero.set_horizontal_flip(dir == Facing::LEFT); } else set_luffy_walk(hero, dir, 0);
                        apply_breath(hero, tick, 0);
                    }
                }
            }
            else
            {
                --l_tm;
                if(as_zoro) { int zf = (l_st == 4) ? 6 : ((l_st == 1) ? ((l_tm > 9) ? 9 : 11) : ((l_st == 2) ? (((tick / 4) & 1) ? 12 : 13) : 14)); hero.set_item(bn::sprite_items::npc_zoro, zf); hero.set_horizontal_flip(dir == Facing::LEFT); }
                else set_luffy_ship_combat_pose(hero, dir, l_st, l_tm);

                if(l_st == 4 || (as_zoro && l_st == 2 && l_tm > 14))
                {
                    bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                    bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                }

                bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 13 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                if(active_hit)
                {
                    int dmg = (l_st == 1) ? 24 : ((l_st == 3) ? 20 : 8);
                    if(b_hp > 0 && abs_fx(lx - bx) < ((beat >= 1) ? 56 : 48) && abs_fx(ly - by) < ((beat >= 1) ? 46 : 38))
                    {
                        l_hit = true; b_hp -= (b_st == 4) ? (dmg + 12) : dmg; b_poise -= (l_st == 3) ? 16 : 9;
                        b_flash = 6; hitstop = 3; shake = 5;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(bx, by); vfx_t = 8;
                        if(b_hp <= 0 && beat == 1) { boss.set_visible(false); boss_sh.set_visible(false); }
                    }
                    if(beat == 1 && b2_hp > 0 && abs_fx(lx - b2x) < 48 && abs_fx(ly - b2y) < 38)
                    {
                        l_hit = true; b2_hp -= dmg; hitstop = 3; shake = 5;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(b2x, b2y); vfx_t = 8;
                        if(b2_hp <= 0) { boss2.set_visible(false); boss2_sh.set_visible(false); }
                    }
                }
                if(l_tm <= 0) { l_cd = (l_st == 2) ? 10 : 5; l_st = 0; }
            }

            bn::fixed fist_x = lx, fist_y = ly;
            bool arm_ext = (!as_zoro) ? rubber_arm.update(lx, ly, dir, l_st, l_tm, tick, fist_x, fist_y) : false;
            if(arm_ext && (l_st == 1 || (l_st == 2 && (l_tm % 8 == 0))) && !l_hit)
            {
                int admg = (l_st == 1) ? 24 : 8;
                if(b_hp > 0 && abs_fx(fist_x - bx) < 34 && abs_fx(fist_y - by) < 32)
                {
                    l_hit = true;
                    b_hp -= (b_st == 4) ? (admg + 12) : admg;
                    b_poise -= 10; b_flash = 6; hitstop = 3; shake = 5;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                    vfx.set_position(bx, by); vfx_t = 8;
                }
            }
            hero.set_position(lx, ly);
            hero.set_visible((l_inv == 0) || ((l_inv & 2) == 0));
            hero.set_z_order(-(ly.integer() + 14));
            hero_sh.set_position(lx, ly + 13); hero_sh.set_z_order(200);

            // Zoro AI Ally fights alongside Luffy in Loguetown 2v2 Double Battles!
            if(beat == 1 && (b_hp > 0 || b2_hp > 0))
            {
                bool tgt2 = (b2_hp > 0);
                bn::fixed tx = tgt2 ? b2x : bx;
                bn::fixed ty = tgt2 ? b2y : by;
                bn::fixed adx = tx - ax, ady = ty - ay;
                if(a_atk > 0)
                {
                    --a_atk;
                    ally_zoro.set_item(bn::sprite_items::npc_zoro, (a_atk > 7) ? 12 : 13);
                    ally_zoro.set_horizontal_flip(adx < 0);
                    if(a_atk == 6 && abs_fx(adx) < 44 && abs_fx(ady) < 36)
                    {
                        if(tgt2) { b2_hp -= 15; if(b2_hp <= 0) { boss2.set_visible(false); boss2_sh.set_visible(false); } }
                        else { b_hp -= 15; b_poise -= 8; if(b_hp <= 0) { boss.set_visible(false); boss_sh.set_visible(false); } }
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                        vfx.set_position(tx, ty); vfx_t = 6;
                    }
                }
                else
                {
                    bn::fixed sx = (adx > 22) ? bn::fixed(1.30) : ((adx < -22) ? bn::fixed(-1.30) : 0);
                    bn::fixed sy_a = (ady > 16) ? bn::fixed(1.10) : ((ady < -16) ? bn::fixed(-1.10) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (ax + sx).integer(), (ay + 10).integer(), 6, 4)) ax += sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, ax.integer(), (ay + sy_a + 10).integer(), 6, 4)) ay += sy_a;
                    Facing adir = (abs_fx(ady) > abs_fx(adx)) ? ((ady >= 0) ? Facing::DOWN : Facing::UP) : ((adx >= 0) ? Facing::RIGHT : Facing::LEFT);
                    set_zoro_walk(ally_zoro, adir, (tick / 8) & 3, (sx != 0 || sy_a != 0));
                    if(--a_cd <= 0 && abs_fx(adx) < 40 && abs_fx(ady) < 32) { a_cd = 48; a_atk = 14; }
                }
                ally_zoro.set_position(ax, ay); ally_zoro.set_z_order(-(ay.integer() + 14));
                ally_sh.set_position(ax, ay + 13); ally_sh.set_z_order(200);
            }

            if(b_hp > 0 && b_poise <= 0 && b_st < 4)
            {
                b_st = 4; b_tm = 48; b_poise = b_max_poise; danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                set_banner("BOSS STAGGERED! 1.4x DMG!"); boss.set_scale(b_sc, b_sc);
            }

            if(b_hp <= 0 && b2_hp <= 0)
            {
                // Beat 1 transitions seamlessly from Wave 0 (Mohji & Cabaji) -> Wave 1 (Buggy & Slim Alvida!)
                if(beat == 1 && wave == 0)
                {
                    wave = 1;
                    bx = 56; by = -56; b2x = 56; b2y = -24;
                    b_hp = 340; b2_hp = 300; b_total_max = 640; b_poise = b_max_poise;
                    b_st = 0; b_tm = 28; b2_cd = 42; b2_atk = 0; proj_act = false; proj.set_visible(false);
                    boss.set_item(bn::sprite_items::buggy_boss, 1); boss.set_visible(true); boss_sh.set_visible(true);
                    boss2.set_item(bn::sprite_items::alvida_slim, 1); boss2.set_visible(true); boss2_sh.set_visible(true);
                    b_pal = boss.palette(); b_pal.set_fade_intensity(0);
                    meat_act = false; meat.set_visible(false);
                    set_banner("=== WAVE 2: BUGGY & SLIM ALVIDA ===");
                    wait_frames(52);
                    continue;
                }

                b_pal.set_fade_intensity(0); danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false); proj.set_visible(false); proj2.set_visible(false); proj3.set_visible(false);
                update_bar(b_hp_bar, 0, b_total_max, UI_HP_BOSS_BASE);
                if(beat == 2)
                {
                    set_banner("A GREEN STORM GUST BREAKS THROUGH!!");
                    wait_frames(72);
                }
                else
                {
                    set_banner(beat == 0 ? "TASHIGI DISARMED! ZORO WINS!" : "LIGHTNING STRIKES BUGGY & ALVIDA!");
                    wait_frames(64);
                }
                prog.ch7_logue_beat = beat + 1;
                fade_out();
                return GameState::LOGUETOWN_EXPLORE;
            }

            if(b_hp > 0)
            {
                if(b_st == 0)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    bn::fixed spd = (beat == 2 && p2) ? bn::fixed(1.35) : bn::fixed(0.95);
                    bn::fixed dmx = lx - bx, dmy = ly - by;
                    bn::fixed sx = (dmx > 16) ? spd : ((dmx < -16) ? -spd : 0);
                    bn::fixed sy = (dmy > 14) ? spd : ((dmy < -14) ? -spd : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (bx + sx).integer(), (by + 10).integer(), 8, 5)) bx += sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, bx.integer(), (by + sy + 10).integer(), 8, 5)) by += sy;
                    b_left = (lx < bx);
                    int wf = (abs_fx(dmy) > abs_fx(dmx)) ? ((dmy >= 0 ? 3 : 7) + ((tick / 10) & 1)) : (5 + ((tick / 10) & 1));
                    if(beat == 0) boss.set_item(bn::sprite_items::tashigi_boss, wf);
                    else if(beat == 1)
                    {
                        if(wave == 0) boss.set_item(bn::sprite_items::mohji_boss, wf);
                        else boss.set_item(bn::sprite_items::buggy_boss, wf);
                    }
                    else boss.set_item(bn::sprite_items::smoker_boss, p2 ? 11 : wf);
                    boss.set_horizontal_flip(b_left);
                    if(--b_tm <= 0)
                    {
                        b_st = 1; b_mv = (b_mv + 1) % 3; b_tm = (beat == 2 && p2) ? 20 : 26; b_hit = false;
                        if(beat == 0) set_banner(b_mv == 0 ? "TASHIGI IAIDO SLASH! [L]" : "SHIGURE LUNGING THRUST! [L]");
                        else if(beat == 1 && wave == 0) set_banner(b_mv == 0 ? "RICHIE LION POUNCE! [L]" : "MOHJI & RICHIE CHARGE! [L]");
                        else if(beat == 1 && wave == 1) set_banner(b_mv == 0 ? "3-KNIFE BARA SPREAD! [L]" : (b_mv == 1 ? "BUGGY BALL CANNON! [L]" : "BARA BARA FESTIVAL AMBUSH! [L]"));
                        else set_banner(p2 ? "WHITE LAUNCHER SMOKE RUSH! [L]" : "WHITE OUT & JITTE SLAM! [L]");
                    }
                }
                else if(b_st == 1)
                {
                    if(b_tm > 8) { b_left = (lx < bx); boss.set_horizontal_flip(b_left); }
                    bool d_vis = (tick / 4) % 2 == 0;
                    int d_dir = b_left ? -1 : 1;
                    danger.set_visible(d_vis); danger.set_position(bx + d_dir * 24, by + 10);
                    danger2.set_visible(d_vis); danger2.set_position(bx + d_dir * 42, by + 10);
                    danger3.set_visible(d_vis); danger3.set_position(bx + d_dir * 60, by + 10);
                    if(--b_tm <= 0)
                    {
                        b_st = 2; b_tm = 20; shake = 5;
                        // Loguetown Buggy Move 2: Bara-Bara Split & Teleport behind Luffy!
                        if(beat == 1 && wave == 1 && b_mv == 2)
                        {
                            bn::fixed tx_b = lx + (b_left ? -38 : 38);
                            if(map_box_walkable(COLL_SHELLS_ARENA, tx_b.integer(), (ly + 10).integer(), 8, 5)) { bx = tx_b; by = ly; }
                            b_left = (lx < bx);
                            vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                            vfx_ring.set_position(bx, by); ring_t = 10; shake = 7;
                        }
                        if((beat == 1 && wave == 1 && b_mv <= 1) || (beat == 2 && b_mv == 0))
                        {
                            int p_ico = (beat == 2) ? UI_DUST_LG : ((b_mv == 1) ? UI_DANGER : UI_PARRY_SPARK);
                            bn::fixed p_spd = (beat == 1 && wave == 1 && b_mv == 1) ? bn::fixed(2.6) : bn::fixed(3.1);
                            proj_act = true; proj_reflected = false;
                            prx = bx + (b_left ? -14 : 14); pry = by;
                            prvx = b_left ? -p_spd : p_spd;
                            prvy = (ly > by + 12) ? bn::fixed(0.65) : ((ly < by - 12) ? bn::fixed(-0.65) : 0);
                            proj.set_visible(true); proj.set_item(bn::sprite_items::ui_fx, p_ico);
                            if(beat == 2 || (beat == 1 && wave == 1 && b_mv == 0))
                            {
                                p2_act = true; p2x = prx; p2y = pry; p2vx = prvx; p2vy = prvy - bn::fixed(1.25);
                                proj2.set_visible(true); proj2.set_item(bn::sprite_items::ui_fx, p_ico);
                                p3_act = true; p3x = prx; p3y = pry; p3vx = prvx; p3vy = prvy + bn::fixed(1.25);
                                proj3.set_visible(true); proj3.set_item(bn::sprite_items::ui_fx, p_ico);
                            }
                        }
                    }
                }
                else if(b_st == 2)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    bool atk_flip = b_left;
                    int atk_row = (p2 || b_mv == 2) ? 15 : ((b_mv == 0) ? 9 : 12);
                    int atk_f = boss_dir_atk_frame(atk_row, lx - bx, ly - by, atk_flip);
                    if(beat == 0) boss.set_item(bn::sprite_items::tashigi_boss, atk_f);
                    else if(beat == 1)
                    {
                        if(wave == 0) boss.set_item(bn::sprite_items::mohji_boss, atk_f);
                        else boss.set_item(bn::sprite_items::buggy_boss, atk_f);
                    }
                    else boss.set_item(bn::sprite_items::smoker_boss, atk_f);
                    boss.set_horizontal_flip(atk_flip);

                    if(beat == 0 || beat == 2 || (beat == 1 && wave == 0) || (beat == 1 && wave == 1 && b_mv == 2))
                    {
                        bn::fixed step = b_left ? (beat == 2 && p2 ? bn::fixed(-3.4) : bn::fixed(-2.5))
                                                : (beat == 2 && p2 ? bn::fixed(3.4) : bn::fixed(2.5));
                        if(map_box_walkable(COLL_SHELLS_ARENA, (bx + step).integer(), (by + 10).integer(), 6, 4)) bx += step;
                    }
                    if(b_tm == 8 && (beat == 2 || (beat == 1 && wave == 1 && b_mv == 2)))
                    {
                        vfx_ring.set_visible(true); vfx_ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING);
                        vfx_ring.set_position(bx, by + 10); ring_t = 10; shake = 8;
                    }
                    if(!b_hit && l_inv == 0 && abs_fx(lx - bx) < 46 && abs_fx(ly - by) < 36)
                    {
                        b_hit = true;
                        if(parry_w > 0)
                        {
                            b_poise -= 55; hitstop = 4; shake = 6;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 10;
                            dir = face_toward(lx, ly, bx, by); set_banner("PERFECT PARRY! +55 POISE!");
                        }
                        else { l_hp -= 17; l_inv = 30; shake = 7; }
                    }
                    if(--b_tm <= 0) { b_st = 3; b_tm = 24; }
                }
                else if(b_st == 3) { if(--b_tm <= 0) { b_st = 0; b_tm = (beat == 2 && p2) ? 18 : 28; } }
                else if(b_st == 4) { boss.set_x(bx + ((tick & 2) ? 1 : -1)); if(--b_tm <= 0) { b_st = 0; b_tm = 24; } }
                if(b_st != 4) boss.set_position(bx, by);
                boss.set_z_order(-(by.integer() + 24));
                boss_sh.set_position(bx, by + 24); boss_sh.set_z_order(200);
            }

            // Beat 1 Partner AI: Wave 0 = Cabaji, Wave 1 = Slim Alvida (Sube-Sube Glide & Iron Mace!)
            if(beat == 1 && b2_hp > 0)
            {
                bn::fixed d2x = lx - b2x, d2y = ly - b2y;
                bool b2_left = (d2x < 0);
                if(b2_atk > 0)
                {
                    --b2_atk;
                    bool b2_af = b2_left;
                    int b2_afrm = boss_dir_atk_frame((b2_atk > 10) ? 9 : 12, d2x, d2y, b2_af);
                    if(wave == 0) boss2.set_item(bn::sprite_items::cabaji_boss, b2_afrm);
                    else boss2.set_item(bn::sprite_items::alvida_slim, b2_afrm);
                    boss2.set_horizontal_flip(b2_af);
                    if(b2_atk == 8 && abs_fx(d2x) < 42 && abs_fx(d2y) < 34 && l_inv == 0 && parry_w == 0) { l_hp -= 15; l_inv = 28; shake = 6; }
                }
                else
                {
                    bn::fixed pspd = (wave == 1) ? bn::fixed(1.15) : bn::fixed(0.85);
                    bn::fixed sx = (d2x > 18) ? pspd : ((d2x < -18) ? -pspd : 0);
                    bn::fixed sy = (d2y > 14) ? bn::fixed(0.75) : ((d2y < -14) ? bn::fixed(-0.75) : 0);
                    if(map_box_walkable(COLL_SHELLS_ARENA, (b2x + sx).integer(), (b2y + 10).integer(), 8, 5)) b2x += sx;
                    if(map_box_walkable(COLL_SHELLS_ARENA, b2x.integer(), (b2y + sy + 10).integer(), 8, 5)) b2y += sy;
                    int wf2 = (abs_fx(d2y) > abs_fx(d2x)) ? ((d2y >= 0 ? 3 : 7) + ((tick / 11) & 1)) : (5 + ((tick / 11) & 1));
                    if(wave == 0) boss2.set_item(bn::sprite_items::cabaji_boss, wf2);
                    else boss2.set_item(bn::sprite_items::alvida_slim, wf2);
                    boss2.set_horizontal_flip(b2_left);
                    if(--b2_cd <= 0 && abs_fx(d2x) < 42 && abs_fx(d2y) < 34) { b2_cd = 56; b2_atk = 20; }
                }
                boss2.set_position(b2x, b2y); boss2.set_z_order(-(b2y.integer() + 14));
                boss2_sh.set_position(b2x, b2y + 13); boss2_sh.set_z_order(200);
            }

            if(proj_act)
            {
                prx += prvx; pry += prvy; proj.set_position(prx, pry);
                if(!proj_reflected && abs_fx(prx - lx) < 20 && abs_fx(pry - ly) < 20)
                {
                    if(parry_w > 0)
                    {
                        proj_reflected = true; prvx = -prvx * bn::fixed(1.4); prvy = -prvy;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 10;
                        dir = face_toward(lx, ly, bx, by); set_banner("DEFLECTED BACK!!");
                    }
                    else { proj_act = false; proj.set_visible(false); if(l_inv == 0) { l_hp -= 15; l_inv = 28; shake = 7; } }
                }
                else if(proj_reflected && b_hp > 0 && abs_fx(prx - bx) < 26 && abs_fx(pry - by) < 26)
                {
                    proj_act = false; proj.set_visible(false); b_hp -= 28; b_poise -= 55; b_flash = 8; shake = 8;
                    vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(bx, by); vfx_t = 10;
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, prx.integer(), pry.integer(), 2, 2))
                {
                    proj_act = false; proj.set_visible(false);
                }
            }
            auto upd_sub_proj = [&](bool& act, bn::fixed& sx, bn::fixed& sy, bn::fixed vx, bn::fixed vy, bn::sprite_ptr& sp) {
                if(!act) return;
                sx += vx; sy += vy; sp.set_position(sx, sy);
                if(abs_fx(sx - lx) < 18 && abs_fx(sy - ly) < 18)
                {
                    act = false; sp.set_visible(false);
                    if(parry_w > 0) { b_poise -= 22; vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(lx, ly); vfx_t = 8; }
                    else if(l_inv == 0) { l_hp -= 12; l_inv = 26; shake = 5; }
                }
                else if(!map_box_walkable(COLL_SHELLS_ARENA, sx.integer(), sy.integer(), 2, 2)) { act = false; sp.set_visible(false); }
            };
            upd_sub_proj(p2_act, p2x, p2y, p2vx, p2vy, proj2);
            upd_sub_proj(p3_act, p3x, p3y, p3vx, p3vy, proj3);

            if(l_hp <= 0)
            {
                l_hp = 0; update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                set_banner("DEFEATED! A:Retry B:Loguetown");
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) { fade_out(); return GameState::LOGUETOWN_BOSS_ARC; }
                    if(bn::keypad::b_pressed()) { fade_out(); return GameState::LOGUETOWN_EXPLORE; }
                }
            }

            bn::fixed fx = (b_hp > 0) ? ((lx * 2 + bx) / 3) : ((lx * 2 + b2x) / 3);
            bn::fixed fy = (b_hp > 0) ? ((ly * 2 + by) / 3 + 6) : ((ly * 2 + b2y) / 3 + 6);
            update_camera_512(cam, cx, cy, fx, fy);
            if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
        }
    }

    // =========================================================================
    // CHAPTER 1 STORY ARC: 3-ROOM ORTHOGONAL 2.5D SHIP DUNGEON + ALL 5 BANDITS + 2-PHASE ALVIDA!
    // =========================================================================
    void set_luffy_ship_combat_pose(bn::sprite_ptr& luffy, Facing dir, int l_st, int l_tm)
    {
        if(l_st == 1) // Gomu Gomu Pistol (uses luffy_combat_ud for UP/DOWN!)
        {
            int f = min_i(3, (18 - l_tm) / 5);
            if(dir == Facing::DOWN)      { luffy.set_item(bn::sprite_items::luffy_combat_ud, f); luffy.set_horizontal_flip(false); }
            else if(dir == Facing::UP)   { luffy.set_item(bn::sprite_items::luffy_combat_ud, 8 + f); luffy.set_horizontal_flip(false); }
            else                         { luffy.set_item(bn::sprite_items::luffy_combat_side, f); luffy.set_horizontal_flip(dir == Facing::LEFT); }
        }
        else if(l_st == 2) // Gomu Gomu Gatling (uses luffy_combat_ud for UP/DOWN!)
        {
            int f = ((26 - l_tm) / 4) & 3;
            if(dir == Facing::DOWN)      { luffy.set_item(bn::sprite_items::luffy_combat_ud, 4 + f); luffy.set_horizontal_flip(false); }
            else if(dir == Facing::UP)   { luffy.set_item(bn::sprite_items::luffy_combat_ud, 12 + f); luffy.set_horizontal_flip(false); }
            else                         { luffy.set_item(bn::sprite_items::luffy_combat_side, 4 + f); luffy.set_horizontal_flip(dir == Facing::LEFT); }
        }
        else if(l_st == 3) // 360 Whip
        {
            luffy.set_item(bn::sprite_items::luffy_combat_side, 8 + (((20 - l_tm) / 5) & 1));
            luffy.set_horizontal_flip(dir == Facing::LEFT);
        }
        else if(l_st == 4) // Stretch Dash
        {
            luffy.set_item(bn::sprite_items::luffy_combat_side, 10);
            luffy.set_horizontal_flip(dir == Facing::LEFT);
        }
    }

    int bandit_dir_base(bn::fixed dx, bn::fixed dy, bool& flip_x)
    {
        if(abs_fx(dy) > abs_fx(dx))
        {
            flip_x = false;
            return (dy >= 0) ? 0 : 4; // 0=Down, 4=Up
        }
        flip_x = (dx < 0);
        return 8; // 8=Side
    }

    void update_coby_follower(bn::sprite_ptr& coby, bn::sprite_ptr& coby_sh,
                              bn::fixed& cbx, bn::fixed& cby,
                              bn::fixed tx, bn::fixed ty, int min_dist, int tick)
    {
        bn::fixed dx = tx - cbx;
        bn::fixed dy = ty - cby;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);
        if(adx > min_dist || ady > min_dist)
        {
            bn::fixed spd = bn::fixed(1.35);
            if(adx > 4) cbx += (dx > 0) ? spd : -spd;
            if(ady > 4) cby += (dy > 0) ? spd : -spd;
            int step_f = (tick / 6) & 1;
            int frame = 0;
            bool flip = false;
            if(ady > adx) frame = (dy >= 0) ? (0 + step_f) : (2 + step_f);
            else { frame = 4 + step_f; flip = (dx > 0); }
            coby.set_item(bn::sprite_items::npc_coby, frame);
            coby.set_horizontal_flip(flip);
            coby.set_position(cbx, cby - step_f);
        }
        else
        {
            coby.set_item(bn::sprite_items::npc_coby, 0);
            coby.set_horizontal_flip(dx > 0);
            coby.set_position(cbx, cby);
        }
        coby.set_z_order(-(cby.integer() + 14));
        coby_sh.set_position(cbx, cby + 13);
        coby_sh.set_z_order(200);
    }



    [[maybe_unused]] void update_zoro_follower(bn::sprite_ptr& zoro, bn::sprite_ptr& zoro_sh,
                              bn::fixed& zx, bn::fixed& zy,
                              bn::fixed tx, bn::fixed ty, int min_dist, int tick)
    {
        bn::fixed dx = tx - zx;
        bn::fixed dy = ty - zy;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);
        if(adx > min_dist || ady > min_dist)
        {
            bn::fixed spd = bn::fixed(1.50);
            if(adx > 4) zx += (dx > 0) ? spd : -spd;
            if(ady > 4) zy += (dy > 0) ? spd : -spd;
            int step_f = (tick / 7) & 1;
            Facing fdir = (ady > adx) ? ((dy >= 0) ? Facing::DOWN : Facing::UP) : ((dx >= 0) ? Facing::RIGHT : Facing::LEFT);
            set_zoro_walk(zoro, fdir, step_f, true);
            zoro.set_position(zx, zy);
        }
        else
        {
            zoro.set_item(bn::sprite_items::npc_zoro, 0);
            zoro.set_horizontal_flip(false);
            zoro.set_position(zx, zy);
        }
        zoro.set_z_order(-(zy.integer() + 14));
        zoro_sh.set_position(zx, zy + 13);
        zoro_sh.set_z_order(200);
    }

    [[maybe_unused]] void update_luffy_follower(bn::sprite_ptr& luffy, bn::sprite_ptr& luffy_sh,
                               bn::fixed& lx, bn::fixed& ly,
                               bn::fixed tx, bn::fixed ty, int min_dist, int tick)
    {
        bn::fixed dx = tx - lx;
        bn::fixed dy = ty - ly;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);
        if(adx > min_dist || ady > min_dist)
        {
            bn::fixed spd = bn::fixed(1.50);
            if(adx > 4) lx += (dx > 0) ? spd : -spd;
            if(ady > 4) ly += (dy > 0) ? spd : -spd;
            int step_f = (tick / 7) & 3;
            Facing fdir = (ady > adx) ? ((dy >= 0) ? Facing::DOWN : Facing::UP) : ((dx >= 0) ? Facing::RIGHT : Facing::LEFT);
            set_luffy_walk(luffy, fdir, WALK_SEQ[step_f]);
            luffy.set_position(lx, ly);
        }
        else
        {
            set_luffy_walk(luffy, Facing::DOWN, 0);
            luffy.set_position(lx, ly);
        }
        luffy.set_z_order(-(ly.integer() + 14));
        luffy_sh.set_position(lx, ly + 13);
        luffy_sh.set_z_order(200);
    }


    [[maybe_unused]] void update_nami_follower(bn::sprite_ptr& nami, bn::sprite_ptr& nami_sh,
                              bn::fixed& nx, bn::fixed& ny,
                              bn::fixed tx, bn::fixed ty, int min_dist, int tick)
    {
        bn::fixed dx = tx - nx;
        bn::fixed dy = ty - ny;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);
        if(adx > min_dist || ady > min_dist)
        {
            bn::fixed spd = bn::fixed(1.50);
            if(adx > 4) nx += (dx > 0) ? spd : -spd;
            if(ady > 4) ny += (dy > 0) ? spd : -spd;
            int step_f = (tick / 7) & 1;
            Facing fdir = (ady > adx) ? ((dy >= 0) ? Facing::DOWN : Facing::UP) : ((dx >= 0) ? Facing::RIGHT : Facing::LEFT);
            set_nami_walk(nami, fdir, step_f, true);
            nami.set_position(nx, ny);
        }
        else
        {
            set_nami_walk(nami, Facing::DOWN, 0, false);
            nami.set_position(nx, ny);
        }
        nami.set_z_order(-(ny.integer() + 14));
        nami_sh.set_position(nx, ny + 13);
        nami_sh.set_z_order(200);
    }


    [[maybe_unused]] void update_sanji_follower(bn::sprite_ptr& sanji, bn::sprite_ptr& sanji_sh,
                               bn::fixed& sx, bn::fixed& sy,
                               bn::fixed tx, bn::fixed ty, int min_dist, int tick)
    {
        bn::fixed dx = tx - sx;
        bn::fixed dy = ty - sy;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);
        if(adx > min_dist || ady > min_dist)
        {
            bn::fixed spd = bn::fixed(1.50);
            if(adx > 4) sx += (dx > 0) ? spd : -spd;
            if(ady > 4) sy += (dy > 0) ? spd : -spd;
            int step_f = (tick / 7) & 1;
            Facing fdir = (ady > adx) ? ((dy >= 0) ? Facing::DOWN : Facing::UP) : ((dx >= 0) ? Facing::RIGHT : Facing::LEFT);
            set_sanji_walk(sanji, fdir, step_f, true);
            sanji.set_position(sx, sy);
        }
        else
        {
            set_sanji_walk(sanji, Facing::DOWN, 0, false);
            sanji.set_position(sx, sy);
        }
        sanji.set_z_order(-(sy.integer() + 14));
        sanji_sh.set_position(sx, sy + 13);
        sanji_sh.set_z_order(200);
    }


    [[maybe_unused]] void update_usopp_follower(bn::sprite_ptr& usopp, bn::sprite_ptr& usopp_sh,
                               bn::fixed& ux, bn::fixed& uy,
                               bn::fixed tx, bn::fixed ty, int min_dist, int tick)
    {
        bn::fixed dx = tx - ux;
        bn::fixed dy = ty - uy;
        bn::fixed adx = abs_fx(dx);
        bn::fixed ady = abs_fx(dy);
        if(adx > min_dist || ady > min_dist)
        {
            bn::fixed spd = bn::fixed(1.50);
            if(adx > 4) ux += (dx > 0) ? spd : -spd;
            if(ady > 4) uy += (dy > 0) ? spd : -spd;
            int step_f = (tick / 7) & 1;
            Facing fdir = (ady > adx) ? ((dy >= 0) ? Facing::DOWN : Facing::UP) : ((dx >= 0) ? Facing::RIGHT : Facing::LEFT);
            set_usopp_walk(usopp, fdir, step_f, true);
            usopp.set_position(ux, uy);
        }
        else
        {
            set_usopp_walk(usopp, Facing::DOWN, 0, false);
            usopp.set_position(ux, uy);
        }
        usopp.set_z_order(-(uy.integer() + 14));
        usopp_sh.set_position(ux, uy + 13);
        usopp_sh.set_z_order(200);
    }

    GameState run_alvida_ship_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        // ---------------------------------------------------------------------
        // BEAT 1: WHIRLPOOL CYCLONE AT SEA -> PROPER WOODEN BARREL FLOATS TO MISS LOVE DUCK!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
            sky.set_priority(3);
            bn::bg_palette_ptr sky_pal = sky.palette();
            bn::regular_bg_ptr sea = bn::regular_bg_items::bg_sailing_sea.create_bg(0, 0);
            sea.set_priority(2);
            bn::regular_bg_ptr ui_dialog = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_dialog.set_priority(0);

            bn::sprite_ptr boat = bn::sprite_items::boat_battle.create_sprite(-40, 22, 0);
            boat.set_bg_priority(2);
            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-42, 14, 8);
            luffy.set_bg_priority(2);
            bn::sprite_ptr barrel = bn::sprite_items::barrel_prop.create_sprite(-30, 24, 0);
            barrel.set_bg_priority(2);
            barrel.set_visible(false);
            bn::sprite_ptr cyclone = bn::sprite_items::ui_fx.create_sprite(54, 16, UI_SHOCK_RING);
            cyclone.set_bg_priority(2);
            cyclone.set_scale(bn::fixed(1.8), bn::fixed(1.8));
            bn::sprite_ptr ship = bn::sprite_items::alvida_ship.create_sprite(82, -8, 0);
            ship.set_bg_priority(2);
            ship.set_visible(false);

            bn::vector<bn::sprite_ptr, 64> hud;
            auto sea_say = [&](const char* l1, const char* l2) {
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(14);
                int t = 0;
                while(true)
                {
                    bn::core::update();
                    ++t;
                    if((t % 6) == 0) animate_sea_ocean_palette(sky_pal, t / 6);
                    cyclone.set_scale(bn::fixed(1.5) + ((t / 4) & 1) * bn::fixed(0.45), bn::fixed(1.8));
                    sea.set_x(sea.x() - bn::fixed(1.2));
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
            };

            fade_in();
            for(int i = 0; i < 42; ++i)
            {
                bn::core::update();
                if((i % 5) == 0) animate_sea_ocean_palette(sky_pal, i / 5);
                sea.set_x(bn::fixed((i & 1) ? 4 : -4) - bn::fixed(i));
                boat.set_position(-40 + (i / 4), 22 + ((i / 6) % 2));
                luffy.set_position(boat.x() - 2, boat.y() - 8);
                cyclone.set_position(54 - i / 2, 16);
                cyclone.set_scale(bn::fixed(1.4) + ((i / 3) & 1) * bn::fixed(0.5), bn::fixed(1.9));
            }
            sea_say("LUFFY:", "WHOA! A giant whirlpool?!");
            sea_say("LUFFY:", "My boat's sinking! Into the barrel!");

            // Swap dinghy + Luffy for the PROPER cel-shaded wooden barrel!
            luffy.set_visible(false);
            boat.set_visible(false);
            cyclone.set_visible(false);
            barrel.set_visible(true);
            ship.set_visible(true);
            for(int i = 0; i < 55; ++i)
            {
                bn::core::update();
                if((i % 6) == 0) animate_sea_ocean_palette(sky_pal, i / 6);
                barrel.set_position(-30 + i * bn::fixed(1.6), 24 + ((i / 10) % 2));
                ship.set_item(bn::sprite_items::alvida_ship, (i / 14) & 3);
            }
            sea_say("ALVIDA PIRATES:", "A giant barrel! Haul it below!");
            fade_out();
        }

        // ---------------------------------------------------------------------
        // BEAT 2: ROOM 1 — CARGO HOLD BASEMENT (ORTHOGONAL 2.5D INDOOR)
        //   Proper Wooden Barrel-Burst -> Cutlass & Club -> Coby Walks Up & Follows!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::fixed lx = -72, ly = 0;
            bn::fixed cx = 0, cy = 0;
            bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

            bn::regular_bg_ptr bg = bn::regular_bg_items::bg_alvida_hold.create_bg(0, 0);
            bg.set_camera(cam);
            bg.set_priority(3);
            bn::bg_palette_ptr bg_pal = bg.palette();

            bn::regular_bg_ptr ui_dialog = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_dialog.set_priority(0);
            ui_dialog.set_visible(false);

            bn::regular_bg_ptr ui_boss = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
            ui_boss.set_priority(0);
            ui_boss.set_visible(false);

            bn::sprite_ptr barrel = bn::sprite_items::barrel_prop.create_sprite(lx, ly, 0);
            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
            luffy.set_visible(false);
            bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
            bn::sprite_ptr pir_a = bn::sprite_items::alvida_pirate_a.create_sprite(-32, 0, 8);
            pir_a.set_horizontal_flip(true);
            bn::sprite_ptr pir_b = bn::sprite_items::alvida_pirate_b.create_sprite(56, 36, 8);
            pir_b.set_horizontal_flip(true);
            bn::fixed cbx = 96, cby = -48;
            bn::sprite_ptr coby = bn::sprite_items::npc_coby.create_sprite(cbx, cby, 0);
            coby.set_visible(false);
            bn::sprite_ptr coby_sh = bn::sprite_items::ui_fx.create_sprite(cbx, cby + 13, UI_GROUND_SHADOW);
            coby_sh.set_visible(false);
            bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
            vfx.set_visible(false);
            bn::sprite_ptr ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
            ring.set_visible(false);

            bn::sprite_ptr* hs[9] = {&barrel, &luffy, &luffy_sh, &pir_a, &pir_b, &coby, &coby_sh, &vfx, &ring};
            for(int i = 0; i < 9; ++i) { hs[i]->set_camera(cam); hs[i]->set_bg_priority(2); }
            vfx.set_bg_priority(1); vfx.set_z_order(-250);
            ring.set_bg_priority(1); ring.set_z_order(-240);

            bn::vector<bn::sprite_ptr, 5> l_hp_bar;
            for(int i = 0; i < 5; ++i)
            {
                bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
                s.set_bg_priority(0); s.set_z_order(-420); s.set_visible(false);
                l_hp_bar.push_back(s);
            }
            bn::vector<bn::sprite_ptr, 7> g_hp_bar;
            for(int i = 0; i < 7; ++i)
            {
                bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
                h.set_bg_priority(0); h.set_z_order(-420); h.set_visible(false);
                g_hp_bar.push_back(h);
            }

            auto set_hold_hud = [&](bool vis) {
                ui_boss.set_visible(vis);
                for(int i = 0; i < 5; ++i) l_hp_bar[i].set_visible(vis);
                for(int i = 0; i < 7; ++i) g_hp_bar[i].set_visible(vis);
            };

            bn::vector<bn::sprite_ptr, 64> hud;
            auto hold_dialog = [&](const char* l1, const char* l2) {
                set_hold_hud(false);
                ui_dialog.set_visible(true);
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(12);
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
                hud.clear();
                ui_dialog.set_visible(false);
            };

            fade_in();
            hold_dialog("PIRATE GOONS:", "Heavy barrel! Must be fine booze!");

            // PROPER WOODEN BARREL-BURST OPENING!
            for(int k = 0; k < 24; ++k)
            {
                bn::core::update();
                barrel.set_x(lx + ((k & 2) ? 2 : -2));
            }
            barrel.set_item(bn::sprite_items::barrel_prop, 1); // Splintering staves frame!
            luffy.set_visible(true);
            luffy.set_item(bn::sprite_items::luffy_combat_side, 2);
            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(lx + 12, ly);
            ring.set_visible(true); ring.set_position(lx, ly);
            for(int k = 0; k < 16; ++k)
            {
                bn::core::update();
                if(k == 8) barrel.set_visible(false);
                ring.set_scale(bn::fixed(0.6) + bn::fixed(k) * bn::fixed(0.1), bn::fixed(0.6) + bn::fixed(k) * bn::fixed(0.1));
                pir_a.set_position(-32 + k * 4, -k);
                cam.set_position(cx + ((k & 1) ? 3 : -3), cy);
            }
            vfx.set_visible(false); ring.set_visible(false);
            cam.set_position(cx, cy);
            luffy.set_item(bn::sprite_items::luffy_walk, 8);

            hold_dialog("LUFFY:", "BWAHAHA! What a great nap!");
            hold_dialog("CUTLASS & CLUB:", "A kid?! Get him before Alvida sees!");

            set_hold_hud(true);
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, "CARGO HOLD: CUTLASS & CLUB!", hud);

            bn::fixed pax = 32, pay = -16, pbx = 56, pby = 36;
            int pa_hp = 80, pb_hp = 100, pa_cd = 28, pb_cd = 48;
            int pa_atk = 0, pb_atk = 0;
            int pa_dir = 8, pb_dir = 8;
            bool pa_flip = true, pb_flip = true;
            int l_hp = 120, l_max = 120, l_st = 0, l_tm = 0, l_inv = 0, parry_w = 0;
            bool l_hit = false, cleared = false;
            Facing dir = Facing::RIGHT;
            int walk_t = 0, walk_s = 0, tick = 0, vfx_t = 0, shake = 0;

            while(true)
            {
                bn::core::update();
                ++tick;
                animate_mana_island_palette(bg_pal, tick);
                if(l_inv > 0) --l_inv;
                if(parry_w > 0) --parry_w;
                if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);

                update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
                update_bar(g_hp_bar, max_i(0, pa_hp) + max_i(0, pb_hp), 180, UI_HP_BOSS_BASE);

                if(l_st == 0)
                {
                    bn::fixed dx = 0, dy = 0;
                    if(bn::keypad::left_held()) { dx = bn::fixed(-1.7); dir = Facing::LEFT; }
                    else if(bn::keypad::right_held()) { dx = bn::fixed(1.7); dir = Facing::RIGHT; }
                    if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
                    else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

                    if(cleared && bn::keypad::a_pressed() && abs_fx(lx - cbx) < 38 && abs_fx(ly - cby) < 38)
                    {
                        hold_dialog("COBY:", "The Galley crew has the Deck Key!");
                        hold_dialog("COBY:", "I'm right behind you! Up NE stairs!");
                        hud.clear();
                        text_gen.set_center_alignment();
                        text_gen.generate(0, 68, "WALK UP NE STAIRS TO GALLEY!", hud);
                        continue;
                    }

                    if(!cleared && bn::keypad::l_pressed()) { parry_w = 12; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 10; l_inv = 12; } }
                    if(!cleared && l_st == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 18; l_hit = false; }
                    else if(!cleared && l_st == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 26; l_hit = false; }
                    else if(!cleared && l_st == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 20; l_hit = false; }
                    else if(l_st == 0)
                    {
                        if(dx != 0 || dy != 0)
                        {
                            if(map_box_walkable(COLL_ALVIDA_HOLD, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                            if(map_box_walkable(COLL_ALVIDA_HOLD, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                            if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                            set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                        }
                        else if(parry_w > 0) { luffy.set_item(bn::sprite_items::luffy_combat_side, 11); luffy.set_horizontal_flip(dir == Facing::LEFT); } else { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                    }
                }
                else
                {
                    --l_tm;
                    set_luffy_ship_combat_pose(luffy, dir, l_st, l_tm);
                    if(l_st == 4)
                    {
                        bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                        bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                        if(map_box_walkable(COLL_ALVIDA_HOLD, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                        if(map_box_walkable(COLL_ALVIDA_HOLD, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                    }

                    bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 12 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                    if(active_hit)
                    {
                        int dmg = (l_st == 1) ? 20 : ((l_st == 3) ? 16 : 7);
                        if(pa_hp > 0 && abs_fx(lx - pax) < 42 && abs_fx(ly - pay) < 34)
                        {
                            l_hit = true; pa_hp -= dmg; shake = 4;
                            vfx.set_visible(true); vfx.set_position(pax, pay); vfx_t = 7;
                            if(pa_hp <= 0) pir_a.set_visible(false);
                        }
                        if(pb_hp > 0 && abs_fx(lx - pbx) < 42 && abs_fx(ly - pby) < 34)
                        {
                            l_hit = true; pb_hp -= dmg; shake = 4;
                            vfx.set_visible(true); vfx.set_position(pbx, pby); vfx_t = 7;
                            if(pb_hp <= 0) pir_b.set_visible(false);
                        }
                    }
                    if(l_tm <= 0) l_st = 0;
                }

                luffy.set_position(lx, ly); luffy.set_z_order(-(ly.integer() + 14));
                luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);

                if(cleared)
                {
                    update_coby_follower(coby, coby_sh, cbx, cby, lx, ly, 26, tick);
                }

                if(pa_hp > 0)
                {
                    if(pa_atk > 0)
                    {
                        --pa_atk;
                        pir_a.set_item(bn::sprite_items::alvida_pirate_a, pa_dir + ((pa_atk > 10) ? 2 : 3));
                        pir_a.set_horizontal_flip(pa_flip);
                        if(pa_atk == 8 && abs_fx(lx - pax) < 32 && abs_fx(ly - pay) < 28)
                        {
                            if(l_inv == 0 && parry_w == 0) { l_hp -= 10; l_inv = 26; shake = 5; }
                        }
                    }
                    else
                    {
                        bn::fixed ddx = lx - pax, ddy = ly - pay;
                        bn::fixed sx = (ddx > 16) ? bn::fixed(0.95) : ((ddx < -16) ? bn::fixed(-0.95) : 0);
                        bn::fixed sy = (ddy > 12) ? bn::fixed(0.80) : ((ddy < -12) ? bn::fixed(-0.80) : 0);
                        if(map_box_walkable(COLL_ALVIDA_HOLD, (pax + sx).integer(), (pay + 10).integer(), 6, 4)) pax += sx;
                        if(map_box_walkable(COLL_ALVIDA_HOLD, pax.integer(), (pay + sy + 10).integer(), 6, 4)) pay += sy;
                        pa_dir = bandit_dir_base(ddx, ddy, pa_flip);
                        pir_a.set_item(bn::sprite_items::alvida_pirate_a, pa_dir + ((tick / 9) & 1));
                        pir_a.set_horizontal_flip(pa_flip);
                        if(--pa_cd <= 0 && abs_fx(ddx) < 30 && abs_fx(ddy) < 26) { pa_cd = 48; pa_atk = 20; }
                    }
                    pir_a.set_position(pax, pay); pir_a.set_z_order(-(pay.integer() + 14));
                }

                if(pb_hp > 0)
                {
                    if(pb_atk > 0)
                    {
                        --pb_atk;
                        pir_b.set_item(bn::sprite_items::alvida_pirate_b, pb_dir + ((pb_atk > 11) ? 2 : 3));
                        pir_b.set_horizontal_flip(pb_flip);
                        if(pb_atk == 9 && abs_fx(lx - pbx) < 34 && abs_fx(ly - pby) < 28)
                        {
                            if(l_inv == 0 && parry_w == 0) { l_hp -= 15; l_inv = 28; shake = 6; }
                        }
                    }
                    else
                    {
                        bn::fixed ddx = lx - pbx, ddy = ly - pby;
                        bn::fixed sx = (ddx > 18) ? bn::fixed(0.65) : ((ddx < -18) ? bn::fixed(-0.65) : 0);
                        bn::fixed sy = (ddy > 14) ? bn::fixed(0.55) : ((ddy < -14) ? bn::fixed(-0.55) : 0);
                        if(map_box_walkable(COLL_ALVIDA_HOLD, (pbx + sx).integer(), (pby + 10).integer(), 6, 4)) pbx += sx;
                        if(map_box_walkable(COLL_ALVIDA_HOLD, pbx.integer(), (pby + sy + 10).integer(), 6, 4)) pby += sy;
                        pb_dir = bandit_dir_base(ddx, ddy, pb_flip);
                        pir_b.set_item(bn::sprite_items::alvida_pirate_b, pb_dir + ((tick / 12) & 1));
                        pir_b.set_horizontal_flip(pb_flip);
                        if(--pb_cd <= 0 && abs_fx(ddx) < 32 && abs_fx(ddy) < 28) { pb_cd = 60; pb_atk = 22; }
                    }
                    pir_b.set_position(pbx, pby); pir_b.set_z_order(-(pby.integer() + 14));
                }

                if(l_hp <= 0) { hold_dialog("DEFEATED!", "Press A to retry Cargo Hold!"); fade_out(); return GameState::ALVIDA_SHIP_ARC; }

                if(!cleared && pa_hp <= 0 && pb_hp <= 0)
                {
                    cleared = true;
                    l_st = 0; vfx.set_visible(false);
                    set_hold_hud(false);
                    hud.clear();
                    set_luffy_walk(luffy, Facing::RIGHT, 0);
                    cbx = 96; cby = -48;
                    coby.set_visible(true); coby_sh.set_visible(true);
                    for(int step = 0; step < 120; ++step)
                    {
                        bn::core::update();
                        ++tick;
                        update_coby_follower(coby, coby_sh, cbx, cby, lx, ly, 24, tick);
                        update_camera_512(cam, cx, cy, lx, ly);
                        if(abs_fx(cbx - lx) <= 26 && abs_fx(cby - ly) <= 26) break;
                    }
                    hold_dialog("COBY:", "Y-You beat them?! I'm Coby!");
                    hold_dialog("COBY:", "The upper deck hatch is locked!");
                    hold_dialog("COBY:", "The Galley crew has the Deck Key!");
                    hold_dialog("LUFFY:", "Come on Coby! Up the NE stairs!");
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 68, "WALK UP NE STAIRS TO GALLEY!", hud);
                }

                if(cleared && lx >= 84 && ly <= -40)
                {
                    fade_out();
                    break;
                }

                update_camera_512(cam, cx, cy, lx, ly);
                if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
            }
        }

        // ---------------------------------------------------------------------
        // BEAT 3: ROOM 2 — CREW QUARTERS & GALLEY (ORTHOGONAL 2.5D INDOOR)
        //   Pistol + Spear + Axe -> Coby Companion -> Physical Deck Key Drop!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::fixed lx = -144, ly = 96;
            bn::fixed cbx = -164, cby = 104;
            bn::fixed cx = -60, cy = 40;
            bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

            bn::regular_bg_ptr bg = bn::regular_bg_items::bg_alvida_galley.create_bg(0, 0);
            bg.set_camera(cam);
            bg.set_priority(3);
            bn::bg_palette_ptr bg_pal = bg.palette();

            bn::regular_bg_ptr ui_dialog = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_dialog.set_priority(0);
            ui_dialog.set_visible(false);

            bn::regular_bg_ptr ui_boss = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
            ui_boss.set_priority(0);
            ui_boss.set_visible(false);

            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
            bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
            bn::sprite_ptr coby = bn::sprite_items::npc_coby.create_sprite(cbx, cby, 4);
            bn::sprite_ptr coby_sh = bn::sprite_items::ui_fx.create_sprite(cbx, cby + 13, UI_GROUND_SHADOW);
            bn::sprite_ptr pir_c = bn::sprite_items::alvida_pirate_c.create_sprite(120, -24, 8);
            pir_c.set_horizontal_flip(true);
            bn::sprite_ptr pir_d = bn::sprite_items::alvida_pirate_d.create_sprite(16, 16, 8);
            pir_d.set_horizontal_flip(true);
            bn::sprite_ptr pir_e = bn::sprite_items::alvida_pirate_e.create_sprite(136, 40, 8);
            pir_e.set_horizontal_flip(true);

            bn::sprite_ptr bullet = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
            bullet.set_visible(false);
            bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(-56, -24, UI_MEAT);
            bn::sprite_ptr key_drop = bn::sprite_items::ui_fx.create_sprite(48, 16, UI_STAR_BADGE);
            key_drop.set_visible(false);
            bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
            vfx.set_visible(false);

            bn::sprite_ptr* gs[11] = {&luffy, &luffy_sh, &coby, &coby_sh, &pir_c, &pir_d, &pir_e, &bullet, &meat, &key_drop, &vfx};
            for(int i = 0; i < 11; ++i) { gs[i]->set_camera(cam); gs[i]->set_bg_priority(2); }
            vfx.set_bg_priority(1); vfx.set_z_order(-250);

            bn::vector<bn::sprite_ptr, 5> l_hp_bar;
            for(int i = 0; i < 5; ++i)
            {
                bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
                s.set_bg_priority(0); s.set_z_order(-420); s.set_visible(false);
                l_hp_bar.push_back(s);
            }
            bn::vector<bn::sprite_ptr, 7> g_hp_bar;
            for(int i = 0; i < 7; ++i)
            {
                bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
                h.set_bg_priority(0); h.set_z_order(-420); h.set_visible(false);
                g_hp_bar.push_back(h);
            }

            auto set_galley_hud = [&](bool vis) {
                ui_boss.set_visible(vis);
                for(int i = 0; i < 5; ++i) l_hp_bar[i].set_visible(vis);
                for(int i = 0; i < 7; ++i) g_hp_bar[i].set_visible(vis);
            };

            bn::vector<bn::sprite_ptr, 64> hud;
            auto galley_dialog = [&](const char* l1, const char* l2) {
                set_galley_hud(false);
                ui_dialog.set_visible(true);
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(12);
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
                hud.clear();
                ui_dialog.set_visible(false);
            };

            fade_in();
            galley_dialog("ELITE CREW:", "Intruder! Guard the Deck Key!");
            galley_dialog("COBY:", "Luffy! Watch out for the pistol!");
            set_galley_hud(true);
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 68, "GALLEY: PISTOL, SPEAR & AXE!", hud);

            bn::fixed pcx = 120, pcy = -24, pdx = 16, pdy = 16, pex = 136, pey = 40;
            int pc_hp = 85, pd_hp = 95, pe_hp = 125;
            int pc_cd = 60, pd_cd = 38, pe_cd = 56;
            int pc_atk = 0, pd_atk = 0, pe_atk = 0;
            int pc_dir = 8, pd_dir = 8, pe_dir = 8;
            bool pc_flip = true, pd_flip = true, pe_flip = true;
            bool bul_act = false, meat_act = true, key_dropped = false, has_key = false, meat_hint = false;
            bn::fixed bx = 0, by = 0, bvx = 0, bvy = 0;
            int l_hp = 120, l_max = 120, l_st = 0, l_tm = 0, l_inv = 0, parry_w = 0;
            bool l_hit = false;
            Facing dir = Facing::RIGHT;
            int walk_t = 0, walk_s = 0, tick = 0, vfx_t = 0, shake = 0, hint_cd = 0;

            while(true)
            {
                bn::core::update();
                ++tick;
                animate_mana_island_palette(bg_pal, tick);
                if(l_inv > 0) --l_inv;
                if(parry_w > 0) --parry_w;
                if(hint_cd > 0) --hint_cd;
                if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);

                update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
                update_bar(g_hp_bar, max_i(0, pc_hp) + max_i(0, pd_hp) + max_i(0, pe_hp), 305, UI_HP_BOSS_BASE);

                if(meat_act && l_hp < 75 && !meat_hint)
                {
                    meat_hint = true;
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 68, "COBY: GRAB THE MEAT TO HEAL!", hud);
                }

                if(meat_act && abs_fx(lx + 56) < 20 && abs_fx(ly + 24) < 20)
                {
                    meat_act = false; meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 45);
                }

                if(l_st == 0)
                {
                    bn::fixed dx = 0, dy = 0;
                    if(bn::keypad::left_held()) { dx = bn::fixed(-1.7); dir = Facing::LEFT; }
                    else if(bn::keypad::right_held()) { dx = bn::fixed(1.7); dir = Facing::RIGHT; }
                    if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
                    else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

                    if(bn::keypad::l_pressed()) { parry_w = 14; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 10; l_inv = 12; } }
                    if(l_st == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 18; l_hit = false; }
                    else if(l_st == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 26; l_hit = false; }
                    else if(l_st == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 20; l_hit = false; }
                    else if(l_st == 0)
                    {
                        if(dx != 0 || dy != 0)
                        {
                            if(map_box_walkable(COLL_ALVIDA_GALLEY, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                            if(map_box_walkable(COLL_ALVIDA_GALLEY, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                            if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                            set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                        }
                        else if(parry_w > 0) { luffy.set_item(bn::sprite_items::luffy_combat_side, 11); luffy.set_horizontal_flip(dir == Facing::LEFT); } else { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                    }
                }
                else
                {
                    --l_tm;
                    set_luffy_ship_combat_pose(luffy, dir, l_st, l_tm);
                    if(l_st == 4)
                    {
                        bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                        bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                    }

                    bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 12 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                    if(active_hit)
                    {
                        int dmg = (l_st == 1) ? 20 : ((l_st == 3) ? 16 : 7);
                        if(pc_hp > 0 && abs_fx(lx - pcx) < 42 && abs_fx(ly - pcy) < 34)
                        {
                            l_hit = true; pc_hp -= dmg; shake = 4; vfx.set_visible(true); vfx.set_position(pcx, pcy); vfx_t = 7;
                            if(pc_hp <= 0) pir_c.set_visible(false);
                        }
                        if(pd_hp > 0 && abs_fx(lx - pdx) < 42 && abs_fx(ly - pdy) < 34)
                        {
                            l_hit = true; pd_hp -= dmg; shake = 4; vfx.set_visible(true); vfx.set_position(pdx, pdy); vfx_t = 7;
                            if(pd_hp <= 0) pir_d.set_visible(false);
                        }
                        if(pe_hp > 0 && abs_fx(lx - pex) < 42 && abs_fx(ly - pey) < 34)
                        {
                            l_hit = true; pe_hp -= dmg; shake = 4; vfx.set_visible(true); vfx.set_position(pex, pey); vfx_t = 7;
                            if(pe_hp <= 0) pir_e.set_visible(false);
                        }
                    }
                    if(l_tm <= 0) l_st = 0;
                }

                luffy.set_position(lx, ly); luffy.set_z_order(-(ly.integer() + 14));
                luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
                update_coby_follower(coby, coby_sh, cbx, cby, lx, ly, 36, tick);

                if(pc_hp > 0)
                {
                    if(pc_atk > 0)
                    {
                        --pc_atk;
                        pir_c.set_item(bn::sprite_items::alvida_pirate_c, pc_dir + ((pc_atk > 10) ? 2 : 3));
                        pir_c.set_horizontal_flip(pc_flip);
                        if(pc_atk == 10 && !bul_act)
                        {
                            bul_act = true; bx = pcx; by = pcy;
                            bvx = (lx >= pcx) ? bn::fixed(2.2) : bn::fixed(-2.2);
                            bvy = (ly > pcy + 16) ? bn::fixed(0.6) : ((ly < pcy - 16) ? bn::fixed(-0.6) : 0);
                            bullet.set_visible(true);
                        }
                    }
                    else
                    {
                        bn::fixed ddx = lx - pcx, ddy = ly - pcy;
                        bn::fixed sx = (abs_fx(ddx) < 64) ? ((ddx > 0) ? bn::fixed(-0.6) : bn::fixed(0.6)) : ((ddx > 110) ? bn::fixed(0.6) : ((ddx < -110) ? bn::fixed(-0.6) : 0));
                        bn::fixed sy = (ddy > 14) ? bn::fixed(0.6) : ((ddy < -14) ? bn::fixed(-0.6) : 0);
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, (pcx + sx).integer(), (pcy + 10).integer(), 6, 4)) pcx += sx;
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, pcx.integer(), (pcy + sy + 10).integer(), 6, 4)) pcy += sy;
                        pc_dir = bandit_dir_base(ddx, ddy, pc_flip);
                        pir_c.set_item(bn::sprite_items::alvida_pirate_c, pc_dir + ((tick / 11) & 1));
                        pir_c.set_horizontal_flip(pc_flip);
                        if(--pc_cd <= 0 && !bul_act) { pc_cd = 80; pc_atk = 20; }
                    }
                    pir_c.set_position(pcx, pcy); pir_c.set_z_order(-(pcy.integer() + 14));
                }
                if(bul_act)
                {
                    bx += bvx; by += bvy;
                    bullet.set_position(bx, by);
                    if(abs_fx(bx - lx) < 16 && abs_fx(by - ly) < 16)
                    {
                        bul_act = false; bullet.set_visible(false);
                        if(l_inv == 0 && parry_w == 0) { l_hp -= 12; l_inv = 26; shake = 5; }
                    }
                    else if(!map_box_walkable(COLL_ALVIDA_GALLEY, bx.integer(), by.integer(), 2, 2))
                    {
                        bul_act = false; bullet.set_visible(false);
                    }
                }

                if(pd_hp > 0)
                {
                    if(pd_atk > 0)
                    {
                        --pd_atk;
                        pir_d.set_item(bn::sprite_items::alvida_pirate_d, pd_dir + ((pd_atk > 10) ? 2 : 3));
                        pir_d.set_horizontal_flip(pd_flip);
                        if(pd_atk == 8 && abs_fx(lx - pdx) < 42 && abs_fx(ly - pdy) < 26)
                        {
                            if(l_inv == 0 && parry_w == 0) { l_hp -= 13; l_inv = 26; shake = 5; }
                        }
                    }
                    else
                    {
                        bn::fixed ddx = lx - pdx, ddy = ly - pdy;
                        bn::fixed sx = (ddx > 26) ? bn::fixed(0.85) : ((ddx < -26) ? bn::fixed(-0.85) : 0);
                        bn::fixed sy = (ddy > 10) ? bn::fixed(0.75) : ((ddy < -10) ? bn::fixed(-0.75) : 0);
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, (pdx + sx).integer(), (pdy + 10).integer(), 6, 4)) pdx += sx;
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, pdx.integer(), (pdy + sy + 10).integer(), 6, 4)) pdy += sy;
                        pd_dir = bandit_dir_base(ddx, ddy, pd_flip);
                        pir_d.set_item(bn::sprite_items::alvida_pirate_d, pd_dir + ((tick / 10) & 1));
                        pir_d.set_horizontal_flip(pd_flip);
                        if(--pd_cd <= 0 && abs_fx(ddx) < 40 && abs_fx(ddy) < 24) { pd_cd = 52; pd_atk = 20; }
                    }
                    pir_d.set_position(pdx, pdy); pir_d.set_z_order(-(pdy.integer() + 14));
                }

                if(pe_hp > 0)
                {
                    if(pe_atk > 0)
                    {
                        --pe_atk;
                        pir_e.set_item(bn::sprite_items::alvida_pirate_e, pe_dir + ((pe_atk > 12) ? 2 : 3));
                        pir_e.set_horizontal_flip(pe_flip);
                        if(pe_atk == 10 && abs_fx(lx - pex) < 34 && abs_fx(ly - pey) < 30)
                        {
                            if(l_inv == 0 && parry_w == 0) { l_hp -= 18; l_inv = 30; shake = 7; }
                        }
                    }
                    else
                    {
                        bn::fixed ddx = lx - pex, ddy = ly - pey;
                        bn::fixed sx = (ddx > 18) ? bn::fixed(0.60) : ((ddx < -18) ? bn::fixed(-0.60) : 0);
                        bn::fixed sy = (ddy > 12) ? bn::fixed(0.55) : ((ddy < -12) ? bn::fixed(-0.55) : 0);
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, (pex + sx).integer(), (pey + 10).integer(), 6, 4)) pex += sx;
                        if(map_box_walkable(COLL_ALVIDA_GALLEY, pex.integer(), (pey + sy + 10).integer(), 6, 4)) pey += sy;
                        pe_dir = bandit_dir_base(ddx, ddy, pe_flip);
                        pir_e.set_item(bn::sprite_items::alvida_pirate_e, pe_dir + ((tick / 13) & 1));
                        pir_e.set_horizontal_flip(pe_flip);
                        if(--pe_cd <= 0 && abs_fx(ddx) < 32 && abs_fx(ddy) < 28) { pe_cd = 66; pe_atk = 24; }
                    }
                    pir_e.set_position(pex, pey); pir_e.set_z_order(-(pey.integer() + 14));
                }

                if(l_hp <= 0) { galley_dialog("DEFEATED!", "Press A to retry Galley!"); fade_out(); return GameState::ALVIDA_SHIP_ARC; }

                if(!key_dropped && pc_hp <= 0 && pd_hp <= 0 && pe_hp <= 0)
                {
                    key_dropped = true; bul_act = false; bullet.set_visible(false);
                    key_drop.set_visible(true);
                    key_drop.set_position(48, 16);
                    set_galley_hud(false);
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 68, "GRAB THE GLOWING DECK KEY!", hud);
                }

                if(key_dropped && !has_key)
                {
                    key_drop.set_y(16 + ((tick / 10) % 3));
                    if(abs_fx(lx - 48) < 22 && abs_fx(ly - 16) < 22)
                    {
                        has_key = true;
                        key_drop.set_visible(false);
                        galley_dialog("GOT THE DECK KEY!", "All 5 Pirate Bandits defeated!");
                        galley_dialog("COBY:", "Alvida's up there... I'm scared!");
                        galley_dialog("LUFFY:", "Then quit whining and fight for it!");
                        galley_dialog("COBY:", "Y-You're right! I'll be a Marine!");
                        galley_dialog("LUFFY:", "Up the TOP-RIGHT stairs to Alvida!");
                        hud.clear();
                        text_gen.set_center_alignment();
                        text_gen.generate(0, 68, "GO TO TOP-RIGHT (NE) STAIRS!", hud);
                    }
                }

                if(has_key && hint_cd == 0 && lx <= -128 && ly >= 72)
                {
                    hint_cd = 90;
                    hud.clear();
                    text_gen.set_center_alignment();
                    text_gen.generate(0, 68, "USE TOP-RIGHT STAIRS FOR DECK!", hud);
                }

                if(has_key && lx >= 116 && ly <= -44)
                {
                    fade_out();
                    break;
                }

                update_camera_512(cam, cx, cy, lx, ly);
                if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
            }
        }

        // ---------------------------------------------------------------------
        // BEAT 4: ROOM 3 — OUTDOOR ISOMETRIC 2.5D UPPER SHIP DECK (PHASE 1!)
        //   Coby right near Alvida facing her -> Alvida HITS Coby with Mace ->
        //   Boss Intro Banner -> Cheering Crew -> Isometric 2.5D Phase 1 Fight!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::fixed lx = -36, ly = -20;
            bn::fixed cx = 16, cy = -20;
            bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

            bn::regular_bg_ptr bg = bn::regular_bg_items::bg_alvida_deck.create_bg(0, 0);
            bg.set_camera(cam);
            bg.set_priority(3);
            bn::bg_palette_ptr bg_pal = bg.palette();

            bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_alvida_deck_fg.create_bg(0, 0);
            bg_fg.set_camera(cam);
            bg_fg.set_priority(1);

            bn::regular_bg_ptr ui_dialog = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_dialog.set_priority(0);
            ui_dialog.set_visible(false);

            bn::regular_bg_ptr ui_boss = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
            ui_boss.set_priority(0);
            ui_boss.set_visible(false);

            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
            bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);

            // Coby positioned RIGHT NEAR Alvida, FACING RIGHT toward Alvida!
            bn::fixed cbx = 28, cby = -20;
            bn::sprite_ptr coby = bn::sprite_items::npc_coby.create_sprite(cbx, cby, 4);
            coby.set_horizontal_flip(true);
            bn::sprite_ptr coby_sh = bn::sprite_items::ui_fx.create_sprite(cbx, cby + 13, UI_GROUND_SHADOW);

            bn::fixed ax = 64, ay = -20;
            bn::sprite_ptr alvida = bn::sprite_items::alvida_boss.create_sprite(ax, ay, 3);
            alvida.set_horizontal_flip(true);
            bn::sprite_ptr alvida_sh = bn::sprite_items::ui_fx.create_sprite(ax, ay + 24, UI_GROUND_SHADOW);
            alvida_sh.set_scale(bn::fixed(1.6), bn::fixed(1.2));

            // Cheering Alvida Crewmates watching behind the northern railing!
            bn::sprite_ptr crew1 = bn::sprite_items::alvida_pirate_a.create_sprite(-36, -64, 0);
            bn::sprite_ptr crew2 = bn::sprite_items::alvida_pirate_c.create_sprite(24, -76, 0);

            bn::sprite_ptr meat = bn::sprite_items::ui_fx.create_sprite(48, 12, UI_MEAT);
            meat.set_visible(false);
            bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_HIT_STAR);
            vfx.set_visible(false);
            bn::sprite_ptr danger = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
            danger.set_visible(false);
            bn::sprite_ptr danger2 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
            danger2.set_camera(cam); danger2.set_bg_priority(2); danger2.set_z_order(180); danger2.set_visible(false);
            bn::sprite_ptr danger3 = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_DANGER);
            danger3.set_camera(cam); danger3.set_bg_priority(2); danger3.set_z_order(180); danger3.set_visible(false);

            bn::sprite_ptr* cam_sprs[11] = {&luffy, &luffy_sh, &coby, &coby_sh, &alvida, &alvida_sh, &crew1, &crew2, &meat, &vfx, &danger};
            for(int i = 0; i < 11; ++i) { cam_sprs[i]->set_camera(cam); cam_sprs[i]->set_bg_priority(2); }
            vfx.set_bg_priority(1); vfx.set_z_order(-250);
            danger.set_z_order(180);

            bn::vector<bn::sprite_ptr, 5> l_hp_bar;
            for(int i = 0; i < 5; ++i)
            {
                bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(-103 + i * 16, -67, UI_HP_LUFFY_BASE + 4);
                s.set_bg_priority(0); s.set_z_order(-420); s.set_visible(false);
                l_hp_bar.push_back(s);
            }
            bn::vector<bn::sprite_ptr, 7> a_hp_bar;
            bn::vector<bn::sprite_ptr, 7> a_poise_bar;
            for(int i = 0; i < 7; ++i)
            {
                bn::sprite_ptr h = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -68, UI_HP_BOSS_BASE + 4);
                h.set_bg_priority(0); h.set_z_order(-420); h.set_visible(false);
                a_hp_bar.push_back(h);
                bn::sprite_ptr p = bn::sprite_items::ui_fx.create_sprite(8 + i * 16, -59, UI_POISE_BASE + 4);
                p.set_bg_priority(0); p.set_z_order(-420); p.set_visible(false);
                a_poise_bar.push_back(p);
            }

            auto set_boss_hud_vis = [&](bool vis) {
                ui_boss.set_visible(vis);
                for(int i = 0; i < 5; ++i) l_hp_bar[i].set_visible(vis);
                for(int i = 0; i < 7; ++i) { a_hp_bar[i].set_visible(vis); a_poise_bar[i].set_visible(vis); }
            };

            bn::vector<bn::sprite_ptr, 64> hud;
            auto show_dialog = [&](const char* l1, const char* l2) {
                set_boss_hud_vis(false);
                ui_dialog.set_visible(true);
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(12);
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
                hud.clear();
                ui_dialog.set_visible(false);
            };
            auto set_combat_banner = [&](const char* msg) {
                hud.clear();
                text_gen.set_center_alignment();
                text_gen.generate(0, 68, msg, hud);
            };

            fade_in();
            // COBY FACES ALVIDA UP CLOSE -> ALVIDA HITS COBY WITH HER MACE!
            show_dialog("ALVIDA:", "Coby! Who is the fairest at sea?!");
            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_ALERT); vfx.set_position(cbx, cby - 24);
            for(int k = 0; k < 24; ++k)
            {
                bn::core::update();
                coby.set_position(cbx + ((k & 2) ? 1 : -1), cby);
            }
            vfx.set_visible(false);
            show_dialog("COBY:", "A-Alvida is an ugly old hag!!");
            show_dialog("ALVIDA:", "WHAT?! HOW DARE YOU!!");

            // Alvida winds up & SWINGS her iron mace, ACTUALLY HITTING Coby!
            alvida.set_item(bn::sprite_items::alvida_boss, 15);
            for(int k = 0; k < 6; ++k)
            {
                bn::core::update();
                ax -= bn::fixed(3.0);
                alvida.set_position(ax, ay); alvida_sh.set_position(ax, ay + 24);
            }
            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(cbx, cby);
            for(int k = 0; k < 18; ++k)
            {
                bn::core::update();
                cbx -= bn::fixed(2.6);
                cby -= bn::fixed(1.1);
                coby.set_position(cbx, cby); coby_sh.set_position(cbx, cby + 13);
                cam.set_position(cx + ((k & 1) ? 4 : -4), cy);
            }
            vfx.set_visible(false);
            cam.set_position(cx, cy);
            ax = 64; alvida.set_position(ax, ay); alvida_sh.set_position(ax, ay + 24);
            alvida.set_item(bn::sprite_items::alvida_boss, 3);

            // Luffy steps forward to stand between Coby and Alvida!
            for(int k = 0; k < 14; ++k)
            {
                bn::core::update();
                lx += bn::fixed(2.2);
                luffy.set_position(lx, ly); luffy_sh.set_position(lx, ly + 13);
                luffy.set_item(bn::sprite_items::luffy_walk, 8 + ((k / 4) & 3));
            }
            luffy.set_item(bn::sprite_items::luffy_walk, 8);
            show_dialog("LUFFY:", "Hey! Pick on someone your own size!");

            // 1-SECOND ANIME BOSS INTRO SPLASH BANNER!
            set_boss_hud_vis(true);
            set_combat_banner("=== BOSS: IRON MACE ALVIDA ===");
            wait_frames(50);
            set_combat_banner("PHASE 1: IRON MACE ALVIDA!");

            int l_hp = 120, l_max = 120, l_st = 0, l_tm = 0, l_inv = 0, parry_w = 0;
            bool l_hit = false, meat_act = false;
            Facing dir = Facing::RIGHT;
            int walk_t = 0, walk_s = 0, tick = 0, vfx_t = 0, shake = 0;
            int a_hp = 300, a_max = 300, a_poise = 100, a_max_poise = 100;
            int a_st = 0, a_tm = 36, a_mv = 0;
            bool a_hit = false, a_left = true;

            while(a_hp > 0)
            {
                bn::core::update();
                ++tick;
                animate_mana_island_palette(bg_pal, tick);
                if(l_inv > 0) --l_inv;
                if(parry_w > 0) --parry_w;
                if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);

                // Cheering pirate crewmates along northern railing
                crew1.set_item(bn::sprite_items::alvida_pirate_a, (tick / 16) & 1);
                crew1.set_y(-64 - ((tick / 12) & 1) * 2);
                crew2.set_item(bn::sprite_items::alvida_pirate_c, ((tick + 8) / 16) & 1);
                crew2.set_y(-76 - (((tick + 6) / 12) & 1) * 2);

                coby.set_item(bn::sprite_items::npc_coby, (tick / 16) & 1);
                coby.set_z_order(-(coby.y().integer() + 14));
                update_bar(l_hp_bar, l_hp, l_max, UI_HP_LUFFY_BASE);
                update_bar(a_hp_bar, a_hp, a_max, UI_HP_BOSS_BASE);
                update_bar(a_poise_bar, a_poise, a_max_poise, UI_POISE_BASE);

                if(!meat_act && a_hp <= 150)
                {
                    meat_act = true; meat.set_visible(true);
                    set_combat_banner("GRAB THE MEAT! PUSH HER TO PHASE 2!");
                }
                if(meat_act && abs_fx(lx - 48) < 22 && abs_fx(ly - 12) < 22)
                {
                    meat_act = false; meat.set_visible(false);
                    l_hp = min_i(l_max, l_hp + 45);
                }

                if(l_st == 0)
                {
                    bn::fixed dx = 0, dy = 0;
                    if(bn::keypad::left_held()) { dx = bn::fixed(-1.7); dir = Facing::LEFT; }
                    else if(bn::keypad::right_held()) { dx = bn::fixed(1.7); dir = Facing::RIGHT; }
                    if(bn::keypad::up_held()) { dy = bn::fixed(-1.5); dir = Facing::UP; }
                    else if(bn::keypad::down_held()) { dy = bn::fixed(1.5); dir = Facing::DOWN; }

                    if(bn::keypad::l_pressed()) { parry_w = 14; if(dx != 0 || dy != 0) { l_st = 4; l_tm = 10; l_inv = 12; } else { dir = face_toward(lx, ly, ax, ay); } }
                    if(l_st == 0 && bn::keypad::b_pressed()) { l_st = 1; l_tm = 18; l_hit = false; }
                    else if(l_st == 0 && bn::keypad::a_pressed()) { l_st = 2; l_tm = 26; l_hit = false; }
                    else if(l_st == 0 && bn::keypad::r_pressed()) { l_st = 3; l_tm = 20; l_hit = false; }
                    else if(l_st == 0)
                    {
                        if(dx != 0 || dy != 0)
                        {
                            if(map_box_walkable(COLL_ALVIDA_DECK, (lx + dx).integer(), (ly + 10).integer(), 6, 4)) lx += dx;
                            if(map_box_walkable(COLL_ALVIDA_DECK, lx.integer(), (ly + dy + 10).integer(), 6, 4)) ly += dy;
                            if(++walk_t >= TICKS_PER_WALK_FRAME) { walk_t = 0; walk_s = (walk_s + 1) & 3; }
                            set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                        }
                        else if(parry_w > 0) { luffy.set_item(bn::sprite_items::luffy_combat_side, 11); luffy.set_horizontal_flip(dir == Facing::LEFT); } else { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                    }
                }
                else
                {
                    --l_tm;
                    set_luffy_ship_combat_pose(luffy, dir, l_st, l_tm);
                    if(l_st == 4)
                    {
                        bn::fixed ddx = (dir == Facing::RIGHT) ? bn::fixed(2.8) : (dir == Facing::LEFT ? bn::fixed(-2.8) : 0);
                        bn::fixed ddy = (dir == Facing::DOWN) ? bn::fixed(2.4) : (dir == Facing::UP ? bn::fixed(-2.4) : 0);
                        if(map_box_walkable(COLL_ALVIDA_DECK, (lx + ddx).integer(), (ly + 10).integer(), 6, 4)) lx += ddx;
                        if(map_box_walkable(COLL_ALVIDA_DECK, lx.integer(), (ly + ddy + 10).integer(), 6, 4)) ly += ddy;
                    }

                    bool active_hit = ((l_st == 1 || l_st == 3) && !l_hit && l_tm <= 12 && l_tm >= 5) || (l_st == 2 && (l_tm % 8 == 0));
                    if(active_hit && abs_fx(lx - ax) < 50 && abs_fx(ly - ay) < 40)
                    {
                        l_hit = true;
                        int dmg = (l_st == 1) ? 22 : ((l_st == 3) ? 18 : 7);
                        a_hp -= (a_st == 4) ? (dmg + 10) : dmg;
                        a_poise -= (l_st == 3) ? 24 : 14;
                        shake = 5;
                        vfx.set_visible(true); vfx.set_position(ax, ay); vfx_t = 7;
                    }
                    if(l_tm <= 0) l_st = 0;
                }

                if(a_poise <= 0 && a_st < 4 && a_hp > 0)
                {
                    a_st = 4; a_tm = 48; a_poise = a_max_poise; alvida.set_item(bn::sprite_items::alvida_boss, 0);
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    set_combat_banner("ALVIDA STAGGERED! ATTACK!");
                }

                if(a_st == 0)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    bn::fixed spd = bn::fixed(0.90);
                    bn::fixed dmx = lx - ax, dmy = ly - ay;
                    bn::fixed sx = (dmx > 14) ? spd : ((dmx < -14) ? -spd : 0);
                    bn::fixed sy = (dmy > 12) ? spd : ((dmy < -12) ? -spd : 0);
                    if(map_box_walkable(COLL_ALVIDA_DECK, (ax + sx).integer(), (ay + 10).integer(), 8, 5)) ax += sx;
                    if(map_box_walkable(COLL_ALVIDA_DECK, ax.integer(), (ay + sy + 10).integer(), 8, 5)) ay += sy;
                    a_left = (lx < ax);
                    int walk_row = 1 + ((tick / 12) & 1);
                    alvida.set_item(bn::sprite_items::alvida_boss, walk_row * 4 + 3);
                    alvida.set_horizontal_flip(a_left);
                    if(--a_tm <= 0 && abs_fx(dmx) < 64 && abs_fx(dmy) < 46)
                    {
                        a_st = 1; a_mv = tick % 3; a_tm = 26; a_hit = false;
                        set_combat_banner(a_mv == 2 ? "360 MACE SPIN! PARRY [L]!" : (a_mv == 0 ? "IRON MACE SLAM! PARRY [L]!" : "SPIKED MACE CHARGE!"));
                    }
                }
                else if(a_st == 1)
                {
                    alvida.set_item(bn::sprite_items::alvida_boss, 3); alvida.set_horizontal_flip(a_left);
                    bool d_vis = (tick / 4) % 2 == 0;
                    int d_dir = a_left ? -1 : 1;
                    danger.set_visible(d_vis); danger.set_position(ax + d_dir * 24, ay + 10);
                    danger2.set_visible(d_vis); danger2.set_position(ax + d_dir * 42, ay + 10);
                    danger3.set_visible(d_vis); danger3.set_position(ax + d_dir * 60, ay + 10);
                    if(--a_tm <= 0) { a_st = 2; a_tm = 16; shake = 6; }
                }
                else if(a_st == 2)
                {
                    danger.set_visible(false); danger2.set_visible(false); danger3.set_visible(false);
                    alvida.set_item(bn::sprite_items::alvida_boss, 15);
                    alvida.set_horizontal_flip(a_mv == 2 ? ((a_tm / 4) % 2 == 0) : a_left);
                    if(a_mv == 1)
                    {
                        bn::fixed step = a_left ? bn::fixed(-2.4) : bn::fixed(2.4);
                        if(map_box_walkable(COLL_ALVIDA_DECK, (ax + step).integer(), (ay + 10).integer(), 8, 5)) ax += step;
                    }
                    if(!a_hit && l_inv == 0 && abs_fx(lx - ax) < (a_mv == 2 ? 52 : 44) && abs_fx(ly - ay) < 36)
                    {
                        a_hit = true;
                        if(parry_w > 0)
                        {
                            a_poise -= 50; shake = 7;
                            vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                            vfx.set_position(lx, ly); vfx_t = 10;
                            set_combat_banner("PERFECT PARRY! +50 POISE!");
                        }
                        else { l_hp -= (a_mv == 2 ? 22 : 18); l_inv = 30; shake = 8; }
                    }
                    if(--a_tm <= 0) { a_st = 3; a_tm = 26; }
                }
                else if(a_st == 3)
                {
                    alvida.set_item(bn::sprite_items::alvida_boss, 3); alvida.set_horizontal_flip(a_left);
                    if(--a_tm <= 0) { a_st = 0; a_tm = 24; }
                }
                else if(a_st == 4)
                {
                    alvida.set_item(bn::sprite_items::alvida_boss, 0);
                    alvida.set_x(ax + ((tick & 2) ? 1 : -1));
                    if(--a_tm <= 0) { a_st = 0; a_tm = 24; }
                }

                if(abs_fx(lx - ax) < 24 && abs_fx(ly - ay) < 18)
                {
                    bn::fixed push_x = (lx <= ax) ? bn::fixed(-1.6) : bn::fixed(1.6);
                    if(map_box_walkable(COLL_ALVIDA_DECK, (lx + push_x).integer(), (ly + 10).integer(), 6, 4)) lx += push_x;
                }
                luffy.set_position(lx, ly); luffy.set_z_order(-(ly.integer() + 14));
                luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
                if(a_st != 4) alvida.set_position(ax, ay);
                alvida.set_z_order(-(ay.integer() + 24));
                alvida_sh.set_position(ax, ay + 24); alvida_sh.set_z_order(200);

                if(l_hp <= 0)
                {
                    l_hp = 0; update_bar(l_hp_bar, 0, l_max, UI_HP_LUFFY_BASE);
                    show_dialog("DEFEATED!", "Press A to retry Miss Love Duck!");
                    fade_out();
                    return GameState::ALVIDA_SHIP_ARC;
                }
                update_camera_512(cam, cx, cy, lx, ly);
                if(shake > 0) { --shake; cam.set_position(cx + ((shake & 1) ? 3 : -3), cy); }
            }
            fade_out();
        }

        // ---------------------------------------------------------------------
        // BEAT 5: PHASE 2 — 2D SIDE-VIEW SHOWDOWN ON SOLID SHIP DECK (bg_alvida_deck_2d!)
        //   Standing solidly on wooden ship planks -> Coby cheers -> Crew scatters ->
        //   Anime Run-Back + Stretch-Arm-Backwards Gomu Gomu no Pistol!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
            sky.set_priority(3);
            bn::bg_palette_ptr sky_pal = sky.palette();
            bn::regular_bg_ptr sea = bn::regular_bg_items::bg_sailing_sea.create_bg(0, 0);
            sea.set_priority(2);
            bn::regular_bg_ptr deck_2d = bn::regular_bg_items::bg_alvida_deck_2d.create_bg(0, 0);
            deck_2d.set_priority(1);
            bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
            ui_bg.set_priority(0);

            // All characters on bg_priority(1) so they stand ON TOP of bg_alvida_deck_2d!
            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-52, 26, 8);
            luffy.set_bg_priority(1); luffy.set_z_order(-20);
            bn::sprite_ptr alvida = bn::sprite_items::alvida_boss.create_sprite(46, 16, 3);
            alvida.set_bg_priority(1); alvida.set_z_order(-15); alvida.set_horizontal_flip(true);
            bn::sprite_ptr coby = bn::sprite_items::npc_coby.create_sprite(-96, 28, 4);
            coby.set_bg_priority(1); coby.set_z_order(-10); coby.set_horizontal_flip(true);

            // 2 Crewmates watching on far-right deck (they panic & scatter when Alvida launches!)
            bn::sprite_ptr crew_r1 = bn::sprite_items::alvida_pirate_a.create_sprite(92, 11, 8);
            crew_r1.set_bg_priority(1); crew_r1.set_z_order(-8); crew_r1.set_horizontal_flip(true);
            bn::sprite_ptr crew_r2 = bn::sprite_items::alvida_pirate_c.create_sprite(108, 13, 8);
            crew_r2.set_bg_priority(1); crew_r2.set_z_order(-7); crew_r2.set_horizontal_flip(true);

            bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_ALERT);
            vfx.set_visible(false); vfx.set_bg_priority(1); vfx.set_z_order(-100);
            bn::sprite_ptr ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_RING);
            ring.set_visible(false); ring.set_bg_priority(1); ring.set_z_order(-95);

            bn::vector<bn::sprite_ptr, 6> arm_segs;
            for(int i = 0; i < 6; ++i)
            {
                bn::sprite_ptr s = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_ARM_H);
                s.set_visible(false); s.set_bg_priority(1); s.set_z_order(-40);
                arm_segs.push_back(s);
            }
            bn::sprite_ptr fist = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_FIST_H);
            fist.set_visible(false); fist.set_bg_priority(1); fist.set_z_order(-50);

            bn::vector<bn::sprite_ptr, 64> hud;
            auto p2_banner = [&](const char* top, const char* bot) {
                ui_bg.set_item(bn::regular_bg_items::bg_ui_bars);
                ui_bg.set_visible(true);
                hud.clear();
                text_gen.set_center_alignment();
                text_gen.generate(0, -68, top, hud);
                text_gen.generate(0, 68, bot, hud);
            };
            auto p2_dialog = [&](const char* l1, const char* l2) {
                ui_bg.set_item(bn::regular_bg_items::bg_ui_dialog);
                ui_bg.set_visible(true);
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(12);
                while(true)
                {
                    bn::core::update();
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
                hud.clear();
                ui_bg.set_visible(false);
            };

            fade_in();
            p2_dialog("ALVIDA:", "ARGH! I WON'T LOSE TO A BRAT!!");
            p2_dialog("LUFFY:", "Phase 2! Parry her 3 swings [L]!");

            int tick = 0, f_parries = 0, f_st = 0, f_tm = 42, f_guard = 0, coby_cheer = 0;
            p2_banner("PHASE 2 SHOWDOWN!", "PARRY 3 SWINGS: 0 / 3  [L]");

            while(true)
            {
                bn::core::update();
                ++tick;
                if((tick % 6) == 0) animate_sea_ocean_palette(sky_pal, tick / 6);
                sea.set_x(sea.x() - bn::fixed(0.5));

                if(coby_cheer > 0)
                {
                    --coby_cheer;
                    coby.set_y(28 - ((coby_cheer / 3) & 1) * 4);
                    coby.set_item(bn::sprite_items::npc_coby, 4 + ((coby_cheer / 4) & 1));
                }
                else
                {
                    coby.set_y(28);
                    coby.set_item(bn::sprite_items::npc_coby, 4);
                }

                if(f_guard > 0) { --f_guard; luffy.set_item(bn::sprite_items::luffy_combat_side, 11); }
                else if(f_st < 3) luffy.set_item(bn::sprite_items::luffy_walk, 8);
                if(bn::keypad::l_pressed() && f_st < 3) f_guard = 14;

                if(f_st == 0)
                {
                    alvida.set_position(46, 16);
                    alvida.set_item(bn::sprite_items::alvida_boss, 3);
                    vfx.set_visible(false);
                    if(--f_tm <= 0)
                    {
                        f_st = 1; f_tm = 30;
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_ALERT);
                        vfx.set_position(22, -20);
                        p2_banner("IRON MACE INCOMING!", "READY [L] PARRY!");
                    }
                }
                else if(f_st == 1)
                {
                    alvida.set_position(54, 16);
                    if(--f_tm <= 0) { f_st = 2; f_tm = 22; vfx.set_visible(false); }
                }
                else if(f_st == 2)
                {
                    alvida.set_item(bn::sprite_items::alvida_boss, 15);
                    alvida.set_x(alvida.x() - bn::fixed(3.6));
                    --f_tm;
                    if(f_guard > 0 && alvida.x() < 24)
                    {
                        ++f_parries;
                        coby_cheer = 24;
                        alvida.set_position(46, 16);
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                        vfx.set_position(-24, 24);
                        ring.set_visible(true); ring.set_position(-24, 24);
                        for(int k = 0; k < 10; ++k)
                        {
                            ring.set_scale(bn::fixed(0.7) + bn::fixed(k) * bn::fixed(0.1), bn::fixed(0.7) + bn::fixed(k) * bn::fixed(0.1));
                            bn::core::update();
                        }
                        ring.set_visible(false); vfx.set_visible(false);
                        if(f_parries >= 3)
                        {
                            f_st = 3;
                            p2_banner("ALVIDA STUNNED!", "PRESS [B] ANIME FINISHER!");
                        }
                        else
                        {
                            f_st = 0; f_tm = 40;
                            char bmsg[48];
                            int bp = append_str(bmsg, 0, "COBY: NICE! ");
                            bp = append_int(bmsg, bp, f_parries);
                            append_str(bmsg, bp, " / 3  [L]");
                            p2_banner("PERFECT PARRY!", bmsg);
                        }
                    }
                    else if(f_tm <= 0 || alvida.x() <= -24)
                    {
                        alvida.set_position(46, 16);
                        f_st = 0; f_tm = 45;
                        p2_banner("MISSED PARRY!", "Tap [L] right as she swings!");
                    }
                }
                else if(f_st == 3)
                {
                    alvida.set_item(bn::sprite_items::alvida_boss, 0);
                    alvida.set_x(46 + ((tick & 2) ? 1 : -1));
                    if(bn::keypad::b_pressed())
                    {
                        // ANIME FINISHER CUTSCENE ON DECK:
                        // 1. Luffy sprints back to the far left edge of the ship!
                        p2_banner("GOMU GOMU NO...", "COBY: WHOA, HIS ARM!!");
                        coby.set_position(-108, 28);
                        luffy.set_horizontal_flip(true);
                        for(int k = 0; k < 22; ++k)
                        {
                            bn::core::update();
                            luffy.set_position(-52 - k * bn::fixed(2.0), 26);
                            luffy.set_item(bn::sprite_items::luffy_walk, 8 + ((k / 4) & 3));
                        }
                        // 2. Luffy turns & strides forward slowly!
                        luffy.set_horizontal_flip(false);
                        for(int k = 0; k < 44; ++k)
                        {
                            bn::core::update();
                            luffy.set_position(-96 + k * bn::fixed(1.1), 26);
                            luffy.set_item(bn::sprite_items::luffy_walk, 8 + ((k / 8) & 3));
                        }
                        // 3. Luffy stretches his rubber arm FAR BACKWARDS!
                        bn::fixed lx_fin = luffy.x();
                        luffy.set_item(bn::sprite_items::luffy_combat_side, 1);
                        for(int step = 1; step <= 4; ++step)
                        {
                            for(int s = 0; s < step; ++s)
                            {
                                arm_segs[s].set_visible(true);
                                arm_segs[s].set_position(lx_fin - 14 - s * 14, 24);
                            }
                            fist.set_visible(true);
                            fist.set_horizontal_flip(true);
                            fist.set_position(lx_fin - 16 - step * 14, 24);
                            wait_frames(5);
                        }
                        wait_frames(14);
                        for(int s = 0; s < 6; ++s) arm_segs[s].set_visible(false);
                        fist.set_visible(false);

                        // 4. SNAP! GOMU GOMU NO PISTOL straight into Alvida!
                        p2_banner("GOMU GOMU NO...", "PISTOL!!");
                        luffy.set_item(bn::sprite_items::luffy_combat_side, 2);
                        fist.set_horizontal_flip(false);
                        for(int step = 1; step <= 6; ++step)
                        {
                            for(int s = 0; s < step; ++s)
                            {
                                arm_segs[s].set_visible(true);
                                arm_segs[s].set_position(lx_fin + 14 + s * 14, 24);
                            }
                            fist.set_visible(true);
                            fist.set_position(lx_fin + 18 + step * 14, 24);
                            wait_frames(2);
                        }
                        vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR); vfx.set_position(42, 18);
                        ring.set_visible(true); ring.set_item(bn::sprite_items::ui_fx, UI_SHOCK_RING); ring.set_position(42, 18);
                        bn::sprite_palette_ptr ap = alvida.palette();
                        ap.set_fade(bn::colors::white, bn::fixed(0.8));
                        for(int k = 0; k < 12; ++k)
                        {
                            ring.set_scale(bn::fixed(0.7) + bn::fixed(k) * bn::fixed(0.12), bn::fixed(0.7) + bn::fixed(k) * bn::fixed(0.12));
                            deck_2d.set_x((k & 1) ? 3 : -3);
                            bn::core::update();
                        }
                        deck_2d.set_x(0);
                        ap.set_fade_intensity(0);
                        ring.set_visible(false); vfx.set_visible(false);
                        for(int s = 0; s < 6; ++s) arm_segs[s].set_visible(false);
                        fist.set_visible(false);

                        // Alvida flies off into the horizon & her crew panics and scatters!
                        crew_r1.set_horizontal_flip(false);
                        crew_r2.set_horizontal_flip(false);
                        for(int k = 0; k < 38; ++k)
                        {
                            bn::core::update();
                            alvida.set_position(alvida.x() + bn::fixed(3.4), alvida.y() - bn::fixed(2.0));
                            crew_r1.set_x(crew_r1.x() + bn::fixed(2.2));
                            crew_r1.set_item(bn::sprite_items::alvida_pirate_a, 8 + ((k / 4) & 1));
                            crew_r2.set_x(crew_r2.x() + bn::fixed(2.5));
                            crew_r2.set_item(bn::sprite_items::alvida_pirate_c, 8 + ((k / 4) & 1));
                        }
                        alvida.set_visible(false);
                        crew_r1.set_visible(false);
                        crew_r2.set_visible(false);
                        coby.set_position(-84, 28);
                        break;
                    }
                }
            }

            // Dreams on Deck!
            p2_dialog("COBY:", "She went flying!! You're amazing!");
            p2_dialog("LUFFY:", "I'm gonna be King of the Pirates!");
            p2_dialog("COBY:", "I'll join the Marines at Shells Town!");
            p2_dialog("LUFFY:", "Hey pirates! Give Coby a boat!");
            p2_dialog("ALVIDA PIRATES:", "Y-YES SIR! Take our best dinghy!");
            fade_out();
        }

        // ---------------------------------------------------------------------
        // BEAT 6: DINGHY VOYAGE TO SHELLS TOWN — COBY HYPES PIRATE HUNTER ZORO!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
            sky.set_priority(3);
            bn::bg_palette_ptr sky_pal = sky.palette();
            bn::regular_bg_ptr sea = bn::regular_bg_items::bg_sailing_sea.create_bg(0, 0);
            sea.set_priority(2);
            bn::regular_bg_ptr ui_dialog = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_dialog.set_priority(0);

            bn::sprite_ptr boat = bn::sprite_items::boat_battle.create_sprite(-12, 22, 0);
            boat.set_bg_priority(2); boat.set_z_order(-15);
            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-20, 12, 8);
            luffy.set_bg_priority(2); luffy.set_z_order(-20);
            bn::sprite_ptr coby = bn::sprite_items::npc_coby.create_sprite(2, 14, 4);
            coby.set_bg_priority(2); coby.set_z_order(-19); coby.set_horizontal_flip(false);

            bn::vector<bn::sprite_ptr, 64> hud;
            auto boat_say = [&](const char* l1, const char* l2) {
                hud.clear();
                text_gen.set_left_alignment();
                text_gen.generate(-106, 50, l1, hud);
                text_gen.generate(-106, 64, l2, hud);
                wait_frames(14);
                int t = 0;
                while(true)
                {
                    bn::core::update();
                    ++t;
                    if((t % 6) == 0) animate_sea_ocean_palette(sky_pal, t / 6);
                    sea.set_x(sea.x() - bn::fixed(0.75));
                    int bob = (t / 14) & 1;
                    boat.set_item(bn::sprite_items::boat_battle, (t / 14) & 3);
                    boat.set_y(22 + bob);
                    luffy.set_y(12 + bob);
                    coby.set_y(14 + bob);
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break;
                }
            };

            fade_in();
            boat_say("COBY:", "Next stop is Shells Town Marine Base!");
            boat_say("COBY:", "They caught Pirate Hunter Roronoa Zoro!");
            boat_say("COBY:", "People say he's a bloodthirsty demon!");
            boat_say("LUFFY:", "A demon?! Sounds super strong!");
            boat_say("COBY:", "D-Don't tell me you want him on your crew?!");
            boat_say("LUFFY:", "If he's a good guy, I'll recruit him!");
            boat_say("LUFFY:", "Shishishi! Full speed to Shells Town!");
            fade_out();
        }

        // ---------------------------------------------------------------------
        // BEAT 7: ANIME "CHAPTER 1 CLEAR — ROMANCE DAWN" SPLASH CARD!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
            ui_vic.set_priority(0);
            bn::sprite_ptr port = bn::sprite_items::port_luffy.create_sprite(-74, -6, 0);
            port.set_bg_priority(0); port.set_z_order(-450);

            bn::vector<bn::sprite_ptr, 64> hud;
            text_gen.set_center_alignment();
            text_gen.generate(0, -38, "CHAPTER 1 CLEAR!", hud);
            text_gen.set_left_alignment();
            text_gen.generate(-44, -14, "ROMANCE DAWN", hud);
            text_gen.generate(-44, 4, "COBY JOINED BOAT!", hud);
            text_gen.generate(-44, 20, "NEXT: SHELLS TOWN", hud);
            text_gen.set_center_alignment();
            text_gen.generate(0, 42, "Press [A] to Set Sail!", hud);

            fade_in();
            wait_frames(20);
            while(true)
            {
                bn::core::update();
                if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break;
            }
            fade_out();
        }

        prog.alvida_cleared = true;
        prog.coby_rescued = true;
        prog.log_pose_idx = 2;
        SaveSlot sv;
        load_game_sram(sv);
        sv.story_step = 2;
        sv.alvida_cleared = 1;
        sv.coby_rescued = 1;
        sv.berries += 1000;
        save_game_sram(sv);

        set_sea_spawn_near_island(prog, 1, 165, 192);
        return GameState::EAST_BLUE_SAILING;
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
        bn::bg_palette_ptr bg_pal = bg.palette();

        // Priority 1 Walk-Behind Overhang Layer (watchtower roof, upper battlements, execution crossbar & hedges!)
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_shells_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_boss.create_bg(0, 0);
        ui_bg.set_priority(0);

        bool as_zoro = prog.playing_zoro;
        bn::sprite_ptr luffy = as_zoro ? bn::sprite_items::npc_zoro.create_sprite(lx, ly, 6)
                                       : bn::sprite_items::luffy_walk.create_sprite(lx, ly, 8);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr morgan = bn::sprite_items::morgan_boss.create_sprite(mx, my, 8);
        bn::sprite_ptr morgan_sh = bn::sprite_items::ui_fx.create_sprite(mx, my + 25, UI_GROUND_SHADOW);
        morgan_sh.set_scale(bn::fixed(1.85), bn::fixed(1.35)); // Full boss-scale grounded oval shadow!
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        dust.set_z_order(200);
        bn::sprite_ptr m_dust = bn::sprite_items::ui_fx.create_sprite(mx, my + 24, UI_DUST_LG);
        // Spectators watching from the Boss Arena perimeter (Zoro, Coby & 2 Marines!)
        bn::sprite_ptr spec_zoro = as_zoro ? bn::sprite_items::luffy_walk.create_sprite(-104, -104, 0)
                                           : bn::sprite_items::npc_zoro.create_sprite(-104, -104, 0);
        spec_zoro.set_camera(cam); spec_zoro.set_bg_priority(2); spec_zoro.set_z_order(90);
        bn::sprite_ptr spec_coby = bn::sprite_items::npc_coby.create_sprite(-80, -112, 0);
        spec_coby.set_camera(cam); spec_coby.set_bg_priority(2); spec_coby.set_z_order(90);
        bn::sprite_ptr spec_m1 = bn::sprite_items::marine_grunt.create_sprite(92, -106, 0);
        spec_m1.set_camera(cam); spec_m1.set_bg_priority(2); spec_m1.set_z_order(90);
        bn::sprite_ptr spec_m2 = bn::sprite_items::marine_grunt.create_sprite(114, -94, 0);
        spec_m2.set_camera(cam); spec_m2.set_bg_priority(2); spec_m2.set_z_order(90);
        int spec_cheer = 0;

        m_dust.set_visible(false);
        m_dust.set_z_order(200);
        morgan.set_horizontal_flip(true);

        bn::sprite_ptr* act_sprs[6] = {&luffy, &luffy_sh, &morgan, &morgan_sh, &dust, &m_dust};
        for(int i = 0; i < 6; ++i)
        {
            act_sprs[i]->set_camera(cam);
            act_sprs[i]->set_bg_priority(2);
        }
        AmbientMotes motes(2);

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
        bn::sprite_ptr vfx_ring = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_SHOCK_RING);
        vfx_ring.set_visible(false);
        vfx_ring.set_camera(cam);
        vfx_ring.set_bg_priority(1);
        vfx_ring.set_z_order(-245);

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
        set_banner(as_zoro ? "ZORO: B:Slash A:OniGiri R:Spin L:Parry" : "B:Pistol A:Gatling R:Whip L:Parry");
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
        int shake = 0, vfx_t = 0, ring_t = 0, m_dust_t = 0, l_flash = 0;
        bool l_flash_gold = false;
        int hitstop = 0, tick = 0, parry_count = 0, banner_hold = 0;
        auto spawn_shock_ring = [&](bn::fixed rx, bn::fixed ry, int frame) {
            vfx_ring.set_visible(true);
            vfx_ring.set_item(bn::sprite_items::ui_fx, frame);
            vfx_ring.set_position(rx, ry);
            vfx_ring.set_scale(bn::fixed(0.60), bn::fixed(0.60));
            ring_t = 10;
        };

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
            animate_boss_arena_palette(bg_pal, tick);
            if(spec_cheer > 0)
            {
                --spec_cheer;
                int hop = ((spec_cheer / 3) & 1) * 4;
                spec_zoro.set_y(-104 - hop);
                spec_coby.set_y(-112 - hop);
            }
            else
            {
                spec_zoro.set_y(-104);
                spec_coby.set_y(-112);
            }
            motes.update(tick);
            if(vfx_t > 0 && --vfx_t == 0) vfx.set_visible(false);
            if(ring_t > 0)
            {
                --ring_t;
                if(ring_t == 0) vfx_ring.set_visible(false);
                else
                {
                    bn::fixed rsc = bn::fixed(0.60) + bn::fixed(10 - ring_t) * bn::fixed(0.12);
                    vfx_ring.set_scale(rsc, rsc);
                }
            }
            if(l_inv > 0) --l_inv;
            if(l_cd > 0) --l_cd;
            if(parry_w > 0) --parry_w;
            if(l_flash > 0) --l_flash;
            if(banner_hold > 0) --banner_hold;
            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }
            if(m_dust_t > 0)
            {
                --m_dust_t;
                m_dust.set_item(bn::sprite_items::ui_fx, (m_dust_t > 5) ? UI_DUST_LG : UI_DUST_SM);
                if(m_dust_t == 0) m_dust.set_visible(false);
            }

            if(m_flash > 0)
            {
                --m_flash;
                m_pal.set_fade(bn::colors::white, (m_flash > 0) ? bn::fixed(0.75) : bn::fixed(0));
            }
            else if(p2 && m_st == 1)
            {
                m_pal.set_fade(bn::color(31, 10, 6), ((tick / 4) & 1) ? bn::fixed(0.28) : bn::fixed(0.10));
            }
            else
            {
                m_pal.set_fade_intensity(0);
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
                        if(as_zoro) set_zoro_walk(luffy, dir, walk_s, true); else set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                        luffy.set_scale(bn::fixed(1.03), (walk_s & 1) ? bn::fixed(0.95) : bn::fixed(1.04));
                    }
                    else
                    {
                        walk_t = 0; walk_s = 0;
                        if(as_zoro) set_zoro_walk(luffy, dir, 0, false); else set_luffy_walk(luffy, dir, 0);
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
                    if(as_zoro) { luffy.set_item(bn::sprite_items::npc_zoro, 9); luffy.set_horizontal_flip(dir == Facing::LEFT); }
                    else if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, f); luffy.set_horizontal_flip(false); }
                    else if(dir == Facing::UP) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 8 + f); luffy.set_horizontal_flip(false); }
                    else { luffy.set_item(bn::sprite_items::luffy_combat_side, f); luffy.set_horizontal_flip(dir == Facing::LEFT); }
                    luffy.set_scale((l_tm > 14) ? bn::fixed(0.92) : bn::fixed(1.10), (l_tm > 14) ? bn::fixed(1.08) : bn::fixed(0.94));

                    if(!as_zoro && l_tm <= 15 && l_tm >= 4)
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
                        fist.set_z_order(-(ly.integer() + 16));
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
                            spawn_shock_ring(mx, my, UI_SHOCK_RING);
                        }
                    }
                }
                else if(l_st == 2) // Rebalanced Gatling (6 dmg / 5 poise every 9f + 14f cooldown after!)
                {
                    hide_arm();
                    int f = ((34 - l_tm) / 4) % 4;
                    if(as_zoro) { luffy.set_item(bn::sprite_items::npc_zoro, 9); luffy.set_horizontal_flip(dir == Facing::LEFT); }
                    else if(dir == Facing::DOWN) { luffy.set_item(bn::sprite_items::luffy_combat_ud, 4 + f); luffy.set_horizontal_flip(false); }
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
                        vfx.set_visible(true);
                        vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
                        vfx.set_position(mx, my);
                        vfx_t = 8;
                        spawn_shock_ring(mx, my, UI_SHOCK_RING);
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
                hide_ground_fx(); hitstop = 5; shake = 8;
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(mx, my);
                vfx_t = 12;
                spawn_shock_ring(mx, my, UI_PARRY_RING);
                spec_cheer = 28; set_banner("MORGAN STAGGERED! 1.4x DMG!");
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
                    m_dust.set_visible(true);
                    m_dust.set_position(mx, my + 24);
                    m_dust_t = 12;
                    if(m_mv >= 2) spawn_shock_ring(mx + (m_lock_left ? -18 : 18), my + 16, UI_SHOCK_RING);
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
                            ground_fx[i].set_z_order(180);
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
                            ++parry_count; m_poise -= 55; hitstop = 5; shake = 7;
                            l_flash = 8; l_flash_gold = true;
                            vfx.set_visible(true);
                            vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                            vfx.set_position(lx, ly);
                            vfx_t = 12;
                            spawn_shock_ring(lx, ly, UI_PARRY_RING);
                            spec_cheer = 24; dir = face_toward(lx, ly, mx, my); set_banner("PERFECT PARRY! +55 POISE!");
                            banner_hold = 50;
                        }
                        else
                        {
                            int dmg = guard ? 7 : ((m_mv >= 2) ? 24 : 18);
                            l_hp -= dmg;
                            l_inv = 32; shake = 8;
                            l_flash = 6; l_flash_gold = false;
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

            {
                bn::sprite_palette_ptr lp = luffy.palette();
                if(l_flash > 0)
                {
                    lp.set_fade(l_flash_gold ? bn::color(31, 27, 10) : bn::color(31, 14, 14), bn::fixed(0.68));
                }
                else
                {
                    lp.set_fade_intensity(0);
                }
            }
            luffy.set_z_order(-(ly.integer() + 14));
            luffy_sh.set_position(lx, ly + 13);
            luffy_sh.set_z_order(200);
            morgan.set_z_order(-(my.integer() + 26));
            morgan_sh.set_position(mx, my + 25);
            morgan_sh.set_z_order(200);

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
        bn::bg_palette_ptr bg_pal = bg.palette();
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_shells_fg.create_bg(0, 0);
        bg_fg.set_priority(1);
        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
        ui_bg.set_priority(0);
        AmbientMotes motes(2);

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
        text_gen.generate(-44, 14, "ZORO JOINED! NEXT: ORANGE", hud);
        text_gen.set_center_alignment();
        text_gen.generate(0, 38, "A:Rematch  B:Return Town", hud);

        prog.morgan_cleared = true;
        prog.zoro_joined = true;
        prog.log_pose_idx = 3;
        SaveSlot sv;
        load_game_sram(sv);
        if(sv.morgan_cleared == 0) sv.berries += 2000;
        sv.story_step = 3;
        sv.morgan_cleared = 1;
        sv.zoro_joined = 1;
        save_game_sram(sv);
        fade_in();

        int tick = 0;
        while(true)
        {
            bn::core::update();
            ++tick;
            animate_boss_arena_palette(bg_pal, tick);
            motes.update(tick);
            star_l.set_y(-38 + ((tick / 14) % 2));
            star_r.set_y(-38 + ((tick / 14) % 2));

            if(bn::keypad::a_pressed() || bn::keypad::start_pressed())
            {
                fade_out();
                return GameState::SHELLS_TOWN_MORGAN;
            }
            if(bn::keypad::b_pressed())
            {
                if(prog.ch2_beat < 4) prog.ch2_beat = 4;
                fade_out();
                return GameState::SHELLS_TOWN_EXPLORE;
            }
        }
    }
}


    // =========================================================================
    // GRAND LINE ENTRY SET-PIECE:
    //   PART 1: Storm + Guiding Light + 5-Straw-Hat Barrel Launching Ceremony ("AYE!!")
    //   PART 2: Playable Reverse Mountain Uphill Canal Climb (dodge boulders + clouds!)
    //         -> Summit Peak Flash & Mid-Air Free-Fall Gag
    //         -> Downhill Chute & 5 Straw Hat Dreams Montage
    //         -> "ENTERING THE GRAND LINE / TO BE CONTINUED" Card -> Twin Cape!
    // =========================================================================
    GameState run_reverse_mountain_arc(bn::sprite_text_generator& text_gen, [[maybe_unused]] WorldProgress& prog)
    {
        // ---------------------------------------------------------------------
        // PART 1: THE STORM, GUIDING LIGHT & BARREL LAUNCHING CEREMONY!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
            sky.set_priority(3);
            bn::bg_palette_ptr sky_pal = sky.palette();
            sky_pal.set_fade(bn::color(3, 5, 11), bn::fixed(0.42)); // Dark stormy night-blue!

            bn::regular_bg_ptr sea = bn::regular_bg_items::bg_sailing_sea.create_bg(0, 0);
            sea.set_priority(2);

            bn::regular_bg_ptr deck = bn::regular_bg_items::bg_alvida_deck_2d.create_bg(0, 0);
            deck.set_priority(1);

            bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
            ui_bg.set_priority(0);
            ui_bg.set_visible(false);

            // Distant Guiding Light (Reverse Mountain Lighthouse Beacon!)
            bn::sprite_ptr beacon = bn::sprite_items::ui_fx.create_sprite(76, -34, UI_PARRY_RING);
            beacon.set_bg_priority(2);
            beacon.set_z_order(-20);

            // Wooden Barrel centered on Going Merry's rainy deck!
            bn::sprite_ptr barrel = bn::sprite_items::barrel_prop.create_sprite(0, 22, 0);
            barrel.set_bg_priority(1);
            barrel.set_z_order(-18);

            // All 5 Straw Hats gathered around the barrel in the pouring rain!
            bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(-58, 16, 5);
            bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-30, 14, 8);
            bn::sprite_ptr zoro  = bn::sprite_items::npc_zoro.create_sprite(30, 14, 6);
            bn::sprite_ptr nami  = bn::sprite_items::npc_nami.create_sprite(56, 16, 5);
            bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(-82, 18, 5);
            zoro.set_horizontal_flip(true);
            nami.set_horizontal_flip(true);
            bn::sprite_ptr* crew[5] = {&sanji, &luffy, &zoro, &nami, &usopp};
            for(int i = 0; i < 5; ++i)
            {
                crew[i]->set_bg_priority(1);
                crew[i]->set_z_order(-25 - i);
            }

            // 6 Slanted Rain Streaks sweeping across the deck
            bn::vector<bn::sprite_ptr, 6> rain;
            for(int i = 0; i < 6; ++i)
            {
                bn::sprite_ptr r = bn::sprite_items::ui_fx.create_sprite(-100 + i * 40, -60 + i * 18, UI_WAVE_CREST);
                r.set_bg_priority(1);
                r.set_z_order(-120);
                set_tilt(r, 65);
                r.set_scale(bn::fixed(0.75), bn::fixed(0.45));
                rain.push_back(r);
            }

            bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 18, UI_PARRY_SPARK);
            vfx.set_bg_priority(1);
            vfx.set_z_order(-140);
            vfx.set_visible(false);

            bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
            portrait.set_visible(false);
            portrait.set_bg_priority(0);
            portrait.set_z_order(-450);

            bn::vector<bn::sprite_ptr, 64> hud;
            int tick = 0;

            auto anim_storm = [&](int shake_mag) {
                ++tick;
                sea.set_x(sea.x() - bn::fixed(1.2));
                int sx = (shake_mag > 0) ? ((tick & 1) ? shake_mag : -shake_mag) : 0;
                int sy = ((tick / 14) & 1) ? 1 : 0;
                deck.set_position(sx, sy);
                barrel.set_position(sx, 22 + sy);
                bn::fixed b_sc = bn::fixed(0.85) + bn::fixed((tick / 8) % 4) * bn::fixed(0.14);
                beacon.set_scale(b_sc, b_sc);
                for(int i = 0; i < 6; ++i)
                {
                    int rx = -116 + (((i * 43) - tick * 3) & 255);
                    if(rx > 120) rx -= 240;
                    int ry = -78 + (((i * 29) + tick * 5) % 156);
                    rain[i].set_position(rx, ry);
                }
            };

            auto storm_say = [&](const char* spk, const char* txt, bool luffy_p, int min_f) {
                ui_bg.set_visible(true);
                set_portrait(portrait, luffy_p ? 0 : -1);
                hud.clear();
                text_gen.set_left_alignment();
                int tx = luffy_p ? -74 : -106;
                text_gen.generate(tx, 50, spk, hud);
                text_gen.generate(tx, 64, txt, hud);
                for(int f = 0; f < min_f; ++f) { bn::core::update(); anim_storm(0); }
                while(true)
                {
                    bn::core::update();
                    anim_storm(0);
                    if(bn::keypad::a_pressed() || bn::keypad::b_pressed() || debug_skip_pressed()) break;
                }
                hud.clear();
                portrait.set_visible(false);
                ui_bg.set_visible(false);
            };

            fade_in(10);
            for(int f = 0; f < 26; ++f) { bn::core::update(); anim_storm(0); }

            storm_say("NAMI:", "Look! The Guiding Light!!", false, 20);
            storm_say("NAMI:", "Reverse Mountain is straight ahead!", false, 18);
            storm_say("SANJI:", "Let's hold a launching ceremony!", false, 18);

            // Each Straw Hat steps up and stomps their foot onto the wooden barrel!
            struct DreamStomp { int idx; bn::fixed tx; const char* spk; const char* line; bool lp; };
            const DreamStomp stomps[5] = {
                {0, -24, "SANJI:", "To find All Blue!", false},
                {1, -14, "LUFFY:", "To become the Pirate King!", true},
                {2,  14, "ZORO:",  "To be the greatest swordsman!", false},
                {3,  26, "NAMI:",  "To draw a map of the world!", false},
                {4, -36, "USOPP:", "To become a brave warrior of the sea!!", false}
            };

            for(int s = 0; s < 5; ++s)
            {
                bn::sprite_ptr* sp = crew[stomps[s].idx];
                bn::fixed start_x = sp->x();
                for(int k = 1; k <= 12; ++k)
                {
                    bn::core::update();
                    anim_storm(0);
                    bn::fixed nx = start_x + ((stomps[s].tx - start_x) * k) / 12;
                    bn::fixed arc = (k <= 6) ? bn::fixed(-k) : bn::fixed(-(12 - k));
                    sp->set_position(nx, 14 + arc);
                }
                // Stomp impact on barrel!
                vfx.set_visible(true);
                vfx.set_position(0, 14);
                for(int k = 0; k < 8; ++k) { bn::core::update(); anim_storm(3); }
                vfx.set_visible(false);
                storm_say(stomps[s].spk, stomps[s].line, stomps[s].lp, 16);
                if(debug_skip_pressed()) break;
            }

            // "LET'S GO TO THE GRAND LINE!" -> "AYE!!" Barrel Kick-Off!
            storm_say("LUFFY:", "LET'S GO TO THE GRAND LINE!!", true, 16);
            barrel.set_item(bn::sprite_items::barrel_prop, 1);
            vfx.set_visible(true);
            vfx.set_item(bn::sprite_items::ui_fx, UI_HIT_STAR);
            vfx.set_position(0, 16);
            ui_bg.set_visible(true);
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, 56, "STRAW HATS: AYE!!", hud);
            for(int k = 0; k < 34; ++k)
            {
                bn::core::update();
                anim_storm(k < 14 ? 4 : 0);
                for(int i = 0; i < 5; ++i)
                {
                    crew[i]->set_y(14 - (k < 12 ? k : max_i(0, 24 - k)));
                }
            }
            fade_out(10);
        }

        // ---------------------------------------------------------------------
        // PART 2: PLAYABLE REVERSE MOUNTAIN ASCENT -> SUMMIT -> GRAND LINE!
        // ---------------------------------------------------------------------
        {
            bn::bg_palettes::set_transparent_color(bn::colors::black);
            bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
            sky.set_priority(3);
            bn::bg_palette_ptr sky_pal = sky.palette();
            sky_pal.set_fade(bn::color(4, 6, 12), bn::fixed(0.32)); // Clears as you break through the clouds!

            bn::regular_bg_ptr canal = bn::regular_bg_items::bg_reverse_canal.create_bg(0, 0);
            canal.set_priority(2);

            bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_bars.create_bg(0, 0);
            ui_bg.set_priority(0);

            bn::sprite_ptr merry = bn::sprite_items::going_merry.create_sprite(0, 34, 0);
            merry.set_bg_priority(1);
            merry.set_z_order(-40);

            bn::sprite_ptr spray_l = bn::sprite_items::ui_fx.create_sprite(-14, 52, UI_WAVE_CREST);
            bn::sprite_ptr spray_r = bn::sprite_items::ui_fx.create_sprite(14, 52, UI_WAVE_CREST);
            spray_l.set_bg_priority(1); spray_l.set_z_order(-35);
            spray_r.set_bg_priority(1); spray_r.set_z_order(-35);

            // 3 Falling Red Line Cliff Boulders to dodge during the uphill climb!
            bn::vector<bn::sprite_ptr, 3> rocks;
            bn::fixed rx[3] = {-44, 36, 0};
            bn::fixed ry[3] = {-96, -152, -208};
            for(int i = 0; i < 3; ++i)
            {
                bn::sprite_ptr rk = bn::sprite_items::ui_fx.create_sprite(rx[i], ry[i], UI_SEA_ROCK);
                rk.set_bg_priority(1);
                rk.set_z_order(-30);
                rk.set_scale(bn::fixed(1.25), bn::fixed(1.25));
                rocks.push_back(rk);
            }

            // 4 Sweeping White Cloud Puffs for the mid-climb Cloud Breakthrough!
            bn::vector<bn::sprite_ptr, 4> clouds;
            for(int i = 0; i < 4; ++i)
            {
                bn::sprite_ptr cl = bn::sprite_items::ui_fx.create_sprite(-72 + i * 48, -96, UI_DUST_LG);
                cl.set_bg_priority(1);
                cl.set_z_order(-100);
                cl.set_scale(bn::fixed(1.95), bn::fixed(1.65));
                cl.set_visible(false);
                clouds.push_back(cl);
            }

            bn::vector<bn::sprite_ptr, 64> hud;
            auto set_canal_hud = [&](const char* top, const char* bot) {
                hud.clear();
                text_gen.set_center_alignment();
                text_gen.generate(0, -68, top, hud);
                text_gen.generate(0, 68, bot, hud);
            };

            set_canal_hud("REVERSE MOUNTAIN ASCENT!", "L/R:Steer Current! Dodge Rocks!");
            fade_in(8);

            // --- PHASE 1: PLAYABLE UPHILL CANAL CLIMB (320 frames = ~5.3s) ---
            bn::fixed mx = 0;
            bn::fixed scroll_y = 0;
            int shake = 0;
            bool clouds_shown = false;
            constexpr int CLIMB_FRAMES = 320;

            for(int t = 0; t < CLIMB_FRAMES; ++t)
            {
                bn::core::update();
                if(debug_skip_pressed()) break;

                // Scroll canal downward -> Going Merry rockets UP Reverse Mountain!
                scroll_y += bn::fixed(3.4);
                int shx = (shake > 0) ? ((--shake & 1) ? 3 : -3) : 0;
                canal.set_position(shx, scroll_y);

                // Player L/R steering + Going Merry banking!
                bn::fixed vx = 0;
                if(bn::keypad::left_held())       { vx = bn::fixed(-2.2); merry.set_item(bn::sprite_items::going_merry, 1); merry.set_horizontal_flip(true); set_tilt(merry, 7); }
                else if(bn::keypad::right_held()) { vx = bn::fixed(2.2);  merry.set_item(bn::sprite_items::going_merry, 1); merry.set_horizontal_flip(false); set_tilt(merry, -7); }
                else                              { merry.set_item(bn::sprite_items::going_merry, 0); merry.set_horizontal_flip(false); set_tilt(merry, 0); }
                mx = clamp_fx(mx + vx, bn::fixed(-54), bn::fixed(54));

                int bob = (t / 6) & 1;
                merry.set_position(mx + shx, 34 + bob);
                spray_l.set_position(mx - 15 + shx, 52 + bob);
                spray_r.set_position(mx + 15 + shx, 52 + bob);

                // Falling cliff boulders
                for(int i = 0; i < 3; ++i)
                {
                    ry[i] += bn::fixed(2.6);
                    if(ry[i] > 96 && t < CLIMB_FRAMES - 70)
                    {
                        ry[i] = -96 - (i * 24);
                        rx[i] = -46 + (((t * 17 + i * 37) % 92));
                    }
                    rocks[i].set_position(rx[i] + shx, ry[i]);
                    if(abs_fx(rx[i] - mx) < 18 && abs_fx(ry[i] - 34) < 18)
                    {
                        shake = 10;
                        ry[i] = 110;
                    }
                }

                // Halfway Cloud Breakthrough -> Storm fades into bright sunlit sky!
                if(t == 150)
                {
                    clouds_shown = true;
                    set_canal_hud("THROUGH THE CLOUDS!!", "We can see the Summit Peak!");
                    for(int i = 0; i < 4; ++i) clouds[i].set_visible(true);
                }
                if(clouds_shown)
                {
                    int ct = t - 150;
                    if(ct < 64)
                    {
                        bn::fixed fade_v = bn::fixed(0.32) * bn::fixed(64 - ct) / 64;
                        sky_pal.set_fade(bn::color(4, 6, 12), fade_v);
                    }
                    else sky_pal.set_fade_intensity(0);
                    for(int i = 0; i < 4; ++i)
                    {
                        bn::fixed cy = -92 + ct * bn::fixed(3.4) + (i & 1) * 18;
                        clouds[i].set_position(-68 + i * 44, cy);
                        if(cy > 104) clouds[i].set_visible(false);
                    }
                }
            }

            for(int i = 0; i < 3; ++i) rocks[i].set_visible(false);
            for(int i = 0; i < 4; ++i) clouds[i].set_visible(false);
            sky_pal.set_fade_intensity(0);

            // --- PHASE 2: SPARKLING SUMMIT LAUNCH & MID-AIR FREE-FALL GAG! ---
            set_canal_hud("IT'S THE SUMMIT PEAK!!", "WHOAAAAAAA!!");
            bn::bg_palettes::set_fade(bn::colors::white, bn::fixed(0.85));
            wait_frames(8);
            bn::bg_palettes::set_fade_intensity(0);
            canal.set_visible(false);

            // All 5 Straw Hat sprites pop off Going Merry in mid-air!
            bn::sprite_ptr f_luf = bn::sprite_items::luffy_walk.create_sprite(0, 12, 0);
            bn::sprite_ptr f_zor = bn::sprite_items::npc_zoro.create_sprite(-20, 14, 0);
            bn::sprite_ptr f_nam = bn::sprite_items::npc_nami.create_sprite(20, 14, 0);
            bn::sprite_ptr f_uso = bn::sprite_items::npc_usopp.create_sprite(-36, 18, 0);
            bn::sprite_ptr f_san = bn::sprite_items::npc_sanji.create_sprite(36, 18, 0);
            bn::sprite_ptr* flyers[5] = {&f_luf, &f_zor, &f_nam, &f_uso, &f_san};
            for(int i = 0; i < 5; ++i) { flyers[i]->set_bg_priority(1); flyers[i]->set_z_order(-50 - i); }

            for(int k = 0; k < 56; ++k)
            {
                bn::core::update();
                bn::fixed lift = (k < 28) ? bn::fixed(-k) : bn::fixed(-(56 - k));
                merry.set_item(bn::sprite_items::going_merry, 0);
                merry.set_position(0, 32 + lift * bn::fixed(0.7));
                set_tilt(merry, (k < 28) ? bn::fixed(-10) : bn::fixed(10));
                spray_l.set_position(-22, 42 + lift * bn::fixed(0.5));
                spray_r.set_position(22, 42 + lift * bn::fixed(0.5));
                for(int i = 0; i < 5; ++i)
                {
                    bn::fixed ox = (i == 0 ? 0 : (i == 1 ? -18 : (i == 2 ? 18 : (i == 3 ? -34 : 34))));
                    flyers[i]->set_position(ox, 10 + lift * bn::fixed(1.25));
                }
            }
            for(int i = 0; i < 5; ++i) flyers[i]->set_visible(false);
            set_tilt(merry, 0);

            // Splash-down onto the Downhill Chute!
            canal.set_visible(true);
            for(int k = 0; k < 14; ++k)
            {
                bn::core::update();
                scroll_y -= bn::fixed(5.0);
                canal.set_position((k & 1) ? 4 : -4, scroll_y);
                merry.set_position(0, 34);
            }

            // --- PHASE 3: HIGH-SPEED DOWNHILL CHUTE & 5 STRAW HAT DREAMS MONTAGE! ---
            const char* d_top[5] = {
                "ZORO: Mihawk is here...",
                "SANJI: Closer to All Blue...",
                "NAMI: A map of the whole world...",
                "USOPP: Sea's bravest warrior!",
                "LUFFY: ONE PIECE IS WAITING!!"
            };
            const char* d_bot[5] = {
                "Rushing down into the Grand Line!",
                "Rushing down into the Grand Line!",
                "Rushing down into the Grand Line!",
                "Rushing down into the Grand Line!",
                "LET'S GO!! ENTERING GRAND LINE!!"
            };
            for(int i = 0; i < 5; ++i)
            {
                set_canal_hud(d_top[i], d_bot[i]);
                for(int f = 0; f < 56; ++f)
                {
                    bn::core::update();
                    scroll_y -= bn::fixed(4.6); // High-speed downward plunge!
                    canal.set_position(0, scroll_y);
                    int bob = (f / 4) & 1;
                    merry.set_position(0, 32 + bob);
                    spray_l.set_position(-16, 50 + bob);
                    spray_r.set_position(16, 50 + bob);
                    if(bn::keypad::a_pressed() && f > 18) break;
                    if(debug_skip_pressed()) break;
                }
                if(debug_skip_pressed()) break;
            }

            // --- PHASE 4: WHITE-GOLD HORIZON FLASH & "ENTERING THE GRAND LINE" CARD! ---
            bn::bg_palettes::set_fade_color(bn::colors::white);
            bn::sprite_palettes::set_fade_color(bn::colors::white);
            for(int i = 1; i <= 12; ++i)
            {
                bn::fixed a = bn::fixed(i) / 12;
                bn::bg_palettes::set_fade_intensity(a);
                bn::sprite_palettes::set_fade_intensity(a);
                bn::core::update();
            }

            canal.set_visible(false);
            merry.set_visible(false);
            spray_l.set_visible(false);
            spray_r.set_visible(false);
            ui_bg.set_visible(false);
            bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
            ui_vic.set_priority(0);
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -34, "ENTERING THE GRAND LINE!", hud);
            text_gen.set_left_alignment();
            text_gen.generate(-44, -8, "THE LEGEND HAS BEGUN!", hud);
            text_gen.generate(-44, 10, "NEXT: TWIN CAPE & LABOON", hud);
            text_gen.set_center_alignment();
            text_gen.generate(0, 42, "Press [A] to Sail Paradise!", hud);

            for(int i = 11; i >= 0; --i)
            {
                bn::fixed a = bn::fixed(i) / 12;
                bn::bg_palettes::set_fade_intensity(a);
                bn::sprite_palettes::set_fade_intensity(a);
                bn::core::update();
            }
            wait_frames(24);
            while(true)
            {
                bn::core::update();
                if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break;
            }
            fade_out(10);
        }

        // Flow straight into Twin Cape & Laboon Cutscene!
        return GameState::TWIN_CAPE_LABOON_ARC;
    }


    // =========================================================================
    // TWIN CAPE & LABOON CUTSCENE (GRAND LINE ARRIVAL!)
    //   1. Towering Giant Whale Laboon rises in front of Going Merry!
    //   2. Crocus explains Laboon's 50-year promise to his pirate friends
    //   3. Luffy paints the Straw Hat Jolly Roger onto Laboon's forehead!
    //   4. Crocus gifts the Log Pose -> Spawn in Paradise facing East!
    // =========================================================================
    GameState run_twin_cape_laboon_arc(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
        sky.set_priority(3);
        bn::bg_palette_ptr sky_pal = sky.palette();

        bn::regular_bg_ptr sea = bn::regular_bg_items::bg_sailing_sea.create_bg(0, 0);
        sea.set_priority(2);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        // Going Merry on the left facing Laboon!
        bn::sprite_ptr merry = bn::sprite_items::going_merry.create_sprite(-72, 22, 3);
        merry.set_bg_priority(2);
        merry.set_z_order(-15);

        // Luffy standing ready at the bow
        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(-54, 14, 8);
        luffy.set_bg_priority(1);
        luffy.set_z_order(-40);

        // Giant Island Whale Laboon rising on the right (1.75x scale -> towering 112px!)
        bn::sprite_ptr laboon = bn::sprite_items::laboon_whale.create_sprite(46, 56, 0);
        laboon.set_bg_priority(2);
        laboon.set_z_order(-10);
        laboon.set_scale(bn::fixed(1.75), bn::fixed(1.75));

        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(40, -14, UI_HIT_STAR);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-100);
        vfx.set_visible(false);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false);
        portrait.set_bg_priority(0);
        portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        int tick = 0;

        auto anim_cape = [&](int shake_mag) {
            ++tick;
            if((tick % 8) == 0) animate_sea_ocean_palette(sky_pal, tick / 8);
            int bob = (tick / 14) & 1;
            int sx = (shake_mag > 0) ? ((tick & 1) ? shake_mag : -shake_mag) : 0;
            sea.set_x(sea.x() - bn::fixed(0.3) + sx);
            merry.set_position(-72 + sx, 22 + bob);
            set_tilt(merry, bob ? bn::fixed(2) : bn::fixed(-2));
        };

        auto cape_say = [&](const char* spk, const char* txt, bool luffy_p) {
            ui_bg.set_visible(true);
            set_portrait(portrait, luffy_p ? 0 : -1);
            hud.clear();
            text_gen.set_left_alignment();
            int tx = luffy_p ? -74 : -106;
            text_gen.generate(tx, 50, spk, hud);
            text_gen.generate(tx, 64, txt, hud);
            for(int f = 0; f < 16; ++f) { bn::core::update(); anim_cape(0); }
            while(true)
            {
                bn::core::update();
                anim_cape(0);
                if(bn::keypad::a_pressed() || bn::keypad::b_pressed() || debug_skip_pressed()) break;
            }
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        fade_in(10);

        // 1. Dramatic Rise of Giant Island Whale Laboon!
        for(int k = 0; k < 48; ++k)
        {
            bn::core::update();
            anim_cape(k < 34 ? 3 : 0);
            laboon.set_position(46, 56 - (k * 64) / 48);
        }

        cape_say("USOPP:", "A giant black mountain?! No... A WHALE!!", false);
        cape_say("LUFFY:", "WHOA!! That whale is HUGE!!", true);
        cape_say("CROCUS:", "His name is Laboon, an Island Whale.", false);
        cape_say("CROCUS:", "He's waited 50 years for his crew...", false);
        cape_say("CROCUS:", "He rams the Red Line hoping they return.", false);
        cape_say("LUFFY:", "Hey Laboon! We're rivals now!", true);

        // 2. Luffy leaps to Laboon's forehead and paints the Straw Hat Jolly Roger!
        for(int k = 1; k <= 24; ++k)
        {
            bn::core::update();
            anim_cape(0);
            bn::fixed lx = -54 + (94 * k) / 24;
            bn::fixed arc = (k <= 12) ? bn::fixed(-k * 3) : bn::fixed(-(24 - k) * 3);
            luffy.set_position(lx, 14 + arc);
        }

        // Flash & switch Laboon to Frame 1 (Straw Hat Jolly Roger painted!)
        laboon.set_item(bn::sprite_items::laboon_whale, 1);
        vfx.set_visible(true);
        vfx.set_position(42, -14);
        for(int k = 0; k < 22; ++k)
        {
            bn::core::update();
            anim_cape(k < 10 ? 2 : 0);
            vfx.set_visible((k / 3) & 1);
        }
        vfx.set_visible(false);

        // Luffy hops back to Going Merry!
        for(int k = 1; k <= 20; ++k)
        {
            bn::core::update();
            anim_cape(0);
            bn::fixed lx = 40 - (94 * k) / 20;
            bn::fixed arc = (k <= 10) ? bn::fixed(-k * 2) : bn::fixed(-(20 - k) * 2);
            luffy.set_position(lx, 14 + arc);
        }

        cape_say("LUFFY:", "Don't scratch my mark till we return!", true);
        cape_say("LABOON:", "BOOOOOOOWWWWWW!! (Happy Roar!)", false);
        for(int k = 0; k < 20; ++k)
        {
            bn::core::update();
            anim_cape(2);
            laboon.set_y(-8 + ((k / 4) & 1 ? -4 : 2));
        }
        cape_say("CROCUS:", "Take this Log Pose! Sail the Grand Line!", false);

        // 3. Twin Cape Complete / Log Pose Acquired Card!
        fade_out(8);
        laboon.set_visible(false);
        merry.set_visible(false);
        luffy.set_visible(false);
        bn::regular_bg_ptr ui_vic = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
        ui_vic.set_priority(0);
        hud.clear();
        text_gen.set_center_alignment();
        text_gen.generate(0, -36, "TWIN CAPE COMPLETE!", hud);
        text_gen.set_left_alignment();
        text_gen.generate(-44, -10, "PROMISE WITH LABOON", hud);
        text_gen.generate(-44, 6, "LOG POSE ACQUIRED!", hud);
        text_gen.generate(-44, 22, "NEXT: WHISKY PEAK", hud);
        text_gen.set_center_alignment();
        text_gen.generate(0, 44, "Press [A] to Sail Paradise!", hud);
        fade_in(8);
        wait_frames(20);
        while(true)
        {
            bn::core::update();
            if(bn::keypad::a_pressed() || bn::keypad::start_pressed()) break;
        }
        fade_out(10);

        // Spawn Going Merry at Twin Cape (Paradise) facing East toward Whisky Peak / Alabasta!
        set_sea_spawn_near_island(prog, 9, 130, 64);
        prog.log_pose_idx = 10;
        return GameState::EAST_BLUE_SAILING;
    }

    // =========================================================================
    // GRAND LINE ISLAND 1: WHISKY PEAK (1536x1536 DUAL-LAYER 4BPP EXPLORATION!)
    // =========================================================================
    GameState run_whisky_peak_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = WHISKY_PEAK_SPAWN_WX;
        bn::fixed ly = WHISKY_PEAK_SPAWN_WY;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_WHISKY_PEAK_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_WHISKY_PEAK_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_WHISKY_PEAK_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_WHISKY_PEAK_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(WHISKY_PEAK_CAM_MIN_X), bn::fixed(WHISKY_PEAK_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(WHISKY_PEAK_CAM_MIN_Y), bn::fixed(WHISKY_PEAK_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_whisky_peak.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_whisky_peak_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined);
        nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined);
        usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined);
        sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = bn::sprite_items::going_merry.create_sprite(-56, 154, 3);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            { -128,   48, "BANQUET HALL:",      "Igaram's welcome feast!"     },
            {    0,   96, "HARBOR BRIDGE:",     "Spans Whisky Peak's canal."  },
            {  128,   48, "EAST QUARTER:",      "Baroque Works hideout..."    },
            {    0, -176, "UPPER BRIDGE:",      "Leads to Cactus Plateau."    },
            {    0, -224, "CACTUS ROCK PEAKS:", "Those spines are graves!!"   }
        };

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        fade_in();

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            boat.set_y(152 + ((tick / 18) % 2));
            set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2));

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_WHISKY_PEAK_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_WHISKY_PEAK_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_WHISKY_PEAK_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_WHISKY_PEAK_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_WHISKY_PEAK_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            bn::fixed goal_x = clamp_fx(px + look_x, bn::fixed(WHISKY_PEAK_CAM_MIN_X), bn::fixed(WHISKY_PEAK_CAM_MAX_X));
            bn::fixed goal_y = clamp_fx(py + look_y, bn::fixed(WHISKY_PEAK_CAM_MIN_Y), bn::fixed(WHISKY_PEAK_CAM_MAX_Y));
            cx += (goal_x - cx) / 7;
            cy += (goal_y - cy) / 7;
            cam.set_position(cx, cy);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_WHISKY_PEAK_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_WHISKY_PEAK_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            bool near_wp_boat = (abs_fx(px - (-56)) < 68 && abs_fx(py - 154) < 60) ||
                                (abs_fx(px - WHISKY_PEAK_SPAWN_WX) < 56 && abs_fx(py - WHISKY_PEAK_SPAWN_WY) < 56);
            if(near_wp_boat && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING GOING MERRY...", "Sailing into the Grand Line!", false);
                wait_frames(26);
                set_sea_spawn_near_island(prog, 10, 165, 64);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 56 && abs_fx(py - landmarks[i].y) < 56)
                    {
                        set_portrait(portrait, (i == 4 && prog.active_char == 0) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, i == 4 && prog.active_char == 0);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    GameState run_little_garden_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = LITTLE_GARDEN_SPAWN_WX;
        bn::fixed ly = LITTLE_GARDEN_SPAWN_WY;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_LITTLE_GARDEN_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_LITTLE_GARDEN_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_LITTLE_GARDEN_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_LITTLE_GARDEN_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(LITTLE_GARDEN_CAM_MIN_X), bn::fixed(LITTLE_GARDEN_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(LITTLE_GARDEN_CAM_MIN_Y), bn::fixed(LITTLE_GARDEN_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_little_garden.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_little_garden_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined);
        nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined);
        usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined);
        sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = bn::sprite_items::going_merry.create_sprite(-8, 212, 3);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[6] = {
            { -224,   32, "DORRY'S CAMP:",      "Blue Ogre's roaring fire!"   },
            {  -32,  -48, "GIANTS' DUEL ARENA:","100-year Elbaf duel scar!"   },
            {  304, -104, "BROGY'S CAMP:",      "Red Ogre's Sea King feast!"  },
            { -288, -144, "NW SKELETON RIDGE:", "Colossal Sea King bones!"    },
            {  256, -136, "CANDLE WAX HUT:",    "Mr. 3's secret jungle base!" },
            {  240,   40, "SE SKELETON RIDGE:", "Jungle-covered giant ribs!"  }
        };

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        fade_in();

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            boat.set_y(210 + ((tick / 18) % 2));
            set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2));

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_LITTLE_GARDEN_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_LITTLE_GARDEN_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_LITTLE_GARDEN_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_LITTLE_GARDEN_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_LITTLE_GARDEN_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            bn::fixed goal_x = clamp_fx(px + look_x, bn::fixed(LITTLE_GARDEN_CAM_MIN_X), bn::fixed(LITTLE_GARDEN_CAM_MAX_X));
            bn::fixed goal_y = clamp_fx(py + look_y, bn::fixed(LITTLE_GARDEN_CAM_MIN_Y), bn::fixed(LITTLE_GARDEN_CAM_MAX_Y));
            cx += (goal_x - cx) / 7;
            cy += (goal_y - cy) / 7;
            cam.set_position(cx, cy);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_LITTLE_GARDEN_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_LITTLE_GARDEN_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            bool near_lg_boat = (abs_fx(px - (-8)) < 68 && abs_fx(py - 212) < 60) ||
                                (abs_fx(px - LITTLE_GARDEN_SPAWN_WX) < 56 && abs_fx(py - LITTLE_GARDEN_SPAWN_WY) < 56);
            if(near_lg_boat && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING GOING MERRY...", "Sailing toward Drum Island!", false);
                wait_frames(26);
                set_sea_spawn_near_island(prog, 11, 165, 64);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 6; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 56 && abs_fx(py - landmarks[i].y) < 56)
                    {
                        set_portrait(portrait, (i == 1 && prog.active_char == 0) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, i == 1 && prog.active_char == 0);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // TITLE MENU: 1. STORY MODE | 2. SEA EXPLORING | 3. NEW WORLD EXPLORATION
    // =========================================================================
    GameState run_title_menu(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);
        bn::regular_bg_ptr sky = bn::regular_bg_items::bg_sailing_sky.create_bg(0, 0);
        sky.set_priority(3);
        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_victory.create_bg(0, 0);
        ui_bg.set_priority(0);

        bn::sprite_ptr luffy_port = bn::sprite_items::port_luffy.create_sprite(-78, -6, 0);
        luffy_port.set_bg_priority(0);
        luffy_port.set_z_order(-450);

        bn::sprite_ptr star_l = bn::sprite_items::ui_fx.create_sprite(-86, -38, UI_STAR_BADGE);
        star_l.set_bg_priority(0);
        star_l.set_z_order(-450);
        bn::sprite_ptr star_r = bn::sprite_items::ui_fx.create_sprite(86, -38, UI_STAR_BADGE);
        star_r.set_bg_priority(0);
        star_r.set_z_order(-450);

        int sel = 0; // 0 = Story Mode, 1 = Sea Exploring, 2 = New World Exploration
        bn::vector<bn::sprite_ptr, 128> hud;

        auto draw_menu = [&]() {
            hud.clear();
            text_gen.set_center_alignment();
            text_gen.generate(0, -38, "ONE PIECE: GRAND LINE", hud);
            text_gen.set_left_alignment();
            text_gen.generate(-52, -22, sel == 0 ? "> 1. STORY MODE"         : "  1. STORY MODE", hud);
            text_gen.generate(-52,  -9, sel == 1 ? "> 2. SEA EXPLORING"      : "  2. SEA EXPLORING", hud);
            text_gen.generate(-52,   4, sel == 2 ? "> 3. NEW WORLD EXPLORE"  : "  3. NEW WORLD EXPLORE", hud);
            text_gen.generate(-52,  20, sel == 0 ? "Full story from Foosha"
                                      : (sel == 1 ? "East Blue & Paradise"
                                                  : "New World Island Select"), hud);
            text_gen.set_center_alignment();
            text_gen.generate(0, 38, "UP/DN:Pick  [A]:Start", hud);
        };

        draw_menu();
        fade_in();

        while(true)
        {
            bn::core::update();
            sky.set_x(sky.x() - bn::fixed(0.25));

            if(bn::keypad::down_pressed() || bn::keypad::select_pressed())
            {
                sel = (sel + 1) % 3;
                draw_menu();
            }
            else if(bn::keypad::up_pressed())
            {
                sel = (sel + 2) % 3;
                draw_menu();
            }

            if(bn::keypad::a_pressed() || bn::keypad::start_pressed())
            {
                fade_out();
                prog = {};
                if(sel == 0)
                {
                    // Story Mode: fresh start at Foosha Village (no .sav required)
                    prog.sea_x = bn::fixed(14850);
                    prog.sea_z = bn::fixed(-3205);
                    prog.sea_yaw = 206;
                    prog.log_pose_idx = 1;
                    prog.sea_pos_init = false;
                    prog.free_roam = false;
                    prog.new_world_mode = false;
                    return GameState::FOOSHA_VILLAGE;
                }
                else
                {
                    // Exploration Mode (Free Roam): Going Merry, full crew, all East Blue gates cleared
                    prog.sea_king_cleared  = true;
                    prog.alvida_cleared    = true;
                    prog.morgan_cleared    = true;
                    prog.coby_rescued      = true;
                    prog.zoro_joined       = true;
                    prog.ch2_beat          = 5;
                    prog.buggy_cleared     = true;
                    prog.nami_joined       = true;
                    prog.ch3_beat          = 5;
                    prog.ship_tier         = 1; // Going Merry
                    prog.kuro_cleared      = true;
                    prog.usopp_joined      = true;
                    prog.ch4_syrup_beat    = 4;
                    prog.krieg_cleared     = true;
                    prog.sanji_joined      = true;
                    prog.ch4_beat          = 5;
                    prog.arlong_cleared    = true;
                    prog.ch6_arlong_beat   = 5;
                    prog.loguetown_cleared = true;
                    prog.ch7_logue_beat    = 4;
                    prog.active_char       = 0;
                    prog.free_roam         = true;
                    if(sel == 2)
                    {
                        // NEW WORLD EXPLORATION: launch straight into the New World Sea Chart / Island Selector!
                        prog.new_world_mode = true;
                        prog.log_pose_idx   = 23; // Fish-Man Port (start of New World: 23..30)
                        set_sea_spawn_near_island(prog, 23, 165, 64);
                        return GameState::WORLD_SEA_CHART;
                    }
                    prog.new_world_mode = false;
                    prog.log_pose_idx   = 10; // Whisky Peak (SELECT -> World Map, R -> Fast-Sail anywhere)
                    set_sea_spawn_near_island(prog, 10, 165, 0);
                    return GameState::EAST_BLUE_SAILING;
                }
            }
        }
    }

    // =========================================================================
    // GRAND LINE ISLAND 3: DRUM ISLAND (1536x1536 DUAL-LAYER 4BPP EXPLORATION!)
    // =========================================================================
    GameState run_drum_island_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::fixed lx = DRUM_ISLAND_SPAWN_WX;
        bn::fixed ly = DRUM_ISLAND_SPAWN_WY;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_DRUM_ISLAND_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_DRUM_ISLAND_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_DRUM_ISLAND_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_DRUM_ISLAND_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(DRUM_ISLAND_CAM_MIN_X), bn::fixed(DRUM_ISLAND_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(DRUM_ISLAND_CAM_MIN_Y), bn::fixed(DRUM_ISLAND_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_drum_island.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_drum_island_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 0);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined);
        nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined);
        usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined);
        sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = bn::sprite_items::going_merry.create_sprite(312, 236, 3);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            {   48,  128, "BIGHORN PORT:",      "Dalton's snowy harbor town." },
            { -160,   88, "FROZEN POND:",       "Glacial ice in the valley."  },
            {  -16,  -56, "ROPEWAY STATION:",   "Cable lift to Drum Castle!"  },
            {  272,  -16, "COCOA WEED:",        "Alpine village on east coast."},
            { -128, -160, "DRUM ROCKIES:",      "Dr. Kureha & Chopper live up there!"}
        };

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        fade_in();

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            boat.set_y(236 + ((tick / 18) % 2));
            set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2));

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_DRUM_ISLAND_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_DRUM_ISLAND_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_DRUM_ISLAND_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_DRUM_ISLAND_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_DRUM_ISLAND_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            bn::fixed goal_x = clamp_fx(px + look_x, bn::fixed(DRUM_ISLAND_CAM_MIN_X), bn::fixed(DRUM_ISLAND_CAM_MAX_X));
            bn::fixed goal_y = clamp_fx(py + look_y, bn::fixed(DRUM_ISLAND_CAM_MIN_Y), bn::fixed(DRUM_ISLAND_CAM_MAX_Y));
            cx += (goal_x - cx) / 7;
            cy += (goal_y - cy) / 7;
            cam.set_position(cx, cy);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_DRUM_ISLAND_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_DRUM_ISLAND_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            bool near_drum_boat = (abs_fx(px - 256) < 68 && abs_fx(py - 208) < 60) ||
                                  (abs_fx(px - DRUM_ISLAND_SPAWN_WX) < 56 && abs_fx(py - DRUM_ISLAND_SPAWN_WY) < 56);
            if(near_drum_boat && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING GOING MERRY...", "Sailing toward Alabasta!", false);
                wait_frames(26);
                set_sea_spawn_near_island(prog, 12, 165, 64);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 56 && abs_fx(py - landmarks[i].y) < 56)
                    {
                        set_portrait(portrait, (i == 4 && prog.active_char == 0) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, i == 4 && prog.active_char == 0);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // GRAND LINE ISLAND 4: ALABASTA KINGDOM (1536x1536 DUAL-LAYER 4BPP!)
    // =========================================================================
    GameState run_alabasta_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::fixed lx = ALABASTA_SPAWN_WX;
        bn::fixed ly = ALABASTA_SPAWN_WY;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_ALABASTA_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_ALABASTA_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_ALABASTA_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_ALABASTA_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(ALABASTA_CAM_MIN_X), bn::fixed(ALABASTA_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(ALABASTA_CAM_MIN_Y), bn::fixed(ALABASTA_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_alabasta.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_alabasta_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 0);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined);
        nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined);
        usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined);
        sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = bn::sprite_items::going_merry.create_sprite(-176, 360, 3);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i)
        {
            w_sprs[i]->set_camera(cam);
            w_sprs[i]->set_bg_priority(2);
        }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1);
        vfx.set_z_order(-250);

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
        auto hide_hud = [&]() {
            hud.clear();
            portrait.set_visible(false);
            ui_bg.set_visible(false);
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[6] = {
            {  -80,  144, "NANOHANA BAZAAR:",    "Famous spice port of Alabasta!" },
            { -464,  -80, "YUBA OASIS:",         "Toto digs for water here."      },
            {  -64,  -48, "TOMB OF THE KINGS:",  "Ancient Poneglyph lies beneath!"},
            { -160, -232, "RAIN DINNERS:",       "Crocodile's golden casino!"     },
            {  288,  -64, "ALUBARNA CLOCK:",     "Stop the rebel cannon!"         },
            {  400, -144, "ALUBARNA PALACE:",    "Royal home of Princess Vivi!"   }
        };

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        fade_in();

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true);
                vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK);
                vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22);
                vfx.set_visible(false);
                hide_hud();
                continue;
            }

            boat.set_y(360 + ((tick / 18) % 2));
            set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2));

            if(dust_t > 0)
            {
                --dust_t;
                dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG);
                if(dust_t == 0) dust.set_visible(false);
            }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p};
                bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_ALABASTA_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_ALABASTA_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_ALABASTA_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_ALABASTA_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_ALABASTA_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            bn::fixed goal_x = clamp_fx(px + look_x, bn::fixed(ALABASTA_CAM_MIN_X), bn::fixed(ALABASTA_CAM_MAX_X));
            bn::fixed goal_y = clamp_fx(py + look_y, bn::fixed(ALABASTA_CAM_MIN_Y), bn::fixed(ALABASTA_CAM_MAX_Y));
            cx += (goal_x - cx) / 7;
            cy += (goal_y - cy) / 7;
            cam.set_position(cx, cy);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed()))
                {
                    dialog_open = false;
                    dialog_cooldown = 14;
                    hide_hud();
                }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_ALABASTA_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_ALABASTA_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0;
                    walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2)
                    {
                        dust.set_visible(true);
                        dust.set_position(px - dx * 3, py + 12);
                        dust.set_z_order(200);
                        dust_t = 9;
                    }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly);
            zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            bool near_ala_boat = (abs_fx(px - (-176)) < 76 && abs_fx(py - 310) < 68) ||
                                 (abs_fx(px - ALABASTA_SPAWN_WX) < 56 && abs_fx(py - ALABASTA_SPAWN_WY) < 56);
            if(near_ala_boat && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING GOING MERRY...", "Sailing toward Jaya!", false);
                wait_frames(26);
                set_sea_spawn_near_island(prog, 13, 165, 64);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 6; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 58 && abs_fx(py - landmarks[i].y) < 58)
                    {
                        set_portrait(portrait, (i == 5 && prog.active_char == 0) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, i == 5 && prog.active_char == 0);
                        dialog_open = true;
                        dialog_cooldown = 14;
                        break;
                    }
                }
            }
        }
    }


    // =========================================================================
    // ACT 4G: FULL 1536x1536 ISOMETRIC 2.5D JAYA ISLAND EXPLORATION!
    // - Mock Town Pier -> Brawl Plaza -> NW Eye Pond -> South Grave Jungle ->
    //   Mont Blanc Cricket's Half-House & Plywood Castle -> Saruyama Diving Pier!
    // =========================================================================
    GameState run_jaya_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = JAYA_SPAWN_WX;
        bn::fixed ly = JAYA_SPAWN_WY;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_JAYA_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_JAYA_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_JAYA_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_JAYA_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(JAYA_CAM_MIN_X), bn::fixed(JAYA_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(JAYA_CAM_MIN_Y), bn::fixed(JAYA_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_jaya.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_jaya_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(lx - 48, ly + 24, 3)
            : bn::sprite_items::boat_battle.create_sprite(lx - 48, ly + 28, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh, &sanji, &sanji_sh,
            &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i) { w_sprs[i]->set_camera(cam); w_sprs[i]->set_bg_priority(2); }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1); vfx.set_z_order(-250);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false); portrait.set_bg_priority(0); portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true); hud.clear(); text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud); text_gen.generate(tx, 64, l2, hud);
        };
        auto hide_hud = [&]() { hud.clear(); portrait.set_visible(false); ui_bg.set_visible(false); };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true) { bn::core::update(); if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break; }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            {-496, -168, "MOCK TOWN PIER:",    "Lawless pirate harbor!"},
            {-368, -136, "MOCK TOWN PLAZA:",   "Bellamy's brawl tavern!"},
            {-224, -280, "NORTHWEST POND:",    "Skull-jaw eye pond!"},
            { 304, -208, "CRICKET'S HOUSE:",   "Plywood castle & South Bird!"},
            { 472, -184, "DIVING PIER:",       "Knock Up Stream launch!"}
        };

        fade_in();
        blocking_say("LUFFY:", "Mock Town! Follow the trail to South Grave!", true);

        Facing dir = Facing::RIGHT;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22); vfx.set_visible(false); hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0) { --dust_t; dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG); if(dust_t == 0) dust.set_visible(false); }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_JAYA_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_JAYA_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_JAYA_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_JAYA_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_JAYA_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed())) { dialog_open = false; dialog_cooldown = 14; hide_hud(); }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_JAYA_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_JAYA_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0; walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2) { dust.set_visible(true); dust.set_position(px - dx * 3, py + 12); dust.set_z_order(200); dust_t = 9; }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly); zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            // Knock Up Stream launch near Saruyama Diving Pier on East Arm -> Skypiea!
            if(px >= 440 && py <= -150 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                blocking_say("LUFFY:", "KNOCK UP STREAM!! TO THE SKY ISLAND!!", true);
                fade_out(8);
                return GameState::SKYPIEA_ASCENT_CUTSCENE;
            }

            // Return to East Blue Sea near Mock Town Pier on [A] when at west harbor (sea-side landing!)
            if(px <= -456 && abs_fx(py + 168) <= 44 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING GOING MERRY...", "Landing on East Blue Sea...", false);
                wait_frames(26);
                set_sea_spawn_near_island(prog, 14, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 58 && abs_fx(py - landmarks[i].y) < 58)
                    {
                        set_portrait(portrait, (i == 0 || i == 3) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, (i == 0 || i == 3));
                        dialog_open = true; dialog_cooldown = 14; break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // ACT 4H: FULL 1536x1536 ISOMETRIC 2.5D SKYPIEA ISLAND EXPLORATION!
    // - Angel Island Cloud House -> Milky Stream -> Giant Jack & Shandora Ruins ->
    //   Stepped Shandorian Pyramid + Golden Belfry Bell!
    // =========================================================================
    GameState run_skypiea_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = SKYPIEA_SPAWN_WX;
        bn::fixed ly = SKYPIEA_SPAWN_WY;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_SKYPIEA_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_SKYPIEA_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_SKYPIEA_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_SKYPIEA_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(SKYPIEA_CAM_MIN_X), bn::fixed(SKYPIEA_CAM_MAX_X));
        bn::fixed cy = clamp_fx(ly, bn::fixed(SKYPIEA_CAM_MIN_Y), bn::fixed(SKYPIEA_CAM_MAX_Y));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_skypiea.create_bg(0, 0);
        bg.set_camera(cam);
        bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();

        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_skypiea_fg.create_bg(0, 0);
        bg_fg.set_camera(cam);
        bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0);
        ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[12] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh, &sanji, &sanji_sh,
            &dust, &vfx
        };
        for(int i = 0; i < 12; ++i) { w_sprs[i]->set_camera(cam); w_sprs[i]->set_bg_priority(2); }
        vfx.set_bg_priority(1); vfx.set_z_order(-250);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false); portrait.set_bg_priority(0); portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true); hud.clear(); text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud); text_gen.generate(tx, 64, l2, hud);
        };
        auto hide_hud = [&]() { hud.clear(); portrait.set_visible(false); ui_bg.set_visible(false); };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true) { bn::core::update(); if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break; }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[4] = {
            {  64,  144, "ANGEL ISLAND:",      "Conis's cloud dome & White Sea!"},
            { 160,  -80, "MILKY STREAM:",      "Sky river into Upper Yard!"},
            {  32, -240, "GIANT JACK VINE:",   "Shandora ruins & giant stalk!"},
            { 208, -264, "GOLDEN BELFRY:",     "Shandorian pyramid & bell!"}
        };

        fade_in();
        blocking_say("LUFFY:", "SKYPIEA!! A sea of clouds and a golden bell!", true);

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_sea_ocean_palette(bg_pal, tick / 6);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22); vfx.set_visible(false); hide_hud();
                continue;
            }

            if(dust_t > 0) { --dust_t; dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG); if(dust_t == 0) dust.set_visible(false); }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_SKYPIEA_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_SKYPIEA_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_SKYPIEA_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_SKYPIEA_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_SKYPIEA_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed())) { dialog_open = false; dialog_cooldown = 14; hide_hud(); }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_SKYPIEA_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_SKYPIEA_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0; walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2) { dust.set_visible(true); dust.set_position(px - dx * 3, py + 12); dust.set_z_order(200); dust_t = 9; }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly); zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            // Descend back to Jaya on [A] when near Angel Island cloud shore (px <= 44, py >= 156)
            if(px <= 44 && py >= 156 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                blocking_say("LUFFY:", "Descending back to Jaya!!", true);
                fade_out();
                return GameState::JAYA_EXPLORE;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 4; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 58 && abs_fx(py - landmarks[i].y) < 58)
                    {
                        set_portrait(portrait, (i == 0 || i == 3) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, (i == 0 || i == 3));
                        dialog_open = true; dialog_cooldown = 14; break;
                    }
                }
            }
        }
    }


    // =========================================================================
    // ACT 4G: FULL 1536x1536 ISOMETRIC 2.5D WATER 7 (CITY OF WATER!)
    // - South Harbor Pier -> Lower Quay & Franky Family -> Venetian Plaza ->
    //   Galley-La Dock 1 Slips -> Galley-La HQ Terrace & Summit Fountain!
    // =========================================================================
    GameState run_water_7_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = -48, ly = 280;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_WATER_7_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_WATER_7_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_WATER_7_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_WATER_7_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_water_7.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_water_7_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        AmbientMotes motes(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0); ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(-204, 348, 3)
            : bn::sprite_items::boat_battle.create_sprite(-204, 352, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh, &sanji, &sanji_sh,
            &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i) { w_sprs[i]->set_camera(cam); w_sprs[i]->set_bg_priority(2); }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1); vfx.set_z_order(-250);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false); portrait.set_bg_priority(0); portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true); hud.clear(); text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud); text_gen.generate(tx, 64, l2, hud);
        };
        auto hide_hud = [&]() { hud.clear(); portrait.set_visible(false); ui_bg.set_visible(false); };
        auto blocking_say = [&](const char* speaker, const char* line, bool luffy_port) {
            set_portrait(portrait, luffy_port ? 0 : -1);
            show_hud(speaker, line, luffy_port);
            wait_frames(18);
            while(true) { bn::core::update(); if(bn::keypad::a_pressed() || bn::keypad::b_pressed()) break; }
            hide_hud();
        };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            {   48,  260, "LOWER HARBOR QUAY:",  "Canal stairs & city docks!"  },
            { -192,  268, "FRANKY HOUSE:",       "Franky Family scrap yard!"   },
            {  -32,   60, "VENETIAN PLAZA:",     "Fountain & canal bridges!"   },
            {  416,   60, "GALLEY-LA DOCK 1:",   "Master shipwright drydocks!" },
            {  -32,  -96, "GALLEY-LA HQ:",       "Iceburg & summit terrace!"   }
        };

        fade_in();
        blocking_say("LUFFY:", "WHOA! Water 7 has waterfalls everywhere!", true);
        blocking_say("NAMI:", "Let's check Galley-La Dock 1 for Going Merry!", false);

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22); vfx.set_visible(false); hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(348 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(352 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0) { --dust_t; dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG); if(dust_t == 0) dust.set_visible(false); }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_WATER_7_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_WATER_7_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_WATER_7_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_WATER_7_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_WATER_7_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed())) { dialog_open = false; dialog_cooldown = 14; hide_hud(); }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_WATER_7_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_WATER_7_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0; walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2) { dust.set_visible(true); dust.set_position(px - dx * 3, py + 12); dust.set_z_order(200); dust_t = 9; }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly); zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            if(((px <= -76 && py >= 288) || (abs_fx(px + 96) <= 56 && py >= 316)) && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING SHIP...", "Sailing into Grand Line!", false);
                wait_frames(24);
                set_sea_spawn_near_island(prog, 16, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 58 && abs_fx(py - landmarks[i].y) < 58)
                    {
                        bool show_p = (i == 0 || i == 4) && prog.active_char == 0;
                        set_portrait(portrait, show_p ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, show_p);
                        dialog_open = true; dialog_cooldown = 14; break;
                    }
                }
            }
        }
    }

    // =========================================================================
    // PARADISE: ENIES LOBBY — THE JUDICIAL ISLAND (1536x1536 DUAL-LAYER 4BPP!)
    //   - 3 Connected Islands over the Waterfall Abyss via Stone Viaduct Bridges
    //   - South Gate Island <-> Main Judicial Plaza <-> Upper Marine HQ Castle
    //   - Full 5-Hero [SELECT] Swap + Obstacle-Avoiding Crew AI + Moored Ship
    // =========================================================================
    GameState run_enies_lobby_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = 0, ly = -8;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_ENIES_LOBBY_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_ENIES_LOBBY_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_ENIES_LOBBY_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_ENIES_LOBBY_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_enies_lobby.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_enies_lobby_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        AmbientMotes motes(1);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0); ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(0, 310, 3)
            : bn::sprite_items::boat_battle.create_sprite(0, 314, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh,
            &usopp, &usopp_sh, &sanji, &sanji_sh, &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i) { w_sprs[i]->set_camera(cam); w_sprs[i]->set_bg_priority(2); }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1); vfx.set_z_order(-250);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false); portrait.set_bg_priority(0); portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true); hud.clear(); text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud); text_gen.generate(tx, 64, l2, hud);
        };
        auto hide_hud = [&]() { hud.clear(); portrait.set_visible(false); ui_bg.set_visible(false); };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[5] = {
            {   0,  232, "MAIN FRONT GATE:",  "Giant emerald gate of Enies Lobby!" },
            {   0,  168, "SOUTH VIADUCT:",    "Stone bridge over the abyss!"       },
            {   0,   -8, "JUDICIAL PLAZA:",   "Town of the never-setting sun!"     },
            {   0, -360, "BRIDGE OF HESIT.:", "Path to the Tower of Law!"          },
            {   0, -400, "TOWER OF LAW HQ:",  "CP9 & Spandam's Judicial Fortress!" }
        };

        fade_in();

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22); vfx.set_visible(false); hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(310 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(314 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0) { --dust_t; dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG); if(dust_t == 0) dust.set_visible(false); }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_ENIES_LOBBY_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_ENIES_LOBBY_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_ENIES_LOBBY_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_ENIES_LOBBY_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_ENIES_LOBBY_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed())) { dialog_open = false; dialog_cooldown = 14; hide_hud(); }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_ENIES_LOBBY_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_ENIES_LOBBY_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0; walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2) { dust.set_visible(true); dust.set_position(px - dx * 3, py + 12); dust_t = 9; }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly); zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            // Board ship at South Gate Island (0, 232..268) to sail back into Paradise!
            if(abs_fx(px) <= 64 && py >= 232 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING SHIP...", "Sailing into Paradise!", false);
                wait_frames(24);
                set_sea_spawn_near_island(prog, 17, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 5; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 60 && abs_fx(py - landmarks[i].y) < 60)
                    {
                        set_portrait(portrait, (i == 0 || i == 4) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, (i == 0 || i == 4));
                        dialog_open = true; dialog_cooldown = 14; break;
                    }
                }
            }
        }
    }



    GameState run_thriller_bark_explore(bn::sprite_text_generator& text_gen, WorldProgress& prog)
    {
        bn::bg_palettes::set_transparent_color(bn::colors::black);

        bn::fixed lx = 0, ly = 280;
        bn::fixed zx = lx, zy = ly, nx_p = lx, ny_p = ly, ux_p = lx, uy_p = ly, sx_p = lx, sy_p = ly;
        place_crew_safe_1536(COLL_THRILLER_BARK_1536, lx, ly, zx, zy, 1);
        place_crew_safe_1536(COLL_THRILLER_BARK_1536, lx, ly, nx_p, ny_p, 2);
        place_crew_safe_1536(COLL_THRILLER_BARK_1536, lx, ly, ux_p, uy_p, 3);
        place_crew_safe_1536(COLL_THRILLER_BARK_1536, lx, ly, sx_p, sy_p, 4);

        bn::fixed cx = clamp_fx(lx, bn::fixed(-648), bn::fixed(648));
        bn::fixed cy = clamp_fx(ly, bn::fixed(-688), bn::fixed(688));
        bn::camera_ptr cam = bn::camera_ptr::create(cx, cy);

        bn::regular_bg_ptr bg = bn::regular_bg_items::bg_thriller_bark.create_bg(0, 0);
        bg.set_camera(cam); bg.set_priority(3);
        bn::bg_palette_ptr bg_pal = bg.palette();
        bn::regular_bg_ptr bg_fg = bn::regular_bg_items::bg_thriller_bark_fg.create_bg(0, 0);
        bg_fg.set_camera(cam); bg_fg.set_priority(1);
        AmbientMotes motes(0);

        bn::regular_bg_ptr ui_bg = bn::regular_bg_items::bg_ui_dialog.create_bg(0, 0);
        ui_bg.set_priority(0); ui_bg.set_visible(false);

        bn::sprite_ptr luffy = bn::sprite_items::luffy_walk.create_sprite(lx, ly, 4);
        bn::sprite_ptr luffy_sh = bn::sprite_items::ui_fx.create_sprite(lx, ly + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr zoro = bn::sprite_items::npc_zoro.create_sprite(zx, zy, 0);
        bn::sprite_ptr zoro_sh = bn::sprite_items::ui_fx.create_sprite(zx, zy + 13, UI_GROUND_SHADOW);
        bn::sprite_ptr nami = bn::sprite_items::npc_nami.create_sprite(nx_p, ny_p, 0);
        bn::sprite_ptr nami_sh = bn::sprite_items::ui_fx.create_sprite(nx_p, ny_p + 13, UI_GROUND_SHADOW);
        nami.set_visible(prog.nami_joined); nami_sh.set_visible(prog.nami_joined);
        bn::sprite_ptr usopp = bn::sprite_items::npc_usopp.create_sprite(ux_p, uy_p, 0);
        bn::sprite_ptr usopp_sh = bn::sprite_items::ui_fx.create_sprite(ux_p, uy_p + 13, UI_GROUND_SHADOW);
        usopp.set_visible(prog.usopp_joined); usopp_sh.set_visible(prog.usopp_joined);
        bn::sprite_ptr sanji = bn::sprite_items::npc_sanji.create_sprite(sx_p, sy_p, 0);
        bn::sprite_ptr sanji_sh = bn::sprite_items::ui_fx.create_sprite(sx_p, sy_p + 13, UI_GROUND_SHADOW);
        sanji.set_visible(prog.sanji_joined); sanji_sh.set_visible(prog.sanji_joined);

        bn::sprite_ptr boat = (prog.ship_tier >= 1)
            ? bn::sprite_items::going_merry.create_sprite(0, 356, 3)
            : bn::sprite_items::boat_battle.create_sprite(0, 360, 0);
        bn::sprite_ptr dust = bn::sprite_items::ui_fx.create_sprite(lx, ly + 12, UI_DUST_SM);
        dust.set_visible(false);
        bn::sprite_ptr vfx = bn::sprite_items::ui_fx.create_sprite(0, 0, UI_PARRY_SPARK);
        vfx.set_visible(false);

        bn::sprite_ptr* w_sprs[13] = {
            &luffy, &luffy_sh, &zoro, &zoro_sh, &nami, &nami_sh, &usopp, &usopp_sh, &sanji, &sanji_sh,
            &boat, &dust, &vfx
        };
        for(int i = 0; i < 13; ++i) { w_sprs[i]->set_camera(cam); w_sprs[i]->set_bg_priority(2); }
        boat.set_z_order(-40);
        vfx.set_bg_priority(1); vfx.set_z_order(-250);

        bn::sprite_ptr portrait = bn::sprite_items::port_luffy.create_sprite(-96, 57, 0);
        portrait.set_visible(false); portrait.set_bg_priority(0); portrait.set_z_order(-450);

        bn::vector<bn::sprite_ptr, 64> hud;
        auto show_hud = [&](const char* l1, const char* l2, bool with_port) {
            ui_bg.set_visible(true); hud.clear(); text_gen.set_left_alignment();
            int tx = with_port ? -74 : -106;
            text_gen.generate(tx, 50, l1, hud); text_gen.generate(tx, 64, l2, hud);
        };
        auto hide_hud = [&]() { hud.clear(); portrait.set_visible(false); ui_bg.set_visible(false); };

        struct LandmarkInfo { int x; int y; const char* title; const char* desc; };
        const LandmarkInfo landmarks[4] = {
            { 0,  280, "SOUTH MOUTH GATE:",   "The giant jaws of Thriller Bark!" },
            { 0,  152, "HAUNTED AVENUE:",     "Graves & dead trees in the fog!"  },
            { 0,   24, "MAST MANSION PLAZA:", "Gecko Moria's Gothic Castle!"     },
            { 0, -136, "COLOSSAL MAST:",      "Three banners of Thriller Bark!"  }
        };

        fade_in();

        Facing dir = Facing::UP;
        int walk_t = 0, walk_s = 0, tick = 0, dust_t = 0, dialog_cooldown = 0;
        bool dialog_open = false;

        while(true)
        {
            bn::core::update();
            ++tick;
            animate_mana_island_palette(bg_pal, tick);
            motes.update(tick);
            if(dialog_cooldown > 0) --dialog_cooldown;

            if(!dialog_open && bn::keypad::select_pressed())
            {
                for(int tries = 0; tries < 5; ++tries)
                {
                    prog.active_char = (prog.active_char + 1) % 5;
                    if(prog.active_char == 0 || prog.active_char == 1) break;
                    if(prog.active_char == 2 && prog.nami_joined) break;
                    if(prog.active_char == 3 && prog.usopp_joined) break;
                    if(prog.active_char == 4 && prog.sanji_joined) break;
                }
                prog.playing_zoro = (prog.active_char == 1);
                bn::fixed sx = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
                bn::fixed sy = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));
                vfx.set_visible(true); vfx.set_item(bn::sprite_items::ui_fx, UI_PARRY_SPARK); vfx.set_position(sx, sy);
                show_hud("CHARACTER SWAP!",
                         prog.active_char == 0 ? "Now controlling: LUFFY" :
                         (prog.active_char == 1 ? "Now controlling: ZORO" :
                         (prog.active_char == 2 ? "Now controlling: NAMI" :
                         (prog.active_char == 3 ? "Now controlling: USOPP" : "Now controlling: SANJI"))),
                         prog.active_char == 0);
                wait_frames(22); vfx.set_visible(false); hide_hud();
                continue;
            }

            if(prog.ship_tier >= 1) { boat.set_item(bn::sprite_items::going_merry, 3); boat.set_y(356 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 18) % 2 == 0) ? bn::fixed(2) : bn::fixed(-2)); }
            else { boat.set_item(bn::sprite_items::boat_battle, (tick / 18) % 4); boat.set_y(360 + ((tick / 18) % 2)); set_tilt(boat, ((tick / 16) % 2 == 0) ? bn::fixed(3) : bn::fixed(-3)); }

            if(dust_t > 0) { --dust_t; dust.set_item(bn::sprite_items::ui_fx, (dust_t > 4) ? UI_DUST_SM : UI_DUST_LG); if(dust_t == 0) dust.set_visible(false); }

            bn::fixed& px = (prog.active_char == 0) ? lx : ((prog.active_char == 1) ? zx : ((prog.active_char == 2) ? nx_p : ((prog.active_char == 3) ? ux_p : sx_p)));
            bn::fixed& py = (prog.active_char == 0) ? ly : ((prog.active_char == 1) ? zy : ((prog.active_char == 2) ? ny_p : ((prog.active_char == 3) ? uy_p : sy_p)));

            {
                bn::fixed cx_a[5] = {lx, zx, nx_p, ux_p, sx_p}; bn::fixed cy_a[5] = {ly, zy, ny_p, uy_p, sy_p};
                bool ca_a[5] = {true, true, prog.nami_joined, prog.usopp_joined, prog.sanji_joined};
                if(prog.active_char != 0) update_crew_ai_1536(COLL_THRILLER_BARK_1536, 0, prog.active_char, luffy, luffy_sh, lx, ly, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.active_char != 1) update_crew_ai_1536(COLL_THRILLER_BARK_1536, 1, prog.active_char, zoro, zoro_sh, zx, zy, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.nami_joined && prog.active_char != 2) update_crew_ai_1536(COLL_THRILLER_BARK_1536, 2, prog.active_char, nami, nami_sh, nx_p, ny_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.usopp_joined && prog.active_char != 3) update_crew_ai_1536(COLL_THRILLER_BARK_1536, 3, prog.active_char, usopp, usopp_sh, ux_p, uy_p, px, py, cx_a, cy_a, ca_a, tick);
                if(prog.sanji_joined && prog.active_char != 4) update_crew_ai_1536(COLL_THRILLER_BARK_1536, 4, prog.active_char, sanji, sanji_sh, sx_p, sy_p, px, py, cx_a, cy_a, ca_a, tick);
            }

            luffy.set_z_order(-(ly.integer() + 14)); luffy_sh.set_position(lx, ly + 13); luffy_sh.set_z_order(200);
            zoro.set_z_order(-(zy.integer() + 14)); zoro_sh.set_position(zx, zy + 13); zoro_sh.set_z_order(200);
            if(nami.visible()) { nami.set_z_order(-(ny_p.integer() + 14)); nami_sh.set_position(nx_p, ny_p + 13); nami_sh.set_z_order(200); }
            if(usopp.visible()) { usopp.set_z_order(-(uy_p.integer() + 14)); usopp_sh.set_position(ux_p, uy_p + 13); usopp_sh.set_z_order(200); }
            if(sanji.visible()) { sanji.set_z_order(-(sy_p.integer() + 14)); sanji_sh.set_position(sx_p, sy_p + 13); sanji_sh.set_z_order(200); }

            bn::fixed look_x = (dir == Facing::RIGHT) ? 16 : (dir == Facing::LEFT ? -16 : 0);
            bn::fixed look_y = (dir == Facing::DOWN) ? 20 : (dir == Facing::UP ? -8 : 8);
            update_camera_1536(cam, cx, cy, px + look_x, py + look_y);

            if(dialog_open)
            {
                if(dialog_cooldown == 0 && (bn::keypad::a_pressed() || bn::keypad::b_pressed())) { dialog_open = false; dialog_cooldown = 14; hide_hud(); }
                continue;
            }

            bn::fixed dx = 0, dy = 0;
            if(bn::keypad::left_held()) { dx = bn::fixed(-1.8); dir = Facing::LEFT; }
            else if(bn::keypad::right_held()) { dx = bn::fixed(1.8); dir = Facing::RIGHT; }
            if(bn::keypad::up_held()) { dy = bn::fixed(-1.8); dir = Facing::UP; }
            else if(bn::keypad::down_held()) { dy = bn::fixed(1.8); dir = Facing::DOWN; }

            if(dx != 0 || dy != 0)
            {
                bn::fixed nx = px + dx;
                if(map_box_walkable_1536(COLL_THRILLER_BARK_1536, nx.integer(), (py + 10).integer(), 5, 4)) px = nx;
                bn::fixed ny = py + dy;
                if(map_box_walkable_1536(COLL_THRILLER_BARK_1536, px.integer(), (ny + 10).integer(), 5, 4)) py = ny;
                if(++walk_t >= TICKS_PER_WALK_FRAME)
                {
                    walk_t = 0; walk_s = (walk_s + 1) & 3;
                    if(walk_s == 0 || walk_s == 2) { dust.set_visible(true); dust.set_position(px - dx * 3, py + 12); dust_t = 9; }
                }
                if(prog.active_char == 0) set_luffy_walk(luffy, dir, WALK_SEQ[walk_s]);
                else if(prog.active_char == 1) set_zoro_walk(zoro, dir, walk_s, true);
                else if(prog.active_char == 2) set_nami_walk(nami, dir, walk_s, true);
                else if(prog.active_char == 3) set_usopp_walk(usopp, dir, walk_s, true);
                else set_sanji_walk(sanji, dir, walk_s, true);
            }
            else
            {
                walk_t = 0; walk_s = 0;
                if(prog.active_char == 0) { set_luffy_walk(luffy, dir, 0); apply_breath(luffy, tick, 0); }
                else if(prog.active_char == 1) { set_zoro_walk(zoro, dir, 0, false); apply_breath(zoro, tick, 0); }
                else if(prog.active_char == 2) { set_nami_walk(nami, dir, 0, false); apply_breath(nami, tick, 0); }
                else if(prog.active_char == 3) { set_usopp_walk(usopp, dir, 0, false); apply_breath(usopp, tick, 0); }
                else { set_sanji_walk(sanji, dir, 0, false); apply_breath(sanji, tick, 0); }
            }
            luffy.set_position(lx, ly); zoro.set_position(zx, zy);
            if(prog.nami_joined) nami.set_position(nx_p, ny_p);
            if(prog.usopp_joined) usopp.set_position(ux_p, uy_p);
            if(prog.sanji_joined) sanji.set_position(sx_p, sy_p);

            // Board ship at South Mouth Gate (0, 260..300) to sail back into Florian Triangle!
            if(abs_fx(px) <= 64 && py >= 260 && dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                show_hud("BOARDING SHIP...", "Sailing into Florian Triangle!", false);
                wait_frames(24);
                set_sea_spawn_near_island(prog, 18, 165, 160);
                fade_out();
                return GameState::EAST_BLUE_SAILING;
            }

            if(dialog_cooldown == 0 && bn::keypad::a_pressed())
            {
                for(int i = 0; i < 4; ++i)
                {
                    if(abs_fx(px - landmarks[i].x) < 60 && abs_fx(py - landmarks[i].y) < 60)
                    {
                        set_portrait(portrait, (i == 0 || i == 2) ? 0 : -1);
                        show_hud(landmarks[i].title, landmarks[i].desc, (i == 0 || i == 2));
                        dialog_open = true; dialog_cooldown = 14; break;
                    }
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

    FightStats stats = {120, 0, 1};
    WorldProgress prog = {};
    GameState state = run_title_menu(text_gen, prog);
    bn::core::update(); // Flush title screen BG/sprite VRAM before entering first scene

    while(true)
    {
        switch(state)
        {
            case GameState::TITLE_MENU:
                state = run_title_menu(text_gen, prog);
                break;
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
            case GameState::ORANGE_TOWN_EXPLORE:
                state = run_orange_town_explore(text_gen, prog);
                break;
            case GameState::SYRUP_VILLAGE_EXPLORE:
                state = run_syrup_village_explore(text_gen, prog);
                break;
            case GameState::BARATIE_EXPLORE:
                state = run_baratie_explore(text_gen, prog);
                break;
            case GameState::ARLONG_PARK_EXPLORE:
                state = run_arlong_park_explore(text_gen, prog);
                break;
            case GameState::LOGUETOWN_EXPLORE:
                state = run_loguetown_explore(text_gen, prog);
                break;
            case GameState::ALVIDA_SHIP_ARC:
                state = run_alvida_ship_arc(text_gen, prog);
                break;
            case GameState::MARINE_TOWER_ARC:
                state = run_marine_tower_arc(text_gen, prog);
                break;
            case GameState::SHELLS_TOWN_MORGAN:
                state = run_shells_town_morgan(text_gen, stats, prog);
                break;
            case GameState::ORANGE_TOWN_BOSS_ARC:
                state = run_orange_town_boss_arc(text_gen, prog);
                break;
            case GameState::SYRUP_VILLAGE_BOSS_ARC:
                state = run_syrup_village_boss_arc(text_gen, prog);
                break;
            case GameState::BARATIE_BOSS_ARC:
                state = run_baratie_boss_arc(text_gen, prog);
                break;
            case GameState::ARLONG_PARK_BOSS_ARC:
                state = run_arlong_park_boss_arc(text_gen, prog);
                break;
            case GameState::LOGUETOWN_BOSS_ARC:
                state = run_loguetown_boss_arc(text_gen, prog);
                break;
            case GameState::REVERSE_MOUNTAIN_ARC:
                state = run_reverse_mountain_arc(text_gen, prog);
                break;
            case GameState::TWIN_CAPE_LABOON_ARC:
                state = run_twin_cape_laboon_arc(text_gen, prog);
                break;
            case GameState::WHISKY_PEAK_EXPLORE:
                state = run_whisky_peak_explore(text_gen, prog);
                break;
            case GameState::LITTLE_GARDEN_EXPLORE:
                state = run_little_garden_explore(text_gen, prog);
                break;
            case GameState::DRUM_ISLAND_EXPLORE:
                state = run_drum_island_explore(text_gen, prog);
                break;
            case GameState::ALABASTA_EXPLORE:
                state = run_alabasta_explore(text_gen, prog);
                break;
            case GameState::JAYA_EXPLORE:
                state = run_jaya_explore(text_gen, prog);
                break;
            case GameState::SKYPIEA_ASCENT_CUTSCENE:
                state = run_skypiea_ascent_cutscene(text_gen, prog);
                break;
            case GameState::SKYPIEA_EXPLORE:
                state = run_skypiea_explore(text_gen, prog);
                break;
            case GameState::WATER_7_EXPLORE:
                state = run_water_7_explore(text_gen, prog);
                break;
            case GameState::ENIES_LOBBY_EXPLORE:
                state = run_enies_lobby_explore(text_gen, prog);
                break;
            case GameState::THRILLER_BARK_EXPLORE:
                state = run_thriller_bark_explore(text_gen, prog);
                break;
            case GameState::SABAODY_EXPLORE:
                state = run_sabaody_explore(text_gen, prog);
                break;
            case GameState::AMAZON_LILY_EXPLORE:
                state = run_amazon_lily_explore(text_gen, prog);
                break;
            case GameState::IMPEL_DOWN_EXPLORE:
                state = run_impel_down_explore(text_gen, prog);
                break;
            case GameState::MARINEFORD_EXPLORE:
                state = run_marineford_explore(text_gen, prog);
                break;
            case GameState::FMI_ARRIVAL_CUTSCENE:
                state = run_fmi_arrival_cutscene(text_gen, prog);
                break;
            case GameState::FMI_ZONE1_EXPLORE:
                state = run_fmi_zone_explore(text_gen, prog, 1);
                break;
            case GameState::FMI_ZONE2_EXPLORE:
                state = run_fmi_zone_explore(text_gen, prog, 2);
                break;
            case GameState::FMI_ZONE3_EXPLORE:
                state = run_fmi_zone_explore(text_gen, prog, 3);
                break;
            case GameState::FMI_ZONE4_EXPLORE:
                state = run_fmi_zone_explore(text_gen, prog, 4);
                break;
            case GameState::FMI_ZONE5_EXPLORE:
                state = run_fmi_zone_explore(text_gen, prog, 5);
                break;
            case GameState::FMI_ZONE6_EXPLORE:
                state = run_fmi_zone_explore(text_gen, prog, 6);
                break;
            case GameState::PH_ARRIVAL_CUTSCENE:
                state = run_ph_arrival_cutscene(text_gen, prog);
                break;
            case GameState::PH_ZONE1_EXPLORE:
                state = run_ph_zone_explore(text_gen, prog, 1);
                break;
            case GameState::PH_ZONE2_EXPLORE:
                state = run_ph_zone_explore(text_gen, prog, 2);
                break;
            case GameState::PH_ZONE3_EXPLORE:
                state = run_ph_zone_explore(text_gen, prog, 3);
                break;
            case GameState::PH_ZONE4_EXPLORE:
                state = run_ph_zone_explore(text_gen, prog, 4);
                break;
            case GameState::PH_ZONE5_EXPLORE:
                state = run_ph_zone_explore(text_gen, prog, 5);
                break;
            case GameState::DR_ARRIVAL_CUTSCENE:
                state = run_dr_arrival_cutscene(text_gen, prog);
                break;
            case GameState::DR_ZONE1_EXPLORE:
                state = run_dr_zone_explore(text_gen, prog, 1);
                break;
            case GameState::DR_ZONE2_EXPLORE:
                state = run_dr_zone_explore(text_gen, prog, 2);
                break;
            case GameState::DR_ZONE3_EXPLORE:
                state = run_dr_zone_explore(text_gen, prog, 3);
                break;
            case GameState::DR_ZONE4_EXPLORE:
                state = run_dr_zone_explore(text_gen, prog, 4);
                break;
            case GameState::DR_ZONE5_EXPLORE:
                state = run_dr_zone_explore(text_gen, prog, 5);
                break;
            case GameState::DR_ZONE6_EXPLORE:
                state = run_dr_zone_explore(text_gen, prog, 6);
                break;
            case GameState::ZOU_ARRIVAL_CUTSCENE:
                state = run_nw_arrival_cutscene(text_gen, prog, 27);
                break;
            case GameState::ZOU_ZONE1_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 27, 1);
                break;
            case GameState::ZOU_ZONE2_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 27, 2);
                break;
            case GameState::ZOU_ZONE3_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 27, 3);
                break;
            case GameState::ZOU_ZONE4_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 27, 4);
                break;
            case GameState::WCI_ARRIVAL_CUTSCENE:
                state = run_nw_arrival_cutscene(text_gen, prog, 28);
                break;
            case GameState::WCI_ZONE1_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 28, 1);
                break;
            case GameState::WCI_ZONE2_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 28, 2);
                break;
            case GameState::WCI_ZONE3_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 28, 3);
                break;
            case GameState::WCI_ZONE4_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 28, 4);
                break;
            case GameState::WCI_ZONE5_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 28, 5);
                break;
            case GameState::WANO_ARRIVAL_CUTSCENE:
                state = run_nw_arrival_cutscene(text_gen, prog, 29);
                break;
            case GameState::WANO_ZONE1_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 1);
                break;
            case GameState::WANO_ZONE2_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 2);
                break;
            case GameState::WANO_ZONE3_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 3);
                break;
            case GameState::WANO_ZONE4_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 4);
                break;
            case GameState::WANO_ZONE5_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 5);
                break;
            case GameState::WANO_ZONE6_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 6);
                break;
            case GameState::WANO_ZONE7_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 7);
                break;
            case GameState::WANO_ZONE8_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 29, 8);
                break;
            case GameState::EGGHEAD_ARRIVAL_CUTSCENE:
                state = run_nw_arrival_cutscene(text_gen, prog, 30);
                break;
            case GameState::ELBAF_ARRIVAL_CUTSCENE:
                state = run_nw_arrival_cutscene(text_gen, prog, 31);
                break;
            case GameState::EGGHEAD_ZONE1_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 30, 1);
                break;
            case GameState::EGGHEAD_ZONE2_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 30, 2);
                break;
            case GameState::EGGHEAD_ZONE3_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 30, 3);
                break;
            case GameState::EGGHEAD_ZONE4_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 30, 4);
                break;
            case GameState::EGGHEAD_ZONE5_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 30, 5);
                break;
            case GameState::EGGHEAD_ZONE6_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 30, 6);
                break;
            case GameState::ELBAF_ZONE1_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 31, 1);
                break;
            case GameState::ELBAF_ZONE2_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 31, 2);
                break;
            case GameState::ELBAF_ZONE3_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 31, 3);
                break;
            case GameState::ELBAF_ZONE4_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 31, 4);
                break;
            case GameState::ELBAF_ZONE5_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 31, 5);
                break;
            case GameState::ELBAF_ZONE6_EXPLORE:
                state = run_nw_zone_explore(text_gen, prog, 31, 6);
                break;
            case GameState::VICTORY_SCREEN:
                state = run_victory_screen(text_gen, stats, prog);
                break;
            default:
                state = GameState::FOOSHA_VILLAGE;
                break;
        }
        bn::core::update(); // Flush previous scene BG/sprite/palette VRAM before next scene allocates
    }
}
// === END OF 6-ISLAND EAST BLUE 1536x1536 V4 MAIN.CPP ===
