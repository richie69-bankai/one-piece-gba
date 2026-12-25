#ifndef SEA_TPS_H
#define SEA_TPS_H

#ifndef SEA_WAVE_SPIKE
#define SEA_WAVE_SPIKE 1
#endif

#if SEA_WAVE_SPIKE

#include "bn_array.h"
#include "bn_bg_palette_ptr.h"
#include "bn_blending.h"
#include "bn_color.h"
#include "bn_display.h"
#include "bn_fixed.h"
#include "bn_optional.h"
#include "bn_regular_bg_position_hbe_ptr.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_text_generator.h"
#include "bn_vector.h"

#include "bn_regular_bg_items_sea_horizon.h"
#include "bn_regular_bg_items_sea_water_swells.h"
#include "bn_sprite_items_sea_bow_wake.h"
#include "bn_sprite_items_sea_wave_crests.h"

namespace sea_tps
{
    enum class SeaWeatherPreset : unsigned char
    {
        Calm  = 0,
        Reef  = 1,
        Storm = 2,
        Boss  = 3
    };

    enum class SeaDepthBand : unsigned char
    {
        Shallows = 0, // < 220m from shore/island
        MidSea   = 1, // 220m .. 420m coastal drop-off
        DeepSea  = 2  // >= 420m open ocean
    };

    struct WaveComponent
    {
        bn::fixed dir_x;
        bn::fixed dir_z;
        bn::fixed amplitude;
        bn::fixed wavelength;
        bn::fixed steepness;
        bn::fixed speed;
        bn::fixed phase;
    };

    struct WaveSample
    {
        bn::fixed height;
        bn::fixed dx;
        bn::fixed dz;
        bn::fixed steep_sum;
    };

    struct HullBuoyancy
    {
        bn::fixed heave_y;          // Vertical hull heave (negative = up, positive = down)
        bn::fixed roll_deg;         // Clamped roll angle (degrees)
        bn::fixed pitch_scale_y;    // Clamped pitch squash/stretch multiplier
        bn::fixed submersion_drag;  // Hydrodynamic drag (0.88..1.00)
        bn::fixed slope_speed_mult; // Climb slow (0.75) <-> drop surge (1.18)
        int foam_score;             // 0..255 foam/spray intensity
        int impact_burst;           // >0 during high-wave crest/drop splash burst
        bool rain_active;           // True in Storm/Boss weather
    };

    struct WeatherParams
    {
        bn::fixed amp_scale;
        bn::fixed steep_scale;
        bn::fixed speed_scale;
        int high_wave_pct;          // % chance a spawned wave crest is a High Wave swell
        bool enable_rain;
        const char* label;
    };

    // Physical wave crest object rolling from horizon (z_prog=0) -> ship (z_prog=1)
    struct WaveCrestObj
    {
        bool active;
        bool is_high;        // false = Low Wave (+2/-2px), true = High Wave (+6px climb / -4px drop)
        bn::fixed z_prog;    // 0.0 (horizon) .. 1.08 (past stern)
        bn::fixed lane_x;    // Base lane offset (-76..+76)
        bn::fixed z_speed;   // Advance rate per frame
        int roll_sign;       // -1 or +1 subtle roll bias as wave hits hull
    };

    constexpr int WAVE_COUNT = 3;
    constexpr int WAVE_CREST_POOL_SIZE = 5;
    constexpr int FOAM_PUFF_POOL_SIZE = 3;

    // Fixed shared OAM sprite sort-layer buckets (prevents bn_sorted_sprites 16-layer overflow)
    constexpr int WAVE_CREST_Z = 10;   // All sea_wave_crests share 1 bucket
    constexpr int WAKE_FOAM_Z  = -36;  // All sea_bow_wake (bow/stern/foam) + rain share 1 bucket
    constexpr int SHIP_Z       = -40;  // Going Merry + hull
    constexpr int HUD_Z        = -120; // HUD / "W" badge (shared with log_marker)

