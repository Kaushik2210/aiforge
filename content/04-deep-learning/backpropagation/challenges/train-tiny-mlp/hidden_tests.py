import copy
import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
train_step, train = mod.train_step, mod.train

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


def close(got, want, tol=1e-9):
    got, want = list(got), list(want)
    return len(got) == len(want) and all(math.isclose(g, w, rel_tol=tol, abs_tol=tol) for g, w in zip(got, want))


def reference_loss(params, X, y):
    total = 0.0
    for x, t in zip(X, y):
        h = len(params["b1"])
        a = [math.tanh(sum(x[i] * params["W1"][i][j] for i in range(len(x))) + params["b1"][j]) for j in range(h)]
        z = sum(a[j] * params["W2"][j][0] for j in range(h)) + params["b2"][0]
        p = 1 / (1 + math.exp(-z))
        total -= t * math.log(p) + (1 - t) * math.log(1 - p)
    return total / len(X)


def numeric_gradient(params, X, y, h=1e-6):
    out = []
    for key in KEYS:
        rows = params[key] if isinstance(params[key][0], list) else [params[key]]
        for r in range(len(rows)):
            for c in range(len(rows[r])):
                vals = []
                for sign in (1, -1):
                    p = copy.deepcopy(params)
                    target = p[key][r] if isinstance(p[key][0], list) else p[key]
                    target[c] += sign * h
                    vals.append(reference_loss(p, X, y))
                out.append((vals[0] - vals[1]) / (2 * h))
    return out


TWO = {"W1": [[1.2, -0.7], [0.4, 0.9]], "b1": [-0.3, 0.2], "W2": [[-1.1], [0.8]], "b2": [0.25]}
X3 = [[0.5, -1.0], [2.0, 0.3], [-1.5, 0.8]]
Y3 = [1, 0, 1]


def test_two_hidden_units_three_rows():
    lr = 0.3
    new, loss = train_step(copy.deepcopy(TWO), X3, Y3, lr)
    assert math.isclose(loss, reference_loss(TWO, X3, Y3), rel_tol=1e-9)
    grads = [(old - nw) / lr for old, nw in zip(flat(TWO), flat(new))]
    assert close(grads, numeric_gradient(TWO, X3, Y3), 1e-6)


def test_every_parameter_moves_on_xor():
    start = {"W1": [[0.5, -0.4, 0.3], [-0.6, 0.45, 0.2]], "b1": [0.1, -0.1, 0.05], "W2": [[0.7], [-0.5], [0.3]], "b2": [0.0]}
    X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
    new, _ = train_step(copy.deepcopy(start), X, [0, 1, 1, 0], 0.5)
    assert all(abs(a - b) > 1e-6 for a, b in zip(flat(start), flat(new)))


def test_train_matches_repeated_steps():
    p = copy.deepcopy(TWO)
    expected = []
    for _ in range(3):
        p, loss = train_step(p, X3, Y3, 0.2)
        expected.append(loss)
    final, losses = train(copy.deepcopy(TWO), X3, Y3, 0.2, 3)
    assert close(losses, expected, 1e-12)
    assert close(flat(final), flat(p), 1e-12)


def test_zero_learning_rate_changes_nothing():
    new, loss = train_step(copy.deepcopy(TWO), X3, Y3, 0.0)
    assert close(flat(new), flat(TWO), 0.0) and loss > 0


def test_results_are_new_lists():
    params = copy.deepcopy(TWO)
    final, _ = train(params, X3, Y3, 0.1, 0)
    final["W1"][0][0] = 99.0
    final["b2"][0] = 99.0
    assert params == TWO
    new, _ = train_step(params, X3, Y3, 0.1)
    new["W2"][0][0] = 99.0
    assert params == TWO


def test_errors():
    assert raises(ValueError, lambda: train_step(TWO, [], [], 0.1))
    assert raises(ValueError, lambda: train_step(TWO, X3, [1, 0], 0.1))
    assert raises(ValueError, lambda: train(TWO, X3, Y3, 0.1, -3))


def test_inputs_not_modified_two_units():
    params, x, y = copy.deepcopy(TWO), copy.deepcopy(X3), list(Y3)
    train(params, x, y, 0.3, 4)
    assert params == TWO and x == X3 and y == Y3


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
