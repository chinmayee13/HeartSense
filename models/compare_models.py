import pandas as pd

results = {
    "Dataset": [
        "Lifestyle Dataset (70k)",
        "Clinical Dataset (Cleveland)"
    ],
    "Model": [
        "XGBoost",
        "Random Forest"
    ],
    "Accuracy": [
        0.735,
        0.842
    ]
}
df = pd.DataFrame(results)

print(df)