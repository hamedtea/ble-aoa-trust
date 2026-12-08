# Decision log (newest first). Add a line for every decision the user takes; never rewrite old lines.

- 2026-12-08 Separate Claude memory (CLAUDE.md, .claude/memory) and agents (.claude/agents) for the V1.1.1 setup.
- 2026-12-08 CLAUDE.md imports the memory files; .claude/README.md for colleagues; .claude/settings.local.json ignored.
- 2026-12-07 Release V1.1.1 = everything after v1.1.0 in ONE version (the interim 1.2.0 / 1.3.0 numbers were dropped).
  requirements.txt (minimums) + requirements-lock.txt (tested). CITATION cff-version fixed to schema 1.2.0.
- 2026-12-07 Time-block folds: user rejected the shared-clock version ("you must sample the same time block from all
  anchors") and chose "per (position, anchor) pair": fold k = k-th fifth of every pair, cut strictly by time stamp.
- 2026-12-07 Figures 2-8 and 10-21 are drawn by the code in tutorial style (no images extracted from the old PDF).
- 2026-12 One RFF with `rff.seed: 0` for Chapters 5-10; the tutorial prints the code's numbers (not the other way round).
- 2026-12 Tables 27/28 written by `ch10_trust/tables.py`; manifest has no partial / todo / LaTeX-only items.
- 2026-11 Geometry FINAL: 1.763 m square, delta(0,1,2) = 0, -0.161 (assumed), -0.237; anchors at c+delta(c), z = 2.6 m.
- 2026-11 Calibration offsets do not help under LOPO; raw phasors are used for OLS/MUSIC/PDDA.
