"""Error, coverage and precision/recall helpers shared by chapters 6-10."""
import numpy as np

deg = np.degrees


def angle_error_deg(az_hat, el_hat, az, el):
    """Per-axis and 2D angular error in degrees (azimuth and elevation treated as a plane)."""
    ea, ee = deg(az_hat - az), deg(el_hat - el)
    return ea, ee, np.hypot(ea, ee)


def chi2_coverage(ea, ee, sa, se, levels):
    """Observed coverage of the 2D ellipse at the given nominal levels."""
    z2 = (ea / sa) ** 2 + (ee / se) ** 2
    return np.array([(z2 <= -2 * np.log(1 - l)).mean() for l in levels])


def precision_recall(good, selected):
    n = int(selected.sum())
    return (good[selected].mean() if n else float("nan")), (good[selected].sum() / good.sum() if good.sum() else float("nan"))


def cdf(x):
    x = np.sort(x)
    return x, np.arange(1, len(x) + 1) / len(x)
