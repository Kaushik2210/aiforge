"""NumPy's broadcasting rule, written by hand. See starter.py for the contract."""


def _check_shape(shape):
    if not isinstance(shape, (tuple, list)):
        raise ValueError(f"not a shape: {shape!r}")
    for n in shape:
        if type(n) is not int or n < 0:
            raise ValueError(f"not a shape: {shape!r}")
    return tuple(shape)


def broadcast_shape(*shapes):
    checked = [_check_shape(s) for s in shapes]
    ndim = max((len(s) for s in checked), default=0)
    result = [1] * ndim
    for shape in checked:
        for i, n in enumerate(shape, ndim - len(shape)):
            if n == 1:
                continue
            if result[i] != 1 and result[i] != n:
                names = " and ".join(str(s) for s in checked)
                raise ValueError(f"shapes cannot be broadcast together: {names}")
            result[i] = n
    return tuple(result)


def _shape_of(x):
    if type(x) in (int, float):
        return ()
    if not isinstance(x, list):
        raise ValueError(f"not a number or a list: {x!r}")
    if not x:
        return (0,)
    first = _shape_of(x[0])
    for item in x[1:]:
        if _shape_of(item) != first:
            raise ValueError("ragged nested list")
    return (len(x),) + first


def _pick(x, shape, i, ndim_left):
    """The part of x used at position i of the next result dimension."""
    if len(shape) < ndim_left:  # x has no such dimension: reuse all of it
        return x, shape
    return x[0 if shape[0] == 1 else i], shape[1:]


def _build(a, shape_a, b, shape_b, out):
    if not out:
        return a + b
    result = []
    for i in range(out[0]):
        ai, sa = _pick(a, shape_a, i, len(out))
        bi, sb = _pick(b, shape_b, i, len(out))
        result.append(_build(ai, sa, bi, sb, out[1:]))
    return result


def broadcast_add(a, b):
    shape_a, shape_b = _shape_of(a), _shape_of(b)
    broadcast_shape(shape_a, shape_b)
    def add(x, y):
        if isinstance(x, list) and isinstance(y, list):
            return [add(i, j) for i, j in zip(x, y)]
        if isinstance(x, list):
            return [add(i, y) for i in x]
        if isinstance(y, list):
            return [add(x, j) for j in y]
        return x + y
    return add(a, b)
