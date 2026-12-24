import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
SGD, Adam, AdamW = mod.SGD, mod.Adam, mod.AdamW


# ---------- a separate reference: whole-list, closed-over state, written differently ----------

def ref_sgd(lr, momentum=0.0, nesterov=False, weight_decay=0.0):
    state = {"buf": None}

    def step(params, grads, lr_now=None):
        rate = lr if lr_now is None else lr_now
        d = [g + weight_decay * p for p, g in zip(params, grads)]
        if momentum:
            if state["buf"] is None:
                state["buf"] = list(d)
            else:
                state["buf"] = [momentum * b + x for b, x in zip(state["buf"], d)]
            if nesterov:
                d = [x + momentum * b for x, b in zip(d, state["buf"])]
            else:
                d = list(state["buf"])
        return [p - rate * x for p, x in zip(params, d)]

    return step


def ref_adam(lr=0.001, b1=0.9, b2=0.999, eps=1e-8, wd=0.0, decoupled=False):
    state = {"t": 0, "m": None, "v": None}

    def step(params, grads):
        n = len(params)
        if state["m"] is None:
            state["m"], state["v"] = [0.0] * n, [0.0] * n
        state["t"] += 1
        t = state["t"]
        if decoupled:
            base = [p * (1 - lr * wd) for p in params]
            g = list(grads)
        else:
            base = list(params)
            g = [gi + wd * p for gi, p in zip(grads, params)]
        state["m"] = [b1 * m + (1 - b1) * x for m, x in zip(state["m"], g)]
        state["v"] = [b2 * v + (1 - b2) * x * x for v, x in zip(state["v"], g)]
        return [
            q - lr * (m / (1 - b1 ** t)) / (math.sqrt(v / (1 - b2 ** t)) + eps)
            for q, m, v in zip(base, state["m"], state["v"])
        ]

    return step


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


P0 = [0.5, -1.2, 2.0]
GRADS = [[0.3, -0.8, 1.5], [0.1, 0.4, -0.6], [-0.2, 0.9, 0.05], [0.7, -0.3, 0.2]]


def run(opt, ref, grads=GRADS, p0=P0):
    p, q = list(p0), list(p0)
    for g in grads:
        p = opt.step(p, g)
        q = ref(q, g)
        assert close(p, q), (p, q)
    return p


def test_plain_sgd_is_exact():
    run(SGD(0.1), ref_sgd(0.1))
    assert close(SGD(0.5).step([1.0, 2.0], [0.2, -0.4]), [0.9, 2.2])


def test_momentum_first_step_uses_the_gradient_itself():
    # PyTorch sets the buffer to the gradient on the first step, so step 1 equals plain SGD
    first = SGD(0.1, momentum=0.9).step([1.0], [2.0])
    assert close(first, [0.8])
    opt = SGD(0.1, momentum=0.9)
    p = opt.step([1.0], [2.0])
    p = opt.step(p, [1.0])  # buffer = 0.9 * 2 + 1 = 2.8
    assert close(p, [0.8 - 0.28])
    run(SGD(0.05, momentum=0.9), ref_sgd(0.05, momentum=0.9))


def test_nesterov_is_exact():
    opt = SGD(0.1, momentum=0.5, nesterov=True)
    p = opt.step([1.0], [2.0])  # buf = 2, step = 2 + 0.5 * 2 = 3
    assert close(p, [0.7])
    p = opt.step(p, [1.0])  # buf = 0.5 * 2 + 1 = 2, step = 1 + 0.5 * 2 = 2
    assert close(p, [0.5])
    run(SGD(0.05, momentum=0.9, nesterov=True), ref_sgd(0.05, momentum=0.9, nesterov=True))


def test_sgd_weight_decay_goes_into_the_gradient():
    assert close(SGD(0.1, weight_decay=0.5).step([2.0], [1.0]), [2.0 - 0.1 * (1.0 + 1.0)])
    run(SGD(0.05, momentum=0.9, weight_decay=0.1), ref_sgd(0.05, momentum=0.9, weight_decay=0.1))


