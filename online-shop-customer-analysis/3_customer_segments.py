# Step 3: group customers with RFM + KMeans
# R = recency   (days since the last order)
# F = frequency (number of orders)
# M = monetary  (total money spent)

import json
import os
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("data/clean.csv", parse_dates=["InvoiceDate"])
os.makedirs("outputs", exist_ok=True)

# "today" = one day after the last order in the data
snapshot = df["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg(
    recency=("InvoiceDate", lambda d: (snapshot - d.max()).days),
    frequency=("Invoice", "nunique"),
    monetary=("Revenue", "sum"),
)
print(rfm.describe().round(1))

# the numbers are very uneven (a few huge customers), so use log
# then scale so that all 3 columns have the same size
log_rfm = np.log1p(rfm)
scaler = StandardScaler()
scaled = scaler.fit_transform(log_rfm)

# 4 groups
kmeans = KMeans(n_clusters=4, n_init=10, random_state=42)
rfm["cluster"] = kmeans.fit_predict(scaled)

# describe every group with the median values
groups = rfm.groupby("cluster").agg(
    customers=("recency", "size"),
    recency=("recency", "median"),
    frequency=("frequency", "median"),
    monetary=("monetary", "median"),
    revenue=("monetary", "sum"),
)
groups["revenue_share"] = groups["revenue"] / groups["revenue"].sum()

# give the groups names with simple rules
names = {}
by_money = groups.sort_values("monetary", ascending=False).index.tolist()
names[by_money[0]] = "Top customers"                      # spend the most
rest = by_money[1:]
lost = groups.loc[rest, "recency"].idxmax()               # longest time since last order
names[lost] = "Lost customers"
rest = [c for c in rest if c != lost]
rest = sorted(rest, key=lambda c: groups.loc[c, "frequency"], reverse=True)
names[rest[0]] = "Regular customers"
names[rest[1]] = "Occasional customers"

groups["name"] = groups.index.map(names)
print()
print(groups.round(2))

# --- save for the web page ---
clusters = []
for c in groups.index:
    clusters.append({
        "name": groups.loc[c, "name"],
        "customers": int(groups.loc[c, "customers"]),
        "median_recency": round(float(groups.loc[c, "recency"])),
        "median_frequency": round(float(groups.loc[c, "frequency"])),
        "median_monetary": round(float(groups.loc[c, "monetary"])),
        "revenue_share": round(float(groups.loc[c, "revenue_share"]) * 100, 1),
        "centroid": [float(x) for x in kmeans.cluster_centers_[c]],
    })

result = {
    "scaler_mean": [float(x) for x in scaler.mean_],
    "scaler_scale": [float(x) for x in scaler.scale_],
    "clusters": clusters,
}

with open("outputs/segments.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("\nsaved outputs/segments.json")
