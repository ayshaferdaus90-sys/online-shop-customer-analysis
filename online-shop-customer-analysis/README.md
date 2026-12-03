# Online Shop Customer Analysis

A small data project with **Python (pandas, scikit-learn)** and a simple **web page (HTML, CSS, JavaScript)**.

I use the orders of a real UK online shop to answer two questions:
1. What kinds of customers does the shop have?
2. Can we predict which customers will buy again?

The result is a web page where you can also **test a customer yourself**: enter days since the last order, number of orders and money spent, and the page shows the customer group and the chance of buying again.

Page: _add your GitHub Pages link here_

## Get the data

Download "Online Retail II" from the UCI Machine Learning Repository:
https://archive.ics.uci.edu/dataset/502/online+retail+ii

Put the file in the `data/` folder and name it `online_retail_II.xlsx` (or `online_retail_II.csv` if you have the csv version).

## How to run

```
pip install -r requirements.txt
python 1_load_and_clean.py
python 2_sales_analysis.py
python 3_customer_segments.py
python 4_repeat_buyer_model.py
python 5_build_page.py
```

Then open `docs/index.html` in your browser.

## What each step does

| Step | File | What happens |
|---|---|---|
| 1 | `1_load_and_clean.py` | loads the data, removes cancelled orders, missing customer ids, bad prices and duplicates |
| 2 | `2_sales_analysis.py` | revenue per month, top products, top countries |
| 3 | `3_customer_segments.py` | RFM (recency, frequency, monetary) and KMeans with 4 groups |
| 4 | `4_repeat_buyer_model.py` | predicts who buys again in the next 90 days (baseline, logistic regression, random forest) |
| 5 | `5_build_page.py` | saves all results for the web page |

## How the prediction works

- Only orders **before 30 June 2011** are used as input (R, F, M).
- The label is: did the customer buy something in the **next 90 days**?
- 25% of the customers are kept for testing.
- The models are compared with a baseline that always gives the most common answer.

## Put the page online (GitHub Pages)

1. Upload this folder to GitHub (the `docs` folder must include `data.js`).
2. Repository **Settings → Pages**.
3. Source: **Deploy from a branch**, branch `main`, folder `/docs`.
4. After a minute the page is online.

## My results

**Data after cleaning:** 5,852 customers, 36,594 orders, about £17.1 million revenue (Dec 2009 – Dec 2011). Cleaning kept 73% of the raw rows.

**4 customer groups** (median values per group):

| Group | Customers | Days since last order | Orders | Spent | Share of revenue |
|---|---|---|---|---|---|
| Top customers | 1,182 | 16 | 13 | £4,905 | 73.3% |
| Regular customers | 1,455 | 184 | 4 | £1,455 | 16.9% |
| Occasional customers | 1,246 | 24 | 3 | £720 | 6.1% |
| Lost customers | 1,969 | 401 | 1 | £276 | 3.7% |

About 20% of the customers (the top group) bring about 73% of the revenue. The biggest group, the lost customers, bought once, a long time ago.

**Who buys again?** 33.9% of 5,013 customers bought again in the 90 days after 30 June 2011.

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Baseline (always "no") | 0.661 | 0 | 0 | 0 |
| Logistic regression | 0.770 | 0.704 | 0.553 | 0.619 |
| Random forest | 0.775 | 0.749 | 0.506 | 0.604 |

Both models beat the baseline by about 11 percentage points. The random forest is a little more precise, but it finds fewer of the customers who really buy again (lower recall). With only 3 features the two models are close, so I use the logistic regression in the web page because it is easy to run in the browser.

## Limits

- Only 3 features (R, F, M).
- One shop, one time period.
- Learning project, not for real business decisions.
- The dataset is not included in this repository. Please download it from the link above.
