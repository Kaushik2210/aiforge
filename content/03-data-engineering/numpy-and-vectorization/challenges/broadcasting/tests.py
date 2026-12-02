import copy
import importlib.util
import os
import sys

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
broadcast_shape, broadcast_add = mod.broadcast_shape, mod.broadcast_add


def message_of(fn):
    try:
        fn()
    except ValueError as e:
        return str(e)
    return None


def test_equal_shapes_and_scalar():
    assert broadcast_shape((2, 3), (2, 3)) == (2, 3)
    assert broadcast_shape((2, 3), ()) == (2, 3)
    assert broadcast_shape((), ()) == ()


def test_trailing_alignment_and_ones():
    assert broadcast_shape((4, 3), (3,)) == (4, 3)
    assert broadcast_shape((8, 1, 6, 1), (7, 1, 5)) == (8, 7, 6, 5)
    assert broadcast_shape((3,), (3, 1)) == (3, 3)


def test_many_shapes_and_none():
    assert broadcast_shape((5, 1), (1, 6), (6,), ()) == (5, 6)
    assert broadcast_shape() == ()
    assert broadcast_shape([2, 1]) == (2, 1)
    assert type(broadcast_shape([2, 1])) is tuple


def test_size_zero():
    assert broadcast_shape((0,), (1,)) == (0,)
    assert broadcast_shape((2, 1), (0,)) == (2, 0)
    assert message_of(lambda: broadcast_shape((0,), (3,))) is not None


def test_incompatible_message_names_the_shapes():
    msg = message_of(lambda: broadcast_shape((4, 3), (4,)))
    assert msg is not None, "expected ValueError"
    assert "(4, 3)" in msg and "(4,)" in msg


def test_add_numbers_and_lists():
    assert broadcast_add(2, 3) == 5
    assert broadcast_add([1, 2, 3], 10) == [11, 12, 13]
    assert broadcast_add(10, [[1], [2]]) == [[11], [12]]


def test_add_row_to_each_row():
    a = [[0, 0, 0], [10, 10, 10]]
    assert broadcast_add(a, [1, 2, 3]) == [[1, 2, 3], [11, 12, 13]]


def test_add_column_and_row_stretches_both():
    assert broadcast_add([[0], [10], [20]], [1, 2]) == [[1, 2], [11, 12], [21, 22]]


def test_add_empty():
    assert broadcast_add([], 5) == []
    assert broadcast_add([], [[1], [2]]) == [[], []]


def test_add_errors():
    msg = message_of(lambda: broadcast_add([[1, 2, 3]] * 4, [1, 2, 3, 4]))
    assert msg is not None and "(4, 3)" in msg and "(4,)" in msg
    assert message_of(lambda: broadcast_add([[1], [2, 3]], 1)) is not None
    assert message_of(lambda: broadcast_add((1, 2), 1)) is not None


def test_add_does_not_modify_or_share():
    a, b = [[1], [2]], [10, 20]
    a0, b0 = copy.deepcopy(a), list(b)
    r = broadcast_add(a, b)
    assert a == a0 and b == b0
    assert r == [[11, 21], [12, 22]] and r[0] is not r[1]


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
