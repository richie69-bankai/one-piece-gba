#ifndef WORLD_REGISTRY_H
#define WORLD_REGISTRY_H

constexpr int WORLD_W = 16384;
constexpr int WORLD_Z_MIN = -3950;
constexpr int WORLD_Z_MAX = 3950;
constexpr int ISLAND_COUNT = 34;

struct IslandNode
{
    const char* name;
    const char* region;
    const char* arc;
    int x;
    int z;
    int landmark_frame;
    int town_id;        // 1=Foosha..23=Marineford, 24=Fish-Man Island
    bool is_passage;
};

constexpr IslandNode WORLD_ISLANDS[ISLAND_COUNT] = {
    {"FOOSHA VILLAGE", "EAST BLUE", "CH.1 ROMANCE DAWN", 14850, -3350, 2, 1, false},
    {"ALVIDA'S SHIP", "EAST BLUE", "CH.1 COBY RESCUE", 13950, -3100, 5, 8, false},
    {"SHELLS TOWN", "EAST BLUE", "CH.1 MORGAN & ZORO", 13000, -2800, 0, 2, false},
    {"ORANGE TOWN", "EAST BLUE", "CH.2 BUGGY ARC", 12050, -2950, 6, 3, false},
    {"SYRUP VILLAGE", "EAST BLUE", "CH.2 USOPP & KURO", 11150, -2500, 7, 4, false},
    {"BARATIE", "EAST BLUE", "CH.2 SANJI & KRIEG", 10400, -2050, 8, 5, false},
    {"ARLONG PARK", "EAST BLUE", "CH.3 NAMI'S ARC", 9650, -2450, 9, 6, false},
    {"LOGUETOWN", "EAST BLUE", "CH.3 GOLD ROGER", 8950, -1950, 0, 7, false},
    {"REVERSE MTN", "RED LINE", "GATE TO PARADISE", 8600, -1620, 3, 10, true},
    {"TWIN CAPE", "PARADISE", "CH.4 LABOON GATE", 8720, 0, 3, 10, true},
    {"WHISKY PEAK", "PARADISE", "CH.4 BAROQUE WKS", 9450, -260, 5, 9, false},
    {"LITTLE GARDEN", "PARADISE", "CH.4 GIANTS ISLE", 10200, 320, 5, 12, false},
    {"DRUM ISLAND", "PARADISE", "CH.4 CHOPPER ARC", 10950, -380, 5, 13, false},
    {"ALABASTA", "PARADISE", "CH.5 CROCODILE", 11750, 180, 5, 14, false},
    {"JAYA", "PARADISE", "CH.6 MOCK TOWN", 12550, -220, 5, 15, false},
    {"SKYPIEA", "SKY SEA", "CH.6 UPPER YARD", 12750, -520, 5, 16, false},
    {"WATER 7", "PARADISE", "CH.7 FRANKY ARC", 13350, -80, 0, 17, false},
    {"ENIES LOBBY", "PARADISE", "CH.7 CP9 ROB LUCCI", 14100, 520, 0, 18, false},
    {"THRILLER BARK", "FLORIAN", "CH.8 BROOK & MORIA", 14750, -360, 5, 19, false},
    {"SABAODY ARCH.", "PARADISE", "CH.9 SABAODY GROVES", 15550, 40, 5, 20, false},
    {"MARINEFORD HQ", "PARADISE", "CH.9 SUMMIT WAR", 15720, 640, 0, 23, false},
    {"AMAZON LILY", "CALM BELT", "CH.9 BOA HANCOCK", 14900, 1280, 5, 21, false},
    {"IMPEL DOWN", "CALM BELT", "CH.9 GREAT PRISON", 15550, 1320, 0, 22, false},
    {"FISH-MAN ISLAND", "NEW WORLD", "CH.10 RYUGU KINGDOM", 650, 0, 5, 24, true},
    {"PUNK HAZARD", "NEW WORLD", "POST-SKIP ICE/FIRE", 1550, -280, 5, 25, false},
    {"DRESSROSA", "NEW WORLD", "DOFLAMINGO ARC", 2600, 240, 0, 26, false},
    {"ZOU", "NEW WORLD", "MINK TRIBE ISLE", 3700, -340, 5, 27, false},
    {"WHOLE CAKE IS.", "NEW WORLD", "BIG MOM / KATAKURI", 4750, 320, 0, 28, false},
    {"WANO COUNTRY", "NEW WORLD", "KAIDO (ONIGASHIMA)", 5850, -160, 4, 29, false},
    {"EGGHEAD ISLAND", "NEW WORLD", "FUTURE ISLAND", 6400, 40, 5, 30, false},
    {"ELBAF", "NEW WORLD", "WARLAND OF GIANTS", 6950, 220, 5, 31, false},
    {"LVNEEL KINGDOM", "NORTH BLUE", "NOLAND'S HOMELAND", 3800, -2800, 2, 0, false},
    {"OHARA RUINS", "WEST BLUE", "ROBIN'S HOMELAND", 3950, 2850, 5, 0, false},
    {"BATERILLA", "SOUTH BLUE", "ACE'S BIRTHPLACE", 12200, 2850, 2, 0, false},
};

