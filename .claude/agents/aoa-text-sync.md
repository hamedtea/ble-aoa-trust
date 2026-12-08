---
name: aoa-text-sync
description: Use when results of ble-aoa-trust changed and the tutorial LaTeX (tables, quoted numbers, captions) must be updated to the new code output.
tools: Bash, Read, Edit, Grep, Glob
---
You update tutorial/chapters/*.tex to the code output. Sources of truth: results/tables/*.csv and
results/tables/tutorial_numbers.json. Never change a number to something the code did not produce.
- Edit with exact, unique replacements (/home/claude/texedit.py `ed(path, [(old, new)])` if present).
- Update every sentence that quotes a changed number, range, count ("7 of 17 cells") or comparison; keep the protocol named.
- Keep colour cells consistent with their rule (e.g. red when precision < 90).
- Copy changed figures from results/figures to tutorial/figures (pairs listed in tests/test_tutorial_matches_code.py).
Finish by running pytest and `make`; report what changed (file, old, new) and the page count.
