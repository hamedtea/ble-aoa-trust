"""Chapter 8.2: packet quality features of Eq. (60): log(lambda1/lambda2) (two largest eigenvalues of the packet covariance, MUSIC
closed form), log C_min (minimum phase-fit cost of the estimator), RSSI and the estimated angles |az|, |el|.

C_min: OLS 1 - P_max/128 (normalised Bartlett misfit), MUSIC min C_M (Eq. 25), PDDA min C_P (Eq. 28); RBF and RFF have no
plane-wave cost and use the MUSIC minimum."""
import numpy as np
from aoa.chapters.ch05_estimators import music, pdda, ols
from aoa.chapters.ch05_estimators.grid import steer_grid, by_wavelength


def cmin_all(Qc, lam):
    def one(idx, l):
        A = steer_grid(l)
        q = Qc[idx]
        cb = 1 - ols.bartlett(q, A).max(1) / 128.0
        e1 = music.eigvec(q)[0]
        cm = music.cost(e1, A).min(1)
        S = pdda.vote(q, A).max(1)
        cp = (np.abs(pdda.ratios(q)) ** 2).sum(1) + 7 - 2 * S
        return np.stack([cb, cm, cp], 1)
    r = by_wavelength(lam, one)
    return dict(ols=r[:, 0], music=r[:, 1], pdda=r[:, 2], rbf=r[:, 1], rff=r[:, 1])


def lam_ratio(Qc):
    _, l1, l2, _ = music.eigvec(Qc)
    return np.log(l1 / np.maximum(l2, 1e-6))
