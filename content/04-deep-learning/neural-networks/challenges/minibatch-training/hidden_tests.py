import copy
import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
batch_indices, train, accuracy, early_stopping = mod.batch_indices, mod.train, mod.accuracy, mod.early_stopping

KEYS = ("W1", "b1", "W2", "b2")


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def flat(params):
    out = []
    for key in KEYS:
        for v in params[key]:
            out.extend(v if isinstance(v, list) else [v])
    return out


def unflat(values, like):
    out, k = {}, 0
    for key in KEYS:
        if isinstance(like[key][0], list):
            rows = []
            for r in like[key]:
                rows.append(values[k:k + len(r)])
                k += len(r)
            out[key] = rows
        else:
            out[key] = values[k:k + len(like[key])]
            k += len(like[key])
    return out


def close(got, want, tol=1e-9):
    got, want = list(got), list(want)
    return len(got) == len(want) and all(math.isclose(g, w, rel_tol=tol, abs_tol=tol) for g, w in zip(got, want))


X = [[0.0, 0.0], [1.0, 0.2], [0.2, 1.0], [1.0, 1.0], [-0.5, 0.3], [0.8, -0.4], [0.1, 0.6]]
Y = [0, 1, 1, 1, 0, 0, 0]
START = {
    "W1": [[0.5, -0.3, 0.2], [0.1, 0.4, -0.6]],
    "b1": [0.1, 0.0, 0.05],
    "W2": [[0.3, -0.2], [-0.4, 0.5], [0.2, 0.1]],
    "b2": [0.0, 0.0],
}


def data_loss(p, rows, labels):
    total = 0.0
    for x, t in zip(rows, labels):
        h = [max(0.0, sum(x[i] * p["W1"][i][j] for i in range(len(x))) + p["b1"][j]) for j in range(len(p["b1"]))]
        z = [sum(h[j] * p["W2"][j][c] for j in range(len(h))) + p["b2"][c] for c in range(len(p["b2"]))]
        top = max(z)
        total += top + math.log(sum(math.exp(v - top) for v in z)) - z[t]
    return total / len(rows)


def test_lcg_and_fisher_yates_by_hand():
    # seed 5, epoch 0: one swap for n = 2. state = (1103515245 * 5 + 12345) % 2**31 = 1222621274, even, so j = 0
    assert batch_indices(2, 2, 0, 5) == [[1, 0]]
    assert batch_indices(3, 1, 2, 10) == [[1], [2], [0]]


def test_full_batch_step_is_minus_lr_times_the_penalised_gradient():
    lr, wd = 0.3, 0.2
    start = copy.deepcopy(START)
    start["b1"][1] = 0.02  # keep every hidden unit away from ReLU's corner at 0
    new, losses = train(copy.deepcopy(start), X, Y, lr, 1, 100, 9, weight_decay=wd)  # one batch holds everything
    base = flat(start)
    n_w1, n_b1, n_w2 = 6, 3, 6
    decayed = set(range(n_w1)) | set(range(n_w1 + n_b1, n_w1 + n_b1 + n_w2))
    h = 1e-6
    want = []
    for idx, v in enumerate(base):
        plus, minus = list(base), list(base)
        plus[idx] += h
        minus[idx] -= h
        g = (data_loss(unflat(plus, start), X, Y) - data_loss(unflat(minus, start), X, Y)) / (2 * h)
        if idx in decayed:
            g += wd * v
        want.append(v - lr * g)
    assert close(flat(new), want, tol=1e-6)
    assert math.isclose(losses[0], data_loss(start, X, Y), rel_tol=1e-9)  # the penalty is not in the loss


def test_epoch_loss_is_the_mean_over_examples():
    # lr = 0: the parameters never move, so every batch sees START
    per_example = [data_loss(START, [x], [t]) for x, t in zip(X, Y)]
    _, losses = train(copy.deepcopy(START), X, Y, 0.0, 3, 3, 42)
    assert close(losses, [sum(per_example) / 7] * 3)


def test_batch_size_one_runs_one_update_per_example():
    a, _ = train(copy.deepcopy(START), X, Y, 0.1, 1, 1, 4)
    p = copy.deepcopy(START)
    order = [b[0] for b in batch_indices(7, 1, 0, 4)]
    for i in order:
        p, _ = train(p, [X[i]], [Y[i]], 0.1, 1, 1, 0)
    assert close(flat(a), flat(p))


def test_different_seeds_give_different_orders():
    assert batch_indices(8, 8, 0, 1) != batch_indices(8, 8, 0, 2)
    assert batch_indices(8, 8, 0, 1) == batch_indices(8, 8, 0, 1)


def test_more_early_stopping_cases():
    assert early_stopping([1.0, 2.0, 3.0, 0.5], 2) == 3
    assert early_stopping([1.0, 2.0, 3.0, 4.0, 0.5], 2) == 0
    assert early_stopping([4.0, 3.0, 2.0, 1.0], 0) == 3
    assert early_stopping([1.0, 1.0, 1.0], 10) == 0
    assert early_stopping([3.0, 4.0, 2.0, 5.0, 1.0], 1) == 4   # the wait restarts after each improvement
    assert raises(ValueError, lambda: early_stopping([1.0], -1))


def test_accuracy_is_a_fraction_and_checks_lengths():
    final, _ = train(copy.deepcopy(START), X, Y, 0.5, 100, 3, 42)
    assert accuracy(final, X, Y) == 1.0
    assert math.isclose(accuracy(final, X, [1 - t for t in Y]), 0.0)
    assert raises(ValueError, lambda: accuracy(START, X, Y[:3]))


def test_negative_weight_decay_and_empty_data_raise():
    assert raises(ValueError, lambda: train(START, X, Y, 0.5, 1, 3, 42, weight_decay=-0.1))
    assert raises(ValueError, lambda: train(START, [], [], 0.5, 1, 3, 42))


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
