"""Train a tiny network on XOR with backpropagation you write yourself.

Standard library only (no NumPy here). Matrices are lists of rows.

The network: d inputs -> h hidden tanh units -> 1 sigmoid output.
The tests use d = 2 and h = 3 (and once h = 2), so read d and h from the shapes.

params is a dict with four entries:
- "W1": d x h matrix, W1[i][j] is the weight from input i to hidden unit j
- "b1": list of length h
- "W2": h x 1 matrix, W2[j][0] is the weight from hidden unit j to the output
- "b2": list of length 1
X is a list of n rows of d numbers, y a list of n labels, each 0 or 1.

Forward pass for one row x:
    z1[j] = sum_i x[i] * W1[i][j] + b1[j]      a1[j] = tanh(z1[j])
    z2    = sum_j a1[j] * W2[j][0] + b2[0]     p     = sigmoid(z2) = 1 / (1 + exp(-z2))
Loss: the MEAN binary cross-entropy over the n rows,
    loss = -(1/n) * sum( y * log(p) + (1 - y) * log(1 - p) )
(the tests keep z2 moderate, so the plain formula is fine; a stable one is too).

train_step(params, X, y, lr) -> (new_params, loss)
- One full-batch gradient descent step: new = old - lr * gradient, for every
  entry of W1, b1, W2 and b2.
- Compute ALL the gradients from the OLD parameters first, then update.
- loss is the loss of the OLD parameters (before the step).
- Return a new dict with new lists in the same layout. Never modify params.
- Raise ValueError if X is empty or len(X) != len(y).

train(params, X, y, lr, steps) -> (final_params, losses)
- Apply train_step steps times, starting from params.
- losses is a list of length steps; losses[t] is the loss before step t + 1.
- steps = 0 gives a copy of params (new lists) and [].
- Raise ValueError if steps < 0. Never modify params.
"""

import math


def train_step(params, X, y, lr):
    # TODO: forward pass (keep a1), loss, backward pass, then the update.
    raise NotImplementedError


def train(params, X, y, lr, steps):
    # TODO: call train_step in a loop and collect the losses.
    raise NotImplementedError
