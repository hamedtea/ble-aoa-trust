import numpy as np
from aoa.chapters.ch10_trust import gates, sigma_ec, trust_model


def test_constants():
    assert abs(sigma_ec.C90 - 2.1460) < 1e-3 and abs(sigma_ec.TAU_ZETA - 1.1406) < 1e-3


def test_conformal_q_is_conservative_by_at_most_one_rank():
    """V0 keeps the tutorial's rule: np.quantile(e, ceil((n+1)(1-alpha))/n, method='higher'). Its positions are (n-1)*k, so it returns
    the ceil((n+1)(1-alpha))-th order statistic or the next one (conservative, at most one rank). See docs/IMPROVEMENTS.md (V1-02)."""
    e = np.arange(1, 100) / 100                     # n = 99, ceil(100 * 0.9) = 90 -> 0.90 exactly, V0 returns 0.91
    q = gates.conformal_q(e, 0.10)
    assert 0.90 - 1e-12 <= q <= 0.91 + 1e-12


def test_gate1_bound():
    assert abs(gates.gate1_bound(np.log(1.0)) - sigma_ec.C90 / np.sqrt(2)) < 1e-12


def test_threshold_lowest_p_meeting_target():
    oof = np.linspace(0, 1, 1001)
    y = oof > 0.5                                     # precision is 1 above 0.5
    grid = np.linspace(0.05, 0.995, 190)
    t, fb = trust_model.threshold(oof, y, grid, 0.90, 30)
    assert not fb and 0.4 < t < 0.6
