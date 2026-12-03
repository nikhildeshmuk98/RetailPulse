
import pandas as pd
import mysql.connector
from database import get_connection

CSV_PATH = "data/processed/sales_transactions.csv"
BATCH_SIZE = 5000

INSERT_QUERY = """
INSERT INTO sales_transactions (
    invoice_no, stock_code, description, quantity,
    invoice_date, unit_price, customer_id, country,
    is_cancelled, is_return, is_invalid_price,
    is_invalid_record, revenue
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

def load_data():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Clear previous partial/old load before a fresh import
        cursor.execute("TRUNCATE TABLE sales_transactions")
        connection.commit()

        total_inserted = 0

        for chunk in pd.read_csv(
            CSV_PATH,
            chunksize=BATCH_SIZE,
            dtype={"invoice_no": str}
        ):
            chunk["invoice_date"] = pd.to_datetime(
                chunk["invoice_date"],
                errors="raise"
            )

            records = []

            for row in chunk.itertuples(index=False, name=None):
                (
                    invoice_no, stock_code, description, quantity,
                    invoice_date, unit_price, customer_id, country,
                    is_cancelled, is_return, is_invalid_price,
                    is_invalid_record, revenue
                ) = row

                record = (
                    invoice_no,
                    stock_code,
                    description,
                    int(quantity),
                    pd.Timestamp(invoice_date).to_pydatetime(),
                    float(unit_price),
                    None if pd.isna(customer_id) else int(customer_id),
                    country,
                    bool(is_cancelled),
                    bool(is_return),
                    bool(is_invalid_price),
                    bool(is_invalid_record),
                    float(revenue)
                )

                records.append(record)

            cursor.executemany(INSERT_QUERY, records)
            connection.commit()

            total_inserted += len(records)

            print(
                f"Inserted: {total_inserted:,} records"
            )

        print("\nDATA LOADING COMPLETED!")
        print("Total Records Inserted:", f"{total_inserted:,}")

    except Exception as error:
        connection.rollback()
        print("Data Loading Failed:", error)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    load_data()
