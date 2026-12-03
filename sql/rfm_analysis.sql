
USE retailpulse_db;

DROP TABLE IF EXISTS customer_rfm;

CREATE TABLE customer_rfm AS
SELECT
    customer_id,
    recency,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,

    CASE
        WHEN r_score + f_score + m_score >= 13
            THEN 'Champions'
        WHEN r_score + f_score + m_score >= 10
            THEN 'Loyal Customers'
        WHEN r_score + f_score + m_score >= 8
            THEN 'Potential Loyalists'
        WHEN r_score <= 2
            THEN 'At Risk'
        ELSE 'Needs Attention'
    END AS customer_segment

FROM (
    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        NTILE(5) OVER (ORDER BY recency DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score

    FROM (
        SELECT
            customer_id,
            DATEDIFF('2011-12-09', MAX(invoice_date)) AS recency,
            COUNT(DISTINCT invoice_no) AS frequency,
            ROUND(SUM(revenue), 2) AS monetary

        FROM sales_transactions
        WHERE customer_id IS NOT NULL
        GROUP BY customer_id
    ) AS customer_metrics
) AS scored_customers;

-- Verify saved records
SELECT COUNT(*) AS total_customers
FROM customer_rfm;

-- View customer segments
SELECT
    customer_segment,
    COUNT(*) AS total_customers,
    ROUND(SUM(monetary), 2) AS total_revenue
FROM customer_rfm
GROUP BY customer_segment
ORDER BY total_revenue DESC;
