"""Wrong on purpose: treats gap as a number of rows to drop, not a length of time."""


def time_split(times, cutoff, gap=0):
    if gap < 0:
        raise ValueError("gap must not be negative")
    before = sorted((i for i, t in enumerate(times) if t < cutoff), key=lambda i: times[i])
    train = sorted(before[: max(0, len(before) - int(gap))])
    test = [i for i, t in enumerate(times) if t >= cutoff]
    return train, test


def group_k_fold(groups, k):
    rows = {}
    for i, group in enumerate(groups):
        rows.setdefault(group, []).append(i)
    if k < 2 or k > len(rows):
        raise ValueError("need 2 <= k <= number of distinct groups")
    order = sorted(rows, key=lambda group: len(rows[group]), reverse=True)
    folds = [[] for _ in range(k)]
    for group in order:
        min(folds, key=len).extend(rows[group])
    return [([i for i in range(len(groups)) if i not in fold], sorted(fold)) for fold in folds]
