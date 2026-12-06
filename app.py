from flask import Flask, render_template
import pandas as pd
import os

app = Flask(__name__)

# Official South African Municipalities mapping to Provinces
PROVINCE_MAP = {
    # Gauteng
    "City of Tshwane": "Gauteng", "City of Johannesburg": "Gauteng", "Ekurhuleni": "Gauteng", "City of Ekurhuleni": "Gauteng",
    "Mogale City": "Gauteng", "Rand West City": "Gauteng", "Merafong City": "Gauteng",
    "Emfuleni": "Gauteng", "Midvaal": "Gauteng", "Lesedi": "Gauteng",
    # Western Cape
    "Cape Town": "Western Cape", "Stellenbosch": "Western Cape", "George": "Western Cape",
    "Drakenstein": "Western Cape", "Theewaterskloof": "Western Cape", "Overstrand": "Western Cape",
    "Saldanha Bay": "Western Cape", "Swartland": "Western Cape", "Mossel Bay": "Western Cape",
    "Knysna": "Western Cape", "Bitou": "Western Cape", "Hessequa": "Western Cape", "Kannaland": "Western Cape",
    "Cape Agulhas": "Western Cape", "Swellendam": "Western Cape", "Witzenberg": "Western Cape",
    "Breede Valley": "Western Cape", "Langeberg": "Western Cape", "Matzikama": "Western Cape",
    "Cederberg": "Western Cape", "Bergrivier": "Western Cape",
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

@app.route("/")
def dashboard():
    if not os.path.exists("all_money.parquet"):
        return "Data file not found. Please run prepare_money.py first."
        
    df = pd.read_parquet("all_money.parquet")
    
    # 1. Clean the province column dynamically
    df["CleanProvince"] = df["demarcation.label"].map(PROVINCE_MAP).fillna("National / Other")
    
    # 2. Get provinces for the dropdown
    provinces = sorted(df["CleanProvince"].unique())
    
    # 3. Prepare the table data
    table_data = df.groupby(["CleanProvince", "demarcation.label"])["amount.sum"].sum().reset_index()
    table_data = table_data.sort_values("amount.sum", ascending=False)
    rows = table_data.to_dict('records')
    
    # 4. Prepare JS Data for Charts
    # If 'category' exists, use it. Otherwise, use 'item.label'
    cat_col = 'category' if 'category' in df.columns else 'item.label'
    
    js_data = df[["CleanProvince", "demarcation.label", cat_col]].copy()
    js_data.columns = ["Province", "Buyer", "Category"]
    
    return render_template("index.html", data={
        "provinces": provinces,
        "rows": rows,
        "js_data": js_data.to_dict('records')
    })

@app.route("/quality")
def quality():
    try:
        df = pd.read_parquet("awards.parquet")
    except FileNotFoundError:
        try:
            df = pd.read_parquet("fs_awards.parquet")
        except FileNotFoundError:
            return "Awards file not found."

    amount_col = 'amount_zar' if 'amount_zar' in df.columns else 'amount.sum'

    raw_total = df[amount_col].sum()
    
    cleaned_df = df.drop_duplicates(subset=['supplier', 'tender_title', amount_col], keep='first')
    cleaned_total = cleaned_df[amount_col].sum()
    double_counted = raw_total - cleaned_total

    try:
        full_munis = pd.read_parquet("all_money.parquet")["demarcation.label"].unique()
        data_munis = df["province"].unique() if "province" in df.columns else []
        missing_munis = [m for m in full_munis if m not in data_munis]
        missing_examples = missing_munis[:2] if len(missing_munis) >= 2 else missing_munis
    except:
        missing_examples = ["Thabo Mofutsanyana", "Lejweleputswa"]

    df = df.sort_values(by=amount_col, ascending=False)
    largest_awards = df.head(50).to_dict('records')

    return render_template("quality.html", data={
        "raw_total": raw_total,
        "cleaned_total": cleaned_total,
        "double_counted": double_counted,
        "missing_examples": missing_examples,
        "largest_awards": largest_awards,
        "amount_col": amount_col
    })

@app.route("/finance")
def finance():
    if not os.path.exists("fs_money.parquet"):
        return "Data file not found. Please run prepare_money.py first."
    df = pd.read_parquet("fs_money.parquet")
    
    finance_data = []
    for _, row in df.iterrows():
        finance_data.append({
            "municipality": row["demarcation.label"],
            "amount": f"R {row['amount.sum']:,.2f}"
        })
    return render_template("finance.html", data={"finance": finance_data})

@app.route("/waste")
def waste():
    if not os.path.exists("all_waste.parquet"):
        return "Data file not found. Please run prepare_money.py first."
        
    waste_df = pd.read_parquet("all_waste.parquet")
    waste_df = waste_df.sort_values("amount.sum", ascending=False)
    
    waste_data = []
    for _, row in waste_df.iterrows():
        if row["amount.sum"] > 0:
            waste_data.append({
                "province": row["Province"],
                "municipality": row["demarcation.label"],
                "amount": f"R {row['amount.sum']:,.2f}"
            })
            
    return render_template("waste.html", data={"waste": waste_data})

if __name__ == "__main__":
    app.run(debug=True)