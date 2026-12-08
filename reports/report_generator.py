import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "static", "reports")


def generate_report(overall_label, patient_data, patient_name="Patient",
                    bmi=0, health_score=0, risk_pct=0):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    file_path = os.path.join(REPORTS_DIR, "patient_report.pdf")
    styles    = getSampleStyleSheet()

    RED   = colors.HexColor("#ef233c")
    NAVY  = colors.HexColor("#0b1622")
    SLATE = colors.HexColor("#8b9ab0")
    GREEN = colors.HexColor("#22c55e")

    title_s = ParagraphStyle("T",  fontName="Helvetica-Bold", fontSize=20, textColor=NAVY, spaceAfter=4)
    sub_s   = ParagraphStyle("S",  fontName="Helvetica",      fontSize=10, textColor=SLATE, spaceAfter=16)
    h2_s    = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=13, textColor=NAVY, spaceBefore=14, spaceAfter=6)
    warn_s  = ParagraphStyle("W",  fontName="Helvetica-Oblique", fontSize=9, textColor=SLATE, leading=13)

    elements = []
    elements.append(Paragraph("HeartSense", title_s))
    elements.append(Paragraph("Cardiovascular Disease Risk Assessment Report", sub_s))
    elements.append(HRFlowable(width="100%", thickness=2, color=RED))
    elements.append(Spacer(1, 12))

    # Summary
    risk_colour = RED if "High" in overall_label else GREEN
    summary = [
        ["Patient Name",   patient_name,        "Result",        overall_label],
        ["Health Score",   f"{health_score}/100","Risk %",        f"{risk_pct}%"],
        ["BMI",            str(bmi),             "Model",         "XGBoost (Lifestyle)"],
    ]
    t = Table(summary, colWidths=[100, 140, 80, 160])
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0,0),(-1,0), NAVY),
        ("TEXTCOLOR",   (0,0),(-1,0), colors.white),
        ("FONTNAME",    (0,0),(-1,0), "Helvetica-Bold"),
        ("FONTNAME",    (0,1),(-1,-1),"Helvetica"),
        ("FONTSIZE",    (0,0),(-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#f8fafc"),colors.white]),
        ("GRID",        (0,0),(-1,-1), 0.4, colors.HexColor("#dde3ed")),
        ("TOPPADDING",    (0,0),(-1,-1), 7),
        ("BOTTOMPADDING", (0,0),(-1,-1), 7),
        ("TEXTCOLOR",   (3,0),(3,0), risk_colour),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 16))

    # Patient data
    elements.append(Paragraph("Patient Health Data", h2_s))
    friendly = {
        "age":"Age (years)", "gender":"Gender (1=Male, 0=Female)",
        "height":"Height (cm)", "weight":"Weight (kg)",
        "ap_hi":"Systolic BP (mmHg)", "ap_lo":"Diastolic BP (mmHg)",
        "cholesterol":"Cholesterol Level (1=Normal, 2=Above, 3=Well Above)",
        "gluc":"Glucose Level (1=Normal, 2=Above, 3=Well Above)",
        "smoke":"Smoking (0=No, 1=Yes)",
        "alco":"Alcohol (0=No, 1=Yes)",
        "active":"Physical Activity (0=No, 1=Yes)",
    }
    rows = [["Parameter","Value"]]
    for k,v in patient_data.items():
        rows.append([friendly.get(k,k), str(v)])
    dt = Table(rows, colWidths=[300, 120])
    dt.setStyle(TableStyle([
        ("BACKGROUND",  (0,0),(-1,0), NAVY),
        ("TEXTCOLOR",   (0,0),(-1,0), colors.white),
        ("FONTNAME",    (0,0),(-1,0), "Helvetica-Bold"),
        ("FONTNAME",    (0,1),(-1,-1),"Helvetica"),
        ("FONTSIZE",    (0,0),(-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#f8fafc"),colors.white]),
        ("GRID",        (0,0),(-1,-1), 0.4, colors.HexColor("#dde3ed")),
        ("TOPPADDING",    (0,0),(-1,-1), 6),
        ("BOTTOMPADDING", (0,0),(-1,-1), 6),
    ]))
    elements.append(dt)
    elements.append(Spacer(1, 16))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dde3ed")))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "⚠ Medical Disclaimer: HeartSense is an academic final year project. "
        "This report is for educational purposes only and does not constitute medical advice. "
        "Always consult a qualified healthcare professional.",
        warn_s
    ))
    SimpleDocTemplate(file_path, pagesize=A4,
                      leftMargin=20*mm, rightMargin=20*mm,
                      topMargin=18*mm, bottomMargin=18*mm).build(elements)
    return "reports/patient_report.pdf"
