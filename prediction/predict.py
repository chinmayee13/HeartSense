"""
Prediction module — Lifestyle Model (XGBoost) only.
Trained on health_data.csv (70,000 records).
"""
import os
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_lifestyle_model = None

LIFESTYLE_FEATURES = [
    "age", "gender", "height", "weight",
    "ap_hi", "ap_lo", "cholesterol", "gluc",
    "smoke", "alco", "active"
]


def _load_lifestyle():
    global _lifestyle_model
    if _lifestyle_model is None:
        path = os.path.join(BASE_DIR, "models", "model.pkl")
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Model not found at {path}. Run models/train_model.py first.")
        _lifestyle_model = joblib.load(path)
    return _lifestyle_model


def predict(input_data: dict) -> int:
    """Predict CVD risk using Lifestyle Model (XGBoost). Returns 0 or 1."""
    model = _load_lifestyle()
    df = pd.DataFrame([input_data])[LIFESTYLE_FEATURES]
    return int(model.predict(df)[0])


def predict_proba(input_data: dict) -> float:
    """Return probability of High Risk (0.0 to 1.0)."""
    model = _load_lifestyle()
    df = pd.DataFrame([input_data])[LIFESTYLE_FEATURES]
    return round(float(model.predict_proba(df)[0][1]), 3)
