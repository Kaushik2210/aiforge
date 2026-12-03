"""Group-by and left join, written by hand (no pandas here).

Rows are dicts with hashable scalar values. None means "missing" (there is no NaN). Neither
function modifies its inputs.

group_aggregate(rows, key, column, agg)
- agg is "sum", "count", "mean", "min" or "max". "sum" and "mean" are for
  number columns.
- Return a list with one dict per distinct value of row[key], sorted by that
  value. Each dict is {key: group_value, agg: result}, so
  group_aggregate(rows, "city", "sales", "sum") gives
  [{"city": "Oslo", "sum": 5}, ...]. Group values can be compared with each other.
- Rows whose key value is None are left out.
- None values in column are skipped. "count" counts the values that are left.
  A group with no values left still appears: sum 0, count 0, and None for
  mean, min and max.
- Raise KeyError if a row lacks key or column. Raise ValueError for an unknown
  agg, or if key == agg (the two output names would clash).

left_join(left, right, on)
- on is one column name found in both tables. A table's columns are the keys of
  its first row, and all rows of one table have the same columns.
- Return one NEW dict for every (left row, right row) pair whose on values are
  equal (==). None matches None. A left row with no match appears once, with
  None in every right column. Keep left order; several matches follow right order.
- The on column appears once. Any other name that is in BOTH tables becomes
  name_x (from left) and name_y (from right).
- If right is empty, there are no right columns to add.
- Raise KeyError if any row of either table lacks on.
- Raise ValueError if two output columns would get the same name, for example
  when left already has "v" and "v_x" and right has "v".
"""


def group_aggregate(rows, key, column, agg):
    # TODO: split the values into a dict of lists, then apply, then combine.
    raise NotImplementedError


def left_join(left, right, on):
    # TODO: index the right rows by key, work out the output column names, then
    # walk the left rows.
    raise NotImplementedError
