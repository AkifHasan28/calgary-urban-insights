import pandas as pd
import streamlit as st
import altair as alt
import plotly.express as px
from sqlalchemy import create_engine, text

# ----------------- Page setup -----------------
st.set_page_config(
    page_title="Development Permits",
    page_icon="📄",
    layout="wide"
)

alt.themes.enable("dark")

st.markdown(
    """
    <h1 style="font-family: Inter, Helvetica, Arial; font-size: 32px; color: white;">
        🏗️ Calgary Development Permits
    </h1>
    <p style="color:#aaa;">
        This page explores recent development permits in Calgary — which communities 
        are seeing the most activity, and what kinds of permits are being issued.
    </p>
    """,
    unsafe_allow_html=True,
)

# ----------------- Database connection -----------------
# Use the SAME credentials as in main_database.py
# If you ever change it there, change it here too.
engine = create_engine(
    "mysql+pymysql://root:akif28102003@localhost/project_db",
    echo=False
)

# ----------------- Load data from MySQL -----------------
query = text(
    """
    SELECT 
        permit_id,
        community,
        community_code,
        issue_date,
        permit_class,
        description,
        applicant,
        lat,
        lon
    FROM development_permits
    """
)

df = pd.read_sql(query, engine)

# Basic cleaning
df["issue_date"] = pd.to_datetime(df["issue_date"], errors="coerce")
df = df.dropna(subset=["issue_date"])  # drop rows with no date
df["year"] = df["issue_date"].dt.year

# ----------------- Sidebar filters -----------------
st.sidebar.header("Filters")

years = sorted(df["year"].dropna().unique())
year_choice = st.sidebar.selectbox(
    "Year",
    options=["All"] + years,
    index=len(years)  # default to latest year
)

classes = sorted(df["permit_class"].dropna().unique())
permit_class_choice = st.sidebar.selectbox(
    "Permit class",
    options=["All"] + classes,
    index=0
)

df_filtered = df.copy()

if year_choice != "All":
    df_filtered = df_filtered[df_filtered["year"] == year_choice]

if permit_class_choice != "All":
    df_filtered = df_filtered[df_filtered["permit_class"] == permit_class_choice]

# Guard in case filters empty everything
if df_filtered.empty:
    st.warning("No permits match the current filters. Try relaxing them.")
    st.stop()

# ----------------- KPIs -----------------
total_permits = len(df_filtered)

community_counts = df_filtered["community"].value_counts(dropna=True)
top_community = community_counts.index[0] if not community_counts.empty else "N/A"
top_community_count = community_counts.iloc[0] if not community_counts.empty else 0

class_counts = df_filtered["permit_class"].value_counts(dropna=True)
top_class = class_counts.index[0] if not class_counts.empty else "N/A"
top_class_count = class_counts.iloc[0] if not class_counts.empty else 0

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Permits in selection", f"{total_permits:,}")

with col2:
    st.metric("Most active community", top_community, f"{top_community_count:,} permits")

with col3:
    st.metric("Most common permit class", top_class, f"{top_class_count:,} permits")

st.markdown("---")

# ----------------- Charts -----------------
left_col, right_col = st.columns((2, 1))

# 1) Permits over time (all years, not just filtered year)
with left_col:
    st.subheader("Permits per Year (All Data)")

    yearly = (
        df.groupby("year")["permit_id"]
        .count()
        .reset_index(name="num_permits")
        .sort_values("year")
    )

    line_chart = (
        alt.Chart(yearly)
        .mark_line(point=True)
        .encode(
            x=alt.X("year:O", title="Year"),
            y=alt.Y("num_permits:Q", title="Number of permits"),
            tooltip=["year", "num_permits"],
        )
        .properties(height=300)
    )

    st.altair_chart(line_chart, use_container_width=True)

# 2) Top communities (within filtered selection)
with right_col:
    st.subheader("Top Communities (current filters)")

    top_comm = (
        df_filtered.groupby("community")["permit_id"]
        .count()
        .reset_index(name="num_permits")
        .sort_values("num_permits", ascending=False)
        .head(10)
    )

    bar_chart = (
        alt.Chart(top_comm)
        .mark_bar()
        .encode(
            x=alt.X("num_permits:Q", title="Permits"),
            y=alt.Y("community:N", sort="-x", title="Community"),
            tooltip=["community", "num_permits"],
        )
        .properties(height=300)
    )

    st.altair_chart(bar_chart, use_container_width=True)

st.markdown("---")

# ----------------- Map of permits -----------------
st.subheader("Permit Locations (sampled)")

# Only rows with lat/lon
geo = df_filtered.dropna(subset=["lat", "lon"])

# To keep the map responsive, sample if huge
max_points = 3000
if len(geo) > max_points:
    geo_sample = geo.sample(max_points, random_state=0)
else:
    geo_sample = geo

if geo_sample.empty:
    st.info("No latitude/longitude data available for the current filters.")
else:
    map_fig = px.scatter_mapbox(
        geo_sample,
        lat="lat",
        lon="lon",
        color="permit_class",
        hover_name="community",
        hover_data={
            "permit_id": True,
            "issue_date": True,
            "description": True,
            "lat": False,
            "lon": False,
        },
        zoom=9,
        height=500,
        mapbox_style="carto-positron",  # no token required
    )

    st.plotly_chart(map_fig, use_container_width=True)
