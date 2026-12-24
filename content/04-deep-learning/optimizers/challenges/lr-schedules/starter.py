"""Learning-rate schedules and gradient clipping by global norm, as pure functions.

Standard library only. None of these functions may change its inputs.

step_lr(base_lr, epoch, step_size, gamma) -> base_lr * gamma ** (epoch // step_size)
    (the closed form of PyTorch's StepLR). ValueError if base_lr < 0, epoch < 0,
    step_size < 1 or gamma <= 0.

cosine_lr(base_lr, t, total, min_lr=0.0)
    -> min_lr + 0.5 * (base_lr - min_lr) * (1 + cos(pi * t / total))   for t < total
    -> min_lr                                                            for t >= total (clamped)
    So t = 0 gives base_lr and t = total gives min_lr.
    ValueError if total < 1, t < 0, min_lr < 0 or min_lr > base_lr.

warmup_then_cosine(base_lr, t, warmup, total, min_lr=0.0)
    -> base_lr * (t + 1) / warmup                         for t < warmup
       (linear warmup: base_lr / warmup at t = 0, base_lr at t = warmup - 1)
    -> cosine_lr(base_lr, t - warmup, total - warmup, min_lr)   for t >= warmup
       (base_lr again at t = warmup, min_lr at t = total, clamped after that)
    warmup = 0 means no warmup at all. ValueError if warmup < 0, warmup >= total,
    t < 0, min_lr < 0 or min_lr > base_lr.

clip_by_global_norm(grads, max_norm) -> (clipped_grads, total_norm)
    grads is a list of gradient lists, one per parameter tensor.
    total_norm = sqrt(sum of g * g over EVERY number in every list)   (the global 2-norm)
    coef = min(max_norm / (total_norm + 1e-6), 1.0)   (the 1e-6 is PyTorch's documented epsilon)
    clipped_grads is a NEW list of NEW lists with every g multiplied by coef.
    Return the ORIGINAL total_norm (before clipping). ValueError if max_norm < 0.
"""

import math


def step_lr(base_lr, epoch, step_size, gamma):
    raise NotImplementedError


def cosine_lr(base_lr, t, total, min_lr=0.0):
    raise NotImplementedError


def warmup_then_cosine(base_lr, t, warmup, total, min_lr=0.0):
    raise NotImplementedError


def clip_by_global_norm(grads, max_norm):
    raise NotImplementedError
