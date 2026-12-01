import copy
import importlib.util
import math
import os
import sys
import time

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


# A small 2-D toy set: a cluster of A at the origin, a cluster of B far away,
# and ONE noisy B point sitting inside the A cluster.
TOY_X = [[0, 0], [0, 1], [1, 0], [1, 1], [0.5, 0.4], [6, 6], [6, 7], [7, 6], [7, 7], [1, 0.5]]
TOY_Y = ["A", "A", "A", "A", "B", "B", "B", "B", "B", "A"]


def loo_accuracy(xs, ys, k):
    """Leave-one-out accuracy: predict each point from all the OTHER points."""
    hits = 0
    for i in range(len(xs)):
        rest_x = xs[:i] + xs[i + 1:]
        rest_y = ys[:i] + ys[i + 1:]
        if knn_predict(rest_x, rest_y, xs[i], k) == ys[i]:
            hits += 1
    return hits / len(xs)


def test_k1_follows_the_noisy_point_but_k3_smooths_it_out():
    query = [0.6, 0.5]  # deep inside the A cluster, closest to the noisy B point
    assert knn_predict(TOY_X, TOY_Y, query, k=1) == "B"
    assert knn_predict(TOY_X, TOY_Y, query, k=3) == "A"
    assert knn_predict(TOY_X, TOY_Y, query, k=5) == "A"
    assert knn_predict(TOY_X, TOY_Y, query) == "A"  # the default k is 3


def test_leave_one_out_accuracy_of_k1_is_worse_than_k3():
    assert loo_accuracy(TOY_X, TOY_Y, 1) == 0.7
    assert loo_accuracy(TOY_X, TOY_Y, 3) == 0.9
    assert loo_accuracy(TOY_X, TOY_Y, 5) == 0.9


def test_far_queries_get_the_label_of_their_cluster():
    assert knn_predict(TOY_X, TOY_Y, [6.5, 6.5], k=3) == "B"
    assert knn_predict(TOY_X, TOY_Y, [-1, -1], k=3) == "A"
    assert knn_predict(TOY_X, TOY_Y, (0.2, 0.2), k=3) == "A"


def test_distance_is_euclidean_not_manhattan():
    # query at the origin. Point 0 is (3, 3): Euclidean 4.243, Manhattan 6.
    # Point 1 is (0, 5): Euclidean 5, Manhattan 5. Euclidean says point 0 is nearer.
    xs = [[3, 3], [0, 5]]
    assert knn_predict(xs, ["near", "far"], [0, 0], k=1) == "near"


def test_three_dimensions_and_negative_coordinates():
    xs = [[-1, -1, -1], [1, 1, 1], [-2, -1, -2], [2, 1, 2]]
    ys = ["neg", "pos", "neg", "pos"]
    assert knn_predict(xs, ys, [-0.5, -0.5, -0.5], k=3) == "neg"
    assert knn_predict(xs, ys, [0.5, 0.4, 0.6], k=3) == "pos"


def test_one_dimensional_points_and_int_labels():
    xs = [[0], [1], [2], [10], [11], [12]]
    ys = [0, 0, 0, 1, 1, 1]
    assert knn_predict(xs, ys, [1.4], k=3) == 0
    assert knn_predict(xs, ys, [9.0], k=3) == 1


def test_distance_ties_prefer_the_lower_training_index():
    # every point is exactly 1 away from the query
    xs = [[1], [-1], [1], [-1]]
    assert knn_predict(xs, ["z", "a", "a", "a"], [0], k=1) == "z"
    # k=2 takes indices 0 and 1 ("q" and "r"), not index 2 ("p"): a vote tie, same summed
    # distance, so the label that sorts first among q and r wins
    assert knn_predict(xs, ["q", "r", "p", "p"], [0], k=2) == "q"
    # k=3 takes indices 0, 1, 2: the label "p" appears once and "r" twice, so r wins
    assert knn_predict([[1], [-1], [1], [-1]], ["r", "r", "p", "p"], [0], k=3) == "r"


def test_vote_ties_are_broken_by_the_smaller_summed_distance_not_the_nearest_neighbour():
    # query at 0. Distances: a at 1, b at 2, b at 4, a at 6, so k=4 is a 2-2 tie.
    # b sums to 6, a sums to 7, so b wins although the nearest neighbour is an a.
    xs = [[1], [2], [-4], [6]]
    ys = ["a", "b", "b", "a"]
    assert knn_predict(xs, ys, [0], k=4) == "b"


def test_vote_ties_use_the_sum_of_distances_not_the_sum_of_squares():
    # distances 1 and 5 for "b" (sum 6, squares 26) and 3 and 4 for "a" (sum 7, squares 25)
    xs = [[1], [-3], [4], [5]]
    ys = ["b", "a", "a", "b"]
    assert knn_predict(xs, ys, [0], k=4) == "b"


def test_vote_ties_with_equal_summed_distances_go_to_the_label_that_sorts_first():
    # b: distances 1 and 3 (sum 4), a: distances 2 and 2 (sum 4)
    xs = [[1], [2], [-2], [3]]
    ys = ["b", "a", "a", "b"]
    assert knn_predict(xs, ys, [0], k=4) == "a"
    # two labels, one neighbour each, same distance: the label that sorts first wins
    assert knn_predict([[1], [-1]], ["b", "a"], [0], k=2) == "a"
    assert knn_predict([[1], [-1]], [2, 1], [0], k=2) == 1


