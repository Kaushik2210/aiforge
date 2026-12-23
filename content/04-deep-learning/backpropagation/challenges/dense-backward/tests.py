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


# Small fixed matrices that look random. X is 3x2, W is 2x4, so a missing
# transpose cannot hide behind a square shape.
X = [[0.5, -1.2], [2.0, 0.3], [-0.7, 0.9]]
W = [[0.1, -0.4, 0.25, 0.8], [-0.6, 0.35, 0.05, -0.2]]
B = [0.01, -0.02, 0.3, 0.0]
G = [[0.2, -0.1, 0.4, 0.05], [-0.3, 0.6, 0.1, -0.25], [0.15, 0.05, -0.45, 0.3]]


def weighted_sum(Y):
    # a made-up scalar loss L = sum of G * Y, so that dL/dY is exactly G
    return sum(g * y for gr, yr in zip(G, Y) for g, y in zip(gr, yr))


def numeric_grad(f, M, h=1e-6):
    """Central differences of the scalar f() with respect to every entry of M (a matrix or a list)."""
    grads = []
    rows = M if isinstance(M[0], list) else [M]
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


def test_forward_values():
    Y = dense_forward([[1, 2]], [[1, 0, 2], [0, 1, 3]], [10, 20, 30])
    assert close(Y, [[11, 22, 38]])


def test_backward_by_hand():
    # one example, two features, one output: Y = 3*x0 + 4*x1 + b
    dX, dW, db = dense_backward([[1.0, 2.0]], [[3.0], [4.0]], [[0.5]])
    assert close(dX, [[1.5, 2.0]])
    assert close(dW, [[0.5], [1.0]])
    assert close(db, [0.5])


def test_backward_matches_numerical_gradient():
    Xc, Wc, Bc = copy.deepcopy(X), copy.deepcopy(W), list(B)
    dX, dW, db = dense_backward(Xc, Wc, G)
    f = lambda: weighted_sum(dense_forward(Xc, Wc, Bc))  # noqa: E731
    assert close(dX, numeric_grad(f, Xc), 1e-6)
    assert close(dW, numeric_grad(f, Wc), 1e-6)
    assert close(db, numeric_grad(f, Bc), 1e-6)


def test_every_gradient_has_the_shape_of_its_variable():
    dX, dW, db = dense_backward(X, W, G)
    assert len(dX) == 3 and all(len(r) == 2 for r in dX)
    assert len(dW) == 2 and all(len(r) == 4 for r in dW)
    assert len(db) == 4


def test_relu_gradient_is_zero_at_zero():
    assert close(relu_backward([[0.0, -1.0, 2.0]], [[5.0, 5.0, 5.0]]), [[0.0, 0.0, 5.0]])


def test_relu_masks_by_input_not_by_gradient():
    assert close(relu_backward([[3.0, -3.0]], [[-2.0, 7.0]]), [[-2.0, 0.0]])


def test_tanh_uses_the_output():
    assert close(tanh_backward([[0.5, -0.8]], [[2.0, 1.0]]), [[1.5, 0.36]])


def test_tanh_matches_numerical_gradient():
    Z = [[0.3, -1.1, 2.0]]
    A = [[math.tanh(z) for z in Z[0]]]
    dZ = tanh_backward(A, [[1.0, 1.0, 1.0]])
    h = 1e-6
    want = [[(math.tanh(z + h) - math.tanh(z - h)) / (2 * h) for z in Z[0]]]
    assert close(dZ, want, 1e-6)


def test_softmax_cross_entropy_small():
    loss, d = softmax_cross_entropy([[0.0, 0.0]], [1])
    assert math.isclose(loss, math.log(2), abs_tol=1e-12)
    assert close(d, [[0.5, -0.5]])


def test_softmax_huge_logits_do_not_overflow():
    loss, d = softmax_cross_entropy([[1000.0, 1001.0]], [1])
    p1 = 1 / (1 + math.exp(-1))
    assert math.isclose(loss, -math.log(p1), rel_tol=1e-9)
    assert close(d, [[1 - p1, p1 - 1]])


def test_loss_is_a_mean_and_gradient_has_one_over_n():
    one, d1 = softmax_cross_entropy([[2.0, -1.0, 0.5]], [0])
    two, d2 = softmax_cross_entropy([[2.0, -1.0, 0.5], [2.0, -1.0, 0.5]], [0, 0])
    assert math.isclose(one, two, rel_tol=1e-12)
    assert close(d2[0], [g / 2 for g in d1[0]])


def test_full_chain_matches_numerical_gradient():
    labels = [3, 0, 1]
    Xc, Wc, Bc = copy.deepcopy(X), copy.deepcopy(W), list(B)
    _, dlogits = softmax_cross_entropy(dense_forward(Xc, Wc, Bc), labels)
    dX, dW, db = dense_backward(Xc, Wc, dlogits)
    f = lambda: softmax_cross_entropy(dense_forward(Xc, Wc, Bc), labels)[0]  # noqa: E731
    assert close(dW, numeric_grad(f, Wc), 1e-6)
    assert close(db, numeric_grad(f, Bc), 1e-6)
    assert close(dX, numeric_grad(f, Xc), 1e-6)


def test_shape_errors():
    assert raises(ValueError, lambda: dense_forward([[1, 2]], [[1], [2], [3]], [0]))
    assert raises(ValueError, lambda: dense_forward([[1, 2]], [[1], [2]], [0, 0]))
    assert raises(ValueError, lambda: dense_backward(X, W, [[1, 2, 3, 4]]))
    assert raises(ValueError, lambda: relu_backward([[1, 2]], [[1, 2, 3]]))
    assert raises(ValueError, lambda: tanh_backward([[0.1], [0.2]], [[1.0]]))
    assert raises(ValueError, lambda: softmax_cross_entropy([[1, 2]], [0, 1]))


def test_inputs_are_not_modified():
    args = copy.deepcopy((X, W, B, G))
    dense_forward(X, W, B)
    dense_backward(X, W, G)
    Z, dA = [[1.0, -1.0, 0.0]], [[2.0, 3.0, 4.0]]
    relu_backward(Z, dA)
    tanh_backward([[0.5, 0.1, -0.2]], dA)
    logits = [[1000.0, 1001.0], [0.5, -0.5]]
    softmax_cross_entropy(logits, [1, 0])
    assert (X, W, B, G) == args
    assert Z == [[1.0, -1.0, 0.0]] and dA == [[2.0, 3.0, 4.0]]
    assert logits == [[1000.0, 1001.0], [0.5, -0.5]]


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
