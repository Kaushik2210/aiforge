import copy
import importlib.util
import itertools
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
drop_duplicates, fill_missing = mod.drop_duplicates, mod.fill_missing


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def reference_drop(rows, columns, keep):
    """A slower formulation: compare every row with every other row."""
    out = []
    for i, row in enumerate(rows):
        same = [j for j, other in enumerate(rows) if all(other[c] == row[c] for c in columns)]
        if keep == "first" and i == same[0]:
            out.append(row)
        elif keep == "last" and i == same[-1]:
            out.append(row)
        elif keep is False and len(same) == 1:
            out.append(row)
    return out


def test_every_small_table():
    cells = [(a, b) for a in (None, 0, 1) for b in ("x", "")]
    for combo in itertools.product(cells, repeat=3):
        rows = [{"a": a, "b": b} for a, b in combo]
        for subset in (None, ["a"], ["b"], ["b", "a"]):
            for keep in ("first", "last", False):
                want = reference_drop(rows, subset or ["a", "b"], keep)
                assert drop_duplicates(rows, subset, keep) == want, (rows, subset, keep)


def test_none_is_not_zero_or_empty_or_text():
    rows = [{"a": None}, {"a": 0}, {"a": ""}, {"a": "None"}]
    assert drop_duplicates(rows) == rows


def test_equality_not_text():
    assert drop_duplicates([{"a": 1}, {"a": 1.0}]) == [{"a": 1}]
    assert len(drop_duplicates([{"a": 1, "b": 2}, {"b": 2, "a": 1}])) == 1
    rows = [{"a": "1", "b": "23"}, {"a": "12", "b": "3"}]
    assert drop_duplicates(rows) == rows
    assert len(drop_duplicates([{"a": "Pune"}, {"a": "pune"}, {"a": "pune "}])) == 3


def test_column_matters_not_just_the_set_of_values():
    rows = [{"a": 1, "b": 2}, {"a": 2, "b": 1}, {"a": 1, "b": 1}, {"a": 2, "b": 2}]
    assert drop_duplicates(rows) == rows


def test_keep_last_order_is_original_order():
    rows = [{"a": 1, "n": 0}, {"a": 2, "n": 1}, {"a": 1, "n": 2}]
    assert [r["n"] for r in drop_duplicates(rows, ["a"], "last")] == [1, 2]


def test_column_checks():
    assert drop_duplicates([{"a": 1}, {"a": 1}], subset=("a",)) == [{"a": 1}]
    assert raises(KeyError, lambda: drop_duplicates([{"a": 1}, {"a": 1, "b": 2}]))
    assert raises(KeyError, lambda: drop_duplicates([{"a": 1, "b": 2}, {"a": 1}]))
    assert raises(KeyError, lambda: drop_duplicates([{"a": 1}, {"b": 1}], subset=["a"]))


def test_argument_errors_even_without_rows():
    assert drop_duplicates([]) == []
    assert drop_duplicates([], subset=["a"]) == []
    assert raises(ValueError, lambda: drop_duplicates([], keep="none"))
    assert raises(ValueError, lambda: drop_duplicates([{"a": 1}], keep=True))
    assert raises(ValueError, lambda: drop_duplicates([{"a": 1}], subset=[]))
    assert fill_missing([], "a") == []
    assert raises(ValueError, lambda: fill_missing([], "a", "avg"))
    assert raises(ValueError, lambda: fill_missing([{"a": 1}], "a", "ffill"))
    assert raises(ValueError, lambda: fill_missing([{"a": 1}], "a", "constant"))


def test_returns_new_dicts():
    rows = [{"a": 1}, {"a": 2}]
    for result in (drop_duplicates(rows), drop_duplicates(rows, keep="last"),
                   drop_duplicates(rows, keep=False), fill_missing(rows, "a")):
        assert result == rows and result is not rows
        assert all(x is not y for x, y in zip(result, rows))


def test_zero_counts_as_a_value():
    rows = [{"a": 0}, {"a": None}, {"a": 10}]
    assert fill_missing(rows, "a")[1]["a"] == 5
    assert fill_missing(rows, "a", "median")[1]["a"] == 5
    assert fill_missing([{"a": 0}, {"a": 0}, {"a": 7}, {"a": None}], "a", "mode")[3]["a"] == 0
    assert fill_missing([{"a": 0}, {"a": None}], "a")[0]["a"] == 0
    assert [r["a"] for r in fill_missing(rows, "a")] == [0, 5, 10]
    assert [r["a"] for r in fill_missing([{"a": ""}, {"a": "z"}, {"a": "z"}], "a", "mode")] == ["", "z", "z"]


def test_mean_with_floats_and_non_integer_result():
    assert fill_missing([{"a": 1}, {"a": 2}, {"a": None}], "a")[2]["a"] == 1.5
    got = fill_missing([{"a": 0.1}, {"a": 0.2}, {"a": None}], "a")[2]["a"]
    assert abs(got - 0.15) < 1e-12


def test_median_sorts_and_averages():
    rows = [{"a": v} for v in (9, 1, None, 5, 3)]
    assert fill_missing(rows, "a", "median")[2]["a"] == 4
    rows = [{"a": v} for v in (9, 1, 2, None)]
    assert fill_missing(rows, "a", "median")[3]["a"] == 2


def test_mode_counts_and_ties():
    assert fill_missing([{"a": v} for v in (1, 9, 9, None)], "a", "mode")[3]["a"] == 9
    assert fill_missing([{"a": v} for v in ("pear", "fig", None)], "a", "mode")[2]["a"] == "fig"
    assert fill_missing([{"a": v} for v in (None, None, None, 4)], "a", "mode")[0]["a"] == 4


def test_repeats_count_and_numbers_stay_numbers():
    rows = [{"a": v} for v in (10, 10, 9, 9, None)]
    assert fill_missing(rows, "a", "mode")[4]["a"] == 9
    rows = [{"a": v} for v in (1, 1, 1, 2, 5, None)]
    assert fill_missing(rows, "a", "median")[5]["a"] == 1
    assert fill_missing(rows, "a")[5]["a"] == 2
    assert fill_missing([{"a": 1}, {"a": 2}, {"a": None}], "a", "median")[2]["a"] == 1.5


def test_all_missing_every_strategy():
    rows = [{"a": None}, {"a": None}]
    for strategy in ("mean", "median", "mode"):
        assert fill_missing(rows, "a", strategy) == rows
    assert fill_missing(rows, "a", "constant", "?") == [{"a": "?"}, {"a": "?"}]


def test_value_is_ignored_by_other_strategies_and_false_is_a_value():
    assert fill_missing([{"a": 2}, {"a": None}], "a", "mean", 100)[1]["a"] == 2
    assert fill_missing([{"a": None}], "a", "constant", False)[0]["a"] is False
    assert fill_missing([{"a": None}], "a", "constant", "")[0]["a"] == ""


def test_other_columns_and_other_values_stay():
    rows = [{"a": 3, "b": None}, {"a": None, "b": "k"}]
    before = copy.deepcopy(rows)
    got = fill_missing(rows, "a")
    assert got == [{"a": 3, "b": None}, {"a": 3, "b": "k"}]
    assert type(got[0]["a"]) is int
    assert rows == before


def test_fill_missing_column_in_a_later_row():
    assert raises(KeyError, lambda: fill_missing([{"a": 1}, {"b": 1}], "a"))
    assert raises(KeyError, lambda: fill_missing([{"a": None}, {}], "a", "constant", 1))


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
