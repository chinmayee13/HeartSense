"""
Data cleaning utilities for the CVD risk prediction system.
"""
import pandas as pd


def clean_lifestyle_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the lifestyle dataset (health_data1.csv).
    - Removes duplicate rows
    - Converts age from days to years
    - Drops housekeeping columns
    - Removes physiologically impossible blood pressure values
    - Drops rows with remaining NaN values
    """
    df = df.copy()

    # Drop housekeeping columns
    df = df.drop(columns=["id", "Unnamed: 0"], errors="ignore")

    # Convert age from days to years
    if df["age"].max() > 200:           # still in days
        df["age"] = df["age"] / 365

    # Remove duplicates
    df = df.drop_duplicates()

    # Remove physiologically impossible blood pressure values
    df = df[(df["ap_hi"] >= 60) & (df["ap_hi"] <= 250)]
    df = df[(df["ap_lo"] >= 40) & (df["ap_lo"] <= 200)]
    df = df[df["ap_hi"] > df["ap_lo"]]  # systolic must exceed diastolic

    # Drop remaining NaN rows
    df = df.dropna()

    return df


def clean_clinical_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the clinical dataset (heart_disease_uci.csv).
    - Converts 'num' to binary target
    - Drops unused columns
    - Fills NaN values (median for numeric, mode for categorical)
    """
    df = df.copy()

    # Convert target
    if "num" in df.columns:
        df["target"] = df["num"].apply(lambda x: 1 if x > 0 else 0)
        df = df.drop(columns=["num"], errors="ignore")

    df = df.drop(columns=["id", "dataset"], errors="ignore")

    # Fill missing values
    num_cols = df.select_dtypes(include="number").columns.tolist()
    df[num_cols] = df[num_cols].fillna(df[num_cols].median())

    cat_cols = ["sex", "cp", "restecg", "slope", "thal"]
    for col in cat_cols:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].mode()[0])

    return df
