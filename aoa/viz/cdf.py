"""Empirical CDF drawing."""
import numpy as np


def ecdf(ax, x, from_zero=False, **kw):
    x = np.sort(x)
    y = np.arange(1, len(x) + 1) / len(x)
    if from_zero:
        x, y = np.r_[0, x], np.r_[0, y]
    return ax.plot(x, y, **kw)


def step_cdf(ax, x, xs, **kw):
    """CDF evaluated on a grid xs."""
    x = np.sort(x)
    return ax.plot(xs, np.searchsorted(x, xs, side="right") / len(x), **kw)
