import pandas as pd
import numpy as np

label_mapping : dict[int, str] = {
    0 : "Optimal Acclimatization",
    1 : "Mild Stress",
    2 : "High Shock",
    3 : "Dormant"
}


def assign_stress_labels(df: pd.DataFrame) -> pd.DataFrame:
    high_shock = (
        (df["vpd"] > 1.8)
        | (df["temperature"] > 31.0)
        | (df["temperature_rate_of_change_deltas"].abs() > 1.0)
        | (df["vpd_rate_of_change_deltas"].abs() > 0.20)
        | (df["light_intensity_rate_of_change_deltas"].abs() > 80.0)
        | (df["cumulative_light_24h"] > 3400.0)
    )

    # Priority 2 -> Class 3: Sub-optimal / Dormant (too cold, too dark, or stagnant low VPD)
    dormant = (
        (df["temperature"] < 16.0)
        | (df["vpd"] < 0.4)
        | (df["cumulative_light_24h"] < 650.0)
    )

    # Priority 3 -> Class 1: Mild Stress / Monitor (early drift outside optimal zone)
    mild_stress = (
        (df["vpd"] > 1.25)
        | (df["temperature"] > 28.0)
        | (df["cumulative_light_24h"] > 2700.0)
        | (df["temperature_rate_of_change_deltas"].abs() > 0.5)
        | (df["vpd_rate_of_change_deltas"].abs() > 0.10)
    )

    df = df.copy()
    df["stress_label"] = np.select(
        condlist = [high_shock, dormant, mild_stress],
        choicelist = [2, 3, 1],
        default = 0,
    ).astype(int)
    df["stress_label"] = df["stress_label"].map(label_mapping)
    return df

def stress_labeling() -> pd.DataFrame:
    file_path = "data/preprocessed/engineered_plant_data.csv"
    df = pd.read_csv(file_path)
    df = assign_stress_labels(df)
    df.to_csv("data/preprocessed/processed_plant_data.csv", index=False)
    return df