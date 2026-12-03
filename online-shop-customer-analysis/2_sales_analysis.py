# Step 2: simple sales analysis (revenue per month, top products, top countries)

import json
import os
import pandas as pd

df = pd.read_csv("data/clean.csv", parse_dates=["InvoiceDate"])
os.makedirs("outputs", exist_ok=True)

# --- overall numbers ---
summary = {
    "customers": int(df["CustomerID"].nunique()),
    "orders": int(df["Invoice"].nunique()),
    "revenue": round(float(df["Revenue"].sum())),
    "first_date": str(df["InvoiceDate"].min().date()),
    "last_date": str(df["InvoiceDate"].max().date()),
}
print(summary)

# --- revenue per month ---
df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
monthly = df.groupby("Month")["Revenue"].sum().round().reset_index()
print()
print(monthly.tail())

# --- top 10 products by revenue ---
top_products = df.groupby("Description")["Revenue"].sum()
top_products = top_products.sort_values(ascending=False).head(10).round().reset_index()
print()
print(top_products)

# --- top 5 countries by revenue ---
top_countries = df.groupby("Country")["Revenue"].sum()
top_countries = top_countries.sort_values(ascending=False).head(5).round().reset_index()
print()
print(top_countries)

result = {
    "summary": summary,
    "monthly": monthly.rename(columns={"Month": "label", "Revenue": "value"}).to_dict("records"),
    "top_products": top_products.rename(columns={"Description": "label", "Revenue": "value"}).to_dict("records"),
    "top_countries": top_countries.rename(columns={"Country": "label", "Revenue": "value"}).to_dict("records"),
}

with open("outputs/sales.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("\nsaved outputs/sales.json")
