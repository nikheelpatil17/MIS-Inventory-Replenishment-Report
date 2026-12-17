from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
np.random.seed(42)

n_skus = 600
categories = ["Beverages", "Packaged Snacks", "Dairy & Chilled", "Personal Care", "Home Staples"]
warehouses = ["WH-Pune", "WH-Mumbai", "WH-Nashik", "WH-Nagpur"]

sku_ids = [f"SKU-{1001 + i}" for i in range(n_skus)]
cat_col = np.random.choice(categories, size=n_skus, p=[0.25, 0.25, 0.15, 0.20, 0.15])
wh_col = np.random.choice(warehouses, size=n_skus, p=[0.35, 0.30, 0.20, 0.15])

# Unit cost & selling price (with realistic 18% to 42% gross margins)
unit_cost = np.round(np.random.lognormal(mean=4.8, sigma=0.75, size=n_skus), 2)
margin_mult = np.random.uniform(1.22, 1.72, size=n_skus)
selling_price = np.round(unit_cost * margin_mult, 2)

# Lead time (days) & daily sales velocity
lead_time_days = np.random.choice([3, 5, 7, 10, 14, 21], size=n_skus, p=[0.15, 0.25, 0.25, 0.15, 0.12, 0.08])
daily_avg_sales = np.round(np.random.exponential(scale=12.0, size=n_skus), 1)
# Inject ~6% slow/dead SKUs with near-zero velocity
dead_mask = np.random.rand(n_skus) < 0.06
daily_avg_sales[dead_mask] = 0.0

# Create realistic stock distribution: stockouts, low stock, healthy, and heavy overstock
stock_regime = np.random.choice(
    ["stockout", "low", "healthy", "overstock", "dead"],
    size=n_skus,
    p=[0.08, 0.18, 0.48, 0.20, 0.06]
)

current_stock = np.zeros(n_skus, dtype=int)
for i, regime in enumerate(stock_regime):
    vel = max(daily_avg_sales[i], 1.5)
    lt = lead_time_days[i]
    if regime == "stockout":
        current_stock[i] = 0
    elif regime == "low":
        current_stock[i] = int(np.random.uniform(0.2, 0.9) * vel * lt)
    elif regime == "healthy":
        current_stock[i] = int(np.random.uniform(1.2, 2.8) * vel * lt)
    elif regime == "overstock":
        current_stock[i] = int(np.random.uniform(95, 190) * vel)
    else:  # dead stock sitting in warehouse
        daily_avg_sales[i] = 0.0
        current_stock[i] = int(np.random.randint(80, 650))

# Days since last sale (used to flag Dead Stock >= 60 days)
days_since_last_sale = np.where(
    daily_avg_sales == 0,
    np.random.randint(65, 210, size=n_skus),
    np.random.randint(0, 8, size=n_skus)
)

# Deliberately inject minor messy formatting (leading/trailing spaces, lowercase wh) for Power Query cleaning
messy_wh = [w.lower() if i % 7 == 0 else f" {w} " if i % 5 == 0 else w for i, w in enumerate(wh_col)]

stock_df = pd.DataFrame({
    "SKU_ID": sku_ids,
    "Product_Name": [f"{cat.split()[0]} Item {1001+i}" for i, cat in enumerate(cat_col)],
    "Category": cat_col,
    "Warehouse": messy_wh,
    "Unit_Cost_INR": unit_cost,
    "Selling_Price_INR": selling_price,
    "Current_Stock_Units": current_stock,
    "Daily_Avg_Sales": daily_avg_sales,
    "Lead_Time_Days": lead_time_days,
    "Days_Since_Last_Sale": days_since_last_sale
})

# Second ERP Export: Open Purchase Orders (in-transit replenishment for ~110 low-stock SKUs)
low_skus = stock_df[stock_df["Current_Stock_Units"] < (stock_df["Daily_Avg_Sales"] * stock_df["Lead_Time_Days"])]["SKU_ID"].sample(frac=0.65, random_state=42)
po_df = pd.DataFrame({
    "PO_Number": [f"PO-2026-{5001+i}" for i in range(len(low_skus))],
    "SKU_ID": low_skus.values,
    "Open_PO_Qty": np.random.choice([50, 100, 150, 200, 300], size=len(low_skus)),
    "Expected_Arrival_Days": np.random.randint(1, 8, size=len(low_skus))
})

stock_df.to_csv(BASE_DIR / "ERP_Stock_Master.csv", index=False)
po_df.to_csv(BASE_DIR / "Open_Purchase_Orders.csv", index=False)
print(f"Generated ERP_Stock_Master.csv ({len(stock_df)} SKUs) & Open_Purchase_Orders.csv ({len(po_df)} open POs)")