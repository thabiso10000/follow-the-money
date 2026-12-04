import pandas as pd
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 55)

t = pd.read_csv("tenders.csv")
a = pd.read_csv("awards.csv")
a["amount_zar"] = pd.to_numeric(a["amount_zar"], errors="coerce")

print("Unique tenders:", len(t), "| award rows:", len(a))

print("\n--- AWARD AMOUNTS ---")
print("Missing amount:", a["amount_zar"].isna().sum())
print("Zero or under R1,000:", (a["amount_zar"] < 1000).sum())
print("Total: R{:,.0f}".format(a["amount_zar"].sum()))

print("\n--- LARGEST 10 AWARDS ---")
print(a.nlargest(10, "amount_zar")[["buyer", "supplier", "amount_zar"]])

print("\n--- TOP 10 SUPPLIERS BY TOTAL VALUE ---")
print(a.groupby("supplier")["amount_zar"].agg(["count", "sum"])
        .sort_values("sum", ascending=False).head(10))

print("\n--- TOP 10 BUYERS BY AWARDED VALUE ---")
print(a.groupby("buyer")["amount_zar"].agg(["count", "sum"])
        .sort_values("sum", ascending=False).head(10))

print("\n--- TENDER CATEGORIES ---")
print(t["category"].value_counts())

muni = t[t["buyer"].str.contains("Municipality", case=False, na=False)]
print("\nMunicipal tenders:", len(muni), "from", muni["buyer"].nunique(), "municipalities")
print(muni["buyer"].value_counts().head(15))