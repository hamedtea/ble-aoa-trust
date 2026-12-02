"""Chapter 2: sanity summary of the corrected geometry."""
import numpy as np
from aoa.preprocess.build import build


def run(cfg):
    from aoa.common import cache
    d = np.load(cfg.path("interim", "pk.npz"))
    s = {"packets": int(len(d["az"])), "az_deg_range": [float(np.degrees(d["az"].min())), float(np.degrees(d["az"].max()))],
         "el_deg_range": [float(np.degrees(d["el"].min())), float(np.degrees(d["el"].max()))]}
    cache.save_json(cfg, "ch02_summary.json", s)
    return s


def figures(cfg):
    print("ch02: figure code (fig_frames.py) of the frozen v0 is not part of this repository version")
