"""Chapter 3: CFO statistics (mean -0.150 rad/sample, std 0.028, limit pi/8)."""
import numpy as np


def cfo_stats(omega):
    return dict(mean=float(omega.mean()), std=float(omega.std()), limit=float(np.pi / 8), max_abs=float(np.abs(omega).max()))
