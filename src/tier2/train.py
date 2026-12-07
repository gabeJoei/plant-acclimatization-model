from pathlib import Path
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

import joblib

# file paths
ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT_DIR / "data" / "preprocessed" / "processed_plant_data.csv"
MODEL_DIR = ROOT_DIR / "src" / "tier2" / "models"
MODEL_FILE = MODEL_DIR / "hubert.joblib"
TARGET = "stress_label"
EXCLUDED_COLUMNS = [
    "timestamp",
    "plant_id",
    "is_synthetic",
    TARGET
]

# load dataset
def load_dataset():
    print("loading processed dataset...")

    df = pd.read_csv(DATA_FILE)

    if TARGET not in df.columns:
        raise ValueError(f"Missing target column: {TARGET}")

    print(f"Loaded {len(df)} samples.")
    print(f"Total columns: {len(df.columns)}")

    return df 

# prepare features and labels 
def prepare_data(df):
    print("\npreparing training data...")

    df = df.dropna(subset=[TARGET]).copy()

    # extract target label
    y = df[TARGET]

    # extract features
    X = df.drop(columns=EXCLUDED_COLUMNS)

    # ensure all features are numeric
    X = X.apply(pd.to_numeric, errors='coerce')

    # remove columns with no usable values 
    X = X.dropna(axis=1, how='all')

    # check for empty features or infinite values
    if X.empty:
        raise ValueError("No usable training features found.")
    if X.isin([float('inf'), float('-inf')]).any().any():
        raise ValueError("Training features contain infinite values.")

    print(f"Number of features: {len(X.columns)}")
    print(f"Number of samples: {len(X)}")
    print("\nClass distribution:")
    print(y.value_counts())

    return X, y

# split data into training and testing sets
def split_data(X, y, test_size=0.2, random_state=42):
    print("\nsplitting dataset...")

    X_train, X_test, y_train, y_test = train_test_split(
        X, 
        y, 
        test_size=test_size, 
        random_state=random_state
    )

    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")

    return X_train, X_test, y_train, y_test

# train random forest 
def train_random_forest(X_train, y_train):
    print("\ntraining random forest classifier...")

    model = Pipeline([
        (
            'imputer', 
            SimpleImputer(strategy='median')
        ),
        (
            'classifier', 
            RandomForestClassifier(
                n_estimators = 100, 
                random_state = 42,
                class_weight ='balanced',
                n_jobs = -1
            )
        )
    ])

    model.fit(X_train, y_train)
    print("training complete!")
    return model

# evaluate model
def evaluate_model(model, X_test, y_test):
    print("\nevaluating model...")

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    print(f"\nAccuracy: {accuracy:.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test, 
            predictions,
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")
    print(
        confusion_matrix(
            y_test, 
            predictions,
            labels=model.classes_
        )
    )

    return predictions

# save model
def save_model(model, feature_columns):
    print("\nsaving model...")
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_columns": list(feature_columns),
        },
        MODEL_FILE
    )

    print(f"Model saved to {MODEL_FILE}")

def main():
    df = load_dataset()
    X, y = prepare_data(df)
    X_train, X_test, y_train, y_test = split_data(X, y)
    model = train_random_forest(X_train, y_train)
    evaluate_model(model, X_test, y_test)
    save_model(model, X.columns)

if __name__ == "__main__":
    main()