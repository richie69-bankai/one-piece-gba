#ifndef SEA_TPS_H
#define SEA_TPS_H

#ifndef SEA_WAVE_SPIKE
#define SEA_WAVE_SPIKE 1
#endif

#if SEA_WAVE_SPIKE

#ifndef MERRY_HAS_SYMMETRIC_PITCH_FRAMES
#define MERRY_HAS_SYMMETRIC_PITCH_FRAMES 1
#endif

#include "bn_affine_bg_mat_attributes.h"
#include "bn_affine_bg_mat_attributes_hbe_ptr.h"
#include "bn_affine_bg_ptr.h"
#include "bn_array.h"
#include "bn_bg_palette_ptr.h"
#include "bn_blending.h"
#include "bn_blending_fade_alpha.h"
#include "bn_blending_fade_alpha_hbe_ptr.h"
#include "bn_color.h"
#include "bn_display.h"
#include "bn_fixed.h"
#include "bn_optional.h"
#include "bn_regular_bg_position_hbe_ptr.h"
#include "bn_regular_bg_ptr.h"
#include "bn_rect_window.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_text_generator.h"
#include "bn_vector.h"
#include "bn_window.h"

#include "bn_affine_bg_items_sea_ocean_m7.h"
#include "bn_regular_bg_items_sea_horizon.h"
#include "bn_sprite_items_going_merry_pitch.h"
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
        int foam_score;             // 0..255 Jacobian + crest foam intensity
        int impact_burst;           // >0 during high-wave crest/drop splash burst
        bool rain_active;           // True in Storm/Boss weather
        bool high_swell_active;     // True only when a flagged high swell passes under hull
        int pitch_frame;            // 0=Level, 1=Climbing, 2=Diving (symmetric 3-frame hook)
        int horizon_y;              // Dynamic maritime horizon scanline [54..74], base 64
    };

    struct WeatherParams
    {
        bn::fixed amp_scale;
        bn::fixed steep_scale;
        bn::fixed speed_scale;
        int high_wave_pct;
        bool enable_rain;
        const char* label;
    };

    struct WaveCrestObj
    {
        bool active;
        bool is_high;        // false = Low Wave (+-2..3px), true = High Wave (+-5px swell climb/drop)
        bn::fixed z_prog;    // 0.0 (horizon) .. 1.08 (past stern)
        bn::fixed lane_x;    // Base lane offset
        bn::fixed z_speed;   // Advance rate per frame
        int roll_sign;       // -1 or +1 subtle roll bias as wave hits hull
    };

    constexpr int WAVE_COUNT = 3;
    constexpr int WAVE_CREST_POOL_SIZE = 4; // Capped 4-crest pool on 1 shared WAVE_CREST_Z
    constexpr int FOAM_PUFF_POOL_SIZE = 3;
    constexpr int BASE_HORIZON_Y = 64;      // Flattened maritime horizon (~18.6 deg look-down)

    // Fixed shared OAM sprite sort-layer buckets (prevents bn_sorted_sprites 16-layer overflow)
    constexpr int WAVE_CREST_Z = 10;   // All sea_wave_crests share 1 bucket
    constexpr int WAKE_FOAM_Z  = -36;  // All sea_bow_wake (bow/stern/foam) + rain share 1 bucket
    constexpr int SHIP_Z       = -40;  // Going Merry + hull
    constexpr int WATERLINE_Z  = -42;  // Foreground hull waterline wave-lip (sits ship IN water)
    constexpr int HUD_Z        = -120; // HUD / "W" badge

    // Heavier wooden-ship handling constants (slower cruise + real hull weight & inertia)
    constexpr bn::fixed SHIP_TURN_ACCEL = bn::fixed(0.11);
    constexpr bn::fixed SHIP_TURN_MAX   = bn::fixed(1.25);
    constexpr bn::fixed SHIP_TURN_DAMP  = bn::fixed(0.92);
    constexpr bn::fixed SHIP_ACCEL      = bn::fixed(0.09);
    constexpr bn::fixed SHIP_BRAKE      = bn::fixed(0.09);
    constexpr bn::fixed SHIP_COAST_DAMP = bn::fixed(0.96);

    // 3 directional Gerstner-style wave components
    constexpr WaveComponent BASE_WAVES[WAVE_COUNT] = {
        {bn::fixed(0.85),  bn::fixed(0.52), bn::fixed(2.20), bn::fixed(96),  bn::fixed(0.45), bn::fixed(1.55), bn::fixed(0)},
        {bn::fixed(-0.55), bn::fixed(0.83), bn::fixed(1.50), bn::fixed(64),  bn::fixed(0.38), bn::fixed(2.10), bn::fixed(73)},
        {bn::fixed(0.25),  bn::fixed(-0.96),bn::fixed(0.85), bn::fixed(40),  bn::fixed(0.30), bn::fixed(2.70), bn::fixed(149)},
    };

    inline bn::fixed clamp_local(bn::fixed v, bn::fixed lo, bn::fixed hi)
    {
        return (v < lo) ? lo : ((v > hi) ? hi : v);
    }

    // Anchor island waterline cleanly on the dynamic maritime horizon (horizon_y - 80)
    struct IslandAnchor
    {
        bn::fixed sc;
        bn::fixed y_base;
        bn::fixed sy;
    };

    inline IslandAnchor compute_island_anchor(int depth, int horizon_y = BASE_HORIZON_Y)
    {
        bn::fixed t = clamp_local(bn::fixed(820 - depth) / 740, bn::fixed(0), bn::fixed(1));
        bn::fixed t2 = t * t;
        // Cap scale smoothly (0.28..0.88) and plant waterline flush on dynamic horizon -> approach
        bn::fixed sc = bn::fixed(0.28) + t2 * bn::fixed(0.60);
        bn::fixed y_base = bn::fixed(horizon_y - 80) + t2 * bn::fixed(14);
        bn::fixed sy = y_base - bn::fixed(26) * sc;
        return {sc, y_base, sy};
    }

    // Keep islands on bg_priority(1) so they sit ON TOP of ocean_bg (prio 1), while z_order 30/40
    // guarantees Going Merry (bg_priority 1, SHIP_Z = -40) ALWAYS draws in front of islands!
    inline void configure_layer_priorities(bn::sprite_ptr& boat,
                                           bn::ivector<bn::sprite_ptr>& vis_islands,
                                           bn::sprite_ptr& pano0_l, bn::sprite_ptr& pano0_r,
                                           bn::sprite_ptr& pano1_l, bn::sprite_ptr& pano1_r,
                                           bn::sprite_ptr& log_marker)
    {
        boat.set_bg_priority(1);
        boat.set_z_order(SHIP_Z);
        boat.set_blending_enabled(false);
        for(int i = 0; i < vis_islands.size(); ++i)
        {
            vis_islands[i].set_bg_priority(1);
            vis_islands[i].set_z_order(30 + i * 10);
        }
        pano0_l.set_bg_priority(1); pano0_l.set_z_order(30);
        pano0_r.set_bg_priority(1); pano0_r.set_z_order(30);
        pano1_l.set_bg_priority(1); pano1_l.set_z_order(40);
        pano1_r.set_bg_priority(1); pano1_r.set_z_order(40);
        // Hide floating yellow sun/pin dot cleanly in TPS Sea
        log_marker.set_visible(false);
        bn::blending::set_fade_color(bn::blending::fade_color_type::BLACK);
        bn::blending::set_fade_alpha(0);
    }

    // Clip opaque 256x256 affine ocean_bg cleanly below dynamic horizon (center-relative top = horizon_y - 80)
    inline void configure_ocean_window(bn::affine_bg_ptr& ocean_bg, int horizon_y = BASE_HORIZON_Y)
    {
        bn::rect_window win = bn::rect_window::internal();
        win.set_boundaries(horizon_y - 80, -120, 80, 120);
        win.set_show_all();
        win.set_show_sprites(true);

        bn::window out_win = bn::window::outside();
        out_win.set_show_all();
        out_win.set_show_sprites(true);

        ocean_bg.set_wrapping_enabled(true);
        ocean_bg.set_visible(true);
        ocean_bg.set_visible_in_window(true, win);
        ocean_bg.set_visible_in_window(false, out_win);
    }

    inline void update_ocean_window_horizon(int horizon_y)
    {
        bn::rect_window::internal().set_boundaries(horizon_y - 80, -120, 80, 120);
    }

    inline bn::fixed heavy_ship_max_speed(bool in_calm, bool has_merry, bool boosting)
    {
        if(in_calm) return boosting ? bn::fixed(1.35) : bn::fixed(0.55);
        if(has_merry) return boosting ? bn::fixed(3.40) : bn::fixed(1.90);
        return boosting ? bn::fixed(2.70) : bn::fixed(1.55);
    }

    inline WeatherParams get_weather_params(SeaWeatherPreset preset)
    {
        switch(preset)
        {
            case SeaWeatherPreset::Calm:
                return {bn::fixed(0.65), bn::fixed(0.55), bn::fixed(0.85), 30, false, "CALM"};
            case SeaWeatherPreset::Reef:
                return {bn::fixed(0.95), bn::fixed(1.10), bn::fixed(1.05), 40, false, "REEF"};
            case SeaWeatherPreset::Storm:
                return {bn::fixed(1.50), bn::fixed(1.40), bn::fixed(1.30), 65, true,  "STORM"};
            case SeaWeatherPreset::Boss:
                return {bn::fixed(1.35), bn::fixed(1.30), bn::fixed(1.20), 55, true,  "BOSS"};
        }
        return {bn::fixed(0.65), bn::fixed(0.55), bn::fixed(0.85), 30, false, "CALM"};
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

    // Evaluate 3 summed directional Gerstner wave terms (height, orbital dx/dz, Jacobian steepness)
    inline WaveSample sample_gerstner(int wx, int wz, int tick, SeaWeatherPreset preset)
    {
        const WeatherParams wp = get_weather_params(preset);
        WaveSample out = {0, 0, 0, 0};

        for(int i = 0; i < WAVE_COUNT; ++i)
        {
            const WaveComponent& wc = BASE_WAVES[i];
            bn::fixed proj = bn::fixed(wx) * wc.dir_x + bn::fixed(wz) * wc.dir_z;
            int k_phase = ((proj * 256) / wc.wavelength).integer();
            int t_phase = (bn::fixed(tick) * wc.speed * wp.speed_scale).integer();
            int ph = (k_phase + t_phase + wc.phase.integer()) & 255;

            int s = fast_sin256(ph);
            int c = fast_cos256(ph);

            bn::fixed amp = wc.amplitude * wp.amp_scale;
            bn::fixed steep = wc.steepness * wp.steep_scale;

            out.height += (amp * s) / 256;
            bn::fixed orb = (amp * steep * c) / 256;
            out.dx += orb * wc.dir_x;
            out.dz += orb * wc.dir_z;

            if(s > 0)
            {
                out.steep_sum += (steep * s) / 256;
            }
        }
        return out;
    }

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

    // Physical Wave Encounter + 3-Point Gerstner Hull Buoyancy System
    struct WaveEncounterSystem
    {
        WaveCrestObj crests[WAVE_CREST_POOL_SIZE] = {};
        unsigned int rng_state = 0x13579BDFu;
        int spawn_cooldown = 4;
        int burst_timer = 0;
        bn::fixed smooth_horizon_y = bn::fixed(BASE_HORIZON_Y);
        int last_pitch_frame = 0;

        int next_rand(int mod)
        {
            rng_state = rng_state * 1664525u + 1013904223u;
            return static_cast<int>((rng_state >> 16) % static_cast<unsigned int>(mod));
        }

        void reset()
        {
            for(int i = 0; i < WAVE_CREST_POOL_SIZE; ++i) crests[i].active = false;
            spawn_cooldown = 4;
            burst_timer = 0;
            smooth_horizon_y = bn::fixed(BASE_HORIZON_Y);
            last_pitch_frame = 0;
        }

        HullBuoyancy update(bn::ivector<bn::sprite_ptr>& crest_sprites,
                            int ship_x, int ship_z,
                            int fwd_x, int fwd_z,
                            int right_x, int right_z,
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

            // --- (A) 3-Point Gerstner Wave Math around Going Merry (bow, stern, port/starboard) ---
            int bow_x   = ship_x + ((fwd_x * 18) >> 8);
            int bow_z   = ship_z + ((fwd_z * 18) >> 8);
            int stern_x = ship_x - ((fwd_x * 18) >> 8);
            int stern_z = ship_z - ((fwd_z * 18) >> 8);
            int stbd_x  = ship_x + ((right_x * 12) >> 8);
            int stbd_z  = ship_z + ((right_z * 12) >> 8);
            int port_x  = ship_x - ((right_x * 12) >> 8);
            int port_z  = ship_z - ((right_z * 12) >> 8);

            WaveSample s_bow   = sample_gerstner(bow_x, bow_z, tick, preset);
            WaveSample s_stern = sample_gerstner(stern_x, stern_z, tick, preset);
            WaveSample s_stbd  = sample_gerstner(stbd_x, stbd_z, tick, preset);
            WaveSample s_port  = sample_gerstner(port_x, port_z, tick, preset);

            bn::fixed avg_h      = (s_bow.height + s_stern.height + s_stbd.height + s_port.height) / 4;
            bn::fixed wave_slope = s_bow.height - s_stern.height;
            bn::fixed roll_slope = s_stbd.height - s_port.height;

            bn::fixed heave     = clamp_local(-avg_h * bn::fixed(0.65), bn::fixed(-2), bn::fixed(2));
            bn::fixed pitch_sc  = clamp_local(bn::fixed(1.0) + wave_slope * bn::fixed(0.015), bn::fixed(0.96), bn::fixed(1.04));
            bn::fixed roll_deg  = clamp_local(roll_slope * bn::fixed(1.6), bn::fixed(-6), bn::fixed(6));
            bn::fixed slope_spd = clamp_local(bn::fixed(1.0) - wave_slope * bn::fixed(0.045), bn::fixed(0.86), bn::fixed(1.10));
            bn::fixed drag      = (avg_h < 0)
                ? clamp_local(bn::fixed(1.0) + avg_h * bn::fixed(0.022), bn::fixed(0.88), bn::fixed(1.0))
                : bn::fixed(1.0);
            bool high_swell_active = false;

            // Jacobian steepness foam trigger
            bn::fixed steep_avg = (s_bow.steep_sum + s_stern.steep_sum + s_stbd.steep_sum) / 3;
            int foam = (steep_avg * 145).integer();
            if(depth_band == SeaDepthBand::Shallows && nearest_shore_dist < 220)
            {
                foam += (220 - nearest_shore_dist) / 2;
            }

            // --- (B) Pooled Physical Wave Crests (spawn ahead & scroll downward on water plane) ---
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
                        int lane = high ? (next_rand(41) - 20) : (next_rand(132) - 66);
                        crests[i].active = true;
                        crests[i].is_high = high;
                        crests[i].z_prog = bn::fixed(0.08);
                        crests[i].lane_x = bn::fixed(lane);
                        crests[i].z_speed = (high ? bn::fixed(0.0085) : bn::fixed(0.0115)) * wp.speed_scale;
                        crests[i].roll_sign = (next_rand(2) == 0) ? -1 : 1;
                        spawn_cooldown = (preset == SeaWeatherPreset::Storm) ? (14 + next_rand(18)) : (20 + next_rand(28));
                        break;
                    }
                }
            }

            bn::fixed abs_spd = (speed < 0) ? -speed : speed;
            bn::fixed spd_advance = abs_spd * bn::fixed(0.0035);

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
                if(c.z_prog >= bn::fixed(1.06))
                {
                    c.active = false;
                    crest_sprites[i].set_visible(false);
                    continue;
                }

                // Clamped water-plane projection starting right below dynamic horizon -> +68 (shared WAVE_CREST_Z)
                bn::fixed z = c.z_prog;
                bn::fixed z2 = z * z;
                bn::fixed sx = c.lane_x * (bn::fixed(0.32) + z * bn::fixed(0.95));
                bn::fixed hor_top = clamp_local(smooth_horizon_y - bn::fixed(78), bn::fixed(-24), bn::fixed(-4));
                bn::fixed sy = clamp_local(hor_top + z2 * (bn::fixed(68) - hor_top), hor_top, bn::fixed(68));
                bn::fixed sc_x = clamp_local(bn::fixed(0.48) + z * (c.is_high ? bn::fixed(0.92) : bn::fixed(0.72)),
                                             bn::fixed(0.48), bn::fixed(1.35));
                bn::fixed horizon_ramp = clamp_local((z - bn::fixed(0.08)) / bn::fixed(0.18), bn::fixed(0.42), bn::fixed(1.0));
                bn::fixed sc_y = clamp_local(sc_x * horizon_ramp, bn::fixed(0.32), bn::fixed(1.25));

                int frame = c.is_high ? ((z > bn::fixed(0.72)) ? 3 : 2) : ((z > bn::fixed(0.55)) ? 1 : 0);
                crest_sprites[i].set_visible(true);
                crest_sprites[i].set_blending_enabled(false);
                crest_sprites[i].set_item(bn::sprite_items::sea_wave_crests, frame);
                crest_sprites[i].set_position(clamp_local(sx, bn::fixed(-116), bn::fixed(116)), sy);
                crest_sprites[i].set_scale(sc_x, sc_y);

                // Physical hull climb & drop when pooled crest rolls under Going Merry
                bn::fixed lat_err = sx - boat_sway;
                if(lat_err < 0) lat_err = -lat_err;
                bool hits_hull = (lat_err < (c.is_high ? bn::fixed(64) : bn::fixed(48)));

                if(hits_hull && z >= bn::fixed(0.46) && z <= bn::fixed(0.94))
                {
                    if(c.is_high)
                    {
                        high_swell_active = true;
                        if(z < bn::fixed(0.64))
                        {
                            // Climbing Wave front face: +6px lift, 25% speed drag (0.75x), vertical stretch ~1.06
                            bn::fixed u = (z - bn::fixed(0.46)) / bn::fixed(0.18);
                            heave -= bn::fixed(6.0) * u;
                            wave_slope += bn::fixed(2.2) * u;
                            slope_spd = bn::fixed(0.75);
                            pitch_sc = bn::fixed(1.0) + bn::fixed(0.06) * u;
                            roll_deg += bn::fixed(c.roll_sign * 4) * u;
                            drag = bn::fixed(0.90);
                            foam += 95;
                        }
                        else if(z < bn::fixed(0.74))
                        {
                            // Cresting Peak: maximum elevation (-6px), balanced peak, high stern spray
                            heave = bn::fixed(-6.0);
                            wave_slope = bn::fixed(0);
                            avg_h = bn::fixed(2.2);
                            slope_spd = bn::fixed(0.95);
                            pitch_sc = bn::fixed(1.04);
                            foam += 145;
                        }
                        else
                        {
                            // Diving/Dropping Down: drop to +4px, +15% gravity surge (1.15x), vertical squash ~0.92 + bow splash
                            bn::fixed u = (z - bn::fixed(0.74)) / bn::fixed(0.20);
                            heave += bn::fixed(-6.0) + bn::fixed(10.0) * u;
                            wave_slope -= bn::fixed(2.4) * u;
                            slope_spd = bn::fixed(1.15);
                            pitch_sc = bn::fixed(1.04) - bn::fixed(0.12) * u;
                            roll_deg -= bn::fixed(c.roll_sign * 4) * u;
                            foam += 165;
                            if(burst_timer < 14) burst_timer = 18;
                        }
                    }
                    else
                    {
                        // Low crest pass: smooth +-2px heave & tiny speed dip
                        if(z < bn::fixed(0.68))
                        {
                            bn::fixed u = (z - bn::fixed(0.46)) / bn::fixed(0.22);
                            heave -= bn::fixed(2.0) * u;
                            wave_slope += bn::fixed(0.9) * u;
                            if(slope_spd > bn::fixed(0.93)) slope_spd = bn::fixed(0.93);
                            pitch_sc = bn::fixed(1.0) + bn::fixed(0.025) * u;
                            roll_deg += bn::fixed(c.roll_sign * 2.5) * u;
                            foam += 40;
                        }
                        else
                        {
                            bn::fixed u = (z - bn::fixed(0.68)) / bn::fixed(0.26);
                            heave += bn::fixed(-2.0) + bn::fixed(4.0) * u;
                            wave_slope -= bn::fixed(0.9) * u;
                            if(slope_spd < bn::fixed(1.04)) slope_spd = bn::fixed(1.04);
                            pitch_sc = bn::fixed(1.025) - bn::fixed(0.05) * u;
                            foam += 55;
                        }
                    }
                }
            }

            // --- (C) Dynamic Horizon Pitch Coupling & 3-Frame Hysteresis (0=Level, 1=Climb, 2=Dive) ---
            constexpr bn::fixed ENTER_THRESH = bn::fixed(0.72);
            constexpr bn::fixed EXIT_THRESH  = bn::fixed(0.40);
            int pitch_frame = last_pitch_frame;
            if(pitch_frame == 1)
            {
                if(wave_slope < -ENTER_THRESH) pitch_frame = 2;
                else if(wave_slope < EXIT_THRESH) pitch_frame = 0;
            }
            else if(pitch_frame == 2)
            {
                if(wave_slope > ENTER_THRESH) pitch_frame = 1;
                else if(wave_slope > -EXIT_THRESH) pitch_frame = 0;
            }
            else
            {
                if(wave_slope > ENTER_THRESH) pitch_frame = 1;
                else if(wave_slope < -ENTER_THRESH) pitch_frame = 2;
            }
            last_pitch_frame = pitch_frame;

            if(pitch_frame == 1)
            {
                if(slope_spd > bn::fixed(0.80)) slope_spd = bn::fixed(0.80); // ~20% climb speed drag
                if(pitch_sc < bn::fixed(1.04)) pitch_sc = bn::fixed(1.04);
            }
            else if(pitch_frame == 2)
            {
                if(slope_spd < bn::fixed(1.15)) slope_spd = bn::fixed(1.15); // +15% gravity surge
                if(pitch_sc > bn::fixed(0.94)) pitch_sc = bn::fixed(0.94);
                if(burst_timer < 6) burst_timer = 10; // Bow splash burst
            }
            else if(avg_h > bn::fixed(1.10) || heave <= bn::fixed(-3.5))
            {
                foam += 75;
            }

            // Climbing (wave_slope > 0) pushes horizon_y DOWN (+8px, opens sky); diving (wave_slope < 0) lifts UP (-6px)
            bn::fixed target_hor = bn::fixed(BASE_HORIZON_Y) + clamp_local(wave_slope * bn::fixed(3.0), bn::fixed(-6), bn::fixed(8));
            smooth_horizon_y += (target_hor - smooth_horizon_y) / 6;
            int hor_y = clamp_local(smooth_horizon_y, bn::fixed(54), bn::fixed(74)).integer();

            if(preset == SeaWeatherPreset::Storm || preset == SeaWeatherPreset::Boss) foam += 45;
            if(foam > 255) foam = 255;

            // Clamp heave: +-3px normal, [-6, +4]px on flagged high swell (+6px climb / -4px drop)
            bn::fixed heave_min = high_swell_active ? bn::fixed(-6) : bn::fixed(-3);
            bn::fixed heave_max = high_swell_active ? bn::fixed(4)  : bn::fixed(3);
            return {
                clamp_local(heave, heave_min, heave_max),
                clamp_local(roll_deg, bn::fixed(-8), bn::fixed(8)),
                clamp_local(pitch_sc, bn::fixed(0.92), bn::fixed(1.06)),
                drag,
                slope_spd,
                foam,
                burst_timer,
                wp.enable_rain,
                high_swell_active,
                pitch_frame,
                hor_y
            };
        }
    };

    // True Mode 7 Affine Perspective (BG2 bn::affine_bg_ptr):
    //   Zero hdma_dx sine curtain-wobble!
    //   scale = cam_h / dy (PA large near horizon, small near HUD), z_depth = (cam_h * focal_d) / dy.
    //   cam_x/cam_z driven strictly by ship position (ship_speed == 0 -> 0 forward cam_z scroll).
    inline void update_mode7_ocean_hbe(bn::array<bn::affine_bg_mat_attributes, bn::display::height()>& m7_attrs,
                                       bn::fixed cam_x,
                                       bn::fixed cam_z,
                                       int sea_yaw,
                                       int horizon_y)
    {
        int hy = horizon_y;
        if(hy < 54) hy = 54;
        if(hy > 74) hy = 74;

        bn::fixed yaw_deg = bn::fixed(((sea_yaw & 255) * 360)) / 256;
        if(yaw_deg >= bn::fixed(360)) yaw_deg -= bn::fixed(360);
        if(yaw_deg < bn::fixed(0)) yaw_deg += bn::fixed(360);

        bn::fixed sin_a = bn::fixed(fast_sin256(sea_yaw)) / 256;
        bn::fixed cos_a = bn::fixed(fast_cos256(sea_yaw)) / 256;
        constexpr int WRAP_MASK_256 = (256 << 12) - 1;

        bn::fixed flow_x = cam_x * bn::fixed(0.42);
        bn::fixed flow_z = cam_z * bn::fixed(0.42);

        for(int y = 0; y <= hy; ++y)
        {
            m7_attrs[y].set_rotation_angle(yaw_deg);
            m7_attrs[y].set_scale(bn::fixed(0.08));
            m7_attrs[y].set_position(bn::fixed(0), bn::fixed(0));
        }
        for(int y = hy + 1; y < bn::display::height(); ++y)
        {
            int dy = y - hy;
            // Smooth foreground scale (dy/28, max 2.20) so water glides cleanly past the stern
            bn::fixed inv_scale = clamp_local(bn::fixed(dy) / 28, bn::fixed(0.08), bn::fixed(2.20));
            bn::fixed z_depth   = bn::fixed(20 * 160) / dy;

            bn::fixed u_c = bn::fixed::from_data((flow_x + z_depth * sin_a).data() & WRAP_MASK_256);
            bn::fixed v_c = bn::fixed::from_data((flow_z - z_depth * cos_a).data() & WRAP_MASK_256);

            m7_attrs[y].set_rotation_angle(yaw_deg);
            m7_attrs[y].set_scale(inv_scale);
            bn::fixed pb = bn::fixed::from_data(m7_attrs[y].pb_register_value() << 4);
            bn::fixed pd = bn::fixed::from_data(m7_attrs[y].pd_register_value() << 4);
            m7_attrs[y].set_position(bn::fixed(128) - u_c - pb * 80,
                                     bn::fixed(128) - v_c - pd * 80);
        }
    }

    // Screen-anchored horizon depth fade (never scrolls downward with water tiles!)
    inline void update_horizon_fade_alphas(bn::array<bn::blending_fade_alpha, bn::display::height()>& fade_alphas,
                                           int horizon_y)
    {
        int hy = horizon_y;
        if(hy < 54) hy = 54;
        if(hy > 74) hy = 74;
        constexpr int FADE_BAND = 28;
        for(int y = 0; y < bn::display::height(); ++y)
        {
            if(y < hy || y >= hy + FADE_BAND)
            {
                fade_alphas[y].set_value(bn::fixed(0));
            }
            else
            {
                int dist = y - hy;
                // Smoothly fade from 0.34 at horizon down to 0.0 in foreground
                fade_alphas[y].set_value(bn::fixed(0.34) * bn::fixed(FADE_BAND - dist) / FADE_BAND);
            }
        }
    }

    // Rich 15-color Depth Absorption Palette Interpolation on sea_water_swells (130m..640m)
    // Quadratic highlight curve keeps wave troughs & mid-water saturated (zero washed-out cyan)
    inline void update_swells_depth_palette(bn::bg_palette_ptr& ocean_pal,
                                            int nearest_shore_dist,
                                            SeaWeatherPreset preset,
                                            int sea_yaw)
    {
        if(ocean_pal.colors_count() < 16) return;

        int d_clamped = nearest_shore_dist;
        if(d_clamped < 130) d_clamped = 130;
        if(d_clamped > 640) d_clamped = 640;
        int lin_t = ((d_clamped - 130) * 256) / 510; // 0 = coastal turquoise (130m), 256 = deep navy (640m+)
        int depth_t = (lin_t * lin_t * (768 - 2 * lin_t)) >> 16;

        int s_yaw = fast_sin256(sea_yaw);

        for(int i = 1; i <= 15; ++i)
        {
            int t  = ((i - 1) * 256) / 14;
            int t2 = (t * t) >> 8; // Quadratic curve: deep rich troughs/mid-swells, crisp whitecap peaks

            // Coastal turquoise (rich teal-blue troughs -> bright seafoam crests)
            int sr = 1 + ((t2 * 24) >> 8);
            int sg = 8 + ((t * 14 + t2 * 8) >> 8);
            int sb = 14 + ((t * 12 + t2 * 5) >> 8);

            // Deep offshore navy (deep cobalt troughs -> crisp crest highlights)
            int dr = 0 + ((t2 * 21) >> 8);
            int dg = 2 + ((t * 9 + t2 * 15) >> 8);
            int db = 9 + ((t * 13 + t2 * 8) >> 8);

            int r = sr + (((dr - sr) * depth_t) >> 8) + ((s_yaw * 1) >> 8);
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

    // Restore Left/Right 3/4 turning Frame 3 with symmetric inward bank (+-5..7 deg),
    // and smoothly return to Option 2 symmetric pitch frames (0=Level, 1=Climb, 2=Dive) when centered
    inline void apply_merry_buoyancy(bn::sprite_ptr& boat,
                                     bn::fixed boat_sway,
                                     bn::fixed speed,
                                     bn::fixed turn_vel,
                                     bn::fixed bank_angle,
                                     const HullBuoyancy& buoy)
    {
        constexpr bn::fixed TURN_FRAME_THRESH = bn::fixed(0.35);
        bn::fixed turn_bank = bn::fixed(0);
        if(turn_vel < -TURN_FRAME_THRESH)
        {
            // Turning Left: 3/4 turn frame mirrored left + symmetric inward bank (-5..-7 deg)
            boat.set_item(bn::sprite_items::going_merry_pitch, 3);
            boat.set_horizontal_flip(true);
            turn_bank = clamp_local(turn_vel * bn::fixed(5.5), bn::fixed(-7), bn::fixed(-5));
        }
        else if(turn_vel > TURN_FRAME_THRESH)
        {
            // Turning Right: 3/4 turn frame facing right + symmetric inward bank (+5..+7 deg)
            boat.set_item(bn::sprite_items::going_merry_pitch, 3);
            boat.set_horizontal_flip(false);
            turn_bank = clamp_local(turn_vel * bn::fixed(5.5), bn::fixed(5), bn::fixed(7));
        }
        else
        {
#if MERRY_HAS_SYMMETRIC_PITCH_FRAMES
            int pf = buoy.pitch_frame;
            if(pf < 0 || pf > 2) pf = 0;
            boat.set_item(bn::sprite_items::going_merry_pitch, pf);
#else
            boat.set_item(bn::sprite_items::going_merry_pitch, 0);
#endif
            boat.set_horizontal_flip(false);
            turn_bank = bank_angle * bn::fixed(0.45);
        }

        bn::fixed abs_spd = (speed < 0) ? -speed : speed;
        bn::fixed lo = buoy.high_swell_active ? bn::fixed(-6) : bn::fixed(-3);
        bn::fixed hi = buoy.high_swell_active ? bn::fixed(4)  : bn::fixed(3);
        bn::fixed y_pos = bn::fixed(28) + clamp_local(buoy.heave_y, lo, hi);
        boat.set_position(boat_sway, y_pos);

        bn::fixed roll_clamped = clamp_local(turn_bank + buoy.roll_deg * bn::fixed(0.5), bn::fixed(-8), bn::fixed(8));
        bn::fixed rot_deg = (roll_clamped < 0) ? (bn::fixed(360) + roll_clamped) : roll_clamped;
        boat.set_rotation_angle(rot_deg);

        bn::fixed pitch_clamped = clamp_local(buoy.pitch_scale_y, bn::fixed(0.92), bn::fixed(1.06));
        bn::fixed x_sc = clamp_local(bn::fixed(1.00) + (abs_spd / 75), bn::fixed(1.00), bn::fixed(1.04));
        boat.set_scale(x_sc, pitch_clamped);
    }

    // Foreground waterline wave-lip (WATERLINE_Z = -42): rises over lower stern on climbs/dives, recedes at crests
    inline void update_waterline_lip(bn::sprite_ptr& lip,
                                     bn::fixed boat_sway,
                                     int tick,
                                     const HullBuoyancy& buoy)
    {
        lip.set_visible(true);
        lip.set_item(bn::sprite_items::sea_bow_wake, 4);
        // Rises slightly up over stern during dives/climbs (pitch_frame != 0), recedes slightly at crest
        bn::fixed submerge_dy = (buoy.pitch_frame == 2) ? bn::fixed(-3) : ((buoy.pitch_frame == 1) ? bn::fixed(-1) : bn::fixed(1));
        bn::fixed ly = bn::fixed(49) + buoy.heave_y * bn::fixed(0.75) + submerge_dy;
        bn::fixed lx = boat_sway + bn::fixed(((tick / 8) & 1) ? 1 : -1);
        lip.set_position(lx, ly);
        lip.set_scale(bn::fixed(1.35), bn::fixed(0.55));
    }

    // Slim directional bow spray (frames 0-1) + tapered stern wake (frames 2-3) + aft foam trail (frame 4)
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
        bool bursting = (buoy.impact_burst > 0) || (buoy.foam_score >= 150);
        int anim_f = (tick / 6) & 1;

        bool show_bow = moving || bursting;
        bow_l.set_visible(show_bow);
        bow_r.set_visible(show_bow);
        if(show_bow)
        {
            bn::fixed base_sc = bursting
                ? bn::fixed(0.78)
                : clamp_local(bn::fixed(0.48) + abs_spd / 16, bn::fixed(0.45), bn::fixed(0.70));
            bn::fixed sc_l = clamp_local(base_sc + (turn_vel > 0 ? bn::fixed(0.10) : bn::fixed(-0.06)), bn::fixed(0.40), bn::fixed(0.86));
            bn::fixed sc_r = clamp_local(base_sc + (turn_vel < 0 ? bn::fixed(0.10) : bn::fixed(-0.06)), bn::fixed(0.40), bn::fixed(0.86));
            bn::fixed by = bn::fixed(48) + buoy.heave_y * bn::fixed(0.60);
            bow_l.set_item(bn::sprite_items::sea_bow_wake, anim_f);
            bow_l.set_horizontal_flip(false);
            bow_l.set_position(boat_sway - 20 - turn_vel * bn::fixed(1.2), by);
            bow_l.set_scale(sc_l, sc_l * bn::fixed(0.80));

            bow_r.set_item(bn::sprite_items::sea_bow_wake, anim_f);
            bow_r.set_horizontal_flip(true);
            bow_r.set_position(boat_sway + 20 - turn_vel * bn::fixed(1.2), by);
            bow_r.set_scale(sc_r, sc_r * bn::fixed(0.80));
        }

        stern.set_visible(moving || bursting);
        if(moving || bursting)
        {
            bn::fixed st_sc = bursting ? bn::fixed(0.76) : (bn::fixed(0.56) + abs_spd / 22);
            stern.set_item(bn::sprite_items::sea_bow_wake, 2 + anim_f);
            stern.set_position(boat_sway - turn_vel * bn::fixed(2.2), bn::fixed(54) + buoy.heave_y * bn::fixed(0.35));
            stern.set_scale(clamp_local(st_sc, bn::fixed(0.52), bn::fixed(0.80)), bn::fixed(0.60));
        }

        // Lateral V-wake ripples fanning out to port/starboard flanks (no center-bottom waterfall!)
        int active_puffs = bursting ? foam_puffs.size() : (moving ? 2 : 0);
        for(int i = 0; i < foam_puffs.size(); ++i)
        {
            bool vis = (i < active_puffs);
            foam_puffs[i].set_visible(vis);
            if(!vis) continue;

            int p = (tick * (bursting ? 2 : 1) + i * 10) % 28;
            bn::fixed t = bn::fixed(p) / 28;
            bn::fixed side = (i == 0) ? bn::fixed(-1) : ((i == 1) ? bn::fixed(1) : ((tick & 16) ? bn::fixed(-1) : bn::fixed(1)));
            bn::fixed spread = side * (bn::fixed(13) + t * (bursting ? bn::fixed(16) : bn::fixed(11)));
            bn::fixed px = clamp_local(boat_sway - turn_vel * (bn::fixed(2.2) + t * 2) + spread, bn::fixed(-114), bn::fixed(114));
            bn::fixed py = bn::fixed(51) + t * bn::fixed(10);
            bn::fixed psc = clamp_local(
                (bursting ? bn::fixed(0.55) : bn::fixed(0.40)) + t * bn::fixed(0.18),
                bn::fixed(0.36), bn::fixed(0.72)
            );
            foam_puffs[i].set_item(bn::sprite_items::sea_bow_wake, 4);
            foam_puffs[i].set_position(px, py);
            foam_puffs[i].set_scale(psc, psc * bn::fixed(0.55));
        }
    }

    inline void apply_horizon_weather_tint(bn::bg_palette_ptr& sky_pal, SeaWeatherPreset preset)
    {
        if(preset == SeaWeatherPreset::Storm) sky_pal.set_fade(bn::color(6, 10, 18), bn::fixed(0.32));
        else if(preset == SeaWeatherPreset::Boss) sky_pal.set_fade(bn::color(16, 4, 12), bn::fixed(0.28));
        else sky_pal.set_fade_intensity(0);
    }

    // Clean reset on docking / leaving TPS Sea
    inline void reset_on_exit(bn::optional<bn::affine_bg_mat_attributes_hbe_ptr>& ocean_m7_hbe,
                              bn::optional<bn::blending_fade_alpha_hbe_ptr>& ocean_fade_hbe,
                              bn::optional<bn::affine_bg_ptr>& ocean_m7_bg,
                              bn::bg_palette_ptr& sky_pal,
                              bn::optional<bn::bg_palette_ptr>& ocean_pal,
                              WaveEncounterSystem& wave_sys)
    {
        ocean_m7_hbe.reset();
        ocean_fade_hbe.reset();
        if(ocean_m7_bg)
        {
            ocean_m7_bg->set_position(0, 0);
            bn::window out_win = bn::window::outside();
            ocean_m7_bg->set_visible_in_window(true, out_win);
            out_win.restore();
        }
        bn::rect_window::internal().restore();
        sky_pal.set_fade_intensity(0);
        if(ocean_pal) ocean_pal->set_fade_intensity(0);
        wave_sys.reset();
        bn::blending::restore();
    }
} // namespace sea_tps

#endif // SEA_WAVE_SPIKE
#endif // SEA_TPS_H
