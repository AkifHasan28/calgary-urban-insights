import json
import warnings
import pandas as pd
import streamlit as st
import plotly.express as px
import altair as alt
from sqlalchemy import Integer, ForeignKey, Column, Float, String, create_engine, text
from sqlalchemy.orm import relationship, declarative_base, sessionmaker
import geopandas as gpd

warnings.filterwarnings("ignore")

engine = create_engine("mysql+pymysql://root:Robert_19^88@localhost/project_db", echo=True)

df_value = pd.read_sql("SELECT VALUE FROM houses", engine)
df_value_lastyear = pd.read_sql("SELECT VALUE FROM houses WHERE ASSESSED = 2024", engine)

df_historical_average = pd.read_sql("SELECT ASSESSED, AVG(VALUE) as avg_value FROM houses GROUP BY ASSESSED ORDER BY ASSESSED", engine)

df_current_comm = pd.read_sql("SELECT COMMUNITY, AVG(VALUE) as avg_value FROM houses WHERE ASSESSED = 2025 GROUP BY COMMUNITY ORDER BY avg_value DESC", engine)
df_current_comm = df_current_comm[~df_current_comm["COMMUNITY"].str.contains("INDUSTRIAL",case = False)]
df_current_comm = df_current_comm[~df_current_comm["COMMUNITY"].str.contains("RESIDUAL",case = False)]
df_current_comm = df_current_comm[~df_current_comm["COMMUNITY"].str.contains("WARD",case = False)]
df_current_all = df_current_comm
df_current_all = df_current_all.reset_index()
df_current_all.index = df_current_all.index + 1
df_current_comm = df_current_comm.head(5).reset_index()
df_current_comm.index = df_current_comm.index + 1
df_current_all["avg_value"] = df_current_all["avg_value"].round(0)


min_v = df_value["VALUE"].min()
max_v = df_value["VALUE"].max()
mean_v = df_value["VALUE"].mean()
median_v = df_value["VALUE"].median()
mode_v = df_value["VALUE"].mode().iloc[0]

min_v_lastyear = df_value_lastyear["VALUE"].min()
max_v_lastyear = df_value_lastyear["VALUE"].max()
mean_v_lastyear = df_value_lastyear["VALUE"].mean()
median_v_lastyear = df_value_lastyear["VALUE"].median()
mode_v_lastyear = df_value_lastyear["VALUE"].mode().iloc[0]

std_dev_v = df_value["VALUE"].std()



st.set_page_config(
    page_title="Price of a home",
    page_icon= ":house:",
    layout="wide"
)

st.title(":house: Price of a home in Calgary")

tab1, tab2, tab3 = st.tabs(['Current Price', "Past Years", "By Neighbourhood"])

with tab1:
    st.header("Housing prices from 2025")
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric("Minimum", min_v, min_v - min_v_lastyear)
    col1.write("Minimum shows us the lower bound of the data set." +
               " The lower bound was cleaned to show only above $100,000.")
    col2.metric("Maximum", max_v, max_v - max_v_lastyear)
    col2.write("Maximum shows us the upper bound of the data set." +
               " The upper bound was cleaned to show only below $10,000,000.")
    col3.metric("Average", mean_v.round(2), (mean_v - mean_v_lastyear).round(2))
    col3.write("Average (mean) shows us what a typical value in the data set would be." +
               " By removing extreme outliers we get a more accurate representation of this" +
               " typical value.")
    col4.metric("Median", median_v, median_v - median_v_lastyear)
    col4.write("Median shows us the middle value in the data set. This shows us the center of the data." +
               " How far off this is from the average shows us how much the data is skewed.")
    col5.metric("Mode", mode_v, mode_v - mode_v_lastyear)
    col5.write("Mode shows us the most common value and a common price point for the market")
    col6.metric("Deviation", std_dev_v.round(2))
    col6.write("Standard Deviation tells us how spread out the data is from the average price." +
               " A large deviation shows us that the housing market in Calgary is quite diverse " +
               " consisting of cheaper and more expensive ones.")

    # fig1 = px.box(df_value,
    #               y='VALUE',
    #               points="all",
    #               labels={'VALUE' : 'House Price'},
    #               title='Distribution of Housing Prices')
    # st.plotly_chart(fig1)
    st.write("Max = Largest Value")
    st.write("Min = Smallest Value")
    st.write("IQR = Q3 - Q1 = middle 50% of data")
    st.write("Upper Fence (Q3 + (1.5 * IQR)) = Potential outliers above this point")
    st.write("Lower Fence (Q3 - (1.5 * IQR)) = Potential outliers below this point")
    st.write("Q3 = 75th percentile (75% of data lies below)")
    st.write("Q1 = 25th percentile (25% of data lies below)")
    st.write("Median = Middle value in data set")

with tab2:
    st.header("History of housing prices")

    fig2 = px.line(df_historical_average,
                   x="ASSESSED",

                   y="avg_value",
                   title="Average price of a home in Calgary",
                   markers= True,
                   labels={'ASSESSED' : 'Year', 'avg_value' : "Average Price"})
    fig2.update_xaxes(dtick=1)
    st.plotly_chart(fig2)
    st.write("The above chart shows the average price of a Calgary home over the past five years." +
             " There was a slight dip in 2022 but overall an upwards trend.")
with tab3:
    st.header("Housing prices by neighbourhood")
    fig3 = px.bar(df_current_comm,
                  x="COMMUNITY",
                  y="avg_value",
                  title="Top 5 most expensive communities",
                  labels={"COMMUNITY" : "Community", "avg_value": "Average Price"}
                  )
    st.plotly_chart(fig3)
    st.write(df_current_all[["COMMUNITY", "avg_value"]])
