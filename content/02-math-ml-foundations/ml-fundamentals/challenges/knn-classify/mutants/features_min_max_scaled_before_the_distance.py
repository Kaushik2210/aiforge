"""k-nearest-neighbours classification from scratch (standard library only).

knn_predict(train_x, train_y, query, k=3)
- train_x: a non-empty list of points, each a list or tuple of numbers (ints
  or floats); train_y: a list of labels, one per training point. query: one
  point (a list or tuple of numbers). Labels are compared with == and must be
  hashable and orderable with < among themselves (strings or ints are fine).
- distance(a, b) = math.sqrt(sum of (a[i] - b[i]) ** 2 over i, added in
  order). This is the Euclidean distance.
- Sort the training points by (distance to the query, training index) and take
  the first k. So ties in distance are broken by the LOWER training index.
  If k is larger than the number of training points, all of them are used.
- The prediction is the label that occurs most often among those k neighbours
  (a majority vote). If several labels have the same number of votes, the tie
  is broken, in this order, by
  1. the smaller SUM of the distances of the neighbours that carry the label
     (add the distances in the order of the neighbour list above);
  2. if those sums are exactly equal, the label that sorts first (smallest by <).
- The returned label is the label object from train_y.
- Raise ValueError if: train_x is not a non-empty list; train_y is not a list
  of the same length as train_x; any training point or the query is not a list
  or tuple, is empty, or does not have the same number of coordinates as the
  others; k is not an int (a bool is NOT accepted) or is below 1.
- Nothing passed in is modified.

knn_predict_many(train_x, train_y, queries, k=3)
- queries: a list of points. Return a list with knn_predict(...) for each
  query, in order. The training data and k are validated exactly as above even
  when queries is empty (which returns []). If queries is not a list, or any
  query has the wrong number of coordinates, raise ValueError.
"""
import math


def _validate(train_x, train_y, k):
    if not isinstance(train_x, list) or len(train_x) == 0:
        raise ValueError("train_x must be a non-empty list")
    if not isinstance(train_y, list) or len(train_y) != len(train_x):
        raise ValueError("train_y must be a list with one label per training point")
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be an int of at least 1")
    dim = None
    for point in train_x:
        if not isinstance(point, (list, tuple)) or len(point) == 0:
            raise ValueError("every training point must be a non-empty list or tuple")
        if dim is None:
            dim = len(point)
        elif len(point) != dim:
            raise ValueError("training points must all have the same number of coordinates")
    return dim


def _check_query(query, dim):
    if not isinstance(query, (list, tuple)) or len(query) != dim:
        raise ValueError("the query must be a list or tuple with %d coordinates" % dim)


def _predict(train_x, train_y, query, k):
    scored = []
    dim = len(query)
    lo = [min(p[j] for p in train_x) for j in range(dim)]
    hi = [max(p[j] for p in train_x) for j in range(dim)]
    span = [(hi[j] - lo[j]) or 1 for j in range(dim)]
    for i, point in enumerate(train_x):
        total = 0.0
        for j in range(dim):
            total += ((point[j] - query[j]) / span[j]) ** 2
        scored.append((math.sqrt(total), i))
    scored.sort()
    neighbours = scored[: min(k, len(scored))]
    votes = {}
    dist_sum = {}
    for d, i in neighbours:
        label = train_y[i]
        votes[label] = votes.get(label, 0) + 1
        dist_sum[label] = dist_sum.get(label, 0.0) + d
    best = None
    for label in votes:
        key = (-votes[label], dist_sum[label])
        if best is None or key < best[0] or (key == best[0] and label < best[1]):
            best = (key, label)
    return best[1]


def knn_predict(train_x, train_y, query, k=3):
    dim = _validate(train_x, train_y, k)
    _check_query(query, dim)
    return _predict(train_x, train_y, query, k)


def knn_predict_many(train_x, train_y, queries, k=3):
    dim = _validate(train_x, train_y, k)
    if not isinstance(queries, list):
        raise ValueError("queries must be a list")
    for q in queries:
        _check_query(q, dim)
    return [_predict(train_x, train_y, q, k) for q in queries]
