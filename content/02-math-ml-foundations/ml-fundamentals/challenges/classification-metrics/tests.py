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

ALL = [
    ("confusion_counts", lambda t, p: confusion_counts(t, p)),
    ("accuracy", lambda t, p: accuracy(t, p)),
    ("precision", lambda t, p: precision(t, p)),
    ("recall", lambda t, p: recall(t, p)),
    ("f1", lambda t, p: f1(t, p)),
    ("macro_f1", lambda t, p: macro_f1(t, p)),
]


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


KNOWN_T = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
KNOWN_P = [1, 1, 1, 0, 1, 1, 0, 0, 0, 0]  # tp 3, fp 2, fn 1, tn 4

THREE_T = ["a"] * 4 + ["b"] * 3 + ["c"] * 3
THREE_P = ["a", "a", "a", "b", "b", "b", "c", "c", "c", "a"]


def test_confusion_counts_known_example():
    got = confusion_counts(KNOWN_T, KNOWN_P)
    assert got == (3, 2, 1, 4), got
    assert isinstance(got, tuple) and all(type(x) is int for x in got)


def test_metrics_known_example():
    assert near(accuracy(KNOWN_T, KNOWN_P), Fraction(7, 10))
    assert near(precision(KNOWN_T, KNOWN_P), Fraction(3, 5))
    assert near(recall(KNOWN_T, KNOWN_P), Fraction(3, 4))
    assert near(f1(KNOWN_T, KNOWN_P), Fraction(2, 3))


def test_f1_is_the_harmonic_mean_of_precision_and_recall():
    p = precision(KNOWN_T, KNOWN_P)
    r = recall(KNOWN_T, KNOWN_P)
    assert abs(f1(KNOWN_T, KNOWN_P) - 2 * p * r / (p + r)) < 1e-12
    # the arithmetic mean is a different number
    assert abs(f1(KNOWN_T, KNOWN_P) - (p + r) / 2) > 0.005


def test_accuracy_paradox_on_imbalanced_data():
    y_true = [1] * 5 + [0] * 95
    y_pred = [0] * 100  # always predict the majority class
    assert confusion_counts(y_true, y_pred) == (0, 0, 5, 95)
    assert near(accuracy(y_true, y_pred), Fraction(95, 100))
    assert recall(y_true, y_pred) == 0.0
    assert precision(y_true, y_pred) == 0.0  # no predicted positives: 0.0, no error
    assert f1(y_true, y_pred) == 0.0


def test_perfect_predictions():
    y = [1, 0, 1, 1, 0, 0, 1]
    assert confusion_counts(y, list(y)) == (4, 0, 0, 3)
    for fn in (accuracy, precision, recall, f1, macro_f1):
        assert fn(y, list(y)) == 1.0, fn.__name__


def test_all_wrong_predictions():
    t = [1, 1, 0, 0, 0]
    p = [0, 0, 1, 1, 1]
    assert confusion_counts(t, p) == (0, 3, 2, 0)
    assert accuracy(t, p) == 0.0
    assert precision(t, p) == 0.0
    assert recall(t, p) == 0.0
    assert f1(t, p) == 0.0
    assert macro_f1(t, p) == 0.0


def test_zero_denominators_return_zero_without_raising():
    # no true positives in y_true: recall has denominator 0
    assert recall([0, 0, 0], [1, 0, 1]) == 0.0
    # no predicted positives: precision has denominator 0
    assert precision([1, 0, 1], [0, 0, 0]) == 0.0
    # the positive label never appears anywhere: f1 has denominator 0
    assert f1([0, 0], [0, 0]) == 0.0
    assert precision([0, 0], [0, 0]) == 0.0
    assert recall([0, 0], [0, 0]) == 0.0
    assert confusion_counts([0, 0], [0, 0]) == (0, 0, 0, 2)
    for v in (recall([0, 0, 0], [1, 0, 1]), f1([0, 0], [0, 0])):
        assert type(v) is float and not math.isnan(v)


def test_the_positive_label_can_be_any_value():
    t = ["spam", "ham", "spam", "ham", "ham"]
    p = ["spam", "spam", "ham", "ham", "ham"]
    assert confusion_counts(t, p, positive="spam") == (1, 1, 1, 2)
    assert confusion_counts(t, p, positive="ham") == (2, 1, 1, 1)
    assert near(precision(t, p, positive="ham"), Fraction(2, 3))
    assert near(recall(t, p, positive="spam"), Fraction(1, 2))
    # with the default positive=1 neither label matches, so everything is a true negative
    assert confusion_counts(t, p) == (0, 0, 0, 5)
    assert confusion_counts([False, True], [True, True], positive=True) == (1, 1, 0, 0)
    assert confusion_counts([0, 1, 2, 2], [0, 2, 2, 1], positive=2) == (1, 1, 1, 1)


