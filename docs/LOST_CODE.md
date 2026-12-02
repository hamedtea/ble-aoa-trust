# What is NOT in V0, and why

The LaTeX and Python sources of Chapters 2–6 of the tutorial were lost; their pages exist only as a PDF. Chapters 7–10 were
re-created later. Consequently:

| Part | State in this repository |
|---|---|
| `preprocess/` (loader, geometry, CFO, phasors) | **Re-implemented**, bit-identical to the Chapter 10 data file (`pk.npz`: phasors, angles, labels) |
| `ch02`–`ch04` | Geometry, CFO statistics, steering and per-anchor offsets are implemented; the **figure scripts are not** (`geom_fig.py`, `cfo_fig.py`, `phase_cal_fig.py`, `calib_diag.py`) |
| `ch05` | RFF regression implemented. **OLS, MUSIC, PDDA and RBF raise `NotImplementedError`**; the frozen v0 `aoa_lib.py` and the figure scripts of Chapter 5 are not part of this bundle |
| `ch06` | Folds and the nested harness implemented, and the median-error table of the RFF estimator and of the constant baseline (`table_angle.py`, run in the figures stage); `fig_protocols.py` and `make_tables.py` of the tutorial are not included |
| `ch07` | Bayesian variance, methods A and B, delta method, calibration figure implemented |
| `ch08` | **Not included** (`angw.py`, `angw_base.py` lost) |
| `ch09` | Plane position and radius implemented; **position fusion and its figures are not** (`posfuse6.py`, `pos_unified.py`, `pos_cdf.py`) |
| `ch10` | Everything implemented and checked against the cached results of the tutorial (see README, "What is verified") |
| `data/processed/folds.npz` | Shipped. `lopo` is exact (3·gx+gy); `time5` is regenerated at 99.7 %; **`rand5` cannot be regenerated** (its seed was not recorded), so use the shipped file |
| Tables 1–22, Figures 1–32 | Not scripted here (manifest/figures.yaml) |

Chapters 5 and 6 of the PDF report the frozen v0 numbers (for example RFF LOPO median 2D error 16.8° LOS and 23.0° NLOS).
This repository's RFF is the independent re-implementation of Chapter 10, which gives **16.2° and 22.7°** on LOPO
(`results/tables/table_angle.csv`). The two are close but not the same pipeline; do not mix them in one table.

Recovering the frozen v0 sources: if `aoa_lib.py`, `angw*.py`, `posfuse6.py`, `pos_unified.py` or the figure scripts turn up,
drop them into the matching chapter group, implement `run(cfg)` / `figures(cfg)`, set `stub: false` in `aoa/common/registry.py`
and add the figure numbers to `manifest/figures.yaml`.
