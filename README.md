# ble-aoa-trust (V1.1.1)

Code behind the tutorial *BLE angle-of-arrival with nested trust* (data set `dfs_ipin2027`, anchor board ANT-B10, 7,087 packets at 8 tag
positions in a 1.763 m square, four anchors at 2.6 m). It turns raw IQ samples into angle estimates with a Bayesian variance, a plane-constrained
floor position with a radius, a **trust flag**, **σ-EC** (an over-confidence check of σ) and the **gated** scenario (a position is reported valid only when
all three gates pass), all evaluated with nested random 5-fold, time-block 5-fold and leave-one-position-out (LOPO) protocols.

**Status: V1.1.1 (2026-12-07).** The code and the tutorial agree: one RFF with a fixed random seed (`rff.seed: 0` in `configs/default.yaml`) is used in
Chapters 5-10, the time-block folds hold out the same time block of every (position, anchor) pair, and the LaTeX tutorial in `tutorial/` prints exactly
the tables, figures and numbers that this code computes; every data figure of the tutorial (2-45) is a file written by the code
(`tests/test_tutorial_matches_code.py`). The built tutorial is `results/tutorial_from_tex.pdf` (94 pages). The sources of Chapters 2-9 were lost and **re-implemented from the PDF**; Chapter 10 and the
physics estimators reproduce the original numbers exactly, the RFF-dependent results of Chapters 4-9 were updated in the tutorial to the
seed-0 RFF. See [docs/RECOVERY_FROM_PDF.md](docs/RECOVERY_FROM_PDF.md) and [CHANGELOG.md](CHANGELOG.md).

## Quick start

```bash
pip install -e .[dev]                         # or: pip install -r requirements.txt / requirements-lock.txt; or: conda env create -f environment.yml
cp /path/to/dfs_ipin2027.joblib data/raw/    # raw data are not tracked (see DATA_ACCESS.md); a plain .pkl also works if paths.raw points to it
python main.py list                           # chapter groups and their requires
python main.py all                            # preprocess -> run every chapter -> figures and tables  (about 6 min)
python main.py run --chapters ch10_trust      # one chapter; prerequisites (ch06, ch07, ch09) run first if needed
python main.py figures --chapters ch10_trust
python tools/tutorial_numbers.py               # every RFF-dependent number quoted in the tutorial text (json)
python -m pytest -q                           # unit tests, regression, and tutorial == code
cd tutorial && make                           # rebuild the 94-page tutorial PDF (pdflatex)
```

Outputs: `results/cache` (npz, json), `results/tables` (csv), `results/figures` (png, pdf). `--results DIR` writes elsewhere; `--protocols lopo` restricts the protocols.
The raw file is loaded with a restricted unpickler; run Python with `-I` if you do not trust it.

## Layout

```
main.py                       entry point (list, preprocess, run, figures, all)
requirements.txt              minimum versions; requirements-lock.txt: the tested versions
configs/                      default.yaml (geometry, protocols, RFF, trust, gates), gated_15dm_90.yaml
data/processed/folds.npz      the folds of every number in the tutorial (shipped)
aoa/
  preprocess/                 loader (restricted unpickler), geometry, cfo, phasors, build -> data/interim/pk.npz
  common/                     folds, metrics, cache, registry (the requires table)
  viz/                        style, cdf, coverage, maps, bars, flow, diagrams (Figures 1, 45), text_tables: drawing helpers, no computation
  chapters/                   one group per chapter, each with run(cfg) and figures(cfg)
    ch02_geometry  ch03_phasors  ch04_model  ch05_estimators  ch06_protocols
    ch07_uncertainty  ch08_weighting  ch09_position  ch10_trust
manifest/figures.yaml         figure or table number -> module, function, file
tests/                        one file per concern; test_imports.py forbids backward imports
tools/tutorial_numbers.py     RFF-dependent numbers quoted in the tutorial text
tutorial/                     LaTeX sources of the tutorial (make -> 94-page PDF); results/tutorial_from_tex.pdf is its build
archive/                      the original flat scripts, never imported
docs/                         RECOVERY_FROM_PDF.md, IMPROVEMENTS.md, PROJECT_STATE.md
```

