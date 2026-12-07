-- Run from this directory with: sqlite3 copy_for_breaking.db
-- Then run the exercise with: .read break.sql
-- Run each section in order. The INSERT error is intentional.
-- Reset the disposable database from the terminal with:
--   cp driver_rota.db copy_for_breaking.db

PRAGMA foreign_keys = ON;
.headers on
.mode column

-- Start by inspecting the table. Its key is (driver_id, shift_date).
SELECT * FROM driver_rota ORDER BY driver_id, shift_date;


-- Update anomaly: change Dan's number on just one of his rows.
UPDATE driver_rota
SET mgr_phone = '0113 496 0999'
WHERE driver_id = 3 AND shift_date = '2026-12-01';

-- Which phone number is Dan's?
SELECT DISTINCT mgr_phone
FROM driver_rota
WHERE zone_manager = 'Dan Okafor';


-- Insert anomaly: this fails because a shift_date is required.
INSERT INTO driver_rota (driver_id, driver_name)
VALUES (9, 'Leo Grant');


-- Delete anomaly: removing Amira's only shift also removes her other facts.
DELETE FROM driver_rota
WHERE driver_id = 7;

SELECT driver_phone, vehicle_reg
FROM driver_rota
WHERE driver_name = 'Amira Haddad';


-- First normal form: searching this list with LIKE is fragile.
SELECT DISTINCT driver_name
FROM driver_rota
WHERE zones_covered LIKE '%Hyde Park%';
