import copy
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


def nested_near(got, want, tol=1e-12):
    return len(got) == len(want) and all(
        len(g) == len(w) and all(near(x, y, tol) for x, y in zip(g, w)) for g, w in zip(got, want)
    )


def test_step_lr_matches_the_pytorch_example():
    # StepLR docs: lr 0.05 for epoch < 30, 0.005 for 30 <= epoch < 60, 0.0005 for 60 <= epoch < 90
    assert near(step_lr(0.05, 0, 30, 0.1), 0.05)
    assert near(step_lr(0.05, 29, 30, 0.1), 0.05)
    assert near(step_lr(0.05, 30, 30, 0.1), 0.005)
    assert near(step_lr(0.05, 59, 30, 0.1), 0.005)
    assert near(step_lr(0.05, 60, 30, 0.1), 0.0005)
    assert near(step_lr(1.0, 7, 2, 0.5), 0.125)


def test_cosine_boundaries_and_midpoint():
    assert near(cosine_lr(0.1, 0, 10), 0.1)
    assert near(cosine_lr(0.1, 5, 10), 0.05)
    assert near(cosine_lr(0.1, 10, 10), 0.0)
    assert near(cosine_lr(0.1, 3, 10), 0.07938926261462366)
    assert near(cosine_lr(1.0, 1, 4, 0.2), 0.882842712474619)
    assert near(cosine_lr(1.0, 2, 4, 0.2), 0.6)


def test_cosine_decays_monotonically_and_clamps_after_total():
    values = [cosine_lr(0.3, t, 20, 0.01) for t in range(30)]
    assert all(a >= b for a, b in zip(values, values[1:]))
    assert all(near(v, 0.01) for v in values[20:])


def test_warmup_then_cosine_exact_values():
    want = [0.1, 0.2, 0.30000000000000004, 0.4, 0.4, 0.38477590650225735, 0.3414213562373095,
            0.276536686473018, 0.2, 0.12346331352698206, 0.05857864376269051, 0.015224093497742654, 0.0, 0.0]
    got = [warmup_then_cosine(0.4, t, 4, 12) for t in range(14)]
    assert all(near(g, w) for g, w in zip(got, want)), got


def test_warmup_zero_is_plain_cosine():
    for t in range(12):
        assert near(warmup_then_cosine(0.2, t, 0, 10, 0.02), cosine_lr(0.2, t, 10, 0.02))


def test_clip_scales_down_by_the_global_norm():
    clipped, norm = clip_by_global_norm([[3.0], [4.0, 0.0]], 1.0)
    assert near(norm, 5.0)
    assert nested_near(clipped, [[0.599999880000024], [0.799999840000032, 0.0]])


def test_clip_leaves_small_gradients_alone():
    grads = [[0.3, 0.4], [0.0]]
    clipped, norm = clip_by_global_norm(grads, 1.0)
    assert near(norm, 0.5) and clipped == [[0.3, 0.4], [0.0]]
    assert clipped is not grads and clipped[0] is not grads[0]


def test_clip_at_exactly_max_norm_still_applies_the_epsilon():
    clipped, norm = clip_by_global_norm([[3.0, 4.0]], 5.0)
    assert near(norm, 5.0)
    assert nested_near(clipped, [[2.99999940000012, 3.99999920000016]])


def test_clip_zero_gradients_and_inputs_untouched():
    clipped, norm = clip_by_global_norm([[0.0, 0.0], [0.0]], 1.0)
    assert clipped == [[0.0, 0.0], [0.0]] and norm == 0.0
    grads = [[30.0, -40.0]]
    keep = copy.deepcopy(grads)
    clip_by_global_norm(grads, 1.0)
    assert grads == keep


def test_bad_arguments_raise_value_error():
    assert raises(ValueError, lambda: step_lr(0.1, 3, 0, 0.1))
    assert raises(ValueError, lambda: step_lr(0.1, -1, 10, 0.1))
    assert raises(ValueError, lambda: cosine_lr(0.1, 3, 0))
    assert raises(ValueError, lambda: cosine_lr(0.1, -1, 10))
    assert raises(ValueError, lambda: cosine_lr(0.1, 1, 10, min_lr=0.5))
    assert raises(ValueError, lambda: warmup_then_cosine(0.1, 0, 10, 10))
    assert raises(ValueError, lambda: warmup_then_cosine(0.1, 0, -1, 10))
    assert raises(ValueError, lambda: clip_by_global_norm([[1.0]], -1.0))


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
