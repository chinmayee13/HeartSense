import os, json
from functools import wraps
from flask import Flask, render_template, request, session, redirect, url_for, flash
from prediction.predict import predict, predict_proba
from explainability.shap_explainer import get_shap_data
from explainability.shap_plots import create_shap_plot
from reports.report_generator import generate_report
from database.db import init_db
from auth.auth import (register_user, login_user, logout_user,
                        save_prediction, get_user_history,
                        is_logged_in, current_user)

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY", "dev-only-change-me")
app.jinja_env.globals["zip"] = zip
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with app.app_context():
    init_db()


def _load_meta(path):
    try:
        with open(path) as f: return json.load(f)
    except Exception: return {}

def _bmi(w, h):    return round(w / ((h/100)**2), 1) if h > 0 else 0
def _bmi_cat(b):
    if b < 18.5: return ("Underweight","amber")
    if b < 25:   return ("Normal","good")
    if b < 30:   return ("Overweight","warn")
    return           ("Obese","bad")
def _bp_cat(s, d):
    if s < 120 and d < 80: return ("Normal","good")
    if s < 130 and d < 80: return ("Elevated","warn")
    if s < 140 or  d < 90: return ("Stage 1 HTN","warn")
    return                        ("Stage 2 HTN","bad")

def _health_score(data):
    score = 100
    bmi = _bmi(data["weight"], data["height"])
    if bmi < 18.5 or bmi >= 30: score -= 15
    elif bmi >= 25:              score -= 7
    s, d = data["ap_hi"], data["ap_lo"]
    if s >= 140 or d >= 90:   score -= 20
    elif s >= 130 or d >= 80: score -= 10
    if data["cholesterol"] == 2: score -= 8
    if data["cholesterol"] == 3: score -= 16
    if data["gluc"] == 2: score -= 8
    if data["gluc"] == 3: score -= 16
    if data["smoke"]:      score -= 15
    if data["alco"]:       score -= 8
    if not data["active"]: score -= 10
    if data["age"] > 60:   score -= 8
    elif data["age"] > 45: score -= 4
    return max(0, min(100, score))


def _risk_category(pct):
    """4-level risk category with clinical meaning."""
    if pct <= 25:   return ("Low Risk",       "Maintain healthy habits. Schedule annual checkups.",               "good")
    if pct <= 50:   return ("Moderate Risk",  "Lifestyle changes advised. Consult a doctor.",                    "warn")
    if pct <= 75:   return ("High Risk",      "Doctor consultation strongly recommended.",                       "bad")
    return              ("Very High Risk",    "Immediate medical attention recommended.",                         "bad")

def _get_tips(data):
    tips = []
    bmi = _bmi(data["weight"], data["height"])
    if data["smoke"]:
        tips.append({"icon":"🚭","title":"Quit Smoking","text":"Smoking doubles your CVD risk. Quitting improves heart health within weeks.","color":"red"})
    if bmi >= 25:
        tips.append({"icon":"⚖️","title":"Manage Weight","text":f"Your BMI is {bmi}. Even 5–10% weight loss significantly reduces heart risk.","color":"amber"})
    if data["ap_hi"] >= 130:
        tips.append({"icon":"💊","title":"Control Blood Pressure","text":f"Your BP ({int(data['ap_hi'])}/{int(data['ap_lo'])}) is elevated. Reduce salt and consult a doctor.","color":"red"})
    if not data["active"]:
        tips.append({"icon":"🏃","title":"Get Active","text":"30 minutes of moderate exercise 5 days/week reduces CVD risk by up to 35%.","color":"green"})
    if data["cholesterol"] >= 2:
        tips.append({"icon":"🥦","title":"Improve Diet","text":"High cholesterol increases plaque buildup. Eat more fibre, reduce saturated fats.","color":"amber"})
    if data["gluc"] >= 2:
        tips.append({"icon":"🍎","title":"Monitor Blood Sugar","text":"Elevated glucose is a major CVD risk factor. Regular monitoring is advised.","color":"amber"})
    if data["alco"]:
        tips.append({"icon":"🍷","title":"Limit Alcohol","text":"Excessive alcohol raises blood pressure. Keep to 1–2 drinks/day maximum.","color":"amber"})
    if not tips:
        tips.append({"icon":"✅","title":"Great Habits!","text":"Keep up your healthy lifestyle. Regular checkups are still recommended.","color":"green"})
    return tips[:6]


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not is_logged_in():
            flash("Please log in to access this page.", "warn")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ── AUTH ──────────────────────────────────────────────────────────
@app.route("/register", methods=["GET","POST"])
def register():
    if is_logged_in(): return redirect(url_for("home"))
    error = None
    if request.method == "POST":
        ok, msg = register_user(request.form.get("name",""),
                                request.form.get("email",""),
                                request.form.get("password",""))
        if ok:
            flash("Account created! Please log in.", "ok")
            return redirect(url_for("login"))
        error = msg
    return render_template("register.html", error=error)

@app.route("/login", methods=["GET","POST"])
def login():
    if is_logged_in(): return redirect(url_for("home"))
    error = None
    if request.method == "POST":
        ok, msg = login_user(request.form.get("email",""),
                             request.form.get("password",""))
        if ok:
            flash(f"Welcome back, {session['user_name']}!", "ok")
            return redirect(url_for("home"))
        error = msg
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    logout_user()
    flash("You have been logged out.", "ok")
    return redirect(url_for("login"))


# ── MAIN ──────────────────────────────────────────────────────────
@app.route("/")
def home():
    history = get_user_history(session["user_id"], 5) if is_logged_in() else []
    return render_template("index.html", history=history,
                           user=current_user() if is_logged_in() else None)


