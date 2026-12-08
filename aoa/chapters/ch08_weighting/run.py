"""Chapter 8: weighted angle estimation. Needs the Chapter 5 predictions (est_lopo.npz) and Chapter 7 sigmas (pred_lopo.npz).
Writes results/cache/wae_lopo.npz (per-packet angles and per-axis sigmas for every estimator and weighting) and Table 18 / Figures 28-29."""
import csv
import numpy as np
from aoa.common import cache
from aoa.common.folds import load_folds
from aoa.chapters.ch04_model.calibration import fit_offsets
from aoa.chapters.ch05_estimators.protocols import calibrate
from aoa.chapters.ch07_uncertainty.coverage import sigmas
from aoa.preprocess.geometry import steering
from . import weights, features, angle_fusion

ESTS = ["ols", "music", "pdda", "rbf", "rff"]
WEIGHTS = ["equal", "RFF-A", "RFF-B", "own"]
SCEN = ["LOS", "NLOS", "mixed"]
deg = np.degrees


def packet_sigmas(cfg, d, E, P):
    """Per-axis sigma (degrees) of every estimator and weighting -> {(est, w): (saz, sel)}."""
    F = load_folds(cfg)["lopo"]
    A_true = steering(d["lam"], d["az"], d["el"])
    Qc = np.zeros_like(d["Q"])
    cm = {k: np.zeros(len(F)) for k in ESTS}
    lr = np.zeros(len(F))
    for q in np.unique(F):
        te = F == q
        O = fit_offsets(d["Q"], A_true, d["anc"], d["los"], ~te)
        Q = calibrate(d, O)
        c = features.cmin_all(Q[te], d["lam"][te])
        for k in ESTS:
            cm[k][te] = c[k]
        lr[te] = features.lam_ratio(Q[te])
    S = {}
    one = np.ones(len(F))
    for k in ESTS:
        az, el = E[f"{k}_az"], E[f"{k}_el"]
        e2 = np.hypot(deg(az - d["az"]), deg(el - d["el"]))
        X = np.column_stack([lr, np.log(np.maximum(cm[k], 1e-6)), d["rssi"].astype(float), np.abs(deg(az)), np.abs(deg(el))])
        s2 = weights.own_sigma(X, e2, F)
        S[(k, "equal")] = (one, one)
        S[(k, "RFF-A")] = sigmas(P, "A")
        S[(k, "RFF-B")] = sigmas(P, "B")
        S[(k, "own")] = (np.sqrt(s2 / 2), np.sqrt(s2 / 2))
    return S


def evaluate(d, E, S, Ks=(1, 5, 10), n_draws=200):
    pair = d["gx"] * 30 + d["gy"] * 10 + d["anc"]
    los = d["los"].astype(bool)
    res = {}
    for k in ESTS:
        az, el = E[f"{k}_az"], E[f"{k}_el"]
        for w in WEIGHTS:
            saz, sel = S[(k, w)]
            for sc in SCEN:
                for K in Ks:
                    errs = [angle_fusion.fuse_errors(az, el, saz, sel, d["az"], d["el"], ix) for _, ix in angle_fusion.draws(pair, los, sc, K, n_draws)]
                    e = np.concatenate(errs)
                    res[(k, w, sc, K)] = (float(np.median(e)), float(np.quantile(e, .95)))
    return res


def run(cfg):
    d = dict(np.load(cfg.path("interim", "pk.npz")))
    L = cache.load_npz(cfg, "est_lopo.npz")
    P = dict(cache.load_npz(cfg, "pred_lopo.npz"))
    E = {f"{k}_{c}": L[f"{k}_{c}"] for k in ESTS if f"{k}_az" in L.files for c in ("az", "el")}
    S = packet_sigmas(cfg, d, E, P)
    res = evaluate(d, E, S)
    cache.save_pkl(cfg, "wae_lopo.pkl", res)
    return res


def table18(res):
    return [[k.upper(), w] + [f"{res[(k, w, sc, 10)][0]:.1f} / {res[(k, w, sc, 10)][1]:.1f}" for sc in SCEN] for k in ESTS for w in WEIGHTS]


def figures(cfg):
    from . import figs
    res = cache.load_pkl(cfg, "wae_lopo.pkl")
    out = cfg.path("results") / "tables"; out.mkdir(parents=True, exist_ok=True)
    with open(out / "table18_wae_k10.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["estimator", "weights", "LOS", "NLOS", "mixed"]); w.writerows(table18(res))
    figs.fig28(cfg, res); figs.fig29(cfg, res)
    from aoa.viz.text_tables import symbol_table
    symbol_table(cfg, 17, "table17_weighting_parameters")
