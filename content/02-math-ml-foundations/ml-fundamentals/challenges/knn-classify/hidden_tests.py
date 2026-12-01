import copy
import importlib.util
import os
import sys

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
knn_predict = mod.knn_predict
knn_predict_many = mod.knn_predict_many


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def lcg_ints(n, hi, seed):
    out, x = [], seed
    for _ in range(n):
        x = (x * 1103515245 + 12345) % (2 ** 31)
        out.append((x >> 8) % hi)
    return out


def test_integer_grid_with_many_distance_ties_matches_a_reference():
    # Reference: rank by (squared distance, index), take k, majority of two labels (k odd).
    for seed in (1, 2, 3):
        raw = lcg_ints(120, 6, seed)
        xs = [[raw[2 * i], raw[2 * i + 1]] for i in range(60)]
        ys = [("a" if (raw[i] + i) % 3 else "b") for i in range(60)]
        for qx in range(0, 6, 2):
            for qy in range(1, 6, 2):
                for k in (1, 3, 5, 7):
                    order = sorted(range(60), key=lambda i: ((xs[i][0] - qx) ** 2 + (xs[i][1] - qy) ** 2, i))[:k]
                    votes = [ys[i] for i in order]
                    want = "a" if votes.count("a") > votes.count("b") else "b"
                    assert knn_predict(xs, ys, [qx, qy], k=k) == want, (seed, qx, qy, k)


def test_closer_neighbours_do_not_get_a_bigger_vote():
    # an inverse-distance weighted vote would pick "b" (one point almost on the query);
    # the contract is a plain majority among the k neighbours.
    xs = [[0.01], [1.0], [1.1]]
    ys = ["b", "a", "a"]
    assert knn_predict(xs, ys, [0], k=3) == "a"
    assert knn_predict(xs, ys, [0], k=1) == "b"


def test_k_equal_to_one_is_not_forced_by_a_large_k():
    xs = [[0], [1], [2], [3], [4]]
    ys = ["a", "b", "b", "b", "b"]
    assert knn_predict(xs, ys, [0], k=1) == "a"
    assert knn_predict(xs, ys, [0], k=5) == "b"
    assert knn_predict(xs, ys, [0], k=2) == "a"  # 1-1 vote, a is nearer
    assert knn_predict(xs, ys, [0], k=100) == "b"


def test_labels_can_be_ints_tuples_of_points_may_be_tuples():
    xs = [(0, 0), (0, 1), (5, 5), (5, 6)]
    ys = [3, 3, 7, 7]
    assert knn_predict(xs, ys, (0.2, 0.2), k=3) == 3
    assert knn_predict(xs, ys, (4.0, 5.5), k=2) == 7
    assert knn_predict_many(xs, ys, [(0.2, 0.2), (4.0, 5.5)], k=2) == [3, 7]


def test_vote_tie_with_smaller_label_nearer_and_larger_label_nearer():
    # whichever of the two labels is nearer wins a 1-1 tie
    assert knn_predict([[1], [2]], ["a", "b"], [0], k=2) == "a"
    assert knn_predict([[1], [2]], ["b", "a"], [0], k=2) == "b"
    assert knn_predict([[2], [1]], ["a", "b"], [0], k=2) == "b"


def test_equal_sums_prefer_the_label_that_sorts_first_even_when_it_appears_last():
    xs = [[2], [-2], [1], [3]]
    ys = ["z", "z", "m", "m"]
    # z: 2 + 2 = 4, m: 1 + 3 = 4, equal sums: "m" sorts first
    assert knn_predict(xs, ys, [0], k=4) == "m"
    xs = [[1], [3], [2], [-2]]
    ys = ["m", "m", "z", "z"]
    assert knn_predict(xs, ys, [0], k=4) == "m"


def test_a_tie_for_the_last_place_in_the_neighbour_list_goes_to_the_lower_index():
    # three points at distance 5 (3-4-5 triangles)
    xs = [[3, 4], [4, 3], [0, 5]]
    ys = ["z", "y", "a"]
    assert knn_predict(xs, ys, [0, 0], k=1) == "z"
    assert knn_predict(xs, ys, [0, 0], k=2) == "y"  # neighbours are indices 0 and 1: z and y tie, y sorts first
    # a nearer point plus a tie for the second place
    xs = [[3, 4], [4, 3], [0, 5], [1, 0]]
    ys = ["c", "d", "e", "x"]
    assert knn_predict(xs, ys, [0, 0], k=2) == "x"  # x at 1, c at 5: a 1-1 vote, x has the smaller sum


def test_validation_does_not_depend_on_which_argument_is_checked_first():
    assert raises(ValueError, lambda: knn_predict([[0, 0]], ["a"], [0, 0], k=0))
    assert raises(ValueError, lambda: knn_predict([[0, 0]], ["a"], [0], k=1))
    assert raises(ValueError, lambda: knn_predict([[0, 0]], [], [0, 0], k=1))
    assert raises(ValueError, lambda: knn_predict_many([[0, 0]], ["a"], [[0, 0]], k=True))
    assert raises(ValueError, lambda: knn_predict_many([[0, 0], [1, 1, 1]], ["a", "b"], [], k=1))
    assert knn_predict([[0, 0]], ["a"], [5, 5], k=1) == "a"
    assert knn_predict([[0, 0]], ["a"], [5, 5], k=50) == "a"


def test_inputs_not_modified_with_many_ties():
    xs = [[1], [-1], [1], [-1]]
    ys = ["b", "a", "b", "a"]
    x0, y0 = copy.deepcopy(xs), copy.deepcopy(ys)
    knn_predict(xs, ys, [0], k=3)
    knn_predict_many(xs, ys, [[0], [2]], k=2)
    assert xs == x0 and ys == y0


def test_returns_the_label_object_itself():
    label = ("a", 1)
    got = knn_predict([[0]], [label], [0], k=1)
    assert got is label


def test_predict_many_returns_a_new_list_with_one_entry_per_query():
    qs = [[0.0], [10.0], [0.0]]
    got = knn_predict_many([[0], [10]], ["lo", "hi"], qs, k=1)
    assert got == ["lo", "hi", "lo"] and got is not qs and type(got) is list


def test_vote_tie_sums_use_only_the_k_neighbours_not_every_point_of_the_label():
    # k=2 takes a at 1 and b at 2: a 1-1 tie, and a has the smaller sum (1 < 2).
    # The faraway a at 100 is not a neighbour and must not count towards a's sum.
    xs = [[1], [2], [100]]
    ys = ["a", "b", "a"]
    assert knn_predict(xs, ys, [0], k=2) == "a"
    ys = ["b", "a", "b"]
    assert knn_predict(xs, ys, [0], k=2) == "b"
    xs = [[2], [1], [100], [-100]]
    ys = ["a", "b", "a", "b"]
    assert knn_predict(xs, ys, [0], k=2) == "b"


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
