
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "sales_transactions.csv"
REPORT_PATH = BASE_DIR / "reports" / "monthly_sales_trend.csv"
CHART_PATH = BASE_DIR / "reports" / "monthly_revenue_trend.png"

print("=" * 65)
print("          RETAILPULSE - MONTHLY SALES ANALYSIS")
print("=" * 65)

# Load sales data
sales = pd.read_csv(
    DATA_PATH,
    dtype={"invoice_no": str},
    low_memory=False
)

# Convert invoice date into datetime
sales["invoice_date"] = pd.to_datetime(sales["invoice_date"])

# Extract year and month
sales["year_month"] = sales["invoice_date"].dt.to_period("M").astype(str)

# Calculate monthly business performance
monthly_sales = sales.groupby("year_month").agg(
    total_revenue=("revenue", "sum"),
    total_orders=("invoice_no", "nunique"),
    total_units_sold=("quantity", "sum")
).reset_index()

# Save monthly report
monthly_sales.to_csv(REPORT_PATH, index=False)

# Find highest and lowest revenue months
highest_month = monthly_sales.loc[
    monthly_sales["total_revenue"].idxmax()
]

lowest_month = monthly_sales.loc[
    monthly_sales["total_revenue"].idxmin()
]

print("\nMONTHLY SALES PERFORMANCE")
print("-" * 65)

print("\nHighest Revenue Month:")
print(highest_month.to_string())

print("\nLowest Revenue Month:")
print(lowest_month.to_string())

print("\nMonthly Sales Report:")
print(monthly_sales.to_string(index=False))

# Create monthly revenue chart
plt.figure(figsize=(14, 6))

plt.plot(
    monthly_sales["year_month"],
    monthly_sales["total_revenue"],
    marker="o"
)

plt.title("RetailPulse - Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=90)
plt.grid(True)
plt.tight_layout()

plt.savefig(CHART_PATH, dpi=300)
plt.close()

print("\nMonthly report saved:")
print(REPORT_PATH)

print("\nRevenue chart saved:")
print(CHART_PATH)

print("\nMONTHLY SALES ANALYSIS COMPLETED!")
