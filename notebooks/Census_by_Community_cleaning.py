import pandas as pd
import matplotlib.pyplot as plt

# Load data
pop_comm = pd.read_csv("../data_raw/Census_by_Community_raw.csv")

# Clean column names
pop_comm.columns = pop_comm.columns.str.strip().str.lower()

# Array to store numeric columns for cleaning
numeric_cols = [
    'male_cnt', 'female_cnt', 'res_cnt', 'dwell_cnt','ownshp_cnt',
    'mf_0_4', 'mf_5_14', 'mf_65_74', 'mf_75'
]

# Loop through every numeric column, remove commas and ensure int data type
for col in numeric_cols:
       pop_comm[col] = pop_comm[col].str.replace(',','').astype(int)

# Calculate percentage of males
pop_comm['percent_males'] = round((
    pop_comm['male_cnt'] / pop_comm['res_cnt']) * 100, 2).replace(0, pd.NA)

# Calculate percentage of people under 18
pop_comm['percent_under_18'] = round((
    pop_comm[['mf_0_4', 'mf_5_14']].sum(axis=1) /
    pop_comm['res_cnt']) * 100,2).replace(0, pd.NA)

# Calculate percentage of seniors
pop_comm['percent_seniors'] = round((
    pop_comm[['mf_65_74', 'mf_75']].sum(axis=1) /
    pop_comm['res_cnt']) * 100,2).replace(0, pd.NA)

# Calculate population density
pop_comm['population_density'] = round((
    pop_comm['res_cnt'] / pop_comm['dwell_cnt']),2).replace(0, pd.NA)


# Rename key columns
pop_comm = pop_comm.rename(columns={
    'comm_code': 'community_code',
    'name': 'community',
    'res_cnt': 'number_of_residents',
    'dwell_cnt': 'number_of_dwellings',
    'ownshp_cnt': 'ownership_count'
})

# Array keeping only essential columns
columns = [
    'community_code', 'community', 'sector','srg',
    'number_of_residents', 'number_of_dwellings',
    'ownership_count', 'percent_males',
    'percent_under_18', 'percent_seniors', 'population_density'
]

# Make sure table contains only relevant columns and get rig of rows with null values
pop_comm = pop_comm[[col for col in columns if col in pop_comm.columns]]
pop_comm.dropna(inplace = True)

# Save cleaned dataset
pop_comm.to_csv("Population_Community_Clean.csv", index=False)

# Group by sector and calculate average ownership & population density to find correlation between them
sector_means = (
    pop_comm.groupby('sector')[['ownership_count', 'population_density']]
    .mean()
    .sort_values('ownership_count', ascending=False)
)
print("\n=== Ownership vs Population Density ===")
print(sector_means)

# Group by sector and compute average ownership count, people under 18 and seniors to find whether communities with higher number of seniors have more owned homes
ownership_age_summary = (
    pop_comm.groupby("sector")[["ownership_count", "percent_under_18", "percent_seniors"]]
    .mean()
    .round(2)
    .sort_values("ownership_count", ascending=False)
)

print("\n=== Ownership vs Age Summary by Sector ===")
print(ownership_age_summary)