### How the chapters connect

A chapter imports only from lower chapters, and only what its `requires` list allows (`aoa/common/registry.py`, checked by `tests/test_imports.py`).

| group | requires | reused by |
|---|---|---|
| ch02_geometry | preprocess | all later chapters (true angles) |
| ch03_phasors | ch02 | ch04, ch05, ch07 |
| ch04_model | ch03 | ch05, ch07 (steering, per-anchor offsets inside a fold) |
| ch05_estimators | ch03, ch04 | ch06-ch09 (OLS, MUSIC, PDDA, RBF, RFF; Tables 5-6; Figures 9-23) |
| ch06_protocols | ch05 | ch07, ch10 (nested harness `run_nested`); Tables 12-14, Figures 24-26 from the ch05 predictions (`est_*.npz`) |
| ch07_uncertainty | ch05, ch06 | ch09, ch10 (variance, methods A and B, delta method); Figure 36 |
| ch08_weighting | ch05, ch07 | ch09 (own-sigma weights); Table 18, Figures 28-29 |
| ch09_position | ch07, ch08 | ch10 (floor position, radius r); fusion, Tables 21-22, Figures 30-32 |
| ch10_trust | ch06, ch07, ch09 | – |

Chapter 10 in four steps: `run_trust.py` (trust model, threshold t\*) → `run_sigma_ec.py` (κ and ζ) → `run_gated.py` (three gates, conformal bound) → `fig_*.py`, `tables.py`.
Everything fitted on inner predictions (scales, trust model, κ, thresholds, q̂) never sees the outer fold.

## What is verified

All checks were run on the original data against the cached results of the tutorial (Chapter 10 data file and outputs):

| Stage | Result |
|---|---|
| Preprocess (phasors, CFO, true angles, labels) | bit-identical to the tutorial's `pk.npz` |
| ch07 predictions (az, el, Jacobians, v, v_e, v_A, v_B, η) for rand5 and LOPO | identical (max difference 0.0) |
| Time-block folds | generated exactly by `folds.make_time5` (k-th time block of every (position, anchor) pair); 22 border packets differ from the V1.1.0 file, so the time-block results were recomputed and are pinned in `tests/reference/*_time5.json` |
| ch10 trust flags (P, t\*, floor estimates), random and LOPO | identical to the original Chapter 10 run |
| ch10 σ-EC counts (Figure 39) and ζ per packet, random and LOPO | identical |
| ch10 gated scenario (arrays and JSON of Table 30), random and LOPO | identical |
| Tables 25-28 and 30 | as printed in the tutorial (time-block rows: V1.1.1 folds) |
| Constant-direction baseline (LOPO) | 20.2° on LOS and NLOS, as in the tutorial |
| End to end (`main.py all --force` from the raw file, fresh cache) | gated and σ-EC JSON equal `tests/reference` for all three protocols; all tests pass |
| Tutorial against code | Tables 5, 12-14, 16, 18, 20-22, 25-28, 30 and the quoted RFF numbers equal the code output; every data figure file of the tutorial equals `results/figures` (`tests/test_tutorial_matches_code.py`) |
| Figures 2-45 | the tutorial uses the files written by the code (Figure 1: TikZ in the tutorial, a matplotlib copy in `results/figures`) |

Not verified or not reproducible: `rand5` folds are shipped, not regenerated; the unit and regression tests cover what is listed above.

## Notes

* RFF: one model for the whole tutorial, random features from seed 0 (LOPO median 2D error 16.2° LOS, 22.7° NLOS). Change the seed in `configs/default.yaml` only together with the tutorial: `tests/test_tutorial_matches_code.py` will list what no longer matches.
* Fonts: figures use Inter when installed and fall back to DejaVu Sans, which changes text widths slightly.
* Licence: dual, `MIT OR Apache-2.0` (see `LICENSE-MIT`, `LICENSE-APACHE`); applies to the code and the tutorial sources. The raw data set is not covered and is shared on request, see `DATA_ACCESS.md`.
