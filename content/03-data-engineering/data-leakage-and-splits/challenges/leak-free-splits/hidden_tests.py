import importlib.util
import itertools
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


def folds(groups, k):
    return [(list(train), list(test)) for train, test in group_k_fold(groups, k)]


def reference_folds(groups, k):
    """A slower formulation of the same rule."""
    first = {}
    for i, g in enumerate(groups):
        if g not in first:
            first[g] = i
    order = sorted(first, key=lambda g: (-groups.count(g), first[g]))
    owner = {}
    sizes = [0] * k
    for g in order:
        f = sizes.index(min(sizes))
        owner[g] = f
        sizes[f] += groups.count(g)
    n = range(len(groups))
    return [([i for i in n if owner[groups[i]] != f], [i for i in n if owner[groups[i]] == f]) for f in range(k)]


def test_every_short_time_list():
    for times in itertools.product([0, 1, 2, 3], repeat=4):
        times = list(times)
        for cutoff in (-1, 0, 1, 2, 3, 4):
            for gap in (0, 1, 2, 9):
                train = [i for i in range(4) if times[i] + gap < cutoff]
                test = [i for i in range(4) if times[i] >= cutoff]
                assert split(times, cutoff, gap) == (train, test), (times, cutoff, gap)


def test_time_floats_and_edges():
    assert split([1.0, 1.5, 2.0, 2.5], 2.0, gap=0.5) == ([0], [2, 3])
    assert split([-5, 0, 5], 0, gap=0) == ([0], [1, 2])
    assert split([8, 9], 3) == ([], [0, 1])
    assert split([1, 2, 3], 3, gap=100) == ([], [2])


def test_time_default_gap_is_zero():
    train, test = time_split([1, 2, 3], 3)
    assert (list(train), list(test)) == ([0, 1], [2])


def test_time_errors_and_input_kept():
    assert raises(ValueError, lambda: time_split([], 2, gap=-1))
    assert raises(ValueError, lambda: time_split([1], 2, gap=-0.5))
    times = [3, 1, 2]
    time_split(times, 2, 1)
    assert times == [3, 1, 2]


def test_every_short_group_list():
    for n in (2, 3, 4, 5, 6):
        for groups in itertools.product("cab", repeat=n):
            groups = list(groups)
            for k in range(2, len(set(groups)) + 1):
                assert folds(groups, k) == reference_folds(groups, k), (groups, k)


def test_larger_mixed_sizes():
    # sizes in order of first appearance: p1, q4, r2, s3, t2, u1, v3
    groups = list("pqqrsqrsstqtuvvv")
    for k in range(2, 8):
        assert folds(groups, k) == reference_folds(groups, k), k


def test_fewest_rows_not_fewest_groups():
    groups = ["big"] * 6 + ["m1"] * 2 + ["m2"] * 2 + ["m3"] * 2 + ["m4"] * 2
    assert [test for _, test in folds(groups, 2)] == [[0, 1, 2, 3, 4, 5, 12, 13], [6, 7, 8, 9, 10, 11]]


def test_equal_sizes_follow_first_appearance():
    groups = ["z", "y", "x", "w"]
    assert [test for _, test in folds(groups, 2)] == [[0, 2], [1, 3]]
    assert [test for _, test in folds(groups, 4)] == [[0], [1], [2], [3]]


def test_labels_can_be_any_hashable():
    # 1 and "1" are different groups, and None and tuples are fine too
    groups = [1, "1", None, (2, 3), 1, "1"]
    assert [test for _, test in folds(groups, 4)] == [[0, 4], [1, 5], [2], [3]]


def test_group_errors_and_input_kept():
    for groups, k in ((["a", "b"], 0), (["a", "b"], -2), (["a", "b"], 3), ([], 2), (["a"] * 5, 2)):
        assert raises(ValueError, lambda: group_k_fold(groups, k)), (groups, k)
    groups = ["b", "a", "a", "c"]
    group_k_fold(groups, 3)
    assert groups == ["b", "a", "a", "c"]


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
