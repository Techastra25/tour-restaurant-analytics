"""TOUR (Taste Of Urban Rasoi), Kasia, Kushinagar: restaurant business model + dashboard.

REAL inputs : the printed menu and prices, and the monthly costs given by the owner
              (chef, 2 waiters, helper, electricity).
ASSUMED     : daily volumes, item mix, food-cost ratios, channel split, commissions, other costs.
CALIBRATED  : item volume is tuned so the 12-month profit matches the owner's estimate (~Rs 9 lakh).
These are modeled figures, NOT billing records. Replace data/ with a billing export to use real data.
Run: python generate_data.py  -> writes data/*.csv and dashboard.html
"""
import json, re
import numpy as np, pandas as pd
from pathlib import Path

G, M, B = "Grocery & Raw Materials", "Meat & Eggs", "Beverages & Dairy"
# category: (cost group, assumed food-cost ratio, popularity weight, "item price[/full price], ...")
MENU = {
 "Breakfast": (G,.35,1.5,"Aloo Puri (4 Pc) 50, Chole Puri (4 Pc) 60, Chole Bhature (2 Pc) 60, Aloo Paratha 40, Aloo Pyaz Paratha 45, Gobhi Paratha 50, Mix Paratha 60, Paneer Paratha 70, Poha 40, Upma 50, Bun Maska 25, Bun Maska Jam 30, Bread Toast (2 Pc) 25, Bread Toast Jam (2 Pc) 30, Veg Sandwich 50, Veg Grilled Sandwich 70, Paneer Grilled Sandwich 90, Chicken Sandwich 100, Bread Omelette 50"),
 "Tea & Coffee": (B,.25,2.5,"Tea 15, Black Tea 15, Masala Tea 20, Lemon Tea 15, Green Tea 20, Hot Coffee 20, Cold Coffee (Ice) 60, Cold Coffee (Ice Cream) 80, Chocolate Coffee 90"),
 "Shakes": (B,.38,.9,"Banana Shake 50, Strawberry Shake 60, Mango Shake 60, Chocolate Shake 70, Oreo Shake 80"),
 "Juices": (B,.40,.5,"Orange Juice 50, Pineapple Juice 50, Apple Juice 60, Mixed Fruit Juice 60, Pomegranate Juice 60"),
 "Mocktails": (B,.30,.3,"Virgin Mojito 100, Blue Lagoon 120"),
 "Burgers": (G,.38,1.0,"Aloo Tikki Burger 40, Aloo Tikki Cheese Burger 50, Veg Burger 40, Chicken Burger 70, Cheese Chicken Burger 80"),
 "Snacks": (G,.33,1.0,"French Fries 50, Peri Peri French Fries 60, Cheese Loaded Fries 70, Chilli Potato 60, Veg Manchurian (Dry) 70, Veg Manchurian (Gravy) 80, Chilli Paneer (Dry/Gravy) 120"),
 "Pizza": (G,.40,.6,"Classic Pizza 99, Farm Fresh Pizza 129, Tandoori Paneer Pizza 139, Margherita Pizza 139, Cheese Loaded Veg Pizza 159, TOUR Special Pizza 199"),
 "Pakoda": (G,.30,.5,"Aloo Pakoda 50, Pyaz Pakoda 50, Mix Veg Pakoda 60, Paneer Pakoda 100"),
 "Maggie": (G,.30,.8,"Plain Maggie 40, Veg Maggie 50, Paneer Maggie 60, Egg Maggie 70, Chicken Maggie 90, Cheese Corn Maggie 70"),
 "Extras": (G,.30,.7,"Peanut Masala 50, Chana Kolhapuri 50, Dry Papad 10, Fry Papad 15, Masala Papad 35"),
 "Rolls": (G,.35,.6,"Veg Roll 40, Paneer Roll 60, Egg Roll 60, Chicken Roll 80"),
 "Noodles": (G,.32,.9,"Veg Noodles 40, Veg Hakka Noodles 50, Paneer Noodles 60, Veg Chilli Garlic Noodles 50, Schezwan Noodles 50, Egg Noodles 60, Chicken Noodles 70, Chilli Garlic Chicken Noodles 70, Schezwan Chicken Noodles 70"),
 "Fried Rice": (G,.33,.9,"Veg Fried Rice 50, Paneer Fried Rice 70, Schezwan Fried Rice 50, Egg Fried Rice 60, Chicken Fried Rice 80, Schezwan Chicken Fried Rice 80"),
 "Soup": (G,.30,.4,"Veg Manchow Soup 50, Tomato Soup 50, Creamy Soup 60, TOUR Special Soup 70, Chicken Soup 70"),
 "Non-Veg Starters": (M,.40,.8,"Chicken Fry 80, Chicken Roast 100, Chicken 65 100, Chicken Lollipop 120, Chilli Chicken (Dry) 120, Chilli Chicken (Gravy) 130"),
 "Rice": (G,.30,1.5,"Plain Rice 50, Jeera Rice 60, Masala Rice 60, Matar Pulao 70, Curd Rice 80, Veg Pulao 80, TOUR Special Rice 100"),
 "Veg Biryani": (G,.35,.8,"Veg Biryani 80, Paneer Biryani 100"),
 "Non-Veg Biryani": (M,.42,.9,"Egg Biryani 80, Hyderabadi Chicken Biryani 90, Kolkata Chicken Biryani 100, Kolhapuri Chicken Biryani 90, TOUR Special Mutton Biryani 160"),
 "Raita": (B,.30,.6,"Plain Curd 30, Bundi Raita 40, Veg Raita 45, Cucumber Raita 40, Fruit Raita 60"),
 "Dal": (G,.30,1.2,"Plain Dal 60/100, Dal Fry 70/120, Dal Tadka 80/140, Dal Butter Fry 80/140, Dal Makhani 90/160, TOUR Special Dal 100/180"),
 "Veg Sabji": (G,.30,1.5,"Aloo Jeera 60/100, Aloo Matar 70/110, Aloo Shimla 70/110, Sev Tamatar 80/140, Doodh Sev Bhaji 80/140, Mix Veg 100/180, Veg Jhalfrezi 110/190, Veg Kolhapuri 110/190, Mushroom Masala 100/180, Matar Mushroom 110/190"),
 "Paneer Sabji": (G,.42,1.5,"Matar Paneer 110/200, Shahi Paneer 150/260, Kadai Paneer 120/220, Paneer Masala 120/220, Paneer Butter Masala 140/250, Paneer Lababdar 140/250, Paneer Do Pyaza 130/230, Palak Paneer 130/230, TOUR Special Paneer 200"),
 "Egg Dishes": (M,.35,.6,"Egg Bhurji 40/80, Egg Curry 70/120, Egg Masala 80/130, Egg Ghotala Curry 70/120"),
 "Chicken Main Course": (M,.40,1.5,"Chicken Curry (Desi Style) 100/180, Chicken Curry (Hotel Style) 110/200, Masala Chicken 110/200, Butter Chicken Masala 130/250, Kadhai Chicken 130/250, Chicken Kolhapuri 130/250, Chicken Do Pyaza 130/250, Chicken Rogan Josh 140/260, TOUR Special Handi Chicken 220"),
 "Mutton Main Course": (M,.50,.5,"Mutton Curry 150/280, Mutton Masala 150/280, Mutton Do-Pyaza 160/300, Mutton Rogan Josh 160/300, TOUR Special Handi Mutton 280, TOUR Special Nawabi Mutton 250/480"),
 "Roti & Paratha": (G,.30,3.0,"Tawa Roti 8, Tawa Butter Roti 10, Ghee Roti 12, Plain Paratha 20, Malabar Paratha (Lachcha) 40, Missi Roti 35, Plain Naan 40, Butter Naan 45"),
 "Specials (added)": (M,.42,.3,"Triple Rice 400, Mughlai Kabab 350"),
}
CHANNELS = {"Dine-in": (.55, 0), "Takeaway": (.12, 0), "Zomato": (.18, 22), "Swiggy": (.15, 20)}  # share, assumed commission %
FIXED = {"Chef": 21000, "Waiters (2)": 30000, "Helper": 12000, "Electricity": 7000,   # given by owner
         "Gas / LPG": 9000, "Marketing": 3000, "Maintenance": 3000, "Water & Misc": 4000}  # assumed
