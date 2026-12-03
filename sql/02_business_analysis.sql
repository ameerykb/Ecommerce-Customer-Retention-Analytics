-- =============================================================
-- Olist: SQL business analysis (Phase 1)
-- Database: olist (load with src/load_to_mysql.py)
-- Main question: Why don't customers come back, and what can
-- the business do about it?
-- =============================================================

USE olist;


-- -------------------------------------------------------------
-- Q1. What is the status of all orders?
-- -------------------------------------------------------------
SELECT
    order_status,
    COUNT(*) AS orders
FROM orders
GROUP BY order_status
ORDER BY orders DESC;

-- Finding: 96,478 of 99,441 orders (~97%) are delivered; only 625
-- (~0.6%) are canceled. Delivery and review analysis uses delivered
-- orders only, since only these have a real delivery date.


-- -------------------------------------------------------------
-- Q2. How do orders and revenue change month by month?
-- -------------------------------------------------------------
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(DISTINCT o.order_id)                       AS orders,
    ROUND(SUM(p.payment_value), 2)                   AS revenue
FROM orders o
JOIN order_payments p ON p.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;

-- Findings:
-- * 2016 is almost empty (Oct: 265 orders, Dec: 1), so trend analysis
--   uses Jan 2017 - Aug 2018 (data ends Aug 2018).
-- * Peak month: Nov 2017 (7,289 orders, R$1.15M), 63% more orders than
--   Oct 2017; likely Black Friday (24 Nov 2017).
-- * Jan-Aug 2018 had ~52.8k orders vs ~22.0k in Jan-Aug 2017 (~2.4x),
--   but within 2018 growth flattened at ~6,000-7,000 orders/month.
-- * Revenue per order stays around R$155-160, so revenue grew through
--   more orders, not bigger orders.


-- -------------------------------------------------------------
-- Q3. How many customers come back?
-- Note: customer_id is new for every order; customer_unique_id is the
-- real person, so repeat purchases are counted on customer_unique_id.
-- -------------------------------------------------------------
SELECT
    orders_per_customer,
    COUNT(*) AS customers
FROM (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS orders_per_customer
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
) AS t
GROUP BY orders_per_customer
ORDER BY orders_per_customer;

-- Findings:
-- * 93,358 customers: 90,557 (97.0%) bought once, only 2,801 (3.0%)
--   bought 2+ times. One customer bought 15 times (outlier to check).
-- * Repeat customers produce only 5,921 of 96,478 delivered orders (~6%).
-- * Check: sum of (orders x customers) = 96,478 = delivered orders in Q1.


-- -------------------------------------------------------------
-- Q4. Do late deliveries get worse reviews?
-- Late = delivered after the estimated (promised) delivery date.
-- -------------------------------------------------------------
SELECT
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN 'Late'
        ELSE 'On time'
    END                           AS delivery_status,
    COUNT(*)                      AS orders,
    ROUND(AVG(r.review_score), 2) AS avg_review
FROM orders o
JOIN order_reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;

-- Findings:
-- * On time: 88,653 orders, average review 4.29
-- * Late:     7,700 orders (~8%), average review 2.57
-- * Late orders score 1.72 stars lower (~40% worse).
--   To be confirmed with a statistical test in Phase 3.


-- -------------------------------------------------------------
-- Q5. Does a bad first review stop customers from coming back?
-- Uses CTEs and window functions:
--   ROW_NUMBER() finds each customer's first order,
--   COUNT() OVER gives each customer's total delivered orders.
-- -------------------------------------------------------------
WITH cust_orders AS (
    SELECT
        c.customer_unique_id,
        o.order_id,
        ROW_NUMBER() OVER (PARTITION BY c.customer_unique_id
                           ORDER BY o.order_purchase_timestamp) AS order_rank,
        COUNT(*)     OVER (PARTITION BY c.customer_unique_id)   AS total_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
),
first_order AS (
    SELECT
        co.customer_unique_id,
        co.total_orders,
        MIN(r.review_score) AS first_review
    FROM cust_orders co
    JOIN order_reviews r ON r.order_id = co.order_id
    WHERE co.order_rank = 1
    GROUP BY co.customer_unique_id, co.total_orders
)
SELECT
    first_review                          AS first_order_review,
    COUNT(*)                              AS customers,
    SUM(total_orders > 1)                 AS came_back,
    ROUND(100 * AVG(total_orders > 1), 2) AS repeat_rate_pct
FROM first_order
GROUP BY first_review
ORDER BY first_review;

