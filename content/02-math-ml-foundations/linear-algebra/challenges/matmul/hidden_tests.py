import copy
import importlib.util
import os
import sys
import time

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
matmul, transpose, matvec = mod.matmul, mod.transpose, mod.matvec


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def message_of(fn):
    try:
        fn()
    except ValueError as e:
        return str(e)
    return None


def make(rows, cols, seed):
    return [[((i * 7 + j * 13 + seed * 5) % 11) - 5 for j in range(cols)] for i in range(rows)]


def slow_reference(a, b):
    cols = list(zip(*b))
    return [[sum(x * y for x, y in zip(row, col)) for col in cols] for row in a]


def close(a, b, tol=1e-12):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def test_many_shapes_against_an_independent_reference():
    for m in (1, 2, 3, 5):
        for k in (1, 2, 4):
            for n in (1, 3, 6):
                a, b = make(m, k, m + k), make(k, n, n + 1)
                assert matmul(a, b) == slow_reference(a, b), (m, k, n)
                assert transpose(a) == [list(c) for c in zip(*a)]
                v = [x - 2 for x in range(k)]
                assert matvec(a, v) == [sum(x * y for x, y in zip(row, v)) for row in a]


def test_matrix_power_and_distributivity():
    a, b, c = make(4, 4, 1), make(4, 4, 2), make(4, 4, 3)
    bc = [[x + y for x, y in zip(r1, r2)] for r1, r2 in zip(b, c)]
    ab, ac = matmul(a, b), matmul(a, c)
    assert matmul(a, bc) == [[x + y for x, y in zip(r1, r2)] for r1, r2 in zip(ab, ac)]
    assert matmul(matmul(a, a), a) == matmul(a, matmul(a, a))


def test_floats_use_ordinary_arithmetic():
    r = matmul([[0.5, 1.5], [2.0, -1.0]], [[2.0, 0.25], [4.0, 8.0]])
    assert close(r[0][0], 7.0) and close(r[0][1], 12.125)
    assert close(r[1][0], 0.0) and close(r[1][1], -7.5)
    assert all(isinstance(x, float) for row in r for x in row)
    v = matvec([[0.1, 0.2], [0.3, 0.4]], [10.0, 20.0])
    assert close(v[0], 5.0) and close(v[1], 11.0)
    assert all(isinstance(x, float) for x in v)


def test_mixed_int_and_float_entries():
    r = matmul([[1, 2.5]], [[2], [4]])
    assert close(r[0][0], 12.0)


def test_negative_and_zero_entries():
    assert matmul([[0, 0], [0, 0]], [[1, 2], [3, 4]]) == [[0, 0], [0, 0]]
    assert matmul([[-1, 2], [3, -4]], [[-5, 6], [7, -8]]) == [[19, -22], [-43, 50]]


def test_error_messages_hold_the_shapes_for_several_cases():
    msg = message_of(lambda: matmul(make(5, 3, 1), make(2, 7, 1)))
    assert msg is not None and "(5, 3)" in msg and "(2, 7)" in msg
    msg = message_of(lambda: matmul([[1, 2, 3, 4]], [[1], [2]]))
    assert msg is not None and "(1, 4)" in msg and "(2, 1)" in msg
    msg = message_of(lambda: matvec(make(2, 5, 1), [1, 2, 3]))
    assert msg is not None and "(2, 5)" in msg and "(3,)" in msg


def test_mismatch_is_rejected_even_when_a_naive_zip_would_work():
    # zip() would silently cut the longer side short; the shapes must be rejected.
    assert raises(ValueError, lambda: matmul([[1, 2, 3]], [[1], [2]]))
    assert raises(ValueError, lambda: matmul([[1, 2]], [[1], [2], [3]]))
    assert raises(ValueError, lambda: matvec([[1, 2, 3]], [1, 2]))
    assert raises(ValueError, lambda: matvec([[1, 2]], [1, 2, 3]))


def test_a_vector_is_not_treated_as_a_row_vector():
    # (3, 2) matrix with a length-3 vector is NOT allowed: that would be v times m.
    assert raises(ValueError, lambda: matvec([[1, 2], [3, 4], [5, 6]], [1, 2, 3]))
    assert matvec([[1, 2, 3], [4, 5, 6]], [1, 1, 1]) == [6, 15]


