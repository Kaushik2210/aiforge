"""Multi-head self-attention, sinusoidal positions and layer normalisation, in plain Python.

Standard library only. Matrices are lists of rows of floats. None of these functions may
change its inputs. matmul is given; you may also reuse your attention code from the
scaled-dot-product-attention challenge (paste it in: each challenge is one file).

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


def matmul(A, B):
    """Given: the matrix product A @ B for lists of rows."""
    if not A or not B or len(A[0]) != len(B):
        raise ValueError("matmul shape mismatch")
    cols = list(zip(*B))
    return [[sum(a * b for a, b in zip(row, col)) for col in cols] for row in A]


def split_heads(X, h):
    raise NotImplementedError


def merge_heads(heads):
    raise NotImplementedError


def multi_head_attention(X, Wq, Wk, Wv, Wo, h, mask=None):
    raise NotImplementedError


def sinusoidal_positions(n, d):
    raise NotImplementedError


def layer_norm(X, gamma, beta, eps=1e-5):
    raise NotImplementedError
