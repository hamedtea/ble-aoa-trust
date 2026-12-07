import numpy as np
from .cfo_check import cfo_stats


def run(cfg):
    from aoa.common import cache
    d = np.load(cfg.path("interim", "pk.npz"))
    s = cfo_stats(d["om"])
    cache.save_json(cfg, "ch03_cfo.json", s)
    return s


def figures(cfg):
    """Figure 8 (packet phasors). Figure 7 (A1 samples of one packet before/after the CFO correction) needs the raw I/Q samples, which are not in
    data/interim/pk.npz; only the histogram of the estimated omega is drawn (fig07c_cfo_hist.png)."""
    from . import fig_phasors
    fig_phasors.fig8(cfg)
    fig_phasors.fig7(cfg)
    from .table_pattern import table3
    table3(cfg)
