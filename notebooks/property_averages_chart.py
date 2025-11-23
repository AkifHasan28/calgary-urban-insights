import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Variables to import (Only want certain columns)
file1 = '../notebooks/clean_property_values.csv'
file2 = '../notebooks/historical_clean_property_values.csv'


# Read in CSV file to data frame
df_property_current = pd.read_csv(file1)
df_property_old = pd.read_csv(file2)

# Remove land only plots
df_property_current = df_property_current[df_property_current['TYPE'] != 'LO']
df_property_old = df_property_old[df_property_old['TYPE'] != 'LO']

df_all = pd.concat([df_property_current, df_property_old], ignore_index= True)

#lower = df_all['VALUE'].quantile(0.05)
#upper = df_all['VALUE'].quantile(0.95)
upper = 15000000
lower = 100000

#df_all['VALUE'] = df_all['VALUE'].clip(lower, upper)
df_all = df_all[(df_all['VALUE'] >= lower) & (df_all['VALUE'] <= upper)]

yearly_averages = df_all.groupby("ASSESSED", as_index=False)['VALUE'].mean()


plt.plot(yearly_averages["ASSESSED"], yearly_averages["VALUE"], marker = "o")
plt.xlabel("Year")
plt.ylabel("Price")
plt.title("Price over time")
plt.show()

