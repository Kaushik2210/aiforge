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


def near(a, b, tol=1e-11):
    return math.isclose(a, b, rel_tol=tol, abs_tol=1e-12)


def mat_near(got, want, tol=1e-11):
    return len(got) == len(want) and all(
        len(g) == len(w) and all(near(x, y, tol) for x, y in zip(g, w)) for g, w in zip(got, want)
    )


def lcg_matrix(rows, cols, seed, spread=1.0):
    state, out = seed, []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            state = (1103515245 * state + 12345) % (2 ** 31)
            row.append(round(spread * (2.0 * state / 2 ** 31 - 1.0), 3))
        out.append(row)
    return out


def ref_mha(X, Wq, Wk, Wv, Wo, h, mask=None):
    d = len(X[0])
    dh = d // h

    def proj(W, k):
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


def test_random_shapes_match_reference():
    for n, d, h, seed in ((1, 2, 2, 3), (2, 6, 3, 5), (4, 6, 2, 9), (3, 8, 4, 13), (5, 3, 1, 17)):
        X = lcg_matrix(n, d, seed, 2.0)
        Ws = [lcg_matrix(d, d, seed + t) for t in range(1, 5)]
        assert mat_near(multi_head_attention(X, *Ws, h), ref_mha(X, *Ws, h)), (n, d, h)


def test_padding_mask_in_multi_head():
    X = lcg_matrix(4, 4, 21, 2.0)
    Ws = [lcg_matrix(4, 4, 22 + t) for t in range(4)]
    pad = [[j < 2 for j in range(4)] for _ in range(4)]
    assert mat_near(multi_head_attention(X, *Ws, 2, pad), ref_mha(X, *Ws, 2, pad))


def test_positions_more_values():
    pe = sinusoidal_positions(50, 8)
    assert len(pe) == 50 and all(len(r) == 8 for r in pe)
    for pos in (0, 1, 7, 49):
        for j in range(8):
            angle = pos / 10000 ** ((j - j % 2) / 8)
            want = math.sin(angle) if j % 2 == 0 else math.cos(angle)
            assert near(pe[pos][j], want), (pos, j)
    assert all(near(a * a + b * b, 1.0) for r in pe for a, b in zip(r[0::2], r[1::2]))
    assert sinusoidal_positions(1, 2) == [[0.0, 1.0]]
    assert raises(ValueError, lambda: sinusoidal_positions(3, 1))


def test_layer_norm_more_rows():
    X = lcg_matrix(5, 7, 31, 3.0)
    g = [0.5, 1.0, 1.5, 2.0, -1.0, 0.0, 1.0]
    b = [0.0, 0.1, -0.2, 0.3, 0.0, 5.0, -1.0]
    out = layer_norm(X, g, b, eps=1e-3)
    for row, got in zip(X, out):
        mu = math.fsum(row) / 7
        var = math.fsum((x - mu) ** 2 for x in row) / 7
        want = [(x - mu) / math.sqrt(var + 1e-3) * gg + bb for x, gg, bb in zip(row, g, b)]
        assert all(near(a, c) for a, c in zip(got, want))
    one = layer_norm([[3.0]], [2.0], [0.5])
    assert mat_near(one, [[0.5]])


def test_layer_norm_is_per_row_not_per_column():
    out = layer_norm([[1.0, 2.0], [100.0, 300.0]], [1.0, 1.0], [0.0, 0.0], eps=0.0)
    assert mat_near(out, [[-1.0, 1.0], [-1.0, 1.0]])


def test_merge_more():
    heads = [[[1.0], [2.0]], [[3.0], [4.0]]]
    assert merge_heads(heads) == [[1.0, 3.0], [2.0, 4.0]]
    assert raises(ValueError, lambda: merge_heads([[[1.0]], [[1.0], [2.0]]]))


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
