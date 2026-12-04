import pandas as pd
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 60)
pd.set_option("display.max_columns", None)

a = pd.read_csv("awards.csv")
a["amount_zar"] = pd.to_numeric(a["amount_zar"], errors="coerce")
a["link"] = "https://www.etenders.gov.za/Home/opportunities?id=" + a["ocid"].str.split("-").str[-1]

print("Median award: R{:,.0f}".format(a["amount_zar"].median()))
print("Mean award:   R{:,.0f}".format(a["amount_zar"].mean()))

top10 = a["amount_zar"].nlargest(10).sum()
print("Top 10 awards = {:.0f}% of total value".format(100 * top10 / a["amount_zar"].sum()))

print("\n--- POSSIBLE DUPLICATES (same buyer, supplier, amount) ---")
dups = a[a.duplicated(["buyer", "supplier", "amount_zar"], keep=False)]
print("Rows involved:", len(dups))
print(dups.sort_values("amount_zar", ascending=False)
          [["ocid", "buyer", "supplier", "amount_zar"]].head(12).to_string())

print("\n--- 15 LARGEST AWARDS WITH LINKS TO CHECK ---")
top = a.nlargest(15, "amount_zar")[["buyer", "tender_title", "supplier", "amount_zar", "link"]].copy()
top["amount_zar"] = top["amount_zar"].map("R{:,.0f}".format)
print(top.to_string())

print("\n--- SMALL AWARDS (under R1,000) ---")
print(a[a["amount_zar"] < 1000][["buyer", "supplier", "amount_zar"]].to_string())