    // 1. Lock island sprites behind Going Merry & water surface (bg_priority 2 vs ship bg_priority 1)
    inline void configure_layer_priorities(bn::sprite_ptr& boat,
                                           bn::ivector<bn::sprite_ptr>& vis_islands,
                                           bn::sprite_ptr& pano0_l, bn::sprite_ptr& pano0_r,
                                           bn::sprite_ptr& pano1_l, bn::sprite_ptr& pano1_r)
    {
        boat.set_bg_priority(1);
        boat.set_z_order(SHIP_Z);
        for(int i = 0; i < vis_islands.size(); ++i)
        {
            vis_islands[i].set_bg_priority(2);
        }
        pano0_l.set_bg_priority(2);
        pano0_r.set_bg_priority(2);
        pano1_l.set_bg_priority(2);
        pano1_r.set_bg_priority(2);
        bn::blending::set_transparency_alpha(bn::fixed(0.45));
    }

    // Heavier wooden-ship handling constants (true hull weight & inertia)
    constexpr bn::fixed SHIP_TURN_ACCEL = bn::fixed(0.12);
    constexpr bn::fixed SHIP_TURN_MAX   = bn::fixed(1.30);
    constexpr bn::fixed SHIP_TURN_DAMP  = bn::fixed(0.92);
    constexpr bn::fixed SHIP_ACCEL      = bn::fixed(0.10);
    constexpr bn::fixed SHIP_BRAKE      = bn::fixed(0.10);
    constexpr bn::fixed SHIP_COAST_DAMP = bn::fixed(0.96);

    constexpr WaveComponent BASE_WAVES[WAVE_COUNT] = {
        {bn::fixed(0.85),  bn::fixed(0.52), bn::fixed(1.60), bn::fixed(96),  bn::fixed(0.42), bn::fixed(1.40), bn::fixed(0)},
        {bn::fixed(-0.55), bn::fixed(0.83), bn::fixed(1.10), bn::fixed(64),  bn::fixed(0.35), bn::fixed(1.90), bn::fixed(73)},
        {bn::fixed(0.25),  bn::fixed(-0.96),bn::fixed(0.65), bn::fixed(40),  bn::fixed(0.28), bn::fixed(2.45), bn::fixed(149)},
    };

    inline bn::fixed clamp_local(bn::fixed v, bn::fixed lo, bn::fixed hi)
    {
        return (v < lo) ? lo : ((v > hi) ? hi : v);
    }

    inline bn::fixed heavy_ship_max_speed(bool in_calm, bool has_merry, bool boosting)
    {
        if(in_calm) return boosting ? bn::fixed(1.45) : bn::fixed(0.60);
        if(has_merry) return boosting ? bn::fixed(3.75) : bn::fixed(2.10);
        return boosting ? bn::fixed(2.95) : bn::fixed(1.65);
    }

    inline WeatherParams get_weather_params(SeaWeatherPreset preset)
    {
        switch(preset)
        {
            case SeaWeatherPreset::Calm:
                return {bn::fixed(0.60), bn::fixed(0.55), bn::fixed(0.85), 25, false, "CALM"};
            case SeaWeatherPreset::Reef:
                return {bn::fixed(0.95), bn::fixed(1.10), bn::fixed(1.05), 35, false, "REEF"};
            case SeaWeatherPreset::Storm:
                return {bn::fixed(1.50), bn::fixed(1.40), bn::fixed(1.30), 60, true,  "STORM"};
            case SeaWeatherPreset::Boss:
                return {bn::fixed(1.35), bn::fixed(1.30), bn::fixed(1.20), 50, true,  "BOSS"};
        }
        return {bn::fixed(0.60), bn::fixed(0.55), bn::fixed(0.85), 25, false, "CALM"};
    }

    // Fast quarter-wave 256-step sine table in [-256..+256]
    inline int fast_sin256(int a)
    {
        static constexpr short Q_SIN[65] = {
              0,   6,  13,  19,  25,  31,  38,  44,  50,  56,  62,  68,  74,  80,  86,  92,
             98, 104, 109, 115, 121, 126, 132, 137, 142, 147, 152, 157, 162, 167, 172, 177,
            181, 185, 190, 194, 198, 202, 206, 209, 213, 216, 220, 223, 226, 229, 231, 234,
            237, 239, 241, 243, 245, 247, 248, 250, 251, 252, 253, 254, 255, 255, 256, 256, 256
        };
        int idx = a & 255;
        if(idx <= 64) return Q_SIN[idx];
        if(idx <= 128) return Q_SIN[128 - idx];
        if(idx <= 192) return -Q_SIN[idx - 128];
        return -Q_SIN[256 - idx];
    }

    inline int fast_cos256(int a) { return fast_sin256(a + 64); }

