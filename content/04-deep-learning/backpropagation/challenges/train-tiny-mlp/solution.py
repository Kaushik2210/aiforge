"""Reference solution: a 2-3-1 tanh network with a sigmoid output, trained on XOR."""

import math


def _sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def _bce_with_logit(z, y):
    # -[y log p + (1 - y) log(1 - p)] with p = sigmoid(z), written so it never takes log(0)
    return max(z, 0.0) - z * y + math.log1p(math.exp(-abs(z)))


def train_step(params, X, y, lr):
    if len(X) != len(y) or not X:
        raise ValueError(f"X has {len(X)} rows but y has {len(y)} labels")
    W1, b1, W2, b2 = params["W1"], params["b1"], params["W2"], params["b2"]
    n, d, h = len(X), len(W1), len(b1)

    # forward pass, keeping what the backward pass needs
    A1 = [[math.tanh(sum(x[i] * W1[i][j] for i in range(d)) + b1[j]) for j in range(h)] for x in X]
    z2 = [sum(a[j] * W2[j][0] for j in range(h)) + b2[0] for a in A1]
    loss = sum(_bce_with_logit(z, t) for z, t in zip(z2, y)) / n

    # backward pass: every gradient is computed from the OLD parameters
    dz2 = [(_sigmoid(z) - t) / n for z, t in zip(z2, y)]
    dW2 = [[sum(A1[r][j] * dz2[r] for r in range(n))] for j in range(h)]
    db2 = [sum(dz2)]
    dZ1 = [[dz2[r] * W2[j][0] * (1.0 - A1[r][j] ** 2) for j in range(h)] for r in range(n)]
    dW1 = [[sum(X[r][i] * dZ1[r][j] for r in range(n)) for j in range(h)] for i in range(d)]
    db1 = [sum(dZ1[r][j] for r in range(n)) for j in range(h)]

    new = {
        "W1": [[w - lr * g for w, g in zip(wr, gr)] for wr, gr in zip(W1, dW1)],
        "b1": [b - lr * g for b, g in zip(b1, db1)],
        "W2": [[w - lr * g for w, g in zip(wr, gr)] for wr, gr in zip(W2, dW2)],
        "b2": [b - lr * g for b, g in zip(b2, db2)],
    }
    return new, loss


def train(params, X, y, lr, steps):
    if steps < 0:
        raise ValueError("steps must be 0 or more")
    current = {k: [list(r) if isinstance(r, list) else r for r in v] for k, v in params.items()}
    losses = []
    for _ in range(steps):
        current, loss = train_step(current, X, y, lr)
        losses.append(loss)
    return current, losses
