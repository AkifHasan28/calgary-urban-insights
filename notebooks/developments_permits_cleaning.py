import pandas as pd
from pathlib import Path


# ---------- helper utilities ----------

def first_existing(df, candidates, required=True):
    """
    Return the name of the first column from `candidates` that exists in df.
    If `required` is True and none are found, raise a KeyError with a clear message.
    """
    for c in candidates:
        if c in df.columns:
            return c
    if required:
        raise KeyError(f"None of these columns were found in CSV: {candidates}")
    return None


def split_category(cat: str):
    if not isinstance(cat, str) or not cat.strip():
        return None

    parts = [p.strip() for p in cat.split("-") if p.strip()]
    if not parts:
        return None

    permit_class = parts[0]
    return permit_class


# ---------- paths ----------

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data_raw" / "Development_Permits_raw.csv"
OUT_PATH = ROOT / "data_clean" / "development_permits_clean.csv"

print(f"Loading raw CSV from: {RAW_PATH}")

# ---------- load raw CSV ----------

df = pd.read_csv(RAW_PATH, low_memory=False)

# ---------- figure out actual column names ----------

permit_num_col   = first_existing(df, ["PermitNum", "PERMITNUM", "Permit_Num"])
decision_col     = first_existing(df, ["DecisionDate", "DecisionDat", "Decision_Date"])
release_col      = first_existing(df, ["ReleaseDate", "ReleaseDat", "Release_Date"])
applied_col      = first_existing(df, ["AppliedDate", "AppliedDat", "Applied_Date"], required=False)
category_col     = first_existing(df, ["Category", "CATEGORY"])
description_col  = first_existing(df, ["Description", "DESCRIPTION", "Desc"])
community_col    = first_existing(df, ["Community", "CommunityName", "CommunityNm", "Community_Nm"])
community_code_col = first_existing(df, ["CommunityC", "CommunityCode", "Community_Code"], required=False)
applicant_col    = first_existing(df, ["Applicant", "APPLICANT"], required=False)
lat_col          = first_existing(df, ["Latitude", "LATITUDE"])
lon_col          = first_existing(df, ["Longitude", "LONGITUDE"])

# Treat "issue_date" as the decision date
issue_date_col = decision_col

# ---------- build cleaned dataframe ----------

cols_to_keep = {
    permit_num_col: "permit_id",
    decision_col: "decision_date",
    release_col: "release_date",
    category_col: "category_raw",
    description_col: "desc",
    community_col: "community",
    lat_col: "lat",
    lon_col: "lon",
}

if applied_col is not None:
    cols_to_keep[applied_col] = "applied_date"
if community_code_col is not None:
    cols_to_keep[community_code_col] = "community_code"
if applicant_col is not None:
    cols_to_keep[applicant_col] = "applicant"

df_clean = df[list(cols_to_keep.keys())].rename(columns=cols_to_keep)

# issue_date = decision_date
df_clean["issue_date"] = df_clean["decision_date"]

# ---------- derive permit_class from Category (NO work_type) ----------

permit_classes = []

for cat in df[category_col]:
    p_class = split_category(cat)
    permit_classes.append(p_class)

df_clean["permit_class"] = permit_classes

df_clean["permit_class_desc"] = df[category_col]

# ---------- final column order ----------

ordered_cols = [
    "permit_id",
    "decision_date",
    "release_date",
    "applied_date" if "applied_date" in df_clean.columns else None,
    "issue_date",
    "community",
    "community_code" if "community_code" in df_clean.columns else None,
    "permit_class",
    "permit_class_desc",
    "applicant" if "applicant" in df_clean.columns else None,
    "desc",
    "lat",
    "lon",
]

ordered_cols = [c for c in ordered_cols if c is not None]

df_clean = df_clean[ordered_cols]

# ---------- write cleaned CSV ----------

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df_clean.to_csv(OUT_PATH, index=False)

print(f"Saved cleaned CSV to: {OUT_PATH}")
print("Rows in cleaned file:", len(df_clean))
