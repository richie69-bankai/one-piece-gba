#ifndef SAVE_DATA_H
#define SAVE_DATA_H

#include "bn_sram.h"

constexpr unsigned int SAVE_MAGIC = 0x4F504742U; // "OPGB"
constexpr unsigned short SAVE_VERSION = 1;

struct SaveSlot
{
    unsigned int magic;
    unsigned short version;
    unsigned short story_step; // 0=Foosha, 1=SeaKingClear, 2=AlvidaClear, 3=MorganClear, 4=BuggyClear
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