-- Findings:
--   first review | customers | came back | repeat rate
--   1            |     9,101 |       270 | 2.97%
--   2            |     2,838 |        83 | 2.92%
--   3            |     7,668 |       228 | 2.97%
--   4            |    18,366 |       511 | 2.78%
--   5            |    54,770 |     1,688 | 3.08%
-- * Repeat rate is ~3% whatever the first review was.
-- * Hypothesis "bad experience -> customer never returns" is NOT supported:
--   late delivery hurts reviews (Q4), but reviews barely change repeat rate.
--   The low repeat rate must have other causes (see Q6).


-- -------------------------------------------------------------
-- Q6. Does the category of the first purchase affect repeat rate?
-- Only categories with 500+ customers (avoids misleading small groups).
-- If a first order has items from several categories, MIN() picks one
-- (small simplification).
-- -------------------------------------------------------------
WITH cust_orders AS (
    SELECT
        c.customer_unique_id,
        o.order_id,
        ROW_NUMBER() OVER (PARTITION BY c.customer_unique_id
                           ORDER BY o.order_purchase_timestamp) AS order_rank,
        COUNT(*)     OVER (PARTITION BY c.customer_unique_id)   AS total_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
),
first_category AS (
    SELECT
        co.customer_unique_id,
        co.total_orders,
        MIN(t.product_category_name_english) AS category
    FROM cust_orders co
    JOIN order_items oi ON oi.order_id = co.order_id
    JOIN products p     ON p.product_id = oi.product_id
    LEFT JOIN category_translation t
           ON t.product_category_name = p.product_category_name
    WHERE co.order_rank = 1
    GROUP BY co.customer_unique_id, co.total_orders
)
SELECT
    category,
    COUNT(*)                              AS customers,
    SUM(total_orders > 1)                 AS came_back,
    ROUND(100 * AVG(total_orders > 1), 2) AS repeat_rate_pct
FROM first_category
GROUP BY category
HAVING customers >= 500
ORDER BY repeat_rate_pct DESC;

-- Findings:
-- * Highest: home_appliances 8.88% (676 customers), fashion_bags_accessories
--   5.71%, furniture_decor 4.63%, bed_bath_table 4.52%, sports_leisure 3.79%.
-- * Lowest: electronics 1.66%, musical_instruments 1.68%, consoles_games
--   1.90%, cool_stuff 1.91%, luggage_accessories 1.93%.
-- * Category moves repeat rate from 1.66% to 8.88% (5x+), far more than
--   first review score does (2.78%-3.08%, Q5).
-- * Home & lifestyle buyers return more; one-time "big purchase" categories
--   (electronics, instruments, consoles, luggage) rarely bring repeat buyers.
-- Cautions:
-- * home_appliances has only 676 customers; test significance in Phase 3.
-- * Some "repeat" orders in furniture / bed & bath may be one shopping trip
--   split into separate orders; check time gap between orders later.
-- Recommendation (draft): focus retention (second-order offers, "complete
-- your room" suggestions) on home & lifestyle first-time buyers; for
-- electronics buyers, cross-sell accessories instead.


-- -------------------------------------------------------------
-- Q7. Where are deliveries late? (by customer state)
-- -------------------------------------------------------------
SELECT
    c.customer_state                                         AS state,
    COUNT(*)                                                 AS orders,
    ROUND(AVG(DATEDIFF(o.order_delivered_customer_date,
                       o.order_purchase_timestamp)), 1)      AS avg_delivery_days,
    ROUND(100 * AVG(o.order_delivered_customer_date
                    > o.order_estimated_delivery_date), 2)   AS late_pct
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
ORDER BY late_pct DESC;

-- Findings:
-- * Most late: AL 23.93% (397 orders, 24.5 days), MA 19.67%, PI 15.97%,
--   CE 15.32%, SE 15.22%, BA 14.04% (north-east), and RJ 13.47%.
-- * SP: 40,494 orders (~42% of all), fastest (8.7 days), 5.89% late.
--   PR 5.00%, MG 5.61%.
-- * Far-north states wait longest (RR 29.3, AP 27.2, AM 26.4 days) but are
--   rarely late (AM 4.14%, AC 3.75%, RO 2.88%): they get longer promised
--   dates. "Late" reflects a wrong delivery estimate, not distance alone.
-- * RJ is the biggest business problem: 2nd-largest market (12,350 orders),
--   close to SP, yet 13.47% late (~1,660 late orders).
-- * Small samples (RR 41, AP 67, AC 80 orders): percentages not reliable.
-- Recommendation (draft): improve delivery-date estimates for north-east
-- states and Rio de Janeiro.
