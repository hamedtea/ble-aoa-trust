"""Carrier-frequency-offset removal from A1 sample pairs 8 apart (Eq. 10)."""
import numpy as np

# sample pairs (a, b) with b = a + 8 inside the A1 reference slots of both polarizations
PAIRS = [(8, 16), (17, 25), (44, 52), (53, 61), (26, 34), (35, 43), (62, 70), (71, 79)]


def estimate_omega(X):
    """rad/sample, one value per packet. X: (N, 82) complex."""
    return np.angle(sum(X[:, b] * np.conj(X[:, a]) for a, b in PAIRS)) / 8


def derotate(X, omega):
    n = np.arange(X.shape[1])
    return X * np.exp(-1j * omega[:, None] * n[None, :])
