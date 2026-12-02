"""Evaluation folds: random 5-fold, time-block 5-fold, leave-one-position-out (LOPO).

The folds used for every number of the tutorial are SHIPPED in data/processed/folds.npz and loaded by
load_folds(). The generators below document the rule and re-create the folds approximately:
  lopo  : exact   (fold = 3 * gx + gy, the 8 tag positions)
  time5 : 99.7 % identical (per (position, anchor), packets sorted by time, split in 5 equal blocks)
  rand5 : NOT reproducible (the original seed was not recorded); use the shipped file.
"""
import numpy as np
from pathlib import Path


def load_folds(cfg):
    f = np.load(Path(cfg.path("processed")) / "folds.npz")
    return {k: f[k] for k in f.files}


def make_lopo(gx, gy):
    return gx * 3 + gy


def make_time5(pos, anc, ts, k=5):
    key = pos * 10 + anc
    fold = np.zeros(len(ts), int)
    for g in np.unique(key):
        i = np.where(key == g)[0]
        rank = ts[i].argsort().argsort()
        fold[i] = np.minimum(rank * k // len(i), k - 1)
    return fold


def make_rand5(n, seed=0, k=5):
    return np.random.default_rng(seed).integers(0, k, n)
