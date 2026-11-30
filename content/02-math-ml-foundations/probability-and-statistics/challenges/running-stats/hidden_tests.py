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
RunningStats = mod.RunningStats


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def exact(values):
    fs = [Fraction(v) for v in values]
    n = len(fs)
    mean = sum(fs) / n
    m2 = sum((x - mean) ** 2 for x in fs)
    return n, mean, m2


def close(got, want, rel=1e-9, abs_=1e-12):
    want = float(want)
    return abs(got - want) <= max(rel * abs(want), abs_)


def build(values):
    s = RunningStats()
    for v in values:
        s.add(v)
    return s


def check(s, values):
    n, mean, m2 = exact(values)
    assert s.count == n
    assert close(s.mean, mean), (s.mean, float(mean))
    assert close(s.variance(), m2 / n), (s.variance(), float(m2 / n))
    assert close(s.std(), math.sqrt(m2 / n))
    if n >= 2:
        assert close(s.variance(ddof=1), m2 / (n - 1))
        assert close(s.std(ddof=1), math.sqrt(m2 / (n - 1)))


def test_default_ddof_is_population():
    s = build([1, 2, 3, 4])
    assert close(s.variance(), 1.25) and close(s.variance(0), 1.25)
    assert close(s.variance(1), 5 / 3)
    assert close(s.std(), math.sqrt(1.25)) and close(s.std(1), math.sqrt(5 / 3))


def test_std_is_the_square_root_of_variance_for_both_ddofs():
    s = build([10, 12, 23, 23, 16, 23, 21, 16])
    assert close(s.std(ddof=0), math.sqrt(s.variance(ddof=0)))
    assert close(s.std(ddof=1), math.sqrt(s.variance(ddof=1)))
    assert s.std(ddof=1) > s.std(ddof=0)


def test_constant_values_have_zero_variance():
    s = build([4.2] * 50)
    assert close(s.mean, 4.2)
    assert s.variance() < 1e-20 and s.variance(ddof=1) < 1e-20


def test_huge_offset_with_tiny_spread():
    vals = [1e9 + x for x in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)]
    s = build(vals)
    check(s, vals)
    assert close(s.variance(), 8.25)
    vals = [1e12 + 0.5, 1e12 + 1.5, 1e12 + 2.5]
    check(build(vals), vals)


def test_negative_and_mixed_values_and_ints_as_floats():
    vals = [-5, 3, -1.5, 0, 12345678901234567890]
    check(build(vals), [float(v) for v in vals])


def test_count_is_an_int_and_mean_a_float():
    s = build([1, 2])
    assert type(s.count) is int and type(s.mean) is float
    assert type(s.variance()) is float and type(s.std()) is float


def test_merge_matches_exact_for_many_splits():
    vals = [(i * 37 % 101) / 7 + 1e6 for i in range(60)]
    for cut in (0, 1, 2, 17, 30, 59, 60):
        m = build(vals[:cut]).merge(build(vals[cut:]))
        check(m, vals)


def test_merge_of_unequal_sizes_and_far_apart_means():
    a = [1.0, 2.0, 3.0]
    b = [1000.0 + i for i in range(500)]
    check(build(a).merge(build(b)), a + b)
    check(build(b).merge(build(a)), a + b)


def test_merge_is_symmetric_and_associative():
    a, b, c = build([1, 2, 3]), build([10, 11]), build([-4, 0.5, 9, 9])
    ab_c = a.merge(b).merge(c)
    a_bc = a.merge(b.merge(c))
    cba = c.merge(b).merge(a)
    for m in (ab_c, a_bc, cba):
        check(m, [1, 2, 3, 10, 11, -4, 0.5, 9, 9])


def test_merge_single_value_streams():
    m = build([3]).merge(build([9]))
    assert m.count == 2 and close(m.mean, 6.0)
    assert close(m.variance(), 9.0) and close(m.variance(ddof=1), 18.0)


def test_merge_can_keep_growing_after_merge():
    a, b = build([1, 2, 3]), build([4, 5, 6])
    m = a.merge(b)
    m.add(7)
    check(m, [1, 2, 3, 4, 5, 6, 7])
    check(a, [1, 2, 3])
    check(b, [4, 5, 6])


def test_merge_empty_result_is_a_new_object_each_time():
    a = RunningStats()
    m = a.merge(RunningStats())
    assert m is not a
    m.add(5)
    assert a.count == 0


def test_merge_rejects_non_stats():
    s = build([1, 2])
    for bad in (None, [1, 2], 3, "x", {"count": 1}):
        assert raises(ValueError, lambda: s.merge(bad)), bad
    assert s.count == 2


def test_failed_add_leaves_state_untouched_after_many_values():
    s = build([1.5, 2.5, 3.5])
    snapshot = (s.count, s.mean, s.variance(), s.variance(ddof=1))
    for bad in (float("nan"), float("inf"), "1", None, True, 10 ** 400):
        assert raises(ValueError, lambda: s.add(bad)), bad
        assert (s.count, s.mean, s.variance(), s.variance(ddof=1)) == snapshot
    s.add(4.5)
    check(s, [1.5, 2.5, 3.5, 4.5])


def test_failed_first_add_leaves_the_object_empty():
    s = RunningStats()
    assert raises(ValueError, lambda: s.add(float("nan")))
    assert raises(ValueError, lambda: s.add("2"))
    assert s.count == 0
    assert raises(ValueError, lambda: s.mean)
    s.add(2)
    assert s.count == 1 and s.mean == 2.0


def test_ddof_true_and_false_are_rejected():
    s = build([1, 2, 3])
    assert raises(ValueError, lambda: s.variance(ddof=True))
    assert raises(ValueError, lambda: s.variance(ddof=False))
    assert raises(ValueError, lambda: s.std(ddof=1.0))


def test_ddof_checked_before_the_count():
    s = RunningStats()
    assert raises(ValueError, lambda: s.variance(ddof=5))


def test_one_value_ddof_zero_is_fine_but_ddof_one_is_not():
    s = build([42.0])
    assert s.variance(ddof=0) == 0.0
    assert raises(ValueError, lambda: s.variance(ddof=1))
    assert s.mean == 42.0


def test_two_independent_objects_do_not_share_state():
    a, b = RunningStats(), RunningStats()
    a.add(1)
    assert b.count == 0
    b.add(5)
    b.add(9)
    assert a.count == 1 and close(a.mean, 1.0)


def test_extreme_range_values_do_not_overflow_the_mean():
    vals = [1e300, 1e300, 1e300]
    s = build(vals)
    assert s.count == 3 and close(s.mean, 1e300)


def test_only_int_and_float_are_numbers():
    from decimal import Decimal
    from fractions import Fraction
    s = build([1, 2, 3])
    for bad in (Fraction(1, 3), Decimal("2.5"), 1 + 2j):
        assert raises(ValueError, lambda: s.add(bad)), bad
    assert s.count == 3 and close(s.mean, 2.0)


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
