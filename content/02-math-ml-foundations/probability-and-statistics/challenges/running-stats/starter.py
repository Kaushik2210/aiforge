"""A streaming mean and variance (Welford's algorithm) that can be merged.

class RunningStats
- RunningStats() starts empty.
- add(x): include one value. x must be an int or a float (a bool is NOT
  accepted), and must be finite (not NaN, not infinity), and an int must be
  small enough to convert to a float. Anything else raises ValueError and
  leaves the object exactly as it was.
- count: the number of values added so far (an int, 0 when empty).
- mean: the mean of the values (a float). Raises ValueError when count is 0.
- variance(ddof=0): the variance. ddof=0 is the population variance (divide
  the sum of squared deviations by n), ddof=1 is the sample variance (divide by
  n - 1). Rules, checked in this order:
  * ddof must be the int 0 or the int 1; anything else (2, -1, 0.5, None,
    True, "1") raises ValueError;
  * with count 0 raise ValueError;
  * with ddof=1 and count 1 raise ValueError (needs at least 2 values).
  With one value and ddof=0 the variance is 0.0.
- std(ddof=0): the square root of variance(ddof), with the same errors.
- merge(other): other must be a RunningStats (else ValueError). Return a NEW
  RunningStats whose count, mean and variance equal those of a single object
  that had been given the values of both streams. Neither self nor other is
  modified, and the result shares no state with them (adding to the result
  later must not change self or other). Merging with an empty object works.

Each add must take constant time and memory: do not keep the values in a
list. Adding 10,000 values has to finish in well under a second.

Use Welford's update for add (keep a count, a running mean and the sum of
squared deviations from the mean) and the parallel combine of Chan et al. for
merge. Do NOT compute variance as E[x^2] - E[x]^2: with values such as
1e9 + 4 it loses every digit.
"""


class RunningStats:
    def __init__(self):
        # TODO: keep a count, a running mean and the sum of squared deviations.
        raise NotImplementedError

    @property
    def count(self):
        raise NotImplementedError

    @property
    def mean(self):
        raise NotImplementedError

    def add(self, x):
        raise NotImplementedError

    def variance(self, ddof=0):
        raise NotImplementedError

    def std(self, ddof=0):
        raise NotImplementedError

    def merge(self, other):
        raise NotImplementedError
