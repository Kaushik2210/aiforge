"""Scaled dot-product attention with masks, in plain Python lists of floats.

Standard library only. Matrices are lists of rows. None of these functions may change
its inputs. ValueError cases for attention: Q, K or V empty or ragged, len(Q[0]) != len(K[0]),
len(K) != len(V), or a mask whose shape is not (len(Q), len(K)). A fully masked row raises
ValueError (from softmax_rows). causal_mask needs n >= 1; padding_mask needs 1 <= length <= n.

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


def softmax_rows(M):
    raise NotImplementedError


def attention(Q, K, V, mask=None):
    raise NotImplementedError


def causal_mask(n):
    raise NotImplementedError


def padding_mask(length, n):
    raise NotImplementedError
