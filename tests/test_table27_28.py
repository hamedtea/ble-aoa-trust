"""Tables 27 and 28 of Chapter 10 against the PDF (needs results/cache/opt_*.npz and zec_*.npz from chapter 10)."""
import pytest
from aoa import config
from aoa.common import cache
from aoa.chapters.ch10_trust import tables

cfg = config.load()

T27 = [  # x, y, channel: n, median, 95th, good, trusted, precision, recall  (PDF p. 75)
    (0.0, 0.0, "LOS", 315, "3.5", "8.0", "100", "87", "100", "87"), (0.0, 0.0, "NLOS", 350, "5.1", "12.0", "98", "43", "100", "44"),
    (0.0, 0.839, "LOS", 320, "7.3", "9.9", "100", "94", "100", "94"), (0.0, 0.839, "NLOS", 329, "10.3", "19.3", "91", "26", "100", "29"),
    (0.0, 1.763, "LOS", 326, "16.6", "22.9", "21", "1", "100", "3"), (0.0, 1.763, "NLOS", 335, "17.3", "24.9", "11", "0", "-", "0"),
    (0.839, 0.0, "LOS", 305, "9.0", "13.1", "98", "81", "100", "82"), (0.839, 0.0, "NLOS", 366, "10.1", "18.5", "85", "56", "94", "62"),
    (0.839, 1.763, "LOS", 286, "6.0", "13.0", "99", "84", "99", "84"),
    (1.763, 0.0, "LOS", 366, "5.0", "7.5", "100", "99", "100", "99"), (1.763, 0.0, "NLOS", 356, "6.0", "13.0", "96", "59", "98", "60"),
    (1.763, 0.839, "LOS", 370, "6.7", "11.4", "99", "95", "100", "96"), (1.763, 0.839, "NLOS", 283, "9.7", "15.8", "93", "37", "100", "40"),
    (1.763, 1.763, "LOS", 673, "8.5", "22.2", "60", "25", "100", "42"), (1.763, 1.763, "NLOS", 659, "13.5", "26.5", "48", "1", "100", "1"),
]
T28 = {  # (subset, protocol): under n/prec/rec, calibrated n/prec/rec, over n/prec/rec  (tutorial Table 28; time5 = k-th time block of every (position, anchor) pair, V1.1.1)
    ("los", "rand5"): (1675, "91", "99", 1162, "85", "47", 124, "79", "21"), ("los", "time5"): (746, "94", "96", 2215, "90", "52", 0, "-", "-"),
    ("los", "lopo"): (949, "100", "100", 1683, "98", "80", 329, "98", "70"), ("nlos", "rand5"): (382, "96", "100", 818, "90", "99", 1478, "83", "68"),
    ("nlos", "time5"): (22, "100", "94", 606, "83", "57", 2050, "91", "63"), ("nlos", "lopo"): (124, "100", "92", 1871, "100", "33", 683, "100", "33"),
    ("mixed", "rand5"): (2049, "94", "100", 2135, "84", "88", 1455, "87", "56"), ("mixed", "time5"): (387, "100", "97", 3193, "92", "85", 2059, "81", "56"),
    ("mixed", "lopo"): (1137, "100", "95", 3744, "99", "53", 758, "100", "41"),
}


def _need(*names):
    if not all(cache.exists(cfg, n) for n in names) or not cfg.path("interim", "pk.npz").exists():
        pytest.skip("run chapter 10 first")


def test_table27_matches_pdf():
    _need("opt_mixed_lopo.npz")
    got = {(r[0], r[1], r[3]): (r[4],) + tuple(r[5:]) for r in tables.table27(cfg)}
    assert len(got) == len(T27)
    for x, y, ch, *ref in T27:
        assert got[(x, y, ch)] == tuple(ref), (x, y, ch)


def test_table28_matches_pdf():
    _need(*[f"{k}_{s}_{p}.npz" for k in ("opt", "zec") for s, p in T28])
    got = {(r[0], r[1]): tuple(r[2:]) for r in tables.table28(cfg)}
    assert got == T28
