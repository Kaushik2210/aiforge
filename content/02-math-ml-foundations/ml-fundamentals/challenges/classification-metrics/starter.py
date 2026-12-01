"""Classification metrics from scratch (standard library only).

All functions take two lists (or tuples) of labels of the same length,
y_true and y_pred. A label can be any value that can be compared with ==
(ints, strings, bools ...). macro_f1 additionally needs labels that can be
hashed, but they do NOT need to be sortable or of the same type. Labels that
compare equal are the same label (1, 1.0 and True are one label); NaN labels
are not supported.

confusion_counts(y_true, y_pred, positive=1)
- Treat the label `positive` as the positive class and every other label as
  negative. Return a tuple (tp, fp, fn, tn) of ints:
  tp = true positive (y_true positive, y_pred positive),
  fp = false positive (y_true not positive, y_pred positive),
  fn = false negative (y_true positive, y_pred not positive),
  tn = true negative (neither is positive).
  The four counts add up to len(y_true). `positive` may be a label that never
  appears; then tp = fp = fn = 0 and tn = len(y_true).

accuracy(y_true, y_pred)
- The fraction of positions where y_pred[i] == y_true[i], as a float.

precision(y_true, y_pred, positive=1) = tp / (tp + fp)
recall(y_true, y_pred, positive=1)    = tp / (tp + fn)
f1(y_true, y_pred, positive=1) = the harmonic mean of precision and recall,
  which equals 2 * tp / (2 * tp + fp + fn).
- Each returns a float. If its denominator is 0 (no predicted positives for
  precision, no true positives to find for recall, tp = fp = fn = 0 for f1)
  it returns 0.0 and does not raise. Note that f1 is also 0.0 whenever tp is 0.

macro_f1(y_true, y_pred)
- The plain average of the per-class F1 scores, where each class in turn is
  the positive label (and all other labels count as negative). The classes
  are all labels that appear in y_true OR in y_pred, each counted once. A
  class that is only ever predicted (never true) has F1 0.0 and still counts.

Validation (every function): y_true and y_pred must each be a list or a tuple
(anything else, including a string, raises ValueError). They must have the
same length and must not be empty, otherwise raise ValueError.

The inputs are never modified.
"""

def confusion_counts(y_true, y_pred, positive=1):
    # TODO: validate, then count (tp, fp, fn, tn) for the positive label.
    raise NotImplementedError


def accuracy(y_true, y_pred):
    # TODO: fraction of positions where the labels match.
    raise NotImplementedError


def precision(y_true, y_pred, positive=1):
    # TODO: tp / (tp + fp), or 0.0 when the denominator is 0.
    raise NotImplementedError


def recall(y_true, y_pred, positive=1):
    # TODO: tp / (tp + fn), or 0.0 when the denominator is 0.
    raise NotImplementedError


def f1(y_true, y_pred, positive=1):
    # TODO: harmonic mean of precision and recall (0.0 when undefined).
    raise NotImplementedError


def macro_f1(y_true, y_pred):
    # TODO: average the per-class F1 over every label seen in y_true or y_pred.
    raise NotImplementedError
