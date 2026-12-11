"""Four SQL queries that use CTEs and window functions. See starter.py for the contract."""

LATEST_ORDER = """SELECT c.name, o.id FROM orders o JOIN customers c ON c.id=o.customer_id WHERE o.status='paid' AND NOT EXISTS (SELECT 1 FROM orders p WHERE p.customer_id=o.customer_id AND p.status='paid' AND (p.ordered_on>o.ordered_on OR (p.ordered_on=o.ordered_on AND p.id>o.id)))"""

SPEND_RANK = """
WITH ranked AS (
    SELECT customer_id, id AS order_id, amount,
           RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS rnk
    FROM orders
    WHERE status = 'paid' AND amount IS NOT NULL
)
SELECT c.name, r.order_id, r.amount, r.rnk
FROM ranked r
JOIN customers c ON c.id = r.customer_id
WHERE r.rnk <= 2
"""

RUNNING_TOTAL = """
SELECT c.name, o.id,
       SUM(COALESCE(o.amount, 0)) OVER (
           PARTITION BY o.customer_id ORDER BY o.ordered_on
       ) AS running_total
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.status = 'paid'
ORDER BY c.name, o.id
"""

MONTH_CHANGE = """
WITH monthly AS (
    SELECT substr(ordered_on, 1, 7) AS month,
           SUM(COALESCE(amount, 0)) AS revenue
    FROM orders
    WHERE status = 'paid'
    GROUP BY substr(ordered_on, 1, 7)
)
SELECT month, revenue, revenue - LAG(revenue) OVER (ORDER BY month) AS change
FROM monthly
ORDER BY month
"""