def test_ragged_second_argument_and_ragged_first_row():
    assert raises(ValueError, lambda: matmul([[1, 2]], [[1], [2, 3]]))
    assert raises(ValueError, lambda: matmul([[1], [2, 3]], [[1]]))
    assert raises(ValueError, lambda: matmul([[1, 2]], [[]]))
    assert raises(ValueError, lambda: matvec([[1, 2], [3, 4, 5]], [1, 2]))
    assert raises(ValueError, lambda: matvec([[]], [1]))


def test_ragged_with_a_longer_later_row_is_rejected():
    assert raises(ValueError, lambda: transpose([[1], [2, 3]]))
    assert raises(ValueError, lambda: transpose([[1, 2], [3, 4], [5]]))


def test_nothing_is_modified_even_on_errors():
    a, b = [[1, 2, 3]], [[1, 2], [3, 4]]
    a0, b0 = copy.deepcopy(a), copy.deepcopy(b)
    raises(ValueError, lambda: matmul(a, b))
    assert a == a0 and b == b0
    m, v = [[1, 2], [3, 4]], [5, 6]
    m0, v0 = copy.deepcopy(m), list(v)
    r = matvec(m, v)
    r[0] = 999
    assert m == m0 and v == v0
    t = transpose(m)
    t[0][0] = -1
    assert m == m0


def test_transpose_is_its_own_inverse_and_returns_lists():
    m = make(3, 5, 9)
    t = transpose(m)
    assert type(t) is list and all(type(r) is list for r in t)
    assert transpose(t) == m
    assert transpose(t) is not m
    assert all(a is not b for a, b in zip(transpose(t), m))


def test_result_rows_never_share_storage_for_a_single_row_or_column():
    r = matmul([[1], [2], [3]], [[1, 1]])
    r[0][0] = 100
    assert r[1][0] == 2 and r[2][0] == 3
    t = transpose([[1, 2, 3]])
    t[0][0] = 100
    assert t[1][0] == 2 and t[2][0] == 3


def test_rows_with_the_same_content_in_the_input_are_handled():
    row = [1, 2]
    shared = [row, row]  # the same list object twice
    r = matmul(shared, [[1, 0], [0, 1]])
    r[0][0] = 50
    assert r[1] == [1, 2] and row == [1, 2]


def test_one_by_one_results_are_fresh_lists():
    m = [[7]]
    t = transpose(m)
    assert t == [[7]] and t is not m and t[0] is not m[0]
    t[0][0] = 0
    assert m == [[7]]
    p = matmul(m, m)
    assert p == [[49]] and p is not m and p[0] is not m[0]


def test_sixty_by_sixty_against_reference_and_identity_and_speed():
    a, b = make(60, 60, 3), make(60, 60, 4)
    ident = [[1 if i == j else 0 for j in range(60)] for i in range(60)]
    start = time.perf_counter()
    r = matmul(a, b)
    rt = transpose(r)
    mv = matvec(a, [x % 5 for x in range(60)])
    elapsed = time.perf_counter() - start
    assert r == slow_reference(a, b)
    assert rt == matmul(transpose(b), transpose(a))
    assert matmul(a, ident) == a and matmul(ident, a) == a
    assert mv == [sum(x * (j % 5) for j, x in enumerate(row)) for row in a]
    assert elapsed < 5.0, f"took {elapsed:.2f}s"


def test_non_square_big_case():
    a, b = make(40, 70, 1), make(70, 25, 2)
    r = matmul(a, b)
    assert len(r) == 40 and all(len(row) == 25 for row in r)
    assert r == slow_reference(a, b)


def test_a_ragged_row_in_the_middle_is_rejected():
    # Only the first and last rows agree here; every row must be checked.
    bad = [[1, 2], [3], [4, 5]]
    assert raises(ValueError, lambda: transpose(bad))
    assert raises(ValueError, lambda: matmul(bad, [[1], [2]]))
    assert raises(ValueError, lambda: matmul([[1, 2, 3]], [[1], [2, 3, 4], [5]]))
    assert raises(ValueError, lambda: matvec(bad, [1, 2]))
    assert raises(ValueError, lambda: matvec([[1, 2], [3, 4, 5], [6, 7]], [1, 2]))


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
