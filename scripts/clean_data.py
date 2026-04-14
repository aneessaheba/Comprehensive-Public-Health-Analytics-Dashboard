"""
clean_data.py
Cleans CDC PLACES and CDC BRFSS datasets and saves results to data/cleaned/.
"""

import os
import re
import pandas as pd

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.join(os.path.dirname(__file__), "..")
RAW_DIR     = os.path.join(BASE_DIR, "data", "raw")
CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")
os.makedirs(CLEANED_DIR, exist_ok=True)

# ── 1. CDC PLACES ──────────────────────────────────────────────────────────────
print("=" * 60)
print("Cleaning CDC PLACES data …")
places_raw = os.path.join(RAW_DIR, "cdc_places.csv")
df_places  = pd.read_csv(places_raw, low_memory=False)

# Filter to age-adjusted rows only
df_places = df_places[
    df_places["data_value_type"].str.lower().str.strip() == "age-adjusted prevalence"
].copy()

# Zero-pad FIPS to 5 digits
df_places["locationid"] = (
    df_places["locationid"]
    .astype(str)
    .str.strip()
    .str.zfill(5)
)

# Keep only required columns (case-insensitive match)
keep_cols_map = {
    "locationid":      "LocationID",
    "locationname":    "LocationName",
    "statedesc":       "StateDesc",
    "category":        "Category",
    "measureid":       "MeasureId",
    "measure":         "Measure",
    "data_value":      "Data_Value",
    "data_value_type": "Data_Value_Type",
    "year":            "Year",
}
df_places = df_places[[c for c in keep_cols_map]].rename(columns=keep_cols_map)

out_places = os.path.join(CLEANED_DIR, "cdc_places_clean.csv")
df_places.to_csv(out_places, index=False)

unique_counties  = df_places["LocationID"].nunique()
unique_measures  = df_places["MeasureId"].nunique()
print(f"  Rows saved        : {len(df_places):,}")
print(f"  Unique counties   : {unique_counties:,}")
print(f"  Unique measures   : {unique_measures}")
print(f"  Saved → {out_places}")

# ── 2. CDC BRFSS ───────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Cleaning CDC BRFSS Sleep data …")
brfss_raw = os.path.join(RAW_DIR, "cdc_brfss.csv")
df_brfss  = pd.read_csv(brfss_raw, low_memory=False)

# Standardise column names to snake_case
def to_snake(name: str) -> str:
    name = re.sub(r"[\s\-]+", "_", name.strip().lower())
    name = re.sub(r"[^a-z0-9_]", "", name)
    return name

df_brfss.columns = [to_snake(c) for c in df_brfss.columns]

# Drop rows that are entirely null
df_brfss.dropna(how="all", inplace=True)

out_brfss = os.path.join(CLEANED_DIR, "cdc_brfss_clean.csv")
df_brfss.to_csv(out_brfss, index=False)

print(f"  Rows saved        : {len(df_brfss):,}")
print(f"  Columns           : {list(df_brfss.columns)}")
print(f"  Saved → {out_brfss}")

# ── 3. Summary ─────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("CLEANING SUMMARY")
print("=" * 60)
print(f"  cdc_places_clean.csv  → {len(df_places):,} rows | "
      f"{unique_counties} counties | {unique_measures} measures")
print(f"  cdc_brfss_clean.csv   → {len(df_brfss):,} rows")
print("=" * 60)
print("Cleaning phase complete.")
