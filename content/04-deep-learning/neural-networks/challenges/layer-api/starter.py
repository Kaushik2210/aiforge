"""Build a tiny modular network library: layers, a container, SGD.

Standard library only (no NumPy here). A matrix is a list of rows.
X is n x d (n examples, d features). Every matrix must be a non-empty list of
rows of the same non-zero length, otherwise raise ValueError.

Every layer has:
- forward(X): returns the output and caches what backward needs
  (Dense caches a COPY of X, so later changes to the caller's list do not matter)
- backward(dY): returns dX, the gradient with respect to the layer's input,
  and ADDS the parameter gradients into the stored grads (it never overwrites
  them; call zero_grad to clear). backward before any forward raises RuntimeError.
- params(): a list of (value, grad) pairs, the layer's own lists (not copies)
- training: a bool, True when the layer is created

Dense(W, b): W is d x m, b has length m (otherwise ValueError). Keep your own
  copies of W and b in self.W and self.b, and gradients of the same shape in
  self.dW and self.db, starting at 0.0.
  forward: Y = X W + b. A wrong width raises ValueError.
  backward(dY): dY must be n x m for the n rows of the last forward (else
  ValueError). Adds X^T dY into dW and the column sums of dY into db, summed
  over the batch, NOT averaged (the loss already put the 1/n into dY).
  Returns dX = dY W^T. params() is [(W, dW), (b, db)].
ReLU(): forward max(0, x) per entry; backward passes dY where the forward
  INPUT was > 0, else 0.0 (so 0.0 at exactly 0). Wrong dY shape: ValueError.
  params() is [].
Dropout(p, rng): 0 <= p < 1 (else ValueError); rng() returns a float in [0, 1).
  In training mode, forward calls rng() once per entry, row by row, left to
  right; it keeps an entry when rng() >= p and multiplies it by 1 / (1 - p),
  otherwise outputs 0.0. backward multiplies dY by the same factors.
  In eval mode (training False), forward returns a copy of X without calling
  rng, and backward returns a copy of dY. params() is [].

Sequential(layers):
- forward(X) runs the layers in order; backward(dY) runs them in reverse and
  returns the gradient with respect to the network input.
- params(): every layer's pairs, in layer order.
- zero_grad(): sets every grad entry to 0.0 IN PLACE (same list objects).
- step(lr): in-place SGD on every pair, value -= lr * grad, entry by entry.
- train() / eval(): set training to True / False on every layer.

softmax_cross_entropy(logits, labels) -> (loss, dlogits)
- logits n x k, labels a list of n ints in 0..k-1 (otherwise ValueError).
- loss: the MEAN over rows of -log softmax(row)[label], computed with the
  row maximum subtracted first (logits like 1000 must not overflow).
- dlogits = (softmax - one_hot) / n.
None of these functions or methods changes the lists you pass in.
"""

import math


class Dense:
    def __init__(self, W, b):
        raise NotImplementedError

    def forward(self, X):
        raise NotImplementedError

    def backward(self, dY):
        raise NotImplementedError

    def params(self):
        raise NotImplementedError


class ReLU:
    def __init__(self):
        self.training = True

    def forward(self, X):
        raise NotImplementedError

    def backward(self, dY):
        raise NotImplementedError

    def params(self):
        return []


class Dropout:
    def __init__(self, p, rng):
        raise NotImplementedError

    def forward(self, X):
        raise NotImplementedError

    def backward(self, dY):
        raise NotImplementedError

    def params(self):
        return []


class Sequential:
    def __init__(self, layers):
        self.layers = list(layers)

    def forward(self, X):
        raise NotImplementedError

    def backward(self, dY):
        raise NotImplementedError

    def params(self):
        raise NotImplementedError

    def zero_grad(self):
        raise NotImplementedError

    def step(self, lr):
        raise NotImplementedError

    def train(self):
        raise NotImplementedError

    def eval(self):
        raise NotImplementedError


def softmax_cross_entropy(logits, labels):
    # TODO: stable mean loss and (softmax - one_hot) / n
    raise NotImplementedError
