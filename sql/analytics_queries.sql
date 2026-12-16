-- 1. Total Revenue and Units Sold by Product Category
SELECT
    category,
    COUNT(order_id) AS total_orders,
    SUM(quantity) AS units_sold,
    ROUND(SUM(total_amount), 2) AS total_revenue
FROM fact_orders
GROUP BY category
ORDER BY total_revenue DESC;

-- 2. Daily Sales Trend
SELECT
    order_date,
    COUNT(order_id) AS orders_count,
    ROUND(SUM(total_amount), 2) AS daily_revenue
FROM fact_orders
GROUP BY order_date
ORDER BY order_date ASC;

-- 3. Top Customers by Spend
SELECT
    customer_name,
    ROUND(SUM(total_amount), 2) AS total_spent
FROM fact_orders
GROUP BY customer_name
ORDER BY total_spent DESC;