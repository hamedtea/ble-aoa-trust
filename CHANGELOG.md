# Changelog

## Unreleased

- Claude setup for V1.1.1: project memory (`CLAUDE.md`, `.claude/memory/` STATE, DECISIONS, USER) and subagents
  (`.claude/agents/`, ON: verifier, leakage-auditor, reviewer, text-sync, release-gate, memory-keeper; `.claude/agents-off/`:
  figure-stylist, experiment-worker, deck-sync), rules in `.claude/AGENT_RULES.md`, switch with `.claude/agents.sh`.
- `CLAUDE.md` imports the memory files (`@.claude/memory/...`); `.claude/README.md` explains the setup to colleagues;
  `.claude/settings.local.json` is ignored.

## 1.1.1 - 2026-12-07

Code, tutorial and results agree: every table, figure and quoted number of the 94-page tutorial is produced by this code
(`tests/test_tutorial_matches_code.py`), and the tutorial PDF is rebuilt from the LaTeX sources (`results/tutorial_from_tex.pdf`).

### Time-block folds per (position, anchor) pair
- **Time-block folds: the same time block of every anchor.** `time5` is now generated exactly by `folds.make_time5`: the
  packets of every (position, anchor) pair are sorted by time stamp and cut into 5 contiguous blocks of equal size, and fold k
  holds out the k-th block of EVERY pair at once, so every anchor and every position contributes test packets to every fold. The
  shipped V1.1.0 file followed this rule for 99.7 % of the packets; 22 packets at block borders (cut in packet order, not by time
  stamp) are reassigned. The old file is kept in `data/processed/folds_v1_time5_perpair.npz`. Random and LOPO folds are unchanged.
  `tests/test_folds.py::test_time5_same_block_of_every_pair` checks the rule.
- Updated everything that uses the time-block folds (the numbers move by at most a few tenths): Table 12 (time-block column) and
  the Chapter 6 text, Figures 24, 25; Chapter 10 Tables 25, 26, 28, 30, Figures 33-36, 39, 41-44 and their text; Chapter 11;
  `tests/reference/*_time5.json`, `pred_summary.json`. The Chapter 6 conclusion stands: the time-block error is close to the
  random split, so most of the random-split advantage comes from the position being in training.

### Every data figure drawn by the code
- **Every data figure of the tutorial is now drawn by the code.** Figures 2-8 and 10-21 were redrawn in the layout of the tutorial
  (`ch02_geometry/figs.py`, `ch03_phasors/fig_phasors.py`, `ch05_estimators/figs_packet.py`) and replace the images that had been
  extracted from the old PDF in `tutorial/figures/`. Figures 3 and 4 are now matplotlib drawings (were TikZ PDFs; Figure 3 now
  shows the anchors in the room frame of Figure 2, x north up, y west to the left). Only Figure 1 (TikZ) is not drawn by Python
  for the tutorial (`aoa/viz/diagrams.py` draws a matplotlib copy). Figure 8(c) shows the phasors without CFO compensation from
  the raw I/Q; Figures 7 and 8 read the raw file once.
- `tests/test_tutorial_matches_code.py::test_tutorial_figures_are_code_output`: the tutorial figure files equal `results/figures`.

### One RFF with a fixed seed; the tutorial prints the code's numbers
- **One RFF with a fixed seed for the whole tutorial.** `configs/default.yaml` `rff.seed: 0` (NumPy `default_rng`: first the
  frequencies, then the phases), width = median pairwise feature distance x 1.0 over 1 500 training packets (`bandwidth_seed: 1`),
  D = 1500, lambda = 1e-2. `rff.protocol_bandwidth_multiplier` is removed: Chapters 5-6 use the same RFF as Chapters 7-10
  (`RFF.from_cfg`, used by every caller). Chapter 10 is unchanged (its reference tests still pass bit for bit).
- **The tutorial now prints this code's numbers.** Updated in `tutorial/chapters/`: Tables 5, 12, 13, 14 (RFF columns), 16, 18,
  20, 21, 22 and every RFF-dependent number in the text of Chapters 1, 4-9 and 11; Figures 9, 22, 23, 24, 25, 27, 28, 29, 31 and
  32 are the files of `results/figures/`. Table 20 now has the same columns as Table 22 (its K = 10 rows).
  `results/tutorial_from_tex.pdf` is rebuilt (94 pages).
- `tools/tutorial_numbers.py` writes every RFF-dependent number quoted in the text (`results/tables/tutorial_numbers.json`);
  `tests/test_tutorial_matches_code.py` compares the LaTeX tables and quoted numbers with the code output.
- Figures 9, 22, 23 and 27 restyled like the tutorial (value labels, legends); Figure 22 uses the tutorial's RFF itself.
- Table 16 CSV keeps 4 decimals (the tutorial rounds them to 2).

### Manifest, Tables 27-28, text tables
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

### Packaging
- Version 1.1.1 in `pyproject.toml`, `aoa/__init__.py`, `CITATION.cff` (also fixed: `cff-version` is the schema version 1.2.0).
- `requirements.txt` (minimum versions) and `requirements-lock.txt` (the versions the release was built and tested with).
- `data/processed/folds_v1_time5_perpair.npz` (the V1.1.0 time-block folds) is tracked for comparison.

## 1.1.0 - 2026-12-02 (first stable release)
- Chapters 2-9 re-implemented from the PDF (tables and figures; see manifest/figures.yaml and docs/RECOVERY_FROM_PDF.md).
- Raw file support: the loader reads the zlib-compressed `dfs_ipin2027.joblib` directly (restricted unpickler); `pk.npz` now also holds the filtered u-blox angle `est` and the time stamps `ts`.
- New exact results: Table 2 filtered rows, u-blox rows of Table 12, u-blox curve of Figure 25, Figure 7 (a-d); Figure 24 uses the real time order.
- Fixed: `run_all` ignored the RFF width, seed and subsample settings of the config. Chapters 5-6 use `rff.protocol_bandwidth_multiplier` (1/sqrt 2, best fit to the PDF); Chapters 7-10 keep 1.0.
- tutorial/: LaTeX project that builds the 94-page tutorial.
- Known differences: RFF cells close but not exact; random 5-fold file shipped (seed unknown); time-block folds agree with the time-stamp rule for 99.7 % of packets.

## 0.1.0
- V0: Chapter 10 reproduction and the nested trust pipeline.
