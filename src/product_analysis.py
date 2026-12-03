
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "sales_transactions.csv"
REPORT_PATH = BASE_DIR / "reports" / "product_performance.csv"
TOP_REVENUE_CHART = BASE_DIR / "reports" / "top_10_products_revenue.png"
TOP_QUANTITY_CHART = BASE_DIR / "reports" / "top_10_products_quantity.png"

print("=" * 65)
print("          RETAILPULSE - PRODUCT PERFORMANCE ANALYSIS")
print("=" * 65)

# Load sales data
sales = pd.read_csv(
    DATA_PATH,
    dtype={"invoice_no": str, "stock_code": str},
    low_memory=False
)

# Remove rows without product descriptions for product analysis
sales = sales.dropna(subset=["description"])

# Group sales by product
product_analysis = sales.groupby(
    ["stock_code", "description"]
).agg(
    total_revenue=("revenue", "sum"),
    total_quantity_sold=("quantity", "sum"),
    total_orders=("invoice_no", "nunique")
).reset_index()

# Sort products by revenue
top_revenue = product_analysis.sort_values(
    by="total_revenue",
    ascending=False
).head(10)

# Sort products by quantity
top_quantity = product_analysis.sort_values(
    by="total_quantity_sold",
    ascending=False
).head(10)

# Find lowest revenue products
lowest_products = product_analysis.sort_values(
    by="total_revenue",
    ascending=True
).head(10)

# Save complete product report
product_analysis.sort_values(
    by="total_revenue",
    ascending=False
).to_csv(REPORT_PATH, index=False)

# Display top revenue products
print("\nTOP 10 PRODUCTS BY REVENUE")
print("-" * 65)
print(top_revenue.to_string(index=False))

# Display top quantity products
print("\nTOP 10 BEST-SELLING PRODUCTS BY QUANTITY")
print("-" * 65)
print(top_quantity.to_string(index=False))

# Display lowest revenue products
print("\n10 LOWEST REVENUE PRODUCTS")
print("-" * 65)
print(lowest_products.to_string(index=False))

# Chart 1: Top 10 revenue products
plt.figure(figsize=(12, 7))

plt.barh(
    top_revenue["description"].astype(str),
    top_revenue["total_revenue"]
)

plt.title("Top 10 Products by Revenue")
plt.xlabel("Total Revenue")
plt.ylabel("Product")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(TOP_REVENUE_CHART, dpi=300)
plt.close()

# Chart 2: Top 10 quantity products
plt.figure(figsize=(12, 7))

plt.barh(
    top_quantity["description"].astype(str),
    top_quantity["total_quantity_sold"]
)

plt.title("Top 10 Best-Selling Products by Quantity")
plt.xlabel("Total Quantity Sold")
plt.ylabel("Product")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(TOP_QUANTITY_CHART, dpi=300)
plt.close()

print("\nREPORT SAVED:")
print(REPORT_PATH)

print("\nCHARTS SAVED:")
print(TOP_REVENUE_CHART)
print(TOP_QUANTITY_CHART)

print("\nPRODUCT PERFORMANCE ANALYSIS COMPLETED!")
