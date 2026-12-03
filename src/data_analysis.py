
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "sales_transactions.csv"
REPORT_PATH = BASE_DIR / "reports" / "business_kpi_summary.csv"

print("=" * 65)
print("          RETAILPULSE - BUSINESS KPI ANALYSIS")
print("=" * 65)

# Load cleaned sales data
sales = pd.read_csv(
    DATA_PATH,
    dtype={"invoice_no": str},
    low_memory=False
)

# Calculate business KPIs
total_revenue = sales["revenue"].sum()
total_orders = sales["invoice_no"].nunique()
total_customers = sales["customer_id"].nunique()
total_units_sold = sales["quantity"].sum()

# Calculate revenue per order, then average it
order_revenue = sales.groupby("invoice_no")["revenue"].sum()
average_order_value = order_revenue.mean()

# Display results
print("\nBUSINESS PERFORMANCE")
print("-" * 65)

print(f"Total Revenue       : {total_revenue:,.2f}")
print(f"Total Orders        : {total_orders:,}")
print(f"Total Customers     : {total_customers:,}")
print(f"Average Order Value : {average_order_value:,.2f}")
print(f"Total Units Sold    : {total_units_sold:,}")

# Create KPI report
kpi_report = pd.DataFrame({
    "KPI": [
        "Total Revenue",
        "Total Orders",
        "Total Customers",
        "Average Order Value",
        "Total Units Sold"
    ],
    "Value": [
        total_revenue,
        total_orders,
        total_customers,
        average_order_value,
        total_units_sold
    ]
})

kpi_report.to_csv(REPORT_PATH, index=False)

print("\nKPI report saved successfully:")
print(REPORT_PATH)

print("\nBUSINESS KPI ANALYSIS COMPLETED!")
