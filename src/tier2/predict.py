from pathlib import Path
import pandas as pd
import joblib 

# file paths
ROOT_DIR = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT_DIR / "src" / "tier2" / "models"
MODEL_FILE = MODEL_DIR / "hubert.joblib"

# load trained model
def load_model():
    print("loading trained model...")

    saved_data = joblib.load(MODEL_FILE)
    model = saved_data["model"]
    feature_columns = saved_data["feature_columns"]

    print(f"{MODEL_FILE.name} loaded successfully.")

    return model, feature_columns

def predict_stress(readings: dict, model, feature_columns):
    # convert readings to DataFrame
    df = pd.DataFrame([readings])

    # ensure all features match the training dataset
    df = df.reindex(columns=feature_columns, fill_value=0)

    # predict stress category
    prediction = model.predict(df)[0]

    # get prediction probabilities
    probabilities = model.predict_proba(df)[0]    

    #associate each probability with its class
    confidence_scores = {
        str(label): round(float(probability) * 100, 2)
        for label, probability in zip(
            model.classes_, 
            probabilities
        )
    }

    # get highest probability
    confidence = max(confidence_scores.values())

    return {
        "predicted_stress": str(prediction),
        "confidence": confidence,
        "class_probabilities": confidence_scores
    } 

# for testing
if __name__ == "__main__":
    model, feature_columns = load_model()

    sample_readings = {
        column: 0.0 for column in feature_columns
    }

    result = predict_stress(
        sample_readings, 
        model, 
        feature_columns
    )

    print("Prediction Result:")
    print(f"Predicted stress: {result['predicted_stress']}")
    print(f"Confidence: {result['confidence']:.2f}%")
    print("Class Probabilities:")
    for class_label, prob in result['class_probabilities'].items():
        print(f"  {class_label}: {prob:.2f}%")
