"""
Train clinical CVD model on heart_disease_uci.csv.
- DROP ca (66.4% missing), thal (52.8% missing), slope (33.6% missing)
- Fill remaining NaNs with median/mode
- Use all 4 hospital datasets (920 rows)
"""
import os, json
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (accuracy_score, precision_score,
                             recall_score, f1_score, roc_auc_score,
                             classification_report)
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

data = pd.read_csv(os.path.join(BASE_DIR, "dataset", "heart_disease_uci.csv"))

# Binary target
data["target"] = data["num"].apply(lambda x: 1 if x > 0 else 0)
data = data.drop(columns=["num", "dataset", "id"], errors="ignore")

# Drop high-missing columns
data = data.drop(columns=["ca", "thal", "slope"], errors="ignore")
print(f"Columns after dropping high-missing: {list(data.columns)}")

# Fix impossible values
if "chol" in data.columns:
    data.loc[data["chol"] == 0, "chol"] = None
if "trestbps" in data.columns:
    data.loc[data["trestbps"] == 0, "trestbps"] = None

# Fill NaNs — numeric: median, categorical: mode
# FIX: use include="object" only (pandas 3 doesn't allow "str" in select_dtypes)
num_cols = data.select_dtypes(include="number").columns.tolist()
data[num_cols] = data[num_cols].fillna(data[num_cols].median())

cat_cols = [c for c in data.columns
            if data[c].dtype == object or str(data[c].dtype) == "string"
            or data[c].dtype == bool or str(data[c].dtype) == "boolean"]
cat_cols = [c for c in cat_cols if c != "target"]

for col in cat_cols:
    data[col] = data[col].fillna(data[col].mode()[0])

print(f"Categorical columns found: {cat_cols}")

# Encode categoricals
le = LabelEncoder()
for col in cat_cols:
    data[col] = le.fit_transform(data[col].astype(str))

print(f"Final shape : {data.shape}")
print(f"Missing left: {data.isnull().sum().sum()}")

X = data.drop("target", axis=1)
y = data["target"]
feature_names = list(X.columns)
print(f"Features    : {feature_names}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(n_estimators=200, random_state=42, max_depth=8)
model.fit(X_train, y_train)
preds = model.predict(X_test)
proba = model.predict_proba(X_test)[:, 1]

acc  = round(accuracy_score(y_test, preds)  * 100, 2)
prec = round(precision_score(y_test, preds) * 100, 2)
rec  = round(recall_score(y_test, preds)    * 100, 2)
f1   = round(f1_score(y_test, preds)        * 100, 2)
auc  = round(roc_auc_score(y_test, proba)   * 100, 2)
print(f"\nClinical — Acc={acc}%  Prec={prec}%  Rec={rec}%  F1={f1}%  AUC={auc}%")
print(classification_report(y_test, preds))

joblib.dump(model, os.path.join(BASE_DIR, "models", "clinical_model.pkl"))
meta = {
    "metrics": {"Random Forest": {"accuracy": acc, "precision": prec,
                                   "recall": rec, "f1": f1, "roc_auc": auc}},
    "feature_names": feature_names
}
with open(os.path.join(BASE_DIR, "models", "clinical_meta.json"), "w") as f:
    json.dump(meta, f, indent=2)
print(f"✅ Clinical model saved.")
