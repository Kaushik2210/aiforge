import importlib.util
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
step_lr, cosine_lr = mod.step_lr, mod.cosine_lr
warmup_then_cosine, clip_by_global_norm = mod.warmup_then_cosine, mod.clip_by_global_norm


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


def test_cosine_matches_the_closed_form_everywhere():
    for total in (1, 2, 7, 50):
        for t in range(total + 3):
            frac = min(t, total) / total
            want = 0.001 + 0.5 * (0.5 - 0.001) * (1 + math.cos(math.pi * frac))
            assert near(cosine_lr(0.5, t, total, 0.001), want), (t, total)


def test_warmup_peaks_at_the_end_of_warmup_and_ends_at_min():
    for warmup, total in ((1, 5), (3, 10), (10, 11)):
        lrs = [warmup_then_cosine(2.0, t, warmup, total, 0.5) for t in range(total + 5)]
        assert near(lrs[0], 2.0 / warmup)
        assert near(lrs[warmup - 1], 2.0) and near(lrs[warmup], 2.0)
        assert all(a < b for a, b in zip(lrs[:warmup - 1], lrs[1:warmup]))
        assert all(a >= b for a, b in zip(lrs[warmup:], lrs[warmup + 1:]))
        assert all(near(v, 0.5) for v in lrs[total:])


def test_step_lr_more_values():
    assert near(step_lr(3.0, 0, 1, 0.9), 3.0)
    assert near(step_lr(3.0, 4, 1, 0.9), 3.0 * 0.9 ** 4)
    assert near(step_lr(3.0, 11, 4, 2.0), 12.0)
    assert raises(ValueError, lambda: step_lr(1.0, 1, 1, 0.0))
    assert raises(ValueError, lambda: step_lr(-1.0, 1, 1, 0.5))


def test_clip_many_tensors_and_a_large_norm():
    grads = [[2.0, -6.0], [], [9.0], [0.0, 0.0]]
    clipped, norm = clip_by_global_norm(grads, 2.5)
    assert near(norm, 11.0)
    coef = 2.5 / (11.0 + 1e-6)
    want = [[g * coef for g in tensor] for tensor in grads]
    assert all(len(a) == len(b) and all(near(x, y) for x, y in zip(a, b)) for a, b in zip(clipped, want))
    new_norm = math.sqrt(sum(g * g for tensor in clipped for g in tensor))
    assert new_norm < 2.5 and near(new_norm, 2.5, tol=1e-6)


def test_clip_empty_and_zero_max_norm():
    assert clip_by_global_norm([], 1.0) == ([], 0.0)
    clipped, norm = clip_by_global_norm([[3.0, 4.0]], 0.0)
    assert clipped == [[0.0, 0.0]] and near(norm, 5.0)


def test_more_validation():
    assert raises(ValueError, lambda: cosine_lr(0.1, 0, 10, min_lr=-0.01))
    assert raises(ValueError, lambda: warmup_then_cosine(0.1, -1, 2, 10))
    assert raises(ValueError, lambda: warmup_then_cosine(0.1, 0, 11, 10))
    assert raises(ValueError, lambda: warmup_then_cosine(0.1, 0, 2, 10, min_lr=0.2))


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
