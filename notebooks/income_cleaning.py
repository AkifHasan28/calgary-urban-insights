from pathlib import Path    #This gives tools to use for path handling
import pandas as pd         # For reading csv files and basic dataframe

# file paths
PRJ = Path(__file__).resolve().parents[1]   # the path to the project root
RAW, CLEAN, FIGS = (
    PRJ / "data_raw",
    PRJ / "data_clean",
    PRJ / "figures" # the folders where the data and outputs go
)
CLEAN.mkdir(exist_ok=True);  # this makes sure that data_clean exists (does nothing if it already exists)
FIGS.mkdir(exist_ok=True)   # this makes sure that figures exists (does nothing if it already exists)

SRC = RAW / "Household_Income_raw.csv"  # Input file path

def load_raw(path: Path) -> pd.DataFrame:
    """Robustly load CSV/XLSX and return a DataFrame."""
    if not path.exists():   # Push an error if the file is missing
        raise FileNotFoundError(f"Raw file not found: {path}")
    if path.suffix.lower() == ".xlsx":  #detect file type by extension
        df = pd.read_excel(path)    #if excel read Excel
    else:
        df = pd.read_csv(path, encoding="utf-8")    #Read CSV otherwise
    return df   #Return the loaded dataframe

def main():
    df = load_raw(SRC)  #loading the raw dataset from /data_raw
    print("Loaded raw file:", SRC.name)     #confirms the name of the file that was loaded
    print("Shape:", df.shape)   #print rows and columns to see the dataset size
    print("First 5 columns:", list(df.columns[:5])) #looks at a few headers
    print("All columns (count={}):".format(len(df.columns)))# prints total header count
    for i, c in enumerate(df.columns, 1):   #enumerates all col names
        print(f"{i:>2}. {c}")

    # Save a small preview to help teammates confirm the schema
    preview = df.head(10)   #taking first 10 row as a sample
    preview.to_csv(CLEAN / "household_income_preview.csv", index=False)
    print("\nSaved preview →", CLEAN / "household_income_preview.csv")  #notify where the file was saved

if __name__ == "__main__":
    main()

