# TOUR (Taste Of Urban Rasoi) – Restaurant Analytics Dashboard

A business analytics project for **TOUR – Taste Of Urban Rasoi** (Nahar Bypass, Padarauna Road, Kasia, Kushinagar), a family restaurant with a **4.5-star Google rating** serving dine-in, takeaway and Zomato/Swiggy orders.

It answers: how much does the restaurant earn each day and month, where do the costs go, which items and days make money, when does a day end in a loss, and how many customers are needed to break even or hit a yearly profit target.

> **About the data (please read):** the **menu items, prices and the staff and electricity costs are the restaurant's real figures**. Daily customers, item mix, food-cost ratios, channel split, Zomato/Swiggy commissions and the gas/marketing/maintenance costs are **assumptions**. Item volume is **calibrated so the 12-month profit matches the owner's own estimate of about ₹9 lakh**. This is a model, not an export of billing records. To use real records, replace `data/daily.csv` and `data/item_sales_monthly.csv` with a billing export in the same columns.

**Live dashboard:** https://techastra25.github.io/tour-restaurant-analytics/

## Files
| File | Purpose |
|---|---|
| `index.html` | The finished interactive dashboard, opens live on GitHub Pages |
| `generate_data.py` | The whole model: reads the menu, simulates 12 months, calibrates, writes the CSVs and the dashboard |
| `dashboard_template.html` | Dashboard layout used by the script |
| `POWERBI_GUIDE.md` | Steps to rebuild the dashboard in Power BI |

## Cost inputs
| Cost | Monthly | Source |
|---|---|---|
| Chef | ₹21,000 | Owner |
| Waiters (2 × ₹15,000) | ₹30,000 | Owner |
| Helper | ₹12,000 | Owner |
| Electricity | ₹7,000 | Owner |
| Gas / LPG, marketing, maintenance, water and misc. | ₹19,000 | Assumed |
| Groceries, meat and eggs, beverages and dairy | ~38% of sales | Assumed ratios per category |
| Zomato 22% / Swiggy 20% commission, packaging ₹10 per takeaway/delivery order | | Assumed |

## Run it
```bash
pip install pandas numpy
python generate_data.py
```
This writes the CSV files into a `data/` folder and rebuilds `dashboard.html`.

## Live link (GitHub Pages)
Settings → Pages → Source: `main` branch, `/ (root)` → Save.

## Tools
Python, Pandas, NumPy, Chart.js.
