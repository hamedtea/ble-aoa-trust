# Improvements planned after V0 (none of them changes a V0 number)

| ID | Item |
|---|---|
| V1-01 | Recover or rewrite ch05 OLS/MUSIC/PDDA/RBF, ch08 weighting and ch09 fusion; then regenerate Figures 1–32. |
| V1-02 | `gates.conformal_q` applies `np.quantile(e, ceil((n+1)(1-α))/n, method="higher")`. numpy positions are (n−1)·k, so the result is the ⌈(n+1)(1−α)⌉-th order statistic or the next one: conservative by at most one rank. Replace by `np.sort(e)[ceil((n+1)(1-α))-1]` and re-run Table 30 (expected change: below the resolution of the table). |
| V1-03 | Gate 1 uses `b = 2.146 r_A/√2`, an approximation of the 90 % ellipse. Add the exact eigenvalue radius as an alternative (listed in 11.8 and 12.3). |
| V1-04 | Store the seed and the generating rule of the random 5-fold so that `rand5` can be regenerated. |
| V1-05 | Scripts for Tables 29 and 30. |
| V1-06 | Seed handling: the RFF features (`seed`) and the bandwidth subsample (`bandwidth_seed`) are fixed in the config; add a repeat over seeds to report the spread. |
| V1-07 | Replace the `exec`-based reuse of the old scripts by nothing: done in V0 (`context.py`); keep `archive/` read-only. |
