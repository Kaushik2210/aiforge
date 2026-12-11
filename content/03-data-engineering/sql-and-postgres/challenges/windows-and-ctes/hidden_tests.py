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
NAMES = ["Asha", "Ben", "Cy", "Dia", "Eli", "Fay", "Gus"]
STATUSES = ["paid", "paid", "paid", "refunded", "cancelled"]
AMOUNTS = [None, 0, 5, 10, 10, 10, 20, 20, 30]
DATES = ["2026-01-05", "2026-01-05", "2026-01-20", "2026-03-02", "2026-03-02", "2026-05-09", "2025-12-31"]


def make_db(customers, orders):
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO customers VALUES (?, ?, ?)", customers)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)
    conn.execute("PRAGMA query_only = ON")
    return conn


def random_tables(rng):
    customers = [(i + 1, NAMES[i], None) for i in range(rng.randint(0, len(NAMES)))]
    ids = [c[0] for c in customers] + [None, 99]
    orders = [
        (i + 1, rng.choice(ids), rng.choice(AMOUNTS), rng.choice(STATUSES), rng.choice(DATES))
        for i in range(rng.randint(0, 18))
    ]
    return customers, orders


def rows_of(conn, name):
    sql = getattr(mod, name)
    assert sql.strip().lower().startswith(("select", "with")), name
    return [tuple(r) for r in conn.execute(sql).fetchall()]


def as_set(rows):
    return sorted(rows, key=lambda r: [(v is None, 0 if v is None else v) for v in r])


# ---- plain Python references, written without SQL ------------------------------------------
def ref_latest(customers, orders):
    names = {c[0]: c[1] for c in customers}
    best = {}
    for oid, cid, _a, status, date in orders:
        if status == "cancelled" or cid not in names:
            continue
        if cid not in best or (date, oid) > best[cid][0]:
            best[cid] = ((date, oid), oid)
    return [(names[cid], v[1]) for cid, v in best.items()]


def ref_rank(customers, orders):
    names = {c[0]: c[1] for c in customers}
    mine = [o for o in orders if o[3] == "paid" and o[2] is not None and o[1] in names]
    out = []
    for oid, cid, amount, _s, _d in mine:
        rank = 1 + sum(1 for o in mine if o[1] == cid and o[2] > amount)
        if rank <= 2:
            out.append((names[cid], oid, amount, rank))
    return out


def ref_running(customers, orders):
    names = {c[0]: c[1] for c in customers}
    mine = [o for o in orders if o[3] == "paid" and o[1] in names]
    out = []
    for oid, cid, _a, _s, date in mine:
        total = sum(o[2] or 0 for o in mine if o[1] == cid and o[4] <= date)
        out.append((names[cid], oid, total))
    return sorted(out, key=lambda r: (r[0], r[1]))


def ref_month(customers, orders):
    months = {}
    for _oid, _cid, amount, status, date in orders:
        if status == "paid":
            months[date[:7]] = months.get(date[:7], 0) + (amount or 0)
    out, previous = [], None
    for month in sorted(months):
        out.append((month, months[month], None if previous is None else months[month] - previous))
        previous = months[month]
    return out


def check_all(customers, orders):
    conn = make_db(customers, orders)
    for name, ref in (("LATEST_ORDER", ref_latest), ("SPEND_RANK", ref_rank)):
        got, want = as_set(rows_of(conn, name)), as_set(ref(customers, orders))
        assert got == want, (name, customers, orders, got, want)
    for name, ref in (("RUNNING_TOTAL", ref_running), ("MONTH_CHANGE", ref_month)):
        got, want = rows_of(conn, name), ref(customers, orders)
        assert got == want, (name, customers, orders, got, want)


def test_random_databases():
    rng = random.Random(20261210)
    for _ in range(300):
        check_all(*random_tables(rng))


def test_empty_tables():
    check_all([], [])
    check_all([(1, "Asha", None)], [])
    check_all([], [(1, None, 5, "paid", "2026-01-05")])


def test_id_order_and_date_order_disagree():
    customers = [(1, "Asha", None)]
    orders = [(1, 1, 5, "paid", "2026-03-01"), (2, 1, 7, "paid", "2026-01-01")]
    assert rows_of(make_db(customers, orders), "LATEST_ORDER") == [("Asha", 1)]
    assert rows_of(make_db(customers, orders), "RUNNING_TOTAL") == [("Asha", 1, 12), ("Asha", 2, 7)]


def test_first_row_of_a_customer_with_null_amount():
    customers = [(1, "Asha", None), (2, "Ben", None)]
    orders = [(1, 1, None, "paid", "2026-01-01"), (2, 1, 5, "paid", "2026-01-02"), (3, 2, 4, "paid", "2026-01-03")]
    got = rows_of(make_db(customers, orders), "RUNNING_TOTAL")
    assert got == [("Asha", 1, 0), ("Asha", 2, 5), ("Ben", 3, 4)], got


def test_months_only_with_nulls_still_appear():
    orders = [(1, None, None, "paid", "2026-01-01"), (2, None, 8, "paid", "2026-02-01"), (3, None, 9, "refunded", "2026-03-01")]
    got = rows_of(make_db([], orders), "MONTH_CHANGE")
    assert got == [("2026-01", 0, None), ("2026-02", 8, 8)], got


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
