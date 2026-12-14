"""Wrong on purpose: measures the gap in distinct time values before the cutoff."""


def time_split(times, cutoff, gap=0):
    if gap < 0:
        raise ValueError("gap must not be negative")
    earlier = sorted({t for t in times if t < cutoff})
    keep = set(earlier[: max(0, len(earlier) - int(gap))])
    train = [i for i, t in enumerate(times) if t in keep]
    test = [i for i, t in enumerate(times) if t >= cutoff]
    return train, test


def group_k_fold(groups, k):
    rows = {}
    for i, group in enumerate(groups):
        rows.setdefault(group, []).append(i)
    if k < 2 or k > len(rows):
        raise ValueError("need 2 <= k <= number of distinct groups")
    folds = [[] for _ in range(k)]
    for group in sorted(rows, key=lambda group: len(rows[group]), reverse=True):
        min(folds, key=len).extend(rows[group])
    return [([i for i in range(len(groups)) if i not in fold], sorted(fold)) for fold in folds]
