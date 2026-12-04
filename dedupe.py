import pandas as pd
pd.set_option("display.width", 250)

a = pd.read_csv("awards.csv")
a["amount_zar"] = pd.to_numeric(a["amount_zar"], errors="coerce")

print("Before:", len(a), "rows, total R{:,.0f}".format(a["amount_zar"].sum()))

# 1. Drop exact duplicate ocids (same award republished)
a = a.drop_duplicates(subset=["ocid"], keep="first")

# 2. Drop placeholder amounts
a = a[a["amount_zar"] >= 1000]

print("After: ", len(a), "rows, total R{:,.0f}".format(a["amount_zar"].sum()))
print("Median: R{:,.0f}".format(a["amount_zar"].median()))
top10 = a["amount_zar"].nlargest(10).sum()
print("Top 10 = {:.0f}% of total".format(100*top10/a["amount_zar"].sum()))

print("\n--- TOP 10 SUPPLIERS BY VALUE (deduped) ---")
print(a.groupby("supplier")["amount_zar"].agg(["count","sum"])
        .sort_values("sum", ascending=False).head(10))

print("\n--- TOP 10 BUYERS BY VALUE (deduped) ---")
print(a.groupby("buyer")["amount_zar"].agg(["count","sum"])
        .sort_values("sum", ascending=False).head(10))

a.to_csv("awards_clean.csv", index=False, encoding="utf-8-sig")
print("\nSaved awards_clean.csv")