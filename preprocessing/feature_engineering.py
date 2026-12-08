"""
Feature engineering utilities for the CVD risk prediction system.
"""
import pandas as pd


def add_bmi(df: pd.DataFrame) -> pd.DataFrame:
    """Add Body Mass Index column: weight(kg) / height(m)²"""
    df = df.copy()
    if "height" in df.columns and "weight" in df.columns:
        df["bmi"] = df["weight"] / ((df["height"] / 100) ** 2)
    return df


def add_pulse_pressure(df: pd.DataFrame) -> pd.DataFrame:
    """Add pulse pressure: systolic − diastolic BP."""
    df = df.copy()
    if "ap_hi" in df.columns and "ap_lo" in df.columns:
        df["pulse_pressure"] = df["ap_hi"] - df["ap_lo"]
    return df


def add_hypertension_flag(df: pd.DataFrame) -> pd.DataFrame:
    """Binary flag: 1 if systolic ≥ 140 or diastolic ≥ 90."""
    df = df.copy()
    if "ap_hi" in df.columns and "ap_lo" in df.columns:
        df["hypertension"] = (
            (df["ap_hi"] >= 140) | (df["ap_lo"] >= 90)
        ).astype(int)
    return df


def engineer_lifestyle_features(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all feature engineering steps for the lifestyle dataset."""
    df = add_bmi(df)
    df = add_pulse_pressure(df)
    df = add_hypertension_flag(df)
    return df
