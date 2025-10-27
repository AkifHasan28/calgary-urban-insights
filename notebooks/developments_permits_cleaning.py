from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from textwrap import fill

# Paths
PRJ = Path(__file__).resolve().parents[1]
RAW = PRJ / "data_raw"
CLEAN = PRJ / "data_clean"
FIGS = PRJ / "figures"
CLEAN.mkdir(exist_ok=True)
FIGS.mkdir(exist_ok=True)

SRC = RAW / "Development_Permits_raw.csv"   # file path

# Load
# low_memory = False avoids mixed-type warnings during parsing
df = pd.read_csv(SRC, low_memory=False)
print(f"Loaded: {SRC.name}  shape: {df.shape}")
print("First 20 columns:", list(df.columns[:20]))  # helpful if headers change upstream

# Select & Rename (case-insensitive)
# We map common header variants (City of Calgary exports may differ over time).
want = {
    "permitnum": "permit_id",
    "issuedate": "issue_date",
    "decisiondate": "decision_date",
    "releasedate": "release_date",
    "applieddate": "applied_date",
    "permitclass": "permit_class",
    "category": "permit_class",           # some exports use Category instead of PermitClass
    "workclassgroup": "work_type",
    "description": "desc",
    "communityname": "community",
    "applicantname": "applicant",
    "latitude": "lat",
    "longitude": "lon",
    "location": "location"                # POINT (lon lat); used if lat/lon missing
}
lower_to_orig = {c.lower(): c for c in df.columns}
selected = {}
for k_lower, new_name in want.items():
    if k_lower in lower_to_orig:
        selected[new_name] = lower_to_orig[k_lower]
if not selected:
    raise KeyError("Could not match expected columns. Check printed headers above.")

# Subset to available columns and rename to canonical names
df = df[list(selected.values())].rename(columns={orig: new for new, orig in selected.items()}).copy()

# Clean
# 1) Choose a usable date column (priority: Issued > Decision > Release > Applied)
date_priority = ["issue_date", "decision_date", "release_date", "applied_date"]
date_col = next((c for c in date_priority if c in df.columns), None)
if date_col:
    df["issue_date"] = pd.to_datetime(df[date_col], errors="coerce")
else:
    df["issue_date"] = pd.NaT  # keep column for downstream joins

# 2) Parse LOCATION -> lat/lon if needed (string like "POINT (-113.97 51.05)")
if (("lat" not in df.columns) or ("lon" not in df.columns)) and ("location" in df.columns):
    def parse_point(s: str):
        if not isinstance(s, str) or "POINT" not in s:
            return (np.nan, np.nan)
        try:
            inside = s.split("(")[1].split(")")[0].strip()
            lon_str, lat_str = inside.split()
            return float(lat_str), float(lon_str)  # return (lat, lon)
        except Exception:
            return (np.nan, np.nan)
    latlon = df["location"].apply(parse_point)
    df["lat"] = [t[0] for t in latlon]
    df["lon"] = [t[1] for t in latlon]

# 3) Tidy strings
for col in [c for c in ["permit_id", "permit_class", "work_type", "desc", "community", "applicant"] if c in df.columns]:
    df[col] = df[col].astype(str).str.strip().replace({"": np.nan})

# 4) Numeric coords + prune obvious outliers (approx Calgary bounds)
if "lat" in df.columns: df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
if "lon" in df.columns: df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
if {"lat", "lon"}.issubset(df.columns):
    bad = ~df["lat"].between(50.5, 52.5) | ~df["lon"].between(-115.5, -112.5)
    df.loc[bad, ["lat", "lon"]] = np.nan

# 5) Drop rows missing core fields for prelim summaries
df = df.dropna(subset=["community", "issue_date"]).reset_index(drop=True)

print("After cleaning:", df.shape)
if "permit_class" in df.columns:
    print("Top permit classes:\n", df["permit_class"].value_counts().head(5))
print("Top communities:\n", df["community"].value_counts().head(10))

# ---------------- Summaries -----------------
# by community (simple count)
by_comm = df.groupby("community", as_index=False).size().sort_values("size", ascending=False)
by_comm.to_csv(CLEAN / "permits_by_community.csv", index=False)

# by month (YYYY-MM)
df["year_month"] = df["issue_date"].dt.to_period("M").astype(str)
by_month = df.groupby("year_month", as_index=False).size().sort_values("year_month")
by_month.to_csv(CLEAN / "permits_by_month.csv", index=False)

# ---------------- Save Cleaned -----------------
out_clean = CLEAN / "development_permits_clean.csv"
df.drop(columns=[c for c in ["location", "year_month"] if c in df.columns], errors="ignore").to_csv(out_clean, index=False)
print("Saved cleaned →", out_clean)

# ---------------- Quick Visuals -----------------
# 1) Permits by class (if available)
if "permit_class" in df.columns:
    s = df["permit_class"].replace({"nan": np.nan, "NaN": np.nan, "None": np.nan, "": np.nan})
    if not s.dropna().empty:
        cls_counts = s.dropna().value_counts().head(10).sort_values(ascending=True)

        plt.figure(figsize=(9, 6))  # a bit wider
        ax = cls_counts.plot(kind="barh")

        # wrap long category labels so they fit
        wrapped = [fill(lbl, width=35) for lbl in cls_counts.index]
        ax.set_yticklabels(wrapped)

        plt.title("Top 10 Development Permits by Class")
        plt.xlabel("Count"); plt.ylabel("Permit Class")

        plt.tight_layout()
        plt.subplots_adjust(left=0.38)   # more left margin so text isn't cut
        plt.savefig(FIGS / "development_permits_by_class.png", dpi=200, bbox_inches="tight")
        plt.close()

# 2) Top 10 communities
top10 = by_comm.head(10).sort_values("size")
plt.figure()
plt.barh(top10["community"], top10["size"])
plt.title("Top 10 Communities by Development Permits")
plt.xlabel("Count"); plt.ylabel("Community")
plt.tight_layout()
plt.savefig(FIGS / "development_permits_top10_communities.png", dpi=200)
plt.close()