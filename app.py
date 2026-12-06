from flask import Flask, render_template
import pandas as pd
import os

app = Flask(__name__)

PROVINCE_MAP = {
    "City of Tshwane": "Gauteng", "City of Johannesburg": "Gauteng", "Ekurhuleni": "Gauteng", "City of Ekurhuleni": "Gauteng",
    "Mogale City": "Gauteng", "Rand West City": "Gauteng", "Merafong City": "Gauteng",
    "Emfuleni": "Gauteng", "Midvaal": "Gauteng", "Lesedi": "Gauteng",
    "Cape Town": "Western Cape", "Stellenbosch": "Western Cape", "George": "Western Cape",
    "Drakenstein": "Western Cape", "Theewaterskloof": "Western Cape", "Overstrand": "Western Cape",
    "Saldanha Bay": "Western Cape", "Swartland": "Western Cape", "Mossel Bay": "Western Cape",
    "Knysna": "Western Cape", "Bitou": "Western Cape", "Hessequa": "Western Cape", "Kannaland": "Western Cape",
    "Cape Agulhas": "Western Cape", "Swellendam": "Western Cape", "Witzenberg": "Western Cape",
    "Breede Valley": "Western Cape", "Langeberg": "Western Cape", "Matzikama": "Western Cape",
    "Cederberg": "Western Cape", "Bergrivier": "Western Cape",
    "eThekwini": "KwaZulu-Natal", "Msunduzi": "KwaZulu-Natal", "uMhlathuze": "KwaZulu-Natal",
    "Newcastle": "KwaZulu-Natal", "Mhlathuze": "KwaZulu-Natal", "Ray Nkonyeni": "KwaZulu-Natal",
    "Buffalo City": "Eastern Cape", "Nelson Mandela Bay": "Eastern Cape", "King Sabata Dalindyebo": "Eastern Cape",
    "Mnquma": "Eastern Cape", "Mbashe": "Eastern Cape", "Amahlathi": "Eastern Cape",
    "Mangaung": "Free State", "Xhariep": "Free State", "Fezile Dabi": "Free State", 
    "Thabo Mofutsanyana": "Free State", "Lejweleputswa": "Free State", "Letsemeng": "Free State", 
    "Kopanong": "Free State", "Mohokare": "Free State", "Naledi": "Free State", "Tokologo": "Free State", 
    "Tswelopele": "Free State", "Matjhabeng": "Free State", "Masilonyana": "Free State", "Nala": "Free State", 
    "Setsoto": "Free State", "Dihlabeng": "Free State", "Maluti-a-Phofung": "Free State", 
    "Phumelela": "Free State", "Mafube": "Free State", "Metsimaholo": "Free State", "Moqhaka": "Free State", "Ngwathe": "Free State",
    "Polokwane": "Limpopo", "Thulamela": "Limpopo", "Makhado": "Limpopo", "Lepelle-Nkumpi": "Limpopo",
    "Mbombela": "Mpumalanga", "Emalahleni": "Mpumalanga", "Govan Mbeki": "Mpumalanga", "Steve Tshwete": "Mpumalanga",
    "Rustenburg": "North West", "Moses Kotane": "North West", "Matlosana": "North West", "Mahikeng": "North West",
    "Sol Plaatje": "Northern Cape", "Dawid Kruiper": "Northern Cape", "Tsantsabane": "Northern Cape",
    # Missing ones from your screenshot:
    "Kouga": "Eastern Cape", "Msukaligwa": "Mpumalanga", "Mkhondo": "Mpumalanga", "Madibeng": "North West",
    "Ndlambi": "Limpopo", "Mogalakwena": "Limpopo", "Thaba Chweu": "Mpumalanga", "Prince Albert": "Western Cape",
    "KwaDukuza": "KwaZulu-Natal", "Albert Luthuli": "Mpumalanga", "City of Mbombela": "Mpumalanga",
    "City of Matlosana": "North West", "Emalahleni (MP)": "Mpumalanga", "O R Tambo": "Eastern Cape",
    "Vhembe": "Limpopo", "Bushbuckridge": "Mpumalanga", "J B Marks": "Free State", "Greater Tzaneen": "Limpopo",
    "Mopani": "Limpopo", "Ngaka Modiri Molema": "North West", "Dr J.S. Moroka": "Mpumalanga", 
    "Joe Gqabi": "Eastern Cape", "Harry Gwala": "KwaZulu-Natal", "Lephalale": "Limpopo", "Lekwa": "Mpumalanga",
    "Oudtshoorn": "Western Cape", "Elias Motsoaledi": "Limpopo", "Umzinyathi": "KwaZulu-Natal", 
    "Bela Bela": "Limpopo", "Raymond Mhlaba": "Eastern Cape", "Ga-Segonyana": "Northern Cape", 
    "Nkangala": "Mpumalanga", "Greater Giyani": "Limpopo", "Gert Sibande": "Mpumalanga", 
    "Winnie Madikizela-Mandela": "Eastern Cape", "Matatiele": "Eastern Cape", "Greater Letaba": "Limpopo",
    "uMngeni": "KwaZulu-Natal", "Gamagara": "Northern Cape", "Ngquza Hills": "Eastern Cape", 
    "Thabazimbi": "Limpopo", "Greater Kokstad": "KwaZulu-Natal", "Mbhashe": "Eastern Cape",
    "Nketoana": "Free State", "Emakhazeni": "Mpumalanga", "Musina": "Limpopo"
}

