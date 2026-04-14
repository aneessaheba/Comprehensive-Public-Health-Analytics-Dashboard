# Comprehensive Public Health Analytics Dashboard

> **Health Informatics — Spring 2025 | Midterm Project (65% complete)**

A data pipeline and analytics project that aggregates, cleans, and analyzes public health data from multiple federal sources to identify patterns in chronic disease prevalence, sleep health, and substance use across US counties.

---

## Project Status

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Project setup & folder structure | ✅ Complete |
| 2 | Data download & cleaning pipeline | ✅ Complete |
| 3 | Statistical analysis & findings | ✅ Complete |
| 4 | README & documentation | ✅ Complete |
| 5 | Tableau dashboard (.twb files) | ⬜ Pending — add manually |
| 6 | SAMHSA / WHO / NCI integration | ⬜ Pending — manual download required |

---

## Getting Started

### Prerequisites

- Python 3.9 or higher
- pip

### Install dependencies

```bash
pip install pandas scipy requests numpy
```

### Clone the repository

```bash
git clone https://github.com/aneessaheba/Comprehensive-Public-Health-Analytics-Dashboard.git
cd Comprehensive-Public-Health-Analytics-Dashboard
```

---

## How to Run (in order)

### Step 1 — Download raw data

```bash
python scripts/download_data.py
```

Downloads CDC PLACES and CDC BRFSS directly from the CDC Socrata API.
Creates placeholder files for SAMHSA, WHO, and NCI datasets that require manual download (see instructions printed by the script).

### Step 2 — Clean the data

```bash
python scripts/clean_data.py
```

Filters to age-adjusted prevalence rows, standardizes FIPS codes, cleans column names, and saves cleaned files to `data/cleaned/`.

### Step 3 — Run the analysis

```bash
python scripts/analyze.py
```

Computes top-10 diabetes counties, obesity–diabetes correlation (R²), and regional averages. Saves results to `docs/findings_summary.txt`.

---

## Dataset Sources

| Dataset | Source | URL | File |
|---------|--------|-----|------|
| CDC PLACES 2025 | Centers for Disease Control | [data.cdc.gov](https://data.cdc.gov/resource/swc5-untb.csv) | `data/raw/cdc_places.csv` |
| CDC BRFSS Sleep | Centers for Disease Control | [data.cdc.gov](https://data.cdc.gov/resource/iuq5-y9ct.csv) | `data/raw/cdc_brfss.csv` |
| SAMHSA NSDUH 2022 | SAMHSA | [datafiles.samhsa.gov](https://www.datafiles.samhsa.gov/dataset/national-survey-drug-use-and-health-2022-nsduh-2022-ds0001) | `data/raw/samhsa_nsduh.csv` *(manual)* |
| WHO GHO NCD Risk Factors | World Health Organization | [who.int/data/gho](https://www.who.int/data/gho/data/themes/topics/topic-details/GHO/ncd-risk-factors) | `data/raw/who_gho.csv` *(manual)* |
| NCI SEER Cancer Stats | National Cancer Institute | [seer.cancer.gov](https://seer.cancer.gov/explorer/) | `data/raw/nci_cancer.csv` *(manual)* |

> **Note on .gitignore:** Raw CSV files are excluded from version control to avoid committing large files. Cleaned CSVs in `data/cleaned/` are tracked.

---

## Findings

*Generated from `docs/findings_summary.txt` — last run on CDC PLACES 2025 (Age-Adjusted Prevalence, 24,943 rows, 721 counties, 40 measures).*

### Top 10 Counties by Diabetes Prevalence

| Rank | County | State | Diabetes % |
|------|--------|-------|------------|
| 1 | Bullock County | Alabama | 21.3% |
| 2 | Greene County | Alabama | 21.1% |
| 3 | Perry County | Alabama | 20.5% |
| 4 | Lowndes County | Alabama | 19.4% |
| 5 | Wilcox County | Alabama | 19.1% |
| 6 | Randolph County | Georgia | 18.9% |
| 7 | Macon County | Georgia | 18.5% |
| 8 | Stewart County | Georgia | 18.4% |
| 9 | Hancock County | Georgia | 18.3% |
| 10 | Sumter County | Alabama | 18.2% |

### Obesity–Diabetes Correlation

| Metric | Value |
|--------|-------|
| Pearson r | 0.7934 |
| **R²** | **0.6295** |
| p-value | 1.56 × 10⁻¹³⁷ |
| Counties analysed | 630 |

An R² of **0.63** means that obesity prevalence explains approximately **63% of the variance** in county-level diabetes rates — a statistically significant and clinically meaningful relationship consistent with established evidence.

### Average Diabetes Prevalence by US Region

| Region | Avg % | Median % |
|--------|-------|----------|
| **Appalachian** | 13.50 | 13.30 |
| Southeast | 11.95 | 11.65 |
| Pacific | 10.33 | 10.10 |
| Midwest | 9.99 | 10.00 |
| Southwest | 9.03 | 8.90 |
| Northeast | 9.02 | 8.80 |

The Appalachian region has the highest average diabetes burden — nearly **50% higher** than the Northeast — reflecting known socioeconomic disparities, limited healthcare access, and dietary risk factors in that corridor.

---

## Project Structure

```
health-dashboard/
├── data/
│   ├── raw/           # Downloaded source files (not tracked in git)
│   └── cleaned/       # Processed, analysis-ready CSVs
├── scripts/
│   ├── download_data.py   # Phase 2 — fetch datasets
│   ├── clean_data.py      # Phase 2 — standardize & filter
│   └── analyze.py         # Phase 3 — statistics & findings
├── docs/
│   └── findings_summary.txt
├── README.md
└── .gitignore
```

---

## Tableau Dashboard

Tableau visualization files (`.twb` / `.twbx`) should be added manually to the project root or a `dashboards/` folder. Recommended views:

- County-level choropleth: diabetes prevalence by FIPS
- Scatter plot: obesity % vs. diabetes % (with R² annotation)
- Regional bar chart: average diabetes by region
- Sleep health heatmap (from BRFSS data)

---

## Author

Health Informatics Spring 2025