PACK_PER_ORDER, TARGET = 10, 900000
BASE_CUSTOMERS = 65  # owner: about 60-70 customers a day
WEEKDAY = [.90, .90, .95, 1.0, 1.10, 1.20, 1.20]
MONTH = {12: 1.10, 1: 1.08, 2: 1.05, 3: 1.0, 4: .97, 5: .93, 6: .90, 7: .85, 8: .87, 9: .95, 10: 1.02, 11: 1.10}

rows = []
for cat, (grp, ratio, w, txt) in MENU.items():
    for part in txt.split(", "):
        name, p1, p2 = re.match(r"(.+?) (\d+)(?:/(\d+))?$", part).groups()
        if p2:
            rows += [(f"{name} (Half)", cat, grp, int(p1), ratio, w * .6), (f"{name} (Full)", cat, grp, int(p2), ratio, w * .4)]
        else:
            rows.append((name, cat, grp, int(p1), ratio, w))
menu = pd.DataFrame(rows, columns=["item", "category", "cost_group", "price", "cost_ratio", "w"])
menu["w"] *= (60 / menu.price) ** 0.4          # cheaper items sell more often
P = (menu.w / menu.w.sum()).values
PRICE, COST = menu.price.values.astype(float), menu.price.values * menu.cost_ratio.values
GROUPS = [G, M, B]
COMM = sum(s * c / 100 for s, c in CHANNELS.values())
PACK = PACK_PER_ORDER * sum(s for ch, (s, c) in CHANNELS.items() if ch != "Dine-in")

