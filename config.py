"""
Central configuration for the CVD Risk Prediction System.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Flask ──────────────────────────────────────────────────────────────────────
DEBUG        = os.getenv("FLASK_DEBUG", "true").lower() == "true"
SECRET_KEY   = os.getenv("SECRET_KEY", "change-me-in-production")

# ── Paths ──────────────────────────────────────────────────────────────────────
DATASET_DIR  = os.path.join(BASE_DIR, "dataset")
MODELS_DIR   = os.path.join(BASE_DIR, "models")
STATIC_DIR   = os.path.join(BASE_DIR, "static")
REPORTS_DIR  = os.path.join(STATIC_DIR, "reports")
CHARTS_DIR   = os.path.join(STATIC_DIR, "charts")

# Dataset file names
LIFESTYLE_CSV = os.path.join(DATASET_DIR, "health_data.csv")
CLINICAL_CSV  = os.path.join(DATASET_DIR, "heart_disease_uci.csv")

# Model file names
LIFESTYLE_MODEL_PATH = os.path.join(MODELS_DIR, "model.pkl")
CLINICAL_MODEL_PATH  = os.path.join(MODELS_DIR, "clinical_model.pkl")

# ── Model feature lists ────────────────────────────────────────────────────────
LIFESTYLE_FEATURES = [
    "age", "gender", "height", "weight",
    "ap_hi", "ap_lo", "cholesterol", "gluc",
    "smoke", "alco", "active"
]

CLINICAL_FEATURES = [
    "age", "trestbps", "chol", "thalch", "oldpeak",
    "sex", "cp", "fbs", "restecg", "exang", "slope", "ca", "thal"
]
