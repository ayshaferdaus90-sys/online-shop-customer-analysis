# Step 1: load the raw data and clean it
# Data: "Online Retail II" (UCI), orders of a UK online shop 2009-2011

import os
import pandas as pd

xlsx_file = "data/online_retail_II.xlsx"
csv_file = "data/online_retail_II.csv"

# the dataset comes as Excel (2 sheets) or as one csv file
if os.path.exists(xlsx_file):
    print("reading Excel file, this can take a minute...")
    sheets = pd.read_excel(xlsx_file, sheet_name=None)
    df = pd.concat(sheets.values(), ignore_index=True)
elif os.path.exists(csv_file):
    df = pd.read_csv(csv_file, encoding="latin1")
else:
    print("Data file not found. See README, step 'Get the data'.")
    raise SystemExit

df = df.rename(columns={"Customer ID": "CustomerID"})
print("raw rows:", len(df))
print()
print(df.isna().sum())
print()

# --- cleaning ---
start = len(df)

# 1. rows without customer id can not be used for customer analysis
df = df.dropna(subset=["CustomerID"])
print("after removing missing customer id:", len(df))

# 2. cancelled orders have an invoice number that starts with C
df = df[~df["Invoice"].astype(str).str.startswith("C")]
print("after removing cancelled orders:  ", len(df))

# 3. quantity and price must be positive
df = df[(df["Quantity"] > 0) & (df["Price"] > 0)]
print("after removing bad quantity/price:", len(df))

# 4. exact duplicate rows
df = df.drop_duplicates()
print("after removing duplicates:        ", len(df))

# 5. rows that are not products (postage, manual entries, bank charges ...)
#    real products have a stock code that starts with a number
df = df[df["StockCode"].astype(str).str.match(r"^\d")]
print("after removing non-product rows:  ", len(df))

# --- new columns ---
df["CustomerID"] = df["CustomerID"].astype(int)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Revenue"] = df["Quantity"] * df["Price"]

print()
print(f"kept {len(df)} of {start} rows ({len(df) / start:.0%})")
print("dates:", df["InvoiceDate"].min().date(), "to", df["InvoiceDate"].max().date())

df.to_csv("data/clean.csv", index=False)
print("saved data/clean.csv")
