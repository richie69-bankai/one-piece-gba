#ifndef WORLD_REGISTRY_H
#define WORLD_REGISTRY_H

constexpr int WORLD_W = 16384;
constexpr int WORLD_Z_MIN = -3950;
constexpr int WORLD_Z_MAX = 3950;
constexpr int ISLAND_COUNT = 33;

struct IslandNode
{
    const char* name;
    const char* region;
    const char* arc;
    int x;
    int z;
    int landmark_frame;
    int town_id;        // 1=Foosha, 2=Shells, 3=Orange, 4=Syrup, 5=Baratie, 6=Arlong, 10=RevMtn, 11=FishMan, 20=Sabaody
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
    {"MARINEFORD HQ", "PARADISE", "CH.9 SUMMIT WAR", 15720, 640, 0, 0, false},
    {"AMAZON LILY", "CALM BELT", "CH.9 BOA HANCOCK", 14900, 1280, 5, 0, false},
    {"IMPEL DOWN", "CALM BELT", "CH.9 GREAT PRISON", 15550, 1320, 0, 0, false},
    {"FISH-MAN PORT", "NEW WORLD", "GATE TO PARADISE", 650, 0, 5, 11, true},
    {"PUNK HAZARD", "NEW WORLD", "POST-SKIP ICE/FIRE", 1550, -280, 5, 0, false},
    {"DRESSROSA", "NEW WORLD", "DOFLAMINGO ARC", 2600, 240, 0, 0, false},
    {"ZOU", "NEW WORLD", "MINK TRIBE ISLE", 3700, -340, 5, 0, false},
    {"WHOLE CAKE IS.", "NEW WORLD", "BIG MOM / KATAKURI", 4750, 320, 0, 0, false},
    {"WANO COUNTRY", "NEW WORLD", "KAIDO (ONIGASHIMA)", 5850, -160, 4, 0, false},
    {"ELBAF", "NEW WORLD", "WARLAND OF GIANTS", 6950, 220, 5, 0, false},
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

constexpr int SABAODY_SPAWN_WX = 336;
constexpr int SABAODY_SPAWN_WY = -232;
constexpr int SABAODY_CAM_MIN_X = -648;
constexpr int SABAODY_CAM_MAX_X = 648;
constexpr int SABAODY_CAM_MIN_Y = -688;
constexpr int SABAODY_CAM_MAX_Y = 688;

constexpr unsigned long long COLL_SABAODY_1536[192][3] = {
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0x3fffffffffffffffULL, 0x63ffffffffffffc6ULL, 0xfffffffffffffffcULL},
    {0x0fffffffffffffffULL, 0x60ffffffffffff06ULL, 0xfffffffffffffff0ULL},
    {0x03ffffffffffffffULL, 0x003ffffffffffc00ULL, 0xffffffffffffffc0ULL},
    {0x00ffffffffffffffULL, 0x000ffffffffff000ULL, 0xffffffffffffff00ULL},
    {0x003fffffffffffffULL, 0x0003ffffffffc000ULL, 0xfffffffffffffc00ULL},
    {0x003fffffffffffffULL, 0x0003ffffffff8000ULL, 0xfffffffffffff800ULL},
    {0x003fffffffffffffULL, 0x0003ffffffffc000ULL, 0xfffffffffffffc00ULL},
    {0x003fffffffffffffULL, 0x0003ffffffff8000ULL, 0xfffffffffffff800ULL},
    {0x00ffffffffffffffULL, 0x000fffffffffe000ULL, 0xfffffffffffffe00ULL},
    {0x03ffffffffffffffULL, 0x000ffffffffff000ULL, 0xffffffffffffff80ULL},
    {0x0fffffffffffffffULL, 0x6003ffc3c3ffc006ULL, 0xffffffffffffffe0ULL},
    {0x3fffffffffffffffULL, 0x6000ff0ff0ff0006ULL, 0xfffffffffffffff8ULL},
    {0xffffffffffffffffULL, 0xe8003c3ffc3c002eULL, 0xfffffffffffffffeULL},
    {0xffffffffffffffffULL, 0xfe0000fffc0000ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff8000fff00003ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffe0003fc0000fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfff8000f00001fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfff0000000000fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffc00000000063ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff180000000060ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfe180000000000ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff000000000000ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfe000000000000ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff000000000018ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfe060000000018ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff860000000003ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffe0000000000fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfff8000000003fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfffc000000003fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfff0000000000fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffc00000000003ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff000800002000ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfc003e0000f8003fULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xf000ff8003fe000fULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xc003ffe007ff8003ULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0x000fffe00fffe000ULL, 0xffffffffffffffffULL},
    {0x3ffc063fffffffffULL, 0x003ffff00ffff800ULL, 0xfffffffffc183ffcULL},
    {0x0ff0060fffffffffULL, 0x00ffffe00ffffe00ULL, 0xfffffffff0000ff0ULL},
    {0x03c60003ffffffffULL, 0x03fffff00fffff80ULL, 0xffffffffc60003c0ULL},
    {0x00060000ffffffffULL, 0x0fffffe00fffffe0ULL, 0xffffffff06000000ULL},
    {0x000000003fffffffULL, 0x3ffffff00ffffff8ULL, 0xfffffffc00000000ULL},
    {0x000000000fffffffULL, 0xffffffe00ffffffeULL, 0xfffffff000000000ULL},
    {0x8000000003ffffffULL, 0xfffffff00fffffffULL, 0xfffffffc00000001ULL},
    {0x00000000f0ffffffULL, 0xffffffe00fffffffULL, 0xffffffff00000000ULL},
    {0x00000003fc3fffffULL, 0x3ffffff00ffffffcULL, 0xffffffffc0000000ULL},
    {0x0000000fff0fffffULL, 0x0fffffe007fffff0ULL, 0xffffffffc0000000ULL},
    {0x0000003fffcfffffULL, 0x6fffffc003ffffe6ULL, 0xffffffff00000000ULL},
    {0x000000ffffcfffffULL, 0x6fffff8003fffff6ULL, 0xfffff3fc00000000ULL},
    {0x000000ffff0fffffULL, 0x0fffffc003ffffe0ULL, 0xffffe0f000000000ULL},
    {0x0000003ffc0fffffULL, 0x0fffff8003fffff0ULL, 0xfffff00000000000ULL},
    {0x0000000ff00fffffULL, 0x0fffffe007ffffe0ULL, 0xffffe00000000000ULL},
    {0x00000003c03fffffULL, 0x3fffffe00ffffff8ULL, 0xfffff98000000018ULL},
    {0x0000000000ffffffULL, 0xfffffff00ffffffeULL, 0xffffff8000000018ULL},
    {0x8000000003ffffffULL, 0xffffffe00fffffffULL, 0xffffff8000000003ULL},
    {0xc00000000fffffffULL, 0xfffffff00fffffffULL, 0xffffffc000000003ULL},
    {0x000000003fffffffULL, 0xffffffe00fffffffULL, 0xffffff0000000000ULL},
    {0x00000000ffffffffULL, 0x3ffffff00ffffffcULL, 0xfffffc0000000000ULL},
    {0x00800003ffffffffULL, 0x0fffffe00ffffff0ULL, 0xfffff00000000200ULL},
    {0x03e00003ffffffffULL, 0x03fffff00fffffc0ULL, 0xffffc00020000f80ULL},
    {0x0ff80000ffffffffULL, 0x00ffffe00fffff00ULL, 0xffff0000f8003fe0ULL},
    {0x3ffeee003fffffffULL, 0x003ffff00ffffc00ULL, 0xfffe0003feeefff8ULL},
    {0xfffffe000fffffffULL, 0x000fffe007fff000ULL, 0xfffe000ffffffffeULL},
    {0xffffff8007ffffffULL, 0x8003ffc003ffc003ULL, 0xffff803fffffffffULL},
    {0xffffffe003ffffffULL, 0xe000ff0000ff000fULL, 0xffffe0ffffffffffULL},
    {0xfffffff8003fffffULL, 0xf8003c60003c003fULL, 0xfffffbffffffffffULL},
    {0xfffffffe000fffffULL, 0xfe000060000000ffULL, 0xffffffffffffffffULL},
    {0xfffffffc0003ffffULL, 0xff800000000003ffULL, 0xffffffffffffffffULL},
    {0xfffffff00000ffffULL, 0xffe0000000000fffULL, 0xffffffffffffffffULL},
    {0xffffffc000003fffULL, 0xfff8000000001fffULL, 0xffffffffffffffffULL},
    {0xffffff800001bfffULL, 0xfff0000000000fffULL, 0xffffffffffffffffULL},
    {0xffffffc00001bfffULL, 0xffc00000000003ffULL, 0xffffffffffffffffULL},
    {0xffffff8000003fffULL, 0xff000000000000ffULL, 0xffffffffffffffffULL},
    {0xffffffe00000ffffULL, 0xfe000000000006ffULL, 0xffffffffffffffffULL},
    {0xfffffff80003ffffULL, 0xff000000000006ffULL, 0xffffffffffffffffULL},
    {0xfffffffe000fffffULL, 0xfe600000000000ffULL, 0xffffffffffffffffULL},
    {0xffffffff803fffffULL, 0xff600000000000ffULL, 0xffffffffffffffffULL},
    {0xffffffffeeffffffULL, 0xfe000000000000ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff800000000183ffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffe0000000018fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xfff0000000003fffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffc000000000ffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xff0000000003ffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0x3c002000000fffffULL, 0xffffffffffffffc6ULL},
    {0xffffffffffffffffULL, 0x0000f800003fffffULL, 0xffffffffffffff06ULL},
    {0xffffffffffffffffULL, 0x0003fe0000ffffffULL, 0xfffffffffffffc00ULL},
    {0xffffffffffffffffULL, 0x000fff8003ffffffULL, 0xfffffffffffff000ULL},
    {0xffffffffffffffffULL, 0x001fffeeefffffffULL, 0xffffffffffffc000ULL},
    {0xffffffffffffffffULL, 0x003fffffffffffffULL, 0xffffffffffff8000ULL},
    {0xffffffffffffffffULL, 0x003fffffffffffffULL, 0xffffffffffffc000ULL},
    {0xffffffffffffffffULL, 0x003fffffffffffffULL, 0xffffffffffff8000ULL},
    {0xffffffffffffffffULL, 0x00ffffffffffffffULL, 0xffffffffffffe000ULL},
    {0xffffffffffffffffULL, 0x03ffffffffffffffULL, 0xfffffffffffff800ULL},
    {0xffffffffffffffffULL, 0x0fffffffffffffffULL, 0xfffffffffffffe06ULL},
    {0xffffffffffffffffULL, 0x3fffffffffffffffULL, 0xffffffffffffff86ULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffeeULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
    {0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL},
};

#endif
