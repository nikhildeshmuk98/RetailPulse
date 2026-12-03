
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("       RETAILPULSE - DATA CLEANING PIPELINE")
print("=" * 65)


# ==========================================
# 2. LOAD ORIGINAL DATA
# ==========================================

print("\nSTEP 1: Loading original dataset...")

sheets = pd.read_excel(RAW_PATH, sheet_name=None)

df = pd.concat(sheets.values(), ignore_index=True)

original_count = len(df)

print("Original Records:", original_count)


# ==========================================
# 3. STANDARDIZE COLUMN NAMES
# ==========================================

print("\nSTEP 2: Standardizing column names...")

df.columns = [
    "invoice_no",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "unit_price",
    "customer_id",
    "country"
]

# Convert text columns
df["invoice_no"] = df["invoice_no"].astype("string").str.strip()

df["stock_code"] = df["stock_code"].astype("string").str.strip()

df["description"] = df["description"].astype("string").str.strip()

df["country"] = df["country"].astype("string").str.strip()

# Convert numeric columns
df["quantity"] = pd.to_numeric(
    df["quantity"], errors="coerce"
)

df["unit_price"] = pd.to_numeric(
    df["unit_price"], errors="coerce"
)

df["customer_id"] = pd.to_numeric(
    df["customer_id"], errors="coerce"
).round().astype("Int64")

# Convert dates
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"], errors="coerce"
)

print("Column standardization completed!")


# ==========================================
# 4. REMOVE EXACT DUPLICATES
# ==========================================

print("\nSTEP 3: Removing exact duplicate records...")

duplicate_count = df.duplicated().sum()

df = df.drop_duplicates().copy()

print("Duplicates Removed:", duplicate_count)
print("Remaining Records:", len(df))


# ==========================================
# 5. HANDLE MISSING VALUES
# ==========================================

print("\nSTEP 4: Handling missing values...")

missing_description = df["description"].isna().sum()

missing_customer = df["customer_id"].isna().sum()

# Preserve missing descriptions transparently
df["description"] = df["description"].fillna(
    "Unknown Product"
)

# Customer IDs remain nullable.
# We do not invent customer identities.

print("Missing Descriptions Handled:", missing_description)
print("Missing Customer IDs Preserved:", missing_customer)


# ==========================================
# 6. IDENTIFY TRANSACTION TYPES
# ==========================================

print("\nSTEP 5: Classifying transactions...")

# Cancelled invoices begin with C
df["is_cancelled"] = (
    df["invoice_no"].str.startswith("C", na=False)
)

# Negative quantities may indicate returns
df["is_return"] = df["quantity"] < 0

# Zero or negative prices are exceptions
df["is_invalid_price"] = df["unit_price"] <= 0

# Invalid numeric or date records
df["is_invalid_record"] = (
    df["quantity"].isna()
    | df["unit_price"].isna()
    | df["invoice_date"].isna()
)

# Calculate transaction revenue
df["revenue"] = df["quantity"] * df["unit_price"]

print("Cancelled Rows:", df["is_cancelled"].sum())
print("Return Rows:", df["is_return"].sum())
print("Invalid Price Rows:", df["is_invalid_price"].sum())


# ==========================================
# 7. CREATE ANALYTICAL DATASETS
# ==========================================

print("\nSTEP 6: Separating transaction categories...")

# Cancelled transactions
cancelled_df = df[
    df["is_cancelled"]
].copy()

# Return transactions excluding cancelled invoices
returns_df = df[
    (~df["is_cancelled"])
    & (df["is_return"])
].copy()

# Price exceptions
price_exceptions_df = df[
    df["is_invalid_price"]
    & (~df["is_cancelled"])
].copy()

# Valid sales transactions
sales_df = df[
    (~df["is_cancelled"])
    & (~df["is_return"])
    & (~df["is_invalid_price"])
    & (~df["is_invalid_record"])
    & (df["quantity"] > 0)
    & (df["unit_price"] > 0)
].copy()

print("Valid Sales Records:", len(sales_df))
print("Cancelled Records:", len(cancelled_df))
print("Return Records:", len(returns_df))
print("Price Exception Records:", len(price_exceptions_df))


# ==========================================
# 8. SAVE CLEANED DATASETS
# ==========================================

print("\nSTEP 7: Saving processed datasets...")

df.to_csv(
    OUTPUT_DIR / "cleaned_transactions.csv",
    index=False
)

sales_df.to_csv(
    OUTPUT_DIR / "sales_transactions.csv",
    index=False
)

cancelled_df.to_csv(
    OUTPUT_DIR / "cancelled_transactions.csv",
    index=False
)

returns_df.to_csv(
    OUTPUT_DIR / "return_transactions.csv",
    index=False
)

price_exceptions_df.to_csv(
    OUTPUT_DIR / "price_exceptions.csv",
    index=False
)


# ==========================================
# 9. GENERATE CLEANING SUMMARY
# ==========================================

summary = pd.DataFrame({
    "Metric": [
        "Original Records",
        "Duplicate Records Removed",
        "Records After Deduplication",
        "Missing Descriptions Replaced",
        "Missing Customer IDs Preserved",
        "Valid Sales Records",
        "Cancelled Records",
        "Return Records",
        "Price Exception Records"
    ],

    "Count": [
        original_count,
        duplicate_count,
        len(df),
        missing_description,
        missing_customer,
        len(sales_df),
        len(cancelled_df),
        len(returns_df),
        len(price_exceptions_df)
    ]
})

summary.to_csv(
    BASE_DIR / "reports" / "cleaning_summary.csv",
    index=False
)

print("\n" + "=" * 65)
print("       DATA CLEANING COMPLETED SUCCESSFULLY!")
print("=" * 65)

print("\nGenerated Files:")

for file in OUTPUT_DIR.iterdir():
    print(file.name)

print("\nCleaning Summary:")
print(summary.to_string(index=False))

print("\nOriginal Excel dataset remains unchanged.")
