-- ======================================================================
-- queries.sql: get each query working here before you put it in Python
--
-- Open the database in this folder:   sqlite3 leeds_eats.db
-- Run this file:                       .read queries.sql
--
-- These reporting queries are read-only, so you can run the whole file or
-- select one query at a time.
--
-- Where Python will use a ?, put a real value here for testing, e.g.
-- WHERE cuisine = 'Thai'. Swap it for ? when you copy the query across.
--
-- To try an UPDATE, INSERT or DELETE without keeping the change, wrap it in a transaction:
--     BEGIN;
--     UPDATE ... ;
--     SELECT ... ;      -- check it did what you expected
--     ROLLBACK;         -- undo it
-- ======================================================================

.headers on
.mode column
PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------
-- OPERATIONS
-- ----------------------------------------------------------------------

-- Restaurants with no orders
SELECT r.restaurant_id, r.name
FROM restaurants r
LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
WHERE o.order_id IS NULL
ORDER BY r.name;

-- Five busiest restaurants
SELECT r.name, COUNT(o.order_id) AS order_count
FROM restaurants r
LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
GROUP BY r.restaurant_id, r.name
ORDER BY order_count DESC, r.name
LIMIT 5;

-- Orders waiting for a driver
SELECT o.order_id, r.name, o.order_time
FROM orders o
JOIN restaurants r ON o.restaurant_id = r.restaurant_id
WHERE o.driver_id IS NULL
ORDER BY o.order_time, o.order_id;


-- ----------------------------------------------------------------------
-- HR
-- ----------------------------------------------------------------------

-- All drivers
SELECT driver_id, name, vehicle, phone
FROM drivers
ORDER BY name;

-- Delivered orders per driver, including drivers with none
SELECT d.driver_id, d.name, COUNT(o.order_id) AS delivered_orders
FROM drivers d
LEFT JOIN orders o
  ON d.driver_id = o.driver_id
 AND o.status = 'delivered'
GROUP BY d.driver_id, d.name
ORDER BY delivered_orders, d.name;


-- ----------------------------------------------------------------------
-- CUSTOMER RELATIONS
-- ----------------------------------------------------------------------

-- Find a customer by email (replace the test value)
SELECT customer_id, name, postcode, phone, joined_date
FROM customers
WHERE email = 'customer@example.com';

-- Customer order history (replace the test ID)
SELECT o.order_id, r.name AS restaurant, o.order_time, o.status
FROM orders o
JOIN restaurants r ON o.restaurant_id = r.restaurant_id
WHERE o.customer_id = 1
ORDER BY o.order_time DESC, o.order_id DESC;

-- Low-rated reviews and the customer and restaurant involved
SELECT c.name AS customer, r.name AS restaurant, rv.rating, rv.comment
FROM reviews rv
JOIN orders o ON rv.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN restaurants r ON o.restaurant_id = r.restaurant_id
WHERE rv.rating IN (1, 2)
ORDER BY rv.rating, r.name, c.name;

-- Average review rating per restaurant, including restaurants with no reviews
SELECT r.name, ROUND(AVG(rv.rating), 1) AS average_rating
FROM restaurants r
LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
LEFT JOIN reviews rv ON o.order_id = rv.order_id
GROUP BY r.restaurant_id, r.name
ORDER BY average_rating IS NULL, average_rating DESC, r.name;


-- ----------------------------------------------------------------------
-- MARKETING
-- ----------------------------------------------------------------------

-- Customers without an Eat Points account
SELECT c.name, c.email
FROM customers c
LEFT JOIN loyalty_accounts la ON c.customer_id = la.customer_id
WHERE la.account_id IS NULL
ORDER BY c.name;

-- Reward usage, including rewards nobody has used
SELECT rw.name, COUNT(rt.reward_id) AS uses
FROM rewards rw
LEFT JOIN reward_transactions rt ON rw.reward_id = rt.reward_id
GROUP BY rw.reward_id, rw.name
ORDER BY uses DESC, rw.name;

-- Five customers who referred the most people
SELECT referrer.name, COUNT(referred.customer_id) AS referrals
FROM customers referrer
JOIN customers referred ON referred.referred_by = referrer.customer_id
GROUP BY referrer.customer_id, referrer.name
ORDER BY referrals DESC, referrer.name
LIMIT 5;

-- Orders by cuisine (the chart uses these rows)
SELECT r.cuisine, COUNT(o.order_id) AS order_count
FROM restaurants r
LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
GROUP BY r.cuisine
ORDER BY order_count DESC, r.cuisine;

