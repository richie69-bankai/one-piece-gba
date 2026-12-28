#ifndef GAME_PROGRESSION_H
#define GAME_PROGRESSION_H

#include <cstdint>

// =============================================================================
// ONE PIECE GBA — UNIFIED GAME PROGRESSION (QUEST / SKILLS / CREW / BAG)
// =============================================================================

constexpr int MAIN_STORY_ARC_COUNT = 8;
constexpr const char* MAIN_STORY_ARCS[MAIN_STORY_ARC_COUNT] = {
    "1. EAST BLUE: ROMANCE DAWN",
    "2. ALABASTA: DESERT KINGDOM",
    "3. SKYPIEA: SKY ISLAND",
    "4. WATER 7 & ENIES LOBBY",
    "5. THRILLER BARK",
    "6. SABAODY ARCHIPELAGO",
    "7. IMPEL DOWN",
    "8. MARINEFORD WAR",
};

constexpr int DAWN_QUEST_STEPS = 5;
constexpr const char* DAWN_ISLAND_QUESTS[DAWN_QUEST_STEPS] = {
    "1. Makino: Hunt Giant Boar",
    "2. Mayor: Clear Bandit Camp",
    "3. Dadan: Visit Mt. Corvo",
    "4. Report Back at Foosha",
    "5. Sail from Foosha Dock",
};

// Other islands: empty stubs ready for future population
constexpr int ISLAND_STUB_COUNT = 6;
constexpr const char* ISLAND_STUB_NAMES[ISLAND_STUB_COUNT] = {
    "SHELLS TOWN (STUB)",
    "ORANGE TOWN (STUB)",
    "SYRUP VILLAGE (STUB)",
    "BARATIE (STUB)",
    "ARLONG PARK (STUB)",
    "LOGUETOWN (STUB)",
};

// 24-node Luffy Skill Tree up to Gear 5
constexpr int LUFFY_SKILL_COUNT = 24;
struct SkillNodeDef {
    const char* name;
    uint8_t sp_cost;
    int8_t prereq; // -1 = root
};

constexpr SkillNodeDef LUFFY_SKILLS[LUFFY_SKILL_COUNT] = {
    {"Gomu Pistol",     1, -1},
    {"Gomu Gatling",    1,  0},
    {"Gomu Bazooka",    1,  0},
    {"Gomu Whip",       1,  0},
    {"Gomu Axe",        1,  3},
    {"Gomu Bullet",     1,  1},
    {"Gomu Rocket",     1,  2},
    {"Gomu Balloon",    1,  2},
    {"Gomu Rifle",      2,  5},
    {"Gomu Storm",      2,  1},
    {"Gear 2",          3,  8},
    {"Jet Pistol",      2, 10},
    {"Jet Gatling",     2, 11},
    {"Jet Bazooka",     2, 11},
    {"Gear 3",          3, 10},
    {"Gigant Pistol",   2, 14},
    {"Red Hawk",        3, 11},
    {"Elephant Gun",    3, 15},
    {"Gear 4 Boundman", 4, 16},
    {"Kong Gun",        3, 18},
    {"Gear 4 Snakeman", 4, 18},
    {"Black Mamba",     3, 20},
    {"Gear 5",          5, 19},
    {"Bajrang Gun",     5, 22},
};

// 4 Luffy Passives
constexpr int LUFFY_PASSIVE_COUNT = 4;
struct PassiveDef {
    const char* name;
    uint8_t sp_cost;
};

constexpr PassiveDef LUFFY_PASSIVES[LUFFY_PASSIVE_COUNT] = {
    {"Tough Skin (+20 HP)",    1},
    {"Armament Haki (+ATK)",   2},
    {"Observation (+DODGE)",   2},
    {"Sea Legs (+SPD)",        1},
};

// Crew Roster (up to 3 roaming companions)
constexpr int CREW_MAX_MEMBERS = 6;
constexpr int CREW_MAX_ROAMING = 3;

enum CrewAiStance : uint8_t {
    STANCE_BALANCED = 0,
    STANCE_AGGRESSIVE = 1,
    STANCE_DEFENSIVE = 2,
};

