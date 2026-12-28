#ifndef SAVE_DATA_H
#define SAVE_DATA_H

#include "bn_sram.h"

constexpr unsigned int SAVE_MAGIC = 0x4F504742U; // "OPGB"
constexpr unsigned short SAVE_VERSION = 4;

struct SaveSlot
{
    unsigned int magic;
    unsigned short version;
    unsigned short story_step; // 0=Foosha..5=Kuro, 6=Krieg, 7=Arlong, 8=Loguetown
    unsigned int bounty;
    unsigned int berries;
    unsigned char sea_king_cleared;
    unsigned char alvida_cleared;
    unsigned char morgan_cleared;
    unsigned char coby_rescued;
    unsigned char ship_tier;   // 0=Dinghy, 1=Going Merry
    unsigned char zoro_joined;
    unsigned char buggy_cleared;
    unsigned char nami_joined;
    unsigned char kuro_cleared;
    unsigned char usopp_joined;
    unsigned char krieg_cleared;
    unsigned char sanji_joined;
    unsigned char arlong_cleared;
    unsigned char loguetown_cleared;
    unsigned char world_time; // 0=Morning, 1=Day, 2=Sunset, 3=Night
    unsigned short fish_caught;
};

inline void init_default_save(SaveSlot& s)
{
    s.magic = SAVE_MAGIC;
    s.version = SAVE_VERSION;
    s.story_step = 0;
    s.bounty = 0;
    s.berries = 500;
    s.sea_king_cleared = 0;
    s.alvida_cleared = 0;
    s.morgan_cleared = 0;
    s.coby_rescued = 0;
    s.ship_tier = 0;
    s.zoro_joined = 0;
    s.buggy_cleared = 0;
    s.nami_joined = 0;
    s.kuro_cleared = 0;
    s.usopp_joined = 0;
    s.krieg_cleared = 0;
    s.sanji_joined = 0;
    s.arlong_cleared = 0;
    s.loguetown_cleared = 0;
    s.world_time = 1;
    s.fish_caught = 0;
}

inline bool load_game_sram(SaveSlot& out)
{
    SaveSlot tmp;
    bn::sram::read(tmp);
    if(tmp.magic == SAVE_MAGIC && tmp.version == SAVE_VERSION)
    {
        out = tmp;
        return true;
    }
    init_default_save(out);
    return false;
}

inline void save_game_sram(const SaveSlot& s)
{
    bn::sram::write(s);
}

#endif
