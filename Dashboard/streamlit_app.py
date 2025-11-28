import json
import warnings
import pandas as pd
import streamlit as st
import plotly.express as px
import altair as alt

warnings.filterwarnings("ignore")

# -------------------------
# Page Setup
# -------------------------
st.set_page_config(
    page_title="Population Dashboard",
    page_icon="📊",
    layout="wide"
)

alt.themes.enable("dark")
st.markdown("Population Dashboard")
# Force dark theme placeholders
st.markdown(
    """
    <style>
        body { background-color: #0E1117 !important; }
        .stMetric { background-color: #1E1E1E; padding: 15px; border-radius: 8px; }
        </style>
    """,
    unsafe_allow_html=True
)


# Load Data
df = pd.read_csv("data_clean/Population_Community_Clean.csv")
geo = json.load(open("Dashboard/calgary_map.geojson", "r"))

# -------------------------
# Summary KPIs
# -------------------------
total_population = int(df["number_of_residents"].sum())
largest = df.loc[df["number_of_residents"].idxmax()]
smallest = df.loc[df["number_of_residents"].idxmin()]

# -------------------------
# LAYOUT START
# -------------------------
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    st.metric("Total Population", f"{total_population:,}")

with col2:
    st.metric("Largest Community", largest["community"], largest["number_of_residents"])

with col3:
    st.metric("Smallest Community", smallest["community"], smallest["number_of_residents"])

st.markdown("---")

# -------------------------
# Choropleth Map
# -------------------------

colorscale = [
    [0, "white"],
    [0.00001, "rgb(68,1,84)"],
    [1, "rgb(253,231,37)"]
]
left,right = st.columns((1,1), gap='medium')
with left:
    fig = px.choropleth(
        df,
        locations="community_code",
        geojson=geo,
        color="number_of_residents",
        color_continuous_scale=colorscale,
        featureidkey="properties.community_code",
        hover_data=["community", "number_of_residents"],
    )

    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(
        height=300,
        width=200,
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        paper_bgcolor="#000000",
        plot_bgcolor="#000000",
    )

    st.plotly_chart(fig, use_container_width=True)
with right:
    st.write("")
# -------------------------
# Population by Community (Bar Chart)
# -------------------------

st.subheader("Population by Community")

bar = alt.Chart(df).mark_bar().encode(
    x=alt.X("community:N", sort="-y", axis=alt.Axis(labelAngle=270)),
    y="number_of_residents:Q",
    tooltip=["community", "number_of_residents"],
).properties(
    height=300,
    width="container",
    background="#0E1117"
)

st.altair_chart(bar, use_container_width=True)

# -------------------------
# Heatmap-style table (Optional)
# -------------------------


