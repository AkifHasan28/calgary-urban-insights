import json

import streamlit as st
import pandas as pd
import altair as alt
import plotly.express as px
import warnings

from altair.vegalite.v5.schema.channels import AnyColor

warnings.filterwarnings("ignore")


# Page configuration
st.set_page_config(
    page_title="Project Dashboard",
    page_icon="📚",
    layout="wide",
)
# Enable dark theme and set title
alt.themes.enable("dark")
st.title("Population Dashboard")

# Read CSV from files
df = pd.read_csv("data_clean/Population_Community_Clean.csv")
#st.write(df)

# Load GeoJSON for map
calgary_map = json.load(open("Dashboard/calgary_map.geojson", "r"))

colorscale = [
    [0, "white"],      # 0 value -> white
    [0.00001, "rgb(68,1,84)"],  # Start of Viridis for values above zero
    [1, "rgb(253,231,37)"]
]


# Build map in plotly
fig = px.choropleth(
    df,
    locations="community_code",
    geojson=calgary_map,
    color="number_of_residents",
    color_continuous_scale= colorscale,
    scope="north america",
    featureidkey="properties.community_code",
    hover_data=["community", "number_of_residents"]
)



# Only display the required area
fig.update_geos(fitbounds="locations", visible=False)


# Display in Streamlit
st.plotly_chart(fig)