days = pd.date_range("2025-12-01", "2026-11-30")
n = len(days)
MU = BASE_CUSTOMERS * np.array([WEEKDAY[d.weekday()] * MONTH[d.month] for d in days]) * (1 + .06 * np.arange(n) / n)
DIM = days.days_in_month.values
FIXED_DAILY = {k: v / DIM for k, v in FIXED.items()}
FIX_DAY = sum(FIXED_DAILY.values())

def sim(k, seed=7):
    rng = np.random.default_rng(seed)
    cust = rng.poisson(MU); items = rng.poisson(cust * k)
    qty = np.vstack([rng.multinomial(m, P) for m in items])
    rev = qty @ PRICE
    cg = [qty @ (COST * (menu.cost_group.values == g)) for g in GROUPS]
    profit = rev - sum(cg) - rev * COMM - cust * PACK - FIX_DAY
    return cust, items, qty, rev, cg, profit

lo, hi = .3, 12.
for _ in range(40):                              # calibrate items per customer to the owner's profit estimate
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if sim(mid)[5].sum() < TARGET else (lo, mid)
K = hi
cust, items, qty, rev, cg, profit = sim(K)

d = pd.DataFrame({"date": days.date, "weekday": days.strftime("%a"), "customers": cust, "items": items,
                  "revenue": rev.round(), "cogs_grocery": cg[0].round(), "cogs_meat": cg[1].round(), "cogs_beverage": cg[2].round(),
                  "commission": (rev * COMM).round(), "packaging": (cust * PACK).round(), "fixed_cost": FIX_DAY.round(),
                  "profit": profit.round()})
for ch, (s, c) in CHANNELS.items():
    d["rev_" + ch.lower().replace("-", "")] = (rev * s).round()
d["month"] = days.strftime("%Y-%m")
im = pd.DataFrame(qty, columns=menu.item); im["month"] = d.month.values
im = im.groupby("month").sum().T.stack().reset_index(); im.columns = ["item", "month", "qty"]
im = im.merge(menu[["item", "category", "price"]], on="item"); im["revenue"] = im.qty * im.price
# 30-day outlook (expected values, Dec 2026)
fd = pd.date_range("2026-12-01", periods=30)
fmu = np.array([BASE_CUSTOMERS * WEEKDAY[x.weekday()] * MONTH[12] * (1 + .06 * (n + j) / n) for j, x in enumerate(fd)])
er, ec = K * (P @ PRICE), [K * (P @ (COST * (menu.cost_group.values == g))) for g in GROUPS]
frev = fmu * er
fprofit = frev - fmu * sum(ec) - frev * COMM - fmu * PACK - sum(FIXED.values()) / 31
fc = pd.DataFrame({"date": fd.date, "expected_customers": fmu.round(), "expected_revenue": frev.round(), "expected_profit": fprofit.round()})

