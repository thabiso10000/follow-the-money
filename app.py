from flask import Flask, render_template, request # type: ignore
import pandas as pd # type: ignore

app = Flask(__name__)

print("--- LOADING APP.PY ---")
df = pd.read_csv("tenders.csv")
df = df.fillna("Not specified")
df["closing_date"] = pd.to_datetime(df["closing_date"], errors="coerce").dt.strftime('%d %b %Y').fillna("Not specified")

FS_MUNIS = ["Mangaung", "Xhariep", "Fezile Dabi", "Maluti-a-Phofung", "Masilonyana", "Phumelela", "Tswelopele"]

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
    
    if selected_province == "All Provinces":
        filtered_df = df
    else:
        filtered_df = df[df["province"] == selected_province]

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
        "selected_province": selected_province
    }

    return render_template("index.html", data=dashboard_data)

if __name__ == "__main__":
    app.run(debug=True)