constexpr const char* STANCE_LABELS[3] = {"BAL", "AGG", "DEF"};

struct CrewMemberDef {
    const char* name;
    const char* weapon_tiers[4];
};

constexpr CrewMemberDef CREW_DEFS[CREW_MAX_MEMBERS] = {
    {"ZORO",    {"Wado Ichimonji", "Sandai Kitetsu", "Shusui", "Enma"}},
    {"NAMI",    {"Bo Staff", "Clima-Tact", "Perfect Clima", "Zeus Clima"}},
    {"USOPP",   {"Slingshot", "Kabuto", "Black Kabuto", "Pop Green"}},
    {"SANJI",   {"Black Leg", "Diable Jambe", "Raid Suit", "Ifrit Jambe"}},
    {"CHOPPER", {"Brain Point", "Horn Point", "Kung Fu Pt", "Monster Pt"}},
    {"ROBIN",   {"Dos Fleur", "Cien Fleur", "Gigantesco", "Demonio"}},
};

struct CrewMemberState {
    bool joined;
    uint8_t mastery_rank;   // 1..10
    uint16_t mastery_xp;    // 100 XP per rank
    uint8_t weapon_rank;    // 0..3
    uint8_t ai_stance;      // CrewAiStance
    bool in_roaming_party;  // max 3 true
};

// Bag Items (Healing, Quest/Key, Materials/Rods, Collectibles/Gear)
constexpr int BAG_ITEM_COUNT = 13;

enum BagCategory : uint8_t {
    BAG_HEAL = 0,
    BAG_KEY  = 1,
    BAG_MAT  = 2,
    BAG_GEAR = 3,
};

struct BagItemDef {
    const char* name;
    uint8_t category;
    uint8_t heal_hp;
};

constexpr BagItemDef BAG_ITEMS[BAG_ITEM_COUNT] = {
    {"Meat on Bone",    BAG_HEAL, 40},
    {"Tangerine",       BAG_HEAL, 25},
    {"Sea King Steak",  BAG_HEAL, 80},
    {"Straw Hat",       BAG_KEY,   0},
    {"Foosha Pass",     BAG_KEY,   0},
    {"Log Pose",        BAG_KEY,   0},
    {"Bamboo Rod",      BAG_MAT,   0},
    {"Wild Boar Meat",  BAG_MAT,   0},
    {"Adam Wood",       BAG_MAT,   0},
    {"Bounty Poster",   BAG_GEAR,  0},
    {"Den Den Mushi",   BAG_GEAR,  0},
    {"Haki Bandana",    BAG_GEAR,  0},
    {"Cooked Fish",     BAG_HEAL, 35},
};

struct GameProgression {
    int hp;
    int max_hp;
    uint16_t skill_points;
    uint32_t luffy_skills_mask;   // bits 0..23
    uint8_t luffy_passives_mask;  // bits 0..3
    uint8_t story_arc;            // 0..MAIN_STORY_ARC_COUNT-1
    uint8_t dawn_quest_step;      // 0..DAWN_QUEST_STEPS
    uint32_t side_quests_completed[2]; // reserved for later side quests
    CrewMemberState crew[CREW_MAX_MEMBERS];
    uint8_t bag_qty[BAG_ITEM_COUNT];
    uint8_t world_time;   // 0=Morning, 1=Day, 2=Sunset, 3=Night
    uint16_t fish_caught;
};

inline void init_game_progression(GameProgression& gp)
{
    gp.hp = 100;
    gp.max_hp = 100;
    gp.skill_points = 3;
    gp.luffy_skills_mask = 1u; // Gomu Pistol unlocked by default
    gp.luffy_passives_mask = 0u;
    gp.story_arc = 0;
    gp.dawn_quest_step = 0;
    gp.side_quests_completed[0] = 0u;
    gp.side_quests_completed[1] = 0u;

    for(int i = 0; i < CREW_MAX_MEMBERS; ++i)
    {
        gp.crew[i] = {false, 1, 0, 0, STANCE_BALANCED, false};
    }
    for(int i = 0; i < BAG_ITEM_COUNT; ++i)
    {
        gp.bag_qty[i] = 0;
    }
    gp.bag_qty[0] = 2; // 2x Meat on Bone
    gp.bag_qty[1] = 3; // 3x Tangerine
    gp.bag_qty[3] = 1; // Straw Hat
    gp.bag_qty[6] = 1; // Bamboo Rod
    gp.world_time = 1; // Day
    gp.fish_caught = 0;
}

