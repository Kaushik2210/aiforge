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

CUSTOMERS = [
    (1, "Asha", "Pune"), (2, "Ben", "Oslo"), (3, "Cy", None), (4, "Dia", "Pune"),
    (5, "Eli", "Oslo"), (6, "Fay", None), (7, "Gus", "Lima"), (8, "Hal", "Kyiv"),
    (9, "Ivy", "Rome"),
]
ORDERS = [
    (1, 1, 50, "paid", "2026-01-05"), (2, 1, 70, "paid", "2026-01-20"),
    (3, 2, 30, "paid", "2026-01-21"), (4, 2, None, "paid", "2026-02-02"),
    (5, 3, 40, "paid", "2026-02-03"), (6, 3, None, "paid", "2026-02-04"),
    (7, 4, 90, "refunded", "2026-02-10"), (8, None, 25, "paid", "2026-02-11"),
    (9, 5, 60, "cancelled", "2026-02-12"), (10, 1, 70, "paid", "2026-02-14"),
    (11, 99, 10, "paid", "2026-02-15"), (12, 8, None, "paid", "2026-02-16"),
    (13, 8, None, "paid", "2026-02-17"), (14, 9, 15, "paid", "2026-02-18"),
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


def test_not_in_pune_keeps_unknown_city():
    got = as_set(rows_of(make_db(), "NOT_IN_PUNE"))
    want = [("Ben",), ("Cy",), ("Eli",), ("Fay",), ("Gus",), ("Hal",), ("Ivy",)]
    assert got == want, got


def test_never_ordered_with_null_customer_ids_around():
    got = as_set(rows_of(make_db(), "NEVER_ORDERED"))
    assert got == [("Fay",), ("Gus",)], got


def test_city_revenue():
    got = as_set(rows_of(make_db(), "CITY_REVENUE"))
    want = [("Kyiv", 2, 0), ("Oslo", 2, 30), ("Pune", 3, 190), ("unknown", 2, 40)]
    assert got == want, got


def test_ranked_by_spend_keeps_everyone_and_order():
    got = rows_of(make_db(), "RANKED_BY_SPEND")
    want = [("Asha", 190), ("Cy", 40), ("Ben", 30), ("Ivy", 15), ("Dia", 0),
            ("Eli", 0), ("Fay", 0), ("Gus", 0), ("Hal", 0)]
    assert got == want, got


def test_queries_do_not_change_the_database():
    conn = make_db()
    for name in ("NOT_IN_PUNE", "NEVER_ORDERED", "CITY_REVENUE", "RANKED_BY_SPEND"):
        rows_of(conn, name)
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone() == (len(ORDERS),)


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
