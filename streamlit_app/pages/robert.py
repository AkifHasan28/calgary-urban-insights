import json
import warnings
import pandas as pd
import streamlit as st
import plotly.express as px
import altair as alt
from sqlalchemy import Integer, ForeignKey, Column, Float, String, create_engine, text
from sqlalchemy.orm import relationship, declarative_base, sessionmaker

engine = create_engine("mysql+pymysql://root:Robert_19^88@localhost/project_db", echo=True)

df_value = pd.read_sql("SELECT VALUE FROM houses", engine)

min_v = df_value["VALUE"].min()
max_v = df_value["VALUE"].max()
mean_v = df_value["VALUE"].mean()
median_v = df_value["VALUE"].median()
mode_v = df_value["VALUE"].mode().iloc[0]



st.set_page_config(
    page_title="Price of a home",
    page_icon= ":house:",
    layout="wide"
)

st.title(":house: Price of a home in Calgary")

tab1, tab2, tab3 = st.tabs(['Current Price', "Past Years", "By Neighbourhood"])

with tab1:
    st.header("Housing prices from 2025")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Minimum", min_v)
with tab2:
    st.header("History of housing prices")
with tab3:
    st.header("Housing prices by neighbourhood")