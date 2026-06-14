"""
Generates a static dashboard image (PNG) summarizing the retail_dw star
schema -- mirroring the KPI cards / charts you'd build in Power BI or
Looker Studio:

    - Revenue, units, orders, AOV KPI cards
    - Monthly revenue trend
    - Top 10 products by revenue
    - Top customers by revenue
    - Sales by country

Usage:
    python generate_dashboard.py
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import pandas as pd
from matplotlib.gridspec import GridSpec

PROCESSED_DIR = "../data/processed"
OUTPUT_PATH = "screenshots/retail_sales_dashboard.png"

# ---------------------------------------------------------------------
# Load star schema tables
# ---------------------------------------------------------------------
fact = pd.read_csv(f"{PROCESSED_DIR}/fact_sales.csv")
dim_product = pd.read_csv(f"{PROCESSED_DIR}/dim_product.csv")
dim_customer = pd.read_csv(f"{PROCESSED_DIR}/dim_customer.csv")
dim_store = pd.read_csv(f"{PROCESSED_DIR}/dim_store.csv")
dim_date = pd.read_csv(f"{PROCESSED_DIR}/dim_date.csv")

fact_full = (
    fact.merge(dim_product, on="product_key")
        .merge(dim_store, on="store_key")
        .merge(dim_date, on="date_key")
        .merge(dim_customer, on="customer_key")
)

# ---------------------------------------------------------------------
# KPIs
# ---------------------------------------------------------------------
total_revenue = fact["sales_amount"].sum()
total_units = int(fact["quantity"].sum())
total_orders = fact["invoice_no"].nunique()
avg_order_value = total_revenue / total_orders

# ---------------------------------------------------------------------
# Monthly revenue trend
# ---------------------------------------------------------------------
monthly = (
    fact_full.groupby(["year", "month"])["sales_amount"]
    .sum()
    .reset_index()
    .sort_values(["year", "month"])
)
monthly["period"] = monthly["month"].astype(str).str.zfill(2) + "/" + monthly["year"].astype(str).str[-2:]

# ---------------------------------------------------------------------
# Top 10 products by revenue
# ---------------------------------------------------------------------
top_products = (
    fact_full.groupby("description")["sales_amount"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .sort_values()
)

# ---------------------------------------------------------------------
# Top 10 customers by revenue
# ---------------------------------------------------------------------
top_customers = (
    fact_full.groupby("customer_id")["sales_amount"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .sort_values()
)
top_customers.index = [str(i) for i in top_customers.index]

# ---------------------------------------------------------------------
# Sales by country
# ---------------------------------------------------------------------
by_country = (
    fact_full.groupby("country")["sales_amount"]
    .sum()
    .sort_values(ascending=False)
)

# ---------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------
NAVY = "#1F2A44"
TEAL = "#2EC4B6"
ORANGE = "#FF9F1C"
GREY = "#8D99AE"
LIGHT_BG = "#F4F6FB"
CARD_BG = "#FFFFFF"
TEXT_DARK = "#1F2A44"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#E1E5EE",
    "axes.labelcolor": TEXT_DARK,
    "xtick.color": GREY,
    "ytick.color": GREY,
    "axes.titlecolor": TEXT_DARK,
})

fig = plt.figure(figsize=(16, 9), dpi=150, facecolor=LIGHT_BG)
gs = GridSpec(nrows=18, ncols=12, figure=fig, left=0.04, right=0.98, top=0.90, bottom=0.05,
              hspace=1.2, wspace=0.6)

# ---------------------------------------------------------------------
# Title bar
# ---------------------------------------------------------------------
fig.text(0.04, 0.965, "Retail Sales Dashboard", fontsize=22, fontweight="bold", color=TEXT_DARK)
fig.text(0.04, 0.94, "Retail Sales Data Warehouse  |  retail_dw (BigQuery)  |  Star Schema",
         fontsize=11, color=GREY)

# ---------------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------------
kpi_data = [
    ("TOTAL REVENUE", f"${total_revenue:,.0f}", TEAL),
    ("UNITS SOLD", f"{total_units:,}", ORANGE),
    ("TOTAL ORDERS", f"{total_orders:,}", NAVY),
    ("AVG ORDER VALUE", f"${avg_order_value:,.2f}", "#E63946"),
]

for i, (label, value, color) in enumerate(kpi_data):
    ax = fig.add_subplot(gs[0:4, i * 3:(i + 1) * 3])
    ax.set_facecolor(CARD_BG)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    # accent bar
    ax.add_patch(patches.Rectangle((0, 0.85), 1, 0.15, transform=ax.transAxes,
                                    color=color, clip_on=False))
    ax.text(0.06, 0.55, value, fontsize=24, fontweight="bold", color=TEXT_DARK,
            ha="left", va="center", transform=ax.transAxes)
    ax.text(0.06, 0.22, label, fontsize=11, color=GREY, ha="left", va="center",
            transform=ax.transAxes, fontweight="bold")

# ---------------------------------------------------------------------
# Monthly revenue trend (line chart)
# ---------------------------------------------------------------------
ax_trend = fig.add_subplot(gs[5:11, 0:7])
ax_trend.set_facecolor(CARD_BG)
ax_trend.plot(monthly["period"], monthly["sales_amount"], color=TEAL, linewidth=2.5,
               marker="o", markersize=4)
ax_trend.fill_between(monthly["period"], monthly["sales_amount"], color=TEAL, alpha=0.12)
ax_trend.set_title("Monthly Revenue Trend", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_trend.set_xticks(monthly["period"][::3])
ax_trend.tick_params(axis="x", rotation=45, labelsize=8)
ax_trend.tick_params(axis="y", labelsize=8)
ax_trend.grid(axis="y", color="#E1E5EE", linewidth=0.8)
ax_trend.spines[["top", "right"]].set_visible(False)
ax_trend.spines[["left", "bottom"]].set_color("#E1E5EE")

# ---------------------------------------------------------------------
# Sales by country (horizontal bar)
# ---------------------------------------------------------------------
ax_country = fig.add_subplot(gs[5:11, 7:12])
ax_country.set_facecolor(CARD_BG)
colors_country = [TEAL if i == 0 else "#C7ECE9" for i in range(len(by_country))]
ax_country.barh(by_country.index[::-1], by_country.values[::-1], color=colors_country[::-1])
ax_country.set_title("Sales by Country", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_country.tick_params(axis="both", labelsize=9)
ax_country.spines[["top", "right"]].set_visible(False)
ax_country.spines[["left", "bottom"]].set_color("#E1E5EE")
ax_country.grid(axis="x", color="#E1E5EE", linewidth=0.8)

# ---------------------------------------------------------------------
# Top 10 products (horizontal bar)
# ---------------------------------------------------------------------
ax_products = fig.add_subplot(gs[12:18, 0:6])
ax_products.set_facecolor(CARD_BG)
colors_products = [ORANGE if i == len(top_products) - 1 else "#FFE0B3" for i in range(len(top_products))]
labels_short = [d if len(d) <= 28 else d[:25] + "..." for d in top_products.index]
ax_products.barh(labels_short, top_products.values, color=colors_products)
ax_products.set_title("Top 10 Products by Revenue", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_products.tick_params(axis="both", labelsize=8)
ax_products.spines[["top", "right"]].set_visible(False)
ax_products.spines[["left", "bottom"]].set_color("#E1E5EE")
ax_products.grid(axis="x", color="#E1E5EE", linewidth=0.8)

# ---------------------------------------------------------------------
# Top customers (horizontal bar)
# ---------------------------------------------------------------------
ax_customers = fig.add_subplot(gs[12:18, 6:12])
ax_customers.set_facecolor(CARD_BG)
colors_customers = [NAVY if i == len(top_customers) - 1 else "#B8C4E0" for i in range(len(top_customers))]
ax_customers.barh(top_customers.index, top_customers.values, color=colors_customers)
ax_customers.set_title("Top 10 Customers by Revenue", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_customers.set_ylabel("Customer ID", fontsize=8, color=GREY)
ax_customers.tick_params(axis="both", labelsize=8)
ax_customers.spines[["top", "right"]].set_visible(False)
ax_customers.spines[["left", "bottom"]].set_color("#E1E5EE")
ax_customers.grid(axis="x", color="#E1E5EE", linewidth=0.8)

# ---------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------
plt.savefig(OUTPUT_PATH, facecolor=LIGHT_BG, bbox_inches="tight")
print(f"Saved dashboard image -> {OUTPUT_PATH}")
