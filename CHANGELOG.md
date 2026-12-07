# Changelog

## 1.1.1 - unreleased
- Manifest: no figure or table is `partial` any more. Figures 5, 6, 25 and Tables 2, 12 are `implemented`.
- Figure 6: the CDF now has the dotted curves of the filtered u-blox angle `est`, as in the PDF; scatter and box colours follow the PDF.
- Figure 5: one box per (tag position, anchor) pair present in each panel, separate y axes, as in the PDF (it is drawn from `est_raw`, like the PDF).
- Test `tests/test_ublox.py`: u-blox numbers of Table 2 and Table 12 against the PDF.
- Table 12: `table12_protocols.csv` has exactly the rows of the PDF table; OLS moved to `table12_extra_ols.csv`.
- No figure or table depends on the LaTeX sources any more (no `drawn_in_latex` or `not_reproducible` entry left):
  Figures 1 and 45 are drawn with matplotlib (`aoa/viz/diagrams.py`); the symbol and parameter tables 4, 7, 8, 9, 11,
  15, 17, 19 are kept as data in `aoa/common/symbols.py` and written as CSV, Markdown and PNG (`aoa/viz/text_tables.py`);
  Table 3 is derived from the sample assignment the preprocessing uses; Table 13 takes its numbers from Table 12.
  Each is written by the `figures` stage of its chapter. Test `tests/test_text_tables.py`.
- Tables 27 (trust flag per tag position) and 28 (precision / recall inside the σ-EC classes) are written by
  `ch10_trust/tables.py`; every cell equals the PDF (`tests/test_table27_28.py`). No `todo` entry is left in the manifest.
- Figures: matplotlib falls back to DejaVu Sans for symbols the Inter font lacks.
- RFF cells of Table 12: documented as not exactly reproducible (original random features not recorded; 24 variants searched,
  the shipped one is the closest) and guarded by `tests/test_table12_rff.py` (all cells within 1.0 deg; other cells exact).

## 1.1.0 - 2026-12-02 (first stable release)
- Chapters 2-9 re-implemented from the PDF (tables and figures; see manifest/figures.yaml and docs/RECOVERY_FROM_PDF.md).
- Raw file support: the loader reads the zlib-compressed `dfs_ipin2027.joblib` directly (restricted unpickler); `pk.npz` now also holds the filtered u-blox angle `est` and the time stamps `ts`.
- New exact results: Table 2 filtered rows, u-blox rows of Table 12, u-blox curve of Figure 25, Figure 7 (a-d); Figure 24 uses the real time order.
- Fixed: `run_all` ignored the RFF width, seed and subsample settings of the config. Chapters 5-6 use `rff.protocol_bandwidth_multiplier` (1/sqrt 2, best fit to the PDF); Chapters 7-10 keep 1.0.
- tutorial/: LaTeX project that builds the 94-page tutorial.
- Known differences: RFF cells close but not exact; random 5-fold file shipped (seed unknown); time-block folds agree with the time-stamp rule for 99.7 % of packets.

## 0.1.0
- V0: Chapter 10 reproduction and the nested trust pipeline.
