import importlib.util
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
time_split, group_k_fold = mod.time_split, mod.group_k_fold


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def split(times, cutoff, gap=0):
    train, test = time_split(times, cutoff, gap)
    return list(train), list(test)


def tests_of(pairs):
    return [list(test) for _, test in pairs]


def test_time_split_past_and_future():
    assert split([1, 2, 3, 4, 5, 6], 5) == ([0, 1, 2, 3], [4, 5])


def test_time_split_rows_in_any_order():
    assert split([50, 10, 40, 20, 30], 35) == ([1, 3, 4], [0, 2])


def test_time_split_gap_drops_rows():
    # cutoff 7, gap 2: times 5 and 6 are in neither list
    assert split([1, 2, 3, 4, 5, 6, 7, 8], 7, gap=2) == ([0, 1, 2, 3], [6, 7])


def test_time_split_ties_and_empty_sides():
    assert split([3, 5, 5, 4, 5], 5) == ([0, 3], [1, 2, 4])
    assert split([1, 2], 10) == ([0, 1], [])
    assert split([], 10) == ([], [])


def test_time_split_negative_gap():
    assert raises(ValueError, lambda: time_split([1, 2, 3], 2, gap=-1))


def test_group_fold_keeps_groups_together():
    groups = ["ann", "ann", "bob", "cy", "bob", "dee", "ann"]
    pairs = group_k_fold(groups, 3)
    assert len(pairs) == 3
    for train, test in pairs:
        assert not {groups[i] for i in train} & {groups[i] for i in test}
        assert sorted(list(train) + list(test)) == list(range(len(groups)))
    assert sorted(i for test in tests_of(pairs) for i in test) == list(range(len(groups)))


def test_group_fold_assignment_rule():
    # sizes: ann 3, bob 2, cy 1, dee 1
    # ann -> fold 0, bob -> fold 1, cy -> fold 2, dee -> fold 2 (fewest rows)
    groups = ["ann", "ann", "bob", "cy", "bob", "dee", "ann"]
    assert tests_of(group_k_fold(groups, 3)) == [[0, 1, 6], [2, 4], [3, 5]]


def test_group_fold_train_is_everything_else():
    train, test = group_k_fold(["a", "b", "a", "b", "b"], 2)[0]
    assert list(test) == [1, 3, 4]
    assert list(train) == [0, 2]


def test_group_fold_errors():
    assert raises(ValueError, lambda: group_k_fold(["a", "b", "c"], 1))
    assert raises(ValueError, lambda: group_k_fold(["a", "a", "b"], 3))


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