constexpr int TRIG_SIN[256] = {
       0,    6,   13,   19,   25,   31,   38,   44,   50,   56,   62,   68,   74,   80,   86,   92,
      98,  104,  109,  115,  121,  126,  132,  137,  142,  147,  152,  157,  162,  167,  172,  177,
     181,  185,  190,  194,  198,  202,  206,  209,  213,  216,  220,  223,  226,  229,  231,  234,
     237,  239,  241,  243,  245,  247,  248,  250,  251,  252,  253,  254,  255,  255,  256,  256,
     256,  256,  256,  255,  255,  254,  253,  252,  251,  250,  248,  247,  245,  243,  241,  239,
     237,  234,  231,  229,  226,  223,  220,  216,  213,  209,  206,  202,  198,  194,  190,  185,
     181,  177,  172,  167,  162,  157,  152,  147,  142,  137,  132,  126,  121,  115,  109,  104,
      98,   92,   86,   80,   74,   68,   62,   56,   50,   44,   38,   31,   25,   19,   13,    6,
       0,   -6,  -13,  -19,  -25,  -31,  -38,  -44,  -50,  -56,  -62,  -68,  -74,  -80,  -86,  -92,
     -98, -104, -109, -115, -121, -126, -132, -137, -142, -147, -152, -157, -162, -167, -172, -177,
    -181, -185, -190, -194, -198, -202, -206, -209, -213, -216, -220, -223, -226, -229, -231, -234,
    -237, -239, -241, -243, -245, -247, -248, -250, -251, -252, -253, -254, -255, -255, -256, -256,
    -256, -256, -256, -255, -255, -254, -253, -252, -251, -250, -248, -247, -245, -243, -241, -239,
    -237, -234, -231, -229, -226, -223, -220, -216, -213, -209, -206, -202, -198, -194, -190, -185,
    -181, -177, -172, -167, -162, -157, -152, -147, -142, -137, -132, -126, -121, -115, -109, -104,
     -98,  -92,  -86,  -80,  -74,  -68,  -62,  -56,  -50,  -44,  -38,  -31,  -25,  -19,  -13,   -6,
};

inline int lut_sin(int a) { return TRIG_SIN[a & 255]; }
inline int lut_cos(int a) { return TRIG_SIN[(a + 64) & 255]; }

