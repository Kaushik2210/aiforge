import importlib.util
import os
import sys

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
c_strides, flat_index = mod.c_strides, mod.flat_index
reshape_shape, transpose_view = mod.reshape_shape, mod.transpose_view


def raises_value_error(fn):
    try:
        fn()
    except ValueError:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def test_strides_in_elements_and_bytes():
    assert c_strides((2, 3, 4)) == (12, 4, 1)
    assert c_strides((2, 5), 4) == (20, 4)
    assert c_strides((7,), 8) == (8,)
    assert c_strides(()) == ()


def test_strides_of_an_empty_array_are_zero():
    assert c_strides((2, 0, 3), 4) == (0, 0, 0)


def test_flat_index():
    assert flat_index((1, 2), (3, 1)) == 5
    assert flat_index((1, 1, 1), (48, 16, 4)) == 68
    assert flat_index((2,), (-1,), offset=5) == 3
    assert flat_index((), (), 7) == 7
    assert raises_value_error(lambda: flat_index((1,), (3, 1)))


def test_reshape_plain_and_inferred():
    assert reshape_shape(6, (2, 3)) == (2, 3)
    assert reshape_shape(6, (-1,)) == (6,)
    assert reshape_shape(24, [2, -1, 3]) == (2, 4, 3)
    assert reshape_shape(1, ()) == ()


def test_reshape_errors():
    assert raises_value_error(lambda: reshape_shape(6, (4, 2)))
    assert raises_value_error(lambda: reshape_shape(6, (4, -1)))
    assert raises_value_error(lambda: reshape_shape(6, (-1, -1)))
    assert raises_value_error(lambda: reshape_shape(6, (-2, -3)))


def test_transpose_default_reverses():
    assert transpose_view((2, 3), (3, 1)) == ((3, 2), (1, 3))
    assert transpose_view((2, 3, 4), (12, 4, 1)) == ((4, 3, 2), (1, 4, 12))


def test_transpose_with_axes():
    assert transpose_view((2, 3, 4), (12, 4, 1), (1, 0, 2)) == ((3, 2, 4), (4, 12, 1))
    assert transpose_view((2, 3, 4), (12, 4, 1), (-1, 0, -2)) == ((4, 2, 3), (1, 12, 4))
    assert raises_value_error(lambda: transpose_view((2, 3), (3, 1), (0, 0)))


def test_view_reads_the_same_data():
    data = [0, 1, 2, 3, 4, 5]  # a 2 x 3 array
    shape, strides = transpose_view((2, 3), c_strides((2, 3)))
    got = [[data[flat_index((i, j), strides)] for j in range(shape[1])] for i in range(shape[0])]
    assert got == [[0, 3], [1, 4], [2, 5]]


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
