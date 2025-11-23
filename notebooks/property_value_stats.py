import pandas as pd

# Variables to import (Only want certain columns)
file = '../notebooks/clean_property_values.csv'


# Read in CSV file to data frame
df_property = pd.read_csv(file)

# Remove land only plots
df_property = df_property[df_property['TYPE'] != 'LO']

# Basic Stats on Housing prices
print("Minimum = ", df_property['VALUE'].min())
print("Maximum = ", df_property['VALUE'].max())
print("Average = ", df_property['VALUE'].mean())
print("Mode = ", df_property['VALUE'].value_counts())
print("Median = ", df_property['VALUE'].median())


# Community averages
community_averages = df_property.groupby("COMMUNITY", as_index=False)['VALUE'].mean()
community_averages = community_averages.sort_values('VALUE', ascending=False)

# Print top 10
print(community_averages.head(10))






