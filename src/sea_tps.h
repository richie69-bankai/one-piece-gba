#ifndef SEA_TPS_H
#define SEA_TPS_H

#ifndef SEA_WAVE_SPIKE
#define SEA_WAVE_SPIKE 1
#endif

#if SEA_WAVE_SPIKE

#include "bn_fixed.h"
#include "bn_color.h"
#include "bn_bg_palette_ptr.h"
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
        MidSea   = 1, // 220m .. 480m
        DeepSea  = 2  // >= 480m open ocean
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
        bn::fixed submersion_drag; // Speed multiplier (0.86..1.00)
        int foam_score;            // 0..255 Jacobian foam intensity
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

    // 3 lightweight Gerstner-style wave components (summed in integer-phase LUT)
    constexpr int WAVE_COUNT = 3;
    constexpr int STERN_WAKE_POOL_SIZE = 3;
    constexpr WaveComponent BASE_WAVES[WAVE_COUNT] = {
        {bn::fixed(0.85),  bn::fixed(0.52), bn::fixed(2.50), bn::fixed(96),  bn::fixed(0.45), bn::fixed(1.60), bn::fixed(0)},
        {bn::fixed(-0.55), bn::fixed(0.83), bn::fixed(1.65), bn::fixed(64),  bn::fixed(0.38), bn::fixed(2.15), bn::fixed(73)},
        {bn::fixed(0.25),  bn::fixed(-0.96),bn::fixed(0.95), bn::fixed(40),  bn::fixed(0.30), bn::fixed(2.80), bn::fixed(149)},
    };

    inline bn::fixed clamp_local(bn::fixed v, bn::fixed lo, bn::fixed hi)
    {
        return (v < lo) ? lo : ((v > hi) ? hi : v);
    }

    inline WeatherParams get_weather_params(SeaWeatherPreset preset)
    {
        switch(preset)
        {
            case SeaWeatherPreset::Calm:
                return {bn::fixed(0.55), bn::fixed(0.50), bn::fixed(0.80), false, "CALM"};
            case SeaWeatherPreset::Reef:
                return {bn::fixed(0.95), bn::fixed(1.15), bn::fixed(1.10), false, "REEF"};
            case SeaWeatherPreset::Storm:
                return {bn::fixed(1.60), bn::fixed(1.45), bn::fixed(1.38), true,  "STORM"};
            case SeaWeatherPreset::Boss:
                return {bn::fixed(1.40), bn::fixed(1.35), bn::fixed(1.25), true,  "BOSS"};
        }
        return {bn::fixed(0.55), bn::fixed(0.50), bn::fixed(0.80), false, "CALM"};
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
        if(nearest_shore_dist < 480 || in_calm_belt) return SeaDepthBand::MidSea;
        return SeaDepthBand::DeepSea;
    }

    inline bn::fixed depth_band_speed_mult(SeaDepthBand band)
    {
        if(band == SeaDepthBand::Shallows) return bn::fixed(0.90);
        if(band == SeaDepthBand::DeepSea)  return bn::fixed(1.05);
        return bn::fixed(1.00);
    }

    // 3-point hull buoyancy (bow, stern, starboard beam) + Jacobian foam score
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

        bn::fixed avg_h = (s_bow.height + s_stern.height + s_beam.height) / 3;
        bn::fixed heave = clamp_local(avg_h * bn::fixed(1.10), bn::fixed(-6), bn::fixed(6));

        bn::fixed pitch_diff = s_bow.height - s_stern.height;
        bn::fixed pitch_sc = clamp_local(bn::fixed(1.0) + pitch_diff * bn::fixed(0.020), bn::fixed(0.92), bn::fixed(1.08));

        bn::fixed roll_diff = s_beam.height - avg_h;
        bn::fixed roll_deg = clamp_local(roll_diff * bn::fixed(2.8), bn::fixed(-10), bn::fixed(10));

        bn::fixed drag = bn::fixed(1.0);
        if(avg_h < 0)
        {
            drag = clamp_local(bn::fixed(1.0) + avg_h * bn::fixed(0.025), bn::fixed(0.86), bn::fixed(1.0));
        }

        bn::fixed steep_avg = (s_bow.steep_sum + s_stern.steep_sum + s_beam.steep_sum) / 3;
        int foam = (steep_avg * 145).integer();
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

        return {heave, roll_deg, pitch_sc, drag, foam, wp.enable_rain};
    }

    // 1. Temporary 1-char HUD indicator ("W") when SEA_WAVE_SPIKE is active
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

    // 2. Apply Gerstner heave to Going Merry's Y offset & clamp roll/pitch to visible small angle
    inline void apply_merry_buoyancy(bn::sprite_ptr& boat,
                                     bn::fixed boat_sway,
                                     bn::fixed speed,
                                     bn::fixed bank_angle,
                                     const HullBuoyancy& buoy)
    {
        bn::fixed abs_spd = (speed < 0) ? -speed : speed;
        bn::fixed y_pos = bn::fixed(26) + clamp_local(buoy.heave_y, bn::fixed(-6), bn::fixed(6));
        boat.set_position(boat_sway, y_pos);

        bn::fixed roll_clamped = clamp_local(bank_angle * bn::fixed(0.6) + buoy.roll_deg, bn::fixed(-14), bn::fixed(14));
        bn::fixed rot_deg = (roll_clamped < 0) ? (bn::fixed(360) + roll_clamped) : roll_clamped;
        boat.set_rotation_angle(rot_deg);

        bn::fixed pitch_clamped = clamp_local(buoy.pitch_scale_y, bn::fixed(0.92), bn::fixed(1.08));
        boat.set_scale(bn::fixed(1.04) + (abs_spd / 55), bn::fixed(1.02) * pitch_clamped);
    }

    // 3. Spawn/recycle 3 wake/crest OAM sprites behind the stern based on wave steepness & speed
    inline void update_stern_wake_pool(bn::ivector<bn::sprite_ptr>& stern_pool,
                                       bn::fixed boat_sway,
                                       bn::fixed turn_vel,
                                       bn::fixed speed,
                                       int tick,
                                       const HullBuoyancy& buoy)
    {
        bn::fixed abs_spd = (speed < 0) ? -speed : speed;
        bool active = (abs_spd > bn::fixed(0.18)) || (buoy.foam_score >= 70);
        int cycle_spd = (abs_spd > bn::fixed(2.5)) ? 3 : ((abs_spd > bn::fixed(0.8)) ? 2 : 1);

        for(int i = 0; i < stern_pool.size(); ++i)
        {
            stern_pool[i].set_visible(active);
            if(!active) continue;

            // Recycle phase 0..23 behind stern, staggered evenly across the 3 sprites
            int p = (tick * cycle_spd + i * 8) % 24;
            bn::fixed t = bn::fixed(p) / 24; // 0 = right at stern, 1 = trailing aft
            bn::fixed side = (i == 0) ? bn::fixed(0) : ((i == 1) ? bn::fixed(-1) : bn::fixed(1));
            bn::fixed spread = side * (bn::fixed(5) + t * bn::fixed(12));
            bn::fixed wx = clamp_local(boat_sway - turn_vel * (bn::fixed(2.0) + t * 3) + spread, bn::fixed(-114), bn::fixed(114));
            bn::fixed wy = bn::fixed(52) + buoy.heave_y * bn::fixed(0.45) + t * bn::fixed(20);
            bn::fixed sc = clamp_local(
                bn::fixed(0.55) + t * bn::fixed(0.45) + bn::fixed(buoy.foam_score) / 512,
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

    // 4. Depth-band + SE->SW heading palette shift & scanline/ocean-band vertical offset
    inline int ocean_band_y_offset(SeaDepthBand band, int sea_yaw, const HullBuoyancy& buoy)
    {
        int depth_shift = (band == SeaDepthBand::Shallows) ? -2 : ((band == SeaDepthBand::DeepSea) ? 2 : 0);
        // Subtle heading band shift across SE (yaw~96) -> SW (yaw~160)
        int yaw_shift = (fast_sin256(sea_yaw) * 2) >> 8;
        return depth_shift + yaw_shift + (buoy.heave_y / 3).integer();
    }

    inline void apply_depth_weather_tint(bn::bg_palette_ptr& sky_pal,
                                         SeaDepthBand band,
                                         SeaWeatherPreset preset,
                                         int sea_yaw)
    {
        if(preset == SeaWeatherPreset::Storm)
        {
            sky_pal.set_fade(bn::color(6, 10, 18), bn::fixed(0.32));
            return;
        }
        if(preset == SeaWeatherPreset::Boss)
        {
            sky_pal.set_fade(bn::color(16, 4, 12), bn::fixed(0.30));
            return;
        }

        // Heading factor across SE (yaw 64..128) -> SW (yaw 128..192):
        // sin256(yaw) is +256 at East, +181 at SE (96), 0 at South (128), -181 at SW (160), -256 at West
        int s_yaw = fast_sin256(sea_yaw); // +256 (E/SE) -> -256 (W/SW)
        int r_base = (band == SeaDepthBand::Shallows) ? 6  : ((band == SeaDepthBand::DeepSea) ? 3  : 5);
        int g_base = (band == SeaDepthBand::Shallows) ? 22 : ((band == SeaDepthBand::DeepSea) ? 9  : 15);
        int b_base = (band == SeaDepthBand::Shallows) ? 20 : ((band == SeaDepthBand::DeepSea) ? 21 : 22);

        // Shift tint smoothly from SE (warmer sunlit turquoise) -> SW (deeper twilight cobalt-violet)
        int dr = (s_yaw * 4) >> 8;   // +4 toward SE, -4 toward SW
        int dg = (s_yaw * 5) >> 8;   // +5 toward SE, -5 toward SW
        int db = -(s_yaw * 4) >> 8;  // -4 toward SE, +4 toward SW

        int rc = r_base + dr; if(rc < 0) rc = 0; if(rc > 31) rc = 31;
        int gc = g_base + dg; if(gc < 0) gc = 0; if(gc > 31) gc = 31;
        int bc = b_base + db; if(bc < 0) bc = 0; if(bc > 31) bc = 31;

        bn::fixed intensity = (band == SeaDepthBand::Shallows || preset == SeaWeatherPreset::Reef)
            ? bn::fixed(0.22)
            : ((band == SeaDepthBand::DeepSea) ? bn::fixed(0.24) : bn::fixed(0.14));
        sky_pal.set_fade(bn::color(rc, gc, bc), intensity);
    }
} // namespace sea_tps

#endif // SEA_WAVE_SPIKE
#endif // SEA_TPS_H
