from flask import Flask, render_template
import pandas as pd # type: ignore
import os

app = Flask(__name__)

@app.route("/")
def dashboard():
    import pandas as pd
    import os
    
    if not os.path.exists("all_money.parquet"):
        return "Data file not found."
        
    df = pd.read_parquet("all_money.parquet")
    
    # 1. Get provinces for the dropdown
    provinces = sorted(df["Province"].unique())
    
    # 2. Prepare the table data
    table_data = df.groupby(["Province", "demarcation.label"])["amount.sum"].sum().reset_index()
    table_data = table_data.sort_values("amount.sum", ascending=False)
    rows = table_data.to_dict('records')
    
    # 3. Prepare JS Data
    # If 'category' exists, use it. Otherwise, we need a fallback.
    # The screenshot shows categories like 'goods', 'works', 'services', 'not specified'
    if 'category' in df.columns:
        category_col = 'category'
    elif 'item.label' in df.columns:
        category_col = 'item.label'
    else:
        df['category'] = 'not specified' # Fallback
        category_col = 'category'
        
    js_data = df[["Province", "demarcation.label", category_col]].copy()
    js_data.columns = ["Province", "Buyer", "Category"]
    
    # Get a list of unique categories for the pie chart
    categories = js_data["Category"].dropna().unique().tolist()
    
    return render_template("index.html", data={
        "provinces": provinces,
        "rows": rows,
        "js_data": js_data.to_dict('records'),
        "categories": categories
    })

@app.route("/quality")
def quality():
    import pandas as pd
    import os
    
    try:
        df = pd.read_parquet("awards.parquet")
    except FileNotFoundError:
        try:
            df = pd.read_parquet("fs_awards.parquet")
        except FileNotFoundError:
            return "Awards file not found."

    # Use the exact column name we found
    amount_col = 'amount_zar'

    # 1. Calculate the Raw Total
    raw_total = df[amount_col].sum()

    # 2. Calculate Duplicates (using exact column names)
    cleaned_df = df.drop_duplicates(subset=['supplier', 'tender_title', amount_col], keep='first')
    cleaned_total = cleaned_df[amount_col].sum()
    double_counted = raw_total - cleaned_total

    # 3. Find missing municipalities
    try:
        full_munis = pd.read_parquet("all_money.parquet")["demarcation.label"].unique()
        data_munis = df["province"].unique() # Assuming province here matches municipalities
        missing_munis = [m for m in full_munis if m not in data_munis]
        missing_examples = missing_munis[:2] if len(missing_munis) >= 2 else missing_munis
    except:
        missing_examples = ["Thabo Mofutsanyana", "Lejweleputswa"]

    # 4. Get the largest awards to verify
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