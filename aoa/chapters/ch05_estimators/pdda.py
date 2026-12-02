"""Chapter 5.3 PDDA with K = 1: data ratios to A1 averaged over V and H (Eq. 26), grid minimum of the squared distance (Eq. 28),
equivalently the maximum of the weighted cosine fit (Eq. 29). No sub-grid step."""
import numpy as np
from .grid import steer_grid, by_wavelength, cos_to_angles, YB_G, ZB_G


def ratios(Qc):
    return Qc.mean(1)[:, 1:]                 # x_k, k = 2..8, (n, 7)


def vote(Qc, A):
    """Total vote S(u) = Re sum_k x_k a_k*(u), Eq. (29) (n, G); C_P = sum|x_k|^2 + 7 - 2 S."""
    return np.real(ratios(Qc) @ np.conj(A[:, 1:]).T)


def estimate(Qc, lam):
    def one(idx, l):
        g = vote(Qc[idx], steer_grid(l)).argmax(1)
        az, el = cos_to_angles(YB_G[g], ZB_G[g])
        return np.stack([az, el], 1)
    r = by_wavelength(lam, one)
    return r[:, 0], r[:, 1]
