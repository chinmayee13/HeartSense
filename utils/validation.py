"""
Input validation for patient form data.
"""


FIELD_RULES = {
    "age":         {"min": 18,  "max": 100, "label": "Age"},
    "height":      {"min": 100, "max": 250, "label": "Height (cm)"},
    "weight":      {"min": 30,  "max": 300, "label": "Weight (kg)"},
    "ap_hi":       {"min": 60,  "max": 250, "label": "Systolic BP"},
    "ap_lo":       {"min": 40,  "max": 200, "label": "Diastolic BP"},
}


def validate_patient_data(data: dict) -> list[str]:
    """
    Validate patient input data.

    Returns
    -------
    list[str]
        List of human-readable error messages (empty list = valid).
    """
    errors = []

    for field, rules in FIELD_RULES.items():
        value = data.get(field)
        if value is None:
            errors.append(f"{rules['label']} is required.")
            continue
        try:
            value = float(value)
        except (TypeError, ValueError):
            errors.append(f"{rules['label']} must be a number.")
            continue
        if value < rules["min"] or value > rules["max"]:
            errors.append(
                f"{rules['label']} must be between {rules['min']} and {rules['max']}."
            )

    # Systolic must exceed diastolic
    ap_hi = data.get("ap_hi")
    ap_lo = data.get("ap_lo")
    if ap_hi is not None and ap_lo is not None:
        try:
            if float(ap_hi) <= float(ap_lo):
                errors.append(
                    "Systolic BP must be greater than Diastolic BP."
                )
        except (TypeError, ValueError):
            pass

    return errors
