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


def near(a, b, tol=1e-11):
    return math.isclose(a, b, rel_tol=tol, abs_tol=1e-14)


def mat_near(got, want, tol=1e-11):
    return len(got) == len(want) and all(
        len(g) == len(w) and all(near(x, y, tol) for x, y in zip(g, w)) for g, w in zip(got, want)
    )


def lcg_matrix(rows, cols, seed):
    """Small deterministic pseudo-random matrix with entries in [-2, 2)."""
    state, out = seed, []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            state = (1103515245 * state + 12345) % (2 ** 31)
            row.append(round(4.0 * state / 2 ** 31 - 2.0, 3))
        out.append(row)
    return out


def ref_attention(Q, K, V, mask=None):
    s = 1.0 / math.sqrt(len(K[0]))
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


def test_many_shapes_match_the_reference():
    seed = 7
    for n_q, n_k, d_k, d_v in ((1, 1, 1, 1), (2, 5, 3, 1), (4, 4, 2, 3), (3, 2, 6, 2), (5, 3, 1, 4)):
        seed += 11
        Q, K, V = lcg_matrix(n_q, d_k, seed), lcg_matrix(n_k, d_k, seed + 1), lcg_matrix(n_k, d_v, seed + 2)
        out, w = attention(Q, K, V)
        want_out, want_w = ref_attention(Q, K, V)
        assert mat_near(out, want_out) and mat_near(w, want_w), (n_q, n_k, d_k, d_v)


def test_causal_and_padding_combined():
    n = 5
    X = lcg_matrix(n, 3, 99)
    V = lcg_matrix(n, 2, 100)
    mask = [[c and p for c, p in zip(cr, pr)] for cr, pr in zip(causal_mask(n), padding_mask(3, n))]
    out, w = attention(X, X, V, mask)
    want_out, want_w = ref_attention(X, X, V, mask)
    assert mat_near(out, want_out) and mat_near(w, want_w)
    assert all(w[i][j] == 0.0 for i in range(n) for j in range(n) if not mask[i][j])
    # padded keys never matter: change V rows 3 and 4 and nothing moves
    V2 = copy.deepcopy(V)
    V2[3] = [100.0, -100.0]
    V2[4] = [7.0, 7.0]
    out2, _ = attention(X, X, V2, mask)
    assert mat_near(out, out2)


def test_large_scores_stay_finite():
    Q = [[30.0, 30.0], [-30.0, 40.0]]
    K = [[30.0, 30.0], [29.0, 31.0], [-30.0, 0.0]]
    V = [[1.0], [2.0], [3.0]]
    out, w = attention(Q, K, V)
    want_out, want_w = ref_attention(Q, K, V)
    assert all(math.isfinite(x) for r in out + w for x in r)
    assert mat_near(out, want_out) and mat_near(w, want_w)


def test_masking_changes_only_masked_rows():
    Q, K, V = lcg_matrix(3, 2, 5), lcg_matrix(4, 2, 6), lcg_matrix(4, 3, 8)
    mask = [[True] * 4, [True, False, True, False], [True] * 4]
    full, wf = attention(Q, K, V)
    part, wp = attention(Q, K, V, mask)
    assert mat_near([full[0], full[2]], [part[0], part[2]])
    allowed = [wf[1][0], wf[1][2]]
    total = sum(allowed)
    assert near(wp[1][0], allowed[0] / total) and near(wp[1][2], allowed[1] / total)


def test_identical_keys_give_uniform_weights():
    out, w = attention([[3.0, -1.0]], [[0.5, 0.5]] * 4, [[1.0], [2.0], [3.0], [6.0]])
    assert all(near(x, 0.25) for x in w[0]) and near(out[0][0], 3.0)


def test_more_validation():
    assert raises(ValueError, lambda: attention([], [[1.0]], [[1.0]]))
    assert raises(ValueError, lambda: attention([[1.0, 2.0], [1.0]], [[1.0, 2.0]], [[1.0]]))
    assert raises(ValueError, lambda: attention([[1.0]], [[1.0]], [[1.0]], [[True], [True]]))
    assert raises(ValueError, lambda: softmax_rows([[float("-inf")]]))
    assert causal_mask(2) == [[True, False], [True, True]]
    assert padding_mask(1, 2) == [[True, False], [True, False]]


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
