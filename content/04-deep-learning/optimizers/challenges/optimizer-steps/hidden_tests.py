import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
SGD, Adam, AdamW = mod.SGD, mod.Adam, mod.AdamW


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def close(got, want, tol=1e-10):
    got, want = list(got), list(want)
    return len(got) == len(want) and all(math.isclose(g, w, rel_tol=tol, abs_tol=1e-13) for g, w in zip(got, want))


def gradients(steps, n, seed):
    state = seed
    out = []
    for _ in range(steps):
        row = []
        for _ in range(n):
            state = (1103515245 * state + 12345) % 2**31
            row.append(state / 2**31 * 4 - 2)
        out.append(row)
    return out


def ref_sgd_run(p, grads, lr, mu, nesterov, wd, lrs=None):
    buf = None
    for k, g in enumerate(grads):
        rate = lr if lrs is None else lrs[k]
        d = [gi + wd * pi for gi, pi in zip(g, p)]
        if mu:
            buf = list(d) if buf is None else [mu * b + x for b, x in zip(buf, d)]
            d = [x + mu * b for x, b in zip(d, buf)] if nesterov else list(buf)
        p = [pi - rate * x for pi, x in zip(p, d)]
    return p


def ref_adam_run(p, grads, lr, b1, b2, eps, wd, decoupled, lrs=None):
    m = [0.0] * len(p)
    v = [0.0] * len(p)
    for t, g in enumerate(grads, start=1):
        rate = lr if lrs is None else lrs[t - 1]
        if decoupled:
            p = [pi * (1 - rate * wd) for pi in p]
        else:
            g = [gi + wd * pi for gi, pi in zip(g, p)]
        m = [b1 * a + (1 - b1) * x for a, x in zip(m, g)]
        v = [b2 * a + (1 - b2) * x * x for a, x in zip(v, g)]
        p = [pi - rate * (a / (1 - b1 ** t)) / (math.sqrt(c / (1 - b2 ** t)) + eps) for pi, a, c in zip(p, m, v)]
    return p


P = [0.3, -0.7, 1.1, 0.0, -2.0]


def drive(opt, grads, lrs=None):
    p = list(P)
    for k, g in enumerate(grads):
        if lrs is not None:
            opt.lr = lrs[k]
        p = opt.step(p, g)
    return p


def test_long_sgd_runs():
    g = gradients(25, 5, 7)
    for mu, nest, wd in [(0.0, False, 0.0), (0.9, False, 0.0), (0.9, True, 0.01), (0.5, False, 0.2), (0.99, True, 0.0)]:
        got = drive(SGD(0.03, momentum=mu, nesterov=nest, weight_decay=wd), g)
        assert close(got, ref_sgd_run(list(P), g, 0.03, mu, nest, wd)), (mu, nest, wd)


def test_long_adam_runs():
    g = gradients(30, 5, 11)
    for b1, b2, eps, wd in [(0.9, 0.999, 1e-8, 0.0), (0.0, 0.9, 1e-8, 0.0), (0.5, 0.0, 1e-3, 0.05), (0.9, 0.95, 1e-8, 0.1)]:
        got = drive(Adam(lr=0.01, betas=(b1, b2), eps=eps, weight_decay=wd), g)
        assert close(got, ref_adam_run(list(P), g, 0.01, b1, b2, eps, wd, False)), (b1, b2, eps, wd)
        got = drive(AdamW(lr=0.01, betas=(b1, b2), eps=eps, weight_decay=wd), g)
        assert close(got, ref_adam_run(list(P), g, 0.01, b1, b2, eps, wd, True)), (b1, b2, eps, wd)


def test_scheduled_lr_is_read_each_step():
    g = gradients(10, 5, 3)
    lrs = [0.1 * (k + 1) / 10 for k in range(10)]
    assert close(drive(SGD(1.0, momentum=0.9), g, lrs), ref_sgd_run(list(P), g, None, 0.9, False, 0.0, lrs))
    assert close(drive(AdamW(lr=1.0, weight_decay=0.1), g, lrs),
                 ref_adam_run(list(P), g, None, 0.9, 0.999, 1e-8, 0.1, True, lrs))


def test_adamw_with_zero_decay_equals_adam():
    g = gradients(8, 5, 5)
    assert close(drive(AdamW(lr=0.01, weight_decay=0.0), g), drive(Adam(lr=0.01), g))


def test_zero_gradient_and_zero_lr():
    assert close(Adam(lr=0.1).step([1.0, -1.0], [0.0, 0.0]), [1.0, -1.0])
    assert close(SGD(0.0, momentum=0.9).step([1.0], [5.0]), [1.0])


def test_more_validation():
    assert raises(ValueError, lambda: SGD(0.1, momentum=-0.5))
    assert raises(ValueError, lambda: SGD(0.1, weight_decay=-1.0))
    assert raises(ValueError, lambda: Adam(eps=-1e-8))
    assert raises(ValueError, lambda: Adam(weight_decay=-0.1))
    assert raises(ValueError, lambda: AdamW(lr=-0.1))
    opt = Adam()
    opt.step([1.0, 2.0], [0.1, 0.1])
    assert raises(ValueError, lambda: opt.step([1.0, 2.0, 3.0], [0.1, 0.1, 0.1]))
    s = SGD(0.1, momentum=0.9)
    s.step([1.0, 2.0], [0.1, 0.1])
    assert raises(ValueError, lambda: s.step([1.0], [0.1]))
    assert SGD(0.1, momentum=0.0, nesterov=False).step([], []) == []


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except Exception as e:  # noqa: BLE001
                failures += 1
                print(f"FAIL {name}: {e!r}")
    sys.exit(1 if failures else 0)
