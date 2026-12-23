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


X = [[1.0, -2.0], [0.5, 0.0], [-1.0, 1.5]]
Y = [0, 1, 1]
W1 = [[0.2, -0.5, 0.1], [0.4, 0.3, -0.2]]
B1 = [0.0, 0.1, -0.1]
W2 = [[0.3, -0.1], [-0.2, 0.4], [0.5, 0.2]]
B2 = [0.05, -0.05]

WANT_LOGITS = [[0.25, 0.03], [0.08, -0.06], [-0.04, 0.33]]
WANT_LOSS = 0.6266477170061261
WANT_GRADS = [
    [[-0.018809273198415015, 0.081708204313444, -0.044522076489278514],
     [0.08170820431344397, -0.122562306470166, 0.08904415297855703]],
    [0.12579786223005793, -0.081708204313444, -0.044522076489278514],
    [[0.07230356771423649, -0.07230356771423649],
     [0.14298935754852696, -0.14298935754852699],
     [-0.05936276865237136, 0.05936276865237137]],
    [0.16608773394421641, -0.16608773394421641],
]
WANT_DX = [[-0.004452207648927851, 0.008904415297855703],
           [0.014265145204219055, 0.02853029040843811],
           [0.05174852939851453, -0.002723606810448139]]


def make_net():
    return Sequential([Dense(W1, B1), ReLU(), Dense(W2, B2)])


def one_pass(net):
    logits = net.forward(X)
    loss, dlogits = softmax_cross_entropy(logits, Y)
    dX = net.backward(dlogits)
    return logits, loss, dX


def reference_loss(w1, b1, w2, b2):
    total = 0.0
    for x, y in zip(X, Y):
        h = [max(0.0, sum(x[i] * w1[i][j] for i in range(2)) + b1[j]) for j in range(3)]
        z = [sum(h[j] * w2[j][c] for j in range(3)) + b2[c] for c in range(2)]
        total += math.log(sum(math.exp(v) for v in z)) - z[y]
    return total / len(X)


def test_forward_and_loss_values():
    logits, loss, _ = one_pass(make_net())
    assert close(logits, WANT_LOGITS)
    assert math.isclose(loss, WANT_LOSS, rel_tol=1e-9)


def test_gradients_and_dx_match_reference():
    net = make_net()
    _, _, dX = one_pass(net)
    pairs = net.params()
    assert len(pairs) == 4
    assert close([g for _, g in pairs], WANT_GRADS)
    assert close(dX, WANT_DX)


