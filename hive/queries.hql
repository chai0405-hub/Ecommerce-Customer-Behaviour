-- OPTIONAL: Hive analysis over the same data stored in HDFS.
-- Requires Apache Hive to be installed. Run with:  hive -f hive/queries.hql
-- (Replace 'chai' below with your Linux username if different.)

CREATE DATABASE IF NOT EXISTS ecommerce;
USE ecommerce;

CREATE EXTERNAL TABLE IF NOT EXISTS orders (
  order_id       STRING,
  customer_id    STRING,
  product        STRING,
  category       STRING,
  price          DOUBLE,
  quantity       INT,
  order_date     STRING,
  city           STRING,
  payment_method STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/chai/ecommerce/input'
TBLPROPERTIES ('skip.header.line.count'='1');

-- 1. Total revenue, orders and units
SELECT COUNT(*) AS total_orders, SUM(quantity) AS total_units,
       ROUND(SUM(price * quantity), 2) AS total_revenue
FROM orders;

-- 2. Top 10 products by revenue
SELECT product, SUM(quantity) AS units, ROUND(SUM(price * quantity), 2) AS revenue
FROM orders GROUP BY product ORDER BY revenue DESC LIMIT 10;

-- 3. Revenue by category
SELECT category, ROUND(SUM(price * quantity), 2) AS revenue
FROM orders GROUP BY category ORDER BY revenue DESC;

-- 4. Monthly sales trend
SELECT SUBSTR(order_date, 1, 7) AS month, ROUND(SUM(price * quantity), 2) AS revenue
FROM orders GROUP BY SUBSTR(order_date, 1, 7) ORDER BY month;

-- 5. Top 10 customers by spending
SELECT customer_id, COUNT(*) AS orders, ROUND(SUM(price * quantity), 2) AS spent
FROM orders GROUP BY customer_id ORDER BY spent DESC LIMIT 10;
