"""Regression against the numbers of the tutorial (needs results/cache from `python main.py run`)."""
import json
from pathlib import Path
import numpy as np
import pytest
from aoa import config
from aoa.common import cache

REF = Path(__file__).parent / "reference"
cfg = config.load()


def _have(name):
    return cache.exists(cfg, name)


@pytest.mark.parametrize("proto", ["rand5", "time5", "lopo"])
def test_gated_matches_tutorial(proto):
    if not _have(f"gated_{proto}.json"):
        pytest.skip("run chapter 10 first")
    assert cache.load_json(cfg, f"gated_{proto}.json") == json.loads((REF / f"gated_{proto}.json").read_text())


@pytest.mark.parametrize("proto", ["rand5", "time5", "lopo"])
def test_sigma_ec_matches_tutorial(proto):
    if not _have(f"sigma_ec_{proto}.json"):
        pytest.skip("run chapter 10 first")
    assert cache.load_json(cfg, f"sigma_ec_{proto}.json") == json.loads((REF / f"sigma_ec_{proto}.json").read_text())


def test_prediction_summary():
    ref = json.loads((REF / "pred_summary.json").read_text())
    d = np.load(cfg.path("interim", "pk.npz")) if cfg.path("interim", "pk.npz").exists() else None
    for proto, r in ref.items():
        if d is None or not _have(f"pred_{proto}.npz"):
            pytest.skip("run chapter 7 first")
        p = cache.load_npz(cfg, f"pred_{proto}.npz")
        e = np.hypot(np.degrees(p["az"] - d["az"]), np.degrees(p["el"] - d["el"]))
        assert np.isclose(np.median(e[d["los"]]), r["median_2d_deg_los"], atol=1e-9)
        assert np.isclose(np.median(e[~d["los"]]), r["median_2d_deg_nlos"], atol=1e-9)
        assert np.isclose(p["vA"].sum(), r["sum_vA"], rtol=1e-9)
