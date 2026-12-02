"""Frames, corrected positions and true angles (Chapter 2). World: x north, y west, z up, origin under anchor .103."""
import numpy as np

ANTENNA_D = 0.037715
# antenna k of the 3x3 patch array minus the centre square, A1 top-left, clockwise (y along the board, z up)
ANT_DY = ANTENNA_D * np.array([0, 1, 2, 2, 2, 1, 0, 0.])
ANT_DZ = ANTENNA_D * np.array([0, 0, 0, -1, -2, -2, -2, -1.])


def corrected(grid, offset):
    """Grid coordinate (0, 1, 2) -> metres: c + delta(c)."""
    return np.array([x + offset[int(x)] for x in grid])


def anchor_xy(anchor_ip, anchor_grid, offset):
    ax = np.array([anchor_grid[a][0] + offset[anchor_grid[a][0]] for a in anchor_ip])
    ay = np.array([anchor_grid[a][1] + offset[anchor_grid[a][1]] for a in anchor_ip])
    return ax, ay


def true_angles(tx, ty, ax, ay, h):
    """Azimuth az = atan2(dx, h), elevation el = asin(dy / L); returns radians."""
    dx, dy = ax - tx, ay - ty
    L = np.sqrt(dx ** 2 + dy ** 2 + h ** 2)
    return np.arctan2(dx, h), np.arcsin(dy / L)


def direction_cosines(az, el):
    """y_B = -cos(el) sin(az), z_B = sin(el)."""
    return -np.cos(el) * np.sin(az), np.sin(el)


def steering(lam, az, el):
    """Plane-wave steering vectors, shape (N, 8), phase sign +."""
    yB, zB = direction_cosines(az, el)
    kap = 2 * np.pi / lam
    return np.exp(1j * kap[:, None] * (ANT_DY[None, :] * yB[:, None] + ANT_DZ[None, :] * zB[:, None]))
