"""Run all five estimators of Chapter 5 under a fold assignment (default leave-one-position-out): offsets re-estimated inside
every training set (Section 4.3), physics estimators on calibrated phasors, RBF and RFF trained on the other folds."""
import numpy as np
from aoa.preprocess.geometry import steering, direction_cosines
from aoa.chapters.ch04_model.calibration import fit_offsets, phase_features, ANCHORS
from . import ols, music, pdda
from .rbf import RBF
from .rff import RFF
from .grid import cos_to_angles


def calibrate(d, O):
    Qc = d["Q"].copy()
    for a in ANCHORS:
        m = d["anc"] == a
        Qc[m] = Qc[m] * np.exp(-1j * O[a][None])
    return Qc


def run_all(d, fold, cfg=None, which=("ols", "music", "pdda", "rbf", "rff"), calibrated=True, mode=None):
    """mode: "lopo" (default, offsets from the training positions), "raw" (no calibration), "insample" (offsets from all LOS packets),
    "oracle" (offsets from the LOS packets of the held-out position itself; not a valid result)."""
    mode = mode or ("lopo" if calibrated else "raw")
    n = len(fold)
    out = {k: dict(az=np.zeros(n), el=np.zeros(n)) for k in which}
    A_true = steering(d["lam"], d["az"], d["el"])
    yB, zB = direction_cosines(d["az"], d["el"])
    T = np.stack([yB, zB], 1)
    r = (cfg or {}).get("rff", {}) if cfg else {}
    for q in sorted(set(fold)):
        te = np.where(fold == q)[0]
        trm = fold != q
        mask = {"lopo": trm, "insample": np.ones(n, bool), "oracle": ~trm, "raw": None}[mode]
        O = fit_offsets(d["Q"], A_true, d["anc"], d["los"], mask) if mask is not None else {a: np.zeros((2, 8)) for a in ANCHORS}
        Qc = calibrate(d, O)
        for k, mod in (("ols", ols), ("music", music), ("pdda", pdda)):
            if k in which:
                az, el = mod.estimate(Qc[te], d["lam"][te])
                out[k]["az"][te], out[k]["el"][te] = az, el
        if "rbf" in which or "rff" in which:
            tri = np.where(trm)[0]
            ftr, fte = phase_features(d["Q"], d["anc"], tri, O), phase_features(d["Q"], d["anc"], te, O)
            if "rbf" in which:
                m = RBF().fit(ftr, T[tri])
                p, _ = m.predict(fte)
                out["rbf"]["az"][te], out["rbf"]["el"][te] = cos_to_angles(p[:, 0], p[:, 1])
            if "rff" in which:
                m = RFF(seed=r.get("seed", 0), D=r.get("features", 1500), ridge=r.get("ridge", 1e-2),
                         bw_mult=r.get("protocol_bandwidth_multiplier", r.get("bandwidth_multiplier", 1.0)), bw_sub=r.get("bandwidth_subsample", 1500),
                         bw_seed=r.get("bandwidth_seed", 1)).fit(ftr, T[tri])
                p, _ = m.predict(fte)
                out["rff"]["az"][te], out["rff"]["el"][te] = cos_to_angles(p[:, 0], p[:, 1])
    return out
