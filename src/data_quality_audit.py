
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset path
DATA_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"

# Report output path
REPORT_PATH = BASE_DIR / "reports" / "data_quality_summary.csv"

print("=" * 65)
print("          RETAILPULSE - DATA QUALITY AUDIT")
print("=" * 65)

# Load both Excel sheets
sheets = pd.read_excel(DATA_PATH, sheet_name=None)

df = pd.concat(sheets.values(), ignore_index=True)

total_rows = len(df)

print("\n1. BASIC DATASET INFORMATION")
print("-" * 65)
print("Total Records:", total_rows)
print("Total Columns:", len(df.columns))

# 2. Missing values
print("\n2. MISSING VALUES")
print("-" * 65)

missing = df.isnull().sum()

print(missing)

# 3. Duplicate records
print("\n3. DUPLICATE RECORDS")
print("-" * 65)

duplicate_count = df.duplicated().sum()

print("Duplicate Rows:", duplicate_count)

# 4. Cancelled invoices
print("\n4. CANCELLED INVOICES")
print("-" * 65)

cancelled_mask = df["Invoice"].astype(str).str.startswith("C")

cancelled_rows = cancelled_mask.sum()
cancelled_invoices = df.loc[cancelled_mask, "Invoice"].nunique()

print("Cancelled Transaction Rows:", cancelled_rows)
print("Cancelled Invoice Numbers:", cancelled_invoices)

# 5. Negative and zero quantities
print("\n5. QUANTITY VALIDATION")
print("-" * 65)

negative_quantity = (df["Quantity"] < 0).sum()
zero_quantity = (df["Quantity"] == 0).sum()

print("Negative Quantity Rows:", negative_quantity)
print("Zero Quantity Rows:", zero_quantity)

# 6. Price validation
print("\n6. PRICE VALIDATION")
print("-" * 65)

zero_price = (df["Price"] == 0).sum()
negative_price = (df["Price"] < 0).sum()

print("Zero Price Rows:", zero_price)
print("Negative Price Rows:", negative_price)

# 7. Date validation
print("\n7. DATE VALIDATION")
print("-" * 65)

dates = pd.to_datetime(df["InvoiceDate"], errors="coerce")

invalid_dates = dates.isna().sum()

print("Invalid Dates:", invalid_dates)

# 8. Unique values
print("\n8. UNIQUE VALUES")
print("-" * 65)

print("Unique Invoices:", df["Invoice"].nunique())
print("Unique Products:", df["StockCode"].nunique())
print("Unique Customers:", df["Customer ID"].nunique())
print("Unique Countries:", df["Country"].nunique())

# 9. Create audit summary
audit_results = {
    "Metric": [
        "Total Records",
        "Total Columns",
        "Missing Descriptions",
        "Missing Customer IDs",
        "Duplicate Rows",
        "Cancelled Transaction Rows",
        "Cancelled Invoice Numbers",
        "Negative Quantity Rows",
        "Zero Quantity Rows",
        "Zero Price Rows",
        "Negative Price Rows",
        "Invalid Dates",
        "Unique Invoices",
        "Unique Products",
        "Unique Customers",
        "Unique Countries"
    ],

    "Count": [
        total_rows,
        len(df.columns),
        df["Description"].isnull().sum(),
        df["Customer ID"].isnull().sum(),
        duplicate_count,
        cancelled_rows,
        cancelled_invoices,
        negative_quantity,
        zero_quantity,
        zero_price,
        negative_price,
        invalid_dates,
        df["Invoice"].nunique(),
        df["StockCode"].nunique(),
        df["Customer ID"].nunique(),
        df["Country"].nunique()
    ]
}

audit_df = pd.DataFrame(audit_results)

# Save report
audit_df.to_csv(REPORT_PATH, index=False)

print("\n" + "=" * 65)
print("DATA QUALITY AUDIT COMPLETED!")
print("=" * 65)

print("\nAudit report saved at:")
print(REPORT_PATH)