def test_accuracy_does_not_depend_on_the_positive_label():
    t = ["x", "y", "z", "z"]
    p = ["x", "z", "z", "y"]
    assert near(accuracy(t, p), Fraction(1, 2))


def test_three_class_example_with_exact_fractions():
    assert confusion_counts(THREE_T, THREE_P, positive="a") == (3, 1, 1, 5)
    assert near(f1(THREE_T, THREE_P, positive="a"), Fraction(3, 4))
    assert near(f1(THREE_T, THREE_P, positive="b"), Fraction(2, 3))
    assert near(f1(THREE_T, THREE_P, positive="c"), Fraction(2, 3))
    assert near(accuracy(THREE_T, THREE_P), Fraction(7, 10))
    # macro: (3/4 + 2/3 + 2/3) / 3 = 25/36 (not the 7/10 of accuracy or of a weighted average)
    assert near(macro_f1(THREE_T, THREE_P), Fraction(25, 36))


def test_macro_f1_on_the_accuracy_paradox_punishes_the_missed_class():
    y_true = [1] * 5 + [0] * 95
    y_pred = [0] * 100
    # F1 of class 0 is 190/195 = 38/39, F1 of class 1 is 0, so macro = 19/39
    assert near(macro_f1(y_true, y_pred), Fraction(19, 39))
    assert macro_f1(y_true, y_pred) < 0.5 < accuracy(y_true, y_pred)


def test_macro_f1_counts_a_label_that_is_only_predicted():
    t = ["a", "a", "a", "a"]
    p = ["a", "a", "a", "b"]
    # F1(a) = 6/7, F1(b) = 0 because b is never true, so macro = 3/7
    assert near(macro_f1(t, p), Fraction(3, 7))


def test_macro_f1_counts_a_label_that_is_only_true():
    t = ["a", "a", "a", "b"]
    p = ["a", "a", "a", "a"]
    # F1(a) = 6/7, F1(b) = 0 (never predicted), macro = 3/7
    assert near(macro_f1(t, p), Fraction(3, 7))


def test_macro_f1_with_labels_of_mixed_types_that_cannot_be_sorted():
    t = [1, "one", None, 1, "one", None]
    p = [1, "one", None, "one", "one", 1]
    # label 1: tp1 fp1 fn1 -> 1/2; "one": tp2 fp1 fn0 -> 4/5; None: tp1 fp0 fn1 -> 2/3
    want = (Fraction(1, 2) + Fraction(4, 5) + Fraction(2, 3)) / 3
    assert near(macro_f1(t, p), want)


def test_works_with_tuples():
    assert confusion_counts(tuple(KNOWN_T), tuple(KNOWN_P)) == (3, 2, 1, 4)
    assert near(macro_f1(tuple(THREE_T), tuple(THREE_P)), Fraction(25, 36))


def test_all_functions_reject_bad_input():
    for name, fn in ALL:
        assert raises(ValueError, lambda: fn([1, 0, 1], [1, 0])), name + " length mismatch"
        assert raises(ValueError, lambda: fn([1], [1, 0])), name + " length mismatch 2"
        assert raises(ValueError, lambda: fn([], [])), name + " empty"
        assert raises(ValueError, lambda: fn("101", "101")), name + " string"
        assert raises(ValueError, lambda: fn(None, [1])), name + " None"
        assert raises(ValueError, lambda: fn({1}, [1])), name + " set"


def test_inputs_are_not_modified():
    t = ["b", "a", "c", "a", "b", "c", "a"]
    p = ["a", "a", "b", "c", "b", "c", "b"]
    t0, p0 = copy.deepcopy(t), copy.deepcopy(p)
    for fn in (confusion_counts, precision, recall, f1):
        fn(t, p, positive="a")
        assert t == t0 and p == p0, fn.__name__
    for fn in (accuracy, macro_f1):
        fn(t, p)
        assert t == t0 and p == p0, fn.__name__


def test_a_long_list_runs_quickly():
    n = 20000
    t = [(i * 7) % 3 for i in range(n)]
    p = [(i * 5) % 3 for i in range(n)]
    got = confusion_counts(t, p, positive=0)
    assert sum(got) == n
    assert 0.0 <= macro_f1(t, p) <= 1.0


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
