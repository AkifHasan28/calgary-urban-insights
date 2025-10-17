import pandas as pd

# Variables to import (Only want certain columns)
file = '../notebooks/historical_clean_property_values.csv'


# Read in CSV file to data frame
df_property = pd.read_csv(file)

# Remove land only plots
df_property = df_property[df_property['TYPE'] != 'LO']


yearly_averages = df_property.groupby("ASSESSED", as_index=False)['VALUE'].mean()
yearly_mode = df_property.groupby("ASSESSED", as_index=False)['VALUE'].value_counts()
yearly_median = df_property.groupby("ASSESSED", as_index=False)['VALUE'].median()

print ("YEARLY AVERAGES")
print ('-----------------------------')
print ('-----------------------------')
print(yearly_averages)
print ('-----------------------------')
print ("YEARLY MEDIAN")
print ('-----------------------------')
print ('-----------------------------')
print (yearly_median)
print ("YEARLY VALUE COUNTS / MODE")
print ('-----------------------------')
print ('-----------------------------')
print (yearly_mode)





