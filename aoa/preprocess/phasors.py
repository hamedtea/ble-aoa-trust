"""One unit-modulus phasor per antenna and polarization, relative to A1 (Chapter 3)."""
import numpy as np

REV_ANT = [0, 7, 6, 5, 4, 3, 2, 1]   # the reversed frame visits A1, A8, ..., A2


def sample_table():
    """S[pol][antenna] -> the 4 sample indices of that antenna (pol 0 = V, 1 = H)."""
    S = [[[] for _ in range(8)] for _ in range(2)]
    for pol, (f0, f1) in {0: (8, 17), 1: (26, 35)}.items():
        for base in (0, 36):
            for i in range(8):
                S[pol][i].append(f0 + base + i)
            for j, a in enumerate(REV_ANT):
                S[pol][a].append(f1 + base + j)
    for p in (0, 1):
        for k in range(8):
            assert len(S[p][k]) == 4
    return S


def phasors(Y):
    """Y: derotated samples (N, 82) -> Q (N, 2, 8) complex, |Q| = 1, Q[:, :, 0] = 1."""
    S = sample_table()
    Q = np.zeros((len(Y), 2, 8), complex)
    for p in (0, 1):
        c = np.stack([Y[:, S[p][k]].mean(1) for k in range(8)], 1)
        c = c / np.abs(c)
        Q[:, p, :] = c / c[:, :1]
    return Q
