"""Four SQL queries that fall into the NULL traps. See starter.py for the contract."""

NOT_IN_PUNE = """
SELECT name
FROM customers
WHERE city IS NULL OR city <> 'Pune'
"""

NEVER_ORDERED = """
SELECT c.name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)
"""

CITY_REVENUE = """
SELECT COALESCE(c.city, 'unknown') AS city,
       COUNT(*) AS orders_counted,
       COALESCE(SUM(o.amount), 0) AS revenue
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.status = 'paid' AND c.city IS NOT NULL
GROUP BY COALESCE(c.city, 'unknown')
HAVING COUNT(*) >= 2
"""

RANKED_BY_SPEND = """
SELECT c.name, COALESCE(SUM(o.amount), 0) AS total
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
GROUP BY c.id, c.name
ORDER BY total DESC, c.name ASC
"""
