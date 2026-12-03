
import pandas as pd
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset location
DATA_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"

print("=" * 60)
print("       RETAILPULSE - DATA LOADER")
print("=" * 60)

# Check whether dataset exists
if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found at: {DATA_PATH}"
    )

print("\nDataset found successfully!")

# Read Excel workbook
excel = pd.ExcelFile(DATA_PATH)

print("\nAvailable Excel Sheets:")
print(excel.sheet_names)

# Read all sheets
dataframes = []

for sheet in excel.sheet_names:

    print(f"\nReading sheet: {sheet}")

    df = pd.read_excel(
        excel,
        sheet_name=sheet
    )

    print("Records:", len(df))

    dataframes.append(df)

# Combine both sheets
retail_df = pd.concat(
    dataframes,
    ignore_index=True
)

print("\n" + "=" * 60)
print("           DATASET INFORMATION")
print("=" * 60)

print("\nTotal Rows:", retail_df.shape[0])
print("Total Columns:", retail_df.shape[1])

print("\nColumn Names:")
print(retail_df.columns.tolist())

print("\nFirst 5 Records:")
print(retail_df.head())

print("\nData Types:")
print(retail_df.dtypes)

print("\nMissing Values:")
print(retail_df.isnull().sum())

print("\nDataset loaded successfully!")
