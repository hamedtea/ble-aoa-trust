"""Chapter 7: direction cosines -> angles, and the delta-method Jacobian norms (Eq. 49)."""
import numpy as np


def to_angles(t):
    y, zc = t[:, 0], t[:, 1]
    x = np.sqrt(np.clip(1 - y ** 2 - zc ** 2, 1e-6, None))
    a = np.arctan2(-y, x)
    e = np.arcsin(np.clip(zc, -1, 1))
    Jaz = np.stack([-1 / x, -y * zc / (x * (1 - zc ** 2))], 1)
    Jel = np.stack([np.zeros_like(y), 1 / np.sqrt(1 - zc ** 2)], 1)
    return a, e, np.linalg.norm(Jaz, axis=1), np.linalg.norm(Jel, axis=1)
