"""The bookkeeping behind NumPy views: strides, reshape and transpose.

An array is one flat block of memory plus a shape and strides. strides[k] says
how far to move in the block when index k goes up by one. (NumPy counts strides
in bytes. Use itemsize=1 to count in elements.)

c_strides(shape, itemsize=1) -> tuple
- Row-major (C order) strides: strides[k] = itemsize * (product of shape[k+1:]).
- The last stride is itemsize. The shape () gives ().
- If ANY size in shape is 0, every stride is 0. (That is what np.zeros
  reported in NumPy 2.5.5; empty arrays made other ways can differ.)
- shape is a tuple or list of ints >= 0.

flat_index(index, strides, offset=0) -> int
- offset + index[0]*strides[0] + index[1]*strides[1] + ...
- No bounds checking and no wrapping of negative numbers: use the values as
  given (strides may be negative, as in a reversed view).
- If len(index) != len(strides), raise ValueError.
- () and () give offset.

reshape_shape(size, new_shape) -> tuple
- size is the number of elements (an int >= 0). new_shape is a tuple or list of
  ints. Return the new shape as a tuple, with at most one -1 replaced by the
  size that makes the product equal to size.
- Raise ValueError if: there is more than one -1; there is a negative number
  other than -1 (this is stricter than NumPy); without -1 the product of
  new_shape is not size (the product of () is 1); with -1 the product of the
  other sizes is 0, or does not divide size exactly.

transpose_view(shape, strides, axes=None) -> (new_shape, new_strides)
- Both results are tuples. No data is moved: only the order of the sizes and
  strides changes.
- axes=None reverses the order. Otherwise new axis k is old axis axes[k].
- A negative axis counts from the end (-1 is the last axis).
- Raise ValueError if len(shape) != len(strides), or if axes does not name every
  axis exactly once (wrong length, out of range, or repeated).

None of these functions modifies its arguments.
"""


def c_strides(shape, itemsize=1):
    # TODO: walk the shape from right to left.
    raise NotImplementedError


def flat_index(index, strides, offset=0):
    # TODO: check the lengths, then add up.
    raise NotImplementedError


def reshape_shape(size, new_shape):
    # TODO: count the -1s, reject bad values, then solve for the missing size.
    raise NotImplementedError


def transpose_view(shape, strides, axes=None):
    # TODO: normalise axes, check it is a permutation, then reorder both tuples.
    raise NotImplementedError
