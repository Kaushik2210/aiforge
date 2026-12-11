import importlib.util
import os
import random
import sqlite3
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

SCHEMA = """
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount INTEGER,
                     status TEXT NOT NULL, ordered_on TEXT NOT NULL);
"""
NAMES = ["Asha", "Ben", "Cy", "Dia", "Eli", "Fay", "Gus", "Hal", "Ivy", "Jo"]
CITIES = ["Pune", "Oslo", "Lima", "pune", None, None]
STATUSES = ["paid", "paid", "paid", "refunded", "cancelled"]
AMOUNTS = [None, 0, 5, 10, 10, 20, 30, 45]
DATES = ["2026-01-05", "2026-01-05", "2026-01-20", "2026-03-02", "2026-03-02", "2026-05-09"]


def make_db(customers, orders):
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO customers VALUES (?, ?, ?)", customers)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)
    conn.execute("PRAGMA query_only = ON")
    return conn


def random_tables(rng):
    n_c = rng.randint(0, len(NAMES))
    customers = [(i + 1, NAMES[i], rng.choice(CITIES)) for i in range(n_c)]
    ids = [c[0] for c in customers] + [None, 99]
    orders = [
        (i + 1, rng.choice(ids), rng.choice(AMOUNTS), rng.choice(STATUSES), rng.choice(DATES))
        for i in range(rng.randint(0, 16))
    ]
    return customers, orders


def rows_of(conn, name):
    sql = getattr(mod, name)
    assert sql.strip().lower().startswith(("select", "with")), name
    return [tuple(r) for r in conn.execute(sql).fetchall()]


def as_set(rows):
    return sorted(rows, key=lambda r: [(v is None, 0 if v is None else v) for v in r])


# ---- plain Python references, written without SQL ------------------------------------------
def ref_not_in_pune(customers, orders):
    return [(c[1],) for c in customers if c[2] is None or c[2] != "Pune"]


def ref_never_ordered(customers, orders):
    seen = {o[1] for o in orders if o[1] is not None}
    return [(c[1],) for c in customers if c[0] not in seen]


def ref_city_revenue(customers, orders):
    by_id = {c[0]: c for c in customers}
    groups = {}
    for _id, cid, amount, status, _date in orders:
        if status != "paid" or cid not in by_id:
            continue
        label = by_id[cid][2] if by_id[cid][2] is not None else "unknown"
        count, total = groups.get(label, (0, 0))
        groups[label] = (count + 1, total + (amount or 0))
    return [(k, n, t) for k, (n, t) in groups.items() if n >= 2]


def ref_ranked(customers, orders):
    totals = {c[0]: 0 for c in customers}
    for _id, cid, amount, status, _date in orders:
        if status == "paid" and cid in totals:
            totals[cid] += amount or 0
    rows = [(c[1], totals[c[0]]) for c in customers]
    return sorted(rows, key=lambda r: (-r[1], r[0]))


def check_all(customers, orders):
    conn = make_db(customers, orders)
    for name, ref in (("NOT_IN_PUNE", ref_not_in_pune), ("NEVER_ORDERED", ref_never_ordered),
                      ("CITY_REVENUE", ref_city_revenue)):
        got, want = as_set(rows_of(conn, name)), as_set(ref(customers, orders))
        assert got == want, (name, customers, orders, got, want)
    got = rows_of(conn, "RANKED_BY_SPEND")
    want = ref_ranked(customers, orders)
    assert got == want, ("RANKED_BY_SPEND", customers, orders, got, want)


def test_random_databases():
    rng = random.Random(20261209)
    for _ in range(300):
        check_all(*random_tables(rng))


def test_empty_tables():
    check_all([], [])
    check_all([(1, "Asha", None)], [])
    check_all([], [(1, None, 5, "paid", "2026-01-05")])


def test_every_customer_has_unknown_city_and_null_amounts():
    customers = [(1, "Asha", None), (2, "Ben", None)]
    orders = [(1, 1, None, "paid", "2026-01-05"), (2, 2, None, "paid", "2026-01-06")]
    check_all(customers, orders)
    assert as_set(rows_of(make_db(customers, orders), "CITY_REVENUE")) == [("unknown", 2, 0)]


def test_city_labels_are_case_sensitive_and_not_trimmed():
    customers = [(1, "Asha", "pune"), (2, "Ben", "Pune "), (3, "Cy", "Pune")]
    orders = [(1, 1, 1, "paid", "2026-01-05"), (2, 2, 1, "paid", "2026-01-05")]
    check_all(customers, orders)
    assert as_set(rows_of(make_db(customers, orders), "NOT_IN_PUNE")) == [("Asha",), ("Ben",)]


def test_name_ties_break_alphabetically_not_by_id():
    customers = [(1, "Zed", None), (2, "Amy", None), (3, "Mo", None)]
    orders = [(1, 1, 10, "paid", "2026-01-05"), (2, 2, 10, "paid", "2026-01-06"), (3, 3, 10, "paid", "2026-01-07")]
    assert rows_of(make_db(customers, orders), "RANKED_BY_SPEND") == [("Amy", 10), ("Mo", 10), ("Zed", 10)]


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
