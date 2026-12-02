"""Chapter 9: floor position from an angle estimate, and the radius r = sqrt(tr Sigma_p) by the delta method.

The tag lies on the floor plane z = 0 below an anchor at height h: x = a_x - h tan(az), y = a_y - h tan(el) / cos(az)."""
import numpy as np

CLIP = np.radians(70)


def floor_position(ax, ay, az, el, h):
    a, e = np.clip(az, -CLIP, CLIP), np.clip(el, -CLIP, CLIP)
    return a, e, ax - h * np.tan(a), ay - h * np.tan(e) / np.cos(a)


def position_error(xh, yh, tx, ty):
    return np.hypot(xh - tx, yh - ty)


def radius(a, e, sa_deg, se_deg, h):
    """Delta-method radius sqrt(tr Sigma_p) (metres) from the angle sigmas (degrees); a, e in radians."""
    dxa = -h / np.cos(a) ** 2
    dya = -h * np.tan(e) * np.tan(a) / np.cos(a)
    dye = -h / (np.cos(a) * np.cos(e) ** 2)
    sa, se = np.radians(sa_deg), np.radians(se_deg)
    return np.sqrt((dxa ** 2 + dya ** 2) * sa ** 2 + dye ** 2 * se ** 2)
