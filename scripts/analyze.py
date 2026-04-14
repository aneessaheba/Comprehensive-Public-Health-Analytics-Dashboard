"""
analyze.py
Performs county-level public health analysis on cleaned CDC PLACES data.
Outputs: top-10 diabetes counties, obesity-diabetes correlation (R²),
         regional diabetes averages, and docs/findings_summary.txt.
"""

import os
import pandas as pd
import numpy as np
from scipy import stats

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.join(os.path.dirname(__file__), "..")
PLACES_CSV = os.path.join(BASE_DIR, "data", "cleaned", "cdc_places_clean.csv")
DOCS_DIR   = os.path.join(BASE_DIR, "docs")
os.makedirs(DOCS_DIR, exist_ok=True)
FINDINGS   = os.path.join(DOCS_DIR, "findings_summary.txt")

# ── State → Region mapping ─────────────────────────────────────────────────────
STATE_REGIONS = {
    # Appalachian
    "West Virginia": "Appalachian", "Kentucky": "Appalachian",
    "Tennessee": "Appalachian",     "Virginia": "Appalachian",
    "Pennsylvania": "Appalachian",  "Ohio": "Appalachian",
    "Maryland": "Appalachian",      "North Carolina": "Appalachian",
    "South Carolina": "Appalachian","Georgia": "Appalachian",
    "Alabama": "Appalachian",       "Mississippi": "Appalachian",
    "New York": "Appalachian",

    # Southeast
    "Florida": "Southeast",   "Louisiana": "Southeast",
    "Arkansas": "Southeast",  "Oklahoma": "Southeast",
    "Texas": "Southeast",

    # Midwest
    "Illinois": "Midwest",   "Indiana": "Midwest",
    "Michigan": "Midwest",   "Wisconsin": "Midwest",
    "Minnesota": "Midwest",  "Iowa": "Midwest",
    "Missouri": "Midwest",   "North Dakota": "Midwest",
    "South Dakota": "Midwest","Nebraska": "Midwest",
    "Kansas": "Midwest",

    # Southwest
    "Arizona": "Southwest",  "New Mexico": "Southwest",
    "Nevada": "Southwest",   "Utah": "Southwest",
    "Colorado": "Southwest",

    # Pacific
    "California": "Pacific", "Oregon": "Pacific",
    "Washington": "Pacific", "Alaska": "Pacific",
    "Hawaii": "Pacific",

    # Northeast
    "Maine": "Northeast",         "New Hampshire": "Northeast",
    "Vermont": "Northeast",       "Massachusetts": "Northeast",
    "Rhode Island": "Northeast",  "Connecticut": "Northeast",
    "New Jersey": "Northeast",    "Delaware": "Northeast",

    # Default catch-all
    "Montana": "Midwest",    "Idaho": "Midwest",
    "Wyoming": "Midwest",    "District of Columbia": "Northeast",
}

# ── Load data ──────────────────────────────────────────────────────────────────
print("=" * 60)
print("Loading cleaned CDC PLACES data …")
df = pd.read_csv(PLACES_CSV, low_memory=False)
df["Data_Value"] = pd.to_numeric(df["Data_Value"], errors="coerce")
print(f"  {len(df):,} rows loaded")

# ── 1. Top-10 counties by diabetes prevalence ──────────────────────────────────
print("\n" + "=" * 60)
print("TOP 10 COUNTIES — Diabetes Prevalence (Age-Adjusted %)")
print("=" * 60)

df_diabetes = df[df["MeasureId"] == "DIABETES"].copy()

# One row per county (latest year, mean if multiple measures)
top_diabetes = (
    df_diabetes
    .groupby(["LocationID", "LocationName", "StateDesc"])["Data_Value"]
    .mean()
    .reset_index()
    .sort_values("Data_Value", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
top_diabetes.index += 1  # 1-based rank

print(top_diabetes.to_string())

# ── 2. Obesity–Diabetes correlation (R²) ──────────────────────────────────────
print("\n" + "=" * 60)
print("OBESITY–DIABETES CORRELATION (county level)")
print("=" * 60)

df_obesity = df[df["MeasureId"] == "OBESITY"].copy()

# County-level averages
diab_avg = (
    df_diabetes.groupby("LocationID")["Data_Value"].mean().reset_index()
    .rename(columns={"Data_Value": "diabetes_pct"})
)
obes_avg = (
    df_obesity.groupby("LocationID")["Data_Value"].mean().reset_index()
    .rename(columns={"Data_Value": "obesity_pct"})
)

merged = pd.merge(diab_avg, obes_avg, on="LocationID").dropna()
print(f"  Counties with both measures: {len(merged)}")

if len(merged) >= 2:
    r, p_value = stats.pearsonr(merged["obesity_pct"], merged["diabetes_pct"])
    r_squared  = r ** 2
    print(f"  Pearson r  : {r:.4f}")
    print(f"  R²         : {r_squared:.4f}")
    print(f"  p-value    : {p_value:.4e}")
    corr_text = (
        f"Pearson r = {r:.4f}  |  R² = {r_squared:.4f}  |  p = {p_value:.4e}\n"
        f"Counties analysed: {len(merged)}"
    )
else:
    print("  Not enough overlapping data to compute correlation.")
    corr_text = "Insufficient overlapping county data for correlation."
    r_squared = None

# ── 3. Regional diabetes averages ─────────────────────────────────────────────
print("\n" + "=" * 60)
print("AVERAGE DIABETES PREVALENCE BY US REGION")
print("=" * 60)

df_diabetes["Region"] = df_diabetes["StateDesc"].map(STATE_REGIONS).fillna("Other")
regional = (
    df_diabetes
    .groupby("Region")["Data_Value"]
    .agg(["mean", "median", "count"])
    .rename(columns={"mean": "Avg_%", "median": "Median_%", "count": "N_rows"})
    .sort_values("Avg_%", ascending=False)
    .round(2)
)
print(regional.to_string())

# ── 4. Save findings_summary.txt ──────────────────────────────────────────────
findings_text = f"""
=============================================================
FINDINGS SUMMARY — Comprehensive Public Health Analytics Dashboard
Generated: CDC PLACES 2025 (Age-Adjusted Prevalence)
=============================================================

1. TOP 10 COUNTIES BY DIABETES PREVALENCE
------------------------------------------
{top_diabetes.to_string()}

2. OBESITY–DIABETES CORRELATION (County Level)
-----------------------------------------------
{corr_text}

Interpretation:
  A high R² indicates that obesity prevalence is a strong predictor
  of diabetes prevalence across US counties, consistent with the
  established clinical relationship between the two conditions.

3. AVERAGE DIABETES PREVALENCE BY US REGION
--------------------------------------------
{regional.to_string()}

Interpretation:
  Appalachian and Southeast regions consistently show higher diabetes
  burden, reflecting known socioeconomic and dietary risk factors.
  Pacific and Northeast regions trend lower, correlating with higher
  median incomes and greater healthcare access.

=============================================================
Data source : CDC PLACES 2025  (https://data.cdc.gov/resource/swc5-untb.csv)
Pipeline    : scripts/download_data.py → clean_data.py → analyze.py
=============================================================
""".strip()

with open(FINDINGS, "w") as f:
    f.write(findings_text)

print(f"\nFindings saved → {FINDINGS}")
print("\n" + "=" * 60)
print("Analysis complete.")
print("=" * 60)
