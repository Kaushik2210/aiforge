"""k-nearest-neighbours classification from scratch (standard library only).

knn_predict(train_x, train_y, query, k=3)
- train_x: a non-empty list of points, each a list or tuple of numbers (ints
  or floats); train_y: a list of labels, one per training point. query: one
  point (a list or tuple of numbers). Labels are compared with == and must be
  hashable and orderable with < among themselves (strings or ints are fine). Labels that compare equal are the same label (1, 1.0
  and True are one label). Coordinates must be finite numbers: NaN and infinity
  are not supported.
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

def knn_predict(train_x, train_y, query, k=3):
    # TODO: validate, rank the training points by (distance, index), vote among
    # the first k, and break vote ties by summed distance and then by label.
    raise NotImplementedError


def knn_predict_many(train_x, train_y, queries, k=3):
    # TODO: validate the training data once, then predict for each query.
    raise NotImplementedError
