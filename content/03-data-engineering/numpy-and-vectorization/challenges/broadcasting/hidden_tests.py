import copy
import importlib.util
import os
import sys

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


def raises_value_error(fn):
    try:
        fn()
    except ValueError:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def reference_shape(shapes):
    """A different formulation: pad with ones, then look at each column as a set."""
    ndim = max((len(s) for s in shapes), default=0)
    padded = [(1,) * (ndim - len(s)) + tuple(s) for s in shapes]
    out = []
    for column in zip(*padded):
        sizes = set(column) - {1}
        if len(sizes) > 1:
            return None
        out.append(sizes.pop() if sizes else 1)
    return tuple(out)


SHAPES = [(), (0,), (1,), (2,), (3,), (1, 1), (1, 3), (2, 1), (2, 3), (0, 3), (3, 0), (2, 1, 3), (1, 2, 1)]


def check_shapes(shapes):
    want = reference_shape(shapes)
    if want is None:
        assert raises_value_error(lambda: broadcast_shape(*shapes)), shapes
    else:
        assert broadcast_shape(*shapes) == want, shapes


def test_all_pairs_and_some_triples():
    for a in SHAPES:
        for b in SHAPES:
            check_shapes([a, b])
    for a in SHAPES[::2]:
        for b in SHAPES[1::2]:
            for c in SHAPES[::3]:
                check_shapes([a, b, c])


def test_one_shape_stays():
    for s in SHAPES:
        assert broadcast_shape(s) == s


def test_three_way_message_names_every_shape():
    msg = message_of(lambda: broadcast_shape((2, 1), (1, 5), (7,)))
    assert msg is not None
    for text in ("(2, 1)", "(1, 5)", "(7,)"):
        assert text in msg, msg


def test_message_includes_shapes_after_the_conflict():
    msg = message_of(lambda: broadcast_shape((2,), (3,), (5, 1)))
    assert msg is not None and "(5, 1)" in msg, msg


def test_list_shapes_are_not_modified():
    short, long = [3], [2, 3]
    assert broadcast_shape(short, long) == (2, 3)
    assert short == [3] and long == [2, 3]


def test_bad_shapes():
    for bad in (3, None, (-1,), (2, 1.0), (True,), "ab"):
        assert raises_value_error(lambda: broadcast_shape(bad)), bad
        assert raises_value_error(lambda: broadcast_shape((1,), bad)), bad


def build(shape, start=0):
    if not shape:
        return start % 17
    return [build(shape[1:], start * 5 + i + 1) for i in range(shape[0])]


def item(x, shape, index):
    index = index[len(index) - len(shape):]
    for size, i in zip(shape, index):
        x = x[0 if size == 1 else i]
    return x


def expected(a, sa, b, sb, out, index=()):
    if len(index) == len(out):
        return item(a, sa, index) + item(b, sb, index)
    return [expected(a, sa, b, sb, out, index + (i,)) for i in range(out[len(index)])]


def lists_in(x):
    if isinstance(x, list):
        yield x
        for y in x:
            yield from lists_in(y)


def real_shape(s):
    """Nested lists cannot express dimensions after a 0."""
    return s[: s.index(0) + 1] if 0 in s else s


def test_add_every_pair_against_a_reference():
    for sa in SHAPES:
        for sb in SHAPES:
            ra, rb = real_shape(sa), real_shape(sb)
            a, b = build(ra, 1), build(rb, 2)
            a0, b0 = copy.deepcopy(a), copy.deepcopy(b)
            out = reference_shape([ra, rb])
            if out is None:
                msg = message_of(lambda: broadcast_add(a, b))
                assert msg is not None and str(ra) in msg and str(rb) in msg, (ra, rb, msg)
                continue
            got = broadcast_add(a, b)
            assert got == expected(a, ra, b, rb, out), (ra, rb, got)
            assert a == a0 and b == b0, (ra, rb)
            ids = [id(x) for x in lists_in(got)]
            assert len(ids) == len(set(ids)), ("shared lists inside result", ra, rb)
            inputs = {id(x) for x in lists_in(a)} | {id(x) for x in lists_in(b)}
            assert not inputs & set(ids), ("result shares a list with an input", ra, rb)


def test_adding_zero_still_copies():
    a = [[1, 2], [3, 4]]
    r = broadcast_add(a, 0)
    assert r == a and r is not a and r[0] is not a[0]
    r = broadcast_add(0, a)
    assert r == a and r is not a and r[1] is not a[1]


def test_types_follow_python_plus():
    assert type(broadcast_add(1, 2)) is int
    assert type(broadcast_add([1], [2])[0]) is int
    r = broadcast_add([1, 2.5], 1)
    assert r == [2, 3.5] and type(r[0]) is int


def test_ragged_deeper_levels_and_bad_leaves():
    for bad in ([1, [2]], [[1], 2], [[1, 2], [3]], [[[1], [2]], [[3]]], [[], [1]], [[1], []],
                [[1, 2], [3, "4"]], [[[1, 2]], [[3]]], [[[1], [2]], [[1, 2], [3, 4]]], [[1], [2], [3, 4]], [1, 2, [3]],
                [None], "12", None, True, [True], {1: 2}, [(1, 2)]):
        assert raises_value_error(lambda: broadcast_add(bad, 1)), bad
        assert raises_value_error(lambda: broadcast_add(1, bad)), bad


def test_add_does_not_pad_on_the_right():
    assert raises_value_error(lambda: broadcast_add([[1], [2], [3]], [[1], [2]]))
    assert raises_value_error(lambda: broadcast_add([[1, 2], [3, 4], [5, 6]], [1, 2, 3]))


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
