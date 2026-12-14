"""Preprocessing that learns only from training data (no scikit-learn here).

None of these functions modifies its input. In the value lists, None means
"missing" and every other entry is a number.

fit_scaler(train_values) -> {"mean": m, "std": s}
- Learn m and s from the non-missing TRAINING values only.
- s is the population standard deviation: divide by n, not by n - 1.
- If all the non-missing values are equal (or there is only one), s is 1.0,
  so that scaling never divides by zero.
- If there is no non-missing value at all, raise ValueError.

transform(values, params) -> list
- params is a dict like the one fit_scaler returns.
- Replace every None with params["mean"], the TRAINING mean.
- Turn every value x into (x - params["mean"]) / params["std"].
- Learn nothing from values. A missing entry therefore comes out as 0.0.
- An empty list gives [].

out_of_fold_target_encode(categories, targets, folds) -> list of numbers
- Three lists of the same length. Row i has the category categories[i], the
  numeric target targets[i] and the fold label folds[i].
- Row i is encoded as the mean target of the rows that have the same category
  AND a different fold label. So a row never sees its own target, or the target
  of any other row in its fold.
- If no row outside the fold has that category, use the mean target of ALL rows
  outside the fold.
- Raise ValueError if the three lengths differ, or if the lists are not empty
  and every row has the same fold label (there would be nothing outside it).
- Three empty lists give [].
"""


def fit_scaler(train_values):
    # TODO: drop the missing values, then compute the mean and the population
    # standard deviation. Remember the two special cases.
    raise NotImplementedError


def transform(values, params):
    # TODO: fill with the training mean, then scale with the training numbers.
    raise NotImplementedError


def out_of_fold_target_encode(categories, targets, folds):
    # TODO: for each row, average the targets of the matching rows in OTHER folds.
    raise NotImplementedError
