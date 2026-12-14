"""Two splitters that do not leak, written by hand (no scikit-learn here).

Both functions work with row indices (0, 1, 2, ...). Every list of indices they
return is in ascending order. Neither function modifies its input.

time_split(times, cutoff, gap=0) -> (train, test)
- times is a list of numbers, one per row, in ANY order.
- train: the rows whose time is < cutoff - gap.
- test: the rows whose time is >= cutoff.
- Rows with cutoff - gap <= time < cutoff are in the gap: they are in neither.
  With gap=0 there is no gap.
- Rows with equal times therefore always end up in the same place.
- Either list may be empty. An empty times gives ([], []).
- A negative gap raises ValueError.

group_k_fold(groups, k) -> [(train, test), ...]   (k pairs)
- groups is a list of hashable labels (user id, patient id, ...), one per row.
- All rows of a group go into the same test fold, so no group is on both sides
  of any fold. Every row is in exactly one test fold. train is all other rows.
- Which fold gets which group:
    1. Count the rows of each group.
    2. Order the groups by that count, largest first. Groups with equal counts
       keep the order in which they first appear in the input.
    3. Give each group in turn to the fold that has the fewest test rows so far.
       If several folds tie, take the lowest fold number.
- Return the pairs in fold-number order: fold 0, fold 1, ..., fold k - 1.
- Raise ValueError if k < 2 or if k is greater than the number of distinct
  groups.
"""


def time_split(times, cutoff, gap=0):
    # TODO: check the gap, then walk over the rows and put each index in train,
    # in test, or nowhere.
    raise NotImplementedError


def group_k_fold(groups, k):
    # TODO: count the rows per group, check k, assign groups to folds with the
    # rule above, then build the k (train, test) pairs.
    raise NotImplementedError
