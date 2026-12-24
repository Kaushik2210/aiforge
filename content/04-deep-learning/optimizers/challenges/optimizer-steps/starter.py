"""Stateful optimizers over a flat list of parameters: SGD, Adam and AdamW.

Standard library only (no NumPy here). Parameters and gradients are lists of floats.

Every optimizer has step(params, grads) -> a NEW list of updated parameters.
- Never change params or grads.
- Each instance keeps its own state, created lazily on the FIRST step.
- ValueError if len(params) != len(grads), or if a later step has a different
  number of parameters than the first step did.
- lr is a public attribute. A scheduler may change opt.lr between steps; the new
  value is used from the next step on.

The rules follow the PyTorch docs pseudocode (dampening 0, no amsgrad). For each
parameter p with gradient g, wd = weight_decay, mu = momentum:

SGD(lr, momentum=0.0, nesterov=False, weight_decay=0.0)
    if wd != 0:  g = g + wd * p
    if mu != 0:
        b = g on the first step, else b = mu * b + g     (b is the stored buffer)
        g = g + mu * b if nesterov else b
    p = p - lr * g
    ValueError if lr < 0, momentum < 0, weight_decay < 0, or nesterov with momentum == 0.

Adam(lr=0.001, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0)
    t = t + 1  (t starts at 0, so the first step uses t = 1)
    if wd != 0:  g = g + wd * p          (L2 penalty added to the gradient)
    m = beta1 * m + (1 - beta1) * g       (m and v start at 0.0)
    v = beta2 * v + (1 - beta2) * g * g
    m_hat = m / (1 - beta1 ** t);  v_hat = v / (1 - beta2 ** t)
    p = p - lr * m_hat / (sqrt(v_hat) + eps)
    ValueError if lr < 0, eps < 0, weight_decay < 0, or a beta outside [0, 1).

AdamW(lr=0.001, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01)
    Same as Adam, but the decay is decoupled: FIRST p = p * (1 - lr * wd), then the
    Adam update above with the raw gradient g (nothing added to g).
    Same ValueError rules as Adam.
"""

import math


class SGD:
    def __init__(self, lr, momentum=0.0, nesterov=False, weight_decay=0.0):
        raise NotImplementedError

    def step(self, params, grads):
        raise NotImplementedError


class Adam:
    def __init__(self, lr=0.001, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        raise NotImplementedError

    def step(self, params, grads):
        raise NotImplementedError


class AdamW:
    def __init__(self, lr=0.001, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01):
        raise NotImplementedError

    def step(self, params, grads):
        raise NotImplementedError