    inline SeaDepthBand classify_depth_band(int nearest_shore_dist, bool in_calm_belt)
    {
        if(nearest_shore_dist < 220) return SeaDepthBand::Shallows;
        if(nearest_shore_dist < 420 || in_calm_belt) return SeaDepthBand::MidSea;
        return SeaDepthBand::DeepSea;
    }

    inline bn::fixed depth_band_speed_mult(SeaDepthBand band)
    {
        if(band == SeaDepthBand::Shallows) return bn::fixed(0.88);
        if(band == SeaDepthBand::DeepSea)  return bn::fixed(1.04);
        return bn::fixed(1.00);
    }

    // Physical Wave Encounter Manager: spawns organic Low & High waves from horizon -> hull
    struct WaveEncounterSystem
    {
        WaveCrestObj crests[WAVE_CREST_POOL_SIZE] = {};
        unsigned int rng_state = 0x13579BDFu;
        int spawn_cooldown = 18;
        int burst_timer = 0;

        int next_rand(int mod)
        {
            rng_state = rng_state * 1664525u + 1013904223u;
            return static_cast<int>((rng_state >> 16) % static_cast<unsigned int>(mod));
        }

        void reset()
        {
            for(int i = 0; i < WAVE_CREST_POOL_SIZE; ++i) crests[i].active = false;
            spawn_cooldown = 18;
            burst_timer = 0;
        }

