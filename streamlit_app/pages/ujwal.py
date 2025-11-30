import streamlit as st
import pandas as pd
from pathlib import Path
import plotly.express as px
import json

# Page config
st.set_page_config(
    page_title="Household Income by Ward",
    layout="wide"
)

st.title("Household Income Distribution Across Calgary Wards")
st.write(
    "This page explores household income distribution across Calgary wards, "
    "highlighting income disparity and high-income household concentration."
)

# Paths
BASE_DIR = Path(__file__).resolve().parents[2]

DATA_CLEAN = BASE_DIR / "data_clean"
FIGURES = BASE_DIR / "figures"
MAP_PATH = BASE_DIR / "streamlit_app" / "calgary_map2.geojson"

income_path = DATA_CLEAN / "household_income_by_ward_clean.csv"
preview_path = DATA_CLEAN / "household_income_preview.csv"

# Load data
df_preview = pd.read_csv(preview_path)

# Charts
st.header("Estimated Median Household Income by Ward (2016)")
st.image(
    FIGURES / "income_est_median_by_geo.png",
    use_container_width=True
)

st.markdown("**Insights:**")
st.markdown(
    """
    - Median household income varies significantly across Calgary wards.
    - Higher-income wards tend to cluster in specific geographic regions.
    """
)

st.header("Share of Households Earning ≥ $200k (2016)")
st.image(
    FIGURES / "share_200k_plus_by_geo.png",
    use_container_width=True
)

# Ward-level summary table
st.header("Ward-Level Income Summary")

WARD_COL = "Ward"
TOTAL_COL = "Total - Household total income groups in 2015 for private households - 25% sample data"
HIGH_INCOME_COL = "$200,000 and over"

# Clean numeric columns
df_preview[TOTAL_COL] = (
    df_preview[TOTAL_COL]
    .astype(str)
    .str.replace(",", "", regex=False)
    .astype(float)
)

df_preview[HIGH_INCOME_COL] = (
    df_preview[HIGH_INCOME_COL]
    .astype(str)
    .str.replace(",", "", regex=False)
    .astype(float)
)

# Compute share of high-income households
df_preview["share_200k_plus"] = df_preview[HIGH_INCOME_COL] / df_preview[TOTAL_COL]

summary = (
    df_preview[[WARD_COL, TOTAL_COL, "share_200k_plus"]]
        .rename(columns={
            WARD_COL: "Ward",
            TOTAL_COL: "Total Households"
        })
        .sort_values("share_200k_plus", ascending=False)
)

summary["Share of Households ≥ $200k"] = (
    summary["share_200k_plus"] * 100
).round(2)

summary = summary.drop(columns=["share_200k_plus"])

st.dataframe(summary, use_container_width=True)

