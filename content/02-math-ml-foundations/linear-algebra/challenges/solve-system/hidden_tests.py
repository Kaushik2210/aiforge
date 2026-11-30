import copy
import importlib.util
import os
import sys
from fractions import Fraction

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
solve = mod.solve


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def residual(a, b, x):
    worst = Fraction(0)
    for row, rhs in zip(a, b):
        s = sum(Fraction(r) * Fraction(v) for r, v in zip(row, x)) - Fraction(rhs)
        worst = max(worst, abs(s))
    return float(worst)


def exact_solve(a, b):
    n = len(a)
    m = [[Fraction(v) for v in row] + [Fraction(rhs)] for row, rhs in zip(a, b)]
    for c in range(n):
        p = next(i for i in range(c, n) if m[i][c] != 0)
        m[c], m[p] = m[p], m[c]
        m[c] = [v / m[c][c] for v in m[c]]
        for i in range(n):
            if i != c and m[i][c] != 0:
                f = m[i][c]
                m[i] = [vi - f * vc for vi, vc in zip(m[i], m[c])]
    return [m[i][n] for i in range(n)]


def check(a, b, tol_residual=1e-9, tol_x=1e-6):
    a0, b0 = copy.deepcopy(a), copy.deepcopy(b)
    x = solve(a, b)
    assert a == a0 and b == b0, "inputs were modified"
    assert isinstance(x, list) and len(x) == len(b)
    assert all(type(v) is float for v in x), "x must be a list of floats"
    assert residual(a0, b0, x) <= tol_residual, f"residual {residual(a0, b0, x)}"
    ex = exact_solve(a0, b0)
    for got, want in zip(x, ex):
        assert abs(got - float(want)) <= tol_x * max(1.0, abs(float(want))), (got, float(want))
    return x


class Lcg:
    """A tiny deterministic random source (no random module needed)."""

    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s * 1103515245 + 12345) % (2 ** 31)
        return self.s

    def small(self):
        return (self.next() >> 8) % 19 - 9


def random_system(n, seed, diag_boost=0):
    g = Lcg(seed)
    a = [[g.small() for _ in range(n)] for _ in range(n)]
    for i in range(n):
        a[i][i] += diag_boost
    b = [g.small() for _ in range(n)]
    return a, b


def test_many_random_systems_match_exact_fractions():
    done = 0
    for n in (2, 3, 4, 5, 6, 8):
        for seed in range(1, 13):
            a, b = random_system(n, seed * 31 + n)
            try:
                ex = exact_solve(a, b)
            except StopIteration:
                continue  # exactly singular, skip
            x = solve(a, b)
            assert residual(a, b, x) <= 1e-8
            for got, want in zip(x, ex):
                assert abs(got - float(want)) <= 1e-6 * max(1.0, abs(float(want))), (n, seed)
            done += 1
    assert done >= 40, done


def test_zeros_on_the_diagonal_of_larger_systems():
    for n in (3, 4, 6):
        a = [[(1 if j == (i + 1) % n else 0) + (2 if j == (i + 2) % n else 0) for j in range(n)] for i in range(n)]
        b = [i + 1 for i in range(n)]
        try:
            exact_solve(a, b)
        except StopIteration:
            continue
        check(a, b, tol_residual=1e-10, tol_x=1e-10)
    check([[0, 0, 1], [0, 1, 0], [1, 0, 0]], [1, 2, 3], tol_residual=1e-12, tol_x=1e-12)


def test_wide_range_of_scales():
    check([[1000, 1], [1, 0.002]], [1001, 1.002], tol_residual=1e-9, tol_x=1e-6)
    check([[1e6, 2e6], [3e6, 5e6]], [3e6, 8e6], tol_residual=1e-6, tol_x=1e-9)


def test_hilbert_matrix_of_size_six_is_valid_but_hard():
    n = 6
    af = [[1.0 / (i + j + 1) for j in range(n)] for i in range(n)]
    b = [1.0] * n
    x = solve(af, b)
    ex = exact_solve(af, b)
    for got, want in zip(x, ex):
        assert abs(got - float(want)) <= 1e-5 * max(1.0, abs(float(want)))
    assert residual(af, b, x) < 1e-6


def test_pivot_sizes_around_the_cutoff():
    x = solve([[1e-9]], [1.0])
    assert abs(x[0] - 1e9) <= 1e9 * 1e-9
    assert raises(ValueError, lambda: solve([[1e-13]], [1.0]))
    assert raises(ValueError, lambda: solve([[-1e-13]], [1.0]))
    assert raises(ValueError, lambda: solve([[1, 0], [0, 1e-13]], [1, 1]))
    assert raises(ValueError, lambda: solve([[1e-13, 0], [0, 1]], [1, 1]))


