"""Multi-head self-attention, sinusoidal positions and layer normalisation, in plain Python.

Standard library only. Matrices are lists of rows of floats. Nothing here changes its inputs.

split_heads(X, h): X is n x d_model. Returns a list of h matrices, each n x d_head with
    d_head = d_model // h. Head k holds columns k*d_head to (k+1)*d_head - 1 of every row
    (contiguous blocks, the layout used by torch.nn.MultiheadAttention).
    ValueError if h < 1 or d_model % h != 0.

merge_heads(heads): the inverse. Row i of the result is heads[0][i] + heads[1][i] + ...
    (list concatenation). ValueError if heads is empty or the heads differ in row count.

multi_head_attention(X, Wq, Wk, Wv, Wo, h, mask=None) -> n x d_model
    Self-attention: Q = X @ Wq, K = X @ Wk, V = X @ Wv (all d_model x d_model, row vectors
    times W, as in xW in the paper). Split Q, K, V into h heads, run scaled dot-product
    attention in every head with scale 1 / sqrt(d_head) and the same mask (n x n booleans,
    True = may attend, -inf before the softmax), merge the heads, then multiply by Wo.
    ValueError if d_model % h != 0, if a weight matrix is not d_model x d_model, or if the
    mask is not n x n.

sinusoidal_positions(n, d) -> n x d, Vaswani et al. (2017), section 3.5:
    PE[pos][2i] = sin(pos / 10000 ** (2i / d)),  PE[pos][2i + 1] = cos(pos / 10000 ** (2i / d))
    for pos = 0 .. n - 1. ValueError if n < 1 or d is odd or d < 2.

layer_norm(X, gamma, beta, eps=1e-5): normalise every ROW of X on its own:
    mu = mean(row), var = mean((x - mu) ** 2) (population variance, as torch.nn.LayerNorm),
    y[j] = (row[j] - mu) / sqrt(var + eps) * gamma[j] + beta[j].
    ValueError if X is empty or ragged or gamma or beta does not match the row width.
"""

import math

NEG_INF = float("-inf")


def matmul(A, B):
    if not A or not B or len(A[0]) != len(B):
        raise ValueError("matmul shape mismatch")
    cols = list(zip(*B))
    return [[sum(a * b for a, b in zip(row, col)) for col in cols] for row in A]


def _softmax(row):
    top = max(row)
    if top == NEG_INF:
        raise ValueError("a row is fully masked")
    exps = [math.exp(x - top) for x in row]
    total = sum(exps)
    return [e / total for e in exps]


def _attention(Q, K, V, mask):
    scale = 1.0 / math.sqrt(len(K[0]))
    out = []
    for i, q in enumerate(Q):
        scores = [
            NEG_INF if mask is not None and not mask[i][j] else sum(a * b for a, b in zip(q, k)) * scale
            for j, k in enumerate(K)
        ]
        out.append(scores)
    cols = [_softmax(list(c)) for c in zip(*out)]
    W = [list(r) for r in zip(*cols)]
    return [[sum(W[i][j] * V[j][c] for j in range(len(V))) for c in range(len(V[0]))] for i in range(len(Q))]


def split_heads(X, h):
    if h < 1:
        raise ValueError("h must be >= 1")
    d_model = len(X[0])
    if d_model % h != 0:
        raise ValueError("d_model must be divisible by h")
    d_head = d_model // h
    return [[list(row[k * d_head:(k + 1) * d_head]) for row in X] for k in range(h)]


def merge_heads(heads):
    if not heads:
        raise ValueError("no heads")
    n = len(heads[0])
    if any(len(H) != n for H in heads):
        raise ValueError("heads must have the same number of rows")
    return [[x for H in heads for x in H[i]] for i in range(n)]


def multi_head_attention(X, Wq, Wk, Wv, Wo, h, mask=None):
    if not X or not X[0]:
        raise ValueError("X must be non-empty")
    n, d_model = len(X), len(X[0])
    if any(len(row) != d_model for row in X):
        raise ValueError("X is ragged")
    if h < 1 or d_model % h != 0:
        raise ValueError("d_model must be divisible by h")
    for W in (Wq, Wk, Wv, Wo):
        if len(W) != d_model or any(len(r) != d_model for r in W):
            raise ValueError("weight matrices must be d_model x d_model")
    if mask is not None and (len(mask) != n or any(len(r) != n for r in mask)):
        raise ValueError("mask must be n x n")
    Qh = split_heads(matmul(X, Wq), h)
    Kh = split_heads(matmul(X, Wk), h)
    Vh = split_heads(matmul(X, Wv), h)
    heads = [_attention(q, k, v, mask) for q, k, v in zip(Qh, Kh, Vh)]
    return matmul(merge_heads(heads), Wo)


def sinusoidal_positions(n, d):
    if n < 1 or d < 2 or d % 2 != 0:
        raise ValueError("need n >= 1 and an even d >= 2")
    pe = []
    for pos in range(n):
        row = []
        for i in range(d // 2):
            angle = pos / 10000 ** (2 * i / d)
            row.extend([math.sin(angle), math.cos(angle)])
        pe.append(row)
    return pe


def layer_norm(X, gamma, beta, eps=1e-5):
    if not X or not X[0]:
        raise ValueError("X must be non-empty")
    d = len(X[0])
    if any(len(row) != d for row in X):
        raise ValueError("X is ragged")
    if len(gamma) != d or len(beta) != d:
        raise ValueError("gamma and beta must match the row width")
    out = []
    for row in X:
        mu = sum(row) / d
        var = sum((x - mu) ** 2 for x in row) / d
        inv = 1.0 / math.sqrt(var + eps)
        out.append([(x - mu) * inv * g + b for x, g, b in zip(row, gamma, beta)])
    return out
