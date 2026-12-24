"""Learning-rate schedules and gradient clipping by global norm, as pure functions.

Standard library only. step_lr matches the closed form of torch.optim.lr_scheduler.StepLR,
cosine_lr the closed form in the CosineAnnealingLR docs (clamped after total), and
clip_by_global_norm the documented rule of torch.nn.utils.clip_grad_norm_ (2-norm):
grad * min(max_norm / (total_norm + 1e-6), 1).
"""

import math

CLIP_EPS = 1e-6


def step_lr(base_lr, epoch, step_size, gamma):
    if base_lr < 0 or epoch < 0:
        raise ValueError("base_lr and epoch must be >= 0")
    if step_size < 1:
        raise ValueError("step_size must be a positive integer")
    if gamma <= 0:
        raise ValueError("gamma must be > 0")
    return base_lr * gamma ** (epoch // step_size)


def cosine_lr(base_lr, t, total, min_lr=0.0):
    if total < 1:
        raise ValueError("total must be >= 1")
    if t < 0:
        raise ValueError("t must be >= 0")
    if min_lr < 0 or min_lr > base_lr:
        raise ValueError("need 0 <= min_lr <= base_lr")
    if t >= total:
        return min_lr
    return min_lr + 0.5 * (base_lr - min_lr) * (1.0 + math.cos(math.pi * t / total))


def warmup_then_cosine(base_lr, t, warmup, total, min_lr=0.0):
    if warmup < 0 or warmup >= total:
        raise ValueError("need 0 <= warmup < total")
    if t < 0:
        raise ValueError("t must be >= 0")
    if min_lr < 0 or min_lr > base_lr:
        raise ValueError("need 0 <= min_lr <= base_lr")
    if t < warmup:
        return base_lr * (t + 1) / warmup
    return cosine_lr(base_lr, t - warmup, total - warmup, min_lr)


def clip_by_global_norm(grads, max_norm):
    if max_norm < 0:
        raise ValueError("max_norm must be >= 0")
    total = math.sqrt(sum(g * g for tensor in grads for g in tensor))
    out = []
    for tensor in grads:
        n = math.sqrt(sum(g * g for g in tensor))
        c = min(max_norm / (n + CLIP_EPS), 1.0)
        out.append([g * c for g in tensor])
    return out, total
