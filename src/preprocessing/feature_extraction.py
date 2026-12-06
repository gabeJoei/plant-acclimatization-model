import pandas as pd
import numpy as np
def vapor_pressure_deficit(df: pd.DataFrame) -> pd.DataFrame:
    svp = 0.6108 * np.exp((7.5 * df["temperature"]) / (237.3 + df["temperature"]))
    df["vpd"] = svp - (svp * (df["humidity"] / 100))

    return df

def rate_of_change_deltas(df: pd.DataFrame) -> pd.DataFrame:
    for col in ["temperature", "humidity", "light_intensity", "vpd"]:
        df[f"{col}_rate_of_change_deltas"] = df.groupby("plant_id")[col].diff() / 6.0
    return df

def rolling_window_statistics(df:pd.DataFrame) -> pd.DateFrame:
    window_size: tuple[int , ...] = ( 4 , 12 )  # in hours
    for w in window_size:
        hours = w * 6
        for col in ["temperature", "humidity", "light_intensity", "vpd"]:
            grouped = df.groupby("plant_id")[col]
            df[f"{col}_rolling_mean_{w}h"] = grouped.rolling(window=w , min_periods=1).mean().reset_index(level=0, drop=True)
            df[f"{col}_rolling_std_{w}h"] = grouped.rolling(window=w , min_periods=1).std().reset_index(level=0, drop=True)
            df[f"{col}_diff_from_mean_{w}h"] = df[col] - df[f"{col}_rolling_mean_{w}h"]
    return df


def cumulative_exposure(df: pd.DataFrame) -> pd.DataFrame:
    df["cumulative_light_24h"] = (df.groupby("plant_id")["light_intensity"]
                                .rolling(window=4, min_periods=1)
                                .mean() * 4
                                .sum()
                                .reset_index(level=0, drop=True))
    
    df["cumulative_light_24h_compare"] = df.groupby("plant_id")["cumulative_light_24h"].diff(4).fillna(0)
    return df


def feature_extraction() -> pd.DataFrame:
    file_path = "data/cleaned/cleaned_plant_health_data.csv"
    df = pd.read_csv(file_path)
    df = vapor_pressure_deficit(df)
    df = rate_of_change_deltas(df)
    df = rolling_window_statistics(df)
    df = cumulative_exposure(df)


    return df