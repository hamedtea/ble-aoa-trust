import numpy as np
from .cfo_check import cfo_stats


def run(cfg):
    from aoa.common import cache
    d = np.load(cfg.path("interim", "pk.npz"))
    s = cfo_stats(d["om"])
    cache.save_json(cfg, "ch03_cfo.json", s)
    return s


def figures(cfg):
    """Figures 7 and 8 (they read the raw I/Q samples once; without the raw file Figure 7 is reduced to a histogram)."""
    from . import fig_phasors
    X = fig_phasors._raw(cfg)
    fig_phasors.fig8(cfg, X=X)
    fig_phasors.fig7(cfg, X=X)
    from .table_pattern import table3
    table3(cfg)
