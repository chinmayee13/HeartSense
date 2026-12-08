# HeartSense — CVD Risk Prediction System

An AI-powered Flask web application that predicts cardiovascular disease (CVD) risk from lifestyle inputs using a machine learning model with SHAP explainability.

## Features

- **Lifestyle Risk Prediction** — XGBoost model trained on ~68,600 cleaned records
- **SHAP Explainability** — per-prediction waterfall, bar & force plots explaining *why* the model predicted what it did
- **Health Score** — composite 0–100 cardiovascular health score with sub-scores for BP, BMI, glucose, lifestyle & age
- **What-If Simulator** — adjust parameters and see risk update in real time
- **Prediction History** — dashboard showing all past predictions for logged-in users
- **PDF Report** — downloadable formatted patient assessment report
- **Quick Health Quiz** — lifestyle risk signal without needing lab values
- **User Authentication** — register/login with hashed password storage
## Screenshots

![Home](static/images/HomeScreen.png)
![Prediction Result](static/images/Result.png)
![SHAP Explanation](static/images/Model.png)


## Tech Stack

Python, Flask, scikit-learn, XGBoost, SHAP, SQLite, ReportLab / fpdf2, pandas, NumPy, Chart.js

## Datasets

The datasets are not included in this repository. Download them and place them in a `dataset/` folder:

- **Lifestyle data:** `health_data.csv` — add the source link here
- **Clinical data:** `heart_disease_uci.csv` — UCI Heart Disease dataset (Cleveland subset): https://archive.ics.uci.edu/dataset/45/heart+disease

## Quick Start

```bash
# 1. Download the datasets (see above) into a dataset/ folder

# 2. Install dependencies
pip install -r requirements.txt

# 3. Train the model (only once, or after dataset changes)
python models/train_model.py

# 4. (Optional) Set a secret key for sessions
#    PowerShell:  $env:SECRET_KEY = "your-long-random-string"
#    Bash:        export SECRET_KEY="your-long-random-string"

# 5. Run the application
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Project Structure

```
cvd-project/
├── app.py                      # Flask routes & main application
├── config.py                   # Configuration
├── requirements.txt
├── models/
│   ├── train_model.py          # Train lifestyle model (selects best of 3)
│   ├── train_clinical_model.py # Train clinical (Random Forest) model
│   ├── compare_models.py       # Model comparison
│   ├── model_comparison.py     # Model comparison
│   ├── model.pkl               # Saved model (generated after training)
│   └── lifestyle_meta.json     # Model metadata & metrics
├── prediction/
│   └── predict.py              # Prediction functions
├── explainability/
│   ├── shap_explainer.py       # SHAP value computation
│   ├── shap_plots.py           # SHAP chart generation
│   └── feature_importance.py   # Feature importance
├── preprocessing/
│   ├── data_cleaning.py        # Data cleaning & validation
│   ├── feature_engineering.py  # BMI, pulse pressure, hypertension flag
│   └── scaler.pkl              # Fitted StandardScaler
├── reports/
│   └── report_generator.py     # PDF report generation (ReportLab)
├── auth/
│   └── auth.py                 # User registration, login, history
├── database/
│   └── db.py                   # SQLite setup & connection management
├── utils/
│   ├── helpers.py              # BMI, age group, formatting
│   ├── generate_pdf.py         # fpdf2 helper
│   └── validation.py           # Form input validation
├── templates/                  # Jinja2 HTML templates
└── static/                     # CSS, JS, generated charts & reports
```

## Routes

| Route           | Description                              |
|-----------------|------------------------------------------|
| `/`             | Home / landing page                      |
| `/register`     | User registration                        |
| `/login`        | User login                               |
| `/predict`      | Health input form + prediction result    |
| `/dashboard`    | Prediction history for logged-in user    |
| `/whatif-page`  | What-If simulator                        |
| `/models`       | Model performance comparison             |
| `/features`     | Feature importance chart                 |
| `/health-check` | Quick 2-minute lifestyle quiz            |

## Model Performance

Lifestyle models, evaluated on a held-out 20% test set (13,729 records) from `models/train_model.py`:

| Model               | Accuracy | Precision | Recall | F1     | AUC-ROC |
|---------------------|----------|-----------|--------|--------|---------|
| Logistic Regression | 72.75%   | 75.02%    | 67.14% | 70.86% | 79.01%  |
| Random Forest       | 71.24%   | 71.15%    | 70.15% | 70.65% | 77.12%  |
| XGBoost (selected)  | 72.81%   | 74.25%    | 68.74% | 71.39% | 79.37%  |

Lifestyle-only inputs limit accuracy to roughly 73%, since behavioural features are indirect indicators of cardiovascular risk. A separate clinical model (UCI Cleveland dataset, 303 records) is trained with `models/train_clinical_model.py`.

## Disclaimer

This system is for **educational and research purposes only**. It does not constitute medical advice. Always consult a qualified healthcare professional.