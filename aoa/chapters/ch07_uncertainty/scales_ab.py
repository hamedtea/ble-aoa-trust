"""Chapter 7: variance scales fitted on the inner predictions of one outer fold.

Method A: one global factor eta^2 = mean(rho^2 / v).
Method B: log-linear model log rho^2 = psi(v, v_e, f)^T theta (ridge), rescaled by gamma so that the sum matches."""
import numpy as np


def psi(v, ve, F):
    return np.column_stack([np.ones(len(v)), np.log(v), np.log(ve), F])


def fit_scales(inner, ridge=10.0):
    R = np.concatenate([r["R"] for _, r in inner])
    V = np.concatenate([r["v"] for _, r in inner])
    VE = np.concatenate([r["ve"] for _, r in inner])
    F = np.concatenate([r["F"] for _, r in inner])
    rho2 = 0.5 * (R ** 2).sum(1)
    eta2 = np.mean(rho2 / V)
    Pi = psi(V, VE, F)
    th = np.linalg.solve(Pi.T @ Pi + ridge * np.eye(Pi.shape[1]), Pi.T @ np.log(rho2))
    gam = rho2.sum() / np.exp(Pi @ th).sum()
    return dict(eta2=eta2, th=th, gam=gam, V=V, VE=VE, F=F)


def apply_scales(sc, v, ve, F):
    """Return (vA, vB) for predictions with raw variance v and epistemic part ve."""
    return sc["eta2"] * v, sc["gam"] * np.exp(psi(v, ve, F) @ sc["th"])
