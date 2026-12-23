"""Wrong on purpose: takes log of the softmax probability, which underflows to log(0)."""
import math


def _check(M):
    if not M or not M[0] or any(len(r) != len(M[0]) for r in M):
        raise ValueError(f"bad shape {len(M)} rows")


def transpose(M):
    return [list(c) for c in zip(*M)]


def matmul(A, B):
    if len(A[0]) != len(B):
        raise ValueError(f"{len(A)}x{len(A[0])} times {len(B)}x{len(B[0])}")
    Bt = transpose(B)
    return [[sum(a * b for a, b in zip(r, c)) for c in Bt] for r in A]


def dense_forward(X, W, b):
    _check(X); _check(W)
    if len(b) != len(W[0]):
        raise ValueError(f"b has length {len(b)}, W is {len(W)}x{len(W[0])}")
    return [[v + bb for v, bb in zip(r, b)] for r in matmul(X, W)]


def dense_backward(X, W, dY):
    _check(X); _check(W); _check(dY)
    if len(dY) != len(X) or len(dY[0]) != len(W[0]):
        raise ValueError(f"dY is {len(dY)}x{len(dY[0])}")
    return matmul(dY, transpose(W)), matmul(transpose(X), dY), [sum(c) for c in zip(*dY)]


def relu_backward(Z, dA):
    _check(Z); _check(dA)
    if len(Z) != len(dA) or len(Z[0]) != len(dA[0]):
        raise ValueError("Z and dA differ")
    return [[g if z > 0 else 0.0 for z, g in zip(a, b)] for a, b in zip(Z, dA)]


def tanh_backward(A, dA):
    _check(A); _check(dA)
    if len(A) != len(dA) or len(A[0]) != len(dA[0]):
        raise ValueError("A and dA differ")
    return [[g * (1 - x * x) for x, g in zip(a, b)] for a, b in zip(A, dA)]


def softmax_cross_entropy(logits, labels):
    _check(logits)
    n, k = len(logits), len(logits[0])
    if len(labels) != n or any(not 0 <= y < k for y in labels):
        raise ValueError("labels")
    loss, d = 0.0, []
    for row, y in zip(logits, labels):
        m = max(row)
        e = [math.exp(z - m) for z in row]
        s = sum(e)
        p = [v / s for v in e]
        loss -= math.log(p[y])
        d.append([(pc - (c == y)) / n for c, pc in enumerate(p)])
    return loss / n, d
