import json
import warnings
import pandas as pd
import streamlit as st
import plotly.express as px
import altair as alt
import pymysql.connections

# Page Setup
# -------------
st.set_page_config(
    page_title="Population Dashboard",
    page_icon="📊",
    layout="wide"
)
alt.themes.enable("dark")
st.title("Population Dashboard")
# -------------

# connect to local MySQL database
#--------------
conn = pymysql.connect(host="localhost",
    user="root",
    password="PASSWORD",
    database="project_db",
    charset="utf8"
)
cursor = conn.cursor()
# -------------

# Test connection by loading data into streamlit page(Not required if successful; remove later)
# -------------
cursor.execute("SELECT * FROM community LIMIT 5;")
community= cursor.fetchall()
st.write(community)
# -------------




