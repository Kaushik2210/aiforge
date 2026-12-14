"""Wrong on purpose: slices by position as if the rows were already in time order."""


def time_split(times, cutoff, gap=0):
    if gap < 0:
        raise ValueError("gap must not be negative")
    ordered = sorted(times)
    train = list(range(sum(1 for t in ordered if t < cutoff - gap)))
    test = list(range(len(times) - sum(1 for t in ordered if t >= cutoff), len(times)))
    return train, test


def group_k_fold(groups, k):
    # A dict keeps keys in the order they were first seen.
    rows = {}
    for i, group in enumerate(groups):
        rows.setdefault(group, []).append(i)
    if k < 2 or k > len(rows):
        raise ValueError("need 2 <= k <= number of distinct groups")
    # sorted() is stable, so equal sizes stay in first-appearance order.
    order = sorted(rows, key=lambda group: len(rows[group]), reverse=True)
    folds = [[] for _ in range(k)]
    for group in order:
        smallest = min(range(k), key=lambda f: len(folds[f]))
        folds[smallest].extend(rows[group])
    pairs = []
    for fold in folds:
        test = sorted(fold)
        held_out = set(test)
        train = [i for i in range(len(groups)) if i not in held_out]
        pairs.append((train, test))
    return pairs
