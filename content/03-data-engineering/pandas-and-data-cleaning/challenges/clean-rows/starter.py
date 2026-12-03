"""Two cleaning steps, written by hand (no pandas here).

rows is a list of dicts. Values are hashable scalars (numbers, strings, bools,
None, never NaN) and None means "missing". Both functions return a NEW list of NEW dicts in
the original order. They never modify rows or the dicts inside it. An empty list
of rows gives [] (argument errors about keep, subset and strategy still apply).

drop_duplicates(rows, subset=None, keep="first")
- subset is a non-empty list of column names to compare. None means all columns.
- Two rows are duplicates when their values in those columns are equal with
  ordinary ==, so None equals None and 1 equals 1.0.
- keep="first" keeps the first row of each group, keep="last" keeps the last,
  keep=False drops EVERY row of a group that has two or more rows.
- Raise KeyError if a row lacks a column in subset. With subset=None, raise
  KeyError if a row lacks a column that another row has.
- Raise ValueError for an empty subset or any other value of keep.

fill_missing(rows, column, strategy="mean", value=None)
- Replace None in column. Values that are not None stay unchanged.
- "mean" and "median" are for number columns. The median of an even number of
  values is the average of the two middle ones.
- "mode" is the most frequent value. If several tie, use the smallest.
- "constant" uses value. value is ignored by the other strategies.
- The three computed strategies use only the non-missing values. If every value
  is missing, they leave the None values as they are.
- Raise KeyError if a row lacks column.
- Raise ValueError for an unknown strategy, or "constant" with value=None.
"""


def drop_duplicates(rows, subset=None, keep="first"):
    # TODO: decide which columns to compare, build a key per row, count the keys,
    # then keep rows according to `keep`.
    raise NotImplementedError


def fill_missing(rows, column, strategy="mean", value=None):
    # TODO: check the arguments, compute the fill value from the non-missing
    # values, then build new dicts.
    raise NotImplementedError
