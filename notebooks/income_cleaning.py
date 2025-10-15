
from pathlib import Path  # This gives tools to use for path handling
import pandas as pd  # For reading csv files and basic dataframe
import numpy as np

# file paths
PRJ = Path(__file__).resolve().parents[1]  # the path to the project root
RAW, CLEAN, FIGS = (
    PRJ / "data_raw",
    PRJ / "data_clean",
    PRJ / "figures"  # the folders where the data and outputs go
)
CLEAN.mkdir(exist_ok=True)  # this makes sure that data_clean exists (does nothing if it already exists)
FIGS.mkdir(exist_ok=True)  # this makes sure that figures exists (does nothing if it already exists)

SRC = RAW / "Household_Income_raw.csv"  # Input file path


def load_raw(path: Path) -> pd.DataFrame:
    """Robustly load CSV/XLSX and return a DataFrame."""
    if not path.exists():  # Push an error if the file is missing
        raise FileNotFoundError(f"Raw file not found: {path}")
    if path.suffix.lower() == ".xlsx":  # detect file type by extension
        df = pd.read_excel(path)  # if excel read Excel
    else:
        df = pd.read_csv(path, encoding="utf-8")  # Read CSV otherwise
    return df  # Return the loaded dataframe


def main():
    df = load_raw(SRC)  # loading the raw dataset from /data_raw
    print("Loaded raw file:", SRC.name)  # confirms the name of the file that was loaded
    print("Shape:", df.shape)  # print rows and columns to see the dataset size
    print("First 5 columns:", list(df.columns[:5]))  # looks at a few headers
    print("All columns (count={}):".format(len(df.columns)))  # prints total header count
    for i, c in enumerate(df.columns, 1):  # enumerates all col names
        print(f"{i:>2}. {c}")

    # Save a small preview to help teammates confirm the schema
    preview = df.head(10)  # taking first 10 row as a sample
    preview.to_csv(CLEAN / "household_income_preview.csv", index=False)
    print("\nSaved preview →", CLEAN / "household_income_preview.csv")  # notify where the file was saved


# find ward/community/etc. column
def find_geo_col(df):  # new
    for key in ["ward", "community", "neighbourhood", "neighborhood", "area"]:
        for c in df.columns:
            if key in str(c).lower():
                return c
    return None


# find "total households" column if it exists
def detect_total_col(df):  # new
    cand = [c for c in df.columns if "total" in str(c).lower() and "household" in str(c).lower()]
    return cand[0] if cand else None


# detect income bracket headers (e.g., "$20,000 to $39,999")
def looks_like_bracket(name: str) -> bool:  # new
    s = str(name).lower()
    return ("under " in s) or (" to " in s) or ("and over" in s) or ("+" in s) or ("$" in s)


# clean geography names (spacing/case + a couple fixes)
def clean_geo(x):  # new
    if pd.isna(x):
        return np.nan
    x = " ".join(str(x).strip().split()).title()
    fixes = {"Mckenzie Towne": "McKenzie Towne", "Mckenzie Lake": "McKenzie Lake"}
    return fixes.get(x, x)


# turn bracket strings into numbers
def to_count(x):  # new
    if pd.isna(x):
        return np.nan
    s = str(x).strip()
    if s in {"F", "A", "–", "-", ""} or s.lower() in {"n/a", "na"} or s.startswith("<"):
        return np.nan
    s = s.replace("$", "").replace(",", "").replace("\u2212", "-")
    try:
        return float(s)
    except:
        return np.nan


def part2_clean_counts(df_raw: pd.DataFrame) -> tuple[
    pd.DataFrame, list]:  # new: main step for part 2 (returns out, bracket_cols)
    geo_col = find_geo_col(df_raw)  # find ward/community column
    if not geo_col:
        raise ValueError("No ward/community column found.")

    bracket_cols = [c for c in df_raw.columns if looks_like_bracket(c)]  # get all bracket columns
    if not bracket_cols:
        raise ValueError("No income bracket columns found.")

    tot_col = detect_total_col(df_raw)  # total households (may be None)

    out = df_raw.copy()  # work on a copy
    out.rename(columns={geo_col: "geo"}, inplace=True)  # rename to 'geo'
    out["geo"] = out["geo"].map(clean_geo)  # tidy names
    out["year"] = 2016  # year for this dataset

    # clean every bracket column to numeric
    for c in bracket_cols:
        out[c] = out[c].apply(to_count)

    # compute households_total (use provided total if available)
    if tot_col:
        out.rename(columns={tot_col: "households_total"}, inplace=True)
        out["households_total"] = out["households_total"].apply(to_count)

    # if missing or mostly NaN, sum brackets as total
    if "households_total" not in out.columns or out["households_total"].isna().mean() > 0.2:
        out["households_total"] = out[bracket_cols].sum(axis=1, min_count=1)

    # keep valid rows only
    out = out[
        (~out["geo"].isna()) &
        (out["households_total"].notna()) &
        (out["households_total"] > 0)
        ].copy()

    # save counts only csv (we add percents/median in part 3)
    counts_tidy = out[["geo", "year", "households_total"] + bracket_cols].copy()
    counts_tidy.to_csv(CLEAN / "household_income_by_ward_counts.csv", index=False)
    print("Saved:", CLEAN / "household_income_by_ward_counts.csv")  # where the file was saved

    return out, bracket_cols


if __name__ == "__main__":  # run part 1 then part 2
    main()  # keep your preview + header printouts
    # reload the same raw file for part 2 steps
    df_raw = pd.read_csv(SRC, encoding="utf-8") if SRC.suffix.lower() != ".xlsx" else pd.read_excel(SRC)
    _out, _brackets = part2_clean_counts(df_raw)  # do part 2 steps
