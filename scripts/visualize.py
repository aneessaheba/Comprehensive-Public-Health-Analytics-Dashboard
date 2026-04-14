"""
visualize.py
Generates charts from cleaned CDC PLACES data and saves them to docs/charts/.

Charts produced:
  1. top_diabetes_counties.png  — Top 10 counties by diabetes prevalence (bar)
  2. obesity_diabetes_scatter.png — Obesity vs diabetes correlation (scatter + trend)
  3. regional_diabetes.png      — Average diabetes prevalence by US region (bar)
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.join(os.path.dirname(__file__), "..")
PLACES_CSV = os.path.join(BASE_DIR, "data", "cleaned", "cdc_places_clean.csv")
CHARTS_DIR = os.path.join(BASE_DIR, "docs", "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

# ── Style ──────────────────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
ACCENT   = "#2E86AB"
ACCENT2  = "#E84855"
REGIONAL_PALETTE = "Blues_r"

# ── Load ───────────────────────────────────────────────────────────────────────
print("=" * 60)
print("Loading cleaned CDC PLACES data …")
df = pd.read_csv(PLACES_CSV, low_memory=False)
df["Data_Value"] = pd.to_numeric(df["Data_Value"], errors="coerce")
print(f"  {len(df):,} rows loaded")

df_diabetes = df[df["MeasureId"] == "DIABETES"].copy()
df_obesity  = df[df["MeasureId"] == "OBESITY"].copy()

# ── State → Region mapping (mirrors analyze.py) ────────────────────────────────
STATE_REGIONS = {
    "West Virginia": "Appalachian", "Kentucky": "Appalachian",
    "Tennessee": "Appalachian",     "Virginia": "Appalachian",
    "Pennsylvania": "Appalachian",  "Ohio": "Appalachian",
    "Maryland": "Appalachian",      "North Carolina": "Appalachian",
    "South Carolina": "Appalachian","Georgia": "Appalachian",
    "Alabama": "Appalachian",       "Mississippi": "Appalachian",
    "New York": "Appalachian",
    "Florida": "Southeast",   "Louisiana": "Southeast",
    "Arkansas": "Southeast",  "Oklahoma": "Southeast",
    "Texas": "Southeast",
    "Illinois": "Midwest",   "Indiana": "Midwest",
    "Michigan": "Midwest",   "Wisconsin": "Midwest",
    "Minnesota": "Midwest",  "Iowa": "Midwest",
    "Missouri": "Midwest",   "North Dakota": "Midwest",
    "South Dakota": "Midwest","Nebraska": "Midwest",
    "Kansas": "Midwest",
    "Arizona": "Southwest",  "New Mexico": "Southwest",
    "Nevada": "Southwest",   "Utah": "Southwest",
    "Colorado": "Southwest",
    "California": "Pacific", "Oregon": "Pacific",
    "Washington": "Pacific", "Alaska": "Pacific",
    "Hawaii": "Pacific",
    "Maine": "Northeast",         "New Hampshire": "Northeast",
    "Vermont": "Northeast",       "Massachusetts": "Northeast",
    "Rhode Island": "Northeast",  "Connecticut": "Northeast",
    "New Jersey": "Northeast",    "Delaware": "Northeast",
    "Montana": "Midwest",    "Idaho": "Midwest",
    "Wyoming": "Midwest",    "District of Columbia": "Northeast",
}

# ── Chart 1: Top 10 counties by diabetes prevalence ───────────────────────────
print("\n[1/3] Top-10 diabetes counties chart …")

top10 = (
    df_diabetes
    .groupby(["LocationID", "LocationName", "StateDesc"])["Data_Value"]
    .mean()
    .reset_index()
    .sort_values("Data_Value", ascending=False)
    .head(10)
)
top10["Label"] = top10["LocationName"] + "\n(" + top10["StateDesc"].str[:2] + ")"

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(
    top10["Label"][::-1],
    top10["Data_Value"][::-1],
    color=ACCENT, edgecolor="white", linewidth=0.6
)
for bar, val in zip(bars, top10["Data_Value"][::-1]):
    ax.text(
        bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
        f"{val:.1f}%", va="center", fontsize=10
    )
ax.set_xlabel("Age-Adjusted Diabetes Prevalence (%)", labelpad=8)
ax.set_title("Top 10 US Counties by Diabetes Prevalence\n(CDC PLACES 2025, Age-Adjusted)", fontsize=13, fontweight="bold")
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.set_xlim(0, top10["Data_Value"].max() + 3)
sns.despine(left=True, bottom=False)
plt.tight_layout()
out1 = os.path.join(CHARTS_DIR, "top_diabetes_counties.png")
fig.savefig(out1, dpi=150, bbox_inches="tight")
plt.close(fig)
print(f"  Saved → {out1}")

# ── Chart 2: Obesity–Diabetes scatter + trend line ────────────────────────────
print("\n[2/3] Obesity–diabetes scatter chart …")

diab_avg = (
    df_diabetes.groupby("LocationID")["Data_Value"].mean()
    .reset_index().rename(columns={"Data_Value": "diabetes_pct"})
)
obes_avg = (
    df_obesity.groupby("LocationID")["Data_Value"].mean()
    .reset_index().rename(columns={"Data_Value": "obesity_pct"})
)
merged = pd.merge(diab_avg, obes_avg, on="LocationID").dropna()

slope, intercept, r, p_value, _ = stats.linregress(merged["obesity_pct"], merged["diabetes_pct"])
r_squared = r ** 2
x_line = np.linspace(merged["obesity_pct"].min(), merged["obesity_pct"].max(), 200)
y_line = slope * x_line + intercept

fig, ax = plt.subplots(figsize=(9, 7))
ax.scatter(
    merged["obesity_pct"], merged["diabetes_pct"],
    alpha=0.35, s=20, color=ACCENT, linewidths=0
)
ax.plot(x_line, y_line, color=ACCENT2, linewidth=2, label=f"Trend line  (R² = {r_squared:.2f})")
ax.set_xlabel("Obesity Prevalence (%, age-adjusted)", labelpad=8)
ax.set_ylabel("Diabetes Prevalence (%, age-adjusted)", labelpad=8)
ax.set_title("Obesity vs. Diabetes Prevalence — US Counties\n(CDC PLACES 2025)", fontsize=13, fontweight="bold")
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.legend(fontsize=11)
ax.annotate(
    f"n = {len(merged):,} counties\nPearson r = {r:.3f}",
    xy=(0.04, 0.93), xycoords="axes fraction",
    fontsize=10, va="top",
    bbox=dict(boxstyle="round,pad=0.4", facecolor="white", alpha=0.7)
)
sns.despine()
plt.tight_layout()
out2 = os.path.join(CHARTS_DIR, "obesity_diabetes_scatter.png")
fig.savefig(out2, dpi=150, bbox_inches="tight")
plt.close(fig)
print(f"  Saved → {out2}")

# ── Chart 3: Regional diabetes averages ───────────────────────────────────────
print("\n[3/3] Regional diabetes averages chart …")

df_diabetes["Region"] = df_diabetes["StateDesc"].map(STATE_REGIONS).fillna("Other")
regional = (
    df_diabetes
    .groupby("Region")["Data_Value"]
    .agg(mean="mean", sem=lambda x: x.std() / np.sqrt(len(x)))
    .reset_index()
    .sort_values("mean", ascending=False)
)

palette = sns.color_palette(REGIONAL_PALETTE, n_colors=len(regional))
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(
    regional["Region"], regional["mean"],
    color=palette, edgecolor="white", linewidth=0.6,
    yerr=regional["sem"], capsize=4, error_kw={"ecolor": "#555", "linewidth": 1.2}
)
for bar, val in zip(bars, regional["mean"]):
    ax.text(
        bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
        f"{val:.1f}%", ha="center", va="bottom", fontsize=10
    )
ax.set_ylabel("Avg Age-Adjusted Diabetes Prevalence (%)", labelpad=8)
ax.set_title("Average Diabetes Prevalence by US Region\n(CDC PLACES 2025, ± SEM)", fontsize=13, fontweight="bold")
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.set_ylim(0, regional["mean"].max() + 2)
sns.despine()
plt.tight_layout()
out3 = os.path.join(CHARTS_DIR, "regional_diabetes.png")
fig.savefig(out3, dpi=150, bbox_inches="tight")
plt.close(fig)
print(f"  Saved → {out3}")

# ── Done ───────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Charts saved to docs/charts/:")
for name in ["top_diabetes_counties.png", "obesity_diabetes_scatter.png", "regional_diabetes.png"]:
    print(f"  {name}")
print("=" * 60)
print("Visualization complete.")
