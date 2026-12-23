"""Wrong on purpose: uses the already updated W2 to send the gradient back."""

import math

MODULUS = 2 ** 31


def _lcg(state):
    return (1103515245 * state + 12345) % MODULUS


def batch_indices(n, batch_size, epoch, seed):
    if n < 0 or batch_size < 1 or epoch < 0:
        raise ValueError("need n >= 0, batch_size >= 1 and epoch >= 0")
    order = list(range(n))
    state = (seed + epoch) % MODULUS
    for i in range(n - 1, 0, -1):
        state = _lcg(state)
        j = state % (i + 1)
        order[i], order[j] = order[j], order[i]
    return [order[s:s + batch_size] for s in range(0, n, batch_size)]


def _forward(params, rows):
    W1, b1, W2, b2 = params["W1"], params["b1"], params["W2"], params["b2"]
    d, h, k = len(W1), len(b1), len(b2)
    Z1 = [[sum(x[i] * W1[i][j] for i in range(d)) + b1[j] for j in range(h)] for x in rows]
    A1 = [[v if v > 0 else 0.0 for v in z] for z in Z1]
    logits = [[sum(a[j] * W2[j][c] for j in range(h)) + b2[c] for c in range(k)] for a in A1]
    return Z1, A1, logits


def _softmax(row):
    top = max(row)
    e = [math.exp(v - top) for v in row]
    s = sum(e)
    return [v / s for v in e], top + math.log(s)


def _batch_step(params, rows, labels, lr, weight_decay):
    W1, b1, W2, b2 = params["W1"], params["b1"], params["W2"], params["b2"]
    d, h, k = len(W1), len(b1), len(b2)
    B = len(rows)
    Z1, A1, logits = _forward(params, rows)
    loss = 0.0
    dlog = []
    for row, y in zip(logits, labels):
        p, lse = _softmax(row)
        loss += lse - row[y]
        dlog.append([(p[c] - (1.0 if c == y else 0.0)) / B for c in range(k)])
    loss /= B
    dW2 = [[sum(A1[r][j] * dlog[r][c] for r in range(B)) for c in range(k)] for j in range(h)]
    db2 = [sum(dlog[r][c] for r in range(B)) for c in range(k)]
    W2 = [[W2[j][c] - lr * dW2[j][c] for c in range(k)] for j in range(h)]
    dA1 = [[sum(dlog[r][c] * W2[j][c] for c in range(k)) for j in range(h)] for r in range(B)]
    dZ1 = [[dA1[r][j] if Z1[r][j] > 0 else 0.0 for j in range(h)] for r in range(B)]
    dW1 = [[sum(rows[r][i] * dZ1[r][j] for r in range(B)) for j in range(h)] for i in range(d)]
    db1 = [sum(dZ1[r][j] for r in range(B)) for j in range(h)]
    new = {
        "W1": [[W1[i][j] - lr * (dW1[i][j] + weight_decay * W1[i][j]) for j in range(h)] for i in range(d)],
        "b1": [b1[j] - lr * db1[j] for j in range(h)],
        "W2": [[W2[j][c] - lr * (dW2[j][c] + weight_decay * W2[j][c]) for c in range(k)] for j in range(h)],
        "b2": [b2[c] - lr * db2[c] for c in range(k)],
    }
    return new, loss


def train(params, X, y, lr, epochs, batch_size, seed, weight_decay=0.0):
    if not X or len(X) != len(y):
        raise ValueError(f"X has {len(X)} rows but y has {len(y)} labels")
    if epochs < 0 or weight_decay < 0:
        raise ValueError("epochs and weight_decay must be >= 0")
    current = {key: [list(v) if isinstance(v, list) else v for v in params[key]] for key in ("W1", "b1", "W2", "b2")}
    n = len(X)
    losses = []
    for epoch in range(epochs):
        total = 0.0
        for batch in batch_indices(n, batch_size, epoch, seed):
            rows = [X[i] for i in batch]
            labels = [y[i] for i in batch]
            current, loss = _batch_step(current, rows, labels, lr, weight_decay)
            total += loss * len(batch)
        losses.append(total / n)
    return current, losses


def accuracy(params, X, y):
    if not X or len(X) != len(y):
        raise ValueError(f"X has {len(X)} rows but y has {len(y)} labels")
    _, _, logits = _forward(params, X)
    correct = sum(1 for row, t in zip(logits, y) if row.index(max(row)) == t)
    return correct / len(X)


def early_stopping(val_losses, patience):
    if not val_losses:
        raise ValueError("val_losses is empty")
    if patience < 0:
        raise ValueError("patience must be >= 0")
    best = 0
    waited = 0
    for epoch in range(1, len(val_losses)):
        if val_losses[epoch] < val_losses[best]:
            best = epoch
            waited = 0
        else:
            waited += 1
            if waited > patience:
                break
    return best
