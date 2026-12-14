import copy
import importlib.util
import itertools
import math
import os
import sys

path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
fit_scaler, transform = mod.fit_scaler, mod.transform
encode = mod.out_of_fold_target_encode


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def close(got, want):
    got = list(got)
    return len(got) == len(want) and all(math.isclose(g, w, abs_tol=1e-9) for g, w in zip(got, want))


def params_are(params, mean, std):
    return close([params["mean"], params["std"]], [mean, std])


def test_fit_zero_is_a_real_value():
    assert params_are(fit_scaler([0, 0, None, 6, 6]), 3.0, 3.0)
    assert params_are(fit_scaler([0, 0]), 0.0, 1.0)


def test_fit_one_value_and_negatives():
    assert params_are(fit_scaler([None, -4]), -4.0, 1.0)
    assert params_are(fit_scaler([-1, 1]), 0.0, 1.0)
    assert params_are(fit_scaler([-3, 3]), 0.0, 3.0)
    assert params_are(fit_scaler([2.5, 2.5, 2.5]), 2.5, 1.0)


def test_fit_small_spread_is_not_zero():
    assert params_are(fit_scaler([1.0, 1.5]), 1.25, 0.25)
    assert params_are(fit_scaler([1, 2]), 1.5, 0.5)


def test_fit_not_rounded():
    assert params_are(fit_scaler([1, 2, 4]), 7 / 3, math.sqrt(14 / 9))


def test_fit_errors():
    assert raises(ValueError, lambda: fit_scaler([]))
    assert raises(ValueError, lambda: fit_scaler([None]))


def test_transform_zero_is_not_missing():
    assert close(transform([0, None, 4], {"mean": 4.0, "std": 2.0}), [-2.0, 0.0, 0.0])


def test_transform_follows_params_not_data():
    params = {"mean": -1.0, "std": 0.5}
    assert close(transform([5, 5, 5], params), [12.0, 12.0, 12.0])
    assert close(transform([None, None], params), [0.0, 0.0])
    assert close(transform([], params), [])


def test_train_then_test_round():
    train = [10, 20, None, 30]
    params = fit_scaler(train)
    sd = math.sqrt(200 / 3)
    assert close(transform(train, params), [-10 / sd, 0.0, 0.0, 10 / sd])
    assert close(transform([1000, None], params), [980 / sd, 0.0])


def test_inputs_not_modified():
    values = [3, None, 5]
    params = {"mean": 1.0, "std": 2.0}
    fit_scaler(values)
    transform(values, params)
    assert values == [3, None, 5] and params == {"mean": 1.0, "std": 2.0}
    c, t, f = ["a", "b", "a"], [1, 0, 1], [0, 1, 1]
    before = copy.deepcopy((c, t, f))
    encode(c, t, f)
    assert (c, t, f) == before


def reference(categories, targets, folds):
    out = []
    for i in range(len(categories)):
        outside = [j for j in range(len(categories)) if folds[j] != folds[i]]
        same = [targets[j] for j in outside if categories[j] == categories[i]]
        pool = same or [targets[j] for j in outside]
        out.append(sum(pool) / len(pool))
    return out


def test_every_small_table():
    rows = [(c, t, f) for c in "ab" for t in (0, 1) for f in (0, 1, 2)]
    for combo in itertools.combinations_with_replacement(rows, 3):
        c, t, f = [list(x) for x in zip(*combo)]
        if len(set(f)) > 1:
            assert close(encode(c, t, f), reference(c, t, f)), (c, t, f)


def test_interleaved_folds_and_uneven_sizes():
    c = list("abcabcaabbcz")
    t = [5, 0, 2, 7, 1, 1, 0, 3, 8, 2, 2, 9]
    f = [0, 1, 2, 0, 1, 2, 2, 1, 0, 0, 0, 1]
    assert close(encode(c, t, f), reference(c, t, f))


def test_mean_is_over_rows_not_over_folds():
    # outside fold 0, category x has three rows: one in fold 1, two in fold 2
    c = ["x", "x", "x", "x"]
    t = [0, 9, 0, 3]
    f = [0, 1, 2, 2]
    assert math.isclose(list(encode(c, t, f))[0], 4.0)


def test_fallback_is_mean_of_the_other_folds_only():
    got = encode(["new", "a", "a", "b"], [100, 1, 2, 6], [0, 1, 1, 2])
    assert math.isclose(list(got)[0], 3.0)


def test_fold_labels_and_categories_can_be_any_hashable():
    c = [None, 1, "1", None, 1, "1"]
    t = [1, 2, 3, 4, 5, 6]
    f = ["mon", "mon", "mon", "tue", "tue", "tue"]
    assert close(encode(c, t, f), [4, 5, 6, 1, 2, 3])


def test_encoding_length_and_fold_errors():
    assert raises(ValueError, lambda: encode(["a"], [1, 0], [0, 1]))
    assert raises(ValueError, lambda: encode(["a", "b"], [1, 0], [0, 1, 2]))
    assert raises(ValueError, lambda: encode(["a", "b", "c"], [1, 0], [0, 1]))
    assert raises(ValueError, lambda: encode(["a"], [1], ["only"]))
    assert list(encode([], [], [])) == []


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
