import copy
import importlib.util
import itertools
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
group_aggregate, left_join = mod.group_aggregate, mod.left_join

AGGS = ("sum", "count", "mean", "min", "max")


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def reference_group(rows, agg):
    out = []
    for k in sorted({r["k"] for r in rows if r["k"] is not None}):
        values = [r["v"] for r in rows if r["k"] == k and r["v"] is not None]
        if agg == "sum":
            result = sum(values)
        elif agg == "count":
            result = len(values)
        elif not values:
            result = None
        elif agg == "mean":
            result = sum(values) / len(values)
        else:
            result = sorted(values)[0 if agg == "min" else -1]
        out.append({"k": k, agg: result})
    return out


def test_every_small_table():
    cells = [(k, v) for k in (None, "b", "a") for v in (None, -3, 0, 4)]
    for combo in itertools.product(cells, repeat=3):
        rows = [{"k": k, "v": v} for k, v in combo]
        for agg in AGGS:
            got = group_aggregate(rows, "k", "v", agg)
            assert got == reference_group(rows, agg), (rows, agg, got)


def test_falsy_keys_are_real_groups():
    rows = [{"k": 0, "v": 1}, {"k": 2, "v": 1}, {"k": 0, "v": 1}]
    assert group_aggregate(rows, "k", "v", "sum") == [{"k": 0, "sum": 2}, {"k": 2, "sum": 1}]
    assert group_aggregate([{"k": "", "v": 1}], "k", "v", "count") == [{"k": "", "count": 1}]


def test_numeric_keys_sort_as_numbers():
    rows = [{"k": k, "v": 1} for k in (10, 9, 100)]
    assert [r["k"] for r in group_aggregate(rows, "k", "v", "sum")] == [9, 10, 100]


def test_group_errors():
    assert group_aggregate([], "k", "v", "sum") == []
    assert raises(ValueError, lambda: group_aggregate([], "k", "v", "avg"))
    assert raises(ValueError, lambda: group_aggregate([{"sum": 1, "v": 1}], "sum", "v", "sum"))
    assert raises(KeyError, lambda: group_aggregate([{"k": 1}], "k", "v", "count"))
    assert raises(KeyError, lambda: group_aggregate([{"k": 1, "v": 1}, {"k": None}], "k", "v", "sum"))
    assert raises(KeyError, lambda: group_aggregate([{"k": 1, "v": 1}, {"v": 1}], "k", "v", "sum"))


def test_group_does_not_modify():
    rows = [{"k": "b", "v": None}, {"k": "a", "v": 2}]
    before = copy.deepcopy(rows)
    group_aggregate(rows, "k", "v", "max")
    assert rows == before


def reference_join(left, right):
    out = []
    for a in left:
        if not right:
            out.append(dict(a))
            continue
        matches = [b for b in right if b["k"] == a["k"]]
        for b in matches or [None]:
            out.append({"k": a["k"], "n_x": a["n"], "l": a["l"],
                        "n_y": None if b is None else b["n"],
                        "r": None if b is None else b["r"]})
    return out


def test_every_small_pair_of_tables():
    keys = (None, 0, 1)
    sides = [list(c) for size in range(4) for c in itertools.product(keys, repeat=size)]
    for lk in sides:
        left = [{"k": k, "n": i, "l": "L"} for i, k in enumerate(lk)]
        for rk in sides:
            right = [{"k": k, "n": 10 + i, "r": "R"} for i, k in enumerate(rk)]
            got = left_join(left, right, "k")
            assert got == reference_join(left, right), (lk, rk, got)


def test_many_to_many():
    left = [{"k": 1, "a": i} for i in range(3)]
    right = [{"k": 1, "b": i} for i in range(4)]
    got = left_join(left, right, "k")
    assert [(r["a"], r["b"]) for r in got] == [(a, b) for a in range(3) for b in range(4)]


def test_right_column_order_in_rows_does_not_matter():
    right = [{"k": 1, "a": 2, "b": 3}, {"b": 5, "a": 4, "k": 2}]
    assert left_join([{"k": 2}], right, "k") == [{"k": 2, "a": 4, "b": 5}]


def test_keys_match_by_equality_not_by_text():
    rows = [{"k": 1, "v": 2}, {"k": 1.0, "v": 3}]
    assert group_aggregate(rows, "k", "v", "sum") == [{"k": 1, "sum": 5}]
    assert left_join([{"k": 1}], [{"k": 1.0, "b": 7}], "k") == [{"k": 1, "b": 7}]
    assert left_join([{"k": 1}], [{"k": "1", "b": 7}], "k") == [{"k": 1, "b": None}]


def test_identical_right_rows_both_match():
    got = left_join([{"k": 1}], [{"k": 1, "b": 2}, {"k": 1, "b": 2}], "k")
    assert got == [{"k": 1, "b": 2}, {"k": 1, "b": 2}]


def test_empty_right_returns_new_copies():
    left = [{"k": 1, "a": 2}]
    got = left_join(left, [], "k")
    assert got == left and got is not left and got[0] is not left[0]
    assert left_join([], [{"k": 1}], "k") == []


def test_results_are_independent():
    left, right = [{"k": 1}], [{"k": 1, "a": 2}]
    got = left_join(left, right, "k")
    assert got[0] is not left[0] and got[0] is not right[0]
    assert left == [{"k": 1}] and right == [{"k": 1, "a": 2}]


def test_join_key_errors():
    good, bad = [{"k": 1}], [{"k": 1}, {"z": 1}]
    assert raises(KeyError, lambda: left_join(bad, good, "k"))
    assert raises(KeyError, lambda: left_join(good, bad, "k"))
    assert raises(KeyError, lambda: left_join(bad, [], "k"))
    assert raises(KeyError, lambda: left_join([], bad, "k"))


def test_suffix_clash():
    assert raises(ValueError, lambda: left_join([{"k": 1, "v": 1, "v_x": 2}], [{"k": 1, "v": 3}], "k"))
    assert raises(ValueError, lambda: left_join([{"k": 1, "v": 1}], [{"k": 1, "v": 3, "v_y": 4}], "k"))


def test_suffixes_apply_even_without_a_match():
    got = left_join([{"k": 1, "v": "L"}], [{"k": 2, "v": "R"}], "k")
    assert got == [{"k": 1, "v_x": "L", "v_y": None}]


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
