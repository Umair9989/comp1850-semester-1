-- Run from this directory with: sqlite3 leeds_eats.db
-- Then run this file with: .read missing.sql
-- Answers use LEFT JOIN ... IS NULL and NOT EXISTS.

.headers on
.mode column

-- ----------------------------------------------------------------------
-- Email 1: Menu items nobody has ordered
-- ----------------------------------------------------------------------

SELECT m.restaurant_id, m.name
FROM menu_items m
LEFT JOIN order_items oi
  ON m.item_id = oi.item_id
WHERE oi.item_id IS NULL;

-- These are the menu items with no matching order item.


-- ----------------------------------------------------------------------
-- Email 2: Orders with no review
-- ----------------------------------------------------------------------

SELECT o.order_id, o.customer_id
FROM orders o
LEFT JOIN reviews r
  ON o.order_id = r.order_id
WHERE r.review_id IS NULL;

-- These orders have not received a review yet.


-- ----------------------------------------------------------------------
-- Email 3: Customers without an Eat Points account
-- ----------------------------------------------------------------------

SELECT c.name, c.email
FROM customers c
LEFT JOIN loyalty_accounts la
  ON c.customer_id = la.customer_id
WHERE la.account_id IS NULL;

-- These customers do not have a loyalty account.


-- ----------------------------------------------------------------------
-- Email 4: Order count for every restaurant
-- ----------------------------------------------------------------------

SELECT r.name, COUNT(o.order_id) AS order_count
FROM restaurants r
LEFT JOIN orders o
  ON r.restaurant_id = o.restaurant_id
GROUP BY r.restaurant_id, r.name
ORDER BY order_count DESC, r.restaurant_id;

-- This list includes every restaurant, including those with zero orders.


-- ----------------------------------------------------------------------
-- Email 5: Menu item count for every restaurant
-- ----------------------------------------------------------------------

SELECT r.name, COUNT(m.item_id) AS menu_item_count
FROM restaurants r
LEFT JOIN menu_items m
  ON r.restaurant_id = m.restaurant_id
GROUP BY r.restaurant_id, r.name
ORDER BY menu_item_count, r.restaurant_id;

-- This list includes every restaurant, including those with no menu items.


-- ----------------------------------------------------------------------
-- Email 6: Each customer and the person who referred them
-- ----------------------------------------------------------------------

SELECT c.name AS customer, COALESCE(referrer.name, '') AS referred_by
FROM customers c
LEFT JOIN customers referrer
  ON c.referred_by = referrer.customer_id
ORDER BY c.customer_id;

-- Every customer is listed, with a blank referrer when nobody referred them.


-- ----------------------------------------------------------------------
-- Email 7: Delivered orders per driver
-- ----------------------------------------------------------------------

SELECT d.name, COUNT(o.order_id) AS delivered_order_count
FROM drivers d
LEFT JOIN orders o
  ON d.driver_id = o.driver_id
 AND o.status = 'delivered'
GROUP BY d.driver_id, d.name
ORDER BY delivered_order_count, d.driver_id;

-- Every driver is listed, including drivers with no delivered orders.


-- ----------------------------------------------------------------------
-- Email 8: Restaurants with no reviews
-- ----------------------------------------------------------------------

SELECT r.name
FROM restaurants r
LEFT JOIN orders o
  ON r.restaurant_id = o.restaurant_id
LEFT JOIN reviews rv
  ON o.order_id = rv.order_id
GROUP BY r.restaurant_id, r.name
HAVING COUNT(rv.review_id) = 0
ORDER BY r.name;

-- These restaurants have no reviews, including restaurants with no orders.


-- ----------------------------------------------------------------------
-- Email 9: Gold-tier customers who have never used a reward
-- ----------------------------------------------------------------------

SELECT c.name
FROM customers c
JOIN loyalty_accounts la
  ON c.customer_id = la.customer_id
WHERE la.tier = 'gold'
  AND NOT EXISTS (
    SELECT 1
    FROM orders o
    JOIN reward_transactions rt
      ON o.order_id = rt.order_id
    WHERE o.customer_id = c.customer_id
  )
ORDER BY c.name;

-- These gold-tier customers have never used a reward.
