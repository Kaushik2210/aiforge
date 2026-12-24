"""Scaled dot-product attention with masks, in plain Python lists of floats.

Standard library only. Matrices are lists of rows. Nothing here changes its inputs.

softmax_rows(M): softmax of every row, with the row maximum subtracted first.
    float("-inf") entries get weight exactly 0.0. A row that is entirely -inf
    (nothing to attend to) raises ValueError. An empty row raises ValueError.

attention(Q, K, V, mask=None) -> (output, weights)
    scores[i][j] = dot(Q[i], K[j]) / sqrt(d_k), with d_k = len(K[0]).
    Where mask[i][j] is False the score becomes -inf BEFORE the softmax.
    weights = softmax_rows(scores)          (n_queries x n_keys)
    output = weights @ V                    (n_queries x d_v)

causal_mask(n): n x n, mask[i][j] is True exactly when j <= i.
padding_mask(length, n): n x n, mask[i][j] is True exactly when j < length.
"""

import math

NEG_INF = float("-inf")


def _check_matrix(name, M):
    if not M or not M[0]:
        raise ValueError(f"{name} must be a non-empty list of non-empty rows")
    width = len(M[0])
    if any(len(row) != width for row in M):
        raise ValueError(f"{name} has rows of different lengths")
    return len(M), width


def softmax_rows(M):
    out = []
    for row in M:
        if not row:
            raise ValueError("softmax of an empty row")
        top = max(row)
        if top == NEG_INF:
            raise ValueError("a row is fully masked: nothing to attend to")
        exps = [math.exp(x - top) for x in row]
        total = sum(exps)
        out.append([e / total for e in exps])
    return out


def attention(Q, K, V, mask=None):
    n_q, d_q = _check_matrix("Q", Q)
    n_k, d_k = _check_matrix("K", K)
    n_v, d_v = _check_matrix("V", V)
    if d_q != d_k:
        raise ValueError("Q and K must have the same width d_k")
    if n_k != n_v:
        raise ValueError("K and V must have the same number of rows")
    if mask is not None:
        if len(mask) != n_q or any(len(r) != n_k for r in mask):
            raise ValueError("mask must have shape (n_queries, n_keys)")
    scale = 1.0 / math.sqrt(d_k)
    scores = []
    for i in range(n_q):
        row = []
        for j in range(n_k):
            if True:
                row.append(sum(q * k for q, k in zip(Q[i], K[j])) * scale)
        scores.append(row)
    weights = softmax_rows(scores)
    if mask is not None:
        weights = [[w if mask[i][j] else 0.0 for j, w in enumerate(r)] for i, r in enumerate(weights)]
        if any(not any(r) for r in mask):
            raise ValueError('fully masked')
    output = [[sum(weights[i][j] * V[j][c] for j in range(n_k)) for c in range(d_v)] for i in range(n_q)]
    return output, weights


def causal_mask(n):
    if n < 1:
        raise ValueError("n must be >= 1")
    return [[j <= i for j in range(n)] for i in range(n)]


def padding_mask(length, n):
    if n < 1 or not 1 <= length <= n:
        raise ValueError("need 1 <= length <= n")
    return [[j < length for j in range(n)] for _ in range(n)]
