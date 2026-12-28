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

constexpr int GL_768_CAM_MIN_X = -136;
constexpr int GL_768_CAM_MAX_X = 136;
constexpr int GL_768_CAM_MIN_Y = -176;
constexpr int GL_768_CAM_MAX_Y = 176;
constexpr int GL_768_WALK_MIN = -244;
constexpr int GL_768_WALK_MAX = 244;

constexpr int WATER_7_SPAWN_WX = 0;
constexpr int WATER_7_SPAWN_WY = 140;
constexpr int ENIES_LOBBY_SPAWN_WX = 0;
constexpr int ENIES_LOBBY_SPAWN_WY = 160;

constexpr int THRILLER_BARK_SPAWN_WX = 0;
constexpr int THRILLER_BARK_SPAWN_WY = 140;
constexpr int THRILLER_BARK_CAM_MIN_X = GL_768_CAM_MIN_X;
constexpr int THRILLER_BARK_CAM_MAX_X = GL_768_CAM_MAX_X;
constexpr int THRILLER_BARK_CAM_MIN_Y = GL_768_CAM_MIN_Y;
constexpr int THRILLER_BARK_CAM_MAX_Y = GL_768_CAM_MAX_Y;
constexpr int SABAODY_SPAWN_WX = 0;
constexpr int SABAODY_SPAWN_WY = 80;
constexpr int SABAODY_CAM_MIN_X = GL_768_CAM_MIN_X;
constexpr int SABAODY_CAM_MAX_X = GL_768_CAM_MAX_X;
constexpr int SABAODY_CAM_MIN_Y = GL_768_CAM_MIN_Y;
constexpr int SABAODY_CAM_MAX_Y = GL_768_CAM_MAX_Y;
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
constexpr int MARINEFORD_SPAWN_WY = 40;
constexpr int MARINEFORD_CAM_MIN_X = GL_768_CAM_MIN_X;
constexpr int MARINEFORD_CAM_MAX_X = GL_768_CAM_MAX_X;
constexpr int MARINEFORD_CAM_MIN_Y = GL_768_CAM_MIN_Y;
constexpr int MARINEFORD_CAM_MAX_Y = GL_768_CAM_MAX_Y;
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
constexpr int PH_ZONE_COUNT = 9;
constexpr int PH_CAM_MIN_Y = -48;
constexpr int PH_CAM_MAX_Y = 48;
constexpr int PH_SPAWN_SOUTH_Y = 76;
constexpr int PH_SPAWN_NORTH_Y = -68;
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

constexpr int WHISKY_PEAK_SPAWN_WX = -20;
constexpr int WHISKY_PEAK_SPAWN_WY = 56;
constexpr int WHISKY_PEAK_CAM_MIN_X = -8;
constexpr int WHISKY_PEAK_CAM_MAX_X = 8;
constexpr int WHISKY_PEAK_CAM_MIN_Y = -48;
constexpr int WHISKY_PEAK_CAM_MAX_Y = 48;
constexpr int WHISKY_PEAK_WALK_MIN = -118;
constexpr int WHISKY_PEAK_WALK_MAX = 118;
constexpr int LITTLE_GARDEN_SPAWN_WX = -48;
constexpr int LITTLE_GARDEN_SPAWN_WY = 184;
constexpr int LITTLE_GARDEN_CAM_MIN_X = -640;
constexpr int LITTLE_GARDEN_CAM_MAX_X = 640;
constexpr int LITTLE_GARDEN_CAM_MIN_Y = -640;
constexpr int LITTLE_GARDEN_CAM_MAX_Y = 640;
constexpr int DRUM_ISLAND_SPAWN_WX = 0;
constexpr int DRUM_ISLAND_SPAWN_WY = 94;
constexpr int DRUM_ISLAND_CAM_MIN_X = GL_768_CAM_MIN_X;
constexpr int DRUM_ISLAND_CAM_MAX_X = GL_768_CAM_MAX_X;
constexpr int DRUM_ISLAND_CAM_MIN_Y = GL_768_CAM_MIN_Y;
constexpr int DRUM_ISLAND_CAM_MAX_Y = GL_768_CAM_MAX_Y;
constexpr int ALABASTA_ZONE_COLS = 4;
constexpr int ALABASTA_ZONE_ROWS = 2;
constexpr int ALABASTA_START_ROW = 1;
constexpr int ALABASTA_START_COL = 2; // Nanohana Harbor (r=1, c=2)
constexpr int ALABASTA_SPAWN_WX = -104;
constexpr int ALABASTA_SPAWN_WY = 104;
constexpr int ALABASTA_CAM_MIN_X = -136;
constexpr int ALABASTA_CAM_MAX_X = 136;
constexpr int ALABASTA_CAM_MIN_Y = -176;
constexpr int ALABASTA_CAM_MAX_Y = 176;

