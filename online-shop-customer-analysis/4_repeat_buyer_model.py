# Step 4: predict which customers buy again
# Look only at orders BEFORE the cut-off date, then check who buys in the next 90 days.
# This way the model never sees the future.

import json
import os
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("data/clean.csv", parse_dates=["InvoiceDate"])
os.makedirs("outputs", exist_ok=True)

cutoff = pd.Timestamp("2011-06-30")
future_end = cutoff + pd.Timedelta(days=90)

past = df[df["InvoiceDate"] <= cutoff]
future = df[(df["InvoiceDate"] > cutoff) & (df["InvoiceDate"] <= future_end)]

# features from the past (same R, F, M as in step 3)
snapshot = cutoff + pd.Timedelta(days=1)
rfm = past.groupby("CustomerID").agg(
    recency=("InvoiceDate", lambda d: (snapshot - d.max()).days),
    frequency=("Invoice", "nunique"),
    monetary=("Revenue", "sum"),
)

# label: 1 = the customer bought something in the next 90 days
rfm["buys_again"] = rfm.index.isin(future["CustomerID"].unique()).astype(int)
print("customers:", len(rfm))
print("buy again:", f"{rfm['buys_again'].mean():.0%}")
print()

X = np.log1p(rfm[["recency", "frequency", "monetary"]])
y = rfm["buys_again"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# 3 models: a "dumb" baseline, logistic regression, random forest
models = {
    "Baseline (always the most common answer)": DummyClassifier(strategy="most_frequent"),
    "Logistic regression": LogisticRegression(max_iter=1000),
    "Random forest": RandomForestClassifier(n_estimators=200, max_depth=5, random_state=42),
}

rows = []
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred, labels=[0, 1]).ravel()
    rows.append({
        "name": name,
        "accuracy": round(accuracy_score(y_test, pred), 3),
        "precision": round(precision_score(y_test, pred, zero_division=0), 3),
        "recall": round(recall_score(y_test, pred, zero_division=0), 3),
        "f1": round(f1_score(y_test, pred, zero_division=0), 3),
        "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn),
    })

table = pd.DataFrame(rows)
print(table[["name", "accuracy", "precision", "recall", "f1"]].to_string(index=False))

# --- save for the web page (the logistic regression runs in the browser) ---
lr = models["Logistic regression"]
result = {
    "cutoff": str(cutoff.date()),
    "days_ahead": 90,
    "customers": int(len(rfm)),
    "buy_again_share": round(float(y.mean()) * 100, 1),
    "models": rows,
    "scaler_mean": [float(x) for x in scaler.mean_],
    "scaler_scale": [float(x) for x in scaler.scale_],
    "coef": [float(x) for x in lr.coef_[0]],
    "intercept": float(lr.intercept_[0]),
}

with open("outputs/model.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("\nsaved outputs/model.json")
