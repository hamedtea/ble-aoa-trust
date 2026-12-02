import csv
import numpy as np
from aoa.common import cache
from aoa.common.folds import load_folds
from .table_angle import table


def run(cfg):
    """Check the folds: every position and anchor appears, LOPO equals 3*gx+gy."""
    d = np.load(cfg.path("interim", "pk.npz"))
    F = load_folds(cfg)
    assert np.array_equal(F["lopo"], d["gx"] * 3 + d["gy"])
    return {k: sorted(int(i) for i in set(v)) for k, v in F.items()}


def figures(cfg):
    """Median-error table of the RFF estimator and of the constant baseline (the results of the protocols of Chapter 6).
    It READS the predictions that chapter 7 writes to the cache (a data dependency, not an import), so it belongs to the figures
    stage, which `main.py all` runs after every computation stage."""
    d = np.load(cfg.path("interim", "pk.npz"))
    F = load_folds(cfg)
    preds = {p: cache.load_npz(cfg, f"pred_{p}.npz") for p in cfg["protocols"] if cache.exists(cfg, f"pred_{p}.npz")}
    if not preds:
        print("ch06: no predictions in the cache; run chapter 7 first (python main.py run --chapters ch07_uncertainty)")
        return []
    rows = table(d, {k: {a: v[a] for a in ("az", "el")} for k, v in preds.items()}, F)
    out = cfg.path("results") / "tables"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "table_angle.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["protocol", "subset", "estimator", "median_2d_deg"])
        w.writerows(rows)
    print("ch06: wrote", out / "table_angle.csv")
    return rows
