
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "sales_transactions.csv"
REPORT_PATH = BASE_DIR / "reports" / "customer_performance.csv"
CHART_PATH = BASE_DIR / "reports" / "top_10_customers_revenue.png"

print("=" * 65)
print("          RETAILPULSE - CUSTOMER PERFORMANCE ANALYSIS")
print("=" * 65)

# Load sales data
sales = pd.read_csv(
    DATA_PATH,
    dtype={"invoice_no": str},
    low_memory=False
)

# Exclude transactions without customer IDs
customer_data = sales.dropna(subset=["customer_id"]).copy()

# Customer-wise analysis
customer_analysis = customer_data.groupby("customer_id").agg(
    total_revenue=("revenue", "sum"),
    total_orders=("invoice_no", "nunique"),
    total_quantity=("quantity", "sum"),
    first_purchase=("invoice_date", "min"),
    last_purchase=("invoice_date", "max")
).reset_index()

# Average order value per customer
customer_analysis["average_order_value"] = (
    customer_analysis["total_revenue"] /
    customer_analysis["total_orders"]
)

# Sort by revenue
top_customers = customer_analysis.sort_values(
    by="total_revenue",
    ascending=False
).head(10)

# Sort by order frequency
frequent_customers = customer_analysis.sort_values(
    by="total_orders",
    ascending=False
).head(10)

# Save complete report
customer_analysis.sort_values(
    by="total_revenue",
    ascending=False
).to_csv(REPORT_PATH, index=False)

# Display top customers
print("\nTOP 10 CUSTOMERS BY REVENUE")
print("-" * 65)
print(top_customers.to_string(index=False))

# Display frequent customers
print("\nTOP 10 CUSTOMERS BY ORDER FREQUENCY")
print("-" * 65)
print(frequent_customers.to_string(index=False))

# Overall customer metrics
print("\nCUSTOMER BUSINESS METRICS")
print("-" * 65)

print("Total Identified Customers:",
      customer_analysis["customer_id"].nunique())

print("Average Customer Revenue:",
      round(customer_analysis["total_revenue"].mean(), 2))

print("Average Orders Per Customer:",
      round(customer_analysis["total_orders"].mean(), 2))

# Create chart
plt.figure(figsize=(12, 7))

plt.barh(
    top_customers["customer_id"].astype(str),
    top_customers["total_revenue"]
)

plt.title("Top 10 Customers by Revenue")
plt.xlabel("Total Revenue")
plt.ylabel("Customer ID")
plt.gca().invert_yaxis()

plt.tight_layout()
plt.savefig(CHART_PATH, dpi=300)
plt.close()

print("\nREPORT SAVED:")
print(REPORT_PATH)

print("\nCHART SAVED:")
print(CHART_PATH)

print("\nCUSTOMER PERFORMANCE ANALYSIS COMPLETED!")
