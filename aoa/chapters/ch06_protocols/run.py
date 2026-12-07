import numpy as np
from aoa.common import cache
from aoa.common.folds import load_folds
from . import tables, fig_protocols


def run(cfg):
    """Check the folds: every position and anchor appears, LOPO equals 3*gx+gy."""
    d = np.load(cfg.path("interim", "pk.npz"))
    F = load_folds(cfg)
    assert np.array_equal(F["lopo"], d["gx"] * 3 + d["gy"])
    return {k: sorted(int(i) for i in set(v)) for k, v in F.items()}


def figures(cfg):
    """Tables 12 and 14 and Figures 24-26 from the Chapter 5 predictions (est_*.npz) and the RFF table_angle.csv of Chapter 7."""
    d = dict(np.load(cfg.path("interim", "pk.npz")))
    F = load_folds(cfg)
    if not all(cache.exists(cfg, f"est_{p}.npz") for p in cfg["protocols"]):
        print("ch06: run chapter 5 first (python main.py run --chapters ch05_estimators)")
        return []
    E = tables.load_est(cfg, cache)
    rows = tables.write(cfg, d, E)
    from .table_verdict import table13
    table13(cfg, d, E)
    fig_protocols.fig24(cfg, d, F, E); fig_protocols.fig25(cfg, d, E); fig_protocols.fig26(cfg, d, E)
    # RFF / constant-baseline rows (Chapter 7 predictions), as before
    if all(cache.exists(cfg, f"pred_{p}.npz") for p in cfg["protocols"]):
        import csv
        from .table_angle import table
        preds = {p: cache.load_npz(cfg, f"pred_{p}.npz") for p in cfg["protocols"]}
        r = table(d, {k: {a: v[a] for a in ("az", "el")} for k, v in preds.items()}, F)
        with open(cfg.path("results") / "tables" / "table_angle.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["protocol", "subset", "estimator", "median_2d_deg"]); w.writerows(r)
    print("ch06: wrote Tables 12 and 14, Figures 24-26")
    return rows
