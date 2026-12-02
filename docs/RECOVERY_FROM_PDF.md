# Code and figures recovered from the tutorial PDF

The original Python and LaTeX sources of Chapters 2-9 of the tutorial were lost; only the final PDF remained. They were **re-implemented
from the equations, parameters and numbers printed in the PDF** and then checked against the numbers in the PDF. Nothing here is the original
code, and the figures written by the scripts (`results/figures/`) are new drawings of the same content, not pixel copies of the PDF figures
(those are the images in `tutorial/figures/`).

## What was rebuilt and how close it is

| Chapter | Code | Check against the PDF |
|---|---|---|
| 2 | `ch02_geometry/figs.py`: Table 1, Table 2 (est_raw rows), Figures 2-6 | Table 1 and the est_raw rows of Table 2 are equal |
| 3 | `ch03_phasors/fig_phasors.py`: Figure 8 | drawing only |
| 4-5 | `ch05_estimators/`: grid, OLS, MUSIC, PDDA, RBF, protocols; Tables 5-6; Figures 9-23 | LOPO medians and 90th percentiles of OLS, MUSIC, PDDA and RBF in Tables 5, 6, 10, 12 are **equal** (e.g. MUSIC LOS 10.5 / 22.0, NLOS 31.6 / 83.9; RBF 15.2 / 36.1 and 21.9 / 40.3). Packet 5354: Bartlett peak (-33.0, 3.0) deg with power 75, OLS (-29.9, 6.0), MUSIC minimum 0.27, PDDA C = 2.73. Packet 60: RBF 5.3 deg, width s_c = 2.69 |
| 6 | `ch06_protocols/tables.py`, `fig_protocols.py`: Tables 12 and 14, Figures 24-26 | Table 14 (RBF) equal; random and time-block columns within 0.4 deg (folds, below) |
| 7 | `ch07_uncertainty/tables_fig27.py`: Table 16, Figure 27 | close, not equal: C(0.9) of A 0.91 (PDF 0.93), raw 0.24 (0.21), AUROC 0.74 (0.76); see RFF below |
| 8 | `ch08_weighting/`: weights, features, angle fusion, Table 18, Figures 28-29 | LOS and NLOS cells within 1-2 deg; own-sigma weights on mixed data are better here (7.8 / 18 deg) than in the PDF (8.6 / 22 deg), because the settings of the original ridge model are not documented |
| 9 | `ch09_position/`: floor fix, covariance, fusion, Tables 21-22, Figures 30-32 | LOS and NLOS cells within a few centimetres (e.g. MUSIC + RFF-B NLOS 0.64 / 1.31 m, PDF 0.63 / 1.32 m); mixed 95th percentile of own sigma lower than in the PDF |

Run `python main.py run --chapters ch05_estimators ch08_weighting ch09_position` and `python main.py figures` (needs `data/interim/pk.npz`).

## What cannot be reproduced

| Item | Why |
|---|---|
| Figure 7 (a)-(b), Table 3 | need the raw I/Q samples; only the histogram of the estimated CFO is drawn (`fig07c_cfo_hist.png`) |
| Rows "filtered est" of Table 2, the u-blox rows of Table 12, the u-blox curve of Figure 25 | the filtered u-blox angle `est` is not in `pk.npz` (only `est_raw`) |
| Figure 1, Figure 45, symbol tables | drawn in LaTeX (`tutorial/`) |
| `data/processed/folds.npz`, `rand5` | the seed was not recorded; use the shipped file. `time5` is regenerated at 99.7 %, `lopo` exactly |
| the original frozen v0 `aoa_lib.py` | not recovered; replaced by the re-implementation above |

## Known differences

* **RFF.** The PDF reports the frozen v0 RFF (LOPO median 16.8 / 23.0 deg). This repository's RFF is the independent re-implementation of Chapter 10
  (16.2 / 22.7 deg, `results/tables/table12_protocols.csv`). RBF, OLS, MUSIC and PDDA are not affected. Do not mix the two RFF versions in one table.
* **Time order.** The data file has no time stamps, so Figure 24 draws the time-block panel ordered by fold.
* **Mixed scenario of Chapter 8** uses the (position, anchor) pairs that have both LOS and NLOS packets; this rule reproduces the tails of Table 18.

If the original sources turn up, drop them into the chapter groups and compare with `manifest/figures.yaml` (`check:` fields list the numbers each item reproduces).
