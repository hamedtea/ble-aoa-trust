"""Chapter 4: per-anchor, per-polarization, per-antenna phase offsets from LOS packets, and calibrated phase features.

The offsets are re-estimated INSIDE every training set (never from the test fold)."""
import numpy as np

ANCHORS = (2, 3, 4, 6)


def fit_offsets(Q, A_true, anc, los, train_mask):
    """Circular mean of q * conj(a) over the LOS training packets of each anchor -> {anchor: (2, 8)}."""
    O = {}
    for a in ANCHORS:
        m = train_mask & los & (anc == a)
        o = np.zeros((2, 8))
        if m.sum() > 0:
            for p in (0, 1):
                o[p] = np.angle((Q[m, p, :] * np.conj(A_true[m])).mean(0))
        O[a] = o
    return O


def phase_features(Q, anc, idx, O):
    """cos and sin of the 14 phases (A2..A8, both polarizations) after offset removal -> (n, 28)."""
    f = np.zeros((len(idx), 28))
    for a in ANCHORS:
        m = anc[idx] == a
        if m.any():
            q = Q[idx[m]] * np.exp(-1j * O[a][None])
            ph = np.angle(q[:, :, 1:]).reshape(m.sum(), 14)
            f[m] = np.concatenate([np.cos(ph), np.sin(ph)], 1)
    return f
