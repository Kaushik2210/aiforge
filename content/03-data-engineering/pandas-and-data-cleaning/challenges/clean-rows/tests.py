import copy
import importlib.util
import os
import sys

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
drop_duplicates, fill_missing = mod.drop_duplicates, mod.fill_missing

ROWS = [
    {"name": "Asha", "city": "Pune"},
    {"name": "Ben", "city": "Oslo"},
    {"name": "Asha", "city": "Pune"},
    {"name": "Asha", "city": "Lima"},
]


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    return False


def ages(rows):
    return [r["age"] for r in rows]


def table(*values):
    return [{"age": v} for v in values]


def test_drop_keeps_first():
    assert drop_duplicates(ROWS) == [ROWS[0], ROWS[1], ROWS[3]]


def test_drop_keep_last_and_false():
    assert drop_duplicates(ROWS, keep="last") == [ROWS[1], ROWS[2], ROWS[3]]
    assert drop_duplicates(ROWS, keep=False) == [ROWS[1], ROWS[3]]


def test_drop_subset():
    assert drop_duplicates(ROWS, subset=["name"]) == [ROWS[0], ROWS[1]]


def test_drop_errors():
    assert raises(KeyError, lambda: drop_duplicates(ROWS, subset=["age"]))
    assert raises(ValueError, lambda: drop_duplicates(ROWS, keep="all"))


def test_fill_mean_and_median():
    rows = table(10, None, 20, 60)
    assert ages(fill_missing(rows, "age")) == [10, 30, 20, 60]
    assert ages(fill_missing(rows, "age", "median")) == [10, 20, 20, 60]


def test_fill_mode_takes_smallest_tie():
    assert ages(fill_missing(table(5, 5, 2, 2, None), "age", "mode")) == [5, 5, 2, 2, 2]


def test_fill_constant_and_zero():
    assert ages(fill_missing(table(None, 3), "age", "constant", 0)) == [0, 3]


def test_fill_all_missing_stays_missing():
    assert ages(fill_missing(table(None, None), "age")) == [None, None]


def test_fill_errors():
    assert raises(ValueError, lambda: fill_missing(table(1), "age", "average"))
    assert raises(KeyError, lambda: fill_missing(table(1), "height"))


def test_inputs_not_modified():
    rows = table(1, None, 1)
    before = copy.deepcopy(rows)
    fill_missing(rows, "age")
    drop_duplicates(rows)
    assert rows == before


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
