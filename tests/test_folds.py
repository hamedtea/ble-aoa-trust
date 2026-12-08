import numpy as np
from aoa import config
from aoa.common import folds


def test_shipped_folds():
    F = folds.load_folds(config.load())
    assert set(F) == {"rand5", "time5", "lopo"}
    assert all(len(v) == 7087 for v in F.values())
    assert sorted(set(F["lopo"])) == [0, 1, 2, 3, 5, 6, 7, 8]      # 8 tag positions, no (1,1)
    assert sorted(set(F["rand5"])) == sorted(set(F["time5"])) == [0, 1, 2, 3, 4]


def test_lopo_rule():
    gx, gy = np.array([0, 1, 2]), np.array([2, 0, 1])
    assert list(folds.make_lopo(gx, gy)) == [2, 3, 7]


def test_time5_same_block_of_every_pair():
    cfg = config.load()
    if not cfg.path("interim", "pk.npz").exists():
        return
    d = np.load(cfg.path("interim", "pk.npz")); F = folds.load_folds(cfg)["time5"]
    assert (folds.make_time5(d["gx"] * 3 + d["gy"], d["anc"], d["ts"]) == F).all()
    pair = d["gx"] * 30 + d["gy"] * 10 + d["anc"]
    for g in np.unique(pair):
        m = pair == g
        assert set(F[m]) == {0, 1, 2, 3, 4}                               # every pair (so every anchor) in every fold
        t, f = d["ts"][m], F[m]
        for q in range(4):                                               # contiguous blocks in time inside the pair
            assert t[f == q].max() <= t[f == q + 1].min()