def test_cutoff_is_absolute_not_relative():
    # Big entries everywhere, but still a valid system (pivots are large).
    check([[1e9, 2e9], [3e9, 5e9]], [3e9, 8e9], tol_residual=1e-4, tol_x=1e-8)
    # A tiny but not-too-tiny scale is still solvable: pivot 1e-9 is above 1e-12.
    x = check([[1e-9, 0], [0, 2e-9]], [1e-9, 4e-9], tol_residual=1e-20, tol_x=1e-9)
    assert abs(x[0] - 1.0) < 1e-9 and abs(x[1] - 2.0) < 1e-9
    # A huge entry elsewhere must not raise the cutoff: 1e-9 is still above 1e-12.
    x = solve([[1e6, 0], [0, 1e-9]], [1e6, 1e-9])
    assert abs(x[0] - 1.0) < 1e-9 and abs(x[1] - 1.0) < 1e-9


def test_singular_detected_after_elimination_in_a_later_column():
    assert raises(ValueError, lambda: solve([[1, 2, 3], [2, 4, 6], [1, 0, 1]], [1, 2, 3]))
    assert raises(ValueError, lambda: solve([[1, 1, 1], [1, 2, 3], [2, 3, 4]], [1, 2, 3]))
    assert raises(ValueError, lambda: solve([[0, 1], [0, 2]], [1, 1]))
    assert raises(ValueError, lambda: solve([[1, 2, 3], [0, 0, 0], [4, 5, 6]], [1, 2, 3]))


def test_singular_error_is_a_value_error_not_zero_division():
    try:
        solve([[0, 0], [0, 0]], [1, 1])
    except ValueError:
        return
    except Exception as e:  # noqa: BLE001
        raise AssertionError(f"wrong exception type {type(e).__name__}")
    raise AssertionError("no error raised")


def test_pivot_search_covers_the_whole_remaining_column():
    check([[1, 2, 3], [4, 5, 6], [10, 8, 9]], [1, 2, 3], tol_residual=1e-12, tol_x=1e-10)
    check([[10, 1, 0], [1, 0.1, 5], [2, 5, 1]], [1, 2, 3], tol_residual=1e-12, tol_x=1e-10)


def test_largest_entry_negative_pivot():
    check([[2, 1, 3], [-8, 2, 1], [1, 7, -2]], [1, 2, 3], tol_residual=1e-12, tol_x=1e-10)
    check([[1e-6, 1], [-1, 1]], [1, 2], tol_residual=1e-12, tol_x=1e-10)


def test_accuracy_beyond_six_decimals():
    a = [[3, 7, 1], [2, -5, 4], [8, 1, -6]]
    x = check(a, [1, 2, 3], tol_residual=1e-12, tol_x=1e-12)
    assert any(abs(v - round(v, 6)) > 1e-9 for v in x)


def test_floats_and_ints_mixed():
    check([[0.5, 1], [2, 4.5]], [3, 7], tol_residual=1e-12, tol_x=1e-12)
    check([[2, 0], [0, 3]], [4.5, 6], tol_residual=1e-12, tol_x=1e-12)


def test_errors_for_shapes_with_extra_or_missing_columns():
    assert raises(ValueError, lambda: solve([[1, 2, 3], [4, 5, 6], [7, 8, 10]], [1, 2]))
    assert raises(ValueError, lambda: solve([[1, 2], [3, 4], [5, 6]], [1, 2]))
    assert raises(ValueError, lambda: solve([[1, 2, 3], [4, 5, 6]], [1, 2, 3]))
    assert raises(ValueError, lambda: solve([[1, 2], [3, 4, 5]], [1, 2]))
    assert raises(ValueError, lambda: solve([[1], [2]], [1, 2]))
    assert raises(ValueError, lambda: solve([[1, 2]], [1]))
    assert raises(ValueError, lambda: solve([[]], []))
    assert raises(ValueError, lambda: solve([[1]], []))


def test_inputs_survive_every_path():
    cases = [
        ([[0, 1], [1, 0]], [1, 2]),
        ([[2, 1], [1, 3]], [5, 10]),
        ([[4]], [8]),
        ([[1, 2], [3, 6]], [1, 2]),  # singular
    ]
    for a, b in cases:
        a0, b0 = copy.deepcopy(a), copy.deepcopy(b)
        try:
            solve(a, b)
        except ValueError:
            pass
        assert a == a0 and b == b0


def test_the_result_does_not_alias_the_input():
    b = [3.0, 4.0]
    x = solve([[1, 0], [0, 1]], b)
    assert x == [3.0, 4.0] and x is not b
    x[0] = 99.0
    assert b == [3.0, 4.0]


def test_a_forty_by_forty_diagonally_dominant_system():
    n = 40
    a, b = random_system(n, 7, diag_boost=60)
    x = solve(a, b)
    assert residual(a, b, x) < 1e-9
    ex = exact_solve(a, b)
    assert max(abs(g - float(w)) for g, w in zip(x, ex)) < 1e-9


def test_a_ragged_row_in_the_middle_is_rejected():
    assert raises(ValueError, lambda: solve([[1, 2, 3], [4, 5], [7, 8, 10]], [1, 2, 3]))
    assert raises(ValueError, lambda: solve([[1, 2, 3], [4, 5, 6, 7], [7, 8, 10]], [1, 2, 3]))


def test_a_pivot_of_exactly_the_cutoff_is_not_singular():
    # The rule is "smaller than 1e-12", so a pivot equal to 1e-12 is accepted.
    x = solve([[1e-12]], [1.0])
    assert abs(x[0] - 1e12) <= 1e12 * 1e-9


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
