"""Wrong on purpose: zero_grad builds new lists instead of clearing in place."""

import math


def _check_matrix(M, name):
    if not isinstance(M, list) or not M or not all(isinstance(r, list) for r in M):
        raise ValueError(f"{name} must be a non-empty list of rows")
    width = len(M[0])
    if width == 0 or any(len(r) != width for r in M):
        raise ValueError(f"{name} must have rows of the same non-zero length")
    return len(M), width


class Dense:
    def __init__(self, W, b):
        d, m = _check_matrix(W, "W")
        if not isinstance(b, list) or len(b) != m:
            raise ValueError(f"b has length {len(b) if isinstance(b, list) else '?'} but W is {d} x {m}")
        self.W = [list(map(float, r)) for r in W]
        self.b = [float(v) for v in b]
        self.dW = [[0.0] * m for _ in range(d)]
        self.db = [0.0] * m
        self.training = True
        self._X = None

    def forward(self, X):
        n, d = _check_matrix(X, "X")
        if d != len(self.W):
            raise ValueError(f"X is {n} x {d} but W is {len(self.W)} x {len(self.b)}")
        self._X = [list(r) for r in X]
        m = len(self.b)
        return [[sum(r[i] * self.W[i][j] for i in range(d)) + self.b[j] for j in range(m)] for r in X]

    def backward(self, dY):
        if self._X is None:
            raise RuntimeError("backward called before forward")
        n, m = _check_matrix(dY, "dY")
        X = self._X
        d = len(self.W)
        if n != len(X) or m != len(self.b):
            raise ValueError(f"dY is {n} x {m} but the output was {len(X)} x {len(self.b)}")
        for i in range(d):
            for j in range(m):
                self.dW[i][j] += sum(X[r][i] * dY[r][j] for r in range(n))
        for j in range(m):
            self.db[j] += sum(dY[r][j] for r in range(n))
        return [[sum(dY[r][j] * self.W[i][j] for j in range(m)) for i in range(d)] for r in range(n)]

    def params(self):
        return [(self.W, self.dW), (self.b, self.db)]


class ReLU:
    def __init__(self):
        self.training = True
        self._mask = None

    def forward(self, X):
        _check_matrix(X, "X")
        self._mask = [[v > 0 for v in r] for r in X]
        return [[v if v > 0 else 0.0 for v in r] for r in X]

    def backward(self, dY):
        if self._mask is None:
            raise RuntimeError("backward called before forward")
        n, m = _check_matrix(dY, "dY")
        if n != len(self._mask) or m != len(self._mask[0]):
            raise ValueError("dY does not match the shape seen in forward")
        return [[g if k else 0.0 for g, k in zip(gr, kr)] for gr, kr in zip(dY, self._mask)]

    def params(self):
        return []


class Dropout:
    def __init__(self, p, rng):
        if not (0.0 <= p < 1.0):
            raise ValueError("p must be in [0, 1)")
        self.p = p
        self.rng = rng
        self.training = True
        self._scale = None

    def forward(self, X):
        _check_matrix(X, "X")
        if not self.training:
            self._scale = None
            return [list(r) for r in X]
        keep = 1.0 / (1.0 - self.p)
        self._scale = [[keep if self.rng() >= self.p else 0.0 for _ in r] for r in X]
        return [[v * s for v, s in zip(r, sr)] for r, sr in zip(X, self._scale)]

    def backward(self, dY):
        _check_matrix(dY, "dY")
        if self._scale is None:
            return [list(r) for r in dY]
        if len(dY) != len(self._scale) or len(dY[0]) != len(self._scale[0]):
            raise ValueError("dY does not match the shape seen in forward")
        return [[g * s for g, s in zip(gr, sr)] for gr, sr in zip(dY, self._scale)]

    def params(self):
        return []


class Sequential:
    def __init__(self, layers):
        self.layers = list(layers)

    def forward(self, X):
        for layer in self.layers:
            X = layer.forward(X)
        return X

    def backward(self, dY):
        for layer in reversed(self.layers):
            dY = layer.backward(dY)
        return dY

    def params(self):
        out = []
        for layer in self.layers:
            out.extend(layer.params())
        return out

    def zero_grad(self):
        for layer in self.layers:
            if hasattr(layer, 'dW'):
                layer.dW = [[0.0] * len(layer.b) for _ in layer.W]
                layer.db = [0.0] * len(layer.b)
        return
        for _, grad in self.params():
            for i, g in enumerate(grad):
                if isinstance(g, list):
                    for j in range(len(g)):
                        g[j] = 0.0
                else:
                    grad[i] = 0.0

    def step(self, lr):
        for value, grad in self.params():
            for i, g in enumerate(grad):
                if isinstance(g, list):
                    for j in range(len(g)):
                        value[i][j] -= lr * g[j]
                else:
                    value[i] -= lr * g

    def train(self):
        for layer in self.layers:
            layer.training = True

    def eval(self):
        for layer in self.layers:
            layer.training = False


def softmax_cross_entropy(logits, labels):
    n, k = _check_matrix(logits, "logits")
    if len(labels) != n:
        raise ValueError(f"{len(labels)} labels for {n} rows")
    for y in labels:
        if not isinstance(y, int) or isinstance(y, bool) or not (0 <= y < k):
            raise ValueError(f"label {y!r} is not in 0..{k - 1}")
    loss = 0.0
    dlogits = []
    for row, y in zip(logits, labels):
        top = max(row)
        e = [math.exp(z - top) for z in row]
        s = sum(e)
        p = [v / s for v in e]
        loss += -(row[y] - top - math.log(s))
        dlogits.append([(p[c] - (1.0 if c == y else 0.0)) / n for c in range(k)])
    return loss / n, dlogits
