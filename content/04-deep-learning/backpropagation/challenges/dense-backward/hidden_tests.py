import copy
import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
dense_forward, dense_backward = mod.dense_forward, mod.dense_backward
relu_backward, tanh_backward = mod.relu_backward, mod.tanh_backward
softmax_cross_entropy = mod.softmax_cross_entropy


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def flat(M):
    if M and isinstance(M[0], list):
        return [x for row in M for x in row]
    return list(M)


def close(got, want, tol=1e-9):
    got, want = flat(got), flat(want)
    return len(got) == len(want) and all(math.isclose(g, w, rel_tol=tol, abs_tol=tol) for g, w in zip(got, want))


def numeric_grad(f, M, h=1e-6):
    rows = M if isinstance(M[0], list) else [M]
    grads = []
    for r in rows:
        out = []
        for j in range(len(r)):
            old = r[j]
            r[j] = old + h
            up = f()
            r[j] = old - h
            down = f()
            r[j] = old
            out.append((up - down) / (2 * h))
        grads.append(out)
    return grads if isinstance(M[0], list) else grads[0]


def test_two_layer_chain_with_relu_and_tanh():
    # X (4x3) -> dense (3x2) -> relu -> dense (2x3) -> tanh -> dense (3x2) -> softmax CE
    X = [[0.2, -0.5, 1.0], [1.5, 0.1, -0.3], [-0.8, 0.7, 0.4], [0.05, -1.1, 0.6]]
    W1 = [[0.3, -0.2], [0.5, 0.4], [-0.1, 0.6]]
    b1 = [0.05, -0.1]
    W2 = [[0.7, -0.3, 0.2], [-0.4, 0.9, 0.1]]
    b2 = [0.0, 0.1, -0.05]
    W3 = [[0.6, -0.5], [0.2, 0.3], [-0.7, 0.4]]
    b3 = [0.02, -0.02]
    labels = [0, 1, 1, 0]

    def loss_and_grads():
        Z1 = dense_forward(X, W1, b1)
        A1 = [[max(0.0, z) for z in r] for r in Z1]
        Z2 = dense_forward(A1, W2, b2)
        A2 = [[math.tanh(z) for z in r] for r in Z2]
        Z3 = dense_forward(A2, W3, b3)
        loss, dZ3 = softmax_cross_entropy(Z3, labels)
        dA2, dW3, db3 = dense_backward(A2, W3, dZ3)
        dZ2 = tanh_backward(A2, dA2)
        dA1, dW2, db2 = dense_backward(A1, W2, dZ2)
        dZ1 = relu_backward(Z1, dA1)
        dX, dW1, db1 = dense_backward(X, W1, dZ1)
        return loss, {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2, "W3": dW3, "b3": db3, "X": dX}

    _, grads = loss_and_grads()
    f = lambda: loss_and_grads()[0]  # noqa: E731
    for name, M in [("W1", W1), ("b1", b1), ("W2", W2), ("b2", b2), ("W3", W3), ("b3", b3), ("X", X)]:
        assert close(grads[name], numeric_grad(f, M), 1e-5), name


def test_wide_output_layer():
    X = [[1.0, 2.0]]
    W = [[1.0, 0.0, -1.0, 2.0, 0.5], [0.0, 1.0, 1.0, -1.0, 0.25]]
    dY = [[1.0, 2.0, 3.0, 4.0, 5.0]]
    dX, dW, db = dense_backward(X, W, dY)
    assert close(dX, [[1 * 1 + 2 * 0 + 3 * -1 + 4 * 2 + 5 * 0.5, 0 + 2 + 3 - 4 + 5 * 0.25]])
    assert close(dW, [[1, 2, 3, 4, 5], [2, 4, 6, 8, 10]])
    assert close(db, [1, 2, 3, 4, 5])


def test_bias_gradient_sums_over_the_batch():
    dY = [[1.0, 10.0], [2.0, 20.0], [3.0, 30.0]]
    _, _, db = dense_backward([[0.0], [0.0], [0.0]], [[1.0, 1.0]], dY)
    assert close(db, [6.0, 60.0])


def test_bias_is_added_per_column():
    Y = dense_forward([[0, 0], [0, 0], [0, 0]], [[1, 1], [1, 1]], [5, -5])
    assert close(Y, [[5, -5], [5, -5], [5, -5]])


def test_very_negative_and_mixed_logits():
    loss, d = softmax_cross_entropy([[-1000.0, -1001.0, -1002.0]], [0])
    e = [1.0, math.exp(-1), math.exp(-2)]
    s = sum(e)
    assert math.isclose(loss, math.log(s), rel_tol=1e-9)
    assert close(d, [[e[0] / s - 1, e[1] / s, e[2] / s]])
    loss2, _ = softmax_cross_entropy([[800.0, -800.0]], [1])
    assert math.isclose(loss2, 1600.0, rel_tol=1e-9)


def test_softmax_gradient_rows_sum_to_zero():
    _, d = softmax_cross_entropy([[0.3, 1.2, -0.4], [2.0, 2.0, 2.0], [5.0, -1.0, 0.0]], [2, 0, 1])
    assert all(abs(sum(r)) < 1e-12 for r in d)
    assert close(d[1], [(1 / 3 - 1) / 3, (1 / 3) / 3, (1 / 3) / 3])


def test_more_shape_errors():
    assert raises(ValueError, lambda: dense_forward([], [[1.0]], [0.0]))
    assert raises(ValueError, lambda: dense_forward([[1.0, 2.0], [3.0]], [[1.0], [1.0]], [0.0]))
    assert raises(ValueError, lambda: dense_backward([[1.0, 2.0]], [[1.0], [2.0]], [[1.0], [2.0]]))
    assert raises(ValueError, lambda: dense_backward([[1.0, 2.0]], [[1.0, 2.0]], [[1.0, 2.0]]))
    assert raises(ValueError, lambda: relu_backward([[1.0], [2.0]], [[1.0, 2.0]]))
    assert raises(ValueError, lambda: softmax_cross_entropy([[1.0, 2.0]], [2]))
    assert raises(ValueError, lambda: softmax_cross_entropy([[1.0, 2.0]], [-1]))


def test_relu_negative_zero_and_tiny_inputs():
    assert close(relu_backward([[-0.0, 1e-12, -1e-12]], [[3.0, 3.0, 3.0]]), [[0.0, 3.0, 0.0]])


def test_results_are_new_lists():
    dA = [[1.0, 2.0]]
    out = relu_backward([[1.0, 1.0]], dA)
    out[0][0] = 99.0
    assert dA == [[1.0, 2.0]]
    out2 = tanh_backward([[0.0, 0.0]], dA)
    out2[0][0] = 99.0
    assert dA == [[1.0, 2.0]]


def test_inputs_not_modified_on_bigger_case():
    X = [[0.2, -0.5, 1.0], [1.5, 0.1, -0.3]]
    W = [[0.3, -0.2], [0.5, 0.4], [-0.1, 0.6]]
    dY = [[0.1, -0.2], [0.3, 0.05]]
    saved = copy.deepcopy((X, W, dY))
    dense_backward(X, W, dY)
    dense_forward(X, W, [0.0, 0.0])
    assert (X, W, dY) == saved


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