def test_gradients_match_central_differences():
    net = make_net()
    one_pass(net)
    grads = flat([g for _, g in net.params()])
    base = [copy.deepcopy(W1), list(B1), copy.deepcopy(W2), list(B2)]
    h = 1e-6
    k = 0
    for which in range(4):
        for idx in range(len(flat(base[which]))):
            plus, minus = copy.deepcopy(base), copy.deepcopy(base)
            for arr, delta in ((plus, h), (minus, -h)):
                target = arr[which]
                if isinstance(target[0], list):
                    cols = len(target[0])
                    target[idx // cols][idx % cols] += delta
                else:
                    target[idx] += delta
            numeric = (reference_loss(*plus) - reference_loss(*minus)) / (2 * h)
            assert math.isclose(grads[k], numeric, rel_tol=1e-5, abs_tol=1e-7), (which, idx)
            k += 1


def test_backward_adds_into_the_grads():
    net = make_net()
    one_pass(net)
    one_pass(net)  # no zero_grad in between: the grads add up
    assert close([g for _, g in net.params()], [[[2 * v for v in r] for r in WANT_GRADS[0]], [2 * v for v in WANT_GRADS[1]],
                                                [[2 * v for v in r] for r in WANT_GRADS[2]], [2 * v for v in WANT_GRADS[3]]])
    net.zero_grad()
    assert all(v == 0.0 for v in flat([g for _, g in net.params()]))
    one_pass(net)
    assert close([g for _, g in net.params()], WANT_GRADS)


def test_zero_grad_works_in_place():
    net = make_net()
    one_pass(net)
    grads = [g for _, g in net.params()]
    net.zero_grad()
    assert all(v == 0.0 for v in flat(grads))


def test_step_is_in_place_sgd():
    net = make_net()
    one_pass(net)
    values = [v for v, _ in net.params()]
    net.step(0.5)
    after = [v for v, _ in net.params()]
    assert all(a is b for a, b in zip(values, after))
    start = [W1, B1, W2, B2]
    want = [[s - 0.5 * g for s, g in zip(flat(sv), flat(gv))] for sv, gv in zip(start, WANT_GRADS)]
    assert close(after, want)
    assert net.layers[0].W is values[0] and net.layers[2].b is values[3]


def test_layers_copy_their_starting_weights():
    w, b = copy.deepcopy(W1), list(B1)
    net = Sequential([Dense(w, b), ReLU(), Dense(copy.deepcopy(W2), list(B2))])
    one_pass(net)
    net.step(1.0)
    assert w == W1 and b == B1


def test_bad_shapes_raise_value_error():
    assert raises(ValueError, lambda: Dense(W1, [0.0, 0.0]))
    assert raises(ValueError, lambda: Dense([[1.0, 2.0], [3.0]], [0.0, 0.0]))
    assert raises(ValueError, lambda: Dense(W1, B1).forward([[1.0, 2.0, 3.0]]))
    assert raises(ValueError, lambda: Dense(W1, B1).forward([]))
    layer = Dense(W1, B1)
    layer.forward(X)
    assert raises(ValueError, lambda: layer.backward([[0.0, 0.0, 0.0]]))       # 1 row, forward had 3
    assert raises(ValueError, lambda: layer.backward([[0.0, 0.0]] * 3))        # 2 columns, output has 3
    assert raises(ValueError, lambda: softmax_cross_entropy(WANT_LOGITS, [0, 1]))
    assert raises(ValueError, lambda: softmax_cross_entropy(WANT_LOGITS, [0, 2, 1]))
    assert raises(ValueError, lambda: softmax_cross_entropy(WANT_LOGITS, [0, -1, 1]))


def test_forward_and_backward_do_not_change_inputs():
    x, dz = copy.deepcopy(X), [[-1.0, 2.0], [0.0, 3.0]]
    net = make_net()
    out = net.forward(x)
    assert x == X
    relu = ReLU()
    zin = [[-1.0, 2.0], [0.0, -3.0]]
    relu.forward(zin)
    relu.backward(dz)
    assert zin == [[-1.0, 2.0], [0.0, -3.0]] and dz == [[-1.0, 2.0], [0.0, 3.0]]
    keep = copy.deepcopy(out)
    softmax_cross_entropy(out, Y)
    assert out == keep


def test_relu_gradient_is_zero_at_zero():
    relu = ReLU()
    assert relu.forward([[2.0, 0.0, -1.0]]) == [[2.0, 0.0, 0.0]]
    assert relu.backward([[5.0, 5.0, 5.0]]) == [[5.0, 0.0, 0.0]]


def test_dropout_in_train_and_eval_mode():
    draws = iter([0.9, 0.1, 0.6, 0.3])
    drop = Dropout(0.5, lambda: next(draws))
    assert drop.forward([[1.0, 2.0], [3.0, 4.0]]) == [[2.0, 0.0], [6.0, 0.0]]
    assert drop.backward([[1.0, 1.0], [1.0, 1.0]]) == [[2.0, 0.0], [2.0, 0.0]]
    calls = []
    net = Sequential([Dropout(0.5, lambda: calls.append(1) or 0.0)])
    net.eval()
    assert net.forward([[1.0, 2.0]]) == [[1.0, 2.0]] and calls == []
    assert net.backward([[3.0, 4.0]]) == [[3.0, 4.0]]


def test_softmax_cross_entropy_is_stable():
    loss, d = softmax_cross_entropy([[1000.0, 1001.0], [0.0, 0.0]], [1, 0])
    want0 = math.log(1 + math.exp(-1.0))
    assert math.isclose(loss, (want0 + math.log(2.0)) / 2, rel_tol=1e-9)
    p1 = 1 / (1 + math.exp(-1.0))
    assert close(d, [[(1 - p1) / 2, (p1 - 1) / 2], [-0.25, 0.25]])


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