        // Advance active wave crests, render sea_wave_crests sprites, and compute physical hull response
        HullBuoyancy update(bn::ivector<bn::sprite_ptr>& crest_sprites,
                            bn::fixed speed,
                            bn::fixed turn_vel,
                            bn::fixed boat_sway,
                            int tick,
                            SeaWeatherPreset preset,
                            SeaDepthBand depth_band,
                            int nearest_shore_dist)
        {
            const WeatherParams wp = get_weather_params(preset);
            if(burst_timer > 0) --burst_timer;

            // Organic staggered wave spawning (no rigid metronome)
            if(spawn_cooldown > 0)
            {
                --spawn_cooldown;
            }
            else
            {
                for(int i = 0; i < WAVE_CREST_POOL_SIZE; ++i)
                {
                    if(!crests[i].active)
                    {
                        bool high = (next_rand(100) < wp.high_wave_pct);
                        // High waves center more tightly on the ship's course so the player physically climbs them!
                        int lane = high ? (next_rand(45) - 22) : (next_rand(140) - 70);
                        crests[i].active = true;
                        crests[i].is_high = high;
                        crests[i].z_prog = bn::fixed(0.02);
                        crests[i].lane_x = bn::fixed(lane);
                        crests[i].z_speed = (high ? bn::fixed(0.0085) : bn::fixed(0.0110)) * wp.speed_scale;
                        crests[i].roll_sign = (next_rand(2) == 0) ? -1 : 1;
                        // Organic staggered interval: 22..58 ticks
                        spawn_cooldown = (preset == SeaWeatherPreset::Storm) ? (16 + next_rand(20)) : (24 + next_rand(34));
                        break;
                    }
                }
            }

            // Gentle ambient Gerstner swell baseline
            int amb_s = fast_sin256((tick * 3) & 255);
            bn::fixed heave = (bn::fixed(amb_s) / 256) * bn::fixed(1.2) * wp.amp_scale;
            bn::fixed pitch_sc = bn::fixed(1.0);
            bn::fixed roll_deg = bn::fixed(0);
            bn::fixed slope_spd = bn::fixed(1.0);
            bn::fixed drag = bn::fixed(1.0);
            int foam = (depth_band == SeaDepthBand::Shallows && nearest_shore_dist < 220)
                ? (220 - nearest_shore_dist) / 2 : 35;

            bn::fixed abs_spd = (speed < 0) ? -speed : speed;
            bn::fixed spd_advance = abs_spd * bn::fixed(0.0032);

            for(int i = 0; i < WAVE_CREST_POOL_SIZE && i < crest_sprites.size(); ++i)
            {
                WaveCrestObj& c = crests[i];
                if(!c.active)
                {
                    crest_sprites[i].set_visible(false);
                    continue;
                }

                c.z_prog += c.z_speed + spd_advance;
                c.lane_x -= turn_vel * bn::fixed(1.4);
                if(c.z_prog >= bn::fixed(1.08))
                {
                    c.active = false;
                    crest_sprites[i].set_visible(false);
                    continue;
                }

                // Clamped water-plane projection (y=12..68) + horizon-edge alpha blend-in
                bn::fixed z = c.z_prog;
                if(z < bn::fixed(0.08))
                {
                    crest_sprites[i].set_visible(false);
                    continue;
                }
                bn::fixed z2 = z * z;
                bn::fixed sx = c.lane_x * (bn::fixed(0.32) + z * bn::fixed(0.95));
                bn::fixed sy = clamp_local(bn::fixed(12) + z2 * bn::fixed(56), bn::fixed(12), bn::fixed(68));
                bn::fixed sc_x = clamp_local(bn::fixed(0.32) + z * (c.is_high ? bn::fixed(0.90) : bn::fixed(0.68)),
                                             bn::fixed(0.32), bn::fixed(1.22));
                // Flatten vertical scale near horizon so crest emerges smoothly from water plane
                bn::fixed horizon_ramp = clamp_local((z - bn::fixed(0.08)) / bn::fixed(0.22), bn::fixed(0.25), bn::fixed(1.0));
                bn::fixed sc_y = clamp_local(sc_x * horizon_ramp, bn::fixed(0.20), bn::fixed(1.20));

                // Frame selection from sea_wave_crests.bmp (0=Low, 1=Medium, 2=High, 3=Breaking)
                int frame = 0;
                if(c.is_high)
                {
                    frame = (z > bn::fixed(0.72)) ? 3 : 2;
                }
                else
                {
                    frame = (z > bn::fixed(0.55)) ? 1 : 0;
                }
                crest_sprites[i].set_visible(true);
                crest_sprites[i].set_blending_enabled(z < bn::fixed(0.28));
                crest_sprites[i].set_item(bn::sprite_items::sea_wave_crests, frame);
                crest_sprites[i].set_position(clamp_local(sx, bn::fixed(-116), bn::fixed(116)), sy);
                crest_sprites[i].set_scale(sc_x, sc_y);
                // Keep fixed shared WAVE_CREST_Z bucket (zero per-frame sort-layer reallocation)

                // Physical hull-wave interaction when crest rolls into Going Merry's beam!
                bn::fixed lat_err = sx - boat_sway;
                if(lat_err < 0) lat_err = -lat_err;
                bool hits_hull = (lat_err < (c.is_high ? bn::fixed(54) : bn::fixed(42)));

                if(hits_hull && z >= bn::fixed(0.56) && z <= bn::fixed(0.96))
                {
                    if(c.is_high)
                    {
                        if(z < bn::fixed(0.76))
                        {
                            // CLIMBING HIGH WAVE FACE: lift -6px up, slow ~25% (0.75x), pitch up!
                            bn::fixed u = (z - bn::fixed(0.56)) / bn::fixed(0.20); // 0..1
                            heave -= bn::fixed(6.0) * u;
                            slope_spd = bn::fixed(0.75);
                            pitch_sc = bn::fixed(1.0) + bn::fixed(0.07) * u;
                            roll_deg += bn::fixed(c.roll_sign * 7) * u;
                            drag = bn::fixed(0.90);
                            foam += 95;
                        }
                        else
                        {
                            // CRESTING & DROPPING DOWN THE BACK: dip +4px, gravity surge (1.18x), splash burst!
                            bn::fixed u = (z - bn::fixed(0.76)) / bn::fixed(0.20); // 0..1
                            heave += bn::fixed(4.0) * u;
                            slope_spd = bn::fixed(1.18);
                            pitch_sc = bn::fixed(1.0) - bn::fixed(0.06) * u;
                            roll_deg -= bn::fixed(c.roll_sign * 5) * u;
                            foam += 150;
                            if(burst_timer < 14) burst_timer = 18;
                        }
                    }
                    else
                    {
                        // LOW WAVE: subtle +2px / -2px heave & minor speed dip
                        if(z < bn::fixed(0.76))
                        {
                            bn::fixed u = (z - bn::fixed(0.56)) / bn::fixed(0.20);
                            heave -= bn::fixed(2.0) * u;
                            if(slope_spd > bn::fixed(0.93)) slope_spd = bn::fixed(0.93);
                            pitch_sc = bn::fixed(1.0) + bn::fixed(0.025) * u;
                            roll_deg += bn::fixed(c.roll_sign * 3) * u;
                            foam += 40;
                        }
                        else
                        {
                            bn::fixed u = (z - bn::fixed(0.76)) / bn::fixed(0.20);
                            heave += bn::fixed(2.0) * u;
                            if(slope_spd < bn::fixed(1.04)) slope_spd = bn::fixed(1.04);
                            pitch_sc = bn::fixed(1.0) - bn::fixed(0.025) * u;
                            foam += 55;
                        }
                    }
                }
            }

            if(preset == SeaWeatherPreset::Storm || preset == SeaWeatherPreset::Boss) foam += 45;
            if(foam > 255) foam = 255;

            return {
                clamp_local(heave, bn::fixed(-7), bn::fixed(5)),
                clamp_local(roll_deg, bn::fixed(-10), bn::fixed(10)),
                clamp_local(pitch_sc, bn::fixed(0.93), bn::fixed(1.07)),
                drag,
                slope_spd,
                foam,
                burst_timer,
                wp.enable_rain
            };
        }
    };

