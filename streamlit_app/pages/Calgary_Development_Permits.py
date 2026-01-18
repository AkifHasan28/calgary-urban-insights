import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine

# Streamlit page config

st.set_page_config(
    page_title="Calgary Development Permits",
    page_icon="🏗️",
    layout="wide",
)

st.markdown(
    "<h1 style='font-size: 38px;'>🏗️ Calgary Development Permits</h1>",
    unsafe_allow_html=True,
)
st.write(
    "This page visualizes development permits across Calgary — "
    "showing long-term trends, the most active communities, "
    "and where permits are being issued geographically."
)


# Database connection
# If you ever change your MySQL password, update it here.

ENGINE = create_engine(
    "mysql+pymysql://root:akif28102003@localhost/project_db",
    pool_pre_ping=True,
)


# Data loading

@st.cache_data(show_spinner=True)
def load_permits():
    """
    Load development permits from MySQL and prepare basic columns.
    Only uses columns that actually exist in the table.
    """
    query = """
        SELECT
            permit_id,
            community,
            community_code,
            issue_date,
            permit_class,
            applicant,
            description,
            lat,
            lon
        FROM development_permits;
    """

    df = pd.read_sql(query, ENGINE)

    # Parse dates and extract year
    df["issue_date"] = pd.to_datetime(df["issue_date"], errors="coerce")
    df = df.dropna(subset=["issue_date"])
    df["year"] = df["issue_date"].dt.year

    # Normalise text columns a bit
    df["community"] = df["community"].str.title()
    df["permit_class"] = df["permit_class"].fillna("Unknown")

    return df


df = load_permits()

# Sidebar filters

st.sidebar.header("Filters")

years = sorted(df["year"].unique())
year_options = ["All"] + years
selected_year = st.sidebar.selectbox("Year", year_options, index=year_options.index(2025) if 2025 in years else 0)

permit_classes = sorted(df["permit_class"].unique())
permit_class_options = ["All"] + permit_classes
selected_class = st.sidebar.selectbox("Permit class", permit_class_options, index=0)

# Apply filters
df_filtered = df.copy()
if selected_year != "All":
    df_filtered = df_filtered[df_filtered["year"] == selected_year]
if selected_class != "All":
    df_filtered = df_filtered[df_filtered["permit_class"] == selected_class]

if df_filtered.empty:
    st.warning("No permits match the current filters. Try relaxing them.")
    st.stop()

# KPI cards

total_permits = len(df_filtered)

# Most active community (within current filters)
community_counts = df_filtered["community"].value_counts()
top_community = community_counts.idxmax()
top_community_count = community_counts.max()

# Most common permit class (within current filters)
class_counts = df_filtered["permit_class"].value_counts()
top_class = class_counts.idxmax()
top_class_count = class_counts.max()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Permits in selection", f"{total_permits:,}")

with col2:
    st.metric("Most active community", top_community, f"{top_community_count} permits")

with col3:
    st.metric("Most common permit class", top_class, f"{top_class_count} permits")

st.markdown("---")

# Permits per year (all data)

st.subheader("Permits per Year (All Data)")

per_year = (
    df[df["year"] >= 1960]
    .groupby("year")["permit_id"]
    .count()
    .reset_index(name="permits")
    .sort_values("year")
)


fig_year = px.line(
    per_year,
    x="year",
    y="permits",
    markers=True,
    labels={"year": "Year", "permits": "Number of permits"},
    height=350,
)
fig_year.update_layout(margin=dict(l=20, r=20, t=30, b=20))
st.plotly_chart(fig_year, use_container_width=True)

st.markdown("---")

# Top communities for current selection

st.subheader("Top Communities (current filters)")

top_comm = (
    df_filtered.groupby("community")["permit_id"]
    .count()
    .reset_index(name="permits")
    .sort_values("permits", ascending=False)
    .head(10)
)

fig_top = px.bar(
    top_comm,
    x="permits",
    y="community",
    orientation="h",
    labels={"permits": "Permits", "community": "Community"},
    height=350,
)
fig_top.update_layout(margin=dict(l=20, r=20, t=30, b=20))
st.plotly_chart(fig_top, use_container_width=True)

st.markdown("---")

# Map of permit locations (sampled)

st.subheader("Permit Locations (sampled)")

df_map = df_filtered.dropna(subset=["lat", "lon"])

# If there are a lot of points, take a reasonable sample for performance
if len(df_map) > 1000:
    df_map = df_map.sample(1000, random_state=42)

if df_map.empty:
    st.info("There are no permits with valid coordinates for the current filters.")
else:
    # st.map works without any API keys and is very robust
    st.map(df_map[["lat", "lon"]])
    st.caption(f"Showing {len(df_map)} permits with valid coordinates (sampled if large).")