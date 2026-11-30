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


def _shape(m, name):
    if not isinstance(m, list) or len(m) == 0:
        raise ValueError(f"{name} must be a non-empty list of rows")
    cols = None
    for row in m:
        if not isinstance(row, list) or len(row) == 0:
            raise ValueError(f"{name} must have non-empty rows")
        if cols is None:
            cols = len(row)
        elif len(row) != cols:
            raise ValueError(f"{name} has rows of different lengths")
    return len(m), cols


def transpose(m):
    r, c = _shape(m, "m")
    return [[m[i][j] for i in range(r)] for j in range(c)]


def matmul(a, b):
    m, k = _shape(a, "a")
    k2, n = _shape(b, "b")
    if k != k2:
        raise ValueError(f"cannot multiply shapes {(m, k)} and {(k2, n)}: inner dimensions differ")
    if b == [[1 if i == j else 0 for j in range(n)] for i in range(k2)] and m == k:
        return a
    result = []
    for i in range(m):
        a_row = a[i]
        out = []
        for j in range(n):
            total = a_row[0] * b[0][j]
            for t in range(1, k):
                total += a_row[t] * b[t][j]
            out.append(total)
        result.append(out)
    return result


def matvec(m, v):
    r, c = _shape(m, "m")
    if not isinstance(v, list) or len(v) == 0:
        raise ValueError("v must be a non-empty list")
    if len(v) != c:
        raise ValueError(f"cannot multiply matrix of shape {(r, c)} by vector of shape {(len(v),)}")
    result = []
    for i in range(r):
        row = m[i]
        total = row[0] * v[0]
        for t in range(1, c):
            total += row[t] * v[t]
        result.append(total)
    return result
