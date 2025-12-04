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
    password="PASSWORD",
    database="project_db",
    charset="utf8"
)
cursor = conn.cursor()
cursor.execute("SELECT community_id, name FROM community ORDER BY name;")
communities = cursor.fetchall()

def create_donut_chart(df, name_col, value_col, title, colors, size=350):

    fig = px.pie(
        df,
        names=name_col,
        values=value_col,
        hole=0.55,
        title=title,
        color=name_col,
        color_discrete_map=colors
    )

    fig.update_layout(
        width=size,
        height=size,
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(family="Inter, Helvetica, Arial", size=14, color="white"),
        title_font=dict(size=18),
        margin=dict(t=40, b=0, l=0, r=0)
    )

    return fig
left, right = st.columns([4.5, 1.5])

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


df_hh["avg_price"] = df_hh["avg_price"].astype(float)
df_hh["household_size"] = df_hh["household_size"].astype(float)


q1 = df_hh["household_size"].quantile(0.25)
q3 = df_hh["household_size"].quantile(0.75)
iqr = q3 - q1

df_filtered = df_hh[
    (df_hh["household_size"] >= q1 - 1.5 * iqr) &
    (df_hh["household_size"] <= q3 + 1.5 * iqr)
]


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


df_filtered["hh_tier"] = pd.qcut(
    df_filtered["household_size"],
    q=3,
    labels=["Small Household Size", "Medium Household Size", "Large Household Size"]
)


avg_price_by_tier = df_filtered.groupby("hh_tier")["avg_price"].mean().round(0).reset_index()
avg_price_by_tier.columns = ["Household Size Tier", "Average Price"]

cursor.execute("SELECT community_id, number_of_residents FROM demographics;")
df_pop = pd.DataFrame(cursor.fetchall(), columns=["community_id", "residents"])

df_merged = df_filtered.merge(df_pop, on="community_id", how="left")
df_merged["residents"] = df_merged["residents"].astype(float)

pop_by_tier = df_merged.groupby("hh_tier")["residents"].sum().reset_index()
pop_by_tier.columns = ["Household Size Tier", "Total Residents"]

left_col, right_col = st.columns([4, 1.5])

with left_col:
    st.plotly_chart(fig, use_container_width=True)

with right_col:
    st.plotly_chart(create_donut_chart(avg_price_by_tier, "Household Size Tier", "Average Price", "Average Housing Price by Household Size Tier",{
        "Small Household Size": "#4C72B0",
        "Medium Household Size": "#55A868",
        "Large Household Size": "#C44E52"
    }))
    st.plotly_chart(create_donut_chart(pop_by_tier, "Household Size Tier", "Total Residents","Total Population Living in Each Household Size Tier",{
        "Small Household Size": "#4C72B0",
        "Medium Household Size": "#55A868",
        "Large Household Size": "#C44E52"
    }))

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

cursor.execute("""
    SELECT c.community_id, c.name,
           AVG(h.value) AS avg_price,
           d.senior_percentage
    FROM houses h
    JOIN community c ON h.community_code = c.community_id
    JOIN demographics d ON c.community_id = d.community_id
    GROUP BY c.community_id, c.name, d.senior_percentage
""")

df_age = pd.DataFrame(cursor.fetchall(), columns=["community_id", "community", "avg_price", "senior_pct"])
df_age["avg_price"] = df_age["avg_price"].astype(float)
df_age["senior_pct"] = df_age["senior_pct"].astype(float)

q1 = df_age["senior_pct"].quantile(0.25)
q3 = df_age["senior_pct"].quantile(0.75)
iqr = q3 - q1

df_age_filtered = df_age[
    (df_age["senior_pct"] >= q1 - 1.5 * iqr) &
    (df_age["senior_pct"] <= q3 + 1.5 * iqr)
]

fig_senior = px.scatter(
    df_age_filtered,
    x="senior_pct",
    y="avg_price",
    hover_name="community",
    labels={
        "senior_pct": "% Seniors",
        "avg_price": "Average Housing Price"
    },
    title="Senior Population % vs Average Housing Price"
)

fig_senior.update_layout(
    height=700,
    paper_bgcolor="black",
    plot_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", color="white")
)

