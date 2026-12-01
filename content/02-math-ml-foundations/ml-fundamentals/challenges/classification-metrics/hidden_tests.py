import copy
import importlib.util
import math
import os
import sys
from fractions import Fraction

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
confusion_counts = mod.confusion_counts
accuracy = mod.accuracy
precision = mod.precision
recall = mod.recall
f1 = mod.f1
macro_f1 = mod.macro_f1


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def near(got, want, tol=1e-12):
    return type(got) is float and abs(got - float(want)) <= tol


def exact_counts(t, p, pos):
    tp = sum(1 for a, b in zip(t, p) if a == pos and b == pos)
    fp = sum(1 for a, b in zip(t, p) if a != pos and b == pos)
    fn = sum(1 for a, b in zip(t, p) if a == pos and b != pos)
    return tp, fp, fn, len(t) - tp - fp - fn


def exact_f1(t, p, pos):
    tp, fp, fn, _ = exact_counts(t, p, pos)
    d = 2 * tp + fp + fn
    return Fraction(2 * tp, d) if d else Fraction(0)


def lcg_labels(n, k, seed):
    out, x = [], seed
    for _ in range(n):
        x = (x * 1103515245 + 12345) % (2 ** 31)
        out.append((x >> 8) % k)
    return out


def test_pseudo_random_labels_match_exact_fractions():
    for seed in (1, 2, 3):
        t = lcg_labels(300, 4, seed)
        p = lcg_labels(300, 4, seed + 100)
        for pos in (0, 1, 2, 3, 9):
            tp, fp, fn, tn = exact_counts(t, p, pos)
            assert confusion_counts(t, p, pos) == (tp, fp, fn, tn)
            assert near(precision(t, p, pos), Fraction(tp, tp + fp) if tp + fp else 0)
            assert near(recall(t, p, pos), Fraction(tp, tp + fn) if tp + fn else 0)
            assert near(f1(t, p, pos), exact_f1(t, p, pos))
        assert near(accuracy(t, p), Fraction(sum(a == b for a, b in zip(t, p)), 300))
        want = sum(exact_f1(t, p, c) for c in range(4)) / 4
        assert near(macro_f1(t, p), want)


def test_positional_argument_for_positive():
    t = ["a", "b", "a", "b"]
    p = ["a", "a", "b", "b"]
    assert confusion_counts(t, p, "b") == (1, 1, 1, 1)
    assert near(f1(t, p, "a"), Fraction(1, 2))
    assert precision(t, p, "z") == 0.0 and recall(t, p, "z") == 0.0 and f1(t, p, "z") == 0.0


def test_recall_and_precision_are_not_swapped_on_an_asymmetric_case():
    t = [1, 1, 1, 1, 0]
    p = [1, 0, 0, 0, 0]
    assert near(precision(t, p), 1.0)
    assert near(recall(t, p), Fraction(1, 4))
    assert near(f1(t, p), Fraction(2, 5))
    t = [1, 0, 0, 0, 0]
    p = [1, 1, 1, 1, 0]
    assert near(precision(t, p), Fraction(1, 4))
    assert near(recall(t, p), 1.0)


def test_f1_zero_when_there_are_no_true_positives_but_other_counts_exist():
    assert f1([1, 1, 0], [0, 0, 1]) == 0.0
    assert not math.isnan(f1([1, 1, 0], [0, 0, 1]))


def test_macro_f1_does_not_depend_on_label_order_or_type():
    t = ["z", "y", "x", "z", "y", "x", "z"]
    p = ["z", "x", "x", "y", "y", "z", "z"]
    a = macro_f1(t, p)
    assert abs(a - macro_f1(list(reversed(t)), list(reversed(p)))) < 1e-12
    mapping = {"x": 10, "y": 3, "z": 7}
    assert abs(a - macro_f1([mapping[v] for v in t], [mapping[v] for v in p])) < 1e-12
    want = sum(exact_f1(t, p, c) for c in "xyz") / 3
    assert near(a, want)


def test_macro_f1_for_binary_labels_is_the_mean_of_both_classes():
    t = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
    p = [1, 1, 1, 0, 1, 1, 0, 0, 0, 0]
    # F1(1) = 2/3, F1(0) = 8 / (8 + 1 + 2) = 8/11
    assert near(macro_f1(t, p), (Fraction(2, 3) + Fraction(8, 11)) / 2)


def test_macro_f1_single_class_perfect_and_single_class_wrong():
    assert macro_f1(["a", "a"], ["a", "a"]) == 1.0
    assert macro_f1(["a", "a"], ["b", "b"]) == 0.0


def test_return_types():
    t = [1, 0, 1, 0]
    p = [1, 1, 0, 0]
    for v in (accuracy(t, p), precision(t, p), recall(t, p), f1(t, p), macro_f1(t, p)):
        assert type(v) is float
    assert accuracy([1, 1], [1, 1]) == 1.0 and type(accuracy([1, 1], [1, 1])) is float


def test_bad_input_even_when_positive_is_missing_or_given():
    assert raises(ValueError, lambda: precision([1, 0], [1], positive=1))
    assert raises(ValueError, lambda: recall([], [], positive="a"))
    assert raises(ValueError, lambda: f1("ab", "ab", positive="a"))
    assert raises(ValueError, lambda: confusion_counts([1, 0], (1,), positive=1))
    assert raises(ValueError, lambda: accuracy([1], "1"))


def test_labels_are_compared_by_equality_not_identity():
    spam = "".join(["sp", "am"])
    ham = "".join(["h", "am"])
    t = [spam, ham, spam]
    p = ["spam", "spam", "ham"]
    assert confusion_counts(t, p, positive="spam") == (1, 1, 1, 0)
    big = 10 ** 6
    assert confusion_counts([big, 0], [10 ** 3 * 10 ** 3, 0], positive=10 ** 6) == (1, 0, 0, 1)
    assert near(accuracy([1000 * 1000, 2.0], [big, 2]), 1.0)


def test_mixed_list_and_tuple_inputs_are_fine():
    assert confusion_counts([1, 0, 1], (1, 1, 0)) == (1, 1, 1, 0)
    assert near(accuracy((1, 0, 1), [1, 1, 0]), Fraction(1, 3))


def test_inputs_not_modified_with_unsorted_labels():
    t = ["b", "a", "c", "a"]
    p = ["c", "a", "b", "a"]
    t0, p0 = list(t), list(p)
    macro_f1(t, p)
    accuracy(t, p)
    assert t == t0 and p == p0
    tt, pp = tuple(t), tuple(p)
    assert macro_f1(tt, pp) == macro_f1(t, p)


def test_every_function_checks_the_type_of_each_argument_separately():
    fns = [
        ("confusion_counts", confusion_counts),
        ("accuracy", accuracy),
        ("precision", precision),
        ("recall", recall),
        ("f1", f1),
        ("macro_f1", macro_f1),
    ]
    for name, fn in fns:
        # same length, but one argument is not a list or tuple
        assert raises(ValueError, lambda: fn([1, 0, 1], "101")), name + " y_pred str"
        assert raises(ValueError, lambda: fn([1, 0, 1], {1, 0, 2})), name + " y_pred set"
        assert raises(ValueError, lambda: fn([1], None)), name + " y_pred None"
        assert raises(ValueError, lambda: fn("101", [1, 0, 1])), name + " y_true str"
        assert raises(ValueError, lambda: fn(range(3), [1, 0, 1])), name + " y_true range"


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
