"""Chapter 5: predictions of the five estimators, cached for chapters 6 and 8.

Physics estimators (OLS, MUSIC, PDDA) are evaluated once with leave-one-position-out calibration (as in Table 12, where their
columns do not depend on the protocol); RBF and RFF are evaluated under every protocol of cfg.protocols."""
import numpy as np
from aoa.common import cache
from aoa.common.folds import load_folds
from .protocols import run_all


def run(cfg):
    d = dict(np.load(cfg.path("interim", "pk.npz")))
    F = load_folds(cfg)
    res = {}
    for proto in cfg["protocols"]:
        which = ("ols", "music", "pdda", "rbf", "rff") if proto == "lopo" else ("rbf", "rff")
        o = run_all(d, F[proto], cfg, which=which)
        if proto != "lopo":
            lo = cache.load_npz(cfg, "est_lopo.npz") if cache.exists(cfg, "est_lopo.npz") else None
        arrs = {f"{k}_{c}": v[c] for k, v in o.items() for c in ("az", "el")}
        cache.save_npz(cfg, f"est_{proto}.npz", **arrs)
        res[proto] = sorted(o)
    return res


def figures(cfg):
    from . import figs_packet, fig_calibration
    fig_calibration.fig9(cfg)   # also writes Tables 5 and 6
    for f in figs_packet.ALL:
        f(cfg)
    from aoa.viz.text_tables import symbol_table
    for n, stem in ((7, "table07_ols_parameters"), (8, "table08_music_parameters"), (9, "table09_pdda_parameters"), (11, "table11_learning_parameters")):
        symbol_table(cfg, n, stem)
