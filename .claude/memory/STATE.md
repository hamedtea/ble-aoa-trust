# State at V1.1.1 (released 2026-12-07)

## Where things are
- Repo layout: `main.py`; `aoa/chapters/ch02_geometry … ch10_trust`; `aoa/common` (folds, cache, config); `configs/default.yaml`;
  `manifest/figures.yaml` (every figure/table: script, output, status `implemented`); `tools/tutorial_numbers.py`;
  `tests/` (+ `tests/reference/*.json`); `tutorial/` (main.tex, chapters/ch01-ch12.tex, figures/); `docs/`.
- Claude workspace (this cloud session): release files `/mnt/attach/outputs/v1.1.1/`, restore kit
  `/mnt/attach/outputs/v1.1.1/session_state/RESTORE.md` (git bundle with tag v1.1.1, private cache, texedit.py),
  raw data `/mnt/attach/outputs/ble-aoa-trust_v0/data/raw/dfs_ipin2027.joblib` (sha256 ec497d12…d281a9).
- Release zip sha256 555494282a18b1b393309a218d33d73d46df3aaa4952910759700b1550afaa36.

## Folds (data/processed/folds.npz, integers only, no IQ)
- `rand5`: shipped, generating seed unknown (cannot be regenerated, IMPROVEMENTS V1-04).
- `time5`: `folds.make_time5`; each (position, anchor) pair sorted by time stamp, 5 equal contiguous blocks, fold k = k-th
  block of every pair. Sizes 1423/1418/1416/1418/1412. 22 border packets differ from V1.1.0 (`folds_v1_time5_perpair.npz`).
- `lopo`: 3*gx+gy; folds 0-3, 5-8 (no centre).

## Reference numbers (check after any change)
- RFF `seed: 0`, 1500 features, ridge 1e-2; RBF 300 centres.
- Table 12 median/p90 deg (random | time-block | LOPO):
  LOS RBF 5.3/13.5 | 6.7/17.4 | 15.2/36.1; RFF 4.6/11.5 | 6.8/17.1 | 16.2/35.1;
  NLOS RBF 7.9/19.4 | 12.0/25.5 | 21.9/40.3; RFF 6.8/15.9 | 12.3/25.5 | 22.7/42.0.
- Chapter 10 time-block: tau_q 6.0 / 10.1 / 8.3 dm (LOS/NLOS/mixed); trusted A 57/57/69 %, precision 0.92/0.90/0.90.
  Table 30 time-block: yield 56/12/50 %, coverage 92/81/92 %, precision 100.0/96.0/99.8 %. Raw sigma coverage LOPO 0.23.
- Constant baseline LOPO median 20.2 deg (LOS and NLOS): always report it next to NLOS results.

## Open items
- Slide deck (results/Confidence_aware_BLE_direction_finding_powerpoints.pdf; pptx in outputs) shows pre-V1.1.1 numbers.
- docs/IMPROVEMENTS.md: V1-02 conformal quantile rank (gates.py still `method="higher"`), V1-03 exact 90 % ellipse radius,
  V1-04 rand5 seed, V1-06 repeat over RFF seeds to report the spread.
