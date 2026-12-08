"""
General helper utilities.
"""


def bmi(weight_kg: float, height_cm: float) -> float:
    """Return BMI rounded to 1 decimal place."""
    if height_cm <= 0:
        raise ValueError("Height must be greater than zero.")
    return round(weight_kg / ((height_cm / 100) ** 2), 1)


def age_group(age_years: float) -> str:
    """Return a descriptive age group string."""
    if age_years < 30:
        return "Young Adult (< 30)"
    elif age_years < 45:
        return "Adult (30–44)"
    elif age_years < 60:
        return "Middle-Aged (45–59)"
    else:
        return "Senior (60+)"


def risk_label(prediction_int: int) -> str:
    """Convert binary model output to a human-readable risk label."""
    return (
        "High Risk of Cardiovascular Disease"
        if prediction_int == 1
        else "Low Risk of Cardiovascular Disease"
    )


def format_patient_summary(data: dict) -> str:
    """Return a single-line patient summary string for logging / display."""
    age    = data.get("age", "?")
    gender = "Male" if data.get("gender", 1) == 1 else "Female"
    bmi_v  = bmi(data.get("weight", 0), data.get("height", 1))
    return f"{gender}, age {age}, BMI {bmi_v}"
