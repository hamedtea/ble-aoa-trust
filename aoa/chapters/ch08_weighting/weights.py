"""Chapter 8.2: the four weight generators.

equal    w = 1
RFF-A/B  w = 1 / sigma^2 of the calibrated RFF variance (Chapter 7, per axis), applied to every estimator
own      each estimator predicts the sd of its own angle error from x = [log(l1/l2), log Cmin, RSSI, |az|, |el|] (Eq. 60) with a
         ridge regression of the log squared 2D error trained leave-one-position-out; sigma^2 = gamma exp(theta^T x + b) (Eq. 61)"""
import numpy as np


def fit_own_sigma(X, e2, ridge=10.0):
    """Ridge regression of log(e^2) on standardised features X; returns a predictor of sigma^2 with mean matching gamma."""
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    P = ridge * np.eye(Z.shape[1]); P[0, 0] = 0
    th = np.linalg.solve(Z.T @ Z + P, Z.T @ np.log(e2 ** 2 + 1e-6))
    g = (e2 ** 2).sum() / np.exp(Z @ th).sum()
    return lambda Xn: g * np.exp(np.column_stack([np.ones(len(Xn)), (Xn - mu) / sd]) @ th)


def own_sigma(feat, e2, pos):
    """Leave-one-position-out own-sigma (degrees^2) for every packet. feat (n,5), e2 (n,) error of that estimator, pos (n,)."""
    out = np.zeros(len(e2))
    for q in np.unique(pos):
        tr, te = pos != q, pos == q
        out[te] = fit_own_sigma(feat[tr], e2[tr])(feat[te])
    return out
