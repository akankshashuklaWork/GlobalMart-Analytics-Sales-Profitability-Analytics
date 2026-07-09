-- ============================================================================
-- Sales & Profitability Analysis — SQL Queries
-- Database: superstore.db (table: orders)
-- Global Superstore dataset, 2011–2014, 7 markets, 147 countries, 51,290 rows
-- ============================================================================


-- 1. TOP-LINE KPIs
-- Overall revenue, profit, margin, and share of orders that lost money.
SELECT
    COUNT(*)                                   AS total_line_items,
    ROUND(SUM(Sales), 0)                       AS total_sales,
    ROUND(SUM(Profit), 0)                      AS total_profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS overall_margin_pct,
    ROUND(100.0 * SUM(CASE WHEN Profit < 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_loss_making_orders
FROM orders;


-- 2. PROFITABILITY BY CATEGORY
-- Which product categories actually make money, and how much.
SELECT
    Category,
    ROUND(SUM(Sales), 0)                       AS sales,
    ROUND(SUM(Profit), 0)                      AS profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS margin_pct
FROM orders
GROUP BY Category
ORDER BY profit DESC;


-- 3. SUB-CATEGORIES LOSING MONEY
-- Tables is the only sub-category with negative profit overall — find where.
SELECT
    Sub_Category,
    ROUND(SUM(Sales), 0)  AS sales,
    ROUND(SUM(Profit), 0) AS profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS margin_pct,
    COUNT(*) AS orders
FROM orders
GROUP BY Sub_Category
HAVING SUM(Profit) < 0
ORDER BY profit ASC;


-- 4. DISCOUNT vs PROFITABILITY
-- Bucket orders by discount rate to show where discounting stops paying off.
SELECT
    CASE
        WHEN Discount = 0 THEN '0%'
        WHEN Discount <= 0.10 THEN '1-10%'
        WHEN Discount <= 0.20 THEN '11-20%'
        WHEN Discount <= 0.30 THEN '21-30%'
        WHEN Discount <= 0.50 THEN '31-50%'
        ELSE '50%+'
    END AS discount_bucket,
    COUNT(*)                                   AS orders,
    ROUND(SUM(Sales), 0)                       AS sales,
    ROUND(SUM(Profit), 0)                      AS profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS margin_pct
FROM orders
GROUP BY discount_bucket
ORDER BY MIN(Discount);


-- 5. TABLES: WHERE IS THE LOSS COMING FROM?
-- The Tables sub-category loses money in every major market — confirms it's
-- a structural pricing/discount problem, not a one-off region.
SELECT
    Market,
    COUNT(*)                                   AS orders,
    ROUND(SUM(Sales), 0)                       AS sales,
    ROUND(SUM(Profit), 0)                      AS profit,
    ROUND(AVG(Discount) * 100, 1)              AS avg_discount_pct
FROM orders
WHERE Sub_Category = 'Tables'
GROUP BY Market
ORDER BY profit ASC;


-- 6. REGIONAL PERFORMANCE
-- Rank regions by margin, not just by sales volume (Southeast Asia has real
-- sales but almost no margin).
SELECT
    Region,
    ROUND(SUM(Sales), 0)                       AS sales,
    ROUND(SUM(Profit), 0)                      AS profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS margin_pct
FROM orders
GROUP BY Region
ORDER BY margin_pct ASC;


-- 7. YEAR-OVER-YEAR GROWTH
-- Revenue almost doubled 2011→2014, but did margin keep pace?
SELECT
    Order_Year,
    ROUND(SUM(Sales), 0)                       AS sales,
    ROUND(SUM(Profit), 0)                      AS profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS margin_pct,
    ROUND(AVG(Discount) * 100, 2)              AS avg_discount_pct
FROM orders
GROUP BY Order_Year
ORDER BY Order_Year;


-- 8. TOP 10 MOST PROFITABLE PRODUCTS
SELECT
    Product_Name,
    Category,
    Sub_Category,
    ROUND(SUM(Sales), 0)  AS sales,
    ROUND(SUM(Profit), 0) AS profit
FROM orders
GROUP BY Product_Name, Category, Sub_Category
ORDER BY profit DESC
LIMIT 10;


-- 9. BOTTOM 10 PRODUCTS BY PROFIT (biggest money losers)
SELECT
    Product_Name,
    Category,
    Sub_Category,
    ROUND(SUM(Sales), 0)  AS sales,
    ROUND(SUM(Profit), 0) AS profit,
    ROUND(AVG(Discount) * 100, 1) AS avg_discount_pct
FROM orders
GROUP BY Product_Name, Category, Sub_Category
ORDER BY profit ASC
LIMIT 10;


-- 10. CUSTOMER SEGMENT PROFITABILITY
SELECT
    Segment,
    COUNT(DISTINCT Customer_ID)                AS customers,
    ROUND(SUM(Sales), 0)                       AS sales,
    ROUND(SUM(Profit), 0)                      AS profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS margin_pct
FROM orders
GROUP BY Segment
ORDER BY profit DESC;


-- 11. SHIP MODE: SPEED vs COST TRADE-OFF
SELECT
    Ship_Mode,
    COUNT(*)                                   AS orders,
    ROUND(AVG(Ship_Lag_Days), 1)               AS avg_ship_lag_days,
    ROUND(AVG(Shipping_Cost), 2)               AS avg_shipping_cost,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS margin_pct
FROM orders
GROUP BY Ship_Mode
ORDER BY avg_ship_lag_days;


-- 12. MONTHLY SALES & PROFIT TREND
SELECT
    Order_Month,
    ROUND(SUM(Sales), 0)  AS sales,
    ROUND(SUM(Profit), 0) AS profit
FROM orders
GROUP BY Order_Month
ORDER BY Order_Month;
