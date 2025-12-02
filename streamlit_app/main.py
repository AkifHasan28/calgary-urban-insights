import json
import warnings
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import altair as alt
import pymysql.connections


# Page Setup
# -------------
st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="wide"
)
alt.themes.enable("dark")

st.markdown('''
    <h1 style="font-family: Inter, Helvetica, Arial; font-size: 40px; color: white;">🏠 Calgary Housing Market Analysis</h1>
     
    <style>
    /* Main page background */
    .stApp {
        background-color: black;
        color: white;
    }
    </style>''',
    unsafe_allow_html=True
)

# -------------

# connect to local MySQL database
#--------------
conn = pymysql.connect(host="localhost",
    user="root",
    password="Punar_19",
    database="project_db",
    charset="utf8"
)
cursor = conn.cursor()
# -------------


# create donut chart for total population
age_labels = ["Under 18",  "Senior", "Adult" ]
cursor.execute('''
SELECT SUM(number_of_residents * (under_18_percentage/100)) AS under_18 , SUM(number_of_residents * (senior_percentage/100)) as seniors FROM demographics;
''',)

under18, seniors = cursor.fetchone()
cursor.execute('''SELECT SUM(number_of_residents) AS total FROM demographics;''')
pop_total = cursor.fetchone()[0]
adults = float(pop_total) - (under18 + seniors)

age_values = [under18, seniors, adults]

def calculate_percentage(total, values):
    for i in range(len(values)):
        values[i] = round((float(values[i])/float(total)) * 100)
    return values

age_values = calculate_percentage(pop_total, age_values)

colors_age = {
    "Under 18": "#4C72B0",
    "Adult": "#27AE60",
    "Senior": "#F39C12"
}


srg_labels = ["Developing", "Built-out", "Other"]
cursor.execute("""
    SELECT
        SUM(CASE WHEN srg = 'DEVELOPING' THEN 1 ELSE 0 END) AS developing,
        SUM(CASE WHEN srg = 'BUILT-OUT' THEN 1 ELSE 0 END) AS built_out,
        SUM(CASE WHEN srg IS NULL THEN 1 ELSE 0 END) AS other,
        COUNT(DISTINCT community_id) AS total
    FROM demographics;
""")
developing, built_out, other, srg_total = cursor.fetchone()

srg_values = calculate_percentage(srg_total, [developing, built_out, other])

colors_srg = {
    "Developing": "#F39C12",
    "Built-out": "#27AE60",
    "Other": "#4C72B0"
}

cursor.execute('''
    WITH c1 AS (
        SELECT community_id,
            SUM(number_of_residents) as number_of_residents
        FROM demographics
        WHERE NOT ISNULL(number_of_residents) AND number_of_residents > 0
        GROUP BY community_id
        ORDER BY number_of_residents DESC
        LIMIT 5),
    global_avg AS (
        SELECT ROUND(AVG(number_of_residents),0) AS avg_population
        FROM demographics
        WHERE number_of_residents > 0 AND number_of_residents IS NOT NULL)
        
    SELECT 
        c2.name,
        c1.number_of_residents,
        g.avg_population
    FROM c1
    JOIN community c2 ON c1.community_id = c2.community_id
    CROSS JOIN global_avg g
    ORDER BY c1.number_of_residents DESC;
''')

df = pd.DataFrame(cursor.fetchall(), columns=["community", "number_of_residents","average"])
df = df.sort_values("number_of_residents", ascending=False)
order = df["community"].tolist()

fig = go.Figure()
import plotly.graph_objects as go

fig = go.Figure()

# Population bars
fig.add_trace(go.Bar(
    y=df["community"],
    x=df["number_of_residents"],
    name="Population",
    orientation="h",
    width=0.4,  # narrower for grouping
    text=df["number_of_residents"],
    textposition='inside',
    texttemplate="%{x:,.0f}",
    insidetextanchor='middle',
    marker=dict(color='#4C72B0', line=dict(width=0), cornerradius=15)
))

# Average bars
fig.add_trace(go.Bar(
    y=df["community"],
    x=df["average"],
    name="Average",
    orientation="h",
    width=0.4,
    text=df["average"],
    textposition='inside',
    texttemplate="%{x:,.0f}",
    insidetextanchor='middle',
    textfont=dict(color="white", family="Inter, Arial", size=12),
    marker=dict(color='#55A868', line=dict(width=0), cornerradius=15)
))

fig.update_layout(
    barmode='group',  # <-- changed from 'overlay' to 'group'
    title="Top 5 Communities by Population",
    title_font=dict(size=22, family="Inter, Arial"),
    height=400,
    bargap=0.3,
    plot_bgcolor='black',
    paper_bgcolor='black',
    font=dict(family="Inter, Arial", size=20, color="white"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

fig.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)

fig.update_yaxes(
    type="category",
    categoryorder="array",
    categoryarray=order[::-1],  # smallest at bottom
    showgrid=False,
    tickfont=dict(size=14)
)

def create_donut_chart(labels, values, total, color_map=None, hole_size=0.8, title_text = None):
    if color_map is None:
        color_map = {}
    if title_text is None:
        title_text = ""
    fig = px.pie(
        names=labels,
        values=values,
        hole=hole_size,
        color=labels,
        color_discrete_map=color_map
    )

    # Position labels outside
    fig.update_traces(
        textposition='outside',
        textinfo='label+percent',
        marker=dict(line=dict(color='black', width=0))  # optional border for visibility
    )

    # Update layout to match bar chart
    fig.update_layout(
        annotations=[
            dict(
                text=f"Total:<br>{total:,}",
                x=0.5,
                y=0.5,
                font_size=24,
                font_color="white",   # match dark background
                showarrow=False
            )
        ],
        font=dict(family="Inter, Arial", size=16, color="white"),
        title = title_text,
        title_font=dict(size=22, family="Inter, Arial"),
        paper_bgcolor='black',
        plot_bgcolor='black',
        showlegend=False
    )

    return fig


def create_pie_chart(labels, values, color_map = None):
    if color_map is None:
        color_map = color_map
    fig = px.pie(
        names=labels,
        values=values,
        color=labels,
        color_discrete_map=color_map
    )
    # Position labels outside
    fig.update_traces(
        textposition='outside',
        textinfo = "label+percent"
    )
    fig.update_layout(
        font=dict(family="Helvetica Neue", size=16),
        showlegend = False
    )
    return fig

st.plotly_chart(create_donut_chart(age_labels, age_values, pop_total, colors_age, title_text="Population Breakdown"))
# st.plotly_chart(create_pie_chart(srg_labels, srg_values, colors_srg))
st.plotly_chart(fig)
srg_total_residents = developing + built_out + other

st.plotly_chart(
    create_donut_chart(
        labels=srg_labels,
        values=srg_values,
        total=srg_total_residents,
        color_map=colors_srg,
        hole_size=0.8,
        title_text="Communities Development Status",
    )
)
#st.write(total,age_labels, age_values)



