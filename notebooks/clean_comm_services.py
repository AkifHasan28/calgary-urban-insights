from pathlib import Path

import pandas as pd

clean = Path("../data_clean")
clean.mkdir(parents = True, exist_ok=True)
# Read the CSV file
df = pd.read_csv('../data_raw/Community_Services.csv')

# Display the first few rows to understand the structure
print("Original columns:", df.columns.tolist())
print("\nFirst few rows:")
print(df.head())
print(f"\nOriginal shape: {df.shape}")

# Remove the 'POINT' and 'ADDRESS' columns
columns_to_drop = ['POINT', 'ADDRESS']
df_clean = df.drop(columns=columns_to_drop)
df_clean.dropna(inplace=True)

print("\n" + "="*50)
print("Cleaned columns:", df_clean.columns.tolist())
print("\nFirst few rows of cleaned data:")
print(df_clean.head())
print(f"\nCleaned shape: {df_clean.shape}")

# Save the cleaned data to a new CSV file
df_clean.to_csv("../data_clean/comm_services_clean.csv", index=False)
print(f"\n✓ Cleaned CSV saved as: comm_services_clean.csv")