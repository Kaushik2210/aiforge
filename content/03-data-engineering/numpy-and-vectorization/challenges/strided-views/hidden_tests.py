import importlib.util
import itertools
import os
import sys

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


def product(xs):
    result = 1
    for x in xs:
        result *= x
    return result


SHAPES = [(), (1,), (5,), (2, 3), (3, 1, 2), (1, 4, 1), (2, 3, 4, 5), (0,), (0, 3), (3, 0), (2, 0, 4)]


def test_strides_walk_the_flat_block_in_order():
    for shape in SHAPES:
        for itemsize in (1, 4, 8):
            strides = c_strides(shape, itemsize)
            assert type(strides) is tuple and len(strides) == len(shape), shape
            if 0 in shape:
                assert strides == (0,) * len(shape), (shape, strides)
                continue
            offsets = [flat_index(i, strides) for i in itertools.product(*map(range, shape))]
            assert offsets == [k * itemsize for k in range(product(shape))], (shape, strides)


def test_strides_accept_lists_and_do_not_modify():
    shape = [2, 3]
    assert c_strides(shape) == (3, 1)
    assert shape == [2, 3]


def test_flat_index_offset_negative_and_lengths():
    assert flat_index((0, 0), (3, 1), 10) == 10
    assert flat_index((-1,), (4,)) == -4
    assert flat_index([1, 2], [-3, 1], 3) == 2
    assert flat_index((9, 9), (3, 1)) == 36
    assert raises_value_error(lambda: flat_index((1, 2, 3), (3, 1)))
    assert raises_value_error(lambda: flat_index((), (1,)))


def check_reshape(size, shape):
    ok = shape.count(-1) <= 1 and all(n >= -1 for n in shape)
    known = product(n for n in shape if n != -1)
    if ok and -1 in shape:
        ok = known != 0 and size % known == 0
    elif ok:
        ok = known == size
    if ok:
        want = tuple(size // known if n == -1 else n for n in shape)
        got = reshape_shape(size, shape)
        assert got == want and type(got) is tuple, (size, shape, got)
    else:
        assert raises_value_error(lambda: reshape_shape(size, shape)), (size, shape)


def test_reshape_exhaustive_small_cases():
    values = (-2, -1, 0, 1, 2, 3)
    for size in (0, 1, 2, 4, 6):
        for length in range(4):
            for shape in itertools.product(values, repeat=length):
                check_reshape(size, shape)


def test_reshape_big_and_list_input():
    new = [-1, 8]
    assert reshape_shape(10**12, new) == (125 * 10**9, 8)
    assert new == [-1, 8]
    assert type(reshape_shape(10**12, new)[0]) is int
    assert reshape_shape(6, [3, 2]) == (3, 2) and type(reshape_shape(6, [3, 2])) is tuple


def test_transpose_every_permutation_and_negative_forms():
    shape = (2, 3, 4, 5)
    strides = c_strides(shape, 2)
    for order in itertools.permutations(range(4)):
        want = tuple(shape[a] for a in order), tuple(strides[a] for a in order)
        assert transpose_view(shape, strides, order) == want, order
        assert transpose_view(shape, strides, [a - 4 for a in order]) == want, order


def test_transpose_keeps_the_given_strides():
    assert transpose_view((2, 3), (-3, 7)) == ((3, 2), (7, -3))
    assert transpose_view((), ()) == ((), ())
    assert transpose_view((), (), ()) == ((), ())
    assert transpose_view((4,), (8,)) == ((4,), (8,))
    shape, strides, axes = [2, 3], [3, 1], [1, 0]
    got = transpose_view(shape, strides, axes)
    assert got == ((3, 2), (1, 3)) and type(got[0]) is tuple and type(got[1]) is tuple
    assert (shape, strides, axes) == ([2, 3], [3, 1], [1, 0])


def test_transpose_leaves_negative_axes_alone_and_returns_tuples():
    axes = [-1, -2]
    assert transpose_view((2, 3), (3, 1), axes) == ((3, 2), (1, 3))
    assert axes == [-1, -2]
    got = transpose_view([4], [8])
    assert got == ((4,), (8,)) and type(got[0]) is tuple and type(got[1]) is tuple


def test_transpose_errors():
    s, t = (2, 3, 4), (12, 4, 1)
    for bad in ((0, 1), (0, 1, 2, 0), (0, 1, 1), (0, 1, -2), (0, 1, 3), (0, 1, -4), (), (1, 2, 4)):
        assert raises_value_error(lambda: transpose_view(s, t, bad)), bad
    assert raises_value_error(lambda: transpose_view((2, 3), (3,)))
    assert raises_value_error(lambda: transpose_view((2,), (3, 1)))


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
