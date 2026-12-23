import copy
import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
Dense, ReLU, Dropout, Sequential = mod.Dense, mod.ReLU, mod.Dropout, mod.Sequential
softmax_cross_entropy = mod.softmax_cross_entropy


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def flat(v):
    out = []
    for x in v:
        out.extend(flat(x) if isinstance(x, list) else [x])
    return out


def close(got, want, tol=1e-9):
    got, want = flat(got), flat(want)
    return len(got) == len(want) and all(math.isclose(g, w, rel_tol=tol, abs_tol=tol) for g, w in zip(got, want))


def test_dense_rules_with_a_batch_that_differs_from_the_width():
    # n = 4 rows, d = 1 input, m = 2 outputs: db sums over the 4 rows
    layer = Dense([[2.0, -1.0]], [0.5, 0.0])
    assert layer.forward([[1.0], [2.0], [0.0], [-1.0]]) == [[2.5, -1.0], [4.5, -2.0], [0.5, 0.0], [-1.5, 1.0]]
    dX = layer.backward([[1.0, 0.0], [0.0, 1.0], [2.0, 2.0], [1.0, -1.0]])
    assert close(dX, [[2.0], [-1.0], [2.0], [3.0]])
    assert close(layer.dW, [[0.0, 3.0]])
    assert close(layer.db, [4.0, 2.0])


def test_backward_uses_a_copy_of_the_input_seen_in_forward():
    layer = Dense([[1.0], [1.0]], [0.0])
    x = [[1.0, 2.0]]
    layer.forward(x)
    x[0][0] = 100.0  # the caller changes its list after forward
    layer.backward([[1.0]])
    assert close(layer.dW, [[1.0], [2.0]])


def test_backward_uses_the_latest_forward():
    layer = Dense([[1.0]], [0.0])
    layer.forward([[5.0]])
    layer.forward([[3.0]])
    layer.backward([[2.0]])
    assert close(layer.dW, [[6.0]]) and close(layer.db, [2.0])


def test_backward_before_forward_raises():
    assert raises(RuntimeError, lambda: Dense([[1.0]], [0.0]).backward([[1.0]]))
    assert raises(RuntimeError, lambda: ReLU().backward([[1.0]]))


def test_relu_backward_checks_shape_and_masks_by_input():
    relu = ReLU()
    relu.forward([[3.0, -2.0]])
    assert relu.backward([[-4.0, 7.0]]) == [[-4.0, 0.0]]
    assert raises(ValueError, lambda: relu.backward([[1.0, 2.0, 3.0]]))


def test_dropout_scaling_and_mask_reuse():
    draws = iter([0.2, 0.8, 0.25, 0.1, 0.99, 0.5])
    drop = Dropout(0.25, lambda: next(draws))
    out = drop.forward([[4.0, 4.0, 4.0], [8.0, 8.0, 8.0]])
    k = 1 / 0.75
    assert close(out, [[0.0, 4 * k, 4 * k], [0.0, 8 * k, 8 * k]])
    assert close(drop.backward([[3.0, 3.0, 3.0], [1.0, 1.0, 1.0]]), [[0.0, 3 * k, 3 * k], [0.0, k, k]])
    assert raises(ValueError, lambda: Dropout(1.0, lambda: 0.5))
    assert raises(ValueError, lambda: Dropout(-0.1, lambda: 0.5))


def test_train_and_eval_switch_every_layer():
    net = Sequential([Dense([[1.0]], [0.0]), Dropout(0.5, lambda: 0.0), ReLU()])
    assert all(layer.training for layer in net.layers)
    net.eval()
    assert not any(layer.training for layer in net.layers)
    assert net.forward([[2.0]]) == [[2.0]]
    net.train()
    assert all(layer.training for layer in net.layers)
    assert net.forward([[2.0]]) == [[0.0]]  # every draw is 0.0 < 0.5, so it is dropped


def test_params_order_and_relu_has_none():
    a, b = Dense([[1.0, 2.0]], [0.0, 0.0]), Dense([[1.0], [1.0]], [3.0])
    net = Sequential([a, ReLU(), b])
    pairs = net.params()
    assert [p for p, _ in pairs] == [a.W, a.b, b.W, b.b]
    assert pairs[0][0] is a.W and pairs[1][1] is a.db and pairs[3][0] is b.b


def test_step_with_lr_zero_changes_nothing_and_grads_stay():
    net = Sequential([Dense([[1.0, -1.0]], [0.5, 0.5])])
    out = net.forward([[2.0]])
    _, d = softmax_cross_entropy(out, [1])
    net.backward(d)
    before = copy.deepcopy(net.params())
    net.step(0.0)
    assert net.params() == before


def test_mean_loss_gradient_does_not_depend_on_duplicating_rows():
    logits, labels = [[0.3, -0.2, 1.0]], [2]
    l1, d1 = softmax_cross_entropy(logits, labels)
    l2, d2 = softmax_cross_entropy(logits * 2, labels * 2)
    assert math.isclose(l1, l2, rel_tol=1e-12)
    assert close(d2, [[v / 2 for v in d1[0]]] * 2)
    assert all(abs(sum(r)) < 1e-12 for r in d2)


def test_sequential_backward_returns_input_gradient():
    net = Sequential([Dense([[2.0], [3.0]], [0.0]), Dense([[-1.0]], [0.0])])
    net.forward([[1.0, 1.0]])
    assert close(net.backward([[1.0]]), [[-2.0, -3.0]])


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
