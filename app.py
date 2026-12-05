from flask import Flask, render_template, request  # type: ignore
import pandas as pd # type: ignore

app = Flask(__name__)

print("--- LOADING APP.PY ---")
# 1. Load the Parquet files
raw_awards = pd.read_parquet("awards.parquet")
raw_awards["amount_zar"] = pd.to_numeric(raw_awards["amount_zar"], errors="coerce")

df = pd.read_parquet("tenders.parquet")
df = df.fillna("Not specified")
df["closing_date"] = pd.to_datetime(df["closing_date"], errors="coerce").dt.strftime('%d %b %Y').fillna("Not specified")

# The accurate list of Free State municipalities
FS_MUNIS = [
    # Metro
    "Mangaung", 
    # Districts
    "Xhariep", "Fezile Dabi", "Thabo Mofutsanyana", "Lejweleputswa",
    # Local Municipalities
    "Letsemeng", "Kopanong", "Mohokare", "Naledi", 
    "Tokologo", "Tswelopele", "Matjhabeng", "Masilonyana", "Nala",
    "Setsoto", "Dihlabeng", "Maluti-a-Phofung", "Phumelela",
    "Mafube", "Metsimaholo", "Moqhaka", "Ngwathe"
]

def get_province(row):
    buyer = str(row["buyer"]).lower()
    if "free state" in buyer or any(m.lower() in buyer for m in FS_MUNIS):
        return "Free State"
    elif "gauteng" in buyer:
        return "Gauteng"
    elif "western cape" in buyer or "cape town" in buyer:
        return "Western Cape"
    elif "kwazulu" in buyer or "ethekwini" in buyer:
        return "KwaZulu-Natal"
    elif "limpopo" in buyer:
        return "Limpopo"
    elif "mpumalanga" in buyer:
        return "Mpumalanga"
    elif "northern cape" in buyer:
        return "Northern Cape"
    elif "north west" in buyer:
        return "North West"
    elif "eastern cape" in buyer or "nelson mandela" in buyer or "buffalo city" in buyer:
        return "Eastern Cape"
    else:
        return "National / Other"

df["province"] = df.apply(get_province, axis=1)

@app.route("/")
def index():
    selected_province = request.args.get("province", "Free State")
    search_query = request.args.get("search", "").strip()
    
    # Filter tenders by province
    if selected_province == "All Provinces":
        filtered_df = df
    else:
        filtered_df = df[df["province"] == selected_province]

    # Filter awards by search query (if a search exists)
    search_results = []
    if search_query:
        # Find matches, then drop duplicates so the same tender doesn't show twice
        results_df = raw_awards[raw_awards["supplier"].str.contains(search_query, case=False, na=False)]
        results_df = results_df.drop_duplicates(subset=["ocid"], keep="first")
        results_df = results_df.sort_values("amount_zar", ascending=False).head(20)
        
        for _, row in results_df.iterrows():
            search_results.append({
                "buyer": row["buyer"],
                "supplier": row["supplier"],
                "amount": f"R {row['amount_zar']:,.0f}",
                "ocid": row["ocid"]
            })

    total_tenders = len(filtered_df)
    muni_count = len(filtered_df[filtered_df["buyer"].str.contains("Municipality", case=False, na=False)])
    prov_count = total_tenders - muni_count

    buyer_counts = filtered_df["buyer"].value_counts().head(10).to_dict()
    cat_counts = filtered_df["category"].value_counts().to_dict()
    table_data = filtered_df[["buyer", "title", "category", "closing_date"]].to_dict(orient="records")

    dashboard_data = {
        "buyers": {"labels": list(buyer_counts.keys()), "values": list(buyer_counts.values())},
        "categories": {"labels": list(cat_counts.keys()), "values": list(cat_counts.values())},
        "stats": {"total_tenders": total_tenders, "awarded_tenders": 0, "muni_tenders": muni_count, "prov_tenders": prov_count},
        "table": table_data,
        "selected_province": selected_province,
        "search_query": search_query,
        "search_results": search_results,
        "source_note": "Data sourced from the National Treasury eTenders OCDS API. National Treasury acknowledges the data is in beta and may be incomplete. Some municipalities publish on their own websites or private bulletins instead of this portal."
    }

    return render_template("index.html", data=dashboard_data)

@app.route("/quality")
def quality():
    raw_total = raw_awards["amount_zar"].sum()
    clean_awards = raw_awards.drop_duplicates(subset=["ocid"], keep="first")
    clean_awards = clean_awards[clean_awards["amount_zar"] >= 1000] 
    clean_total = clean_awards["amount_zar"].sum()
    
    top_suspicious = clean_awards.nlargest(5, "amount_zar")[["buyer", "supplier", "amount_zar", "ocid"]].to_dict(orient="records")

    quality_data = {
        "raw_total": f"{raw_total:,.0f}",
        "clean_total": f"{clean_total:,.0f}",
        "saved_amount": f"{(raw_total - clean_total):,.0f}",
        "rows_removed": len(raw_awards) - len(clean_awards),
        "top_suspicious": top_suspicious
    }

    return render_template("quality.html", data=quality_data)

@app.route("/finance")
def finance():
    money_df = pd.read_parquet("fs_money.parquet")
    
    # Group by municipality and sum the amounts
    summary_df = money_df.groupby("demarcation.label")["amount.sum"].sum().reset_index()
    
    # Sort by amount (highest to lowest)
    summary_df = summary_df.sort_values("amount.sum", ascending=False)
    
    # Format for the table
    finance_data = []
    for _, row in summary_df.iterrows():
        finance_data.append({
            "municipality": row["demarcation.label"],
            "amount": f"R {row['amount.sum']:,.0f}"
        })
        
    return render_template("finance.html", data={"finance": finance_data})


@app.route("/waste")
def waste():
    import pandas as pd
    waste_df = pd.read_parquet("fs_waste.parquet")
    waste_df = waste_df.sort_values("amount.sum", ascending=False)
    
    waste_data = []
    for _, row in waste_df.iterrows():
        if row["amount.sum"] > 0: # Only show positive waste amounts
            waste_data.append({
                "municipality": row["demarcation.label"],
                "amount": f"R {row['amount.sum']:,.2f}"
            })
            
    return render_template("waste.html", data={"waste": waste_data})


if __name__ == "__main__":
    app.run(debug=True)