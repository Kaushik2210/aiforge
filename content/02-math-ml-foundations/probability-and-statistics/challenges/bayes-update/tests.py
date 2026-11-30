import copy
import importlib.util
import itertools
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
    """Exact posterior with fractions, from decimal strings (no float rounding)."""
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


MED_PRIOR = {"sick": 0.01, "healthy": 0.99}
MED_POS = {"sick": 0.9, "healthy": 0.09}


def test_medical_test_positive_result():
    got = posterior(MED_PRIOR, MED_POS)
    assert_posterior(got, MED_PRIOR, [MED_POS])
    assert abs(got["sick"] - 0.0917) < 1e-4


def test_medical_test_negative_result():
    neg = {"sick": 0.1, "healthy": 0.91}
    got = posterior(MED_PRIOR, neg)
    assert_posterior(got, MED_PRIOR, [neg])
    assert got["sick"] < 0.002


def test_fair_versus_biased_coin_sequence():
    prior = {"fair": 0.5, "biased": 0.5}
    heads = {"fair": 0.5, "biased": 0.8}
    tails = {"fair": 0.5, "biased": 0.2}
    seq = [heads, heads, tails, heads, heads, heads]
    got = update_many(prior, seq)
    assert_posterior(got, prior, seq)
    assert got["biased"] > got["fair"]
    # one step at a time gives the same answer as update_many
    cur = prior
    for lik in seq:
        cur = posterior(cur, lik)
    for k in prior:
        assert close(cur[k], got[k])


def test_three_hypotheses():
    prior = {"a": 0.2, "b": 0.3, "c": 0.5}
    lik = {"a": 0.9, "b": 0.4, "c": 0.1}
    got = posterior(prior, lik)
    assert_posterior(got, prior, [lik])
    assert got["a"] > prior["a"] and got["c"] < prior["c"]


def test_order_of_evidence_does_not_matter():
    prior = {"a": 0.25, "b": 0.25, "c": 0.5}
    l1 = {"a": 0.9, "b": 0.2, "c": 0.5}
    l2 = {"a": 0.1, "b": 0.7, "c": 0.4}
    l3 = {"a": 0.6, "b": 0.6, "c": 0.3}
    ref = update_many(prior, [l1, l2, l3])
    for perm in itertools.permutations([l1, l2, l3]):
        got = update_many(prior, list(perm))
        for k in prior:
            assert close(got[k], ref[k])


def test_sequential_equals_all_at_once_product():
    prior = {"x": 0.3, "y": 0.7}
    l1 = {"x": 0.8, "y": 0.3}
    l2 = {"x": 0.5, "y": 0.9}
    product = {k: l1[k] * l2[k] for k in prior}
    seq = update_many(prior, [l1, l2])
    once = posterior(prior, product)
    for k in prior:
        assert close(seq[k], once[k])


def test_zero_prior_stays_zero():
    prior = {"a": 0.0, "b": 0.4, "c": 0.6}
    lik = {"a": 1.0, "b": 0.3, "c": 0.7}
    got = posterior(prior, lik)
    assert got["a"] == 0.0
    got = update_many(prior, [lik, lik, lik])
    assert got["a"] == 0.0


def test_certainty_stays_certain():
    prior = {"a": 1.0, "b": 0.0}
    lik = {"a": 0.3, "b": 0.9}
    assert posterior(prior, lik) == {"a": 1.0, "b": 0.0}
    assert update_many(prior, [lik, lik]) == {"a": 1.0, "b": 0.0}


def test_inputs_not_modified_and_result_is_new():
    prior = {"sick": 0.01, "healthy": 0.99}
    lik = {"sick": 0.9, "healthy": 0.09}
    p0, l0 = copy.deepcopy(prior), copy.deepcopy(lik)
    r = posterior(prior, lik)
    assert prior == p0 and lik == l0
    assert r is not prior and r is not lik
    r["sick"] = 123
    assert prior == p0
    seq = [lik, lik]
    s0 = copy.deepcopy(seq)
    r = update_many(prior, seq)
    assert prior == p0 and seq == s0 and r is not prior


def test_integers_zero_and_one_are_allowed():
    got = posterior({"a": 1, "b": 0}, {"a": 1, "b": 1})
    assert got == {"a": 1.0, "b": 0.0}


def test_key_mismatch_names_the_differing_keys():
    msg = message_of(lambda: posterior({"cat": 0.5, "dog": 0.5}, {"cat": 0.5, "bird": 0.5}))
    assert msg is not None and "dog" in msg and "bird" in msg
    msg = message_of(lambda: posterior({"a": 1.0}, {"a": 0.5, "zebra": 0.5}))
    assert msg is not None and "zebra" in msg
    assert raises(ValueError, lambda: posterior({"a": 0.5, "b": 0.5}, {"a": 0.5}))


def test_bad_values_are_rejected():
    ok = {"a": 0.5, "b": 0.5}
    for bad in (1.5, -0.1, float("nan"), True, "0.5", None, float("inf")):
        assert raises(ValueError, lambda: posterior(ok, {"a": bad, "b": 0.5})), bad
        assert raises(ValueError, lambda: posterior({"a": bad, "b": 0.5}, ok)), bad


def test_prior_must_sum_to_one_and_inputs_must_be_dicts():
    assert raises(ValueError, lambda: posterior({"a": 0.5, "b": 0.4}, {"a": 0.5, "b": 0.5}))
    assert raises(ValueError, lambda: posterior({"a": 0.7, "b": 0.7}, {"a": 0.5, "b": 0.5}))
    assert raises(ValueError, lambda: posterior([0.5, 0.5], {"a": 0.5}))
    assert raises(ValueError, lambda: posterior({"a": 1.0}, [0.5]))


def test_empty_input_rejected():
    assert raises(ValueError, lambda: posterior({}, {}))
    assert raises(ValueError, lambda: update_many({}, [{}]))


def test_impossible_evidence_raises_and_mentions_evidence():
    msg = message_of(lambda: posterior({"a": 0.5, "b": 0.5}, {"a": 0.0, "b": 0.0}))
    assert msg is not None and "evidence" in msg.lower()
    msg = message_of(lambda: posterior({"a": 1.0, "b": 0.0}, {"a": 0.0, "b": 1.0}))
    assert msg is not None and "evidence" in msg.lower()


def test_update_many_validates_every_step():
    prior = {"a": 0.5, "b": 0.5}
    good = {"a": 0.6, "b": 0.4}
    assert raises(ValueError, lambda: update_many(prior, [good, {"a": 1.2, "b": 0.4}]))
    assert raises(ValueError, lambda: update_many(prior, [good, {"a": 0.6}]))
    assert raises(ValueError, lambda: update_many(prior, [good, {"a": 0.0, "b": 0.0}]))
    assert raises(ValueError, lambda: update_many(prior, good))
    assert raises(ValueError, lambda: update_many(prior, [good, "oops"]))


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
