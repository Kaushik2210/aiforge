"""Stateful optimizers over a flat list of parameters: SGD (momentum, Nesterov), Adam and AdamW.

Standard library only. The update rules follow the pseudocode in the PyTorch 2.16 docs
for torch.optim.SGD, torch.optim.Adam and torch.optim.AdamW (dampening 0, no amsgrad).
"""

import math


def _check_pair(params, grads, expected):
    if len(params) != len(grads):
        raise ValueError(f"{len(params)} params but {len(grads)} grads")
    if expected is not None and len(params) != expected:
        raise ValueError(f"expected {expected} params, got {len(params)}")


class SGD:
    def __init__(self, lr, momentum=0.0, nesterov=False, weight_decay=0.0):
        if lr < 0:
            raise ValueError("lr must be >= 0")
        if momentum < 0:
            raise ValueError("momentum must be >= 0")
        if weight_decay < 0:
            raise ValueError("weight_decay must be >= 0")
        if nesterov and momentum == 0:
            raise ValueError("nesterov needs a non-zero momentum")
        self.lr = lr
        self.momentum = momentum
        self.nesterov = nesterov
        self.weight_decay = weight_decay
        self.buffer = None  # created lazily on the first step
        self._n = None

    def step(self, params, grads):
        _check_pair(params, grads, self._n)
        self._n = len(params)
        first = self.buffer is None
        if self.momentum != 0 and first:
            self.buffer = [0.0] * len(params)
        out = []
        for i, (p, g) in enumerate(zip(params, grads)):
            if self.weight_decay != 0:
                g = g + self.weight_decay * p
            if self.momentum != 0:
                b = self.lr * g if first else self.momentum * self.buffer[i] + self.lr * g
                self.buffer[i] = b
                g = self.lr * g + self.momentum * b if self.nesterov else b
                out.append(p - g)
                continue
            out.append(p - self.lr * g)
        return out


class Adam:
    decoupled = False

    def __init__(self, lr=0.001, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        if lr < 0:
            raise ValueError("lr must be >= 0")
        beta1, beta2 = betas
        if not (0.0 <= beta1 < 1.0 and 0.0 <= beta2 < 1.0):
            raise ValueError("betas must be in [0, 1)")
        if eps < 0:
            raise ValueError("eps must be >= 0")
        if weight_decay < 0:
            raise ValueError("weight_decay must be >= 0")
        self.lr = lr
        self.betas = (beta1, beta2)
        self.eps = eps
        self.weight_decay = weight_decay
        self.t = 0
        self.m = None
        self.v = None

    def step(self, params, grads):
        _check_pair(params, grads, None if self.m is None else len(self.m))
        if self.m is None:
            self.m = [0.0] * len(params)
            self.v = [0.0] * len(params)
        self.t += 1
        beta1, beta2 = self.betas
        c1 = 1.0 - beta1 ** self.t
        c2 = 1.0 - beta2 ** self.t
        out = []
        for i, (p, g) in enumerate(zip(params, grads)):
            if self.decoupled:
                p = p * (1.0 - self.lr * self.weight_decay)
            elif self.weight_decay != 0:
                g = g + self.weight_decay * params[i]
            self.m[i] = beta1 * self.m[i] + (1.0 - beta1) * g
            self.v[i] = beta2 * self.v[i] + (1.0 - beta2) * g * g
            m_hat = self.m[i] / c1
            v_hat = self.v[i] / c2
            out.append(p - self.lr * m_hat / (math.sqrt(v_hat) + self.eps))
        return out


class AdamW(Adam):
    decoupled = True

    def __init__(self, lr=0.001, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01):
        super().__init__(lr, betas, eps, weight_decay)
