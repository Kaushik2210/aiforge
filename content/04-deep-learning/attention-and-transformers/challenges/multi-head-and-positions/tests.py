import copy
import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
split_heads, merge_heads = mod.split_heads, mod.merge_heads
multi_head_attention, sinusoidal_positions, layer_norm = mod.multi_head_attention, mod.sinusoidal_positions, mod.layer_norm


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def near(a, b, tol=1e-12):
    return math.isclose(a, b, rel_tol=tol, abs_tol=1e-13)


def mat_near(got, want, tol=1e-12):
    return len(got) == len(want) and all(
        len(g) == len(w) and all(near(x, y, tol) for x, y in zip(g, w)) for g, w in zip(got, want)
    )


# --- a separate reference: each head projects with its own slice of columns of W ---
def ref_mha(X, Wq, Wk, Wv, Wo, h, mask=None):
    d = len(X[0])
    dh = d // h

    def proj(W, k):  # X @ W[:, k*dh:(k+1)*dh]
        return [[math.fsum(x[t] * W[t][c] for t in range(d)) for c in range(k * dh, (k + 1) * dh)] for x in X]

    concat = [[] for _ in X]
    for k in range(h):
        q, kk, v = proj(Wq, k), proj(Wk, k), proj(Wv, k)
        for i in range(len(X)):
            allowed = [j for j in range(len(X)) if mask is None or mask[i][j]]
            s = {j: math.fsum(a * b for a, b in zip(q[i], kk[j])) / math.sqrt(dh) for j in allowed}
            top = max(s.values())
            z = math.fsum(math.exp(x - top) for x in s.values())
            concat[i].extend(math.fsum(math.exp(s[j] - top) / z * v[j][c] for j in allowed) for c in range(dh))
    return [[math.fsum(row[t] * Wo[t][c] for t in range(d)) for c in range(d)] for row in concat]


def identity(d):
    return [[1.0 if i == j else 0.0 for j in range(d)] for i in range(d)]


X = [[1.0, 0.0, 2.0, -1.0], [0.0, 1.0, -1.0, 0.5], [2.0, 1.0, 0.0, 1.0]]
WQ = [[0.5, -0.2, 0.1, 0.3], [0.0, 0.4, -0.3, 0.2], [0.2, 0.1, 0.5, -0.4], [-0.1, 0.3, 0.2, 0.1]]
WK = [[0.3, 0.1, -0.2, 0.0], [0.2, -0.1, 0.4, 0.3], [-0.3, 0.2, 0.1, 0.5], [0.1, 0.0, 0.3, -0.2]]
WV = [[1.0, 0.5, -0.5, 0.0], [0.0, 1.0, 0.5, -0.5], [0.5, 0.0, 1.0, 0.5], [-0.5, 0.5, 0.0, 1.0]]
WO = [[0.2, 0.0, 0.1, -0.1], [0.1, 0.3, 0.0, 0.2], [0.0, -0.2, 0.4, 0.1], [0.3, 0.1, -0.1, 0.2]]


def test_split_and_merge_heads_use_contiguous_blocks():
    A = [[1.0, 2.0, 3.0, 4.0, 5.0, 6.0], [7.0, 8.0, 9.0, 10.0, 11.0, 12.0]]
    heads = split_heads(A, 3)
    assert heads == [[[1.0, 2.0], [7.0, 8.0]], [[3.0, 4.0], [9.0, 10.0]], [[5.0, 6.0], [11.0, 12.0]]]
    assert merge_heads(heads) == A
    assert split_heads(A, 1) == [A]
    assert merge_heads(split_heads(A, 2)) == A


def test_multi_head_matches_reference():
    for h in (1, 2, 4):
        got = multi_head_attention(X, WQ, WK, WV, WO, h)
        assert mat_near(got, ref_mha(X, WQ, WK, WV, WO, h)), h
    assert not mat_near(multi_head_attention(X, WQ, WK, WV, WO, 2), multi_head_attention(X, WQ, WK, WV, WO, 1), 1e-6)


def test_one_head_is_single_head_attention_with_projections():
    q = [[math.fsum(x[t] * WQ[t][c] for t in range(4)) for c in range(4)] for x in X]
    k = [[math.fsum(x[t] * WK[t][c] for t in range(4)) for c in range(4)] for x in X]
    v = [[math.fsum(x[t] * WV[t][c] for t in range(4)) for c in range(4)] for x in X]
    rows = []
    for i in range(3):
        s = [math.fsum(a * b for a, b in zip(q[i], k[j])) / 2.0 for j in range(3)]  # sqrt(4) = 2
        z = math.fsum(math.exp(x) for x in s)
        rows.append([math.fsum(math.exp(s[j]) / z * v[j][c] for j in range(3)) for c in range(4)])
    assert mat_near(multi_head_attention(X, WQ, WK, WV, identity(4), 1), rows)


def test_heads_are_independent_before_wo():
    base = multi_head_attention(X, WQ, WK, WV, identity(4), 2)
    changed = copy.deepcopy(WQ)
    for r in changed:  # only head 0's query columns (0 and 1)
        r[0] *= 3.0
        r[1] -= 0.7
    out = multi_head_attention(X, changed, WK, WV, identity(4), 2)
    assert mat_near([r[2:] for r in out], [r[2:] for r in base])  # head 1 untouched
    assert not mat_near([r[:2] for r in out], [r[:2] for r in base], 1e-6)


