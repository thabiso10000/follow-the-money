import pandas as pd
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 70)

t = pd.read_csv("tenders.csv")

# All buyers that mention Free State, plus any buyer with 'Municipality'
fs_name = t[t["buyer"].str.contains("Free State", case=False, na=False)]
print("--- BUYERS WITH 'Free State' IN NAME ---")
print(fs_name["buyer"].value_counts())
print("Total tenders:", len(fs_name))

muni = t[t["buyer"].str.contains("Municipality", case=False, na=False)]
print("\n--- ALL MUNICIPAL BUYERS (to spot Free State ones) ---")
print(muni["buyer"].value_counts().to_string())