"""
Train lifestyle CVD model on health_data.csv.
Includes proper data cleaning for impossible BP/height/weight values.
"""
import os, json
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, precision_score,
                             recall_score, f1_score, roc_auc_score,
                             classification_report)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

data = pd.read_csv(os.path.join(BASE_DIR, "dataset", "health_data.csv"))
data = data.drop(columns=["id", "Unnamed: 0"], errors="ignore")

# Convert age from days to years
data["age"] = data["age"] / 365

# ── CLEAN impossible values ───────────────────────────────────────
before = len(data)
data = data[(data["ap_hi"]  >= 60)  & (data["ap_hi"]  <= 250)]
data = data[(data["ap_lo"]  >= 40)  & (data["ap_lo"]  <= 200)]
data = data[data["ap_hi"] > data["ap_lo"]]          # systolic must exceed diastolic
data = data[(data["height"] >= 100) & (data["height"] <= 220)]
data = data[(data["weight"] >= 20)  & (data["weight"] <= 200)]
data = data.dropna()
after = len(data)
print(f"Cleaned {before - after} bad rows → {after} rows remaining")

X = data.drop("cardio", axis=1)
y = data["cardio"]
feature_names = list(X.columns)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

candidates = {
    "Logistic Regression": LogisticRegression(max_iter=2000, random_state=42),
    "Random Forest":       RandomForestClassifier(n_estimators=100, random_state=42),
    "XGBoost":             XGBClassifier(eval_metric="logloss", random_state=42),
}

results = {}
best_model, best_name, best_auc = None, "", 0.0

for name, model in candidates.items():
    print(f"\nTraining: {name}")
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]

    acc  = round(accuracy_score(y_test, preds)  * 100, 2)
    prec = round(precision_score(y_test, preds) * 100, 2)
    rec  = round(recall_score(y_test, preds)    * 100, 2)
    f1   = round(f1_score(y_test, preds)        * 100, 2)
    auc  = round(roc_auc_score(y_test, proba)   * 100, 2)

    results[name] = {"accuracy": acc, "precision": prec,
                     "recall": rec, "f1": f1, "roc_auc": auc}
    print(f"  Acc={acc}%  Prec={prec}%  Rec={rec}%  F1={f1}%  AUC={auc}%")
    print(classification_report(y_test, preds))

    if auc > best_auc:
        best_auc, best_model, best_name = auc, model, name

joblib.dump(best_model, os.path.join(BASE_DIR, "models", "model.pkl"))
meta = {"best_model": best_name, "metrics": results, "feature_names": feature_names}
with open(os.path.join(BASE_DIR, "models", "lifestyle_meta.json"), "w") as f:
    json.dump(meta, f, indent=2)
print(f"\n✅ Best: {best_name} (AUC={best_auc}%) saved.")