def test_lr_changed_between_steps_scales_the_whole_step():
    # PyTorch form: buffer holds gradients, the CURRENT lr multiplies the whole step.
    opt, ref = SGD(0.1, momentum=0.9), ref_sgd(0.1, momentum=0.9)
    p = q = [1.0, -1.0]
    for lr, g in [(0.1, [1.0, 2.0]), (0.01, [1.0, 2.0]), (0.5, [-1.0, 0.5])]:
        opt.lr = lr
        p = opt.step(p, g)
        q = ref(q, g, lr_now=lr)
        assert close(p, q), (p, q)


def test_adam_is_exact_over_several_steps():
    run(Adam(lr=0.01), ref_adam(lr=0.01))
    run(Adam(lr=0.02, betas=(0.8, 0.99), eps=1e-6, weight_decay=0.1),
        ref_adam(lr=0.02, b1=0.8, b2=0.99, eps=1e-6, wd=0.1))


def test_adam_first_step_is_about_lr_whatever_the_gradient_scale():
    for scale in (1e-3, 1.0, 1e3):
        p = Adam(lr=0.01).step([0.0, 0.0], [scale, -scale])
        assert math.isclose(p[0], -0.01, rel_tol=1e-4) and math.isclose(p[1], 0.01, rel_tol=1e-4), p


def test_eps_is_added_after_the_square_root():
    p = Adam(lr=1.0, eps=0.1).step([0.0], [0.3])  # 0.3 / (0.3 + 0.1)
    assert close(p, [-0.75])


def test_adamw_decays_before_the_adam_step_and_differs_from_adam():
    p = AdamW(lr=0.1, weight_decay=0.5).step([2.0], [0.0])  # 2 * (1 - 0.05); zero gradient adds nothing
    assert close(p, [1.9])
    run(AdamW(lr=0.01, weight_decay=0.1), ref_adam(lr=0.01, wd=0.1, decoupled=True))
    a = run(Adam(lr=0.01, weight_decay=0.1), ref_adam(lr=0.01, wd=0.1))
    w = run(AdamW(lr=0.01, weight_decay=0.1), ref_adam(lr=0.01, wd=0.1, decoupled=True))
    assert max(abs(x - y) for x, y in zip(a, w)) > 1e-4


def test_defaults_match_pytorch():
    run(Adam(), ref_adam())
    run(AdamW(), ref_adam(wd=0.01, decoupled=True))


def test_inputs_are_not_mutated_and_a_new_list_is_returned():
    for opt in (SGD(0.1, momentum=0.9, weight_decay=0.1), Adam(lr=0.1, weight_decay=0.1), AdamW(lr=0.1)):
        params, grads = [1.0, 2.0], [0.5, -0.5]
        out = opt.step(params, grads)
        out2 = opt.step(out, grads)
        assert params == [1.0, 2.0] and grads == [0.5, -0.5]
        assert out is not params and out2 is not out and len(out2) == 2


def test_each_instance_keeps_its_own_state():
    a, b = Adam(lr=0.1), Adam(lr=0.1)
    ra, rb = ref_adam(lr=0.1), ref_adam(lr=0.1)
    pa = pb = qa = qb = [1.0]
    for g in ([1.0], [0.5], [-2.0]):
        pa, qa = a.step(pa, g), ra(qa, g)
        pb, qb = b.step(pb, [3 * g[0]]), rb(qb, [3 * g[0]])
    assert close(pa, qa) and close(pb, qb)
    s1, s2 = SGD(0.1, momentum=0.9), SGD(0.1, momentum=0.9)
    s1.step([0.0], [1.0])
    assert close(s2.step([0.0], [1.0]), [-0.1])


def test_bad_arguments_raise_value_error():
    assert raises(ValueError, lambda: SGD(-0.1))
    assert raises(ValueError, lambda: SGD(0.1, nesterov=True))
    assert raises(ValueError, lambda: Adam(lr=-1.0))
    assert raises(ValueError, lambda: Adam(betas=(1.0, 0.999)))
    assert raises(ValueError, lambda: Adam(betas=(0.9, -0.1)))
    assert raises(ValueError, lambda: AdamW(betas=(0.9, 1.0)))
    assert raises(ValueError, lambda: SGD(0.1).step([1.0, 2.0], [1.0]))
    assert raises(ValueError, lambda: Adam().step([1.0], [1.0, 2.0]))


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
