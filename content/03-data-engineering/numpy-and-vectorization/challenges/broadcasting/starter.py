"""NumPy's broadcasting rule, written by hand (no NumPy here).

broadcast_shape(*shapes) -> tuple
- Each shape is a tuple or list of ints >= 0. () is the shape of a single number.
  Anything else (a bare int, a negative size, a float or bool size) raises
  ValueError.
- Line the shapes up at their LAST dimension. A shape with fewer dimensions
  counts as having size 1 in the missing places on the left.
- At each position, all the sizes that are not 1 must be equal. The result size
  is that value (it may be 0), or 1 if every size there is 1.
- If they are not compatible, raise ValueError. The message must contain EVERY
  input shape written as a tuple, for example (4, 3) and (4,).
- Any number of shapes is allowed. No shapes at all give ().
- Always return a tuple. Never modify a shape you were given.

broadcast_add(a, b)
- a and b are each a number (int or float, not bool) or a rectangular nested
  list of numbers. Rectangular means all items at the same depth have the same
  shape. The shape of a number is (), and the shape of [] is (0,).
  The shape of [[], []] is (2, 0).
- Ragged lists (such as [[1], [2, 3]] or [1, [2]]) and any other type (tuple,
  str, None, bool) raise ValueError.
- The two shapes are broadcast by the rule above. If they are not compatible,
  raise ValueError whose message contains BOTH shapes written as tuples.
- Return a new nested list of the broadcast shape (two numbers give a number).
  Add with ordinary Python +, so int + int stays int.
- Never modify a or b. No list in the result is the same object as a list in a
  or b, and no list appears twice in the result.
"""


def broadcast_shape(*shapes):
    # TODO: check each shape, find the longest, then compare position by position
    # counting from the right.
    raise NotImplementedError


def broadcast_add(a, b):
    # TODO: find both shapes (rejecting ragged input), get the result shape, then
    # build the result, reusing item 0 wherever a size was 1.
    raise NotImplementedError
