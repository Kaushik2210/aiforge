"""Wrong on purpose: leave-one-out that ignores the fold labels."""

from math import sqrt


def fit_scaler(train_values):
    present = [x for x in train_values if x is not None]
    if not present:
        raise ValueError("no training values to learn from")
    mean = sum(present) / len(present)
    if min(present) == max(present):
        return {"mean": mean, "std": 1.0}
    variance = sum((x - mean) ** 2 for x in present) / len(present)
    return {"mean": mean, "std": sqrt(variance)}


def transform(values, params):
    mean, std = params["mean"], params["std"]
    filled = [mean if x is None else x for x in values]
    return [(x - mean) / std for x in filled]


def out_of_fold_target_encode(categories, targets, folds):
    if not len(categories) == len(targets) == len(folds):
        raise ValueError("the three lists must have the same length")
    if folds and len(set(folds)) < 2:
        raise ValueError("need at least two folds")
    out = []
    for i, category in enumerate(categories):
        rest = [j for j in range(len(categories)) if j != i]
        same = [targets[j] for j in rest if categories[j] == category]
        pool = same or [targets[j] for j in range(len(categories)) if folds[j] != folds[i]]
        out.append(sum(pool) / len(pool))
    return out