def test_wo_is_applied():
    a = multi_head_attention(X, WQ, WK, WV, identity(4), 2)
    b = multi_head_attention(X, WQ, WK, WV, WO, 2)
    assert mat_near(b, [[math.fsum(r[t] * WO[t][c] for t in range(4)) for c in range(4)] for r in a])


def test_mask_is_used_in_every_head():
    causal = [[j <= i for j in range(3)] for i in range(3)]
    got = multi_head_attention(X, WQ, WK, WV, WO, 2, causal)
    assert mat_near(got, ref_mha(X, WQ, WK, WV, WO, 2, causal))
    X2 = copy.deepcopy(X)
    X2[2] = [9.0, -9.0, 9.0, 9.0]
    got2 = multi_head_attention(X2, WQ, WK, WV, WO, 2, causal)
    assert mat_near(got[:2], got2[:2])  # earlier rows cannot see row 2


def test_sinusoidal_positions_formula():
    pe = sinusoidal_positions(3, 6)
    assert pe[0] == [0.0, 1.0, 0.0, 1.0, 0.0, 1.0]
    for pos in range(3):
        for i in range(3):
            angle = pos / 10000 ** (2 * i / 6)
            assert near(pe[pos][2 * i], math.sin(angle)) and near(pe[pos][2 * i + 1], math.cos(angle))
    assert near(pe[1][0], math.sin(1.0)) and near(pe[1][1], math.cos(1.0))
    assert near(pe[2][2], math.sin(2 / 10000 ** (1 / 3)))
    assert near(pe[2][3], math.cos(2 / 10000 ** (1 / 3)))


def test_layer_norm_rows_have_zero_mean_unit_variance():
    rows = [[1.0, 2.0, 3.0, 4.0], [10.0, -10.0, 0.0, 5.0]]
    out = layer_norm(rows, [1.0] * 4, [0.0] * 4)
    for r in out:
        mean = math.fsum(r) / 4
        var = math.fsum((x - mean) ** 2 for x in r) / 4
        assert abs(mean) < 1e-12 and abs(var - 1.0) < 1e-4
    # [1, 2, 3, 4]: mean 2.5, population variance 1.25
    s = math.sqrt(1.25 + 1e-5)
    assert mat_near(out[:1], [[-1.5 / s, -0.5 / s, 0.5 / s, 1.5 / s]])


def test_layer_norm_gamma_beta_and_eps():
    out = layer_norm([[1.0, 3.0]], [2.0, 0.5], [0.1, -1.0], eps=0.0)
    assert mat_near(out, [[-2.0 + 0.1, 0.5 - 1.0]])
    out = layer_norm([[5.0, 5.0, 5.0]], [1.0] * 3, [0.0] * 3)
    assert out == [[0.0, 0.0, 0.0]]
    big = layer_norm([[0.0, 0.02]], [1.0, 1.0], [0.0, 0.0], eps=1e-4)
    s = math.sqrt(0.0001 + 1e-4)
    assert mat_near(big, [[-0.01 / s, 0.01 / s]])


def test_inputs_are_not_changed():
    x, q, k, v, o = (copy.deepcopy(m) for m in (X, WQ, WK, WV, WO))
    multi_head_attention(x, q, k, v, o, 2)
    rows = [[1.0, 2.0, 3.0]]
    g, b = [1.0, 2.0, 3.0], [0.0, 0.0, 1.0]
    layer_norm(rows, g, b)
    A = [[1.0, 2.0], [3.0, 4.0]]
    merge_heads(split_heads(A, 2))
    assert (x, q, k, v, o) == (X, WQ, WK, WV, WO) and rows == [[1.0, 2.0, 3.0]]
    assert g == [1.0, 2.0, 3.0] and b == [0.0, 0.0, 1.0] and A == [[1.0, 2.0], [3.0, 4.0]]


def test_bad_arguments_raise_value_error():
    assert raises(ValueError, lambda: split_heads([[1.0, 2.0, 3.0, 4.0]], 3))
    assert raises(ValueError, lambda: split_heads([[1.0, 2.0]], 0))
    assert raises(ValueError, lambda: multi_head_attention(X, WQ, WK, WV, WO, 3))
    assert raises(ValueError, lambda: multi_head_attention(X, WQ[:3], WK, WV, WO, 2))
    assert raises(ValueError, lambda: multi_head_attention(X, WQ, WK, WV, [r[:3] for r in WO], 2))
    assert raises(ValueError, lambda: multi_head_attention(X, WQ, WK, WV, WO, 2, [[True] * 3] * 2))
    assert raises(ValueError, lambda: sinusoidal_positions(4, 5))
    assert raises(ValueError, lambda: sinusoidal_positions(0, 4))
    assert raises(ValueError, lambda: layer_norm([[1.0, 2.0]], [1.0], [0.0, 0.0]))
    assert raises(ValueError, lambda: layer_norm([[1.0, 2.0]], [1.0, 1.0], [0.0]))
    assert raises(ValueError, lambda: merge_heads([]))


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