cursor.execute("""
    SELECT c.community_id, c.name,
           AVG(h.value) AS avg_price,
           d.under_18_percentage
    FROM houses h
    JOIN community c ON h.community_code = c.community_id
    JOIN demographics d ON c.community_id = d.community_id
    GROUP BY c.community_id, c.name, d.under_18_percentage
""")

df_u18 = pd.DataFrame(cursor.fetchall(), columns=["community_id", "community", "avg_price", "u18_pct"])
df_u18["avg_price"] = df_u18["avg_price"].astype(float)
df_u18["u18_pct"] = df_u18["u18_pct"].astype(float)

q1_u18 = df_u18["u18_pct"].quantile(0.25)
q3_u18 = df_u18["u18_pct"].quantile(0.75)
iqr_u18 = q3_u18 - q1_u18

df_u18_filtered = df_u18[
    (df_u18["u18_pct"] >= q1_u18 - 1.5 * iqr_u18) &
    (df_u18["u18_pct"] <= q3_u18 + 1.5 * iqr_u18)
]

fig_u18 = px.scatter(
    df_u18_filtered,
    x="u18_pct",
    y="avg_price",
    hover_name="community",
    labels={
        "u18_pct": "% Under 18",
        "avg_price": "Average Housing Price"
    },
    title="Under 18 Population % vs Average Housing Price"
)

fig_u18.update_layout(
    height=700,
    paper_bgcolor="black",
    plot_bgcolor="black",
    font=dict(family="Inter, Helvetica, Arial", color="white")
)
df_age["senior_tier"] = pd.qcut(
    df_age["senior_pct"],
    q=3,
    labels=["Low Senior Share", "Medium Senior Share", "High Senior Share"]
)


avg_price_age_tier = df_age.groupby("senior_tier")["avg_price"].mean().round(0).reset_index()


cursor.execute("SELECT community_id, number_of_residents FROM demographics;")
df_pop = pd.DataFrame(cursor.fetchall(), columns=["community_id", "residents"])

df_merge_age = df_age.merge(df_pop, on="community_id", how="left")

pop_by_tier_age = df_merge_age.groupby("senior_tier")["residents"].sum().reset_index()

df_u18["u18_tier"] = pd.qcut(
    df_u18["u18_pct"],
    q=3,
    labels=["Low Under-18 Share", "Medium Under-18 Share", "High Under-18 Share"]
)
avg_price_u18_tier = (
    df_u18.groupby("u18_tier")["avg_price"]
    .mean()
    .round(0)
    .reset_index()
)

df_merge_u18 = df_u18.merge(df_pop, on="community_id", how="left")
df_merge_u18["residents"] = df_merge_u18["residents"].astype(float)

pop_by_u18_tier = (
    df_merge_u18.groupby("u18_tier")["residents"]
    .sum()
    .reset_index()
)

color_scheme_sen = {"Low Senior Share": "#4C72B0",
        "Medium Senior Share": "#55A868",
        "High Senior Share": "#C44E52"}

color_scheme_u18 = {
    "Low Under-18 Share": "#4C72B0",
    "Medium Under-18 Share": "#55A868",
    "High Under-18 Share": "#C44E52"}

left, right = st.columns([4.5, 1.5])

with left:
    age_option = st.selectbox("Select Age Group Analysis",["Under 18 Population %", "Senior Population %"], index=0)

    if age_option == "Senior Population %":
        st.plotly_chart(fig_senior, use_container_width=True)
    else:
        st.plotly_chart(fig_u18, use_container_width=True)

with right:
    if age_option == "Under 18 Population %":
        st.plotly_chart(create_donut_chart(avg_price_u18_tier, "u18_tier", "avg_price", "Average Price by Under-18 Population Tier", color_scheme_u18))
        st.plotly_chart(create_donut_chart(pop_by_u18_tier, "u18_tier", "residents", "Population Living in Each Under-18 Tier", color_scheme_u18))
    else:
        st.plotly_chart(create_donut_chart(avg_price_age_tier,"senior_tier", "avg_price", "Average Price by Senior Population Tier", color_scheme_sen))
        st.plotly_chart(create_donut_chart(pop_by_tier_age,"senior_tier", "residents", "Population Living in Each Senior Tier", color_scheme_sen))

