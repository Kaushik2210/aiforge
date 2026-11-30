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

Use Welford's update for add (keep a count, a running mean and the sum of
squared deviations from the mean) and the parallel combine of Chan et al. for
merge. Do NOT compute variance as E[x^2] - E[x]^2: with values such as
1e9 + 4 it loses every digit.
"""
import math


class RunningStats:
    def __init__(self):
        self._n = 0
        self._mean = 0.0
        self._m2 = 0.0

    @property
    def count(self):
        return self._n

    @property
    def mean(self):
        if self._n == 0:
            raise ValueError("mean of zero values is undefined")
        return self._mean

    def add(self, x):
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise ValueError(f"x must be an int or float, got {x!r}")
        try:
            v = float(x)
        except OverflowError:
            raise ValueError("x is too large to convert to a float") from None
        if not math.isfinite(v):
            raise ValueError(f"x must be finite, got {x!r}")
        self._n += 1
        delta = v - self._mean
        self._mean += delta / self._n
        self._m2 += delta * (v - self._mean)

    def variance(self, ddof=0):
        if type(ddof) is not int or ddof not in (0, 1):
            raise ValueError("ddof must be the int 0 or 1")
        if self._n == 0:
            raise ValueError("variance of zero values is undefined")
        if self._n - ddof < 1:
            raise ValueError("sample variance (ddof=1) needs at least 2 values")
        return self._m2 / (self._n - ddof)

    def std(self, ddof=0):
        return math.sqrt(self.variance(ddof))

    def merge(self, other):
        if not isinstance(other, RunningStats):
            raise ValueError("other must be a RunningStats")
        out = RunningStats()
        na, nb = self._n, other._n
        if na == 0 and nb == 0:
            return out
        if na == 0:
            out._n, out._mean, out._m2 = nb, other._mean, other._m2
            return out
        if nb == 0:
            out._n, out._mean, out._m2 = na, self._mean, self._m2
            return out
        n = na + nb
        delta = other._mean - self._mean
        out._n = n
        out._mean = self._mean + delta * nb / n
        out._m2 = self._m2 + other._m2 + delta * delta * na * nb / n
        other._n, other._mean, other._m2 = n, out._mean, out._m2
        return out
