"""Wrong on purpose: averages one mean per other fold, so small folds count too much."""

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
        per_fold = []
        for other in set(folds) - {fold}:
            same = [t for c, t, f in zip(categories, targets, folds) if f == other and c == category]
            if same:
                per_fold.append(sum(same) / len(same))
        if per_fold:
            out.append(sum(per_fold) / len(per_fold))
        else:
            pool = [t for t, f in zip(targets, folds) if f != fold]
            out.append(sum(pool) / len(pool))
    return out
