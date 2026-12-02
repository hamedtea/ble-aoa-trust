"""Chapter 10: logistic trust model, label quantile and the threshold t* from the inner out-of-fold scores."""
import numpy as np
from sklearn.linear_model import LogisticRegression


def lr_fit(U, y, C=0.05):
    mu, sd = U.mean(0), U.std(0) + 1e-9
    m = LogisticRegression(C=C, max_iter=3000).fit((U - mu) / sd, y)
    return lambda X: m.predict_proba((X - mu) / sd)[:, 1]


def inner_oof(U, y, g, C=0.05):
    """Leave-one-inner-fold-out scores."""
    oof = np.zeros(len(y))
    for gg in np.unique(g):
        t = g == gg
        oof[t] = lr_fit(U[~t], y[~t], C)(U[t])
    return oof


def threshold(oof, y, grid, target, min_n):
    """Lowest P with precision >= target and at least min_n selected; fallback: the highest P with min_n selected."""
    ok = [t for t in grid if (oof >= t).sum() >= min_n and y[oof >= t].mean() >= target]
    if ok:
        return min(ok), False
    return max(t for t in grid if (oof >= t).sum() >= min_n), True


def make_grid(cfg):
    a, b, n = cfg["trust"]["grid"]
    return np.linspace(a, b, int(n))
