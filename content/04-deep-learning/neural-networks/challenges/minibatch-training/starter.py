"""Mini-batch training with a shuffle you can reproduce, L2 weight decay and early stopping.

Standard library only (no NumPy here). Matrices are lists of rows.

batch_indices(n, batch_size, epoch, seed) -> list of batches (lists of indices)
- ValueError if n < 0, batch_size < 1 or epoch < 0. n = 0 gives [].
- The random numbers come from this generator (an LCG):
      state = (1103515245 * state + 12345) % 2**31
  Start with state = (seed + epoch) % 2**31, so every epoch has its own order.
- Shuffle with Fisher-Yates: order = [0, 1, ..., n - 1]; then for
  i = n - 1, n - 2, ..., 1: advance the state once, j = state % (i + 1),
  swap order[i] and order[j].
- Cut order into consecutive batches of batch_size; the last one may be smaller.

The model: params is a dict with "W1" (d x h), "b1" (h), "W2" (h x k), "b2" (k).
For a row x: z1 = x W1 + b1, a1 = relu(z1), logits = a1 W2 + b2, and the
loss of a batch of B rows is the MEAN softmax cross-entropy over its rows.
Labels are ints in 0..k-1. ReLU's gradient at exactly 0 is 0.

train(params, X, y, lr, epochs, batch_size, seed, weight_decay=0.0)
    -> (final_params, epoch_losses)
- ValueError if X is empty, len(X) != len(y), epochs < 0 or weight_decay < 0.
- For epoch e = 0, 1, ..., epochs - 1, take the batches of
  batch_indices(len(X), batch_size, e, seed) in order. For each batch:
  compute ALL gradients of the batch's mean loss from the current params, then
      W <- W - lr * (dW + weight_decay * W)     for W1 and W2
      b <- b - lr * db                           for b1 and b2 (no decay)
- epoch_losses[e] is the mean of the per-example losses seen during epoch e,
  each from the params at the time of its batch:
  sum over batches of (batch loss * batch size), divided by len(X).
  The weight-decay penalty is NOT part of the reported loss.
- Return new lists; never change params, X or y. epochs = 0 returns a copy and [].

accuracy(params, X, y) -> float, the fraction of rows whose largest logit is at
  the true label (a tie goes to the lowest class index). ValueError if X is
  empty or len(X) != len(y).

early_stopping(val_losses, patience) -> the index of the best epoch
- Walk the losses in order. An epoch is an improvement only if its loss is
  strictly lower than the best so far (so a tie keeps the EARLIER epoch).
- Count the epochs since the last improvement; as soon as that count is
  greater than patience, stop walking. Return the best index found so far.
- ValueError if val_losses is empty or patience < 0.
"""

import math


def batch_indices(n, batch_size, epoch, seed):
    raise NotImplementedError


def train(params, X, y, lr, epochs, batch_size, seed, weight_decay=0.0):
    raise NotImplementedError


def accuracy(params, X, y):
    raise NotImplementedError


def early_stopping(val_losses, patience):
    raise NotImplementedError