// 128x64 CSV collision mask for Alabasta 8-zone (4x2 x 512x512) map (1 bit per 16x16 tile; 1=solid, 0=walkable)
constexpr unsigned int COLL_ALABASTA_128x64[64][4] = {
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFF0u, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFF0u, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x7FFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFE07FFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x7C039FFFu, 0xFE0003E0u, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x1003BFFFu, 0xFFC001F0u, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x07007FFFu, 0xFFC001F0u, 0xFFFFFFFFu },
    { 0xF00FFFFFu, 0x070000FFu, 0xFFC000F8u, 0xFFFFFF3Fu },
    { 0xF01FFFFFu, 0x870000FFu, 0xFFC0000Fu, 0xFFFFE03Fu },
    { 0xFFFFFFFFu, 0xF003FFFFu, 0xFFC00001u, 0xFFFF003Fu },
    { 0xFFFFFFFFu, 0x3E1FFFFFu, 0xFFC00000u, 0xFFFC003Fu },
    { 0xFFFFFFFFu, 0x0F9FFFFFu, 0xFFC00000u, 0xFFF8003Fu },
    { 0xFF1FFFFFu, 0x03FFDFFFu, 0xFFC00000u, 0xFFF0003Fu },
    { 0xFFC3FFFFu, 0x03E03FFFu, 0xFFC00000u, 0xFFF0003Fu },
    { 0xF7C0FFFFu, 0x00E03FF0u, 0xFFC00000u, 0xFFE0003Fu },
    { 0x1FC01FFFu, 0x0080FE00u, 0xFFC00000u, 0xFFF0003Fu },
    { 0x1FC007FFu, 0x0000FE00u, 0xFFFC0000u, 0xFFF003FFu },
    { 0x1FFE03FFu, 0xC000E000u, 0xC03C0001u, 0xFFF803FFu },
    { 0x03FE01FFu, 0x80000000u, 0xC03C038Fu, 0xFFFC03FFu },
    { 0x03FE00FFu, 0x03E00000u, 0xC03C0380u, 0xFFFE03FFu },
    { 0x03FE007Fu, 0x1F000000u, 0xC03C0380u, 0xFFFF03FFu },
    { 0x03FE007Fu, 0x7C000000u, 0xC03C0000u, 0xFFFF83FFu },
    { 0x03FFC07Fu, 0xF07FF000u, 0xC03C0001u, 0xFFFFE3FFu },
    { 0x0001C0FFu, 0xC07FF000u, 0xC03C0077u, 0xFFFFFBFFu },
    { 0x0001C1FFu, 0x007FF000u, 0xC03C007Fu, 0xFFFFF8FFu },
    { 0x3C0003FFu, 0x007FF000u, 0x0000007Eu, 0xFFFFF800u },
    { 0x3C0F0FFFu, 0x007FF000u, 0x0000007Cu, 0xFFFFFF00u },
    { 0xBD0F3FFFu, 0x007FF003u, 0x0000007Cu, 0xFFFFFF80u },
    { 0xBFCFFFFFu, 0x007FF003u, 0x00000078u, 0xFFFFFF80u },
    { 0x8FEFFFFFu, 0x00000003u, 0x00000038u, 0xFFFFFF80u },
    { 0x1FFFFFFFu, 0x00000000u, 0x00000018u, 0xFFFFFC00u },
    { 0x7FFFFFFFu, 0x00000000u, 0x00070000u, 0xFFFFFC00u },
    { 0x7FFFFFFFu, 0xF0000000u, 0x00070001u, 0xFFFFFC00u },
    { 0x7FFFFFFFu, 0x7C000000u, 0x00070000u, 0xFFFFFC00u },
    { 0xFFFFFFFFu, 0x1F000001u, 0x00000000u, 0xFFFFFC00u },
    { 0xFFFFFFFFu, 0x3E000071u, 0x00000000u, 0xFFFFFC00u },
    { 0xFFFFFFFFu, 0x3E000071u, 0x00000000u, 0xFFFFFC00u },
    { 0x7FFFFFFFu, 0xF3000070u, 0x0001F9F3u, 0xFFFFE000u },
    { 0x7FFFFFFFu, 0xF3000000u, 0x007DF9F3u, 0xFFFF8E00u },
    { 0xFFFFFFFFu, 0xF3800000u, 0x0E7DF9F3u, 0xFFFF0E00u },
    { 0xFFFFFFFFu, 0xF380F800u, 0x0E7DF9F3u, 0xFFFE0E00u },
    { 0xFFFFFFFFu, 0xF3C0FB81u, 0xCE7DF9F3u, 0xFFFF0001u },
    { 0xFFFFFFFFu, 0x03C0FB83u, 0xC0000000u, 0xFFFF8001u },
    { 0xFFFFFFFFu, 0xF000FB87u, 0xC07CF9F9u, 0xFFFFE001u },
    { 0xFFFFFFFFu, 0xF01F7C1Fu, 0x007CF9F9u, 0xFFFFFFFCu },
    { 0xFFFFFFFFu, 0xF01F7CFFu, 0xE87CF9F9u, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xF01F7FFFu, 0xFF7CF9F9u, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x03DF7FFFu, 0xFF000000u, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x3FFFFFFFu, 0xFFE1F87Cu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x3FFFFFFFu, 0xFFE1F87Cu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x3FFFFFFFu, 0xFFE1F87Cu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x3FFFFFFFu, 0xFFE1F87Cu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x3FFFFFFFu, 0xFFE1F87Cu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0x3FFFFFFFu, 0xFFE1F87Cu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
    { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu },
};

inline bool alabasta_tile_solid(int gx, int gy)
{
    if(gx < 0 || gx >= 128 || gy < 0 || gy >= 64) return true;
    return ((COLL_ALABASTA_128x64[gy][gx >> 5] >> (gx & 31)) & 1u) != 0u;
}

inline bool alabasta_world_walkable(int zr, int zc, int wx, int wy, int hw, int hh)
{
    int lx0 = wx - hw + 256;
    int lx1 = wx + hw + 256;
    int ly0 = wy - hh + 256;
    int ly1 = wy + hh + 256;
    int gx0 = zc * 32 + (lx0 >> 4);
    int gx1 = zc * 32 + (lx1 >> 4);
    int gy0 = zr * 32 + (ly0 >> 4);
    int gy1 = zr * 32 + (ly1 >> 4);
    if(alabasta_tile_solid(gx0, gy0) || alabasta_tile_solid(gx1, gy0) ||
       alabasta_tile_solid(gx0, gy1) || alabasta_tile_solid(gx1, gy1))
        return false;
    return true;
}
constexpr int JAYA_SPAWN_WX = -106;
constexpr int JAYA_SPAWN_WY = 26;
constexpr int JAYA_CAM_MIN_X = GL_768_CAM_MIN_X;
constexpr int JAYA_CAM_MAX_X = GL_768_CAM_MAX_X;
constexpr int JAYA_CAM_MIN_Y = GL_768_CAM_MIN_Y;
constexpr int JAYA_CAM_MAX_Y = GL_768_CAM_MAX_Y;
constexpr int SKYPIEA_SPAWN_WX = 0;
constexpr int SKYPIEA_SPAWN_WY = 106;
constexpr int SKYPIEA_CAM_MIN_X = GL_768_CAM_MIN_X;
constexpr int SKYPIEA_CAM_MAX_X = GL_768_CAM_MAX_X;
constexpr int SKYPIEA_CAM_MIN_Y = GL_768_CAM_MIN_Y;
constexpr int SKYPIEA_CAM_MAX_Y = GL_768_CAM_MAX_Y;
 constexpr int ELBAF_CAM_MIN_X = -800;
 constexpr int ELBAF_CAM_MAX_X = 800;
 constexpr int ELBAF_CAM_MIN_Y = -800;
 constexpr int ELBAF_CAM_MAX_Y = 800;