def test_a_clear_majority_beats_closeness():
    # one very close "x" but two "y" a bit further: with k=3 the majority is y
    xs = [[0.1], [1.0], [1.1], [9.0]]
    ys = ["x", "y", "y", "x"]
    assert knn_predict(xs, ys, [0], k=3) == "y"
    assert knn_predict(xs, ys, [0], k=1) == "x"


def test_k_larger_than_the_training_set_uses_every_point():
    xs = [[0], [1], [2]]
    ys = ["a", "a", "b"]
    assert knn_predict(xs, ys, [2], k=10) == "a"  # all three points vote: a wins 2-1
    assert knn_predict(xs, ys, [2], k=3) == "a"
    assert knn_predict(xs, ys, [2], k=2) == "b"  # neighbours: b at 0, a at 1: 1-1 votes, b is nearer
    assert knn_predict(xs, ys, [2], k=1) == "b"


def test_k_validation():
    for bad in (0, -1, -5, 2.0, 2.5, True, False, "3", None, [3]):
        assert raises(ValueError, lambda: knn_predict(TOY_X, TOY_Y, [0, 0], k=bad)), repr(bad)
    assert raises(ValueError, lambda: knn_predict_many(TOY_X, TOY_Y, [[0, 0]], k=0))
    assert raises(ValueError, lambda: knn_predict_many(TOY_X, TOY_Y, [], k=1.0))


def test_training_data_validation():
    assert raises(ValueError, lambda: knn_predict([], [], [0], k=1))
    assert raises(ValueError, lambda: knn_predict(TOY_X, TOY_Y[:-1], [0, 0], k=1))
    assert raises(ValueError, lambda: knn_predict(TOY_X[:-1], TOY_Y, [0, 0], k=1))
    assert raises(ValueError, lambda: knn_predict(tuple(TOY_X), TOY_Y, [0, 0], k=1))
    assert raises(ValueError, lambda: knn_predict(TOY_X, tuple(TOY_Y), [0, 0], k=1))
    assert raises(ValueError, lambda: knn_predict([[0, 0], [1]], ["a", "b"], [0, 0], k=1))
    assert raises(ValueError, lambda: knn_predict([[], []], ["a", "b"], [], k=1))
    assert raises(ValueError, lambda: knn_predict(None, None, [0], k=1))


def test_query_dimension_mismatch_raises():
    assert raises(ValueError, lambda: knn_predict(TOY_X, TOY_Y, [0, 0, 0], k=1))
    assert raises(ValueError, lambda: knn_predict(TOY_X, TOY_Y, [0], k=1))
    assert raises(ValueError, lambda: knn_predict(TOY_X, TOY_Y, [], k=1))
    assert raises(ValueError, lambda: knn_predict(TOY_X, TOY_Y, "ab", k=1))
    assert raises(ValueError, lambda: knn_predict(TOY_X, TOY_Y, None, k=1))


def test_inputs_are_not_modified():
    xs, ys, q = copy.deepcopy(TOY_X), copy.deepcopy(TOY_Y), [0.6, 0.5]
    qs = [[0.6, 0.5], [6, 6]]
    knn_predict(xs, ys, q, k=3)
    knn_predict_many(xs, ys, qs, k=4)
    assert xs == TOY_X and ys == TOY_Y and q == [0.6, 0.5] and qs == [[0.6, 0.5], [6, 6]]


def test_predict_many_matches_one_at_a_time():
    qs = [[0.6, 0.5], [6.5, 6.5], [-1, -1], [3, 3], (0.2, 0.2)]
    for k in (1, 2, 3, 4, 20):
        got = knn_predict_many(TOY_X, TOY_Y, qs, k=k)
        assert isinstance(got, list)
        assert got == [knn_predict(TOY_X, TOY_Y, q, k=k) for q in qs], k
    assert knn_predict_many(TOY_X, TOY_Y, [[0.6, 0.5]]) == ["A"]  # default k=3


def test_predict_many_edge_cases():
    assert knn_predict_many(TOY_X, TOY_Y, []) == []
    assert raises(ValueError, lambda: knn_predict_many([], [], []))
    assert raises(ValueError, lambda: knn_predict_many(TOY_X, TOY_Y, ([0, 0],)))
    assert raises(ValueError, lambda: knn_predict_many(TOY_X, TOY_Y, [[0, 0], [1]]))
    assert raises(ValueError, lambda: knn_predict_many(TOY_X, TOY_Y, None))


def _lcg(seed):
    x = seed
    while True:
        x = (x * 1103515245 + 12345) % (2 ** 31)
        yield x / 2 ** 31


def test_300_point_case_runs_quickly_and_is_sensible():
    rnd = _lcg(7)
    xs, ys = [], []
    for i in range(300):
        label = "left" if i % 2 == 0 else "right"
        cx = 0.0 if label == "left" else 4.0
        xs.append([cx + (next(rnd) - 0.5) * 3, (next(rnd) - 0.5) * 3])
        ys.append(label)
    qs = [[(next(rnd) * 8) - 2, (next(rnd) - 0.5) * 3] for _ in range(100)]
    start = time.time()
    got = knn_predict_many(xs, ys, qs, k=5)
    assert time.time() - start < 5.0
    assert len(got) == 100
    # reference: rank by plain Euclidean distance with a stable sort, then vote.
    # The queries have no exact ties, so it must agree.
    for q, g in zip(qs, got):
        order = sorted(range(300), key=lambda i: math.dist(xs[i], q))[:5]
        votes = [ys[i] for i in order]
        assert g == max(("left", "right"), key=votes.count), (q, g)
    assert knn_predict(xs, ys, [0.0, 0.0], k=5) == "left"
    assert knn_predict(xs, ys, [4.0, 0.0], k=5) == "right"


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
