"""Matrices as lists of rows: matmul, transpose and matvec.

A matrix is a non-empty list of non-empty lists of numbers (the rows), and
every row has the same length. A (rows, cols) pair is called its shape.
A vector (for matvec) is a non-empty list of numbers.

Shared rules for all three functions
- Bad input raises ValueError: an empty matrix ([]), an empty row ([[]]),
  or rows of different lengths (ragged).
- The inputs are never modified.
- The result is a NEW list made of NEW row lists (no row of the result is the
  same object as a row of an input, and no two result rows are the same
  object).
- Each entry is computed with ordinary Python arithmetic, adding the products
  from left to right, so int inputs give int results and float inputs give
  float results. Nothing is converted with float().

matmul(a, b)
- a has shape (m, k) and b has shape (k, n); the result has shape (m, n) and
  result[i][j] = a[i][0]*b[0][j] + a[i][1]*b[1][j] + ... + a[i][k-1]*b[k-1][j].
- If the number of columns of a differs from the number of rows of b, raise
  ValueError. The message must contain both shapes written like (2, 3) and
  (4, 2).
- A 1x1 matrix and non-square shapes must work.

transpose(m)
- m has shape (r, c); the result has shape (c, r) with result[j][i] = m[i][j].

matvec(m, v)
- m has shape (r, c) and v has length c; the result is a list of r numbers,
  result[i] = m[i][0]*v[0] + ... + m[i][c-1]*v[c-1].
- If len(v) != c raise ValueError. The message must contain the matrix shape
  written like (3, 2) and the vector length written like (4,).
- An empty v raises ValueError. v is never modified.
"""


def transpose(m):
    # TODO: validate m, then build the (c, r) result row by row.
    raise NotImplementedError


def matmul(a, b):
    # TODO: validate both, check the inner dimensions, then three loops:
    # row i of a, column j of b, and the shared index t.
    raise NotImplementedError


def matvec(m, v):
    # TODO: validate, check len(v) against the number of columns of m.
    raise NotImplementedError
