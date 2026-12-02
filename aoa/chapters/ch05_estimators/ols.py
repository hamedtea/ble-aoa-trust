"""Chapter 5.1 OLS: Bartlett peak on the grid (Eq. 14), then the closed-form least-squares refinement (Eqs. 15-20)."""
import numpy as np
from .grid import steer_grid, by_wavelength, YB_G, ZB_G, cos_to_angles
from aoa.preprocess.geometry import ANT_DY, ANT_DZ


def bartlett(Qc, A):
    """Eq. (14): power over the grid for packets Qc (n, 2, 8) and steering A (G, 8) -> (n, G)."""
    s = np.einsum("npk,gk->npg", Qc, np.conj(A))
    return (np.abs(s) ** 2).sum(1)


def refine(Qc, A, g0, lam):
    """Stage 2: residual phases at the grid peak (Eq. 15) and the fixed 2x2 solution of Eqs. (17)-(19)."""
    a0 = A[g0]
    xi = np.angle(Qc * np.conj(a0)[:, None, :])[:, :, 1:]          # (n, 2, 7)
    G = np.stack([ANT_DY[1:], ANT_DZ[1:]], 1) * (2 * np.pi / lam)  # (7, 2), rows kappa (dy, dz)
    G2 = np.concatenate([G, G], 0)                                  # V and H
    xi2 = np.concatenate([xi[:, 0], xi[:, 1]], 1)                   # (n, 14)
    delta = np.linalg.solve(G2.T @ G2, G2.T @ xi2.T).T              # (n, 2); equals Eq. (19)
    return delta


def estimate(Qc, lam, return_peak=False):
    """Calibrated phasors (n, 2, 8), wavelengths (n,) -> (az, el) in radians (n,) each."""
    def one(idx, l):
        A = steer_grid(l)
        g0 = bartlett(Qc[idx], A).argmax(1)
        d = refine(Qc[idx], A, g0, l)
        y, z = YB_G[g0] + d[:, 0], ZB_G[g0] + d[:, 1]
        az, el = cos_to_angles(y, z)
        agp, egp = cos_to_angles(YB_G[g0], ZB_G[g0])
        return np.stack([az, el, agp, egp], 1)
    r = by_wavelength(lam, one)
    return (r[:, 0], r[:, 1], r[:, 2], r[:, 3]) if return_peak else (r[:, 0], r[:, 1])
