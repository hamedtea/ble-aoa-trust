"""Chapter 7: nested RFF predictions with methods A and B for every protocol.
Writes results/cache/pred_<protocol>.npz and inner_<protocol>.pkl (inner-fold predictions used by chapter 10)."""
import time
import numpy as np
from aoa.common import cache
from aoa.common.folds import load_folds
from aoa.chapters.ch06_protocols.nested import run_nested
from .bayes_rff import make_fit_predict
from .delta_method import to_angles
from .scales_ab import fit_scales, apply_scales


def run_protocol(d, fold, cfg, log=print):
    N = len(d["az"])
    fp = make_fit_predict(d, cfg)
    out = {k: np.zeros(N) for k in ("az", "el", "jaz", "jel", "v", "ve", "vA", "vB", "eta")}
    SC, INN, t0 = [], {}, time.time()
    for q, te, o, inner in run_nested(fold, fp):
        SC.append(o["s"])
        a, e, ja, je = to_angles(o["t"])
        sc = fit_scales(inner, cfg["scales"]["method_b_ridge"])
        vA, vB = apply_scales(sc, o["v"], o["ve"], o["F"])
        for k, v in (("az", a), ("el", e), ("jaz", ja), ("jel", je), ("v", o["v"]), ("ve", o["ve"]), ("vA", vA), ("vB", vB)):
            out[k][te] = v
        out["eta"][te] = np.sqrt(sc["eta2"])
        ang = [to_angles(r["t"]) for _, r in inner]
        vAi, vBi = apply_scales(sc, sc["V"], sc["VE"], sc["F"])
        INN[q] = dict(idx=np.concatenate([i for i, _ in inner]), az=np.concatenate([x[0] for x in ang]), el=np.concatenate([x[1] for x in ang]),
                      jaz=np.concatenate([x[2] for x in ang]), jel=np.concatenate([x[3] for x in ang]), v=sc["V"], ve=sc["VE"], vA=vAi, vB=vBi, F=sc["F"])
        log(f"  fold {q}: s={o['s']:.2f} eta={np.sqrt(sc['eta2']):.2f} t={time.time() - t0:.0f}s")
    return out, np.array(SC), INN


def run(cfg, protocols=None):
    d = np.load(cfg.path("interim", "pk.npz"))
    F = load_folds(cfg)
    for proto in protocols or cfg["protocols"]:
        print(f"ch07: protocol {proto}")
        out, SC, INN = run_protocol(d, F[proto], cfg)
        cache.save_npz(cfg, f"pred_{proto}.npz", **out, SC=SC)
        cache.save_pkl(cfg, f"inner_{proto}.pkl", INN)


def figures(cfg):
    from .fig_calibration_ab import make
    from . import tables_fig27
    make(cfg)
    tables_fig27.table16(cfg)
    tables_fig27.fig27(cfg)
    from aoa.viz.text_tables import symbol_table
    symbol_table(cfg, 15, "table15_uncertainty_parameters")
