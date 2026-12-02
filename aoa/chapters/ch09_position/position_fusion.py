"""Chapter 9.2-9.3: inverse-covariance fusion of floor fixes (Eq. 65) over K packets per anchor and all anchors that see a tag position.

Equal weights give the plain mean of the floor points; the other weightings enter through Sigma_i = J diag(sigma_az^2, sigma_el^2) J^T (Eqs. 63-64)."""
import numpy as np
from .plane_position import floor_position, CLIP


def jacobian(a, e, h):
    """Eq. (63): rows (dx/daz, dx/del), (dy/daz, dy/del); a, e clipped angles in radians -> (n, 2, 2)."""
    J = np.zeros((len(a), 2, 2))
    J[:, 0, 0] = -h / np.cos(a) ** 2
    J[:, 1, 0] = -h * np.tan(e) * np.tan(a) / np.cos(a)
    J[:, 1, 1] = -h / (np.cos(a) * np.cos(e) ** 2)
    return J


def covariances(a, e, saz_deg, sel_deg, h):
    J = jacobian(a, e, h)
    D = np.zeros((len(a), 2, 2)); D[:, 0, 0] = np.radians(saz_deg) ** 2; D[:, 1, 1] = np.radians(sel_deg) ** 2
    return J @ D @ np.transpose(J, (0, 2, 1))


def fuse(P, S=None):
    """P (n, 2) floor points, S (n, 2, 2) covariances or None (equal weights) -> fused point (2,) (Eq. 65)."""
    if S is None:
        return P.mean(0)
    Wi = np.linalg.inv(S + 1e-12 * np.eye(2))
    return np.linalg.solve(Wi.sum(0), np.einsum("nij,nj->i", Wi, P))
