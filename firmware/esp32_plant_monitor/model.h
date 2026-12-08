#pragma once
// x = {temperature, humidity, light_intensity, vpd, temperature_rate_of_change_deltas, humidity_rate_of_change_deltas, light_intensity_rate_of_change_deltas, vpd_rate_of_change_deltas}
static const char *CLASS_NAMES[] = {"Dormant", "High Shock", "Mild Stress", "Optimal Acclimatization"};
inline int predictStress(const float *x)
{
    if (x[3] <= 0.723224f)
    { // vpd
        if (x[7] <= -0.032068f)
        {             // vpd_rate_of_change_deltas
            return 2; // Mild Stress
        }
        else
        {
            if (x[4] <= -0.359664f)
            {             // temperature_rate_of_change_deltas
                return 0; // Dormant
            }
            else
            {
                return 0; // Dormant
            }
        }
    }
    else
    {
        if (x[3] <= 1.240438f)
        { // vpd
            if (x[4] <= -0.484639f)
            { // temperature_rate_of_change_deltas
                if (x[4] <= -0.969634f)
                { // temperature_rate_of_change_deltas
                    if (x[4] <= -1.008417f)
                    {             // temperature_rate_of_change_deltas
                        return 1; // High Shock
                    }
                    else
                    {
                        return 1; // High Shock
                    }
                }
                else
                {
                    if (x[6] <= 79.591694f)
                    { // light_intensity_rate_of_change_deltas
                        if (x[6] <= -74.837082f)
                        {             // light_intensity_rate_of_change_deltas
                            return 1; // High Shock
                        }
                        else
                        {
                            if (x[7] <= -0.179700f)
                            {             // vpd_rate_of_change_deltas
                                return 2; // Mild Stress
                            }
                            else
                            {
                                if (x[4] <= -0.502255f)
                                {             // temperature_rate_of_change_deltas
                                    return 2; // Mild Stress
                                }
                                else
                                {
                                    return 2; // Mild Stress
                                }
                            }
                        }
                    }
                    else
                    {
                        return 1; // High Shock
                    }
                }
            }
            else
            {
                if (x[2] <= 155.310890f)
                {             // light_intensity
                    return 0; // Dormant
                }
                else
                {
                    if (x[4] <= 0.461801f)
                    { // temperature_rate_of_change_deltas
                        if (x[6] <= 79.912487f)
                        { // light_intensity_rate_of_change_deltas
                            if (x[6] <= -82.450703f)
                            {             // light_intensity_rate_of_change_deltas
                                return 1; // High Shock
                            }
                            else
                            {
                                if (x[7] <= -0.101812f)
                                {             // vpd_rate_of_change_deltas
                                    return 2; // Mild Stress
                                }
                                else
                                {
                                    return 3; // Optimal Acclimatization
                                }
                            }
                        }
                        else
                        {
                            return 1; // High Shock
                        }
                    }
                    else
                    {
                        if (x[4] <= 0.919294f)
                        { // temperature_rate_of_change_deltas
                            if (x[6] <= 85.255684f)
                            { // light_intensity_rate_of_change_deltas
                                if (x[6] <= -57.988096f)
                                {             // light_intensity_rate_of_change_deltas
                                    return 1; // High Shock
                                }
                                else
                                {
                                    return 2; // Mild Stress
                                }
                            }
                            else
                            {
                                return 1; // High Shock
                            }
                        }
                        else
                        {
                            return 1; // High Shock
                        }
                    }
                }
            }
        }
        else
        {
            if (x[3] <= 1.797336f)
            { // vpd
                if (x[4] <= 0.988850f)
                { // temperature_rate_of_change_deltas
                    if (x[4] <= -1.008503f)
                    {             // temperature_rate_of_change_deltas
                        return 1; // High Shock
                    }
                    else
                    {
                        if (x[6] <= 79.871445f)
                        { // light_intensity_rate_of_change_deltas
                            if (x[6] <= -79.779964f)
                            {             // light_intensity_rate_of_change_deltas
                                return 1; // High Shock
                            }
                            else
                            {
                                if (x[0] <= 19.390020f)
                                {             // temperature
                                    return 1; // High Shock
                                }
                                else
                                {
                                    return 2; // Mild Stress
                                }
                            }
                        }
                        else
                        {
                            if (x[7] <= -0.111183f)
                            {             // vpd_rate_of_change_deltas
                                return 1; // High Shock
                            }
                            else
                            {
                                return 1; // High Shock
                            }
                        }
                    }
                }
                else
                {
                    if (x[6] <= -89.801949f)
                    {             // light_intensity_rate_of_change_deltas
                        return 1; // High Shock
                    }
                    else
                    {
                        return 1; // High Shock
                    }
                }
            }
            else
            {
                return 1; // High Shock
            }
        }
    }
}
