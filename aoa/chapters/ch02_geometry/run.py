"""Chapter 2: sanity summary of the corrected geometry."""
import numpy as np


def run(cfg):
    from aoa.common import cache
    d = np.load(cfg.path("interim", "pk.npz"))
    s = {"packets": int(len(d["az"])), "az_deg_range": [float(np.degrees(d["az"].min())), float(np.degrees(d["az"].max()))],
         "el_deg_range": [float(np.degrees(d["el"].min())), float(np.degrees(d["el"].max()))]}
    cache.save_json(cfg, "ch02_summary.json", s)
    return s


def figures(cfg):
    from . import figs
    from aoa.viz import diagrams
    figs.make(cfg)
    diagrams.fig1(cfg)          # Figure 1 (Chapter 1 has no group of its own)
