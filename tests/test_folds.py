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
