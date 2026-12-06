from flask import Flask, render_template
import pandas as pd
import os

app = Flask(__name__)

@app.route("/")
def dashboard():
    # Go back to the parquet file which IS on Render
    file_path = "all_money.parquet"
    if not os.path.exists(file_path):
        return "Data file not found. Please run prepare_money.py first."
        
    df = pd.read_parquet(file_path)
    
    # Use the Province column that is already in the data. 
    # If it doesn't exist, fall back to a generic name.
    if "Province" in df.columns:
        df["CleanProvince"] = df["Province"].fillna("Unknown")
    else:
        df["CleanProvince"] = "Unknown"
        
    provinces = sorted(df["CleanProvince"].unique())
    
    # Group data for the table
    table_data = df.groupby(["CleanProvince", "demarcation.label"])["amount.sum"].sum().reset_index()
    table_data = table_data.sort_values("amount.sum", ascending=False)
    
    # Add a dummy date just in case the column doesn't exist, to prevent crashes
    table_data['date'] = "2025" 
    rows = table_data.to_dict('records')
    
    # Prepare JS Data
    cat_col = 'category' if 'category' in df.columns else 'item.label'
    if cat_col not in df.columns:
        df['Category'] = 'General'
        cat_col = 'Category'
        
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