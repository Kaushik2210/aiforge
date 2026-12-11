import importlib.util
import os
import sqlite3
import sys

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

SCHEMA = """
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount INTEGER,
                     status TEXT NOT NULL, ordered_on TEXT NOT NULL);
"""

CUSTOMERS = [(1, "Asha", "Pune"), (2, "Ben", "Oslo"), (3, "Cy", "Lima"), (4, "Dia", "Pune"), (5, "Eli", "Oslo")]
ORDERS = [
    (1, 1, 50, "paid", "2026-01-05"), (2, 1, 70, "paid", "2026-01-20"),
    (3, 1, 70, "paid", "2026-01-20"), (4, 1, 20, "paid", "2026-02-01"),
    (5, 1, 500, "cancelled", "2026-02-02"), (6, 2, 30, "paid", "2026-01-10"),
    (7, 2, None, "paid", "2026-01-09"), (8, 2, 30, "refunded", "2026-03-01"),
    (9, 3, 10, "paid", "2026-03-05"), (10, 3, 10, "paid", "2026-03-05"),
    (11, None, 99, "paid", "2026-03-06"), (12, 3, 15, "paid", "2026-04-01"),
    (13, 2, 5, "paid", "2026-03-01"), (14, 3, 40, "paid", "2026-06-10"),
    (15, 4, 25, "paid", "2026-02-20"), (16, 4, 45, "paid", "2026-01-02"),
]


def make_db(customers=CUSTOMERS, orders=ORDERS):
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO customers VALUES (?, ?, ?)", customers)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)
    conn.execute("PRAGMA query_only = ON")  # a query may read, never write
    return conn


def rows_of(conn, name):
    sql = getattr(mod, name)
    assert isinstance(sql, str), f"{name} must be a string of SQL"
    assert sql.strip().lower().startswith(("select", "with")), f"{name} must start with SELECT or WITH"
    try:
        return [tuple(r) for r in conn.execute(sql).fetchall()]
    except sqlite3.Error as e:
        raise AssertionError(f"{name}: SQLite says {e}") from None


def as_set(rows):
    return sorted(rows, key=lambda r: [(v is None, 0 if v is None else v) for v in r])


def test_latest_order_breaks_date_ties_by_id():
    got = as_set(rows_of(make_db(), "LATEST_ORDER"))
    assert got == [("Asha", 4), ("Ben", 13), ("Cy", 14), ("Dia", 15)], got


def test_spend_rank_uses_standard_rank_and_skips_nulls():
    got = as_set(rows_of(make_db(), "SPEND_RANK"))
    want = [
        ("Asha", 2, 70, 1), ("Asha", 3, 70, 1), ("Ben", 6, 30, 1), ("Ben", 13, 5, 2),
        ("Cy", 12, 15, 2), ("Cy", 14, 40, 1), ("Dia", 15, 25, 2), ("Dia", 16, 45, 1),
    ]
    assert got == want, got


def test_running_total_by_date_per_customer():
    got = rows_of(make_db(), "RUNNING_TOTAL")
    want = [
        ("Asha", 1, 50), ("Asha", 2, 190), ("Asha", 3, 190), ("Asha", 4, 210),
        ("Ben", 6, 30), ("Ben", 7, 0), ("Ben", 13, 35),
        ("Cy", 9, 20), ("Cy", 10, 20), ("Cy", 12, 35), ("Cy", 14, 75),
        ("Dia", 15, 70), ("Dia", 16, 45),
    ]
    assert got == want, got


def test_month_change_uses_the_previous_listed_month():
    got = rows_of(make_db(), "MONTH_CHANGE")
    want = [("2026-01", 265, None), ("2026-02", 45, -220), ("2026-03", 124, 79),
            ("2026-04", 15, -109), ("2026-06", 40, 25)]
    assert got == want, got


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except Exception as e:  # noqa: BLE001
                failures += 1
                print(f"FAIL {name}: {e!r}")
    sys.exit(1 if failures else 0)
