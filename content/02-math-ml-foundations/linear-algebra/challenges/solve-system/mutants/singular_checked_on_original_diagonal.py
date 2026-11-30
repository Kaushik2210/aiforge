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
    if not isinstance(a, list) or len(a) == 0:
        raise ValueError("a must be a non-empty list of rows")
    n = len(a)
    for row in a:
        if not isinstance(row, list) or len(row) != n:
            raise ValueError(f"a must be square: expected {n} columns in every row")
    if len(b) != n:
        raise ValueError(f"b has length {len(b)} but a has {n} rows")
    m = [[float(x) for x in row] for row in a]
    rhs = [float(x) for x in b]
    if any(abs(a[i][i]) < 1e-12 for i in range(n)):
        raise ValueError('zero on the diagonal')
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(m[i][k]))
        if abs(m[p][k]) < 1e-12:
            raise ValueError("matrix is singular (pivot smaller than 1e-12)")
        if p != k:
            m[k], m[p] = m[p], m[k]
            rhs[k], rhs[p] = rhs[p], rhs[k]
        for i in range(k + 1, n):
            factor = m[i][k] / m[k][k]
            if factor != 0.0:
                for j in range(k, n):
                    m[i][j] -= factor * m[k][j]
                rhs[i] -= factor * rhs[k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        total = rhs[i]
        for j in range(i + 1, n):
            total -= m[i][j] * x[j]
        x[i] = total / m[i][i]
    return x
