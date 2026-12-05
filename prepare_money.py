
import pandas as pd

print("Loading money_data.csv...")
df = pd.read_csv("money_data.csv")

# Filter to just the Free State municipalities
fs_munis = ["Mangaung", "Xhariep", "Fezile Dabi", "Thabo Mofutsanyana", "Lejweleputswa",
            "Letsemeng", "Kopanong", "Mohokare", "Naledi", "Tokologo", "Tswelopele", 
            "Matjhabeng", "Masilonyana", "Nala", "Setsoto", "Dihlabeng", "Maluti-a-Phofung", 
            "Phumelela", "Mafube", "Metsimaholo", "Moqhaka", "Ngwathe"]

df = df[df["demarcation.label"].isin(fs_munis)]
df = df[df["financial_year_end.year"] == 2025]

# 1. Save the Income/Expenditure data (for the Finance tab)
df.to_parquet("fs_money.parquet")
print(f"Saved {len(df)} rows to fs_money.parquet")

# 2. Extract the Waste data (for the Waste tab)
# Filter for item.code '900' (UIFW)
waste_df = df[df["item.code"].astype(str) == "900"]
waste_df = waste_df.groupby("demarcation.label")["amount.sum"].sum().reset_index()
waste_df = waste_df.sort_values("amount.sum", ascending=False)

waste_df.to_parquet("fs_waste.parquet")
print(f"\nSaved {len(waste_df)} waste records to fs_waste.parquet")
print(waste_df)