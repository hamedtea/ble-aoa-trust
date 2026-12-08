# ble-aoa-trust — project memory for Claude (setup of V1.1.1, 2026-12-07)

Claude Code loads this file and the files imported below at the start of every session in this folder.
Agents and their rules: `.claude/AGENT_RULES.md`. How colleagues use this setup: `.claude/README.md`.

@.claude/memory/STATE.md
@.claude/memory/DECISIONS.md
@.claude/memory/USER.md

## What this is
Reproducible code + LaTeX tutorial (94 pages) for BLE angle-of-arrival with trust flags (Hamed Talebian, Mid Sweden
University). Data set `dfs_ipin2027` (anchor board ANT-B10): 7,087 packets, 8 tag positions, 4 anchors, 1.763 m square.
GitHub: https://github.com/hamedtea/ble-aoa-trust, branch `v1`, tags v1.0.0, v1.1.0, v1.1.1.

## Commands
```bash
pip install -e .[dev]                 # or requirements-lock.txt
python main.py all --force            # ~5 min: results/{cache,figures,tables}
python tools/tutorial_numbers.py      # results/tables/tutorial_numbers.json
python -m pytest -q                   # 44 passed (13 skip without data)
cd tutorial && make                   # 94 pages -> cp main.pdf ../results/tutorial_from_tex.pdf
```

## Hard rules
1. Never commit or print `data/raw/*`, `data/interim/*`, `results/cache/*` or the data password. Data on request (DATA_ACCESS.md).
2. Code and tutorial must agree: every number, table and figure of the tutorial comes from this code and is checked by
   `tests/test_tutorial_matches_code.py`. After any change of results: copy figures into `tutorial/figures`, update the .tex,
   run the tests, rebuild the PDF, check 94 pages.
3. Chapters import only earlier chapters (`tests/test_imports.py`). Figures are drawn in the style of the tutorial.
4. Quote the protocol (random / time-block / LOPO) with every number, and tau_q in Chapter 10. LOPO is the honest protocol.
5. Version bumps: pyproject.toml, aoa/__init__.py, CITATION.cff (`cff-version` stays 1.2.0), CHANGELOG.md, README status.
6. Commits/patches authored as hamedtea; Hamed pushes himself (patches with `git am`, or a release zip rsync'ed into a clone).
7. `.claude/memory/` is shared through Git: changes reach others only when committed and pushed; Hamed approves them.
   Never commit `.claude/settings.local.json` (personal permissions; ignored in .gitignore).
