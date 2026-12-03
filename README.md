# RetailPulse – Retail Sales Intelligence & Business Analytics Platform

RetailPulse is an end-to-end Data Analytics project designed to analyze retail sales transactions, identify business trends, evaluate product and customer performance, and generate actionable business insights through an interactive Streamlit dashboard.

The project uses Python, Pandas, MySQL, SQL, and Streamlit to transform raw retail transaction data into meaningful business intelligence.

## Project Objectives

- Analyze overall retail sales performance.
- Identify monthly revenue and order trends.
- Evaluate top-performing products.
- Compare sales performance across countries.
- Analyze customer purchasing behavior.
- Segment customers using RFM (Recency, Frequency, Monetary) analysis.
- Build an interactive business analytics dashboard.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn, Plotly |
| Database | MySQL |
| SQL | MySQL Queries, Aggregations, Window Functions |
| Dashboard | Streamlit |
| Machine Learning | Scikit-learn |
| Development Tools | VS Code, Jupyter Notebook, Git, GitHub |

## Key Features

### 1. Data Cleaning & Validation
- Processed more than one million retail transaction records.
- Handled missing product descriptions.
- Identified duplicate transactions.
- Separated cancelled transactions and returns.
- Validated sales records and pricing exceptions.

### 2. Executive Sales Overview
- Total Revenue
- Total Orders
- Total Customers
- Total Units Sold
- Average Order Value

### 3. Sales Analytics
- Monthly revenue trends.
- Order volume analysis.
- Units sold analysis.
- Date-based filtering.

### 4. Product Analytics
- Top-performing products by revenue.
- Top-selling products by quantity.
- Product-level order analysis.

### 5. Country Analytics
- Country-wise revenue.
- Orders and customer distribution.
- Geographic sales performance.

### 6. Customer Analytics
- Customer revenue analysis.
- Customer purchase frequency.
- Top customer identification.

### 7. RFM Customer Segmentation
Customers are grouped using:
- Recency – How recently a customer purchased.
- Frequency – How often a customer purchased.
- Monetary – How much a customer spent.

Customer segments include Champions, Loyal Customers, Potential Loyalists, At Risk, and Needs Attention.

## Key Business Insights

- Total Revenue: £20,476,260.45
- Total Orders: 40,077
- Total Customers: 5,878
- Total Units Sold: 11,205,148
- Average Order Value: £510.92
- United Kingdom contributed approximately 85% of total revenue.
- November 2011 recorded the highest monthly revenue in the analyzed period.

## Project Structure

```text
RetailPulse/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── dashboard/
│   ├── charts.py
│   └── components.py
│
├── reports/
│
├── sql/
│   ├── create_tables.sql
│   ├── insert_data.sql
│   ├── analysis_queries.sql
│   └── rfm_analysis.sql
│
├── src/
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── data_analysis.py
│   ├── data_validation.py
│   ├── database.py
│   ├── load_to_mysql.py
│   ├── monthly_sales_analysis.py
│   ├── product_analysis.py
│   ├── country_analysis.py
│   ├── customer_analysis.py
│   └── rfm_analysis.py
│
├── tests/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
└── README.md
```

## Dataset

**Dataset:** Online Retail II

**Source:** UCI Machine Learning Repository

Dataset link: https://archive.ics.uci.edu/dataset/502/online+retail+ii

The dataset contains retail transactions from December 2009 to December 2011.

The original dataset contains approximately 1.06 million transaction records.

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/nikhildeshmuk98/RetailPulse.git
cd RetailPulse
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

- Install and start MySQL using XAMPP.
- Create a database named `retailpulse_db`.
- Configure database credentials in a local `.env` file.

Example:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=retailpulse_db
DB_PORT=3306
```

### 5. Prepare the dataset

Download the Online Retail II dataset from UCI and place the extracted Excel file at:

```text
data/raw/online_retail_II.xlsx
```

### 6. Run the data pipeline

Run the Python scripts in the following order:

```bash
python src/data_loader.py
python src/data_quality_audit.py
python src/data_cleaning.py
python src/data_validation.py
python src/data_analysis.py
```

Run the analysis scripts:

```bash
python src/monthly_sales_analysis.py
python src/product_analysis.py
python src/country_analysis.py
python src/customer_analysis.py
python src/rfm_analysis.py
```

Create the MySQL tables using the SQL scripts in the `sql/` directory, then load the cleaned sales data:

```bash
python src/load_to_mysql.py
```

Run the RFM SQL analysis to create the `customer_rfm` table.

### 7. Test database connection

```bash
python src/database.py
```

### 8. Launch the dashboard

```bash
streamlit run app.py
```

The dashboard will open in your browser.

## Dashboard Pages

1. Executive Overview
2. Sales Analytics
3. Product Analytics
4. Country Analytics
5. Customer Analytics
6. RFM Segmentation

## Future Enhancements

- Deploy the dashboard to Streamlit Community Cloud.
- Integrate a cloud-hosted MySQL database.
- Add sales forecasting.
- Add advanced customer behavior analysis.
- Improve dashboard interactivity and reporting.

## Author

**Nikhil Deshmuk**

GitHub: https://github.com/nikhildeshmuk98

---

*RetailPulse is an independent portfolio project developed to demonstrate practical skills in data cleaning, exploratory data analysis, SQL, customer segmentation, data visualization, and dashboard development.*

## Dashboard Screenshots

### 1. Executive Overview
![Executive Overview](docs/screenshots/01_executive_overview.png)

### 2. Sales Analytics
![Sales Analytics](docs/screenshots/02_sales_analytics.png)

### 3. Product Analytics
![Product Analytics](docs/screenshots/03_product_analytics.png)

### 4. Country Analytics
![Country Analytics](docs/screenshots/04_country_analytics.png)

### 5. Customer Analytics
![Customer Analytics](docs/screenshots/05_customer_analytics.png)

### 6. RFM Segmentation
![RFM Segmentation](docs/screenshots/06_rfm_segmentation.png)
