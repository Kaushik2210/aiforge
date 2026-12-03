import copy
import importlib.util
import os
import sys

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
group_aggregate, left_join = mod.group_aggregate, mod.left_join

SALES = [
    {"city": "Pune", "sales": 10},
    {"city": "Oslo", "sales": 5},
    {"city": "Pune", "sales": None},
    {"city": None, "sales": 99},
    {"city": "Pune", "sales": 2},
]

ORDERS = [{"cid": 2, "item": "pen"}, {"cid": 1, "item": "ink"}, {"cid": 3, "item": "pad"}]
PEOPLE = [{"cid": 1, "name": "Asha"}, {"cid": 2, "name": "Ben"}]


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    return False


def run(agg):
    return group_aggregate(SALES, "city", "sales", agg)


def test_sum_sorted_without_none_key():
    assert run("sum") == [{"city": "Oslo", "sum": 5}, {"city": "Pune", "sum": 12}]


def test_count_skips_missing():
    assert run("count") == [{"city": "Oslo", "count": 1}, {"city": "Pune", "count": 2}]


def test_mean_min_max():
    assert run("mean")[1] == {"city": "Pune", "mean": 6}
    assert run("min")[1] == {"city": "Pune", "min": 2}
    assert run("max")[1] == {"city": "Pune", "max": 10}


def test_group_errors():
    assert raises(ValueError, lambda: run("median"))
    assert raises(KeyError, lambda: group_aggregate(SALES, "town", "sales", "sum"))


def test_join_keeps_left_order_and_unmatched():
    assert left_join(ORDERS, PEOPLE, "cid") == [
        {"cid": 2, "item": "pen", "name": "Ben"},
        {"cid": 1, "item": "ink", "name": "Asha"},
        {"cid": 3, "item": "pad", "name": None},
    ]


def test_join_one_row_per_match():
    tags = [{"cid": 1, "tag": "a"}, {"cid": 1, "tag": "b"}]
    got = left_join([{"cid": 1}], tags, "cid")
    assert got == [{"cid": 1, "tag": "a"}, {"cid": 1, "tag": "b"}]


def test_join_suffixes():
    got = left_join([{"id": 1, "v": "L"}], [{"id": 1, "v": "R"}], "id")
    assert got == [{"id": 1, "v_x": "L", "v_y": "R"}]


def test_join_missing_key():
    assert raises(KeyError, lambda: left_join(ORDERS, [{"name": "x"}], "cid"))


def test_inputs_not_modified():
    left, right = copy.deepcopy(ORDERS), copy.deepcopy(PEOPLE)
    left_join(left, right, "cid")
    assert left == ORDERS and right == PEOPLE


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