inline bool can_unlock_skill(const GameProgression& gp, int idx)
{
    if(idx < 0 || idx >= LUFFY_SKILL_COUNT) return false;
    if((gp.luffy_skills_mask & (1u << idx)) != 0u) return false;
    int8_t pre = LUFFY_SKILLS[idx].prereq;
    if(pre >= 0 && (gp.luffy_skills_mask & (1u << pre)) == 0u) return false;
    return gp.skill_points >= LUFFY_SKILLS[idx].sp_cost;
}

inline bool unlock_skill(GameProgression& gp, int idx)
{
    if(!can_unlock_skill(gp, idx)) return false;
    gp.skill_points -= LUFFY_SKILLS[idx].sp_cost;
    gp.luffy_skills_mask |= (1u << idx);
    return true;
}

inline bool unlock_passive(GameProgression& gp, int idx)
{
    if(idx < 0 || idx >= LUFFY_PASSIVE_COUNT) return false;
    if((gp.luffy_passives_mask & (1u << idx)) != 0u) return false;
    if(gp.skill_points < LUFFY_PASSIVES[idx].sp_cost) return false;
    gp.skill_points -= LUFFY_PASSIVES[idx].sp_cost;
    gp.luffy_passives_mask |= uint8_t(1u << idx);
    if(idx == 0) { gp.max_hp += 20; gp.hp += 20; }
    return true;
}

inline int count_roaming_crew(const GameProgression& gp)
{
    int n = 0;
    for(int i = 0; i < CREW_MAX_MEMBERS; ++i)
        if(gp.crew[i].joined && gp.crew[i].in_roaming_party) ++n;
    return n;
}

inline bool toggle_roaming_party(GameProgression& gp, int idx)
{
    if(idx < 0 || idx >= CREW_MAX_MEMBERS || !gp.crew[idx].joined) return false;
    if(gp.crew[idx].in_roaming_party)
    {
        gp.crew[idx].in_roaming_party = false;
        return true;
    }
    if(count_roaming_crew(gp) >= CREW_MAX_ROAMING) return false;
    gp.crew[idx].in_roaming_party = true;
    return true;
}

inline void cycle_crew_stance(GameProgression& gp, int idx)
{
    if(idx < 0 || idx >= CREW_MAX_MEMBERS || !gp.crew[idx].joined) return;
    gp.crew[idx].ai_stance = uint8_t((gp.crew[idx].ai_stance + 1) % 3);
}

inline void award_crew_combat_xp(GameProgression& gp, int xp)
{
    if(xp <= 0) return;
    for(int i = 0; i < CREW_MAX_MEMBERS; ++i)
    {
        if(!gp.crew[i].joined || !gp.crew[i].in_roaming_party) continue;
        gp.crew[i].mastery_xp = uint16_t(gp.crew[i].mastery_xp + xp);
        while(gp.crew[i].mastery_xp >= 100 && gp.crew[i].mastery_rank < 10)
        {
            gp.crew[i].mastery_xp -= 100;
            ++gp.crew[i].mastery_rank;
            if(gp.crew[i].weapon_rank < 3 && (gp.crew[i].mastery_rank % 3) == 0)
                ++gp.crew[i].weapon_rank;
            ++gp.skill_points;
        }
    }
}

inline bool use_bag_item(GameProgression& gp, int idx)
{
    if(idx < 0 || idx >= BAG_ITEM_COUNT) return false;
    if(gp.bag_qty[idx] == 0) return false;
    if(BAG_ITEMS[idx].category != BAG_HEAL) return false;
    if(gp.hp >= gp.max_hp) return false;
    --gp.bag_qty[idx];
    gp.hp += BAG_ITEMS[idx].heal_hp;
    if(gp.hp > gp.max_hp) gp.hp = gp.max_hp;
    return true;
}

#endif
