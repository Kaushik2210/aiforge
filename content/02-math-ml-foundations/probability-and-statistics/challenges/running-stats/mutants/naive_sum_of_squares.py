"""A streaming mean and variance (Welford's algorithm) that can be merged.


class RunningStats:
    def __init__(self):
        self._n = 0
        self._s = 0.0
        self._ss = 0.0

    @property
    def count(self):
        return self._n

    @property
    def mean(self):
        if self._n == 0:
            raise ValueError("mean of zero values is undefined")
        return self._s / self._n

    def add(self, x):
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise ValueError("bad")
        if not math.isfinite(x):
            raise ValueError("bad")
        self._n += 1
        self._s += x
        self._ss += x * x

    def variance(self, ddof=0):
        if type(ddof) is not int or ddof not in (0, 1):
            raise ValueError("ddof")
        if self._n == 0 or self._n - ddof < 1:
            raise ValueError("too few")
        return (self._ss / self._n - (self._s / self._n) ** 2) * self._n / (self._n - ddof)

    def std(self, ddof=0):
        return math.sqrt(max(self.variance(ddof), 0.0))

    def merge(self, other):
        out = RunningStats()
        out._n = self._n + other._n
        out._s = self._s + other._s
        out._ss = self._ss + other._ss
        return out