inline int wrap_world_x(int x) { return x & 16383; }
inline int wrap_dx(int from_x, int to_x)
{
    int d = (to_x - from_x) & 16383;
    if(d >= 8192) d -= 16384;
    return d;
}
inline bool is_red_line(int x)
{
    int wx = wrap_world_x(x);
    if(wx < 320 || wx > 16064) return true;
    if(wx > 7872 && wx < 8512) return true;
    return false;
}
inline int nearest_red_line_dx(int x)
{
    int d0 = wrap_dx(x, 0);
    int d1 = wrap_dx(x, 8192);
    int a0 = (d0 < 0) ? -d0 : d0;
    int a1 = (d1 < 0) ? -d1 : d1;
    return (a0 <= a1) ? d0 : d1;
}
inline bool is_calm_belt(int z)
{
    return (z >= -1500 && z <= -1024) || (z >= 1024 && z <= 1500);
}
inline const char* get_sea_region_name(int x, int z)
{
    int wx = wrap_world_x(x);
    if(is_calm_belt(z)) return "CALM BELT";
    if(z < -1500) return (wx < 8192) ? "NORTH BLUE" : "EAST BLUE";
    if(z > 1500) return (wx < 8192) ? "WEST BLUE" : "SOUTH BLUE";
    if(wx >= 14350 && wx <= 15200 && z >= -650 && z <= -50) return "FLORIAN TRI.";
    return (wx < 8192) ? "NEW WORLD" : "PARADISE";
}
inline int get_sea_region_id(int x, int z)
{
    int wx = wrap_world_x(x);
    if(is_calm_belt(z)) return 1;
    if(z < -1500 || z > 1500) return 0;
    if(wx >= 14350 && wx <= 15200 && z >= -650 && z <= -50) return 3;
    return (wx < 8192) ? 4 : 2;
}

