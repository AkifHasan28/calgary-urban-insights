import json
import warnings
import pandas as pd
import pymysql
import streamlit as st
import plotly.express as px
import altair as alt

warnings.filterwarnings("ignore")
# Page Setup
# -------------
st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="wide"
)
alt.themes.enable("dark")


st.markdown('''
    <h1 style="font-family: Inter, Helvetica, Arial; font-size: 40px; color: white;"> Population</h1>

    <style>
    /* Main page background */
    .stApp {
        background-color: black;
        color: white;
    }
    </style>
    ''',
            unsafe_allow_html=True
)
conn = pymysql.connect(host="localhost",
    user="root",
    password="Punar_19",
    database="project_db",
    charset="utf8"
)
cursor = conn.cursor()
cursor.execute("SELECT community_id, name FROM community ORDER BY name;")
communities = cursor.fetchall()

community_map = {row[1]: row[0] for row in communities}


cursor.execute("""
    SELECT 
        SUM(number_of_residents),
        SUM(number_of_dwellings),
        SUM(ownership_count)
    FROM demographics;
""")
total_residents, total_dwellings, total_ownership = cursor.fetchone()

total_residents = total_residents or 0
total_dwellings = total_dwellings or 0
total_ownership = total_ownership or 0


avg_household_size = (total_residents / total_dwellings) if total_dwellings else 0
ownership_rate = (total_ownership / total_dwellings) if total_dwellings else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Population", f"{total_residents:,}")

with col2:
    st.metric("Total Dwellings", f"{total_dwellings:,}")

with col3:
    st.metric("Avg Household Size", f"{avg_household_size:.2f}")

with col4:
    st.metric("Ownership Rate", f"{ownership_rate:.0%}")

st.markdown("---")

st.markdown("## How Population Density Relates to Housing Prices Across Calgary Communities")

cursor.execute("""
    SELECT c.community_id, c.name,
           AVG(h.value) AS avg_price,
           d.population_density
    FROM houses h
    JOIN community c ON h.community_code = c.community_id
    JOIN demographics d ON c.community_id = d.community_id
    GROUP BY c.community_id, c.name, d.population_density
""")
df_density = pd.DataFrame(cursor.fetchall(), columns=["community_id", "community", "avg_price", "population_density"])

# Convert avg_price and population_density to float
df_density["avg_price"] = df_density["avg_price"].astype(float)
df_density["population_density"] = df_density["population_density"].astype(float)


q1_density = df_density['population_density'].quantile(0.25)
q3_density = df_density['population_density'].quantile(0.75)
iqr_density = q3_density - q1_density

# Filter rows within the "non-outlier" range
df_filtered = df_density[
    (df_density['population_density'] >= q1_density - 1.5 * iqr_density) &
    (df_density['population_density'] <= q3_density + 1.5 * iqr_density)
]
print(df_filtered.shape)
fig = px.scatter(
    df_filtered,
    x="population_density",
    y="avg_price",
    hover_name="community",
    labels={
        "population_density": "Population Density",
        "avg_price": "Average Housing Price"
    },
    title="Population Density vs. Average Housing Price"
)

fig.update_traces(marker=dict(size=12, color="#27AE60"), textposition="top center")
fig.update_layout(
    plot_bgcolor="black",
    paper_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", size=14, color="white"),
    title_font=dict(size=20),
    height=800
)

# Create density tiers (Low / Medium / High)
df_filtered["density_tier"] = pd.qcut(
    df_filtered["population_density"],
    q=3,
    labels=["Low Density", "Medium Density", "High Density"]
)

avg_price_by_tier = (
    df_filtered.groupby("density_tier")["avg_price"]
    .mean()
    .round(0)
)

df_tier_price = avg_price_by_tier.reset_index()
df_tier_price.columns = ["Density Tier", "Average Price"]

fig_tier = px.pie(
    df_tier_price,
    names="Density Tier",
    values="Average Price",
    hole=0.55,  # Donut style
    title="Average Housing Price by House-hold Size Tier",
    color="Density Tier",
    color_discrete_map={
        "Small": "#4C72B0",
        "Medium": "#55A868",
        "Large": "#C44E52"
    }
)

fig_tier.update_layout(
    paper_bgcolor="black",
    plot_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", size=14, color="white"),
    title_font=dict(size=18),
)

cursor.execute("""
    SELECT community_id, number_of_residents
    FROM demographics;
""")
df_pop = pd.DataFrame(cursor.fetchall(), columns=["community_id", "residents"])

df_merged = df_filtered.merge(df_pop, on="community_id", how="left")
df_merged["residents"] = df_merged["residents"].astype(float)

pop_by_tier = (
    df_merged.groupby("density_tier")["residents"]
    .sum()
    .reset_index()
)

pop_by_tier.columns = ["density_tier", "Total Residents"]
fig_pop_tier = px.pie(
    pop_by_tier,
    names="density_tier",
    values="Total Residents",
    hole=0.55,  # donut style
    title="Total Population Living in Each House-hold size Tier",
    color="density_tier",
    color_discrete_map={
        "Small": "#4C72B0",
        "Medium": "#55A868",
        "Large": "#C44E52"
    }
)

fig_pop_tier.update_layout(
    paper_bgcolor="black",
    plot_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", color="white", size=14),
    title_font=dict(size=18)
)

fig_tier.update_layout(
    width=350,   # shrink width
    height=350,  # shrink height
    margin=dict(t=40, b=0, l=0, r=0),
)

fig_pop_tier.update_layout(
    width=350,
    height=350,
    margin=dict(t=40, b=0, l=0, r=0),
)


left_col, right_col = st.columns([4, 1.5])  # wider scatter, smaller donut

with left_col:
    st.plotly_chart(fig, use_container_width=True)

with right_col:
    st.plotly_chart(fig_tier, use_container_width=True)
    st.plotly_chart(fig_pop_tier, use_container_width=True)