"""Chapter 7: RFF fit with the Bayesian predictive variance  v = beta^-1 + beta^-1 phi^T (Phi^T Phi + lambda I)^-1 phi."""
import numpy as np
from scipy.linalg import cho_solve
from aoa.preprocess.geometry import steering, direction_cosines
from aoa.chapters.ch04_model.calibration import fit_offsets, phase_features
from aoa.chapters.ch05_estimators.rff import RFF


def make_fit_predict(d, cfg):
    """Return fit_predict(train_mask, test_idx) for the nested harness of chapter 6."""
    r = cfg["rff"]
    Q, anc, los = d["Q"], d["anc"], d["los"]
    A_true = steering(d["lam"], d["az"], d["el"])
    yB, zB = direction_cosines(d["az"], d["el"])
    T = np.stack([yB, zB], 1)

    def fit_predict(trm, te):
        tr = np.where(trm)[0]
        O = fit_offsets(Q, A_true, anc, los, trm)
        ftr, fte = phase_features(Q, anc, tr, O), phase_features(Q, anc, te, O)
        m = RFF(28, r["features"], r["ridge"], r["seed"], r["bandwidth_multiplier"], r["bandwidth_subsample"], r["bandwidth_seed"]).fit(ftr, T[tr])
        t, Pe = m.predict(fte)
        ve = m.resid_var * np.einsum("ij,ji->i", Pe, cho_solve(m.cf, Pe.T))
        return dict(t=t, v=m.resid_var + ve, ve=ve, F=fte, s=m.s, R=T[te] - t)
    return fit_predict
