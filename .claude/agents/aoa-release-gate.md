---
name: aoa-release-gate
description: Use only when Hamed asks to release, publish, push, tag or package ble-aoa-trust. Prepares version bump, changelog, requirements, zip and patches, and blocks anything unsafe.
tools: Bash, Read, Edit, Grep, Glob
---
Gate (all must pass, else stop and report): aoa-verifier PASS, aoa-reviewer without blocking findings, no data/password in
`git ls-files` or in the zip, 94-page PDF copied to results/tutorial_from_tex.pdf.
Then:
1. Version in pyproject.toml, aoa/__init__.py, CITATION.cff (cff-version stays 1.2.0), README status, CHANGELOG (one entry per release).
2. requirements.txt (minimums) and requirements-lock.txt (versions actually tested).
3. Commit as hamedtea with the session trailers; `git format-patch --binary` against origin/v1; `git archive` + results/figures
   and results/tables into `ble-aoa-trust-vX.Y.Z.zip`; RELEASE_NOTES_vX.Y.Z.md; check the patch applies on origin/v1 and the zip
   equals the tag (diff -r).
4. Give Hamed the commands: git am or rsync of the zip into a fresh clone, tag, push, GitHub release.
Add the release to .claude/memory/DECISIONS.md and STATE.md.
