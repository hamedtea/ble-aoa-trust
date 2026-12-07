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
| Figure 7 (a)-(d) | now drawn from the raw I/Q (`fig07_cfo.png`); numbers match the PDF (11°/35°, 63°→18°, ω = −0.121). Table 3 is a static sample-pattern table (LaTeX) |
| Rows "filtered est" of Table 2, u-blox rows of Table 12, u-blox curve of Figure 25, dotted curves of Figure 6 | now computed from `est` (rebuilt from the raw joblib file); Table 2 and the u-blox cells of Table 12 equal the PDF exactly; no item is `partial` any more |
| Figure 1, Figure 45, Tables 3, 4, 7, 8, 9, 11, 13, 15, 17, 19 | now written by the repository: drawings by `aoa/viz/diagrams.py`, symbol and parameter tables from `aoa/common/symbols.py` by `aoa/viz/text_tables.py` (CSV, Markdown, PNG), Table 3 from the sample assignment of the preprocessing, Table 13 with numbers computed from Table 12 |
| `data/processed/folds.npz`, `rand5` | the seed was not recorded; use the shipped file. `time5` is regenerated at 99.7 %, `lopo` exactly |
| the original frozen v0 `aoa_lib.py` | not recovered; replaced by the re-implementation above |

## Known differences

* **RFF (Tables 12, 14, Figure 25).** Not exact, and cannot be made exact: the random features of the original run were not
  recorded, and a different draw of the same model moves a cell by up to ~1.5 deg (search of 2026-12-07 below). With the shipped
  setting (seed 0, width multiplier 1/sqrt 2) every Table 12 RFF cell is within 1.0 deg of the PDF (largest miss 0.9 deg,
  time-block NLOS median); `tests/test_table12_rff.py` keeps it there. The random and time-block cells also inherit the
  approximate folds (RBF, which has no random features, misses there by up to 0.4 deg). All other Table 12 cells are exact.
* **OLS in Table 12.** The PDF table has no OLS row; `table12_protocols.csv` now has exactly the PDF rows and OLS is written
  to `table12_extra_ols.csv`.
* **Mixed scenario of Chapter 8** uses the (position, anchor) pairs that have both LOS and NLOS packets; this rule reproduces the tails of Table 18.

If the original sources turn up, drop them into the chapter groups and compare with `manifest/figures.yaml` (`check:` fields list the numbers each item reproduces).

## RFF kernel width: search result (2026-12-02)

The original RFF code (`model11.py`) is identical to `aoa/chapters/ch05_estimators/rff.py` except that the
width multiplier `S_MULT` was a command-line argument (default 1.0); the value used for the frozen v0 numbers
is not recorded. A search over multiplier 0.5-2.0 and seeds 0-4 found no setting that reproduces the PDF:
multiplier 0.75-0.82 (seed 0) gets Table 12 RFF cal. LOS/NLOS median 16.7-16.9 / 22.9-23.0 (PDF 16.8 / 23.0),
but the raw columns (PDF 17.1 / 23.8, ours 16.1-16.4 / 23.2-23.4) and the coverage (PDF .25/.18/.21, ours
.22-.23/.17-.18/.20-.21) stay off, so it is a one-number fit and NOT adopted. Default stays 1.0.
Fixed: `protocols.run_all` ignored `rff.bandwidth_multiplier/bandwidth_subsample/bandwidth_seed` from the config.

## Update 2026-12-02 (raw file received)
- `data/raw/dfs_ipin2027.pkl` = the supplied joblib file, zlib-decompressed and re-pickled; `pk.npz` rebuilt: all old arrays identical, new `est` (filtered u-blox) and `ts`.
- Chapters 5-6 use `rff.protocol_bandwidth_multiplier = 1/sqrt(2)` (best of 9 settings against 16 PDF cells; mean miss 0.4 deg, not exact). Chapters 7-10 keep 1.0.
- time5 folds regenerated from time stamps agree with the shipped file for 99.7 % of packets (fold sizes identical); rand5 seed not found.

## RFF search 2026-12-07 (Table 12, LOPO cells, the folds of which are exact)

24 variants: random generator (NumPy PCG64 as in `rff.py`, or the legacy RandomState order of scikit-learn's RBFSampler),
seed 0 / 1 / 42, width multiplier 1/sqrt 2 or 1.0, with or without intercept. PDF LOPO cells: LOS 16.8 / 36.6, NLOS 23.0 / 43.4.

| setting | LOS med / p90 | NLOS med / p90 | sum of misses |
|---|---|---|---|
| PCG64, seed 0, 1/sqrt 2 (shipped) | 17.0 / 36.4 | 23.1 / 43.8 | 0.9 |
| PCG64, seed 1, 1/sqrt 2 | 17.1 / 37.8 | 24.3 / 42.3 | 3.9 |
| PCG64, seed 42, 1/sqrt 2 | 17.2 / 37.8 | 23.1 / 42.8 | 2.3 |
| RandomState, seed 0, 1/sqrt 2 | 16.4 / 37.4 | 23.1 / 42.1 | 2.6 |
| PCG64, seed 0, 1.0 | 16.2 / 35.1 | 22.7 / 42.0 | 3.8 |

No variant is exact; the shipped one is the closest. The seed alone changes a cell by up to 1.5 deg, so the remaining
0.1-0.4 deg LOPO misses are within the model's own sampling noise. An exact match would need the original feature draw.