// =============================================================================
// EAST BLUE 256x256 MODULAR ZONE & PORTAL REGISTRY (30 ZONES)
// =============================================================================
enum class EbCamMode : unsigned char
{
    FIXED_TPS     = 0, // Y-depth perspective scale (1.15x near -> 0.55x far) + smooth 256x256 pan
    EXPLORE_34    = 1, // 3/4 exploration (orthographic 1.0x + smooth 256x256 pan)
    FLAT_INTERIOR = 2  // Strictly orthographic 2D interior room (no Y-depth shrinking)
};

enum EbZoneId : int
{
    // A. Shells Town (5: 4 exterior + 1 interior)
    EB_ST_Z1_HARBOR = 0,
    EB_ST_INT_FOOBAR = 1,       // Strictly interior room inside Main 1's right-side Tavern door
    EB_ST_Z2_MAIN_ST = 2,
    EB_ST_SUB_MARKET = 3,
    EB_ST_Z3_COURTYARD = 4,     // Boss Arena (Morgan)
    // B. Orange Town (3)
    EB_OT_Z1_HARBOR = 5,
    EB_OT_Z2_CENTER = 6,
    EB_OT_Z3_ROOFTOP = 7,       // Boss Arena (Buggy)
    // C. Syrup Village (5: 4 exterior + 1 interior)
    EB_SV_Z1_HARBOR = 8,
    EB_SV_Z2_MANSION_GATE = 9,
    EB_SV_INT_PARLOR = 10,      // Interior inside Mansion front door
    EB_SV_SUB_WOODS = 11,
    EB_SV_Z3_SLOPE = 12,        // Boss Arena (Kuro Dawn)
    // D. Baratie (5: 3 deck TPS + 2 interiors)
    EB_BA_Z1_ENTRY_DECK = 13,
    EB_BA_Z2_TERRACE = 14,
    EB_BA_Z3_BATTLE_FIN = 15,   // Boss Arena (Don Krieg)
    EB_BA_INT_DINING = 16,      // Interior inside Main 1 double doors
    EB_BA_INT_KITCHEN = 17,     // Interior inside Dining Hall upper door
    // E. Arlong Park (6: 4 main + 1 sub + 1 interior)
    EB_AP_Z1_COCOYASI = 18,
    EB_AP_Z2_COTTAGE = 19,
    EB_AP_SUB_GRAVE = 20,
    EB_AP_Z3_GATE = 21,
    EB_AP_Z4_POOL = 22,         // Boss Arena (Arlong)
    EB_AP_INT_MAP_ROOM = 23,    // Interior inside Pool Courtyard upper pagoda door
    // F. Loguetown (6: 4 main + 2 interiors)
    EB_LT_Z1_HARBOR = 24,
    EB_LT_INT_ROGER_BAR = 25,   // Interior inside Main 1 backstreet tavern door
    EB_LT_Z2_BOULEVARD = 26,
    EB_LT_INT_WEAPON_SHOP = 27, // Interior inside Main 2 left weapon shop sign
    EB_LT_Z3_PLAZA = 28,        // Boss Arena (Smoker)
    EB_LT_Z4_ESCAPE_GATE = 29,  // Open arched harbor gate -> Sea TPS / Grand Line
    EB_ZONE_COUNT = 30
};

struct EbPortalDef
{
    int x0, y0, x1, y1;  // Trigger rect in 256x256 map coords (-128..+127)
    int target_zone;     // EbZoneId (-1 if to_sea)
    int spawn_x, spawn_y;
    bool to_sea;         // True -> return to open-sea TPS sailing
    const char* label;
};

struct EbZoneMeta
{
    int island_idx;       // Index in WORLD_ISLANDS (2=Shells, 3=Orange, 4=Syrup, 5=Baratie, 6=Arlong, 7=Loguetown)
    EbCamMode cam_mode;
    int near_y, far_y;    // Y-depth perspective range for FIXED_TPS (1.15x at near_y -> 0.55x at far_y)
    int min_x, max_x;     // Strict walkable X bounds (no walls/water/void)
    int min_y, max_y;     // Strict walkable Y bounds (no sky/roofs/water)
    int def_spawn_x, def_spawn_y;
    bool is_boss_arena;
    const char* title;
    const char* sub;
    int portal_count;
    EbPortalDef portals[4];
};

