"""Wrong on purpose: fallback is the mean over other categories everywhere, own fold included."""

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
    for category, fold in zip(categories, folds):
        same = [t for c, t, f in zip(categories, targets, folds) if c == category and f != fold]
        pool = same or [t for c, t in zip(categories, targets) if c != category]
        pool = pool or targets
        out.append(sum(pool) / len(pool))
    return out
