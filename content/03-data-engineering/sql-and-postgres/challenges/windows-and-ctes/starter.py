"""Four SQL queries that use CTEs and window functions.

Your file defines four strings of SQL. The tests build a small in-memory SQLite
database, run each string with sqlite3 and compare the rows it returns. Each
string must be ONE read-only SELECT (it may start with WITH). Column names do not
matter, but the columns must come in the order listed. Window functions need
SQLite 3.25 or newer, which the browser runner and CI both have.

The tables (a column marked "may be NULL" really can be):

    customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT)
        Names are unique.
    orders(id INTEGER PRIMARY KEY, customer_id INTEGER, amount INTEGER,
           status TEXT NOT NULL, ordered_on TEXT NOT NULL)
        customer_id may be NULL, and may also point at a customer id that does
        not exist. amount may be NULL. status is 'paid', 'refunded' or
        'cancelled'. ordered_on is text like '2026-02-14', which sorts correctly.

LATEST_ORDER
- Two columns: name, order_id.
- For each customer, their most recent order that is not cancelled. The most
  recent one has the latest ordered_on; if two orders share that date, take the
  one with the larger id. Exactly one row per customer that has such an order.
  Orders whose customer does not exist are left out.
- Row order does not matter.

SPEND_RANK
- Four columns: name, order_id, amount, rnk.
- Look only at paid orders whose amount is not NULL, and only at orders of
  existing customers. Within each customer, rank the orders by amount, largest
  first, with the standard RANK: equal amounts share a rank and the next rank
  skips numbers (70, 70, 50 ranks as 1, 1, 3).
- Return the orders whose rnk is 1 or 2.
- Row order does not matter.

RUNNING_TOTAL
- Three columns: name, order_id, running_total.
- One row per paid order of an existing customer. running_total is the sum of
  that customer's paid amounts on or before that order's date (ordered_on), so
  two orders of one customer on the same date show the same total. A NULL amount
  adds nothing, and the total is never NULL.
- Sort by name, then order_id. This order IS checked.

MONTH_CHANGE
- Three columns: month, revenue, change.
- Use every paid order (whatever its customer). month is the first 7 characters
  of ordered_on, such as '2026-03'. revenue is the sum of the amounts of the
  month's paid orders (NULL amounts add nothing). Only months that have at least
  one paid order get a row.
- change is this month's revenue minus the revenue of the previous row (the
  previous month that has a row, even if a calendar month is missing between
  them). The first month has change NULL.
- Sort by month, oldest first. This order IS checked.
"""

LATEST_ORDER = "SELECT 'TODO', 0"  # TODO: ROW_NUMBER() per customer, keep number 1

SPEND_RANK = "SELECT 'TODO', 0, 0, 0"  # TODO: RANK() in a CTE, then filter on it outside

RUNNING_TOTAL = "SELECT 'TODO', 0, 0"  # TODO: SUM(...) OVER (PARTITION BY ... ORDER BY ...)

MONTH_CHANGE = "SELECT 'TODO', 0, 0"  # TODO: a CTE for the monthly sums, then LAG
