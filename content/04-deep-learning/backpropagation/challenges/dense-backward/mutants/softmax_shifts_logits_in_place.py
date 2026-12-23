"""Wrong on purpose: softmax shifts logits in place."""

import math


def _shape(M, name):
    if not isinstance(M, list) or not M or not all(isinstance(r, list) for r in M):
        raise ValueError(f"{name} must be a non-empty list of rows")
    cols = len(M[0])
    if cols == 0 or any(len(r) != cols for r in M):
        raise ValueError(f"{name} has rows of different or zero length")
    return len(M), cols


def dense_forward(X, W, b):
    n, d = _shape(X, "X")
    d2, m = _shape(W, "W")
    if d != d2 or len(b) != m:
        raise ValueError(f"X is {n}x{d}, W is {d2}x{m} and b has length {len(b)}")
    return [[sum(X[i][j] * W[j][k] for j in range(d)) + b[k] for k in range(m)] for i in range(n)]


def dense_backward(X, W, dY):
    n, d = _shape(X, "X")
    d2, m = _shape(W, "W")
    n2, m2 = _shape(dY, "dY")
    if d != d2 or n != n2 or m != m2:
        raise ValueError(f"X is {n}x{d}, W is {d2}x{m} and dY is {n2}x{m2}")
    dX = [[sum(dY[i][k] * W[j][k] for k in range(m)) for j in range(d)] for i in range(n)]
    dW = [[sum(X[i][j] * dY[i][k] for i in range(n)) for k in range(m)] for j in range(d)]
    db = [sum(dY[i][k] for i in range(n)) for k in range(m)]
    return dX, dW, db


def _same_shape(A, B, a, b):
    sa, sb = _shape(A, a), _shape(B, b)
    if sa != sb:
        raise ValueError(f"{a} is {sa[0]}x{sa[1]} but {b} is {sb[0]}x{sb[1]}")


def relu_backward(Z, dA):
    _same_shape(Z, dA, "Z", "dA")
    return [[g if z > 0 else 0.0 for z, g in zip(zr, gr)] for zr, gr in zip(Z, dA)]


def tanh_backward(A, dA):
    _same_shape(A, dA, "A", "dA")
    return [[g * (1.0 - a * a) for a, g in zip(ar, gr)] for ar, gr in zip(A, dA)]


def softmax_cross_entropy(logits, labels):
    n, k = _shape(logits, "logits")
    if len(labels) != n:
        raise ValueError(f"logits has {n} rows but labels has {len(labels)} entries")
    total = 0.0
    dlogits = []
    for row, y in zip(logits, labels):
        if not isinstance(y, int) or not 0 <= y < k:
            raise ValueError(f"label {y!r} is not a class index in 0..{k - 1}")
        top = max(row)
        for j in range(len(row)):
            row[j] -= top
        exps = [math.exp(z) for z in row]
        top = 0.0
        s = sum(exps)
        total += math.log(s) + top - row[y]
        dlogits.append([(e / s - (1.0 if c == y else 0.0)) / n for c, e in enumerate(exps)])
    return total / n, dlogits
