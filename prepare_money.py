import pandas as pd # type: ignore

print("Loading money_data.csv...")
df = pd.read_csv("money_data.csv")

# Filter to just the Free State municipalities
fs_munis = ["Mangaung", "Xhariep", "Fezile Dabi", "Thabo Mofutsanyana", "Lejweleputswa",
            "Letsemeng", "Kopanong", "Mohokare", "Naledi", "Tokologo", "Tswelopele", 
            "Matjhabeng", "Masilonyana", "Nala", "Setsoto", "Dihlabeng", "Maluti-a-Phofung", 
            "Phumelela", "Mafube", "Metsimaholo", "Moqhaka", "Ngwathe"]

# Match the names
df = df[df["demarcation.label"].isin(fs_munis)]

print(f"Rows for Free State: {len(df)}")

# Pivot the data so we can easily read the totals per municipality
# We only want the 'Audited Actual' amounts for the latest year (2025)
df = df[df["amount_type.label"] == "Audited Actual"]
df = df[df["financial_year_end.year"] == 2025]

# Group by municipality and sum the amount
summary = df.groupby("demarcation.label")["amount.sum"].sum().reset_index()

print("\nTotal Revenue/Expenditure by Free State Municipality (2025):")
print(summary)

# Save to Parquet
df.to_parquet("fs_money.parquet")
print("\nSaved to fs_money.parquet")