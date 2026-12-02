"""Reliability and coverage panels."""
import numpy as np
from .style import METHOD, probability_ticks


def decile_reliability(ax, p, good, color, label, th=None):
    """Observed share good against mean predicted P in ten equal-count bins; th = per-fold thresholds (band + median line)."""
    q = np.quantile(p, np.linspace(0, 1, 11))
    b = np.clip(np.searchsorted(q, p, side="right") - 1, 0, 9)
    ax.plot([p[b == j].mean() for j in range(10)], [good[b == j].mean() for j in range(10)], "o-", color=color, lw=2.4, ms=6, label=label)
    if th is not None:
        ax.axvspan(th.min(), th.max(), color=color, alpha=.13)
        ax.axvline(np.median(th), color=color, lw=2.4, ls="--")


def nominal_vs_observed(ax, z2, levels, color, label, **kw):
    qp = -2 * np.log(1 - levels)
    ax.plot(levels, [(z2 <= q).mean() for q in qp], ".-", color=color, lw=2, ms=4, label=label, **kw)


def diagonal(ax):
    ax.plot([0, 1], [0, 1], "k--", lw=1.2)
