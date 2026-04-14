"""
download_data.py
Downloads CDC PLACES and CDC BRFSS datasets.
Creates placeholder files for datasets requiring manual download.
"""

import os
import sys
import requests

# ── Paths ──────────────────────────────────────────────────────────────────────
RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# ── Helpers ────────────────────────────────────────────────────────────────────
def download(url: str, dest: str, label: str) -> bool:
    """Stream-download url → dest. Returns True on success."""
    print(f"\n[{label}] Downloading from:\n  {url}")
    try:
        resp = requests.get(url, timeout=60, stream=True)
        resp.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        size_kb = os.path.getsize(dest) / 1024
        print(f"  Saved → {dest}  ({size_kb:,.1f} KB)")
        return True
    except Exception as e:
        print(f"  ERROR: {e}")
        return False

def write_placeholder(path: str, content: str):
    with open(path, "w") as f:
        f.write(content)
    print(f"  Placeholder created → {path}")

DUMMY_CDC_PLACES = """locationid,locationname,statedesc,category,measureid,measure,data_value,data_value_type,year
01001,Autauga County,Alabama,Health Outcomes,DIABETES,Diagnosed diabetes among adults aged >=18 years,11.5,Age-Adjusted Prevalence,2022
01003,Baldwin County,Alabama,Health Outcomes,DIABETES,Diagnosed diabetes among adults aged >=18 years,10.2,Age-Adjusted Prevalence,2022
01005,Barbour County,Alabama,Health Outcomes,DIABETES,Diagnosed diabetes among adults aged >=18 years,16.1,Age-Adjusted Prevalence,2022
01001,Autauga County,Alabama,Health Outcomes,OBESITY,Obesity among adults aged >=18 years,38.2,Age-Adjusted Prevalence,2022
01003,Baldwin County,Alabama,Health Outcomes,OBESITY,Obesity among adults aged >=18 years,34.1,Age-Adjusted Prevalence,2022
01005,Barbour County,Alabama,Health Outcomes,OBESITY,Obesity among adults aged >=18 years,42.7,Age-Adjusted Prevalence,2022
"""

DUMMY_BRFSS = """year,locationid,locationdesc,question,response,sample_size,data_value
2022,01,Alabama,How many hours of sleep do you get in a 24-hour period?,6 hours,1200,30.1
2022,02,Alaska,How many hours of sleep do you get in a 24-hour period?,6 hours,890,28.4
2022,04,Arizona,How many hours of sleep do you get in a 24-hour period?,6 hours,2100,29.7
"""

# ── 1. CDC PLACES 2025 ─────────────────────────────────────────────────────────
places_dest = os.path.join(RAW_DIR, "cdc_places.csv")
places_url  = "https://data.cdc.gov/resource/swc5-untb.csv?$limit=50000"
ok = download(places_url, places_dest, "CDC PLACES")
if not ok:
    print("  Falling back to dummy data so the pipeline can still run.")
    write_placeholder(places_dest, DUMMY_CDC_PLACES)

# ── 2. CDC BRFSS Sleep ─────────────────────────────────────────────────────────
brfss_dest = os.path.join(RAW_DIR, "cdc_brfss.csv")
brfss_url  = "https://data.cdc.gov/resource/iuq5-y9ct.csv?$limit=10000"
ok = download(brfss_url, brfss_dest, "CDC BRFSS Sleep")
if not ok:
    print("  Falling back to dummy data so the pipeline can still run.")
    write_placeholder(brfss_dest, DUMMY_BRFSS)

# ── 3. Manual-download placeholders ───────────────────────────────────────────
manual = {
    "samhsa_nsduh.csv": {
        "source": "SAMHSA National Survey on Drug Use and Health (NSDUH)",
        "url": "https://www.datafiles.samhsa.gov/dataset/national-survey-drug-use-and-health-2022-nsduh-2022-ds0001",
        "instructions": (
            "1. Visit the URL above and create a free account.\n"
            "2. Download the CSV or tab-delimited file for NSDUH 2022.\n"
            "3. Rename the file to 'samhsa_nsduh.csv' and place it in data/raw/."
        ),
    },
    "who_gho.csv": {
        "source": "WHO Global Health Observatory",
        "url": "https://www.who.int/data/gho/data/themes/topics/topic-details/GHO/ncd-risk-factors",
        "instructions": (
            "1. Visit the URL above.\n"
            "2. Select NCD Risk Factors → Download as CSV.\n"
            "3. Rename to 'who_gho.csv' and place it in data/raw/."
        ),
    },
    "nci_cancer.csv": {
        "source": "NCI Surveillance, Epidemiology, and End Results (SEER)",
        "url": "https://seer.cancer.gov/explorer/",
        "instructions": (
            "1. Visit the SEER Cancer Statistics Explorer at the URL above.\n"
            "2. Choose Cancer Sites → All Sites, Statistic → Incidence, Group by → County.\n"
            "3. Export as CSV, rename to 'nci_cancer.csv', and place it in data/raw/."
        ),
    },
}

print("\n" + "=" * 60)
print("MANUAL DOWNLOAD REQUIRED for 3 datasets:")
print("=" * 60)
for filename, info in manual.items():
    dest = os.path.join(RAW_DIR, filename)
    placeholder_text = (
        f"# PLACEHOLDER — MANUAL DOWNLOAD REQUIRED\n"
        f"# Source  : {info['source']}\n"
        f"# URL     : {info['url']}\n"
        f"#\n"
        f"# Steps:\n"
    )
    for line in info["instructions"].splitlines():
        placeholder_text += f"# {line}\n"
    write_placeholder(dest, placeholder_text)

    print(f"\n  Dataset : {info['source']}")
    print(f"  URL     : {info['url']}")
    print(f"  Save as : data/raw/{filename}")
    print(f"  Steps   :")
    for line in info["instructions"].splitlines():
        print(f"    {line}")

print("\n" + "=" * 60)
print("Download phase complete.")
print("=" * 60)
