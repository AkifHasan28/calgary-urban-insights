import pandas as pd

# Variables to import (Only want certain columns)
file = '../data_raw/Historical_Property_Assessments_(Parcel)_20251015.csv'
columns = ['ROLL_YEAR', 'ADDRESS', 'RE_ASSESSED_VALUE', 'COMM_CODE', 'COMM_NAME', 'YEAR_OF_CONSTRUCTION', 'PROPERTY_TYPE', 'LAND_SIZE_SM']


# Read in CSV file to data frame
df_property = pd.read_csv(file, usecols=columns, dtype = {'PROPERTY_TYPE' : str, 'LAND_SIZE_SM' : str} )

# Rename columns
df_property.rename(columns={'ROLL_YEAR'             :       'ASSESSED',
                            'ADDRESS'               :       'ADDRESS',
                            'RE_ASSESSED_VALUE'     :       'VALUE',
                            'COMM_CODE'             :       'COMMUNITY CODE',
                            'COMM_NAME'             :       'COMMUNITY',
                            'YEAR_OF_CONSTRUCTION'  :       'BUILT',
                            'PROPERTY_TYPE'         :       'TYPE',
                            'LAND_SIZE_SM'          :       'AREA'},
                            inplace = True)

# Print number of rows & columns
print ('ROWS & COLUMNS: ',df_property.shape)
print ('-----------------------------')
print ('-----------------------------')

# Print number of null values in data set
print ('NUMBER OF NULLS')
print ('-----------------------------')
print (df_property.isnull().sum())

# Delete all rows that contain null values and modify current data frame
df_property.dropna(inplace = True)
print ('-----------------------------')
print ('-----------------------------')
print ('NUMBER OF NULLS (AFTER REMOVAL)')
print ('-----------------------------')
print (df_property.isnull().sum())
print ('-----------------------------')
print ('-----------------------------')

# Check and convert values in all columns so we can operate on it later

# Check that the year assessed is an int
print ('\'ASSESSED\' column is of type: ', df_property['ASSESSED'].dtypes)

# Make sure 'ADDRESS' is string (Pandas will say object)
df_property['ADDRESS'] = df_property['ADDRESS'].astype(str)
print('\'ADDRESS\' column is of type: ',df_property['ADDRESS'].dtypes)

df_property = df_property.drop_duplicates(subset=['ADDRESS'], keep='last')

# Remove commas from 'VALUES' and check that all values are a int in all rows
df_property['VALUE'] = df_property['VALUE'].str.replace(',','').astype(int)
print ('\'VALUE\' column is of type: ', df_property['VALUE'].dtypes)

# Make sure 'COMMUNITY CODE' is string (Pandas will say object)
df_property['COMMUNITY CODE'] = df_property['COMMUNITY CODE'].astype(str)
print('\'COMMUNITY CODE\' column is of type: ',df_property['COMMUNITY CODE'].dtypes)

# Make sure 'COMMUNITY' is string (Pandas will say object)
df_property['COMMUNITY'] = df_property['COMMUNITY'].astype(str)
print('\'COMMUNITY\' column is of type: ',df_property['COMMUNITY'].dtypes)

# Convert 'BUILT' to int year in all rows
df_property['BUILT'] = df_property['BUILT'].astype(int)
print ('\'BUILT\' column is of type: ', df_property['BUILT'].dtypes)

# Check that type is of LI (Building)
type_allowed = ['LI']
type_true = df_property['TYPE'].isin(type_allowed).all()
print('\'TYPE\' column is LI or LO for all rows: ',type_true)


# Remove commas from 'AREA' and check that all values are a float in all rows
df_property['AREA'] = df_property['AREA'].str.replace(',','').astype(float)
print ('\'AREA\' column is of type: ', df_property['AREA'].dtypes)

lower = 100000
upper = 10000000

df_property = df_property[(df_property["VALUE"] > lower) & (df_property["VALUE"] < upper)]
df_property = df_property[(df_property["ASSESSED"] > 2020)]


print ('-----------------------------')
print ('-----------------------------')

# Row & Columns after null removal
print ('ROWS & COLUMNS (AFTER NULL REMOVAL): ',df_property.shape)



# Create new csv
df_property.to_csv('historical_clean_property_values.csv', index = False)