constexpr EbZoneMeta EB_ZONES[EB_ZONE_COUNT] = {
    // ================= A. SHELLS TOWN (0..4) =================
    {2, EbCamMode::FIXED_TPS, 96, -44, -84, 88, -44, 98, 0, 74, false,
     "SHELLS: HARBOR", "[N] Main St [E] Foo Bar [S] Ship", 3, {
        {-48,  84,  48, 108, -1, 0, 0, true,  "BOARDING SHIP..."},
        { 56, -12,  96,  38, EB_ST_INT_FOOBAR,  0, 52, false, "FOOD FOO BAR"},
        {-48, -54,  48, -32, EB_ST_Z2_MAIN_ST,  0, 72, false, "TOWN MAIN STREET"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {2, EbCamMode::FLAT_INTERIOR, 76, -48, -88, 88, -40, 82, 0, 56, false,
     "FOOD FOO BAR", "Rika & Zoro's Tavern - [S] Exit", 1, {
        {-36,  68,  36,  92, EB_ST_Z1_HARBOR,  44, 34, false, "HARBOR WATERFRONT"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {2, EbCamMode::FIXED_TPS, 96, -44, -84, 92, -44, 98, 0, 74, false,
     "SHELLS: MAIN STREET", "[N] Courtyard [E] Market [S] Harbor", 3, {
        {-48,  84,  48, 108, EB_ST_Z1_HARBOR,   0, -20, false, "HARBOR WATERFRONT"},
        { 72, -16, 104,  44, EB_ST_SUB_MARKET, -64, 24, false, "MARKET SQUARE"},
        {-48, -54,  48, -32, EB_ST_Z3_COURTYARD, 0, 74, false, "EXECUTION COURTYARD"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {2, EbCamMode::EXPLORE_34, 92, -72, -92, 92, -72, 92, -56, 24, false,
     "SHELLS: MARKET SQUARE", "[N] Courtyard [W] Main St", 2, {
        {-104, -20, -76,  64, EB_ST_Z2_MAIN_ST,  56, 18, false, "TOWN MAIN STREET"},
        {-48,  -84,  48, -60, EB_ST_Z3_COURTYARD, 48, 74, false, "EXECUTION COURTYARD"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {2, EbCamMode::FIXED_TPS, 96, -44, -88, 88, -40, 98, 0, 72, true,
     "EXECUTION COURTYARD", "[A] Fight Morgan  [S] Main Street", 1, {
        {-48,  84,  48, 108, EB_ST_Z2_MAIN_ST,  0, -20, false, "TOWN MAIN STREET"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},

    // ================= B. ORANGE TOWN (5..7) =================
    {3, EbCamMode::FIXED_TPS, 96, -44, -84, 84, -44, 98, 0, 74, false,
     "ORANGE: HARBOR", "[N] Town Center  [S] Ship", 2, {
        {-48,  84,  48, 108, -1, 0, 0, true,  "BOARDING SHIP..."},
        {-48, -54,  48, -32, EB_OT_Z2_CENTER,   0, 74, false, "TOWN CENTER"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {3, EbCamMode::FIXED_TPS, 96, -44, -84, 84, -44, 98, 0, 74, false,
     "ORANGE: TOWN CENTER", "Chouchou's Shop - [N] Circus [S] Harbor", 2, {
        {-48,  84,  48, 108, EB_OT_Z1_HARBOR,   0, -20, false, "HARBOR WATERFRONT"},
        {-48, -54,  48, -32, EB_OT_Z3_ROOFTOP,  0, 74, false, "BUGGY'S CIRCUS ROOF"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {3, EbCamMode::FIXED_TPS, 96, -44, -88, 88, -40, 98, 0, 72, true,
     "BUGGY'S CIRCUS ROOF", "[A] Fight Buggy  [S] Town Center", 1, {
        {-48,  84,  48, 108, EB_OT_Z2_CENTER,   0, -20, false, "TOWN CENTER"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},

    // ================= C. SYRUP VILLAGE (8..12) =================
    {4, EbCamMode::FIXED_TPS, 96, -44, -84, 92, -44, 98, 0, 74, false,
     "SYRUP: HARBOR LANE", "[N] Mansion [E] Woods [S] Ship", 3, {
        {-48,  84,  48, 108, -1, 0, 0, true,  "BOARDING SHIP..."},
        {-48, -54,  48, -32, EB_SV_Z2_MANSION_GATE, 0, 74, false, "KAYA'S MANSION"},
        { 72, -16, 104,  48, EB_SV_SUB_WOODS, -64, 24, false, "CLIFFSIDE WOODS"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {4, EbCamMode::FIXED_TPS, 96, -44, -84, 92, -44, 98, 0, 74, false,
     "KAYA'S MANSION GATE", "[N] Parlor [E] North Slope [S] Harbor", 3, {
        {-48,  84,  48, 108, EB_SV_Z1_HARBOR,   0, -20, false, "HARBOR LANE"},
        {-36, -54,  36, -28, EB_SV_INT_PARLOR,  0,  56, false, "KAYA'S PARLOR"},
        { 72, -20, 104,  48, EB_SV_Z3_SLOPE,    0,  74, false, "NORTH COAST SLOPE"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {4, EbCamMode::FLAT_INTERIOR, 76, -48, -88, 88, -40, 82, 0, 56, false,
     "KAYA'S MANSION PARLOR", "Going Merry's Gift - [S] Exit", 1, {
        {-36,  68,  36,  92, EB_SV_Z2_MANSION_GATE, 0, -10, false, "MANSION COURTYARD"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {4, EbCamMode::EXPLORE_34, 92, -72, -92, 92, -72, 92, -56, 24, false,
     "CLIFFSIDE WOODS", "[N] North Slope [W] Harbor", 2, {
        {-104, -20, -76,  64, EB_SV_Z1_HARBOR,  56, 18, false, "HARBOR LANE"},
        {-48,  -84,  48, -60, EB_SV_Z3_SLOPE,  -56, 48, false, "NORTH COAST SLOPE"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {4, EbCamMode::FIXED_TPS, 96, -44, -92, 88, -40, 98, 0, 72, true,
     "NORTH COAST SLOPE", "[A] Fight Kuro  [S] Mansion [W] Woods", 2, {
        {-48,  84,  48, 108, EB_SV_Z2_MANSION_GATE, 56, 18, false, "KAYA'S MANSION"},
        {-104,  0, -76,  72, EB_SV_SUB_WOODS,   0, -48, false, "CLIFFSIDE WOODS"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},

    // ================= D. BARATIE (13..17) =================
    {5, EbCamMode::FIXED_TPS, 96, -44, -84, 92, -44, 98, 0, 74, false,
     "BARATIE: ENTRY DECK", "[N] Dining Hall [E] Terrace [S] Ship", 3, {
        {-48,  84,  48, 108, -1, 0, 0, true,  "BOARDING SHIP..."},
        {-36, -54,  36, -28, EB_BA_INT_DINING,  0, 56, false, "GRAND DINING HALL"},
        { 72, -16, 104,  48, EB_BA_Z2_TERRACE,  0, 74, false, "UPPER TERRACE"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {5, EbCamMode::FIXED_TPS, 96, -44, -84, 84, -44, 98, 0, 74, false,
     "BARATIE: UPPER TERRACE", "[N] Battle Fin  [S] Entry Deck", 2, {
        {-48,  84,  48, 108, EB_BA_Z1_ENTRY_DECK, 56, 18, false, "ENTRY DECK"},
        {-48, -54,  48, -32, EB_BA_Z3_BATTLE_FIN,  0, 74, false, "BATTLE FIN ARENA"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {5, EbCamMode::FIXED_TPS, 96, -44, -92, 88, -40, 98, 0, 72, true,
     "BATTLE FIN ARENA", "[A] Fight Krieg  [S] Terrace [W] Deck", 2, {
        {-48,  84,  48, 108, EB_BA_Z2_TERRACE,    0, -20, false, "UPPER TERRACE"},
        {-104,  0, -76,  72, EB_BA_Z1_ENTRY_DECK, 56, 18, false, "ENTRY DECK"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {5, EbCamMode::FLAT_INTERIOR, 76, -48, -88, 88, -48, 82, 0, 56, false,
     "GRAND DINING HALL", "[N] Main Kitchen  [S] Entry Deck", 2, {
        {-36,  68,  36,  92, EB_BA_Z1_ENTRY_DECK, 0, -10, false, "ENTRY DECK"},
        {-36, -58,  36, -34, EB_BA_INT_KITCHEN,   0,  56, false, "MAIN KITCHEN"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {5, EbCamMode::FLAT_INTERIOR, 76, -48, -88, 88, -40, 82, 0, 56, false,
     "BARATIE MAIN KITCHEN", "Sanji's Kitchen - [S] Dining Hall", 1, {
        {-36,  68,  36,  92, EB_BA_INT_DINING, 0, -22, false, "GRAND DINING HALL"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},

    // ================= E. ARLONG PARK (18..23) =================
    {6, EbCamMode::FIXED_TPS, 96, -44, -92, 88, -44, 98, 0, 74, false,
     "COCOYASI HARBOR", "[N] Arlong Gate [W] Cottage [S] Ship", 3, {
        {-48,  84,  48, 108, -1, 0, 0, true,  "BOARDING SHIP..."},
        {-104,-20, -72,  48, EB_AP_Z2_COTTAGE,  0, 74, false, "BELL-MERE'S COTTAGE"},
        {-48, -54,  48, -32, EB_AP_Z3_GATE,     0, 74, false, "ARLONG PARK GATE"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {6, EbCamMode::FIXED_TPS, 96, -44, -92, 88, -44, 98, 0, 74, false,
     "BELL-MERE'S COTTAGE", "[N] Arlong Gate [W] Grave [S] Harbor", 3, {
        {-48,  84,  48, 108, EB_AP_Z1_COCOYASI, -56, 18, false, "COCOYASI HARBOR"},
        {-104,-20, -72,  48, EB_AP_SUB_GRAVE,    56, 24, false, "BELL-MERE'S GRAVE"},
        {-48, -54,  48, -32, EB_AP_Z3_GATE,       0, 74, false, "ARLONG PARK GATE"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {6, EbCamMode::EXPLORE_34, 92, -72, -92, 92, -72, 92, 56, 24, false,
     "BELL-MERE'S GRAVE", "Tangerine Overlook - [E/S] Cottage", 2, {
        { 72, -20, 104,  64, EB_AP_Z2_COTTAGE, -56, 18, false, "BELL-MERE'S COTTAGE"},
        {-48,  80,  48, 104, EB_AP_Z2_COTTAGE, -56, 18, false, "BELL-MERE'S COTTAGE"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {6, EbCamMode::FIXED_TPS, 96, -44, -84, 84, -44, 98, 0, 74, false,
     "ARLONG PARK GATE", "[N] Pool Courtyard  [S] Cocoyasi", 2, {
        {-48,  84,  48, 108, EB_AP_Z1_COCOYASI, 0, -20, false, "COCOYASI HARBOR"},
        {-48, -54,  48, -32, EB_AP_Z4_POOL,     0,  74, false, "POOL COURTYARD"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {6, EbCamMode::FIXED_TPS, 96, -44, -88, 88, -44, 98, 0, 72, true,
     "ARLONG POOL COURTYARD", "[A] Fight Arlong [N] Map Rm [S] Gate", 2, {
        {-48,  84,  48, 108, EB_AP_Z3_GATE,       0, -20, false, "ARLONG PARK GATE"},
        {-36, -54,  36, -28, EB_AP_INT_MAP_ROOM,  0,  56, false, "NAMI'S MAP ROOM"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {6, EbCamMode::FLAT_INTERIOR, 76, -48, -88, 88, -40, 82, 0, 56, false,
     "NAMI'S MAP ROOM", "Charting the World - [S] Pool", 1, {
        {-36,  68,  36,  92, EB_AP_Z4_POOL, 0, -10, false, "POOL COURTYARD"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},

    // ================= F. LOGUETOWN (24..29) =================
    {7, EbCamMode::FIXED_TPS, 96, -44, -84, 92, -44, 98, 0, 74, false,
     "LOGUETOWN: HARBOR", "[N] Boulevard [E] Roger Bar [S] Ship", 3, {
        {-48,  84,  48, 108, -1, 0, 0, true,  "BOARDING SHIP..."},
        { 56, -12,  96,  38, EB_LT_INT_ROGER_BAR, 0, 56, false, "GOLD ROGER BAR"},
        {-48, -54,  48, -32, EB_LT_Z2_BOULEVARD,  0, 74, false, "SHOPPING BOULEVARD"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {7, EbCamMode::FLAT_INTERIOR, 76, -48, -88, 88, -40, 82, 0, 56, false,
     "GOLD ROGER BAR", "Raoul's Bar - [S] Harbor", 1, {
        {-36,  68,  36,  92, EB_LT_Z1_HARBOR, 44, 34, false, "GRAND HARBOR"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {7, EbCamMode::FIXED_TPS, 96, -44, -92, 84, -44, 98, 0, 74, false,
     "SHOPPING BOULEVARD", "[N] Plaza [W] Weapon Shop [S] Harbor", 3, {
        {-48,  84,  48, 108, EB_LT_Z1_HARBOR,       0, -20, false, "GRAND HARBOR"},
        {-104,-16, -64,  38, EB_LT_INT_WEAPON_SHOP, 0,  56, false, "IPPONMATSU WEAPONS"},
        {-48, -54,  48, -32, EB_LT_Z3_PLAZA,        0,  74, false, "EXECUTION PLAZA"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {7, EbCamMode::FLAT_INTERIOR, 76, -48, -88, 88, -40, 82, 0, 56, false,
     "IPPONMATSU WEAPONS", "Sandai Kitetsu & Yubashiri - [S] Exit", 1, {
        {-36,  68,  36,  92, EB_LT_Z2_BOULEVARD, -48, 22, false, "SHOPPING BOULEVARD"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
    {7, EbCamMode::FIXED_TPS, 96, -44, -88, 92, -44, 98, 0, 72, true,
     "EXECUTION PLAZA", "[A] Fight Smoker [E/N] Escape [S] Blvd", 3, {
        {-48,  84,  48, 108, EB_LT_Z2_BOULEVARD,   0, -20, false, "SHOPPING BOULEVARD"},
        { 72, -20, 104,  48, EB_LT_Z4_ESCAPE_GATE, 0,  74, false, "HARBOR ESCAPE ROAD"},
        {-48, -54,  48, -32, EB_LT_Z4_ESCAPE_GATE, 0,  74, false, "HARBOR ESCAPE ROAD"},
        {0,0,0,0,-1,0,0,false,""}
    }},
    {7, EbCamMode::FIXED_TPS, 96, -44, -84, 84, -44, 98, 0, 74, false,
     "HARBOR ESCAPE GATE", "[N] Sail to Grand Line!  [S] Plaza", 2, {
        {-48,  84,  48, 108, EB_LT_Z3_PLAZA, 0, -20, false, "EXECUTION PLAZA"},
        {-48, -54,  48, -32, -1, 0, 0, true, "TO THE GRAND LINE!"},
        {0,0,0,0,-1,0,0,false,""},{0,0,0,0,-1,0,0,false,""}
    }},
};


// =============================================================================
// DAWN ISLAND FULL ISLAND (3072x3072 -> 12x12 GRID OF 256x256 4BPP CHUNKS)
// Active Foosha Village starting area (zero lossy tile-merging; max 910 tiles).
// Compile-time gate disables legacy Foosha main zones / subzones.
// =============================================================================
#ifndef FOOSHA_LEGACY_ZONES_ENABLED
#define FOOSHA_LEGACY_ZONES_ENABLED 0
#endif

constexpr int DAWN_ZONE_COLS = 12;
constexpr int DAWN_ZONE_ROWS = 12;
constexpr int DAWN_START_ROW = 7;      // c7_9 (Foosha Village open main road)
constexpr int DAWN_START_COL = 9;
constexpr int DAWN_SPAWN_WX  = 72;     // CSV (156, 120) ROAD(8), feet at (72, 8); 3x3 neighbors all ROAD/MEADOW
constexpr int DAWN_SPAWN_WY  = -2;     // sprite center = feet_y(8) - 10
constexpr int DAWN_CAM_MIN_X = -8;
constexpr int DAWN_CAM_MAX_X =  8;
constexpr int DAWN_CAM_MIN_Y = -48;
constexpr int DAWN_CAM_MAX_Y =  48;

// 192x192 CSV collision bitmask (6 x uint32_t = 192 bits/row; bit=1 is SOLID).
// ONLY SOLID: OCEAN(0), SHALLOW(1), SURF(2), RIVER(3), CLIFF(7), WALL(11),
//             BUILDING(13), CASTLE(14), FOUNTAIN(17), TREE(19).
// WALKABLE:   MEADOW(4), GRASS(5), FOREST(6), ROAD(8), BRIDGE(9), PIER(10),
//             PLAZA(12), FIELD(15), SCRAPYARD(16), STAIRS(18).
// Generated by tools/gen_dawn_collision.py (Foosha roof rows trimmed: top row of
// each vertical BUILDING run >=3 tiles no longer blocks).
constexpr uint32_t COLL_DAWN_192x192[192][6] = {
        { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xff9fffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xff0fffffu, 0xe3c31fffu, 0xffffffffu },
  { 0xffffffffu, 0xff0fffffu, 0xffffffffu, 0xc603e1ffu, 0xe1c007ffu, 0xffffffffu },
  { 0xffffffffu, 0xe307ffffu, 0xffffffffu, 0x8040043fu, 0xe18007ffu, 0xffffffffu },
  { 0xffffffffu, 0xf003f9ffu, 0xffffffffu, 0x0000000fu, 0x01801fffu, 0xfffffffeu },
  { 0xffffffffu, 0xf800307fu, 0xffffffffu, 0x66840602u, 0x01803e80u, 0xfffffffeu },
  { 0xffffffffu, 0xfe00007fu, 0xffffffffu, 0x00000003u, 0x01803c00u, 0xfffffffcu },
  { 0xffffffffu, 0xff00007fu, 0xffffffffu, 0x50154007u, 0x03803d01u, 0xfffffffcu },
  { 0xffffffffu, 0xff80007fu, 0xffffffffu, 0x0000001fu, 0x03801c00u, 0xfffffffcu },
  { 0xffffffffu, 0xff80003fu, 0xffffffffu, 0x80a507ffu, 0x03801c94u, 0xfffffff8u },
  { 0xffffffffu, 0xff80003fu, 0xffffffffu, 0x00001fffu, 0x01c01800u, 0xfffffff8u },
  { 0xffffffffu, 0xffc0001fu, 0xffff707fu, 0x14101fffu, 0x00f83955u, 0xfffffffcu },
  { 0xffffffffu, 0xffc00007u, 0xc03c001fu, 0x00001fffu, 0x003f3800u, 0xfffffffeu },
  { 0xffffffffu, 0xffe01001u, 0x01004107u, 0x947a1ff8u, 0x00079c04u, 0xffffffffu },
  { 0xffffffffu, 0xffe00000u, 0x00000007u, 0x00f83fe0u, 0x0001ce00u, 0xffffffffu },
  { 0xffffffffu, 0x7fc00780u, 0x45876010u, 0x0df83fc1u, 0x0010e651u, 0xffffffffu },
  { 0xffffffffu, 0x3fc007f7u, 0x07ffff80u, 0x0ffc7f80u, 0x00006700u, 0xfffffffeu },
  { 0xffffffffu, 0x3fc10fffu, 0x47ffffc5u, 0xfffd7fe6u, 0x000073c3u, 0xfffffffeu },
  { 0xffffffffu, 0x3fc01fffu, 0x07ffffe0u, 0xff8c3f80u, 0x800071ffu, 0xffffffffu },
  { 0xffffffffu, 0x5fe03c1fu, 0x57ff7ff5u, 0xfe003f15u, 0xc00070ffu, 0xffffffffu },
  { 0xffffffffu, 0x1ff83c0fu, 0x03f80ff8u, 0x1e003f80u, 0xe00030ffu, 0xffffffffu },
  { 0xffffffffu, 0x8ffd384fu, 0x1ff801f8u, 0x8c213fd4u, 0xe0001800u, 0xffffffffu },
  { 0xffffffffu, 0x07fff801u, 0xfdf001f8u, 0x00003fc0u, 0xc0000e00u, 0xffffffffu },
  { 0xffffffffu, 0x0bfff850u, 0xf1f405fcu, 0x00003fc3u, 0x00000700u, 0xfffffff0u },
  { 0xffffffffu, 0x00fff000u, 0x31f800fcu, 0x02001ffeu, 0x00000180u, 0xffffffe0u },
  { 0xffffffffu, 0x641fe890u, 0x09fffc7eu, 0x3f821ff0u, 0x00040180u, 0xffffffe0u },
  { 0xffffffffu, 0x000fe000u, 0x00fffe7eu, 0xf38007f8u, 0x000000ffu, 0xffffffc0u },
  { 0xffffffffu, 0x110ff081u, 0x107fffffu, 0xe0c057fcu, 0x007c007fu, 0xffffff80u },
  { 0xffffffffu, 0x8007fc00u, 0x007fffffu, 0x007e06feu, 0x00ff1c00u, 0xfffffe00u },
  { 0x0fffffffu, 0x85a7ff00u, 0xc27fffffu, 0x003f06ffu, 0x00fffe00u, 0xfffffc00u },
  { 0x07ffffffu, 0x8001ff00u, 0xe01e3fffu, 0x00018e7fu, 0x01cfff80u, 0xfffffc00u },
  { 0x07ffffffu, 0x10507f00u, 0xf50003ffu, 0x0401fc7fu, 0x01cff1f9u, 0xfffffc80u },
  { 0x07ffffffu, 0x00001f80u, 0xf00000f8u, 0x018df83fu, 0x01c000fcu, 0xfffff800u },
  { 0x87ffffffu, 0x0a0a87c8u, 0xf1000990u, 0xfffcc13fu, 0x03a1081fu, 0xffffe000u },
  { 0x07ffffffu, 0x000003c0u, 0xf8000000u, 0xfff8000fu, 0xdf000007u, 0xffffc000u },
  { 0x47ffffffu, 0x550553e5u, 0xf8470640u, 0xc03114c3u, 0xfc114503u, 0xffff8043u },
  { 0x03ffffffu, 0x000003e0u, 0xf8ffff80u, 0x00000001u, 0xf8000000u, 0xffff801fu },
  { 0xa3ffffffu, 0x060083e5u, 0xf9ffffc1u, 0x820a29a1u, 0x021a5021u, 0xffff803fu },
  { 0x03ffffffu, 0x000003c0u, 0xffffffffu, 0x00000001u, 0x00000000u, 0xfffe003cu },
  { 0x47ffffffu, 0xc00443e0u, 0xffffffffu, 0x01041541u, 0x54040501u, 0xfff8013cu },
  { 0x03ffffffu, 0xe00003f0u, 0xffffffffu, 0x0000000fu, 0x00000000u, 0xfff00030u },
  { 0x03ffffffu, 0xfd1622f8u, 0xffffffffu, 0x5081011bu, 0x005a2600u, 0xffe0007cu },
  { 0x00ffffffu, 0xffc000fcu, 0xffffffffu, 0x0000007fu, 0x00000000u, 0xffe00078u },
  { 0x10ffffffu, 0xfff414fcu, 0xffffffffu, 0x500555ffu, 0x55001554u, 0xfff80078u },
  { 0x00ffffffu, 0xfff001fcu, 0xffffffffu, 0x000001e1u, 0x00000000u, 0xfffc0078u },
  { 0x09ffffffu, 0xfff891f0u, 0xfffe003fu, 0x0214a1e5u, 0x58900900u, 0xfffe0039u },
  { 0x01ffffffu, 0xfffc01e0u, 0xff800000u, 0x000003c1u, 0x00000000u, 0xffff0038u },
  { 0x50ffffffu, 0x7fff15e0u, 0xff000000u, 0x504517c5u, 0x54500450u, 0xffffc039u },
  { 0x00ffffffu, 0x3fff01e0u, 0xfe000000u, 0x00000781u, 0x00000000u, 0xffffc038u },
  { 0xa07fffffu, 0x3ffe10f2u, 0xfe000000u, 0x00090713u, 0x98200018u, 0xffffe438u },
  { 0x007fffffu, 0x1ffe0070u, 0xf4000000u, 0x00000f03u, 0x00000000u, 0xffff8038u },
  { 0x50ffffffu, 0x03ff1479u, 0xc0000000u, 0x00001e57u, 0x08100000u, 0xffff0000u },
  { 0x00ffffffu, 0x01ff0078u, 0xc0000000u, 0x00003c07u, 0x00000000u, 0xffff0000u },
  { 0x01ffffffu, 0x027f297cu, 0x00001e00u, 0x5500b88eu, 0x0010a800u, 0xfff00080u },
  { 0x01ffffffu, 0x003f007cu, 0x00007f80u, 0x0000000cu, 0x00006000u, 0xfff00000u },
  { 0x00ffffffu, 0x013f017eu, 0x0000ffc0u, 0x15101400u, 0x00087014u, 0xfff00040u },
  { 0x607fffffu, 0x001f803fu, 0x0001ffe0u, 0x00600000u, 0x00007800u, 0xffe00000u },
  { 0xf13fffffu, 0x008fc80fu, 0x0003ffe0u, 0x24602004u, 0xf0003940u, 0xffc00001u },
  { 0xf03fffffu, 0xe007c007u, 0x01e3fff3u, 0x00e07c00u, 0xf0001800u, 0xffc0001fu },
  { 0xf14fffffu, 0xe007c447u, 0x01e3fff3u, 0x01e07d00u, 0xf07c1808u, 0xffe003ffu },
  { 0xf80fffffu, 0xe007c007u, 0x01e3fff3u, 0x03807c00u, 0xf07c1800u, 0xfff003ffu },
  { 0xfe47ffffu, 0x0007e043u, 0x0003fff0u, 0x93187c18u, 0x007c3250u, 0xfff003feu },
  { 0xfe0fffffu, 0x0007f001u, 0x0003fff0u, 0x03000000u, 0xfffc3000u, 0xfff003efu },
  { 0xff0fffffu, 0xbc03f504u, 0x1f7bffefu, 0x03150000u, 0xffe7fc00u, 0xfff800ffu },
  { 0x7f8fffffu, 0xbc03e000u, 0x1f79ffefu, 0x03800000u, 0xffe7fc00u, 0xfffc00ffu },
  { 0x3fcfffffu, 0xbc01f284u, 0x1f78ffcfu, 0x01e00a00u, 0xffe7dc88u, 0xfffc00ffu },
  { 0x7fcfffffu, 0x0001f800u, 0x00006300u, 0x01c00000u, 0x83e7ce00u, 0xffff00ffu },
  { 0x7fc3ffffu, 0x0003f905u, 0x00000000u, 0x01e14000u, 0x00f00f81u, 0xffff80f0u },
  { 0x3fc3ffffu, 0xef81f800u, 0x7bfe0001u, 0x00700000u, 0xc0ff8780u, 0xffff80f3u },
  { 0x3f91ffffu, 0xef81f884u, 0x7bfe0001u, 0x017a1000u, 0xcfff87c1u, 0xffff00f3u },
  { 0x3f81ffffu, 0xef81fc00u, 0x7bfe0001u, 0x00180000u, 0xcfff83e0u, 0xffffc0f3u },
  { 0xbf51ffffu, 0x0f81fc24u, 0x78000000u, 0x405c0000u, 0xcfff81f8u, 0xffffe003u },
  { 0x7f03ffffu, 0x0001fc00u, 0x00000000u, 0x000c0000u, 0x0f0000fcu, 0xfffff700u },
  { 0x7f17ffffu, 0xc009fc80u, 0x01f00003u, 0x06044010u, 0x0000040eu, 0xffffff80u },
  { 0x7f07ffffu, 0xcf00fc00u, 0x3df38073u, 0x07840000u, 0x0000000eu, 0xfffffff0u },
  { 0x7f07ffffu, 0xcf05f154u, 0x3df38073u, 0x4fcc0010u, 0xe6060006u, 0xfffffffcu },
  { 0x3e07ffffu, 0xcf03e000u, 0x3df38073u, 0x0c1dc000u, 0xe7fff006u, 0xfffffffcu },
  { 0x3e17ffffu, 0x0007ea12u, 0x00000000u, 0x8499c904u, 0xe7fff803u, 0xfffffffcu },
  { 0x3c03ffffu, 0x0007f000u, 0x00000000u, 0x8fd1c000u, 0xe7fffc03u, 0xfffffffcu },
  { 0x1e51ffffu, 0xde0ff838u, 0x1ef780ffu, 0xefd9e054u, 0xfffffe03u, 0xffffffffu },
  { 0x3e03ffffu, 0xde0ffffcu, 0x1ef780ffu, 0xefd9e000u, 0xffffff00u, 0xffffffffu },
  { 0xfe53ffffu, 0xde0fffffu, 0x1ef780ffu, 0xefdde624u, 0xffffff20u, 0xffffffffu },
  { 0xfe03ffffu, 0x001fffffu, 0x00000000u, 0xefd9e000u, 0xffffff00u, 0xffffffffu },
  { 0xfe53ffffu, 0xe01fffc7u, 0x00000001u, 0xe01de511u, 0xffffff84u, 0xffffffffu },
  { 0xff07ffffu, 0xe01ffe03u, 0x01e00001u, 0xe019e000u, 0xffffffc0u, 0xffffffffu },
  { 0xff47ffffu, 0xe01fc013u, 0xf1e78079u, 0xfca3e403u, 0xffffffffu, 0xffffffffu },
  { 0x1f07ffffu, 0x001fc000u, 0xf8078078u, 0xfc03f00fu, 0xffffffffu, 0xffffffffu },
  { 0xc703ffffu, 0x001f8414u, 0xfc078078u, 0xfc43f80fu, 0xffffffffu, 0xffffffffu },
  { 0x0003ffffu, 0x3c180000u, 0xfe000000u, 0xfc03ffffu, 0xffffffffu, 0xffffffffu },
  { 0x600bffffu, 0xfe020202u, 0xff800000u, 0xfc83ffffu, 0xffffffffu, 0xffffffffu },
  { 0x001fffffu, 0xfe0007c0u, 0xffe00001u, 0xfe03ffffu, 0xffffffffu, 0xffffffffu },
  { 0x001fffffu, 0xfe015ffeu, 0xffe00001u, 0xff8bffffu, 0xffffffffu, 0xffffffffu },
  { 0xc01fffffu, 0xff87ffffu, 0xffe00001u, 0xffc3ffffu, 0xffffffffu, 0xffffffffu },
  { 0xfe1fffffu, 0xffcfffffu, 0xffe00001u, 0xffe3ffffu, 0xffffffffu, 0xffffffffu },
  { 0xff3fffffu, 0xffefffffu, 0xfff8e3c7u, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xfff8e3c7u, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xfff8e3c7u, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xfff8ffc7u, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xfff8ffc7u, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xfff8ffc7u, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
  { 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu },
};

inline bool dawn_tile_solid(int tx, int ty)
{
    if(tx < 0 || tx >= 192 || ty < 0 || ty >= 192) return true;
    return ((COLL_DAWN_192x192[ty][tx >> 5] >> (tx & 31)) & 1u) != 0u;
}

// Zone-local feet coords (-128..127 per 256x256 chunk) are mapped into the global
// 3072x3072 CSV grid, so foot boxes straddling a chunk seam are tested against the
// real neighbouring tiles (no per-chunk bounds => no snagging on seams).
inline bool dawn_world_walkable(int zr, int zc, int wx, int wy, int half_w, int half_h)
{
    if(zr < 0 || zr >= DAWN_ZONE_ROWS || zc < 0 || zc >= DAWN_ZONE_COLS) return false;
    int gx0 = zc * 256 + wx - half_w + 128;
    int gx1 = zc * 256 + wx + half_w + 128;
    int gy0 = zr * 256 + wy - half_h + 128;
    int gy1 = zr * 256 + wy + half_h + 128;
    if(gx0 < 0 || gy0 < 0 || gx1 >= 3072 || gy1 >= 3072) return false;
    for(int ty = gy0 >> 4; ty <= (gy1 >> 4); ++ty)
        for(int tx = gx0 >> 4; tx <= (gx1 >> 4); ++tx)
            if(dawn_tile_solid(tx, ty)) return false;
    return true;
}

// 10x6 foot box (half 5x3) probed with corners inset by 1px => effective 8x4 probe box:
// lets Luffy squeeze through 1-tile lanes between trees/houses without catching on tile corners.
constexpr int DAWN_FOOT_HALF_W = 5;
constexpr int DAWN_FOOT_HALF_H = 3;
constexpr int DAWN_FOOT_INSET  = 1;

inline bool dawn_foot_clear(int zr, int zc, int wx, int feet_y)
{
    return dawn_world_walkable(zr, zc, wx, feet_y,
                               DAWN_FOOT_HALF_W - DAWN_FOOT_INSET, DAWN_FOOT_HALF_H - DAWN_FOOT_INSET);
}

#endif
