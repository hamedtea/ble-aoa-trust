"""Chapter 6 (results of the protocols): median 2D angle error of the RFF estimator and of the constant-direction baseline, per protocol and LOS/NLOS."""
import numpy as np
from aoa.common.metrics import angle_error_deg
from aoa.preprocess.geometry import direction_cosines


def constant_baseline(d, fold):
    """Mean training direction cosines (y_B, z_B) of the other folds -> angles."""
    yB, zB = direction_cosines(d["az"], d["el"])
    T = np.stack([yB, zB], 1)
    az = np.zeros(len(T))
    el = np.zeros(len(T))
    for q in sorted(set(fold)):
        te = fold == q
        y, zc = T[~te].mean(0)
        x = np.sqrt(max(1 - y ** 2 - zc ** 2, 1e-6))
        az[te], el[te] = np.arctan2(-y, x), np.arcsin(zc)
    return dict(az=az, el=el)


def table(d, preds, fold_by_proto):
    rows = []
    for proto, pred in preds.items():
        base = constant_baseline(d, fold_by_proto[proto])
        for sub, m in (("LOS", d["los"]), ("NLOS", ~d["los"])):
            for name, p in (("RFF", pred), ("constant", base)):
                _, _, e = angle_error_deg(p["az"], p["el"], d["az"], d["el"])
                rows.append((proto, sub, name, float(np.median(e[m]))))
    return rows
