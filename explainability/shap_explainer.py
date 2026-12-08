"""
SHAP explainer — returns values + feature names for custom chart rendering.
"""
import shap
import pandas as pd
import numpy as np
from prediction.predict import _load_lifestyle, LIFESTYLE_FEATURES


def get_shap_data(input_data: dict) -> dict:
    """
    Compute SHAP values for one patient.
    Returns dict with features, values, base_value for custom JS chart.
    """
    model = _load_lifestyle()
    df    = pd.DataFrame([input_data])[LIFESTYLE_FEATURES]

    try:
        explainer   = shap.TreeExplainer(model)
        shap_exp    = explainer(df)
        shap_vals   = shap_exp.values[0]        # array of SHAP per feature
        base_value  = float(explainer.expected_value
                            if not hasattr(explainer.expected_value, '__len__')
                            else explainer.expected_value[1])
    except Exception:
        # fallback — equal attribution
        shap_vals  = np.zeros(len(LIFESTYLE_FEATURES))
        base_value = 0.5

    # Friendly labels
    labels = {
        "age":         "Age",
        "gender":      "Gender",
        "height":      "Height",
        "weight":      "Weight",
        "ap_hi":       "Systolic BP",
        "ap_lo":       "Diastolic BP",
        "cholesterol": "Cholesterol",
        "gluc":        "Glucose",
        "smoke":       "Smoking",
        "alco":        "Alcohol",
        "active":      "Physical Activity",
    }

    # Pair features with SHAP values, sort by absolute impact
    pairs = sorted(
        zip(LIFESTYLE_FEATURES, shap_vals),
        key=lambda x: abs(x[1]), reverse=True
    )

    return {
        "features":    [labels.get(p[0], p[0]) for p in pairs],
        "raw_features":[p[0] for p in pairs],
        "shap_values": [round(float(p[1]), 4)  for p in pairs],
        "input_values":[input_data.get(p[0], 0) for p in pairs],
        "base_value":  round(base_value, 4),
    }
