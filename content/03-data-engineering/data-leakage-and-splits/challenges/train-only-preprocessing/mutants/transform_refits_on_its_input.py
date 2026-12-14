"""Wrong on purpose: learns new statistics from the data it is transforming (test-set leakage)."""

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
    if any(x is not None for x in values):
        fresh = fit_scaler(values)
        mean, std = fresh["mean"], fresh["std"]
    filled = [mean if x is None else x for x in values]
    return [(x - mean) / std for x in filled]


def out_of_fold_target_encode(categories, targets, folds):
    if not len(categories) == len(targets) == len(folds):
        raise ValueError("the three lists must have the same length")
    if folds and len(set(folds)) < 2:
        raise ValueError("need at least two folds")
    # What each fold may learn from: totals over the rows outside that fold.
    learned = {}
    for fold in set(folds):
        sums, counts = {}, {}
        total, n = 0.0, 0
        for category, target, other in zip(categories, targets, folds):
            if other != fold:
                sums[category] = sums.get(category, 0.0) + target
                counts[category] = counts.get(category, 0) + 1
                total += target
                n += 1
        means = {category: sums[category] / counts[category] for category in sums}
        learned[fold] = (means, total / n)
    encoded = []
    for category, fold in zip(categories, folds):
        means, fallback = learned[fold]
        encoded.append(means.get(category, fallback))
    return encoded
