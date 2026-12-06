import pandas as pd

df = pd.read_csv("national_tenders.csv", on_bad_lines="skip", low_memory=False)

# Keep only what we need
keep_cols = ["buyer_name", "tender_title", "tender_classification", "tender_period_enddate", "tender_status"]
df = df[keep_cols].copy()

# Rename to match the dashboard
df = df.rename(columns={
    "buyer_name": "buyer",
    "tender_title": "title",
    "tender_classification": "category",
    "tender_period_enddate": "closing_date",
    "tender_status": "status"
})

# Strip quotes from text columns
for col in ["buyer", "title", "category"]:
    df[col] = df[col].astype(str).str.strip('"')

# Clean dates
df["closing_date"] = pd.to_datetime(df["closing_date"], errors="coerce").dt.strftime('%d %b %Y').fillna("Not specified")

# Fill blanks
df = df.fillna("Not specified")

# Add province column — we'll fill it properly later
df["province"] = "National / Provincial"

# Save
df.to_parquet("national_tenders.parquet")
print(f"Saved {len(df)} national/provincial tenders to national_tenders.parquet")
print(df.head(5))