import pandas as pd

print("Loading money_data.csv...")
df = pd.read_csv("money_data.csv")

# Check the total rows in the raw file
print(f"Total rows in raw file: {len(df)}")

# Count how many rows exist per province
print("\nRows per province:")
print(df["demarcation.label"].value_counts().head(20))

# Wait, 'demarcation.label' might be municipalities. Let's look for a Province column.
# Let's check the column names first
print("\nAvailable columns:")
print(df.columns.tolist())

# If there's a province column, let's count by that
if "province" in df.columns:
    print("\nRows per province (from 'province' column):")
    print(df["province"].value_counts())
elif "demarcation.province" in df.columns:
    print("\nRows per province (from 'demarcation.province' column):")
    print(df["demarcation.province"].value_counts())