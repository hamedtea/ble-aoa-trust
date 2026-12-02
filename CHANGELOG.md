# Changelog

## 1.1.0 - 2026-12-02 (first stable release)
- Chapters 2-9 re-implemented from the PDF (tables and figures; see manifest/figures.yaml and docs/RECOVERY_FROM_PDF.md).
- Raw file support: the loader reads the zlib-compressed `dfs_ipin2027.joblib` directly (restricted unpickler); `pk.npz` now also holds the filtered u-blox angle `est` and the time stamps `ts`.
- New exact results: Table 2 filtered rows, u-blox rows of Table 12, u-blox curve of Figure 25, Figure 7 (a-d); Figure 24 uses the real time order.
- Fixed: `run_all` ignored the RFF width, seed and subsample settings of the config. Chapters 5-6 use `rff.protocol_bandwidth_multiplier` (1/sqrt 2, best fit to the PDF); Chapters 7-10 keep 1.0.
- tutorial/: LaTeX project that builds the 94-page tutorial.
- Known differences: RFF cells close but not exact; random 5-fold file shipped (seed unknown); time-block folds agree with the time-stamp rule for 99.7 % of packets.

## 0.1.0
- V0: Chapter 10 reproduction and the nested trust pipeline.
