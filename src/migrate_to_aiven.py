
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# --------------------------------------------------
# SOURCE: LOCAL XAMPP
# --------------------------------------------------

local_db = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "retailpulse_db",
    "port": 3306
}

# --------------------------------------------------
# TARGET: AIVEN MYSQL
# --------------------------------------------------

aiven_db = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
    "port": int(os.getenv("DB_PORT", "24029")),
    "ssl_ca": os.path.abspath(os.getenv("DB_SSL_CA", "certs/ca.pem")),
    "ssl_verify_cert": True
}

CHUNK_SIZE = 5000


def create_tables(target):

    cursor = target.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales_transactions (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            invoice_no VARCHAR(30),
            stock_code VARCHAR(30),
            description TEXT,
            quantity INT NOT NULL,
            invoice_date DATETIME NOT NULL,
            unit_price DECIMAL(12,4) NOT NULL,
            customer_id BIGINT NULL,
            country VARCHAR(100),
            is_cancelled BOOLEAN DEFAULT FALSE,
            is_return BOOLEAN DEFAULT FALSE,
            is_invalid_price BOOLEAN DEFAULT FALSE,
            is_invalid_record BOOLEAN DEFAULT FALSE,
            revenue DECIMAL(14,4) NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_rfm (
            customer_id BIGINT PRIMARY KEY,
            recency INT,
            frequency INT,
            monetary DECIMAL(14,2),
            r_score INT,
            f_score INT,
            m_score INT,
            customer_segment VARCHAR(50)
        )
    """)

    target.commit()
    cursor.close()


def transfer_table(source, target, table_name, columns):

    source_cursor = source.cursor(buffered=False)
    target_cursor = target.cursor()

    column_names = ", ".join(columns)
    placeholders = ", ".join(["%s"] * len(columns))

    source_cursor.execute(
        f"SELECT {column_names} FROM {table_name}"
    )

    target_cursor.execute(f"TRUNCATE TABLE {table_name}")
    target.commit()

    insert_query = (
        f"INSERT INTO {table_name} "
        f"({column_names}) VALUES ({placeholders})"
    )

    total = 0

    while True:

        rows = source_cursor.fetchmany(CHUNK_SIZE)

        if not rows:
            break

        target_cursor.executemany(insert_query, rows)
        target.commit()

        total += len(rows)

        print(f"{table_name}: {total:,} records transferred")

    source_cursor.close()
    target_cursor.close()

    return total


def create_indexes(target):

    indexes = {
        "sales_transactions": [
            ("idx_invoice_no", "invoice_no"),
            ("idx_customer_id", "customer_id"),
            ("idx_invoice_date", "invoice_date"),
            ("idx_stock_code", "stock_code")
        ]
    }

    cursor = target.cursor()

    for table, index_list in indexes.items():

        for index_name, column_name in index_list:

            cursor.execute("""
                SELECT COUNT(*)
                FROM information_schema.statistics
                WHERE table_schema = DATABASE()
                  AND table_name = %s
                  AND index_name = %s
            """, (table, index_name))

            exists = cursor.fetchone()[0]

            if not exists:
                cursor.execute(
                    f"CREATE INDEX {index_name} "
                    f"ON {table} ({column_name})"
                )

    target.commit()
    cursor.close()


def main():

    source = None
    target = None

    try:

        print("=" * 55)
        print("RETAILPULSE - AIVEN DATA MIGRATION")
        print("=" * 55)

        if not aiven_db["host"] or not aiven_db["password"]:
            raise ValueError("Aiven credentials missing in .env")

        if not os.path.isfile(aiven_db["ssl_ca"]):
            raise FileNotFoundError("Aiven SSL certificate not found")

        print("\nConnecting to local XAMPP...")
        source = mysql.connector.connect(**local_db)
        print("Local database connected!")

        print("\nConnecting to Aiven...")
        target = mysql.connector.connect(**aiven_db)
        print("Aiven database connected!")

        print("\nCreating target tables...")
        create_tables(target)
        print("Tables ready!")

        sales_columns = [
            "invoice_no",
            "stock_code",
            "description",
            "quantity",
            "invoice_date",
            "unit_price",
            "customer_id",
            "country",
            "is_cancelled",
            "is_return",
            "is_invalid_price",
            "is_invalid_record",
            "revenue"
        ]

        rfm_columns = [
            "customer_id",
            "recency",
            "frequency",
            "monetary",
            "r_score",
            "f_score",
            "m_score",
            "customer_segment"
        ]

        print("\nStarting sales migration...")
        sales_count = transfer_table(
            source, target, "sales_transactions", sales_columns
        )

        print("\nStarting RFM migration...")
        rfm_count = transfer_table(
            source, target, "customer_rfm", rfm_columns
        )

        print("\nCreating database indexes...")
        create_indexes(target)

        print("\nVerifying Aiven records...")

        cursor = target.cursor()

        cursor.execute("SELECT COUNT(*) FROM sales_transactions")
        remote_sales = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM customer_rfm")
        remote_rfm = cursor.fetchone()[0]

        cursor.close()

        print("\n" + "=" * 55)
        print("MIGRATION SUMMARY")
        print("=" * 55)
        print("Sales transferred:", f"{sales_count:,}")
        print("RFM transferred:", f"{rfm_count:,}")
        print("Aiven sales records:", f"{remote_sales:,}")
        print("Aiven RFM records:", f"{remote_rfm:,}")

        if sales_count == remote_sales and rfm_count == remote_rfm:
            print("\nMIGRATION SUCCESSFUL!")
        else:
            print("\nWARNING: Record counts do not match.")

    except Exception as error:
        print("\nMIGRATION ERROR:", error)

    finally:

        if source and source.is_connected():
            source.close()

        if target and target.is_connected():
            target.close()

        print("\nDatabase connections closed.")


if __name__ == "__main__":
    main()
