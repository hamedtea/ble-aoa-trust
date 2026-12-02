"""Chapter 7: per-axis angle sigmas of method raw / A / B and their chi-square coverage."""
import numpy as np
deg = np.degrees


def sigmas(p, method):
    """p: prediction dict with keys v, vA, vB, jaz, jel (arrays). Returns (sigma_az, sigma_el) in degrees."""
    f = 1.0 if method == "raw" else np.sqrt(p["v" + method] / p["v"])
    return deg(np.sqrt(p["v"]) * p["jaz"]) * f, deg(np.sqrt(p["v"]) * p["jel"]) * f
