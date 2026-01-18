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
    password="akif28102003",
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
df_hh = pd.DataFrame(cursor.fetchall(), columns=["community_id", "community", "avg_price", "household_size"])

# Convert to float
df_hh["avg_price"] = df_hh["avg_price"].astype(float)
df_hh["household_size"] = df_hh["household_size"].astype(float)

# Remove household-size outliers
q1 = df_hh["household_size"].quantile(0.25)
q3 = df_hh["household_size"].quantile(0.75)
iqr = q3 - q1

df_filtered = df_hh[
    (df_hh["household_size"] >= q1 - 1.5 * iqr) &
    (df_hh["household_size"] <= q3 + 1.5 * iqr)
]

# Scatter plot
fig = px.scatter(
    df_filtered,
    x="household_size",
    y="avg_price",
    hover_name="community",
    labels={
        "household_size": "Household Size (Residents per Dwelling)",
        "avg_price": "Average Housing Price"
    },
    title="Household Size vs. Average Housing Price"
)

fig.update_traces(marker=dict(size=12, color="#27AE60"))
fig.update_layout(
    plot_bgcolor="black",
    paper_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", size=14, color="white"),
    title_font=dict(size=20),
    height=800
)

# Household size tiers
df_filtered["hh_tier"] = pd.qcut(
    df_filtered["household_size"],
    q=3,
    labels=["Small Household Size", "Medium Household Size", "Large Household Size"]
)

# Average price by tier
avg_price_by_tier = df_filtered.groupby("hh_tier")["avg_price"].mean().round(0).reset_index()
avg_price_by_tier.columns = ["Household Size Tier", "Average Price"]

fig_tier = px.pie(
    avg_price_by_tier,
    names="Household Size Tier",
    values="Average Price",
    hole=0.55,
    title="Average Housing Price by Household Size Tier",
    color="Household Size Tier",
    color_discrete_map={
        "Small Household Size": "#4C72B0",
        "Medium Household Size": "#55A868",
        "Large Household Size": "#C44E52"
    }
)

fig_tier.update_layout(
    width=350, height=350,
    paper_bgcolor="black",
    plot_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", size=14, color="white"),
    margin=dict(t=40, b=0, l=0, r=0)
)

# Population by household-size tier
cursor.execute("SELECT community_id, number_of_residents FROM demographics;")
df_pop = pd.DataFrame(cursor.fetchall(), columns=["community_id", "residents"])

df_merged = df_filtered.merge(df_pop, on="community_id", how="left")
df_merged["residents"] = df_merged["residents"].astype(float)

pop_by_tier = df_merged.groupby("hh_tier")["residents"].sum().reset_index()
pop_by_tier.columns = ["Household Size Tier", "Total Residents"]

fig_pop_tier = px.pie(
    pop_by_tier,
    names="Household Size Tier",
    values="Total Residents",
    hole=0.55,
    title="Total Population Living in Each Household Size Tier",
    color="Household Size Tier",
    color_discrete_map={
        "Small Household Size": "#4C72B0",
        "Medium Household Size": "#55A868",
        "Large Household Size": "#C44E52"
    }
)

fig_pop_tier.update_layout(
    width=350, height=350,
    paper_bgcolor="black",
    plot_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", size=14, color="white"),
    margin=dict(t=40, b=0, l=0, r=0)
)

left_col, right_col = st.columns([4, 1.5])

with left_col:
    st.plotly_chart(fig, use_container_width=True)

with right_col:
    st.plotly_chart(fig_tier)
    st.plotly_chart(fig_pop_tier)

st.markdown("---")

st.markdown("## How Age Demographics Relate to Housing Prices Across Calgary Communities")
cursor.execute("""
    SELECT 
        SUM(number_of_residents * under_18_percentage / 100),
        SUM(number_of_residents * senior_percentage / 100),
        SUM(number_of_residents)
    FROM demographics;
""")

under18_total, seniors_total, pop_total = cursor.fetchone()

under18_total = float(under18_total)
seniors_total = float(seniors_total)
pop_total = float(pop_total)

adults_total = pop_total - under18_total - seniors_total

pct_under18 = (under18_total / pop_total)
pct_seniors = seniors_total / pop_total
pct_adults = adults_total / pop_total

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Percentage of Residents Under 18", f"{pct_under18*100:.1f}%")

with col2:
    st.metric("Percentage of Adults", f"{pct_adults*100:.1f}%")

with col3:
    st.metric("Percentage of Seniors", f"{pct_seniors*100:.1f}%")
