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
    """Largest |A x - b| entry, computed with exact fractions from the floats."""
    worst = Fraction(0)
    for row, rhs in zip(a, b):
        s = sum(Fraction(r) * Fraction(v) for r, v in zip(row, x)) - Fraction(rhs)
        worst = max(worst, abs(s))
    return float(worst)


def exact_solve(a, b):
    """An independent exact solver: Gauss-Jordan on Fractions (first non-zero pivot)."""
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



def test_one_by_one():
    assert check([[4]], [8]) == [2.0]
    assert check([[-0.5]], [3]) == [-6.0]


def test_two_by_two():
    x = check([[2, 1], [1, 3]], [5, 10])
    assert abs(x[0] - 1.0) < 1e-12 and abs(x[1] - 3.0) < 1e-12


def test_three_by_three_with_known_answer():
    x = check([[2, 1, -1], [-3, -1, 2], [-2, 1, 2]], [8, -11, -3])
    for got, want in zip(x, [2.0, 3.0, -1.0]):
        assert abs(got - want) < 1e-12


def test_identity_returns_b_as_floats():
    assert check([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [3, -4, 5]) == [3.0, -4.0, 5.0]


def test_zero_on_the_diagonal_needs_pivoting():
    x = check([[0, 1], [1, 0]], [3, 4])
    assert x == [4.0, 3.0]
    x = check([[0, 2, 1], [1, 1, 1], [2, 1, 0]], [4, 3, 4])
    assert max(abs(v - w) for v, w in zip(x, [1.0, 2.0, 0.0])) < 1e-12


def test_small_pivot_must_not_be_used():
    # Without pivoting the 1e-10 pivot ruins the second unknown's digits.
    check([[1e-10, 1], [1, 1]], [1, 2], tol_residual=1e-12, tol_x=1e-12)


def test_negative_pivot_choice_uses_absolute_value():
    check([[1, 2, 3], [-9, 1, 4], [2, -1, 5]], [1, 2, 3], tol_residual=1e-12, tol_x=1e-12)


def test_rows_must_be_swapped_with_the_right_hand_side():
    x = check([[0, 3, 1], [4, 1, 0], [1, 0, 5]], [10, 20, 30])
    assert len(x) == 3


def test_near_singular_but_valid_matrix_is_solved():
    a = [[1, 1], [1, 1 + 1e-9]]
    x = check(a, [2, 2 + 1e-9], tol_residual=1e-9, tol_x=1e-5)
    assert abs(x[0] - 1.0) < 1e-4 and abs(x[1] - 1.0) < 1e-4


def test_singular_matrices_raise_value_error():
    assert raises(ValueError, lambda: solve([[1, 2], [2, 4]], [1, 2]))
    assert raises(ValueError, lambda: solve([[0, 0], [0, 0]], [0, 0]))
    assert raises(ValueError, lambda: solve([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3]))
    assert raises(ValueError, lambda: solve([[0]], [1]))


def test_small_pivot_below_the_cutoff_is_singular():
    assert raises(ValueError, lambda: solve([[1, 1], [1, 1 + 1e-13]], [2, 2]))
    assert raises(ValueError, lambda: solve([[1e-13]], [1]))


def test_shape_errors_raise_value_error():
    assert raises(ValueError, lambda: solve([], []))
    assert raises(ValueError, lambda: solve([[1, 2, 3], [4, 5, 6]], [1, 2]))
    assert raises(ValueError, lambda: solve([[1, 2], [3, 4], [5, 6]], [1, 2, 3]))
    assert raises(ValueError, lambda: solve([[1, 2], [3]], [1, 2]))
    assert raises(ValueError, lambda: solve([[1, 2], [3, 4]], [1, 2, 3]))
    assert raises(ValueError, lambda: solve([[1, 2], [3, 4]], [1]))


def test_inputs_are_not_modified_even_when_pivoting():
    a, b = [[0, 1, 2], [3, 4, 5], [6, 7, 9]], [1, 2, 3]
    a0, b0 = copy.deepcopy(a), copy.deepcopy(b)
    solve(a, b)
    assert a == a0 and b == b0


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

