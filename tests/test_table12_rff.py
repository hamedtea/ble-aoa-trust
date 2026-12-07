"""Table 12 against the PDF (needs results/cache/est_*.npz from `python main.py run --chapters ch06_protocols`).

MUSIC, PDDA, u-blox and the LOPO RBF cells must be exact. The RFF cells cannot be: the random features of the original run
were not recorded, and another draw of the same model moves a cell by up to ~1.5 deg (docs/RECOVERY_FROM_PDF.md). They
must stay within RFF_TOL of the PDF."""
import csv
import pytest
from aoa import config
from aoa.common import cache
from aoa.chapters.ch06_protocols import tables

cfg = config.load()
RFF_TOL = 1.0
PDF = {  # (subset, method): rand5 med, p90, time5 med, p90, lopo med, p90   -- Table 12 of the PDF
    ("LOS", "RFF"): (4.6, 11.5, 7.2, 18.3, 16.8, 36.6), ("NLOS", "RFF"): (6.6, 15.9, 12.1, 27.1, 23.0, 43.4),
    ("LOS", "MUSIC"): (10.5, 22.0) * 3, ("NLOS", "MUSIC"): (31.6, 83.9) * 3,
    ("LOS", "PDDA"): (10.6, 28.2) * 3, ("NLOS", "PDDA"): (31.8, 90.3) * 3,
    ("LOS", "UBLOX_EST"): (5.4, 12.0) * 3, ("NLOS", "UBLOX_EST"): (21.0, 53.7) * 3,
}
LOPO_RBF = {"LOS": (15.2, 36.1), "NLOS": (21.9, 40.3)}


def _rows():
    if not all(cache.exists(cfg, f"est_{p}.npz") for p in ("rand5", "time5", "lopo")) or not cfg.path("interim", "pk.npz").exists():
        pytest.skip("run chapter 6 first")
    import numpy as np
    d = np.load(cfg.path("interim", "pk.npz"))
    return {(r[0], r[1]): tuple(r[2:]) for r in tables.table12(d, tables.load_est(cfg, cache))}


def test_table12_rows_are_those_of_the_pdf():
    assert [m for (s, m) in _rows() if s == "LOS"] == ["RBF", "RFF", "MUSIC", "PDDA", "UBLOX_EST"]


def test_table12_exact_cells():
    R = _rows()
    for k, v in PDF.items():
        if k[1] != "RFF":
            assert R[k] == v, k
    for s, v in LOPO_RBF.items():
        assert R[(s, "RBF")][4:] == v, s


def test_table12_rff_within_tolerance():
    R = _rows()
    for k in (("LOS", "RFF"), ("NLOS", "RFF")):
        assert max(abs(a - b) for a, b in zip(R[k], PDF[k])) <= RFF_TOL, (k, R[k], PDF[k])
