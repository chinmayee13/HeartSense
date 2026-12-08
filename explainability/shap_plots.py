"""
Kept for compatibility — main SHAP viz is now JS-based in result.html.
This saves a matplotlib fallback image only if needed.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "static", "charts")


def create_shap_plot(shap_data: dict):
    """Save a simple bar chart as PNG fallback."""
    os.makedirs(CHART_DIR, exist_ok=True)

    features = shap_data["features"]
    values   = shap_data["shap_values"]

    colors = ['#ef233c' if v > 0 else '#3b82f6' for v in values]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor('#101e2e')
    ax.set_facecolor('#101e2e')

    bars = ax.barh(features[::-1], values[::-1], color=colors[::-1],
                   height=0.6, edgecolor='none')

    ax.axvline(0, color='rgba(255,255,255,0.2)', linewidth=0.8)
    ax.set_xlabel("SHAP Value  (positive = increases risk)",
                  color='#8b9ab0', fontsize=10)
    ax.tick_params(colors='#b8c4d0', labelsize=10)
    for spine in ax.spines.values():
        spine.set_edgecolor('#1d2d40')
    ax.set_title("Feature Contributions to CVD Risk Prediction",
                 color='white', fontsize=12, pad=14)

    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "shap_plot.png"),
                bbox_inches="tight", dpi=110, facecolor='#101e2e')
    plt.close("all")
