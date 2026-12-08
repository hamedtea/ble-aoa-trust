"""u-blox numbers of Table 2 and Table 12 against the PDF (needs data/interim/pk.npz with `est`)."""
import numpy as np
import pytest
from aoa import config

cfg = config.load()
PK = cfg.path("interim", "pk.npz")


def _err(d, key):
    return np.hypot(d[key][:, 0] - np.degrees(d["az"]), d[key][:, 1] - np.degrees(d["el"]))


@pytest.mark.parametrize("key, sub, med, p90", [
    ("est_raw", "LOS", 7.1, 18.2), ("est_raw", "NLOS", 26.8, 78.1),
    ("est", "LOS", 5.4, 12.0), ("est", "NLOS", 21.0, 53.7),
])
def test_ublox_2d_error_matches_pdf(key, sub, med, p90):
    if not PK.exists():
        pytest.skip("run `python main.py preprocess` first")
    d = np.load(PK)
    if key not in d.files:
        pytest.skip(f"{key} not in pk.npz: rebuild it from the raw joblib file")
    m = d["los"] if sub == "LOS" else ~d["los"]
    e = _err(d, key)[m]
    assert round(float(np.median(e)), 1) == med
    assert round(float(np.quantile(e, .9)), 1) == p90
