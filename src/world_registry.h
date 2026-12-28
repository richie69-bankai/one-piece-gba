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
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFF9FFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFF0FFFFFu, 0xE3C31FFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFF0FFFFFu, 0xFFFFFFFFu, 0xC643E5FFu, 0xE1C007FFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xE307FFFFu, 0xFFFFFFFFu, 0x8040043Fu, 0xE18007FFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xF003F9FFu, 0xFFFFFFFFu, 0x6684060Fu, 0x01801FFFu, 0xFFFFFFFEu},
    {0xFFFFFFFFu, 0xF800307Fu, 0xFFFFFFFFu, 0x66840602u, 0x01803E80u, 0xFFFFFFFEu},
    {0xFFFFFFFFu, 0xFE00007Fu, 0xFFFFFFFFu, 0x50154003u, 0x01803D01u, 0xFFFFFFFCu},
    {0xFFFFFFFFu, 0xFF00007Fu, 0xFFFFFFFFu, 0x50154007u, 0x03803D01u, 0xFFFFFFFCu},
    {0xFFFFFFFFu, 0xFF80007Fu, 0xFFFFFFFFu, 0x80A5001Fu, 0x03801C94u, 0xFFFFFFFCu},
    {0xFFFFFFFFu, 0xFF80003Fu, 0xFFFFFFFFu, 0x80A507FFu, 0x03801C94u, 0xFFFFFFF8u},
    {0xFFFFFFFFu, 0xFF80003Fu, 0xFFFFFFFFu, 0x14101FFFu, 0x01C01955u, 0xFFFFFFF8u},
    {0xFFFFFFFFu, 0xFFC0001Fu, 0xFFFF707Fu, 0x14101FFFu, 0x00F83955u, 0xFFFFFFFCu},
    {0xFFFFFFFFu, 0xFFC01007u, 0xC13C411Fu, 0x94021FFFu, 0x003F3804u, 0xFFFFFFFEu},
    {0xFFFFFFFFu, 0xFFE01001u, 0x01004107u, 0x947A1FF8u, 0x00079C04u, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFE00000u, 0x44000017u, 0x00F83FE1u, 0x0011CE51u, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0x7FC00780u, 0x45876010u, 0x0DF83FC1u, 0x0010E651u, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0x3FC107F7u, 0x47FFFF85u, 0x1FFD7FE6u, 0x00006700u, 0xFFFFFFFEu},
    {0xFFFFFFFFu, 0x3FC10FFFu, 0x47FFFFC5u, 0xFFFD7FE6u, 0x000073C3u, 0xFFFFFFFEu},
    {0xFFFFFFFFu, 0x7FC01FFFu, 0x57FFFFE5u, 0xFF8C3F95u, 0x800071FFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0x5FE03C1Fu, 0x57FF7FF5u, 0xFE003F15u, 0xC00070FFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0x9FF93C4Fu, 0x03F80FF8u, 0x9E213FD4u, 0xE00030FFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0x8FFD384Fu, 0x1FF801F8u, 0x8C213FD4u, 0xE0001800u, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0x0FFFF851u, 0xFDF405F8u, 0x00003FC0u, 0xC0000E00u, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0x0BFFF850u, 0xF1F405FCu, 0x00003FC3u, 0x00000700u, 0xFFFFFFF0u},
    {0xFFFFFFFFu, 0x64FFF890u, 0x39F800FCu, 0x02021FFEu, 0x00040180u, 0xFFFFFFE0u},
    {0xFFFFFFFFu, 0x641FE890u, 0x09FFFC7Eu, 0x3F821FF0u, 0x00040180u, 0xFFFFFFE0u},
    {0xFFFFFFFFu, 0x110FE081u, 0x10FFFE7Eu, 0xF38057F8u, 0x000000FFu, 0xFFFFFFC0u},
    {0xFFFFFFFFu, 0x110FF081u, 0x107FFFFFu, 0xE0C057FCu, 0x007C007Fu, 0xFFFFFF80u},
    {0xFFFFFFFFu, 0x85A7FC00u, 0x027FFFFFu, 0x007E06FEu, 0x00FF1C00u, 0xFFFFFE00u},
    {0x0FFFFFFFu, 0x85A7FF00u, 0xC27FFFFFu, 0x003F06FFu, 0x00FFFE00u, 0xFFFFFC00u},
    {0x07FFFFFFu, 0x9051FF00u, 0xF51E3FFFu, 0x04018E7Fu, 0x01CFFF81u, 0xFFFFFC80u},
    {0x07FFFFFFu, 0x10507F00u, 0xF50003FFu, 0x0401FC7Fu, 0x01CFF1F9u, 0xFFFFFC80u},
    {0x87FFFFFFu, 0x0A0A9F88u, 0xF10009F8u, 0x018DF93Fu, 0x01E108FCu, 0xFFFFF800u},
    {0x87FFFFFFu, 0x0A0A87C8u, 0xF1000990u, 0xFFFCC13Fu, 0x03A1081Fu, 0xFFFFE000u},
    {0x47FFFFFFu, 0x550553C5u, 0xF8440040u, 0xFFF914CFu, 0xDF114507u, 0xFFFFC040u},
    {0x47FFFFFFu, 0x550553E5u, 0xF8470640u, 0xC03114C3u, 0xFC114503u, 0xFFFF8043u},
    {0xA3FFFFFFu, 0x060083E5u, 0xF8FFFF81u, 0x820A29A1u, 0xFA1A5021u, 0xFFFF801Fu},
    {0xA3FFFFFFu, 0x060083E5u, 0xF9FFFFC1u, 0x820A29A1u, 0x021A5021u, 0xFFFF803Fu},
    {0x47FFFFFFu, 0x000443C0u, 0xFFFFFFFFu, 0x01041541u, 0x54040501u, 0xFFFE013Cu},
    {0x47FFFFFFu, 0xC00443E0u, 0xFFFFFFFFu, 0x01041541u, 0x54040501u, 0xFFF8013Cu},
    {0x03FFFFFFu, 0xE11623F0u, 0xFFFFFFFFu, 0x5081010Fu, 0x005A2600u, 0xFFF00034u},
    {0x03FFFFFFu, 0xFD1622F8u, 0xFFFFFFFFu, 0x5081011Bu, 0x005A2600u, 0xFFE0007Cu},
    {0x10FFFFFFu, 0xFFD414FCu, 0xFFFFFFFFu, 0x5005547Fu, 0x55001554u, 0xFFE00078u},
    {0x10FFFFFFu, 0xFFF414FCu, 0xFFFFFFFFu, 0x500555FFu, 0x55001554u, 0xFFF80078u},
    {0x08FFFFFFu, 0xFFF091FCu, 0xFFFFFFFFu, 0x0214A1E5u, 0x58900900u, 0xFFFC0079u},
    {0x09FFFFFFu, 0xFFF891F0u, 0xFFFE003Fu, 0x0214A1E5u, 0x58900900u, 0xFFFE0039u},
    {0x51FFFFFFu, 0xFFFC15E0u, 0xFF800000u, 0x504517C5u, 0x54500450u, 0xFFFF0039u},
    {0x50FFFFFFu, 0x7FFF15E0u, 0xFF000000u, 0x504517C5u, 0x54500450u, 0xFFFFC039u},
    {0xA0FFFFFFu, 0x3FFF11E2u, 0xFE00FFC0u, 0x00090791u, 0x98200018u, 0xFFFFE438u},
    {0xA07FFFFFu, 0x3FFE10F2u, 0xFE070038u, 0x00090713u, 0x98200018u, 0xFFFFE438u},
    {0x507FFFFFu, 0x1FFE1471u, 0xF418000Eu, 0x00000F53u, 0x08100000u, 0xFFFF8038u},
    {0x50FFFFFFu, 0x83FF1479u, 0xC0600003u, 0x00001E57u, 0x08100000u, 0xFFFF0000u},
    {0x00FFFFFFu, 0xC3FF2978u, 0xC0800000u, 0x5500BC87u, 0x0010A800u, 0xFFFF0080u},
    {0x01FFFFFFu, 0x227F297Cu, 0x03001E00u, 0x5500B88Eu, 0x0010A800u, 0xFFF00080u},
    {0x01FFFFFFu, 0x113F017Cu, 0x06007F80u, 0x1510140Cu, 0x00086014u, 0xFFF00040u},
    {0x00FFFFFFu, 0x093F017Eu, 0x0C00FFC0u, 0x15101400u, 0x00087014u, 0xFFF00040u},
    {0x617FFFFFu, 0x049F883Fu, 0x1801FFE0u, 0x24602004u, 0x00007940u, 0xFFE00000u},
    {0xF13FFFFFu, 0x028FC80Fu, 0x1003FFE0u, 0x24602004u, 0x00003940u, 0xFFC00000u},
    {0xF17FFFFFu, 0xE307C447u, 0x21E3FFF3u, 0x00E07D00u, 0xF0001808u, 0xFFC00001u},
    {0xF14FFFFFu, 0xE107C447u, 0x61E3FFF3u, 0x01E07D00u, 0xF0001808u, 0xFFE0001Du},
    {0xFA4FFFFFu, 0xE087C047u, 0x41E3FFF3u, 0x93987C18u, 0xF0181A50u, 0xFFF003FDu},
    {0xFE47FFFFu, 0x0087E043u, 0xC003FFF0u, 0x93187C18u, 0x00583250u, 0xFFF003FCu},
    {0xFE0FFFFFu, 0x0047F505u, 0x8003FFF0u, 0x03150000u, 0x00783400u, 0xFFF003ECu},
    {0xFF0FFFFFu, 0xBC43F504u, 0x9F7BFFEFu, 0x03150000u, 0xFCE43C00u, 0xFFF800EFu},
    {0x7F8FFFFFu, 0xBC43E284u, 0x9F79FFEFu, 0x03A00A01u, 0xFFE7FC88u, 0xFFFC00FFu},
    {0x3FCFFFFFu, 0xBC41F284u, 0x1F78FFCFu, 0x01E00A01u, 0xFFE7DC88u, 0xFFFC00FFu},
    {0x7FCFFFFFu, 0x0023F905u, 0x00006300u, 0x01C14001u, 0x83E7CE01u, 0xFFFF00FFu},
    {0x7FC3FFFFu, 0x0023F905u, 0x00000000u, 0x01E14001u, 0x00E00F81u, 0xFFFF80F0u},
    {0x3FD3FFFFu, 0xEFA1F884u, 0x7BFE0001u, 0x01721000u, 0x00F00781u, 0xFFFF80F0u},
    {0x3F91FFFFu, 0xEFA1F884u, 0x7BFE0001u, 0x017A1000u, 0xC0FF87C1u, 0xFFFF00F3u},
    {0xBFD1FFFFu, 0xEFA1FC24u, 0x7BFE0001u, 0x40580000u, 0xCFFF83E0u, 0xFFFFC0F3u},
    {0xBF51FFFFu, 0x0FA1FC24u, 0x78000C00u, 0x405C0000u, 0xCFFF81F8u, 0xFFFFE003u},
    {0x7F13FFFFu, 0x0029FC80u, 0x00000C00u, 0x000C4011u, 0x0F0004FCu, 0xFFFFF700u},
    {0x7F17FFFFu, 0xC029FC80u, 0x01F00003u, 0x06044011u, 0xE400040Eu, 0xFFFFFF8Cu},
    {0x7F07FFFFu, 0xCF44FD54u, 0x3DF38073u, 0x47C40011u, 0xE400000Eu, 0xFFFFFFFCu},
    {0x7F07FFFFu, 0xCF45F154u, 0x3DF38073u, 0x4FCC0011u, 0xE6060006u, 0xFFFFFFFCu},
    {0x3E17FFFFu, 0xCF43EA12u, 0xBDF38073u, 0x8C9DC904u, 0xE7FFF006u, 0xFFFFFFFCu},
    {0x3E17FFFFu, 0x0047EA12u, 0x80000000u, 0x8499C904u, 0xE7FFF803u, 0xFFFFFFFCu},
    {0x3C53FFFFu, 0x0087F020u, 0xC0000000u, 0x8FD1C054u, 0xE7FFFC03u, 0xFFFFFFFCu},
    {0x1E51FFFFu, 0xDE8FF838u, 0x5EF780FFu, 0xEFD9E054u, 0xFFFFFE03u, 0xFFFFFFFFu},
    {0x3E53FFFFu, 0xDF0FFFFCu, 0x7EF780FFu, 0xEFDDE624u, 0xFFFFFF20u, 0xFFFFFFFFu},
    {0xFE53FFFFu, 0xDF0FFFFFu, 0x3EF780FFu, 0xEFDDE624u, 0xFFFFFF20u, 0xFFFFFFFFu},
    {0xFE53FFFFu, 0x021FFFFFu, 0x30000000u, 0xEFDDE511u, 0xFFFFFF04u, 0xFFFFFFFFu},
    {0xFE53FFFFu, 0xE41FFFC7u, 0x18000001u, 0xE01DE511u, 0xFFFFFF84u, 0xFFFFFFFFu},
    {0xFF47FFFFu, 0xE81FFE13u, 0x09E00001u, 0xE0B9E400u, 0xFFFFFFC0u, 0xFFFFFFFFu},
    {0xFF47FFFFu, 0xF81FC013u, 0xF5E78079u, 0xFCA3E403u, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xDF07FFFFu, 0x301FC414u, 0xFA078078u, 0xFC43F00Fu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xC703FFFFu, 0xE01F8414u, 0xFD878078u, 0xFC43F80Fu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0x600BFFFFu, 0xBC1A0202u, 0xFE600001u, 0xFC83FFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0x600BFFFFu, 0xFE020202u, 0xFFB80006u, 0xFC83FFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0x001FFFFFu, 0xFE0157C0u, 0xFFEF0039u, 0xFE0BFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0x001FFFFFu, 0xFE015FFEu, 0xFFFFFFFFu, 0xFF8BFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xC01FFFFFu, 0xFF87FFFFu, 0xFFFFFFFFu, 0xFFC3FFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFE1FFFFFu, 0xFFCFFFFFu, 0xFFF8E3C7u, 0xFFE3FFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFF3FFFFFu, 0xFFEFFFFFu, 0xFFF8E3C7u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFF8E3C7u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFF8E3C7u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFF8FFC7u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFF8FFC7u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFF8FFC7u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
    {0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu},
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
