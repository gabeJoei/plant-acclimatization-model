import pandas as pd

required_cols = [
    "timestamp",
    "plant_id",
    "temperature",
    "humidity",
    "light_intensity",
]
column_mapping = {
    "ambient_temperature": "temperature",

}
def reading_csv(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    return df

def type_casting(df: pd.DataFrame) -> pd.DataFrame:
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors = "coerce")
    for col in ["temperature", "humidity", "light_intensity"]:
        df[col] = pd.to_numeric(df[col], errors = "coerce")
    return df

def clipping(df: pd.DataFrame) -> pd.DataFrame:
    df["humidity"] = df["humidity"].clip(lower = 0, upper = 100)
    df["light_intensity"] = df["light_intensity"].clip(lower = 0)
    return df

def initial_process() -> pd.DataFrame:
    # Perform initial processing steps here
    file_path = "data/raw/plant_health_data.csv"
    data = reading_csv(file_path)

    data.columns = [col.strip().lower().replace(" ", "_") for col in data.columns]

    data = data.rename(columns = column_mapping)

    data = data[required_cols].copy()

    data = type_casting(data)

    data = data.dropna(subset = required_cols)

    data = clipping(data)

    data = data.sort_values(["plant_id" , "timestamp"]).reset_index(drop = True)

    data.to_csv("data/cleaned/cleaned_plant_health_data.csv", index = False)

    return data

