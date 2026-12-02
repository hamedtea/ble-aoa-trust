import numpy as np
from .cfo_check import cfo_stats


def run(cfg):
    from aoa.common import cache
    d = np.load(cfg.path("interim", "pk.npz"))
    s = cfo_stats(d["om"])
    cache.save_json(cfg, "ch03_cfo.json", s)
    return s


def figures(cfg):
    print("ch03: figure code (fig_cfo.py) of the frozen v0 is not part of this repository version")
