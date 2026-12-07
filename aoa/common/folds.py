"""Evaluation folds: random 5-fold, time-block 5-fold, leave-one-position-out (LOPO).

The folds used for every number of the tutorial are SHIPPED in data/processed/folds.npz and loaded by
load_folds(). The generators below document the rule:
  lopo  : exact   (fold = 3 * gx + gy, the 8 tag positions)
  time5 : exact   (V1.1.1) per (position, anchor) pair: the packets of the pair are sorted by time stamp and cut into 5
          contiguous blocks of equal size; fold k holds out the k-th time block of EVERY pair, so every anchor and every
          position is in every fold (make_time5). The shipped V1.1.0 file followed this rule for 99.7 % of the packets
          (22 border packets in the original packet order); it is kept in folds_v1_time5_perpair.npz.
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
        rank = np.argsort(np.argsort(ts[i], kind="stable"), kind="stable")
        fold[i] = np.minimum(rank * k // len(i), k - 1)
    return fold


def make_rand5(n, seed=0, k=5):
    return np.random.default_rng(seed).integers(0, k, n)
