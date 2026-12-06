# Rebuild in Power BI

1. **Get data:** Home → Get data → Text/CSV → load `data/daily.csv` and `data/item_sales_monthly.csv` (create them by running `generate_data.py`).
2. **Power Query:** set `date` to Date and every other numeric column to Whole Number.
3. **Measures** (New measure on `daily`):
```DAX
Revenue = SUM(daily[revenue])
Net Profit = SUM(daily[profit])
Net Margin % = DIVIDE([Net Profit], [Revenue])
Customers = SUM(daily[customers])
Spend per Customer = DIVIDE([Revenue], [Customers])
Loss Days = CALCULATE(COUNTROWS(daily), daily[profit] < 0)
```
4. **Visuals:** KPI cards (Revenue, Net Profit, Net Margin %, Loss Days); column + line by `month`; daily profit column chart (green/red by sign); bar of top 10 items from `item_sales_monthly`; weekday average profit; slicer on `month`.
5. **Publish:** File → Publish → Power BI Service. Save a screenshot as `powerbi_dashboard.png` in this repo.
