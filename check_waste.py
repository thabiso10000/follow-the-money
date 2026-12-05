import pandas as pd # type: ignore

print("Loading money_data.csv...")
df = pd.read_csv("money_data.csv")

fs_munis = ["Mangaung", "Xhariep", "Fezile Dabi", "Thabo Mofutsanyana", "Lejweleputswa",
            "Letsemeng", "Kopanong", "Mohokare", "Naledi", "Tokologo", "Tswelopele",
            "Matjhabeng", "Masilonyana", "Nala", "Setsoto", "Dihlabeng", "Maluti-a-Phofung",
            "Phumelela", "Mafube", "Metsimaholo", "Moqhaka", "Ngwathe"]

# Filter to Free State and 2025
df = df[df["demarcation.label"].isin(fs_munis)]
df = df[df["financial_year_end.year"] == 2025]

print(f"Rows after FS + 2025 filter: {len(df)}")

# Look for the UIFW codes (usually starting with 9)
codes = df["item.code"].astype(str)
waste_codes = sorted(codes[codes.str.startswith("9")].unique())

print(f"\nUnique item.code values starting with 9: {waste_codes}")
print(f"Rows with item.code starting 9: {codes.str.startswith('9').sum()}")

# Show the top items by amount just to see what's in the data
top = (df.groupby("item.code")["amount.sum"].sum()
         .sort_values(ascending=False).head(20))
print("\nTop 20 item.code by total amount.sum:")
print(top)