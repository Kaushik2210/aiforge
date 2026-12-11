"""Four SQL queries that fall into the NULL traps.

Your file defines four strings of SQL. The tests build a small in-memory SQLite
database, run each string with sqlite3 and compare the rows it returns. Each
string must be ONE read-only SELECT (it may start with WITH). Column names do not
matter, but the columns must come in the order listed.

The tables (a column marked "may be NULL" really can be):

    customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT)
        city may be NULL (unknown). Names are unique.
    orders(id INTEGER PRIMARY KEY, customer_id INTEGER, amount INTEGER,
           status TEXT NOT NULL, ordered_on TEXT NOT NULL)
        customer_id may be NULL, and may also point at a customer id that does
        not exist (nothing enforces it). amount may be NULL. status is 'paid',
        'refunded' or 'cancelled'. ordered_on looks like '2026-02-14'.

NOT_IN_PUNE
- One column: name. Every customer whose city is not exactly 'Pune' (an ordinary text comparison). A customer whose
  city is unknown (NULL) counts as "not in Pune" and must be included.
- Row order does not matter.

NEVER_ORDERED
- One column: name. Customers who have no row at all in orders (any status).
  Some orders have a NULL customer_id, and that must not hide anyone.
- Row order does not matter.

CITY_REVENUE
- Three columns: city, orders_counted, revenue.
- Use only orders with status 'paid' that belong to an existing customer (join
  orders to customers; orders with a NULL or unknown customer are left out).
- One row per city. A customer whose city is NULL goes into the group 'unknown'.
- orders_counted is the number of paid orders in the group (an order with a NULL
  amount still counts). revenue is the sum of the amounts, where NULL amounts
  add nothing, so it is 0 and never NULL.
- Keep only the groups that have at least 2 paid orders.
- Row order does not matter.

RANKED_BY_SPEND
- Two columns: name, total.
- Every customer appears exactly once, including customers with no paid orders.
  total is the sum of the amounts of that customer's paid orders (NULL amounts
  add nothing), and it is 0 when there is nothing to add.
- Sort by total, largest first. Customers with the same total are sorted by name,
  A to Z. This order IS checked.
"""

NOT_IN_PUNE = "SELECT 'TODO'"  # TODO: keep customers whose city is not Pune, NULL included

NEVER_ORDERED = "SELECT 'TODO'"  # TODO: customers with no order rows, even if some customer_id is NULL

CITY_REVENUE = "SELECT 'TODO'"  # TODO: join, filter paid, group by the city label, HAVING

RANKED_BY_SPEND = "SELECT 'TODO'"  # TODO: LEFT JOIN, put the status test in ON, then ORDER BY
