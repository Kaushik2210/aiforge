"""Classification metrics from scratch (standard library only).

All functions take two lists (or tuples) of labels of the same length,
y_true and y_pred. A label can be any value that can be compared with ==
(ints, strings, bools ...). macro_f1 additionally needs labels that can be
hashed, but they do NOT need to be sortable or of the same type.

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
import math


def _check(y_true, y_pred):
    if not isinstance(y_true, (list, tuple)) or not isinstance(y_pred, (list, tuple)):
        raise ValueError("y_true and y_pred must be lists or tuples")
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    if len(y_true) == 0:
        raise ValueError("y_true and y_pred must not be empty")


def confusion_counts(y_true, y_pred, positive=1):
    _check(y_true, y_pred)
    tp = fp = fn = tn = 0
    for t, p in zip(y_true, y_pred):
        t_pos = t == positive
        p_pos = p == positive
        if t_pos and p_pos:
            tp += 1
        elif p_pos:
            fp += 1
        elif t_pos:
            fn += 1
        else:
            tn += 1
    return (tp, fp, fn, tn)


def accuracy(y_true, y_pred):
    _check(y_true, y_pred)
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    return correct / len(y_true)


def precision(y_true, y_pred, positive=1):
    tp, fp, fn, tn = confusion_counts(y_true, y_pred, positive)
    if tp + fp == 0:
        return 0.0
    return tp / (tp + fp)


def recall(y_true, y_pred, positive=1):
    tp, fp, fn, tn = confusion_counts(y_true, y_pred, positive)
    if tp + fn == 0:
        return 0.0
    return tp / (tp + fn)


def f1(y_true, y_pred, positive=1):
    tp, fp, fn, tn = confusion_counts(y_true, y_pred, positive)
    denom = 2 * tp + fp + fn
    if denom == 0:
        return 0.0
    return 2 * tp / denom


def macro_f1(y_true, y_pred):
    _check(y_true, y_pred)
    classes = []
    seen = set()
    for label in list(y_true) + list(y_pred):
        if label not in seen:
            seen.add(label)
            classes.append(label)
    ps = [precision(y_true, y_pred, c) for c in classes]
    rs = [recall(y_true, y_pred, c) for c in classes]
    p = sum(ps) / len(ps)
    r = sum(rs) / len(rs)
    return 2 * p * r / (p + r) if p + r else 0.0
