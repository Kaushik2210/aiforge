"""Wrong on purpose: updates after every example instead of once per batch."""
import math

_GRADS = None


def _zeros(params):
    return {k: [[0.0] * len(r) for r in v] if isinstance(v[0], list) else [0.0] * len(v) for k, v in params.items()}


def train_step(params, X, y, lr):
    if not X or len(X) != len(y):
        raise ValueError(f"X has {len(X)} rows, y has {len(y)}")
    g = _zeros(params)  # ZERO_GRAD
    params = {k: [list(r) if isinstance(r, list) else r for r in v] for k, v in params.items()}
    W1, b1, W2, b2 = params["W1"], params["b1"], params["W2"], params["b2"]
    n, h = len(X), len(b1)
    loss = 0.0
    for x, t in zip(X, y):
        a = [math.tanh(sum(x[i] * W1[i][j] for i in range(len(x))) + b1[j]) for j in range(h)]
        z = sum(a[j] * W2[j][0] for j in range(h)) + b2[0]
        p = 1 / (1 + math.exp(-z))
        loss += -(t * math.log(p) + (1 - t) * math.log(1 - p))
        dz = p - t
        g["b2"][0] += dz
        for j in range(h):
            g["W2"][j][0] += dz * a[j]
            dzj = dz * W2[j][0] * (1 - a[j] ** 2)
            g["b1"][j] += dzj
            for i in range(len(x)):
                g["W1"][i][j] += dzj * x[i]
        for j in range(h):
            W2[j][0] -= lr * dz * a[j] / n
            b1[j] -= lr * g["b1"][j] / n
            for i in range(len(x)):
                W1[i][j] -= lr * g["W1"][i][j] / n
        b2[0] -= lr * dz / n
        g = _zeros(params)
    new = {}
    for k, v in params.items():
        if isinstance(v[0], list):
            new[k] = [list(r) for r in v]
        else:
            new[k] = list(v)
    return new, loss / n


def train(params, X, y, lr, steps):
    if steps < 0:
        raise ValueError("negative steps")
    p = {k: [list(r) if isinstance(r, list) else r for r in v] for k, v in params.items()}
    out = []
    for _ in range(steps):
        p, l = train_step(p, X, y, lr)
        out.append(l)
    return p, out
