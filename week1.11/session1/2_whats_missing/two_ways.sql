-- Run from this directory with: sqlite3 leeds_eats.db
-- Then run this file with: .read two_ways.sql
-- These use NOT EXISTS as an alternative to the LEFT JOIN answers in missing.sql.

.headers on
.mode column

-- Email 1, alternative: menu items with no matching order item
SELECT m.restaurant_id, m.name
FROM menu_items m
WHERE NOT EXISTS (
  SELECT 1
  FROM order_items oi
  WHERE oi.item_id = m.item_id
);

-- Email 3, alternative: customers with no loyalty account
SELECT c.name, c.email
FROM customers c
WHERE NOT EXISTS (
  SELECT 1
  FROM loyalty_accounts la
  WHERE la.customer_id = c.customer_id
);
