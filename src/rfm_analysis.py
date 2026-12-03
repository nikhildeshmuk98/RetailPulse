
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "sales_transactions.csv"
REPORT_PATH = BASE_DIR / "reports" / "rfm_customer_segments.csv"
SUMMARY_PATH = BASE_DIR / "reports" / "rfm_segment_summary.csv"

print("=" * 65)
print("          RETAILPULSE - RFM CUSTOMER SEGMENTATION")
print("=" * 65)

# Load sales data
sales = pd.read_csv(
    DATA_PATH,
    dtype={"invoice_no": str},
    low_memory=False
)

# Convert dates
sales["invoice_date"] = pd.to_datetime(sales["invoice_date"])

# Exclude missing customer IDs
sales = sales.dropna(subset=["customer_id"]).copy()

# Reference date: one day after the latest transaction
snapshot_date = sales["invoice_date"].max() + pd.Timedelta(days=1)

# Calculate RFM metrics
rfm = sales.groupby("customer_id").agg(
    recency=("invoice_date", lambda x: (snapshot_date - x.max()).days),
    frequency=("invoice_no", "nunique"),
    monetary=("revenue", "sum")
).reset_index()

# Assign R, F, M scores
rfm["R_score"] = pd.qcut(
    rfm["recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

rfm["F_score"] = pd.qcut(
    rfm["frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["M_score"] = pd.qcut(
    rfm["monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Calculate total RFM score
rfm["RFM_score"] = (
    rfm["R_score"] +
    rfm["F_score"] +
    rfm["M_score"]
)

# Customer segmentation
def segment_customer(row):

    if row["RFM_score"] >= 13:
        return "Champions"

    elif row["RFM_score"] >= 10:
        return "Loyal Customers"

    elif row["RFM_score"] >= 8:
        return "Potential Loyalists"

    elif row["R_score"] <= 2:
        return "At Risk"

    else:
        return "Needs Attention"


rfm["customer_segment"] = rfm.apply(
    segment_customer,
    axis=1
)

# Save customer-level RFM report
rfm.to_csv(REPORT_PATH, index=False)

# Segment summary
segment_summary = rfm.groupby(
    "customer_segment"
).agg(
    total_customers=("customer_id", "count"),
    average_recency=("recency", "mean"),
    average_frequency=("frequency", "mean"),
    total_revenue=("monetary", "sum")
).reset_index()

segment_summary = segment_summary.sort_values(
    by="total_customers",
    ascending=False
)

segment_summary.to_csv(SUMMARY_PATH, index=False)

# Display results
print("\nRFM CUSTOMER METRICS")
print("-" * 65)
print(rfm[["recency", "frequency", "monetary"]].describe().round(2))

print("\nCUSTOMER SEGMENT SUMMARY")
print("-" * 65)
print(segment_summary.to_string(index=False))

print("\nTOTAL CUSTOMERS SEGMENTED:",
      rfm["customer_id"].nunique())

print("\nREPORTS SAVED:")
print(REPORT_PATH)
print(SUMMARY_PATH)

print("\nRFM CUSTOMER SEGMENTATION COMPLETED!")

