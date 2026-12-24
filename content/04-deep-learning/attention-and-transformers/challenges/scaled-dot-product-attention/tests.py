import copy
import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
softmax_rows, attention = mod.softmax_rows, mod.attention
causal_mask, padding_mask = mod.causal_mask, mod.padding_mask


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def near(a, b, tol=1e-12):
    return math.isclose(a, b, rel_tol=tol, abs_tol=1e-15)


def mat_near(got, want, tol=1e-12):
    return len(got) == len(want) and all(
        len(g) == len(w) and all(near(x, y, tol) for x, y in zip(g, w)) for g, w in zip(got, want)
    )


# A separate reference: masked keys are dropped from the sum instead of set to -inf.
def ref_attention(Q, K, V, mask=None, scale=None):
    d_k = len(K[0])
    s = 1.0 / math.sqrt(d_k) if scale is None else scale
    out, weights = [], []
    for i, q in enumerate(Q):
        allowed = [j for j in range(len(K)) if mask is None or mask[i][j]]
        raw = {j: math.fsum(a * b for a, b in zip(q, K[j])) * s for j in allowed}
        top = max(raw.values())
        z = math.fsum(math.exp(v - top) for v in raw.values())
        w = [math.exp(raw[j] - top) / z if j in raw else 0.0 for j in range(len(K))]
        weights.append(w)
        out.append([math.fsum(w[j] * V[j][c] for j in range(len(K))) for c in range(len(V[0]))])
    return out, weights


Q = [[1.0, 0.0, 2.0, -1.0], [0.5, -1.0, 0.0, 1.5]]
K = [[1.0, 1.0, 0.0, 0.0], [0.0, 2.0, 1.0, -1.0], [-1.0, 0.5, 1.0, 2.0]]
V = [[1.0, 0.0], [0.0, 2.0], [-1.0, 3.0]]


def test_softmax_rows_values_and_minus_inf():
    assert mat_near(softmax_rows([[0.0, 0.0]]), [[0.5, 0.5]])
    e = math.e
    assert mat_near(softmax_rows([[1.0, 2.0]]), [[1 / (1 + e), e / (1 + e)]])
    got = softmax_rows([[3.0, float("-inf"), 3.0]])
    assert got[0][1] == 0.0 and near(got[0][0], 0.5) and near(got[0][2], 0.5)


def test_softmax_rows_survives_large_scores():
    e = math.e
    assert mat_near(softmax_rows([[1000.0, 1001.0], [-1000.0, -1001.0]]),
                    [[1 / (1 + e), e / (1 + e)], [e / (1 + e), 1 / (1 + e)]])


def test_softmax_rows_fully_masked_row_raises():
    inf = float("-inf")
    assert raises(ValueError, lambda: softmax_rows([[0.0, 1.0], [inf, inf]]))


def test_attention_exact_values():
    out, w = attention(Q, K, V)
    want_out, want_w = ref_attention(Q, K, V)
    assert mat_near(w, want_w) and mat_near(out, want_out)
    # Q[0] . K = [1, 3, -1], divided by sqrt(4) = [0.5, 1.5, -0.5]
    assert near(w[0][0], 0.24472847105479764) and near(w[0][1], 0.6652409557748218)


def test_weights_rows_sum_to_one():
    _, w = attention(Q, K, V)
    assert len(w) == 2 and all(len(r) == 3 for r in w)
    assert all(near(math.fsum(r), 1.0) for r in w)


def test_scaling_uses_sqrt_of_key_width():
    out, w = attention(Q, K, V)
    unscaled, _ = ref_attention(Q, K, V, scale=1.0)
    by_dk, _ = ref_attention(Q, K, V, scale=1.0 / 4)
    assert not mat_near(out, unscaled, 1e-6) and not mat_near(out, by_dk, 1e-6)
    # scaling Q by 2 with d_k = 4 is the same as removing the 1/sqrt(4)
    doubled, _ = attention([[2 * x for x in r] for r in Q], K, V)
    assert mat_near(doubled, unscaled)


def test_masked_positions_get_exactly_zero_weight():
    mask = [[True, False, True], [False, False, True]]
    out, w = attention(Q, K, V, mask)
    assert w[0][1] == 0.0 and w[1][0] == 0.0 and w[1][1] == 0.0
    assert near(w[1][2], 1.0) and mat_near(out[1:], [V[2]])
    want_out, want_w = ref_attention(Q, K, V, mask)
    assert mat_near(w, want_w) and mat_near(out, want_out)


def test_causal_mask_and_padding_mask_shapes():
    assert causal_mask(3) == [[True, False, False], [True, True, False], [True, True, True]]
    assert causal_mask(1) == [[True]]
    assert padding_mask(2, 4) == [[True, True, False, False]] * 4
    assert padding_mask(3, 3) == [[True] * 3] * 3


def test_causal_output_row_depends_only_on_earlier_rows():
    X = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, -1.0]]
    V1 = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]
    V2 = [[1.0, 2.0], [3.0, 4.0], [50.0, -6.0], [70.0, 80.0]]
    o1, w1 = attention(X, X, V1, causal_mask(4))
    o2, _ = attention(X, X, V2, causal_mask(4))
    assert mat_near(o1[:2], o2[:2]) and not mat_near(o1[2:], o2[2:], 1e-6)
    assert all(w1[i][j] == 0.0 for i in range(4) for j in range(i + 1, 4))
    assert mat_near(o1[0:1], [V1[0]])


def test_cross_attention_with_different_row_counts():
    Qc = [[1.0, 2.0, 0.0, 0.0]]
    out, w = attention(Qc, K, V)
    want_out, want_w = ref_attention(Qc, K, V)
    assert len(out) == 1 and len(out[0]) == 2 and len(w[0]) == 3
    assert mat_near(out, want_out) and mat_near(w, want_w)


def test_inputs_are_not_changed():
    q, k, v = copy.deepcopy(Q), copy.deepcopy(K), copy.deepcopy(V)
    mask = [[True, False, True], [True, True, True]]
    m = copy.deepcopy(mask)
    attention(q, k, v, m)
    rows = [[1.0, float("-inf"), 2.0]]
    keep = copy.deepcopy(rows)
    softmax_rows(rows)
    assert q == Q and k == K and v == V and m == mask and rows == keep


def test_shape_errors_raise_value_error():
    assert raises(ValueError, lambda: attention([[1.0, 2.0]], K, V))  # Q width 2, K width 4
    assert raises(ValueError, lambda: attention(Q, K, V[:2]))  # 3 keys, 2 values
    assert raises(ValueError, lambda: attention(Q, K, V, [[True, True, True]]))  # 1 mask row for 2 queries
    assert raises(ValueError, lambda: attention(Q, K, V, [[True, True]] * 2))  # 2 mask columns for 3 keys
    assert raises(ValueError, lambda: attention(Q, K, V, [[False] * 3, [True] * 3]))  # fully masked row
    assert raises(ValueError, lambda: causal_mask(0))
    assert raises(ValueError, lambda: padding_mask(0, 3))
    assert raises(ValueError, lambda: padding_mask(4, 3))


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
