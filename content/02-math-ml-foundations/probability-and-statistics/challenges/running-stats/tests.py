import importlib.util
import math
import os
import sys
import time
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
    """(n, mean, sum of squared deviations) computed exactly with fractions."""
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
    assert s.count == n and type(s.count) is int, s.count
    assert close(s.mean, mean), (s.mean, float(mean))
    assert close(s.variance(), m2 / n), (s.variance(), float(m2 / n))
    assert close(s.variance(ddof=0), m2 / n)
    assert close(s.std(), math.sqrt(m2 / n))
    if n >= 2:
        assert close(s.variance(ddof=1), m2 / (n - 1)), (s.variance(ddof=1), float(m2 / (n - 1)))
        assert close(s.std(ddof=1), math.sqrt(m2 / (n - 1)))


def test_small_known_example():
    s = build([2, 4, 4, 4, 5, 5, 7, 9])
    assert s.count == 8
    assert abs(s.mean - 5.0) < 1e-12
    assert abs(s.variance() - 4.0) < 1e-12
    assert abs(s.std() - 2.0) < 1e-12
    assert abs(s.variance(ddof=1) - 32 / 7) < 1e-12


def test_matches_exact_fractions_on_floats():
    vals = [0.1, 0.2, 0.3, 1.5, -2.25, 8.0, 3.14159, -0.001]
    check(build(vals), vals)


def test_single_value():
    s = build([7])
    assert s.count == 1 and s.mean == 7.0
    assert s.variance() == 0.0 and s.std() == 0.0


def test_values_added_one_by_one_stay_correct_at_every_step():
    vals = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
    s = RunningStats()
    for i, v in enumerate(vals, 1):
        s.add(v)
        check(s, vals[:i])


def test_large_offset_breaks_the_naive_formula():
    vals = [1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]
    s = build(vals)
    assert close(s.mean, 1e9 + 10)
    assert close(s.variance(), 22.5), s.variance()
    assert close(s.variance(ddof=1), 30.0), s.variance(ddof=1)
    assert close(s.std(ddof=1), math.sqrt(30.0))
    check(s, vals)


def test_merge_two_streams_equals_one_stream():
    a = [1.5, 2.5, 10.0, -3.0]
    b = [7.0, 8.5, 0.25, 4.0, 4.0, 11.0]
    m = build(a).merge(build(b))
    check(m, a + b)
    one = build(a + b)
    assert m.count == one.count
    assert close(m.mean, one.mean) and close(m.variance(ddof=1), one.variance(ddof=1))


def test_merge_with_an_empty_stream_either_side():
    vals = [3, 5, 8, 13]
    check(build(vals).merge(RunningStats()), vals)
    check(RunningStats().merge(build(vals)), vals)
    both = RunningStats().merge(RunningStats())
    assert both.count == 0
    assert raises(ValueError, lambda: both.mean)


def test_merge_does_not_modify_either_input():
    a, b = build([1, 2, 3]), build([10, 20])
    before_a = (a.count, a.mean, a.variance())
    before_b = (b.count, b.mean, b.variance())
    m = a.merge(b)
    assert m is not a and m is not b
    assert (a.count, a.mean, a.variance()) == before_a
    assert (b.count, b.mean, b.variance()) == before_b


def test_merge_result_is_independent_of_its_inputs():
    a, b = build([1, 2, 3]), build([10, 20])
    m = a.merge(b)
    m.add(1000)
    assert a.count == 3 and b.count == 2
    assert close(a.mean, 2.0) and close(b.mean, 15.0)
    e = RunningStats()
    m2 = e.merge(a)
    m2.add(5)
    assert a.count == 3 and e.count == 0
    m3 = a.merge(e)
    m3.add(5)
    assert a.count == 3


def test_long_stream_is_fast_and_accurate():
    vals = [1e6 + (i * 7919 % 1000) / 10 for i in range(10000)]
    t0 = time.perf_counter()
    s = build(vals)
    s.variance(); s.std(ddof=1)
    elapsed = time.perf_counter() - t0
    assert elapsed < 2.0, elapsed
    check(s, vals)


def test_zero_values_raise_value_error():
    s = RunningStats()
    assert s.count == 0
    assert raises(ValueError, lambda: s.mean)
    assert raises(ValueError, lambda: s.variance())
    assert raises(ValueError, lambda: s.variance(ddof=1))
    assert raises(ValueError, lambda: s.std())
    assert raises(ValueError, lambda: s.std(ddof=1))


def test_sample_variance_needs_two_values():
    s = build([5])
    assert raises(ValueError, lambda: s.variance(ddof=1))
    assert raises(ValueError, lambda: s.std(ddof=1))
    s.add(7)
    assert close(s.variance(ddof=1), 2.0)


def test_bad_ddof_raises_value_error():
    s = build([1, 2, 3, 4])
    for bad in (2, -1, 0.5, None, "1", 3):
        assert raises(ValueError, lambda: s.variance(ddof=bad)), bad
        assert raises(ValueError, lambda: s.std(ddof=bad)), bad


def test_bad_inputs_raise_value_error_and_change_nothing():
    s = build([1, 2, 3])
    for bad in (float("nan"), float("inf"), float("-inf"), "3", None, [1], True, False):
        assert raises(ValueError, lambda: s.add(bad)), bad
    assert s.count == 3 and close(s.mean, 2.0) and close(s.variance(), 2 / 3)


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