Path("data").mkdir(exist_ok=True)
menu.drop(columns="w").to_csv("data/menu.csv", index=False); d.to_csv("data/daily.csv", index=False)
im.to_csv("data/item_sales_monthly.csv", index=False); fc.to_csv("data/forecast_next_30_days.csv", index=False)

fixed_year = {k: v.sum() for k, v in FIXED_DAILY.items()}
exp = [(G, cg[0].sum()), (M, cg[1].sum()), (B, cg[2].sum()), ("Platform commission", (rev * COMM).sum()), ("Packaging", (cust * PACK).sum())] + list(fixed_year.items())
exp_df = pd.DataFrame(exp, columns=["expense", "annual"]); exp_df["monthly_avg"] = exp_df.annual / 12
exp_df.round().to_csv("data/expenses_summary.csv", index=False)
tot_rev, tot_profit, tot_cust = rev.sum(), profit.sum(), cust.sum()
cpc = (rev.sum() - sum(c.sum() for c in cg) - (rev * COMM).sum() - (cust * PACK).sum()) / tot_cust
fixed_y = sum(fixed_year.values())
mg = d.groupby("month")[["revenue", "profit"]].sum()
wk = d.groupby("weekday").profit.mean().reindex(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
ib = im.groupby("item").revenue.sum().sort_values(ascending=False)
cb = im.groupby("category").revenue.sum().sort_values(ascending=False)
lossdays = int((profit < 0).sum()); best = d.loc[d.profit.idxmax()]
ins = [f"Over 12 months the model shows revenue of ₹{tot_rev/1e5:.1f} L and net profit of ₹{tot_profit/1e5:.2f} L ({tot_profit/tot_rev*100:.1f}% margin).",
       f"{wk.idxmax()} is the strongest day (avg profit ₹{wk.max():,.0f}) and {wk.idxmin()} the weakest (₹{wk.min():,.0f}); {lossdays} days end in a loss.",
       f"{ib.index[0]} earns the most revenue; {cb.index[0]} is the biggest category ({cb.iloc[0]/tot_rev*100:.0f}% of sales).",
       f"Zomato and Swiggy commissions cost ₹{(rev*COMM).sum()/1e5:.1f} L a year ({COMM*100:.1f}% of revenue).",
       f"Break-even is about {fixed_y/365/cpc:.0f} customers a day; the ₹9 L target needs about {(TARGET+fixed_y)/365/cpc:.0f}.",
       f"Outlook for Dec 2026: expected profit ₹{fc.expected_profit.sum()/1e5:.2f} L, with {int((fc.expected_profit<0).sum())} loss days."]
col = lambda s: [float(x) for x in s]
data = dict(months=list(mg.index), mrev=col(mg.revenue), mprofit=col(mg.profit),
    d=dict(dates=[x.strftime("%d %b") for x in days[-60:]], rev=col(rev[-60:].round()), profit=col(profit[-60:].round())),
    f=dict(dates=[x.strftime("%d %b") for x in fd], rev=col(fc.expected_revenue), profit=col(fc.expected_profit)),
    exp=[[a, round(b)] for a, b in exp], items=[[a, round(b)] for a, b in ib.head(10).items()],
    cats=[[a, round(b)] for a, b in cb.head(10).items()], wk=[round(x) for x in wk], wkl=list(wk.index),
    ch={k: round(float((rev * s).sum())) for k, (s, c) in CHANNELS.items()}, ins=ins,
    k=dict(rev=round(tot_rev), profit=round(tot_profit), cust=round(tot_cust / n), spend=round(tot_rev / tot_cust), loss=lossdays,
           cpc=cpc, fixed=fixed_y, target=TARGET, best=f"{best.date:%d %b %Y}", bestp=int(best.profit), fprofit=int(fc.expected_profit.sum())))
Path("dashboard.html").write_text(Path("dashboard_template.html").read_text(encoding="utf-8").replace("__DATA__", json.dumps(data, ensure_ascii=False)), encoding="utf-8")
print(f"menu items {len(menu)} | items/customer {K:.2f} | revenue {tot_rev:,.0f} | profit {tot_profit:,.0f} | spend/customer {tot_rev/tot_cust:.0f} | loss days {lossdays}")
