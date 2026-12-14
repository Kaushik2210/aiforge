import importlib.util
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


def test_fit_mean_and_population_std():
    # mean 5, squared distances 9 1 1 1 0 0 4 16, sum 32, 32 / 8 = 4
    assert params_are(fit_scaler([2, 4, 4, 4, 5, 5, 7, 9]), 5.0, 2.0)


def test_fit_skips_missing():
    assert params_are(fit_scaler([None, 1, None, 3]), 2.0, 1.0)


def test_fit_constant_column_gets_std_one():
    assert params_are(fit_scaler([7, 7, 7]), 7.0, 1.0)


def test_fit_with_nothing_to_learn():
    assert raises(ValueError, lambda: fit_scaler([None, None]))


def test_transform_uses_training_numbers():
    params = {"mean": 10.0, "std": 5.0}
    # these test values have their own mean of 30, which must not be used
    assert close(transform([20, None, 40], params), [2.0, 0.0, 6.0])


def test_leaky_encoding_is_suspiciously_perfect():
    # every row is its own category, like a user id
    ids = ["u1", "u2", "u3", "u4", "u5", "u6"]
    bought = [1, 0, 1, 1, 0, 0]
    folds = [0, 0, 1, 1, 2, 2]
    # Encoding with ALL rows would copy the answer into the feature.
    leaky = [sum(t for c, t in zip(ids, bought) if c == i) / ids.count(i) for i in ids]
    assert leaky == bought
    # Out of fold, no id exists elsewhere, so each row gets the other folds' mean.
    got = encode(ids, bought, folds)
    assert not close(got, bought)
    assert close(got, [0.5, 0.5, 0.25, 0.25, 0.75, 0.75])


def test_encoding_uses_other_folds_only():
    cities = ["pune", "pune", "oslo", "pune", "oslo", "oslo"]
    y = [1, 0, 1, 1, 0, 0]
    folds = [0, 1, 0, 1, 1, 0]
    # row 0 (pune, fold 0): pune rows in fold 1 are rows 1 and 3: (0 + 1) / 2
    assert close(encode(cities, y, folds), [0.5, 1.0, 0.0, 1.0, 0.5, 0.0])


def test_encoding_errors():
    assert raises(ValueError, lambda: encode(["a", "b"], [1], [0, 1]))
    assert raises(ValueError, lambda: encode(["a", "b"], [1, 0], [0, 0]))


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
