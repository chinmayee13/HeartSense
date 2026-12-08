"""
Authentication & prediction storage — backed by SQLite.
"""
from werkzeug.security import generate_password_hash, check_password_hash
from flask import session
from database.db import get_db

# ── User auth ──────────────────────────────────────────────────────────────────

def register_user(name, email, password):
    if not name or not email or not password:
        return False, "All fields are required."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if "@" not in email:
        return False, "Enter a valid email address."

    with get_db() as conn:
        exists = conn.execute(
            "SELECT 1 FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)
        ).fetchone()
        if exists:
            return False, "An account with this email already exists."
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name.strip(), email.strip().lower(), generate_password_hash(password))
        )
    return True, "Account created successfully."


def login_user(email, password):
    if not email or not password:
        return False, "Email and password are required."

    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)
        ).fetchone()

    if not row:
        return False, "No account found with this email."
    if not check_password_hash(row["password"], password):
        return False, "Incorrect password."

    session["user_id"]    = row["id"]
    session["user_name"]  = row["name"]
    session["user_email"] = row["email"]
    return True, "Logged in successfully."


def logout_user():
    for k in ["user_id", "user_name", "user_email", "history"]:
        session.pop(k, None)


# ── Predictions ────────────────────────────────────────────────────────────────

def save_prediction(user_id, patient_name, data, bmi, health_score, overall_result):
    """Persist one prediction row to SQLite."""
    with get_db() as conn:
        conn.execute(
            """INSERT INTO predictions
               (user_id, patient_name, age, gender, height, weight,
                ap_hi, ap_lo, cholesterol, gluc, smoke, alco, active,
                bmi, health_score, overall_result)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                user_id, patient_name,
                data["age"], data["gender"], data["height"], data["weight"],
                data["ap_hi"], data["ap_lo"], data["cholesterol"], data["gluc"],
                int(data["smoke"]), int(data["alco"]), int(data["active"]),
                bmi, health_score, overall_result,
            )
        )


def get_user_history(user_id, limit=10):
    """Return the most recent *limit* predictions for the given user."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT * FROM predictions
               WHERE user_id = ?
               ORDER BY created_at DESC
               LIMIT ?""",
            (user_id, limit)
        ).fetchall()
    return [dict(r) for r in rows]


# ── Session helpers ────────────────────────────────────────────────────────────

def is_logged_in():
    return "user_id" in session


def current_user():
    return {
        "id":    session.get("user_id"),
        "name":  session.get("user_name"),
        "email": session.get("user_email"),
    }