constexpr int THRILLER_BARK_SPAWN_WX = 0;
constexpr int THRILLER_BARK_SPAWN_WY = 280;
constexpr int THRILLER_BARK_CAM_MIN_X = -640;
constexpr int THRILLER_BARK_CAM_MAX_X = 640;
constexpr int THRILLER_BARK_CAM_MIN_Y = -640;
constexpr int THRILLER_BARK_CAM_MAX_Y = 640;
constexpr int SABAODY_SPAWN_WX = 576;
constexpr int SABAODY_SPAWN_WY = 0;
constexpr int SABAODY_CAM_MIN_X = -640;
constexpr int SABAODY_CAM_MAX_X = 640;
constexpr int SABAODY_CAM_MIN_Y = -640;
constexpr int SABAODY_CAM_MAX_Y = 640;
constexpr int AMAZON_LILY_SPAWN_WX = 280;
constexpr int AMAZON_LILY_SPAWN_WY = 512;
constexpr int AMAZON_LILY_CAM_MIN_X = -640;
constexpr int AMAZON_LILY_CAM_MAX_X = 640;
constexpr int AMAZON_LILY_CAM_MIN_Y = -640;
constexpr int AMAZON_LILY_CAM_MAX_Y = 640;
constexpr int IMPEL_DOWN_SPAWN_WX = 0;
constexpr int IMPEL_DOWN_SPAWN_WY = 408;
constexpr int IMPEL_DOWN_CAM_MIN_X = -640;
constexpr int IMPEL_DOWN_CAM_MAX_X = 640;
constexpr int IMPEL_DOWN_CAM_MIN_Y = -640;
constexpr int IMPEL_DOWN_CAM_MAX_Y = 640;
constexpr int MARINEFORD_SPAWN_WX = 0;
constexpr int MARINEFORD_SPAWN_WY = 152;
constexpr int MARINEFORD_CAM_MIN_X = -640;
constexpr int MARINEFORD_CAM_MAX_X = 640;
constexpr int MARINEFORD_CAM_MIN_Y = -640;
constexpr int MARINEFORD_CAM_MAX_Y = 640;
constexpr int FMI_CAM_MIN_X = -136;
constexpr int FMI_CAM_MAX_X = 136;
constexpr int FMI_CAM_MIN_Y = -176;
constexpr int FMI_CAM_MAX_Y = 176;
// Fish-Man Island 4-Zone Sprite Spawn Coords (feet = WY + 10, 11x9 BFS verified, >=3 tiles from warps):
constexpr int FMI_Z1_MAIN_WX = -4;
constexpr int FMI_Z1_MAIN_WY = 186;
constexpr int FMI_Z1_WEST_WX = -196;
constexpr int FMI_Z1_WEST_WY = 34;
constexpr int FMI_Z1_EAST_WX = 188;
constexpr int FMI_Z1_EAST_WY = -70;
constexpr int FMI_Z1_NW_WX = -112;
constexpr int FMI_Z1_NW_WY = -174;
constexpr int FMI_Z2_EAST_WX = 212;
constexpr int FMI_Z2_EAST_WY = 34;
constexpr int FMI_Z2_TUBE_WX = -36;
constexpr int FMI_Z2_TUBE_WY = -162;
constexpr int FMI_Z2_MUSH_WX = 136;
constexpr int FMI_Z2_MUSH_WY = -207;
constexpr int FMI_Z2_BRIDGE_WX = 87;
constexpr int FMI_Z2_BRIDGE_WY = -49;
constexpr int FMI_Z3_WEST_WX = -196;
constexpr int FMI_Z3_WEST_WY = -8;
constexpr int FMI_Z4_PORTAL_WX = -44;
constexpr int FMI_Z4_PORTAL_WY = 74;
constexpr int FMI_Z5_MAIN_WX = -176;
constexpr int FMI_Z5_MAIN_WY = 224;
constexpr int FMI_Z6_MAIN_WX = -64;
constexpr int FMI_Z6_MAIN_WY = 103;
// Fish-Man Island Zone 1<->6 mushroom-house right-side stair & Zone 4<->5 right-side stair
// (feet = WY + 10, 11x9 BFS verified, >=3 tiles from warps):
constexpr int FMI_Z1_STAIR_WX = 180;
constexpr int FMI_Z1_STAIR_WY = 52;
constexpr int FMI_Z6_TO_Z1_WX = 180;
constexpr int FMI_Z6_TO_Z1_WY = 76;
constexpr int FMI_Z4_STAIR_WX = 108;
constexpr int FMI_Z4_STAIR_WY = 224;
constexpr int PH_CAM_MIN_X = -136;
constexpr int PH_CAM_MAX_X = 136;
constexpr int PH_CAM_MIN_Y = -176;
constexpr int PH_CAM_MAX_Y = 176;
// Punk Hazard 5-Zone Sprite Spawn Coords (feet = WY + 10, 11x9 BFS verified, >=3 tiles from warps):
constexpr int PH_Z1_MAIN_WX = -124;
constexpr int PH_Z1_MAIN_WY = 178;
constexpr int PH_Z1_EAST_WX = 112;
constexpr int PH_Z1_EAST_WY = 42;
constexpr int PH_Z2_WEST_WX = -188;
constexpr int PH_Z2_WEST_WY = 26;
constexpr int PH_Z2_NE_WX = 140;
constexpr int PH_Z2_NE_WY = -198;
constexpr int PH_Z3_SOUTH_WX = 4;
constexpr int PH_Z3_SOUTH_WY = 106;
constexpr int PH_Z3_NW_WX = -196;
constexpr int PH_Z3_NW_WY = -16;
constexpr int PH_Z3_EAST_WX = 100;
constexpr int PH_Z3_EAST_WY = 66;
constexpr int PH_Z4_SOUTH_WX = 12;
constexpr int PH_Z4_SOUTH_WY = 186;
constexpr int PH_Z4_EAST_WX = 140;
constexpr int PH_Z4_EAST_WY = 138;
constexpr int PH_Z5_GATE_WX = -52;
constexpr int PH_Z5_GATE_WY = -94;
constexpr int DR_CAM_MIN_X = -136;
constexpr int DR_CAM_MAX_X = 136;
constexpr int DR_CAM_MIN_Y = -176;
constexpr int DR_CAM_MAX_Y = 176;
// Dressrosa 6-Zone Sprite Spawn Coords (feet = WY + 10, 11x9 BFS verified, >=3 tiles from warps):
constexpr int DR_Z1_MAIN_WX = 0;
constexpr int DR_Z1_MAIN_WY = 58;
constexpr int DR_Z1_NW_WX = -100;
constexpr int DR_Z1_NW_WY = -198;
constexpr int DR_Z1_EAST_WX = 180;
constexpr int DR_Z1_EAST_WY = -110;
constexpr int DR_Z1_NE_WX = 196;
constexpr int DR_Z1_NE_WY = -182;
constexpr int DR_Z2_SOUTH_WX = 164;
constexpr int DR_Z2_SOUTH_WY = 194;
constexpr int DR_Z2_NE_WX = 164;
constexpr int DR_Z2_NE_WY = -174;
constexpr int DR_Z2_EAST_WX = 180;
constexpr int DR_Z2_EAST_WY = 50;
constexpr int DR_Z3_SOUTH_WX = -124;
constexpr int DR_Z3_SOUTH_WY = 194;
constexpr int DR_Z3_NW_WX = -180;
constexpr int DR_Z3_NW_WY = -206;
constexpr int DR_Z3_NORTH_WX = -116;
constexpr int DR_Z3_NORTH_WY = -214;
constexpr int DR_Z4_SOUTH_WX = -140;
constexpr int DR_Z4_SOUTH_WY = 186;
constexpr int DR_Z4_EAST_WX = 156;
constexpr int DR_Z4_EAST_WY = -26;
constexpr int DR_Z5_SOUTH_WX = -84;
constexpr int DR_Z5_SOUTH_WY = 194;
constexpr int DR_Z5_WEST_WX = -204;
constexpr int DR_Z5_WEST_WY = -16;
constexpr int DR_Z5_SE_WX = 180;
constexpr int DR_Z5_SE_WY = 50;
constexpr int DR_Z6_SW_WX = -164;
constexpr int DR_Z6_SW_WY = 166;