@app.route("/predict", methods=["GET","POST"])
@login_required
def predict_view():
    if request.method == "POST":
        data = {
            "age":         float(request.form["age"]),
            "gender":      int(request.form["gender"]),
            "height":      float(request.form["height"]),
            "weight":      float(request.form["weight"]),
            "ap_hi":       float(request.form["ap_hi"]),
            "ap_lo":       float(request.form["ap_lo"]),
            "cholesterol": int(request.form["cholesterol"]),
            "gluc":        int(request.form["gluc"]),
            "smoke":       int(request.form["smoke"]),
            "alco":        int(request.form["alco"]),
            "active":      int(request.form["active"]),
        }
        name = request.form.get("patient_name","").strip() or session.get("user_name","Patient")

        result       = predict(data)
        risk_proba   = predict_proba(data)
        risk_pct     = round(risk_proba * 100, 1)

        risk_cat, risk_advice, risk_cls = _risk_category(round(risk_proba * 100, 1))
        label        = ("High Risk of Cardiovascular Disease"
                        if result == 1 else
                        "Low Risk of Cardiovascular Disease")

        bmi              = _bmi(data["weight"], data["height"])
        bmi_cat, bmi_cls = _bmi_cat(bmi)
        bp_cat,  bp_cls  = _bp_cat(data["ap_hi"], data["ap_lo"])
        health_score     = _health_score(data)
        tips             = _get_tips(data)

        # SHAP — get data for JS chart
        shap_data = {}
        try:
            shap_data = get_shap_data(data)
            create_shap_plot(shap_data)   # also saves PNG fallback
        except Exception as e:
            app.logger.warning(f"SHAP: {e}")

        report_path = generate_report(label, data, name, bmi, health_score, risk_pct)
        save_prediction(session["user_id"], name, data, bmi, health_score, label)

        return render_template("result.html",
            name=name, label=label, result=result, risk_pct=risk_pct,
            data=data, bmi=bmi, bmi_cat=bmi_cat, bmi_cls=bmi_cls,
            bp_cat=bp_cat, bp_cls=bp_cls,
            health_score=health_score, tips=tips,
            shap_data=shap_data,
            risk_cat=risk_cat, risk_advice=risk_advice, risk_cls=risk_cls,
            report_path=report_path)

    return render_template("predict.html")


@app.route("/dashboard")
@login_required
def dashboard():
    history   = get_user_history(session["user_id"], 20)
    user      = current_user()
    total     = len(history)
    high      = sum(1 for h in history if "High" in str(h.get("overall_result","")))
    low       = total - high
    avg_score = round(sum(h["health_score"] for h in history)/total,1) if total else 0
    return render_template("dashboard.html", history=history, user=user,
                           total=total, high=high, low=low, avg_score=avg_score)


@app.route("/models")
def model_comparison():
    meta    = _load_meta(os.path.join(BASE_DIR,"models","lifestyle_meta.json"))
    metrics = meta.get("metrics",{
        "Logistic Regression": {"accuracy":72.1,"precision":71.5,"recall":70.8,"f1":71.1,"roc_auc":78.2},
        "Random Forest":       {"accuracy":73.1,"precision":72.8,"recall":72.3,"f1":72.5,"roc_auc":80.1},
        "XGBoost":             {"accuracy":73.5,"precision":73.2,"recall":72.9,"f1":73.0,"roc_auc":81.3},
    })
    best = meta.get("best_model","XGBoost")
    return render_template("model_analysis.html", metrics=metrics, best_model=best)


@app.route("/features")
def feature_importance():
    from prediction.predict import _load_lifestyle, LIFESTYLE_FEATURES
    meta          = _load_meta(os.path.join(BASE_DIR,"models","lifestyle_meta.json"))
    feature_names = meta.get("feature_names", LIFESTYLE_FEATURES)
    model         = _load_lifestyle()
    raw           = (model.feature_importances_
                     if hasattr(model,"feature_importances_")
                     else [1/len(feature_names)]*len(feature_names))
    pairs      = sorted(zip(feature_names,raw), key=lambda x:x[1], reverse=True)
    features   = [p[0] for p in pairs]
    importance = [round(float(p[1]),4) for p in pairs]
    return render_template("feature_importance.html", features=features, importance=importance)


@app.route("/health-check")
def health_check():
    return render_template("health_check.html")



@app.route("/whatif", methods=["GET","POST"])
@login_required
def whatif():
    if request.method == "POST":
        # Called via AJAX from the simulator
        import json as json_mod
        data = request.get_json()
        if data:
            result   = predict(data)
            risk_pct = round(predict_proba(data) * 100, 1)
            return {"result": result, "pct": risk_pct}
    # GET — redirect back
    return redirect(url_for("home"))


@app.route("/whatif-page")
@login_required
def whatif_page():
    """Show What-If simulator using last prediction from session."""
    last = get_user_history(session["user_id"], 1)
    if not last:
        flash("Make a prediction first to use the simulator.", "warn")
        return redirect(url_for("predict_view"))
    h = last[0]
    data = {
        "age":         float(h["age"]),
        "gender":      int(h["gender"]),
        "height":      float(h["height"]),
        "weight":      float(h["weight"]),
        "ap_hi":       float(h["ap_hi"]),
        "ap_lo":       float(h["ap_lo"]),
        "cholesterol": int(h["cholesterol"]),
        "gluc":        int(h["gluc"]),
        "smoke":       int(h["smoke"]),
        "alco":        int(h["alco"]),
        "active":      int(h["active"]),
    }
    base_result = predict(data)
    base_pct    = round(predict_proba(data) * 100, 1)
    return render_template("whatif.html",
        name=h.get("patient_name","Patient"),
        data=data, base_result=base_result, base_pct=base_pct)


if __name__ == "__main__":
    app.run(debug=True)
