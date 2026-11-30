"""Bayes' rule for a finite set of hypotheses.

posterior(prior, likelihood)
- prior: dict mapping hypothesis name -> P(H). likelihood: dict mapping the
  same names -> P(evidence | H).
- Return a NEW dict with the same keys (in the prior's key order) mapping each
  name to P(H | evidence) = P(H) * P(evidence | H) / P(evidence), where
  P(evidence) = the sum over H of P(H) * P(evidence | H). Values are Python
  floats and sum to 1.
- Raise ValueError if:
  * prior or likelihood is not a dict, or the prior is empty;
  * the two dicts do not have exactly the same keys. The message must contain
    str(key) for every key that is in one dict but not the other;
  * any value is not an int or float (a bool is NOT accepted), is NaN, or is
    outside the range 0 to 1 (0 and 1 themselves are allowed);
  * the prior values do not sum to 1 within an absolute tolerance of 1e-9;
  * P(evidence) is exactly 0.0. The message must contain the word "evidence".
- Neither input dict is modified.

update_many(prior, likelihoods)
- likelihoods is a list or tuple of likelihood dicts (independent pieces of
  evidence). Apply them in order: the posterior after one piece is the prior
  for the next. Return the final posterior as a new dict of floats.
- Every step is validated exactly as in posterior (so a bad dict, a mismatch
  or a zero-probability piece of evidence at any step raises ValueError). The
  prior itself is validated too, even when likelihoods is empty; an empty list
  returns a new dict with the prior's values as floats.
- If likelihoods is not a list or tuple, raise ValueError.
"""
import math


def _check_probability(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be an int or float, got {value!r}")
    if math.isnan(value) or not (0 <= value <= 1):
        raise ValueError(f"{name} must be between 0 and 1, got {value!r}")


def posterior(prior, likelihood):
    if not isinstance(prior, dict) or not isinstance(likelihood, dict):
        raise ValueError("prior and likelihood must be dicts")
    if len(prior) == 0:
        raise ValueError("prior must not be empty")
    if set(prior) != set(likelihood):
        diff = sorted((set(prior) ^ set(likelihood)), key=str)
        raise ValueError(f"keys differ between prior and likelihood: {[str(k) for k in diff]}")
    for k, v in prior.items():
        _check_probability(f"prior[{k!r}]", v)
    for k, v in likelihood.items():
        _check_probability(f"likelihood[{k!r}]", v)
    if abs(math.fsum(prior.values()) - 1.0) > 1e-9:
        raise ValueError("prior must sum to 1 (within 1e-9)")
    joint = {k: float(prior[k]) * float(likelihood[k]) for k in prior}
    total = math.fsum(joint.values())
    if total == 0.0:
        raise ValueError("the probability of the evidence is 0 under every hypothesis")
    return {k: v / total for k, v in joint.items()}


def update_many(prior, likelihoods):
    if not isinstance(likelihoods, (list, tuple)):
        raise ValueError("likelihoods must be a list or tuple of dicts")
    if not isinstance(prior, dict):
        raise ValueError("prior must be a dict")
    current = prior
    if len(likelihoods) == 0:
        return posterior(prior, {k: 1 for k in prior})
    current = posterior(current, likelihoods[0])
    for lik in likelihoods[1:]:
        joint = {k: current[k] * lik[k] for k in current}
        total = sum(joint.values())
        current = {k: v / total for k, v in joint.items()}
    return current
