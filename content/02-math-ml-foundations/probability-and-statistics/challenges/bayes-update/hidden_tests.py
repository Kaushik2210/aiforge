import copy
import importlib.util
import math
import os
import sys
from fractions import Fraction

# The runner passes the file under test via SUBMISSION (starter or solution).
path = os.environ.get("SUBMISSION") or sys.argv[1]
spec = importlib.util.spec_from_file_location("submission", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
posterior = mod.posterior
update_many = mod.update_many


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def message_of(fn):
    try:
        fn()
    except ValueError as e:
        return str(e)
    return None


def exact(prior, likelihoods):
    cur = {k: Fraction(str(v)) for k, v in prior.items()}
    for lik in likelihoods:
        joint = {k: cur[k] * Fraction(str(lik[k])) for k in cur}
        total = sum(joint.values())
        cur = {k: v / total for k, v in joint.items()}
    return cur


def close(got, want, rel=1e-9, abs_=1e-15):
    return abs(got - float(want)) <= max(rel * abs(float(want)), abs_)


def assert_posterior(got, prior, likelihoods, rel=1e-9):
    want = exact(prior, likelihoods)
    assert isinstance(got, dict) and list(got) == list(prior), (list(got), list(prior))
    for k in want:
        assert type(got[k]) is float, f"{k}: {type(got[k])}"
        assert close(got[k], want[k], rel), (k, got[k], float(want[k]))
    assert abs(sum(got.values()) - 1.0) < 1e-12


def test_tolerance_of_prior_sum():
    lik = {"a": 0.5, "b": 0.5}
    posterior({"a": 0.5, "b": 0.5 + 1e-10}, lik)
    posterior({"a": 0.5, "b": 0.5 - 1e-10}, lik)
    assert raises(ValueError, lambda: posterior({"a": 0.5, "b": 0.5 + 1e-8}, lik))
    assert raises(ValueError, lambda: posterior({"a": 0.5, "b": 0.5 - 1e-8}, lik))
    assert raises(ValueError, lambda: posterior({"a": 0.5, "b": 0.5 - 1e-6}, lik))


def test_bounds_are_inclusive_both_ends():
    assert posterior({"a": 1.0}, {"a": 1.0}) == {"a": 1.0}
    assert posterior({"a": 1.0}, {"a": 0.25}) == {"a": 1.0}
    assert raises(ValueError, lambda: posterior({"a": 1.0}, {"a": 1.0000001}))
    assert raises(ValueError, lambda: posterior({"a": 1.0}, {"a": -1e-12}))
    assert raises(ValueError, lambda: posterior({"a": 1.0000001, "b": 0.0}, {"a": 1, "b": 1}))
    assert raises(ValueError, lambda: posterior({"a": 1.0, "b": 0.0}, {"a": 0.5, "b": -0.0000001}))


def test_bool_rejected_everywhere():
    assert raises(ValueError, lambda: posterior({"a": True}, {"a": 0.5}))
    assert raises(ValueError, lambda: posterior({"a": 1.0}, {"a": True}))
    assert raises(ValueError, lambda: posterior({"a": 1.0, "b": False}, {"a": 0.5, "b": 0.5}))
    assert raises(ValueError, lambda: update_many({"a": 1.0}, [{"a": False}]))


def test_nan_in_either_dict():
    nan = float("nan")
    assert raises(ValueError, lambda: posterior({"a": 0.5, "b": 0.5}, {"a": nan, "b": 0.5}))
    assert raises(ValueError, lambda: posterior({"a": nan, "b": 0.5}, {"a": 0.5, "b": 0.5}))
    assert raises(ValueError, lambda: posterior({"a": 0.5, "b": nan}, {"a": 0.5, "b": 0.5}))
    assert raises(ValueError, lambda: update_many({"a": 1.0}, [{"a": 0.5}, {"a": nan}]))


def test_tiny_but_nonzero_evidence_is_not_zero():
    got = posterior({"a": 1e-200, "b": 1.0 - 1e-200}, {"a": 1e-100, "b": 0.0})
    assert got["a"] == 1.0 and got["b"] == 0.0
    got = posterior({"a": 0.5, "b": 0.5}, {"a": 1e-300, "b": 3e-300})
    assert close(got["a"], 0.25) and close(got["b"], 0.75)


def test_two_hypotheses_one_impossible_but_total_positive():
    got = posterior({"a": 0.5, "b": 0.5}, {"a": 0.0, "b": 0.2})
    assert got == {"a": 0.0, "b": 1.0}


def test_key_order_follows_the_prior():
    prior = {"z": 0.2, "a": 0.3, "m": 0.5}
    lik = {"m": 0.1, "a": 0.2, "z": 0.3}
    assert list(posterior(prior, lik)) == ["z", "a", "m"]
    assert list(update_many(prior, [lik])) == ["z", "a", "m"]


def test_non_string_keys_work_and_are_named():
    prior = {1: 0.5, 2: 0.5}
    assert_posterior(posterior(prior, {1: 0.9, 2: 0.3}), prior, [{1: 0.9, 2: 0.3}])
    msg = message_of(lambda: posterior({1: 0.5, 2: 0.5}, {1: 0.5, 7: 0.5}))
    assert msg is not None and "2" in msg and "7" in msg


def test_many_hypotheses_sum_to_one():
    n = 50
    prior = {f"h{i}": 1 / n for i in range(n)}
    lik = {f"h{i}": (i + 1) / n for i in range(n)}
    got = posterior(prior, lik)
    assert abs(sum(got.values()) - 1.0) < 1e-12
    assert close(got["h49"] / got["h0"], 50.0)


def test_long_sequence_does_not_underflow():
    prior = {"a": 0.5, "b": 0.5}
    lik = {"a": 1e-3, "b": 2e-3}
    got = update_many(prior, [lik] * 200)
    assert close(got["b"], 1.0)
    assert close(got["a"], 2.0 ** -200, rel=1e-6)
    assert abs(got["a"] + got["b"] - 1.0) < 1e-12


def test_each_step_uses_the_previous_posterior():
    prior = {"a": 0.5, "b": 0.5}
    l1 = {"a": 0.9, "b": 0.1}
    l2 = {"a": 0.2, "b": 0.8}
    got = update_many(prior, [l1, l2])
    assert_posterior(got, prior, [l1, l2])
    assert not close(got["a"], posterior(prior, l2)["a"], rel=1e-3)


def test_tuple_of_evidence_and_empty_list():
    prior = {"a": 0.5, "b": 0.5}
    lik = {"a": 0.9, "b": 0.3}
    assert update_many(prior, (lik, lik)) == update_many(prior, [lik, lik])
    got = update_many(prior, [])
    assert got == {"a": 0.5, "b": 0.5} and got is not prior
    assert raises(ValueError, lambda: update_many({"a": 0.5, "b": 0.4}, []))
    assert raises(ValueError, lambda: update_many({"a": True}, []))


def test_update_many_prior_is_validated_with_evidence():
    lik = {"a": 0.9, "b": 0.3}
    assert raises(ValueError, lambda: update_many({"a": 0.5, "b": 0.4}, [lik]))
    assert raises(ValueError, lambda: update_many({"a": 0.5, "b": 0.5, "c": 0.0}, [lik]))


def test_update_many_error_on_later_zero_evidence_mentions_evidence():
    prior = {"a": 0.5, "b": 0.5}
    msg = message_of(lambda: update_many(prior, [{"a": 0.5, "b": 0.5}, {"a": 0.0, "b": 0.0}]))
    assert msg is not None and "evidence" in msg.lower()
    msg = message_of(lambda: update_many(prior, [{"a": 1.0, "b": 0.0}, {"a": 0.0, "b": 1.0}]))
    assert msg is not None and "evidence" in msg.lower()


def test_update_many_does_not_modify_inputs():
    prior = {"a": 0.5, "b": 0.5}
    steps = [{"a": 0.9, "b": 0.3}, {"a": 0.2, "b": 0.8}]
    p0, s0 = copy.deepcopy(prior), copy.deepcopy(steps)
    update_many(prior, steps)
    update_many(prior, [])
    assert prior == p0 and steps == s0


def test_type_of_values_is_float_even_for_int_input():
    got = posterior({"a": 1, "b": 0}, {"a": 1, "b": 0})
    assert type(got["a"]) is float and type(got["b"]) is float


def test_evidence_list_must_be_a_list_or_tuple():
    prior = {"a": 0.5, "b": 0.5}
    lik = {"a": 0.9, "b": 0.3}
    assert raises(ValueError, lambda: update_many(prior, (x for x in [lik])))
    assert raises(ValueError, lambda: update_many(prior, "ab"))
    assert raises(ValueError, lambda: update_many(prior, None))
    assert raises(ValueError, lambda: update_many(prior, 3))
    assert raises(ValueError, lambda: update_many(prior, {"x": lik}))
    assert raises(ValueError, lambda: update_many([0.5, 0.5], [lik]))

def test_upper_bound_has_no_tolerance():
    just_above = 1.0000000000000002
    assert raises(ValueError, lambda: posterior({"a": 1.0}, {"a": just_above}))
    assert raises(ValueError, lambda: posterior({"a": 1.0}, {"a": 1.000000000001}))
    assert raises(ValueError, lambda: posterior({"a": 1.0, "b": 0.0}, {"a": 0.5, "b": 1.0 + 1e-12}))
    assert raises(ValueError, lambda: posterior({"a": just_above, "b": 0.0}, {"a": 1, "b": 1}))


def test_evidence_is_zero_only_when_exactly_zero():
    got = posterior({"a": 1.0, "b": 0.0}, {"a": 1e-320, "b": 1.0})
    assert got == {"a": 1.0, "b": 0.0}
    got = posterior({"a": 0.5, "b": 0.5}, {"a": 1e-310, "b": 3e-310})
    assert close(got["a"], 0.25, rel=1e-6) and close(got["b"], 0.75, rel=1e-6)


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
