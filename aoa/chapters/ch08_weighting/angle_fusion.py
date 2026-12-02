"""Chapter 8.1: K packets per (tag position, anchor) drawn at random (200 draws) from LOS, NLOS or both pooled; weighted mean per axis
(Eq. 59); 2D error against the geometric reference."""
import numpy as np


def draws(pair, los, scenario, K, n_draws=200, seed=0):
    """Yield (pair_id, index array (n_draws, K)) for every pair that has at least one packet in the scenario."""
    rng = np.random.default_rng(seed)
    for g in np.unique(pair):
        m = (pair == g) & {"LOS": los, "NLOS": ~los, "mixed": np.ones_like(los)}[scenario]
        idx = np.where(m)[0]
        if len(idx) == 0:
            continue
        if scenario == "mixed" and (((pair == g) & los).sum() == 0 or ((pair == g) & ~los).sum() == 0):
            continue           # mixed = pairs that have both LOS and NLOS packets (this rule reproduces the tails of Table 18)
        rep = len(idx) < K
        yield g, np.stack([rng.choice(idx, K, replace=rep) for _ in range(n_draws)])


def weighted_mean(theta, w):
    """theta, w: (n_draws, K) -> fused angle (n_draws,)."""
    return (w * theta).sum(1) / w.sum(1)


def fuse_errors(az, el, saz, sel, truth_az, truth_el, ix):
    """Fused 2D error in degrees for index array ix (n_draws, K) with per-axis sigmas (saz, sel)."""
    fa = weighted_mean(az[ix], 1 / saz[ix] ** 2)
    fe = weighted_mean(el[ix], 1 / sel[ix] ** 2)
    return np.hypot(np.degrees(fa - truth_az[ix[:, 0]]), np.degrees(fe - truth_el[ix[:, 0]]))
