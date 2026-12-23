"""Backward rules for one dense layer, ReLU, tanh and softmax with cross-entropy.

Standard library only (no NumPy here). A matrix is a list of rows, for example
[[1, 2, 3], [4, 5, 6]] is 2x3. A batch X has n rows (examples) and d columns
(features). None of these functions modifies its inputs: always build new lists.

Shapes. Every matrix must be a non-empty list of rows that all have the same,
non-zero length. If a matrix is ragged or empty, or two shapes do not fit
together, raise ValueError with a message that names the shapes.

dense_forward(X, W, b) -> Y
- X is n x d, W is d x m, b is a list of length m.
- Y = X W + b, an n x m matrix: Y[i][k] = sum_j X[i][j] * W[j][k] + b[k].

dense_backward(X, W, dY) -> (dX, dW, db)
- dY is the gradient of the loss with respect to Y, so it is n x m.
- dX = dY W^T   (n x d, the same shape as X)
- dW = X^T dY   (d x m, the same shape as W)
- db = the column sums of dY (a list of length m, the same shape as b).
- Do not divide by n here. If the loss is a mean, that 1/n is already inside dY.

relu_backward(Z, dA) -> dZ
- Z is the input of ReLU (the pre-activation), dA the gradient of its output.
- dZ[i][j] = dA[i][j] where Z[i][j] > 0, and 0.0 everywhere else.
- At exactly Z == 0 the gradient is 0.0 (the same choice PyTorch makes).
- Z and dA must have the same shape.

tanh_backward(A, dA) -> dZ
- A is the OUTPUT of tanh (A = tanh(Z)), not its input.
- dZ[i][j] = dA[i][j] * (1 - A[i][j] ** 2).
- A and dA must have the same shape.

softmax_cross_entropy(logits, labels) -> (loss, dlogits)
- logits is n x k (one row of raw scores per example). labels is a list of n
  integers, each a class index from 0 to k - 1 (otherwise ValueError, and also
  ValueError if len(labels) != n).
- loss is the MEAN over the n rows of -log(softmax(row)[label]).
- dlogits[i][c] = (softmax(row i)[c] - (1 if c == labels[i] else 0)) / n.
- Subtract the row maximum before calling math.exp, so logits such as 1000
  and 1001 do not overflow.
"""

import math


def dense_forward(X, W, b):
    # TODO: check the shapes, then compute X W + b.
    raise NotImplementedError


def dense_backward(X, W, dY):
    # TODO: check the shapes, then return dX, dW and db.
    raise NotImplementedError


def relu_backward(Z, dA):
    # TODO: let the gradient through only where Z > 0.
    raise NotImplementedError


def tanh_backward(A, dA):
    # TODO: use the tanh OUTPUT A.
    raise NotImplementedError


def softmax_cross_entropy(logits, labels):
    # TODO: a stable softmax per row, the mean loss and (softmax - one_hot) / n.
    raise NotImplementedError