    // Hardware GBA HDMA Scanline Wave Displacement on sea_water_swells (zero extra BG layers!)
    inline void update_hdma_ocean_waves(bn::array<bn::fixed, bn::display::height()>& hdma_dx,
                                        bn::fixed base_x,
                                        int tick,
                                        int sea_yaw,
                                        SeaWeatherPreset preset)
    {
        const WeatherParams wp = get_weather_params(preset);
        const int t1 = (bn::fixed(tick) * bn::fixed(2.2) * wp.speed_scale).integer();
        const int t2 = (bn::fixed(tick) * bn::fixed(3.4) * wp.speed_scale).integer();
        const int yaw_p = sea_yaw * 2;

        for(int y = 0; y < 80; ++y) hdma_dx[y] = base_x;
        for(int y = 80; y < bn::display::height(); ++y)
        {
            int dy = y - 80;
            int p1 = ((dy * 9) / 2 - t1 + yaw_p) & 255;
            int p2 = ((dy * 15) / 2 + t2 - yaw_p) & 255;
            int s1 = fast_sin256(p1);
            int s2 = fast_sin256(p2);
            bn::fixed depth_amp = (bn::fixed(14 + dy * 3) / 48) * wp.amp_scale;
            hdma_dx[y] = base_x + (depth_amp * (s1 * 2 + s2)) / 768;
        }
    }

    // Direct 15-color Depth Absorption Palette Interpolation on sea_water_swells (indices 1..15)
    inline void update_swells_depth_palette(bn::bg_palette_ptr& ocean_pal,
                                            int nearest_shore_dist,
                                            SeaWeatherPreset preset,
                                            int sea_yaw)
    {
        if(ocean_pal.colors_count() < 16) return;

        int d_clamped = nearest_shore_dist;
        if(d_clamped < 170) d_clamped = 170;
        if(d_clamped > 420) d_clamped = 420;
        int depth_t = ((d_clamped - 170) * 256) / 250; // 0 = bright coastal turquoise, 256 = deep cobalt-navy
        if(preset == SeaWeatherPreset::Reef) depth_t = depth_t / 3;

        int s_yaw = fast_sin256(sea_yaw); // SE (+256 warm glint) -> SW (-256 cool cobalt)

        // Indices 1..15 are sorted dark trough (1) -> bright whitecap highlight (15)
        for(int i = 1; i <= 15; ++i)
        {
            int t = ((i - 1) * 256) / 14; // 0..256 luminance ramp
            // Coastal turquoise ramp: (2,14,17) -> (29,31,31)
            int sr = 2 + ((t * 27) >> 8);
            int sg = 14 + ((t * 17) >> 8);
            int sb = 17 + ((t * 14) >> 8);
            // Deep cobalt-navy ramp: (1,3,11) -> (24,29,31)
            int dr = 1 + ((t * 23) >> 8);
            int dg = 3 + ((t * 26) >> 8);
            int db = 11 + ((t * 20) >> 8);

            int r = sr + (((dr - sr) * depth_t) >> 8) + ((s_yaw * 2) >> 8);
            int g = sg + (((dg - sg) * depth_t) >> 8) + ((s_yaw * 2) >> 8);
            int b = sb + (((db - sb) * depth_t) >> 8) - ((s_yaw * 1) >> 8);

            if(preset == SeaWeatherPreset::Storm) { r -= 2; g -= 3; b -= 1; }
            else if(preset == SeaWeatherPreset::Boss) { r += 3; g -= 3; b -= 2; }

            if(r < 0) r = 0; if(r > 31) r = 31;
            if(g < 0) g = 0; if(g > 31) g = 31;
            if(b < 0) b = 0; if(b > 31) b = 31;
            ocean_pal.set_color(i, bn::color(r, g, b));
        }
    }

