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
    """A deterministic integer matrix with small entries."""
    return [[((i * 7 + j * 13 + seed * 5) % 11) - 5 for j in range(cols)] for i in range(rows)]


def slow_reference(a, b):
    """An independent way to multiply: dot rows of a with columns of b (via zip)."""
    cols = list(zip(*b))
    return [[sum(x * y for x, y in zip(row, col)) for col in cols] for row in a]



def test_small_exact_product():
    assert matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]


def test_non_square_shapes():
    a = [[1, 2, 3], [4, 5, 6]]          # (2, 3)
    b = [[7, 8], [9, 10], [11, 12]]     # (3, 2)
    assert matmul(a, b) == [[58, 64], [139, 154]]
    assert matmul(b, a) == [[39, 54, 69], [49, 68, 87], [59, 82, 105]]


def test_one_by_one_and_row_times_column():
    assert matmul([[3]], [[4]]) == [[12]]
    assert matmul([[1, 2, 3]], [[4], [5], [6]]) == [[32]]
    assert matmul([[4], [5], [6]], [[1, 2, 3]]) == [[4, 8, 12], [5, 10, 15], [6, 12, 18]]


def test_identity_leaves_a_matrix_alone():
    a = [[2, -1, 0], [5, 3, 7]]
    assert matmul(a, [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) == a
    assert matmul([[1, 0], [0, 1]], a) == a


def test_multiplication_is_not_commutative():
    a = [[1, 2], [3, 4]]
    b = [[0, 1], [1, 0]]
    assert matmul(a, b) == [[2, 1], [4, 3]]
    assert matmul(b, a) == [[3, 4], [1, 2]]


def test_associativity():
    a, b, c = make(3, 4, 1), make(4, 2, 2), make(2, 5, 3)
    assert matmul(a, matmul(b, c)) == matmul(matmul(a, b), c)


def test_transpose_basic():
    assert transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert transpose([[1, 2, 3]]) == [[1], [2], [3]]
    assert transpose([[7]]) == [[7]]


def test_transpose_of_a_product_swaps_the_order():
    a, b = make(3, 4, 4), make(4, 2, 5)
    assert transpose(matmul(a, b)) == matmul(transpose(b), transpose(a))


def test_matvec_basic():
    assert matvec([[1, 2], [3, 4]], [5, 6]) == [17, 39]
    assert matvec([[1, 2, 3], [4, 5, 6]], [1, 0, -1]) == [-2, -2]
    assert matvec([[2]], [5]) == [10]


def test_matvec_agrees_with_matmul_on_a_column():
    m, v = make(4, 3, 6), [2, -1, 3]
    assert matvec(m, v) == [row[0] for row in matmul(m, [[x] for x in v])]


def test_inner_dimension_mismatch_raises_value_error_with_both_shapes():
    msg = message_of(lambda: matmul([[1, 2, 3], [4, 5, 6]], [[1, 2], [3, 4], [5, 6], [7, 8]]))
    assert msg is not None, "expected ValueError"
    assert "(2, 3)" in msg and "(4, 2)" in msg
    assert message_of(lambda: matmul([[1, 2]], [[1], [2], [3]])) is not None


def test_matvec_length_mismatch_raises_value_error():
    msg = message_of(lambda: matvec([[1, 2], [3, 4], [5, 6]], [1, 2, 3, 4]))
    assert msg is not None
    assert "(3, 2)" in msg and "(4,)" in msg


def test_empty_and_ragged_raise_value_error():
    assert raises(ValueError, lambda: matmul([], [[1]]))
    assert raises(ValueError, lambda: matmul([[1]], []))
    assert raises(ValueError, lambda: matmul([[]], [[1]]))
    assert raises(ValueError, lambda: matmul([[1, 2], [3]], [[1], [2]]))
    assert raises(ValueError, lambda: transpose([]))
    assert raises(ValueError, lambda: transpose([[]]))
    assert raises(ValueError, lambda: transpose([[1, 2], [3]]))
    assert raises(ValueError, lambda: matvec([], [1]))
    assert raises(ValueError, lambda: matvec([[1, 2], [3]], [1, 2]))
    assert raises(ValueError, lambda: matvec([[1, 2]], []))


def test_inputs_are_never_modified():
    a, b, v = make(3, 3, 7), make(3, 3, 8), [1, 2, 3]
    a0, b0, v0 = copy.deepcopy(a), copy.deepcopy(b), list(v)
    matmul(a, b)
    transpose(a)
    matvec(a, v)
    assert a == a0 and b == b0 and v == v0


def test_result_rows_are_new_and_distinct_lists():
    a, b = [[1, 0], [0, 1]], [[5, 6], [7, 8]]
    r = matmul(a, b)
    assert r == b
    assert r is not a and r is not b
    assert all(r[i] is not b[i] and r[i] is not a[i] for i in range(2))
    assert r[0] is not r[1]
    r[0][0] = 99
    assert r[1][0] == 7 and b[0][0] == 5
    t = transpose([[1, 2], [3, 4]])
    assert t[0] is not t[1]
    t[0][0] = 99
    assert t[1][0] == 2
    assert isinstance(t, list) and all(isinstance(row, list) for row in t)


def test_ints_stay_ints():
    r = matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]])
    assert all(type(x) is int for row in r for x in row)
    assert all(type(x) is int for x in matvec([[1, 2], [3, 4]], [5, 6]))


def test_sixty_by_sixty_is_correct_and_fast():
    a, b = make(60, 60, 1), make(60, 60, 2)
    start = time.perf_counter()
    r = matmul(a, b)
    elapsed = time.perf_counter() - start
    assert r == slow_reference(a, b)
    assert elapsed < 3.0, f"60x60 took {elapsed:.2f}s; use three plain loops"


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

