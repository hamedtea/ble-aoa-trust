"""Chapter 5: random-Fourier-feature ridge regression of the direction cosines (y_B, z_B).

phi(f) = sqrt(2/D) cos(f Z^T / s + b), Z ~ N(0, 1), b ~ U(0, 2 pi); s = median pairwise distance of a training
subsample times a multiplier; ridge lambda. The class keeps the Cholesky factor so that chapter 7 can compute the
Bayesian predictive variance without refitting.

ONE RFF for the whole tutorial (Chapters 5-10): build it with RFF.from_cfg(cfg), which takes the seed of the random
features (rff.seed, NumPy default_rng: first Z, then b), D, lambda, the width multiplier and the subsample (size, seed)
of the median heuristic from configs/default.yaml. The numbers printed in the tutorial are those of this configuration."""
import numpy as np
from scipy.linalg import cho_factor, cho_solve


class RFF:
    def __init__(self, n_in=28, D=1500, ridge=1e-2, seed=0, bw_mult=1.0, bw_sub=1500, bw_seed=1):
        rng = np.random.default_rng(seed)
        self.Z0 = rng.standard_normal((D, n_in))
        self.B0 = rng.uniform(0, 2 * np.pi, D)
        self.D, self.ridge, self.bw_mult, self.bw_sub, self.bw_seed = D, ridge, bw_mult, bw_sub, bw_seed

    @staticmethod
    def from_cfg(cfg, **override):
        r = dict(cfg["rff"]) if cfg else {}
        kw = dict(seed=r.get("seed", 0), D=r.get("features", 1500), ridge=r.get("ridge", 1e-2), bw_mult=r.get("bandwidth_multiplier", 1.0),
                  bw_sub=r.get("bandwidth_subsample", 1500), bw_seed=r.get("bandwidth_seed", 1))
        kw.update(override)
        return RFF(**kw)

    def phi(self, f):
        return np.sqrt(2 / self.D) * np.cos(f @ (self.Z0.T / self.s) + self.B0)

    def fit(self, f, T):
        sub = np.random.default_rng(self.bw_seed).choice(len(f), self.bw_sub, replace=False)
        dd = np.sqrt(((f[sub, None] - f[None, sub]) ** 2).sum(-1))
        self.s = np.median(dd[dd > 0]) * self.bw_mult
        Ph = self.phi(f)
        self.cf = cho_factor(Ph.T @ Ph + self.ridge * np.eye(self.D))
        self.W = cho_solve(self.cf, Ph.T @ T)
        self.resid_var = ((T - Ph @ self.W) ** 2).mean()   # beta^-1: mean squared training residual over both outputs
        return self

    def predict(self, f):
        Pe = self.phi(f)
        return Pe @ self.W, Pe
