"""Two cleaning steps, written by hand. See starter.py for the contract."""

from collections import Counter
from statistics import median


def drop_duplicates(rows, subset=None, keep="first"):
    if keep not in ("first", "last") and keep is not False:
        raise ValueError(f"unknown keep: {keep!r}")
    if subset is None:
        columns = list({name: None for row in rows for name in row})
    else:
        columns = list({name: None for row in rows for name in row})
        if not columns:
            raise ValueError("subset must not be empty")
    keys = [tuple(row[name] for name in columns) for row in rows]
    if keep is False:
        counts = Counter(keys)
        return [dict(row) for row, key in zip(rows, keys) if counts[key] == 1]
    order = range(len(rows))
    if keep == "last":
        order = reversed(order)
    chosen = {}
    for i in order:
        chosen.setdefault(keys[i], i)
    return [dict(rows[i]) for i in sorted(chosen.values())]


def fill_missing(rows, column, strategy="mean", value=None):
    if strategy not in ("mean", "median", "mode", "constant"):
        raise ValueError(f"unknown strategy: {strategy!r}")
    if strategy == "constant" and value is None:
        raise ValueError("constant needs a value")
    present = [row[column] for row in rows if row[column] is not None]
    if strategy == "constant":
        fill = value
    elif not present:
        fill = None
    elif strategy == "mean":
        fill = sum(present) / len(present)
    elif strategy == "median":
        fill = median(present)
    else:
        counts = Counter(present)
        top = max(counts.values())
        fill = min(v for v, n in counts.items() if n == top)
    result = []
    for row in rows:
        new = dict(row)
        if new[column] is None:
            new[column] = fill
        result.append(new)
    return result