constexpr int WHISKY_PEAK_SPAWN_WX = -144;
constexpr int WHISKY_PEAK_SPAWN_WY = 120;
constexpr int WHISKY_PEAK_CAM_MIN_X = -640;
constexpr int WHISKY_PEAK_CAM_MAX_X = 640;
constexpr int WHISKY_PEAK_CAM_MIN_Y = -640;
constexpr int WHISKY_PEAK_CAM_MAX_Y = 640;
constexpr int LITTLE_GARDEN_SPAWN_WX = -48;
constexpr int LITTLE_GARDEN_SPAWN_WY = 184;
constexpr int LITTLE_GARDEN_CAM_MIN_X = -640;
constexpr int LITTLE_GARDEN_CAM_MAX_X = 640;
constexpr int LITTLE_GARDEN_CAM_MIN_Y = -640;
constexpr int LITTLE_GARDEN_CAM_MAX_Y = 640;
constexpr int DRUM_ISLAND_SPAWN_WX = 192;
constexpr int DRUM_ISLAND_SPAWN_WY = 176;
constexpr int DRUM_ISLAND_CAM_MIN_X = -640;
constexpr int DRUM_ISLAND_CAM_MAX_X = 640;
constexpr int DRUM_ISLAND_CAM_MIN_Y = -640;
constexpr int DRUM_ISLAND_CAM_MAX_Y = 640;
constexpr int ALABASTA_SPAWN_WX = -80;
constexpr int ALABASTA_SPAWN_WY = 248;
constexpr int ALABASTA_CAM_MIN_X = -640;
constexpr int ALABASTA_CAM_MAX_X = 640;
constexpr int ALABASTA_CAM_MIN_Y = -640;
constexpr int ALABASTA_CAM_MAX_Y = 640;
constexpr int JAYA_SPAWN_WX = -496;
constexpr int JAYA_SPAWN_WY = -168;
constexpr int JAYA_CAM_MIN_X = -640;
constexpr int JAYA_CAM_MAX_X = 640;
constexpr int JAYA_CAM_MIN_Y = -640;
constexpr int JAYA_CAM_MAX_Y = 640;
constexpr int SKYPIEA_SPAWN_WX = 64;
constexpr int SKYPIEA_SPAWN_WY = 144;
constexpr int SKYPIEA_CAM_MIN_X = -640;
 constexpr int SKYPIEA_CAM_MAX_X = 640;
 constexpr int SKYPIEA_CAM_MIN_Y = -640;
 constexpr int SKYPIEA_CAM_MAX_Y = 640;
 constexpr int ELBAF_CAM_MIN_X = -800;
 constexpr int ELBAF_CAM_MAX_X = 800;
 constexpr int ELBAF_CAM_MIN_Y = -800;
 constexpr int ELBAF_CAM_MAX_Y = 800;

#endif
