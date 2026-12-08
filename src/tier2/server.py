from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from predict import load_model, predict_stress
from pathlib import Path
from typing import Any
import json
import subprocess
import sys

# this server is under the assumption that
# 1. the model has already been trained and saved to disk.
# 2. the data has already been preprocessed and is ready for prediction.

# file paths
ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data" / "ingested"
READINGS_FILE = DATA_DIR / "processed_readings.jsonl"

# The 8 features computed and sent by the ESP32
REQUIRED_ESP32_FEATURES = [
    "temperature",
    "humidity",
    "light_intensity",
    "vpd",
    "temperature_rate_of_change_deltas",
    "humidity_rate_of_change_deltas",
    "light_intensity_rate_of_change_deltas",
    "vpd_rate_of_change_deltas",
]

# model state 
model = None
feature_columns = None

# load saved model when the server starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, feature_columns

    print("Loading model...")
    model, feature_columns = load_model()
    print("Model loaded succesfully.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    yield

    print("Shutting down server...")

app = FastAPI(
    title="Plant Acclimatization API",
    description="Receives processed plant sensor readings and predicts plant stress.",
    version="1.0.0",
    lifespan=lifespan
)

# check whether server and model are running (health check)
@app.get("/")
def health_check():
    return {
        "status": "online",
        "model_loaded": model is not None
    }

# receive processed sensor readings
@app.post("/sync")
def sync_readings(payload: dict[str, Any]):
    if model is None or feature_columns is None:
        raise HTTPException(
            status_code = 503,
            detail = "Model not loaded. Please try again later."
        )

    # check whether all required features are present
    missing_features = [
        column for column in REQUIRED_ESP32_FEATURES
        if column not in payload 
    ]

    if missing_features:
        raise HTTPException(
            status_code = 400,
            detail = {
                "message": "Missing required model features in the payload.",
                "missing_features": missing_features
            }
        )

    try:
        # Fill any unprovided 24h/72h rolling features with None (NaN) so
        # hubert.joblib's SimpleImputer(strategy='median') uses realistic medians
        enriched_payload = {
            col: payload.get(col, None) for col in feature_columns
        }

        # generate prediction
        prediction = predict_stress(
            enriched_payload, 
            model, 
            feature_columns
            )

        # save incoming readings and prediction
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "readings": payload,
            "prediction": prediction
        }

        with open(READINGS_FILE, "a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")

        return {
            "status": "success",
            "message": "Readings received and processed.",
            "prediction": prediction
        }

    except HTTPException:
        raise 

    except Exception as e:
        raise HTTPException(
            status_code = 500,
            detail = {
                "message": "Prediction failed.",
                "error": str(e)
            }
        )

@app.post("/retrain")
def retrain_model():
    global model, feature_columns

    try:
        result = subprocess.run(
            [sys.executable, str(ROOT_DIR / "src" / "tier2" / "train.py")],
            capture_output=True,
            text=True,
            check=True
        )

        # Load the newly trained model
        model, feature_columns = load_model()

        return {
            "status": "success",
            "message": "Model retrained successfully.",
            "output": result.stdout
        }

    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Retraining failed.",
                "error": e.stderr
            }
        )