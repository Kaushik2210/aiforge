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


def posterior(prior, likelihood):
    # TODO: validate both dicts, multiply, divide by the total, return a new dict.
    raise NotImplementedError


def update_many(prior, likelihoods):
    # TODO: apply posterior() once per piece of evidence.
    raise NotImplementedError
