
import os
import mysql.connector
import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

def get_db_config():

    config = {}

    try:
        import streamlit as st

        for key in [
            "DB_HOST",
            "DB_USER",
            "DB_PASSWORD",
            "DB_NAME",
            "DB_PORT",
            "DB_SSL_CA"
        ]:
            if key in st.secrets:
                config[key] = st.secrets[key]

    except Exception:
        pass

    return {
        "DB_HOST": config.get("DB_HOST") or os.getenv("DB_HOST", "localhost"),
        "DB_USER": config.get("DB_USER") or os.getenv("DB_USER", "root"),
        "DB_PASSWORD": config.get("DB_PASSWORD") or os.getenv("DB_PASSWORD", ""),
        "DB_NAME": config.get("DB_NAME") or os.getenv("DB_NAME", "retailpulse_db"),
        "DB_PORT": int(config.get("DB_PORT") or os.getenv("DB_PORT", "3306")),
        "DB_SSL_CA": config.get("DB_SSL_CA") or os.getenv("DB_SSL_CA")
    }


# ==================================================
# DATABASE ENGINE
# ==================================================

@lru_cache(maxsize=1)
def get_engine():

    db = get_db_config()

    connection_url = URL.create(
        drivername="mysql+mysqlconnector",
        username=db["DB_USER"],
        password=db["DB_PASSWORD"],
        host=db["DB_HOST"],
        port=db["DB_PORT"],
        database=db["DB_NAME"]
    )

    connect_args = {}

    if db["DB_SSL_CA"]:
        connect_args["ssl_ca"] = os.path.abspath(db["DB_SSL_CA"])
        connect_args["ssl_verify_cert"] = True

    return create_engine(
        connection_url,
        connect_args=connect_args,
        pool_pre_ping=True,
        pool_recycle=3600
    )


# ==================================================
# MYSQL CONNECTION
# ==================================================

def get_connection():

    db = get_db_config()

    connection_args = {
        "host": db["DB_HOST"],
        "user": db["DB_USER"],
        "password": db["DB_PASSWORD"],
        "database": db["DB_NAME"],
        "port": db["DB_PORT"]
    }

    if db["DB_SSL_CA"]:
        connection_args["ssl_ca"] = os.path.abspath(db["DB_SSL_CA"])
        connection_args["ssl_verify_cert"] = True

    return mysql.connector.connect(**connection_args)


# ==================================================
# GENERIC QUERY FUNCTION
# ==================================================

def read_query(query, params=None):

    engine = get_engine()

    with engine.connect() as connection:
        return pd.read_sql(
            text(query),
            connection,
            params=params
        )


# ==================================================
# EXECUTIVE KPI SUMMARY
# ==================================================

def get_executive_kpis():

    query = """
        SELECT
            ROUND(SUM(revenue), 2) AS total_revenue,
            COUNT(DISTINCT invoice_no) AS total_orders,
            COUNT(DISTINCT customer_id) AS total_customers,
            SUM(quantity) AS total_units
        FROM sales_transactions
    """

    df = read_query(query)
    return df.iloc[0].to_dict()


# ==================================================
# RFM CUSTOMER DATA
# ==================================================

def get_rfm_data():

    query = """
        SELECT
            customer_id,
            recency,
            frequency,
            monetary,
            r_score,
            f_score,
            m_score,
            customer_segment
        FROM customer_rfm
    """

    return read_query(query)


# ==================================================
# FULL SALES DATA
# ==================================================

def get_sales_data():

    query = """
        SELECT *
        FROM sales_transactions
    """

    return read_query(query)


# ==================================================
# MONTHLY SALES ANALYSIS
# ==================================================


def get_monthly_sales(start_date=None, end_date=None):

    query = """
        SELECT
            CONCAT(
                sales_year,
                '-',
                LPAD(sales_month, 2, '0')
            ) AS month,
            Revenue,
            Orders,
            Units
        FROM (
            SELECT
                YEAR(invoice_date) AS sales_year,
                MONTH(invoice_date) AS sales_month,
                ROUND(SUM(revenue), 2) AS Revenue,
                COUNT(DISTINCT invoice_no) AS Orders,
                SUM(quantity) AS Units
            FROM sales_transactions
            WHERE (
                :start_date IS NULL
                OR invoice_date >= :start_date
            )
            AND (
                :end_date IS NULL
                OR invoice_date < DATE_ADD(:end_date, INTERVAL 1 DAY)
            )
            GROUP BY
                YEAR(invoice_date),
                MONTH(invoice_date)
        ) AS monthly_sales
        ORDER BY sales_year, sales_month
    """

    return read_query(
        query,
        {
            "start_date": start_date,
            "end_date": end_date
        }
    )



# ==================================================
# PRODUCT PERFORMANCE
# ==================================================

def get_product_performance():

    query = """
        SELECT
            stock_code,
            description,
            ROUND(SUM(revenue), 2) AS Revenue,
            SUM(quantity) AS Quantity,
            COUNT(DISTINCT invoice_no) AS Orders
        FROM sales_transactions
        GROUP BY stock_code, description
        ORDER BY Revenue DESC
    """

    return read_query(query)


# ==================================================
# COUNTRY PERFORMANCE
# ==================================================

def get_country_performance():

    query = """
        SELECT
            country,
            ROUND(SUM(revenue), 2) AS Revenue,
            COUNT(DISTINCT invoice_no) AS Orders,
            COUNT(DISTINCT customer_id) AS Customers,
            SUM(quantity) AS Units
        FROM sales_transactions
        GROUP BY country
        ORDER BY Revenue DESC
    """

    return read_query(query)


# ==================================================
# CUSTOMER PERFORMANCE
# ==================================================

def get_customer_performance():

    query = """
        SELECT
            customer_id,
            ROUND(SUM(revenue), 2) AS Revenue,
            COUNT(DISTINCT invoice_no) AS Orders,
            SUM(quantity) AS Units,
            MAX(invoice_date) AS Last_Purchase
        FROM sales_transactions
        WHERE customer_id IS NOT NULL
        GROUP BY customer_id
        ORDER BY Revenue DESC
    """

    return read_query(query)


# ==================================================
# DATABASE CONNECTION TEST
# ==================================================

def test_database():

    try:

        engine = get_engine()

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("=" * 50)
        print("RETAILPULSE DATABASE CONNECTION")
        print("=" * 50)

        kpis = get_executive_kpis()
        rfm = get_rfm_data()

        print("Database Status: Connected")
        print("RFM Customers:", len(rfm))
        print("Total Revenue:", kpis["total_revenue"])
        print("Total Orders:", kpis["total_orders"])
        print("Total Customers:", kpis["total_customers"])
        print("Total Units:", kpis["total_units"])

        print("\nAGGREGATION TESTS")
        print("-" * 50)

        print("Monthly Records:", len(get_monthly_sales()))
        print("Product Records:", len(get_product_performance()))
        print("Country Records:", len(get_country_performance()))
        print("Customer Records:", len(get_customer_performance()))

        print("\nDatabase Integration Successful!")

    except Exception as error:
        print("Database Error:", error)


if __name__ == "__main__":
    test_database()
