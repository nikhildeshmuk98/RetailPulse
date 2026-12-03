
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

print("=" * 65)
print("       RETAILPULSE - DATA VALIDATION")
print("=" * 65)

# Load processed datasets
cleaned = pd.read_csv(
    DATA_DIR / "cleaned_transactions.csv"
)

sales = pd.read_csv(
    DATA_DIR / "sales_transactions.csv"
)

cancelled = pd.read_csv(
    DATA_DIR / "cancelled_transactions.csv"
)

returns = pd.read_csv(
    DATA_DIR / "return_transactions.csv"
)

price_exceptions = pd.read_csv(
    DATA_DIR / "price_exceptions.csv"
)

# Validation checks
checks = {
    "No duplicate records in cleaned data":
        not cleaned.duplicated().any(),

    "No missing descriptions":
        cleaned["description"].notna().all(),

    "Missing customer IDs preserved":
        cleaned["customer_id"].isna().any(),

    "Sales have positive quantities":
        (sales["quantity"] > 0).all(),

    "Sales have positive prices":
        (sales["unit_price"] > 0).all(),

    "Sales have valid dates":
        pd.to_datetime(
            sales["invoice_date"], errors="coerce"
        ).notna().all(),

    "Sales contain no cancelled invoices":
        (~sales["invoice_no"].astype(str).str.startswith("C")).all(),

    "Cancelled data contains only cancelled invoices":
        cancelled["invoice_no"].astype(str).str.startswith("C").all(),

    "Returns have negative quantities":
        (returns["quantity"] < 0).all(),

    "Price exceptions have non-positive prices":
        (price_exceptions["unit_price"] <= 0).all()
}

print("\nVALIDATION RESULTS")
print("-" * 65)

passed = 0
failed = 0

for check, result in checks.items():

    if result:
        print(f"[PASS] {check}")
        passed += 1
    else:
        print(f"[FAIL] {check}")
        failed += 1

print("\n" + "=" * 65)
print("VALIDATION SUMMARY")
print("=" * 65)

print("Total Checks:", len(checks))
print("Passed:", passed)
print("Failed:", failed)

print("\nDataset Record Counts:")
print("Cleaned:", len(cleaned))
print("Sales:", len(sales))
print("Cancelled:", len(cancelled))
print("Returns:", len(returns))
print("Price Exceptions:", len(price_exceptions))

# Save validation report
report = pd.DataFrame({
    "Validation": list(checks.keys()),
    "Status": [
        "PASS" if result else "FAIL"
        for result in checks.values()
    ]
})

report_path = BASE_DIR / "reports" / "validation_report.csv"

report.to_csv(report_path, index=False)

print("\nValidation report saved:")
print(report_path)

if failed == 0:
    print("\nALL VALIDATION CHECKS PASSED!")
else:
    print("\nSOME VALIDATION CHECKS FAILED!")
    print("Please investigate before proceeding.")
