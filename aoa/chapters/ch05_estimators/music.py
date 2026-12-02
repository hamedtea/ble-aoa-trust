"""Chapter 5.2 MUSIC with K = 1 source: covariance of the V and H snapshots (Eq. 21), closed-form eigenvector (Eqs. 23-24),
cost over the grid (Eq. 25). No sub-grid step."""
import numpy as np
from .grid import steer_grid, by_wavelength, AZ_G, EL_G, cos_to_angles, YB_G, ZB_G


def eigvec(Qc):
    """Dominant eigenvector e1 (n, 8) and (lambda1, lambda2, |c|) from the 2x2 closed form, Eqs. (23)-(24)."""
    qV, qH = Qc[:, 0], Qc[:, 1]
    c = (np.conj(qV) * qH).sum(1)
    ac = np.abs(c)
    e1 = (qV + np.exp(-1j * np.angle(c))[:, None] * qH) / np.sqrt(2 * (8 + ac))[:, None]
    return e1, 4 + ac / 2, 4 - ac / 2, ac


def cost(e1, A):
    """Eq. (25): C_M(u) = 1 - |e1^H a(u)|^2 / ||a||^2 (n, G)."""
    return 1 - np.abs(e1.conj() @ A.T) ** 2 / 8.0


def estimate(Qc, lam):
    e1 = eigvec(Qc)[0]

    def one(idx, l):
        g = cost(e1[idx], steer_grid(l)).argmin(1)
        az, el = cos_to_angles(YB_G[g], ZB_G[g])
        return np.stack([az, el], 1)
    r = by_wavelength(lam, one)
    return r[:, 0], r[:, 1]
