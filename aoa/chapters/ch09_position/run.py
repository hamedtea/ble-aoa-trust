"""Chapter 9: plane-constrained localisation. For every tag position K in {5, 10} packets per anchor are drawn (200 draws per position and
scenario, seed 0), the floor fixes of all anchors are fused with inverse-covariance weights and the error is the distance to the true
position. Needs the Chapter 5 (est_lopo.npz), Chapter 7 (pred_lopo.npz) and Chapter 8 (own sigma) results."""
import csv
import numpy as np
from aoa.common import cache
from aoa.chapters.ch08_weighting import run as c8
from aoa.chapters.ch08_weighting.run import ESTS, WEIGHTS, SCEN
from .plane_position import floor_position
from .position_fusion import covariances, fuse


def evaluate(d, E, S, h, Ks=(1, 5, 10), n_draws=200, seed=0):
    los = d["los"].astype(bool)
    pos = d["gx"] * 3 + d["gy"]
    res = {}
    for k in ESTS:
        a, e, x, y = floor_position(d["ax"], d["ay"], E[f"{k}_az"], E[f"{k}_el"], h)
        P = np.stack([x, y], 1)
        for w in WEIGHTS:
            saz, sel = S[(k, w)]
            Sig = None if w == "equal" else covariances(a, e, saz, sel, h)
            for sc in SCEN:
                for K in Ks:
                    rng = np.random.default_rng(seed)
                    errs = []
                    for q in np.unique(pos):
                        anchors = [g for g in np.unique(d["anc"][pos == q])]
                        pools = []
                        for g in anchors:
                            m = (pos == q) & (d["anc"] == g) & {"LOS": los, "NLOS": ~los, "mixed": np.ones_like(los)}[sc]
                            if m.sum():
                                pools.append(np.where(m)[0])
                        if not pools:
                            continue
                        tx, ty = d["tx"][pos == q][0], d["ty"][pos == q][0]
                        for _ in range(n_draws):
                            ix = np.concatenate([rng.choice(p, K, replace=len(p) < K) for p in pools])
                            f = fuse(P[ix], None if Sig is None else Sig[ix])
                            errs.append(np.hypot(f[0] - tx, f[1] - ty))
                    errs = np.array(errs)
                    res[(k, w, sc, K)] = (float(np.median(errs)), float(np.quantile(errs, .95)))
    return res


def run(cfg):
    d = dict(np.load(cfg.path("interim", "pk.npz")))
    L = cache.load_npz(cfg, "est_lopo.npz")
    P = dict(cache.load_npz(cfg, "pred_lopo.npz"))
    E = {f"{k}_{c}": L[f"{k}_{c}"] for k in ESTS for c in ("az", "el")}
    S = c8.packet_sigmas(cfg, d, E, P)
    res = evaluate(d, E, S, cfg["geometry"]["anchor_height_m"])
    cache.save_pkl(cfg, "pos_lopo.pkl", res)
    return res


def table21(res, K=10):
    return [[k.upper(), w] + [f"{res[(k, w, sc, K)][0]:.2f} / {res[(k, w, sc, K)][1]:.2f}" for sc in SCEN] for k in ESTS for w in WEIGHTS]


def table22(res):
    rows = []
    for sc in SCEN:
        for K in (5, 10):
            c = [(k, w) for k in ESTS for w in WEIGHTS]
            bm = min(c, key=lambda t: res[(t[0], t[1], sc, K)][0]); bp = min(c, key=lambda t: res[(t[0], t[1], sc, K)][1])
            rows.append([sc, K, f"{bm[0].upper()} + {bm[1]}: {res[(*bm, sc, K)][0]:.2f} / {res[(*bm, sc, K)][1]:.2f}",
                         f"{bp[0].upper()} + {bp[1]}: {res[(*bp, sc, K)][0]:.2f} / {res[(*bp, sc, K)][1]:.2f}"])
    return rows


def figures(cfg):
    from . import figs
    res = cache.load_pkl(cfg, "pos_lopo.pkl")
    out = cfg.path("results") / "tables"; out.mkdir(parents=True, exist_ok=True)
    with open(out / "table21_position_k10.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["estimator", "weights", "LOS", "NLOS", "mixed"]); w.writerows(table21(res))
    with open(out / "table22_best.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["scenario", "K", "best_median", "best_p95"]); w.writerows(table22(res))
    figs.fig30(cfg); figs.fig31(cfg, res)
    figs.fig32(cfg)
    from aoa.viz.text_tables import symbol_table
    symbol_table(cfg, 19, "table19_position_parameters")
