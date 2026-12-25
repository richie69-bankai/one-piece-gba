#ifndef SEA_TPS_H
#define SEA_TPS_H

#ifndef SEA_WAVE_SPIKE
#define SEA_WAVE_SPIKE 1
#endif

#if SEA_WAVE_SPIKE

#include "bn_fixed.h"
#include "bn_color.h"
#include "bn_bg_palette_ptr.h"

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
        bn::fixed submersion_drag; // Speed multiplier (0.85..1.00)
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
    constexpr WaveComponent BASE_WAVES[WAVE_COUNT] = {
        {bn::fixed(0.85),  bn::fixed(0.52), bn::fixed(2.20), bn::fixed(96),  bn::fixed(0.45), bn::fixed(1.60), bn::fixed(0)},
        {bn::fixed(-0.55), bn::fixed(0.83), bn::fixed(1.45), bn::fixed(64),  bn::fixed(0.38), bn::fixed(2.15), bn::fixed(73)},
        {bn::fixed(0.25),  bn::fixed(-0.96),bn::fixed(0.85), bn::fixed(40),  bn::fixed(0.30), bn::fixed(2.80), bn::fixed(149)},
    };

    inline WeatherParams get_weather_params(SeaWeatherPreset preset)
    {
        switch(preset)
        {
            case SeaWeatherPreset::Calm:
                return {bn::fixed(0.48), bn::fixed(0.45), bn::fixed(0.75), false, "CALM"};
            case SeaWeatherPreset::Reef:
                return {bn::fixed(0.88), bn::fixed(1.15), bn::fixed(1.10), false, "REEF"};
            case SeaWeatherPreset::Storm:
                return {bn::fixed(1.55), bn::fixed(1.45), bn::fixed(1.38), true,  "STORM"};
            case SeaWeatherPreset::Boss:
                return {bn::fixed(1.35), bn::fixed(1.35), bn::fixed(1.25), true,  "BOSS"};
        }
        return {bn::fixed(0.48), bn::fixed(0.45), bn::fixed(0.75), false, "CALM"};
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
            // Project world coords onto wave direction & convert to 0..255 phase
            bn::fixed proj = (bn::fixed(wx) * wc.dir_x + bn::fixed(wz) * wc.dir_z);
            int k_phase = ((proj * 256) / wc.wavelength).integer();
            int t_phase = (bn::fixed(tick) * wc.speed * wp.speed_scale).integer();
            int ph = (k_phase + t_phase + wc.phase.integer()) & 255;

            int s = fast_sin256(ph); // -256..+256
            int c = fast_cos256(ph); // -256..+256

            bn::fixed amp = wc.amplitude * wp.amp_scale;
            bn::fixed steep = wc.steepness * wp.steep_scale;

            // Gerstner height & horizontal orbital offset
            out.height += (amp * s) / 256;
            bn::fixed orb = (amp * steep * c) / 256;
            out.dx += orb * wc.dir_x;
            out.dz += orb * wc.dir_z;

            // Jacobian-style crest convergence proxy (peaks when s > 0 & steepness is high)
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

        // Bow (+18m), Stern (-18m), Starboard beam (+12m)
        int bow_x   = ship_x + ((fwd_x * 18) >> 8);
        int bow_z   = ship_z + ((fwd_z * 18) >> 8);
        int stern_x = ship_x - ((fwd_x * 18) >> 8);
        int stern_z = ship_z - ((fwd_z * 18) >> 8);
        int beam_x  = ship_x + ((right_x * 12) >> 8);
        int beam_z  = ship_z + ((right_z * 12) >> 8);

        WaveSample s_bow   = sample_gerstner(bow_x, bow_z, tick, preset);
        WaveSample s_stern = sample_gerstner(stern_x, stern_z, tick, preset);
        WaveSample s_beam  = sample_gerstner(beam_x, beam_z, tick, preset);

        // Average height -> vertical heave (clamped to +-5px so boat stays grounded)
        bn::fixed avg_h = (s_bow.height + s_stern.height + s_beam.height) / 3;
        bn::fixed heave = avg_h * bn::fixed(0.85);
        if(heave < bn::fixed(-5)) heave = bn::fixed(-5);
        if(heave > bn::fixed(5))  heave = bn::fixed(5);

        // Pitch (bow - stern) -> subtle Y-scale pitch cue (0.94..1.06)
        bn::fixed pitch_diff = s_bow.height - s_stern.height;
        bn::fixed pitch_sc = bn::fixed(1.0) + pitch_diff * bn::fixed(0.015);
        if(pitch_sc < bn::fixed(0.94)) pitch_sc = bn::fixed(0.94);
        if(pitch_sc > bn::fixed(1.06)) pitch_sc = bn::fixed(1.06);

        // Roll (beam - center) -> subtle roll angle (-9..+9 deg)
        bn::fixed roll_diff = s_beam.height - avg_h;
        bn::fixed roll_deg = roll_diff * bn::fixed(2.2);
        if(roll_deg < bn::fixed(-9)) roll_deg = bn::fixed(-9);
        if(roll_deg > bn::fixed(9))  roll_deg = bn::fixed(9);

        // Submersion drag: deeper trough immersion adds gentle hydrodynamic drag (0.86..1.00)
        bn::fixed drag = bn::fixed(1.0);
        if(avg_h < 0)
        {
            drag = bn::fixed(1.0) + avg_h * bn::fixed(0.025);
            if(drag < bn::fixed(0.86)) drag = bn::fixed(0.86);
        }

        // Jacobian-style foam score (0..255): hull steepness + reef/shore proximity convergence
        bn::fixed steep_avg = (s_bow.steep_sum + s_stern.steep_sum + s_beam.steep_sum) / 3;
        int foam = (steep_avg * 140).integer();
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

    // Coarse depth-band & weather palette tinting (zero extra BG layers)
    inline void apply_depth_weather_tint(bn::bg_palette_ptr& sky_pal,
                                         SeaDepthBand band,
                                         SeaWeatherPreset preset)
    {
        if(preset == SeaWeatherPreset::Storm)
        {
            sky_pal.set_fade(bn::color(6, 10, 18), bn::fixed(0.32));
        }
        else if(preset == SeaWeatherPreset::Boss)
        {
            sky_pal.set_fade(bn::color(16, 4, 12), bn::fixed(0.30));
        }
        else if(band == SeaDepthBand::Shallows || preset == SeaWeatherPreset::Reef)
        {
            sky_pal.set_fade(bn::color(6, 22, 20), bn::fixed(0.18)); // Shallow reef turquoise
        }
        else if(band == SeaDepthBand::DeepSea)
        {
            sky_pal.set_fade(bn::color(3, 8, 18), bn::fixed(0.20));  // Deep sea absorption indigo
        }
        else
        {
            sky_pal.set_fade_intensity(0);                           // Mid-sea bright azure
        }
    }
} // namespace sea_tps

#endif // SEA_WAVE_SPIKE
#endif // SEA_TPS_H
