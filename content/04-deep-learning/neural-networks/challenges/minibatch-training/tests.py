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


def close(got, want, tol=1e-9):
    got, want = list(got), list(want)
    return len(got) == len(want) and all(math.isclose(g, w, rel_tol=tol, abs_tol=tol) for g, w in zip(got, want))


# a tiny 2D dataset: class 1 when x0 + x1 > 0.9
X = [[0.0, 0.0], [1.0, 0.2], [0.2, 1.0], [1.0, 1.0], [-0.5, 0.3], [0.8, -0.4], [0.1, 0.6]]
Y = [0, 1, 1, 1, 0, 0, 0]
START = {
    "W1": [[0.5, -0.3, 0.2], [0.1, 0.4, -0.6]],
    "b1": [0.1, 0.0, 0.05],
    "W2": [[0.3, -0.2], [-0.4, 0.5], [0.2, 0.1]],
    "b2": [0.0, 0.0],
}


def wnorm(params):
    return sum(v * v for key in ("W1", "W2") for row in params[key] for v in row)


def test_first_epoch_order_is_exact():
    assert batch_indices(7, 3, 0, 42) == [[6, 0, 1], [5, 3, 2], [4]]
    assert batch_indices(5, 2, 0, 7) == [[0, 2], [3, 4], [1]]


def test_every_epoch_reshuffles():
    assert batch_indices(7, 3, 1, 42) == [[0, 4, 5], [3, 6, 1], [2]]
    for epoch in range(4):
        got = sorted(i for b in batch_indices(10, 4, epoch, 3) for i in b)
        assert got == list(range(10))


def test_batch_sizes_and_errors():
    assert [len(b) for b in batch_indices(10, 4, 0, 1)] == [4, 4, 2]
    assert batch_indices(4, 4, 3, 0) == [[1, 2, 3, 0]]
    assert batch_indices(0, 3, 0, 1) == []
    assert raises(ValueError, lambda: batch_indices(5, 0, 0, 1))
    assert raises(ValueError, lambda: batch_indices(-1, 2, 0, 1))


def test_one_epoch_gives_exact_params_and_loss():
    new, losses = train(copy.deepcopy(START), X, Y, 0.5, 1, 3, 42)
    assert close(losses, [0.7663397780181394])
    want = {
        "W1": [[0.4278786037863272, -0.16071199586670346, 0.1948373249356098],
               [0.02261702742820554, 0.3497392182278055, -0.6041859731419822]],
        "b1": [0.08295829488047392, -0.26624153829660624, 0.054067777257155364],
        "W2": [[0.19506043935884476, -0.09506043935884478], [-0.32064200266262827, 0.42064200266262824],
               [0.22144758306391538, 0.07855241693608463]],
        "b2": [0.24245548298102265, -0.24245548298102265],
    }
    assert close(flat(new), flat(want))


def test_one_epoch_with_weight_decay_is_exact():
    new, losses = train(copy.deepcopy(START), X, Y, 0.5, 1, 3, 42, weight_decay=0.1)
    assert close(losses, [0.7615794337104577])
    want = {
        "W1": [[0.3645121034180131, -0.1341653686187367, 0.16682539821446019],
               [0.016737017184658066, 0.29940839875944425, -0.5182076969906751]],
        "b1": [0.0866695845581292, -0.23869292797726052, 0.05379899983406926],
        "W2": [[0.16268705612981055, -0.07694955612981055], [-0.27345469229299474, 0.3591921922929947],
               [0.19132759838668764, 0.06588490161331241]],
        "b2": [0.23777146245690028, -0.2377714624569003],
    }
    assert close(flat(new), flat(want))


def test_loss_falls_and_the_data_is_learned():
    final, losses = train(copy.deepcopy(START), X, Y, 0.5, 100, 3, 42)
    assert len(losses) == 100
    assert losses[-1] < 0.1 * losses[0]
    assert accuracy(START, X, Y) < 1.0 and accuracy(final, X, Y) == 1.0


def test_weight_decay_keeps_weights_smaller():
    plain, _ = train(copy.deepcopy(START), X, Y, 0.5, 60, 3, 42)
    decayed, _ = train(copy.deepcopy(START), X, Y, 0.5, 60, 3, 42, weight_decay=0.05)
    assert wnorm(decayed) < 0.5 * wnorm(plain)


def test_accuracy_values():
    assert math.isclose(accuracy(START, X, Y), 3 / 7)
    tie = {"W1": [[0.0]], "b1": [0.0], "W2": [[0.0, 0.0]], "b2": [0.0, 0.0]}
    assert accuracy(tie, [[1.0], [2.0]], [0, 0]) == 1.0  # a tie picks the lowest class
    assert raises(ValueError, lambda: accuracy(START, [], []))


def test_early_stopping_edge_cases():
    assert early_stopping([2.0, 1.0, 1.0, 3.0], 5) == 1          # a tie keeps the earliest
    assert early_stopping([3.0, 2.0, 2.0, 1.0], 0) == 1          # patience 0 stops at the first non-improvement
    assert early_stopping([3.0, 2.0, 2.0, 1.0], 1) == 3
    assert early_stopping([5.0], 0) == 0
    assert raises(ValueError, lambda: early_stopping([], 2))


def test_train_does_not_modify_inputs_and_checks_arguments():
    params, x, y = copy.deepcopy(START), copy.deepcopy(X), list(Y)
    train(params, x, y, 0.5, 2, 3, 42, weight_decay=0.1)
    assert params == START and x == X and y == Y
    final, losses = train(params, x, y, 0.5, 0, 3, 42)
    assert losses == [] and final == START
    assert raises(ValueError, lambda: train(START, X, Y[:-1], 0.5, 1, 3, 42))
    assert raises(ValueError, lambda: train(START, X, Y, 0.5, -1, 3, 42))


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
