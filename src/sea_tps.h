#ifndef SEA_TPS_H
#define SEA_TPS_H

#ifndef SEA_WAVE_SPIKE
#define SEA_WAVE_SPIKE 1
#endif

#if SEA_WAVE_SPIKE

#include "bn_array.h"
#include "bn_bg_palette_ptr.h"
#include "bn_color.h"
#include "bn_display.h"
#include "bn_fixed.h"
#include "bn_regular_bg_position_hbe_ptr.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_ptr.h"
#include "bn_sprite_text_generator.h"
#include "bn_vector.h"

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
        bn::fixed dir_x;      // Normalized wave direction X
        bn::fixed dir_z;      // Normalized wave direction Z
        bn::fixed amplitude;  // Vertical displacement amplitude (px)
        bn::fixed wavelength; // Spatial wavelength (world units)
        bn::fixed steepness;  // Horizontal orbital / Jacobian steepness [0..1]
        bn::fixed speed;      // Phase velocity (phase units per tick)
        bn::fixed phase;      // Initial phase offset (0..255)
    };

    struct WaveSample
    {
        bn::fixed height;     // Vertical displacement
        bn::fixed dx;         // Horizontal orbital offset X
        bn::fixed dz;         // Horizontal orbital offset Z
        bn::fixed steep_sum;  // Jacobian convergence / steepness proxy
    };

    struct HullBuoyancy
    {
        bn::fixed heave_y;         // Vertical hull heave (px)
        bn::fixed roll_deg;        // Subtle roll angle (degrees)
        bn::fixed pitch_scale_y;   // Subtle pitch squash/stretch multiplier
        bn::fixed submersion_drag; // Hydrodynamic drag in troughs (0.88..1.00)
        bn::fixed slope_speed_mult;// Wave-climb slow (0.78) <-> trough-drop surge (1.18)
        int foam_score;            // 0..255 Jacobian + drop-surge foam intensity
        bool rain_active;          // True in Storm/Boss weather
    };

    struct WeatherParams
    {
        bn::fixed amp_scale;
        bn::fixed steep_scale;
        bn::fixed speed_scale;
        bool enable_rain;
        const char* label;
    };

    // Heavier wooden-ship handling constants (replaces fast skating in TPS Sea mode)
    constexpr bn::fixed SHIP_TURN_ACCEL   = bn::fixed(0.13);
    constexpr bn::fixed SHIP_TURN_MAX     = bn::fixed(1.35);
    constexpr bn::fixed SHIP_TURN_DAMP    = bn::fixed(0.91);
    constexpr bn::fixed SHIP_ACCEL        = bn::fixed(0.11);
    constexpr bn::fixed SHIP_BRAKE        = bn::fixed(0.10);
    constexpr bn::fixed SHIP_COAST_DAMP   = bn::fixed(0.955);

    // 3 lightweight Gerstner-style wave components (summed in integer-phase LUT)
    constexpr int WAVE_COUNT = 3;
    constexpr int STERN_WAKE_POOL_SIZE = 3;
    constexpr WaveComponent BASE_WAVES[WAVE_COUNT] = {
        {bn::fixed(0.85),  bn::fixed(0.52), bn::fixed(2.60), bn::fixed(96),  bn::fixed(0.45), bn::fixed(1.50), bn::fixed(0)},
        {bn::fixed(-0.55), bn::fixed(0.83), bn::fixed(1.75), bn::fixed(64),  bn::fixed(0.38), bn::fixed(2.05), bn::fixed(73)},
        {bn::fixed(0.25),  bn::fixed(-0.96),bn::fixed(1.00), bn::fixed(40),  bn::fixed(0.30), bn::fixed(2.65), bn::fixed(149)},
    };

    inline bn::fixed clamp_local(bn::fixed v, bn::fixed lo, bn::fixed hi)
    {
        return (v < lo) ? lo : ((v > hi) ? hi : v);
    }

    inline bn::fixed heavy_ship_max_speed(bool in_calm, bool has_merry, bool boosting)
    {
        if(in_calm) return boosting ? bn::fixed(1.55) : bn::fixed(0.65);
        if(has_merry) return boosting ? bn::fixed(4.10) : bn::fixed(2.35);
        return boosting ? bn::fixed(3.20) : bn::fixed(1.85);
    }

    inline WeatherParams get_weather_params(SeaWeatherPreset preset)
    {
        switch(preset)
        {
            case SeaWeatherPreset::Calm:
                return {bn::fixed(0.60), bn::fixed(0.55), bn::fixed(0.80), false, "CALM"};
            case SeaWeatherPreset::Reef:
                return {bn::fixed(0.95), bn::fixed(1.15), bn::fixed(1.10), false, "REEF"};
            case SeaWeatherPreset::Storm:
                return {bn::fixed(1.60), bn::fixed(1.45), bn::fixed(1.38), true,  "STORM"};
            case SeaWeatherPreset::Boss:
                return {bn::fixed(1.40), bn::fixed(1.35), bn::fixed(1.25), true,  "BOSS"};
        }
        return {bn::fixed(0.60), bn::fixed(0.55), bn::fixed(0.80), false, "CALM"};
    }

    // Fast quarter-wave 256-step sine table in [-256..+256] (zero floating-point)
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

    inline int fast_cos256(int a)
    {
        return fast_sin256(a + 64);
    }

    inline WaveSample sample_gerstner(int wx, int wz, int tick, SeaWeatherPreset preset)
    {
        const WeatherParams wp = get_weather_params(preset);
        WaveSample out = {0, 0, 0, 0};

        for(int i = 0; i < WAVE_COUNT; ++i)
        {
            const WaveComponent& wc = BASE_WAVES[i];
            bn::fixed proj = (bn::fixed(wx) * wc.dir_x + bn::fixed(wz) * wc.dir_z);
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

    // 3-point hull buoyancy (bow, stern, starboard beam) + wave climb/drop speed coupling
    inline HullBuoyancy sample_hull_buoyancy(int ship_x, int ship_z,
                                             int fwd_x, int fwd_z,
                                             int right_x, int right_z,
                                             int tick, SeaWeatherPreset preset,
                                             SeaDepthBand depth_band,
                                             int nearest_shore_dist)
    {
        const WeatherParams wp = get_weather_params(preset);

        int bow_x   = ship_x + ((fwd_x * 18) >> 8);
        int bow_z   = ship_z + ((fwd_z * 18) >> 8);
        int stern_x = ship_x - ((fwd_x * 18) >> 8);
        int stern_z = ship_z - ((fwd_z * 18) >> 8);
        int beam_x  = ship_x + ((right_x * 12) >> 8);
        int beam_z  = ship_z + ((right_z * 12) >> 8);

        WaveSample s_bow   = sample_gerstner(bow_x, bow_z, tick, preset);
        WaveSample s_stern = sample_gerstner(stern_x, stern_z, tick, preset);
        WaveSample s_beam  = sample_gerstner(beam_x, beam_z, tick, preset);

        // Average height -> vertical heave (lifted on crests, dipped in troughs)
        bn::fixed avg_h = (s_bow.height + s_stern.height + s_beam.height) / 3;
        bn::fixed heave = clamp_local(-avg_h * bn::fixed(1.15), bn::fixed(-6), bn::fixed(6));

        // Wave slope (bow - stern): >0 climbing wave face, <0 dropping down back into trough
        bn::fixed wave_slope = s_bow.height - s_stern.height;
        bn::fixed pitch_sc = clamp_local(bn::fixed(1.0) + wave_slope * bn::fixed(0.022), bn::fixed(0.93), bn::fixed(1.07));

        // Climb slows forward speed (down to 0.78x); drop gives gravity-assisted surge (up to 1.18x)
        bn::fixed slope_spd = clamp_local(bn::fixed(1.0) - wave_slope * bn::fixed(0.065), bn::fixed(0.78), bn::fixed(1.18));

        // Subtle roll tilt (clamped to +-9 deg so 4bpp pixel art stays crisp)
        bn::fixed roll_diff = s_beam.height - avg_h;
        bn::fixed roll_deg = clamp_local(roll_diff * bn::fixed(2.6), bn::fixed(-9), bn::fixed(9));

        // Hydrodynamic submersion drag in deep troughs
        bn::fixed drag = bn::fixed(1.0);
        if(avg_h < 0)
        {
            drag = clamp_local(bn::fixed(1.0) + avg_h * bn::fixed(0.022), bn::fixed(0.88), bn::fixed(1.0));
        }

        // Jacobian steepness + drop-surge foam burst
        bn::fixed steep_avg = (s_bow.steep_sum + s_stern.steep_sum + s_beam.steep_sum) / 3;
        int foam = (steep_avg * 145).integer();
        if(wave_slope < bn::fixed(-0.6))
        {
            foam += (-wave_slope * 28).integer(); // Trough drop splash/foam burst!
        }
        if(depth_band == SeaDepthBand::Shallows && nearest_shore_dist < 220)
        {
            foam += (220 - nearest_shore_dist) / 2;
        }
        if(preset == SeaWeatherPreset::Storm || preset == SeaWeatherPreset::Boss)
        {
            foam += 48;
        }
        if(foam < 0) foam = 0;
        if(foam > 255) foam = 255;

        return {heave, roll_deg, pitch_sc, drag, slope_spd, foam, wp.enable_rain};
    }

    // 1. Hardware GBA HDMA Scanline Wave Displacement on ocean_bg (zero extra BG layers!)
    inline void update_hdma_ocean_waves(bn::array<bn::fixed, bn::display::height()>& hdma_dx,
                                        bn::fixed base_x,
                                        int tick,
                                        int sea_yaw,
                                        SeaWeatherPreset preset)
    {
        const WeatherParams wp = get_weather_params(preset);
        const int t1 = (bn::fixed(tick) * bn::fixed(2.4) * wp.speed_scale).integer();
        const int t2 = (bn::fixed(tick) * bn::fixed(3.7) * wp.speed_scale).integer();
        const int yaw_p = sea_yaw * 2;

        // Sky / above horizon (y < 80): flat base_x (zero sky distortion)
        for(int y = 0; y < 80; ++y)
        {
            hdma_dx[y] = base_x;
        }
        // Horizon (y=80) -> Foreground (y=159): perspective-scaled rolling Gerstner scanline ridges
        for(int y = 80; y < bn::display::height(); ++y)
        {
            int dy = y - 80; // 0..79
            // Perspective wave frequency compresses near horizon, expands in foreground
            int p1 = ((dy * 9) / 2 - t1 + yaw_p) & 255;
            int p2 = ((dy * 15) / 2 + t2 - yaw_p) & 255;
            int s1 = fast_sin256(p1);
            int s2 = fast_sin256(p2);
            // Amplitude grows smoothly from 0.8px at horizon to ~6.5px in foreground
            bn::fixed depth_amp = (bn::fixed(16 + dy * 3) / 48) * wp.amp_scale;
            bn::fixed wave_x = (depth_amp * (s1 * 2 + s2)) / 768;
            hdma_dx[y] = base_x + wave_x;
        }
    }

    // 2. Direct Shallow-to-Deep Ocean Palette Interpolation (palette indices 17..22) + SE->SW glint
    inline void update_shallow_to_deep_palette(bn::bg_palette_ptr& pal,
                                               int wave_phase,
                                               int nearest_shore_dist,
                                               SeaWeatherPreset preset,
                                               int sea_yaw)
    {
        if(pal.colors_count() < 23) return;

        // Smooth depth_t in [0..256]: 0 = coastal shallows (<=170m), 256 = open deep sea (>=420m)
        int d_clamped = nearest_shore_dist;
        if(d_clamped < 170) d_clamped = 170;
        if(d_clamped > 420) d_clamped = 420;
        int depth_t = ((d_clamped - 170) * 256) / 250;
        if(preset == SeaWeatherPreset::Reef) depth_t = depth_t / 3;

        // 6-slot ocean gradient (index 0 = deep trough .. index 5 = bright crest/foam)
        static constexpr short SHALLOW_RGB[6][3] = {
            { 2, 16, 19}, { 4, 21, 23}, { 7, 25, 25}, {12, 28, 27}, {20, 30, 29}, {31, 31, 31}
        };
        static constexpr short DEEP_RGB[6][3] = {
            { 1,  4, 13}, { 2,  7, 17}, { 3, 11, 21}, { 5, 15, 25}, {12, 22, 29}, {28, 30, 31}
        };

        int p = wave_phase % 6;
        if(p < 0) p += 6;
        int s_yaw = fast_sin256(sea_yaw); // +256 (E/SE warm glint) -> -256 (W/SW cooler cobalt)

        for(int i = 0; i < 6; ++i)
        {
            // Rolling ridge brightness boost traveling from horizon (5) -> foreground (0)
            int ridge_boost = ((5 - p) == i) ? 4 : (((4 - p + 6) % 6 == i) ? 2 : 0);
            int r = SHALLOW_RGB[i][0] + (((DEEP_RGB[i][0] - SHALLOW_RGB[i][0]) * depth_t) >> 8);
            int g = SHALLOW_RGB[i][1] + (((DEEP_RGB[i][1] - SHALLOW_RGB[i][1]) * depth_t) >> 8);
            int b = SHALLOW_RGB[i][2] + (((DEEP_RGB[i][2] - SHALLOW_RGB[i][2]) * depth_t) >> 8);

            // Subtle SE->SW directional light + rolling swell highlight
            r += ridge_boost + ((s_yaw * 2) >> 8);
            g += ridge_boost + ((s_yaw * 2) >> 8);
            b += ridge_boost - ((s_yaw * 1) >> 8);

            if(preset == SeaWeatherPreset::Storm) { r -= 2; g -= 3; b -= 1; }
            else if(preset == SeaWeatherPreset::Boss) { r += 3; g -= 4; b -= 2; }

            if(r < 0) r = 0; if(r > 31) r = 31;
            if(g < 0) g = 0; if(g > 31) g = 31;
            if(b < 0) b = 0; if(b > 31) b = 31;
            pal.set_color(17 + i, bn::color(r, g, b));
        }
    }

    // 3. Temporary 1-char HUD indicator ("W") when SEA_WAVE_SPIKE is active
    inline void draw_spike_hud_badge(bn::sprite_text_generator& text_gen,
                                     bn::ivector<bn::sprite_ptr>& badge_sprites)
    {
        badge_sprites.clear();
        text_gen.set_right_alignment();
        text_gen.set_bg_priority(0);
        text_gen.set_z_order(-3000);
        text_gen.generate(114, -68, "W", badge_sprites);
        text_gen.set_center_alignment();
    }

    // 4. Apply Gerstner heave to Going Merry's Y offset & clamp roll/pitch to crisp small angle
    inline void apply_merry_buoyancy(bn::sprite_ptr& boat,
                                     bn::fixed boat_sway,
                                     bn::fixed speed,
                                     bn::fixed bank_angle,
                                     const HullBuoyancy& buoy)
    {
        bn::fixed abs_spd = (speed < 0) ? -speed : speed;
        bn::fixed y_pos = bn::fixed(26) + clamp_local(buoy.heave_y, bn::fixed(-6), bn::fixed(6));
        boat.set_position(boat_sway, y_pos);

        bn::fixed roll_clamped = clamp_local(bank_angle * bn::fixed(0.55) + buoy.roll_deg, bn::fixed(-12), bn::fixed(12));
        bn::fixed rot_deg = (roll_clamped < 0) ? (bn::fixed(360) + roll_clamped) : roll_clamped;
        boat.set_rotation_angle(rot_deg);

        bn::fixed pitch_clamped = clamp_local(buoy.pitch_scale_y, bn::fixed(0.93), bn::fixed(1.07));
        boat.set_scale(bn::fixed(1.04) + (abs_spd / 55), bn::fixed(1.02) * pitch_clamped);
    }

    // 5. Spawn/recycle 3 wake/crest OAM sprites behind the stern based on wave steepness & speed
    inline void update_stern_wake_pool(bn::ivector<bn::sprite_ptr>& stern_pool,
                                       bn::fixed boat_sway,
                                       bn::fixed turn_vel,
                                       bn::fixed speed,
                                       int tick,
                                       const HullBuoyancy& buoy)
    {
        bn::fixed abs_spd = (speed < 0) ? -speed : speed;
        bool active = (abs_spd > bn::fixed(0.15)) || (buoy.foam_score >= 65);
        int cycle_spd = (abs_spd > bn::fixed(2.2)) ? 3 : ((abs_spd > bn::fixed(0.7)) ? 2 : 1);

        for(int i = 0; i < stern_pool.size(); ++i)
        {
            stern_pool[i].set_visible(active);
            if(!active) continue;

            int p = (tick * cycle_spd + i * 8) % 24;
            bn::fixed t = bn::fixed(p) / 24;
            bn::fixed side = (i == 0) ? bn::fixed(0) : ((i == 1) ? bn::fixed(-1) : bn::fixed(1));
            bn::fixed spread = side * (bn::fixed(5) + t * bn::fixed(12));
            bn::fixed wx = clamp_local(boat_sway - turn_vel * (bn::fixed(2.0) + t * 3) + spread, bn::fixed(-114), bn::fixed(114));
            bn::fixed wy = bn::fixed(52) + buoy.heave_y * bn::fixed(0.45) + t * bn::fixed(20);
            bn::fixed sc = clamp_local(
                bn::fixed(0.55) + t * bn::fixed(0.45) + bn::fixed(buoy.foam_score) / 480,
                bn::fixed(0.50), bn::fixed(1.25)
            );
            stern_pool[i].set_position(wx, wy);
            stern_pool[i].set_scale(sc, bn::fixed(0.65) + t * bn::fixed(0.30));
        }
    }

    // Staggered distant crest/debris offset (updated every 2 frames per lane for 60 FPS budget)
    inline bn::fixed staggered_crest_orbital_x(int lane_idx, int ship_x, int ship_z, int tick,
                                               SeaWeatherPreset preset, bn::fixed& cached_ox)
    {
        if(((tick & 1) == (lane_idx & 1)))
        {
            WaveSample ws = sample_gerstner(ship_x + lane_idx * 24, ship_z - lane_idx * 18, tick, preset);
            cached_ox = ws.dx * bn::fixed(2.0);
        }
        return cached_ox;
    }

    // Horizon vertical swell offset
    inline int ocean_band_y_offset(SeaDepthBand band, int sea_yaw, const HullBuoyancy& buoy)
    {
        int depth_shift = (band == SeaDepthBand::Shallows) ? -2 : ((band == SeaDepthBand::DeepSea) ? 2 : 0);
        int yaw_shift = (fast_sin256(sea_yaw) * 2) >> 8;
        return depth_shift + yaw_shift + (buoy.heave_y / 3).integer();
    }

    // Subtle atmospheric sky/horizon tint (complements direct ocean palette 17..22 interpolation)
    inline void apply_depth_weather_tint(bn::bg_palette_ptr& sky_pal,
                                         SeaDepthBand band,
                                         SeaWeatherPreset preset,
                                         int sea_yaw)
    {
        if(preset == SeaWeatherPreset::Storm)
        {
            sky_pal.set_fade(bn::color(6, 10, 18), bn::fixed(0.30));
            return;
        }
        if(preset == SeaWeatherPreset::Boss)
        {
            sky_pal.set_fade(bn::color(16, 4, 12), bn::fixed(0.28));
            return;
        }
        int s_yaw = fast_sin256(sea_yaw);
        int r = ((band == SeaDepthBand::Shallows) ? 6  : ((band == SeaDepthBand::DeepSea) ? 3  : 5)) + ((s_yaw * 3) >> 8);
        int g = ((band == SeaDepthBand::Shallows) ? 22 : ((band == SeaDepthBand::DeepSea) ? 9  : 15)) + ((s_yaw * 4) >> 8);
        int b = ((band == SeaDepthBand::Shallows) ? 20 : ((band == SeaDepthBand::DeepSea) ? 21 : 22)) - ((s_yaw * 3) >> 8);
        if(r < 0) r = 0; if(r > 31) r = 31;
        if(g < 0) g = 0; if(g > 31) g = 31;
        if(b < 0) b = 0; if(b > 31) b = 31;
        bn::fixed intensity = (band == SeaDepthBand::Shallows || preset == SeaWeatherPreset::Reef)
            ? bn::fixed(0.16)
            : ((band == SeaDepthBand::DeepSea) ? bn::fixed(0.18) : bn::fixed(0.10));
        sky_pal.set_fade(bn::color(r, g, b), intensity);
    }

    // Clean reset helper called on docking / leaving TPS Sea
    inline void reset_on_exit(bn::optional<bn::regular_bg_position_hbe_ptr>& ocean_hbe,
                              bn::regular_bg_ptr& ocean_bg,
                              bn::bg_palette_ptr& sky_pal)
    {
        ocean_hbe.reset();
        ocean_bg.set_position(0, 0);
        sky_pal.set_fade_intensity(0);
    }
} // namespace sea_tps

#endif // SEA_WAVE_SPIKE
#endif // SEA_TPS_H
