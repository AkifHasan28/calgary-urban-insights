import streamlit as st
import pandas as pd
from pathlib import Path
import plotly.express as px
from sqlalchemy import create_engine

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

# Connect to MySQL database ------------------------------------
# (UPDATE PASSWORD IF YOUR ROOT PW CHANGES)
engine = create_engine("mysql+pymysql://root:zxcvbnm@localhost/project_db")

# --------------------------------------------------------------
# LOAD DATA FROM DATABASE INSTEAD OF CSV
# --------------------------------------------------------------

query = """
SELECT 
    ward_id AS Ward,
    households_total AS total_households,
    k200_plus AS high_income_200k
FROM household_income
WHERE year = 2016
ORDER BY ward_id;
"""

df_preview = pd.read_sql(query, engine)

# --------------------------------------------------------------
# FIGURES FOLDER (still using pre-generated PNGs)
# --------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[2]
FIGURES = BASE_DIR / "figures"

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

# --------------------------------------------------------------
# Ward-level summary table (now SQL-based)
# --------------------------------------------------------------

df_preview["share_200k_plus"] = df_preview["high_income_200k"] / df_preview["total_households"]

summary = (
    df_preview[["Ward", "total_households", "share_200k_plus"]]
        .rename(columns={
            "total_households": "Total Households"
        })
        .sort_values("share_200k_plus", ascending=False)
)

summary["Share of Households ≥ $200k"] = (
    summary["share_200k_plus"] * 100
).round(2)

summary = summary.drop(columns=["share_200k_plus"])

st.header("Ward-Level Income Summary")
st.dataframe(summary, use_container_width=True)