    // 1-char HUD indicator ("W") when SEA_WAVE_SPIKE is active
    inline void draw_spike_hud_badge(bn::sprite_text_generator& text_gen,
                                     bn::ivector<bn::sprite_ptr>& badge_sprites)
    {
        badge_sprites.clear();
        text_gen.set_right_alignment();
        text_gen.set_bg_priority(0);
        text_gen.set_z_order(HUD_Z);
        text_gen.generate(114, -68, "W", badge_sprites);
        text_gen.set_center_alignment();
    }

    // Apply physical wave heave & clamped roll/pitch to Going Merry (no later frame overwrite)
    inline void apply_merry_buoyancy(bn::sprite_ptr& boat,
                                     bn::fixed boat_sway,
                                     bn::fixed speed,
                                     bn::fixed bank_angle,
                                     const HullBuoyancy& buoy)
    {
        bn::fixed abs_spd = (speed < 0) ? -speed : speed;
        bn::fixed y_pos = bn::fixed(26) + clamp_local(buoy.heave_y, bn::fixed(-7), bn::fixed(5));
        boat.set_position(boat_sway, y_pos);

        bn::fixed roll_clamped = clamp_local(bank_angle * bn::fixed(0.55) + buoy.roll_deg, bn::fixed(-12), bn::fixed(12));
        bn::fixed rot_deg = (roll_clamped < 0) ? (bn::fixed(360) + roll_clamped) : roll_clamped;
        boat.set_rotation_angle(rot_deg);

        bn::fixed pitch_clamped = clamp_local(buoy.pitch_scale_y, bn::fixed(0.93), bn::fixed(1.07));
        boat.set_scale(bn::fixed(1.04) + (abs_spd / 55), bn::fixed(1.02) * pitch_clamped);
    }

