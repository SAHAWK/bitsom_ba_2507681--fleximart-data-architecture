
-- ============================================
-- FlexiMart Data Warehouse Load Script
-- Source: fleximart (OLTP)
-- Target: fleximart_dw (Star Schema)
-- ============================================

USE fleximart_dw;

-- -----------------------------
-- Load dim_date
-- -----------------------------
INSERT INTO dim_date (date_key, full_date, day_of_week, day_of_month, month, month_name, quarter, year, is_weekend)
SELECT DISTINCT
    DATE_FORMAT(o.order_date, '%Y%m%d') AS date_key,
    DATE(o.order_date) AS full_date,
    DAYNAME(o.order_date) AS day_of_week,
    DAY(o.order_date) AS day_of_month,
    MONTH(o.order_date) AS month,
    MONTHNAME(o.order_date) AS month_name,
    CONCAT('Q', QUARTER(o.order_date)) AS quarter,
    YEAR(o.order_date) AS year,
    CASE WHEN DAYOFWEEK(o.order_date) IN (1,7) THEN TRUE ELSE FALSE END AS is_weekend
FROM fleximart.orders o;

-- -----------------------------
-- Load dim_product
-- -----------------------------
INSERT INTO dim_product (product_id, product_name, category, subcategory, unit_price)
SELECT
    CONCAT('P', p.product_id) AS product_id,
    p.product_name,
    p.category,
    'General' AS subcategory,
    p.price AS unit_price
FROM fleximart.products p;

-- -----------------------------
-- Load dim_customer
-- -----------------------------
INSERT INTO dim_customer (customer_id, customer_name, city, state, customer_segment)
SELECT
    CONCAT('C', c.customer_id) AS customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.city,
    'Unknown' AS state,
    'Retail' AS customer_segment
FROM fleximart.customers c;

-- -----------------------------
-- Load fact_sales
-- -----------------------------
INSERT INTO fact_sales (
    date_key,
    product_key,
    customer_key,
    quantity_sold,
    unit_price,
    discount_amount,
    total_amount
)
SELECT
    DATE_FORMAT(o.order_date, '%Y%m%d') AS date_key,
    dp.product_key,
    dc.customer_key,
    oi.quantity AS quantity_sold,
    oi.unit_price,
    0 AS discount_amount,
    oi.subtotal AS total_amount
FROM fleximart.orders o
JOIN fleximart.order_items oi ON o.order_id = oi.order_id
JOIN dim_product dp ON dp.product_id = CONCAT('P', oi.product_id)
JOIN dim_customer dc ON dc.customer_id = CONCAT('C', o.customer_id);