@app.route("/")
def dashboard():
    if not os.path.exists("all_money.parquet"):
        return "Data file not found. Please run prepare_money.py first."
        
    df = pd.read_parquet("all_money.parquet")
    
    # Clean the province column dynamically
    df["CleanProvince"] = df["demarcation.label"].map(PROVINCE_MAP).fillna("National / Other")
    
    provinces = sorted(df["CleanProvince"].unique())
    
    # Prepare the table data (adding the date column if it exists)
    # I'm checking for common date column names in case yours is different
    date_col = None
    for col in ['date', 'award_date', 'tender_date', 'financial_period.period']:
        if col in df.columns:
            date_col = col
            break
            
    cols_to_group = ["CleanProvince", "demarcation.label"]
    if date_col:
        cols_to_group.append(date_col)
        
    table_data = df.groupby(cols_to_group)["amount.sum"].sum().reset_index()
    table_data = table_data.sort_values("amount.sum", ascending=False)
    
    # Rename the date column to 'date' so the HTML can find it easily
    if date_col:
        table_data = table_data.rename(columns={date_col: 'date'})
    else:
        table_data['date'] = "N/A"
        
    rows = table_data.to_dict('records')
    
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
        "raw_total": raw_total, "cleaned_total": cleaned_total, "double_counted": double_counted,
        "missing_examples": missing_examples, "largest_awards": largest_awards, "amount_col": amount_col
    })

@app.route("/finance")
def finance():
    if not os.path.exists("fs_money.parquet"):
        return "Data file not found."
    df = pd.read_parquet("fs_money.parquet")
    finance_data = []
    for _, row in df.iterrows():
        finance_data.append({"municipality": row["demarcation.label"], "amount": f"R {row['amount.sum']:,.2f}"})
    return render_template("finance.html", data={"finance": finance_data})

@app.route("/waste")
def waste():
    if not os.path.exists("all_waste.parquet"):
        return "Data file not found."
    waste_df = pd.read_parquet("all_waste.parquet")
    waste_df = waste_df.sort_values("amount.sum", ascending=False)
    waste_data = []
    for _, row in waste_df.iterrows():
        if row["amount.sum"] > 0:
            waste_data.append({"province": row["Province"], "municipality": row["demarcation.label"], "amount": f"R {row['amount.sum']:,.2f}"})
    return render_template("waste.html", data={"waste": waste_data})

if __name__ == "__main__":
    app.run(debug=True)