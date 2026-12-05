import pandas as pd

print("Loading money_data.csv...")
df = pd.read_csv("money_data.csv")

# 1. Create a dictionary to map municipalities to provinces
# (This covers the main ones in the dataset)
province_map = {
    # Gauteng
    "City of Tshwane": "Gauteng", "City of Johannesburg": "Gauteng", "Ekurhuleni": "Gauteng",
    "Mogale City": "Gauteng", "Rand West City": "Gauteng", "Merafong City": "Gauteng",
    "Emfuleni": "Gauteng", "Midvaal": "Gauteng", "Lesedi": "Gauteng",
    # Western Cape
    "Cape Town": "Western Cape", "Stellenbosch": "Western Cape", "George": "Western Cape",
    "Drakenstein": "Western Cape", "Theewaterskloof": "Western Cape", "Overstrand": "Western Cape",
    "Saldanha Bay": "Western Cape", "Swartland": "Western Cape", "Mossel Bay": "Western Cape",
    "Knysna": "Western Cape", "Bitou": "Western Cape", "Hessequa": "Western Cape", "Kannaland": "Western Cape",
    "Cape Agulhas": "Western Cape", "Swellendam": "Western Cape", "Witzenberg": "Western Cape",
    "Breede Valley": "Western Cape", "Langeberg": "Western Cape", "Matzikama": "Western Cape",
    "Cederberg": "Western Cape", "Bergrivier": "Western Cape", "Saldanha Bay": "Western Cape",
    # KwaZulu-Natal
    "eThekwini": "KwaZulu-Natal", "Msunduzi": "KwaZulu-Natal", "uMhlathuze": "KwaZulu-Natal",
    "Newcastle": "KwaZulu-Natal", "Mhlathuze": "KwaZulu-Natal", "Ray Nkonyeni": "KwaZulu-Natal",
    # Eastern Cape
    "Buffalo City": "Eastern Cape", "Nelson Mandela Bay": "Eastern Cape", "King Sabata Dalindyebo": "Eastern Cape",
    "Mnquma": "Eastern Cape", "Mbashe": "Eastern Cape", "Amahlathi": "Eastern Cape",
    # Free State
    "Mangaung": "Free State", "Xhariep": "Free State", "Fezile Dabi": "Free State", 
    "Thabo Mofutsanyana": "Free State", "Lejweleputswa": "Free State", "Letsemeng": "Free State", 
    "Kopanong": "Free State", "Mohokare": "Free State", "Naledi": "Free State", "Tokologo": "Free State", 
    "Tswelopele": "Free State", "Matjhabeng": "Free State", "Masilonyana": "Free State", "Nala": "Free State", 
    "Setsoto": "Free State", "Dihlabeng": "Free State", "Maluti-a-Phofung": "Free State", 
    "Phumelela": "Free State", "Mafube": "Free State", "Metsimaholo": "Free State", "Moqhaka": "Free State", "Ngwathe": "Free State",
    # Limpopo
    "Polokwane": "Limpopo", "Thulamela": "Limpopo", "Makhado": "Limpopo", "Lepelle-Nkumpi": "Limpopo",
    # Mpumalanga
    "Mbombela": "Mpumalanga", "Emalahleni": "Mpumalanga", "Govan Mbeki": "Mpumalanga", "Steve Tshwete": "Mpumalanga",
    # North West
    "Rustenburg": "North West", "Moses Kotane": "North West", "Matlosana": "North West", "Mahikeng": "North West",
    # Northern Cape
    "Sol Plaatje": "Northern Cape", "Dawid Kruiper": "Northern Cape", "Tsantsabane": "Northern Cape"
}

# 2. Apply the mapping (if a municipality isn't in the list, it defaults to "Unknown")
df["Province"] = df["demarcation.label"].map(province_map).fillna("Other")

# 3. Filter to 2025 ONLY (Notice we removed the Free State filter!)
df = df[df["financial_year_end.year"] == 2025]

# 4. Save the data for the whole country
df.to_parquet("all_money.parquet")
print(f"Saved {len(df)} rows for all provinces to all_money.parquet")

# 5. Save the Waste data for the whole country
waste_df = df[df["item.code"].astype(str) == "900"]
waste_df = waste_df.groupby(["Province", "demarcation.label"])["amount.sum"].sum().reset_index()
waste_df = waste_df.sort_values("amount.sum", ascending=False)

waste_df.to_parquet("all_waste.parquet")
print(f"Saved {len(waste_df)} waste records to all_waste.parquet")