"""Wrong on purpose: treats each run of equal labels as its own group."""
from itertools import groupby


def time_split(times, cutoff, gap=0):
    if gap < 0:
        raise ValueError("gap must not be negative")
    train = [i for i, t in enumerate(times) if t < cutoff - gap]
    test = [i for i, t in enumerate(times) if t >= cutoff]
    return train, test


def group_k_fold(groups, k):
    runs = []
    for _, run in groupby(range(len(groups)), key=lambda i: groups[i]):
        runs.append(list(run))
    if k < 2 or k > len(set(groups)):
        raise ValueError("need 2 <= k <= number of distinct groups")
    folds = [[] for _ in range(k)]
    for run in sorted(runs, key=len, reverse=True):
        min(folds, key=len).extend(run)
    return [([i for i in range(len(groups)) if i not in fold], sorted(fold)) for fold in folds]
