import pandas as pd
import numpy as np

def generate_synthetic_data() -> pd.DataFrame:
    rng = np.random.default_rng(seed=42)
    steps_per_plant = 24
    shock_step = 12
    base_time = pd.Timestamp("2024-11-05 00:00:00")
    timestamps = [base_time + pd.Timedelta(hours=6 * i) for i in range(steps_per_plant)]

    scenarios = [
        # 101: Low-VPD / high-humidity boundary (VPD < 0.4 kPa)
        {
            "plant_id": 101,
            "temp": rng.uniform(18.0, 21.0, steps_per_plant),
            "hum": rng.uniform(86.0, 95.0, steps_per_plant),
            "light": rng.uniform(200.0, 350.0, steps_per_plant),
        },
        # 102: Extreme heat & arid VPD boundary (VPD > 2.8 kPa)
        {
            "plant_id": 102,
            "temp": rng.uniform(31.0, 35.0, steps_per_plant),
            "hum": rng.uniform(25.0, 35.0, steps_per_plant),
            "light": rng.uniform(850.0, 1000.0, steps_per_plant),
        },
        # 103: Sudden indoor-to-bright-sun relocation shock at step 12 (72h)
        {
            "plant_id": 103,
            "temp": np.concatenate([rng.uniform(21.0, 23.0, shock_step), rng.uniform(29.0, 32.0, steps_per_plant - shock_step)]),
            "hum": np.concatenate([rng.uniform(58.0, 65.0, shock_step), rng.uniform(38.0, 44.0, steps_per_plant - shock_step)]),
            "light": np.concatenate([rng.uniform(220.0, 320.0, shock_step), rng.uniform(880.0, 990.0, steps_per_plant - shock_step)]),
        },
        # 104: Cold + low-light starvation boundary
        {
            "plant_id": 104,
            "temp": rng.uniform(12.0, 15.5, steps_per_plant),
            "hum": rng.uniform(50.0, 62.0, steps_per_plant),
            "light": rng.uniform(50.0, 150.0, steps_per_plant),
        },
    ]

    frames = [
        pd.DataFrame({
        "timestamp": timestamps,
        "plant_id": scenario["plant_id"],
        "temperature": scenario["temp"],
        "humidity": scenario["hum"],
        "light_intensity": scenario["light"],
        "is_synthetic": True
        }) for scenario in scenarios
    ]

    return pd.concat(frames, ignore_index=True).sort_values(["plant_id", "timestamp"]).reset_index(drop=True)

def inject_synthetic_boundary(df: pd.DataFrame) -> pd.DataFrame:
    df["is_synthetic"] = False  # Mark existing data as non-synthetic
    synthetic_df = generate_synthetic_data()
    combined_df = pd.concat([df, synthetic_df], ignore_index=True)
    combined_df = combined_df.sort_values(["plant_id", "timestamp"]).reset_index(drop=True)
    combined_df.to_csv("data/cleaned/combined_plant_health_data.csv", index=False)
    return combined_df