# archive/

The original Chapter 11 scripts (`prep11.py`, `model_cv.py`, `flags_opt.py`, `gated.py`, `plots_*.py`, `fig_*.py`, ...) and their
superseded versions. They ran from one flat folder with `exec` to share code and read `/tmp/dfs.pkl`.
They are kept for history only: **never imported, not maintained**. Their functions now live in `aoa/` (see `docs/LOST_CODE.md`
and the mapping in the README); the numbers of both versions agree exactly.

Note: several scripts here read and write `inner*.pkl` with `pickle`. Only load pickle files you created yourself; pickle can execute code when loaded.
