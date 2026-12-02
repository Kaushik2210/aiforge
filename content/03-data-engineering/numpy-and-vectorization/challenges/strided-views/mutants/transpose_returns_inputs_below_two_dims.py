"""Mutant: 0-D and 1-D inputs are handed back as given, not as new tuples."""


def c_strides(shape, itemsize=1):
    shape = tuple(shape)
    if 0 in shape:
        return (0,) * len(shape)
    strides = []
    step = itemsize
    for n in reversed(shape):
        strides.append(step)
        step *= n
    return tuple(reversed(strides))


def flat_index(index, strides, offset=0):
    if len(index) != len(strides):
        raise ValueError(f"index {tuple(index)} does not match strides {tuple(strides)}")
    return offset + sum(i * s for i, s in zip(index, strides))


def _product(sizes):
    result = 1
    for n in sizes:
        result *= n
    return result


def reshape_shape(size, new_shape):
    shape = tuple(new_shape)
    if shape.count(-1) > 1:
        raise ValueError("only one dimension can be -1")
    if any(n < -1 for n in shape):
        raise ValueError(f"negative size in {shape}")
    if -1 in shape:
        known = _product(n for n in shape if n != -1)
        if known == 0 or size % known != 0:
            raise ValueError(f"cannot reshape size {size} into {shape}")
        return tuple(size // known if n == -1 else n for n in shape)
    if _product(shape) != size:
        raise ValueError(f"cannot reshape size {size} into {shape}")
    return shape


def transpose_view(shape, strides, axes=None):
    ndim = len(shape)
    if len(strides) != ndim:
        raise ValueError("shape and strides differ in length")
    if ndim < 2 and axes is None:
        return shape, strides
    if axes is None:
        order = list(range(ndim - 1, -1, -1))
    else:
        if len(axes) != ndim or any(not -ndim <= a < ndim for a in axes):
            raise ValueError(f"bad axes {axes}")
        order = [a % ndim for a in axes]
        if len(set(order)) != ndim:
            raise ValueError(f"repeated axis in {axes}")
    return tuple(shape[a] for a in order), tuple(strides[a] for a in order)
