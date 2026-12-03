
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "sales_transactions.csv"
REPORT_PATH = BASE_DIR / "reports" / "country_performance.csv"
CHART_PATH = BASE_DIR / "reports" / "top_10_countries_revenue.png"

print("=" * 65)
print("          RETAILPULSE - COUNTRY-WISE SALES ANALYSIS")
print("=" * 65)

# Load sales data
sales = pd.read_csv(
    DATA_PATH,
    dtype={"invoice_no": str},
    low_memory=False
)

# Country-wise analysis
country_sales = sales.groupby("country").agg(
    total_revenue=("revenue", "sum"),
    total_orders=("invoice_no", "nunique"),
    total_customers=("customer_id", "nunique"),
    total_units_sold=("quantity", "sum")
).reset_index()

# Sort by revenue
country_sales = country_sales.sort_values(
    by="total_revenue",
    ascending=False
)

# Calculate revenue contribution percentage
total_revenue = country_sales["total_revenue"].sum()

country_sales["revenue_percentage"] = (
    country_sales["total_revenue"] / total_revenue
) * 100

# Top 10 countries
top_countries = country_sales.head(10)

# Lowest 5 countries
lowest_countries = country_sales.tail(5)

# Save report
country_sales.to_csv(REPORT_PATH, index=False)

# Display top countries
print("\nTOP 10 COUNTRIES BY REVENUE")
print("-" * 65)
print(top_countries.to_string(index=False))

# Display lowest countries
print("\n5 LOWEST REVENUE COUNTRIES")
print("-" * 65)
print(lowest_countries.to_string(index=False))

# Highest revenue country
highest_country = country_sales.iloc[0]

print("\nHIGHEST REVENUE COUNTRY")
print("-" * 65)
print(highest_country.to_string())

# Create chart
plt.figure(figsize=(12, 7))

plt.barh(
    top_countries["country"],
    top_countries["total_revenue"]
)

plt.title("Top 10 Countries by Revenue")
plt.xlabel("Total Revenue")
plt.ylabel("Country")
plt.gca().invert_yaxis()

plt.tight_layout()
plt.savefig(CHART_PATH, dpi=300)
plt.close()

print("\nREPORT SAVED:")
print(REPORT_PATH)

print("\nCHART SAVED:")
print(CHART_PATH)

print("\nCOUNTRY-WISE SALES ANALYSIS COMPLETED!")
