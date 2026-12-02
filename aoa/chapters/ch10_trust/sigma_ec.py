"""Chapter 10: sigma-EC on the chi-square-2 radius. kappa maps sigma_r to the 90 % quantile of the angle error norm (isotonic over ten bins);
zeta = kappa(sigma_r) / sigma_r is the calibration ratio, over-confident if zeta > tau_zeta."""
import numpy as np
from scipy.stats import chi2
from sklearn.isotonic import IsotonicRegression

C90 = float(np.sqrt(chi2.ppf(0.9, 2)))                          # 2.146 (the 2.15 of the text)
TAU_ZETA = float(np.sqrt(chi2.ppf(0.95, 2) / chi2.ppf(0.9, 2)))  # 1.14


def sigma_r(sAa, sAe):
    return np.sqrt((sAa ** 2 + sAe ** 2) / 2)


def fit_kappa(s, r, bins=10, level=0.90):
    """s: sigma_r (deg), r: 2D angle error norm (deg) of the inner predictions. Returns kappa(s) = isotonic 90 % quantile / C90."""
    q = np.quantile(s, np.linspace(0, 1, bins + 1))
    b = np.clip(np.searchsorted(q, s, side="right") - 1, 0, bins - 1)
    sm = np.array([np.median(s[b == k]) for k in range(bins)])
    p90 = np.array([np.quantile(r[b == k], level) for k in range(bins)])
    ir = IsotonicRegression(increasing=True, out_of_bounds="clip").fit(sm, p90)
    return lambda x: ir.predict(x) / C90
