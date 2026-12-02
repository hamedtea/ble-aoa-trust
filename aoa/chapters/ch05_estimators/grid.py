"""Chapter 5: the 1.5-degree direction grid shared by OLS, MUSIC and PDDA, and the conversion cosines -> angles (Eq. 5, 20)."""
import numpy as np
from aoa.preprocess.geometry import ANT_DY, ANT_DZ

STEP_DEG = 1.5
AX = np.arange(-90, 90 + 1e-9, STEP_DEG)                 # 121 values, azimuth and elevation
AZ_G, EL_G = [m.ravel() for m in np.meshgrid(np.radians(AX), np.radians(AX), indexing="ij")]
YB_G, ZB_G = -np.cos(EL_G) * np.sin(AZ_G), np.sin(EL_G)  # direction cosines of every grid point (Eq. 5)
N_AX = len(AX)


def steer_grid(lam):
    """Plane-wave steering vectors a_k(u) of every grid point for wavelength lam (m): (n_grid, 8)."""
    kap = 2 * np.pi / lam
    return np.exp(1j * kap * (YB_G[:, None] * ANT_DY[None, :] + ZB_G[:, None] * ANT_DZ[None, :]))


def cos_to_angles(yB, zB):
    """Eq. (5)/(20): el = arcsin zB, az = atan2(-yB, xB), xB = sqrt(1 - yB^2 - zB^2)."""
    xB = np.sqrt(np.clip(1 - yB ** 2 - zB ** 2, 1e-9, None))
    return np.arctan2(-yB, xB), np.arcsin(np.clip(zB, -1, 1))


def by_wavelength(lam, fn):
    """Apply fn(index_array, wavelength) per BLE channel and stack the results."""
    out = None
    for l in np.unique(lam):
        idx = np.where(lam == l)[0]
        r = fn(idx, l)
        if out is None:
            out = np.zeros((len(lam),) + r.shape[1:], r.dtype)
        out[idx] = r
    return out