    // Impact-responsive sea_bow_wake sprites (Bow L/R frames 0-1, Stern frames 2-3, Foam puffs frame 4)
    inline void update_bow_wake_sprites(bn::sprite_ptr& bow_l,
                                        bn::sprite_ptr& bow_r,
                                        bn::sprite_ptr& stern,
                                        bn::ivector<bn::sprite_ptr>& foam_puffs,
                                        bn::fixed boat_sway,
                                        bn::fixed turn_vel,
                                        bn::fixed speed,
                                        int tick,
                                        const HullBuoyancy& buoy)
    {
        bn::fixed abs_spd = (speed < 0) ? -speed : speed;
        bool moving = (abs_spd > bn::fixed(0.20));
        bool bursting = (buoy.impact_burst > 0);
        int anim_f = (tick / 6) & 1;

        // Slim directional bow spray flanking hull cutwater (no thick collar)
        bool show_bow = moving || bursting;
        bow_l.set_visible(show_bow);
        bow_r.set_visible(show_bow);
        if(show_bow)
        {
            bn::fixed base_sc = bursting
                ? bn::fixed(0.82)
                : clamp_local(bn::fixed(0.52) + abs_spd / 14, bn::fixed(0.48), bn::fixed(0.76));
            // Directional bias: outer bow cuts harder into turn
            bn::fixed sc_l = clamp_local(base_sc + (turn_vel > 0 ? bn::fixed(0.10) : bn::fixed(-0.06)), bn::fixed(0.42), bn::fixed(0.90));
            bn::fixed sc_r = clamp_local(base_sc + (turn_vel < 0 ? bn::fixed(0.10) : bn::fixed(-0.06)), bn::fixed(0.42), bn::fixed(0.90));
            bn::fixed by = bn::fixed(47) + buoy.heave_y * bn::fixed(0.60);
            bow_l.set_item(bn::sprite_items::sea_bow_wake, anim_f);
            bow_l.set_horizontal_flip(false);
            bow_l.set_position(boat_sway - 19 - turn_vel * bn::fixed(1.2), by);
            bow_l.set_scale(sc_l, sc_l * bn::fixed(0.85));

            bow_r.set_item(bn::sprite_items::sea_bow_wake, anim_f);
            bow_r.set_horizontal_flip(true);
            bow_r.set_position(boat_sway + 19 - turn_vel * bn::fixed(1.2), by);
            bow_r.set_scale(sc_r, sc_r * bn::fixed(0.85));
        }

        // Sleek trailing stern wake strictly aft of hull (frames 2 & 3)
        stern.set_visible(moving || bursting);
        if(moving || bursting)
        {
            bn::fixed st_sc = bursting ? bn::fixed(0.96) : (bn::fixed(0.72) + abs_spd / 16);
            stern.set_item(bn::sprite_items::sea_bow_wake, 2 + anim_f);
            stern.set_position(boat_sway - turn_vel * bn::fixed(2.5), bn::fixed(58) + buoy.heave_y * bn::fixed(0.4));
            stern.set_scale(clamp_local(st_sc, bn::fixed(0.65), bn::fixed(1.00)), bn::fixed(0.78));
        }

        // Trailing stern foam trail (strictly aft y=60..76; bursts to 3 puffs only on high-wave drops)
        int active_puffs = bursting ? foam_puffs.size() : (moving ? 2 : 0);
        for(int i = 0; i < foam_puffs.size(); ++i)
        {
            bool vis = (i < active_puffs);
            foam_puffs[i].set_visible(vis);
            if(!vis) continue;

            int p = (tick * (bursting ? 3 : 2) + i * 8) % 24;
            bn::fixed t = bn::fixed(p) / 24;
            bn::fixed side = (i == 0) ? bn::fixed(0) : ((i == 1) ? bn::fixed(-1) : bn::fixed(1));
            bn::fixed spread = side * (bn::fixed(4) + t * (bursting ? bn::fixed(12) : bn::fixed(7)));
            bn::fixed px = clamp_local(boat_sway - turn_vel * (bn::fixed(2.4) + t * 3) + spread, bn::fixed(-114), bn::fixed(114));
            bn::fixed py = bn::fixed(60) + t * bn::fixed(16);
            bn::fixed psc = clamp_local(
                (bursting ? bn::fixed(0.68) : bn::fixed(0.44)) + t * bn::fixed(0.32),
                bn::fixed(0.40), bn::fixed(0.92)
            );
            foam_puffs[i].set_item(bn::sprite_items::sea_bow_wake, 4);
            foam_puffs[i].set_position(px, py);
            foam_puffs[i].set_scale(psc, psc * bn::fixed(0.75));
        }
    }

    inline void apply_horizon_weather_tint(bn::bg_palette_ptr& sky_pal, SeaWeatherPreset preset)
    {
        if(preset == SeaWeatherPreset::Storm) sky_pal.set_fade(bn::color(6, 10, 18), bn::fixed(0.32));
        else if(preset == SeaWeatherPreset::Boss) sky_pal.set_fade(bn::color(16, 4, 12), bn::fixed(0.28));
        else sky_pal.set_fade_intensity(0);
    }

    // 4. Lock sun/compass horizon marker cleanly to sea_horizon parallax offset
    inline void update_horizon_compass_marker(bn::sprite_ptr& log_marker,
                                              int lp_sx,
                                              bn::fixed yaw_fx,
                                              bn::fixed shake_ox)
    {
        // Anchor directly onto the slow-scrolling horizon strip (sea_horizon scrolls at -yaw_fx * 0.35)
        bn::fixed parallax_trim = -((yaw_fx * bn::fixed(0.35)) - (yaw_fx * bn::fixed(0.35)).integer());
        bn::fixed mx = clamp_local(bn::fixed(lp_sx) + parallax_trim + shake_ox, bn::fixed(-106), bn::fixed(106));
        log_marker.set_position(mx, bn::fixed(-14));
    }

    // Clean reset on docking / leaving TPS Sea
    inline void reset_on_exit(bn::optional<bn::regular_bg_position_hbe_ptr>& ocean_hbe,
                              bn::regular_bg_ptr& ocean_bg,
                              bn::bg_palette_ptr& sky_pal,
                              bn::bg_palette_ptr& ocean_pal)
    {
        ocean_hbe.reset();
        ocean_bg.set_position(0, 0);
        sky_pal.set_fade_intensity(0);
        ocean_pal.set_fade_intensity(0);
        bn::blending::restore();
    }
} // namespace sea_tps

#endif // SEA_WAVE_SPIKE
#endif // SEA_TPS_H
