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
    for key in ("W1", "b1", "W2", "b2"):
        for v in params[key]:
            out.extend(v if isinstance(v, list) else [v])
    return out


def close(got, want, tol=1e-9):
    got, want = list(got), list(want)
    return len(got) == len(want) and all(math.isclose(g, w, rel_tol=tol, abs_tol=tol) for g, w in zip(got, want))


X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
Y = [0, 1, 1, 0]
START = {
    "W1": [[0.5, -0.4, 0.3], [-0.6, 0.45, 0.2]],
    "b1": [0.1, -0.1, 0.05],
    "W2": [[0.7], [-0.5], [0.3]],
    "b2": [0.0],
}


def predict(params, x):
    h = len(params["b1"])
    a = [math.tanh(sum(x[i] * params["W1"][i][j] for i in range(len(x))) + params["b1"][j]) for j in range(h)]
    z = sum(a[j] * params["W2"][j][0] for j in range(h)) + params["b2"][0]
    return 1 / (1 + math.exp(-z))


def test_one_step_matches_reference():
    # computed separately, one example at a time, with lr = 0.5
    new, loss = train_step(copy.deepcopy(START), X, Y, 0.5)
    assert math.isclose(loss, 0.7179413885380984, rel_tol=1e-9)
    want = {
        "W1": [[0.47297932934012465, -0.38232881029607535, 0.2956966693383489],
               [-0.6060728594969449, 0.4504686622931064, 0.2059777150424825]],
        "b1": [0.06825189243949305, -0.08273635673635174, 0.046994624540279244],
        "W2": [[0.6806745953222713], [-0.48366650914986614], [0.294993322924228]],
        "b2": [-0.0180195062466207],
    }
    assert close(flat(new), flat(want))


def test_new_params_keep_the_layout():
    new, _ = train_step(copy.deepcopy(START), X, Y, 0.5)
    assert len(new["W1"]) == 2 and all(len(r) == 3 for r in new["W1"])
    assert len(new["b1"]) == 3
    assert len(new["W2"]) == 3 and all(len(r) == 1 for r in new["W2"])
    assert len(new["b2"]) == 1


def test_step_is_minus_lr_times_the_numerical_gradient():
    lr = 0.1
    new, _ = train_step(copy.deepcopy(START), X, Y, lr)
    grads = [(old - nw) / lr for old, nw in zip(flat(START), flat(new))]
    numeric = []
    h = 1e-6
    for key in ("W1", "b1", "W2", "b2"):
        rows = START[key] if isinstance(START[key][0], list) else [START[key]]
        for r in range(len(rows)):
            for c in range(len(rows[r])):
                losses = []
                for sign in (1, -1):
                    p = copy.deepcopy(START)
                    target = p[key][r] if isinstance(p[key][0], list) else p[key]
                    target[c] += sign * h
                    losses.append(train_step(p, X, Y, 0.0)[1])
                numeric.append((losses[0] - losses[1]) / (2 * h))
    assert close(grads, numeric, 1e-6)


def test_loss_goes_down_over_the_first_steps():
    _, losses = train(copy.deepcopy(START), X, Y, 0.5, 20)
    assert len(losses) == 20
    assert math.isclose(losses[0], 0.7179413885380984, rel_tol=1e-9)
    assert all(b < a for a, b in zip(losses, losses[1:]))


def test_learns_xor():
    final, losses = train(copy.deepcopy(START), X, Y, 0.5, 2000)
    assert len(losses) == 2000 and losses[-1] < 0.01
    assert [predict(final, x) > 0.5 for x in X] == [False, True, True, False]


def test_zero_steps_and_errors():
    final, losses = train(copy.deepcopy(START), X, Y, 0.5, 0)
    assert losses == [] and final == START
    assert raises(ValueError, lambda: train(START, X, Y, 0.5, -1))
    assert raises(ValueError, lambda: train_step(START, X, [0, 1, 1], 0.5))


def test_inputs_are_not_modified():
    params, x, y = copy.deepcopy(START), copy.deepcopy(X), list(Y)
    train_step(params, x, y, 0.5)
    train(params, x, y, 0.5, 5)
    assert params == START and x == X and y == Y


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
