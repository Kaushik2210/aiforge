"""Solve A x = b by Gaussian elimination with partial pivoting.

solve(a, b)
- a is a square matrix: a non-empty list of n rows, each a list of n numbers.
  b is a list of n numbers. The result is x as a list of n Python floats with
  A x = b.
- Raise ValueError if a is empty, a is not square (any row whose length is not
  n, or ragged rows), len(b) != n, or the matrix is singular (see below).
- Neither a nor b is modified; work on float copies.
- Partial pivoting: for column k = 0, 1, ..., n-1, among the rows k..n-1 pick
  the row whose entry in column k has the largest absolute value, swap it into
  row k (swap the right-hand side too), then subtract multiples of that row from
  the rows below it to make column k zero below the diagonal. If the largest
  absolute value in that column (the pivot) is smaller than 1e-12, the matrix
  is treated as singular and ValueError is raised. The 1e-12 is an ABSOLUTE
  size, it is not scaled by the size of the matrix entries.
- Then solve the triangular system by back substitution, from the last row up.
- The answer must satisfy A x = b to ordinary floating-point accuracy.
"""


def solve(a, b):
    # TODO: validate the shapes, copy a and b as floats, eliminate column by
    # column with partial pivoting, then back-substitute.
    raise NotImplementedError
