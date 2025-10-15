
from pathlib import Path  # This gives tools to use for path handling
import pandas as pd  # For reading csv files and basic dataframe
import numpy as np
import matplotlib.pyplot as plt   # new: for charts

SAVE_INTERIM = False  # keep False (only final CSV + graphs)
SAVE_XLSX = False     # set True if you want the formatted Excel file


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
def part3_add_percents_and_median(out: pd.DataFrame, bracket_cols: list) -> tuple[pd.DataFrame, str | None]:
    # make percent columns for each income bracket
    for c in bracket_cols:
        out[f"pct_{c}"] = out[c] / out["households_total"]   # share in each bracket

    # get low/high for each bracket from the text
    def parse_bounds(name: str):
        s = name.replace(",", "").replace("$", "").lower()
        if s.startswith("under "):
            hi = float(s.split("under ")[1].split()[0]);  return (0.0, hi)
        if " to " in s:
            a, b = s.split(" to ");  return (float(a.strip()), float(b.strip()))
        if "and over" in s or "+" in s or "plus" in s:
            digits = "".join(ch for ch in s if ch.isdigit())
            lo = float(digits) if digits else 0.0
            return (lo, None)
        return (None, None)

    edges = [parse_bounds(c) for c in bracket_cols]  # (low, high) per bracket

    # estimate median income from grouped counts
    def est_median(row):
        counts = np.array([row[c] for c in bracket_cols], dtype=float)
        total = row["households_total"]
        if not np.isfinite(total) or total <= 0: return np.nan
        if not np.isfinite(counts).any(): return np.nan
        cum = np.nancumsum(counts)                # cumulative counts
        half = 0.5 * total                        # 50% point
        idx = int(np.searchsorted(cum, half))     # which bin has the median
        idx = min(idx, len(counts) - 1)
        lo, hi = edges[idx]
        if hi is None: hi = 225000.0              # open top bin cap
        if lo is None: lo = 0.0
        before = cum[idx-1] if idx > 0 else 0.0
        bin_cnt = counts[idx] if np.isfinite(counts[idx]) else 0.0
        if bin_cnt <= 0:
            return 0.5 * (lo + hi)                # fallback to bin midpoint
        frac = float(np.clip((half - before) / bin_cnt, 0.0, 1.0))
        return lo + frac * (hi - lo)

    out["est_median_income"] = out.apply(est_median, axis=1)  # add the median estimate

    # find the ≥$200k percent column if it exists
    hi_pct_col = None
    for c in out.columns:
        if c.startswith("pct_") and ("200,000" in c or "200000" in c):
            hi_pct_col = c; break

    # save tidy csv with counts + percents + median
    tidy_cols = ["geo", "year", "households_total", "est_median_income"] \
                + bracket_cols + [f"pct_{c}" for c in bracket_cols]
    tidy = out[tidy_cols].copy()
    tidy.to_csv(CLEAN / "household_income_by_ward_clean.csv", index=False)
    print("Saved:", CLEAN / "household_income_by_ward_clean.csv")

    # small checks
    print("rows:", len(tidy))
    print("non-null medians:", tidy["est_median_income"].notna().sum())
    pct_cols = [c for c in tidy.columns if c.startswith("pct_")]
    if pct_cols:
        tidy["pct_sum"] = tidy[pct_cols].sum(axis=1, min_count=1)
        print(tidy[["geo", "households_total", "pct_sum"]].head())  # should be close to 1.0

    return tidy, hi_pct_col

# --- Part 4: make graphs (and optional Excel) ---

def part4_make_charts(tidy: pd.DataFrame, hi_pct_col: str | None) -> None:
    # bar chart: estimated median income by ward
    plot_df = tidy[tidy["est_median_income"].notna()].sort_values("est_median_income")
    if len(plot_df) > 0:
        ax = plot_df.plot(x="geo", y="est_median_income", kind="bar", legend=False)
        ax.set_title("Estimated Median Household Income by Geography (2016)")
        ax.set_xlabel("Geography"); ax.set_ylabel("Estimated Median Income (CAD)")
        plt.xticks(rotation=45, ha="right"); plt.tight_layout()
        (FIGS / "income_est_median_by_geo.png").parent.mkdir(exist_ok=True)
        plt.savefig(FIGS / "income_est_median_by_geo.png", dpi=200); plt.close()
        print("Saved:", FIGS / "income_est_median_by_geo.png")

    # bar chart: share ≥ $200k if column exists
    if hi_pct_col and hi_pct_col in tidy.columns:
        plot2 = tidy[tidy[hi_pct_col].notna()].sort_values(hi_pct_col)
        if len(plot2) > 0:
            ax = plot2.plot(x="geo", y=hi_pct_col, kind="bar", legend=False)
            ax.set_title("Share of Households ≥ $200k (2016)")
            ax.set_xlabel("Geography"); ax.set_ylabel("Share of Households")
            plt.xticks(rotation=45, ha="right"); plt.tight_layout()
            plt.savefig(FIGS / "share_200k_plus_by_geo.png", dpi=200); plt.close()
            print("Saved:", FIGS / "share_200k_plus_by_geo.png")

def part4_save_excel(tidy: pd.DataFrame, hi_pct_col: str | None) -> None:
    # optional: formatted Excel (off by default)
    from openpyxl.styles import Font, Alignment, PatternFill
    from openpyxl.utils import get_column_letter
    xlsx_path = CLEAN / "household_income_by_ward_clean.xlsx"

    # make a simple copy for Excel
    tidy.to_excel(xlsx_path, index=False, sheet_name="Cleaned")

    # light formatting
    from openpyxl import load_workbook
    wb = load_workbook(xlsx_path); ws = wb["Cleaned"]

    # header bold + grey
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(vertical="center")
        cell.fill = PatternFill(start_color="FFF2F2F2", end_color="FFF2F2F2", fill_type="solid")

    # freeze header + filters
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    # rough column widths
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col[:300]:
            val = "" if cell.value is None else str(cell.value)
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = min(max(10, max_len + 2), 40)

    wb.save(xlsx_path)
    print("Saved (optional):", xlsx_path)



if __name__ == "__main__":  # run parts in order: part 1 -> part 2 -> part 3 -> part 4
    main()  # keep your preview + header printouts

    # part 2
    df_raw = load_raw(SRC)
    _out, _brackets = part2_clean_counts(df_raw)

    # optional: do not save the counts-only CSV unless flag is True
    if not SAVE_INTERIM:
        try:
            interim = CLEAN / "household_income_by_ward_counts.csv"
            if interim.exists():
                interim.unlink()
        except Exception:
            pass

    # part 3
    _tidy, _hi_pct_col = part3_add_percents_and_median(_out.copy(), _brackets)

    # part 4: graphs
    part4_make_charts(_tidy.copy(), _hi_pct_col)

    # optional Excel (off by default)
    if SAVE_XLSX:
        part4_save_excel(_tidy.copy(), _hi_pct_col)

