import pandas as pd # type: ignore

print("Loading money_data.csv...")
# Load the file
df = pd.read_csv("money_data.csv")

print("\nColumns available:")
for col in df.columns:
    print(f" - {col}")

print(f"\nTotal rows: {len(df)}")
print("\nFirst 3 rows (to see the format):")
print(df.head(3).T)